"""VoiceProvider contract + local Kokoro implementation + narration assembly.

Narration is authoritative: we synthesize per segment and measure real durations; nothing is time-stretched.
"""
from __future__ import annotations
import hashlib, json, re, wave
from dataclasses import dataclass
from pathlib import Path
import numpy as np

from .env import MODELS


class VoiceError(RuntimeError):
    pass


@dataclass
class Synth:
    samples: np.ndarray  # float32 mono
    sr: int
    voice: str
    model: str


class VoiceProvider:
    name = "base"
    def capabilities(self) -> dict: return {}
    def synthesize(self, text: str, voice: str, speed: float = 1.0, lang: str = "en-us") -> Synth: raise NotImplementedError


class KokoroVoice(VoiceProvider):
    """Kokoro-82M v1.0 ONNX (Apache-2.0 weights) via kokoro-onnx (MIT). CPU, offline."""
    name = "kokoro"
    MODEL = "kokoro-v1.0.fp16.onnx"

    def __init__(self, model_dir: Path = MODELS / "kokoro"):
        onnx, voices = model_dir / self.MODEL, model_dir / "voices-v1.0.bin"
        if not onnx.exists() or not voices.exists():
            raise VoiceError(f"Kokoro model files missing in {model_dir} (see docs/SETUP.md)")
        from kokoro_onnx import Kokoro
        self._k = Kokoro(str(onnx), str(voices))

    def capabilities(self) -> dict:
        return {"voices": self._k.get_voices(), "languages": ["en-us", "en-gb"], "word_timestamps": False, "cost": 0.0, "local": True}

    def synthesize(self, text: str, voice: str, speed: float = 1.0, lang: str = "en-us") -> Synth:
        if not text.strip():
            raise VoiceError("empty text")
        s, sr = self._k.create(text, voice=voice, speed=speed, lang=lang)
        return Synth(np.asarray(s, dtype=np.float32), sr, voice, self.MODEL)


def write_wav(path: Path, x: np.ndarray, sr: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    x = np.clip(x, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype("<i2").tobytes())


def trim(x: np.ndarray, sr: int, thr_db: float = -45) -> np.ndarray:
    """Trim leading/trailing near-silence (keeps 40 ms padding) so pauses are controlled by the script."""
    if not len(x): return x
    thr = 10 ** (thr_db / 20); idx = np.where(np.abs(x) > thr)[0]
    if not len(idx): return x
    pad = int(.04 * sr); return x[max(0, idx[0] - pad): idx[-1] + pad]


def sentence_gap(sentence: str, base: float) -> float:
    """Breath after a sentence, by how it ends: trailing '...' = suspense beat, '?' = let it land, one-word line = dramatic."""
    t = sentence.strip()
    if t.endswith(("...", "…")): return base + .45
    if t.endswith("?"): return base + .2
    if len(t.split()) <= 2: return base + .3
    return base


def synth_sentences(provider, text, voice, speed, lang, gap):
    sents = [x for x in re.split(r"(?<=[.!?…])\s+(?=[A-Z0-9\"'])", text.strip()) if x.strip()]
    parts, sr = [], None
    for i, st in enumerate(sents):
        syn = provider.synthesize(st, voice, speed, lang); sr = syn.sr; parts.append(trim(syn.samples, sr))
        if i < len(sents) - 1: parts.append(np.zeros(int(sentence_gap(st, gap) * sr), np.float32))
    return np.concatenate(parts), sr


def narrate(segments: list[dict], voice_cfg: dict, out_dir: Path, provider: VoiceProvider | None = None, lead: float = .35, tail: float = .8) -> dict:
    """Synthesize each segment (cached by content hash), concatenate with script pauses.
    Returns timing dict: {total, sr, segments:[{id,text,start,end,audio,sha}]}. Writes audio/vo.wav."""
    cache = out_dir / "build" / "tts_cache"; cache.mkdir(parents=True, exist_ok=True)
    voice, speed, lang = voice_cfg.get("id", "am_michael"), float(voice_cfg.get("speed", 1.0)), voice_cfg.get("lang", "en-us")
    sp_gap = float(voice_cfg.get("sentence_pause", .22))
    parts, segs, t, sr = [], [], lead, None
    for s in segments:
        sspeed = float(s.get("speed") or speed)
        key = hashlib.sha256(json.dumps([s["text"], voice, sspeed, lang, sp_gap, KokoroVoice.MODEL, "sent-v1"], ensure_ascii=False).encode()).hexdigest()[:16]
        f = cache / f"{s['id']}_{key}.wav"
        if f.exists():
            import soundfile as sf
            x, sr0 = sf.read(str(f), dtype="float32")
        else:
            provider = provider or KokoroVoice()
            x, sr0 = synth_sentences(provider, s["text"], voice, sspeed, lang, sp_gap)
            write_wav(f, x, sr0)
        if sr and sr0 != sr: raise VoiceError("sample-rate mismatch between segments")
        sr = sr0; d = len(x) / sr
        segs.append({"id": s["id"], "text": s["text"], "start": round(t, 3), "end": round(t + d, 3), "audio": str(f.relative_to(out_dir)), "sha": key})
        parts.append((t, x)); t += d + float(s.get("pause", .3))
    total = t - float(segments[-1].get("pause", .3)) + tail
    buf = np.zeros(int(total * sr) + 1, dtype=np.float32)
    for st, x in parts:
        i = int(round(st * sr)); buf[i:i + len(x)] += x
    write_wav(out_dir / "audio" / "vo.wav", buf, sr)
    timing = {"total": round(total, 3), "sr": sr, "voice": voice, "speed": speed, "fx": voice_cfg.get("fx", "none"), "provider": "kokoro", "model": KokoroVoice.MODEL, "segments": segs}
    (out_dir / "build").mkdir(exist_ok=True)
    (out_dir / "build" / "segments.json").write_text(json.dumps(timing, indent=1, ensure_ascii=False), encoding="utf-8")
    return timing
