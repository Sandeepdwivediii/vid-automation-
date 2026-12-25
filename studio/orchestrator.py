"""Durable job queue + orchestrator (control plane).

State machine: QUEUED → RESEARCH → SCRIPT → COMPILE → ASSETS → AUDIO → PREVIEW → RENDER → QA → REVIEW → READY → EXPORTED|PUBLISHED
Exceptional: BLOCKED, FAILED, CANCELLED, RETRY_WAIT. Idempotency key = channel|slot|format|r<revision>.
Leases: a worker owns a job until lease_until; expired leases are reclaimable (restart recovery). Production is
idempotent (TTS/alignment/frame caches), so a reclaimed job re-enters at its persisted state and resumes cheaply.
"""
from __future__ import annotations
import json, os, socket, time, traceback
from pathlib import Path
from . import db as DB

FLOW = ["QUEUED", "RESEARCH", "SCRIPT", "COMPILE", "ASSETS", "AUDIO", "PREVIEW", "RENDER", "QA", "REVIEW", "READY", "EXPORTED"]
TERMINAL = {"FAILED", "CANCELLED", "EXPORTED", "PUBLISHED"}
HUMAN = {"REVIEW", "READY", "BLOCKED"}  # not claimable by workers
ALLOWED = {s: {FLOW[i + 1]} for i, s in enumerate(FLOW[:-1])}
for s in FLOW[:9]: ALLOWED[s] |= set(FLOW[FLOW.index(s) + 1:10])  # stages may be skipped forward (e.g. no research needed), never past REVIEW
ALLOWED["READY"] = {"EXPORTED", "PUBLISHED"}; ALLOWED["REVIEW"] = {"READY", "BLOCKED", "SCRIPT", "COMPILE"}  # reject → back to script/compile
for s in list(ALLOWED): ALLOWED[s] |= {"BLOCKED", "FAILED", "CANCELLED", "RETRY_WAIT"}
ALLOWED["BLOCKED"] = {"QUEUED", "SCRIPT", "COMPILE", "CANCELLED"}
ALLOWED["RETRY_WAIT"] = set(FLOW[:9]) | {"CANCELLED", "FAILED"}
STAGE_TO_STATE = {"editorial_gate": "SCRIPT", "narration": "AUDIO", "alignment": "AUDIO", "compile": "COMPILE", "render_check": "PREVIEW", "preview": "PREVIEW",
                  "frames": "RENDER", "music": "RENDER", "mix": "RENDER", "encode": "RENDER", "qa_video": "QA"}


class TransitionError(RuntimeError): pass
class LeaseError(RuntimeError): pass


def worker_id() -> str: return f"{socket.gethostname()}:{os.getpid()}"


def idem_key(channel: str, slot: str, fmt: str, revision: int = 1) -> str: return f"{channel}|{slot}|{fmt}|r{revision}"


def enqueue(con, channel: str, slot: str, fmt: str = "short", revision: int = 1, project_dir: str | None = None, max_attempts: int = 3) -> tuple[int, bool]:
    """Returns (job_id, created). Duplicate (same idempotency key) returns the existing job, created=False."""
    k = idem_key(channel, slot, fmt, revision); t = DB.now_iso()
    cur = con.execute("INSERT OR IGNORE INTO jobs (idem_key, channel_id, slot, format, revision, state, project_dir, max_attempts, created_at, updated_at) VALUES (?,?,?,?,?,'QUEUED',?,?,?,?)",
                      (k, channel, slot, fmt, revision, project_dir, max_attempts, t, t))
    jid = con.execute("SELECT id FROM jobs WHERE idem_key=?", (k,)).fetchone()["id"]
    if cur.rowcount: DB.audit(con, "scheduler", "enqueue", f"job:{jid}", {"key": k})
    return jid, bool(cur.rowcount)


def job(con, jid: int) -> dict: r = con.execute("SELECT * FROM jobs WHERE id=?", (jid,)).fetchone(); return dict(r) if r else None


def claim(con, worker: str, lease_s: float = 300, now: float | None = None) -> dict | None:
    """Atomically lease the next runnable job (BEGIN IMMEDIATE serialises concurrent claimers)."""
    now = now or time.time(); con.execute("BEGIN IMMEDIATE")
    try:
        r = con.execute(f"""SELECT * FROM jobs WHERE state NOT IN ({','.join('?' * len(TERMINAL | HUMAN))}) AND not_before <= ?
                            AND (lease_until IS NULL OR lease_until < ?) ORDER BY not_before, id LIMIT 1""", (*sorted(TERMINAL | HUMAN), now, now)).fetchone()
        if not r: con.execute("COMMIT"); return None
        new_state = r["resume_state"] if r["state"] == "RETRY_WAIT" else r["state"]
        con.execute("UPDATE jobs SET lease_owner=?, lease_until=?, heartbeat_at=?, state=?, resume_state=NULL, updated_at=? WHERE id=?", (worker, now + lease_s, now, new_state, DB.now_iso(), r["id"]))
        con.execute("COMMIT")
    except Exception:
        con.execute("ROLLBACK"); raise
    DB.audit(con, worker, "claim", f"job:{r['id']}", {"state": new_state, "reclaimed": r["lease_owner"] is not None})
    return job(con, r["id"])


def _owned(con, jid, worker):
    j = job(con, jid)
    if not j or j["lease_owner"] != worker or (j["lease_until"] or 0) < time.time(): raise LeaseError(f"job {jid} not leased by {worker}")
    return j


def heartbeat(con, jid: int, worker: str, lease_s: float = 300) -> None:
    _owned(con, jid, worker); t = time.time(); con.execute("UPDATE jobs SET heartbeat_at=?, lease_until=? WHERE id=?", (t, t + lease_s, jid))


def transition(con, jid: int, to: str, worker: str | None = None, error: str | None = None, release: bool = False) -> None:
    j = _owned(con, jid, worker) if worker else job(con, jid)
    if to == j["state"]: return
    if to not in ALLOWED.get(j["state"], set()): raise TransitionError(f"job {jid}: {j['state']} → {to} not allowed")
    rel = ", lease_owner=NULL, lease_until=NULL" if release or to in TERMINAL | HUMAN else ""
    con.execute(f"UPDATE jobs SET state=?, last_error=COALESCE(?, last_error), updated_at=?{rel} WHERE id=?", (to, error, DB.now_iso(), jid))
    DB.audit(con, worker or "system", "transition", f"job:{jid}", {"from": j["state"], "to": to, "error": error})


def fail(con, jid: int, worker: str, error: str, retryable: bool = True, base_backoff: float = 30) -> str:
    j = _owned(con, jid, worker); att = j["attempts"] + 1
    if retryable and att < j["max_attempts"]:
        nb = time.time() + base_backoff * 2 ** (att - 1)
        con.execute("UPDATE jobs SET state='RETRY_WAIT', resume_state=?, attempts=?, not_before=?, last_error=?, lease_owner=NULL, lease_until=NULL, updated_at=? WHERE id=?", (j["state"], att, nb, error[-2000:], DB.now_iso(), jid))
        DB.audit(con, worker, "retry_wait", f"job:{jid}", {"attempt": att, "not_before": nb}); return "RETRY_WAIT"
    con.execute("UPDATE jobs SET state='FAILED', attempts=?, last_error=?, lease_owner=NULL, lease_until=NULL, updated_at=? WHERE id=?", (att, error[-2000:], DB.now_iso(), jid))
    DB.audit(con, worker, "failed", f"job:{jid}", {"attempt": att}); return "FAILED"


def cancel(con, jid: int, actor: str = "owner") -> None:
    j = job(con, jid)
    if j["state"] in TERMINAL: raise TransitionError(f"job {jid} already {j['state']}")
    con.execute("UPDATE jobs SET state='CANCELLED', lease_owner=NULL, lease_until=NULL, updated_at=? WHERE id=?", (DB.now_iso(), jid)); DB.audit(con, actor, "cancel", f"job:{jid}")


def record_stage(con, jid, stage, status, started, ended=None, inputs_hash=None, outputs=None, error=None, version="studio-0.1"):
    con.execute("INSERT INTO stage_runs (job_id, stage, status, started_at, ended_at, inputs_hash, outputs_json, version, error) VALUES (?,?,?,?,?,?,?,?,?)",
                (jid, stage, status, started, ended, inputs_hash, json.dumps(outputs or {}, default=str), version, error))


class Heartbeat:
    """Renews the lease every lease_s/3 from a background thread (own SQLite connection) while long stages run."""
    def __init__(self, con, jid, worker, lease_s):
        import threading
        self.path = con.execute("PRAGMA database_list").fetchone()["file"]; self.jid, self.worker, self.lease_s = jid, worker, lease_s
        self.stop = threading.Event(); self.t = threading.Thread(target=self._run, daemon=True); self.lost = False
    def _run(self):
        c = DB.connect(self.path)
        while not self.stop.wait(self.lease_s / 3):
            try: heartbeat(c, self.jid, self.worker, self.lease_s)
            except LeaseError: self.lost = True; return
    def __enter__(self): self.t.start(); return self
    def __exit__(self, *a): self.stop.set(); self.t.join(timeout=5)


def run_job(con, j: dict, worker: str, lease_s: float = 900) -> str:
    with Heartbeat(con, j["id"], worker, lease_s) as hb:
        r = _run_job(con, j, worker, lease_s)
    if hb.lost: DB.audit(con, worker, "lease_lost", f"job:{j['id']}")
    return r


def _run_job(con, j: dict, worker: str, lease_s: float) -> str:
    """Execute a leased job's production. Script must exist (Phase 4 research/scriptwriter fills SCRIPT)."""
    from .produce import produce
    proj = Path(j["project_dir"] or "")
    if not (proj / "script.json").exists():
        if j["state"] in ("QUEUED", "RESEARCH"):
            transition(con, j["id"], "BLOCKED", worker, error="no script.json — research/scriptwriter not yet run (Phase 4) or evergreen backlog empty"); return "BLOCKED"
    def on_stage(name, status, rec):
        st = STAGE_TO_STATE.get(name); cur = job(con, j["id"])["state"]
        if status == "start" and st and st != cur and FLOW.index(st) > FLOW.index(cur): transition(con, j["id"], st, worker)
        if status != "start": record_stage(con, j["id"], name, rec["status"], time.time() - rec.get("wall_s", 0), time.time(), outputs={"wall_s": rec.get("wall_s")}, error=rec.get("error"))
        heartbeat(con, j["id"], worker, lease_s)
    try:
        if job(con, j["id"])["state"] == "QUEUED": transition(con, j["id"], "SCRIPT", worker)
        res = produce(proj, on_stage=on_stage)
    except SystemExit as e:  # editorial gate: content problem, not retryable
        transition(con, j["id"], "BLOCKED", worker, error=str(e)); return "BLOCKED"
    except Exception as e:
        return fail(con, j["id"], worker, f"{type(e).__name__}: {e}\n{traceback.format_exc()[-1500:]}", retryable=True)
    ok = res.get("qa", {}).get("pass")
    if ok: transition(con, j["id"], "REVIEW", worker, release=True); return "REVIEW"
    transition(con, j["id"], "BLOCKED", worker, error="QA fatal: " + "; ".join(res.get("qa", {}).get("video", {}).get("fatal", []) + res.get("qa", {}).get("narration", {}).get("fatal", []))); return "BLOCKED"
