"""Portable backup acceptance using the built app, real PostgreSQL and Chromium."""
from datetime import UTC, datetime
import json
import os
from pathlib import Path
import subprocess
from time import monotonic, sleep
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from uuid import uuid4

ADMIN = "backup_admin_fixture_0000000000000000000"
WORKFLOW = "backup_workflow_fixture_000000000000000"
PASS = "local-backup-password"
BASE = "api/v1/admin/backup"
NAME = "trc-backup-" + uuid4().hex[:12]
IMAGE = os.environ.get("TRC_BACKUP_IMAGE", "trc-ai:0.7.0")


def docker(*args, input=None, check=True):
    result = subprocess.run(("docker", *args), input=input, text=True, capture_output=True)
    if check and result.returncode:
        raise AssertionError((args[:2], result.returncode, result.stderr[-4000:]))
    return result.stdout.strip()


def request(method, path, value=None, *, status=200, token=ADMIN, binary=False):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    if isinstance(value, bytes):
        headers["Content-Type"] = "application/octet-stream"
    elif value is not None:
        headers["Content-Type"] = "application/json"
        value = json.dumps(value).encode()
    if path.startswith("api/v1/workflow/records/") and method == "POST":
        headers["Idempotency-Key"] = str(uuid4())
    try:
        response = urlopen(Request(URL + path, value, headers, method=method), timeout=12)
    except HTTPError as exc:
        response = exc
    with response:
        payload = response.read() if binary else json.load(response)
        assert response.status == status, (path, response.status, payload)
        return payload


def wait(fn, predicate=bool, seconds=100):
    deadline = monotonic() + seconds
    while monotonic() < deadline:
        try:
            value = fn()
            if predicate(value):
                return value
        except (URLError, ConnectionError):
            pass
        sleep(.2)
    raise AssertionError("Vorgang hat das Zeitlimit erreicht.")


def job(path, value, expected="done"):
    result = request("POST", BASE + path, value, status=202)
    current = wait(lambda: request("GET", BASE + "/jobs/" + result["job"]),
                   lambda value: value["state"] not in {"queued", "running"})
    assert current["state"] == expected, current
    return current.get("result") if expected == "done" else current["message"]


def download(key):
    ticket = request("POST", f"{BASE}/archives/{key}/ticket")["ticket"]
    result = request("GET", f"{BASE}/download/{ticket}", token="", binary=True)
    request("GET", f"{BASE}/download/{ticket}", status=422, token="")
    return result


def sql(query):
    return docker("exec", "-u", "trc", NAME, "psql", "-Aqt", "-h", "/run/postgresql", "trc", "-c", query)


def rollback(route, key):
    prefs = "api/v1/admin/preferences"
    request("PUT", prefs, {"refresh_seconds": 65})
    original = request("GET", "api/v1/admin/network")["services"]
    plan = job(route + "/prepare", {"password":PASS, "safety_password":PASS, "areas":["preferences","integrations"]})
    script = f"""
from pathlib import Path
import os
from unittest.mock import patch
from trc import network
from trc.backup import gate, service
original = os.replace
def fail(source, target):
    if Path(target) == network.STATE and "staged" in Path(source).parts:
        raise OSError("fixture: restore write failed")
    return original(source, target)
with gate.lock(exclusive=True, wait=True), patch("os.replace", fail):
    try:
        service.restore({key!r}, {PASS!r}, {PASS!r}, {plan["code"]!r}, "token:admin")
    except OSError:
        pass
    else:
        raise AssertionError("restore failure was not raised")
assert not (gate.ROOT / gate.JOURNAL).exists()
"""
    docker("exec", "-i", "-u", "trc", NAME, "python", "-", input=script)
    assert request("GET", prefs)["values"]["refresh_seconds"] == 65
    assert request("GET", "api/v1/admin/network")["services"] == original


def restart_during_backup():
    script = """from pathlib import Path
from time import sleep
from trc.backup import gate
with gate.lock(wait=True):
    Path("/tmp/backup-test-gate").touch()
    sleep(120)
"""
    docker("exec", "-d", "-u", "trc", NAME, "python", "-c", script)
    wait(lambda: docker("exec", NAME, "sh", "-c", "test -e /tmp/backup-test-gate && printf ready", check=False))
    result = request("POST", BASE + "/create", {"areas":["preferences"]}, status=202)
    address = BASE + "/jobs/" + result["job"]
    assert request("GET", address)["state"] == "queued"
    docker("restart", "--time", "8", NAME)
    wait(lambda: request("GET", "healthz"))
    assert request("GET", address)["state"] == "interrupted"


def scheduled_backup():
    request("PUT", BASE + "/schedule", {"schedule":{"enabled":True, "frequency":"interval", "interval_hours":1,
                                                     "max_backups":1, "areas":["preferences"]}})
    script = """from trc.backup import gate, schedule, service
with gate.lock(exclusive=True, wait=True):
    for _ in range(2):
        config = service.schedule_view()
        config["last_run"] = "2024-01-01T00:00:00+00:00"
        service.atomic_json(gate.ROOT / service.SCHEDULE, config)
        assert schedule.run_due()
    assert len([item for item in service.list_archives() if item["kind"] == "automatic"]) == 1
"""
    docker("exec", "-i", "-u", "trc", NAME, "python", "-", input=script)
    request("PUT", BASE + "/schedule", {"schedule":{"enabled":False}})


def stable_import(filename):
    upload = request("POST", BASE + "/upload", Path(filename).read_bytes(), status=201)
    path = "/archives/" + upload["id"]
    data = job(path + "/inspect", {"password":PASS})
    assert data["channel"] == "stable" and data["schema"]["sqlite"] == 2, data
    plan = job(path + "/prepare", {"password":PASS, "safety_password":PASS, "areas":data["areas"]})
    assert plan["cross"] is True
    job(path + "/restore", {"password":PASS, "safety_password":PASS, "code":plan["code"]})
    assert sql("SELECT count(*) FROM workflow_records WHERE external_id='market-probe'") == "1"
    chats = request("GET", "api/v1/intelligence/chats")["chats"]
    assert len(chats) == 1, chats
    print("Stable 0.8.0 → DEV 0.3.0: Chats und historische Marktdaten aus tatsächlichem Stable-Archiv übernommen.")



def browser():
    from playwright.sync_api import expect, sync_playwright
    with sync_playwright() as pw:
        client = pw.chromium.launch(executable_path=os.environ.get("TRC_TEST_CHROMIUM"))
        for size in ({"width": 1440, "height": 900}, {"width": 390, "height": 844}):
            page = client.new_page(viewport=size, color_scheme="dark" if size["width"] < 500 else "light")
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(URL + "#backup")
            page.get_by_label("Zugriffstoken").fill(ADMIN)
            page.get_by_role("button", name="Anmelden").click()
            expect(page.get_by_role("heading", name="Backup & Wiederherstellung")).to_be_visible()
            expect(page.get_by_role("button", name="Backup hochladen")).to_be_visible()
            page.get_by_role("button", name="Backup erstellen").click()
            expect(page.locator("#backup-notice")).to_contain_text("Passwort")
            page.get_by_label("Backup-Passwort", exact=True).fill(PASS)
            page.get_by_role("button", name="Backup erstellen").click()
            expect(page.locator("#backup-notice")).to_have_text("Backup erstellt.", timeout=15000)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            assert not errors, errors
            page.close()
        client.close()


def main():
    global URL
    try:
        docker("volume", "create", NAME)
        docker("run", "--rm", "-i", "-v", NAME + ":/data", "--entrypoint", "sh", "busybox:1.37",
               "-c", "umask 077; cat > /data/options.json", input=json.dumps({
                   "admin_token": ADMIN, "workflow_token": WORKFLOW, "rag_chat_model": "local-model",
               }))
        docker("run", "-d", "--name", NAME, "-v", NAME + ":/data", "-p", "127.0.0.1::8099", *[arg for key in ("TRC_RELEASE_CHANNEL","TRC_RELEASE_VERSION") if os.environ.get(key) for arg in ("-e", key)], IMAGE)
        URL = "http://" + docker("port", NAME, "8099/tcp") + "/"
        wait(lambda: request("GET", "healthz"))
        request("GET", BASE, status=401, token=WORKFLOW)
        catalog = request("GET", BASE)
        assert not catalog["schedule"]["enabled"]
        if filename := os.environ.get("TRC_BACKUP_IMPORT"):
            stable_import(filename)
            return
        prefs = "api/v1/admin/preferences"
        request("PUT", prefs, {"refresh_seconds": 55})
        cfg = {"enabled": True, "internal_url": "http://127.0.0.1:36598", "auth_mode": "bearer",
               "secret": "fixture-secret-only"}
        request("PUT", "api/v1/admin/network/services/ollama", cfg)
        safe = job("/create", {"areas":["preferences","integrations","supervisor"], "password":PASS, "secrets":True})
        raw = download(safe["id"])
        assert raw.startswith(b"TRCBAK01") and b"fixture-secret-only" not in raw and ADMIN.encode() not in raw
        upload = request("POST", BASE + "/upload", raw, status=201)
        route = f"/archives/{upload['id']}"
        assert "Passwort" in job(route + "/inspect", {"password":"wrong-backup-password"}, "failed")
        broken = request("POST", BASE + "/upload", raw[:-14], status=201)
        job(f"/archives/{broken['id']}/inspect", {"password":PASS}, "failed")
        shown = job(route + "/inspect", {"password":PASS})
        assert shown["areas"] == ["preferences", "integrations", "supervisor"], shown
        request("PUT", prefs, {"refresh_seconds": 70})
        request("PUT", "api/v1/admin/network/services/ollama", {**cfg, "internal_url":"http://127.0.0.1:36599"})
        plan = job(route + "/prepare", {"password":PASS, "safety_password":PASS, "areas":["preferences"]})
        assert plan["safety"] and request("GET", prefs)["values"]["refresh_seconds"] == 70
        job(route + "/restore", {"password":PASS, "safety_password":PASS, "code":plan["code"]})
        assert request("GET", prefs)["values"]["refresh_seconds"] == 55
        sources = request("GET", "api/v1/admin/network")["services"]
        assert any("36599" in str(row) for row in sources), sources
        reference = request("POST", "api/v1/intelligence/chats", {"profile":"jarvis", "mode":"auto"}, status=201)
        now = datetime.now(UTC).isoformat()
        request("POST", "api/v1/workflow/records/market-prices", {"source":"backup-fixture", "records":[
            {"external_id":"market-probe", "observed_at":now, "payload":{"symbol":"BTC", "price":60000}}
        ]}, token=WORKFLOW)
        full = job("/create", {"areas":catalog["presets"]["full"], "password":PASS})
        path = "/archives/" + full["id"]
        if filename := os.environ.get("TRC_BACKUP_EXPORT"):
            Path(filename).write_bytes(download(full["id"]))
        info = job(path + "/inspect", {"password":PASS})
        assert info["counts"]["chats"] == 1 and info["counts"]["workflow_records"] == 1, info
        sql("DELETE FROM workflow_records WHERE external_id='market-probe'")
        plan = job(path + "/prepare", {"password":PASS, "safety_password":PASS, "areas":info["areas"]})
        job(path + "/restore", {"password":PASS, "safety_password":PASS, "code":plan["code"]})
        assert request("GET", "api/v1/intelligence/chats/" + reference["id"])["chat"]["id"] == reference["id"]
        assert sql("SELECT count(*) FROM workflow_records WHERE external_id='market-probe'") == "1"
        request("DELETE", BASE + "/archives/" + broken["id"])
        if os.environ.get("TRC_BACKUP_EXTENDED") == "1":
            rollback(route, upload["id"])
            restart_during_backup()
            scheduled_backup()
        if os.environ.get("TRC_BACKUP_BROWSER") == "1":
            browser()
        print("Backup: Rollen, Verschlüsselung, Prüfen, Downloads, selektiver und vollständiger Restore geprüft.")
    except BaseException:
        print(docker("logs", "--tail", "55", NAME, check=False))
        raise
    finally:
        docker("rm", "-f", NAME, check=False)
        docker("volume", "rm", NAME, check=False)


if __name__ == "__main__":
    main()
