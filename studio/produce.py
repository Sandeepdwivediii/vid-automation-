"""End-to-end production of one video project directory containing script.json.

Stages: editorial gate -> narration -> alignment -> compile -> render check/preview -> frames -> music -> mix -> encode -> QA -> exports.
Every stage is recorded in build/stages.json (inputs hash, wall time, status). Re-running reuses caches
(TTS per segment, frame cache keyed by content in render.mjs).
"""
from __future__ import annotations
import hashlib, json, sys, time
from pathlib import Path

from . import qa
from .align import align_segments
from .compile import compile_blocky, compile_motion, write_json
from .env import ROOT, ensure_path, run
from .voice import narrate
from . import music

FX = {"studio": "highpass=f=75,lowpass=f=15000,equalizer=f=250:t=q:w=1.2:g=-1.5,equalizer=f=3200:t=q:w=1.4:g=1.5,deesser=i=0.25,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=140:makeup=1.5",
      "warm": "bass=g=2.5:f=140,treble=g=-1:f=7000",
      "suspense": "bass=g=3:f=120,treble=g=-1.5:f=6500,aecho=0.8:0.6:70|140:0.18|0.10",
      "documentary": "bass=g=2:f=130,aecho=0.8:0.55:45|90:0.12|0.06"}  # narration post-FX chains (ffmpeg -af)

PROFILES = {"final": {"gpu": True, "workers": 2}, "draft": {"gpu": True, "workers": 1}}


def sha(p: Path) -> str: return hashlib.sha256(p.read_bytes()).hexdigest()


class Stage:
    def __init__(self, proj: Path, cb=None):
        self.proj, self.log, self.cb = proj, [], cb
    def __call__(self, name, fn, *a, **k):
        t0 = time.time(); rec = {"stage": name, "started": time.strftime("%Y-%m-%dT%H:%M:%S")}
        print(f"[{name}] ...", flush=True)
        if self.cb: self.cb(name, "start", rec)
        try:
            r = fn(*a, **k); rec.update(status="ok", wall_s=round(time.time() - t0, 2)); return r
        except Exception as e:
            rec.update(status="failed", error=f"{type(e).__name__}: {e}", wall_s=round(time.time() - t0, 2)); raise
        finally:
            self.log.append(rec); write_json(self.proj / "build" / "stages.json", self.log)
            if self.cb: self.cb(name, "end", rec)
            print(f"[{name}] {rec['status']} {rec['wall_s']}s" + (f" — {rec.get('error')}" if rec.get("error") else ""), flush=True)


def node(*args, timeout=3600):
    r = run(["node", str(ROOT / "scripts" / "render.mjs"), *map(str, args)], timeout=timeout)
    if r.returncode: raise RuntimeError(f"render.mjs {args[0]} failed:\n{(r.stdout + r.stderr)[-1500:]}")
    return r.stdout


def py(*args, timeout=1800):
    r = run([sys.executable, str(ROOT / "scripts" / "bs.py"), *map(str, args)], timeout=timeout)
    if r.returncode: raise RuntimeError(f"bs.py {args[0]} failed:\n{(r.stdout + r.stderr)[-1500:]}")
    return r.stdout


def caption_chunks(words, max_words=4):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w); nx = words[i + 1] if i + 1 < len(words) else None
        if len(cur) >= max_words or w["w"][-1:] in ".!?,;:…" or not nx or nx["start"] - w["end"] > .35:
            out.append({"text": " ".join(x["w"] for x in cur).replace("*", ""), "start": cur[0]["start"], "end": cur[-1]["end"]}); cur = []
    return out


def ts(t, sep=","):
    h, r = divmod(t, 3600); m, s = divmod(r, 60); return f"{int(h):02d}:{int(m):02d}:{int(s):02d}{sep}{int(round((s % 1) * 1000)):03d}"


def write_subs(proj: Path, words):
    ch = caption_chunks(words)
    (proj / "out" / "captions.srt").write_text("".join(f"{i + 1}\n{ts(c['start'])} --> {ts(c['end'] + .15)}\n{c['text']}\n\n" for i, c in enumerate(ch)), encoding="utf-8")
    (proj / "out" / "captions.vtt").write_text("WEBVTT\n\n" + "".join(f"{ts(c['start'], '.')} --> {ts(c['end'] + .15, '.')}\n{c['text']}\n\n" for c in ch), encoding="utf-8")


def produce(proj: Path, profile: str = "final", skip_render: bool = False, on_stage=None) -> dict:
    ensure_path(); proj = proj.resolve(); S = Stage(proj, on_stage); prof = PROFILES[profile]
    from .contracts import Script
    script = Script.model_validate_json((proj / "script.json").read_text(encoding="utf-8")).model_dump(mode="json", exclude_none=True)
    (proj / "out").mkdir(exist_ok=True)
    gate = S("editorial_gate", qa.check_script, script)
    if not gate["pass"]: raise SystemExit(f"editorial gate failed: {gate['fatal']}")
    from .voice import resolve_voice
    vcfg = resolve_voice(script.get("voice", {}), script.get("channel"), script.get("format"))  # category narrator profile (voice.profile="auto")
    seg_t = S("narration", narrate, script["segments"], vcfg, proj)
    al_path = proj / "build" / "align.json"; key = hashlib.sha256(json.dumps(seg_t["segments"]).encode()).hexdigest()
    cached = json.loads(al_path.read_text(encoding="utf-8")) if al_path.exists() else None
    al = cached if cached and cached.get("key") == key else S("alignment", align_segments, proj, seg_t)
    al["key"] = key; write_json(al_path, al)
    nar = qa.check_narration(al)
    engine = script.get("engine", "motion")
    if engine == "blocky":
        story, timing = S("compile", compile_blocky, script, seg_t, al["words"]); write_json(proj / "build" / "timing.json", timing)
    else:
        story = S("compile", compile_motion, script, seg_t, al["words"])
        tf = proj / "build" / "timing.json"
        if tf.exists(): tf.unlink()
    write_json(proj / "story.json", story)
    tw, th = script.get("output", {}).get("width", 1080), script.get("output", {}).get("height", 1920)
    scale = tw / story.get("width", 720 if engine == "blocky" else 1080)
    S("render_check", node, "check", proj)
    info = json.loads((proj / "build" / "info.json").read_text(encoding="utf-8"))
    mids = [round((s["start"] + s["end"]) / 2, 2) for s in info["shots"]]
    S("preview", node, "preview", proj, "--gpu", "--times", ",".join(map(str, mids)), "--cols", str(min(8, len(mids))), "--thumb", "270" if th > tw else "400")
    result = {"project": str(proj), "duration": info["duration"], "warnings": info["warnings"], "narration_qa": nar}
    if skip_render: return result
    gpu = ["--gpu"] if prof["gpu"] else []
    for attempt in range(6):  # render.mjs resumes from cache; loop until DONE
        outp = S("frames", node, "frames", proj, *gpu, "--workers", prof["workers"], "--scale", scale, "--budget", 1500, timeout=1800)
        if "DONE" in outp: break
    else: raise RuntimeError("frames not complete after 6 attempts")
    fx = script.get("voice", {}).get("fx", "none"); vo_in = proj / "audio" / "vo.wav"
    if fx in FX:
        from .env import tool
        vofx = proj / "build" / "vo_fx.wav"
        r = run([tool("ffmpeg") or "ffmpeg", "-v", "error", "-y", "-i", str(proj / "audio" / "vo.wav"), "-af", FX[fx], str(vofx)], timeout=300)
        if r.returncode: raise RuntimeError("voice fx failed: " + r.stderr[-400:])
        vo_in = vofx
    audio_qa = None
    if (script.get("audio") or {}).get("engine", "auto") == "legacy":   # old path: single procedural bed + bs.py mix
        mood = script.get("music", {}).get("mood"); margs = ["--vo", str(vo_in)] if vo_in != proj / "audio" / "vo.wav" else []
        if mood:
            mp = S("music", music.write, proj / "audio" / "music.wav", info["duration"] + .5, mood, script.get("music", {}).get("seed", 1))
            margs += ["--music", str(mp), "--music-db", str(script.get("music", {}).get("db", -22))]
        S("mix", py, "mix", proj, *margs)
    else:   # category-aware music + ambience + scene SFX, level-targeted mix, audio validation (studio/sound.py)
        from . import sound
        audio_qa = S("mix", sound.design_and_mix, proj, script, seg_t, info, story, vo_in)
    title = script["id"]; mp4 = proj / "out" / f"{title}.mp4"
    S("encode", py, "encode", proj, "--out", mp4)
    narr = [(s["start"], s["end"]) for s in seg_t["segments"]]
    vqa = S("qa_video", qa.check_video, mp4, {"width": tw, "height": th, "fps": story.get("fps", 30), "duration": info["duration"], "audio": True, "narration": narr, "duration_range": script.get("duration_range", (0, 1e9)), "max_static": script.get("max_static", 4)})
    write_subs(proj, al["words"])
    meta = {"id": script["id"], "channel": script.get("channel"), "titles": script.get("metadata", {}).get("titles", []), "description": script.get("metadata", {}).get("description", ""),
            "disclosure": f"Narration voice is AI-generated (local {str(seg_t.get('provider', 'kokoro')).capitalize()} TTS). Visuals are original procedural animation." + (" Contains labelled reconstructions." if script.get("channel") in ("history", "mystery") else "") + (" This is an original fictional story." if script.get("fiction") or script.get("channel") == "horror" else ""),
            "sources": script.get("sources", []), "claims": script.get("claims", []), "audience": script.get("audience", "general")}
    write_json(proj / "out" / "metadata.json", meta)
    report = {"editorial": gate, "narration": nar, "video": vqa, "audio": audio_qa, "pass": gate["pass"] and nar["pass"] and vqa["pass"] and (audio_qa is None or audio_qa["pass"]), "visual_review": "PENDING (human/multimodal)"}
    write_json(proj / "out" / "qa.json", report)
    outs = {p.name: sha(p) for p in sorted((proj / "out").iterdir()) if p.is_file() and p.name != "manifest.json"}
    manifest = {"schema": 1, "video_id": script["id"], "created": time.strftime("%Y-%m-%dT%H:%M:%S"), "engine": engine, "profile": profile, "authored_by": script.get("authored_by", "unknown"),
                "inputs": {"script.json": sha(proj / "script.json"), "story.json": sha(proj / "story.json"), "vo.wav": sha(proj / "audio" / "vo.wav")},
                "voice": {k: seg_t[k] for k in ("provider", "model", "voice", "speed")}, "aligner": al["aligner"], "outputs": outs, "stages": S.log, "qa_pass": report["pass"], "paid_api_calls": 0}
    write_json(proj / "out" / "manifest.json", manifest)
    result.update(mp4=str(mp4), qa=report); print(json.dumps({"mp4": str(mp4), "qa_pass": report["pass"], "fatal": vqa["fatal"] + nar["fatal"] + (audio_qa or {}).get("fatal", []), "warnings": vqa["warnings"] + nar["warnings"] + (audio_qa or {}).get("warnings", []), "metrics": vqa["metrics"]}, indent=1, default=str))
    return result


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("--profile", default="final"); ap.add_argument("--preview-only", action="store_true")
    a = ap.parse_args(); produce(Path(a.project), a.profile, a.preview_only)
