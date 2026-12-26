"""Intelligent background audio: category-aware procedural music + scene ambience + soft scene SFX, mixed under the
narration at fixed relative levels, with smooth ducking and a validation report. Everything is generated here from
math (no samples, no paid services, no LLM calls), deterministic per seed, and cached in work/audio_cache/.

Levels are measured against the narration (speech frames only, K-weighted RMS) and applied as targets:
    music       -25 .. -18 dB under narration (follows the story's emotional intensity)
    ambience    -30 .. -24 dB
    scene SFX   -24 .. -15 dB (per event, from the engine's event gain)
Music/ambience rise a little in narration gaps and duck smoothly (look-ahead) before words.

Entry points: design_and_mix(proj, script, seg_t, info, story) -> report dict (writes build/mix.wav, build/audio_qa.json)
              ensure_sfx() -> writes the soft SFX pack into assets/sfx/ if missing.
"""
from __future__ import annotations
import hashlib, json, re, subprocess, wave
from pathlib import Path
import numpy as np

SR = 44100
ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "work" / "audio_cache"
SFX_DIR = ROOT / "assets" / "sfx"
VERSION = "snd-v2"  # v2: notify, buzz, chime (batch 4)

# ----------------------------------------------------------------------------------------- category direction
# music: style per genre (default first); ranges are dB relative to narration during speech.
PROFILES = {
    "roblox_story": {"styles": {"comedy": "playful", "playful": "playful", "horror": "suspense", "mystery": "suspense", "thriller": "suspense",
                                "emotional": "warm", "tragedy": "warm", "*": "playful"},
                     "music_db": (-24, -18), "amb_db": -27, "sfx_db": (-22, -15), "gap_boost": 4.0,
                     "amb_default": ["room"], "auto": {"steps": True, "suspense": ("horror", "mystery", "thriller")}},
    "mystery":      {"styles": {"*": "dark_drone"}, "music_db": (-25, -19), "amb_db": -27, "sfx_db": (-24, -18), "gap_boost": 4.0,
                     "amb_default": ["wind_low", "clock"], "auto": {"suspense": ("*",)}},
    "engineering":  {"styles": {"*": "futuristic"}, "music_db": (-25, -19), "amb_db": -28, "sfx_db": (-24, -17), "gap_boost": 3.5,
                     "amb_default": ["electronic"], "auto": {}},
    "short_history": {"styles": {"*": "cinematic"}, "music_db": (-25, -19), "amb_db": -28, "sfx_db": (-24, -18), "gap_boost": 4.0,
                      "amb_default": ["wind_low"], "auto": {"suspense": ("mystery", "horror", "thriller", "tragedy")}},
    "long_history": {"styles": {"*": "documentary"}, "music_db": (-25, -20), "amb_db": -29, "sfx_db": (-24, -19), "gap_boost": 3.0,
                     "amb_default": ["wind_low"], "auto": {}},
    # Writes / yt_2 storytelling (owner spec references/writes-voice-profile.md §6-8): style follows the story's genre
    # (mystery: dark ambient + subtle piano, suspense/horror: low drones, thriller: controlled pulses, emotional: soft piano +
    # warm pad, sad: minimal piano, happy: light uplifting); music 18-24 dB under the voice, a slight rise in pauses,
    # different music per video (seed from the video id), soft environmental SFX, no loud jumpscares.
    "horror_story": {"styles": {"*": "suspense", "horror": "suspense", "suspense": "suspense", "thriller": "suspense", "mystery": "dark_drone",
                                "emotional": "warm", "tragedy": "dark_drone", "sad": "dark_drone", "comedy": "curious", "playful": "curious",
                                "excited": "curious", "adventure": "curious", "conversational": "dark_drone"},
                     "music_db": (-24, -18), "amb_db": -27, "sfx_db": (-24, -17), "gap_boost": 3.5, "seed_per_video": True,
                     "amb_default": ["wind_low", "clock"], "auto": {"suspense": ("*",)}},
    "what_if":      {"styles": {"*": "curious"}, "music_db": (-24, -18), "amb_db": -28, "sfx_db": (-24, -17), "gap_boost": 4.0,
                     "amb_default": ["air"], "auto": {"suspense": ("*",)}},
}
LEGACY_MOOD_STYLE = {"mystery": "dark_drone", "tense": "suspense", "warm": "warm", "bright": "playful", "epic": "cinematic"}
INTENSITY = {"hook": .55, "conversational": .4, "neutral": .4, "calm": .3, "mystery": .5, "suspense": .6, "horror": .65, "thriller": .8,
             "reveal": .75, "whisper": .55, "emotional": .45, "sad": .35, "comedy": .5, "playful": .5, "adventure": .7, "excited": .7, "tragedy": .35}


def category_of(script: dict) -> str:
    a = (script.get("audio") or {}).get("category")
    if a in PROFILES: return a
    try:
        from .voice import auto_profile
        p = auto_profile(script.get("channel"), script.get("format"))
        if p in PROFILES: return p
    except Exception: pass
    return {"roblox": "roblox_story", "mystery": "mystery", "horror": "horror_story", "engineering": "engineering", "business": "engineering"}.get(script.get("channel"), "short_history")


# ----------------------------------------------------------------------------------------- DSP helpers (numpy only)
def _rng(*key) -> np.random.Generator:
    return np.random.default_rng(int(hashlib.sha256(repr(key).encode()).hexdigest()[:8], 16))


def fft_filter(x: np.ndarray, lo: float | None = None, hi: float | None = None, order: int = 2, tilt: float = 0.0) -> np.ndarray:
    """Zero-phase Butterworth-shaped band filter in the frequency domain; tilt = dB/octave around 1 kHz."""
    n = len(x); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR); f[0] = 1e-3; g = np.ones_like(f)
    if lo: g /= np.sqrt(1 + (lo / f) ** (2 * order))
    if hi: g /= np.sqrt(1 + (f / hi) ** (2 * order))
    if tilt: g *= (f / 1000) ** (tilt / 6.02)
    return np.fft.irfft(X * g, n).astype(np.float32)


def colored_noise(n: int, rng, color: float = 1.0) -> np.ndarray:
    """color 0 white, 1 pink, 2 brown."""
    X = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); f[0] = f[1]
    y = np.fft.irfft(X / f ** (color / 2), n); return (y / (np.std(y) + 1e-12)).astype(np.float32)


def ctrl(points: list[tuple[float, float]], n: int) -> np.ndarray:
    """Piecewise-linear control curve from (time s, value) points, sampled per audio sample."""
    if not points: return np.zeros(n, np.float32)
    t = np.array([p[0] for p in points]); v = np.array([p[1] for p in points])
    return np.interp(np.arange(n) / SR, t, v).astype(np.float32)


def smooth_curve(c: np.ndarray, tau: float) -> np.ndarray:
    """Zero-phase exponential smoothing of a control curve (downsampled for speed)."""
    hop = 441; m = c[::hop].astype(np.float64); a = np.exp(-hop / SR / max(tau, 1e-3))
    y = m.copy()
    for i in range(1, len(y)): y[i] = a * y[i - 1] + (1 - a) * m[i]
    for i in range(len(y) - 2, -1, -1): y[i] = a * y[i + 1] + (1 - a) * y[i]
    return np.interp(np.arange(len(c)), np.arange(len(y)) * hop, y).astype(np.float32)


def kweight(x: np.ndarray) -> np.ndarray:
    """Approximate K-weighting (high-pass ~ 60 Hz + high shelf +4 dB above 2 kHz)."""
    n = len(x); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR); f[0] = 1e-3
    g = 1 / np.sqrt(1 + (60 / f) ** 4) * (1 + .585 / np.sqrt(1 + (2000 / f) ** 4))
    return np.fft.irfft(X * g, n).astype(np.float32)


def frame_db(x: np.ndarray, win: float = .4, hop: float = .1) -> np.ndarray:
    w, h = int(win * SR), int(hop * SR); n = max(1, 1 + (len(x) - w) // h)
    idx = np.arange(n)[:, None] * h + np.arange(w)[None, :]
    idx = np.clip(idx, 0, len(x) - 1)
    return 10 * np.log10(np.mean(x[idx].astype(np.float64) ** 2, axis=1) + 1e-12)


def write_wav(path: Path, x: np.ndarray, sr: int = SR):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def decode(path: Path) -> np.ndarray:
    from .env import tool
    r = subprocess.run([tool("ffmpeg") or "ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True)
    if r.returncode: raise RuntimeError(f"decode failed {path}: {r.stderr[-300:]!r}")
    return np.frombuffer(r.stdout, np.float32).copy()


def mtof(m: float) -> float: return 440.0 * 2 ** ((m - 69) / 12)


# ----------------------------------------------------------------------------------------- instruments
def _t(d): return np.arange(int(d * SR)) / SR


def adsr(n, a, d, s, r):
    e = np.full(n, s, np.float32); na, nd, nr = int(a * SR), int(d * SR), int(r * SR)
    na = min(na, n); e[:na] = np.linspace(0, 1, na)
    nd = min(nd, n - na); e[na:na + nd] = np.linspace(1, s, nd)
    if nr: nr = min(nr, n); e[-nr:] *= np.linspace(1, 0, nr)
    return e


def inst(kind: str, f: float, dur: float, rng) -> np.ndarray:
    t = _t(dur); n = len(t)
    if n == 0: return np.zeros(0, np.float32)
    if kind == "pad":       # detuned soft pad, slow swell
        y = sum(np.sin(2 * np.pi * f * (1 + d) * t + rng.uniform(0, 6.28)) for d in (-.004, 0, .004)) / 3
        y += .18 * np.sin(2 * np.pi * 2 * f * t) + .06 * np.sin(2 * np.pi * 3 * f * t)
        return (y * adsr(n, min(1.6, dur * .4), .5, .85, min(1.8, dur * .45))).astype(np.float32)
    if kind == "strings":   # bowed ensemble: additive saw, rolled-off, gentle vibrato
        vib = 1 + .0025 * np.sin(2 * np.pi * 5.1 * t + rng.uniform(0, 6.28)); ph = 2 * np.pi * f * np.cumsum(vib) / SR
        y = sum(np.sin(k * ph + rng.uniform(0, 6.28)) / k ** 1.6 for k in range(1, 9))
        return (y * .55 * adsr(n, min(1.4, dur * .4), .6, .9, min(1.6, dur * .4))).astype(np.float32)
    if kind == "pluck":     # soft plucked/marimba-ish
        y = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (4 + 3.5 * k)) / k ** 1.3 for k in range(1, 6))
        return (y * adsr(n, .004, .0, 1, .05)).astype(np.float32)
    if kind == "piano":     # felt piano: inharmonic partials, fast high decay
        B = .0004; y = sum(np.sin(2 * np.pi * f * k * np.sqrt(1 + B * k * k) * t + rng.uniform(0, 6.28)) * np.exp(-t * (1.1 + .9 * k)) / k ** 1.1 for k in range(1, 8))
        return (y * adsr(n, .006, .0, 1, min(.4, dur * .3))).astype(np.float32)
    if kind == "bell":
        y = sum(a * np.sin(2 * np.pi * f * p * t) * np.exp(-t * (1.6 + 2.2 * p)) for p, a in ((1, 1), (2.76, .35), (5.4, .15), (8.93, .05)))
        return (y * adsr(n, .003, 0, 1, .1)).astype(np.float32)
    if kind == "arp":       # soft triangle synth with quick decay
        y = sum(((-1) ** ((k - 1) // 2)) * np.sin(2 * np.pi * f * k * t) / k ** 2 for k in (1, 3, 5, 7))
        return (y * np.exp(-t * 7) * adsr(n, .006, 0, 1, .04)).astype(np.float32)
    if kind == "pulse":     # bass-free electronic pulse
        y = np.sin(2 * np.pi * 220 * t * (1 + .5 * np.exp(-t * 60))) * np.exp(-t * 28)
        return (y * .8).astype(np.float32)
    if kind == "musicbox":  # steel comb: bright, slightly inharmonic, quick decay, tiny detune wobble (eerie lullaby)
        y = sum(a * np.sin(2 * np.pi * f * p * (1 + .0015 * np.sin(2 * np.pi * 4.3 * t)) * t) * np.exp(-t * (2.2 + 3 * p)) for p, a in ((1, 1), (3.01, .4), (5.43, .18), (8.1, .06)))
        return (y * adsr(n, .002, 0, 1, .08)).astype(np.float32)
    if kind == "drone":
        y = sum(np.sin(2 * np.pi * f * k * (1 + d) * t) / k for k in (1, 2, 3) for d in (-.002, .002))
        return (y * adsr(n, min(3, dur * .3), .5, .9, min(3, dur * .3)) / 4).astype(np.float32)
    raise ValueError(kind)


def place(out: np.ndarray, x: np.ndarray, t0: float, gain: float = 1.0):
    i = int(t0 * SR)
    if i >= len(out) or i + len(x) <= 0: return
    a = max(0, -i); seg = x[a:a + len(out) - max(i, 0)]; out[max(i, 0):max(i, 0) + len(seg)] += seg * gain


# ----------------------------------------------------------------------------------------- music styles
SCALES = {"major": [0, 2, 4, 5, 7, 9, 11], "minor": [0, 2, 3, 5, 7, 8, 10], "dorian": [0, 2, 3, 5, 7, 9, 10],
          "lydian": [0, 2, 4, 6, 7, 9, 11], "phrygian": [0, 1, 3, 5, 7, 8, 10]}
# root midi, scale, bpm, beats per chord, progressions (scale degrees, 0-based), instruments per layer
STYLES = {
    "playful":     dict(root=60, scale="major", bpm=104, chord_beats=4, progs=[[0, 4, 5, 3], [0, 5, 3, 4], [3, 0, 4, 5], [0, 3, 1, 4]],
                        pad="pad", motif="pluck", rhythm="pluck", top="bell", motif_div=2, dens=(.35, .7), pad_gain=.45),
    "suspense":    dict(root=57, scale="phrygian", bpm=62, chord_beats=8, progs=[[0, 1, 0, 6], [0, 5, 1, 0], [0, 6, 5, 1]],
                        pad="drone", motif="bell", rhythm="pulse", top="strings", motif_div=1, dens=(.12, .35), pad_gain=.7),
    "warm":        dict(root=60, scale="major", bpm=72, chord_beats=8, progs=[[0, 5, 3, 4], [3, 4, 0, 5], [0, 2, 3, 4]],
                        pad="pad", motif="piano", rhythm="piano", top="strings", motif_div=2, dens=(.25, .55), pad_gain=.55),
    "dark_drone":  dict(root=50, scale="minor", bpm=56, chord_beats=8, progs=[[0, 5, 0, 6], [0, 3, 5, 0], [0, 6, 5, 4]],
                        pad="drone", motif="piano", rhythm="pulse", top="strings", motif_div=1, dens=(.1, .3), pad_gain=.75),
    "futuristic":  dict(root=57, scale="dorian", bpm=96, chord_beats=8, progs=[[0, 6, 5, 6], [0, 3, 6, 4], [0, 5, 3, 4]],
                        pad="pad", motif="arp", rhythm="pulse", top="bell", motif_div=4, dens=(.3, .75), pad_gain=.5),
    "cinematic":   dict(root=55, scale="minor", bpm=70, chord_beats=8, progs=[[0, 5, 2, 6], [0, 3, 5, 4], [5, 6, 0, 0], [0, 6, 5, 4]],
                        pad="strings", motif="piano", rhythm="pulse", top="bell", motif_div=2, dens=(.15, .45), pad_gain=.6),
    "documentary": dict(root=60, scale="major", bpm=66, chord_beats=8, progs=[[0, 4, 5, 3], [5, 3, 0, 4], [0, 2, 5, 4], [3, 4, 2, 5]],
                        pad="pad", motif="piano", rhythm="piano", top="strings", motif_div=2, dens=(.2, .45), pad_gain=.5),
    "musicbox":    dict(root=72, scale="minor", bpm=60, chord_beats=8, progs=[[0, 5, 3, 4], [0, 3, 5, 4], [0, 6, 5, 4]],
                        pad="musicbox", motif="musicbox", rhythm="musicbox", top="bell", motif_div=2, dens=(.45, .6), pad_gain=.55),
    "curious":     dict(root=62, scale="lydian", bpm=84, chord_beats=8, progs=[[0, 1, 0, 4], [0, 1, 5, 4], [3, 1, 0, 1]],
                        pad="pad", motif="bell", rhythm="arp", top="strings", motif_div=2, dens=(.2, .55), pad_gain=.55),
}


def _smoothstep(a, b, x): k = np.clip((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)


def compose(style: str, dur: float, intensity: np.ndarray, seed: int = 1) -> np.ndarray:
    """Full-length, non-looping music: sections re-pick progression, voicing and motif; layers enter with intensity."""
    S = STYLES[style]; rng = _rng("music", style, seed); n = int(dur * SR) + SR
    sc = SCALES[S["scale"]]; beat = 60 / S["bpm"]; cl = S["chord_beats"] * beat
    layers = {k: np.zeros(n, np.float32) for k in ("pad", "motif", "rhythm", "top")}
    deg = lambda d, octv=0: S["root"] + 12 * (d // 7 + octv) + sc[d % 7]
    t, k, prog, motif_prev = 0.0, 0, None, 0
    while t < dur + 1:
        if k % 4 == 0:  # new section every 4 chords: fresh progression + voicing (no audible loop)
            prog = S["progs"][rng.integers(len(S["progs"]))]; inv = rng.integers(0, 3); oct_m = rng.choice([0, 0, 1])
        d = prog[k % 4]; chord = [deg(d + i) for i in (0, 2, 4)]
        chord = chord[inv:] + [c + 12 for c in chord[:inv]]
        i_now = float(intensity[min(len(intensity) - 1, int(t * SR))])
        for c in chord: place(layers["pad"], inst(S["pad"], mtof(c - 12), cl + 1.8, rng), t, .33)
        place(layers["pad"], inst(S["pad"], mtof(deg(d, -2) + 12), cl + 1.8, rng), t, .22)  # root (kept above 90 Hz by the HPF)
        # motif: chord-tone random walk on a subdivision grid; density follows intensity
        div = S["motif_div"]; step = beat / div; dens = S["dens"][0] + (S["dens"][1] - S["dens"][0]) * i_now
        for j in range(int(S["chord_beats"] * div)):
            if rng.random() < dens:
                motif_prev = int(np.clip(motif_prev + rng.choice([-2, -1, 0, 1, 1, 2]), -3, 6))
                note = deg(d + motif_prev + 2 * (motif_prev % 2 == 1), 1 + oct_m)
                place(layers["motif"], inst(S["motif"], mtof(note), min(2.2, step * 3), rng), t + j * step + rng.uniform(0, .012), .26 * (.8 + .4 * rng.random()))
        # rhythm: steady soft pulse (quarter or eighth)
        rs = beat / (2 if S["rhythm"] in ("pluck", "arp") else 1)
        for j in range(int(cl / rs)):
            f = mtof(chord[j % 3] if S["rhythm"] != "pulse" else 57)
            place(layers["rhythm"], inst(S["rhythm"], f, min(1.0, rs * 1.5), rng), t + j * rs, .14 * (1 if j % 2 == 0 else .7))
        # top: long high voice / shimmer
        place(layers["top"], inst(S["top"], mtof(chord[-1] + 12), cl + 1.5, rng), t, .12)
        t += cl; k += 1
    I = np.pad(intensity, (0, max(0, n - len(intensity))), mode="edge")[:n]
    out = (layers["pad"] * S["pad_gain"] * (.7 + .3 * I) + layers["motif"] * _smoothstep(.2, .45, I)
           + layers["rhythm"] * _smoothstep(.45, .7, I) + layers["top"] * _smoothstep(.6, .85, I) * .8)
    out = out[:int(dur * SR)]
    out = fft_filter(out, lo=95, hi=7000, order=2)           # no excessive bass, no harsh top
    out = _space(out, rng, .22)
    return out / (np.sqrt(np.mean(out ** 2)) + 1e-9) * .1


def _space(x: np.ndarray, rng, mix: float) -> np.ndarray:
    """Cheap diffuse reverb: FFT convolution with a decaying noise tail."""
    tail = (rng.standard_normal(int(SR * 2.2)) * np.exp(-np.arange(int(SR * 2.2)) / SR * 3.2)).astype(np.float32)
    tail = fft_filter(tail, lo=200, hi=5000); n = len(x) + len(tail)
    wet = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(tail, n), n)[:len(x)]
    wet *= np.sqrt(np.mean(x ** 2)) / (np.sqrt(np.mean(wet ** 2)) + 1e-9)
    return ((1 - mix) * x + mix * wet).astype(np.float32)


# ----------------------------------------------------------------------------------------- ambience beds
def ambience(kind: str, dur: float, seed: int = 1) -> np.ndarray:
    rng = _rng("amb", kind, seed); n = int(dur * SR); T = np.arange(n) / SR
    lfo = lambda per, depth=.3: (1 - depth + depth * np.sin(2 * np.pi * T / per + rng.uniform(0, 6.28))).astype(np.float32)
    if kind == "room":   y = fft_filter(colored_noise(n, rng, 1.6), lo=70, hi=500) * .6
    elif kind == "wind_low": y = fft_filter(colored_noise(n, rng, 1.2), lo=120, hi=900) * lfo(7.3, .45) * lfo(3.1, .2)
    elif kind == "wind": y = fft_filter(colored_noise(n, rng, 1.0), lo=200, hi=2200) * lfo(5.7, .55) * lfo(2.3, .25)
    elif kind == "air":  y = fft_filter(colored_noise(n, rng, .8), lo=500, hi=6000) * lfo(9.0, .35) * .6 + fft_filter(colored_noise(n, rng, 1.5), lo=90, hi=400) * .4
    elif kind == "city":
        y = fft_filter(colored_noise(n, rng, 1.8), lo=70, hi=600) * .7
        for t0 in np.cumsum(rng.uniform(3, 7, int(dur / 3) + 2)):   # distant car passes
            L = rng.uniform(2.5, 4); car = fft_filter(colored_noise(int(L * SR), rng, 1.2), lo=150, hi=1500) * np.hanning(int(L * SR)) * .7
            place(y, car.astype(np.float32), t0 - L / 2)
    elif kind == "park":
        y = fft_filter(colored_noise(n, rng, 1.0), lo=300, hi=3500) * lfo(6, .4) * .35   # leaves / far fountain
        for t0 in np.cumsum(rng.uniform(.8, 3.2, int(dur) + 4)):      # birds: short FM chirps
            f0 = rng.uniform(2400, 4600); L = rng.uniform(.06, .16); tt = _t(L)
            ch = np.sin(2 * np.pi * np.cumsum(f0 * (1 + .25 * np.sin(2 * np.pi * rng.uniform(15, 40) * tt))) / SR) * np.hanning(len(tt))
            for r in range(rng.integers(1, 4)): place(y, (ch * .35).astype(np.float32), t0 + r * L * 1.4)
    elif kind == "water":  y = fft_filter(colored_noise(n, rng, .6), lo=900, hi=7000) * lfo(1.3, .2) * .6
    elif kind == "ocean":  y = fft_filter(colored_noise(n, rng, 1.0), lo=120, hi=2500) * (np.clip(np.sin(2 * np.pi * T / 7.5), 0, 1) ** 2 * .8 + .25)
    elif kind == "rain":
        y = fft_filter(colored_noise(n, rng, .3), lo=1200, hi=9000) * .5
        drops = np.zeros(n, np.float32); idx = rng.integers(0, n, int(dur * 25)); drops[idx] = rng.uniform(.2, .8, len(idx)); y += fft_filter(drops, lo=2000, hi=8000) * 1.5
    elif kind == "storm":
        y = ambience("rain", dur, seed) * 1.1
        for t0 in rng.uniform(2, max(3, dur - 3), max(1, int(dur / 18))):   # rare, distant, soft thunder (no jumpscare)
            L = 4.0; th = fft_filter(colored_noise(int(L * SR), rng, 2.0), lo=60, hi=350) * np.exp(-_t(L) * 1.2) * np.minimum(1, _t(L) / .6)
            place(y, (th * .9).astype(np.float32), t0)
    elif kind == "fire":
        y = fft_filter(colored_noise(n, rng, 1.4), lo=100, hi=900) * .5
        cr = np.zeros(n, np.float32); idx = rng.integers(0, n, int(dur * 9)); cr[idx] = rng.uniform(.3, 1, len(idx)); y += fft_filter(cr, lo=1500, hi=6000) * 2.5
    elif kind == "clock":   # subtle ticking, alternating tick/tock
        y = np.zeros(n, np.float32); click = (np.sin(2 * np.pi * 2900 * _t(.012)) * np.exp(-_t(.012) * 500)).astype(np.float32)
        for i, t0 in enumerate(np.arange(.25, dur, 1.0)): place(y, click * (1 if i % 2 else .7), t0)
        y = fft_filter(y, lo=800, hi=6000) * 1.5
    elif kind == "machine":
        y = sum(np.sin(2 * np.pi * h * T) / (h / 120) for h in (120, 180, 240, 360)).astype(np.float32) * .15 * lfo(4.0, .1)
        y += fft_filter(colored_noise(n, rng, 1.0), lo=300, hi=2500) * .35 * lfo(1.7, .3)
    elif kind == "electronic":
        y = sum(np.sin(2 * np.pi * h * T) / (h / 240) for h in (240, 480, 720)).astype(np.float32) * .07
        y += fft_filter(colored_noise(n, rng, 1.2), lo=400, hi=4000) * .25
        for t0 in np.cumsum(rng.uniform(1.5, 4.5, int(dur / 1.5) + 2)):      # sparse data blips
            f = rng.choice([1760, 2093, 2349, 2637]); place(y, (np.sin(2 * np.pi * f * _t(.05)) * np.exp(-_t(.05) * 80) * .35).astype(np.float32), t0)
    elif kind == "crowd":
        y = fft_filter(colored_noise(n, rng, 1.0), lo=250, hi=1600)
        syl = fft_filter(rng.standard_normal(n).astype(np.float32), hi=6); y *= (.6 + .4 * np.tanh(syl / (np.std(syl) + 1e-9))) * .7
    elif kind == "night":
        y = fft_filter(colored_noise(n, rng, 1.4), lo=90, hi=600) * .35
        for t0 in np.cumsum(rng.uniform(.4, 1.6, int(dur * 1.5) + 4)):        # crickets
            tr = _t(.18); c = np.sin(2 * np.pi * 4300 * tr) * (np.sin(2 * np.pi * 30 * tr) > 0) * np.hanning(len(tr)); place(y, (c * .25).astype(np.float32), t0)
    elif kind == "space":   y = fft_filter(colored_noise(n, rng, 2.0), lo=60, hi=300) * lfo(11, .4) + fft_filter(colored_noise(n, rng, .5), lo=3000, hi=8000) * .05 * lfo(5, .6)
    elif kind == "office":  y = ambience("room", dur, seed) + ambience("machine", dur, seed) * .3
    else: raise ValueError(f"unknown ambience {kind}")
    y = fft_filter(np.asarray(y, np.float32), lo=70)
    return (y / (np.sqrt(np.mean(y ** 2)) + 1e-9) * .1).astype(np.float32)


AMB_KINDS = ["room", "wind_low", "wind", "air", "city", "park", "water", "ocean", "rain", "storm", "fire", "clock", "machine", "electronic", "crowd", "night", "space", "office"]
BLOCKY_SET_AMB = {"plaza": ["park"], "playground": ["park"], "street": ["city"], "living_room": ["room"], "bedroom": ["room"], "classroom": ["room", "crowd"],
                  "office": ["office"], "farm": ["park", "wind"], "clinic": ["room", "machine"], "studio": ["room"]}
KEYWORDS = [(r"\b(rain|raining|downpour)\b", "rain"), (r"\b(storm|thunder|lightning)\b", "storm"), (r"\b(sea|ocean|ship|waves?|harbou?r|coast|sailors?)\b", "ocean"),
            (r"\b(fire|flames?|burn\w*|blaze)\b", "fire"), (r"\b(city|streets?|traffic|downtown)\b", "city"), (r"\b(forest|woods|trees|birds?)\b", "park"),
            (r"\b(factory|engine|machines?|motor|turbine|gears?)\b", "machine"), (r"\b(clock|clocks|midnight|ticking)\b", "clock"),
            (r"\b(space|orbit|satellites?|planets?)\b", "space"), (r"\b(crowds?|townspeople|market|audience)\b", "crowd"), (r"\b(snow|ice|frozen|blizzard|siberia)\b", "wind"),
            (r"\b(desert|sand|dunes)\b", "wind"), (r"\b(night)\b", "night")]


def scene_ambience(script: dict, story: dict, info: dict, prof: dict, dark=None) -> list[tuple[float, float, list[str]]]:
    """[(start, end, [ambience kinds])] per shot/scene, from the set, sky, layers and narration keywords."""
    shots = info.get("shots", []); out = []
    scenes = story.get("scenes") or story.get("shots") or []
    for i, sh in enumerate(shots):
        sc = scenes[i] if i < len(scenes) else {}; kinds: list[str] = []
        if script.get("engine") == "blocky":
            kinds += BLOCKY_SET_AMB.get(sh.get("set"), ["room"])
            if sc.get("mood") == "night" and sh.get("set") in ("plaza", "street", "farm"): kinds = ["night"] + [k for k in kinds if k != "park"]
        else:
            L = sc.get("layers", []); types = {l.get("type") for l in L}
            sky = next((l.get("preset") for l in L if l.get("type") == "sky"), sh.get("set"))
            if sky == "storm": kinds.append("storm")
            if sky in ("space", "deep"): kinds.append("space")
            if sky == "night": kinds.append("night")
            if sky in ("blueprint",): kinds.append("electronic")
            if "sea" in types or any(l.get("kind") == "waves" for l in L): kinds.append("ocean")
            for l in L:
                if l.get("type") == "particles": kinds.append({"rain": "rain", "snow": "wind", "embers": "fire", "fog": "wind_low", "dust": "wind_low"}.get(l.get("kind"), ""))
                if l.get("type") == "terrain": kinds.append({"city": "city", "forest": "park", "dunes": "wind", "mountains": "wind_low", "waves": "ocean"}.get(l.get("kind"), ""))
                if l.get("type") == "diagram" and any(p.get("shape") in ("gear", "piston", "fan") for p in l.get("parts", [])): kinds.append("machine")
        text = " ".join(sh.get("lines") or [sc.get("text", "")]).lower()
        for pat, k in KEYWORDS:
            if re.search(pat, text) and k not in kinds: kinds.append(k); break
        kinds = [k for k in dict.fromkeys(kinds) if k] or list(prof["amb_default"])
        if dark and dark(float(sh["start"]), float(sh["end"])): kinds = ["wind_low" if k == "park" else k for k in kinds]
        if script.get("engine") != "blocky": kinds = list(dict.fromkeys(kinds + [k for k in prof["amb_default"] if k == "clock"]))
        out.append((float(sh["start"]), float(sh["end"]), kinds[:2]))
    return out


# ----------------------------------------------------------------------------------------- soft SFX pack (generated once)
def _sfx_defs() -> dict:
    rng = _rng("sfxpack", VERSION)
    def env_exp(L, k): return np.exp(-_t(L) * k)
    def step(seed):
        r = _rng("step", seed); L = .09; y = fft_filter(r.standard_normal(int(L * SR)).astype(np.float32), lo=120, hi=1800 + 400 * seed) * env_exp(L, 55)
        y += np.sin(2 * np.pi * (95 + 10 * seed) * _t(L)) * env_exp(L, 70) * .6; return y
    def knock():
        y = np.zeros(int(SR * .7), np.float32)
        for t0 in (0, .16, .32):
            k = fft_filter(rng.standard_normal(int(.07 * SR)).astype(np.float32), lo=150, hi=1400) * env_exp(.07, 60) + np.sin(2 * np.pi * 180 * _t(.07)) * env_exp(.07, 45)
            place(y, k.astype(np.float32), t0)
        return y
    def whoosh_soft(L=.6):
        x = rng.standard_normal(int(L * SR)).astype(np.float32); e = np.sin(np.pi * np.linspace(0, 1, len(x))) ** 2
        return fft_filter(x, lo=250, hi=2500) * e
    def riser_soft(L=2.2):
        tt = _t(L); x = fft_filter(rng.standard_normal(len(tt)).astype(np.float32), lo=400, hi=5000) * (tt / L) ** 2.2
        tone = np.sin(2 * np.pi * np.cumsum(220 + 440 * (tt / L) ** 2) / SR) * (tt / L) ** 2 * .3
        y = x + tone; y[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR)); return y
    def hit_soft():
        L = 2.0; tt = _t(L); y = np.sin(2 * np.pi * 110 * tt) * np.exp(-tt * 2.2) * .7 + np.sin(2 * np.pi * 165 * tt) * np.exp(-tt * 3) * .4
        y += fft_filter(rng.standard_normal(len(tt)).astype(np.float32), lo=200, hi=2000) * np.exp(-tt * 6) * .3; return y
    def tick_soft(): L = .03; return np.sin(2 * np.pi * 3200 * _t(L)) * env_exp(L, 260)
    def servo():
        L = .45; tt = _t(L); f = 420 + 260 * np.sin(np.pi * tt / L)
        y = (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .3 + fft_filter(rng.standard_normal(len(tt)).astype(np.float32), lo=600, hi=3000) * .4) * np.sin(np.pi * tt / L) ** .5
        return fft_filter(y.astype(np.float32), lo=200, hi=4000)
    def mech_click():
        L = .12; y = fft_filter(rng.standard_normal(int(L * SR)).astype(np.float32), lo=1500, hi=7000) * env_exp(L, 90)
        y += np.sin(2 * np.pi * 900 * _t(L)) * env_exp(L, 120) * .5; return y
    def pulse_soft(): L = .35; tt = _t(L); return np.sin(2 * np.pi * 330 * tt) * np.exp(-tt * 14) * (1 + .3 * np.sin(2 * np.pi * 660 * tt))
    def paper():
        L = .45; x = fft_filter(rng.standard_normal(int(L * SR)).astype(np.float32), lo=1500, hi=8000)
        return x * np.sin(np.pi * np.linspace(0, 1, len(x))) * (.6 + .4 * np.abs(np.sin(np.linspace(0, 18, len(x)))))
    def shimmer():
        L = 1.6; tt = _t(L); y = sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * (2 + i)) for i, f in enumerate((1568, 2093, 2637, 3136)))
        return y * np.minimum(1, tt / .05)
    def boom_soft():
        L = 2.4; tt = _t(L); y = fft_filter(rng.standard_normal(len(tt)).astype(np.float32), lo=90, hi=500) * np.exp(-tt * 1.8) * np.minimum(1, tt / .08)
        return y + np.sin(2 * np.pi * 98 * tt) * np.exp(-tt * 2) * .5
    def heartbeat():
        y = np.zeros(int(SR * .8), np.float32)
        for t0, g in ((0, 1), (.22, .7)): place(y, (np.sin(2 * np.pi * 120 * _t(.12)) * env_exp(.12, 30) * g).astype(np.float32), t0)
        return y
    def notify():  # two-tone phone notification
        y = np.zeros(int(SR * .45), np.float32)
        for t0, f in ((0, 1319), (.12, 1760)): place(y, (sum(np.sin(2 * np.pi * f * k * _t(.22)) / k ** 2 for k in (1, 2, 3)) * env_exp(.22, 16)).astype(np.float32), t0)
        return y
    def buzz():  # phone vibrating on a table, two pulses
        y = np.zeros(int(SR * .9), np.float32); tt = _t(.32); b = np.sign(np.sin(2 * np.pi * 160 * tt)) * (.6 + .4 * np.sin(2 * np.pi * 23 * tt))
        b = fft_filter(b.astype(np.float32), lo=100, hi=2500) * np.minimum(1, tt / .02) * np.minimum(1, (.32 - tt) / .03)
        for t0 in (0, .46): place(y, b, t0)
        return y
    def chime():  # distant clock-tower bell (bong), long tail
        L = 3.5; tt = _t(L); y = sum(a * np.sin(2 * np.pi * 196 * p * tt) * np.exp(-tt * (.8 + .9 * p)) for p, a in ((.5, .6), (1, 1), (1.19, .5), (1.5, .35), (2, .3), (2.74, .15)))
        return fft_filter((y * np.minimum(1, tt / .01)).astype(np.float32), lo=90, hi=3000)
    return {"notify": notify(), "buzz": buzz(), "chime": chime(), "step_1": step(1), "step_2": step(2), "step_3": step(3), "knock": knock(), "whoosh_soft": whoosh_soft(), "riser_soft": riser_soft(),
            "hit_soft": hit_soft(), "tick_soft": tick_soft(), "servo": servo(), "mech_click": mech_click(), "pulse_soft": pulse_soft(),
            "paper": paper(), "shimmer": shimmer(), "boom_soft": boom_soft(), "heartbeat": heartbeat()}


def ensure_sfx() -> list[str]:
    """Writes the soft SFX pack into assets/sfx/ (only missing files). Returns names written."""
    stamp = SFX_DIR / f".{VERSION}"
    if stamp.exists(): return []
    written = []
    for name, x in _sfx_defs().items():
        p = SFX_DIR / f"{name}.wav"
        if not p.exists():
            x = np.asarray(x, np.float32); write_wav(p, x / (np.max(np.abs(x)) + 1e-9) * .8); written.append(name)
    stamp.write_text("generated by studio/sound.py\n", encoding="utf-8"); return written


def _story_sfx_defs() -> dict:
    """Extra soft environmental SFX for the storytelling channel (own stamp, so the shared pack and its VERSION are untouched)."""
    rng = _rng("storysfx", 1)
    def door_creak(L=1.6):   # slow hinge creak: rough stick-slip tone gliding down, band-limited, no hit
        tt = _t(L); f = 520 - 230 * (tt / L) + 40 * np.sin(2 * np.pi * 3.1 * tt)
        y = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (.55 + .45 * np.abs(np.sin(2 * np.pi * 17 * tt + rng.uniform(0, 6))))
        y = fft_filter(y.astype(np.float32), lo=350, hi=2600) + fft_filter(rng.standard_normal(len(tt)).astype(np.float32), lo=800, hi=3000) * .15
        return y * np.sin(np.pi * tt / L) ** .7
    def thunder_far(L=5.0):  # distant roll: low-passed noise, slow attack, rumbling decay
        tt = _t(L); x = fft_filter(np.cumsum(rng.standard_normal(len(tt))).astype(np.float32), lo=25, hi=260)
        x = x / (np.max(np.abs(x)) + 1e-9); env = np.minimum(1, tt / .5) * np.exp(-tt * .75) * (.75 + .25 * np.sin(2 * np.pi * .9 * tt + 1))
        return x * env
    def wind_gust(L=3.2):    # one soft gust swell
        tt = _t(L); return fft_filter(rng.standard_normal(len(tt)).astype(np.float32), lo=180, hi=1400) * np.sin(np.pi * tt / L) ** 2
    return {"door_creak": door_creak(), "thunder_far": thunder_far(), "wind_gust": wind_gust()}


def ensure_story_sfx() -> list[str]:
    stamp = SFX_DIR / ".story-v1"
    if stamp.exists(): return []
    written = []
    for name, x in _story_sfx_defs().items():
        p = SFX_DIR / f"{name}.wav"
        if not p.exists():
            x = np.asarray(x, np.float32); write_wav(p, x / (np.max(np.abs(x)) + 1e-9) * .8); written.append(name)
    stamp.write_text("generated by studio/sound.py (storytelling SFX)\n", encoding="utf-8"); return written


def find_sfx(name: str, proj: Path) -> list[Path]:
    out = []
    for d in (proj / "sfx", SFX_DIR):
        if d.is_dir():
            out = sorted(p for p in d.iterdir() if re.match(rf"^{re.escape(name)}(_\d+)?\.(wav|mp3|ogg|flac)$", p.name, re.I))
            if out: return out
    return out


# ----------------------------------------------------------------------------------------- automatic scene SFX
def auto_events(script: dict, seg_t: dict, cat: str, prof: dict, events: list[dict]) -> list[dict]:
    """Category rules on top of the engine's own visual events: soft suspense riser into a '...' reveal (max 3 per video)."""
    add = []; auto = prof.get("auto", {}); genre = (script.get("voice") or {}).get("default_mood", "")
    sus = auto.get("suspense", ())
    if sus and ("*" in sus or genre in sus):
        segs = seg_t["segments"]; n = 0
        for a, b in zip(segs, segs[1:]):
            if a["text"].rstrip().endswith(("...", "…")) and b["start"] - a["end"] > .5 and n < 3:
                add.append({"t": round(b["start"] - 2.2, 3), "sfx": "riser_soft", "gain": .5, "why": "suspense into reveal"})
                add.append({"t": round(b["start"], 3), "sfx": "hit_soft" if cat != "roblox_story" else "boom_soft", "gain": .45, "why": "reveal"}); n += 1
    return add


def thin_events(events: list[dict], min_gap: float = .12, per10s: int = 14) -> list[dict]:
    """Avoid machine-gun SFX: drop same-name repeats closer than min_gap and cap density (keeps strongest)."""
    out, last = [], {}
    for e in sorted(events, key=lambda e: e["t"]):
        if e["t"] - last.get(e["sfx"], -9) < min_gap: continue
        last[e["sfx"]] = e["t"]; out.append(e)
    keep = []
    for w0 in np.arange(0, (out[-1]["t"] if out else 0) + 10, 10):
        win = [e for e in out if w0 <= e["t"] < w0 + 10]
        keep += sorted(sorted(win, key=lambda e: -e.get("gain", 1))[:per10s], key=lambda e: e["t"])
    return keep


# ----------------------------------------------------------------------------------------- mixing
def speech_mask(vo: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """10 ms frames: boolean speech activity and its frame times."""
    hop = 441; nfr = len(vo) // hop; e = np.sqrt(np.mean(vo[:nfr * hop].reshape(nfr, hop) ** 2, axis=1) + 1e-12)
    thr = np.percentile(e, 95) * 10 ** (-32 / 20); on = e > thr
    k = 15; on = np.convolve(on.astype(float), np.ones(k) / k, "same") > .2   # bridge tiny gaps between syllables
    return on, np.arange(nfr) * hop / SR


def duck_curve(on: np.ndarray, n: int, boost_db: float, lookahead: float = .15, attack: float = .12, release: float = .7) -> np.ndarray:
    """dB offset per sample: 0 while speaking, +boost_db in gaps > 0.35 s, smooth (look-ahead duck, slow rise)."""
    hop = 441; fr = len(on); la = int(lookahead * SR / hop)
    sp = np.zeros(fr, bool)
    for i in np.flatnonzero(on): sp[max(0, i - la):i + 1] = True
    # only count gaps longer than .35 s as gaps
    target = np.where(sp, 0.0, boost_db); run_start = None
    for i in range(fr + 1):
        g = i < fr and not sp[i]
        if g and run_start is None: run_start = i
        if not g and run_start is not None:
            if (i - run_start) * hop / SR < .35: target[run_start:i] = 0.0
            run_start = None
    y = np.zeros(fr); a_up, a_dn = np.exp(-hop / SR / release), np.exp(-hop / SR / attack); v = 0.0
    for i in range(fr): a = a_up if target[i] > v else a_dn; v = a * v + (1 - a) * target[i]; y[i] = v
    return np.interp(np.arange(n), np.arange(fr) * hop, y).astype(np.float32)


def level_at_speech(x: np.ndarray, on: np.ndarray) -> float:
    """K-weighted RMS dB over speech frames."""
    hop = 441; k = kweight(x); nfr = min(len(on), len(k) // hop)
    fr = np.mean(k[:nfr * hop].reshape(nfr, hop) ** 2, axis=1); m = on[:nfr]
    return float(10 * np.log10(np.mean(fr[m]) + 1e-12)) if m.any() else float(10 * np.log10(np.mean(fr) + 1e-12))


def follow_level(x: np.ndarray, target_db: np.ndarray, ref_db: float, win: float = 3.0) -> np.ndarray:
    """Gain curve so the stem's short-term (win s) K-weighted level follows ref_db + target_db(t)."""
    hop = int(SR * .1); k = kweight(x); nfr = len(k) // hop
    fr = np.mean(k[:nfr * hop].reshape(nfr, hop) ** 2, axis=1) + 1e-12; w = max(1, int(win / .1))
    st = 10 * np.log10(np.convolve(fr, np.ones(w) / w, "same"))
    tg = np.interp(np.arange(nfr) * hop, np.arange(len(target_db)), target_db)
    g_db = np.clip(ref_db + tg - st, -40, 30); g_db = np.convolve(np.pad(g_db, w, mode="edge"), np.ones(w) / w, "same")[w:-w]
    return (10 ** (np.interp(np.arange(len(x)), np.arange(nfr) * hop, g_db) / 20)).astype(np.float32)


def _cached(name: str, key: dict, fn) -> np.ndarray:
    h = hashlib.sha256(json.dumps([VERSION, key], sort_keys=True, default=str).encode()).hexdigest()[:16]; p = CACHE / f"{name}_{h}.npy"
    if p.exists(): return np.load(p)
    x = fn(); CACHE.mkdir(parents=True, exist_ok=True); np.save(p, x); return x


def intensity_curve(seg_t: dict, dur: float, genre: str) -> np.ndarray:
    """0..1 per sample from per-sentence moods + gentle story arc (rise to ~80 %, resolve at the end)."""
    moods = seg_t.get("moods", {}); pts = []
    for s in seg_t["segments"]:
        ms = [v for k, v in moods.items() if k.split(".")[0] == s["id"]] or [genre]
        pts.append(((s["start"] + s["end"]) / 2, float(np.mean([INTENSITY.get(m, .45) for m in ms]))))
    if not pts: pts = [(0, .45)]
    n = int(dur * SR); c = ctrl([(0, pts[0][1])] + pts + [(dur, pts[-1][1])], n)
    T = np.arange(n) / SR / max(dur, 1); arc = .85 + .25 * np.sin(np.pi * np.clip(T / .8, 0, 1) * .5) - .15 * _smoothstep(.85, 1, T)
    return np.clip(smooth_curve(c * arc, 2.5), 0, 1)


def segment_music(mus, script, seg_t, dur, I, seed, lo, hi, vo_db, duck, n):
    """Per-segment music control (batch 4): segment "music": "cut" silences the music from that segment's start to its end
    (incl. its pause); "music": "<style>" crossfades (1 s) to that style from the segment start; "music": "main" returns."""
    ctl = {s["id"]: s["music"] for s in script.get("segments", []) if s.get("music")}
    if not ctl: return mus, []
    ts = {s["id"]: (s["start"], s["end"]) for s in seg_t["segments"]}; order = [s["id"] for s in seg_t["segments"]]
    nxt = {a: (ts[b][0] if b in ts else dur) for a, b in zip(order, order[1:] + [None])}
    t = np.arange(n) / SR; cut = np.ones(n, np.float32); alt_w = {}; cur, pts, log = None, {}, []
    for sid in order:
        m = ctl.get(sid)
        if not m: continue
        a = ts[sid][0]
        if m == "cut":
            b = nxt[sid]; ramp = .08
            cut *= 1 - np.clip(np.minimum((t - (a - ramp)) / ramp, ((b + ramp) - t) / ramp), 0, 1).astype(np.float32); log.append({"seg": sid, "cut": [round(a, 2), round(b, 2)]})
        else:
            if cur: pts[cur].append((a, 0.0))
            cur = None if m == "main" else m
            if cur: pts.setdefault(cur, []).append((a, 1.0))
            log.append({"seg": sid, "style": m, "at": round(a, 2)})
    for st, p in pts.items():
        if st not in STYLES: continue
        w = np.zeros(n, np.float32)
        for k, (a, v) in enumerate(p):
            if v: end = p[k + 1][0] if k + 1 < len(p) else dur + 1; w = np.maximum(w, np.clip(np.minimum((t - a) / 1.0 + 1, (end - t) / 1.0 + 1), 0, 1) * ((t >= a - 1) & (t <= end + 1)))
        alt = _cached("music", {"style": st, "dur": round(dur, 2), "I": np.round(I[::SR // 2], 2).tolist(), "seed": seed}, lambda st=st: compose(st, dur, I, seed))[:n]
        alt = alt * follow_level(alt, (lo + (hi - lo) * I).astype(np.float32), vo_db) * 10 ** (duck / 20)
        mus = mus * (1 - w) + alt * w
    return (mus * cut).astype(np.float32), log


def design_and_mix(proj: Path, script: dict, seg_t: dict, info: dict, story: dict, vo_path: Path | None = None) -> dict:
    proj = Path(proj); B = proj / "build"; ensure_sfx()
    cat = category_of(script); prof = PROFILES[cat]; acfg = script.get("audio") or {}
    genre = (script.get("voice") or {}).get("default_mood", "conversational")
    style = acfg.get("style") or prof["styles"].get(genre) or prof["styles"]["*"]
    if not acfg.get("style") and (script.get("music") or {}).get("mood") and cat == "roblox_story" and genre not in prof["styles"]:
        style = LEGACY_MOOD_STYLE.get(script["music"]["mood"], style)
    seed = int(acfg.get("seed", (script.get("music") or {}).get("seed", 1)))
    if prof.get("seed_per_video") and "seed" not in acfg and "seed" not in (script.get("music") or {}):   # never the same track twice
        seed = int(hashlib.sha256(str(script.get("id", "")).encode()).hexdigest()[:6], 16) % 100000
    if cat == "horror_story": ensure_story_sfx()
    dur = float(info["duration"]); n = int(dur * SR)
    vo = decode(vo_path or proj / "audio" / "vo.wav"); vo = np.pad(vo, (0, max(0, n - len(vo))))[:n]
    on, _ = speech_mask(vo); vo_db = level_at_speech(vo, on)

    # music: compose (cached), then make its level follow intensity within the category range, plus gap boost
    I = intensity_curve(seg_t, dur, genre)
    Ik = np.round(I[::SR // 2], 2).tolist()
    mus = _cached("music", {"style": style, "dur": round(dur, 2), "I": Ik, "seed": seed}, lambda: compose(style, dur, I, seed))[:n]
    lo, hi = acfg.get("music_db", prof["music_db"])
    duck = duck_curve(on, n, prof["gap_boost"])
    mus_target = (lo + (hi - lo) * I).astype(np.float32)
    mus = mus * follow_level(mus, mus_target, vo_db) * 10 ** (duck / 20)
    mus, music_ctl = segment_music(mus, script, seg_t, dur, I, seed, lo, hi, vo_db, duck, n)
    fade = int(SR * 1.2); mus[:fade] *= np.linspace(0, 1, fade) ** 2; mus[-fade:] *= np.linspace(1, 0, fade) ** 2

    # ambience: per-scene beds with 1.5 s crossfades
    DARKM = {"horror", "tragedy", "reveal", "sad", "suspense"}; moods = seg_t.get("moods", {})
    def dark(a, b):
        ms = [m for s in seg_t["segments"] if s["end"] > a and s["start"] < b for k, m in moods.items() if k.split(".")[0] == s["id"]]
        return bool(ms) and sum(m in DARKM for m in ms) / len(ms) >= .5
    plan = scene_ambience(script, story, info, prof, dark if genre != "comedy" else None); amb = np.zeros(n, np.float32); beds = {}
    for k in sorted({k for _, _, ks in plan for k in ks}):
        beds[k] = _cached("amb", {"k": k, "dur": round(dur, 2), "seed": seed}, lambda k=k: ambience(k, dur + .5, seed))[:n]
    for k, x in beds.items():
        pts = []
        for s, e, ks in plan:
            g = (1.0 if ks[0] == k else .55) if k in ks else 0.0
            pts += [(s, g), (max(s, e - .01), g)]
        g = smooth_curve(ctrl(pts, n), .6); amb += x * g
    amb_db = float(acfg.get("amb_db", prof["amb_db"]))
    if np.any(amb):
        amb = amb * 10 ** ((vo_db + amb_db - level_at_speech(amb, on)) / 20) * 10 ** (duck * .5 / 20)
        amb[:fade] *= np.linspace(0, 1, fade); amb[-fade:] *= np.linspace(1, 0, fade)

    # SFX: engine visual events + category auto events; each placed at a level from its gain within the category range
    ev_path = B / "events.json"; engine_ev = json.loads(ev_path.read_text(encoding="utf-8")) if ev_path.exists() else []
    events = thin_events(engine_ev + auto_events(script, seg_t, cat, prof, engine_ev))
    sfx = np.zeros(n, np.float32); s_lo, s_hi = acfg.get("sfx_db", prof["sfx_db"]); placed, missing = [], set(); cache = {}
    rnd = _rng("sfxpick", seed)
    for e in events:
        files = cache.get(e["sfx"])
        if files is None: files = cache[e["sfx"]] = [decode(p) for p in find_sfx(e["sfx"], proj)]
        if not files: missing.add(e["sfx"]); continue
        x = files[int(rnd.integers(len(files)))]
        w = min(len(x), int(.1 * SR)); pk = np.max(np.convolve(kweight(x) ** 2, np.ones(w) / w, "valid")) if len(x) > w else np.mean(kweight(x) ** 2)
        x_db = 10 * np.log10(pk + 1e-12); g = float(np.clip(e.get("gain", 1), 0, 1))
        tgt = s_hi - (1 - g) * (s_hi - s_lo)
        i0 = int(e["t"] * SR)
        if 0 <= i0 < n and on[min(len(on) - 1, i0 // 441)]: tgt -= 3.0   # stay under words
        ons = int(np.argmax(np.abs(x) > np.max(np.abs(x)) * .25)) / SR
        place(sfx, x * 10 ** ((vo_db + tgt - x_db) / 20), e["t"]); placed.append({**e, "db_rel": round(tgt, 1), "onset": round(ons, 4)})

    # voice pocket: an extra -4.5 dB on 0.9-4.5 kHz of music + ambience while the narrator speaks (smooth, follows the duck)
    pocket = (10 ** ((np.minimum(duck, prof["gap_boost"]) / prof["gap_boost"] - 1) * 4.5 / 20)).astype(np.float32)
    bm = fft_filter(mus, lo=900, hi=4500, order=1); mus = mus - bm + bm * pocket
    if np.any(amb):
        ba = fft_filter(amb, lo=900, hi=4500, order=1); amb = amb - ba + ba * pocket
        amb *= 10 ** ((vo_db + amb_db - level_at_speech(amb, on)) / 20)   # re-level after the pocket
    stems = {"vo": vo, "music": mus, "ambience": amb, "sfx": sfx}
    mix = vo + mus + amb + sfx
    pk = np.max(np.abs(mix)) + 1e-9
    if pk > .98: mix = mix / pk * .98
    raw = B / "mix_raw.wav"; write_wav(raw, mix)
    for k in ("music", "ambience", "sfx"): write_wav(B / f"stem_{k}.wav", np.clip(stems[k] * 4, -1, 1))  # +12 dB preview stems for listening
    out = B / "mix.wav"; loudnorm_2pass(raw, out)
    final = decode(out)[:n]
    rep = validate(stems, final, on, events=placed, prof=prof, script=script, seg_t=seg_t, proj=proj, asr=acfg.get("asr_check", True))
    rep.update(category=cat, style=style, genre=genre, ambience_plan=[{"start": s, "end": e, "beds": k} for s, e, k in plan],
               sfx_missing=sorted(missing), sfx_placed=len(placed), vo_level_db=round(vo_db, 1), music_control=music_ctl)
    (B / "audio_qa.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    return rep


def _measure(ff: str, src: Path, I: float, TP: float, LRA: float) -> dict:
    r = subprocess.run([ff, "-hide_banner", "-i", str(src), "-af", f"loudnorm=I={I}:TP={TP}:LRA={LRA}:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    return json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])


def loudnorm_2pass(src: Path, dst: Path, I: float = -14, TP: float = -1.5, LRA: float = 11):
    """Static gain to the target loudness, then a transparent look-ahead peak limiter (no pumping, keeps the stem balance).
    A second measurement corrects the small loudness loss from limiting."""
    from .env import tool
    ff = tool("ffmpeg") or "ffmpeg"; lim = 10 ** ((TP - .3) / 20); g = 0.0
    for _ in range(2):
        m = _measure(ff, src if _ == 0 else dst, I, TP, LRA); g += I - float(m["input_i"])
        af = f"volume={g:.2f}dB,aresample={SR * 4},alimiter=limit={lim:.4f}:attack=5:release=60:level=false,aresample={SR}"   # 4x oversampled = true-peak safe
        r = subprocess.run([ff, "-v", "error", "-y", "-i", str(src), "-af", af, "-ar", str(SR), str(dst)], capture_output=True, text=True)
        if r.returncode: raise RuntimeError("loudness stage failed: " + r.stderr[-400:])
        if abs(I - float(_measure(ff, dst, I, TP, LRA)["input_i"])) < .3: break


# ----------------------------------------------------------------------------------------- validation
def band_db(x: np.ndarray, on: np.ndarray, lo=300, hi=4000, win=.05) -> np.ndarray:
    """Per-frame speech-band energy (dB) over speech frames."""
    w = int(win * SR); nfr = len(x) // w; X = np.fft.rfft(x[:nfr * w].reshape(nfr, w) * np.hanning(w), axis=1)
    f = np.fft.rfftfreq(w, 1 / SR); m = (f >= lo) & (f <= hi)
    e = 10 * np.log10(np.sum(np.abs(X[:, m]) ** 2, axis=1) + 1e-12)
    sp = np.array([on[min(len(on) - 1, int(i * w / 441))] for i in range(nfr)]); return e, sp


def validate(stems: dict, final: np.ndarray, on: np.ndarray, events: list, prof: dict, script: dict, seg_t: dict, proj: Path, asr: bool = True) -> dict:
    fatal, warn, m = [], [], {}
    vo_db = level_at_speech(stems["vo"], on)
    rel = lambda x: round(level_at_speech(x, on) - vo_db, 1) if np.any(x) else None
    m["music_rel_db"], m["ambience_rel_db"] = rel(stems["music"]), rel(stems["ambience"])
    lo, hi = prof["music_db"]
    if m["music_rel_db"] is not None:
        if m["music_rel_db"] > -15: fatal.append(f"music too loud: {m['music_rel_db']} dB vs narration (max -15)")
        elif not (lo - 2.5 <= m["music_rel_db"] <= hi + 1.5): warn.append(f"music {m['music_rel_db']} dB outside target {lo}..{hi}")
    if m["ambience_rel_db"] is not None:
        if m["ambience_rel_db"] > -18: fatal.append(f"ambience too loud: {m['ambience_rel_db']} dB")
        elif not (-31.5 <= m["ambience_rel_db"] <= -22.5): warn.append(f"ambience {m['ambience_rel_db']} dB outside -30..-24")
    if events:
        d = [e["db_rel"] for e in events]; m["sfx_rel_db_range"] = [min(d), max(d)]
        if max(d) > -14: fatal.append(f"SFX up to {max(d)} dB vs narration (max -15)")
    # intelligibility: speech-band voice-to-background ratio during speech
    bg = stems["music"] + stems["ambience"] + stems["sfx"]
    ev_, sp_ = band_db(stems["vo"], on); eb_, _ = band_db(bg, on)
    voiced = sp_ & (ev_ > np.percentile(ev_[sp_], 95) - 20) if sp_.any() else sp_   # syllable nuclei, not inter-word dips
    snr = (ev_ - eb_)[voiced]
    if len(snr):
        m["speech_band_snr_db"] = {"median": round(float(np.median(snr)), 1), "p10": round(float(np.percentile(snr, 10)), 1)}
        if m["speech_band_snr_db"]["median"] < 15: fatal.append(f"narration masked: speech-band SNR median {m['speech_band_snr_db']['median']} dB (< 15)")
        elif m["speech_band_snr_db"]["p10"] < 8: warn.append(f"speech-band SNR p10 {m['speech_band_snr_db']['p10']} dB (< 8) in some moments")
    # clipping / peaks of the delivered mix (4x oversampled estimate)
    up = np.fft.irfft(np.fft.rfft(final[:min(len(final), SR * 600)]), 4 * min(len(final), SR * 600)) * 4
    tp = 20 * np.log10(np.max(np.abs(up)) + 1e-12); m["true_peak_dbtp"] = round(float(tp), 2); m["clipped_samples"] = int(np.sum(np.abs(final) >= .999))
    if m["clipped_samples"] > 0: fatal.append(f"{m['clipped_samples']} clipped samples")
    if tp > -0.8: warn.append(f"true peak {tp:.2f} dBTP (> -1)")
    # sync: every SFX lands on its engine event (stem onset within 50 ms of the event time)
    late = 0; ts = [e["t"] for e in events]
    for j, e in enumerate(events):
        win = max(.4, e.get("onset", 0) + .25)
        if (j and e["t"] - ts[j - 1] < .45) or (j + 1 < len(ts) and ts[j + 1] - e["t"] < win): continue   # overlaps make the onset ambiguous
        a = max(0, int((e["t"] - .05) * SR)); seg = np.abs(stems["sfx"][a:int((e["t"] + max(.4, e.get("onset", 0) + .25)) * SR)])
        if not len(seg) or seg.max() <= 0: late += 1; continue
        found = a / SR + np.argmax(seg > seg.max() * .25) / SR
        if abs(found - (e["t"] + e.get("onset", 0))) > .05: late += 1; m.setdefault("sfx_sync_issues", []).append(f'{e["sfx"]}@{e["t"]}')
    m["sfx_events"] = len(events); m["sfx_out_of_sync"] = late
    if late: warn.append(f"{late} SFX onsets > 50 ms from their visual event")
    # ASR check: the delivered mix must be as intelligible as the dry narration
    if asr:
        try:
            from .align import _model, error_rate, norm_tokens, wer
            lang = seg_t.get("language") or "en"; ref_text = " ".join(s["text"] for s in seg_t["segments"]); ref = norm_tokens(ref_text, lang)
            def hear(x):
                p = proj / "build" / "_asr.wav"; write_wav(p, x / (np.max(np.abs(x)) + 1e-9) * .9)
                segs, _ = _model(lang).transcribe(str(p), language=lang[:2], beam_size=5, vad_filter=False); p.unlink(missing_ok=True)
                return " ".join(s.text for s in segs)
            score = (lambda h: wer(ref, norm_tokens(h, lang))) if lang.startswith("en") else (lambda h: error_rate(ref_text, h, lang))
            w_dry, w_mix = score(hear(stems["vo"])), score(hear(final))
            m["asr_wer"] = {"narration_only": round(w_dry, 3), "final_mix": round(w_mix, 3)}
            if w_mix - w_dry > .03: fatal.append(f"mix reduces intelligibility: WER {w_dry:.3f} -> {w_mix:.3f}")
        except Exception as ex: warn.append(f"ASR intelligibility check skipped: {ex}")
    return {"pass": not fatal, "fatal": fatal, "warnings": warn, "metrics": m}


if __name__ == "__main__":  # quick audition: python -m studio.sound <style|ambience> <seconds>
    import sys
    what, d = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 20
    x = compose(what, d, np.full(int(d * SR), .7, np.float32)) if what in STYLES else ambience(what, d)
    write_wav(ROOT / "work" / f"audition_{what}.wav", x / (np.max(np.abs(x)) + 1e-9) * .8); print("wrote", ROOT / "work" / f"audition_{what}.wav")
