"""Roblox "In this town" voice A/B: Kokoro am_adam + playback acceleration with natural pitch rise (asetrate, no pitch
preservation). Kokoro's own speed is set per candidate so the final pace lands ~205 wpm while the acceleration sets pitch.
Measures F0, wpm, WER, brightness, clipping for each candidate -> DELIVERY/voice_profiles/roblox_*.wav + ROBLOX_AB.md.
Optional reference measurement: --ref <audio file> (measured only; never used as a voice reference).

  .venv/Scripts/python.exe scripts/roblox_voice_test.py [--ref path]
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from studio.align import _model, norm_tokens, wer  # noqa: E402
from studio.env import tool  # noqa: E402
from studio.produce import FX  # noqa: E402
from studio.voice import KokoroVoice, split_sentences, trim, write_wav  # noqa: E402
from studio.voice_analysis import centroid, clipping, f0_median  # noqa: E402

LINES = ["In this town, every time you tell a lie, you grow. Just a little.", "Max was the shortest kid in town. Too short for the roller coaster. Again.",
         "So Max had an idea.", "\"I love broccoli.\" He grew an inch.", "But he forgot one thing... everyone had seen him do it.",
         "He's now taller than the clock tower. And the speech? Still going."]
TEXT = " ".join(LINES)
CANDIDATES = [  # (name, acceleration = pitch ratio, kokoro speed, residual pitch semitones)
    ("roblox_1.30x", 1.30, 0.84, 0.0), ("roblox_1.35x", 1.35, 0.80, 0.0), ("roblox_1.40x", 1.40, 0.77, 0.0)]
GAP_SENT, GAP_LINE = .26, .34  # before acceleration (they shrink by the factor) - short, no long pauses


def measure(wav: Path, text: str) -> dict:
    import soundfile as sf
    x, sr = sf.read(str(wav), dtype="float32"); x = x if x.ndim == 1 else x.mean(1)
    segs, _ = _model().transcribe(str(wav), language="en", word_timestamps=True); W = [w for s in segs for w in s.words]
    hyp = " ".join(w.word for w in W); span = (W[-1].end - W[0].start) if W else 1
    return {"f0": f0_median(x, sr), "wpm": round(len(norm_tokens(text)) / span * 60), "wer": round(wer(norm_tokens(text), norm_tokens(hyp)), 3),
            "centroid": round(centroid(x, sr)), "clipped": clipping(x), "dur": round(len(x) / sr, 1)}


def build(name, accel, kspeed, resid, out_dir: Path) -> Path:
    k = KokoroVoice(); parts = []; sr = 24000
    for li, line in enumerate(LINES):
        sents = split_sentences(line)
        for si, st in enumerate(sents):
            syn = k.synthesize(st, "am_adam", kspeed, "en-us"); sr = syn.sr; parts.append(trim(syn.samples, sr))
            parts.append(np.zeros(int((GAP_SENT if si < len(sents) - 1 else GAP_LINE) * sr), np.float32))
    raw = out_dir / f".{name}_raw.wav"; write_wav(raw, np.concatenate(parts[:-1]), sr)
    af = f"asetrate={round(sr * accel)},aresample=48000"                         # acceleration, pitch rises naturally
    if resid: af += f",rubberband=pitch={2 ** (resid / 12):.5f}:formant=shifted:pitchq=quality"
    af += "," + FX["studio"] + ",loudnorm=I=-14:TP=-1.5:LRA=11"
    dst = out_dir / f"{name}.wav"
    subprocess.run([tool("ffmpeg"), "-v", "error", "-y", "-i", str(raw), "-af", af, "-ac", "1", "-ar", "48000", str(dst)], check=True); raw.unlink()
    return dst


if __name__ == "__main__":
    out = ROOT / "DELIVERY" / "voice_profiles"; out.mkdir(parents=True, exist_ok=True); rows = []
    ref = sys.argv[sys.argv.index("--ref") + 1] if "--ref" in sys.argv else None
    if ref:
        tmp = out / ".ref_measure.wav"; subprocess.run([tool("ffmpeg"), "-v", "error", "-y", "-i", ref, "-ac", "1", "-ar", "24000", str(tmp)], check=True)
        segs, _ = _model().transcribe(str(tmp), language="en"); rtext = " ".join(s.text for s in segs)
        m = measure(tmp, rtext); m["wer"] = "n/a (own transcript)"; tmp.unlink(); rows.append(("reference: " + Path(ref).name, "-", "-", "-", m))
    for name, a, s, r in CANDIDATES:
        rows.append((name, a, s, r, measure(build(name, a, s, r, out), TEXT))); print(rows[-1], flush=True)
    md = ["# Roblox voice A/B: Kokoro am_adam + acceleration (pitch rises naturally)", "", "Targets: F0 170-213 Hz, 185-220 wpm, WER <= .2, no clipping. Text: approved batch-2 lying-town lines.", "",
          "| sample | accel | kokoro speed | extra pitch (st) | F0 Hz | wpm | WER | centroid Hz | clipped | length |", "|---|---|---|---|---|---|---|---|---|---|"]
    for n, a, s, r, m in rows: md.append(f"| {n} | {a} | {s} | {r} | {m['f0']} | {m['wpm']} | {m['wer']} | {m['centroid']} | {m['clipped']} | {m['dur']}s |")
    (out / "ROBLOX_AB.md").write_text("\n".join(md) + "\n", encoding="utf-8"); print("\n".join(md))
