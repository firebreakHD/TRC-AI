"""Transactional storage for explicit memories, context facts and agent jobs."""
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from uuid import uuid4

from .. import storage


class QueueFull(Exception):
    pass


def _set_presentation(conn, state, intensity, reaction, session_id=None):
    conn.execute("""INSERT INTO tau_presentation(singleton,session_id,visual_state,intensity,reaction,updated_at)
        VALUES (true,%s,%s,%s,%s,now()) ON CONFLICT(singleton) DO UPDATE SET
        session_id=EXCLUDED.session_id,visual_state=EXCLUDED.visual_state,
        intensity=EXCLUDED.intensity,reaction=EXCLUDED.reaction,updated_at=now()""",
        (session_id, state, intensity, reaction))


def _insert_tau_event(conn, actor, event_type, payload):
    return conn.execute("""INSERT INTO tau_events(actor,event_type,payload)
        VALUES (%s,%s,%s) RETURNING id,created_at""",
        (actor, event_type, Jsonb(payload))).fetchone()


def tau_snapshot(actor):
    """Return persistent TAU state, creating only the neutral default."""
    with storage.connect(row_factory=dict_row) as conn:
        conn.execute("INSERT INTO tau_state(actor) VALUES (%s) ON CONFLICT DO NOTHING", (actor,))
        return conn.execute("SELECT motivation,emotion,autonomy_paused,dream_enabled,updated_at "
                            "FROM tau_state WHERE actor=%s", (actor,)).fetchone()


def set_tau_autonomy(actor, paused=None, dream_enabled=None):
    with storage.connect(row_factory=dict_row) as conn:
        conn.execute("INSERT INTO tau_state(actor) VALUES (%s) ON CONFLICT DO NOTHING", (actor,))
        if paused is not None:
            conn.execute("UPDATE tau_state SET autonomy_paused=%s,updated_at=now() WHERE actor=%s", (paused, actor))
        if dream_enabled is not None:
            conn.execute("UPDATE tau_state SET dream_enabled=%s,updated_at=now() WHERE actor=%s", (dream_enabled, actor))
        conn.execute("INSERT INTO tau_events(actor,event_type,payload) VALUES (%s,%s,%s)",
                     (actor, "autonomy_paused" if paused else "autonomy_resumed" if paused is not None else "dream_mode_changed",
                      Jsonb({"paused": paused, "dream_enabled": dream_enabled})))
        return conn.execute("SELECT motivation,emotion,autonomy_paused,dream_enabled,updated_at "
                            "FROM tau_state WHERE actor=%s", (actor,)).fetchone()


def record_tau_event(actor, event_type, payload):
    with storage.connect() as conn:
        conn.execute("INSERT INTO tau_events(actor,event_type,payload) VALUES (%s,%s,%s)",
                     (actor, event_type, Jsonb(payload)))


def record_tau_reward(actor):
    """Persist an administrator reward signal and its simulated positive state."""
    reaction = "Belohnung empfangen. Simulierte positive Reaktion."
    with storage.connect() as conn:
        conn.execute("INSERT INTO tau_state(actor) VALUES (%s) ON CONFLICT DO NOTHING", (actor,))
        conn.execute("UPDATE tau_state SET emotion='satisfied',updated_at=now() WHERE actor=%s", (actor,))
        _set_presentation(conn, "reward", 1, reaction)
        _insert_tau_event(conn, actor, "admin_reward", {
            "source": "tau_remote", "visual_state": "reward", "intensity": 1,
            "reaction": reaction, "spoken_text": "Belohnung empfangen.",
        })
    return True


def grant_reward_memory(actor, category, title, content, source="user", provenance=None):
    memory_id = uuid4()
    reaction = "Neue Wissensdaten sind angekommen."
    with storage.connect() as conn:
        conn.execute("""INSERT INTO tau_reward_memory(id,actor,category,title,content,source,provenance)
                        VALUES (%s,%s,%s,%s,%s,%s,%s)""",
                     (memory_id, actor, category, title, content, source, Jsonb(provenance or {})))
        _set_presentation(conn, "receive", 1, reaction)
        _insert_tau_event(conn, actor, "knowledge_granted", {
            "memory_id": str(memory_id), "category": category,
            "visual_state": "receive", "intensity": 1, "reaction": reaction,
            "spoken_text": reaction,
        })
        conn.execute("""INSERT INTO tau_state(actor,motivation,emotion) VALUES
                     (%s,'{"knowledge_acquisition":1}'::jsonb,'curious') ON CONFLICT(actor) DO UPDATE SET
                     motivation=jsonb_set(tau_state.motivation,'{knowledge_acquisition}',
                       to_jsonb(COALESCE((tau_state.motivation->>'knowledge_acquisition')::int,0)+1)),
                     emotion='curious',updated_at=now()""", (actor,))
    return str(memory_id)


def search_reward_memory(actor, query="", category=None, limit=20):
    with storage.connect(row_factory=dict_row) as conn:
        return conn.execute("""SELECT id,category,title,content,source,provenance,created_at
            FROM tau_reward_memory WHERE actor=%s AND deleted_at IS NULL
            AND (%s='' OR strpos(lower(title||' '||content),lower(%s))>0)
            AND (%s::text IS NULL OR category=%s) ORDER BY created_at DESC LIMIT %s""",
            (actor, query, query, category, category, min(max(limit, 1), 100))).fetchall()


def reward_memory_count(actor):
    with storage.connect() as conn:
        return conn.execute("SELECT count(*) FROM tau_reward_memory WHERE actor=%s AND deleted_at IS NULL", (actor,)).fetchone()[0]


def delete_reward_memory(actor, memory_id, request_id, reason):
    """Physically remove reward content while retaining a content-free restore tombstone."""
    with storage.connect(row_factory=dict_row) as conn:
        prior = conn.execute("SELECT memory_id FROM tau_reward_tombstones WHERE actor=%s AND request_id=%s",
                             (actor, request_id)).fetchone()
        if prior:
            return str(prior["memory_id"]) == str(memory_id)
        row = conn.execute("DELETE FROM tau_reward_memory WHERE actor=%s AND id=%s RETURNING id",
                           (actor, memory_id)).fetchone()
        if not row:
            return False
        remaining = conn.execute("SELECT 1 FROM tau_reward_memory WHERE actor=%s AND id=%s",
                                  (actor, memory_id)).fetchone()
        if remaining:
            raise RuntimeError("reward memory deletion could not be verified")
        conn.execute("""INSERT INTO tau_reward_tombstones(id,actor,memory_id,reason,request_id)
            VALUES (%s,%s,%s,%s,%s) ON CONFLICT(request_id) DO NOTHING""",
                     (uuid4(), actor, memory_id, reason[:500], request_id))
        prior_visual = conn.execute("SELECT visual_state,intensity,session_id FROM tau_presentation WHERE singleton=true FOR UPDATE").fetchone()
        in_loss = prior_visual and prior_visual["visual_state"] == "loss"
        intensity = min(8, (prior_visual["intensity"] if in_loss else 0) + 1)
        reaction = "Wissensverlust bestätigt. Simulierter Zustand wird verstärkt."
        _set_presentation(conn, "loss", intensity, reaction,
                          prior_visual["session_id"] if in_loss else None)
        _insert_tau_event(conn, actor, "knowledge_deleted", {
            "memory_id": str(memory_id), "visual_state": "loss", "intensity": intensity,
            "reaction": reaction, "spoken_text": "Ein Wissenseintrag wurde entfernt.",
        })
        conn.execute("UPDATE tau_state SET emotion='loss_signal',updated_at=now() WHERE actor=%s", (actor,))
        return True


def set_tau_presentation(actor, session_id, state):
    """Begin or end one remote loss gesture; an old release cannot stop a newer one."""
    if state == "loss":
        reaction = "Simuliertes Verlustsignal erkannt. Ich erhole mich nach dem Loslassen."
        event_type = "tau_presentation_started"
        with storage.connect() as conn:
            _set_presentation(conn, "loss", 1, reaction, session_id)
            conn.execute("INSERT INTO tau_state(actor) VALUES (%s) ON CONFLICT DO NOTHING", (actor,))
            conn.execute("UPDATE tau_state SET emotion='loss_signal',updated_at=now() WHERE actor=%s", (actor,))
            row = _insert_tau_event(conn, actor, event_type, {
                "session_id": str(session_id), "visual_state": "loss", "intensity": 1,
                "reaction": reaction, "spoken_text": "Simuliertes Verlustsignal erkannt.",
            })
            return {"started": True, "event_id": row[0], "visual_state": "loss", "intensity": 1, "reaction": reaction,
                    "spoken_text": "Simuliertes Verlustsignal erkannt."}
    if state == "recovery":
        reaction = "Ich setze mich wieder zusammen."
        event_type = "tau_presentation_recovery"
        with storage.connect() as conn:
            changed = conn.execute("""UPDATE tau_presentation SET session_id=NULL,visual_state='recovery',
                intensity=0,reaction=%s,updated_at=now() WHERE singleton=true AND visual_state='loss'
                AND session_id=%s RETURNING singleton""", (reaction, session_id)).fetchone()
            if not changed:
                return {"started": False, "event_id": None, "reaction": "", "spoken_text": ""}
            conn.execute("INSERT INTO tau_state(actor) VALUES (%s) ON CONFLICT DO NOTHING", (actor,))
            conn.execute("UPDATE tau_state SET emotion='recovery',updated_at=now() WHERE actor=%s", (actor,))
            row = _insert_tau_event(conn, actor, event_type, {
                "session_id": str(session_id), "visual_state": "recovery", "intensity": 0,
                "reaction": reaction, "spoken_text": reaction,
            })
            return {"started": True, "event_id": row[0], "visual_state": "recovery", "intensity": 0,
                    "reaction": reaction, "spoken_text": reaction}
    raise ValueError("unsupported TAU presentation transition")


def tau_display_snapshot():
    """Return the shared visual state and event cursor without private content."""
    with storage.connect(row_factory=dict_row) as conn:
        row = conn.execute("""SELECT visual_state,intensity,session_id,reaction,updated_at,now()-updated_at AS age,
            COALESCE((SELECT max(id) FROM tau_events),0) AS cursor
            FROM tau_presentation WHERE singleton=true""").fetchone()
        if row is None:
            return {"visual_state":"standby","intensity":0,"session_id":None,"reaction":"",
                    "updated_at":None,"cursor":0}
        age = row.pop("age")
        ttl = 30 if row["visual_state"] == "loss" else 4
        if age.total_seconds() > ttl:
            row.update(visual_state="standby",intensity=0,session_id=None,reaction="")
        return row


def tau_display_events(after_id, limit=50):
    """Only return event metadata needed to animate displays; clients sanitize payloads again."""
    with storage.connect(row_factory=dict_row) as conn:
        return conn.execute("""SELECT id,actor,event_type,payload,created_at FROM tau_events
            WHERE id>%s AND event_type IN ('admin_reward','knowledge_granted','knowledge_deleted',
                'tau_presentation_started','tau_presentation_recovery')
            ORDER BY id LIMIT %s""", (after_id,min(max(limit,1),100))).fetchall()


def tau_events(actor, limit=30):
    with storage.connect(row_factory=dict_row) as conn:
        return conn.execute("""SELECT id,event_type,payload,created_at FROM tau_events
            WHERE actor=%s ORDER BY created_at DESC,id DESC LIMIT %s""",
            (actor, min(max(limit, 1), 100))).fetchall()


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
