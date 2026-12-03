"""Test-only Ingress proxy on the Supervisor address of an isolated Docker network."""
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import sys
from urllib.parse import urlsplit

BACKEND = sys.argv[1]
PREFIX = "/api/hassio_ingress/"
USER = "0123456789abcdef" * 2


class Ingress(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def forward(self):
        if self.path == "/":
            body = (
                b'<!doctype html><meta charset="utf-8"><title>Ingress fixture</title>'
                b'<meta name="viewport" content="width=device-width,initial-scale=1">'
                b'<style>html,body,iframe{width:100%;height:100%;margin:0;border:0;display:block}</style>'
                b'<iframe title="TRC-AI" src="/api/hassio_ingress/admin/"></iframe>'
            )
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)
            return
        path = urlsplit(self.path)
        if not path.path.startswith(PREFIX):
            self.send_error(404)
            return
        role, _, target = path.path.removeprefix(PREFIX).partition("/")
        headers = {
            name: self.headers[name] for name in ("Authorization", "Content-Type", "X-TRC-UI", "Sec-Fetch-Site")
            if name in self.headers
        }
        headers["X-Remote-User-Id"] = USER
        if role in {"admin", "member"}:
            headers["X-Remote-User-Groups"] = "system-admin" if role == "admin" else "system-users"
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        upstream = HTTPConnection(BACKEND, 8099, timeout=40)
        try:
            target = "/" + target + ("?" + path.query if path.query else "")
            upstream.request(self.command, target, body=body, headers=headers)
            response = upstream.getresponse()
            self.send_response(response.status)
            for name in ("Content-Type", "Cache-Control", "Content-Security-Policy"):
                if value := response.getheader(name):
                    self.send_header(name, value)
            self.end_headers()
            if response.headers.get_content_type() == "text/event-stream":
                for line in response:
                    self.wfile.write(line)
                    self.wfile.flush()
            else:
                self.wfile.write(response.read())
        except (BrokenPipeError, ConnectionResetError):
            pass
        finally:
            upstream.close()

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = forward


ThreadingHTTPServer(("0.0.0.0", 8097), Ingress).serve_forever()
