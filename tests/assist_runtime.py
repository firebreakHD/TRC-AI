"""Native Assist smoke, executed in the official Home Assistant Core container."""
import asyncio
import os
from pathlib import Path
from types import SimpleNamespace
from time import monotonic

from homeassistant import bootstrap
from homeassistant.components import conversation
from homeassistant.config_entries import ConfigEntryState, SOURCE_USER
from homeassistant.core import Context
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import chat_session, entity_registry
from homeassistant.runner import RuntimeConfig

DOMAIN = "trc_conversation"


async def main():
    Path("/config/configuration.yaml").write_text("homeassistant: {}\nconversation: {}\n", encoding="utf-8")
    hass = await bootstrap.async_setup_hass(RuntimeConfig(config_dir="/config", skip_pip=True))
    assert hass and "conversation" in hass.config.components
    await hass.async_start()
    try:
        flow = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
        assert flow["type"] is FlowResultType.FORM, flow.get("type")
        values = {"url": os.environ["TRC_TEST_URL"], "api_key": os.environ["TRC_TEST_ADMIN"],
                  "profile": "jarvis", "mode": "auto"}
        rejected = await hass.config_entries.flow.async_configure(flow["flow_id"], values)
        assert rejected["errors"] == {"base": "invalid_auth"}, rejected.get("errors")
        values["api_key"] = os.environ["TRC_TEST_CHAT"]
        created = await hass.config_entries.flow.async_configure(flow["flow_id"], values)
        assert created["type"] is FlowResultType.CREATE_ENTRY, created.get("type")
        entry = created["result"]
        await hass.async_block_till_done()
        assert entry.state is ConfigEntryState.LOADED, entry.state
        agent_id = entity_registry.async_get(hass).async_get_entity_id("conversation", DOMAIN, entry.entry_id)
        assert agent_id and conversation.async_get_agent(hass, agent_id)

        async def ask(text, handle=None, actor="assist-test-owner"):
            result = await conversation.async_converse(
                hass, text, handle, Context(user_id=actor), "de", agent_id=agent_id
            )
            speech = result.response.as_dict().get("speech", {}).get("plain", {}).get("speech")
            assert speech, result.response.as_dict()
            return result.conversation_id, speech

        handle, speech = await ask("VORHERTEST")
        assert handle and speech == "Synthetische Antwort.", speech
        assert await hass.config_entries.async_reload(entry.entry_id)
        await hass.async_block_till_done()
        _, speech = await ask("KONTEXTTEST", handle)
        assert speech == "Gesprächskontext übernommen.", speech
        agent = conversation.async_get_agent(hass, agent_id)
        other_actor = SimpleNamespace(context=Context(user_id="assist-test-other"),device_id=None)
        other_key = agent.session_key(other_actor, handle)
        assert other_key not in entry.runtime_data.sessions
        _, response = await ask("KONTEXTTEST",handle,"assist-test-other")
        assert response == "Unauthorized", response
        _, response = await ask("KONTEXTTEST",actor="assist-test-other")
        assert response == "Synthetische Antwort.", response
        assert agent.supports_streaming is True
        received = []
        context = Context(user_id="assist-test-owner")
        with (
            chat_session.async_get_chat_session(hass,None,context=context) as current,
            conversation.async_get_chat_log(hass,current,chat_log_delta_listener=lambda _,delta: (
                received.append((monotonic(),delta["content"])) if delta.get("content") else None
            )),
        ):
            result = await conversation.async_converse(
                hass,"VOICE STREAMTEST, please answer in English.",current.conversation_id,context,"en",
                agent_id=agent_id,
            )
        finished = monotonic()
        spoken = result.response.speech["plain"]["speech"]
        assert len(received) >= 2 and finished-received[0][0] > 1, received
        assert spoken == "".join(text for _,text in received) and "[1]" not in spoken, spoken
        _, speech = await ask("Schalte das Wohnzimmerlicht aus.")
        assert speech == "Diese Aktion muss im TRC-Chat bestätigt werden.", speech
        _, speech = await ask("Ist das Wohnzimmerlicht an?")
        assert "ein" in speech.casefold(), speech
        endpoint = entry.runtime_data.client.url
        try:
            entry.runtime_data.client.url = "http://127.0.0.1:1"
            result = await conversation.async_converse(
                hass,"Wer bist du?",None,Context(user_id="assist-test-owner"),"de",agent_id=agent_id
            )
            assert "TRC AI ist gerade nicht erreichbar." in str(result.response.as_dict())
            native = await conversation.async_converse(
                hass,"Wie spät ist es?",None,Context(user_id="assist-test-owner"),"de",
                agent_id=conversation.HOME_ASSISTANT_AGENT,
            )
            assert native.response.as_dict().get("response_type") != "error", native.response.as_dict()
        finally:
            entry.runtime_data.client.url = endpoint
        assert await hass.config_entries.async_unload(entry.entry_id)
        await hass.async_block_till_done()
        assert conversation.async_get_agent(hass, agent_id) is None
        print("HA Core: native Konfiguration, Chat-Token, Antwort, Kontext nach Reload, getrennte Benutzer, native Deltas, TRC-Ausfall und Aktionsgrenze geprüft.")
    finally:
        await hass.async_stop(force=True)


asyncio.run(main())
