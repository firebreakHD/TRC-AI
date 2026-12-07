"""Calendar scheduling on the same maintenance lane as manual exports."""
from datetime import UTC, datetime, timedelta
from pathlib import Path
import shutil
from tempfile import NamedTemporaryFile
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from . import archive, data, gate, service

SHARED = Path("/config/trc-backups")


def deadline(cfg, now):
    if cfg.last_run:
        last = datetime.fromisoformat(cfg.last_run)
    else:
        last = datetime.min.replace(tzinfo=UTC)
    if cfg.frequency == "interval":
        return last + timedelta(hours=cfg.interval_hours)
    zone = ZoneInfo(cfg.timezone)
    local = now.astimezone(zone)
    slot = local.replace(hour=cfg.hour, minute=cfg.minute, second=0, microsecond=0, fold=0)
    if cfg.frequency == "weekly":
        slot -= timedelta(days=(local.weekday() - cfg.weekday) % 7)
        if slot.astimezone(UTC) > now:
            slot -= timedelta(days=7)
    elif cfg.frequency == "monthly":
        slot = slot.replace(day=cfg.day)
        if slot.astimezone(UTC) > now:
            slot = (slot.replace(day=1) - timedelta(days=1)).replace(day=cfg.day)
    elif slot.astimezone(UTC) > now:
        slot -= timedelta(days=1)
    return slot if slot > last else datetime.max.replace(tzinfo=UTC)


def configure(cfg, password):
    cfg.areas = data.selection(cfg.areas, data.available())
    try:
        ZoneInfo(cfg.timezone)
    except (ValueError, ZoneInfoNotFoundError) as exc:
        raise archive.Invalid("Die Zeitzone ist unbekannt.") from exc
    if cfg.enabled and data.needs_password(cfg.areas, False) and not password:
        raise archive.Invalid("Dieser Zeitplan benötigt ein Backup-Passwort.")
    if password and not 12 <= len(password) <= 256:
        raise archive.Invalid("Das Backup-Passwort muss 12 bis 256 Zeichen lang sein.")
    if cfg.target == "shared" and (not SHARED.is_dir() or SHARED.is_symlink()):
        raise archive.Invalid("Die separate App-Freigabe ist nicht verfügbar.")
    key = gate.ROOT / service.PASSWORD_FILE
    if cfg.enabled and password:
        service.atomic_json(key, {"password": password})
    else:
        key.unlink(missing_ok=True)
    # Start with the next configured occurrence rather than running on form save.
    cfg.last_run = data.utcnow()
    service.atomic_json(gate.ROOT / service.SCHEDULE, cfg.model_dump())
    return service.schedule_view()


def prune(cfg, now, slots=0):
    current = [item for item in service.list_archives() if item.get("kind") == "automatic"]
    cutoff = now - timedelta(days=cfg.keep_days)
    for index, item in enumerate(current):
        if index >= cfg.max_backups - slots or datetime.fromisoformat(item["created_at"]) < cutoff:
            service.delete(item["id"])
            if SHARED.is_dir() and not SHARED.is_symlink():
                (SHARED / f"{item['id']}.trcb").unlink(missing_ok=True)


def replicate(key):
    if not SHARED.is_dir() or SHARED.is_symlink():
        raise archive.Invalid("Die separate App-Freigabe ist nicht verfügbar.")
    with NamedTemporaryFile(dir=SHARED, prefix=".trc-part-", delete=False) as target:
        path = Path(target.name)
        try:
            with service.archive_path(key).open("rb") as source:
                shutil.copyfileobj(source, target, archive.BLOCK)
            target.flush()
            path.replace(SHARED / f"{key}.trcb")
        finally:
            path.unlink(missing_ok=True)


def run_due():
    now = datetime.now(UTC)
    cfg = service.Schedule.model_validate(service.schedule_view())
    if not cfg.enabled or deadline(cfg, now) > now:
        return None
    value = service.read(gate.ROOT / service.PASSWORD_FILE, {})
    prune(cfg, now, slots=1)
    # Persist the attempt first, including crashes. Never spin on a failed archive.
    cfg.last_run = now.isoformat()
    service.atomic_json(gate.ROOT / service.SCHEDULE, cfg.model_dump())
    result = service.safe_create(cfg.areas, value.get("password", ""), False, {}, "automatic")
    if cfg.target == "shared":
        replicate(result["id"])
    return result
