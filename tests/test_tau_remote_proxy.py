"""Focused integration tests for the separate TAU Remote proxy."""
import json
import threading
import unittest
import sys
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tau_remote.app import RemoteError, api_route, create_server


class Backend(BaseHTTPRequestHandler):
    calls = []

    def log_message(self, *_):
        pass

    def _respond(self, status=200, payload=None):
        data = json.dumps(payload or {}).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.__class__.calls.append(("GET", self.path, self.headers.get("Authorization")))
        if self.path.startswith("/base/api/v1/admin/tau/state"):
            return self._respond(payload={"emotion": "curious", "memory_count": 4})
        return self._respond(payload={"status": "ok"})

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
        self.__class__.calls.append(("POST", self.path, self.headers.get("Authorization"), json.loads(body or b"{}")))
        return self._respond(201, {"granted": True, "id": "test-id"})


class RemoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        Backend.calls = []
        cls.backend = ThreadingHTTPServer(("127.0.0.1", 0), Backend)
        cls.backend_thread = threading.Thread(target=cls.backend.serve_forever, daemon=True)
        cls.backend_thread.start()
        cls.remote = create_server({"trc_ai_url": f"http://127.0.0.1:{cls.backend.server_port}/base",
                                    "trc_ai_admin_token": "secret-for-test"}, port=0)
        cls.remote_thread = threading.Thread(target=cls.remote.serve_forever, daemon=True)
        cls.remote_thread.start()
        cls.base = f"http://127.0.0.1:{cls.remote.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.remote.shutdown()
        cls.backend.shutdown()
        cls.remote.server_close()
        cls.backend.server_close()

    def request(self, path, method="GET", body=None, headers=None):
        data = json.dumps(body).encode() if body is not None else None
        request_headers = {"Content-Type": "application/json"} if body is not None else {}
        request_headers.update(headers or {})
        req = Request(self.base + path, data=data, method=method, headers=request_headers)
        try:
            with urlopen(req, timeout=3) as response:
                return response.status, response.read().decode()
        except HTTPError as exc:
            return exc.code, exc.read().decode()

    def test_ingress_ui_never_exposes_backend_secret(self):
        status, page = self.request("/", headers={"X-Ingress-Path": "/api/hassio_ingress/abc123"})
        self.assertEqual(status, 200)
        self.assertIn('<base href="/api/hassio_ingress/abc123/">', page)
        self.assertNotIn("secret-for-test", page)

    def test_reads_use_admin_token_server_side_and_fixed_route(self):
        status, body = self.request("/api/v1/admin/tau/state")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["emotion"], "curious")
        self.assertIn(("GET", "/base/api/v1/admin/tau/state", "Bearer secret-for-test"), Backend.calls)
        self.assertEqual(self.request("/anything")[0], 404)

    def test_write_needs_same_origin_marker_and_passes_grant(self):
        body = {"category": "art", "title": "Test", "content": "Inhalt"}
        status, _ = self.request("/api/v1/admin/tau/knowledge", "POST", body)
        self.assertEqual(status, 403)
        status, result = self.request("/api/v1/admin/tau/knowledge", "POST", body,
                                      {"X-TAU-Remote-Request": "1"})
        self.assertEqual(status, 201)
        self.assertTrue(json.loads(result)["granted"])
        self.assertEqual(Backend.calls[-1][2], "Bearer secret-for-test")
        self.assertEqual(Backend.calls[-1][3], body)

    def test_unknown_backend_route_and_cross_site_write_are_blocked(self):
        with self.assertRaises(RemoteError):
            api_route("GET", "/api/v1/admin/preferences", "")
        status, _ = self.request("/api/v1/admin/tau/control", "PUT", {"paused": True},
                                 {"X-TAU-Remote-Request": "1", "Sec-Fetch-Site": "cross-site"})
        self.assertEqual(status, 403)


if __name__ == "__main__":
    unittest.main(verbosity=2)
