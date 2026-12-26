"""Audio engine: level targets relative to narration, ducking, SFX placement, validation (no ASR, synthetic narration)."""
import json
import numpy as np
import pytest
from studio import sound


def _speech_like(dur, sr=sound.SR):
    """Syllable-modulated band noise with pauses: a stand-in for narration."""
    rng = np.random.default_rng(3); n = int(dur * sr); t = np.arange(n) / sr
    x = sound.fft_filter(rng.standard_normal(n).astype(np.float32), lo=150, hi=4000)
    env = (np.sin(2 * np.pi * 4 * t) > 0).astype(np.float32) * ((t % 4) < 3.0)   # 3 s talk, 1 s gap
    return (x * env * .2).astype(np.float32)


@pytest.fixture()
def proj(tmp_path):
    dur = 12.0
    (tmp_path / "audio").mkdir(); (tmp_path / "build").mkdir()
    sound.write_wav(tmp_path / "audio" / "vo.wav", _speech_like(dur))
    info = {"duration": dur, "shots": [{"start": 0, "end": 6, "set": "plaza", "lines": ["In this town"]}, {"start": 6, "end": dur, "set": "street", "lines": ["the rain"]}]}
    story = {"shots": [{"set": "plaza", "mood": "day"}, {"set": "street", "mood": "night"}]}
    seg_t = {"segments": [{"id": "n1", "text": "In this town...", "start": 0, "end": 3}, {"id": "n2", "text": "Then it rained.", "start": 4, "end": 7}, {"id": "n3", "text": "The end.", "start": 8, "end": 11}],
             "moods": {"n1.0": "hook", "n2.0": "comedy", "n3.0": "reveal"}}
    (tmp_path / "build" / "events.json").write_text(json.dumps([{"t": 1.0, "sfx": "pop", "gain": 1}, {"t": 5.0, "sfx": "step", "gain": .3}, {"t": 9.5, "sfx": "whoosh", "gain": .8}]), encoding="utf-8")
    script = {"channel": "roblox", "engine": "blocky", "voice": {"default_mood": "comedy"}, "audio": {"asr_check": False}}
    return tmp_path, script, seg_t, info, story


def test_mix_hits_targets(proj):
    p, script, seg_t, info, story = proj
    rep = sound.design_and_mix(p, script, seg_t, info, story)
    m = rep["metrics"]; lo, hi = sound.PROFILES["roblox_story"]["music_db"]
    assert rep["category"] == "roblox_story" and rep["style"] == "playful"
    assert lo - 2.5 <= m["music_rel_db"] <= hi + 1.5, m
    assert -31.5 <= m["ambience_rel_db"] <= -22.5, m
    assert m["clipped_samples"] == 0 and m["true_peak_dbtp"] <= -1.0
    assert m["speech_band_snr_db"]["median"] >= 15
    assert rep["sfx_placed"] == 3 and not rep["sfx_missing"]
    assert max(m["sfx_rel_db_range"]) <= -15
    assert (p / "build" / "mix.wav").exists() and (p / "build" / "audio_qa.json").exists()


def test_duck_curve_is_smooth_and_bounded():
    on = np.zeros(400, bool); on[100:200] = True; on[260:300] = True   # 10 ms frames
    d = sound.duck_curve(on, 400 * 441, boost_db=4.0)
    assert d.max() <= 4.0 + 1e-6 and d.min() >= -1e-6
    assert np.max(np.abs(np.diff(d[::441]))) < 1.0      # no step larger than 1 dB per 10 ms


def test_categories_cover_all_channels():
    for ch, fmt, want in [("roblox", "short", "roblox_story"), ("mystery", "short", "mystery"), ("engineering", "short", "engineering"),
                          ("history", "short", "short_history"), ("history", "documentary", "long_history"), ("business", "what_if", "what_if"),
                          ("horror", "short", "horror_story")]:
        assert sound.category_of({"channel": ch, "format": fmt}) == want


def test_thin_events_caps_density():
    ev = [{"t": i * .05, "sfx": "step", "gain": .3} for i in range(200)]
    out = sound.thin_events(ev)
    assert all(b["t"] - a["t"] >= .12 for a, b in zip(out, out[1:]))
