"""Resolve German native intents against live Assist exposure in Home Assistant."""
import asyncio
from datetime import UTC, datetime
import json
import math
import re
from secrets import token_urlsafe
from time import monotonic

from homeassistant.auth.permissions.const import POLICY_CONTROL, POLICY_READ
from homeassistant.components import conversation, http
from homeassistant.components.conversation.const import METADATA_CUSTOM_FILE, METADATA_CUSTOM_SENTENCE
from homeassistant.components.homeassistant.exposed_entities import async_should_expose
from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import Context
from homeassistant.helpers import area_registry, device_registry, entity_registry, floor_registry, intent

from .const import DOMAIN

PATH = "/api/trc_conversation/home"
SAFE_ON_OFF = {"light", "switch", "media_player"}
RESTRICTED = {"scene", "script", "lock", "cover"}
READ = {"HassGetState", "HassGetTemperature"}
ACTIONS = {"HassTurnOn", "HassTurnOff", "HassLightSet", "HassClimateSetTemperature",
           "HassVacuumStart", "HassVacuumReturnToBase"}
ID = re.compile(r"[0-9a-f]{32}")
PRESENCE = re.compile(r"(?:ist (?:irgend)?jemand|wer ist) (?:zu hause|anwesend)[?.!]*", re.I)
TEMP_QUERY = re.compile(r"(?:wie (?:warm|kalt) ist es|wie (?:hoch|niedrig) ist die temperatur|wie ist die temperatur)(?: (?:im|in der|in|am) (.+?))?[?.!]*", re.I)
COMMAND = re.compile(r"^(?:schalt\w*|dimm\w*|aktivier\w*|deaktivier\w*|öffn\w*|schließ\w*|verriegel\w*|entriegel\w*|stell\w*|starte|stoppe)\b", re.I)
NO_TARGET = "Ich finde dafür kein verfügbares und für Assist freigegebenes Gerät."
NO_CONTROL = "Für diese Aktion ist ein zugeordneter Home-Assistant-Benutzer mit Steuerungsrecht erforderlich."
ACTION_UNKNOWN = "Die Ausführung konnte nicht bestätigt werden. Prüfe den Gerätezustand vor einem neuen Versuch."


def enabled(hass, state, users, permission):
    return (state is not None and async_should_expose(hass, conversation.DOMAIN, state.entity_id)
            and all(user.permissions.check_entity(state.entity_id, permission) for user in users))


def result(state, text="", **fields):
    return {"state":state, "text":text, **fields}


def room(hass, state):
    entry = entity_registry.async_get(hass).async_get(state.entity_id)
    if entry is None:
        return None
    device = device_registry.async_get(hass).async_get(entry.device_id) if entry.device_id else None
    area = entry.area_id or (device.area_id if device else None)
    return area_registry.async_get(hass).async_get_area(area) if area else None


def reading(hass, state, *, temperature=False, alias=None):
    area = room(hass, state)
    level = floor_registry.async_get(hass).async_get_floor(area.floor_id) if area and area.floor_id else None
    value = state.attributes.get("current_temperature") if temperature and state.domain == "climate" else state.state
    label = alias or state.name
    if temperature and area:
        label = f"Temperatur in {area.name}"
    attrs = state.attributes
    return {"entity_id":state.entity_id, "state":str(value) if value is not None else STATE_UNKNOWN,
            "last_updated":state.last_updated.isoformat(),
            "attributes":{"friendly_name":str(label)[:150], "area":area.name if area else "",
                          "floor":level.name if level else "",
                          "device_class":attrs.get("device_class", ""),
                          "unit_of_measurement":attrs.get("unit_of_measurement") or ("°C" if temperature else "")}}


def action_for(hass, name, state, slots):
    """Return an exact, bounded input for an installed Home Assistant service."""
    domain = state.domain
    on = name == "HassTurnOn"
    data = {}
    if name in {"HassTurnOn","HassTurnOff"}:
        if domain in SAFE_ON_OFF:
            service = "turn_on" if on else "turn_off"
        elif domain in {"scene","script"} and on:
            service = "turn_on"
        elif domain in {"cover","lock"}:
            service = (("open_cover" if on else "close_cover") if domain == "cover"
                       else ("lock" if on else "unlock"))
        else:
            return None
    elif name == "HassLightSet" and domain == "light":
        value = slots.get("brightness")
        if type(value) not in (int,float) or not 0 <= value <= 100 or "brightness" not in state.attributes:
            # An off light reports its supported modes even without a brightness state.
            modes = set(state.attributes.get("supported_color_modes") or ())
            if type(value) not in (int,float) or not 0 <= value <= 100 or not modes - {"onoff","unknown"}:
                return None
        if set(slots) & {"color","temperature"}:
            return None
        service, data = "turn_on", {"brightness_pct":value}
    elif name == "HassClimateSetTemperature" and domain == "climate":
        value = slots.get("temperature")
        if (type(value) not in (int,float) or not math.isfinite(value)
                or not state.attributes.get("min_temp", 7) <= value <= state.attributes.get("max_temp", 35)):
            return None
        if slots.get("temperature_unit") not in (None, "celsius", "°C"):
            return None
        if hass.config.units.temperature_unit != "°C":
            return None
        service, data = "set_temperature", {"temperature":value}
    elif name in {"HassVacuumStart","HassVacuumReturnToBase"} and domain == "vacuum":
        service = "start" if name == "HassVacuumStart" else "return_to_base"
    else:
        return None
    if hass.services.has_service(domain, service):
        return domain,service,data
    return None


class HomeGateway:
    def __init__(self, hass):
        self.hass = hass
        self.entries = set()
        self.voice = {}
        self.confirmations = {}
        self.ready = {}
        self.executed = {}
        self.lock = asyncio.Lock()

    @staticmethod
    def keep(table, key, payload, ttl):
        now = monotonic()
        for item, (expiry, _) in tuple(table.items()):
            if expiry <= now:
                table.pop(item)
        if len(table) >= 256:
            return False
        table[key] = (now+ttl, payload)
        return True

    @staticmethod
    def take(table, key):
        record = table.pop(key, None) if isinstance(key,str) else None
        return record[1] if record and record[0] > monotonic() else None

    def ticket(self, user_input, text, profile, mode):
        token = token_urlsafe(24)
        data = (user_input.context.user_id,user_input.device_id,text,profile,mode)
        return token if self.keep(self.voice, token, data, 90) else None

    async def requester(self, backend, data):
        credential = data.get("voice_ticket")
        if credential:
            proof = self.take(self.voice,credential)
            if proof is None or proof[2:] != (data.get("text"),data.get("profile"),data.get("mode")):
                return None, None, False
            user = await self.hass.auth.async_get_user(proof[0]) if proof[0] else None
            if user is not None and not user.is_active:
                return None, None, False
            return user, proof[1], True
        # Only an Ingress identity matching the authenticated HA credential can
        # delegate a web action. A client cannot submit this identity to TRC.
        actor = data.get("web_actor")
        return (backend if actor == backend.id else None),None,not actor or actor == backend.id

    def inventory(self, backend):
        available, areas, floors, domains = 0, set(), set(), set()
        states = [state for state in self.hass.states.async_all()
                  if enabled(self.hass,state,(backend,),POLICY_READ)]
        for state in states:
            available += state.state not in {STATE_UNKNOWN,STATE_UNAVAILABLE}
            domains.add(state.domain)
            if area := room(self.hass,state):
                areas.add(area.name[:100])
                if area.floor_id and (floor := floor_registry.async_get(self.hass).async_get_floor(area.floor_id)):
                    floors.add(floor.name[:100])
        return {"available":available, "exposed":len(states), "areas":sorted(areas)[:100],
                "floors":sorted(floors)[:50], "domains":sorted(domains)[:80],
                "updated":datetime.now(UTC).isoformat(), "actions":sorted(ACTIONS)}

    async def process(self, backend, data):
        operation = data.get("op")
        if not isinstance(operation,str):
            return result("failed","Ungültiger Home-Assistant-Auftrag.")
        if operation == "inventory":
            return self.inventory(backend)
        if operation not in {"recognize","confirm","execute"}:
            return result("failed","Ungültiger Home-Assistant-Auftrag.")
        request_id = data.get("id")
        if not isinstance(request_id,str) or ID.fullmatch(request_id) is None:
            return result("failed","Ungültige Vorgangs-ID.")
        if operation == "execute":
            token = data.get("plan")
            record = self.ready.get(token) if isinstance(token,str) else None
            if not record or record[0] <= monotonic() or record[1][:2] != (backend.id,request_id):
                return result("failed","Der Geräteauftrag ist abgelaufen oder bereits verbraucht.")
            _,_,user_id,name,ids,slots = self.take(self.ready,token)
            requester = await self.hass.auth.async_get_user(user_id)
            if requester is None or not requester.is_active:
                return result("failed",NO_CONTROL)
            return await self.execute(backend,requester,request_id,name,ids,slots)
        requester,device_id,valid = await self.requester(backend,data)
        if not valid:
            return result("failed",NO_CONTROL)
        if operation == "confirm":
            token = data.get("confirmation")
            pending = self.confirmations.get(token) if isinstance(token,str) else None
            if not requester or not pending or pending[0] <= monotonic() or pending[1][:2] != (requester.id,request_id):
                return result("failed","Diese Bestätigung ist abgelaufen oder gehört einem anderen Benutzer.")
            _,_,name,ids,slots = self.take(self.confirmations,token)
            if not isinstance(data.get("restricted"),list) or not all(item in data["restricted"] for item in ids):
                return result("failed","Die gesonderte Gerätefreigabe ist nicht mehr vorhanden.")
            return await self.execute(backend,requester,request_id,name,ids,slots,confirmed=True)
        text = data.get("text")
        if (not isinstance(text,str) or not 1 <= len(text) <= 3000
                or data.get("mode") not in ("auto","home","knowledge")):
            return result("failed","Ungültige Home-Assistant-Anfrage.")
        if data["mode"] == "knowledge":
            return result("failed","Gerätesteuerung ist im internen Wissensmodus gesperrt.")
        users = (backend,requester) if requester else (backend,)
        if PRESENCE.fullmatch(text):
            states = [state for state in self.hass.states.async_all({"person","device_tracker"})
                      if enabled(self.hass,state,users,POLICY_READ)]
            if not states:
                return result("failed",NO_TARGET)
            value = ("Ja, es ist jemand zu Hause." if any(s.state == "home" for s in states)
                     else "Anhand der freigegebenen Geräte ist niemand zu Hause."
                     if all(s.state not in {STATE_UNKNOWN,STATE_UNAVAILABLE} for s in states)
                     else "Die Anwesenheit lässt sich gerade nicht sicher feststellen.")
            return result("done",value,readings=[reading(self.hass,s) for s in states[:12]])
        if temperature := TEMP_QUERY.fullmatch(text):
            return await self.match(backend,requester,request_id,"HassGetTemperature",
                                    {"area":temperature[1]},[],device_id)
        agent = conversation.async_get_agent(self.hass,conversation.HOME_ASSISTANT_AGENT)
        if agent is None:
            return result("failed","Der native Home-Assistant-Konversationsagent ist nicht verfügbar.")
        recognized = await agent.async_recognize_intent(
            conversation.ConversationInput(text,Context(user_id=requester.id if requester else backend.id),
                                           None,device_id,None,"de",conversation.HOME_ASSISTANT_AGENT),
            strict_intents_only=True,
        )
        if recognized is None:
            if (COMMAND.match(text) and data.get("home_hint")) or data["mode"] == "home":
                return result("failed",NO_TARGET)
            return result("miss")
        name = recognized.intent.name
        metadata = recognized.intent_metadata or {}
        if metadata.get(METADATA_CUSTOM_FILE) or metadata.get(METADATA_CUSTOM_SENTENCE):
            return result("failed","Benutzerdefinierte Satzaktionen werden direkt in Home Assistant verwaltet.")
        if name not in READ | ACTIONS:
            return result("failed","Diese native Gerätefunktion ist in TRC nicht freigegeben.") if name != "HassRespond" else result("miss")
        if name in ACTIONS and re.search(r"\b(?:nicht|kein\w*|ohne)\b", text, re.I):
            return result("failed","Das ist kein eindeutiger Schaltbefehl.")
        if name in ACTIONS and (not requester or data.get("write") is not True):
            return result("failed",NO_CONTROL)
        slots = {key: entity.value for key,entity in recognized.entities.items()}
        slots["whole_group"] = bool(re.search(r"\b(?:alle|sämtliche)\b",text,re.I))
        if recognized.unmatched_entities:
            return result("failed",NO_TARGET)
        restricted = data.get("restricted")
        return await self.match(backend,requester,request_id,name,slots,restricted if isinstance(restricted,list) else [],device_id)

    async def match(self, backend, requester, request_id, name, slots, restricted, device_id):
        hass = self.hass
        name_slot = slots.get("name")
        named = bool(name_slot and name_slot != "all")
        area, floor = slots.get("area"), slots.get("floor")
        domains = slots.get("domain")
        if isinstance(domains,str):
            domains = [domains]
        domains = {
            "HassLightSet":["light"], "HassClimateSetTemperature":["climate"],
            "HassVacuumStart":["vacuum"], "HassVacuumReturnToBase":["vacuum"],
            "HassGetTemperature":["sensor","climate"],
        }.get(name,domains)
        classes = slots.get("device_class")
        if isinstance(classes,str):
            classes = [classes]
        device = device_registry.async_get(hass).async_get(device_id) if device_id and requester else None
        if not named and not area and not floor and device and domains and not slots.get("whole_group"):
            area = device.area_id
        if not (named or area or floor or domains):
            return result("failed","Sag bitte, welches Gerät oder welchen Raum du meinst.")
        if name in {"HassTurnOn","HassTurnOff"} and not named and (not domains or set(domains) - SAFE_ON_OFF):
            return result("failed","Nenne ein Gerät oder eine ausdrücklich freigegebene Gerätegruppe.")
        users = (backend,requester) if requester else (backend,)
        candidates = [s for s in hass.states.async_all(domains)
                      if enabled(hass,s,users,POLICY_READ)
                      and (name != "HassGetTemperature" or s.domain == "climate"
                           or s.attributes.get("device_class") == "temperature")]
        if not candidates:
            return result("failed",NO_TARGET)
        # Core matches entity/device aliases, rooms and floors using its registries.
        match = intent.async_match_targets(hass,intent.MatchTargetsConstraints(
            name=name_slot if named else None,area_name=area,floor_name=floor,domains=domains,
            device_classes=classes,assistant=conversation.DOMAIN,single_target=named,
        ),states=candidates)
        if not match.is_match:
            if match.no_match_reason in {intent.MatchFailedReason.DUPLICATE_NAME,intent.MatchFailedReason.MULTIPLE_TARGETS}:
                return result("failed","Mehrere Geräte passen. Welchen Raum oder Gerätenamen meinst du genau?")
            return result("failed",NO_TARGET)
        states = match.states
        if name in READ:
            if name == "HassGetTemperature":
                if len(states) > 1 and len(match.areas) == 1:
                    sensor_id = match.areas[0].temperature_entity_id
                    preferred = [state for state in states if state.entity_id == sensor_id]
                    states = preferred or states
                if len(states) != 1:
                    return result("failed","Mehrere Temperaturwerte passen. Welchen Raum oder Sensor meinst du?")
            return result("done",readings=[reading(hass,state,temperature=name == "HassGetTemperature") for state in states[:12]])
        if len(states) > 32:
            return result("failed","Die Anfrage trifft zu viele Geräte. Nenne einen Raum oder eine Etage.")
        if any(s.domain in RESTRICTED for s in states):
            state = states[0]
            if (len(states) != 1 or not named or state.entity_id not in restricted
                    or not enabled(hass,state,users,POLICY_CONTROL) or not action_for(hass,name,state,slots)):
                return result("failed","Für diese Funktion sind eine gesonderte Freigabe und ein eindeutiges Ziel erforderlich.")
            token = token_urlsafe(24)
            if self.keep(self.confirmations,token,(requester.id,request_id,name,[state.entity_id],slots),120):
                return result("confirmation",f"{state.name}: Diese Aktion muss im TRC-Webchat bestätigt werden.",
                              confirmation=token)
            return result("failed","Es sind zu viele Bestätigungen offen.")
        token = token_urlsafe(24)
        if self.keep(self.ready,token,(backend.id,request_id,requester.id,name,
                                      [state.entity_id for state in states],slots),15):
            return result("ready",plan=token)
        return result("failed","Home Assistant verarbeitet bereits zu viele Geräteaufträge.")

    async def execute(self, backend, requester, request_id, name, ids, slots, *, confirmed=False):
        async with self.lock:
            hass = self.hass
            states = [hass.states.get(entity_id) for entity_id in ids]
            users = backend,requester
            if not states or any(not enabled(hass,state,users,POLICY_CONTROL) or not enabled(hass,state,users,POLICY_READ)
                   or state.state in {STATE_UNKNOWN,STATE_UNAVAILABLE} for state in states):
                return result("failed",NO_TARGET)
            if not confirmed and any(state.attributes.get("entity_id") for state in states):
                return result("failed","Nenne einen Raum oder einzelne Geräte. Diese Gruppenentität kann weitere Geräte steuern.")
            steps = [action_for(hass,name,state,slots) for state in states]
            if (not all(steps) or (not confirmed and any(state.domain in RESTRICTED for state in states))):
                return result("failed","Diese Aktion wird für das gewählte Gerät nicht unterstützt.")
            if request_id in self.executed or not self.keep(self.executed,request_id,True,300):
                return result("failed",ACTION_UNKNOWN)
            async def dispatch(state,step):
                current = hass.states.get(state.entity_id)
                if not enabled(hass,current,users,POLICY_CONTROL) or current.state in {STATE_UNKNOWN,STATE_UNAVAILABLE}:
                    return False
                domain,service,value = step
                await hass.services.async_call(domain,service,{"entity_id":state.entity_id,**value},
                                               blocking=True,context=Context(user_id=requester.id))
                return True
            try:
                async with asyncio.timeout(4):
                    completed = await asyncio.gather(*(
                        dispatch(state,step) for state,step in zip(states,steps,strict=True)
                    ),return_exceptions=True)
            except TimeoutError:
                return result("failed",ACTION_UNKNOWN,attempted=True)
            if not all(item is True for item in completed):
                return result("failed",ACTION_UNKNOWN,attempted=True)
            names = ", ".join(state.name for state in states[:3]) if len(states) <= 3 else f"{len(states)} Geräte"
            verb = {"turn_on":"eingeschaltet","turn_off":"ausgeschaltet","start":"gestartet",
                    "return_to_base":"zur Ladestation geschickt","set_temperature":"eingestellt",
                    "open_cover":"geöffnet","close_cover":"geschlossen","lock":"verriegelt","unlock":"entriegelt"}
            service = steps[0][1]
            state_words = {"turn_on":"on","turn_off":"off"}
            if service in state_words and all(s.domain in {"light","switch"} for s in states) and not all(
                (updated := hass.states.get(s.entity_id)) and updated.state == state_words[service] for s in states
            ):
                return result("done","Home Assistant hat den Befehl angenommen. Der Zustand ist noch nicht bestätigt.",acted=True)
            text = f"{names} wurde{'n' if len(states)>1 else ''} {verb[service]}."
            if "brightness_pct" in steps[0][2]:
                text = f"{names}: Die Helligkeit wurde auf {slots['brightness']:g} Prozent eingestellt."
            if "temperature" in steps[0][2]:
                text = f"{names}: Die Zieltemperatur wurde auf {slots['temperature']:g} Grad eingestellt."
            return result("done",text,acted=True)


class HomeView(http.HomeAssistantView):
    url = PATH
    name = "api:trc_conversation:home"

    def __init__(self, gateway):
        self.gateway = gateway

    async def post(self, request):
        if not self.gateway.entries:
            return self.json_message("TRC AI Conversation ist nicht eingerichtet.",503)
        length = request.content_length
        if length is None or not 1 <= length <= 24000:
            return self.json_message("Ungültige Anfragegröße.",400)
        try:
            data = json.loads(await request.content.readexactly(length))
        except (ValueError, TypeError, asyncio.IncompleteReadError):
            return self.json_message("Ungültige Anfrage.",400)
        if not isinstance(data,dict):
            return self.json_message("Ungültige Anfrage.",400)
        return self.json(await self.gateway.process(request[http.KEY_HASS_USER],data))

