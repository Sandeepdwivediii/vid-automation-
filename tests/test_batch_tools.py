"""Lightweight regression tests for the batch runner helpers (no rendering, no TTS)."""
import importlib.util, json
from pathlib import Path

from studio import early_qa, tune

ROOT = Path(__file__).resolve().parent.parent


def _script(n=6, pause=.3, rng=(50, 70), text="One. Two."):
    return {"id": "t", "duration_range": list(rng), "voice": {"sentence_pause": .22}, "segments": [{"id": f"n{i}", "text": text, "pause": pause} for i in range(n)]}


def test_tune_inside_window_is_noop():
    assert tune.plan(_script(), 60.0) is None


def test_tune_lengthens_with_pauses_then_sentence_pause():
    base = _script()
    t = tune.plan(base, 46.0)
    assert t["pause_delta"] > 0 and t["aim"] == 51.5
    tuned = tune.apply(base, t)
    assert all(.25 <= s["pause"] <= 1.2 for s in tuned["segments"][:-1])
    assert tuned["segments"][-1]["pause"] == .3                     # last pause is not part of the total
    gained = sum(s["pause"] for s in tuned["segments"][:-1]) - sum(s["pause"] for s in base["segments"][:-1])
    assert abs(gained - 4.5) < 1e-6                                  # 5 gaps capped at 1.2 s each
    assert t["sentence_pause"] > .22                                 # remainder moved to sentence gaps
    assert [s["text"] for s in tuned["segments"]] == [s["text"] for s in base["segments"]]  # words untouched


def test_tune_shortens_and_keeps_author_dramatic_pause():
    base = _script(); base["segments"][2]["pause"] = 1.4
    t = tune.plan(base, 72.0); tuned = tune.apply(base, t)
    assert t["pause_delta"] < 0 and all(s["pause"] >= .25 for s in tuned["segments"][:-1])
    longer = tune.apply(base, {"pause_delta": .5})
    assert longer["segments"][2]["pause"] == 1.4                      # never stretched past the author's own value


def test_black_runs_matches_final_gate_rules():
    every = .25; luma = [[round(i * every, 2), 0.0, 80.0] for i in range(int(60 / every))]
    for row in luma:
        if 20.0 <= row[0] < 21.0: row[1] = 1.0                        # 1 s black in the body -> fatal
        if row[0] < .25: row[1] = 1.0                                 # fade-in frame -> allowed
        if 40.0 <= row[0] < 40.25: row[1] = 1.0                       # 0.25 s blip -> below 0.5 s minimum
    assert early_qa.black_runs(luma, 60.0, every) == [(20.0, 21.0)]


def test_framing_flags_offscreen_and_cropped_subjects():
    def s(face, top, size="full", on="hero"):
        return {"t": 1.0, "shot": 0, "on": on, "size": size, "crash": False, "actors": [{"name": "hero", "face": face, "top": top, "feet": [.5, .9, .9]}]}
    assert early_qa.framing_issues([s([.5, .4, .9], [.5, .3, .9])]) == []
    assert "off-screen" in early_qa.framing_issues([s([1.3, .4, .9], [1.3, .3, .9])])[0]
    assert "head cut off" in early_qa.framing_issues([s([.5, .1, .9], [.5, -.1, .9])])[0]
    assert early_qa.framing_issues([s([.5, .1, .9], [.5, -.1, .9], size="extreme")]) == []   # deliberate face close-up
    assert early_qa.framing_issues([s([1.3, .4, .9], [1.3, .3, .9], on=[0, 1, 2])]) == []    # point camera: no named subject


def test_batch2_generator_exposes_valid_scripts():
    from studio.contracts import Script
    spec = importlib.util.spec_from_file_location("batch2", ROOT / "prototypes" / "batch2.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    assert len(m.SCRIPTS) == 6 and len({s["id"] for s in m.SCRIPTS}) == 6
    for s in m.SCRIPTS:
        Script.model_validate(json.loads(json.dumps(s)))
        assert tune.apply(s, None) == s
