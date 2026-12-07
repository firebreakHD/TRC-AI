"""Admin settings and authenticated read-only note preview."""
import asyncio
import os
from pathlib import Path
import re
import signal
from typing import Annotated, Literal

import httpx
import psycopg
from fastapi import Query, Request
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from starlette.concurrency import run_in_threadpool

from .. import storage
from ..rag.extract import Rejected
from ..rag.store import fingerprint, relative
from . import sync
from .worker import error_code


class VaultOptions(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ca: str | None = None
    timeout: int | None = None
    enabled: bool | None = None
    automatic: bool | None = None
    on_start: bool | None = None
    interval: int | None = None
    markdown: bool | None = None
    attachments: bool | None = None
    deletions: bool | None = None
    retry: bool | None = None
    include: list[str] | None = None
    exclude: list[str] | None = None
    indexing: bool | None = None
    allow_private: bool | None = None


class CreateVault(BaseModel):
    model_config = ConfigDict(extra="forbid")
    profile: sync.Profile
    synchronize: bool = False


class Setup(BaseModel):
    model_config = ConfigDict(extra="forbid")
    label: str = Field(min_length=1,max_length=100)
    setup_uri: str = Field(min_length=15,max_length=32000)
    setup_passphrase: str = Field(min_length=1,max_length=2048,pattern=r"^[^\r\n]+$")
    url: str = Field(default="",max_length=512)
    options: VaultOptions = Field(default_factory=VaultOptions)
    synchronize: bool = True


class Action(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: Literal["sync","pause","resume","reindex","rebuild","remove"]
    confirmed: bool = False


class Service(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: Literal["start","stop","restart"]


DETAIL = {
    "authentication":"Die CouchDB hat den Zugriff verweigert. Prüfe Benutzername und Passwort.",
    "couchdb_unavailable":"CouchDB ist nicht erreichbar oder das Zertifikat konnte nicht geprüft werden.",
    "couchdb_response":"Die ausgewählte CouchDB-Datenbank ist nicht lesbar.",
    "incompatible_couchdb":"Die Antwort gehört nicht zur ausgewählten CouchDB-Datenbank.",
    "ca_unavailable":"Die zusätzliche CA-Datei fehlt oder ist ungültig.",
    "cli_setup_failed":"Setup-URI und Setup-Passphrase prüfen.",
    "invalid_setup_uri":"Eine offizielle Obsidian-LiveSync-Setup-URI angeben.",
    "unsupported_remote":"Dieses LiveSync-Profil verwendet keinen CouchDB-Server.",
    "local_io":"Der lokale Obsidian-Speicher ist zurzeit nicht verfügbar.",
}


def install(app, authorize, read_model, require_database, ApiError):
    setup_limit = asyncio.Semaphore(1)
    def safe(call,*args):
        try:
            return call(*args)
        except (sync.SyncError,httpx.HTTPError,OSError,ValueError) as exc:
            code = error_code(exc)
            raise ApiError(422,code,DETAIL.get(code,"Die Obsidian-Konfiguration oder der Vault-Auftrag ist ungültig.")) from None

    def summary():
        profiles = []
        for vault in sync.vaults():
            if profile := sync.read_profile(vault):
                profiles.append(sync.public(vault,profile))
        try:
            require_database()
            with storage.connect() as conn:
                counts = {row[0]:row[1:] for row in conn.execute("""
                    SELECT split_part(j.path,'/',1), count(d.path) FILTER (WHERE d.digest=j.digest),
                           count(*) FILTER (WHERE j.state IN ('pending','running')),
                           count(*) FILTER (WHERE j.state='failed')
                    FROM rag_jobs j LEFT JOIN rag_documents d ON d.path=j.path
                    WHERE j.path LIKE 'obsidian-%' GROUP BY 1
                """)}
            unknown = (0,0,0)
        except (psycopg.Error,ApiError):
            counts = {}
            unknown = (None,None,None)
        for profile in profiles:
            profile["indexed"],profile["pending"],profile["index_errors"] = counts.get("obsidian-"+profile["id"], unknown)
        worker = sync.load_json(sync.ROOT/"worker.json",{})
        worker.pop("pid",None)
        control = sync.load_json(sync.ROOT/"control.json",{})
        worker["paused"] = bool(control.get("paused"))
        worker["queued"] = sum((sync.location(item["id"])/"queue.json").exists() for item in profiles)
        worker["last_success"] = max((item["last_success"] for item in profiles if item["last_success"]),default=None)
        return {"vaults":profiles,"worker":worker}

    def import_profile(command, save, decode_only):
        fields = sync.setup_uri(command.setup_uri,command.setup_passphrase)
        values = {**fields, **command.options.model_dump(exclude_none=True), "label":command.label,
                  "url":command.url or fields["url"]}
        profile = sync.Profile.model_validate(values)
        if not decode_only:
            sync.connection_test(profile)
        if save:
            return persist(sync.uuid4().hex, profile, command.synchronize)
        return sync.public("0"*32,profile)

    def persist(vault, profile, synchronize=True):
        with sync.locked():
            path = sync.location(vault)
            if (path/"removed.json").exists():
                raise sync.SyncError("unknown_vault")
            if len(sync.vaults()) >= 64 and not path.exists():
                raise sync.SyncError("vault_limit")
            initial = not (path/"profile.json").exists()
            sync.save_json(path/"profile.json",profile.model_dump())
            if not synchronize and initial:
                from time import time
                sync.save_json(path/"status.json", {"state":"idle", "next":time() + profile.interval})
            if profile.enabled and synchronize:
                sync.save_json(path/"queue.json",{"requested":True})
        return sync.public(vault,profile)

    @app.get("/api/v1/admin/obsidian")
    async def list_vaults(request: Request):
        await authorize(request,"admin")
        return await run_in_threadpool(safe,summary)

    @app.post("/api/v1/admin/obsidian/setup")
    async def setup(request: Request, preview: bool=True, decode_only: bool=False):
        await authorize(request,"admin")
        command = await read_model(request,Setup)
        if decode_only and not preview:
            raise ApiError(422,"invalid_setup","Eine reine Vorschau speichert kein Profil.")
        async with setup_limit:
            return await run_in_threadpool(safe,import_profile,command,not preview,decode_only)

    @app.post("/api/v1/admin/obsidian/configure")
    async def configure(request: Request):
        await authorize(request,"admin")
        command = await read_model(request,CreateVault)
        await run_in_threadpool(safe,sync.connection_test,command.profile)
        return await run_in_threadpool(safe,persist,sync.uuid4().hex,command.profile,command.synchronize)

    @app.post("/api/v1/admin/obsidian")
    async def add(request: Request):
        await authorize(request,"admin")
        profile = await read_model(request,sync.Profile)
        return await run_in_threadpool(safe,persist,sync.uuid4().hex,profile)

    @app.put("/api/v1/admin/obsidian/{vault}")
    async def change(request: Request,vault: str):
        await authorize(request,"admin")
        prior = sync.read_profile(vault) if sync.VAULT_ID.fullmatch(vault) else None
        if prior is None:
            raise ApiError(404,"unknown_vault","Vault nicht gefunden.")
        command = await read_model(request,Edit)
        merged = {**prior.model_dump(),**command.profile}
        profile = await run_in_threadpool(safe,sync.Profile.model_validate,merged)
        return await run_in_threadpool(safe,persist,vault,profile,command.synchronize)

    def action_now(vault,command):
        with sync.locked():
            root = sync.location(vault)
            profile = sync.read_profile(vault)
            if not profile:
                raise ApiError(404,"unknown_vault","Vault nicht gefunden.")
            if command.action in {"rebuild","remove"} and not command.confirmed:
                raise ApiError(409,"confirm_local","Den lokalen Vorgang ausdrücklich bestätigen.")
            state = sync.load_json(root/"status.json",{})
            if command.action in {"pause","resume"}:
                sync.save_json(root/"status.json",{**state,"paused":command.action=="pause","next":0})
            elif command.action == "remove":
                sync.save_json(root/"removed.json",{"at":sync.timestamp()})
                (root/"profile.json").unlink(missing_ok=True)
            elif command.action == "reindex":
                require_database()
                with storage.connect() as connection:
                    connection.execute("""UPDATE rag_jobs SET state='pending',attempts=0,available_at=now(),
                                          error_code=NULL WHERE starts_with(path,%s) AND state<>'running'""",
                                       ("obsidian-"+vault+"/",))
            else:
                if not profile.enabled or state.get("paused"):
                    raise ApiError(409,"vault_paused","Vault zuerst aktivieren und fortsetzen.")
                sync.save_json(root/"queue.json",{"force":command.action=="rebuild"})
            return {"accepted":True}

    @app.post("/api/v1/admin/obsidian/{vault}/action")
    async def action(request: Request,vault: str):
        await authorize(request,"admin")
        command = await read_model(request,Action)
        return await run_in_threadpool(safe,action_now,vault,command)

    @app.post("/api/v1/admin/obsidian/test")
    async def draft_test(request: Request):
        await authorize(request,"admin")
        command = await read_model(request,Draft)
        prior = sync.read_profile(command.vault) if command.vault else None
        values = {**(prior.model_dump() if prior else {}),**command.profile}
        profile = await run_in_threadpool(safe,sync.Profile.model_validate,values)
        await run_in_threadpool(safe,sync.connection_test,profile)
        return {"reachable":True}

    @app.post("/api/v1/admin/obsidian/{vault}/test")
    async def test(request: Request,vault: str):
        await authorize(request,"admin")
        profile = await run_in_threadpool(safe,sync.read_profile,vault)
        if not profile:
            raise ApiError(404,"unknown_vault","Vault nicht gefunden.")
        await run_in_threadpool(safe,sync.connection_test,profile)
        return {"reachable":True}

    @app.post("/api/v1/admin/obsidian-service")
    async def service(request: Request):
        await authorize(request,"admin")
        command = await read_model(request,Service)
        await run_in_threadpool(safe,sync.save_json,sync.ROOT/"control.json",{"paused":command.action=="stop"})
        if command.action=="restart":
            status = sync.load_json(sync.ROOT/"worker.json",{})
            pid = status.get("pid")
            try:
                if type(pid) is int and Path(f"/proc/{pid}/cmdline").read_bytes().split(b"\0")[1:3] == [b"-m",b"trc.obsidian.worker"]:
                    os.kill(pid,signal.SIGTERM)
            except ProcessLookupError:
                pass
            except FileNotFoundError:
                pass
        return {"accepted":True}

    def preview_note(path):
        try:
            prefix, _, name = relative(path).partition("/")
        except Rejected:
            raise ApiError(404,"unknown_note","Notizvorschau nicht verfügbar.") from None
        if not re.fullmatch(r"obsidian-[0-9a-f]{32}",prefix) or not name.lower().endswith(".md"):
            raise ApiError(404,"unknown_note","Notizvorschau nicht verfügbar.")
        root = dict(sync.source_roots()).get(prefix)
        if root is None or not sync.index_permitted(path):
            raise ApiError(404,"unknown_note","Notizvorschau nicht verfügbar.")
        try:
            _,data = fingerprint(root,name,load=True)
        except (OSError,Rejected):
            raise ApiError(404,"unknown_note","Notizvorschau nicht verfügbar.") from None
        return {"path":name,"text":data[:64000].decode("utf-8","replace"),"truncated":len(data)>64000}

    @app.get("/api/v1/intelligence/obsidian-note")
    async def note(request: Request,path: Annotated[str,Query(max_length=1500)]):
        await authorize(request,"admin","chat")
        return await run_in_threadpool(safe,preview_note,path)


class Edit(BaseModel):
    model_config = ConfigDict(extra="forbid")
    profile: dict = Field(max_length=45)
    synchronize: bool = False


class Draft(Edit):
    vault: str | None = Field(default=None,pattern=r"^[0-9a-f]{32}$")
