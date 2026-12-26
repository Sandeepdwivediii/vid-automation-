"""One-command batch production: approved generator -> previews -> auto length tuning -> early QA -> full renders ->
final QA -> frame strips -> DELIVERY/batchN + TITLES_AND_DESCRIPTIONS.md. Runs without Claude.

  .venv/Scripts/python.exe scripts/run_batch.py 3                    # whole batch (resumes; finished stages are skipped)
  .venv/Scripts/python.exe scripts/run_batch.py 3 --stage preview    # stop after early QA (review before rendering)
  .venv/Scripts/python.exe scripts/run_batch.py 3 --only b3-mystery-x  # retry / redo one video (comma list allowed)
  .venv/Scripts/python.exe scripts/run_batch.py 3 --redo render      # force a stage: preview | render

Input: prototypes/batchN.py exposing SCRIPTS = [script dicts in delivery order] (see prototypes/batch2.py).
State: output/batchN/run_state.json (resumable). Detailed logs: work/batchN_logs/. Summary: output/batchN/SUMMARY.md
(<= 10 lines per video). Exit code 0 only if every video was delivered.
"""
from __future__ import annotations
import argparse, hashlib, importlib.util, json, re, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from studio import early_qa, tune  # noqa: E402
from studio.env import tool  # noqa: E402

PY = sys.executable
CHANNEL = {"history": "History, Animated", "business": "Money, Mapped", "mystery": "The Unexplained File", "engineering": "How It Works", "roblox": "Yawn Town World (blocky)", "horror": "Midnight Tales"}
MAX_TUNE = 3


def sha_bytes(b: bytes) -> str: return hashlib.sha256(b).hexdigest()


YT = json.loads((ROOT / "channels" / "youtube_channels.json").read_text(encoding="utf-8"))
OVERRIDE = {"Privacy": "privacy", "Made For Kids": "made_for_kids", "Paid Promotion": "paid_promotion", "AI Disclosure": "ai_disclosure"}


def _yn(v) -> str: return ("yes" if v else "no") if isinstance(v, bool) else str(v)


def titles_md(n: int, entries: list[tuple[int, str, dict, dict]]) -> str:
    """Delivery metadata (owner format, permanent): one Defaults block, then per video Channel (channels/youtube_channels.json),
    File, Title, Publish At, Tags, Description; existing fields (alternative titles, captions, format) kept. A script overrides
    a default with metadata.privacy / made_for_kids / paid_promotion / ai_disclosure, and sets metadata.publish_at / tags."""
    D = YT["defaults"]; md = ["# Defaults"] + [f"{k}: {v}" for k, v in D.items()]
    for i, name, b, q in entries:
        m = b.get("metadata", {}); t = m.get("titles") or [b.get("title", b["id"])]; desc = m.get("description", "")
        ch = YT["channels"].get(b.get("channel"), {}).get("id", f"UNMAPPED ({b.get('channel')})")
        tags = m.get("tags") or [h.lower() for h in re.findall(r"#(\w+)", desc)]
        md += ["", "---", "", f"## {i}", f"Channel: {ch}", f"File: {name}.mp4", f"Title: {t[0]}", f"Publish At: {m.get('publish_at', '')}".rstrip(),
               f"Tags: {', '.join(tags)}".rstrip()]
        md += [f"{k}: {_yn(m[key])}" for k, key in OVERRIDE.items() if key in m and _yn(m[key]) != D[k]]   # per-video overrides only
        md += [f"Alternative Titles: {' / '.join(t[1:]) or '-'}", f"Captions: {name}.srt", f"Format: {q.get('width')}x{q.get('height')}, {round(q.get('duration', 0))} s",
               "Description:", "```", desc, "```"]
    md += ["", "---", "", "# Notes", f"Files: `DELIVERY/batch{n}/`. Upload the `.mp4` (play it in Windows Media Player/VLC to hear sound; VS Code preview is silent for AAC audio).",
           "Narration is AI-generated (local Chatterbox TTS, watermark kept), so AI Disclosure is yes: enable the platform's altered/synthetic content setting."]
    return "\n".join(md) + "\n"


def log_run(cmd: list, logf: Path, timeout: int) -> int:
    logf.parent.mkdir(parents=True, exist_ok=True)
    with open(logf, "a", encoding="utf-8") as f:
        f.write(f"\n=== {time.strftime('%Y-%m-%d %H:%M:%S')} $ {' '.join(map(str, cmd))}\n"); f.flush()
        try: return subprocess.run(list(map(str, cmd)), cwd=ROOT, stdout=f, stderr=subprocess.STDOUT, timeout=timeout).returncode
        except subprocess.TimeoutExpired: f.write(f"TIMEOUT after {timeout}s\n"); return 124


def load_generator(n: int) -> list[dict]:
    p = ROOT / "prototypes" / f"batch{n}.py"
    if not p.exists(): sys.exit(f"missing generator {p} (write it from the approved scripts first; see docs/WORKFLOW.md)")
    spec = importlib.util.spec_from_file_location(f"batch{n}", p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    if not hasattr(m, "SCRIPTS"): sys.exit(f"{p} must define SCRIPTS = [script dicts in delivery order]")
    return m.SCRIPTS


class Batch:
    def __init__(self, n: int):
        self.n = n; self.out = ROOT / "output" / f"batch{n}"; self.logs = ROOT / "work" / f"batch{n}_logs"
        self.out.mkdir(parents=True, exist_ok=True); self.state_p = self.out / "run_state.json"
        self.state = json.loads(self.state_p.read_text(encoding="utf-8")) if self.state_p.exists() else {}

    def save(self): self.state_p.write_text(json.dumps(self.state, indent=1), encoding="utf-8")

    def st(self, vid): return self.state.setdefault(vid, {})

    # ---------------------------------------------------------------- stages
    def write_script(self, base: dict) -> tuple[Path, str]:
        from studio.contracts import Script
        s = tune.apply(base, self.st(base["id"]).get("tuning")); Script.model_validate(s)  # contract check before any work
        proj = self.out / base["id"]; proj.mkdir(parents=True, exist_ok=True); p = proj / "script.json"
        same = False
        if p.exists():
            try: same = json.loads(p.read_text(encoding="utf-8")) == json.loads(json.dumps(s, ensure_ascii=False))
            except ValueError: same = False
        if not same: p.write_bytes(json.dumps(s, indent=1, ensure_ascii=False).encode("utf-8"))  # unchanged content keeps every cache valid
        return proj, sha_bytes(p.read_bytes())

    def preview(self, base: dict, redo: bool) -> dict:
        vid = base["id"]; S = self.st(vid)
        for it in range(MAX_TUNE + 1):
            proj, h = self.write_script(base)
            if redo or S.get("preview_sha") != h or not (proj / "build" / "scan.json").exists():
                rc = log_run([PY, "-m", "studio", "produce", proj, "--preview-only"], self.logs / f"{vid}.preview.log", 7200)
                if rc: return {"status": "FAILED", "stage": "preview", "error": f"preview exit {rc} (see {self.rel(self.logs / f'{vid}.preview.log')})"}
                rc = log_run(["node", ROOT / "scripts" / "render.mjs", "scan", proj], self.logs / f"{vid}.preview.log", 1800)
                if rc: return {"status": "FAILED", "stage": "scan", "error": f"scan exit {rc}"}
                S["preview_sha"] = h; redo = False; self.save()
            total = json.loads((proj / "build" / "segments.json").read_text(encoding="utf-8"))["total"]; S["duration"] = total
            nt = tune.plan(base, total, S.get("tuning"))
            if nt is None or it == MAX_TUNE: break
            if not tune.reachable(base, total, S.get("tuning")): S["length_note"] = "pauses at natural bounds; script length needs owner edit"; break
            S["tuning"] = nt; self.save()
        lo, hi = tune.target_window(base)
        if not lo <= S["duration"] <= hi: S.setdefault("length_note", f"{S['duration']:.1f}s outside {lo:g}-{hi:g}s after tuning")
        eq = early_qa.check(proj); S["early_qa"] = eq; self.save()
        return {"status": "OK" if eq["pass"] else "BLOCKED", "stage": "early_qa"}

    def render(self, base: dict, redo: bool, retries: int) -> dict:
        vid = base["id"]; S = self.st(vid); proj, h = self.write_script(base); qa_p = proj / "out" / "qa.json"; man = proj / "out" / "manifest.json"
        fresh = self.render_fresh(proj)
        if fresh and not redo and json.loads(qa_p.read_text(encoding="utf-8")).get("pass"):
            self.record_final(vid, qa_p); S["render_sha"] = h; self.save(); return {"status": "OK", "stage": "render", "cached": True}
        for attempt in range(retries + 1):
            rc = log_run([PY, "-m", "studio", "produce", proj], self.logs / f"{vid}.render.log", 4 * 3600)
            if qa_p.exists() and self.render_fresh(proj):
                q = self.record_final(vid, qa_p); S["render_sha"] = h; self.save()
                if q["pass"]: return {"status": "OK", "stage": "render"}
                return {"status": "FAILED", "stage": "final_qa", "error": "; ".join(S["final_qa"]["fatal"])[:300]}  # deterministic: retrying won't help
            if attempt < retries: time.sleep(5)
        return {"status": "FAILED", "stage": "render", "error": f"produce exit {rc} without output (see {self.rel(self.logs / f'{vid}.render.log')})"}

    @staticmethod
    def render_fresh(proj: Path) -> bool:
        """The final MP4 was made from the current script.json AND the current narration audio."""
        man = proj / "out" / "manifest.json"; vo = proj / "audio" / "vo.wav"
        if not (man.exists() and vo.exists() and (proj / "out" / "qa.json").exists()): return False
        inp = json.loads(man.read_text(encoding="utf-8"))["inputs"]
        return inp.get("script.json") == hashlib.sha256((proj / "script.json").read_bytes()).hexdigest() and inp.get("vo.wav") == hashlib.sha256(vo.read_bytes()).hexdigest()

    def record_final(self, vid: str, qa_p: Path) -> dict:
        q = json.loads(qa_p.read_text(encoding="utf-8"))
        au = q.get("audio") or {}
        self.st(vid)["final_qa"] = {"pass": q["pass"], "fatal": q["video"]["fatal"] + q["narration"]["fatal"] + au.get("fatal", []), "warnings": q["video"]["warnings"] + q["narration"]["warnings"] + au.get("warnings", []),
                                    "metrics": q["video"]["metrics"], "audio": {k: au.get("metrics", {}).get(k) for k in ("music_rel_db", "ambience_rel_db", "speech_band_snr_db", "asr_wer")} | {"style": au.get("style")} if au else None}
        return q

    def strip(self, base: dict) -> Path:
        vid = base["id"]; proj = self.out / vid; mp4 = proj / "out" / f"{vid}.mp4"; dst = self.out / "strips" / f"{vid}.jpg"; dst.parent.mkdir(exist_ok=True)
        if dst.exists() and dst.stat().st_mtime > mp4.stat().st_mtime: return dst
        info = json.loads(subprocess.run([tool("ffprobe"), "-v", "error", "-show_entries", "format=duration:stream=width,height", "-of", "json", str(mp4)], capture_output=True, text=True).stdout)
        dur = float(info["format"]["duration"]); v = next(s for s in info["streams"] if "width" in s); land = v["width"] > v["height"]
        # 12 frames at shot-agnostic even spacing, offset to avoid the fade-in/out frames
        vf = f"fps={12 / dur:.5f},scale={'480:270' if land else '216:384'},tile={'6x2' if land else '12x1'}"
        subprocess.run([tool("ffmpeg"), "-loglevel", "error", "-y", "-ss", "0.4", "-i", str(mp4), "-vf", vf, "-frames:v", "1", str(dst)], check=True)
        return dst

    def deliver(self, bases: list[dict]) -> list[str]:
        dst = ROOT / "DELIVERY" / f"batch{self.n}"; dst.mkdir(parents=True, exist_ok=True); done = []; entries = []
        for i, b in enumerate(bases, 1):
            vid = b["id"]; S = self.st(vid)
            if S.get("result", {}).get("status") != "OK": continue
            src = self.out / vid / "out"; name = f"{i}-{vid}"
            for a, c in ((src / f"{vid}.mp4", dst / f"{name}.mp4"), (src / "captions.srt", dst / f"{name}.srt")):
                if not c.exists() or c.stat().st_mtime < a.stat().st_mtime: shutil.copy2(a, c)
            entries.append((i, name, b, S.get("final_qa", {}).get("metrics", {})))
            S["delivered"] = name; done.append(name)
        (dst / "TITLES_AND_DESCRIPTIONS.md").write_text(titles_md(self.n, entries), encoding="utf-8"); self.save()
        return done

    # ---------------------------------------------------------------- reporting
    def rel(self, p: Path) -> str:
        try: return str(p.resolve().relative_to(ROOT)).replace("\\", "/")
        except ValueError: return str(p)

    def summary(self, i: int, b: dict) -> list[str]:
        vid = b["id"]; S = self.st(vid); r = S.get("result", {}); proj = self.out / vid
        L = [f"[{i}] {vid} | {b.get('channel')} | {b.get('engine')}"]
        L.append(f"  status: {r.get('status', 'NOT RUN')}" + (f" at {r['stage']}" if r.get("status") not in ("OK", None) else "") + (f" - {r['error']}" if r.get("error") else "") + (" | delivered " + S["delivered"] if S.get("delivered") else ""))
        if "duration" in S:
            lo, hi = tune.target_window(b); t = S.get("tuning")
            L.append(f"  length: {S['duration']:.1f}s (target {lo:g}-{hi:g}) | tuning: " + (f"pause {t['pause_delta']:+.2f}s" + (f", sentence_pause {t['sentence_pause']}" if 'sentence_pause' in t else "") if t else "none") + (f" | NOTE {S['length_note']}" if S.get("length_note") else ""))
        segp = proj / "build" / "segments.json"
        if segp.exists():
            sg = json.loads(segp.read_text(encoding="utf-8")); ex = sg.get("expressive", {})
            fb, sa = ex.get("kokoro_fallback", []), ex.get("accepted_short", [])
            pace = ex.get("pace") or {}
            L.append(f"  voice: {sg.get('provider')}" + (f" [{sg['profile']}] {pace.get('wpm')} wpm (target {pace.get('wpm_target')})" if sg.get("profile") else "") + f" | Kokoro fallback {len(fb)} | retried {ex.get('retried', 0)}" + (f" | whisper {len(ex.get('whisper', []))}, fallback {len(ex.get('whisper_fallback', []))}" if ex.get("whisper") or ex.get("whisper_fallback") else "") + (f" | LISTEN: {'; '.join(fb + sa)[:120]}" if fb or sa else ""))
        if (e := S.get("early_qa")):
            L.append(f"  early QA: {'pass' if e['pass'] else 'FAIL'} | max WER {e['metrics'].get('max_wer')} | {len(e['warnings'])} warning(s)")
            for w in (e["fatal"] + e["warnings"])[:2]: L.append(f"    - {w[:150]}")
        if (f := S.get("final_qa")) and (a := f.get("audio")):
            snr = (a.get("speech_band_snr_db") or {}).get("median"); L.append(f"  audio: {a.get('style')} | music {a.get('music_rel_db')} dB | ambience {a.get('ambience_rel_db')} dB | voice/bg {snr} dB" + (f" | WER mix {a['asr_wer']['final_mix']}" if a.get("asr_wer") else ""))
        if (f := S.get("final_qa")):
            m = f.get("metrics", {}); L.append(f"  final QA: {'pass' if f['pass'] else 'FAIL'} | {m.get('duration', 0):.1f}s | LUFS {m.get('lufs')} | peak {m.get('true_peak')}" + (f" | {len(f['warnings'])} warning(s)" if f.get("warnings") else ""))
        look = [self.rel(self.out / "strips" / f"{vid}.jpg")] if (self.out / "strips" / f"{vid}.jpg").exists() else []
        if b.get("engine") == "blocky" or (S.get("early_qa") or {}).get("warnings"): look.append(self.rel(proj / "build" / "preview" / "sheet.jpg"))
        if look: L.append("  review: " + " | ".join(look))
        return L[:10]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("batch", type=int); ap.add_argument("--stage", choices=["preview", "all"], default="all")
    ap.add_argument("--only", default=""); ap.add_argument("--redo", choices=["preview", "render"], default=None)
    ap.add_argument("--retries", type=int, default=1); ap.add_argument("--render-blocked", action="store_true", help="render even if early QA failed")
    ap.add_argument("--deliver-only", action="store_true", help="only rebuild DELIVERY/batchN (+ titles file) from the run state")
    a = ap.parse_args(argv)
    B = Batch(a.batch); bases = load_generator(a.batch); only = {x.strip() for x in a.only.split(",") if x.strip()}
    unknown = only - {b["id"] for b in bases}
    if unknown: sys.exit(f"--only: unknown ids {sorted(unknown)}")
    if a.deliver_only: d = B.deliver(bases); print(f"delivered {len(d)}/{len(bases)} -> DELIVERY/batch{a.batch}/TITLES_AND_DESCRIPTIONS.md"); return 0
    t0 = time.time()
    for i, b in enumerate(bases, 1):
        if only and b["id"] not in only: continue
        S = B.st(b["id"]); print(f"[{i}/{len(bases)}] {b['id']} ...", flush=True)
        try:
            r = B.preview(b, a.redo in ("preview",))
            if r["status"] == "OK" or (r["status"] == "BLOCKED" and a.render_blocked):
                if a.stage == "all":
                    r = B.render(b, a.redo in ("preview", "render"), a.retries)
                    if r["status"] == "OK": B.strip(b)
                else: r = {**r, "status": "PREVIEWED" if r["status"] == "OK" else r["status"]}
        except Exception as e:  # keep going with the other videos; detail goes to the log
            r = {"status": "FAILED", "stage": "runner", "error": f"{type(e).__name__}: {e}"[:300]}
            B.logs.mkdir(parents=True, exist_ok=True)
            with open(B.logs / f"{b['id']}.runner.log", "a", encoding="utf-8") as f: import traceback; traceback.print_exc(file=f)
        S["result"] = r; B.save()
    delivered = B.deliver(bases) if a.stage == "all" else []
    lines = [f"# Batch {a.batch} run summary ({time.strftime('%Y-%m-%d %H:%M')}, {(time.time() - t0) / 60:.0f} min this run)", ""]
    for i, b in enumerate(bases, 1): lines += B.summary(i, b) + [""]
    if a.stage == "all": lines.append(f"Delivered {len(delivered)}/{len(bases)} to DELIVERY/batch{a.batch}/ (+ TITLES_AND_DESCRIPTIONS.md)")
    (B.out / "SUMMARY.md").write_text("\n".join(lines) + "\n", encoding="utf-8"); print("\n".join(lines))
    return 0 if a.stage == "preview" or len(delivered) == len(bases) else 1


if __name__ == "__main__":
    sys.exit(main())
