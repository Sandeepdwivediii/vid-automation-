"""Build the category narrator reference voices (synthetic Kokoro style blends; no real person's likeness) from
channels/voice_profiles.json and print objective measurements (median F0, spectral centroid).

  .venv/Scripts/python.exe scripts/make_voice_refs.py            # (re)build all refs that are missing
  .venv/Scripts/python.exe scripts/make_voice_refs.py --force    # rebuild all
"""
import json, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from studio.voice import KokoroVoice, trim, write_wav  # noqa: E402
from studio.voice_analysis import centroid, f0_median  # noqa: E402

cfg = json.loads((ROOT / "channels" / "voice_profiles.json").read_text(encoding="utf-8"))["profiles"]
k = KokoroVoice()._k; force = "--force" in sys.argv
print(f"{'profile':14} {'F0 Hz':>6} {'centroid':>8}  ref")
for name, p in cfg.items():
    if p.get("engine") == "kokoro_rate": continue  # Kokoro voice used directly (no clone reference)
    out = ROOT / p["ref"]
    if force or not out.exists():
        style = sum(w * k.get_voice_style(v) for v, w in p["blend"].items())
        s, sr = k.create(p["ref_text"], voice=style, speed=1.0, lang=p.get("kokoro_lang", "en-us"))
        write_wav(out, trim(np.asarray(s, np.float32), sr), sr)
    import soundfile as sf
    x, sr = sf.read(str(out), dtype="float32")
    print(f"{name:14} {f0_median(x, sr) or 0:>6} {centroid(x, sr):>8}  {p['ref']}")
