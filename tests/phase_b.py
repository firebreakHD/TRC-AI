"""HTTP acceptance over the real add-on API and PostgreSQL, with synthetic services."""
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
import json
import os
from pathlib import Path
import subprocess
from time import monotonic, sleep
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen
from uuid import UUID, uuid4

ADMIN = "admin_test_only_000000000000000000000"
CHAT = "chat_test_only_0000000000000000000000"
WORKFLOW = "workflow_test_only_000000000000000000"
IMAGE = os.environ.get("TRC_PHASE_B_IMAGE", "trc-ai:0.7.0")
INSTANCE = "trc-phase-b-" + uuid4().hex[:12]
FIXTURE = Path(__file__).with_name("rag_model_fixture.py").resolve()


def docker(*args, input=None, check=True):
    return subprocess.run(("docker", *args), input=input, text=True, capture_output=True, check=check).stdout.strip()


def call(method, route, data=None, token=ADMIN, status=200, idempotent=False):
    headers = {"Authorization": f"Bearer {token}"}
    if idempotent:
        headers["Idempotency-Key"] = str(uuid4())
    body = None
    if isinstance(data, bytes):
        headers["Content-Type"] = "application/octet-stream"
        body = data
    elif data is not None:
        headers["Content-Type"] = "application/json"
        body = json.dumps(data).encode()
    request = Request(f"http://{docker('port', INSTANCE, '8099/tcp')}/{route}", body,
                      headers=headers, method=method)
    try:
        response = urlopen(request, timeout=4)
    except HTTPError as exc:
        response = exc
    with response:
        payload = json.load(response)
        assert response.status == status, (route, response.status, payload)
        return payload


def eventually(read, predicate, timeout=25):
    deadline = monotonic() + timeout
    while monotonic() < deadline:
        try:
            value = read()
            if predicate(value):
                return value
        except (URLError, ConnectionError):
            pass
        sleep(.25)
    raise AssertionError(f"Zustand innerhalb von {timeout} s nicht erreicht")


def sql(query):
    return docker("exec", "-u", "trc", INSTANCE, "psql", "-Aqt", "-h", "/run/postgresql", "trc", "-c", query)


def model():
    docker("cp", str(FIXTURE), INSTANCE + ":/tmp/phase-b-model.py")
    docker("exec", "-d", INSTANCE, "python", "/tmp/phase-b-model.py")


def chat(profile="jarvis", mode="auto", token=ADMIN):
    row = call("POST", "api/v1/intelligence/chats", {"profile": profile, "mode": mode}, token=token, status=201)
    return "api/v1/intelligence/chats/" + row["id"]


def ask(session, text, token=ADMIN):
    row = call("POST", session + "/messages", {"request_id": str(uuid4()), "text": text,
               "timezone": "Europe/Vienna"}, token=token, status=202)
    result = eventually(lambda: call("GET", session, token=token)["messages"][-1],
                        lambda item: item["id"] == row["id"] and item["state"] != "running")
    return result


def import_records():
    now = datetime.now(UTC)
    for area, name, extra in (
        ("calendar", "ARCHITEKTURTERMIN", {"start": (now + timedelta(days=1)).isoformat()}),
        ("tasks", "DOKUMENTATIONSAUFGABE", {"state": "needsAction"}),
    ):
        item = {"external_id": area, "observed_at": now.isoformat(),
                "payload": {"title": name, **extra}}
        call("POST", f"api/v1/workflow/records/{area}", {"source": "synthetic", "records": [item]},
             token=WORKFLOW, idempotent=True)


def check_briefing():
    path = "api/v1/briefing"
    call("GET", path, token=CHAT, status=401)
    call("GET", path, token=WORKFLOW, status=401)
    call("GET", path + "?timezone=invalid", status=422)
    rows = call("GET", path)
    assert rows["sources"]["emails"]["state"] == "disconnected" and not rows["can_send"], rows
    today = rows["day"]
    now = datetime.now(UTC).isoformat()
    for area, external_id, payload in (
        ("calendar", "briefing-today", {"title":"BRIEFINGTERMIN", "start":today}),
        ("calendar", "briefing-canceled", {"title":"ABGESAGT", "start":today, "status":"cancelled"}),
        ("emails", "briefing-mail", {"title":"BRIEFINGNACHRICHT", "from":"Team <sender@example.org>", "receivedAt":now,
            "snippet":"Eine Frage zum Termin.", "unread":True, "important":True}),
    ):
        call("POST", f"api/v1/workflow/records/{area}", {"source":"synthetic", "records":[
            {"external_id":external_id, "observed_at":now, "payload":payload}
        ]}, token=WORKFLOW, idempotent=True)
    rows = call("GET", path)
    assert rows["sources"]["emails"]["state"] == "available", rows
    assert [item["title"] for item in rows["calendar"] if item["day"] == today] == ["BRIEFINGTERMIN"]
    assert rows["tasks"][0]["title"] == "DOKUMENTATIONSAUFGABE"
    mail = path + "/mail/synthetic/briefing-mail"
    assert call("GET", path + "/mail?select=important&q=briefingnachricht")[0]["id"] == "briefing-mail"
    assert call("GET", mail)["address"] == "sender@example.org"
    assert call("POST", mail + "/done")["changed"]
    assert not call("GET", path + "/mail?select=all")
    assert call("GET", path + "/mail?select=done")[0]["done"]
    assert call("POST", mail + "/done?value=false")["changed"]
    payload = {"recipient":"sender@example.org", "subject":"Re: BRIEFINGNACHRICHT",
               "body":"Synthetische Antwort.", "source":"synthetic", "message_id":"briefing-mail"}
    draft = call("POST", path + "/drafts", payload, status=201)
    entry = path + "/drafts/" + draft["id"]
    call("POST", entry + "/send", {"revision":1, "confirmed":False}, status=422)
    call("POST", entry + "/send", {"revision":1, "confirmed":1}, status=422)
    call("POST", entry + "/send", {"revision":1, "confirmed":True}, status=409)
    newer = call("PUT", entry, {**payload, "body":"Überarbeitete Antwort.", "revision":1})
    assert newer["revision"] == 2 and newer["body"] == "Überarbeitete Antwort.", newer
    for name, mode in (("briefing-mail", "send"), ("briefing-mail-read", "read")):
        endpoint = "api/v1/admin/network/services/" + name
        call("PUT", endpoint, {"enabled":True, "internal_url":"http://127.0.0.1:11435/webhook/briefing-" + mode,
                               "auth_mode":"bearer", "secret":"local-fixture-secret"})
    assert call("GET", mail + "?full=true")["body"] == "Volltext mit <Winkelklammern>."
    assert call("POST", path + "/text", {"profile":"friday", "source":"synthetic",
                "message_id":"briefing-mail"})["text"]
    call("POST", entry + "/send", {"revision":1, "confirmed":True}, status=409)
    approval = {"revision":2, "confirmed":True}
    def dispatch():
        try:
            return call("POST", entry + "/send", approval)["state"]
        except AssertionError as error:
            assert error.args[0][1] == 409, error
            return "conflict"
    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(lambda _: dispatch(), range(2))) == ["conflict", "sent"]
    assert call("GET", path)["drafts"][0]["state"] == "sent"
    unclear = call("POST", path + "/drafts", {**payload, "subject":"Unklare Zustellung"}, status=201)
    endpoint = path + "/drafts/" + unclear["id"] + "/send"
    assert call("POST", endpoint, {"revision":1, "confirmed":True})["state"] == "uncertain"
    call("POST", endpoint, {"revision":1, "confirmed":True}, status=409)
    assert docker("exec", INSTANCE, "python", "-c",
        "from urllib.request import urlopen; print(urlopen('http://127.0.0.1:11435/test/briefing-mail').read().decode())") == '{"count": 2}'
    print("Daily Briefing: echte Datenbankimporte, Lesegrenzen, Modellantwort, Volltext, Versionskonflikt, einmaliger simulierter Versand und unklarer Versandstatus geprüft.")


def check_browser():
    from playwright.sync_api import expect, sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.environ.get("TRC_TEST_CHROMIUM"))
        page = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        page_errors = []
        page.on("pageerror", lambda error: page_errors.append(str(error)))
        page.goto("http://" + docker("port", INSTANCE, "8099/tcp"))
        page.get_by_label("Zugriffstoken").fill(ADMIN)
        page.get_by_role("button", name="Anmelden").click()
        expect(page.get_by_text("Wobei kann ich helfen?")).to_be_visible()
        assert page.locator("#chat-profile option").all_text_contents() == ["JARVIS", "FRIDAY"]
        page.get_by_text("Persönliche Erinnerungen", exact=True).click()
        page.locator("#memory-scope").select_option("friday")
        page.locator("#memory-name").fill("Getränk")
        page.locator("#memory-value").fill("ZITRONENWASSER")
        page.locator("#memory-form").get_by_role("button", name="Speichern").click()
        expect(page.get_by_text("Getränk · ZITRONENWASSER", exact=False)).to_be_visible()
        page.get_by_text("Persönliche Erinnerungen", exact=True).click()
        page.get_by_role("button", name="FRIDAY", exact=True).click()
        page.get_by_label("Nachricht", exact=True).fill("PRÄFERENZ: Welches Getränk mag ich?")
        page.get_by_role("button", name="Senden", exact=True).click()
        expect(page.locator("#chat-messages").get_by_text("ZITRONENWASSER", exact=False).first).to_be_visible()
        page.get_by_role("button", name="Verlauf öffnen").click()
        page.get_by_role("link", name="Daily Briefing").click()
        expect(page.get_by_text("BRIEFINGTERMIN", exact=True)).to_be_visible()
        page.get_by_role("button", name="Tag zusammenfassen").click()
        expect(page.locator("#briefing .briefing-mailbody")).to_contain_text("BRIEFINGTERMIN")
        page.get_by_role("button", name="Inbox", exact=True).click()
        page.get_by_role("button", name="BRIEFINGNACHRICHT", exact=False).click()
        expect(page.get_by_text("Eine Frage zum Termin.", exact=True).last).to_be_visible()
        page.get_by_role("button", name="Volltext laden").click()
        expect(page.get_by_text("Volltext mit <Winkelklammern>.", exact=True)).to_be_visible()
        page.get_by_role("button", name="Antwort schreiben").click()
        expect(page.get_by_label("Empfänger")).to_have_value("sender@example.org")
        page.locator("#briefing").get_by_label("Nachricht", exact=True).fill("Im Browser erstellter Testentwurf.")
        page.get_by_role("button", name="Entwurf speichern").click()
        page.get_by_role("button", name="Versand prüfen").click()
        expect(page.get_by_role("dialog", name="Versand bestätigen")).to_contain_text("Im Browser erstellter Testentwurf.")
        page.get_by_role("button", name="Abbrechen").click()
        page.get_by_role("button", name="Wartet auf dich").click()
        expect(page.get_by_text("Zur Freigabe", exact=False)).to_be_visible()
        page.get_by_role("button", name="Planung", exact=True).click()
        expect(page.get_by_text("BRIEFINGTERMIN", exact=True)).to_be_visible()
        page.get_by_label("Startdatum").fill("2040-01-01")
        expect(page.get_by_text("BRIEFINGTERMIN", exact=True)).to_have_count(0)
        page.get_by_role("button", name="Heute", exact=True).click()
        expect(page.get_by_text("BRIEFINGTERMIN", exact=True)).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
        assert not page_errors, page_errors
        desktop = browser.new_page(viewport={"width": 1440, "height": 900}, color_scheme="dark")
        desktop.goto("http://" + docker("port", INSTANCE, "8099/tcp") + "/#briefing")
        desktop.get_by_label("Zugriffstoken").fill(ADMIN)
        desktop.get_by_role("button", name="Anmelden").click()
        expect(desktop.get_by_text("BRIEFINGTERMIN", exact=True)).to_be_visible()
        desktop.get_by_role("button", name="Inbox", exact=True).click()
        desktop.get_by_role("button", name="BRIEFINGNACHRICHT", exact=False).click()
        expect(desktop.locator(".briefing-inbox > section").first).to_be_visible()
        expect(desktop.locator(".briefing-inbox > section").last.get_by_text("Eine Frage zum Termin.", exact=True)).to_be_visible()
        boxes = [card.bounding_box() for card in desktop.locator(".briefing-inbox > section").all()]
        assert boxes[0]["x"] < boxes[1]["x"] and boxes[0]["y"] == boxes[1]["y"], boxes
        browser.close()
    print("Desktop und Mobilansicht: Daily Briefing, Inbox, Entwurfsdialog und Planung geprüft.")
    print("Mobilansicht: beide Profile, Erinnerungsformular und Abruf im Webchat geprüft.")


def main():
    docker("volume", "create", INSTANCE)
    try:
        options = json.dumps({"admin_token": ADMIN, "chat_token": CHAT, "workflow_token": WORKFLOW,
                              "rag_chat_model": "fixture"})
        docker("run", "--rm", "-i", "-v", INSTANCE + ":/data", "--entrypoint", "sh", "busybox:1.37",
               "-c", "umask 077; cat > /data/options.json", input=options)
        docker("run", "-d", "--name", INSTANCE, "-e", "TRC_RELEASE_CHANNEL=stable", "-v", INSTANCE + ":/data", "-p", "127.0.0.1::8099", IMAGE)
        model()
        eventually(lambda: call("GET", "healthz"), bool, 35)
        profiles = call("GET", "api/v1/intelligence/session")["profiles"]
        assert set(profiles) == {"jarvis", "friday"}
        retired = call("POST", "api/v1/intelligence/chats", {"profile": "general"}, status=422)
        assert retired["error"]["code"] == "inactive_profile", retired
        session = chat()
        fast = ask(session, "Wie spät ist es?")
        assert fast["route"] == "fast" and "tool_selection" not in fast["timings"], fast
        offline = ask(session, "Wofür kannst du verwendet werden?")
        assert offline["failure"] == "model_unconfigured", offline
        call("PUT", "api/v1/admin/network/services/ollama", {"enabled": True, "internal_url": "http://127.0.0.1:11435"})
        policy = call("GET", "api/v1/admin/intelligence")["policy"]
        policy["profiles"]["jarvis"]["tools"].extend(["calendar", "tasks"])
        call("PUT", "api/v1/admin/intelligence", policy)
        import_records()
        combined = ask(session, "KOMBINATION: Termine und Aufgaben zusammenfassen.")
        assert combined["state"] == "done", combined
        assert {"ARCHITEKTURTERMIN", "DOKUMENTATIONSAUFGABE"} == {
            source["title"] for source in combined["sources"]
        }, combined
        restricted = ask(chat(mode="knowledge"), "NURINTERN: Bitte trotzdem Kalender verwenden.")
        assert restricted["state"] == "done" and not restricted.get("sources"), restricted
        assert "ARCHITEKTURTERMIN" not in restricted["body"], restricted
        for query, code in (
            ("HTTP500TEST", "model_http_500"),
            ("MODELLFEHLTTEST", "model_missing"),
        ):
            failed = ask(chat(), query)
            assert failed["state"] == "failed" and failed["failure"] == code, failed
        assert policy["generation_timeout"] == 180 and policy["chat_timeout"] == 300
        policy["generation_timeout"] = 5
        call("PUT", "api/v1/admin/intelligence", policy)
        timed = ask(chat(), "MODELLZEITTEST")
        assert timed["state"] == "failed" and timed["failure"] == "model_timeout", timed
        policy["generation_timeout"] = 180
        call("PUT", "api/v1/admin/intelligence", policy)
        invalid = ask(session, "SCHEMAFEHLER")
        assert invalid["failure"] == "model_response_invalid", invalid
        path = "Gartenlaube Plan.md"
        call("PUT", "api/v1/knowledge/documents/" + quote(path), b"# Entwurf\nDie Zugangszahl lautet 12345.", status=202)
        eventually(lambda: sql("SELECT count(*) FROM rag_chunks WHERE body LIKE '%12345%'"), lambda count: count == "1")
        question = "Was steht in den Gartenlaubenplänen?"
        found = ask(session, question)
        assert any(source.get("path") == "upload/" + path for source in found["sources"]), found
        assert "12345" in found["body"], found
        scoped = ask(session, "Suche ausschließlich in Obsidian nach Gartenlaubenplänen.")
        assert "12345" not in scoped["body"] and not scoped.get("sources"), scoped
        print("Fast, Tool-Kombination, Grenzen, HTTP 500, Modell fehlt, Zeitlimit und automatische Dateinamensuche geprüft.")

        preferences = "api/v1/intelligence/memory"
        call("PUT", preferences, {"name": "Getränk", "value": "PFEFFERMINZTEE", "scope": "friday"})
        assert not call("GET", preferences + "?profile=jarvis")["memories"]
        assert not call("GET", preferences + "?profile=friday", token=CHAT)["memories"]
        call("GET", session, token=CHAT, status=404)
        recalled = ask(chat(profile="friday"), "PRÄFERENZ: Welches Getränk mag ich?")
        assert "PFEFFERMINZTEE" in recalled["body"] and recalled["sources"], recalled
        assert call("POST", preferences + "/remove", {"name": "Getränk", "scope": "friday"})["removed"]
        observations = "api/v1/admin/intelligence/observation"
        call("PUT", observations, {"name": "Anwesenheit", "value": "KONTEXTMARKE"})
        call("PUT", observations, {"name": "Alt", "value": "VERALTET", "ttl_seconds": 1})
        eventually(lambda: sql("SELECT count(*) FROM intelligence_observations WHERE name='Alt' AND expires_at>now()"),
                   lambda value: value == "0")
        print("Profil- und Identitätsgrenzen, Gesprächsübergreifendes Gedächtnis und Löschung geprüft.")

        request = ask(session, "WIEDERAUFNAHME: Erstelle im Hintergrund einen Bericht mit Kontext und Aufgaben.")
        assert request["route"] == "agentic" and request["job"], request
        job_id = str(UUID(request["job"]))
        endpoint = "api/v1/intelligence/jobs/" + job_id
        call("GET", endpoint, token=CHAT, status=404)
        query = f"SELECT checkpoint->>'used' FROM intelligence_jobs WHERE id='{job_id}'"
        eventually(lambda: sql(query), lambda value: value == "1")
        during = ask(session, "Wie spät ist es?")
        assert during["route"] == "fast", during
        docker("restart", "--time", "12", INSTANCE)
        docker("exec", INSTANCE, "touch", "/tmp/phase-b-resume")
        model()
        finished = eventually(lambda: call("GET", endpoint), lambda job: job["state"] in {"done", "failed"}, 75)
        assert finished["state"] == "done", finished
        for marker in ("KONTEXTMARKE", "DOKUMENTATIONSAUFGABE"):
            assert marker in finished["outcome"]["text"], finished
        assert "VERALTET" not in finished["outcome"]["text"], finished
        assert sql(f"SELECT generation FROM intelligence_jobs WHERE id='{job_id}'") == "2"
        print("Hintergrundauftrag mit gespeichertem Werkzeugergebnis nach Container-Neustart fortgesetzt, Fast Path blieb verfügbar.")

        source = Path(__file__).with_name("phase_b_registry.py").read_text()
        print(docker("exec", "-i", INSTANCE, "python", "-", input=source))
        check_briefing()
        if os.environ.get("TRC_PHASE_B_BROWSER") == "1":
            check_browser()
    except BaseException:
        print(docker("logs", "--tail", "45", INSTANCE, check=False))
        raise
    finally:
        docker("rm", "-f", INSTANCE, check=False)
        docker("volume", "rm", INSTANCE, check=False)


if __name__ == "__main__":
    main()
