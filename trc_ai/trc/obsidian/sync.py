"""Persistent vault profiles and atomic exports from the official LiveSync CLI."""
from contextlib import contextmanager
from datetime import UTC, datetime
import fcntl
from fnmatch import fnmatchcase
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import resource
import shutil
import ssl
import stat
import subprocess
import tempfile
from time import monotonic
from typing import Annotated
from urllib.parse import urlsplit
from uuid import uuid4

import httpx
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from .proxy import ProxyError, serve

ROOT = Path(os.environ.get("TRC_OBSIDIAN_ROOT","/data/obsidian"))
BUNDLE = Path(os.environ.get("TRC_LIVESYNC_BUNDLE","/opt/livesync/dist/index.cjs"))
DECODER = Path(os.environ.get("TRC_LIVESYNC_DECODER","/opt/livesync/setup-decoder.cjs"))
VAULT_ID = re.compile(r"[0-9a-f]{32}")
DB = r"^[a-z][a-z0-9_$()+-]{0,119}$"
SECRET_KEYS = {"password","passphrase","idDerivationKey","setup_uri","setup_passphrase"}
ATTACHMENTS = {".txt",".pdf",".docx",".xlsx",".csv",".tsv",".png",".jpg",".jpeg",".tif",".tiff"}
SKIP = re.compile(r"(^\.|-livesync-v2(?:$|-)|(?:[._-]|^)(?:credentials?|secrets?|passwords?|settings|config)(?:[._-]|$))", re.I)
MAX_FILES = 4000
MAX_BYTES = 2 * 1024**3


class SyncError(Exception):
    pass


class ExportError(SyncError):
    def __init__(self, code, exit_code=None):
        super().__init__(code)
        self.diagnostic = {"phase": "export", "exit_code": exit_code}


class Profile(BaseModel):
    model_config = ConfigDict(extra="forbid")
    label: Annotated[str, Field(min_length=1,max_length=100)]
    url: Annotated[str, Field(min_length=8,max_length=512)]
    database: Annotated[str, Field(pattern=DB)]
    username: Annotated[str, Field(max_length=180)] = ""
    password: Annotated[str, Field(max_length=2048)] = ""
    encrypt: bool = False
    passphrase: Annotated[str, Field(max_length=2048)] = ""
    usePathObfuscation: bool = False
    useDynamicIterationCount: bool = False
    encryptInternalMetadata: bool = True
    handleFilenameCaseSensitive: bool = False
    doNotUseFixedRevisionForChunks: bool = True
    usePluginSyncV2: bool = True
    E2EEAlgorithm: str = Field(default="v2",pattern=r"^(?:v1|v2)$")
    idDerivationVersion: int = Field(default=0,ge=0,le=1)
    idDerivationKey: str = Field(default="",max_length=256)
    pathNormalizationVersion: int = Field(default=0,ge=0,le=1)
    enableCompression: bool = False
    useEden: bool = False
    hashAlg: str = Field(default="xxhash64",pattern=r"^[a-zA-Z0-9_-]{1,32}$")
    chunkSplitterVersion: str = Field(default="",pattern=r"^(?:|v1|v2|v3-rabin-karp)$")
    minimumChunkSize: int | None = Field(default=None,ge=1,le=1048576)
    customChunkSize: float | None = Field(default=None,ge=0,le=100)
    enableChunkSplitterV2: bool | None = None
    readChunksOnline: bool | None = None
    ca: str = Field(default="",pattern=r"^(?:[A-Za-z0-9_-][A-Za-z0-9._-]{0,95}\.pem)?$")
    timeout: int = Field(default=15,ge=3,le=60)
    enabled: bool = True
    automatic: bool = True
    on_start: bool = True
    interval: int = Field(default=60,ge=30,le=86400)
    indexing: bool = True
    allow_private: bool = False
    markdown: bool = True
    attachments: bool = False
    deletions: bool = True
    retry: bool = True
    include: list[str] = Field(default_factory=list,max_length=32)
    exclude: list[str] = Field(default_factory=list,max_length=32)

    @field_validator("url")
    @classmethod
    def validate_url(cls,value):
        parts = urlsplit(value)
        if (parts.scheme not in {"https","http"} or not parts.hostname or parts.username is not None
                or parts.password is not None or parts.query or parts.fragment or parts.port == 0
                or any(c.isspace() or c in "\\%?#" for c in value) or any(
                    part in {".",".."} for part in parts.path.split("/"))):
            raise ValueError("Ungültige CouchDB-Basisadresse")
        return value.rstrip("/")

    @field_validator("include","exclude")
    @classmethod
    def patterns(cls,values):
        for value in values:
            if not value or len(value) > 200 or value.startswith("/") or "\\" in value or ".." in value.split("/"):
                raise ValueError("Nur relative Muster im Vault zulässig")
        return values

    @model_validator(mode="after")
    def encryption(self):
        if self.password and not self.username:
            raise ValueError("Benutzername zum CouchDB-Passwort angeben")
        if self.encrypt and not self.passphrase or self.usePathObfuscation and not self.encrypt:
            raise ValueError("Verschlüsselungsoptionen und Passphrase prüfen")
        if not (self.markdown or self.attachments):
            raise ValueError("Mindestens eine Dokumentart auswählen")
        return self


UPSTREAM = ("encrypt","passphrase","usePathObfuscation","useDynamicIterationCount","encryptInternalMetadata",
            "handleFilenameCaseSensitive","doNotUseFixedRevisionForChunks","chunkSplitterVersion",
            "minimumChunkSize","customChunkSize","enableChunkSplitterV2","readChunksOnline",
            "usePluginSyncV2","E2EEAlgorithm","idDerivationVersion","idDerivationKey",
            "pathNormalizationVersion","enableCompression","useEden","hashAlg")


def timestamp():
    return datetime.now(UTC).isoformat()


def load_json(path, default=None):
    try:
        return json.loads(path.read_bytes())
    except FileNotFoundError:
        return default


def save_json(path, data):
    path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    fd, filename = tempfile.mkstemp(dir=path.parent,prefix=".write-")
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as file:
            json.dump(data,file,ensure_ascii=False)
            file.flush()
            os.fsync(file.fileno())
        os.replace(filename,path)
    finally:
        Path(filename).unlink(missing_ok=True)


@contextmanager
def locked():
    ROOT.mkdir(mode=0o700,parents=True,exist_ok=True)
    with (ROOT / ".lock").open("a") as guard:
        fcntl.flock(guard,fcntl.LOCK_EX)
        yield


def location(vault):
    if not VAULT_ID.fullmatch(vault):
        raise SyncError("unknown_vault")
    return ROOT / "vaults" / vault


def read_profile(vault):
    data = load_json(location(vault)/"profile.json")
    return Profile.model_validate(data) if data else None


def vaults():
    return sorted(item.name for item in (ROOT/"vaults").glob("*") if VAULT_ID.fullmatch(item.name))


def current(vault):
    record = load_json(location(vault)/"current.json")
    if isinstance(record, dict) and VAULT_ID.fullmatch(str(record.get("generation", ""))):
        return record
    return None


def source_roots():
    for vault in vaults():
        if (location(vault)/"removed.json").exists():
            continue
        info = current(vault)
        if info and (root := location(vault)/"snapshots"/info["generation"]).is_dir():
            yield "obsidian-"+vault,root


def public(vault, profile):
    body = profile.model_dump(exclude=SECRET_KEYS)
    state = load_json(location(vault)/"status.json",{})
    snapshot = current(vault) or {}
    return {"id":vault,**body,"has_password":bool(profile.password),"has_passphrase":bool(profile.passphrase),
            "sync":state,"files":len(snapshot.get("files",{})),"bytes":snapshot.get("bytes",0),
            "last_success":snapshot.get("verified_at"),"last_seconds":snapshot.get("seconds"),
            "export_peak_kib":snapshot.get("child_peak_kib")}


def context(profile):
    ca = Path("/ssl")/profile.ca if profile.ca else None
    if ca and (ca.resolve().parent != Path("/ssl").resolve() or not ca.is_file()):
        raise SyncError("ca_unavailable")
    try:
        ctx = ssl.create_default_context()
        if ca:
            ctx.load_verify_locations(cafile=str(ca))
        return ctx
    except OSError:
        raise SyncError("ca_unavailable") from None


def inventory(client, url, database):
    response = client.get(url)
    response.raise_for_status()
    data = response.json()
    if data.get("db_name") != database or not isinstance(data.get("update_seq"),(str,int)):
        raise SyncError("incompatible_couchdb")
    return data["update_seq"]


def connection_test(profile):
    with httpx.Client(timeout=profile.timeout,verify=context(profile),trust_env=False,
                      follow_redirects=False,auth=(profile.username,profile.password) if profile.username else None) as client:
        inventory(client,profile.url+"/"+profile.database,profile.database)


def cli(state, settings, target, adapter):
    wrapper = Path(__file__).with_name("cli.cjs")
    with tempfile.TemporaryFile(dir=state) as diagnostics:
        try:
            child = subprocess.run(
                ["node","--max-old-space-size=640","--permission","--allow-addons","--allow-fs-read=/etc/alpine-release",
                 f"--allow-fs-read={BUNDLE.parent.parent}",f"--allow-fs-read={wrapper}",
                 f"--allow-fs-read={state}",f"--allow-fs-write={state}",str(wrapper),
                 str(BUNDLE),str(state),str(settings),str(target),adapter],
                stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=diagnostics,
                timeout=420,check=False,cwd=state,
                env={"PATH":os.environ.get("PATH","/usr/bin:/usr/local/bin"),"HOME":str(state),"LANG":"C.UTF-8"},
            )
        except subprocess.TimeoutExpired:
            raise ExportError("cli_timeout") from None
        if child.returncode != 0:
            end = diagnostics.seek(0,os.SEEK_END)
            diagnostics.seek(max(0,end-65536))
            text = diagnostics.read().lower()
            if b"some mismatches have been detected" in text:
                raise ExportError("livesync_settings_mismatch", child.returncode)
            if any(marker in text for marker in (b"cannot decrypt",b"decryption failed",b"unsupported e2ee",b"decrypting error")):
                raise ExportError("livesync_decryption", child.returncode)
            if child.returncode == -9 or b"heap out of memory" in text:
                raise ExportError("cli_resource_limit", child.returncode)
            if b"eacces" in text or b"enospc" in text or b"erofs" in text:
                raise ExportError("cli_local_storage", child.returncode)
            if any(marker in text for marker in (b"econnreset", b"econnrefused", b"etimedout", b"enotfound")):
                raise ExportError("cli_connection", child.returncode)
            raise ExportError("cli_fetch_failed", child.returncode)


def setup_uri(uri, passphrase):
    parts = urlsplit(uri)
    if parts.scheme != "obsidian" or parts.netloc != "setuplivesync" or parts.path not in ("","/") or not parts.query:
        raise SyncError("invalid_setup_uri")
    try:
        decoded = subprocess.run(["node","--max-old-space-size=128","--permission",f"--allow-fs-read={DECODER}",str(DECODER)],
                                 input=json.dumps({"uri":uri,"passphrase":passphrase}).encode(),
                                 stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=20,check=True)
        settings = json.loads(decoded.stdout)
    except (subprocess.SubprocessError,ValueError,OSError):
        raise SyncError("cli_setup_failed") from None
    if settings.get("remoteType","") not in {"","COUCHDB"}:
        raise SyncError("unsupported_remote")
    compatible = {key:settings[key] for key in UPSTREAM if key in settings and settings[key] is not None}
    return {**compatible,"url":settings.get("couchDB_URI",""),"database":settings.get("couchDB_DBNAME",""),
            "username":settings.get("couchDB_USER",""),"password":settings.get("couchDB_PASSWORD","")}


def selected(path, profile):
    return (not any(SKIP.search(part) for part in path.split("/"))
            and (profile.allow_private or not any(part.casefold() == "privat" for part in path.split("/")[:-1]))
            and ((profile.markdown and path.lower().endswith(".md")) or
                 (profile.attachments and Path(path).suffix.lower() in ATTACHMENTS))
            and (not profile.include or any(fnmatchcase(path,p) for p in profile.include))
            and not any(fnmatchcase(path,p) for p in profile.exclude))


def index_permitted(path, profiles=None):
    if not path.startswith("obsidian-"):
        return True
    prefix, _, name = path.partition("/")
    vault = prefix.removeprefix("obsidian-")
    if not VAULT_ID.fullmatch(vault) or not name:
        return False
    if profiles is None:
        profiles = {}
    if vault not in profiles:
        profiles[vault] = read_profile(vault)
    profile = profiles[vault]
    return bool(profile and profile.indexing and selected(name, profile))


def copy_snapshot(export, target, profile):
    files, allocated = {}, 0
    for folder, dirs, names in os.walk(export,followlinks=False):
        dirs[:] = [name for name in dirs if not SKIP.search(name) and not (Path(folder)/name).is_symlink()]
        for name in names:
            src = Path(folder)/name
            relative = src.relative_to(export).as_posix()
            if not selected(relative,profile):
                continue
            meta = src.lstat()
            if not stat.S_ISREG(meta.st_mode) or meta.st_size > 32*1024**2 or len(relative.encode()) > 1400:
                raise SyncError("snapshot_file_limit")
            allocated += meta.st_size
            if len(files) >= MAX_FILES or allocated > MAX_BYTES:
                raise SyncError("snapshot_vault_limit")
            dest = target / relative
            dest.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
            shutil.copy2(src,dest,follow_symlinks=False)
            files[relative] = meta.st_size
    return files,allocated


def profile_key(profile):
    return sha256(profile.model_dump_json(exclude={"label","automatic","on_start","interval","enabled","retry"}).encode()).hexdigest()


def run(vault, profile, *, force=False):
    started = monotonic()
    path = location(vault)
    snapshots = path/"snapshots"
    snapshots.mkdir(mode=0o700,parents=True,exist_ok=True)
    old = current(vault) or {}
    if shutil.disk_usage(path).free < 256*1024**2:
        raise SyncError("insufficient_disk")
    key = profile_key(profile)
    with serve(profile,context(profile)) as (local, upstream, remote, denied):
        sequence = inventory(upstream,remote,profile.database)
        if not force and old.get("seq") == sequence and old.get("profile_key") == key:
            return {**old,"verified_at":timestamp(),"seconds":round(monotonic()-started,3)}
        with tempfile.TemporaryDirectory(dir=path,prefix=".export-") as staging:
            directory = Path(staging)
            target = directory/"export"
            target.mkdir(mode=0o700)
            config = {name:getattr(profile,name) for name in UPSTREAM if getattr(profile,name) not in (None,"")}
            config.update({"couchDB_URI":local,"couchDB_DBNAME":profile.database,"couchDB_USER":"",
                           "couchDB_PASSWORD":"","isConfigured":True,"remoteType":"",
                           "liveSync":False,"syncOnStart":False,"periodicReplication":False,
                           "P2P_Enabled":False,"useIndexedDBAdapter":False,
                           "syncInternalFiles":False,"syncPlugins":False})
            settings = directory/"settings.json"
            save_json(settings,config)
            cli(directory,settings,target,local)
            if denied:
                raise SyncError("proxy_rejected_request")
            if inventory(upstream,remote,profile.database) != sequence:
                raise SyncError("remote_changed_during_export")
            clean = directory/"snapshot"
            clean.mkdir(mode=0o700)
            files, size = copy_snapshot(target,clean,profile)
            missing = set(old.get("files",{}))-files.keys()
            if missing and not profile.deletions:
                old_root = snapshots/old["generation"]
                for name in sorted(missing):
                    if not selected(name,profile):
                        continue
                    src = old_root/name
                    dest = clean/name
                    dest.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
                    os.link(src,dest,follow_symlinks=False)
                    files[name] = old["files"][name]
                    size += files[name]
                if len(files) > MAX_FILES or size > MAX_BYTES:
                    raise SyncError("snapshot_vault_limit")
            if profile.deletions and missing and ((not files and len(missing)>3) or (len(missing)>20 and len(missing)*4>len(old["files"]))):
                raise SyncError("mass_deletion_protected")
            generation = uuid4().hex
            clean.rename(snapshots/generation)
        return {"generation":generation,"files":files,"bytes":size,"seq":sequence,"profile_key":key,
                "verified_at":timestamp(),"exported_at":timestamp(),"deletions":profile.deletions,"seconds":round(monotonic()-started,3),
                "child_peak_kib":resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss}
