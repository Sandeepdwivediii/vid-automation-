"""SQLite (WAL) persistence with numbered, transactional migrations. Raw imports are stored immutably by hash."""
from __future__ import annotations
import json, sqlite3, time
from pathlib import Path
from .env import ROOT

DB_PATH = ROOT / "state" / "studio.db"

MIGRATIONS: list[tuple[int, str, str]] = [
(1, "core entities", """
CREATE TABLE channels (id TEXT PRIMARY KEY, name TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'provisional', config_json TEXT NOT NULL, updated_at TEXT NOT NULL);
CREATE TABLE schedules (id INTEGER PRIMARY KEY, channel_id TEXT NOT NULL REFERENCES channels(id), format TEXT NOT NULL, rule TEXT NOT NULL, active INTEGER NOT NULL DEFAULT 1);
CREATE TABLE jobs (
  id INTEGER PRIMARY KEY, idem_key TEXT NOT NULL UNIQUE, channel_id TEXT NOT NULL REFERENCES channels(id), slot TEXT NOT NULL, format TEXT NOT NULL, revision INTEGER NOT NULL DEFAULT 1,
  state TEXT NOT NULL CHECK (state IN ('QUEUED','RESEARCH','SCRIPT','COMPILE','ASSETS','AUDIO','PREVIEW','RENDER','QA','REVIEW','READY','EXPORTED','PUBLISHED','BLOCKED','FAILED','CANCELLED','RETRY_WAIT')),
  resume_state TEXT, project_dir TEXT, attempts INTEGER NOT NULL DEFAULT 0, max_attempts INTEGER NOT NULL DEFAULT 3, not_before REAL NOT NULL DEFAULT 0,
  lease_owner TEXT, lease_until REAL, heartbeat_at REAL, last_error TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
CREATE INDEX jobs_state ON jobs(state, not_before);
CREATE TABLE stage_runs (id INTEGER PRIMARY KEY, job_id INTEGER NOT NULL REFERENCES jobs(id), stage TEXT NOT NULL, status TEXT NOT NULL, started_at REAL NOT NULL, ended_at REAL,
  inputs_hash TEXT, outputs_json TEXT, version TEXT, resources_json TEXT, error TEXT);
CREATE TABLE videos (id TEXT PRIMARY KEY, job_id INTEGER REFERENCES jobs(id), channel_id TEXT NOT NULL REFERENCES channels(id), title TEXT, format TEXT NOT NULL, script_hash TEXT, duration_s REAL,
  topic_id TEXT, hook TEXT, experiment_id TEXT, revision INTEGER NOT NULL DEFAULT 1, superseded_by TEXT, status TEXT NOT NULL DEFAULT 'draft', created_at TEXT NOT NULL);
CREATE TABLE scenes (id TEXT NOT NULL, video_id TEXT NOT NULL REFERENCES videos(id), idx INTEGER NOT NULL, start_s REAL NOT NULL, end_s REAL NOT NULL, segment_ids TEXT NOT NULL, content_hash TEXT, PRIMARY KEY (video_id, id));
CREATE TABLE artifacts (sha256 TEXT PRIMARY KEY, kind TEXT NOT NULL, path TEXT NOT NULL, bytes INTEGER NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE video_artifacts (video_id TEXT NOT NULL REFERENCES videos(id), role TEXT NOT NULL, sha256 TEXT NOT NULL REFERENCES artifacts(sha256), PRIMARY KEY (video_id, role));
CREATE TABLE sources (id TEXT PRIMARY KEY, url TEXT, title TEXT, publisher TEXT, tier TEXT, accessed TEXT, observed_json TEXT);
CREATE TABLE claims (id TEXT NOT NULL, video_id TEXT NOT NULL REFERENCES videos(id), text TEXT NOT NULL, type TEXT NOT NULL, status TEXT NOT NULL, source_ids TEXT NOT NULL, PRIMARY KEY (video_id, id));
CREATE TABLE assets (id TEXT NOT NULL, version INTEGER NOT NULL, type TEXT NOT NULL, path TEXT NOT NULL, sha256 TEXT NOT NULL, source TEXT, license TEXT NOT NULL, attribution TEXT,
  commercial_ok INTEGER, quarantined INTEGER NOT NULL DEFAULT 0, meta_json TEXT, PRIMARY KEY (id, version));
CREATE TABLE imports (id INTEGER PRIMARY KEY, channel_id TEXT REFERENCES channels(id), platform TEXT NOT NULL, file_sha256 TEXT NOT NULL UNIQUE, raw_path TEXT NOT NULL, mapping_json TEXT,
  rows_total INTEGER, rows_ok INTEGER, rows_quarantined INTEGER, status TEXT NOT NULL, imported_at TEXT NOT NULL);
CREATE TABLE observations (id INTEGER PRIMARY KEY, import_id INTEGER NOT NULL REFERENCES imports(id), platform TEXT NOT NULL, platform_video_id TEXT NOT NULL, video_id TEXT REFERENCES videos(id),
  observed_at TEXT NOT NULL, window TEXT, metrics_json TEXT NOT NULL, UNIQUE (platform, platform_video_id, observed_at, window));
CREATE TABLE experiments (id TEXT PRIMARY KEY, channel_id TEXT NOT NULL REFERENCES channels(id), spec_json TEXT NOT NULL, status TEXT NOT NULL, created_at TEXT NOT NULL, concluded_json TEXT);
CREATE TABLE strategies (channel_id TEXT NOT NULL REFERENCES channels(id), version INTEGER NOT NULL, parent INTEGER, rules_json TEXT NOT NULL, rationale TEXT NOT NULL, risk TEXT NOT NULL,
  active INTEGER NOT NULL DEFAULT 0, approved_by TEXT, created_at TEXT NOT NULL, PRIMARY KEY (channel_id, version));
CREATE TABLE approvals (id INTEGER PRIMARY KEY, video_id TEXT NOT NULL REFERENCES videos(id), artifact_sha256 TEXT NOT NULL, decision TEXT NOT NULL CHECK (decision IN ('approve','reject')),
  reviewer TEXT NOT NULL, notes TEXT, rubric_json TEXT, decided_at TEXT NOT NULL);
CREATE TABLE publication_receipts (id INTEGER PRIMARY KEY, video_id TEXT NOT NULL REFERENCES videos(id), platform TEXT NOT NULL, account TEXT NOT NULL, artifact_sha256 TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('prepared','exported','uploading','ambiguous','published','failed')), platform_video_id TEXT, scheduled_for TEXT, detail_json TEXT, created_at TEXT NOT NULL,
  UNIQUE (video_id, platform, account));
CREATE TABLE resource_samples (id INTEGER PRIMARY KEY, job_id INTEGER REFERENCES jobs(id), stage TEXT, at REAL NOT NULL, cpu_pct REAL, rss_mb REAL, disk_free_gb REAL, note TEXT);
CREATE TABLE audit_events (id INTEGER PRIMARY KEY, at TEXT NOT NULL, actor TEXT NOT NULL, action TEXT NOT NULL, entity TEXT, detail_json TEXT);
CREATE TABLE research_items (id INTEGER PRIMARY KEY, channel_id TEXT NOT NULL REFERENCES channels(id), url TEXT NOT NULL, title TEXT, creator TEXT, published_at TEXT, observed_at TEXT NOT NULL,
  metrics_json TEXT, provenance TEXT NOT NULL, access_note TEXT, UNIQUE (channel_id, url, observed_at));
CREATE TABLE topics (id TEXT PRIMARY KEY, channel_id TEXT NOT NULL REFERENCES channels(id), title TEXT NOT NULL, fingerprint TEXT NOT NULL, status TEXT NOT NULL, evergreen INTEGER NOT NULL DEFAULT 1,
  score_json TEXT, packet_json TEXT, created_at TEXT NOT NULL, used_by TEXT);
CREATE INDEX topics_fp ON topics(channel_id, fingerprint);
"""),
]


def now_iso() -> str: return time.strftime("%Y-%m-%dT%H:%M:%S")


def connect(path: Path | str = DB_PATH) -> sqlite3.Connection:
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(path), timeout=30, isolation_level=None)  # autocommit; explicit BEGIN for transactions
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA journal_mode=WAL"); con.execute("PRAGMA foreign_keys=ON"); con.execute("PRAGMA busy_timeout=30000")
    migrate(con)
    return con


def schema_version(con) -> int:
    con.execute("CREATE TABLE IF NOT EXISTS schema_migrations (version INTEGER PRIMARY KEY, name TEXT NOT NULL, applied_at TEXT NOT NULL)")
    r = con.execute("SELECT MAX(version) v FROM schema_migrations").fetchone(); return r["v"] or 0


def migrate(con) -> list[int]:
    applied = []; cur = schema_version(con)
    for v, name, sql in MIGRATIONS:
        if v <= cur: continue
        con.execute("BEGIN IMMEDIATE")
        try:
            for stmt in [s for s in sql.split(";") if s.strip()]: con.execute(stmt)
            con.execute("INSERT INTO schema_migrations VALUES (?,?,?)", (v, name, now_iso())); con.execute("COMMIT"); applied.append(v)
        except Exception:
            con.execute("ROLLBACK"); raise
    return applied


def audit(con, actor: str, action: str, entity: str | None = None, detail: dict | None = None) -> None:
    con.execute("INSERT INTO audit_events (at, actor, action, entity, detail_json) VALUES (?,?,?,?,?)", (now_iso(), actor, action, entity, json.dumps(detail or {}, default=str)))


def backup(con, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True); out = sqlite3.connect(str(dest)); con.backup(out); out.close(); return dest
