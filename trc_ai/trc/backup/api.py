"""Administrative HTTP entry point shared by Stable and DEV."""
import asyncio
from datetime import UTC, datetime, timedelta
from pathlib import Path
import tempfile
from uuid import uuid4

import psycopg
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from fastapi import Request
from fastapi.responses import FileResponse
from starlette.concurrency import run_in_threadpool

from . import archive, data, gate, schedule, service

PREFIX = "/api/v1/admin/backup"
STATIC = Path(__file__).resolve().parents[1] / "static"


class Command(BaseModel):
    model_config = ConfigDict(extra="forbid")
    password: str = Field(default="", max_length=256, repr=False)


class Create(Command):
    areas: list[str] = Field(max_length=16)
    secrets: bool = False
    browser: dict[str, str] = Field(default_factory=dict, max_length=2)


class Prepare(Command):
    areas: list[str] = Field(max_length=16)
    safety_password: str = Field(min_length=12, max_length=256, repr=False)


class Restore(Command):
    code: str = Field(pattern=r"^[a-f0-9]{32}$")
    safety_password: str = Field(min_length=12, max_length=256, repr=False)


class SetSchedule(Command):
    schedule: service.Schedule


def safe_error(exc):
    if isinstance(exc, archive.Invalid):
        return str(exc)
    if isinstance(exc, gate.Busy):
        return "Ein anderer Vorgang läuft oder das Restore-Journal wartet auf Prüfung."
    if isinstance(exc, ValidationError):
        return "Mindestens ein Wert passt nicht zur Konfiguration dieser TRC-Version."
    if isinstance(exc, psycopg.Error):
        return "PostgreSQL konnte die Sicherung oder Wiederherstellung nicht abschließen."
    return "TRC konnte den Vorgang nicht abschließen. Prüfe Speicherplatz und Backup-Inhalt."


def install(app, authorize, read_model, require_database, ApiError):
    active = None
    scheduler = None
    channel, version = data.channel()

    async def operator(request):
        role = await authorize(request, "admin")
        home = getattr(request.state, "home_actor", None)
        return f"ha:{home}" if home else f"token:{role}"

    def execute(job, operation):
        with gate.lock(exclusive=True, wait=True):
            if app.state.chat_tasks:
                raise archive.Invalid("Beende zuerst laufende Chats oder versuche es erneut.")
            status = "Vorgang läuft. Die TRC-Schreiber sind pausiert."
            service.status(job, state="running", message=status)
            require_database()
            return operation()

    async def run(job, operation):
        try:
            result = await run_in_threadpool(execute, job, operation)
        except (archive.Invalid, gate.Busy, psycopg.Error, OSError, ValueError, TypeError, KeyError, RuntimeError) as exc:
            service.status(job, state="failed", message=safe_error(exc))
        except Exception:
            service.status(job, state="failed", message="Vorgang fehlgeschlagen. Prüfe den Zustand der Datenbanken.")
        else:
            service.status(job, state="done", message="Vorgang abgeschlossen.", result=result)

    def start(actor, purpose, operation):
        nonlocal active
        if active and not active.done():
            raise ApiError(409, "backup_busy", "Ein Backup-Vorgang läuft bereits.")
        job = uuid4().hex
        service.status(job, actor=actor, purpose=purpose, state="queued",
                       message="Warte auf Abschluss laufender TRC-Vorgänge.")
        active = asyncio.create_task(run(job, operation))
        return {"job": job}

    async def automatic():
        while True:
            try:
                from .schedule import deadline
                cfg = service.Schedule.model_validate(service.schedule_view())
                now = datetime.now(UTC)
                if cfg.enabled and deadline(cfg, now) <= now and (not active or active.done()):
                    start("schedule", "automatic", schedule.run_due)
            except (archive.Invalid, ValueError, OSError, ApiError):
                pass
            await asyncio.sleep(20)

    async def startup():
        nonlocal scheduler
        scheduler = asyncio.create_task(automatic())

    async def shutdown():
        if scheduler:
            scheduler.cancel()
            await asyncio.gather(scheduler, return_exceptions=True)
        if active and not active.done():
            # The persistent journal and work files are recovered if the container stops first.
            await asyncio.shield(active)

    app.state.backup_startup = startup
    app.state.backup_shutdown = shutdown

    @app.get("/ui/backup.js")
    async def ui():
        return FileResponse(STATIC / "backup.js", media_type="text/javascript")

    @app.get(PREFIX)
    async def listing(request: Request):
        actor = await operator(request)
        def snapshot():
            jobs = []
            for item in service.location(service.RUNS).glob("*.json"):
                state = service.read(item, {})
                if state.pop("actor", None) in {actor, "schedule"}:
                    jobs.append({"id":item.stem, **state})
            return {"archives": service.list_archives(), "schedule": service.schedule_view(),
                    "jobs": sorted(jobs, key=lambda value: value["updated_at"], reverse=True)[:12],
                    "channel": channel, "version": version,
                    "areas": {area:data.LABELS[area] for area in data.available()},
                    "presets": data.presets(), "format": archive.FORMAT,
                    "private": sorted(data.PRIVATE), "shared": schedule.SHARED.is_dir()}
        return await run_in_threadpool(snapshot)

    @app.get(PREFIX + "/jobs/{job}")
    async def job_status(request: Request, job: str):
        actor = await operator(request)
        value = await run_in_threadpool(service.read_status, job) if service.ID.fullmatch(job) else None
        if not value or value.pop("actor", None) not in {actor, "schedule"}:
            raise ApiError(404, "backup_missing", "Vorgang nicht gefunden.")
        return value

    @app.post(PREFIX + "/create", status_code=202)
    async def create(request: Request):
        actor = await operator(request)
        command = await read_model(request, Create)
        return start(actor, "create", lambda: service.safe_create(
            data.selection(command.areas, data.available()), command.password, command.secrets,
            service.browser_options(command.browser), "manual"))

    @app.post(PREFIX + "/upload", status_code=201)
    async def upload(request: Request):
        await operator(request)
        if request.headers.get("content-type") != "application/octet-stream":
            raise ApiError(415, "backup_type", "Wähle eine TRC-Backup-Datei.")
        limit = service.disk(gate.ROOT)
        position = 0
        with tempfile.NamedTemporaryFile(dir=gate.ROOT, prefix=".upload-", delete=False) as stream:
            path = Path(stream.name)
            try:
                async for block in request.stream():
                    position += len(block)
                    if position > limit or position > service.disk(gate.ROOT) + stream.tell():
                        raise ApiError(413, "backup_size", "Datei zu groß oder zu wenig freier Speicher.")
                    await run_in_threadpool(stream.write, block)
                await run_in_threadpool(stream.flush)
                if not position:
                    raise ApiError(422, "backup_empty", "Die gewählte Datei ist leer.")
                return await quick(service.add_upload, path)
            finally:
                path.unlink(missing_ok=True)

    @app.post(PREFIX + "/archives/{key}/inspect", status_code=202)
    async def inspect(request: Request, key: str):
        actor = await operator(request)
        command = await read_model(request, Command)
        return start(actor, "inspect", lambda: service.inspect(key, command.password))

    @app.post(PREFIX + "/archives/{key}/prepare", status_code=202)
    async def prepare(request: Request, key: str):
        actor = await operator(request)
        command = await read_model(request, Prepare)
        return start(actor, "prepare", lambda: service.preflight(
            key, command.password, command.safety_password, command.areas, actor))

    @app.post(PREFIX + "/archives/{key}/restore", status_code=202)
    async def restore(request: Request, key: str):
        actor = await operator(request)
        command = await read_model(request, Restore)
        return start(actor, "restore", lambda: service.restore(key, command.password, command.safety_password, command.code, actor))

    @app.post(PREFIX + "/archives/{key}/supervisor")
    async def supervisor(request: Request, key: str):
        await operator(request)
        command = await read_model(request, Command)
        def yaml():
            with tempfile.TemporaryDirectory(prefix=".work-", dir=gate.ROOT) as folder:
                with service.opened(key, command.password, Path(folder)) as (payload, manifest):
                    if "supervisor" not in manifest["areas"]:
                        raise archive.Invalid("Dieses Backup enthält keine Supervisor-Optionen.")
                    cross = data.compatible(manifest, ["supervisor"])
                    value = data.checked_json(payload, data.JSON["supervisor"])
                    return {"yaml": service.supervisor_yaml(value, manifest, channel == "dev" or cross)}
        return await quick(yaml)

    @app.delete(PREFIX + "/archives/{key}")
    async def delete(request: Request, key: str):
        await operator(request)
        await quick(service.delete, key)
        return {"deleted": True}

    @app.put(PREFIX + "/schedule")
    async def set_schedule(request: Request):
        await operator(request)
        command = await read_model(request, SetSchedule)
        return await quick(schedule.configure, command.schedule, command.password)

    @app.post(PREFIX + "/archives/{key}/ticket")
    async def ticket(request: Request, key: str):
        await operator(request)
        def issue():
            service.archive_path(key)
            tickets = service.location("tickets")
            now = datetime.now(UTC)
            for path in tickets.glob("*.json"):
                if path.stat().st_mtime < (now - timedelta(minutes=2)).timestamp():
                    path.unlink(missing_ok=True)
            if len(list(tickets.glob("*.json"))) >= 32:
                raise archive.Invalid("Zu viele offene Download-Anfragen.")
            code = uuid4().hex
            service.atomic_json(tickets / f"{code}.json", {"id": key, "expires": (now + timedelta(seconds=45)).isoformat()})
            return {"ticket": code}
        return await quick(issue)

    @app.get(PREFIX + "/download/{code}")
    async def download(code: str):
        if not service.ID.fullmatch(code):
            raise ApiError(404, "backup_missing", "Download-Link ungültig.")
        def use_ticket():
            ticket_path = service.location("tickets", f"{code}.json")
            value = service.read(ticket_path)
            if not value or not ticket_path.exists() or datetime.fromisoformat(value["expires"]) < datetime.now(UTC):
                raise archive.Invalid("Download-Link ungültig oder abgelaufen.")
            ticket_path.unlink()
            return service.archive_path(value["id"])
        path = await quick(use_ticket)
        return FileResponse(path, filename=f"trc-{path.name}", media_type="application/octet-stream")

    async def quick(operation, *args):
        def locked():
            with gate.lock(exclusive=True, wait=True):
                return operation(*args)
        try:
            return await run_in_threadpool(locked)
        except (archive.Invalid, gate.Busy, ValidationError, OSError, ValueError, KeyError) as exc:
            raise ApiError(409 if isinstance(exc, gate.Busy) else 422, "backup_operation", safe_error(exc)) from exc
