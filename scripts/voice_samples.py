"""Render a short listening sample per narrator profile -> DELIVERY/voice_profiles/<profile>.wav + METRICS.md.
Uses the real pipeline (profile resolution, arc direction, sections, ASR verify, pace correction, studio FX, -14 LUFS).
Texts are approved batch-2 lines (factual), except the What If demo, which is a voice test only (not for publication).

  .venv/Scripts/python.exe scripts/voice_samples.py [profile ...]
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from studio.env import run, tool  # noqa: E402
from studio.produce import FX  # noqa: E402
from studio.voice import narrate, resolve_voice, _read  # noqa: E402
from studio.voice_analysis import f0_median, centroid  # noqa: E402

SAMPLES = {
 "mystery": ("mystery", "mystery", ["There is a book in a library at Yale University that no one in the world can read.", "Many people have claimed to crack it. None of those solutions has been independently verified.",
             "Is it a lost language? A cipher? An elaborate hoax?", "Around six hundred years later, the book is still keeping its secret."]),
 "engineering": ("engineering", "conversational", ["Your phone knows exactly where you are, thanks to clocks in space.", "Your phone listens. The delay between when a signal is sent and when it arrives tells your phone how far away that satellite is.",
                 "And here's the wild part. Because of Einstein's relativity, the satellite clocks run about 38 microseconds faster per day than clocks on Earth. GPS is designed to correct for that."]),
 "short_history": ("history", "mystery", ["In July 1518, in the city of Strasbourg, a woman stepped into the street and started to dance.", "And she didn't stop.",
                   "Within days, more than thirty people had joined her.", "It backfired. The council banned public dancing, and the dancers were sent to the shrine of Saint Vitus."]),
 "long_history": ("history", "mystery", ["On the morning of June 30th, 1908, something exploded in the sky over Central Siberia.", "Witnesses described an object brighter, and larger, than the Sun.", "Then came the blast.",
                  "In the forest below, several million trees were flattened, across more than two thousand one hundred square kilometres."]),
 "roblox_story": ("roblox", "comedy", ["In this town, every time you tell a lie, you grow. Just a little.", "Max was the shortest kid in town. Too short for the roller coaster. Again.",
                  "So Max had an idea.", "\"I love broccoli.\" He grew an inch.", "But he forgot one thing... everyone had seen him do it.", "He's now taller than the clock tower. And the speech? Still going."]),
 "what_if": ("mystery", "mystery", ["What if the Moon disappeared tonight?", "At first, you might not notice much. The night would just be darker.",
             "But the oceans would. The Moon does most of the work of pulling the tides. Without it, the Sun alone would still make tides... just much smaller ones.", "And that's only the beginning."]),
}
FMT = {"long_history": "documentary", "what_if": "what_if"}

out_dir = ROOT / "DELIVERY" / "voice_profiles"; out_dir.mkdir(parents=True, exist_ok=True); rows = []
for name in (sys.argv[1:] or list(SAMPLES)):
    channel, genre, lines = SAMPLES[name]
    v = resolve_voice({"provider": "chatterbox", "profile": "auto", "default_mood": genre, "fx": "studio"}, channel, FMT.get(name))
    assert v["profile"] == name, (name, v["profile"])
    work = ROOT / "work" / "voice_samples" / name; segs = [{"id": f"n{i + 1}", "text": t, "pause": .5} for i, t in enumerate(lines)]
    tm = narrate(segs, v, work)
    dst = out_dir / f"{name}.wav"
    r = run([tool("ffmpeg"), "-v", "error", "-y", "-i", str(work / "audio" / "vo.wav"), "-af", FX["studio"] + ",loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", str(dst)], timeout=300)
    if r.returncode: raise SystemExit(r.stderr)
    x, sr = _read(dst); ex = tm["expressive"]; pace = ex.get("pace", {})
    rows.append(f"| {name} | {f0_median(x, sr)} | {centroid(x, sr):.0f} | {pace.get('wpm')} ({pace.get('wpm_target')}) | {pace.get('tempo_scale', ex.get('accel'))} | {ex.get('items', '-')}/{ex.get('sentences', '-')} | {len(ex['kokoro_fallback'])} | {tm['total']:.1f}s |")
    print(rows[-1], flush=True)
md = ["# Narrator profile samples (listen and approve)", "", "Files: `DELIVERY/voice_profiles/<profile>.wav` (studio FX, -14 LUFS). What If uses a demo text (voice test only).", "",
      "| profile | F0 Hz | centroid Hz | wpm (target) | tempo scale | sections/sentences | Kokoro fallback | length |", "|---|---|---|---|---|---|---|---|"] + rows
(out_dir / "METRICS.md").write_text("\n".join(md) + "\n", encoding="utf-8")
