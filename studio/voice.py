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


def sentence_gap(sentence: str, base: float, next_mood: str | None = None) -> float:
    """Breath after a sentence: trailing '...' = suspense beat, '?' = let it land, one/two-word line = dramatic,
    plus a micro-pause before a reveal / twist. Capped so pauses never drag (docs/VOICE_DIRECTION.md)."""
    t = sentence.strip(); g = base
    if t.endswith(("...", "…")): g += .38
    elif t.endswith("?"): g += .18
    elif len(t.split()) <= 2: g += .25
    if next_mood == "reveal": g += .2
    return min(g, base + .6)


# Delivery per situation (docs/VOICE_DIRECTION.md). Chatterbox: ex = emotion intensity (kept <= .78 so it never over-acts),
# cfg = pacing/adherence (lower = slower, more deliberate). tempo/pitch = subtle post-shaping (rubberband, formants preserved):
# faster when urgent, slower + lower for secrets and sad moments. pitch in semitones.
MOODS = {
    "conversational": dict(ex=.55, cfg=.5, tempo=1.0, pitch=0),      # the narrator's baseline: a real person telling you a story
    "hook":           dict(ex=.7, cfg=.5, tempo=1.04, pitch=0),      # first line: grab attention in 2-3 s
    "reveal":         dict(ex=.62, cfg=.35, tempo=.96, pitch=-.5),   # shocking reveal / twist / disturbing secret: lower, deliberate
    "horror":         dict(ex=.6, cfg=.3, tempo=.95, pitch=-.6),     # eerie, controlled fear, gradual tension
    "mystery":        dict(ex=.6, cfg=.4, tempo=.98, pitch=-.2),     # curious, investigative, increasingly suspenseful
    "thriller":       dict(ex=.75, cfg=.55, tempo=1.07, pitch=0),    # urgent, intense, faster at high stakes
    "emotional":      dict(ex=.55, cfg=.4, tempo=.97, pitch=0),      # warm, sincere, vulnerable
    "comedy":         dict(ex=.7, cfg=.5, tempo=1.03, pitch=.3),     # playful, lively, comic timing
    "adventure":      dict(ex=.75, cfg=.5, tempo=1.04, pitch=.2),    # excited, confident, anticipation
    "tragedy":        dict(ex=.45, cfg=.35, tempo=.94, pitch=-.4),   # soft, reflective, restrained
    # legacy names (batch 1/2 scripts)
    "neutral":  dict(ex=.5, cfg=.5, tempo=1.0, pitch=0), "calm": dict(ex=.4, cfg=.5, tempo=.98, pitch=0),
    "suspense": dict(ex=.65, cfg=.3, tempo=.97, pitch=-.3), "excited": dict(ex=.75, cfg=.5, tempo=1.05, pitch=0),
    "sad":      dict(ex=.45, cfg=.35, tempo=.95, pitch=-.3), "playful": dict(ex=.7, cfg=.45, tempo=1.02, pitch=.2)}
DARK = re.compile(r"\b(died|dead|death|deaths|killed|kill|bodies|body|blood|corpse|missing|vanished|disappeared|scream\w*|never (?:seen|found|came back))\b", re.I)
URGENT_GENRES = {"thriller", "horror", "adventure"}


def split_sentences(text: str) -> list[str]:
    return [x for x in re.split(r"(?<=[.!?…])\s+(?=[A-Z0-9\"'])", text.strip()) if x.strip()]


def infer_mood(sentence: str, default: str) -> str:
    """Single-sentence fallback (no context). Prefer direct() which also uses story position."""
    t = sentence.strip()
    if t.endswith(("...", "…")): return "suspense" if default in ("neutral", "calm", "suspense", "excited", "sad", "playful") else "mystery"
    if t.endswith("!"): return "excited"
    return default


def direct(segments: list[dict], genre: str) -> dict:
    """Narrative director: a mood for every sentence from genre + story position + the text itself.
    Explicit segment 'mood' always wins. Returns {(seg_id, idx): mood}."""
    flat = [(s, i, st) for s in segments for i, st in enumerate(split_sentences(s["text"]))]
    out, prev = {}, ""
    for n, (s, i, st) in enumerate(flat):
        t = st.strip(); last = n == len(flat) - 1
        if s.get("mood"): m = s["mood"]
        elif n == 0: m = "hook"
        elif last or prev.endswith(("...", "…")):  # payoff after a suspense beat, and the closing twist
            m = "comedy" if genre in ("comedy", "playful") and not DARK.search(t) else "reveal"
        elif DARK.search(t): m = "horror" if genre in ("horror", "mystery", "suspense", "thriller") else "tragedy"
        elif t.endswith("!"): m = genre if genre in URGENT_GENRES | {"comedy"} else "excited"
        elif t.endswith("?"): m = "mystery" if genre not in ("comedy", "playful") else genre
        else: m = genre
        out[(s["id"], i)] = m if m in MOODS else "conversational"; prev = t
    return out


def shape(src: Path, mood: str) -> Path:
    """Apply the mood's tempo/pitch (rubberband, formants preserved). Cached next to the source."""
    p = MOODS[mood]
    if p["tempo"] == 1.0 and p["pitch"] == 0: return src
    from .env import run, tool
    dst = src.with_name(f"{src.stem}_t{p['tempo']}_p{p['pitch']}.wav")
    if not dst.exists():
        r = run([tool("ffmpeg") or "ffmpeg", "-v", "error", "-y", "-i", str(src), "-af",
                 f"rubberband=tempo={p['tempo']}:pitch={2 ** (p['pitch'] / 12):.5f}:formant=preserved:transients=smooth", str(dst)], timeout=120)
        if r.returncode: return src  # shaping is cosmetic; never fail narration over it
    return dst


def trim_energy(x: np.ndarray, sr: int, floor_db: float = -40, rel_db: float = 35) -> np.ndarray:
    """Trim leading/trailing silence AND low-level generation artifacts (frames far below the speech peak)."""
    if not len(x): return x
    hop = int(.02 * sr); n = len(x) // hop
    if n < 2: return x
    rms = np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12); db = 20 * np.log10(rms)
    thr = max(floor_db, db.max() - rel_db); on = np.where(db > thr)[0]
    if not len(on): return x
    a, b = max(0, (on[0] - 2) * hop), min(len(x), (on[-1] + 3) * hop)
    y = x[a:b].copy(); f = min(len(y) // 4, int(.015 * sr)); y[-f:] *= np.linspace(1, 0, f) if f else 1
    return y


def _read(f):
    import soundfile as sf
    x, sr = sf.read(str(f), dtype="float32")
    return (x.mean(axis=1) if x.ndim > 1 else x), sr


def _resample(x, sr, to):
    if sr == to: return x
    n = int(len(x) * to / sr); return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)


def chatterbox_batch(items: list[dict], ref: str, timeout: float = 7200) -> None:
    """Run the Chatterbox worker once for all items (model loads once). Raises VoiceError on failure."""
    import subprocess, tempfile
    from .env import ROOT
    py = ROOT / ".venv-tts" / "Scripts" / "python.exe"
    if not py.exists(): py = ROOT / ".venv-tts" / "bin" / "python"
    if not py.exists(): raise VoiceError("Chatterbox environment .venv-tts missing (see docs/SETUP.md)")
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
        json.dump({"ref": ref, "items": items}, fh); job = fh.name
    r = subprocess.run([str(py), str(ROOT / "studio" / "tts_chatterbox_worker.py"), job], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    if r.returncode: raise VoiceError("chatterbox worker failed: " + r.stderr[-800:])


def synth_sentences(provider, text, voice, speed, lang, gap):
    sents = split_sentences(text)
    parts, sr = [], None
    for i, st in enumerate(sents):
        syn = provider.synthesize(st, voice, speed, lang); sr = syn.sr; parts.append(trim(syn.samples, sr))
        if i < len(sents) - 1: parts.append(np.zeros(int(sentence_gap(st, gap) * sr), np.float32))
    return np.concatenate(parts), sr


def _expressive_sentences(segments, voice_cfg, cache: Path) -> dict:
    """Chatterbox path: returns {(seg_id, idx): wav_path}. Verifies each sentence with ASR; retries once with a new seed,
    then falls back to Kokoro for that sentence (recorded in the report)."""
    from .align import _model, norm_tokens, wer
    from .env import ROOT
    ref = str((ROOT / voice_cfg["ref"]) if not Path(voice_cfg["ref"]).is_absolute() else voice_cfg["ref"])
    genre = voice_cfg.get("default_mood", "conversational"); moods = direct(segments, genre); plan, todo = {}, []
    for s in segments:
        for i, st in enumerate(split_sentences(s["text"])):
            mood = moods[(s["id"], i)]; ex, cfg = MOODS[mood]["ex"], MOODS[mood]["cfg"]
            key = hashlib.sha256(json.dumps([st, ref, ex, cfg, "cb-v1"]).encode()).hexdigest()[:16]
            f = cache / "sent" / f"{key}.wav"; plan[(s["id"], i)] = {"text": st, "mood": mood, "file": f, "exaggeration": ex, "cfg": cfg}
            if not f.exists(): todo.append({"text": st, "exaggeration": ex, "cfg": cfg, "seed": 1, "out": str(f)})
    (cache / "sent").mkdir(parents=True, exist_ok=True)
    report = {"provider": "chatterbox", "sentences": len(plan), "synthesized": len(todo), "retried": 0, "kokoro_fallback": []}
    if todo: chatterbox_batch(todo, ref)
    bad = []
    for k, p in plan.items():
        if not p["file"].exists(): bad.append(k); continue
        segs, _ = _model().transcribe(str(p["file"]), language="en"); hyp = " ".join(x.text for x in segs)
        if wer(norm_tokens(p["text"]), norm_tokens(hyp)) > .25: bad.append(k)
    if bad:
        report["retried"] = len(bad)
        chatterbox_batch([{"text": plan[k]["text"], "exaggeration": plan[k]["exaggeration"], "cfg": plan[k]["cfg"], "seed": 7, "out": str(plan[k]["file"])} for k in bad], ref)
        for k in bad:
            segs, _ = _model().transcribe(str(plan[k]["file"]), language="en"); hyp = " ".join(x.text for x in segs)
            if wer(norm_tokens(plan[k]["text"]), norm_tokens(hyp)) > .25:
                kv = KokoroVoice().synthesize(plan[k]["text"], voice_cfg.get("fallback_id", "am_michael"), 1.0, voice_cfg.get("lang", "en-us"))
                write_wav(plan[k]["file"], trim(kv.samples, kv.sr), kv.sr); report["kokoro_fallback"].append(plan[k]["text"])
    report["genre"] = genre
    for p in plan.values(): p["shaped"] = shape(p["file"], p["mood"])
    return {"plan": plan, "report": report}


def narrate(segments: list[dict], voice_cfg: dict, out_dir: Path, provider: VoiceProvider | None = None, lead: float = .35, tail: float = .8) -> dict:
    """Synthesize each segment (cached by content hash), concatenate with script pauses.
    Returns timing dict: {total, sr, segments:[{id,text,start,end,audio,sha}]}. Writes audio/vo.wav.
    voice_cfg.provider: 'kokoro' (fast) or 'chatterbox' (expressive, situation-aware moods; Kokoro fallback)."""
    cache = out_dir / "build" / "tts_cache"; cache.mkdir(parents=True, exist_ok=True)
    voice, speed, lang = voice_cfg.get("id", "am_michael"), float(voice_cfg.get("speed", 1.0)), voice_cfg.get("lang", "en-us")
    sp_gap = float(voice_cfg.get("sentence_pause", .22)); prov = voice_cfg.get("provider", "kokoro")
    expressive = None
    if prov == "chatterbox":
        try: expressive = _expressive_sentences(segments, voice_cfg, cache)
        except VoiceError as e:
            print(f"[voice] chatterbox unavailable ({e}); falling back to kokoro", flush=True); prov = "kokoro"
    parts, segs, t, sr = [], [], lead, 24000 if expressive else None
    for s in segments:
        sspeed = float(s.get("speed") or speed)
        if expressive:
            sents = split_sentences(s["text"]); chunks = []
            for i, st in enumerate(sents):
                x, r0 = _read(expressive["plan"][(s["id"], i)]["shaped"]); chunks.append(trim_energy(_resample(x, r0, sr), sr))
                if i < len(sents) - 1: chunks.append(np.zeros(int(sentence_gap(st, sp_gap, expressive["plan"][(s["id"], i + 1)]["mood"]) * sr), np.float32))
            x = np.concatenate(chunks); key = hashlib.sha256(x.tobytes()).hexdigest()[:16]; f = cache / f"{s['id']}_{key}.wav"
            if not f.exists(): write_wav(f, x, sr)
            sr0 = sr
        else:
            key = hashlib.sha256(json.dumps([s["text"], voice, sspeed, lang, sp_gap, KokoroVoice.MODEL, "sent-v1"], ensure_ascii=False).encode()).hexdigest()[:16]
            f = cache / f"{s['id']}_{key}.wav"
            if f.exists(): x, sr0 = _read(f)
            else:
                provider = provider or KokoroVoice()
                x, sr0 = synth_sentences(provider, s["text"], voice, sspeed, lang, sp_gap); write_wav(f, x, sr0)
        if sr and sr0 != sr: raise VoiceError("sample-rate mismatch between segments")
        sr = sr0; d = len(x) / sr
        segs.append({"id": s["id"], "text": s["text"], "start": round(t, 3), "end": round(t + d, 3), "audio": str(f.relative_to(out_dir)), "sha": key})
        parts.append((t, x)); t += d + float(s.get("pause", .3))
    total = t - float(segments[-1].get("pause", .3)) + tail
    buf = np.zeros(int(total * sr) + 1, dtype=np.float32)
    for st, x in parts:
        i = int(round(st * sr)); buf[i:i + len(x)] += x
    write_wav(out_dir / "audio" / "vo.wav", buf, sr)
    timing = {"total": round(total, 3), "sr": sr, "voice": voice_cfg.get("ref", voice) if expressive else voice, "speed": speed, "fx": voice_cfg.get("fx", "none"),
              "provider": prov, "model": "chatterbox (Resemble AI, MIT; Perth watermark kept)" if expressive else KokoroVoice.MODEL, "segments": segs,
              **({"expressive": expressive["report"], "moods": {f"{k[0]}.{k[1]}": v["mood"] for k, v in expressive["plan"].items()}} if expressive else {})}
    (out_dir / "build").mkdir(exist_ok=True)
    (out_dir / "build" / "segments.json").write_text(json.dumps(timing, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    return timing
