"""A loopback capability exposing selected CouchDB read APIs to the CLI."""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import re
from secrets import token_hex
from threading import Thread
from urllib.parse import quote, unquote, urlsplit

import httpx

READ_POST = {"_all_docs", "_bulk_get", "_changes"}
READ_GET = READ_POST | {"_design", "_security"}
CHECKPOINT = re.compile(r"_local/[A-Za-z0-9._+=/-]{1,180}")
LIMIT = 16 * 1024**2
LOCAL_METADATA = {"_local/obsydian_livesync_milestone","_local/obsidian_livesync_sync_parameters"}


class ProxyError(Exception):
    pass


@contextmanager
def serve(profile, ssl_context):
    checkpoints = {}
    denied = []
    secret_path = token_hex(24)
    base = profile.url.rstrip("/") + "/" + quote(profile.database, safe="")
    with httpx.Client(timeout=profile.timeout, verify=ssl_context, trust_env=False,
                      follow_redirects=False, auth=(profile.username,profile.password) if profile.username else None) as upstream:

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def answer(self, status, content):
                self.send_response(status)
                self.send_header("Content-Type","application/json")
                self.send_header("Content-Length",str(len(content)))
                self.end_headers()
                if self.command != "HEAD":
                    self.wfile.write(content)

            def document(self, data, status=200):
                self.answer(status,json.dumps(data,separators=(",",":")).encode())

            def body(self):
                length = int(self.headers.get("Content-Length",0))
                if not 0 <= length <= LIMIT or self.headers.get("Transfer-Encoding"):
                    raise ValueError
                return self.rfile.read(length) if length else b""

            def forward(self):
                try:
                    path = urlsplit(self.path)
                    if self.command == "GET" and path.path == f"/{secret_path}/" and not path.query:
                        response = upstream.get(profile.url.rstrip("/")+"/")
                        if response.is_redirect or len(response.content)>1024*1024:
                            raise ProxyError
                        self.answer(response.status_code,response.content)
                        return
                    prefix = f"/{secret_path}/{profile.database}"
                    if path.path != prefix and not path.path.startswith(prefix + "/"):
                        raise ValueError
                    raw = path.path[len(prefix):].lstrip("/")
                    target = unquote(raw,errors="strict")
                    if ("%" in target or "\\" in target or "?" in target or "#" in target or
                        any(segment in {".",".."} for segment in target.split("/")) or
                        any(ord(char) < 32 or ord(char) == 127 for char in target)):
                        raise ValueError
                    if CHECKPOINT.fullmatch(target):
                        if self.command in {"GET","HEAD"}:
                            record = checkpoints.get(target)
                            if record is None and target in LOCAL_METADATA:
                                response = upstream.get(base+"/"+target)
                                if response.is_redirect or len(response.content) > 1024*1024:
                                    raise ProxyError
                                self.answer(response.status_code,response.content)
                                return
                            self.document(record or {"error":"not_found"},200 if record else 404)
                            return
                        if self.command == "PUT":
                            if int(self.headers.get("Content-Length",0)) > 1024*1024:
                                raise ValueError
                            record = json.loads(self.body())
                            if (not isinstance(record,dict) or
                                (target not in LOCAL_METADATA and not set(record) <= {
                                    "_id","_rev","last_seq","session_id","replicator","version","history"
                                }) or len(checkpoints) > 512):
                                raise ValueError
                            record["_rev"] = "0-"+token_hex(8)
                            checkpoints[target] = record
                            self.document({"ok":True,"id":target,"rev":record["_rev"]},201)
                            return
                        raise ValueError
                    # A decoded segment is re-encoded here; there is no way to
                    # select another database or an administrative endpoint.
                    first = target.split("/")[0]
                    if self.command in {"GET","HEAD"}:
                        if first.startswith("_") and first not in READ_GET:
                            raise ValueError
                        if "/" in target and not (first == "_design" and len(target.split("/"))==2):
                            raise ValueError
                    elif self.command != "POST" or target not in READ_POST:
                        raise ValueError
                    data = self.body()
                    remote = base + ("/"+quote(target,safe="/" if first == "_design" else "") if target else "")
                    if path.query:
                        remote += "?"+path.query
                    with upstream.stream(self.command,remote,content=data,
                                         headers={"Accept":"application/json","Content-Type":"application/json"}) as response:
                        if response.is_redirect:
                            raise ProxyError
                        if self.command == "HEAD":
                            self.answer(response.status_code,b"")
                            return
                        packed = bytearray()
                        for piece in response.iter_bytes():
                            packed.extend(piece)
                            if len(packed) > LIMIT:
                                raise ProxyError
                        self.answer(response.status_code,packed)
                except (ValueError,TypeError):
                    denied.append(True)
                    self.document({"error":"forbidden"},403)
                except (httpx.HTTPError,ProxyError):
                    denied.append(True)
                    self.document({"error":"upstream_unavailable"},502)
                except (BrokenPipeError,ConnectionResetError):
                    return

            do_GET = do_HEAD = do_POST = do_PUT = do_DELETE = do_PATCH = forward

        server = ThreadingHTTPServer(("127.0.0.1",0),Handler)
        thread = Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/{secret_path}", upstream, base, denied
        finally:
            server.shutdown()
            server.server_close()
            thread.join()
