"""Native Assist conversation agent backed by TRC."""
from contextlib import aclosing
import hashlib
import json
import time
from uuid import UUID

from homeassistant.components import conversation
from homeassistant.const import CONF_URL, MATCH_ALL
from homeassistant.helpers import intent

from .client import TrcError
from .const import CONF_MODE, CONF_PROFILE, DOMAIN, PROFILES

MAX_SESSIONS = 512
RETENTION = 30 * 86400
ERRORS = {
    "busy": "TRC AI beantwortet gerade eine andere Anfrage. Versuche es gleich noch einmal.",
    "timeout": "TRC AI hat innerhalb der verfügbaren Zeit keine Antwort geliefert.",
    "invalid_auth": "Der TRC-Chat-Token muss in Home Assistant aktualisiert werden.",
    "no_answer": "TRC AI konnte diese Anfrage nicht beantworten.",
}


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([TrcConversation(entry)])


class TrcConversation(conversation.ConversationEntity, conversation.AbstractConversationAgent):
    """Routes Assist text to the selected TRC profile."""

    _attr_supports_streaming = True

    def __init__(self, entry):
        self.entry = entry
        self._attr_unique_id = entry.entry_id
        self._attr_name = PROFILES[entry.data[CONF_PROFILE]]

    @property
    def supported_languages(self):
        return MATCH_ALL

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        conversation.async_set_agent(self.hass, self.entry, self)

    async def async_will_remove_from_hass(self):
        conversation.async_unset_agent(self.hass, self.entry)
        await super().async_will_remove_from_hass()

    def session_key(self, user_input, conversation_id, legacy_profile=None):
        # A supplied conversation ID alone never grants access to another user's history.
        actor = user_input.context.user_id or user_input.device_id
        if not actor or not conversation_id:
            return None
        settings = self.entry.data
        scope = [settings[CONF_URL], legacy_profile or settings[CONF_PROFILE], settings[CONF_MODE]]
        return hashlib.sha256(json.dumps([scope, bool(user_input.context.user_id), actor, conversation_id]).encode()).hexdigest()

    async def answer(self, key, alternatives, text, user_input):
        runtime = self.entry.runtime_data
        if runtime.lock.locked():
            raise TrcError("busy")
        async with runtime.lock:
            now = int(time.time())
            chat = None
            former = next((runtime.sessions[candidate] for candidate in (key, *alternatives)
                           if candidate and candidate in runtime.sessions), None) if key else None
            if isinstance(former, dict) and type(former.get("time")) is int and now - former["time"] < RETENTION:
                try:
                    chat = UUID(former["chat"]).hex
                except (AttributeError, KeyError, TypeError, ValueError):
                    pass
            timezone = self.hass.config.time_zone
            profile, mode = self.entry.data[CONF_PROFILE], self.entry.data[CONF_MODE]
            proof = self.hass.data[DOMAIN].ticket(user_input,text,profile,mode)
            if chat:
                try:
                    async with aclosing(runtime.client.reply(chat,text,timezone,profile,mode,proof)) as parts:
                        async for part in parts:
                            yield part
                except TrcError as exc:
                    if exc.code != "missing":
                        raise
                    chat = None
            if not chat:
                chat = await runtime.client.new_chat(profile,mode)
                if key:
                    await self.save_session(key, chat, now)
                async with aclosing(runtime.client.reply(chat,text,timezone,profile,mode,proof)) as parts:
                    async for part in parts:
                        yield part
            elif key:
                await self.save_session(key, chat, now)

    async def save_session(self, key, chat, now):
        runtime = self.entry.runtime_data
        runtime.sessions[key] = {"chat": chat, "time": now}
        active = [(key, item) for key, item in runtime.sessions.items()
                  if isinstance(item, dict) and type(item.get("time")) is int and now-item["time"] < RETENTION]
        runtime.sessions = dict(sorted(active, key=lambda pair: pair[1]["time"], reverse=True)[:MAX_SESSIONS])
        await runtime.links.async_save(runtime.sessions)

    async def _async_handle_message(self, user_input, chat_log):
        reply = intent.IntentResponse(language=user_input.language)
        text = user_input.text.strip()
        if not text or len(text) > 3000:
            reply.async_set_error(intent.IntentResponseErrorCode.NO_INTENT_MATCH, "Die Anfrage muss 1 bis 3000 Zeichen enthalten.")
        else:
            try:
                key = self.session_key(user_input, chat_log.conversation_id)
                candidates = [self.session_key(user_input, user_input.conversation_id)]
                if self.entry.data.get("original_profile") == "general":
                    candidates.extend(self.session_key(user_input, ident, "general")
                                      for ident in (chat_log.conversation_id, user_input.conversation_id))

                async def deltas():
                    first = True
                    async with aclosing(self.answer(key, candidates, text, user_input)) as parts:
                        async for part in parts:
                            if first:
                                yield {"role":"assistant"}
                                first = False
                            yield {"content":part}

                answer = ""
                async with aclosing(deltas()) as deltas_stream:
                    async for content in chat_log.async_add_delta_content_stream(self.entity_id, deltas_stream):
                        if isinstance(content, conversation.AssistantContent):
                            answer += content.content or ""
                if not answer:
                    raise TrcError("no_answer")
                reply.async_set_speech(answer)
            except (TrcError, OSError) as exc:
                error = ERRORS.get(getattr(exc, "code", ""), "TRC AI ist gerade nicht erreichbar.")
                reply.async_set_error(intent.IntentResponseErrorCode.UNKNOWN, error)
        return conversation.ConversationResult(response=reply, conversation_id=chat_log.conversation_id)
