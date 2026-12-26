"""Deterministic compiler: script (+ measured narration timing) -> engine story.json.

Narration is the timing master. Scenes start where their first narration segment starts.
Any `at` value inside a scene may be a number (seconds from scene start), "n3" / "n3+0.4" (segment start),
or "@word" / "@word#2" (the Nth occurrence of a script word inside the scene) — resolved to seconds here.
"""
from __future__ import annotations
import copy, json, re
from pathlib import Path


class CompileError(ValueError):
    pass


def _norm(w: str) -> str: return re.sub(r"[^\w]", "", w.lower())


def _resolver(scene_start: float, seg_start: dict, words: list[dict], s0: float, s1: float):
    scene_words = [w for w in words if s0 - 1e-3 <= w["start"] < s1]
    def res(v):
        if isinstance(v, (int, float)): return v
        m = re.fullmatch(r"(n\w+|@[^\s#+]+?(?:#\d+)?)([+-][\d.]+)?", str(v).strip())
        if not m: raise CompileError(f"bad time anchor {v!r}")
        base, off = m.group(1), float(m.group(2) or 0)
        if base.startswith("@"):
            name, _, nth = base[1:].partition("#"); hits = [w for w in scene_words if _norm(w["w"]) == _norm(name)]
            if len(hits) < int(nth or 1): raise CompileError(f"anchor {v!r}: word not spoken in this scene")
            t = hits[int(nth or 1) - 1]["start"]
        else:
            if base not in seg_start: raise CompileError(f"anchor {v!r}: unknown segment")
            t = seg_start[base]
        return round(max(0.0, t - scene_start + off), 3)
    return res


def _walk_at(obj, res):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("at", "on", "moveAt") and isinstance(v, (str, int, float)) and not isinstance(v, bool): obj[k] = res(v)
            else: _walk_at(v, res)
    elif isinstance(obj, list):
        for x in obj: _walk_at(x, res)


def compile_motion(script: dict, seg_timing: dict, words: list[dict]) -> dict:
    segs = script["segments"]; T = {s["id"]: s for s in seg_timing["segments"]}
    if [s["id"] for s in segs] != [s["id"] for s in seg_timing["segments"]]: raise CompileError("segment ids in script and narration timing differ — re-run narration")
    if not segs or "scene" not in segs[0]: raise CompileError("first segment must define a scene")
    starts = [i for i, s in enumerate(segs) if "scene" in s]
    scenes = []
    for k, i in enumerate(starts):
        j = starts[k + 1] if k + 1 < len(starts) else len(segs)
        start = 0.0 if k == 0 else T[segs[i]["id"]]["start"]
        end = T[segs[starts[k + 1]]["id"]]["start"] if k + 1 < len(starts) else seg_timing["total"]
        sc = copy.deepcopy(segs[i]["scene"]); sc.setdefault("id", f"sc{k + 1:02d}"); sc["start"], sc["end"] = round(start, 3), round(end, 3)
        sc["text"] = " ".join(s["text"] for s in segs[i:j]); sc["segments"] = [s["id"] for s in segs[i:j]]
        _walk_at(sc.get("layers", []), _resolver(start, {s: T[s]["start"] for s in T}, words, start, end)); _walk_at(sc.get("sfx", []), _resolver(start, {s: T[s]["start"] for s in T}, words, start, end))
        scenes.append(sc)
    st = copy.deepcopy(script.get("story", {}))
    st.update({"engine": "motion", "title": script.get("title", script["id"]), "duration": seg_timing["total"], "scenes": scenes})
    st.setdefault("captions", {})["words"] = [{"w": w["w"], "start": w["start"], "end": w["end"]} for w in words]
    st["captions"].setdefault("enabled", False)          # no narration captions unless the script turns them on
    if "look" not in st: st["look"] = look_of(script)     # category visual identity (engines/motion/looks.js)
    errs = lint_layout(st)
    if errs: raise CompileError("layout lint failed:\n  " + "\n  ".join(errs))
    return st


def look_of(script: dict) -> str | None:
    """Visual identity follows the narrator category: mystery, engineering, short_history, long_history, what_if, horror_story."""
    try:
        from .sound import category_of
        c = category_of(script)
    except Exception: return None
    return c if c in ("mystery", "engineering", "short_history", "long_history", "what_if", "horror_story") else None


def lint_layout(story: dict) -> list[str]:
    """Deterministic layout check: foreground layers must not overlap the caption band (Loop A).
    Extents are approximations from size/position; charts use their box + source line."""
    cap = story.get("captions", {});
    if cap.get("enabled") is False: return []
    H = story.get("height", 1920); U = min(story.get("width", 1080), H) / 1080; cy = cap.get("y", .7); ch = cap.get("size", 74) * U * 1.3 / H
    band = (cy - ch, cy + ch * 1.6)  # captions may wrap to two lines
    errs = []
    for sc in story["scenes"]:
        for L in sc.get("layers", []):
            t, y = L.get("type"), L.get("y")
            if t in ("text", "counter", "label", "icon", "document", "timeline") and y is not None:
                half = {"text": L.get("size", 96) * .6, "counter": L.get("size", 200) * .55 + (L.get("size", 200) * .45 if L.get("label") else 0), "label": L.get("size", 34) * .8,
                        "icon": L.get("size", 160) * .55, "document": 260, "timeline": 110}[t] * U / H
                lo, hi = y - half, y + half
            elif t in ("bars", "line"): lo, hi = L.get("y", .3), L.get("y", .3) + L.get("h", .4) + 0.05
            else: continue
            if lo < band[1] and hi > band[0]: errs.append(f"scene {sc['id']}: {t} layer spans y {lo:.2f}-{hi:.2f}, overlapping caption band {band[0]:.2f}-{band[1]:.2f}")
    return errs


def compile_blocky(script: dict, seg_timing: dict, words: list[dict]) -> tuple[dict, dict]:
    """Legacy blocky story: lines in story.shots must reproduce the narration word sequence in order.
    Returns (story.json, timing.json) — timing in the legacy bs.py format with source 'kokoro+whisper'."""
    story = copy.deepcopy(script["story"])
    lines = [l if isinstance(l, str) else l["text"] for sh in story["shots"] for l in sh.get("lines", [])]
    wi, out = 0, []
    for ln in lines:
        toks = [t for t in (re.sub(r"\*", "", ln)).split() if _norm(t)]
        if not toks: raise CompileError(f"empty line {ln!r}")
        first = wi
        for t in toks:
            if wi >= len(words) or _norm(words[wi]["w"]) != _norm(t):
                got = words[wi]["w"] if wi < len(words) else "<end>"
                raise CompileError(f"story line {ln!r} diverges from narration at word {t!r} (narration has {got!r})")
            wi += 1
        out.append({"text": ln, "start": words[first]["start"], "end": words[wi - 1]["end"]})
    if wi != len(words): raise CompileError(f"narration has {len(words) - wi} words not covered by story lines")
    story["lead"] = 0
    timing = {"source": "kokoro+whisper", "lines": out, "total": seg_timing["total"], "words": [{"w": w["w"], "start": w["start"], "end": w["end"]} for w in words]}
    return story, timing


def write_json(p: Path, obj) -> None:
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(obj, indent=1, ensure_ascii=False), encoding="utf-8")
