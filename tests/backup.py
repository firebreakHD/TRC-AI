"""Portable backup acceptance using the built app, real PostgreSQL and Chromium."""
from datetime import UTC, datetime
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
from time import monotonic, sleep
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from uuid import uuid4
from zipfile import ZipFile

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


def reward_restore():
    memory = "api/v1/admin/tau/knowledge"
    request("PUT", "api/v1/intelligence/memory", {"name":"Backup-Protected", "value":"behalten", "scope":"tau"})
    granted = request("POST", memory, {"category":"test", "title":"Backup-Reward", "content":"Nur löschbares Testwissen."}, status=201)
    identity = granted["id"]
    request("POST", "api/v1/admin/tau/presentation", {"session_id":str(uuid4()), "state":"loss"})
    before = job("/create", {"areas":["agent"], "password":PASS})
    request("POST", memory + "/delete", {"memory_id":identity, "request_id":str(uuid4()), "confirmed":True, "reason":"Backup-Löschtest"})

    def restore(key):
        route = "/archives/" + key
        plan = job(route + "/prepare", {"password":PASS,"safety_password":PASS,"areas":["agent"]})
        job(route + "/restore", {"password":PASS,"safety_password":PASS,"code":plan["code"]})

    restore(before["id"])
    assert sql(f"SELECT count(*) FROM tau_reward_memory WHERE id='{identity}'") == "0"
    assert sql(f"SELECT count(*) FROM tau_reward_tombstones WHERE memory_id='{identity}'") == "1"
    assert sql("SELECT visual_state||':'||coalesce(session_id::text,'none') FROM tau_presentation WHERE singleton") == "standby:none"
    assert any(row["name"] == "Backup-Protected" for row in request("GET", "api/v1/intelligence/memory?profile=tau")["memories"])

    # A fresh target must import the ledger from the archive as well as retain
    # newer local deletions. Otherwise another old restore could resurrect data.
    after = job("/create", {"areas":["agent"],"password":PASS})
    sql("DELETE FROM tau_reward_tombstones")
    sql("SELECT setval('tau_events_id_seq',1,false)")
    restore(after["id"])
    request("POST", "api/v1/admin/tau/reward", {"confirmed":True})
    assert sql(f"SELECT count(*) FROM tau_reward_tombstones WHERE memory_id='{identity}'") == "1"
    restore(before["id"])
    assert sql(f"SELECT count(*) FROM tau_reward_memory WHERE id='{identity}'") == "0"

    # Validate genuine pre-presentation/pre-autonomy archive layouts without
    # treating tables introduced later as missing/corrupted payloads.
    script = """
from trc.backup import data
for cutoff in ('008_tau_presentation.sql','006_autonomy.sql'):
    migrations = data.expected_migrations()
    for name in list(migrations):
        if name >= cutoff:
            del migrations[name]
    manifest = {'areas':['agent'],'secrets':False,'encrypted':True,
                'schema':{'postgres_migrations':migrations},'entries':{},'counts':{}}
    tables = data.manifest_pg_tables(manifest,['agent'])
    manifest['entries'] = {'pg/' + table + '.csv':{} for table in tables}
    manifest['counts'] = {table:0 for table in tables}
    data.expected_members(manifest)
    assert 'tau_presentation' not in tables
    if cutoff == '006_autonomy.sql':
        assert not any(table.startswith('tau_') for table in tables)
print('legacy archive table layouts accepted')
"""
    assert "accepted" in docker("exec", "-i", "-u", "trc", NAME, "python", "-", input=script)
    print("Reward-Restore: lokale und archivierte Löschbelege erhalten, alte Inhalte nicht reaktiviert, Haltegeste beendet, geschützte Erinnerung erhalten.")


def incompatible_backup():
    source = job("/create", {"areas":["preferences"]})
    raw = download(source["id"])
    prepared = BytesIO()
    with ZipFile(BytesIO(raw)) as original, ZipFile(prepared, "w") as archive:
        for name in original.namelist():
            value = original.read(name)
            if name == "manifest.json":
                manifest = json.loads(value)
                manifest["version"] = "999.0.0"
                value = json.dumps(manifest)
            archive.writestr(name, value)
    uploaded = request("POST", BASE + "/upload", prepared.getvalue(), status=201)
    path = "/archives/" + uploaded["id"]
    result = job(path + "/inspect", {"password":""})
    assert "neueren" in result["incompatible"]["preferences"]
    request("DELETE", BASE + path)


def seed_knowledge(chat_id):
    script = f"""
from hashlib import sha256
from pathlib import Path
from uuid import UUID
from trc import storage
from trc.backup import gate
from trc.intelligence import store as chat
key = UUID("06b7f54c-b20c-4cfd-a9b9-de30eb790011")
name = "portable.txt"
original = b"Portable backup proof"
relative = "upload/" + name
digest = sha256(original).hexdigest()
with gate.lock(exclusive=True, wait=True):
    (Path("/data/documents") / name).write_bytes(original)
    with storage.connect() as conn:
        conn.execute("UPDATE rag_worker SET paused = true WHERE singleton")
        conn.execute("INSERT INTO rag_documents (path,digest) VALUES (%s,%s)", (relative,digest))
        conn.execute("INSERT INTO rag_chunks (id,path,ordinal,body,meta,embedding) VALUES (%s,%s,0,'Portable backup proof','{{}}',%s)",
                     (key,relative,[0.25]*1024))
    with chat.connect(True) as conn:
        conn.execute("INSERT INTO attachments(id,chat,name,size,kind,digest,path,created) VALUES (?,?,?,?,?,?,?,?)",
                     ("00000000000000000000000000000021",{chat_id!r},name,len(original),"knowledge",digest,relative,chat.now()))
"""
    docker("exec", "-i", "-u", "trc", NAME, "python", "-", input=script)


def check_projection():
    script = """from pathlib import Path
from trc.backup import gate
from trc.rag.config import load
from trc.rag.providers import Services
s = Services(load())
try:
    ids = {str(value) for value in s.point_ids()}
    if not (gate.ROOT / gate.PROJECTION).exists() and "06b7f54c-b20c-4cfd-a9b9-de30eb790011" in ids:
        assert Path("/data/documents/portable.txt").read_bytes() == b"Portable backup proof"
        print("ready")
finally:
    s.close()
"""
    wait(lambda: docker("exec", "-i", "-u", "trc", NAME, "python", "-", input=script, check=False),
         lambda value: value == "ready")
    assert docker("exec", "-u", "trc", NAME, "python", "-c",
        "from trc.intelligence.store import connect; c=connect(); "
        "connection=c.__enter__(); print(connection.execute('SELECT count(*) FROM attachments').fetchone()[0])") == "1"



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
    print("Eingespritzter Dateisystemfehler hat den vorigen Zielstand vollständig zurückgebracht.")


def restart_during_backup():
    global URL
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
    URL = "http://" + docker("port", NAME, "8099/tcp") + "/"
    wait(lambda: request("GET", "healthz"))
    assert request("GET", address)["state"] == "interrupted"
    print("Neustart während einer wartenden Sicherung erkannt und Vorgangsstatus erhalten.")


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
    print("Automatische lokale Sicherung und Aufbewahrung geprüft.")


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
    integrations = request("GET", "api/v1/admin/network")["services"]
    assert any(item["key"] == "n8n" and item["enabled"] is False for item in integrations)
    check_projection()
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
            dialog = page.get_by_role("dialog", name="Backup erstellen")
            dialog.get_by_role("button", name="Weiter").click()
            dialog.get_by_role("button", name="Weiter").click()
            expect(dialog.get_by_role("status")).to_contain_text("Passwort")
            dialog.get_by_label("Backup-Passwort", exact=True).fill(PASS)
            dialog.get_by_role("button", name="Weiter").click()
            dialog.get_by_role("button", name="Backup erstellen").click()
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
        docker("run", "-d", "--name", NAME, "-e", "TRC_RELEASE_CHANNEL=dev", "-v", NAME + ":/data", "-p", "127.0.0.1::8099", *[arg for key in ("TRC_RELEASE_VERSION",) if os.environ.get(key) for arg in ("-e", key)], IMAGE)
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
        incompatible_backup()
        reference = request("POST", "api/v1/intelligence/chats", {"profile":"tau", "mode":"auto"}, status=201)
        seed_knowledge(reference["id"])
        request("PUT", "api/v1/admin/network/services/n8n", {"enabled":True, "internal_url":"http://127.0.0.1:36598"})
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
        sql("DELETE FROM rag_documents WHERE path='upload/portable.txt'")
        docker("exec", "-u", "trc", NAME, "rm", "/data/documents/portable.txt")
        plan = job(path + "/prepare", {"password":PASS, "safety_password":PASS, "areas":info["areas"]})
        job(path + "/restore", {"password":PASS, "safety_password":PASS, "code":plan["code"]})
        assert request("GET", "api/v1/intelligence/chats/" + reference["id"])["chat"]["id"] == reference["id"]
        assert sql("SELECT count(*) FROM workflow_records WHERE external_id='market-probe'") == "1"
        check_projection()
        print("Original, Qdrant-Projektion, Chat-Anhang und Marktdatensatz nach vollständigem Restore geprüft.")
        reward_restore()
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
