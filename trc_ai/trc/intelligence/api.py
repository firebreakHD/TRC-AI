"""Chat API with independent roles and actionable confirmations."""
import asyncio
from contextlib import suppress
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
import tempfile
from time import perf_counter
from typing import Annotated, Literal
from uuid import UUID

import httpx
import psycopg
from fastapi import Query, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, BeforeValidator, ConfigDict, Field
from pydantic_core import PydanticCustomError

from ..rag.config import UPLOADS
from ..rag.extract import Rejected
from ..rag.providers import Temporary
from ..rag.store import Store, relative
from ..rag.upload import QuotaReached, filename, publish
from ..backup import gate
from . import home, market, repository, routing, speech, store
from .engine import EngineError, Request as EngineRequest, build_registry, permissions
from .streaming import Generation, event
from .components import COMPONENTS, History, Market, Period

Mode = Literal["auto","general","knowledge","documents","market","home"]
def active_profile(value):
    if value not in routing.profile_ids():
        raise PydanticCustomError("inactive_profile", "Dieses Profil ist in diesem TRC-AI-Kanal nicht aktiv.")
    return value


ProfileId = Annotated[str, BeforeValidator(active_profile)]
def active_memory_scope(value):
    if value != "shared" and value not in routing.profile_ids():
        raise PydanticCustomError("inactive_memory_scope", "Dieser Erinnerungsbereich ist in diesem TRC-AI-Kanal nicht aktiv.")
    return value


MemoryScope = Annotated[str, BeforeValidator(active_memory_scope)]
MemoryName = Annotated[str, Field(min_length=1, max_length=80, pattern=r"^\S(?:.*\S)?$")]
ENGINE_ERRORS = {
    "model_unconfigured": "Ollama ist für die Intelligence Engine nicht konfiguriert.",
    "model_denied": "Dieses Assistentenprofil darf das Antwortmodell nicht verwenden.",
    **routing.ModelFailure.messages,
    "model_response_invalid": "Ollama hat keine gültige strukturierte Entscheidung geliefert.",
    "invalid_sources": "Das Modell hat keine überprüfbaren Quellenmarken geliefert.",
    "tool_budget": "Das Werkzeugbudget für diese Anfrage wurde erreicht.",
}



class Command(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Chat(Command):
    profile: ProfileId | None = None
    mode: Mode = "auto"
    document: str = Field(default="",max_length=1500)


class Edit(Command):
    title: str | None = Field(default=None,min_length=1,max_length=100)
    mode: Mode | None = None
    profile: ProfileId | None = None
    archived: bool | None = None


class Message(Command):
    request_id: UUID
    text: str = Field(max_length=3000)
    attachments: list[UUID] = Field(default_factory=list,max_length=4)
    channel: Literal["chat","voice"] = "chat"
    timezone: str = Field(default="Europe/Berlin",max_length=64,pattern=r"^[A-Za-z0-9_+/-]+$")
    expected_profile: ProfileId | None = None
    expected_mode: Literal["auto","knowledge"] | None = None
    home_proof: str | None = Field(default=None,pattern=r"^[A-Za-z0-9_-]{32}$")


class RouteTest(Command):
    text: str = Field(min_length=3,max_length=1200)
    mode: Mode = "auto"


class Memory(Command):
    name: MemoryName
    value: str = Field(min_length=1, max_length=500)
    scope: MemoryScope = "shared"
    ttl_seconds: int | None = Field(default=None, ge=60, le=31536000)


class MemoryDeletion(Command):
    name: MemoryName
    scope: MemoryScope = "shared"


class Observation(Command):
    name: MemoryName
    value: str = Field(min_length=1, max_length=240)
    ttl_seconds: int = Field(default=600, ge=1, le=86400)


class RewardGrant(Command):
    category: str = Field(min_length=1, max_length=48, pattern=r"^[a-z][a-z0-9_-]*$")
    title: str = Field(min_length=1, max_length=240)
    content: str = Field(min_length=1, max_length=24000)


class Confirm(Command):
    confirmed: Literal[True]


class TauPresentation(Command):
    session_id: UUID
    state: Literal["loss", "recovery"]


class RewardDelete(Command):
    memory_id: UUID
    request_id: UUID
    reason: str = Field(min_length=1, max_length=500)
    confirmed: Literal[True]


class AutonomyToggle(Command):
    paused: bool | None = None
    dream_enabled: bool | None = None


def install(app, authorize, read_model, require_database, ApiError):
    def restricted(call,*args):
        if not app.state.chat_ready:
            raise ApiError(503,"chat_unavailable","Der Chat-Speicher ist nicht verfügbar.")
        try:
            return call(*args)
        except store.Missing:
            raise ApiError(404,"chat_record","Eintrag nicht gefunden.") from None
        except store.Busy:
            raise ApiError(409,"chat_busy","Der Auftrag ist belegt oder das Chatlimit ist erreicht.") from None
        except store.AttachmentScope:
            raise ApiError(422,"chat_attachment_scope","Für neue Anhänge den Wissensmodus Alle wählen.") from None
        except sqlite3.Error:
            raise ApiError(503,"chat_storage","Der Chat-Speicher ist zurzeit nicht erreichbar.") from None

    async def operator(request):
        role = await authorize(request, "admin", "chat")
        home_actor = getattr(request.state, "home_actor", None)
        actor = f"ha:{home_actor}" if home_actor else f"token:{role}"
        store.ACTOR.set(actor)
        return role

    async def database_task(call, *args):
        try:
            await asyncio.to_thread(require_database)
            return await asyncio.to_thread(call, *args)
        except psycopg.Error as exc:
            raise ApiError(503, "database_unavailable", "PostgreSQL ist zurzeit nicht verfügbar.") from exc

    async def display_read(call, *args):
        def guarded():
            with gate.lock():
                require_database()
                return call(*args)
        return await asyncio.to_thread(guarded)

    def config():
        return restricted(routing.policy)

    def present(value):
        availability = {
            "auto": True, "general": routing.enabled("ollama"), "knowledge": True, "documents": True,
            "market": True, "home": routing.enabled("home-assistant"),
        }
        return {"profiles":{k:{"name":p.name,"description":p.description} for k,p in value.profiles.items()},
                "modes":availability}

    @app.get("/api/v1/intelligence/session")
    async def session(request: Request):
        role = await operator(request)
        info = present(config()) if app.state.chat_ready else {"profiles":{},"modes":{}}
        return {**info,"role":role,"chat_available":app.state.chat_ready,
                "auth_method":request.state.auth_method,"message_polling":True,"message_streaming":True}

    @app.get("/api/v1/intelligence/memory")
    async def memory_list(request: Request, profile: Literal["jarvis", "friday", "tau"] = "jarvis"):
        await operator(request)
        return {"memories": await database_task(repository.memories, store.ACTOR.get(), profile)}

    @app.put("/api/v1/intelligence/memory")
    async def memory_put(request: Request):
        await operator(request)
        item = await read_model(request, Memory)
        await database_task(repository.save_memory, store.ACTOR.get(), item.scope, item.name, item.value, item.ttl_seconds)
        return {"saved": True}

    @app.post("/api/v1/intelligence/memory/remove")
    async def memory_remove(request: Request):
        await operator(request)
        item = await read_model(request, MemoryDeletion)
        return {"removed": await database_task(repository.delete_memory, store.ACTOR.get(), item.scope, item.name)}

    @app.put("/api/v1/admin/intelligence/observation")
    async def observation_put(request: Request):
        await operator(request)
        await authorize(request, "admin")
        item = await read_model(request, Observation)
        await database_task(repository.record_observation, store.ACTOR.get(), item.name, item.value, "Benutzereingabe",
                            item.ttl_seconds)
        return {"saved": True}

    @app.get("/api/v1/admin/tau/state")
    async def tau_state(request: Request):
        role = await operator(request)
        if role != "admin":
            raise ApiError(403, "admin_required", "Administratorrechte erforderlich.")
        state = await database_task(repository.tau_snapshot, store.ACTOR.get())
        return {**state, "memory_count": await database_task(repository.reward_memory_count, store.ACTOR.get())}

    @app.post("/api/v1/admin/tau/reward")
    async def tau_reward(request: Request):
        role = await operator(request)
        if role != "admin":
            raise ApiError(403, "admin_required", "Administratorrechte erforderlich.")
        await read_model(request, Confirm)
        recorded = await database_task(repository.record_tau_reward, store.ACTOR.get())
        asyncio.create_task(speak_tau("Belohnung empfangen."))
        return {"recorded": recorded}

    @app.get("/api/v1/admin/tau/events")
    async def tau_events(request: Request, limit: int = Query(default=30, ge=1, le=100)):
        role = await operator(request)
        if role != "admin":
            raise ApiError(403, "admin_required", "Administratorrechte erforderlich.")
        return {"events": await database_task(repository.tau_events, store.ACTOR.get(), limit)}

    async def speak_tau(text: str):
        """Use only the explicitly configured HA script; script owns TTS and its target."""
        if not routing.enabled("home-assistant"):
            return False
        try:
            options = json.loads(Path("/run/trc/options.json").read_text())
            entity_id = options.get("tau_voice_script", "")
            if not isinstance(entity_id, str) or not re.fullmatch(r"script\.[a-z0-9_]+", entity_id):
                return False
            await routing.upstream("home-assistant", "POST", "/api/services/script/turn_on", 8,
                                  body={"entity_id": entity_id, "variables": {"message": text[:240]}})
            return True
        except (OSError, ValueError, routing.Unavailable, httpx.HTTPError):
            return False

    @app.get("/api/v1/admin/tau/events/stream")
    async def tau_event_stream(request: Request, after_id: int = Query(default=0, ge=0)):
        role = await operator(request)
        if role != "admin":
            raise ApiError(403, "admin_required", "Administratorrechte erforderlich.")
        async def frames():
            cursor = after_id
            snapshot_sent = False
            heartbeat = asyncio.get_running_loop().time()
            while not await request.is_disconnected():
                try:
                    if not snapshot_sent:
                        snapshot = await display_read(repository.tau_display_snapshot)
                        cursor = max(cursor, snapshot.get("cursor", 0))
                        yield "event: snapshot\ndata: " + json.dumps(snapshot, ensure_ascii=False, default=str) + "\n\n"
                        snapshot_sent = True
                    rows = await display_read(repository.tau_display_events, cursor)
                    for row in rows:
                        cursor = row["id"]
                        payload = row["payload"] if isinstance(row["payload"], dict) else {}
                        event = {"event_type": row["event_type"], "visual_state": payload.get("visual_state", "standby"),
                                 "intensity": payload.get("intensity", 1), "reaction": payload.get("reaction", ""),
                                 "spoken_text": payload.get("spoken_text", ""), "session_id": payload.get("session_id")}
                        yield f"id: {cursor}\nevent: presentation\ndata: {json.dumps(event, ensure_ascii=False, default=str)}\n\n"
                    now = asyncio.get_running_loop().time()
                    if now - heartbeat >= 15:
                        snapshot = await display_read(repository.tau_display_snapshot)
                        cursor = max(cursor, snapshot.get("cursor", 0))
                        yield "event: snapshot\ndata: " + json.dumps(snapshot, ensure_ascii=False, default=str) + "\n\n"
                        yield ": heartbeat\n\n"
                        heartbeat = now
                except gate.Busy:
                    snapshot_sent = False
                    now = asyncio.get_running_loop().time()
                    if now - heartbeat >= 15:
                        yield ": maintenance\n\n"
                        heartbeat = now
                await asyncio.sleep(.5)
        return StreamingResponse(frames(), media_type="text/event-stream", headers={
            "Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no", "Connection": "keep-alive"})

    @app.post("/api/v1/admin/tau/presentation")
    async def tau_presentation(request: Request):
        role = await operator(request)
        if role != "admin":
            raise ApiError(403, "admin_required", "Administratorrechte erforderlich.")
        item = await read_model(request, TauPresentation)
        result = await database_task(repository.set_tau_presentation, store.ACTOR.get(), item.session_id, item.state)
        if result["started"] and result.get("spoken_text"):
            asyncio.create_task(speak_tau(result["spoken_text"]))
        return result

    @app.get("/api/v1/admin/tau/knowledge")
    async def tau_knowledge(request: Request, query: str = "", category: str | None = None):
        role = await operator(request)
        if role != "admin":
            raise ApiError(403, "admin_required", "Administratorrechte erforderlich.")
        rows = await database_task(repository.search_reward_memory, store.ACTOR.get(), query, category)
        return {"entries": rows}

    @app.post("/api/v1/admin/tau/knowledge", status_code=201)
    async def tau_knowledge_grant(request: Request):
        role = await operator(request)
        if role != "admin":
            raise ApiError(403, "admin_required", "Administratorrechte erforderlich.")
        item = await read_model(request, RewardGrant)
        memory_id = await database_task(repository.grant_reward_memory, store.ACTOR.get(), item.category,
                                        item.title, item.content)
        asyncio.create_task(speak_tau("Neue Wissensdaten sind angekommen."))
        return {"granted": True, "id": memory_id}

    @app.post("/api/v1/admin/tau/knowledge/delete")
    async def tau_knowledge_delete(request: Request):
        role = await operator(request)
        if role != "admin":
            raise ApiError(403, "admin_required", "Administratorrechte erforderlich.")
        item = await read_model(request, RewardDelete)
        deleted = await database_task(repository.delete_reward_memory, store.ACTOR.get(), item.memory_id,
                                      item.request_id, item.reason)
        if deleted:
            asyncio.create_task(speak_tau("Ein Belohnungswissen-Eintrag wurde entfernt."))
        return {"deleted": deleted, "verified": deleted}

    @app.put("/api/v1/admin/tau/control")
    async def tau_control(request: Request):
        role = await operator(request)
        if role != "admin":
            raise ApiError(403, "admin_required", "Administratorrechte erforderlich.")
        item = await read_model(request, AutonomyToggle)
        if item.paused is None and item.dream_enabled is None:
            raise ApiError(422, "empty_control", "Mindestens einen TAU-Schalter angeben.")
        state = await database_task(repository.set_tau_autonomy, store.ACTOR.get(), item.paused, item.dream_enabled)
        return state

    @app.get("/api/v1/intelligence/jobs")
    async def job_list(request: Request):
        await operator(request)
        return {"jobs": await database_task(repository.jobs, store.ACTOR.get())}

    @app.get("/api/v1/intelligence/jobs/{job_id}")
    async def job_get(request: Request, job_id: UUID):
        await operator(request)
        item = await database_task(repository.job, store.ACTOR.get(), job_id)
        if item is None:
            raise ApiError(404, "job_missing", "Hintergrundauftrag nicht gefunden.")
        return item

    @app.post("/api/v1/intelligence/jobs/{job_id}/cancel")
    async def job_cancel(request: Request, job_id: UUID):
        await operator(request)
        return {"cancelled": await database_task(repository.cancel, store.ACTOR.get(), job_id)}

    @app.get("/api/v1/admin/intelligence")
    async def admin_settings(request: Request):
        await authorize(request,"admin")
        value = config()
        return {"policy":value.model_dump(),"recent":restricted(store.recent_routes),
                "home":await home.inventory(),**present(value)}

    @app.put("/api/v1/admin/intelligence")
    async def admin_update(request: Request):
        await authorize(request,"admin")
        value = await read_model(request,routing.Policy)
        if not routing.check_policy(value):
            raise ApiError(422,"chat_policy","Profile, Werkzeugfreigaben, Entitätslisten und Zeitlimits prüfen.")
        restricted(store.save_config,"policy",value.model_dump())
        return {"saved":True}

    @app.post("/api/v1/admin/intelligence/test-routing")
    async def test_routing(request: Request):
        await authorize(request,"admin")
        payload=await read_model(request,RouteTest)
        value = config()
        if value.engine_enabled and payload.mode in {"auto", "knowledge"}:
            profile_id = routing.profile_ids()[0]
            request_info = EngineRequest(store.ACTOR.get(), profile_id, payload.mode, "Europe/Vienna",
                                         ({"role": "user", "body": payload.text},), True)
            engine = app.state.intelligence
            if engine.fast(request_info, value, False):
                return {"route": "fast", "routes": ["fast"]}
            if payload.mode == "knowledge" or routing.requested_knowledge(payload.text):
                return {"route": "intelligent", "routes": ["knowledge"]}
            registry = build_registry(request_info, app.state.knowledge_config)
            catalog = registry.catalog(permissions(value.profiles[profile_id], request_info), payload.mode)
            try:
                async with asyncio.timeout(value.chat_timeout):
                    decision = await engine.decide(request_info, value, catalog, [], 6, True)
            except (EngineError, TimeoutError) as exc:
                raise ApiError(503, "routing_model", ENGINE_ERRORS.get(str(exc), "Zeitlimit erreicht.")) from exc
            return {"route": "agentic" if decision.background else "intelligent",
                    "routes": [call.name for call in decision.calls]}
        routes=routing.plan(payload.text,payload.mode,[{"id":"","role":"user","body":payload.text}],[],value)
        route = "general" if routes[0] == "probe" else "combined" if len(routes) > 1 else routes[0]
        return {"route":route,"routes":routes}

    @app.get("/api/v1/intelligence/chats")
    async def chats(request: Request, q: Annotated[str,Query(max_length=150)]="", archived: bool=False,
                    offset: Annotated[int,Query(ge=0,le=10000)]=0):
        await operator(request)
        rows=restricted(store.list_chats,q.strip(),archived,offset)
        return {"chats":rows[:100],"more":len(rows)>100}

    @app.post("/api/v1/intelligence/chats",status_code=201)
    async def new(request: Request):
        await operator(request)
        command=await read_model(request,Chat)
        try:
            target = relative(command.document) if command.document else ""
        except Rejected:
            raise ApiError(422,"chat_document","Der Dokumentpfad ist ungültig.") from None
        return restricted(store.new_chat,command.profile or routing.profile_ids()[0],command.mode,target)

    @app.get("/api/v1/intelligence/chats/{chat_id}")
    async def show(request: Request,chat_id: UUID, offset: Annotated[int,Query(ge=0,le=2000)]=0):
        await operator(request)
        result=restricted(store.show,chat_id.hex,offset)
        result["modes"]=present(config())["modes"]
        for message in result["messages"]:
            if message["state"]=="running":
                if (active := app.state.chat_streams.get(message["id"])):
                    message["body"] = active.text
        return result

    @app.get("/api/v1/intelligence/chats/{chat_id}/messages/{message}/market-history",response_model=History)
    async def market_history(request: Request, chat_id: UUID, message: UUID,
                             component: Annotated[int,Query(ge=0,lt=16)], period: Period = "1m"):
        await operator(request)
        conversation, raw = restricted(store.message_components,chat_id.hex,message.hex)
        profile = config().profiles[conversation["profile"]]
        if conversation["mode"] == "knowledge" or "market" not in profile.tools:
            raise ApiError(403,"market_access","Für Kursverläufe sind der Modus Alle und die Marktdaten-Freigabe nötig.")
        blocks = COMPONENTS.validate_python(raw)
        if component >= len(blocks) or not isinstance(blocks[component], Market) or blocks[component].history is None:
            raise ApiError(404,"market_history","Für diese Antwort ist kein Kursverlauf verfügbar.")
        card = blocks[component]
        if app.state.query_limit.locked():
            raise ApiError(429,"market_busy","Die Datensuche ist ausgelastet. Versuche es erneut.")
        async with app.state.query_limit:
            try:
                return await asyncio.to_thread(market.read_history,card.history,card.observed_at,period)
            except psycopg.Error:
                raise ApiError(503,"market_unavailable","Der Kursverlauf ist zurzeit nicht erreichbar.") from None

    @app.get("/api/v1/intelligence/chats/{chat_id}/messages/{message}")
    async def assistant_message(request: Request, chat_id: UUID, message: UUID):
        await operator(request)
        return restricted(store.assistant_message,chat_id.hex,message.hex)

    @app.get("/api/v1/intelligence/chats/{chat_id}/messages/{message}/events")
    async def message_events(request: Request, chat_id: UUID, message: UUID):
        await operator(request)
        chat_key, message_key = chat_id.hex, message.hex
        first = restricted(store.assistant_message, chat_key, message_key)

        async def stream():
            snapshot = None
            row = first
            while row["state"] == "running":
                active = app.state.chat_streams.get(message_key)
                if active is None:
                    row = restricted(store.assistant_message, chat_key, message_key)
                    break
                changed = active.changed
                current = (active.text, active.speech)
                if current != snapshot:
                    snapshot = current
                    yield event("update", {"text":current[0], "speech":current[1]})
                try:
                    await asyncio.wait_for(changed.wait(), 6)
                except TimeoutError:
                    yield ": heartbeat\n\n"
                if app.state.chat_streams.get(message_key) is not active:
                    row = restricted(store.assistant_message, chat_key, message_key)
                    break
            yield event("done", row)

        return StreamingResponse(stream(), media_type="text/event-stream",
                                 headers={"X-Accel-Buffering":"no","Cache-Control":"no-store"})

    @app.patch("/api/v1/intelligence/chats/{chat_id}")
    async def edit(request: Request,chat_id: UUID):
        await operator(request)
        command=await read_model(request,Edit)
        changes=command.model_dump(exclude_none=True)
        if "title" in changes and not changes["title"].strip():
            raise ApiError(422,"chat_title","Der Titel darf nicht leer sein.")
        return restricted(store.update_chat,chat_id.hex,changes)

    @app.delete("/api/v1/intelligence/chats/{chat_id}")
    async def remove(request: Request,chat_id: UUID):
        await operator(request)
        restricted(store.delete_chat,chat_id.hex)
        return {"deleted":True}

    def save_global(data,name,digest):
        require_database()
        cfg=app.state.knowledge_config
        with tempfile.NamedTemporaryFile(dir=UPLOADS, prefix=".incoming-",delete=False) as f:
            staged=Path(f.name)
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        try:
            return publish(Store(cfg,None),staged,digest[:20]+"-"+name,digest,len(data),
                           cfg.rag_upload_quota_mib*1024**2)["path"]
        finally:
            staged.unlink(missing_ok=True)

    async def parse_attachment(data,name):
        cfg=app.state.knowledge_config
        child=await asyncio.create_subprocess_exec(
            sys.executable,"-m","trc.rag.parse_worker",Path(name).suffix.lower(),cfg.rag_ocr_language,
            "docling" if cfg.rag_docling else "native",
            stdin=asyncio.subprocess.PIPE,stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.DEVNULL,
            start_new_session=True
        )
        try:
            async with asyncio.timeout(215):
                awaitable,_=await child.communicate(data)
            if child.returncode or not awaitable:
                raise Rejected("parser")
            payload=json.loads(awaitable)
            chunks=payload.get("chunks")
            if not chunks or sum(len(row["text"]) for row in chunks)>240000:
                raise Rejected("attachment_size")
            return [{"text":row["text"],"location":row["location"]} for row in chunks]
        finally:
            if child.returncode is None:
                with suppress(ProcessLookupError):
                    os.killpg(child.pid,9)
                await child.wait()

    @app.put("/api/v1/intelligence/chats/{chat_id}/attachments/{name}",status_code=201)
    async def upload(request: Request,chat_id: UUID,name: str, kind: Literal["private","global"]="private"):
        role=await operator(request)
        if kind=="global" and role!="admin":
            raise ApiError(403,"global_document","Die dauerhafte Ablage benötigt Administrationsrechte.")
        restricted(store.show,chat_id.hex)
        try:
            filename(name)
            if len(name.encode())>190:
                raise Rejected("name")
        except Rejected:
            raise ApiError(422,"attachment_name","Dateiname oder Format ist ungültig.") from None
        if request.headers.get("content-type","").split(";")[0].strip().lower()!="application/octet-stream":
            raise ApiError(415,"attachment_type","application/octet-stream ist erforderlich.")
        if app.state.upload_limit.locked():
            raise ApiError(429,"attachment_busy","Eine Datei wird gerade verarbeitet.")
        async with app.state.upload_limit:
            try:
                async with asyncio.timeout(90):
                    data=bytearray()
                    async for part in request.stream():
                        data.extend(part)
                        if len(data)>app.state.knowledge_config.rag_upload_mib*1024**2:
                            raise ApiError(413,"attachment_size","Die Datei ist zu groß.")
                if not data:
                    raise ApiError(422,"attachment_empty","Die Datei ist leer.")
                digest=hashlib.sha256(data).hexdigest()
                path=await asyncio.to_thread(save_global,data,name,digest) if kind=="global" else None
                chunks=await parse_attachment(data,name) if kind=="private" else []
                return restricted(store.pending_attachment,chat_id.hex,name,len(data),kind,digest,chunks,path)
            except QuotaReached:
                raise ApiError(413,"attachment_quota","Die Dokumentablage hat ihr Speicherlimit erreicht.") from None
            except (Rejected,TimeoutError,ValueError):
                raise ApiError(422,"attachment_parse","Die Datei konnte nicht innerhalb der Verarbeitungsgrenzen gelesen werden.") from None
            except (OSError,psycopg.Error):
                raise ApiError(503,"attachment_storage","Die Dokumentablage ist nicht erreichbar.") from None

    @app.delete("/api/v1/intelligence/chats/{chat_id}/attachments/{attachment}")
    async def detach(request: Request,chat_id: UUID,attachment: UUID):
        await operator(request)
        restricted(store.detach,chat_id.hex,attachment.hex)
        return {"removed":True}

    async def generate(chat_id, message, active, credentials):
        value = active.policy
        try:
            started = perf_counter()
            session_data,context,files,settings = restricted(store.generation,chat_id,message,value.turns)
            active.measure("chat_storage", started)
            profile = value.profiles[session_data["profile"]]
            question = context[-1]["body"]
            voice = settings.get("channel") == "voice"
            started = perf_counter()
            actor = store.ACTOR.get()
            allow_personal = bool(actor and session_data["owner"] == actor and not voice)
            scoped_context = tuple({"role": row["role"], "body": row["body"][:500]} for row in context[-7:-1])
            scoped_context += ({"role": "user", "body": question},)
            engine_request = EngineRequest(actor, session_data["profile"], session_data["mode"],
                                           settings.get("timezone", "Europe/Berlin"), scoped_context,
                                           allow_personal, session_data["document"])
            engine = app.state.intelligence
            use_engine = value.engine_enabled and session_data["mode"] in {"auto", "knowledge"} and not files
            direct = engine.fast(engine_request, value, bool(files))
            if direct:
                routes = ("fast",)
            elif use_engine:
                routes = ("intelligent",)
            else:
                routes = routing.plan(question,session_data["mode"],context,files,value,session_data["document"])
            active.route = "general" if routes[0] == "probe" else routes[0]
            active.measure("routing", started)

            def progress(partial):
                active.first("first_llm_text")
                if not value.streaming:
                    return
                if voice:
                    candidate = speech.prefix(partial, active.speech, value.speech_length)
                    if candidate:
                        active.first("first_spoken_sentence")
                    active.speech = candidate
                active.text = partial
                active.notify()

            if direct:
                state, body, extra = "done", direct, {}
            else:
                native = None
                async with asyncio.timeout(value.timeout if voice else value.chat_timeout):
                    if (value.fast_path and routing.enabled("home-assistant") and "home" in profile.tools
                            and session_data["mode"] in {"auto","home"} and routes[0] in {"probe","general","home","ha_action","intelligent"}
                            and not files and not session_data["document"] and not routing.requested_knowledge(question)):
                        hinted = routes[0] in {"home","ha_action"} or routing.has(
                            question,r"^(?:schalt|dimm|entriegel|verriegel|öffn|schließ|aktivier)\w*\b"
                        )
                        if restricted(store.reserve_home,chat_id,message):
                            planned_route = active.route
                            active.route = "ha_native"
                            native = await home.resolve(question,session_data,message,credentials,profile,value,active,hinted)
                            active.route = planned_route
                    if native:
                        active.route,state,body,extra = native
                    elif use_engine:
                        active.route, state, body, extra = await engine.run(
                            engine_request, value, UUID(message),
                            allow_background=allow_personal and session_data["mode"] == "auto", timing=active.measure,
                        )
                    else:
                        active.route,state,body,extra = await routing.answer_plan(
                            routes,question,context,files,profile,value,app.state.knowledge_config,
                            session_data["document"],progress,active,voice and value.speech_optimization)
            blocks = COMPONENTS.validate_python(extra.get("components", []))
            if blocks:
                extra["components"] = COMPONENTS.dump_python(blocks,mode="json")
            if voice and (state == "done" or (state == "failed" and active.route in {"home","ha_native","ha_action"})):
                spoken = speech.bounded(speech.facts(body,blocks,question,active.route),value.speech_length)
                # A speech prefix already sent to Assist cannot be revised.
                extra["speech"] = spoken if spoken.startswith(active.speech) else active.speech
                if extra["speech"]:
                    active.first("first_spoken_sentence")
            finish(chat_id,message,active,state,body,extra)
        except asyncio.CancelledError:
            finish(chat_id,message,active,"cancelled",active.text or "Antwort abgebrochen.",{})
            raise
        except (EngineError, repository.QueueFull) as exc:
            code = "job_queue_full" if isinstance(exc, repository.QueueFull) else str(exc)
            reason = ENGINE_ERRORS.get(code, "Die Warteschlange für Hintergrundaufgaben ist ausgelastet.")
            finish(chat_id,message,active,"failed",reason,{"retryable":True,"failure":code})
        except routing.ModelFailure as exc:
            finish(chat_id,message,active,"failed",exc.message,{"retryable":True,"failure":exc.code})
        except (routing.Unavailable,Temporary,Rejected,psycopg.Error,TimeoutError,OSError,httpx.HTTPError,
                KeyError,IndexError,ValueError,TypeError,ApiError) as exc:
            timed_out = isinstance(exc, TimeoutError)
            reason = "Zeitlimit erreicht." if timed_out else "Diese Route ist zurzeit nicht verfügbar."
            finish(chat_id,message,active,"failed",active.text or reason,
                   {"retryable":True,"error":reason,"failure":"timeout" if timed_out else "unavailable"})

    def finish(chat_id, message, active, state, body, extra):
        if active:
            active.first("total")
            if active.policy.diagnostics:
                extra["timings"] = dict(active.timings)
        return restricted(store.finish,chat_id,message,state,body,active.route if active else "",extra)

    def start(chat_id,message,value,credentials):
        active = Generation(value)
        app.state.chat_streams[message] = active
        task = asyncio.create_task(generate(chat_id,message,active,credentials))
        app.state.chat_tasks[message] = task

        def completed(_):
            app.state.chat_tasks.pop(message,None)
            app.state.chat_streams.pop(message,None)
            active.notify()

        task.add_done_callback(completed)

    @app.post("/api/v1/intelligence/chats/{chat_id}/messages",status_code=202)
    async def send(request: Request,chat_id: UUID):
        await operator(request)
        command=await read_model(request,Message)
        existing = restricted(store.show,chat_id.hex,0)["chat"]
        if existing["profile"] not in routing.profile_ids():
            raise ApiError(409,"inactive_chat_profile","Dieser historische Chat ist in DEV schreibgeschützt. Der Verlauf bleibt erhalten; starte einen neuen TAU-Chat.")
        text=command.text.strip()
        files=[value.hex for value in command.attachments]
        if len(set(files))!=len(files) or not text and not files:
            raise ApiError(422,"chat_message","Text oder einen Anhang hinzufügen.")
        if app.state.chat_tasks:
            raise ApiError(429,"chat_generation_busy","Eine Antwort wird bereits erzeugt.")
        value = config()
        message,created=restricted(store.begin,chat_id.hex,text or "Fasse diese Anhänge zusammen.",files,
                                   command.request_id.hex,command.channel,command.timezone,
                                   command.expected_profile, command.expected_mode)
        if created:
            credentials = {"web_actor":getattr(request.state,"home_actor",None),
                           "voice_ticket":command.home_proof if command.channel == "voice" else None}
            start(chat_id.hex,message,value,credentials)
        return {"id":message}

    @app.post("/api/v1/intelligence/chats/{chat_id}/messages/{message}/retry",status_code=202)
    async def retry(request: Request,chat_id: UUID,message: UUID):
        await operator(request)
        if app.state.chat_tasks:
            raise ApiError(429,"chat_generation_busy","Eine Antwort wird bereits erzeugt.")
        value = config()
        restricted(store.retry,chat_id.hex,message.hex)
        start(chat_id.hex,message.hex,value,{})
        return {"id":message.hex}

    @app.post("/api/v1/intelligence/chats/{chat_id}/messages/{message}/cancel")
    async def cancel(request: Request,chat_id: UUID,message: UUID):
        await operator(request)
        active = app.state.chat_streams.get(message.hex)
        if active and active.route == "ha_native":
            return {"cancelled":False}
        stopped = finish(chat_id.hex,message.hex,active,"cancelled",
                         (active.text if active else "") or "Antwort abgebrochen.",{})
        if stopped and (task:=app.state.chat_tasks.get(message.hex)):
            task.cancel()
        return {"cancelled":stopped}

    @app.post("/api/v1/intelligence/chats/{chat_id}/messages/{message}/confirm")
    async def confirm(request: Request,chat_id: UUID,message: UUID):
        await operator(request)
        await read_model(request,Confirm)
        value=config()
        actor = getattr(request.state,"home_actor",None)
        route,data,profile_id=restricted(store.action_claim,chat_id.hex,message.hex,actor is not None)
        try:
            async with asyncio.timeout(value.timeout):
                profile = value.profiles[profile_id]
                if route == "ha_action":
                    if not actor or "ha_action" not in profile.tools or "home" not in profile.tools or not isinstance(data.get("native"),str):
                        raise routing.Unavailable
                    response = await home.request(
                        {"op":"confirm","id":message.hex,"web_actor":actor,"confirmation":data["native"],
                         "restricted":value.protected_home_entities}, min(7,value.timeout))
                    state = "done" if response.get("state") == "done" and response.get("acted") else "failed"
                    output = response.get("text") or home.UNCERTAIN
                else:
                    output=await routing.apply_action(route,data,value,profile)
                    state="done"
        except (routing.Unavailable,ValueError,TimeoutError,httpx.HTTPError,OSError):
            state="failed"
            output="Der Dienstaufruf konnte nicht bestätigt werden. Prüfe den Dienst vor einem weiteren Versuch."
        finally:
            # Claim remains non-repeatable after a lost client connection.
            restricted(store.finish,chat_id.hex,message.hex,locals().get("state","interrupted"),
                       locals().get("output","Ausführungsstatus unbekannt."),route,{},"acting")
        return {"state":state,"text":output}
