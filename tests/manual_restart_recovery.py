"""Failure injection: start a worker on a real job, kill ONLY that worker's process tree mid-render, then resume.
Run: python tests/manual_restart_recovery.py <project_dir> <db>"""
import json, shutil, sqlite3, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
from studio import db as DB, orchestrator as O
proj, dbp = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
con = DB.connect(dbp)
for ch in ("business",): con.execute("INSERT OR IGNORE INTO channels (id,name,config_json,updated_at) VALUES (?,?,?,?)", (ch, ch, "{}", "now"))
jid, _ = O.enqueue(con, "business", "recovery-test", "short", project_dir=str(proj))
py = str(ROOT / ".venv" / "Scripts" / "python.exe"); cmd = [py, "-m", "studio", "--db", str(dbp), "run", "--max", "1", "--lease", "15"]
p = subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0))
frames = proj / "build" / "frames"; t0 = time.time()
while time.time() - t0 < 240:
    n = len(list(frames.glob("*.jpg"))) if frames.exists() else 0
    if n > 300: break
    time.sleep(.5)
subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)  # this worker's tree only
time.sleep(1); n_killed = len(list(frames.glob("*.jpg"))); j = O.job(con, jid)
print(json.dumps({"killed_at_frames": n_killed, "state_after_kill": j["state"], "lease_owner": j["lease_owner"], "lease_expired": (j["lease_until"] or 0) < time.time()}))
time.sleep(16)  # let lease expire
t1 = time.time(); r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1800)
j = O.job(con, jid); log = json.loads((proj / "build" / "stages.json").read_text())
fr = [s for s in log if s["stage"] == "frames"]
print(json.dumps({"resume_exit": r.returncode, "final_state": j["state"], "attempts": j["attempts"], "resume_wall_s": round(time.time() - t1, 1),
                  "claims": [dict(x) for x in con.execute("SELECT actor, detail_json FROM audit_events WHERE action='claim' AND entity=?", (f"job:{jid}",))]}, indent=1))
