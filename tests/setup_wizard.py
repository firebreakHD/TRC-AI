"""Browser acceptance for real admin routes and a read-only service fixture."""
import json
import os
from pathlib import Path
import tempfile

from playwright.sync_api import expect, sync_playwright
import backup as fixture

PROVIDER = """
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import base64, json
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_): pass
    def do_GET(self):
        path = self.path
        if path in {"/trc-encrypted-fixture", "/wizard-manual"}:
            credentials = self.headers.get("Authorization", "")
            if not credentials.startswith("Basic ") or base64.b64decode(credentials[6:]).endswith(b":wrong"):
                self.send_error(401)
                return
            result = {"db_name": path[1:], "update_seq": "0"}
        elif path == "/": result = {"couchdb":"Welcome"}
        elif path == "/api/version": result = {"version":"synthetic"}
        elif path == "/api/":
            if self.headers.get("Authorization") != "Bearer synthetic-home-token":
                self.send_error(401)
                return
            result = {"message":"API running."}
        elif path == "/status.php": result = {"installed":True,"maintenance":False}
        elif path == "/healthz/readiness": result = {"status":"ok"}
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(result).encode())
ThreadingHTTPServer(("127.0.0.1", 18221), Handler).serve_forever()
"""
URL = "http://127.0.0.1:18221"
ROUTE = "api/v1/admin/obsidian"
URI = Path(__file__).with_name("obsidian-setup-uri.txt").read_text().strip()


def proceed(dialog):
    dialog.get_by_role("button", name="Weiter", exact=True).click()


def connection(dialog):
    dialog.get_by_role("button", name="Verbindung testen", exact=True).click()
    expect(dialog.get_by_role("status").filter(has_text="erreichbar")).to_be_visible(timeout=20000)
    proceed(dialog)


def sessions(page, mode, evidence):
    start = page.get_by_role("button", name="Vault hinzufügen")
    start.click()
    dialog = page.get_by_role("dialog", name="Obsidian einrichten")
    proceed(dialog)
    expect(dialog.get_by_role("heading", name="Methode und Vault-Name")).to_be_visible()
    dialog.get_by_label("Vault-Name").fill(mode + " Vault")
    dialog.get_by_label("Einrichtungsmethode").select_option("manual" if mode == "Manuell" else "uri")
    proceed(dialog)
    if mode == "Manuell":
        dialog.get_by_label("CouchDB-Basisadresse").fill(URL)
        dialog.get_by_label("CouchDB-Datenbank").fill("wizard-manual")
        dialog.get_by_label("CouchDB-Benutzer").fill("synthetic")
        dialog.get_by_label("CouchDB-Passwort").fill("wrong")
        proceed(dialog)
        dialog.get_by_text("Erweiterte Verschlüsselung").click()
        expect(dialog.get_by_text("Verschlüsselte Dateipfade", exact=False)).to_be_visible()
        proceed(dialog)
        dialog.get_by_role("button", name="Verbindung testen", exact=True).click()
        expect(dialog.get_by_text("Die CouchDB hat den Zugriff verweigert.", exact=False)).to_be_visible()
        dialog.get_by_role("button", name="Zurück").click()
        dialog.get_by_role("button", name="Zurück").click()
        expect(dialog.get_by_label("CouchDB-Datenbank")).to_have_value("wizard-manual")
        dialog.get_by_label("CouchDB-Passwort").fill("synthetic-password")
        proceed(dialog)
        proceed(dialog)
    else:
        dialog.get_by_label("LiveSync-Setup-URI").fill(URI)
        proceed(dialog)
        dialog.get_by_label("Setup-URI-Passphrase").fill("wrong-setup-passphrase")
        proceed(dialog)
        expect(dialog.get_by_text("Setup-URI und Setup-Passphrase prüfen.")).to_be_visible(timeout=20000)
        dialog.get_by_label("Setup-URI-Passphrase").fill("synthetic-setup-key")
        proceed(dialog)
        expect(dialog.get_by_role("heading", name="Verbindung prüfen")).to_be_visible(timeout=20000)
        dialog.get_by_label("CouchDB-Basisadresse").fill(URL)
    connection(dialog)
    dialog.get_by_label("Optional nur diese relativen Muster", exact=False).fill("Gemeinsam/**\nKI/**")
    dialog.get_by_label("Diese relativen Muster ausschließen", exact=False).fill("Privat/**")
    proceed(dialog)
    expect(dialog.get_by_label("Änderungsstand automatisch prüfen")).not_to_be_checked()
    proceed(dialog)
    expect(dialog.get_by_text("Aufnehmen · Gemeinsam/**, KI/**")).to_be_visible()
    if evidence:
        page.screenshot(path=str(evidence))
    assert dialog.evaluate("node => node.scrollWidth <= node.clientWidth")
    for action in dialog.locator("footer > button:visible").all():
        bounds = action.bounding_box()
        assert bounds["x"] >= 0 and bounds["x"] + bounds["width"] <= page.viewport_size["width"] + 1
    before = len(fixture.request("GET", ROUTE)["vaults"])
    dialog.get_by_role("button", name="Speichern", exact=True).click()
    expect(dialog).to_have_count(0, timeout=25000)
    current = fixture.request("GET", ROUTE)
    assert len(current["vaults"]) == before + 1 and current["worker"]["queued"] == 0
    saved = next(v for v in current["vaults"] if v["label"] == mode + " Vault")
    assert saved["include"] == ["Gemeinsam/**", "KI/**"] and saved["exclude"] == ["Privat/**"]
    assert not saved["allow_private"]


def manage_vault(page, label):
    row = page.locator(".admin-vault-row").filter(has_text=label)
    row.get_by_role("button",name="Einstellungen").click()
    dialog = page.get_by_role("dialog",name="Vault-Einstellungen")
    expect(dialog.get_by_label("Vault-Name")).to_have_value(label)
    expect(dialog.get_by_label("CouchDB-Passwort")).to_have_value("")
    proceed(dialog)
    proceed(dialog)
    connection(dialog)
    expect(dialog.get_by_label("Diese relativen Muster ausschließen",exact=False)).to_have_value("Privat/**")
    dialog.get_by_role("button",name="Abbrechen").click()
    row.get_by_label("Weitere Vault-Aktionen").click()
    row.get_by_role("button",name="Pausieren",exact=True).click()
    expect(row.get_by_role("button",name="Synchronisieren",exact=True)).to_be_disabled()
    row.get_by_label("Weitere Vault-Aktionen").click()
    row.get_by_role("button",name="Fortsetzen",exact=True).click()
    expect(row.get_by_role("button",name="Synchronisieren",exact=True)).to_be_enabled()


def network(page):
    page.locator("[data-integration=trc]").click()
    page.get_by_label("Aktiviert").set_checked(True)
    page.get_by_role("button", name="Speichern", exact=True).click()
    expect(page.get_by_text("Gespeichert. Änderungen sind sofort aktiv.")).to_be_visible()
    page.get_by_role("button", name="Gespeicherte Verbindung testen").click()
    expect(page.locator("#network-check")).to_contain_text("Dienst erreichbar.")

    for service in ("home-assistant","ollama","llm","n8n","nextcloud"):
        page.locator("[data-integration="+service+"]").click()
        page.get_by_role("button", name="Einrichtung starten").click()
        dialog = page.get_by_role("dialog")
        dialog.get_by_label("Interne Adresse").fill(URL + ("/api/version" if service == "llm" else ""))
        proceed(dialog)
        if service == "home-assistant":
            dialog.get_by_label("Authentifizierung").select_option("bearer")
            dialog.get_by_label("Neues Passwort oder Token").fill("wrong")
            proceed(dialog)
            dialog.get_by_role("button", name="Verbindung testen").click()
            expect(dialog.get_by_text("Die Anmeldung wurde abgelehnt.",exact=False)).to_be_visible()
            dialog.get_by_role("button", name="Zurück").click()
            dialog.get_by_label("Neues Passwort oder Token").fill("synthetic-home-token")
        proceed(dialog)
        dialog.get_by_role("button", name="Verbindung testen").click()
        expect(dialog.get_by_text("Dienst erreichbar.", exact=True)).to_be_visible(timeout=20000)
        data = fixture.request("GET","api/v1/admin/network")["services"]
        assert next(row for row in data if row["key"] == service)["internal_url"] == ""
        proceed(dialog)
        dialog.get_by_label("Aktiviert").set_checked(True)
        dialog.get_by_role("button", name="Speichern").click()
        expect(dialog).to_have_count(0)
        expect(page.get_by_text("Dienstprofil gespeichert.",exact=True)).to_be_visible()
        data = fixture.request("GET","api/v1/admin/network")["services"]
        assert next(row for row in data if row["key"] == service)["enabled"]


def legacy(page):
    page.get_by_text("Diagnose und erweiterte Einstellungen",exact=True).click()
    panel = page.locator("#obsidian-legacy")
    panel.get_by_role("button",name="CouchDB-Serverprofil").click()
    panel.get_by_role("button",name="Gespeicherte Verbindung testen").click()
    expect(panel.get_by_role("status")).to_contain_text("Dienst erreichbar.")
    rows = fixture.request("GET","api/v1/admin/network")["services"]
    assert {row["key"] for row in rows if row["has_credential"]} >= {"couchdb","obsidian"}
    page.get_by_text("Diagnose und erweiterte Einstellungen",exact=True).click()



def backup(page):
    page.evaluate("location.hash = 'backup'")
    page.get_by_role("button",name="Backup erstellen").click()
    dialog = page.get_by_role("dialog",name="Backup erstellen")
    proceed(dialog)
    proceed(dialog)
    expect(dialog.get_by_role("status")).to_contain_text("Passwort")
    dialog.get_by_label("Backup-Passwort").fill(fixture.PASS)
    proceed(dialog)
    dialog.get_by_role("button",name="Backup erstellen").click()
    expect(dialog).to_have_count(0,timeout=20000)
    page.get_by_role("button",name="Inhalt und Prüfung").first.click()
    dialog = page.get_by_role("dialog",name="Backup prüfen und wiederherstellen")
    dialog.get_by_label("Passwort der Sicherung").fill(fixture.PASS)
    dialog.get_by_role("button",name="Backup prüfen").click()
    expect(dialog.get_by_text("DEV",exact=False).first).to_be_visible(timeout=20000)
    proceed(dialog)
    dialog.get_by_label("Passwort für das Sicherheitsbackup").fill(fixture.PASS)
    dialog.get_by_role("button",name="Wiederherstellung vorbereiten").click()
    expect(dialog.get_by_role("heading",name="Übernahme bestätigen")).to_be_visible(timeout=25000)
    dialog.get_by_role("button",name="Wiederherstellung bestätigen").click()
    expect(dialog).to_have_count(0,timeout=25000)


def schedule(page):
    page.get_by_role("button",name="Zeitplan einrichten").click()
    dialog = page.get_by_role("dialog",name="Automatische Sicherungen")
    dialog.get_by_label("Häufigkeit").select_option("weekly")
    dialog.get_by_label("Wochentag").select_option("2")
    proceed(dialog)
    dialog.get_by_label("Maximale Anzahl").fill("5")
    dialog.get_by_role("button",name="Zurück").click()
    expect(dialog.get_by_label("Wochentag")).to_have_value("2")
    proceed(dialog)
    expect(dialog.get_by_label("Maximale Anzahl")).to_have_value("5")
    proceed(dialog)
    dialog.get_by_label("Zeitplan aktivieren").set_checked(True)
    assert not fixture.request("GET","api/v1/admin/backup")["schedule"]["enabled"]
    dialog.get_by_role("button",name="Zeitplan speichern").click()
    expect(dialog).to_have_count(0)
    result = fixture.request("GET","api/v1/admin/backup")["schedule"]
    assert result["enabled"] and result["frequency"] == "weekly" and result["weekday"] == 2 and result["max_backups"] == 5



def start_fixture(name, static=None):
    fixture.docker("volume","create",name)
    fixture.docker("run","--rm","-i","-v",name+":/data","--entrypoint","sh","busybox:1.37",
                   "-c","umask 077; cat > /data/options.json",input=json.dumps({"admin_token":fixture.ADMIN}))
    mount = ["--mount", f"type=bind,src={static},dst=/opt/trc/trc/static,readonly"] if static else []
    fixture.docker("run","-d","--name",name,"-v",name+":/data","-p","127.0.0.1::8099",
                   "-e","TRC_RELEASE_CHANNEL=dev","-e","TRC_RELEASE_VERSION="+("0.5.1" if static else "0.5.2"),*mount,fixture.IMAGE)
    fixture.URL = "http://" + fixture.docker("port",name,"8099/tcp") + "/"
    fixture.wait(lambda:fixture.request("GET","healthz"))


def cleanup_fixture(name):
    fixture.docker("rm","-f",name,check=False)
    fixture.docker("volume","rm",name,check=False)


def capture_previous(static, folder):
    name = fixture.NAME + "-before"
    try:
        start_fixture(name, static)
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=os.environ.get("TRC_TEST_CHROMIUM"))
            for color,width,height in [("light",1440,900),("dark",390,844)]:
                page=browser.new_page(viewport={"width":width,"height":height},color_scheme=color)
                page.goto(fixture.URL+"#netzwerk")
                page.get_by_label("Zugriffstoken").fill(fixture.ADMIN)
                page.get_by_role("button",name="Anmelden").click()
                expect(page.locator("[data-integration=obsidian]")).to_be_visible()
                page.screenshot(path=str(folder / ("vorher-"+color+".png")))
                if color == "dark":
                    page.goto(fixture.URL+"#chat")
                    expect(page.get_by_role("heading",name="Wobei kann ich helfen?")).to_be_visible()
                    page.screenshot(path=str(folder / "vorher-mobil-chat.png"))
                page.close()
            browser.close()
    finally:
        cleanup_fixture(name)


def main():
    name = fixture.NAME
    target = os.environ.get("TRC_TEST_SCREENSHOTS")
    folder = Path(target) if target else None
    if folder:
        folder.mkdir(parents=True,exist_ok=True)
        if previous := os.environ.get("TRC_TEST_PREVIOUS_STATIC"):
            capture_previous(previous,folder)
    try:
        start_fixture(name)
        with tempfile.TemporaryDirectory() as work:
            file = Path(work)/"wizard-provider.py"
            file.write_text(PROVIDER)
            fixture.docker("cp",str(file),name+":/tmp/wizard-provider.py")
        fixture.docker("exec","-d",name,"python","/tmp/wizard-provider.py")
        for key in ("couchdb","obsidian"):
            fixture.request("PUT","api/v1/admin/network/services/"+key,{
                "enabled": key=="couchdb","internal_url":URL,"auth_mode":"basic",
                "username":"synthetic-observer","secret":"synthetic-test-secret",
            })
        proof = """
from trc.intelligence.engine import EngineError, final_answer
from types import SimpleNamespace
request = SimpleNamespace(mode="auto")
result = {"tool":"market","error":None,"text":"Historischer Goldkurs aus dem Import.",
          "sources":[{"title":"Testquelle","location":"2026-01-01","excerpt":"XAU"}],"components":[]}
_, state, text, evidence = final_answer(request,"Unbelegte Modellantwort.",[result])
assert state == "done" and "Historischer Goldkurs" in text and "[1]" in text
assert evidence["sources"][0]["id"] == 1
try:
    final_answer(request,"Falsches Zitat [99]",[result])
except EngineError: pass
else: raise AssertionError("Ungültige Quellenmarke akzeptiert.")
"""
        fixture.docker("exec","-i",name,"python","-",input=proof)
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=os.environ.get("TRC_TEST_CHROMIUM"))
            for color,width,height,mode in [("light",1440,900,"Manuell"),("dark",390,844,"Import")]:
                page=browser.new_page(viewport={"width":width,"height":height},color_scheme=color)
                errors=[]
                page.on("pageerror",lambda error:errors.append(str(error)))
                page.goto(fixture.URL+"#netzwerk")
                page.get_by_label("Zugriffstoken").fill(fixture.ADMIN)
                page.get_by_role("button",name="Anmelden").click()
                expect(page.locator("[data-integration=obsidian]")).to_have_count(1)
                expect(page.locator("[data-integration=couchdb]")).to_have_count(0)
                expect(page.locator("#integration-detail")).to_be_hidden()
                expect(page.locator("#status")).to_be_hidden()
                if folder:
                    page.screenshot(path=str(folder / (color+"-overview.png")))
                page.locator("[data-integration=obsidian]").click()
                expect(page.get_by_role("button",name="Vault hinzufügen")).to_be_visible()
                expect(page.locator("#integration-obsidian")).to_be_visible()
                expect(page.locator("#integration-profile")).to_be_hidden()
                if color=="light":
                    legacy(page)
                sessions(page,mode,folder / (color+"-wizard.png") if folder else None)
                if folder:
                    page.screenshot(path=str(folder / (color+"-obsidian.png")))
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                if color=="light":
                    manage_vault(page,mode+" Vault")
                    network(page)
                    if folder:
                        for service in ("home-assistant","ollama"):
                            page.locator("[data-integration="+service+"]").click()
                            expect(page.locator("#integration-obsidian")).to_be_hidden()
                            page.screenshot(path=str(folder/(color+"-"+service+".png")))
                    backup(page)
                    schedule(page)
                page.reload()
                page.get_by_label("Zugriffstoken").fill(fixture.ADMIN)
                page.get_by_role("button",name="Anmelden").click()
                page.evaluate("location.hash = 'netzwerk'")
                page.locator("[data-integration=obsidian]").click()
                expect(page.locator("#obsidian-vaults").get_by_text(mode+" Vault",exact=True)).to_be_visible()
                if color=="dark":
                    expect(page.locator("#obsidian-vaults .admin-vault-row")).to_have_count(2)
                    page.locator("#integration-back").click()
                    expect(page.locator("#integration-index")).to_be_visible()
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                assert not errors,errors
                if color == "dark" and folder:
                    page.goto(fixture.URL+"#chat")
                    expect(page.get_by_role("heading",name="Wobei kann ich helfen?")).to_be_visible()
                    expect(page.get_by_role("button",name="Allgemeines Wissen")).to_have_attribute("aria-pressed","true")
                    page.screenshot(path=str(folder / "nachher-mobil-chat.png"))
                page.close()
            if folder:
                page=browser.new_page(viewport={"width":1440,"height":900},color_scheme="light")
                page.goto(fixture.URL+"#netzwerk")
                page.get_by_label("Zugriffstoken").fill(fixture.ADMIN)
                page.get_by_role("button",name="Anmelden").click()
                page.locator("[data-integration=obsidian]").click()
                expect(page.locator("#obsidian-vaults .admin-vault-row")).to_have_count(2)
                page.screenshot(path=str(folder / "light-obsidian-mehrere-vaults.png"))
            browser.close()
        print("Chromium: Katalog, Altprofile, manuelle Einrichtung, URI-Import, Fehlermeldungen, Abbruch, persistente Filter, Verbindungsassistenten und Restore.")
    finally:
        cleanup_fixture(name)


if __name__=="__main__":
    main()
