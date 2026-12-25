"""Objective voice measurements (numpy only): median F0, spectral centroid, clipping, internal silences, speaking rate.
Used to pick/verify narrator reference voices and for the pre-render narration checks. These measure, they don't judge
taste: a human still approves how a profile sounds (DELIVERY/voice_profiles/)."""
from __future__ import annotations
import numpy as np


def frames(x: np.ndarray, sr: int, win: float = .04, hop: float = .01):
    w, h = int(win * sr), int(hop * sr); n = max(0, 1 + (len(x) - w) // h)
    return np.stack([x[i * h: i * h + w] for i in range(n)]) if n else np.zeros((0, w), np.float32)


def f0_median(x: np.ndarray, sr: int, fmin: float = 60, fmax: float = 300) -> float | None:
    """Autocorrelation pitch on voiced frames (energy + periodicity gate). Median in Hz."""
    F = frames(x, sr); out = []
    if not len(F): return None
    e = np.sqrt((F ** 2).mean(1)); gate = e > max(1e-4, np.percentile(e, 60) * .5)
    lo, hi = int(sr / fmax), int(sr / fmin)
    for fr in F[gate]:
        fr = fr - fr.mean(); ac = np.correlate(fr, fr, "full")[len(fr) - 1:]
        if ac[0] <= 0: continue
        seg = ac[lo:hi]; k = int(np.argmax(seg)) + lo
        if ac[k] / ac[0] > .45: out.append(sr / k)
    return round(float(np.median(out)), 1) if out else None


def centroid(x: np.ndarray, sr: int) -> float:
    """Mean spectral centroid (Hz) of speech frames: higher = brighter / crisper texture."""
    F = frames(x, sr, .032, .016)
    if not len(F): return 0.0
    e = np.sqrt((F ** 2).mean(1)); F = F[e > np.percentile(e, 50)]
    S = np.abs(np.fft.rfft(F * np.hanning(F.shape[1]), axis=1)); fq = np.fft.rfftfreq(F.shape[1], 1 / sr)
    return round(float(((S * fq).sum(1) / (S.sum(1) + 1e-9)).mean()), 0)


def clipping(x: np.ndarray, thr: float = .999) -> int:
    return int((np.abs(x) >= thr).sum())


def long_silences(x: np.ndarray, sr: int, spans: list[tuple[float, float]], min_gap: float = .9, db: float = -45) -> list[tuple[float, float]]:
    """Silences longer than min_gap that fall INSIDE a speech span (start, end) - i.e. not the scripted pauses."""
    hop = int(.01 * sr); n = len(x) // hop
    if n < 2: return []
    rms = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12); quiet = 20 * np.log10(rms) < db
    out, start = [], None
    for i, q in enumerate(quiet):
        if q and start is None: start = i
        elif not q and start is not None:
            a, b = start * .01, i * .01; start = None
            if b - a >= min_gap and any(s + .1 < a and b < e - .1 for s, e in spans): out.append((round(a, 2), round(b, 2)))
    return out


def wpm(words: int, seconds: float) -> float:
    return round(words / seconds * 60, 1) if seconds > 0 else 0.0
