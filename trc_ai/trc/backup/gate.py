"""Coordinate the API, local workers and backup operations across processes."""
from contextlib import contextmanager
import fcntl
import json
from pathlib import Path

ROOT = Path("/data/config/backup")
JOURNAL = "restore.json"
PROJECTION = "projection.pending"


class Busy(Exception):
    pass


@contextmanager
def lock(exclusive=False, *, recovery=False, wait=False):
    ROOT.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (ROOT / "maintenance.intent").open("a+b") as entrance, (ROOT / "maintenance.lock").open("a+b") as file:
        mode = fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH
        try:
            fcntl.flock(entrance, mode | (0 if wait else fcntl.LOCK_NB))
            fcntl.flock(file, mode | (0 if wait else fcntl.LOCK_NB))
            if not exclusive:
                fcntl.flock(entrance, fcntl.LOCK_UN)
        except BlockingIOError as exc:
            raise Busy from exc
        if not recovery and (ROOT / JOURNAL).exists():
            raise Busy
        yield


class Maintenance:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        path = scope.get("path", "")
        if (scope["type"] != "http" or not path.startswith("/api/v1/")
                or path.startswith("/api/v1/admin/backup")
                or path == "/api/v1/admin/tau/events/stream"):
            # The persistent read-only TAU stream locks each database read,
            # rather than retaining a shared maintenance lock for its lifetime.
            await self.app(scope, receive, send)
            return
        try:
            with lock():
                await self.app(scope, receive, send)
        except Busy:
            body = json.dumps({"error": {"code": "maintenance",
                               "message": "TRC sichert Daten oder stellt sie wieder her. Bitte erneut versuchen."}}).encode()
            await send({"type": "http.response.start", "status": 503, "headers": [
                (b"content-type", b"application/json"), (b"cache-control", b"no-store"), (b"retry-after", b"5"),
            ]})
            await send({"type": "http.response.body", "body": body})
