"""DEV-release profile contract: TAU is the only selectable assistant."""
import json
import os
import subprocess
from time import monotonic, sleep
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from uuid import uuid4

ADMIN = "tau_dev_test_0000000000000000000000"
INSTANCE = "trc-tau-contract-" + uuid4().hex[:12]
IMAGE = os.environ.get("TRC_PHASE_B_IMAGE", "trc-ai:0.7.0")


def docker(*args, input=None, check=True):
    return subprocess.run(("docker", *args), input=input, text=True, capture_output=True,
                          check=check).stdout.strip()


def call(method, route, data=None, status=200):
    headers = {"Authorization": f"Bearer {ADMIN}"}
    body = None
    if data is not None:
        headers["Content-Type"] = "application/json"
        body = json.dumps(data).encode()
    request = Request(f"http://{docker('port', INSTANCE, '8099/tcp')}/{route}", body,
                      headers=headers, method=method)
    try:
        response = urlopen(request, timeout=5)
    except HTTPError as exc:
        response = exc
    with response:
        result = json.load(response)
        assert response.status == status, (route, response.status, result)
        return result


def sql(query):
    return docker("exec", "-u", "trc", INSTANCE, "psql", "-At", "-h", "/run/postgresql", "trc", "-c", query)


def main():
    docker("volume", "create", INSTANCE)
    try:
        options = json.dumps({"admin_token": ADMIN, "chat_token": "tau_chat_test_000000000000000000000",
                              "workflow_token": "tau_workflow_test_000000000000000000"})
        docker("run", "--rm", "-i", "-v", INSTANCE + ":/data", "--entrypoint", "sh", "busybox:1.37",
               "-c", "umask 077; cat > /data/options.json", input=options)
        docker("run", "-d", "--name", INSTANCE, "-e", "TRC_RELEASE_CHANNEL=dev", "-v", INSTANCE + ":/data",
               "-p", "127.0.0.1::8099", IMAGE)
        deadline = monotonic() + 40
        while monotonic() < deadline:
            try:
                if call("GET", "healthz"):
                    break
            except (URLError, ConnectionError):
                sleep(.25)
        else:
            raise AssertionError("DEV add-on did not become ready")

        profiles = call("GET", "api/v1/intelligence/session")["profiles"]
        assert set(profiles) == {"tau"}, profiles
        assert profiles["tau"]["name"] == "TAU"
        for inactive in ("jarvis", "friday"):
            result = call("POST", "api/v1/intelligence/chats", {"profile": inactive}, status=422)
            assert result["error"]["code"] == "inactive_profile", result
        created = call("POST", "api/v1/intelligence/chats", {}, status=201)
        assert created["profile"] == "tau", created
        explicit = call("POST", "api/v1/intelligence/chats", {"profile": "tau"}, status=201)
        assert explicit["profile"] == "tau", explicit
        assert set(call("GET", "api/v1/admin/intelligence")["policy"]["profiles"]) == {"tau"}
        memory = "api/v1/intelligence/memory"
        call("PUT", memory, {"name": "TAU-Test", "value": "bleibt gespeichert", "scope": "tau"})
        rejected_memory = call("PUT", memory, {"name": "Altprofil-Test", "value": "nicht schreiben",
                                                "scope": "friday"}, status=422)
        assert rejected_memory["error"]["code"] == "inactive_memory_scope", rejected_memory
        granted = call("POST", "api/v1/admin/tau/knowledge", {
            "category":"kultur","title":"Reward-Test","content":"Dauerhaft gespeicherter Testinhalt.",
        }, status=201)
        memory_id = granted["id"]
        assert call("GET", "api/v1/admin/tau/state")["memory_count"] == 1
        found = call("GET", "api/v1/admin/tau/knowledge?query=Reward-Test&category=kultur")["entries"]
        assert any(row["id"] == memory_id for row in found), found
        toggled = call("PUT", "api/v1/admin/tau/control", {"paused":True,"dream_enabled":True})
        assert toggled["autonomy_paused"] and toggled["dream_enabled"], toggled
        stream_url = f"http://{docker('port', INSTANCE, '8099/tcp')}/api/v1/admin/tau/events/stream"
        stream_request = Request(stream_url, headers={"Authorization": f"Bearer {ADMIN}"})
        with urlopen(stream_request, timeout=5) as stream:
            assert stream.headers.get_content_type() == "text/event-stream"
            assert stream.readline().decode().strip() == "event: snapshot"
            snapshot = json.loads(stream.readline().decode().removeprefix("data: "))
            assert snapshot["visual_state"] in {"receive", "standby"} and snapshot["cursor"] > 0, snapshot
            assert "Dauerhaft gespeicherter Testinhalt." not in json.dumps(snapshot)
            assert call("POST", "api/v1/admin/tau/reward", {"confirmed":True})["recorded"]
            for _ in range(20):
                line = stream.readline().decode().strip()
                if line.startswith("data: "):
                    event = json.loads(line.removeprefix("data: "))
                    if event.get("event_type") == "admin_reward":
                        assert event["visual_state"] == "reward", event
                        break
            else:
                raise AssertionError("Live reward event did not arrive")
            # A permanent visual stream must not block the exclusive backup gate.
            job = call("POST", "api/v1/admin/backup/create", {"areas":["preferences"]}, status=202)
            deadline = monotonic() + 20
            while monotonic() < deadline:
                state = call("GET", "api/v1/admin/backup/jobs/" + job["job"])
                if state["state"] not in {"queued", "running"}:
                    break
                sleep(.1)
            assert state["state"] == "done", state
        session_id = str(uuid4())
        assert call("POST", "api/v1/admin/tau/presentation", {"session_id":session_id,"state":"loss"})["started"]
        deletion = {
            "memory_id":memory_id,"request_id":str(uuid4()),"reason":"Automatisierter Löschtest","confirmed":True,
        }
        deleted = call("POST", "api/v1/admin/tau/knowledge/delete", deletion)
        assert deleted == {"deleted":True,"verified":True}, deleted
        assert call("POST", "api/v1/admin/tau/knowledge/delete", deletion) == deleted
        assert call("POST", "api/v1/admin/tau/presentation", {"session_id":session_id,"state":"recovery"})["started"]
        assert call("GET", "api/v1/admin/tau/state")["memory_count"] == 0
        assert not call("GET", "api/v1/admin/tau/knowledge?query=Reward-Test")["entries"]
        assert sql(f"SELECT count(*) FROM tau_reward_memory WHERE id='{memory_id}'") == "0"
        assert sql(f"SELECT count(*) FROM tau_reward_tombstones WHERE memory_id='{memory_id}'") == "1"
        protected = call("GET", "api/v1/intelligence/memory?profile=tau")["memories"]
        assert any(item["name"] == "TAU-Test" for item in protected), protected
        events = call("GET", "api/v1/admin/tau/events?limit=30")["events"]
        assert any(row["event_type"] == "knowledge_granted" for row in events), events
        assert sum(row["event_type"] == "knowledge_deleted" for row in events) == 1, events
        sql("UPDATE tau_presentation SET updated_at=now()-interval '31 seconds' WHERE singleton=true")
        with urlopen(stream_request, timeout=5) as stream:
            assert stream.readline().decode().strip() == "event: snapshot"
            expired = json.loads(stream.readline().decode().removeprefix("data: "))
            assert expired["visual_state"] == "standby", expired
        print("DEV API: einziges Profil TAU, keine JARVIS/FRIDAY-Erstellung, neuer Chat standardmäßig TAU.")

        if os.environ.get("TRC_DEV_TAU_BROWSER") == "1":
            from playwright.sync_api import expect, sync_playwright
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(executable_path=os.environ.get("TRC_TEST_CHROMIUM"))
                for viewport, mobile in (({"width": 1440, "height": 900}, False),
                                         ({"width": 390, "height": 844}, True)):
                    # The previous viewport grants real knowledge at the end.
                    # Expire that transient presentation before checking idle UI.
                    sql("UPDATE tau_presentation SET updated_at=now()-interval '31 seconds' WHERE singleton=true")
                    page = browser.new_page(viewport=viewport, is_mobile=mobile, has_touch=mobile)
                    errors = []
                    page.on("pageerror", lambda error: errors.append(str(error)))
                    page.goto(f"http://{docker('port', INSTANCE, '8099/tcp')}")
                    page.get_by_label("Zugriffstoken").fill(ADMIN)
                    page.get_by_role("button", name="Anmelden").click()
                    expect(page.get_by_text("Wobei kann ich helfen?", exact=True)).to_be_visible()
                    expect(page.locator("#app-bar")).to_be_visible()
                    expect(page.locator("#sidebar-toggle")).to_be_visible()
                    expect(page.locator("#chat")).to_be_visible()
                    if mobile:
                        expect(page.locator("#tau-sidebar-open")).to_be_hidden()
                    else:
                        expect(page.locator("#tau-sidebar-open")).to_be_visible()
                    expect(page.locator("#mobile-page-nav")).to_have_count(0)
                    if mobile:
                        page.locator("#sidebar-toggle").click()
                    tau_entry = page.locator("#tau-sidebar-open")
                    expect(tau_entry).to_be_visible()
                    expect(page.locator("#app-bar a[href='#tau-view']")).to_have_count(0)
                    tau_box = tau_entry.bounding_box()
                    search_box = page.locator(".history-toolbar").bounding_box()
                    assert tau_box["height"] >= 40 and tau_box["y"] + tau_box["height"] <= search_box["y"], (tau_box, search_box)
                    tau_entry.click()
                    expect(page.locator("#tau-view")).to_be_visible()
                    expect(page.locator("#chat")).to_be_hidden()
                    expect(page.locator("#tau-stage-visual .tau-geometry")).to_be_visible()
                    expect(page.locator("#tau-stage-visual .tau-outer")).to_be_visible()
                    expect(page.locator("#tau-view-status")).to_have_text("TAU · Bereit")
                    screenshot_dir = os.environ.get("TRC_TEST_SCREENSHOTS")
                    if screenshot_dir:
                        os.makedirs(screenshot_dir, exist_ok=True)
                        page.screenshot(path=os.path.join(screenshot_dir, f"tau-standalone-{viewport['width']}.png"))
                    page.locator("#back-to-chat").click()
                    expect(page.locator("#chat")).to_be_visible()
                    expect(page.locator("#tau-presence")).to_have_count(0)
                    expect(page.locator("#assistant-emblem")).to_be_hidden()
                    # The normal chat keeps TAU's identity as a compact
                    # assistant avatar aligned beside the reply.
                    page.evaluate("""() => {
                      const bubble = document.createElement('article');
                      bubble.className = 'bubble assistant tau-message';
                      bubble.id = 'tau-layout-test-bubble';
                      const avatar = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
                      avatar.classList.add('tau-message-avatar');
                      avatar.setAttribute('viewBox', '0 0 24 24');
                      const use = document.createElementNS('http://www.w3.org/2000/svg', 'use');
                      use.setAttribute('href', '#i-tau'); avatar.append(use);
                      const content = document.createElement('div'); content.className = 'bubble-content';
                      content.textContent = 'Hier ist meine Antwort.';
                      bubble.append(avatar, content);
                      document.querySelector('#chat-messages').append(bubble);
                    }""")
                    assert page.locator("#tau-layout-test-bubble").evaluate("el => getComputedStyle(el).display") == "grid"
                    avatar_box = page.locator("#tau-layout-test-bubble .tau-message-avatar").bounding_box()
                    bubble_box = page.locator("#tau-layout-test-bubble").bounding_box()
                    content_box = page.locator("#tau-layout-test-bubble .bubble-content").bounding_box()
                    assert avatar_box["x"] < content_box["x"] and avatar_box["width"] < 25, (avatar_box, content_box)
                    screenshot_dir = os.environ.get("TRC_TEST_SCREENSHOTS")
                    if screenshot_dir:
                        os.makedirs(screenshot_dir, exist_ok=True)
                        page.screenshot(path=os.path.join(screenshot_dir, f"tau-chat-avatar-{viewport['width']}.png"))
                    page.locator("#tau-layout-test-bubble").evaluate("el => el.remove()")
                    page.locator("#chat-empty").evaluate("el => el.hidden = false")
                    expect(page.locator("#chat-profile")).to_be_hidden()
                    expect(page.locator("#chat-profile-fixed")).to_have_count(0)
                    expect(page.locator("[data-chat-choice='tau']")).to_be_hidden()
                    expect(page.locator("[data-chat-choice='friday']")).to_be_hidden()
                    if mobile:
                        expect(page.get_by_role("button", name="Allgemeines Wissen")).to_be_visible()
                        expect(page.get_by_role("button", name="Internes Wissen")).to_be_visible()
                        expect(page.locator("#mobile-profile-label")).to_have_count(0)
                    else:
                        expect(page.locator("#chat-mode")).to_be_visible()
                        expect(page.locator("#chat-mode option")).to_have_text(["Alle", "Nur internes Wissen"])
                    if mobile:
                        page.locator("#sidebar-toggle").click()
                    page.locator("#administration > summary").click()
                    page.get_by_role("link", name="TAU Steuerung").click()
                    expect(page.locator("#tau-title")).to_be_visible()
                    expect(page.get_by_role("heading", name="Wissen gewähren")).to_be_visible()
                    expect(page.get_by_role("heading", name="Belohnungswissen")).to_be_visible()
                    expect(page.get_by_role("heading", name="Betriebsmodi")).to_be_visible()
                    expect(page.get_by_text("keinen Strafpunkte-Modus", exact=False)).to_be_visible()
                    expect(page.get_by_text("TAU Remote Fernbedienung", exact=False)).to_be_visible()
                    test_title = f"Browser-Steuerungstest-{viewport['width']}"
                    page.locator("#tau-entry-title").fill(test_title)
                    page.locator("#tau-content").fill("Eintrag aus der TAU-Verwaltung.")
                    page.get_by_role("button", name="Eintrag speichern").click()
                    expect(page.get_by_text("Belohnungswissen gespeichert", exact=False)).to_be_visible()
                    expect(page.locator("#tau-knowledge-list").get_by_text(test_title, exact=False)).to_be_visible()
                    assert not errors, errors
                    page.close()
                browser.close()
            print("DEV UI: TAU-Geometrie sichtbar, kein Profilwechsel auf Desktop und Mobilgerät.")
    except BaseException:
        print(docker("logs", "--tail", "45", INSTANCE, check=False))
        raise
    finally:
        docker("rm", "-f", INSTANCE, check=False)
        docker("volume", "rm", INSTANCE, check=False)


if __name__ == "__main__":
    main()
