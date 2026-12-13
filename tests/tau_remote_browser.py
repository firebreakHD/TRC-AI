"""Browser checks for TAU Remote's responsive controls and API wiring."""
import json
import os
import sys
import threading
from pathlib import Path
from os import makedirs
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tau_remote.app import create_server  # noqa: E402


def main():
    state = {"emotion": "curious", "motivation": {"knowledge_acquisition": 2},
             "autonomy_paused": False, "dream_enabled": False, "memory_count": 1}
    calls = []
    server = create_server({"trc_ai_url": "http://unused.invalid", "trc_ai_admin_token": "never-in-browser"}, port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with sync_playwright() as playwright:
            browser_path = "/usr/bin/chromium"
            launch = {"headless": True, "args": ["--no-sandbox"]}
            if Path(browser_path).exists():
                launch["executable_path"] = browser_path
            browser = playwright.chromium.launch(**launch)
            page = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)

            def backend(route):
                request = route.request
                path = urlsplit(request.url).path
                method = request.method
                calls.append((method, path))
                status, payload = 200, {}
                if path.endswith("/admin/tau/state"):
                    payload = state.copy()
                elif method == "GET" and path.endswith("/admin/tau/knowledge"):
                    payload = {"entries": [{"id": "123e4567-e89b-12d3-a456-426614174000",
                                             "category": "kunst", "title": "Testwissen",
                                             "content": "Gespeicherter Testinhalt", "created_at": "2026-12-13T12:00:00Z"}]}
                elif path.endswith("/admin/tau/knowledge/delete"):
                    payload = {"deleted": True, "verified": True}
                elif method == "GET" and path.endswith("/admin/tau/events"):
                    payload = {"events": [{"event_type": "knowledge_granted", "payload": {"category": "kunst"}, "created_at": "2026-12-13T12:00:00Z"}]}
                elif method == "GET" and path.endswith("/intelligence/jobs"):
                    payload = {"jobs": [{"id": "123e4567-e89b-12d3-a456-426614174000", "state": "queued", "profile": "tau", "created_at": "2026-12-13T12:00:00Z"}]}
                elif path.endswith("/cancel"):
                    payload = {"cancelled": True}
                elif method == "GET" and path.endswith("/system/status"):
                    payload = {"resources": {"visible_cpu_count": 4, "system_memory_available_bytes": 536870912}}
                elif method == "PUT" and path.endswith("/admin/tau/control"):
                    payload = json.loads(request.post_data or "{}")
                    state.update(payload)
                    if "paused" in payload:
                        state["autonomy_paused"] = payload["paused"]
                elif method == "POST" and path.endswith("/admin/tau/knowledge"):
                    status, payload = 201, {"granted": True, "id": "new-test-id"}
                return route.fulfill(status=status, content_type="application/json", body=json.dumps(payload))

            page.route("**/api/v1/**", backend)
            page.goto(f"http://127.0.0.1:{server.server_port}/", wait_until="networkidle")
            assert page.title() == "TAU Remote"
            assert page.get_by_text("Simulierter Zustand: curious", exact=False).is_visible()
            assert page.get_by_text("Gespeicherter Testinhalt").is_visible()
            assert page.get_by_text("512.0 MB").is_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")

            page.locator("#pause").click()
            expect(page.locator("#pause")).to_have_text("Autonomie fortsetzen")
            assert ("PUT", "/api/v1/admin/tau/control") in calls
            page.locator("#grant [name=title]").fill("Neu")
            page.locator("#grant [name=content]").fill("Gespeicherter Inhalt")
            page.locator("#grant button").click()
            expect(page.locator("#notice")).to_contain_text("Wissen hinzugefügt")
            page.on("dialog", lambda dialog: dialog.accept("Vom Browser geprüfter Löschtest"))
            page.get_by_role("button", name="Wissen löschen").click()
            assert ("POST", "/api/v1/admin/tau/knowledge/delete") in calls
            screenshot_dir = Path(os.environ.get("TAU_REMOTE_SCREENSHOT_DIR", "/tmp"))
            makedirs(screenshot_dir, exist_ok=True)
            page.screenshot(path=str(screenshot_dir / "tau-remote-mobile.png"), full_page=True)

            page.set_viewport_size({"width": 1440, "height": 900})
            page.reload(wait_until="networkidle")
            assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
            page.screenshot(path=str(screenshot_dir / "tau-remote-desktop.png"), full_page=True)
            assert "never-in-browser" not in page.content()
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
    print("TAU Remote: responsive Chromium-Ansichten und Admin-Aktionen geprüft.")


if __name__ == "__main__":
    main()
