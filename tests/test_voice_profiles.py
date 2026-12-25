"""Narrator profiles: selection, direction, sections, legacy compatibility, measurements (no TTS)."""
import json
import numpy as np

from studio import tune
from studio.voice import MOODS, arc_at, auto_profile, item_params, load_profiles, plan_items, resolve_voice, _key
from studio.voice_analysis import clipping, f0_median, long_silences

SEGS = [{"id": "n1", "text": "There is a book no one can read."}, {"id": "n2", "text": "Experts tried. Nobody cracked it. Not once."},
        {"id": "n3", "text": "The radiocarbon date is 1404 to 1438."}, {"id": "n4", "text": "It is still keeping its secret."}]


def test_auto_profile_by_category():
    assert auto_profile("mystery") == "mystery" and auto_profile("engineering") == "engineering"
    assert auto_profile("history") == "short_history" and auto_profile("history", "documentary") == "long_history"
    assert auto_profile("mystery", "what_if") == "what_if" and auto_profile("engineering", "what_if") == "what_if"
    assert auto_profile("business") is None and auto_profile("roblox") is None


def test_resolve_keeps_explicit_values_and_legacy():
    v = resolve_voice({"provider": "chatterbox", "profile": "auto"}, "history", "documentary")
    p = load_profiles()["profiles"]["long_history"]
    assert v["profile"] == "long_history" and v["ref"] == p["ref"] and v["sentence_pause"] == p["sentence_pause"]
    assert resolve_voice({"profile": "auto", "sentence_pause": .3}, "mystery")["sentence_pause"] == .3   # tuned value wins
    legacy = {"provider": "chatterbox", "ref": "assets/voices/narrator_young_male_ref.wav", "sentence_pause": .22}
    assert resolve_voice(legacy, "mystery") == legacy                                                       # batch 1/2 untouched


def test_profiles_reflect_brief():
    P = load_profiles()["profiles"]
    assert P["mystery"]["wpm"] == [145, 165] and P["engineering"]["wpm"] == [165, 185] and P["short_history"]["wpm"] == [155, 175]
    assert P["long_history"]["wpm"] == [130, 155] and P["what_if"]["wpm"] == [165, 185]
    assert P["long_history"]["pause_floor"] > P["engineering"]["pause_floor"]          # longer pauses for documentary
    for p in P.values(): assert len(p["arc"]) == 9 and all(0 <= a <= 1 for a in p["arc"])


def test_direction_is_bounded_and_follows_mood():
    p = load_profiles()["profiles"]["mystery"]
    for m in MOODS:
        for I in (0, .5, 1):
            d = item_params(m, I, p, "the bodies were never found")
            assert .3 <= d["ex"] <= .8 and .25 <= d["cfg"] <= .7 and .85 <= d["tempo"] <= 1.2 and -1.6 <= d["pitch"] <= .6
    assert item_params("reveal", .5, p, "x")["pitch"] < item_params("hook", .5, p, "x")["pitch"]          # reveals sit lower
    assert item_params("mystery", .5, p, "the body was found")["pitch"] < item_params("mystery", .5, p, "the book was found")["pitch"]
    assert item_params("mystery", .9, p, "x")["ex"] > item_params("mystery", .2, p, "x")["ex"]            # climax more intense
    assert arc_at([0, 1], .5) == .5


def test_sections_group_same_mood_sentences_and_legacy_stays_per_sentence():
    items, prof = plan_items(SEGS, resolve_voice({"profile": "auto", "default_mood": "mystery"}, "mystery"))
    assert prof and any(len(it["idx"]) > 1 for it in items)                               # coherent sections
    assert [i for it in items for i in it["idx"]] == [0, 0, 1, 2, 0, 0]                    # every sentence exactly once, in order
    assert all(len(it["text"]) <= 220 for it in items)
    legacy, lp = plan_items(SEGS, {"default_mood": "mystery"})
    assert lp is None and all(len(it["idx"]) == 1 for it in legacy)
    it = legacy[0]  # legacy cache key unchanged (batch 1/2 audio reused)
    import hashlib
    assert _key(it, "r", None) == hashlib.sha256(json.dumps([it["tts"], "r", it["ex"], it["cfg"], "cb-v1"]).encode()).hexdigest()[:16]


def test_tuner_uses_profile_pause_defaults():
    base = {"channel": "history", "format": "documentary", "voice": {"profile": "auto"}, "duration_range": [110, 150], "segments": [{"id": "n1", "text": "A.", "pause": .3}, {"id": "n2", "text": "B.", "pause": .3}]}
    assert tune.base_sentence_pause(base) == load_profiles()["profiles"]["long_history"]["sentence_pause"]
    assert tune.pause_floor(base) == load_profiles()["profiles"]["long_history"]["pause_floor"]


def test_voice_measurements():
    sr = 16000; t = np.arange(sr) / sr; x = (.5 * np.sin(2 * np.pi * 110 * t)).astype(np.float32)
    assert abs(f0_median(x, sr) - 110) < 3
    assert clipping(np.array([0, 1.0, -1.0, .5], np.float32)) == 2
    y = np.concatenate([x, np.zeros(sr, np.float32), x])
    assert long_silences(y, sr, [(0, 3.0)]) and not long_silences(y, sr, [(0, .9), (2.1, 3.0)])
