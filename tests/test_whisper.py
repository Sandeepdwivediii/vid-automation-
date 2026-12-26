"""Whisper mood (D-025): narrator's own voice, unvoiced, ASR-verified, normal-voice fallback."""
import numpy as np

from studio import voice
from studio.voice import MOODS, direct, load_profiles, resolve_voice, whisperize


def _voiced_frac(x, sr, n=1024, hop=256):
    fr = [x[i:i + n] for i in range(0, len(x) - n, hop)]; e = np.array([np.sqrt(np.mean(f ** 2)) for f in fr]); act = e > e.max() * .1; v = 0
    for f, a in zip(fr, act):
        if not a: continue
        f = f - f.mean(); ac = np.correlate(f, f, "full")[n - 1:]; ac /= ac[0] + 1e-9
        v += ac[sr // 400:sr // 70].max() > .45
    return v / max(act.sum(), 1)


def test_whisper_is_explicit_only_and_profiled():
    assert "whisper" in MOODS and "whisper" in load_profiles()["profiles"]["roblox_story"]["mood_speed"]
    segs = [{"id": "n1", "text": "A message from an unknown number."}, {"id": "n2", "text": "Don't open the next message.", "mood": "whisper"}]
    m = direct(segs, "horror"); assert m[("n2", 0)] == "whisper" and m[("n1", 0)] != "whisper"


def test_whisperize_removes_pitch_keeps_level():
    sr = 24000; t = np.arange(sr) / sr
    x = sum(np.sin(2 * np.pi * 170 * k * t) / k for k in range(1, 40)).astype(np.float32) * .1   # voiced, speech-like harmonic series
    y = whisperize(x, sr)
    assert len(y) == len(x) and _voiced_frac(x, sr) > .9 and _voiced_frac(y, sr) < .15
    assert abs(20 * np.log10(np.sqrt(np.mean(y ** 2)) / np.sqrt(np.mean(x ** 2)))) < 3     # ~loudness-matched (x .8)
    assert np.allclose(y, whisperize(x, sr)) and not np.allclose(y, whisperize(x, sr, seed=7))


def test_roblox_whisper_segment_is_whispered_and_cached(tmp_path):
    v = resolve_voice({"provider": "chatterbox", "profile": "auto", "default_mood": "horror"}, "roblox")
    segs = [{"id": "n1", "text": "A message from an unknown number.", "pause": .3},
            {"id": "n2", "text": "Don't open the next message.", "pause": .3, "mood": "whisper"}]
    tm = voice.narrate(segs, v, tmp_path)
    assert tm["expressive"]["whisper"] == ["n2"] and not tm["expressive"]["whisper_fallback"]
    assert tm["segments"][1]["audio"].endswith(".wh.wav") and not tm["segments"][0]["audio"].endswith(".wh.wav")
    x, sr = voice._read(tmp_path / tm["segments"][1]["audio"]); assert _voiced_frac(x, sr) < .15
    again = voice.narrate(segs, v, tmp_path); assert again["expressive"]["synthesized"] == 0 and again["expressive"]["whisper"] == ["n2"]


def test_whisper_falls_back_to_normal_voice_when_asr_fails(tmp_path, monkeypatch):
    monkeypatch.setattr(voice, "whisper_take", lambda *a, **k: None)
    v = resolve_voice({"provider": "chatterbox", "profile": "auto", "default_mood": "horror"}, "roblox")
    tm = voice.narrate([{"id": "n1", "text": "You have one unread message.", "pause": .3, "mood": "whisper"}], v, tmp_path)
    assert tm["expressive"]["whisper"] == [] and tm["expressive"]["whisper_fallback"] == ["You have one unread message."]
    assert not tm["segments"][0]["audio"].endswith(".wh.wav")
