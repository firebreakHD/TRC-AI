"""The shared allowlist of persistent TRC data and channel compatibility rules."""
from contextlib import contextmanager
from datetime import UTC, datetime
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3

from psycopg import sql

from .. import network, settings, storage
from ..intelligence import store as chat
from ..obsidian import sync
from ..rag.config import Config as RagConfig
from . import archive

DATA = Path("/data")
OPTIONS = Path("/run/trc/options.json")
PG = {
    "imports": ("workflow_records", "workflow_requests"),
    "knowledge": ("rag_index", "rag_documents", "rag_chunks", "rag_jobs", "rag_worker"),
    "agent": ("intelligence_memory", "intelligence_observations", "intelligence_jobs", "tau_state",
              "tau_reward_memory", "tau_reward_tombstones", "tau_events", "tau_adaptive_strategies",
              "tau_skills", "tau_resource_samples", "tau_autonomy_config", "tau_presentation"),
    "briefing": ("briefing_drafts", "briefing_done_mail"),
}
PG_INTRODUCED = {table: "006_autonomy.sql" for table in PG["agent"] if table.startswith("tau_")}
PG_INTRODUCED["tau_presentation"] = "008_tau_presentation.sql"
CHAT = ("chats", "messages", "attachments")
JSON = {
    "preferences": "settings/preferences.json",
    "integrations": "settings/integrations.json",
    "profiles": "settings/profiles.json",
    "supervisor": "settings/supervisor.json",
    "browser": "settings/browser.json",
    "schedule": "settings/schedule.json",
    "obsidian": "settings/obsidian.json",
}
LABELS = {
    "preferences": "Allgemeine Einstellungen", "integrations": "Netzwerk und Integrationen",
    "profiles": "Assistenten, Routing, Sprache und Toolrechte", "supervisor": "Home-Assistant-App-Optionen",
    "browser": "Darstellung dieses Browsers", "schedule": "Sicherungszeitplan",
    "obsidian": "Obsidian-Profile und LiveSync-Einstellungen", "chats": "Chats, Nachrichten und Anhänge",
    "imports": "Importe, Marktdaten, Nachrichten, Berichte und Idempotenz",
    "market": "Nur historische Marktdaten",
    "knowledge": "Originale, Obsidian-Spiegel, Wissensdaten und Embeddings",
    "agent": "Gedächtnis, Kontext und Hintergrundaufträge", "briefing": "Mail-Entwürfe und Inbox-Status",
}
CONFIG_AREAS = tuple(JSON)
PRIVATE = {"profiles", "obsidian", "chats", "imports", "market", "knowledge", "agent", "briefing"}
VAULT = re.compile(r"[a-f0-9]{32}")
SEMVER = re.compile(r"[0-9]{1,6}\.[0-9]{1,6}\.[0-9]{1,6}")
MAX_JSON = 12 * archive.BLOCK
PG_CSV = sql.SQL(" WITH (FORMAT CSV)")
TOKEN_KEYS = {"admin_token", "workflow_token", "chat_token"}


def utcnow():
    return datetime.now(UTC).isoformat()


def version_parts(version):
    if not isinstance(version, str) or not SEMVER.fullmatch(version):
        raise archive.Invalid("Die TRC-Version im Backup ist ungültig.")
    return tuple(map(int, version.split(".")))


def columns(conn, table):
    return [row[0] for row in conn.execute("""
        SELECT attname FROM pg_attribute
        WHERE attrelid=to_regclass(%s) AND attnum>0 AND NOT attisdropped AND attgenerated=''
        ORDER BY attnum
    """, (f"public.{table}",))]


def pg_layout(conn):
    return {table: fields for tables in PG.values() for table in tables if (fields := columns(conn, table))}


def expected_migrations():
    return {file.name: sha256(file.read_bytes()).hexdigest() for file in sorted(storage.MIGRATIONS.glob("*.sql"))}


def manifest_pg_tables(manifest, areas):
    schema = manifest.get("schema")
    if not isinstance(schema, dict) or not isinstance(schema.get("postgres_migrations"), dict):
        raise archive.Invalid("Die PostgreSQL-Migrationsliste ist ungültig.")
    migrations = schema["postgres_migrations"]
    return [table for area in areas for table in PG.get(area, ())
            if table not in PG_INTRODUCED or PG_INTRODUCED[table] in migrations]


def channel():
    return (os.environ.get("TRC_RELEASE_CHANNEL", "stable"), os.environ.get("TRC_RELEASE_VERSION", "0.7.0"))


def available():
    files = expected_migrations()
    return [area for area in LABELS if area != "agent" or "004_intelligence.sql" in files
            if area != "briefing" or "005_briefing.sql" in files]


def presets():
    common = list(CONFIG_AREAS)
    return {"settings": common, "users": [*common, *(a for a in ("chats", "agent", "briefing") if a in available())],
            "full": [area for area in available() if area != "market"]}


def selection(areas, allowed):
    if not isinstance(areas, list) or not areas or not all(isinstance(area, str) and area in allowed for area in areas):
        raise archive.Invalid("Wähle mindestens einen verfügbaren Datenbereich.")
    result = set(areas)
    if "imports" in result:
        result.discard("market")
    if "knowledge" in result:
        if "obsidian" not in allowed:
            raise archive.Invalid("Für den Spiegel fehlt die Obsidian-Konfiguration.")
        result.add("obsidian")
    return [area for area in LABELS if area in result]


def needs_password(areas, secrets):
    return secrets or bool(PRIVATE.intersection(areas))


def json_file(path, default):
    try:
        with archive.open_regular(path) as stream:
            raw = stream.read(MAX_JSON + 1)
    except FileNotFoundError:
        return default
    if len(raw) > MAX_JSON:
        raise archive.Invalid("Eine Konfiguration überschreitet das Größenlimit.")
    return archive.decode(raw)


def checked_json(zipfile, name):
    if zipfile.getinfo(name).file_size > MAX_JSON:
        raise archive.Invalid("Eine Konfiguration überschreitet das Größenlimit.")
    return archive.decode(zipfile.read(name))


def without_credentials(value):
    return {"integrations": {
        name: {**entry, "settings": {**entry["settings"], "enabled":
                    entry["settings"]["enabled"] and entry["settings"].get("auth_mode", "none") == "none"},
               "credential": {}}
        for name, entry in value.get("integrations", {}).items()
    }}


def export_settings(area, secrets, browser, schedule):
    if area == "preferences":
        return json_file(settings.PREFERENCES, {})
    if area == "integrations":
        value = network.load_state()
        return value if secrets else without_credentials(value)
    if area == "browser":
        return browser
    if area == "schedule":
        return schedule
    if area == "supervisor":
        return {key: value for key, value in json_file(OPTIONS, {}).items() if secrets or key not in TOKEN_KEYS}
    if area == "profiles":
        with chat.connect() as conn:
            return dict(conn.execute("SELECT name,body FROM configuration"))
    profiles = {}
    for vault in sync.vaults():
        model = sync.read_profile(vault)
        if model:
            profile = model.model_dump()
            if not secrets:
                for key in sync.SECRET_KEYS:
                    if key in profile:
                        profile[key] = ""
                if profile["encrypt"]:
                    profile.update(enabled=False, automatic=False, on_start=False)
            status = json_file(sync.location(vault) / "status.json", {})
            profiles[vault] = {"profile": profile, "paused": status.get("paused", False)}
    return {"profiles": profiles, "control": json_file(sync.ROOT / "control.json", {})}


def copy_query(table, fields, direction):
    identifier = sql.Identifier("public", table)
    fields = sql.SQL(",").join(map(sql.Identifier, fields))
    return sql.SQL("COPY {} ({}) {} STD{}").format(
        identifier, fields, sql.SQL("FROM" if direction == "in" else "TO"),
        sql.SQL("IN" if direction == "in" else "OUT")) + PG_CSV


def export_pg(conn, writer, areas, folder, layout):
    counts = {}
    for area in areas:
        for table in PG.get(area, ()):
            if table not in layout:
                raise archive.Invalid("Das PostgreSQL-Schema ist unvollständig.")
            path = folder / "table.csv"
            with path.open("wb") as target, conn.cursor().copy(copy_query(table, layout[table], "out")) as copy:
                for block in copy:
                    target.write(block)
            with path.open("rb") as source:
                writer.add(f"pg/{table}.csv", source)
            path.unlink()
            counts[table] = conn.execute(sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier("public", table))).fetchone()[0]
    return counts


def export_market(conn, writer, folder):
    path = folder / "market.csv"
    statement = sql.SQL("COPY (SELECT * FROM workflow_records WHERE area='market-prices') TO STDOUT") + PG_CSV
    with path.open("wb") as target, conn.cursor().copy(statement) as copy:
        for block in copy:
            target.write(block)
    with path.open("rb") as source:
        writer.add("pg/market.csv", source)
    path.unlink()
    return conn.execute("SELECT count(*) FROM workflow_records WHERE area='market-prices'").fetchone()[0]


def restore_market(conn, zipfile, manifest, layout):
    names = layout["workflow_records"]
    if manifest["schema"]["columns"].get("market") != names:
        raise archive.Invalid("Die Marktdaten passen nicht zum Zielschema.")
    conn.execute("CREATE TEMP TABLE trc_prices (LIKE workflow_records INCLUDING DEFAULTS) ON COMMIT DROP")
    fields = sql.SQL(",").join(map(sql.Identifier, names))
    copy_query = sql.SQL("COPY trc_prices ({}) FROM STDIN").format(fields) + PG_CSV
    with zipfile.open("pg/market.csv") as stream, conn.cursor().copy(copy_query) as copy:
        while block := stream.read(archive.BLOCK):
            copy.write(block)
    total, valid = conn.execute("SELECT count(*), count(*) FILTER (WHERE area='market-prices') FROM trc_prices").fetchone()
    if total != valid or total != manifest["counts"]["market"]:
        raise archive.Invalid("Die selektive Marktsicherung enthält zusätzliche oder fehlende Datensätze.")
    conn.execute("DELETE FROM workflow_records WHERE area='market-prices'")
    conn.execute(sql.SQL("INSERT INTO workflow_records ({}) SELECT {} FROM trc_prices").format(fields, fields))


@contextmanager
def chat_snapshot(path):
    with sqlite3.connect(path) as target:
        target.row_factory = sqlite3.Row
        with chat.connect() as source:
            source.backup(target)
        yield target


def export_chat(writer, folder):
    counts = {}
    with chat_snapshot(folder / "chat.sqlite") as db:
        for table in CHAT:
            count = 0
            path = folder / "rows.jsonl"
            with path.open("wb") as stream:
                for row in db.execute(f"SELECT * FROM {table}"):
                    stream.write(archive.json_bytes(dict(row)) + b"\n")
                    count += 1
            with path.open("rb") as stream:
                writer.add(f"chat/{table}.jsonl", stream)
            path.unlink()
            counts[table] = count
        sqlite_version = db.execute("PRAGMA user_version").fetchone()[0]
    return counts, sqlite_version


def root_files(root):
    if root.is_symlink():
        raise archive.Invalid("Eine Backup-Quelle ist ein symbolischer Link.")
    for directory, folders, filenames in os.walk(root, followlinks=False):
        for name in sorted(folders + filenames):
            if (Path(directory) / name).is_symlink():
                raise archive.Invalid("Eine Backup-Quelle enthält einen symbolischen Link.")
        for name in sorted(filenames):
            path = Path(directory) / name
            yield path.relative_to(root).as_posix(), path


def export_documents(writer):
    count = 0
    for name, file in root_files(DATA / "documents"):
        if not Path(name).name.startswith("."):
            with archive.open_regular(file) as stream:
                writer.add(f"files/documents/{name}", stream)
            count += 1
    for vault in sync.vaults():
        root = sync.location(vault)
        for name, file in root_files(root):
            if name in {"current.json", "status.json", "queue.json", "removed.json"} or name.startswith("snapshots/"):
                with archive.open_regular(file) as stream:
                    writer.add(f"files/vaults/{vault}/{name}", stream)
                count += 1
    return count


def write(source, folder, areas, password, secrets, browser, schedule):
    areas = selection(areas, available())
    path = folder / "payload.zip"
    counts = {}
    release, version = channel()
    with storage.connect() as conn:
        conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
        conn.execute("SET LOCAL statement_timeout = '300s'")
        migrations = dict(conn.execute("SELECT name,sha256 FROM schema_migrations"))
        layout = pg_layout(conn)
        actual = {name for name, in conn.execute("SELECT tablename FROM pg_tables WHERE schemaname='public'")}
        if actual != {"schema_migrations", *layout} or migrations != expected_migrations():
            raise archive.Invalid("Ein persistenter PostgreSQL-Bereich ist unbekannt oder noch nicht migriert.")
        with chat.connect() as db:
            sqlite_version = db.execute("PRAGMA user_version").fetchone()[0]
            tables = {name for name, in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if tables != {*CHAT, "configuration"}:
                raise archive.Invalid("Ein persistenter SQLite-Bereich ist unbekannt.")
        identity = conn.execute("SELECT model, dimensions FROM rag_index").fetchone()
        with archive.zip_writer(path) as zipfile:
            writer = archive.Writer(zipfile)
            for area in areas:
                if area in JSON:
                    writer.json(JSON[area], export_settings(area, secrets, browser, schedule))
            counts.update(export_pg(conn, writer, areas, folder, layout))
            if "market" in areas:
                counts["market"] = export_market(conn, writer, folder)
            columns = {table: layout[table] for area in areas for table in PG.get(area, ())}
            if "market" in areas:
                columns["market"] = layout["workflow_records"]
            if "chats" in areas:
                chat_counts, sqlite_version = export_chat(writer, folder)
                counts.update(chat_counts)
            if "knowledge" in areas:
                counts["files"] = export_documents(writer)
            manifest = {
                "format": archive.FORMAT, "created_at": utcnow(), "channel": release, "version": version,
                "areas": areas, "secrets": secrets, "encrypted": bool(password), "counts": counts,
                "schema": {"postgres_major": int(conn.execute("SHOW server_version_num").fetchone()[0]) // 10000,
                           "postgres_migrations": migrations, "sqlite": sqlite_version,
                           "columns": columns},
                "index": {"model": identity[0], "dimensions": identity[1]} if "knowledge" in areas and identity else None,
                "compatibility": {"format": archive.FORMAT, "kind": "validated-data-only"},
                "entries": writer.entries,
            }
            zipfile.writestr("manifest.json", archive.json_bytes(manifest))
    if password:
        with path.open("rb") as clear, source.open("xb") as destination:
            archive.seal(clear, destination, password)
            destination.flush()
            os.fsync(destination.fileno())
    else:
        with path.open("rb") as file:
            os.fsync(file.fileno())
        path.replace(source)
    return manifest


def compatible(manifest, areas):
    release, target = channel()
    source = manifest.get("channel")
    if source not in {"stable", "dev"}:
        raise archive.Invalid("Unbekannter Quellkanal.")
    source_version = version_parts(manifest.get("version"))
    target_version = version_parts(target)
    if source == release and source_version > target_version:
        raise archive.Invalid("Das Backup stammt aus einer neueren TRC-Version desselben Kanals.")
    schema = manifest.get("schema")
    if not isinstance(schema, dict) or schema.get("postgres_major") != 18 or schema.get("sqlite") not in {2, 4}:
        raise archive.Invalid("Die Datenbankschemata werden von diesem Build nicht unterstützt.")
    migrations = schema.get("postgres_migrations")
    if not isinstance(migrations, dict):
        raise archive.Invalid("Die PostgreSQL-Migrationsliste ist ungültig.")
    expected = expected_migrations()
    core = {"001_workflow_records.sql", "002_knowledge.sql", "003_market_history.sql"}
    if not core.issubset(migrations) or any(migrations[key] != expected[key] for key in core):
        raise archive.Invalid("Die gemeinsamen PostgreSQL-Migrationen stimmen nicht mit dem Ziel überein.")
    if source == release and any(expected.get(name) != digest for name, digest in migrations.items()):
        raise archive.Invalid("Das PostgreSQL-Schema enthält unbekannte oder geänderte Migrationen.")
    if release == "stable" and schema["sqlite"] > 2 and {"chats", "profiles"}.intersection(areas):
        raise archive.Invalid("Dieses neuere Chat- oder Profilschema kann Stable nicht vollständig übernehmen.")
    if any(area not in available() for area in areas):
        raise archive.Invalid("Gewählte Datenbereiche fehlen im Zielkanal.")
    if "agent" in areas and migrations.get("004_intelligence.sql") != expected.get("004_intelligence.sql"):
        raise archive.Invalid("Das Schema der Agentendaten ist inkompatibel.")
    if "briefing" in areas and migrations.get("005_briefing.sql") != expected.get("005_briefing.sql"):
        raise archive.Invalid("Das Schema der Briefingdaten ist inkompatibel.")
    return source != release


def expected_members(manifest):
    areas = selection(manifest.get("areas"), list(LABELS))
    if areas != manifest["areas"] or type(manifest.get("secrets")) is not bool or type(manifest.get("encrypted")) is not bool:
        raise archive.Invalid("Das Manifest enthält ungültige Datenbereiche oder Sicherheitsmerkmale.")
    if needs_password(areas, manifest["secrets"]) and not manifest["encrypted"]:
        raise archive.Invalid("Vertrauliche Backup-Bereiche benötigen eine Verschlüsselung.")
    counts = manifest.get("counts")
    if not isinstance(counts, dict) or any(type(value) is not int or value < 0 for value in counts.values()):
        raise archive.Invalid("Das Manifest enthält ungültige Datensatzanzahlen.")
    needed = {JSON[area] for area in areas if area in JSON}
    pg_tables = manifest_pg_tables(manifest, areas)
    needed.update(f"pg/{table}.csv" for table in pg_tables)
    if "market" in areas:
        needed.add("pg/market.csv")
    if "chats" in areas:
        needed.update(f"chat/{table}.jsonl" for table in CHAT)
    actual = set(manifest["entries"])
    if not needed.issubset(actual):
        raise archive.Invalid("Für einen gewählten Bereich fehlen Nutzdaten.")
    for name in actual - needed:
        parts = archive.member(name).parts
        if "knowledge" not in areas or parts[0] != "files" or (
            not (len(parts) >= 3 and parts[1] == "documents") and
            not (len(parts) >= 4 and parts[1] == "vaults" and VAULT.fullmatch(parts[2]) and
                 ((len(parts) == 4 and parts[3] in {"current.json", "queue.json", "status.json", "removed.json"})
                  or (len(parts) >= 6 and parts[3] == "snapshots" and VAULT.fullmatch(parts[4]))))
        ):
            raise archive.Invalid("Der Datenpfad gehört zu keinem gesicherten Bereich.")
    valid_counts = set(pg_tables)
    if "market" in areas:
        valid_counts.add("market")
    if "chats" in areas:
        valid_counts.update(CHAT)
    if "knowledge" in areas:
        valid_counts.add("files")
        if counts.get("files") != len(actual - needed):
            raise archive.Invalid("Die Anzahl gesicherter Dateien stimmt nicht.")
    if counts.keys() != valid_counts:
        raise archive.Invalid("Die Datensatzanzahlen im Manifest sind unvollständig.")


def pg_restore(conn, zipfile, manifest, areas, cross):
    tables = manifest_pg_tables(manifest, areas)
    # Deletion tombstones outlive any imported snapshot. Restoring an older agent
    # archive must never resurrect explicitly deleted reward knowledge.
    preserve_tables = {"tau_reward_tombstones"} if "agent" in areas and "tau_reward_tombstones" in tables else set()
    if preserve_tables:
        conn.execute("CREATE TEMP TABLE tau_restore_tombstones ON COMMIT DROP AS SELECT * FROM tau_reward_tombstones")
    layout = pg_layout(conn)
    if "market" in areas:
        restore_market(conn, zipfile, manifest, layout)
    if not tables:
        return
    try:
        if any(layout[table] != manifest["schema"]["columns"][table] for table in tables):
            raise KeyError
    except (KeyError, TypeError) as exc:
        raise archive.Invalid("Die Tabellenspalten passen nicht zum Zielschema.") from exc
    reset_tables = tables
    if reset_tables:
        conn.execute(sql.SQL("TRUNCATE {}").format(sql.SQL(",").join(sql.Identifier("public", table) for table in reset_tables)))
    for table in tables:
        with zipfile.open(f"pg/{table}.csv") as stream, conn.cursor().copy(copy_query(table, layout[table], "in")) as copy:
            while block := stream.read(archive.BLOCK):
                copy.write(block)
        if conn.execute(sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier("public", table))).fetchone()[0] != manifest["counts"][table]:
            raise archive.Invalid("Die importierte Datensatzanzahl stimmt nicht.")
    sequences = conn.execute("""SELECT c.relname,a.attname,
        pg_get_serial_sequence(quote_ident(n.nspname)||'.'||quote_ident(c.relname),a.attname)
        FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
        JOIN pg_attribute a ON a.attrelid=c.oid
        WHERE n.nspname='public' AND c.relname=ANY(%s) AND a.attnum>0 AND NOT a.attisdropped""",
        (tables,)).fetchall()
    for table, field, sequence in sequences:
        if sequence:
            conn.execute(sql.SQL("""SELECT setval(%s::regclass,
                GREATEST(COALESCE((SELECT max({}) FROM {}),0),
                         COALESCE(pg_sequence_last_value(%s::regclass),0),1),true)""").format(
                    sql.Identifier(field), sql.Identifier("public", table)), (sequence, sequence))
    if "knowledge" in areas:
        conn.execute("UPDATE rag_jobs SET state='pending', lease_until=NULL, lease_token=NULL WHERE state='running'")
        conn.execute("""INSERT INTO rag_worker (phase,repair_requested) VALUES ('starting',true)
                     ON CONFLICT (singleton) DO UPDATE SET repair_requested=true""")
    if "agent" in areas:
        if preserve_tables:
            conn.execute("""INSERT INTO tau_reward_tombstones SELECT * FROM tau_restore_tombstones
                         ON CONFLICT (request_id) DO NOTHING""")
        conn.execute("""INSERT INTO tau_reward_tombstones(id,actor,memory_id,deleted_at,reason,request_id)
            SELECT md5('legacy-tombstone:' || actor || ':' || id::text)::uuid,
                   actor,id,deleted_at,'legacy_soft_deleted_reward_memory',
                   md5('legacy-request:' || actor || ':' || id::text)::uuid
            FROM tau_reward_memory m WHERE deleted_at IS NOT NULL
              AND NOT EXISTS (SELECT 1 FROM tau_reward_tombstones t WHERE t.actor=m.actor AND t.memory_id=m.id)
            ON CONFLICT(request_id) DO NOTHING""")
        conn.execute("""DELETE FROM tau_reward_memory m USING tau_reward_tombstones t
                     WHERE m.id=t.memory_id AND m.actor=t.actor""")
        conn.execute("DELETE FROM tau_reward_memory WHERE deleted_at IS NOT NULL")
        # A restore never resumes a phone hold gesture from an old snapshot.
        conn.execute("""UPDATE tau_presentation SET session_id=NULL,visual_state='standby',
                     intensity=0,reaction='',updated_at=now() WHERE singleton=true""")
        if cross or channel()[0] == "dev":
            conn.execute("UPDATE intelligence_jobs SET state='cancelled',lease_until=NULL WHERE state IN ('queued','running')")
    if "briefing" in areas:
        conn.execute("UPDATE briefing_drafts SET state='uncertain' WHERE state='sending'")


def stage_chat(path, zipfile, manifest, areas, cross, owner):
    with chat_snapshot(path) as db:
        target = db.execute("PRAGMA user_version").fetchone()[0]
        if "chats" in areas:
            db.execute("PRAGMA foreign_keys=ON")
            for table in reversed(CHAT):
                db.execute(f"DELETE FROM {table}")
            migration = target >= 4 and manifest["schema"]["sqlite"] <= 2
            for table in CHAT:
                fields = [row[1] for row in db.execute(f"PRAGMA table_info({table})")]
                variables = ",".join("?" for _ in fields)
                names = ",".join(fields)
                count = 0
                with zipfile.open(f"chat/{table}.jsonl") as stream:
                    while line := stream.readline(MAX_JSON + 1):
                        if len(line) > MAX_JSON:
                            raise archive.Invalid("Ein Chat-Datensatz ist zu groß.")
                        row = archive.decode(line)
                        if not isinstance(row, dict):
                            raise archive.Invalid("Ein Chat-Datensatz ist ungültig.")
                        if table == "chats" and migration and "owner" not in row:
                            row["owner"] = owner
                            row["original_profile"] = row["profile"] if row["profile"] == "general" else None
                            row["profile"] = "jarvis" if row["profile"] == "general" else row["profile"]
                            row["mode"] = "auto" if row["mode"] == "hermes" else row["mode"]
                        if row.keys() != set(fields):
                            raise archive.Invalid("Die Chat-Spalten passen nicht zum Zielschema.")
                        db.execute(f"INSERT INTO {table} ({names}) VALUES ({variables})", [row[field] for field in fields])
                        count += 1
                if count != manifest["counts"][table]:
                    raise archive.Invalid("Die Anzahl importierter Chats oder Nachrichten stimmt nicht.")
            db.execute("UPDATE messages SET state='interrupted' WHERE state IN ('running','acting')")
        if "profiles" in areas:
            profiles = checked_json(zipfile, JSON["profiles"])
            if not isinstance(profiles, dict):
                raise archive.Invalid("Die Profilkonfiguration ist ungültig.")
            from ..intelligence.routing import Policy
            if "policy" in profiles:
                policy = archive.decode(profiles["policy"])
                if target >= 4 and manifest["schema"]["sqlite"] <= 2:
                    old = policy.get("profiles", {}).pop("general", None)
                    if old is not None:
                        profiles["legacy_general_profile"] = archive.json_bytes(old).decode()
                    for value in policy.get("profiles", {}).values():
                        value["tools"] = [tool for tool in value["tools"] if tool != "hermes"]
                        if value.get("preferred") == "hermes":
                            value["preferred"] = "auto"
                if cross or channel()[0] == "dev":
                    policy["actions"] = []
                    policy["automation_path"] = ""
                Policy.model_validate(policy)
                profiles["policy"] = archive.json_bytes(policy).decode()
            for value in profiles.values():
                if not isinstance(value, str):
                    raise archive.Invalid("Ein Profilwert ist ungültig.")
                archive.decode(value)
            db.execute("DELETE FROM configuration")
            db.executemany("INSERT INTO configuration VALUES (?,?)", profiles.items())
        if db.execute("PRAGMA foreign_key_check").fetchone():
            raise archive.Invalid("Der Chat-Import enthält ungültige Verweise.")
        db.commit()
        db.execute("PRAGMA journal_mode=DELETE")
