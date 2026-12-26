"""Early (pre-render) QA on a preview build: catches problems before the expensive full render.

Inputs: build/scan.json written by `render.mjs scan` (luma samples for every engine, framing samples for blocky),
build/align.json (narration WER) and build/info.json (engine warnings). Final-render gates in qa.py stay unchanged;
this module only moves the same checks earlier, plus a framing heuristic the final gate cannot do.
"""
from __future__ import annotations
import json
from pathlib import Path

from . import qa

DARK_FRAC = .975     # ffmpeg blackdetect pic_th is .98; preview frames (scale .25) soften bright text, so be slightly stricter
                     # (verified: reproduces the batch-2 Tunguska failure that the final gate caught at 78.9 s and 81.5 s)
MIN_BLACK = .5       # same d=0.5 as qa.check_video
FADE_IN, FADE_OUT = .5, .7  # same allowances as qa.check_video


def black_runs(luma: list, duration: float, every: float) -> list[tuple[float, float]]:
    """Contiguous runs of near-black samples (>= MIN_BLACK s) that overlap the body by > .3 s, as in qa.check_video."""
    runs, start, last = [], None, None
    for t, dark, _mean in luma:
        if dark >= DARK_FRAC:
            if start is None: start = t
            last = t
        elif start is not None:
            runs.append((start, last + every)); start = None
    if start is not None: runs.append((start, last + every))
    body = (FADE_IN, duration - FADE_OUT)
    return [(round(a, 2), round(b, 2)) for a, b in runs if b - a >= MIN_BLACK and min(b, body[1]) - max(a, body[0]) > .3]


def _targets(sample: dict) -> list[str]:
    on = sample.get("on")
    if isinstance(on, str): return [on]
    if isinstance(on, list) and all(isinstance(x, str) for x in on): return on
    return []  # point / raw camera: no named subject to check


def framing_issues(framing: list | None) -> list[str]:
    """Blocky heuristic: the camera's named subject must be on screen with its face visible and its head not cut off
    (except deliberate extreme close-ups / crash zooms). Reported once per shot."""
    if not framing: return []
    issues, seen = [], set()
    for s in framing:
        acts = {a["name"]: a for a in s["actors"]}
        for name in _targets(s):
            a = acts.get(name); key = (s["shot"], name)
            if key in seen: continue
            if a is None: continue  # hidden/vanished at this moment (appear/vanish gags)
            fx, fy, fz = a["face"]; tx, ty, _ = a["top"]
            if fz > 1 or not (-.02 <= fx <= 1.02 and -.02 <= fy <= 1.02):
                issues.append(f"shot {s['shot'] + 1} @{s['t']:.1f}s: subject '{name}' face off-screen"); seen.add(key)
            elif ty < -.01 and s.get("size") not in ("extreme",) and not s.get("crash"):
                issues.append(f"shot {s['shot'] + 1} @{s['t']:.1f}s: subject '{name}' head cut off at top"); seen.add(key)
            elif fy > .74:
                issues.append(f"shot {s['shot'] + 1} @{s['t']:.1f}s: subject '{name}' face too low in frame (y={fy:.2f})"); seen.add(key)
    return issues


def check(proj: Path) -> dict:
    """Returns {pass, fatal, warnings, metrics}. Fatal = would fail the final gate (black frames, narration WER)."""
    b = proj / "build"; fatal, warn, m = [], [], {}
    scan = json.loads((b / "scan.json").read_text(encoding="utf-8"))
    blacks = black_runs(scan["luma"], scan["duration"], scan["every"])
    if blacks: fatal.append(f"near-black segments in preview (final gate will fail): {blacks}")
    m["darkest_mean_luma"] = min((x[2] for x in scan["luma"]), default=None)
    al = json.loads((b / "align.json").read_text(encoding="utf-8"))
    nar = qa.check_narration(al); fatal += nar["fatal"]; warn += nar["warnings"]; m["max_wer"] = nar["metrics"]["max_wer"]
    warn += framing_issues(scan.get("framing"))
    # narration audio checks (before mix/encode): clipping, unscripted silences, pace vs profile, voice fallbacks
    sg = json.loads((b / "segments.json").read_text(encoding="utf-8")); vm = sg.get("voice_metrics", {}); ex = sg.get("expressive", {})
    clip = vm.get("clipped_samples", 0)
    if clip > 100: fatal.append(f"narration clipping: {clip} samples at full scale")
    elif clip: warn.append(f"narration clipping: {clip} samples")
    for a, z in vm.get("long_silences_in_speech", []): warn.append(f"unscripted silence {a:.1f}-{z:.1f}s inside narration")
    pace = ex.get("pace")
    if pace and not pace["wpm_target"][0] - 3 <= pace["wpm"] <= pace["wpm_target"][1] + 3:
        warn.append(f"pace {pace['wpm']} wpm outside profile {pace['wpm_target']} (tempo correction capped)")
    for t in ex.get("kokoro_fallback", []): warn.append(f"LISTEN: Kokoro fallback voice on {t!r}")
    for t in ex.get("whisper_fallback", []): warn.append(f"LISTEN: whisper failed ASR, normal voice used on {t!r}")
    m.update(profile=sg.get("profile"), wpm=(pace or {}).get("wpm"), f0=vm.get("f0_median_hz"))
    info = json.loads((b / "info.json").read_text(encoding="utf-8"))
    warn += [f"engine: {w}" for w in info.get("warnings", [])]
    return {"pass": not fatal, "fatal": fatal, "warnings": warn, "metrics": m}
