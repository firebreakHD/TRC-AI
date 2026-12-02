"""Transactional storage for explicit memories, context facts and agent jobs."""
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from .. import storage


class QueueFull(Exception):
    pass


def memories(actor, profile, query=""):
    with storage.connect(row_factory=dict_row) as conn:
        return conn.execute("""
            SELECT scope, name, value, source, created_at, updated_at, expires_at
            FROM intelligence_memory WHERE actor=%s AND scope IN ('shared', %s)
            AND (expires_at IS NULL OR expires_at>now())
            AND (%s='' OR strpos(lower(name), lower(%s))>0 OR strpos(lower(value), lower(%s))>0)
            ORDER BY updated_at DESC, name LIMIT 10
        """, (actor, profile, query, query, query)).fetchall()


def save_memory(actor, scope, name, value, ttl_seconds):
    with storage.connect() as conn:
        conn.execute("""
            INSERT INTO intelligence_memory (actor, scope, name, value, source, expires_at)
            VALUES (%s, %s, %s, %s, 'user', now() + %s * interval '1 second')
            ON CONFLICT (actor,scope,name) DO UPDATE SET
            value=excluded.value, expires_at=excluded.expires_at, updated_at=now()
        """, (actor, scope, name, value, ttl_seconds))


def delete_memory(actor, scope, name):
    with storage.connect() as conn:
        return bool(conn.execute("DELETE FROM intelligence_memory WHERE actor=%s AND scope=%s AND name=%s",
                                 (actor, scope, name)).rowcount)


def observations(actor):
    with storage.connect(row_factory=dict_row) as conn:
        return conn.execute("""
            SELECT name, value, source, observed_at, expires_at FROM intelligence_observations
            WHERE actor=%s AND expires_at>now() ORDER BY observed_at DESC, name LIMIT 5
        """, (actor,)).fetchall()


def record_observation(actor, name, value, source, ttl_seconds):
    with storage.connect() as conn:
        conn.execute("""
            INSERT INTO intelligence_observations (actor,name,value,source,expires_at)
            VALUES (%s,%s,%s,%s,now() + %s * interval '1 second')
            ON CONFLICT (actor,name) DO UPDATE SET
            value=excluded.value,source=excluded.source,observed_at=now(),expires_at=excluded.expires_at
        """, (actor, name, value, source, ttl_seconds))


def enqueue(job_id, actor, profile, payload, first_calls):
    with storage.connect() as conn:
        conn.execute("SELECT pg_advisory_xact_lock(254875002)")
        if conn.execute("SELECT 1 FROM intelligence_jobs WHERE id=%s AND actor=%s", (job_id, actor)).fetchone():
            return
        if conn.execute("""
            SELECT count(*) FROM intelligence_jobs
            WHERE state IN ('queued','running') AND expires_at>now()
        """).fetchone()[0] >= 32:
            raise QueueFull
        conn.execute("""
            INSERT INTO intelligence_jobs (id, actor, profile, payload, checkpoint)
            VALUES (%s, %s, %s, %s, %s)
        """, (job_id, actor, profile, Jsonb(payload), Jsonb({"pending": first_calls, "results": [], "used": 0})))
        conn.execute("""
            DELETE FROM intelligence_jobs WHERE state IN ('done','failed','cancelled')
            AND updated_at < now() - interval '30 days'
        """)


def job(actor, job_id):
    with storage.connect(row_factory=dict_row) as conn:
        return conn.execute("""
            SELECT id, profile, state, outcome, created_at, updated_at
            FROM intelligence_jobs WHERE id=%s AND actor=%s
        """, (job_id, actor)).fetchone()


def jobs(actor):
    with storage.connect(row_factory=dict_row) as conn:
        return conn.execute("""
            SELECT id, profile, state, created_at, updated_at FROM intelligence_jobs
            WHERE actor=%s ORDER BY updated_at DESC LIMIT 20
        """, (actor,)).fetchall()


def cancel(actor, job_id):
    with storage.connect() as conn:
        return bool(conn.execute("""
            UPDATE intelligence_jobs SET state='cancelled', payload='{}', checkpoint='{}',
            lease_until=NULL, updated_at=now()
            WHERE id=%s AND actor=%s AND state IN ('queued','running')
        """, (job_id, actor)).rowcount)


def claim():
    with storage.connect(row_factory=dict_row) as conn:
        conn.execute("""
            UPDATE intelligence_jobs SET state='failed', outcome='{"error":"job_expired"}',
            payload='{}', checkpoint='{}', lease_until=NULL, updated_at=now()
            WHERE state IN ('queued','running') AND expires_at<=now()
        """)
        return conn.execute("""
            WITH candidate AS (
                SELECT id FROM intelligence_jobs
                WHERE state='queued' OR (state='running' AND lease_until<=now())
                ORDER BY created_at FOR UPDATE SKIP LOCKED LIMIT 1
            )
            UPDATE intelligence_jobs AS job SET state='running', generation=generation+1,
            lease_until=now()+interval '60 seconds', updated_at=now()
            FROM candidate WHERE job.id=candidate.id
            RETURNING job.id, job.actor, job.profile, job.payload, job.checkpoint, job.generation
        """).fetchone()


def progress(job_id, generation, checkpoint):
    with storage.connect() as conn:
        return bool(conn.execute("""
            UPDATE intelligence_jobs SET checkpoint=%s, lease_until=now()+interval '60 seconds', updated_at=now()
            WHERE id=%s AND generation=%s AND state='running' AND lease_until>now() AND expires_at>now()
        """, (Jsonb(checkpoint), job_id, generation)).rowcount)


def complete(job_id, generation, state, outcome):
    with storage.connect() as conn:
        return bool(conn.execute("""
            UPDATE intelligence_jobs SET state=%s, outcome=%s, payload='{}', checkpoint='{}',
            lease_until=NULL, updated_at=now()
            WHERE id=%s AND generation=%s AND state='running' AND lease_until>now() AND expires_at>now()
        """, (state, Jsonb(outcome), job_id, generation)).rowcount)
