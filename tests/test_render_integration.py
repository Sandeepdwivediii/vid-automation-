"""Real renderer integration (Chrome). Slow-ish (~30 s)."""
import json, shutil, subprocess
from pathlib import Path
from studio.env import ROOT
NODE = ["node", str(ROOT / "scripts" / "render.mjs")]

def run(*a): r = subprocess.run([*NODE, *map(str, a)], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300); assert r.returncode == 0, r.stdout + r.stderr; return r.stdout

def test_legacy_clap_town_check(tmp_path):
    p = tmp_path / "ct"; p.mkdir(); shutil.copy(ROOT / "examples" / "clap-town" / "story.json", p)
    o = run("check", p); assert "OK  duration" in o and "No warnings." in o and "9 shots" in o

def test_cache_invalidation_and_corrupt_frame(tmp_path):
    p = tmp_path / "m"; p.mkdir()
    story = {"engine": "motion", "width": 270, "height": 480, "fps": 10, "captions": {"enabled": False}, "scenes": [{"id": "a", "dur": 1, "layers": [{"type": "sky", "preset": "dusk"}, {"type": "text", "text": "hi", "y": .4}]}]}
    (p / "story.json").write_text(json.dumps(story))
    o = run("frames", p, "--to", 6, "--scale", 1); assert "6 to render" in o
    o = run("frames", p, "--to", 6, "--scale", 1); assert "0 to render" in o and "cache: hit" in o
    f = p / "build" / "frames" / "00002.jpg"; f.write_bytes(f.read_bytes()[:100])   # corrupt one frame
    o = run("frames", p, "--to", 6, "--scale", 1); assert "Removed 1 corrupt" in o and "1 to render" in o
    story["scenes"][0]["layers"][1]["text"] = "changed"; (p / "story.json").write_text(json.dumps(story))
    o = run("frames", p, "--to", 6, "--scale", 1); assert "Cache invalidated" in o and "6 to render" in o

def test_motion_frames_deterministic(tmp_path):
    outs = []
    for k in range(2):
        p = tmp_path / f"d{k}"; p.mkdir(); shutil.copy(ROOT / "work" / "motion_test" / "story.json", p) if (ROOT / "work" / "motion_test" / "story.json").exists() else None
        if not (p / "story.json").exists(): return
        run("frames", p, "--from", 120, "--to", 123, "--scale", .25); outs.append([(p / "build" / "frames" / f"{i:05d}.jpg").read_bytes() for i in range(120, 123)])
    assert outs[0] == outs[1]
