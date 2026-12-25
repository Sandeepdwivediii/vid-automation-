"""Procedural, original ambient music beds (deterministic, license-clean: generated here, no samples).
Kept deliberately simple and quiet — it sits under narration and is ducked by the mixer."""
from __future__ import annotations
import numpy as np
from pathlib import Path

SR = 44100
MOODS = {  # chord roots (semitones from A2) and chord quality per bar
    "mystery": {"prog": [(0, "m"), (8, "M"), (3, "M"), (10, "M")], "bpm": 60, "bright": .25, "pulse": .0},
    "warm":    {"prog": [(3, "M"), (10, "M"), (0, "m"), (8, "M")], "bpm": 72, "bright": .45, "pulse": .12},
    "tense":   {"prog": [(0, "m"), (1, "M"), (0, "m"), (6, "dim")], "bpm": 66, "bright": .3, "pulse": .2},
    "bright":  {"prog": [(3, "M"), (8, "M"), (10, "M"), (5, "m")], "bpm": 96, "bright": .6, "pulse": .25},
    "epic":    {"prog": [(0, "m"), (8, "M"), (10, "M"), (7, "M")], "bpm": 70, "bright": .4, "pulse": .18},
}
Q = {"M": [0, 4, 7, 12], "m": [0, 3, 7, 12], "dim": [0, 3, 6, 12]}


def bed(duration: float, mood: str = "mystery", seed: int = 1) -> np.ndarray:
    cfg = MOODS.get(mood, MOODS["mystery"]); rng = np.random.default_rng(seed)
    bar = 4 * 60 / cfg["bpm"] * 2  # two bars per chord, slow harmonic rhythm
    n = int(duration * SR); t = np.arange(n) / SR; out = np.zeros(n, np.float32)
    f0 = 110.0
    for k in range(int(np.ceil(duration / bar)) + 1):
        root, q = cfg["prog"][k % len(cfg["prog"])]; a, b = int(k * bar * SR), int(min(n, (k + 1) * bar * SR + SR * 1.5))
        if a >= n: break
        tt = t[a:b] - k * bar; env = np.minimum(1, tt / 1.8) * np.minimum(1, np.maximum(0, (bar + 1.5 - tt) / 1.5))
        for iv in Q[q]:
            f = f0 * 2 ** ((root + iv) / 12)
            for det in (-.003, .003):
                ph = rng.uniform(0, 6.28)
                tone = np.sin(2 * np.pi * f * (1 + det) * tt + ph) + cfg["bright"] * .35 * np.sin(4 * np.pi * f * (1 + det) * tt + ph)
                out[a:b] += (tone * env * .05).astype(np.float32)
        # sub bass
        out[a:b] += (np.sin(2 * np.pi * f0 / 2 * 2 ** (root / 12) * tt) * env * .06).astype(np.float32)
    if cfg["pulse"]:
        beat = 60 / cfg["bpm"]; ph = (t % beat) / beat; out += (np.exp(-ph * 12) * np.sin(2 * np.pi * 55 * t) * cfg["pulse"] * .25).astype(np.float32)
    lfo = .85 + .15 * np.sin(2 * np.pi * t / 9.0); out *= lfo.astype(np.float32)
    fade = int(SR * 1.5); out[:fade] *= np.linspace(0, 1, fade); out[-fade:] *= np.linspace(1, 0, fade)
    return out / (np.max(np.abs(out)) + 1e-9) * .7


def write(path: Path, duration: float, mood: str, seed: int = 1) -> Path:
    import wave
    x = bed(duration, mood, seed); path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
    return path
