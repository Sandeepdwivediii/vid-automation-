"""Post-render deterministic QA (Loop A, objective part). Subjective quality still needs visual review.

Fatal = blocks READY. Warning = reviewer attention.
"""
from __future__ import annotations
import json, re
from pathlib import Path
from .env import run, tool


def probe(mp4: Path) -> dict:
    r = run([tool("ffprobe") or "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(mp4)], timeout=60)
    if r.returncode: raise RuntimeError("ffprobe failed: " + r.stderr[-400:])
    return json.loads(r.stdout)


def _filter_log(mp4: Path, vf: str | None = None, af: str | None = None, timeout=600) -> str:
    args = [tool("ffmpeg") or "ffmpeg", "-hide_banner", "-nostats", "-i", str(mp4)]
    if vf: args += ["-vf", vf, "-an"]
    if af: args += ["-af", af, "-vn"]
    args += ["-f", "null", "-"]
    return run(args, timeout=timeout).stderr


def check_video(mp4: Path, expect: dict) -> dict:
    """expect: {width, height, fps, duration, audio: bool, max_static: s, narration: [(start,end)]}"""
    fatal, warn, m = [], [], {}
    if not mp4.exists() or mp4.stat().st_size < 10_000:
        return {"pass": False, "fatal": ["output missing or truncated"], "warnings": [], "metrics": {}}
    p = probe(mp4); vs = [s for s in p["streams"] if s["codec_type"] == "video"]; aus = [s for s in p["streams"] if s["codec_type"] == "audio"]
    m["size_bytes"] = int(p["format"]["size"]); m["duration"] = float(p["format"]["duration"])
    if len(vs) != 1: fatal.append(f"expected 1 video stream, got {len(vs)}")
    else:
        v = vs[0]; m.update(vcodec=v["codec_name"], width=v["width"], height=v["height"], pix_fmt=v.get("pix_fmt"), fps=eval(v["r_frame_rate"]), frames=int(v.get("nb_frames", 0) or 0))
        if v["codec_name"] != "h264": fatal.append(f"video codec {v['codec_name']} != h264")
        if (v["width"], v["height"]) != (expect["width"], expect["height"]): fatal.append(f"resolution {v['width']}x{v['height']} != {expect['width']}x{expect['height']}")
        if abs(m["fps"] - expect["fps"]) > .01: fatal.append(f"fps {m['fps']} != {expect['fps']}")
        if v.get("pix_fmt") != "yuv420p": warn.append(f"pix_fmt {v.get('pix_fmt')} (yuv420p expected for compatibility)")
    if expect.get("audio", True):
        if len(aus) != 1: fatal.append(f"expected 1 audio stream, got {len(aus)}")
        elif aus[0]["codec_name"] != "aac": fatal.append(f"audio codec {aus[0]['codec_name']} != aac")
    if abs(m["duration"] - expect["duration"]) > max(.15, 2 / expect["fps"]): fatal.append(f"duration {m['duration']:.2f}s != expected {expect['duration']:.2f}s")
    lo, hi = expect.get("duration_range", (0, 1e9))
    if not lo <= m["duration"] <= hi: warn.append(f"duration {m['duration']:.1f}s outside target {lo}-{hi}s")
    # black / frozen segments (static > max_static seconds suggests slideshow output)
    log = _filter_log(mp4, vf="blackdetect=d=0.5:pix_th=0.08,freezedetect=n=0.002:d=%s" % expect.get("max_static", 4))
    blacks = [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", log)]
    # fade in/out windows are allowed to be black; any black beyond them (>0.3 s of overlap with the body) is fatal
    body = (.5, m["duration"] - .7)
    blacks = [b for b in blacks if min(b[1], body[1]) - max(b[0], body[0]) > .3]
    if blacks: fatal.append(f"black segments: {blacks}")
    freezes = re.findall(r"freeze_start: ([\d.]+)", log); m["freeze_starts"] = [float(x) for x in freezes]
    if freezes: warn.append(f"static picture > {expect.get('max_static', 4)}s starting at {freezes}")
    if aus:
        alog = _filter_log(mp4, af="ebur128=peak=true,silencedetect=n=-45dB:d=1.2")
        I = re.findall(r"I:\s+(-?[\d.]+) LUFS", alog); tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", alog)
        m["lufs"] = float(I[-1]) if I else None; m["true_peak"] = float(tp[-1]) if tp else None
        if m["lufs"] is not None and not -17 <= m["lufs"] <= -11: warn.append(f"integrated loudness {m['lufs']} LUFS (target -14)")
        if m["true_peak"] is not None and m["true_peak"] > -0.5: fatal.append(f"true peak {m['true_peak']} dBFS (clipping risk)")
        sil = [(float(a), float(b)) for a, b in re.findall(r"silence_start: ([\d.]+)[\s\S]*?silence_end: ([\d.]+)", alog)]
        for a, b in sil:
            for (ns, ne) in expect.get("narration", []):
                if a < ne - .2 and b > ns + .2 and (min(b, ne) - max(a, ns)) > 1.0: fatal.append(f"silence {a:.2f}-{b:.2f}s inside narration {ns:.2f}-{ne:.2f}s"); break
        m["silences"] = sil
    return {"pass": not fatal, "fatal": fatal, "warnings": warn, "metrics": m}


def check_narration(align: dict, max_wer: float = .2) -> dict:
    max_wer = align.get("max_wer", max_wer)   # non-English aligners carry their own limit (align.HI_MAX_WER)
    fatal, warn = [], []
    for s in align["segments"]:
        nwords = len(s.get("asr", "").split()) or 1
        if s["wer"] > max_wer and nwords < 6 and s["wer"] * nwords <= 1.01: warn.append(f"segment {s['id']}: 1 word misheard in a short line (WER {s['wer']}; ASR: {s['asr']!r})"); continue
        if s["wer"] > max_wer: fatal.append(f"narration segment {s['id']} WER {s['wer']} > {max_wer} (ASR heard: {s['asr'][:80]!r})")
        elif s["wer"] > max_wer / 2: warn.append(f"segment {s['id']} WER {s['wer']}")
    interp = sum(1 for w in align["words"] if w["src"] != "whisper-word"); n = len(align["words"]) or 1
    if interp / n > .3: warn.append(f"{interp}/{n} caption words interpolated (weak alignment)")
    return {"pass": not fatal, "fatal": fatal, "warnings": warn, "metrics": {"words": n, "interpolated": interp, "max_wer": max((s["wer"] for s in align["segments"]), default=0)}}


def check_script(script: dict) -> dict:
    """Editorial gate (deterministic part): every factual claim mapped to sources; label requirements."""
    fatal, warn = [], []
    src = {s["id"] for s in script.get("sources", [])}; claims = {c["id"]: c for c in script.get("claims", [])}
    for c in claims.values():
        if c.get("type", "fact") in ("fact", "data") and not c.get("sources"): fatal.append(f"claim {c['id']} has no source")
        for s in c.get("sources", []):
            if s not in src: fatal.append(f"claim {c['id']} cites unknown source {s}")
        if c.get("status") == "unresolved": fatal.append(f"claim {c['id']} unresolved — needs human escalation")
        if "not fetched" in str(c.get("status", "")) or c.get("status") in ("needs-verification", "unverified"): warn.append(f"claim {c['id']} source not verified — must be verified before publication")
    for seg in script["segments"]:
        for cid in seg.get("claims", []):
            if cid not in claims: fatal.append(f"segment {seg['id']} references unknown claim {cid}")
    if script.get("channel") in ("history", "business", "mystery", "engineering") and not claims: warn.append("factual channel script has no claims registered")
    if script.get("channel") == "horror" and not script.get("fiction"): warn.append("horror channel script must set \"fiction\": true (original fiction, labelled in the description)")
    for a in script.get("assets", []):
        if a.get("license") in (None, "unknown"): fatal.append(f"asset {a.get('id')} has unknown rights — quarantined")
    return {"pass": not fatal, "fatal": fatal, "warnings": warn}
