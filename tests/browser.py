"""Visual browser smoke for chat, drag-and-drop, themes and reused administration."""
import os
import re
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

url = os.environ["TRC_TEST_URL"]
token = os.environ["TRC_TEST_ADMIN"]
chromium = os.environ.get("TRC_TEST_CHROMIUM")


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=chromium, headless=True)
    for viewport, color in [({"width": 1440, "height": 900}, "light"),
                            ({"width": 390, "height": 844}, "dark")]:
        mobile = viewport["width"] < 760
        page = browser.new_page(viewport=viewport, color_scheme=color, is_mobile=mobile, has_touch=mobile)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))

        def sidebar():
            toggle = page.locator("#sidebar-toggle")
            if toggle.get_attribute("aria-expanded") == "false":
                toggle.click()

        def go(name, admin=False):
            sidebar()
            if admin and not page.locator("#administration").evaluate("(node) => node.open"):
                page.locator("#administration summary").click()
            page.get_by_role("link", name=name, exact=True).click()

        page.goto(url)
        page.get_by_label("Zugriffstoken").fill("invalid_ui_test_00000000000000000000")
        page.get_by_role("button", name="Anmelden").click()
        expect(page.get_by_text("Ein gültiges Zugriffstoken ist erforderlich.")).to_be_visible()
        page.get_by_label("Zugriffstoken").fill(token)
        page.get_by_label("Zugriffstoken").press("Enter")
        expect(page.locator("#workspace")).to_be_visible()
        expect(page.locator("#tau-presence")).to_have_count(0)
        expect(page.locator("#assistant-emblem")).to_be_visible()
        expect(page.locator("#chat-input")).to_be_visible()
        assert page.locator("#administration").evaluate("(node) => !node.open")
        expect(page.get_by_role("button", name="Neuer Chat", exact=True)).to_have_count(1)
        expect(page.locator("#sidebar a[href='#chat']")).to_have_count(0)
        if mobile:
            cdp = page.context.new_cdp_session(page)

            def swipe(start, end):
                cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": start, "y": 200}]})
                cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": end, "y": 201}]})
                cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})

            swipe(26, 158)
            expect(page.get_by_role("button", name="Verlauf schließen")).to_have_attribute("aria-expanded", "true")
            expect(page.locator("#sidebar")).to_have_css("transform", "none")
            expect(page.locator("#workspace")).to_have_attribute("inert", "")
            expect(page.locator("#app-bar-label")).to_have_text("Verlauf")
            swipe(160, 40)
            expect(page.get_by_role("button", name="Verlauf öffnen")).to_have_attribute("aria-expanded", "false")
            sidebar()
            page.locator("#sidebar-backdrop").click(position={"x": 380, "y": 180})
            expect(page.locator("#sidebar-backdrop")).to_be_hidden()
        expect(page.locator("#chat-mode option")).to_have_text(["Alle", "Nur internes Wissen"])
        expect(page.get_by_label("Wissensmodus")).to_have_value("auto")
        assert page.locator("#attach-button").bounding_box()["x"] >= 0
        send_area = page.locator("#chat-send").bounding_box()
        assert send_area["x"] + send_area["width"] <= viewport["width"]
        expect(page.locator("#sidebar a[href='#wissen']")).to_have_count(0)
        if mobile:
            expect(page.get_by_role("button", name="Allgemeines Wissen")).to_have_attribute("aria-pressed","true")
            choices = page.locator("#mobile-chat-choices button:not([hidden])")
            expect(choices).to_have_text(["FRIDAY","Allgemeines Wissen","Internes Wissen"])
        else:
            expect(page.locator("#chat-profile")).to_have_value("jarvis")
        transfer = page.evaluate_handle(r"""() => {
            const t = new DataTransfer();
            t.items.add(new File(["# Probe\n\nBROWSERKOMET ist der Testbeleg."], "browser.md"));
            return t;
        }""")
        page.locator("#chat").dispatch_event("dragover", {"dataTransfer": transfer})
        expect(page.get_by_text("Dateien hier ablegen")).to_be_visible()
        page.locator("#chat").dispatch_event("drop", {"dataTransfer": transfer})
        expect(page.locator("#chat-files")).to_contain_text("browser.md")
        page.locator("#chat-input").fill("Fasse das Dokument zusammen.")
        page.locator("#chat-send").click()
        expect(page.locator(".message-sources summary")).to_contain_text("browser.md", timeout=18000)
        page.get_by_role("button", name="Quelle [1]").click()
        expect(page.get_by_text("BROWSERKOMET ist der Testbeleg.", exact=True)).to_be_visible()
        if mobile:
            page.get_by_role("button", name="FRIDAY", exact=True).click()
            expect(page.get_by_role("button", name="FRIDAY", exact=True)).to_have_attribute("aria-pressed","true")
            page.get_by_role("button", name="Internes Wissen", exact=True).click()
            expect(page.get_by_role("button", name="Internes Wissen", exact=True)).to_have_attribute("aria-pressed","true")
            expect(page.locator("#chat-profile")).to_have_value("friday")
        else:
            page.get_by_label("Assistent",exact=True).select_option("friday")
            expect(page.get_by_label("Wissensmodus")).to_be_enabled()
            page.get_by_label("Wissensmodus").select_option("knowledge")
        page.locator("#chat-input").fill("BLAUKOMET")
        page.locator("#chat-send").click()
        expect(page.locator(".message-sources summary").last).to_contain_text("wissen.md", timeout=18000)
        if path := os.environ.get("TRC_TEST_SCREENSHOTS"):
            Path(path).mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(Path(path) / f"intelligence-{color}.png"))
        sidebar()
        page.locator("#ui-theme").select_option("dark" if color == "light" else "light")
        expect(page.locator("html")).to_have_attribute("data-theme","dark" if color == "light" else "light")
        go("Übersicht", admin=True)
        expect(page.get_by_role("heading", name="Systemübersicht")).to_be_visible()
        expect(page.get_by_text("System erreichbar")).to_be_visible()
        expect(page.locator("#database")).to_have_text(re.compile(r"^18\."))
        go("Systemeinstellungen", admin=True)
        page.get_by_label("Aktualisierungsintervall").fill("25")
        page.get_by_role("button", name="Speichern").click()
        expect(page.get_by_text("Einstellungen gespeichert.")).to_be_visible()
        go("Netzwerk und Integrationen", admin=True)
        expect(page.locator("[data-integration=trc]")).to_be_visible()
        expect(page.get_by_text("System erreichbar")).to_be_hidden()
        if not mobile:
            page.set_viewport_size({"width":1440,"height":475})
            catalog = page.locator("#integration-index")
            catalog.evaluate("(node) => node.scrollTop = node.scrollHeight")
            expect(catalog.locator("[data-integration=trc]")).to_be_in_viewport(ratio=1)
            expect(page.locator("#integration-new")).to_be_in_viewport(ratio=1)
            assert page.locator("#workspace").evaluate("(node) => node.scrollTop") == 0
            page.set_viewport_size(viewport)
        if os.environ.get("TRC_TEST_OBSIDIAN") == "1":
            page.locator("[data-integration=obsidian]").click()
            expect(page.locator("#obsidian-count")).to_contain_text("1 eingerichtet")
            expect(page.locator("#obsidian-vaults").get_by_text("Setup-Vault",exact=True)).to_be_visible()
            page.get_by_role("button",name="Vault hinzufügen").click()
            dialog = page.get_by_role("dialog",name="Obsidian einrichten")
            dialog.get_by_label("Einrichtungsmethode").select_option("manual")
            dialog.get_by_label("Vault-Name").fill("Test-Vault")
            dialog.get_by_role("button",name="Weiter").click()
            expect(dialog.get_by_label("CouchDB-Passwort")).to_have_attribute("type","password")
            dialog.get_by_role("button",name="Abbrechen").click()
            expect(dialog).to_have_count(0)
            page.locator("#integration-back").click()
        page.locator("[data-integration=trc]").click()
        page.locator("#network-enabled").set_checked(True)
        page.get_by_role("button",name="Speichern").click()
        expect(page.get_by_text("Gespeichert. Änderungen sind sofort aktiv.")).to_be_visible()
        page.get_by_role("button",name="Gespeicherte Verbindung testen").click()
        expect(page.locator("#network-check")).to_contain_text("Dienst erreichbar.")
        expect(page.get_by_role("button", name="Neuer Chat", exact=True)).to_have_count(0)
        page.get_by_role("link", name="Zum Chat zurück").click()
        expect(page.locator(".message-sources summary").first).to_contain_text("browser.md")
        expect(page.get_by_label("Wissensmodus")).to_have_value("knowledge")
        go("Dokumente")
        expect(page.locator("#document-list")).to_contain_text("upload/wissen.md")
        document = page.locator("#document-list li").filter(has_text="upload/wissen.md")
        expect(document.get_by_role("button", name="Im Chat fragen")).to_have_count(1)
        document.get_by_role("button", name="Im Chat fragen").click()
        expect(page.locator("#chat-input")).to_have_attribute("placeholder", "Frage zu upload/wissen.md")
        go("Dienste, Datenbanken und Modelle", admin=True)
        expect(page.locator("#backend-embed")).to_contain_text("1024 Dimensionen")
        go("Routing und Assistenten", admin=True)
        expect(page.locator("#routing-generation-timeout")).to_have_attribute("max","300")
        expect(page.locator("#profile-tools input").first).to_be_visible()
        expect(page.locator("#profile-tools input[value='combined']")).to_have_count(0)
        page.get_by_role("link",name="Zum Chat zurück").click()
        page.locator("#new-chat").click()
        expect(page.get_by_label("Wissensmodus")).to_have_value("auto")
        expect(page.locator("#chat-input")).to_have_attribute("placeholder","Schreib eine Nachricht …")
        page.locator("#chat-input").fill("STREAMTEST")
        page.get_by_role("button",name="Senden").click()
        expect(page.get_by_text(re.compile("Der erste Satz steht"))).to_be_visible(timeout=2500)
        expect(page.get_by_text(re.compile("zweiter Satz folgt"))).to_have_count(0)
        if mobile:
            page.locator("#chat-stop").click()
            expect(page.locator("article").last).to_contain_text("Abgebrochen")
        else:
            expect(page.get_by_text(re.compile("zweiter Satz folgt"))).to_be_visible(timeout=5000)
        expect(page.locator("#chat-stop")).to_be_hidden()
        page.locator("#chat-input").fill("Zeig mir den Bitcoin-Kurs.")
        page.get_by_role("button",name="Senden").click()
        expect(page.locator(".market-card .rich-number")).to_contain_text("50.000")
        page.get_by_role("button",name="1 Woche",exact=True).click()
        expect(page.get_by_role("img",name="Kursverlauf BTC")).to_be_visible()
        point=page.get_by_role("slider",name="Datenpunkt auswählen")
        point.press("Home")
        expect(page.locator(".chart-value")).to_contain_text("40.000")
        page.get_by_role("button",name="Maximum",exact=True).click()
        expect(point).to_have_attribute("max","2")
        if path := os.environ.get("TRC_TEST_SCREENSHOTS"):
            page.screenshot(path=str(Path(path)/f"market-{color}.png"))
        page.locator("#chat-input").fill("Welche Nachrichten gibt es?")
        page.get_by_role("button",name="Senden").click()
        item=page.locator(".rich-news")
        expect(item.get_by_role("heading",name="Lokal importierter Artikel")).to_be_visible()
        expect(item.get_by_role("link",name="Originalquelle")).to_have_attribute("href","https://example.invalid/artikel")
        page.locator("#chat-input").fill("Zeige den letzten Bericht.")
        page.get_by_role("button",name="Senden").click()
        expect(page.locator(".rich-chart").filter(has_text="Gemessene Summen").locator(".chart-bar")).to_have_count(1)
        expect(page.locator(".rich-metric .rich-number")).to_have_text("2")
        assert page.evaluate("document.documentElement.scrollWidth === window.innerWidth")
        sidebar()
        page.get_by_role("button",name="Abmelden").click()
        expect(page.get_by_label("Zugriffstoken")).to_be_focused()
        assert not errors, errors
        page.close()
    if ingress := os.environ.get("TRC_TEST_INGRESS"):
        page = browser.new_page(viewport={"width":1440,"height":920})
        session_path = "api/v1/intelligence/session"
        forged = {"X-Remote-User-Id":"0123456789abcdef"*2,"X-Remote-User-Groups":"system-admin",
                  "X-Forwarded-For":"172.30.32.2","X-TRC-UI":"1"}
        assert page.request.get(f"{url}/{session_path}", headers=forged).status == 401
        for role in ("member", "legacy"):
            path = f"{ingress}/api/hassio_ingress/{role}/{session_path}"
            assert page.request.get(path, headers=forged).status == 401
        admin_path = f"{ingress}/api/hassio_ingress/admin/"
        assert page.request.get(admin_path+session_path).status == 401
        assert page.request.get(admin_path+session_path,headers={"X-TRC-UI":"1","Sec-Fetch-Site":"cross-site"}).status == 401
        assert page.request.get(admin_path+session_path,headers={"X-TRC-UI":"1"}).json()["auth_method"] == "home_assistant"
        assert page.request.post(admin_path+"api/v1/workflow/records/tasks",headers={"X-TRC-UI":"1"},data={}).status == 401

        page.goto(ingress)
        frame = page.frame_locator('iframe[title="TRC-AI"]')
        expect(frame.get_by_text("Wobei kann ich helfen?")).to_be_visible()
        frame.get_by_label("Assistent",exact=True).select_option("friday")
        frame.locator("#chat-input").fill("Schalte das Licht im Wohnzimmer ein.")
        frame.locator("#chat-send").click()
        expect(frame.get_by_text("Das Licht im Wohnzimmer wurde eingeschaltet.")).to_be_visible(timeout=10000)
        frame.locator("#new-chat").click()
        expect(frame.get_by_text("Wobei kann ich helfen?")).to_be_visible()
        expect(frame.get_by_label("Zugriffstoken")).to_be_hidden()
        expect(frame.get_by_role("button",name="Abmelden")).to_be_hidden()
        for height in (920, 590, 1010):
            page.set_viewport_size({"width":1440,"height":height})
            bottom = frame.locator(".composer-region").bounding_box()
            sidebar_area = frame.locator("#sidebar").bounding_box()
            assert abs(bottom["y"]+bottom["height"]-height) < 2, bottom
            assert abs(sidebar_area["y"]+sidebar_area["height"]-height) < 2, sidebar_area
        if path := os.environ.get("TRC_TEST_SCREENSHOTS"):
            page.screenshot(path=str(Path(path) / "intelligence-ingress-desktop.png"))
        frame.locator("#chat-picker").set_input_files({"name":"ingress.md","mimeType":"text/markdown",
                                                      "buffer":b"# Ingress\n\nDer Upload verwendet die HA-Sitzung."})
        frame.locator("#chat-input").fill("Fasse dieses Dokument zusammen.")
        frame.get_by_role("button",name="Senden").click()
        expect(frame.locator(".message-sources summary")).to_contain_text("ingress.md", timeout=20000)
        frame.locator("#administration summary").click()
        frame.get_by_role("link",name="Netzwerk und Integrationen").click()
        frame.locator("[data-integration=obsidian]").click()
        frame.get_by_role("button",name="Vault hinzufügen").click()
        wizard = frame.get_by_role("dialog",name="Obsidian einrichten")
        expect(wizard.get_by_text("Schritt 1",exact=False)).to_be_visible()
        wizard.get_by_role("button",name="Abbrechen").click()
        expect(wizard).to_have_count(0)
        frame.get_by_role("link",name="Zum Chat zurück").click()
        page.reload()
        expect(frame.get_by_text("Wobei kann ich helfen?")).to_be_visible()
        page.close()
        page = browser.new_page(viewport={"width":390,"height":680},is_mobile=True,has_touch=True)
        page.goto(ingress)
        frame = page.frame_locator('iframe[title="TRC-AI"]')
        expect(frame.get_by_text("Wobei kann ich helfen?")).to_be_visible()
        mobile_composer = frame.locator(".composer-region").bounding_box()
        assert abs(mobile_composer["y"]+mobile_composer["height"]-680) < 2, mobile_composer
        page.close()
        print("Ingress: HA-Admin ohne TRC-Token, Upload, Rollen, Header-Schutz und Desktop-Rahmenhöhe geprüft.")
    browser.close()

print("Chromium: Chat, Drag-and-drop, Quellen, mobile Wischgesten, Dokumenteinstieg, Darstellung und Verwaltung geprüft.")
