"""Single bounded background consumer sharing the interactive model slot."""
import asyncio
import logging
import sqlite3

import psycopg
from pydantic import ValidationError

from .. import storage
from ..backup import gate
from . import repository, routing
from .engine import EngineError, Request

logger = logging.getLogger("trc.intelligence")


async def consume(engine, chat_idle):
    schema_ready = False
    while True:
        try:
            with gate.lock():
                if not schema_ready:
                    await asyncio.to_thread(storage.migrate)
                    schema_ready = True
                if chat_idle():
                    row = await asyncio.to_thread(repository.claim)
                    if row:
                        await run_job(engine, row)
        except gate.Busy:
            pass
        except (psycopg.Error, sqlite3.Error, RuntimeError):
            schema_ready = False
            logger.warning("PostgreSQL oder das Auftragsschema ist vorübergehend nicht verfügbar.")
        await asyncio.sleep(1 if schema_ready else 5)


async def run_job(engine, row):
    job_id, generation = row["id"], row["generation"]

    async def persist(checkpoint):
        return await asyncio.to_thread(repository.progress, job_id, generation, checkpoint)

    try:
        policy = await asyncio.to_thread(routing.policy)
        if not policy.engine_enabled:
            raise EngineError("engine_disabled")
        request = Request(row["actor"], row["profile"], **row["payload"])
        async with asyncio.timeout(min(policy.timeout, 45)):
            _, state, text, extra = await engine.run(
                request, policy, job_id, checkpoint=row["checkpoint"], persist=persist,
            )
        outcome = {"text": text, **extra}
    except EngineError as exc:
        if str(exc) == "lease_lost":
            return
        state, outcome = "failed", {"error": str(exc)}
    except TimeoutError:
        state, outcome = "failed", {"error": "timeout"}
    except (ValidationError, TypeError, KeyError):
        state, outcome = "failed", {"error": "job_data_invalid"}
    await asyncio.to_thread(repository.complete, job_id, generation, state, outcome)
