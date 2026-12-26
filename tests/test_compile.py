import copy, hashlib, json, pytest
from studio.compile import compile_motion, compile_blocky, CompileError, lint_layout

def fake_timing(script, gap=.3):
    t, segs, words = .35, [], []
    for s in script["segments"]:
        ws = s["text"].split(); d = .3 * len(ws)
        segs.append({"id": s["id"], "text": s["text"], "start": round(t, 3), "end": round(t + d, 3)})
        for i, w in enumerate(ws): words.append({"w": w, "start": round(t + i * .3, 3), "end": round(t + i * .3 + .25, 3)})
        t += d + gap
    return {"total": round(t + .5, 3), "segments": segs}, words

def test_deterministic(proto):
    s = proto["history"]; T, W = fake_timing(s)
    a = json.dumps(compile_motion(copy.deepcopy(s), T, W), sort_keys=True); b = json.dumps(compile_motion(copy.deepcopy(s), T, W), sort_keys=True)
    assert hashlib.sha256(a.encode()).hexdigest() == hashlib.sha256(b.encode()).hexdigest()

def test_anchor_resolution(proto):
    s = proto["history"]; T, W = fake_timing(s); st = compile_motion(copy.deepcopy(s), T, W)
    sc = st["scenes"][0]; lab = sc["layers"][2]["parts"][1]
    w = next(x for x in W if x["w"] == "2.3"); assert lab["at"] == round(w["start"] - sc["start"], 3)
    assert st["scenes"][0]["start"] == 0 and st["scenes"][-1]["end"] == T["total"]

def test_unknown_anchor_rejected(proto):
    s = copy.deepcopy(proto["history"]); s["segments"][0]["scene"]["layers"][0]["at"] = "@zebra"; T, W = fake_timing(s)
    with pytest.raises(CompileError, match="not spoken"): compile_motion(s, T, W)

def test_caption_band_lint(proto):
    s = copy.deepcopy(proto["history"]); s["segments"][0]["scene"]["layers"].append({"type": "text", "text": "x", "y": .74, "size": 80}); T, W = fake_timing(s)
    s["story"].setdefault("captions", {})["enabled"] = True   # the band only exists when narration captions are on
    with pytest.raises(CompileError, match="caption band"): compile_motion(s, T, W)

def test_captions_off_by_default_and_look(proto):
    s = copy.deepcopy(proto["history"]); s["segments"][0]["scene"]["layers"].append({"type": "text", "text": "x", "y": .74, "size": 80}); T, W = fake_timing(s)
    st = compile_motion(s, T, W)   # no band -> full-frame layout allowed
    assert st["captions"]["enabled"] is False and st["look"] == "short_history"

def test_blocky_divergence_rejected(proto):
    s = copy.deepcopy(proto["roblox"]); T, W = fake_timing(s)
    story, timing = compile_blocky(copy.deepcopy(s), T, W); assert len(timing["lines"]) == sum(len(sh["lines"]) for sh in story["shots"])
    s["story"]["shots"][0]["lines"][0] = "In that town,"
    with pytest.raises(CompileError, match="diverges"): compile_blocky(s, T, W)
