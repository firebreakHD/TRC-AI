import json
import os
import sys
from time import monotonic, sleep
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from uuid import uuid4

base = os.environ["TRC_TEST_URL"] + "/api/v1/"
admin = os.environ["TRC_TEST_ADMIN"]
chat = os.environ["TRC_TEST_CHAT"]
workflow = os.environ["TRC_TEST_WORKFLOW"]


def call(method, path, body=None, status=200, key=chat, idempotency=False):
    headers = {"Authorization":"Bearer "+key}
    if idempotency:
        headers["Idempotency-Key"] = str(uuid4())
    if body is not None:
        headers["Content-Type"] = "application/octet-stream" if isinstance(body,bytes) else "application/json"
        if not isinstance(body,bytes):
            body = json.dumps(body).encode()
    try:
        response = urlopen(Request(base+path,headers=headers,method=method,data=body), timeout=60)
    except HTTPError as exc:
        response = exc
    with response:
        decoded = json.load(response)
        assert response.status == status, (path,response.status,decoded)
        return decoded


def session(mode="auto", profile="jarvis"):
    created=call("POST","intelligence/chats",{"mode":mode,"profile":profile},201)
    return "intelligence/chats/"+created["id"]


def send(path, text="", attachments=(), request=None, channel=None):
    payload={"request_id": request or str(uuid4()),"text":text,"attachments":list(attachments)}
    if channel:
        payload["channel"] = channel
    return call("POST",path+"/messages",payload,202)["id"]


def wait(path, message):
    for _ in range(110):
        rows = call("GET",path)["messages"]
        latest=next(row for row in rows if row["id"]==message)
        if latest["state"]!="running":
            return latest
        sleep(.3)
    raise AssertionError("Antwort blieb belegt")


def tool(path, id, action, body=None, status=200):
    return call("POST",path+"/messages/"+id+"/"+action,body,status)


def events(path, message, key=chat):
    request = Request(base+path+"/messages/"+message+"/events", headers={"Authorization":"Bearer "+key})
    with urlopen(request,timeout=12) as response:
        assert response.headers.get_content_type() == "text/event-stream"
        name = ""
        for line in response:
            if line.startswith(b"event: "):
                name = line[7:].decode().strip()
            if line.startswith(b"data: "):
                yield name,json.loads(line[6:])


def compare_stream(use_events):
    path = session("general","jarvis")
    start = monotonic()
    ident = send(path,"STREAMTEST")
    first = None
    if use_events:
        for name,row in events(path,ident):
            if name == "update" and row["text"] and first is None:
                first = monotonic()-start
                assert "zweiter Satz" not in row["text"], row
        assert name == "done" and row["state"] == "done", row
        assert "zweiter Satz" in row["body"] and first < 1.2, (row,first)
    else:
        read = path + "/messages/" + ident
        while (row := call("GET",read))["state"] == "running":
            sleep(.5)
        assert row["state"] == "done", row
    return first, monotonic()-start


if sys.argv[1] == "benchmark-old":
    print("Legacy-REST (erste vollständige Anzeige): %.3f s" % compare_stream(False)[1])
elif sys.argv[1] == "benchmark-new":
    first, total = compare_stream(True)
    print(f"SSE: erster Modelltext {first:.3f} s, vollständig {total:.3f} s")
elif sys.argv[1] == "seed":
    previous = session("auto", "jarvis")
    call("PATCH", previous, {"title":"Chat vor 0.3.2"})
    saved = wait(previous, send(previous, "Diese alte Nachricht bleibt erhalten."))
    assert saved["state"] == "done" and saved["body"], saved
    legacy = call("POST", "intelligence/chats", {"mode": "auto", "profile": "general"}, 201)["id"]
    legacy_path = "intelligence/chats/" + legacy
    call("PATCH", legacy_path, {"title": "Historischer allgemeiner Chat"})
    assert wait(legacy_path, send(legacy_path, "Gespräch aus dem früheren allgemeinen Profil."))["state"] == "done"
    policy = call("GET","admin/intelligence",key=admin)["policy"]
    policy["profiles"]["friday"]["tools"].append("hermes")
    policy["profiles"]["friday"]["preferred"] = "hermes"
    retired = call("POST", "intelligence/chats", {"mode": "hermes", "profile": "friday"}, 201)["id"]
    call("PATCH", "intelligence/chats/"+retired, {"title": "Archivierter Gateway-Chat"})
    call("PUT", "admin/network/services/hermes", {"enabled": True, "internal_url": "http://127.0.0.1:11435"},
         key=admin)
    policy["turns"] = 12
    call("PUT","admin/intelligence",policy,key=admin)
elif sys.argv[1] == "fresh":
    assert call("GET","intelligence/session")["role"] == "chat"
    assert call("GET","intelligence/session")["message_streaming"] is True
    call("GET","intelligence/session",status=401,key=workflow)
    call("GET","admin/intelligence",status=401)
    call("GET","knowledge/status",status=401)
    policy = call("GET","admin/intelligence",key=admin)["policy"]
    if os.environ.get("TRC_TEST_UPGRADE_SEEDED"):
        assert policy["turns"] == 12 and policy["streaming"] and policy["ollama_keep_alive"] == 60
        assert policy["profiles"]["friday"]["preferred"] == "auto"
        assert "hermes" not in policy["profiles"]["friday"]["tools"]
        assert "hermes" not in {service["key"] for service in call("GET", "admin/network", key=admin)["services"]}
        retired = call("GET", "intelligence/chats?q=Archivierter+Gateway-Chat")["chats"][0]
        assert retired["mode"] == "auto" and retired["profile"] == "friday", retired
    policy["engine_enabled"] = False  # Exercise the existing adapters separately from Phase B.
    policy["entities"] = {"Wohnzimmerlicht":"light.fixture", "Wohnzimmertemperatur":"sensor.temperature_fixture",
                          "Anwesenheit":"person.fixture"}
    policy["actions"] = ["light.fixture"]
    policy["automation_path"] = "/webhook/fixture"
    call("PUT","admin/intelligence",policy,key=admin)
    for service in ("ollama","home-assistant","n8n"):
        call("PUT","admin/network/services/"+service,{"enabled":True,"internal_url":"http://127.0.0.1:11435"},key=admin)
    if os.environ.get("TRC_TEST_UPGRADE_SEEDED"):
        search = urlencode({"q":"Chat vor 0.3.2"})
        previous = call("GET", "intelligence/chats?"+search)["chats"][0]
        assert previous["mode"] == "auto" and previous["profile"] == "jarvis"
        messages = call("GET", "intelligence/chats/"+previous["id"])["messages"]
        assert any("alte Nachricht" in item["body"] for item in messages)
        search = urlencode({"q": "Historischer allgemeiner Chat"})
        archived = call("GET", "intelligence/chats?"+search)["chats"][0]
        assert archived["profile"] == "jarvis" and archived["original_profile"] == "general", archived
        history = call("GET", "intelligence/chats/"+archived["id"])["messages"]
        assert any("früheren allgemeinen Profil" in item["body"] for item in history)

    compare_stream(True)
    streaming = session("general","friday")
    msg = send(streaming,"VOICE STREAMTEST Answer in English.",channel="voice")
    speech_updates = [row["speech"] for _,row in events(streaming,msg) if row["speech"]]
    assert len(speech_updates) >= 2 and speech_updates[-1].endswith("zweiter Satz folgt."),speech_updates
    assert all("[1]" not in row for row in speech_updates)
    cancelled = send(streaming,"STREAMTEST")
    with_stream = events(streaming,cancelled)
    assert any(row.get("text") for name,row in with_stream if name == "update")
    assert tool(streaming,cancelled,"cancel")["cancelled"]
    last_name,last = list(with_stream)[-1]
    assert last_name == "done" and last["state"] == "cancelled" and "Der erste Satz" in last["body"],last
    outage = send(streaming,"OLLAMAFEHLERTEST",channel="voice")
    assert list(events(streaming,outage))[-1][1]["state"] == "failed"
    fast = send(streaming,"Was ist 12,5 mal 2?",channel="voice")
    row = wait(streaming,fast)
    assert row["route"] == "fast" and row["speech"] == "Das Ergebnis ist 25.",row
    timings = call("GET","admin/intelligence",key=admin)["recent"]
    assert any(row["route"] == "fast" and "routing" in row["timings"] and "first_llm_text" not in row["timings"] for row in timings)
    assert any("first_llm_text" in row["timings"] for row in timings)
    try:
        list(events(streaming,fast,workflow))
        raise AssertionError("Workflow-Token durfte einen Chat lesen")
    except HTTPError as exc:
        assert exc.code == 401, exc.code
    wrong_scope = {"request_id":str(uuid4()),"text":"Wie spät ist es?","channel":"voice",
                   "expected_mode":"knowledge","expected_profile":"jarvis"}
    call("POST",streaming+"/messages",wrong_scope,404)
    policy["streaming"] = False
    call("PUT","admin/intelligence",policy,key=admin)
    final_only = list(events(streaming,send(streaming,"STREAMTEST")))
    assert final_only[-1][1]["state"] == "done"
    assert not any(row["text"] for name,row in final_only if name == "update")
    policy["streaming"] = True
    call("PUT","admin/intelligence",policy,key=admin)
    identity = session()
    assert wait(identity,send(identity,"Wer bist du?"))["route"] == "general"
    assert wait(identity,send(identity,"Was ist eine Zvorkalische Zahl?"))["route"] == "general"
    proof = wait(identity,send(identity,"BLAUKOMET?"))
    assert proof["route"] == "knowledge" and "BLAUKOMET" in proof["body"], proof
    call("PATCH", identity, {"mode":"knowledge","profile":"friday"})
    assert call("GET",identity)["chat"]["mode"] == "knowledge"
    rejected = wait(identity,send(identity,"BLAUKOMET FALSCHZITAT"))
    assert not rejected["sources"] and "keine ausreichenden Belege" in rejected["body"], rejected
    absent = wait(identity,send(identity,"Schalte das Wohnzimmerlicht ein."))
    assert absent["route"] == "knowledge" and absent["state"] == "done" and not absent.get("action"), absent
    full = session("general","jarvis")
    uid = str(uuid4())
    ident = send(full,"VORHERTEST",request=uid)
    assert wait(full,ident)["state"] == "done"
    assert send(full,"VORHERTEST",request=uid)==ident
    row = wait(full,send(full,"KONTEXTTEST"))
    assert row["body"] == "Gesprächskontext übernommen.",row
    interrupted=send(full,"LANGSAMTEST")
    assert tool(full,interrupted,"cancel")["cancelled"]
    assert wait(full,interrupted)["state"] == "cancelled"
    rename=call("PATCH",full,{"title":"Integrationstest 0.3","profile":"friday"})
    assert rename["profile"]=="friday"
    assert call("GET","intelligence/chats?q=Integrationstest")["chats"][0]["title"]=="Integrationstest 0.3"
    temporary=call("PUT",full+"/attachments/geheim.md",b"# Vertraulich\n\nInterner Beleg PRIVATKOMET.",201)
    other=session("documents")
    call("POST",other+"/messages",{"request_id":str(uuid4()),"text":"Bitte ansehen","attachments":[temporary["id"]]},404)
    page=wait(full,send(full,"Datei zusammenfassen",[temporary["id"]]))
    assert page["route"]=="general"
    call("PATCH",full,{"mode":"documents"})
    page=wait(full,send(full,"Was steht in der Datei?"))
    assert page["sources"][0]["title"]=="geheim.md" and "PRIVATKOMET" in page["sources"][0]["excerpt"]
    assert not any("geheim.md" in row["path"] for row in call("GET","knowledge/documents",key=admin)["documents"])
    missing=wait(other,send(other,"PRIVATKOMET lesen"))
    assert not missing.get("sources")
    call("PATCH",other,{"archived":True})
    assert call("GET","intelligence/chats?archived=true")["chats"]
    call("DELETE",other)
    call("GET",other,status=404)
    reading=session("home")
    status = wait(reading,send(reading,"Ist jemand zu Hause?",channel="voice"))
    assert status["speech"] == "Ja, es ist jemand zu Hause.",status
    window = wait(reading,send(reading,"Ist das Fenster geöffnet?",channel="voice"))
    assert window["components"][0]["state"] == "Offen" and "Fenster: offen" in window["speech"],window
    initial=wait(reading,send(reading,"Ist das Wohnzimmerlicht an?"))
    assert initial["sources"][0]["excerpt"]=="off"
    assert initial["components"][0]["title"]=="Wohnzimmerlicht" and initial["components"][0]["state"]=="Aus"
    sensor=wait(reading,send(reading,"Zeig mir den Verlauf der Wohnzimmertemperatur."))
    assert [item["type"] for item in sensor["components"]]==["status","chart"],sensor
    assert [point["value"] for point in sensor["components"][1]["points"]]==[20.3,21.6]
    cmd=send(reading,"Schalte das Wohnzimmerlicht ein.")
    denied = wait(reading,cmd)
    assert denied["state"]=="failed" and not denied.get("action"), denied
    tool(reading,cmd,"confirm",{"confirmed":True},409)
    assert wait(reading,send(reading,"Ist das Wohnzimmerlicht an?"))["sources"][0]["excerpt"]=="off"
    blocked=wait(reading,send(reading,"Schalte das Wohnzimmerlicht nicht aus."))
    assert blocked["state"]=="failed" and not blocked.get("action")
    lost = wait(reading,send(reading,"Hausausfalltest",channel="voice"))
    assert lost["state"]=="failed" and lost["route"]=="home",lost
    independent = session("general")
    answer = wait(independent,send(independent,"Was ist 2 plus 3?"))
    assert answer["body"]=="Das Ergebnis ist 5.",answer
    status = call("GET","admin/intelligence",key=admin)["home"]
    assert status["status"] == "available" and status["exposed"] == 3,status
    from datetime import UTC,datetime,timedelta
    now=datetime.now(UTC)
    call("POST","workflow/records/market-prices",{
        "source":"synthetic",
        "records":[{"external_id":f"{symbol}-{days}-fixture","observed_at":(now-timedelta(days=days)).isoformat(),
                    "payload":{"symbol":symbol,"price":price,"currency":"USD","unit":unit,"quality":quality}}
                   for symbol,price,unit,quality,days in (("XAU",4200,"troy-ounce","spot",0),("NVDA",155.2,"share","spot",0),
                                             ("BTC",50000,"unit","daily-close",0),("BTC",40000,"unit","daily-close",4),
                                             ("BTC",25000,"unit","daily-close",45))]
    },key=workflow, idempotency=True)
    call("POST","workflow/records/market-prices",{
        "source":"metals-reference-fixture",
        "records":[{"external_id":f"xau-{days}","observed_at":(now-timedelta(days=days)).isoformat(),
                    "payload":{"symbol":"XAU","price":price,"currency":"USD","unit":"troy-ounce","quality":"daily-close"}}
                   for days,price in ((1,4100),(9,4000))]
    },key=workflow,idempotency=True)
    market=session("market")
    quote=wait(market,send(market,"Wie steht Gold aktuell?"))
    assert quote.get("sources") and "4200" in quote["sources"][0]["excerpt"],quote
    gold=quote["components"][0]
    assert gold["quote"]["quality"]=="spot" and gold["change"] is None and gold["history"]["source"]=="metals-reference-fixture"
    continuation = session()
    first = wait(continuation,send(continuation,"Wie hoch ist der Bitcoin-Kurs?",channel="voice"))
    assert "50.000 US-Dollar" in first["speech"], first
    later = wait(continuation,send(continuation,"Und wie hat er sich letzte Woche entwickelt?",channel="voice"))
    assert "25 Prozent" in later["speech"] and later["components"][0]["period"] == "1w",later
    if os.environ.get("TRC_TEST_UPGRADE_SEEDED"):
        internal = session("auto","jarvis")
        row = wait(internal,send(internal,"Wie hoch ist das Budget des Projekts Stark Alpha?",channel="voice"))
        assert "viertausendfünfhundert Euro" in row["speech"] and "[1]" not in row["speech"],row
        assert row["sources"] and "altbeleg.md" in row["sources"][0]["title"],row
    rich=session()
    call("PATCH",rich,{"title":"Rich Komponenten"})
    mixed_markets=wait(rich,send(rich,"Vergleiche die Kurse von Bitcoin und Gold."))
    assert [part["type"] for part in mixed_markets["components"]]==["table","market","market"],mixed_markets
    history=rich+"/messages/"+mixed_markets["id"]+"/market-history?component=1"
    week=call("GET",history+"&period=1w")
    assert [point["value"] for point in week["points"]]==[40000,50000] and week["change"]["percent"]==25
    maximum=call("GET",history+"&period=max")
    assert [point["value"] for point in maximum["points"]]==[25000,40000,50000]
    call("GET",history+"&period=tomorrow",status=422)
    call("GET",history,key=workflow,status=401)
    call("PATCH",rich,{"mode":"knowledge"})
    call("GET",history,status=403)
    call("PATCH",rich,{"mode":"auto"})
    call("POST","workflow/records/news",{"source":"rss-fixture","records":[
        {"external_id":"article","observed_at":now.isoformat(),"payload":{"title":"Lokal importierter Artikel",
         "description":"<b>Belegte Zusammenfassung</b><script>verwerfen</script>","url":"https://example.invalid/artikel"}}
    ]},key=workflow,idempotency=True)
    story=wait(rich,send(rich,"Welche Nachrichten gibt es?"))["components"][0]
    assert story["summary"]=="Belegte Zusammenfassung" and story["url"]=="https://example.invalid/artikel"
    call("POST","workflow/records/reports",{"source":"report-fixture","records":[
        {"external_id":"report","observed_at":now.isoformat(),"payload":{"title":"Importierter Bericht","body":"## Messwerte",
         "components":[{"type":"metric","title":"Anzahl","value":2},
                       {"type":"chart","title":"Gemessene Summen","variant":"bar","points":[{"label":"A","value":2}]},
                       {"type":"chart","title":"Fehlerhaft","variant":"bar","points":[{"label":"A","value":"NaN"}]}]}}
    ]},key=workflow,idempotency=True)
    report=wait(rich,send(rich,"Zeige den letzten Bericht."))
    assert [part["type"] for part in report["components"]]==["markdown","metric","chart"],report
    assert wait(rich,send(rich,"Welche Termine habe ich?"))["state"]=="failed"
    policy["profiles"]["jarvis"]["tools"].extend(["calendar","tasks"])
    call("PUT","admin/intelligence",policy,key=admin)
    tomorrow=(now+timedelta(days=1)).date().isoformat()
    for area,payload in (("calendar",{"title":"Synthetischer Termin","start":tomorrow,"status":"confirmed"}),
                         ("tasks",{"title":"Synthetische Aufgabe","due":tomorrow,"state":"needsAction"})):
        call("POST",f"workflow/records/{area}",{"source":"agenda-fixture","records":[
            {"external_id":area,"observed_at":now.isoformat(),"payload":payload}
        ]},key=workflow,idempotency=True)
    appointment=wait(rich,send(rich,"Welche Termine habe ich?"))["components"][0]
    task=wait(rich,send(rich,"Zeige meine Aufgabenliste."))["components"][0]
    assert appointment["variant"]=="calendar" and appointment["items"][0]["date"]==tomorrow
    assert task["variant"]=="tasks" and task["items"][0]["title"]=="Synthetische Aufgabe"
    strict_market = wait(identity,send(identity,"Wie steht Gold aktuell?"))
    assert strict_market["route"] == "knowledge" and "4200" not in strict_market["body"], strict_market
    if os.environ.get("TRC_TEST_UPGRADE_SEEDED"):
        comparison = session()
        mixed = wait(comparison,send(comparison,"Vergleiche meine gespeicherten Informationen über NVIDIA mit den aktuellen Kursdaten."))
        assert mixed["route"] == "combined" and "155.2" in mixed["body"], mixed
        assert any("NVIDIA" in source["excerpt"] for source in mixed["sources"]), mixed
        assert any("155.2" in source["excerpt"] for source in mixed["sources"]), mixed
    knowledge=session("knowledge")
    proof=wait(knowledge,send(knowledge,"Wie lautet BLAUKOMET?"))
    assert proof.get("sources") and "BLAUKOMET" in proof["sources"][0]["excerpt"],proof
    auto=session()
    confirmation=send(auto,"Erstelle meinen Tagesbericht.")
    assert wait(auto,confirmation)["state"]=="confirmation"
    assert tool(auto,confirmation,"confirm",{"confirmed":True})["state"]=="done"
    call("PUT",full+"/attachments/global.md?kind=global",b"# Globaler Beleg\n\nGLOBALKOMET.",403)
    call("PUT",full+"/attachments/global.md?kind=global",b"Getrennter Chat.",404,key=admin)
    admin_chat = call("POST","intelligence/chats",{"profile":"jarvis"},201,key=admin)["id"]
    call("PATCH", "intelligence/chats/"+admin_chat, {"title": "Globaler Uploadtest"}, key=admin)
    durable=call("PUT","intelligence/chats/"+admin_chat+"/attachments/global.md?kind=global",b"# Globaler Beleg\n\nGLOBALKOMET.",201,key=admin)
    for _ in range(30):
        rows=call("GET","knowledge/documents",key=admin)["documents"]
        if any(row["path"]==durable["path"] and row["state"]=="done" for row in rows):
            break
        sleep(.5)
    else:
        raise AssertionError("Dauerhafter Anhang wurde nicht indexiert")
    call("POST", "intelligence/chats", {"mode": "hermes"}, 422)
    call("PUT", "admin/network/services/hermes", {"enabled": True, "internal_url": "http://127.0.0.1:11435"},
         status=422, key=admin)
    call("PUT","admin/network/services/ollama",{"enabled":False,"internal_url":"http://127.0.0.1:11435"},key=admin)
    direct=session("general")
    assert wait(direct,send(direct,"Frage ohne Modell"))["state"]=="failed"
    call("PUT","admin/network/services/ollama",{"enabled":True,"internal_url":"http://127.0.0.1:11435"},key=admin)
    print("Chat-Rollen, beide Wissensmodi, Quellenkombination, Zitatprüfung, Kontext, Anhänge und kontrollierte HA-Aktion geprüft.")
else:
    rows=call("GET","intelligence/chats?q=Integrationstest")["chats"]
    assert rows and rows[0]["profile"]=="friday"
    saved=call("GET","intelligence/chats/"+rows[0]["id"])["messages"]
    assert any("PRIVATKOMET" in source["excerpt"] for row in saved for source in row.get("sources",[]))
    rich=call("GET","intelligence/chats?q=Rich+Komponenten")["chats"][0]
    blocks=call("GET","intelligence/chats/"+rich["id"])["messages"]
    assert any(any(part["type"]=="market" for part in row.get("components",[])) for row in blocks)
    print("Persistenter Chat inklusive Quellen nach Neustart bzw. kalter Rücksicherung geprüft.")
