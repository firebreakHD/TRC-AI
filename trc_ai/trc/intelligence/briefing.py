"""Personal briefing over existing imports and versioned, explicitly approved drafts."""
import asyncio
from datetime import UTC, date, datetime, timedelta
from email.utils import parseaddr
import json
import re
from typing import Annotated, Literal
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import httpx
import psycopg
from fastapi import Query, Request
from psycopg.rows import dict_row
from pydantic import BaseModel, ConfigDict, Field, StrictBool, field_validator
from starlette.concurrency import run_in_threadpool

from .. import network, storage
from . import market, routing, views
from .engine import EngineError, Request as EngineRequest

READ_SERVICE = "briefing-mail-read"
SEND_SERVICE = "briefing-mail"
MAIL_ADDRESS = re.compile(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
Source = Annotated[str, Field(pattern=r"^[a-z0-9][a-z0-9._-]{0,63}$")]
MessageId = Annotated[str, Field(pattern=r"^[A-Za-z0-9_.:-]{1,256}$")]
Revision = Annotated[int, Field(ge=1, strict=True)]
Profile = Literal["jarvis", "friday", "tau"]
AREAS = ("emails", "calendar", "tasks", "news", "reports", "market-prices")
MARKET_WATCH = ("XAU", "XAG", "BTC", "NVDA")


class Command(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Draft(Command):
    recipient: str = Field(max_length=254, pattern=f"^{MAIL_ADDRESS.pattern}$")
    subject: str = Field(min_length=1, max_length=150, pattern=r"^[^\x00-\x1f\x7f]+$")
    body: str = Field(min_length=1, max_length=12000, pattern=r"^[^\x00]+$")
    source: Source | Literal[""] = ""
    message_id: MessageId | Literal[""] = ""
    revision: Revision | None = None


class Decision(Command):
    revision: Revision


class Approval(Decision):
    confirmed: StrictBool

    @field_validator("confirmed")
    @classmethod
    def require_confirmation(cls, value):
        if not value:
            raise ValueError("Explizite Bestätigung erforderlich")
        return value


class TextRequest(Command):
    profile: Profile
    day: date | None = None
    timezone: str = Field(default="Europe/Vienna", max_length=64)
    source: Source | None = None
    message_id: MessageId | None = None


def local_day(day, timezone):
    zone = ZoneInfo(timezone)
    return (day or datetime.now(zone).date()), zone


def clean(value, size):
    return views.plaintext(value[:size * 2])[:size] if isinstance(value, str) else ""


def mail_fields(row):
    payload = row["payload"]
    sender = payload["from"][:200] if isinstance(payload.get("from"), str) else ""
    address = parseaddr(sender)[1] if sender and not any(ch in sender for ch in "\r\n") else ""
    return {"source": row["source"], "id": row["external_id"], "from": sender,
            "address": address if MAIL_ADDRESS.fullmatch(address) else "",
            "title": clean(payload.get("title"), 250) or "(Ohne Betreff)",
            "snippet": clean(payload.get("snippet"), 900),
            "received_at": views.timestamp(payload.get("receivedAt")) or row["observed_at"],
            "unread": payload.get("unread") is True, "important": payload.get("important") is True,
            "done": bool(row.get("done"))}


MAIL_SELECT = """
    SELECT w.source,w.external_id,w.observed_at,
           CASE WHEN octet_length(w.payload::text)<65536 THEN w.payload ELSE '{}'::jsonb END AS payload,
           d.completed_at IS NOT NULL AS done
    FROM workflow_records w LEFT JOIN briefing_done_mail d
      ON d.actor=%s AND d.source=w.source AND d.message_id=w.external_id
    WHERE w.area='emails'
"""


def mail_list(actor, search, select):
    with storage.connect(row_factory=dict_row) as conn:
        return [mail_fields(row) for row in conn.execute(MAIL_SELECT + """
            AND (%s='' OR strpos(lower(coalesce(w.payload->>'title','')),lower(%s))>0
                OR strpos(lower(coalesce(w.payload->>'from','')),lower(%s))>0
                OR strpos(lower(coalesce(w.payload->>'snippet','')),lower(%s))>0)
            AND CASE %s
              WHEN 'done' THEN d.completed_at IS NOT NULL
              WHEN 'important' THEN d.completed_at IS NULL AND w.payload->>'important'='true'
              WHEN 'unread' THEN d.completed_at IS NULL AND w.payload->>'unread'='true'
              ELSE d.completed_at IS NULL END
            ORDER BY w.payload->>'receivedAt' DESC NULLS LAST,w.observed_at DESC,w.source,w.external_id LIMIT 80
        """, (actor, search, search, search, search, select))]


def mail_item(actor, source, message_id):
    with storage.connect(row_factory=dict_row) as conn:
        row = conn.execute(MAIL_SELECT + " AND w.source=%s AND w.external_id=%s",
                           (actor, source, message_id)).fetchone()
        return mail_fields(row) if row else None


def mark_done(actor, source, message_id, done):
    with storage.connect() as conn:
        if done:
            return bool(conn.execute("""
                INSERT INTO briefing_done_mail (actor,source,message_id)
                SELECT %s,source,external_id FROM workflow_records
                WHERE area='emails' AND source=%s AND external_id=%s
                ON CONFLICT DO NOTHING
            """, (actor, source, message_id)).rowcount)
        return bool(conn.execute(
            "DELETE FROM briefing_done_mail WHERE actor=%s AND source=%s AND message_id=%s",
            (actor, source, message_id)).rowcount)


def as_day(value, zone):
    if not isinstance(value, str):
        return None
    try:
        if len(value) == 10:
            return date.fromisoformat(value)
        stamp = views.timestamp(value)
        return stamp.astimezone(zone).date() if stamp else None
    except (ValueError, OverflowError):
        return None


def source_states(conn):
    latest = dict(conn.execute("""
        SELECT area,max(observed_at) FROM workflow_records WHERE area=ANY(%s) GROUP BY area
    """, (list(AREAS),)).fetchall())
    connected = routing.enabled("n8n")
    now = datetime.now(UTC)
    return {area: {"updated_at": stamp,
                   "state": ("unsynced" if connected else "disconnected") if not stamp else
                   ("stale" if now - stamp > timedelta(hours=36 if area != "market-prices" else 96) else "available")}
            for area in AREAS for stamp in (latest.get(area),)}


DRAFT_COLUMNS = "id,source,message_id,recipient,subject,body,revision,state,dispatch_id,updated_at"


def overview(actor, day, zone):
    with storage.connect() as conn:
        sources = source_states(conn)
        rows = conn.execute("""
            SELECT area,source,observed_at,
                   CASE WHEN octet_length(payload::text)<65536 THEN payload ELSE '{}'::jsonb END
            FROM (
                SELECT area,source,observed_at,payload, row_number() OVER (
                    PARTITION BY area ORDER BY
                        (CASE WHEN area='calendar' THEN payload->>'start' END) ASC NULLS LAST,
                        observed_at DESC,source,external_id
                ) AS position
                FROM workflow_records
                WHERE (area='calendar' AND left(payload->>'start',10) BETWEEN %s AND %s
                    AND coalesce(payload->>'status','') NOT IN ('cancelled','canceled'))
                  OR (area='tasks' AND payload->>'state'='needsAction'
                    AND coalesce(payload->>'deleted','false')<>'true')
                  OR area IN ('news','reports')
            ) AS selected
            WHERE position <= CASE area WHEN 'calendar' THEN 500 WHEN 'tasks' THEN 80 ELSE 8 END
            ORDER BY area,position
        """, ((day - timedelta(days=1)).isoformat(), (day + timedelta(days=7)).isoformat())).fetchall()
        project_rows = conn.execute(r"""
            SELECT path,indexed_at FROM rag_documents
            WHERE path ~ '^obsidian-[0-9a-f]{32}/Gemeinsam/Projekte/[^/]+\.md$'
              AND path NOT LIKE '%/AGENTS.md'
            ORDER BY indexed_at DESC LIMIT 20
        """).fetchall()
        jobs = conn.execute("""
            SELECT id,state,profile,updated_at FROM intelligence_jobs
            WHERE actor=%s AND state='failed' ORDER BY updated_at DESC LIMIT 10
        """, (actor,)).fetchall()
    grouped = {area: [] for area in ("calendar", "tasks", "news", "reports")}
    for area, source, observed_at, payload in rows:
        day_key = as_day(payload.get("start"), zone) if area == "calendar" else None
        if area == "calendar" and (day_key is None or not day <= day_key < day + timedelta(days=7)):
            continue
        grouped[area].append({
            "title": clean(payload.get("title") or payload.get("name"), 220),
            "source": source, "updated_at": observed_at,
            "day": day_key, **{key: clean(payload.get(key), 50) for key in ("start", "end", "due")},
            "summary": clean(payload.get("summary") or payload.get("description") or payload.get("body"), 350),
            "url": views.safe_link(str(payload.get("url") or payload.get("link") or "")[:2048]),
        })
    _, _, market_blocks = market.read_market(list(MARKET_WATCH))
    return {"day": day, "timezone": str(zone), "sources": sources, **grouped,
            "important_mail": mail_list(actor, "", "important")[:5],
            "markets": [block.model_dump(mode="json") for block in market_blocks if block.type == "market"],
            "projects": [{"title": path.rsplit("/", 1)[-1][:-3], "updated_at": stamp} for path, stamp in project_rows],
            "drafts": drafts(actor), "failed_jobs": [{"id": job[0], "state": job[1], "profile": job[2], "updated_at": job[3]} for job in jobs],
            "can_send": configured(SEND_SERVICE)}


def drafts(actor):
    with storage.connect(row_factory=dict_row) as conn:
        rows = conn.execute("SELECT " + DRAFT_COLUMNS + """
            FROM briefing_drafts WHERE actor=%s AND state<>'dismissed'
            ORDER BY updated_at DESC LIMIT 40
        """, (actor,)).fetchall()
    for row in rows:
        # A previous process may have failed after the gateway accepted a send.
        if row["state"] == "sending" and row["updated_at"] < datetime.now(UTC) - timedelta(minutes=2):
            row["state"] = "uncertain"
    return rows


def save_draft(actor, data, draft_id=None):
    if bool(data.source) != bool(data.message_id):
        return None
    if data.source and not mail_item(actor, data.source, data.message_id):
        return None
    fields = (data.recipient, data.subject, data.body)
    with storage.connect(row_factory=dict_row) as conn:
        if draft_id is None:
            return conn.execute("""
                INSERT INTO briefing_drafts (actor,source,message_id,recipient,subject,body,id)
                VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING
            """ + DRAFT_COLUMNS, (actor, data.source, data.message_id, *fields, uuid4())).fetchone()
        return conn.execute("""
            UPDATE briefing_drafts SET recipient=%s,subject=%s,body=%s,
                revision=revision+1,updated_at=now()
            WHERE id=%s AND actor=%s AND revision=%s AND state='draft'
                AND source=%s AND message_id=%s RETURNING
        """ + DRAFT_COLUMNS, (*fields, draft_id, actor, data.revision, data.source, data.message_id)).fetchone()


def transition(actor, draft_id, revision, state):
    dispatch = uuid4() if state == "sending" else None
    with storage.connect(row_factory=dict_row) as conn:
        return conn.execute("""
            UPDATE briefing_drafts SET state=%s,dispatch_id=%s,updated_at=now()
            WHERE actor=%s AND id=%s AND revision=%s AND state='draft' RETURNING
        """+DRAFT_COLUMNS, (state, dispatch, actor, draft_id, revision)).fetchone()


def finish_dispatch(actor, draft_id, dispatch, state):
    with storage.connect(row_factory=dict_row) as conn:
        return conn.execute("""
            UPDATE briefing_drafts SET state=%s,updated_at=now()
            WHERE actor=%s AND id=%s AND dispatch_id=%s AND state='sending' RETURNING
        """+DRAFT_COLUMNS, (state, actor, draft_id, dispatch)).fetchone()


def configured(service):
    try:
        cfg, credential = routing.integration(service)
        return cfg.auth_mode == "bearer" and bool(credential.get("secret"))
    except (routing.Unavailable, ValueError, OSError):
        return False


async def gateway(service, body):
    # Revalidate and capture the exact approved endpoint and credential together.
    cfg, credential = routing.integration(service)
    if cfg.auth_mode != "bearer" or not credential.get("secret"):
        raise routing.Unavailable
    timeout = cfg.timeout_seconds or 20
    async with httpx.AsyncClient(verify=network.trust(cfg, network.load_startup()), timeout=timeout,
                                 follow_redirects=False, trust_env=False) as client:
        async with asyncio.timeout(timeout), client.stream(
            "POST", cfg.internal_url, json=body, headers=network.credentials_header(cfg, credential)
        ) as response:
            if response.status_code != 200:
                raise routing.Unavailable
            data = bytearray()
            async for chunk in response.aiter_bytes():
                data.extend(chunk)
                if len(data) > 65536:
                    raise routing.Unavailable
    result = json.loads(data)
    if not isinstance(result, dict):
        raise routing.Unavailable
    return result


def install(app, authorize, read_model, require_database, ApiError):
    async def operator(request):
        await authorize(request, "admin")
        home_actor = getattr(request.state, "home_actor", None)
        return f"ha:{home_actor}" if home_actor else "token:admin"

    async def query(fn, *args):
        try:
            await run_in_threadpool(require_database)
            return await run_in_threadpool(fn, *args)
        except psycopg.Error as error:
            raise ApiError(503, "database_unavailable", "Das Daily Briefing kann die Datenbank gerade nicht lesen.") from error

    def when(day, timezone):
        try:
            return local_day(day, timezone)
        except (ValueError, ZoneInfoNotFoundError) as error:
            raise ApiError(422, "briefing_timezone", "Unbekannte Zeitzone.") from error

    def valid_draft(row):
        if row is None:
            raise ApiError(409, "briefing_conflict", "Der Entwurf ist nicht mehr aktuell. Lade das Briefing neu.")
        return row

    @app.get("/api/v1/briefing")
    async def get_overview(request: Request, day: date | None = None,
                           timezone: Annotated[str, Query(max_length=64)] = "Europe/Vienna"):
        actor = await operator(request)
        selected, zone = when(day, timezone)
        if not date(1970, 1, 2) <= selected <= date(9999, 12, 24):
            raise ApiError(422, "briefing_day", "Datum liegt außerhalb des unterstützten Bereichs.")
        return await query(overview, actor, selected, zone)

    @app.get("/api/v1/briefing/mail")
    async def inbox(request: Request, q: Annotated[str, Query(max_length=120)] = "",
                    select: Literal["all", "unread", "important", "done"] = "all"):
        return await query(mail_list, await operator(request), q.strip(), select)

    @app.post("/api/v1/briefing/mail/{source}/{message_id}/done")
    async def done(request: Request, source: Source, message_id: MessageId, value: bool = True):
        return {"changed": await query(mark_done, await operator(request), source, message_id, value)}

    @app.get("/api/v1/briefing/mail/{source}/{message_id}")
    async def detail(request: Request, source: Source, message_id: MessageId, full: bool = False):
        item = await query(mail_item, await operator(request), source, message_id)
        if item is None:
            raise ApiError(404, "briefing_mail", "Die importierte Nachricht wurde nicht gefunden.")
        item["can_read"] = configured(READ_SERVICE)
        if full and item["can_read"]:
            try:
                reply = await gateway(READ_SERVICE, {"source": source, "messageId": message_id, "confirm": True})
                if reply.get("messageId") != message_id or reply.get("source") != source:
                    raise ValueError
                if not isinstance(reply.get("text"), str):
                    raise ValueError
                item["body"] = reply["text"][:18000]
            except (routing.Unavailable, httpx.HTTPError, TimeoutError, ValueError, OSError) as exc:
                raise ApiError(503, "briefing_mail_read", "Der Nachrichtentext konnte nicht geladen werden.") from exc
        return item

    @app.post("/api/v1/briefing/drafts", status_code=201)
    async def create(request: Request):
        actor = await operator(request)
        return valid_draft(await query(save_draft, actor, await read_model(request, Draft)))

    @app.put("/api/v1/briefing/drafts/{draft_id}")
    async def update(request: Request, draft_id: UUID):
        actor = await operator(request)
        return valid_draft(await query(save_draft, actor, await read_model(request, Draft), draft_id))

    @app.post("/api/v1/briefing/drafts/{draft_id}/dismiss")
    async def dismiss(request: Request, draft_id: UUID):
        actor = await operator(request)
        command = await read_model(request, Decision)
        return valid_draft(await query(transition, actor, draft_id, command.revision, "dismissed"))

    @app.post("/api/v1/briefing/drafts/{draft_id}/send")
    async def send(request: Request, draft_id: UUID):
        actor = await operator(request)
        command = await read_model(request, Approval)
        if not configured(SEND_SERVICE):
            raise ApiError(409, "briefing_send_unconfigured", "Richte zuerst den authentifizierten n8n-Versanddienst ein.")
        row = valid_draft(await query(transition, actor, draft_id, command.revision, "sending"))
        dispatch = row["dispatch_id"]
        state = "uncertain"
        try:
            response = await gateway(SEND_SERVICE, {
                "action": "send", "confirm": True, "requestId": str(dispatch),
                "to": row["recipient"], "subject": row["subject"], "text": row["body"],
            })
            if response.get("requestId") == str(dispatch) and response.get("status") in {"sent", "rejected"}:
                state = response["status"]
        except (routing.Unavailable, httpx.HTTPError, TimeoutError, ValueError, OSError):
            pass
        return await query(finish_dispatch, actor, draft_id, dispatch, state)

    @app.post("/api/v1/briefing/text")
    async def assistant_text(request: Request):
        actor = await operator(request)
        command = await read_model(request, TextRequest)
        if command.source and command.message_id:
            item = await query(mail_item, actor, command.source, command.message_id)
            if not item or not item["snippet"]:
                raise ApiError(409, "briefing_no_message", "Für diesen Entwurf fehlt importierter Nachrichtentext.")
            evidence = {"betreff": item["title"], "auszug": item["snippet"]}
            prompt = "Formuliere als Antwortentwurf nur den E-Mail-Text. Verwende keine erfundenen Zusagen oder Termine."
        elif command.source or command.message_id:
            raise ApiError(422, "briefing_mail", "Quelle und Nachrichten-ID sind gemeinsam erforderlich.")
        else:
            day, zone = when(command.day, command.timezone)
            if not date(1970, 1, 2) <= day <= date(9999, 12, 24):
                raise ApiError(422, "briefing_day", "Datum liegt außerhalb des unterstützten Bereichs.")
            data = await query(overview, actor, day, zone)
            evidence = {
                "datum": day, "termine": [item["title"] for item in data["calendar"] if item["day"] == day][:12],
                "aufgaben": [item["title"] for item in data["tasks"][:8]],
                "wichtige_e_mails": len(data["important_mail"]), "freigaben": sum(row["state"] == "draft" for row in data["drafts"]),
            }
            prompt = "Fasse den Tag in höchstens drei kurzen Sätzen anhand dieser Angaben zusammen."
        _, zone = when(None, command.timezone)
        context = [{"role": "user", "body": prompt}]
        request_data = EngineRequest(actor, command.profile, "auto", str(zone), tuple(context), False)
        results = [{"tool": "briefing", "text": json.dumps(evidence, ensure_ascii=False, default=str),
                    "sources": [], "components": [], "error": None}]
        try:
            policy = await run_in_threadpool(routing.policy)
            async with asyncio.timeout(policy.timeout):
                decision = await app.state.intelligence.decide(request_data, policy, [], results, 0, False)
            if decision.calls or not decision.answer.strip():
                raise EngineError("briefing_decision")
        except (EngineError, TimeoutError, ValueError) as exc:
            raise ApiError(503, "briefing_model", "Das Profil konnte gerade keinen Text vorbereiten.") from exc
        return {"profile": command.profile, "text": decision.answer}
