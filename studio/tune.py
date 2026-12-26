"""Automatic duration tuning: hit the target length by adjusting pauses only.

Narration total = lead + sum(segment audio, incl. sentence gaps) + sum(pause between segments) + tail (studio/voice.py).
Words, voice, moods and per-sentence audio are never touched (the TTS cache is reused); only inter-segment pauses move,
and, if those hit their natural caps, the within-segment sentence pause. Author-set dramatic pauses keep their relative
weight: one uniform delta is added to every inter-segment pause, clamped to natural bounds.

All functions take the UNTUNED script (as the batch generator wrote it) as the base.
"""
from __future__ import annotations
import copy, re

PAUSE_MIN, PAUSE_MAX = .25, 1.2        # natural bounds for inter-segment pauses (s); author pauses beyond these are kept
SENT_MIN, SENT_MAX = .18, .5           # bounds for voice.sentence_pause
MARGIN = 1.5                           # aim this far inside the target window


def target_window(script: dict) -> tuple[float, float]:
    lo, hi = script.get("duration_range") or ((110, 150) if script.get("format") == "documentary" else (50, 70))
    return float(lo), float(hi)


def _clamp(v: float, base: float) -> float:
    if v >= base: return min(max(v, PAUSE_MIN), max(PAUSE_MAX, base))   # lengthen: never past max(cap, author value)
    return max(v, min(PAUSE_MIN, base))                                 # shorten: never below min(floor, author value)


def pause_floor(base: dict) -> float:
    """Profile minimum between segments (narrate() applies max(pause, floor))."""
    v = base.get("voice", {})
    if not v.get("profile"): return 0.0
    from .voice import load_profiles, resolve_voice
    name = resolve_voice(v, base.get("channel"), base.get("format")).get("profile")
    return float(load_profiles()["profiles"][name].get("pause_floor", 0)) if name else 0.0


def pause_cap(base: dict) -> float:
    """Profile maximum between segments (e.g. the fast Roblox voice avoids long pauses)."""
    v = base.get("voice", {})
    if not v.get("profile"): return 1e9
    from .voice import load_profiles, resolve_voice
    name = resolve_voice(v, base.get("channel"), base.get("format")).get("profile")
    return float(load_profiles()["profiles"][name].get("pause_cap", 1e9)) if name else 1e9


def _gap_total(base: dict, delta: float) -> float:
    fl, cap = pause_floor(base), pause_cap(base)
    return sum((s.get("pause", .3) if s.get("beat") else min(cap, max(fl, _clamp(s.get("pause", .3) + delta, s.get("pause", .3))))) for s in base["segments"][:-1])


def _sentence_joins(base: dict) -> int:
    return sum(max(0, len([x for x in re.split(r"(?<=[.!?…])\s+", s["text"].strip()) if x]) - 1) for s in base["segments"])


def base_sentence_pause(base: dict) -> float:
    v = base.get("voice", {})
    if v.get("sentence_pause") is not None: return float(v["sentence_pause"])
    if v.get("profile"):
        from .voice import resolve_voice
        return float(resolve_voice(v, base.get("channel"), base.get("format")).get("sentence_pause", .22))
    return .22


def plan(base: dict, measured_total: float, tuning: dict | None = None) -> dict | None:
    """New tuning {pause_delta, sentence_pause?, aim} or None if measured_total is inside the window.
    measured_total was produced with `tuning` applied (None = untuned)."""
    lo, hi = target_window(base)
    if lo <= measured_total <= hi: return None
    tuning = dict(tuning or {}); want = (lo + MARGIN) if measured_total < lo else (hi - MARGIN); need = want - measured_total
    d0 = tuning.get("pause_delta", 0.0); g0 = _gap_total(base, d0)
    a, b = -2.0, 2.0
    for _ in range(50):  # _gap_total is monotone in delta
        mid = (a + b) / 2
        if _gap_total(base, mid) - g0 < need: a = mid
        else: b = mid
    d1 = round((a + b) / 2, 3); rest = need - (_gap_total(base, d1) - g0)
    tuning["pause_delta"] = d1
    if abs(rest) > .3 and (n := _sentence_joins(base)):
        sp0 = tuning.get("sentence_pause", base_sentence_pause(base))
        tuning["sentence_pause"] = round(min(SENT_MAX, max(SENT_MIN, sp0 + rest / n)), 3)
    tuning["aim"] = round(want, 2); tuning["window"] = [lo, hi]
    return tuning


def apply(base: dict, tuning: dict | None) -> dict:
    """Return a tuned deep copy of the base script."""
    s = copy.deepcopy(base)
    if not tuning: return s
    d = tuning.get("pause_delta", 0.0)
    for seg in s["segments"][:-1]:
        if not seg.get("beat"): seg["pause"] = round(_clamp(seg.get("pause", .3) + d, seg.get("pause", .3)), 3)  # beats keep their authored length
    if "sentence_pause" in tuning: s.setdefault("voice", {})["sentence_pause"] = tuning["sentence_pause"]
    return s


def reachable(base: dict, measured_total: float, tuning: dict | None) -> bool:
    """False when pauses are already at their bounds in the needed direction (script itself is too long/short)."""
    lo, hi = target_window(base); t = tuning or {}
    if measured_total < lo: return t.get("pause_delta", 0) < 1.99 or t.get("sentence_pause", 0) < SENT_MAX
    if measured_total > hi: return t.get("pause_delta", 0) > -1.99 or t.get("sentence_pause", 1) > SENT_MIN
    return True
