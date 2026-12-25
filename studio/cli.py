"""Portable CLI: `python -m studio <command>`. --json for machine output; nonzero exit on failure."""
from __future__ import annotations
import argparse, datetime as dt, json, sys
from pathlib import Path
from .env import ROOT, doctor


def out(obj, as_json):
    print(json.dumps(obj, indent=1, default=str) if as_json else "\n".join(f"{k}: {v}" for k, v in obj.items()) if isinstance(obj, dict) else obj)


def load_channels():
    from .contracts import ChannelConfig
    return {p.stem: ChannelConfig.model_validate_json(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "channels").glob("*.json")) if not p.stem.endswith("_bible")}


def cmd_doctor(a):
    d = doctor(); out(d, True); return 0 if d["ok"] else 2


def cmd_init(a):
    from . import db as DB
    con = DB.connect(a.db); chans = load_channels()
    for k, c in chans.items():
        con.execute("INSERT INTO channels (id,name,status,config_json,updated_at) VALUES (?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET name=excluded.name, config_json=excluded.config_json, updated_at=excluded.updated_at",
                    (k, c.name, c.status, c.model_dump_json(), DB.now_iso()))
    out({"db": str(a.db), "schema_version": DB.schema_version(con), "channels": list(chans)}, a.json); return 0


def cmd_plan(a):
    """Plan one date: 5 shorts (one per channel) + weekly documentary on the configured weekday. Idempotent."""
    from . import db as DB, orchestrator as O
    con = DB.connect(a.db); date = a.date or dt.date.today().isoformat(); planned = []
    for k, c in load_channels().items():
        slot = f"{date}"; proj = ROOT / "output" / k / f"{date}-short"
        if a.dry_run: planned.append({"channel": k, "slot": slot, "format": "short", "dry_run": True}); continue
        jid, created = O.enqueue(con, k, slot, "short", project_dir=str(proj)); planned.append({"job": jid, "channel": k, "format": "short", "created": created})
    d = dt.date.fromisoformat(date)
    if d.weekday() == a.doc_weekday:
        wk = f"{d.isocalendar()[0]}-W{d.isocalendar()[1]:02d}"; proj = ROOT / "output" / "history" / f"{wk}-documentary"
        if a.dry_run: planned.append({"channel": "history", "slot": wk, "format": "documentary", "dry_run": True})
        else: jid, created = O.enqueue(con, "history", wk, "documentary", project_dir=str(proj)); planned.append({"job": jid, "channel": "history", "format": "documentary", "created": created})
    out({"date": date, "planned": planned}, True); return 0


def cmd_queue(a):
    from . import db as DB
    con = DB.connect(a.db); rows = [dict(r) for r in con.execute("SELECT id, idem_key, state, attempts, last_error, project_dir FROM jobs ORDER BY id DESC LIMIT ?", (a.limit,))]
    out(rows, True); return 0


def cmd_run(a):
    """Worker loop: claim and run jobs until none runnable (or --max)."""
    from . import db as DB, orchestrator as O
    con = DB.connect(a.db); w = O.worker_id(); done = []
    for _ in range(a.max):
        j = O.claim(con, w, lease_s=a.lease)
        if not j: break
        done.append({"job": j["id"], "result": O.run_job(con, j, w, lease_s=a.lease)})
    out({"worker": w, "ran": done}, True); return 0 if all(d["result"] in ("REVIEW", "BLOCKED") for d in done) else 1


def cmd_produce(a):
    from .produce import produce
    r = produce(Path(a.project), a.profile, a.preview_only); return 0 if a.preview_only or r.get("qa", {}).get("pass") else 1


def cmd_verify(a):
    from . import qa
    from .contracts import load_script
    proj = Path(a.project); s = load_script(proj / "script.json"); story = json.loads((proj / "story.json").read_text(encoding="utf-8"))
    mp4 = proj / "out" / f"{s.id}.mp4"; tw, th = (s.output or {}).get("width", 1080), (s.output or {}).get("height", 1920)
    info = json.loads((proj / "build" / "info.json").read_text(encoding="utf-8")); seg = json.loads((proj / "build" / "segments.json").read_text(encoding="utf-8"))
    r = qa.check_video(mp4, {"width": tw, "height": th, "fps": story.get("fps", 30), "duration": info["duration"], "narration": [(x["start"], x["end"]) for x in seg["segments"]], "duration_range": s.duration_range})
    out(r, True); return 0 if r["pass"] else 1


def cmd_validate(a):
    from .contracts import load_script
    try: s = load_script(Path(a.script)); out({"ok": True, "id": s.id, "segments": len(s.segments)}, True); return 0
    except Exception as e: out({"ok": False, "error": str(e)}, True); return 1


def cmd_review(a):
    from . import db as DB, orchestrator as O
    from .store import sha256_file
    con = DB.connect(a.db); j = O.job(con, a.job)
    if j["state"] != "REVIEW": out({"error": f"job {a.job} is {j['state']}, not REVIEW"}, True); return 1
    from .contracts import load_script
    proj = Path(j["project_dir"]); s = load_script(proj / "script.json"); mp4 = proj / "out" / f"{s.id}.mp4"; sha = sha256_file(mp4)
    con.execute("INSERT OR IGNORE INTO videos (id, job_id, channel_id, title, format, status, created_at) VALUES (?,?,?,?,?,?,?)", (s.id, j["id"], j["channel_id"], s.title, j["format"], "review", DB.now_iso()))
    con.execute("INSERT INTO approvals (video_id, artifact_sha256, decision, reviewer, notes, decided_at) VALUES (?,?,?,?,?,?)", (s.id, sha, a.decision, a.reviewer, a.notes, DB.now_iso()))
    O.transition(con, j["id"], "READY" if a.decision == "approve" else "SCRIPT", None, error=None if a.decision == "approve" else f"rejected: {a.notes}")
    out({"job": j["id"], "decision": a.decision, "artifact_sha256": sha}, True); return 0


def cmd_resume(a):
    """Restart recovery: expired leases become claimable automatically; report what will be resumed."""
    from . import db as DB
    import time
    con = DB.connect(a.db); rows = [dict(r) for r in con.execute("SELECT id, state, lease_owner, lease_until FROM jobs WHERE lease_owner IS NOT NULL AND lease_until < ?", (time.time(),))]
    out({"stale_leases": rows, "note": "run `python -m studio run` to resume them from their persisted state"}, True); return 0


def main(argv=None):
    from .db import DB_PATH
    ap = argparse.ArgumentParser(prog="studio"); ap.add_argument("--json", action="store_true"); ap.add_argument("--db", type=Path, default=DB_PATH)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("doctor"); sp.add_parser("init")
    p = sp.add_parser("plan"); p.add_argument("--date"); p.add_argument("--dry-run", action="store_true"); p.add_argument("--doc-weekday", type=int, default=6)
    p = sp.add_parser("queue"); p.add_argument("--limit", type=int, default=30)
    p = sp.add_parser("run"); p.add_argument("--max", type=int, default=10); p.add_argument("--lease", type=float, default=900)
    p = sp.add_parser("produce"); p.add_argument("project"); p.add_argument("--profile", default="final"); p.add_argument("--preview-only", action="store_true")
    p = sp.add_parser("verify"); p.add_argument("project")
    p = sp.add_parser("validate"); p.add_argument("script")
    p = sp.add_parser("review"); p.add_argument("job", type=int); p.add_argument("decision", choices=["approve", "reject"]); p.add_argument("--reviewer", required=True); p.add_argument("--notes", default="")
    sp.add_parser("resume")
    a = ap.parse_args(argv)
    return {"doctor": cmd_doctor, "init": cmd_init, "plan": cmd_plan, "queue": cmd_queue, "run": cmd_run, "produce": cmd_produce, "verify": cmd_verify, "validate": cmd_validate, "review": cmd_review, "resume": cmd_resume}[a.cmd](a)
