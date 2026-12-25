import subprocess
from pathlib import Path
from studio.align import norm_tokens, wer, merge_asr, _W
from studio import qa
from studio.env import tool

def test_numbers_and_abbrev():
    assert norm_tokens("U.S. prices rose 3.7% in 1919") == ["us", "prices", "rose", "three", "point", "seven", "percent", "in", "nineteen", "nineteen"]
    assert wer(norm_tokens("Goodnight, Leo."), norm_tokens("Good night Leo")) == 0
    m = merge_asr([_W(" was", 0, .2), _W(" 3", .2, .4), _W(".7%", .4, .6)]); assert [w.word.strip() for w in m] == ["was", "3.7%"]

def _synth(p: Path, w=320, h=568, dur=3, black=False):
    src = f"color=c=black:s={w}x{h}:d={dur}" if black else f"testsrc2=s={w}x{h}:d={dur}"
    subprocess.run([tool("ffmpeg"), "-v", "error", "-y", "-f", "lavfi", "-i", src, "-f", "lavfi", "-i", f"sine=f=440:d={dur}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(p)], check=True)

def test_qa_detects_wrong_resolution_and_black(tmp_path):
    ok = tmp_path / "ok.mp4"; _synth(ok)
    r = qa.check_video(ok, {"width": 320, "height": 568, "fps": 25, "duration": 3}); assert not [f for f in r["fatal"] if "resolution" in f or "duration" in f]
    r = qa.check_video(ok, {"width": 1080, "height": 1920, "fps": 25, "duration": 3}); assert any("resolution" in f for f in r["fatal"])
    bl = tmp_path / "black.mp4"; _synth(bl, dur=4, black=True)
    r = qa.check_video(bl, {"width": 320, "height": 568, "fps": 25, "duration": 4}); assert any("black" in f for f in r["fatal"])
    assert not qa.check_video(tmp_path / "missing.mp4", {})["pass"]

def test_editorial_gate_blocks_missing_source(proto):
    s = dict(proto["history"]); s["claims"] = [dict(c) for c in s["claims"]]; s["claims"][0]["sources"] = []
    assert not qa.check_script(s)["pass"]
    s["claims"][0]["sources"] = ["s1"]; s["claims"][1]["status"] = "unresolved"; assert not qa.check_script(s)["pass"]
    s["claims"][1]["status"] = "ok"; s["assets"] = [{"id": "a1", "license": "unknown"}]; assert not qa.check_script(s)["pass"]


def test_narrative_director():
    from studio.voice import direct, sentence_gap, MOODS
    segs = [{"id": "a", "text": "In this town, nobody sleeps. Ever."}, {"id": "b", "text": "Then one night, Max heard a knock..."},
            {"id": "c", "text": "It was his own voice."}, {"id": "d", "text": "The family was never seen again."},
            {"id": "e", "text": "Run!", "mood": "thriller"}, {"id": "f", "text": "And nobody knows why."}]
    m = direct(segs, "horror")
    assert m[("a", 0)] == "hook"                   # strong opener
    assert m[("c", 0)] == "reveal"                 # payoff right after a '...' beat
    assert m[("d", 0)] == "horror"                 # dark content inside a horror story
    assert m[("e", 0)] == "thriller"               # explicit mood always wins
    assert m[("f", 0)] == "reveal"                 # final twist
    assert direct(segs, "comedy")[("d", 0)] == "tragedy"
    assert all(v in MOODS for v in m.values())
    assert sentence_gap("a knock...", .22, "reveal") > sentence_gap("a knock.", .22) and sentence_gap("x...", .22, "reveal") <= .22 + .6


def test_asr_decimal_spacing():
    assert wer(norm_tokens("A year ago, it was 6.18 percent."), norm_tokens("A year ago, it was 6 .18%.")) == 0.0
