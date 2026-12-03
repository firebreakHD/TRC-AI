"""Read-only views of imported records and permitted Home Assistant states."""
from datetime import UTC, date, datetime
from html.parser import HTMLParser
import math

from psycopg.rows import dict_row
from pydantic import ValidationError

from .. import storage
from .components import Agenda, AgendaItem, Chart, Markdown, Metric, Notice, Point, State, Story, Table, safe_link

AREAS = {"news":"news", "research":"research", "reports":"reports", "system":"notifications",
         "calendar":"calendar", "tasks":"tasks"}
REPORT_BLOCKS = {kind.model_fields["type"].default:kind for kind in (Chart, Metric, Table)}
STATES = {
    "on":("Ein","positive"), "off":("Aus","neutral"), "home":("Zu Hause","positive"),
    "not_home":("Abwesend","neutral"), "unknown":("Unbekannt","warning"),
    "unavailable":("Nicht verfügbar","warning"),
    "open":("Offen","neutral"), "closed":("Geschlossen","neutral"),
    "opening":("Öffnet sich","neutral"), "closing":("Schließt sich","neutral"),
    "locked":("Verriegelt","neutral"), "unlocked":("Entriegelt","neutral"),
    "playing":("Spielt ab","positive"), "paused":("Pausiert","neutral"),
    "docked":("An der Ladestation","neutral"), "cleaning":("Reinigt","positive"),
}


def timestamp(raw):
    if not isinstance(raw,str) or len(raw) > 50:
        return None
    try:
        value = datetime.fromisoformat(raw)
        return value if value.utcoffset() is not None else None
    except ValueError:
        return None


def number(raw):
    try:
        value = float(raw)
        if math.isfinite(value) and abs(value) <= 1e15:
            return value
    except (TypeError,ValueError,OverflowError):
        pass
    return None


class PlainHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script","style","template"}:
            self.hidden += 1
        if not self.hidden and tag in {"p","br","li","h1","h2","tr"}:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in {"script","style","template"}:
            self.hidden = max(0,self.hidden-1)

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def plaintext(raw):
    if "<" not in raw:
        return raw
    parser = PlainHTML()
    parser.feed(raw)
    parser.close()
    return "".join(parser.parts).strip()


def read_records(route, question):
    order = "observed_at DESC,source,external_id"
    selection = ""
    params = [AREAS[route]]
    if route == "calendar":
        selection = " AND left(payload->>'start',10)>=%s AND coalesce(payload->>'status','') <> 'cancelled'"
        params.append(datetime.now(UTC).date().isoformat())
        order = "payload->>'start',source,external_id"
    elif route == "tasks":
        selection = " AND coalesce(payload->>'deleted','false') <> 'true' AND payload->>'state' = 'needsAction'"
        order = "payload->>'due' NULLS LAST,observed_at DESC,source,external_id"
    elif route == "news" and "quant" in question.casefold():
        selection = " AND (payload->>'category' ILIKE '%quant%' OR payload->>'title' ~* 'quant|qubit')".replace("%","%%")
    with storage.connect(row_factory=dict_row) as conn:
        rows = conn.execute(
            "SELECT source,observed_at,CASE WHEN octet_length(payload::text)<65536 THEN payload ELSE '{}'::jsonb END AS payload "
            "FROM workflow_records WHERE area=%s" + selection + " ORDER BY " + order + " LIMIT 12", params
        ).fetchall()
    blocks, sources, snippets, agenda = [], [], [], []
    for row in rows[:12 if route in {"calendar","tasks"} else 5]:
        data, stamp = row["payload"], row["observed_at"]
        title = str(data.get("title") or data.get("name") or row["source"])[:180]
        body = str(data.get("body") or data.get("summary") or data.get("description") or
                   data.get("text") or data.get("status") or "")[:12000]
        url = safe_link(str(data.get("url") or data.get("link") or "")[:2048])
        if route in {"news","research"}:
            body = plaintext(body)
            blocks.append(Story(title=title,source=row["source"], summary=body[:1500],
                                published_at=timestamp(data.get("publishedAt")),observed_at=stamp,url=url))
        elif route == "reports":
            if data.get("format") == "html":
                body = plaintext(body)
            if body:
                blocks.append(Markdown(text=f"### {title}\n\n{body}"[:12000]))
            for value in data["components"][:4] if isinstance(data.get("components"), list) else []:
                model = REPORT_BLOCKS.get(value.get("type")) if isinstance(value,dict) and isinstance(value.get("type"),str) else None
                if model:
                    try:
                        blocks.append(model.model_validate(value))
                    except ValidationError:
                        continue
        elif route in {"calendar","tasks"}:
            day = str(data.get("start") or data.get("due") or "")[:40]
            if day:
                try:
                    if timestamp(day) is None:
                        date.fromisoformat(day)
                except ValueError:
                    day = ""
            if route == "calendar" and not day:
                continue
            body = day or "Ohne Fälligkeit"
            agenda.append(AgendaItem(title=title,date=day,status="Offen" if route=="tasks" else ""))
        sources.append({"title":title,"location":stamp.isoformat(),"excerpt":body[:2200],"url":url})
        snippets.append(f"**{title}** · {stamp.date().isoformat()}\n{body[:2200]}")
    if agenda:
        blocks.append(Agenda(title="Kommende Termine" if route=="calendar" else "Offene Aufgaben",
                             variant=route,items=agenda))
    if not sources:
        message = "Für diese Anfrage liegen keine passenden importierten Daten vor."
        return message, [], [Notice(text=message)]
    return "\n\n".join(snippets), sources, blocks[:16]


def state_card(record, title):
    entity, raw = record["entity_id"], record["state"][:180] or "unknown"
    attributes = record["attributes"] if isinstance(record.get("attributes"),dict) else {}
    stamp = timestamp(record.get("last_updated")) or timestamp(record.get("last_changed"))
    display = str(title or attributes.get("friendly_name") or entity)[:180]
    state, tone = STATES.get(raw,(raw,"neutral"))
    if entity.startswith("binary_sensor.") and attributes.get("device_class") in {"window","door","garage_door","opening"}:
        state = {"on":"Offen","off":"Geschlossen"}.get(raw,state)
    if entity.startswith(("person.","device_tracker.")) and raw not in STATES:
        tone = "neutral"
    return State(title=display,entity=entity,state=state,value=number(raw),tone=tone,
                 unit=str(attributes.get("unit_of_measurement") or "")[:32],observed_at=stamp)


def state_history(data, card, start, end):
    if not isinstance(data,list) or len(data) != 1 or not isinstance(data[0],list):
        return None
    points = {}
    for row in data[0]:
        if not isinstance(row,dict) or row.get("entity_id",card.entity) != card.entity:
            continue
        stamp = timestamp(row.get("last_updated")) or timestamp(row.get("last_changed"))
        value = number(row.get("state"))
        if value is not None and stamp is not None and start <= stamp <= end:
            points[stamp] = value
    ordered = sorted(points.items())
    if len(ordered) < 2:
        return None
    if len(ordered) > 240:
        ordered = [ordered[i*(len(ordered)-1)//239] for i in range(240)]
    return Chart(title=f"{card.title[:156]} · letzte 24 Stunden",variant="line",unit=card.unit,
                 points=[Point(time=stamp,value=value) for stamp,value in ordered])
