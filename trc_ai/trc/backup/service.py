"""Administrative archive lifecycle and journaled restore."""
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from hashlib import sha256
import os
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory
from uuid import uuid4
from zipfile import BadZipFile

from pydantic import BaseModel, ConfigDict, Field

from .. import network, settings, storage
from ..intelligence import store as chat
from ..obsidian import sync
from ..rag.config import Config as RagConfig
from . import archive, data, gate

PASSWORD_FILE = "schedule-key"
RUNS = "activities"
FILES = "archives"
SCHEDULE = "schedule.json"
PLAN_LIFETIME = timedelta(minutes=45)
ID = re.compile(r"[a-f0-9]{32}")
RESERVE = 128 * archive.BLOCK
MAX_FILES = 80
MARKERS = "_trc_backup.restore_commits"


def location(folder, name=""):
    path = gate.ROOT / folder
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    return path / name if name else path


def archive_path(key):
    if not ID.fullmatch(key):
        raise archive.Invalid("Diese Sicherung wurde nicht gefunden.")
    path = location(FILES, f"{key}.trcb")
    if not path.is_file() or path.is_symlink():
        raise archive.Invalid("Diese Sicherung wurde nicht gefunden.")
    return path


def disk(folder):
    return min(archive.MAX_BYTES, max(0, shutil.disk_usage(folder).free - RESERVE))


def flush_directory(folder):
    fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def atomic_json(path, value):
    sync.save_json(path, value)


def read(path, default=None):
    return data.json_file(path, default)


def status(job, **fields):
    path = location(RUNS, f"{job}.json")
    value = read(path, {})
    value.update(updated_at=data.utcnow(), **fields)
    atomic_json(path, value)


def read_status(job):
    return read(location(RUNS, f"{job}.json"))


def cleanup():
    for path in location(RUNS).glob("*.json"):
        if path.stat().st_mtime < (datetime.now(UTC) - timedelta(days=14)).timestamp():
            path.unlink()
    for path in gate.ROOT.glob(".upload-*"):
        path.unlink(missing_ok=True)
    for path in gate.ROOT.glob(".work-*"):
        if path.is_dir() and not path.is_symlink():
            shutil.rmtree(path)


def list_archives():
    found = []
    for path in location(FILES).glob("*.trcb"):
        details = read(path.with_suffix(".json"), {})
        found.append({"id": path.stem, "bytes": path.stat().st_size, **details})
    return sorted(found, key=lambda row: row.get("created_at", ""), reverse=True)


def safe_create(areas, password, secrets, browser, kind):
    if len(list_archives()) >= MAX_FILES and kind != "safety":
        raise archive.Invalid("Das lokale Archivlimit ist erreicht. Lösche alte Sicherungen.")
    key = uuid4().hex
    target = location(FILES, f"{key}.trcb")
    if data.needs_password(areas, secrets) and not password:
        raise archive.Invalid("Für diese Datenbereiche ist ein Backup-Passwort erforderlich.")
    if password and not 12 <= len(password) <= 256:
        raise archive.Invalid("Das Backup-Passwort muss 12 bis 256 Zeichen lang sein.")
    with TemporaryDirectory(prefix=".work-", dir=gate.ROOT) as folder:
        folder = Path(folder)
        stage = folder / "archive"
        manifest = data.write(stage, folder, areas, password, secrets, browser, schedule_view())
        os.replace(stage, target)
        flush_directory(target.parent)
    summary = {field: manifest[field] for field in ("version", "channel", "created_at", "areas", "encrypted")}
    atomic_json(target.with_suffix(".json"), {**summary, "kind": kind})
    return {"id": key, **summary}


def add_upload(stage):
    if len(list_archives()) >= MAX_FILES:
        raise archive.Invalid("Das lokale Archivlimit ist erreicht. Lösche alte Sicherungen.")
    key = uuid4().hex
    dest = location(FILES, f"{key}.trcb")
    with stage.open("rb") as source:
        encrypted = source.read(8) == archive.MAGIC
    os.replace(stage, dest)
    flush_directory(dest.parent)
    atomic_json(dest.with_suffix(".json"), {"kind": "upload", "created_at": data.utcnow(), "encrypted": encrypted})
    return {"id": key}


def delete(key):
    path = archive_path(key)
    path.unlink()
    path.with_suffix(".json").unlink(missing_ok=True)
    location("plans", f"{key}.json").unlink(missing_ok=True)


@contextmanager
def opened(key, password, folder):
    path = archive_path(key)
    with path.open("rb") as source:
        encrypted = source.read(8) == archive.MAGIC
        source.seek(0)
        if encrypted:
            plain = folder / "decoded.zip"
            with plain.open("xb") as target:
                archive.unseal(source, target, password, disk(folder))
            path = plain
    zipfile = None
    try:
        try:
            zipfile, manifest = archive.verified_zip(path, disk(folder))
            data.expected_members(manifest)
            if manifest["encrypted"] != encrypted:
                raise archive.Invalid("Der Verschlüsselungsstatus im Manifest stimmt nicht.")
        except (BadZipFile, KeyError, TypeError, UnicodeError, OSError) as exc:
            raise archive.Invalid("Das Backup ist beschädigt oder der Speicher reicht nicht.") from exc
        yield zipfile, manifest
    finally:
        if zipfile is not None:
            zipfile.close()


def index_compatibility(manifest, areas):
    index = manifest.get("index")
    if index is None or "knowledge" not in areas:
        return
    from ..rag.config import load
    cfg = load()
    if not isinstance(index, dict) or index != {"model": cfg.identity, "dimensions": cfg.rag_dimensions}:
        raise archive.Invalid("Das gesicherte Embedding-Modell oder die Dimension passt nicht. Passe zuerst die App-Optionen an.")


def report(manifest, key):
    problems = {}
    for area in manifest["areas"]:
        try:
            data.compatible(manifest, [area])
            index_compatibility(manifest, [area])
        except archive.Invalid as exc:
            problems[area] = str(exc)
    return {"id": key, **{field: manifest[field] for field in ("version", "channel", "created_at", "areas",
                                                              "encrypted", "secrets", "counts", "schema", "index")},
            "incompatible": problems, "free_bytes": disk(gate.ROOT)}


def inspect(key, password):
    with TemporaryDirectory(prefix=".work-", dir=gate.ROOT) as folder, opened(key, password, Path(folder)) as (_, manifest):
        return report(manifest, key)


def preflight(key, password, safety_password, areas, actor):
    if not 12 <= len(safety_password or "") <= 256:
        raise archive.Invalid("Für das Sicherheitsbackup ist ein Passwort erforderlich.")
    with TemporaryDirectory(prefix=".work-", dir=gate.ROOT) as folder, opened(key, password, Path(folder)) as (payload, manifest):
        areas = data.selection(areas, manifest["areas"])
        cross = data.compatible(manifest, areas)
        index_compatibility(manifest, areas)
        estimate = sum(info.file_size for info in payload.infolist())
        if estimate * 2 > disk(gate.ROOT):
            raise archive.Invalid("Der freie Speicher reicht für Vorbereitung und Rücksicherung nicht.")
        with TemporaryDirectory(prefix=".work-", dir=gate.ROOT) as stage:
            stage_files(Path(stage), payload, manifest, areas, actor, cross)
            with storage.connect() as conn:
                conn.execute("SET LOCAL statement_timeout = '900s'")
                data.pg_restore(conn, payload, manifest, areas, cross)
                conn.rollback()
        prior = safe_create(data.available(), safety_password, True, {}, "safety")
        plan = {"code": uuid4().hex, "areas": areas, "actor": actor,
                "fingerprint": sha256(archive.json_bytes(manifest)).hexdigest(),
                "expires_at": (datetime.now(UTC) + PLAN_LIFETIME).isoformat(),
                "safety": prior["id"], "cross": cross}
        atomic_json(location("plans", f"{key}.json"), plan)
        return {"code": plan["code"], "safety": prior["id"], "areas": areas, "cross": cross,
                "changes": ["Ausgewählte lokale Datenbereiche werden ersetzt.",
                            "Supervisor-Optionen werden bei Auswahl als YAML für den manuellen Import bereitgestellt.",
                            "Nicht bestätigte Versandvorgänge werden nicht wiederholt.",
                            *(["Importierte DEV-Verbindungen, Zeitpläne und ausstehende Aktionen bleiben gesperrt."]
                              if cross or data.channel()[0] == "dev" else [])]}


def file_targets():
    return {
        "preferences": settings.PREFERENCES, "integrations": network.STATE,
        "vaults": sync.ROOT / "vaults",
        "obsidian": sync.ROOT / "control.json", "chat": chat.DB,
        "chat-wal": Path(str(chat.DB) + "-wal"), "chat-shm": Path(str(chat.DB) + "-shm"),
        "schedule": gate.ROOT / SCHEDULE,
    }


def target_for(key):
    if key.startswith("documents/"):
        parts = archive.member(key).parts
        if len(parts) != 2 or parts[1].startswith("."):
            raise archive.Invalid("Ungültiges lokales Dokumentziel.")
        return data.DATA / "documents" / parts[1]
    return file_targets()[key]


def rollback_slot(key):
    return sha256(key.encode()).hexdigest()


def copy_tree(source, target):
    target.mkdir(mode=0o700, parents=True, exist_ok=True)
    for name, file in data.root_files(source):
        destination = target / name
        destination.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with archive.open_regular(file) as current, destination.open("wb") as stream:
            archive.transfer(current, stream)


def put_json(root, key, value):
    atomic_json(root / key, value)


def network_settings(value, secrets, protected):
    if not isinstance(value, dict) or not isinstance(value.get("integrations"), dict):
        raise archive.Invalid("Die Integrationskonfiguration ist ungültig.")
    current = network.load_state()["integrations"]
    output = {"integrations": {}}
    for key, entry in value["integrations"].items():
        if key != "hermes":
            network.validate_key(key)
        cfg = network.Integration.model_validate(entry["settings"])
        credential = entry.get("credential", {})
        if not isinstance(credential, dict) or set(credential) - {"mode", "username", "secret"}:
            raise archive.Invalid("Ein Integrationszugang ist ungültig.")
        if not secrets:
            if credential:
                raise archive.Invalid("Das Backup enthält Zugangsdaten ohne Freigabe.")
            previous = current.get(key, {})
            old = previous.get("settings", {})
            if old.get("internal_url") == cfg.internal_url and old.get("auth_mode") == cfg.auth_mode:
                credential = previous.get("credential", {})
        if credential:
            network.credentials_header(cfg, credential)
            if not isinstance(credential.get("secret"), str) or any(c in credential["secret"] for c in "\r\n"):
                raise archive.Invalid("Ein Integrationszugang ist ungültig.")
        if (protected and key != "ollama") or key == "hermes" or (cfg.auth_mode != "none" and not credential):
            cfg.enabled = False
        output["integrations"][key] = {"settings": cfg.model_dump(), "credential": credential}
    return output


def stage_obsidian(path, zipfile, areas, manifest, protected):
    value = data.checked_json(zipfile, data.JSON["obsidian"])
    if not isinstance(value, dict) or not isinstance(value.get("profiles"), dict):
        raise archive.Invalid("Die Obsidian-Konfiguration ist ungültig.")
    path.mkdir(mode=0o700)
    vaults = path / "vaults"
    if "knowledge" not in areas:
        copy_tree(sync.ROOT / "vaults", vaults)
    else:
        vaults.mkdir(mode=0o700)
        (path / "documents").mkdir(mode=0o700)
        for name in manifest["entries"]:
            parts = archive.member(name).parts
            if parts[0] != "files":
                continue
            target = path.joinpath(*parts[1:])
            if parts[-1] == "current.json" and len(parts) == 4 and parts[1] == "vaults":
                snapshot = data.checked_json(zipfile, name)
                if (not isinstance(snapshot, dict) or not data.VAULT.fullmatch(str(snapshot.get("generation", "")))
                        or not isinstance(snapshot.get("files", {}), dict)):
                    raise archive.Invalid("Die Obsidian-Spiegelreferenz ist ungültig.")
            target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            with zipfile.open(name) as source, target.open("xb") as destination:
                archive.transfer(source, destination)
    for vault, record in value["profiles"].items():
        if not data.VAULT.fullmatch(vault) or not isinstance(record, dict):
            raise archive.Invalid("Eine Obsidian-Vault-ID ist ungültig.")
        profile = dict(record["profile"])
        if not manifest["secrets"]:
            if any(profile.get(key) for key in sync.SECRET_KEYS):
                raise archive.Invalid("Das Backup enthält Vault-Zugangsdaten ohne Freigabe.")
            existing = sync.read_profile(vault)
            if existing and existing.url == profile.get("url") and existing.database == profile.get("database"):
                for key in sync.SECRET_KEYS:
                    if key in profile:
                        profile[key] = getattr(existing, key, "")
        target = vaults / vault
        if profile.get("encrypt") and not profile.get("passphrase"):
            profile.update(enabled=False, automatic=False, on_start=False)
            put_json(target, "profile.pending.json", profile)
            (target / "profile.json").unlink(missing_ok=True)
            continue
        model = sync.Profile.model_validate(profile)
        if protected:
            model.enabled = model.automatic = model.on_start = False
            (target / "queue.json").unlink(missing_ok=True)
        put_json(target, "profile.json", model.model_dump())
        old = read(target / "status.json", {})
        put_json(target, "status.json", {**old, "paused": protected or record.get("paused") is True})
    for target in vaults.iterdir():
        if target.is_dir() and target.name not in value["profiles"]:
            (target / "profile.json").unlink(missing_ok=True)
            (target / "queue.json").unlink(missing_ok=True)
    control = value.get("control", {})
    put_json(path, "obsidian", {"paused": protected or control.get("paused") is True})
    items = {"vaults": vaults, "obsidian": path / "obsidian"}
    if "knowledge" in areas:
        staged = path / "documents"
        current = data.DATA / "documents"
        names = {item.name for item in current.iterdir() if not item.name.startswith(".")}
        names.update(item.name for item in staged.iterdir())
        for name in sorted(names):
            items[f"documents/{name}"] = staged / name if (staged / name).exists() else None
    return items


def supervisor_yaml(value, manifest, protected):
    import yaml
    if not isinstance(value, dict):
        raise archive.Invalid("Die gesicherten App-Optionen sind ungültig.")
    allowed = {*network.Startup.model_fields, *RagConfig.model_fields, *data.TOKEN_KEYS}
    if set(value) - allowed:
        raise archive.Invalid("Das Backup enthält unbekannte Supervisor-Optionen.")
    if not manifest["secrets"] and data.TOKEN_KEYS.intersection(value):
        raise archive.Invalid("Das Backup enthält App-Tokens ohne Freigabe.")
    if protected:
        value = {key: item for key, item in value.items() if key not in data.TOKEN_KEYS}
        if "rag_shared_dir" in value:
            value["rag_shared_dir"] = ""
    supplied = {key: item for key, item in value.items() if key in RagConfig.model_fields}
    RagConfig.model_validate(supplied)
    network.Startup.model_validate({key: item for key, item in value.items() if key in network.Startup.model_fields})
    for key in data.TOKEN_KEYS.intersection(value):
        if not isinstance(value[key], str) or (value[key] and not settings.TOKEN_PATTERN.fullmatch(value[key])):
            raise archive.Invalid("Das Backup enthält einen ungültigen App-Token.")
    return yaml.safe_dump(value, allow_unicode=True, sort_keys=True)


def stage_files(work, zipfile, manifest, areas, actor, cross):
    protected = data.channel()[0] == "dev" or cross
    stage = work / "staged"
    stage.mkdir(mode=0o700)
    items = {}
    result = {}
    for key in ("preferences", "integrations", "browser", "supervisor", "schedule"):
        if key not in areas:
            continue
        value = data.checked_json(zipfile, data.JSON[key])
        if key == "preferences":
            value = settings.Preferences.model_validate(value).model_dump()
        elif key == "integrations":
            value = network_settings(value, manifest["secrets"], protected)
        elif key == "browser":
            result["browser"] = browser_options(value)
            continue
        elif key == "supervisor":
            result["supervisor_yaml"] = supervisor_yaml(value, manifest, protected)
            continue
        else:
            schedule = Schedule.model_validate(value)
            value = schedule.model_copy(update={"enabled": False}).model_dump()
        put_json(stage, key, value)
        items[key] = stage / key
    if "obsidian" in areas:
        items.update(stage_obsidian(stage / "vault", zipfile, areas, manifest, protected))
    if {"chats", "profiles"}.intersection(areas):
        path = stage / "chat"
        data.stage_chat(path, zipfile, manifest, areas, cross, actor)
        items.update({"chat": path, "chat-wal": None, "chat-shm": None})
    return items, result


def touch_dirty(path):
    if path.is_dir():
        for directory, _, filenames in os.walk(path, topdown=False):
            for name in filenames:
                with archive.open_regular(Path(directory) / name) as stream:
                    os.fsync(stream.fileno())
            flush_directory(Path(directory))
    else:
        with archive.open_regular(path) as stream:
            os.fsync(stream.fileno())
    flush_directory(path.parent)


def rollback_or_finish():
    journal = gate.ROOT / gate.JOURNAL
    if not journal.exists():
        return
    record = read(journal)
    if not ID.fullmatch(record["tx"]):
        raise RuntimeError("Das Restore-Journal ist ungültig.")
    work = gate.ROOT / ("restore-" + record["tx"])
    old = work / "old"
    with storage.connect() as conn:
        committed = conn.execute(f"SELECT tx FROM {MARKERS} WHERE tx=%s", (record["tx"],)).fetchone()
    if not committed:
        for key, entry in reversed(list(record["files"].items())):
            live = target_for(key)
            previous = old / rollback_slot(key)
            if previous.exists():
                if live.is_dir():
                    shutil.rmtree(live)
                os.replace(previous, live)
                flush_directory(live.parent)
                flush_directory(old)
            elif not entry["had"] and live.exists():
                if live.is_dir():
                    shutil.rmtree(live)
                else:
                    live.unlink()
                flush_directory(live.parent)
    if committed and record.get("projection"):
        atomic_json(gate.ROOT / gate.PROJECTION, {"requested_at": data.utcnow()})
        flush_directory(gate.ROOT)
    journal.unlink()
    flush_directory(journal.parent)
    if work.exists():
        shutil.rmtree(work)
    if committed:
        with storage.connect() as conn:
            conn.execute(f"DELETE FROM {MARKERS} WHERE tx=%s", (record["tx"],))


def recover():
    with gate.lock(exclusive=True, recovery=True, wait=True):
        rollback_or_finish()
        for path in gate.ROOT.glob("restore-*"):
            if path.is_dir() and ID.fullmatch(path.name.removeprefix("restore-")):
                shutil.rmtree(path)
        cleanup()
        for path in location(RUNS).glob("*.json"):
            value = read(path, {})
            if value.get("state") in {"queued", "running"}:
                status(path.stem, state="interrupted", message="Vorgang durch Neustart unterbrochen. Restore-Journal geprüft.")


def swap_and_commit(work, zipfile, manifest, items, areas, cross, tx):
    old = work / "old"
    old.mkdir(mode=0o700)
    for value in items.values():
        if value is not None:
            touch_dirty(value)
    flush_directory(work)
    flush_directory(work.parent)
    with storage.connect() as conn:
        conn.execute("CREATE SCHEMA IF NOT EXISTS _trc_backup")
        conn.execute(f"CREATE TABLE IF NOT EXISTS {MARKERS} (tx text PRIMARY KEY)")
    try:
        with storage.connect() as conn:
            conn.execute("SET LOCAL statement_timeout = '900s'")
            data.pg_restore(conn, zipfile, manifest, areas, cross)
            files = {key: {"had": target_for(key).exists()} for key in items}
            for key in items:
                if target_for(key).is_symlink():
                    raise archive.Invalid("Ein Restore-Ziel ist ein symbolischer Link.")
            atomic_json(gate.ROOT / gate.JOURNAL, {"tx": tx, "files": files, "projection": "knowledge" in areas})
            flush_directory(gate.ROOT)
            for key, item in items.items():
                target = target_for(key)
                if files[key]["had"]:
                    os.replace(target, old / rollback_slot(key))
                    flush_directory(old)
                if item is not None:
                    os.replace(item, target)
                    flush_directory(item.parent)
                flush_directory(target.parent)
            conn.execute(f"INSERT INTO {MARKERS} VALUES (%s)", (tx,))
    finally:
        rollback_or_finish()


def restore(key, password, safety_password, code, actor):
    plan_path = location("plans", f"{key}.json")
    plan = read(plan_path)
    if (not plan or plan["code"] != code or plan["actor"] != actor
            or datetime.fromisoformat(plan["expires_at"]) < datetime.now(UTC)):
        raise archive.Invalid("Der bestätigte Wiederherstellungsplan ist abgelaufen.")
    tx = uuid4().hex
    work = gate.ROOT / ("restore-" + tx)
    work.mkdir(mode=0o700)
    try:
        with opened(key, password, work) as (zipfile, manifest):
            if sha256(archive.json_bytes(manifest)).hexdigest() != plan["fingerprint"]:
                raise archive.Invalid("Die ausgewählte Backup-Datei wurde seit der Prüfung geändert.")
            areas = plan["areas"]
            cross = data.compatible(manifest, areas)
            index_compatibility(manifest, areas)
            items, result = stage_files(work, zipfile, manifest, areas, actor, cross)
            # Writes may have occurred since the confirmation preview. Capture the exact rollback state.
            latest = safe_create(data.available(), safety_password, True, {}, "safety")
            plan_path.unlink()
            swap_and_commit(work, zipfile, manifest, items, areas, cross, tx)
            result.pop("supervisor_yaml", None)
            return {**result, "safety": latest["id"], "areas": areas,
                    "projection_pending": "knowledge" in areas}
    finally:
        if not (gate.ROOT / gate.JOURNAL).exists() and work.exists():
            shutil.rmtree(work)


class Schedule(BaseModel):
    model_config = ConfigDict(extra="forbid")
    enabled: bool = False
    frequency: str = Field(default="daily", pattern=r"^(daily|weekly|monthly|interval)$")
    hour: int = Field(default=3, ge=0, le=23)
    minute: int = Field(default=0, ge=0, le=59)
    weekday: int = Field(default=0, ge=0, le=6)
    day: int = Field(default=1, ge=1, le=28)
    interval_hours: int = Field(default=24, ge=1, le=720)
    timezone: str = Field(default="Europe/Vienna", max_length=64)
    areas: list[str] = Field(default_factory=lambda: ["preferences"], max_length=16)
    max_backups: int = Field(default=7, ge=1, le=30)
    keep_days: int = Field(default=30, ge=1, le=365)
    target: str = Field(default="local", pattern=r"^(local|shared)$")
    last_run: str | None = None


def schedule_view():
    return Schedule.model_validate(read(gate.ROOT / SCHEDULE, {})).model_dump()


def browser_options(raw):
    if not isinstance(raw, dict):
        raise archive.Invalid("Die Browser-Einstellungen sind ungültig.")
    result = {}
    for key, choices in {"theme": {"system", "light", "dark"}, "sidebar": {"open", "closed"}}.items():
        if key in raw:
            if not isinstance(raw[key], str) or raw[key] not in choices:
                raise archive.Invalid("Eine Browser-Einstellung ist ungültig.")
            result[key] = raw[key]
    return result
