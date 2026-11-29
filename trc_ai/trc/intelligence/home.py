"""Use the Home Assistant integration's authenticated, native device endpoint."""
import asyncio
from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode
from time import perf_counter

import httpx

from . import routing, views
from .components import Notice

ENDPOINT = "/api/trc_conversation/home"
OFFLINE = "Die native Home-Assistant-Geräteanbindung ist zurzeit nicht erreichbar."
UNCERTAIN = "Home Assistant konnte die Ausführung nicht bestätigen. Prüfe das Gerät vor einem neuen Versuch."


async def request(data, timeout):
    response = await routing.upstream("home-assistant","POST",ENDPOINT,timeout,body=data)
    if not isinstance(response,dict):
        raise routing.Unavailable
    return response


async def inventory():
    if not routing.enabled("home-assistant"):
        return {"status":"disabled"}
    try:
        async with asyncio.timeout(3):
            answer = await request({"op":"inventory"},3)
            return {"status":"available", **answer} if "exposed" in answer else {"status":"offline"}
    except (routing.Unavailable, TimeoutError, httpx.HTTPError, OSError, ValueError):
        return {"status":"offline"}


async def resolve(question, session, message, credentials, profile, value, generation, hinted):
    data = {"op":"recognize", "id":message, "text":question, "profile":session["profile"],
            "mode":session["mode"], "home_hint":hinted,"write":"ha_action" in profile.tools,
            "restricted":value.protected_home_entities, **credentials}
    started = perf_counter()
    try:
        async with asyncio.timeout(min(value.timeout,3)):
            payload = await request(data,min(value.timeout,3))
    except (routing.Unavailable, TimeoutError, httpx.HTTPError, OSError, ValueError):
        return ("home","failed",OFFLINE,{}) if hinted else None
    finally:
        generation.measure("home",started)
    state = payload.get("state")
    if state == "ready":
        token = payload.get("plan")
        if not data["write"] or not isinstance(token,str):
            return "ha_native","failed",UNCERTAIN,{}
        try:
            async with asyncio.timeout(min(value.timeout,6)):
                payload = await request({"op":"execute","id":message,"plan":token},min(value.timeout,6))
        except (routing.Unavailable, TimeoutError, httpx.HTTPError, OSError, ValueError):
            return "ha_native","failed",UNCERTAIN,{}
        generation.measure("home",started)
        state = payload.get("state")
        return "ha_action","done" if state == "done" and payload.get("acted") else "failed",(
            payload.get("text") or UNCERTAIN)[:1600],{}
    text = (payload.get("text") or "")[:1600]
    if state == "miss":
        return None
    if state == "confirmation" and data["write"] and isinstance(payload.get("confirmation"),str):
        return "ha_action",state,text,{"action":{"native":payload["confirmation"]}}
    if state == "failed":
        return "home","failed",text or OFFLINE,{}
    if state != "done" or not isinstance(payload.get("readings"),list):
        return "ha_native","failed",UNCERTAIN,{}
    aliases = {entity:alias for alias,entity in value.entities.items()}
    cards, sources = [], []
    want_history = routing.has(question,r"verlauf|historie|entwicklung")
    for row in payload["readings"][:12]:
        entity = row["entity_id"]
        if not routing.has(entity,r"^[a-z_]+\.[a-z0-9_]+$"):
            raise routing.Unavailable
        attrs = row["attributes"]
        card = views.state_card(row,aliases.get(entity) if not attrs.get("area") else None)
        sources.append({"title":entity,"location":row.get("last_updated",""),"excerpt":row["state"][:120]})
        cards.append(card)
        if want_history and card.value is not None and len(cards) < 16:
            end = datetime.now(UTC)
            start = end-timedelta(hours=24)
            params = urlencode({"filter_entity_id":entity,"end_time":end.isoformat(),"minimal_response":"true",
                                "no_attributes":"true","significant_changes_only":"false"})
            try:
                async with asyncio.timeout(min(2,value.timeout / 3)):
                    raw = await routing.upstream("home-assistant","GET","/api/history/period/"+start.isoformat()+"?"+params,2)
                    history = views.state_history(raw,card,start,end)
            except (routing.Unavailable,httpx.HTTPError,TimeoutError,ValueError):
                history = None
            cards.append(history or Notice(text=f"Für {card.title} ist kein Verlauf verfügbar."))
    text = text or "\n".join(f"**{card.title}** · {card.state} {card.unit}".rstrip()
                             for card in cards if card.type == "status")
    return "home","done",text,{"components":cards[:16],"sources":sources}
