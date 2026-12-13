"""Small, same-origin authenticated proxy and PWA for the existing TRC-AI API."""
from __future__ import annotations

import json
import html
import os
import re
import signal
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, quote, urlencode, urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


STATIC = Path(__file__).with_name("static")
OPTIONS_PATH = Path(os.environ.get("TAU_REMOTE_OPTIONS", "/data/options.json"))
MAX_BODY = 32 * 1024
MAX_RESPONSE = 1024 * 1024
CATEGORY = re.compile(r"^[a-z][a-z0-9_-]{0,47}$")
JOB_ID = re.compile(r"^[0-9a-fA-F-]{36}$")
NO_REDIRECT = build_opener(type("NoRedirect", (HTTPRedirectHandler,), {
    "redirect_request": lambda self, req, fp, code, msg, headers, newurl: None,
})())


class RemoteError(Exception):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


def load_options() -> dict:
    try:
        values = json.loads(OPTIONS_PATH.read_text())
    except (OSError, json.JSONDecodeError):
        values = {}
    return {
        "trc_ai_url": str(values.get("trc_ai_url", "")).strip(),
        "trc_ai_admin_token": str(values.get("trc_ai_admin_token", "")),
    }


def validate_upstream(base: str) -> str:
    parsed = urlsplit(base)
    if (parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username
            or parsed.password or parsed.query or parsed.fragment):
        raise RemoteError(503, "upstream_configuration", "TRC-AI-URL muss eine HTTP(S)-Basisadresse ohne Zugangsdaten sein.")
    try:
        _ = parsed.port
    except ValueError as exc:
        raise RemoteError(503, "upstream_configuration", "Der Port der TRC-AI-URL ist ungültig.") from exc
    return urlunsplit((parsed.scheme, parsed.netloc, parsed.path.rstrip("/"), "", ""))


def ingress_relative_path(handler: BaseHTTPRequestHandler) -> tuple[str, str]:
    """Return the app-local path and the Supervisor ingress base for relative PWA URLs."""
    raw = urlsplit(handler.path)
    path = raw.path
    ingress = handler.headers.get("X-Ingress-Path", "").rstrip("/")
    if ingress and (not re.fullmatch(r"/[A-Za-z0-9_/-]+", ingress) or ".." in ingress.split("/")):
        ingress = ""
    if ingress and (path == ingress or path.startswith(ingress + "/")):
        path = path[len(ingress):] or "/"
    if not path.startswith("/") or "\\" in path or "\x00" in path:
        raise RemoteError(400, "invalid_path", "Ungültiger Pfad.")
    return path, ingress + "/" if ingress else "./"


def api_route(method: str, path: str, query: str) -> tuple[str, str]:
    """Allow only the TAU Remote's required routes; never proxy arbitrary URLs."""
    allowed_get = {
        "/api/v1/admin/tau/state",
        "/api/v1/admin/tau/knowledge",
        "/api/v1/admin/tau/events",
        "/api/v1/intelligence/jobs",
        "/api/v1/system/status",
    }
    if method == "GET" and path in allowed_get:
        params = parse_qs(query, keep_blank_values=True, strict_parsing=False)
        if path.endswith("/knowledge"):
            search = params.get("query", [""])[0][:150]
            category = params.get("category", [""])[0][:48]
            if category and not CATEGORY.fullmatch(category):
                raise RemoteError(400, "invalid_category", "Ungültige Wissenskategorie.")
            clean = {"query": search}
            if category:
                clean["category"] = category
            return path, urlencode(clean)
        if path.endswith("/events"):
            limit_text = params.get("limit", ["30"])[0]
            if not limit_text.isdigit() or not 1 <= int(limit_text) <= 100:
                raise RemoteError(400, "invalid_limit", "Das Ereignislimit muss zwischen 1 und 100 liegen.")
            return path, urlencode({"limit": limit_text})
        return path, ""
    if method == "POST" and path in {
        "/api/v1/admin/tau/knowledge",
        "/api/v1/admin/tau/knowledge/delete",
    }:
        return path, ""
    if method == "PUT" and path == "/api/v1/admin/tau/control":
        return path, ""
    match = re.fullmatch(r"/api/v1/intelligence/jobs/([0-9a-fA-F-]{36})/cancel", path)
    if method == "POST" and match and JOB_ID.fullmatch(match.group(1)):
        return path, ""
    raise RemoteError(404, "route_not_found", "Diese TAU-Remote-Route ist nicht freigegeben.")


def upstream_request(options: dict, method: str, path: str, query: str, body: bytes | None) -> tuple[int, bytes]:
    base = validate_upstream(options.get("trc_ai_url", ""))
    token = options.get("trc_ai_admin_token", "")
    if not token:
        raise RemoteError(503, "admin_token_missing", "Der administrative TRC-AI-Token fehlt in der Add-on-Konfiguration.")
    url = base + path + ("?" + query if query else "")
    headers = {"Authorization": "Bearer " + token, "Accept": "application/json"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    request = Request(url, data=body, headers=headers, method=method)
    try:
        with NO_REDIRECT.open(request, timeout=8) as response:
            data = response.read(MAX_RESPONSE + 1)
            if len(data) > MAX_RESPONSE:
                raise RemoteError(502, "upstream_response_too_large", "TRC-AI hat eine zu große Antwort geliefert.")
            if response.headers.get_content_type() != "application/json":
                raise RemoteError(502, "upstream_invalid_response", "TRC-AI hat keine JSON-Antwort geliefert.")
            return response.status, data
    except HTTPError as exc:
        if 300 <= exc.code < 400:
            raise RemoteError(502, "upstream_redirect_blocked", "Eine Weiterleitung des TRC-AI-Backends wurde blockiert.") from None
        data = exc.read(MAX_RESPONSE + 1)
        if len(data) > MAX_RESPONSE:
            raise RemoteError(502, "upstream_response_too_large", "TRC-AI hat eine zu große Antwort geliefert.") from None
        if exc.headers.get_content_type() == "application/json":
            return exc.code, data
        raise RemoteError(502, "upstream_invalid_response", "TRC-AI hat eine ungültige Fehlerantwort geliefert.") from None
    except (URLError, TimeoutError, OSError) as exc:
        raise RemoteError(502, "upstream_unavailable", "TRC-AI ist unter der konfigurierten Adresse nicht erreichbar.") from exc


class RemoteHandler(BaseHTTPRequestHandler):
    server_version = "TAU-Remote/0.1"
    sys_version = ""
    options: dict

    def log_message(self, fmt, *args):
        # Do not log request paths, query strings, tokens, or user submitted content.
        print("tau-remote: " + (fmt % args).split("?")[0], flush=True)

    def send_bytes(self, status: int, data: bytes, content_type: str, cache: str = "no-store"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", cache)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        self.send_header("Content-Security-Policy", "default-src 'self'; connect-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; base-uri 'self'; form-action 'self'; frame-ancestors 'self'")
        self.end_headers()
        self.wfile.write(data)

    def send_error_json(self, error: RemoteError):
        data = json.dumps({"error": {"code": error.code, "message": error.message}}, ensure_ascii=False).encode()
        self.send_bytes(error.status, data, "application/json; charset=utf-8")

    def local_path(self) -> tuple[str, str, str]:
        raw = urlsplit(self.path)
        path, base = ingress_relative_path(self)
        return path, raw.query, base

    def do_GET(self):
        try:
            path, query, base = self.local_path()
            if path == "/healthz":
                return self.send_bytes(200, b'{"status":"ok"}', "application/json")
            assets = {
                "/app.js": ("app.js", "text/javascript; charset=utf-8"),
                "/style.css": ("style.css", "text/css; charset=utf-8"),
                "/manifest.webmanifest": ("manifest.webmanifest", "application/manifest+json"),
                "/sw.js": ("sw.js", "text/javascript; charset=utf-8"),
                "/tau.svg": ("tau.svg", "image/svg+xml"),
            }
            if path in {"/", "/index.html"}:
                document = (STATIC / "index.html").read_text().replace(
                    '<base href="./">', f'<base href="{html.escape(base, quote=True)}">')
                return self.send_bytes(200, document.encode(), "text/html; charset=utf-8")
            if path in assets:
                file_name, media_type = assets[path]
                return self.send_bytes(200, (STATIC / file_name).read_bytes(), media_type, "public, max-age=300")
            api_path, api_query = api_route("GET", path, query)
            status, data = upstream_request(self.server.options, "GET", api_path, api_query, None)
            self.send_bytes(status, data, "application/json; charset=utf-8")
        except RemoteError as error:
            self.send_error_json(error)
        except (OSError, UnicodeError) as error:
            self.send_error_json(RemoteError(500, "remote_internal_error", "Die Fernbedienung konnte die Anfrage nicht verarbeiten."))

    def do_POST(self):
        self.proxy_write("POST")

    def do_PUT(self):
        self.proxy_write("PUT")

    def proxy_write(self, method: str):
        try:
            if self.headers.get("X-TAU-Remote-Request") != "1":
                raise RemoteError(403, "request_marker_required", "Schreibaktionen müssen von der TAU-Remote-Oberfläche kommen.")
            if self.headers.get("Sec-Fetch-Site", "") == "cross-site":
                raise RemoteError(403, "cross_site_request", "Cross-Site-Schreibaktionen sind gesperrt.")
            path, query, _ = self.local_path()
            api_path, api_query = api_route(method, path, query)
            if self.headers.get_content_type() != "application/json":
                raise RemoteError(415, "json_required", "Für diese Aktion ist JSON erforderlich.")
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError as exc:
                raise RemoteError(400, "invalid_content_length", "Ungültige Anfragegröße.") from exc
            if length < 1 or length > MAX_BODY:
                raise RemoteError(413, "request_too_large", "Die Anfrage darf höchstens 32 KiB groß sein.")
            body = self.rfile.read(length)
            try:
                parsed = json.loads(body)
            except (json.JSONDecodeError, UnicodeDecodeError) as exc:
                raise RemoteError(400, "invalid_json", "Die Anfrage enthält ungültiges JSON.") from exc
            if not isinstance(parsed, dict):
                raise RemoteError(400, "invalid_json_object", "Die Anfrage muss ein JSON-Objekt enthalten.")
            status, data = upstream_request(self.server.options, method, api_path, api_query, body)
            self.send_bytes(status, data, "application/json; charset=utf-8")
        except RemoteError as error:
            self.send_error_json(error)
        except OSError:
            self.send_error_json(RemoteError(500, "remote_internal_error", "Die Fernbedienung konnte die Anfrage nicht verarbeiten."))


class RemoteServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address, options):
        self.options = options
        super().__init__(address, RemoteHandler)


def create_server(options: dict | None = None, host: str = "127.0.0.1", port: int = 8099) -> RemoteServer:
    return RemoteServer((host, port), options if options is not None else load_options())


def main():
    server = create_server(host="0.0.0.0")
    signal.signal(signal.SIGTERM, lambda *_: threading.Thread(target=server.shutdown, daemon=True).start())
    print("TAU Remote server listening on port 8099", flush=True)
    try:
        server.serve_forever(poll_interval=0.5)
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
