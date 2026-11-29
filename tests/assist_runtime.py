"""Native Assist smoke, executed in the official Home Assistant Core container."""
import asyncio
import os
from pathlib import Path

import aiohttp
from types import SimpleNamespace
from time import monotonic

from homeassistant import bootstrap
from homeassistant.auth.const import GROUP_ID_ADMIN
from homeassistant.components import conversation
from homeassistant.components.homeassistant.exposed_entities import async_expose_entity
from homeassistant.config_entries import ConfigEntryState, SOURCE_USER
from homeassistant.core import Context
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import area_registry, chat_session, entity_registry
from homeassistant.runner import RuntimeConfig

DOMAIN = "trc_conversation"


async def main():
    Path("/config/configuration.yaml").write_text("homeassistant: {}\nconversation: {}\nhttp:\n  server_port: 18123\n", encoding="utf-8")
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
        await check_devices(hass,ask)
        endpoint = entry.runtime_data.client.url
        try:
            entry.runtime_data.client.url = "http://127.0.0.1:1"
            result = await conversation.async_converse(
                hass,"Wer bist du?",None,Context(user_id="assist-test-owner"),"de",agent_id=agent_id
            )
            assert "TRC AI ist gerade nicht erreichbar." in str(result.response.as_dict())
            assert conversation.async_get_agent(hass,conversation.HOME_ASSISTANT_AGENT) is not None
        finally:
            entry.runtime_data.client.url = endpoint
        assert await hass.config_entries.async_unload(entry.entry_id)
        await hass.async_block_till_done()
        assert conversation.async_get_agent(hass, agent_id) is None
        print("HA Core: native Konfiguration, Chat-Token, Antwort, Kontext nach Reload, getrennte Benutzer, native Deltas, TRC-Ausfall und Aktionsgrenze geprüft.")
    finally:
        await hass.async_stop(force=True)


async def check_devices(hass, ask):
    """Run the real HA gateway and native Core recognizer against disposable entities."""
    owner = await hass.auth.async_create_user("Gateway Test",group_ids=[GROUP_ID_ADMIN])
    refresh = await hass.auth.async_create_refresh_token(owner,client_id="http://localhost/")
    token = hass.auth.async_create_access_token(refresh)
    registry = entity_registry.async_get(hass)
    area = area_registry.async_get(hass).async_create("Wohnzimmer")
    activity = []

    def add(domain, slug, label, value, *, expose=True, attributes=None):
        row = registry.async_get_or_create(domain,"fixture",slug,suggested_object_id=slug,original_name=label)
        registry.async_update_entity(row.entity_id,area_id=area.id)
        hass.states.async_set(row.entity_id,value,{"friendly_name":label,**(attributes or {})})
        async_expose_entity(hass,conversation.DOMAIN,row.entity_id,expose)
        return row.entity_id

    lamp = add("light","trc_lamp","Deckenlicht","off")
    hidden = add("light","trc_hidden","Geheimlicht","off",expose=False)
    outlet = add("switch","trc_outlet","Teststeckdose","off",attributes={"device_class":"outlet"})
    scene = add("scene","trc_scene","Filmszene","2026-11-29T18:00:00+00:00")
    script = add("script","trc_script","Testprogramm","off")
    add("lock","trc_lock","Haustür","locked")
    temperature = add("sensor","trc_temp","Temperatur Wohnzimmer","21.5",
                      attributes={"device_class":"temperature","unit_of_measurement":"°C"})
    add("person","trc_person","Testperson","home")
    for domain in ("light","switch","scene","script"):
        async def turn_on(call):
            target = call.data["entity_id"]
            activity.append(target)
            old = hass.states.get(target)
            hass.states.async_set(target,"on",dict(old.attributes))
        hass.services.async_register(domain,"turn_on",turn_on)
    await hass.async_block_till_done()

    policy_base = os.environ["TRC_TEST_URL"] + "/api/v1/admin/network/services/home-assistant"
    admin_headers = {"Authorization":"Bearer " + os.environ["TRC_TEST_ADMIN"]}
    native_url = "http://127.0.0.1:18123/api/trc_conversation/home"
    auth = {"Authorization":"Bearer " + token}

    async with aiohttp.ClientSession() as http:
        async def native(text, *, op="recognize", ident=None, headers=auth, **fields):
            body = {"op":op,"id":ident or os.urandom(16).hex(),"text":text,"mode":"auto",
                    "write":True,"web_actor":owner.id,**fields}
            async with http.post(native_url,headers=headers,json=body) as response:
                assert response.status == 200,response.status
                decoded = await response.json()
            if decoded.get("state") == "ready":
                return await native("",op="execute",ident=body["id"],plan=decoded["plan"])
            return decoded

        async with http.post(native_url,json={"op":"inventory"}) as anonymous:
            assert anonymous.status == 401,anonymous.status
        inventory = await native("",op="inventory")
        assert inventory["exposed"] == 7 and "Wohnzimmer" in inventory["areas"],inventory
        assert "jemand zu Hause" in (await native("Ist jemand zu Hause?"))["text"]
        row = await native("Wie warm ist es im Wohnzimmer?")
        assert row.get("readings",[{}])[0].get("state") == "21.5",row
        same_id = os.urandom(16).hex()
        row = await native("Schalte das Licht im Wohnzimmer ein",ident=same_id)
        assert row.get("acted") and activity == [lamp],(row,activity)
        assert (await native("Schalte das Licht im Wohnzimmer ein",ident=same_id))["state"] == "failed"
        assert activity == [lamp] and hass.states.get(hidden).state == "off"
        assert (await native("Schalte Teststeckdose ein")).get("acted"),activity
        assert activity == [lamp,outlet],activity
        assert (await native("Schalte Geheimlicht ein"))["state"] != "done"
        assert (await native("Schalte Deckenlicht ein",web_actor=None))["state"] == "failed"
        assert (await native("Schalte Deckenlicht ein",write=False))["state"] == "failed"
        assert (await native("Schalte Deckenlicht ein",mode="knowledge"))["state"] == "failed"
        assert (await native("Schalte Deckenlicht ein",voice_ticket="unbekannt"))["state"] == "failed"
        assert (await native("Schalte Haustür ein"))["state"] != "done"
        for target, command in ((scene,"Aktiviere die Szene Filmszene"),(script,"Führe das Skript Testprogramm aus")):
            assert (await native(command))["state"] != "done"
            ident = os.urandom(16).hex()
            row = await native(command,ident=ident,restricted=[target])
            assert row["state"] == "confirmation",row
            assert target not in activity
            answer = await native("",op="confirm",ident=ident,confirmation=row["confirmation"],restricted=[target])
            assert answer.get("acted") and activity.count(target) == 1,(answer,activity)
            assert (await native("",op="confirm",ident=ident,confirmation=row["confirmation"],restricted=[target]))["state"] == "failed"
        other = add("light","trc_second","Deckenlicht","off")
        await hass.async_block_till_done()
        assert (await native("",op="inventory"))["exposed"] == 8
        assert (await native("Schalte Deckenlicht ein"))["state"] != "done"
        registry.async_update_entity(other,name="Leselampe")
        hass.states.async_set(other,"off",{"friendly_name":"Leselampe"})
        await hass.async_block_till_done()
        assert (await native("Schalte Leselampe ein")).get("acted")
        async_expose_entity(hass,conversation.DOMAIN,other,False)
        await hass.async_block_till_done()
        assert (await native("Schalte Leselampe ein"))["state"] != "done"
        hass.states.async_remove(temperature)
        registry.async_remove(temperature)
        await hass.async_block_till_done()
        assert (await native("",op="inventory"))["exposed"] == 6

        async with http.put(policy_base,headers=admin_headers,json={"enabled":True,"auth_mode":"bearer",
                            "internal_url":"http://host.docker.internal:18123","secret":token}) as reply:
            assert reply.status == 200,reply.status
        try:
            # The operating user comes from Core, through a one-use proof bound
            # to this exact utterance, and through TRC's own routing and storage.
            _, speech = await ask("Schalte das Licht im Wohnzimmer ein",actor=owner.id)
            assert "eingeschaltet" in speech,speech
            assert activity.count(lamp) == 2,activity
            _, speech = await ask("Ist jemand zu Hause?",actor=owner.id)
            assert "jemand zu Hause" in speech,speech
        finally:
            async with http.put(policy_base,headers=admin_headers,json={"enabled":True,"auth_mode":"none",
                                "internal_url":"http://127.0.0.1:11435","remove_secret":True}) as reply:
                assert reply.status == 200,reply.status
        print("HA Core: echte Freigaben, Räume, Gerätezustände, eindeutige Aktionen, Bestätigung und Ablehnung geprüft.",flush=True)


asyncio.run(main())
