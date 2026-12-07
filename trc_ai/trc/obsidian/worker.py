"""Single scheduled LiveSync worker, independent of TRC API availability."""
import fcntl
import logging
import os
import resource
import signal
from threading import Event
from time import monotonic, time
import shutil

import httpx
from pydantic import ValidationError

from ..backup import gate
from . import sync

logger = logging.getLogger("trc.obsidian")


def error_code(exc):
    if isinstance(exc,sync.SyncError):
        return str(exc)
    if isinstance(exc,httpx.HTTPStatusError):
        return "authentication" if exc.response.status_code in {401,403} else "couchdb_response"
    if isinstance(exc,httpx.HTTPError):
        return "couchdb_unavailable"
    return "local_io"


def status(**fields):
    use = resource.getrusage(resource.RUSAGE_SELF)
    sync.save_json(sync.ROOT/"worker.json",{
        "pid":os.getpid(),"state":"idle","vault":None,"updated":sync.timestamp(),
        "cpu_seconds":round(use.ru_utime+use.ru_stime,2),"worker_peak_kib":use.ru_maxrss,**fields
    })


def offer(vault, startup):
    root = sync.location(vault)
    profile = sync.read_profile(vault)
    if not profile or not profile.enabled:
        return None
    prior = sync.load_json(root/"status.json",{})
    action = sync.load_json(root/"queue.json",{})
    if prior.get("paused"):
        return None
    if action or (startup and profile.on_start):
        return profile,prior,action
    if profile.automatic and prior.get("next",0) <= time() and (profile.retry or not prior.get("error")):
        return profile,prior,action
    return None


def run(stop):
    startup = set(sync.vaults())
    next_status = 0.0
    while not stop.is_set():
        try:
            with gate.lock():
                paused = sync.load_json(sync.ROOT/"control.json",{}).get("paused",False)
                if monotonic() >= next_status:
                    status(state="paused" if paused else "idle")
                    next_status = monotonic()+10
                if paused:
                    stop.wait(3)
                    continue
                for vault in sync.vaults():
                    with sync.locked():
                        request = offer(vault,vault in startup)
                        startup.discard(vault)
                        if not request:
                            continue
                        profile, prior, action = request
                        root = sync.location(vault)
                        (root/"queue.json").unlink(missing_ok=True)
                        previous = sync.current(vault) or {}
                        sync.save_json(root/"status.json",{**prior,"state":"running","error":None})
                    status(state="running",vault=vault)
                    error = None
                    diagnostic = {}
                    published = None
                    try:
                        published = sync.run(vault,profile,force=bool(action.get("force")))
                    except (sync.SyncError,httpx.HTTPError,OSError,ValueError) as exc:
                        error = error_code(exc)
                        if isinstance(exc, sync.ExportError):
                            diagnostic = exc.diagnostic
                        logger.info("Vault-Auftrag fehlgeschlagen (%s)",error)
                    with sync.locked():
                        current = sync.read_profile(vault)
                        if current and current == profile:
                            if published:
                                sync.save_json(root/"current.json",published)
                                keep = {published["generation"],previous.get("generation")}
                                for snapshot in (root/"snapshots").glob("*"):
                                    if sync.VAULT_ID.fullmatch(snapshot.name) and snapshot.name not in keep:
                                        shutil.rmtree(snapshot)
                            failures = min(prior.get("failures",0)+1,8) if error else 0
                            newest = sync.load_json(root/"status.json",{})
                            events = [*prior.get("events",[]),{"at":sync.timestamp(),"event":error or "verified"}][-20:]
                            sync.save_json(root/"status.json",{
                                "state":"error" if error else "ready","error":error,"failures":failures,
                                "diagnostic":diagnostic,
                                "paused":newest.get("paused",False),
                                "next":time()+(min(3600,min(profile.interval,15)*2**(failures-1)) if error else profile.interval),
                                "events":events,
                            })
                        else:
                            newest = sync.load_json(root/"status.json",{})
                            sync.save_json(root/"status.json",{**newest,"state":"idle"})
                        if published and (not current or current != profile) and published["generation"] != previous.get("generation"):
                            shutil.rmtree(root/"snapshots"/published["generation"],ignore_errors=True)
                    next_status = 0
                    break
                stop.wait(2)
        except gate.Busy:
            stop.wait(1)
        except (OSError,ValueError,ValidationError):
            logger.warning("Obsidian-Auftrag kann zurzeit nicht gelesen werden.")
            stop.wait(8)


def main():
    logging.basicConfig(level=logging.INFO)
    stop = Event()
    for signum in (signal.SIGTERM,signal.SIGINT):
        signal.signal(signum,lambda *_:stop.set())
    sync.ROOT.mkdir(mode=0o700,parents=True,exist_ok=True)
    with (sync.ROOT/".worker.lock").open("a") as guard:
        fcntl.flock(guard,fcntl.LOCK_EX | fcntl.LOCK_NB)
        run(stop)
        status(state="stopped")


if __name__ == "__main__":
    main()
