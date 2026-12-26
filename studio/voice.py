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


def sentence_gap(sentence: str, base: float, next_mood: str | None = None, reveal: float = .2) -> float:
    """Breath after a sentence: trailing '...' = suspense beat, '?' = let it land, one/two-word line = dramatic,
    plus a micro-pause before a reveal / twist. Capped so pauses never drag (docs/VOICE_DIRECTION.md)."""
    t = sentence.strip(); g = base
    if t.endswith(("...", "…")): g += .38
    elif t.endswith("?"): g += .18
    elif len(t.split()) <= 2: g += .25
    if next_mood == "reveal": g += reveal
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
    "whisper":        dict(ex=.35, cfg=.4, tempo=.9, pitch=-.3),     # explicit segment mood only: calm take, then whisperize() (D-025)
    # legacy names (batch 1/2 scripts)
    "neutral":  dict(ex=.5, cfg=.5, tempo=1.0, pitch=0), "calm": dict(ex=.4, cfg=.5, tempo=.98, pitch=0),
    "suspense": dict(ex=.65, cfg=.3, tempo=.97, pitch=-.3), "excited": dict(ex=.75, cfg=.5, tempo=1.05, pitch=0),
    "sad":      dict(ex=.45, cfg=.35, tempo=.95, pitch=-.3), "playful": dict(ex=.7, cfg=.45, tempo=1.02, pitch=.2)}
DARK = re.compile(r"\b(died|dead|death|deaths|killed|kill|bodies|body|blood|corpse|missing|vanished|disappeared|scream\w*|never (?:seen|found|came back))\b", re.I)
DARK_HI = re.compile(r"(मौत|मर गय|मरी हुई|मरा हुआ|लाश|खून|ख़ून|गायब|ग़ायब|चीख|कत्ल|क़त्ल|हत्या|भूत|आत्मा|कभी नहीं लौट)")
URGENT_GENRES = {"thriller", "horror", "adventure"}


def split_sentences(text: str) -> list[str]:
    return [x for x in re.split(r"(?<=[.!?…।])\s+(?=[A-Z0-9\"'ऀ-ॿ])", text.strip()) if x.strip()]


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
        elif DARK.search(t) or DARK_HI.search(t): m = "horror" if genre in ("horror", "mystery", "suspense", "thriller") else "tragedy"
        elif t.endswith("!"): m = genre if genre in URGENT_GENRES | {"comedy"} else "excited"
        elif t.endswith("?"): m = "mystery" if genre not in ("comedy", "playful") else genre
        else: m = genre
        out[(s["id"], i)] = m if m in MOODS else "conversational"; prev = t
    return out


def shape(src: Path, tempo: float, pitch: float) -> Path:
    """Apply tempo/pitch (rubberband, formants preserved). Cached next to the source (legacy file names kept)."""
    tempo, pitch = round(float(tempo), 3), round(float(pitch), 2)
    if tempo == 1.0 and pitch == 0: return src
    from .env import run, tool
    dst = src.with_name(f"{src.stem}_t{tempo:g}_p{pitch:g}.wav")
    if not dst.exists():
        r = run([tool("ffmpeg") or "ffmpeg", "-v", "error", "-y", "-i", str(src), "-af",
                 f"rubberband=tempo={tempo}:pitch={2 ** (pitch / 12):.5f}:formant=preserved:transients=smooth", str(dst)], timeout=120)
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


def whisperize(x: np.ndarray, sr: int, lifter: int = 34, seed: int = 1) -> np.ndarray:
    """Whisper the narrator's own voice (D-025): keep the cepstrally smoothed spectral envelope (words + timbre),
    replace the excitation with noise (no pitch), cut the lows, lift the highs a little. Loudness-matched to the input
    (x .8) so ducking and audio QA treat it as speech. Pure numpy, deterministic per seed."""
    n, hop = 512, 128; w = np.hanning(n).astype(np.float32); pad = np.pad(x.astype(np.float32), (n, n))
    idx = np.arange(0, len(pad) - n, hop)[:, None] + np.arange(n)
    S = np.fft.rfft(pad[idx] * w, axis=1)
    cep = np.fft.irfft(np.log(np.abs(S) + 1e-7), n, axis=1); cep[:, lifter:n - lifter] = 0
    env = np.exp(np.fft.rfft(cep, axis=1).real)
    ph = np.exp(2j * np.pi * np.random.default_rng(seed).random(env.shape))
    f = np.fft.rfftfreq(n, 1 / sr); tone = np.clip(f / 300, 0, 1) ** 2 * np.clip(f / 1000, 1, 6) ** .35
    Y = np.fft.irfft(env * ph * tone, n, axis=1) * w
    y = np.zeros(len(pad), np.float32); norm = np.zeros(len(pad), np.float32)
    for k, i in enumerate(idx[:, 0]): y[i:i + n] += Y[k]; norm[i:i + n] += w ** 2
    y = (y / np.maximum(norm, 1e-3))[n:n + len(x)]
    gate = np.convolve(np.abs(x), np.ones(240) / 240, "same"); y *= np.clip(gate / (gate.max() * .02 + 1e-9), 0, 1)
    return (y * np.sqrt(np.mean(x ** 2)) / (np.sqrt(np.mean(y ** 2)) + 1e-9) * .8).astype(np.float32)


def whisper_take(src: Path, text: str, out: Path, seeds=(1, 7, 21), lang: str = "en") -> float | None:
    """Whisperize src into out and verify it with ASR (WER <= .25, or <= .5 for lines of 4 words or fewer), retrying with
    new noise seeds. Returns the WER of the accepted take, or None (out not written: caller keeps the normal voice)."""
    from .align import _model, error_rate, norm_tokens
    x, sr = _read(src); limit = .5 if len(norm_tokens(text, lang)) <= 4 else .25
    for seed in seeds:
        tmp = out.with_name(out.stem + f".s{seed}.wav"); write_wav(tmp, whisperize(x, sr, seed=seed), sr)
        segs, _ = _model(lang).transcribe(str(tmp), language=lang[:2]); w = error_rate(text, " ".join(s.text for s in segs), lang)
        if w <= limit: tmp.replace(out); return round(w, 3)
        tmp.unlink(missing_ok=True)
    return None


def _read(f):
    import soundfile as sf
    x, sr = sf.read(str(f), dtype="float32")
    return (x.mean(axis=1) if x.ndim > 1 else x), sr


def _resample(x, sr, to):
    if sr == to: return x
    n = int(len(x) * to / sr); return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)


def chatterbox_batch(items: list[dict], ref: str, timeout: float = 7200, language: str | None = None) -> None:
    """Run the Chatterbox worker once for all items (model loads once). Raises VoiceError on failure."""
    import subprocess, tempfile
    from .env import ROOT
    py = ROOT / ".venv-tts" / "Scripts" / "python.exe"
    if not py.exists(): py = ROOT / ".venv-tts" / "bin" / "python"
    if not py.exists(): raise VoiceError("Chatterbox environment .venv-tts missing (see docs/SETUP.md)")
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
        json.dump({"ref": ref, "items": items, **({"language": language} if language else {})}, fh, ensure_ascii=False); job = fh.name
    r = subprocess.run([str(py), str(ROOT / "studio" / "tts_chatterbox_worker.py"), job], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    if r.returncode: raise VoiceError("chatterbox worker failed: " + r.stderr[-800:])


def synth_sentences(provider, text, voice, speed, lang, gap):
    sents = split_sentences(text)
    parts, sr = [], None
    for i, st in enumerate(sents):
        syn = provider.synthesize(st, voice, speed, lang); sr = syn.sr; parts.append(trim(syn.samples, sr))
        if i < len(sents) - 1: parts.append(np.zeros(int(sentence_gap(st, gap) * sr), np.float32))
    return np.concatenate(parts), sr


# ------------------------------------------------------------------ category narrator profiles (channels/voice_profiles.json)
_CH = Path(__file__).resolve().parent.parent / "channels"
NUMERIC = re.compile(r"\d|\b(percent|times|million|billion|thousand|hundred|kilomet\w*|faster|slower|bigger|smaller|than)\b", re.I)


def load_profiles() -> dict:
    return json.loads((_CH / "voice_profiles.json").read_text(encoding="utf-8"))


def lexicon() -> dict:
    p = _CH / "pronunciation.json"
    return {k: v for k, v in json.loads(p.read_text(encoding="utf-8")).items() if not k.startswith("_")} if p.exists() else {}


def auto_profile(channel: str | None, fmt: str | None = None) -> str | None:
    m = load_profiles()["auto"]
    if fmt == "what_if": return m.get("*/what_if")
    return m.get(f"{channel}/{fmt}") or m.get(channel or "")


def resolve_voice(voice_cfg: dict, channel: str | None = None, fmt: str | None = None) -> dict:
    """Resolve voice.profile ('auto' -> category profile) and merge its reference, fallback and pause defaults.
    Explicit script keys (e.g. a tuned sentence_pause) win. No profile key = legacy single-narrator behaviour."""
    v = dict(voice_cfg); name = v.get("profile")
    if not name: return v
    if name == "auto": name = auto_profile(channel, fmt)
    if not name: v.pop("profile", None); return v
    p = load_profiles()["profiles"][name]
    v["profile"] = name; v.setdefault("sentence_pause", p["sentence_pause"])
    if p.get("language"): v.setdefault("language", p["language"]); v["lang"] = p.get("kokoro_lang", v.get("lang", "en-us"))   # non-English narrator
    if p.get("ref"): v.update(ref=p["ref"], fallback_id=p["kokoro_fallback"])
    else: v.update(ref=None, fallback_id=p.get("kokoro_voice", v.get("fallback_id", "am_michael")))  # kokoro_rate: Kokoro voice used directly
    return v


def arc_at(arc: list, pos: float) -> float:
    x = max(0.0, min(1.0, pos)) * (len(arc) - 1); i = min(int(x), len(arc) - 2); f = x - i
    return arc[i] * (1 - f) + arc[i + 1] * f


def item_params(mood: str, intensity: float, prof: dict | None, text: str) -> dict:
    """Delivery for one section/sentence. Legacy (no profile): the mood table as before. Profile: profile baseline
    + story-arc intensity + mood offset + content cues, clamped so it never over-acts or sounds processed."""
    M = MOODS[mood]
    if not prof: return {"ex": M["ex"], "cfg": M["cfg"], "tempo": M["tempo"], "pitch": M["pitch"]}
    d = intensity - .5
    ex = prof["exaggeration"] + 2 * d * prof["ex_arc"] + (M["ex"] - .55) * .6
    cfg = prof["cfg"] + (M["cfg"] - .5) * .6
    mt = (prof.get("mood_tempo") or {}).get(mood)   # profile-specific pace per scene type (e.g. hindi_storyteller: suspense slower)
    tempo = prof["tempo"] * (mt if mt else M["tempo"] ** .7) * (1 + 2 * d * prof["tempo_arc"])
    pitch = prof["pitch"] + M["pitch"] * .8 + d * prof["pitch_arc"]
    if prof.get("dark_pitch") and (DARK.search(text) or DARK_HI.search(text)): pitch += prof["dark_pitch"]
    if prof.get("number_emphasis") and NUMERIC.search(text): ex += .04; tempo *= .97   # land numbers and comparisons clearly
    return {"ex": round(min(.8, max(.3, ex)), 2), "cfg": round(min(.7, max(.25, cfg)), 2), "temperature": prof["temperature"],
            "tempo": round(min(1.2, max(.85, tempo)), 3), "pitch": round(min(.6, max(-1.6, pitch)), 1)}


QUOTE = re.compile(r'(["“][^"”]+["”])')


def split_dialogue(sentence: str) -> list[tuple[str, bool]]:
    """Split a sentence into narration / quoted-dialogue parts: 'and said: "Don't worry."' -> [(narr), (dialogue)]."""
    parts = [p.strip() for p in QUOTE.split(sentence) if p.strip()]
    return [(p, bool(QUOTE.fullmatch(p))) for p in parts] or [(sentence, False)]


def plan_items(segments: list[dict], voice_cfg: dict) -> tuple[list[dict], dict | None]:
    """Ordered synthesis items. With a profile and sections enabled, consecutive narration sentences of a segment that share
    a mood become one coherent section (<= 220 chars, <= 3 sentences) so intonation flows across them; quoted dialogue is
    its own item, shaded per speaker (voice.characters / segment.speaker, else the profile's dialogue offset).
    Legacy (no profile): one item per sentence, exactly as before. Each item: {seg, idx: [sentence indices], sents, text,
    tts, mood, dialogue, ex, cfg, temperature?, tempo, pitch}."""
    prof = load_profiles()["profiles"][voice_cfg["profile"]] if voice_cfg.get("profile") else None
    genre = voice_cfg.get("default_mood", "conversational"); moods = direct(segments, genre); lex = lexicon()
    arc = (prof.get("arcs", {}).get(genre) or prof["arc"]) if prof else None
    chars = voice_cfg.get("characters") or {}
    flat = [(s, i, st) for s in segments for i, st in enumerate(split_sentences(s["text"]))]; N = max(1, len(flat) - 1)
    pos = {(s["id"], i): n / N for n, (s, i, _st) in enumerate(flat)}
    items = []; last_key = (flat[-1][0]["id"], flat[-1][1]) if flat else None
    for s in segments:
        sents = split_sentences(s["text"]); cur = None
        for i, st in enumerate(sents):
            m = moods[(s["id"], i)]
            for part, dlg in (split_dialogue(st) if prof else [(st, False)]):
                joinable = (prof and prof.get("sections") and cur and not dlg and not cur["dialogue"] and cur["mood"] == m
                            and len(cur["sents"]) < 3 and len(" ".join(cur["sents"]) + " " + part) <= 220
                            and (s["id"], i) != last_key                                   # the closing line / punchline stands alone
                            and not cur["sents"][-1].rstrip().endswith(("?", "...", "…")))  # keep the beat after a question or "..."
                mw = prof.get("min_words") if prof else None
                if mw and cur and not joinable and not dlg and not cur["dialogue"] and cur["seg"] == s["id"] and len(" ".join(cur["sents"]).split()) < mw:
                    joinable = True   # profile min_words: a too-short fragment is never synthesized alone
                if joinable: cur["idx"].append(i); cur["sents"].append(part)
                else:
                    cur = {"seg": s["id"], "idx": [i], "sents": [part], "mood": m, "dialogue": dlg, "speaker": s.get("speaker") if dlg else None}; items.append(cur)
    for it in items:
        it["text"] = " ".join(it["sents"]); tts = it["text"]
        for w, say in lex.items(): tts = re.sub(rf"\b{re.escape(w)}\b", say, tts)
        it["tts"] = tts
        I = arc_at(arc, sum(pos[(it["seg"], i)] for i in it["idx"]) / len(it["idx"])) if prof else .5
        it["intensity"] = round(I, 2); it.update(item_params(it["mood"], I, prof, it["text"]))
        if prof and it["dialogue"]:  # a character speaking: subtle pitch/emotion change, same narrator identity
            c = chars.get(it["speaker"] or "", {})
            it["pitch"] = round(min(1.8, max(-2.0, it["pitch"] + c.get("pitch", prof.get("dialogue_pitch", .4)))), 1)
            it["ex"] = round(min(.8, max(.3, it["ex"] + c.get("ex", prof.get("dialogue_ex", .05)))), 2)
    return items, prof


def item_gap(it: dict, nxt: dict, base: float, reveal: float) -> float:
    """Silence between two items of the same segment: a short join inside a split sentence (narration -> quote),
    otherwise the sentence breath (sentence_gap)."""
    if nxt["idx"][0] == it["idx"][-1] and not re.search(r"[.!?…][\"”']?$", it["sents"][-1].strip()): return .12
    return sentence_gap(it["sents"][-1], base, nxt["mood"], reveal)


def _key(it: dict, ref: str, prof: dict | None, lang: str | None = None) -> str:
    if not prof: return hashlib.sha256(json.dumps([it["tts"], ref, it["ex"], it["cfg"], "cb-v1"]).encode()).hexdigest()[:16]  # legacy cache key
    if lang and not lang.startswith("en"): return hashlib.sha256(json.dumps([it["tts"], ref, it["ex"], it["cfg"], it["temperature"], lang, "cb-mtl-v1"]).encode()).hexdigest()[:16]
    return hashlib.sha256(json.dumps([it["tts"], ref, it["ex"], it["cfg"], it["temperature"], "cb-v2"]).encode()).hexdigest()[:16]


def _job(it: dict, out: Path, seed: int) -> dict:
    j = {"text": it["tts"], "exaggeration": it["ex"], "cfg": it["cfg"], "seed": seed, "out": str(out)}
    if "temperature" in it: j["temperature"] = it["temperature"]
    return j


def _expressive_sentences(segments, voice_cfg, cache: Path) -> dict:
    """Chatterbox path. Synthesizes sections (or sentences), verifies each with ASR (script proper nouns as vocabulary),
    retries failed ones with fresh seeds, splits a failing section into sentences, and uses Kokoro only as the last resort.
    Only defective items are regenerated; verified audio is cached (.ok marker)."""
    from .align import _model, error_rate, norm_tokens, wer
    from .env import ROOT
    ref = str((ROOT / voice_cfg["ref"]) if not Path(voice_cfg["ref"]).is_absolute() else voice_cfg["ref"])
    items, prof = plan_items(segments, voice_cfg); sent = cache / "sent"; sent.mkdir(parents=True, exist_ok=True)
    lang = voice_cfg.get("language") or "en"; mtl = None if lang.startswith("en") else lang   # mtl = Chatterbox multilingual
    LIM = float((prof or {}).get("asr_max_wer", .25))
    names = sorted({w.strip(".,!?;:\"'") for s in segments for st in split_sentences(s["text"]) for w in st.split()[1:] if re.match(r"[A-Z][a-z]", w.strip("\"'"))})
    prompt = ", ".join(names)[:400] or None
    spw = (prof or {}).get("max_sec_per_word")   # babble guard: a take far longer than its words is rejected whatever ASR says
    def score(f, text):
        if spw:
            x, r0 = _read(f)
            if len(trim_energy(x, r0)) / r0 > len(norm_tokens(text, lang)) * spw + 1.2: return 9.0
        segs, _ = _model(lang).transcribe(str(f), language=lang[:2], initial_prompt=prompt)
        if mtl: return error_rate(text, " ".join(x.text for x in segs), lang)
        return wer(norm_tokens(text, lang), norm_tokens(" ".join(x.text for x in segs), lang))
    report = {"provider": "chatterbox", "profile": voice_cfg.get("profile"), "sentences": sum(len(it["idx"]) for it in items), "items": len(items),
              "synthesized": 0, "retried": 0, "split_sections": 0, "kokoro_fallback": [], "accepted_short": []}

    def run_items(group: list[dict]) -> list[dict]:
        """Synthesize missing, verify, retry. Returns items that still fail (not yet resolved)."""
        for it in group: it["file"] = sent / f"{_key(it, ref, prof, mtl)}.wav"
        todo = [it for it in group if not it["file"].exists()]
        if todo: chatterbox_batch([_job(it, it["file"], 1) for it in todo], ref, language=mtl); report["synthesized"] += len(todo)
        bad = []
        for it in group:
            f = it["file"]; ok, kk = f.with_suffix(".ok"), f.with_suffix(".kokoro")
            if f.exists() and ok.exists() and not kk.exists(): continue
            if f.exists() and not kk.exists() and score(f, it["text"]) <= LIM: ok.write_text("1"); continue
            bad.append(it)
        if not bad: return []
        report["retried"] += len(bad); best = {}
        for seed in (7, 21):
            todo2 = [it for it in bad if best.get(id(it), (9, None))[0] > LIM]
            if not todo2: break
            outs = {id(it): it["file"].with_name(it["file"].stem + f".s{seed}.wav") for it in todo2}
            chatterbox_batch([_job(it, outs[id(it)], seed) for it in todo2], ref, language=mtl)
            for it in todo2:
                o = outs[id(it)]
                if o.exists() and (w := score(o, it["text"])) < best.get(id(it), (9, None))[0]: best[id(it)] = (w, o)
        failed = []
        for it in bad:
            w, take = best.get(id(it), (9, None)); short = len(norm_tokens(it["text"], lang)) <= 4
            if take is not None and (w <= LIM or (short and w <= .5)):
                it["file"].write_bytes(take.read_bytes()); it["file"].with_suffix(".kokoro").unlink(missing_ok=True); it["file"].with_suffix(".ok").write_text("1")
                if w > LIM: report["accepted_short"].append(f"{it['text']} (ASR WER {w})")
            else: failed.append(it)
        for tmp in sent.glob("*.s*.wav"): tmp.unlink(missing_ok=True)
        return failed

    failed = run_items(items)
    # a failing multi-sentence section is regenerated sentence by sentence (only that section)
    multi = [it for it in failed if len(it["idx"]) > 1]
    for it in multi:
        report["split_sections"] += 1; k = items.index(it); parts = []
        for i, st in zip(it["idx"], it["sents"]):
            p = {**{x: it[x] for x in ("seg", "mood", "intensity", "dialogue", "speaker")}, "idx": [i], "sents": [st], "text": st, "tts": st}
            for w, say in lexicon().items(): p["tts"] = re.sub(rf"\b{re.escape(w)}\b", say, p["tts"])
            p.update(item_params(p["mood"], p["intensity"], prof, st)); parts.append(p)
        items[k:k + 1] = parts
    failed = [it for it in failed if len(it["idx"]) == 1] + (run_items([p for it in multi for p in items if p["seg"] == it["seg"] and p["idx"][0] in it["idx"]]) if multi else [])
    for it in failed:  # last resort: Kokoro (a different voice), always reported for a listen
        kv = KokoroVoice().synthesize(it["text"], voice_cfg.get("fallback_id", "am_michael"), 1.0, voice_cfg.get("lang", "en-us"))
        write_wav(it["file"], trim(kv.samples, kv.sr), kv.sr); it["file"].with_suffix(".kokoro").write_text("1"); report["kokoro_fallback"].append(it["text"])
    report["genre"] = voice_cfg.get("default_mood", "conversational")
    for it in items: it["shaped"] = shape(it["file"], it["tempo"], it["pitch"])
    # pace: bring the speaking rate into the profile's words-per-minute window (one global tempo correction, re-shaping only)
    if prof:
        sp = float(voice_cfg.get("sentence_pause", prof["sentence_pause"]))
        def rate():
            secs = 0.0
            for j, it in enumerate(items):
                x, r0 = _read(it["shaped"]); secs += len(trim_energy(x, r0)) / r0
                if j + 1 < len(items) and items[j + 1]["seg"] == it["seg"]: secs += item_gap(it, items[j + 1], sp, prof["reveal_gap"])
            return wpm_of(sum(len(norm_tokens(s["text"], lang)) for s in segments), secs)
        raw = rate(); lo, hi = prof["wpm"]; scale = 1.0
        if not lo <= raw <= hi:
            scale = round(min(1.15, max(.78, ((lo + hi) / 2) / raw)), 3)  # absolute item tempo still clamped .8-1.25 below
            for it in items: it["tempo"] = round(min(1.25, max(.8, it["tempo"] * scale)), 3); it["shaped"] = shape(it["file"], it["tempo"], it["pitch"])
        report["pace"] = {"wpm_target": [lo, hi], "wpm_raw": raw, "tempo_scale": scale, "wpm": rate()}
    report["whisper"], report["whisper_fallback"] = [], []
    for it in items:
        if it["mood"] != "whisper": continue
        wf = Path(it["shaped"]).with_suffix(".wh.wav")
        if wf.exists() or whisper_take(Path(it["shaped"]), it["text"], wf, lang=lang) is not None: it["shaped"] = wf; report["whisper"].append(it["text"])
        else: report["whisper_fallback"].append(it["text"])
    return {"items": items, "report": report, "profile": prof}


def wpm_of(words: int, secs: float) -> float:
    return round(words / secs * 60, 1) if secs > 0 else 0.0


def _narrate_kokoro_rate(segments: list[dict], voice_cfg: dict, prof: dict, out_dir: Path, lead: float, tail: float) -> dict:
    """Roblox 'In this town' voice: Kokoro (e.g. am_adam) generated slightly slow, then accelerated by `accel` with the pitch
    rising naturally (asetrate, no pitch preservation): youthful, fast, crisp. Scene adaptation = per-mood Kokoro speed
    and pause shaping; the same narrator voices dialogue. Cached per segment."""
    from .env import run, tool
    from .align import norm_tokens
    cache = out_dir / "build" / "tts_cache" / "krate"; cache.mkdir(parents=True, exist_ok=True)
    genre = voice_cfg.get("default_mood", "conversational"); moods = direct(segments, genre); lex = lexicon()
    sp = float(voice_cfg.get("sentence_pause", prof["sentence_pause"])); accel = float(prof["accel"]); resid = float(prof.get("residual_pitch", 0))
    voice, sr, k = prof["kokoro_voice"], 24000, None
    parts, segs, t, synthesized = [], [], lead, 0; whispered, whisper_fallback = [], []
    clamp_pause = lambda s: float(s.get("pause", .3)) if s.get("beat") else min(max(float(s.get("pause", .3)), prof.get("pause_floor", 0)), prof.get("pause_cap", 9))  # "beat": deliberate suspense pause, uncapped (batch 4)
    for s in segments:
        sents = split_sentences(s["text"])
        spec = [(st, round(prof["kokoro_speed"] * prof.get("mood_speed", {}).get(moods[(s["id"], i)], 1.0) * float(s.get("speed") or 1.0), 3)) for i, st in enumerate(sents)]  # segment "speed" = per-line pacing override
        gaps = [round(sentence_gap(st, sp, moods.get((s["id"], i + 1)), prof["reveal_gap"]), 3) for i, st in enumerate(sents[:-1])]
        key = hashlib.sha256(json.dumps([spec, gaps, voice, accel, resid, lex, KokoroVoice.MODEL, "krate-v1"], ensure_ascii=False).encode()).hexdigest()[:16]
        f = cache / f"{s['id']}_{key}.wav"
        if not f.exists():
            k = k or KokoroVoice(); chunks, sr0 = [], 24000
            for j, (st, spd) in enumerate(spec):
                tts = st
                for w, say in lex.items(): tts = re.sub(rf"\b{re.escape(w)}\b", say, tts)
                syn = k.synthesize(tts, voice, spd, voice_cfg.get("lang", "en-us")); sr0 = syn.sr; chunks.append(trim(syn.samples, sr0))
                if j < len(gaps): chunks.append(np.zeros(int(gaps[j] * sr0), np.float32))
            raw = f.with_name(f.stem + ".raw.wav"); write_wav(raw, np.concatenate(chunks), sr0)
            af = f"asetrate={round(sr0 * accel)},aresample={sr}"                                  # faster AND higher, like playback speed-up
            if resid: af += f",rubberband=pitch={2 ** (resid / 12):.5f}:formant=shifted:pitchq=quality"
            r = run([tool("ffmpeg") or "ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", af, "-ac", "1", str(f)], timeout=300); raw.unlink(missing_ok=True)
            if r.returncode: raise VoiceError("kokoro_rate acceleration failed: " + r.stderr[-400:])
            synthesized += 1
        if all(moods[(s["id"], i)] == "whisper" for i in range(len(sents))):  # whisper = a whole segment (generator puts it on its own line)
            wf = f.with_suffix(".wh.wav")
            if wf.exists() or whisper_take(f, s["text"], wf) is not None: f = wf; whispered.append(s["id"])
            else: whisper_fallback.append(s["text"])
        x, r0 = _read(f); x = _resample(x, r0, sr); d = len(x) / sr
        segs.append({"id": s["id"], "text": s["text"], "start": round(t, 3), "end": round(t + d, 3), "audio": str(f.relative_to(out_dir)), "sha": key})
        parts.append((t, x)); t += d + clamp_pause(s)
    total = t - clamp_pause(segments[-1]) + tail
    buf = np.zeros(int(total * sr) + 1, dtype=np.float32)
    for st, x in parts:
        i = int(round(st * sr)); buf[i:i + len(x)] += x
    write_wav(out_dir / "audio" / "vo.wav", buf, sr)
    from .voice_analysis import clipping, long_silences, f0_median, centroid
    spans = [(g["start"], g["end"]) for g in segs]; words = sum(len(norm_tokens(s["text"])) for s in segments)
    speech_wpm = wpm_of(words, sum(e - a for a, e in spans))
    metrics = {"clipped_samples": clipping(buf), "long_silences_in_speech": long_silences(buf, sr, spans), "f0_median_hz": f0_median(buf, sr), "centroid_hz": centroid(buf, sr), "wpm_speech": speech_wpm}
    report = {"provider": "kokoro_rate", "profile": voice_cfg.get("profile"), "voice": voice, "accel": accel, "kokoro_speed": prof["kokoro_speed"], "synthesized": synthesized,
              "retried": 0, "kokoro_fallback": [], "accepted_short": [], "pace": {"wpm_target": prof["wpm"], "wpm": speech_wpm}, "f0_target": prof.get("f0"), "genre": genre,
              "whisper": whispered, "whisper_fallback": whisper_fallback}
    timing = {"total": round(total, 3), "sr": sr, "voice": voice, "speed": prof["kokoro_speed"], "fx": voice_cfg.get("fx", "none"), "provider": "kokoro_rate", "profile": voice_cfg.get("profile"),
              "model": f"{KokoroVoice.MODEL} {voice}, accelerated x{accel} (pitch rises naturally)", "segments": segs, "voice_metrics": metrics, "expressive": report,
              "moods": {f"{sid}.{i}": m for (sid, i), m in moods.items()}}
    (out_dir / "build").mkdir(exist_ok=True)
    (out_dir / "build" / "segments.json").write_text(json.dumps(timing, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    return timing


def narrate(segments: list[dict], voice_cfg: dict, out_dir: Path, provider: VoiceProvider | None = None, lead: float = .35, tail: float = .8) -> dict:
    """Synthesize each segment (cached by content hash), concatenate with script pauses.
    Returns timing dict: {total, sr, segments:[{id,text,start,end,audio,sha}]}. Writes audio/vo.wav.
    voice_cfg.provider: 'kokoro' (fast) or 'chatterbox' (expressive; category profile via voice_cfg.profile, see resolve_voice)."""
    kp = load_profiles()["profiles"].get(voice_cfg.get("profile") or "", {})
    if kp.get("engine") == "kokoro_rate": return _narrate_kokoro_rate(segments, voice_cfg, kp, out_dir, lead, tail)
    cache = out_dir / "build" / "tts_cache"; cache.mkdir(parents=True, exist_ok=True)
    voice, speed, lang = voice_cfg.get("id", "am_michael"), float(voice_cfg.get("speed", 1.0)), voice_cfg.get("lang", "en-us")
    sp_gap = float(voice_cfg.get("sentence_pause", .22)); prov = voice_cfg.get("provider", "kokoro")
    expressive = None
    if prov == "chatterbox":
        try: expressive = _expressive_sentences(segments, voice_cfg, cache)
        except VoiceError as e:
            print(f"[voice] chatterbox unavailable ({e}); falling back to kokoro", flush=True); prov = "kokoro"
    prof = expressive["profile"] if expressive else None
    reveal = prof["reveal_gap"] if prof else .2; floor = prof["pause_floor"] if prof else 0.0
    parts, segs, t, sr = [], [], lead, 24000 if expressive else None
    for s in segments:
        sspeed = float(s.get("speed") or speed)
        if expressive:
            its = [it for it in expressive["items"] if it["seg"] == s["id"]]; chunks = []
            for j, it in enumerate(its):
                x, r0 = _read(it["shaped"]); chunks.append(trim_energy(_resample(x, r0, sr), sr))
                if j < len(its) - 1: chunks.append(np.zeros(int(item_gap(it, its[j + 1], sp_gap, reveal) * sr), np.float32))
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
        parts.append((t, x)); t += d + max(float(s.get("pause", .3)), floor)
    total = t - max(float(segments[-1].get("pause", .3)), floor) + tail
    buf = np.zeros(int(total * sr) + 1, dtype=np.float32)
    for st, x in parts:
        i = int(round(st * sr)); buf[i:i + len(x)] += x
    write_wav(out_dir / "audio" / "vo.wav", buf, sr)
    from .voice_analysis import clipping, long_silences, f0_median, centroid
    spans = [(g["start"], g["end"]) for g in segs]; words = sum(len(s["text"].split()) for s in segments)
    metrics = {"clipped_samples": clipping(buf), "long_silences_in_speech": long_silences(buf, sr, spans), "f0_median_hz": f0_median(buf, sr), "centroid_hz": centroid(buf, sr),
               "wpm_speech": wpm_of(words, sum(e - a for a, e in spans))}
    timing = {"total": round(total, 3), "sr": sr, "voice": voice_cfg.get("ref", voice) if expressive else voice, "speed": speed, "fx": voice_cfg.get("fx", "none"),
              "provider": prov, "profile": voice_cfg.get("profile"), **({"language": voice_cfg["language"]} if (voice_cfg.get("language") or "en")[:2] != "en" else {}), "model": "chatterbox (Resemble AI, MIT; Perth watermark kept)" if expressive else KokoroVoice.MODEL, "segments": segs, "voice_metrics": metrics,
              **({"expressive": expressive["report"], "moods": {f"{it['seg']}.{it['idx'][0]}": it["mood"] for it in expressive["items"]},
                  "direction": [{k: it[k] for k in ("seg", "idx", "mood", "intensity", "ex", "cfg", "tempo", "pitch")} for it in expressive["items"]]} if expressive else {})}
    (out_dir / "build").mkdir(exist_ok=True)
    (out_dir / "build" / "segments.json").write_text(json.dumps(timing, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    return timing
