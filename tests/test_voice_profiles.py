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
    assert auto_profile("business") == "engineering" and auto_profile("roblox") == "roblox_story"
    assert auto_profile("horror") == "hindi_storyteller"


def test_horror_story_profile_is_darker_and_slower_than_mystery():
    P = load_profiles()["profiles"]; h, m = P["horror_story"], P["mystery"]
    assert h["wpm"] == [140, 160] and h["wpm"][1] < m["wpm"][1] and h["pitch"] < m["pitch"] and h["reveal_gap"] > m["reveal_gap"]
    assert max(h["arc"]) == h["arc"][7] and h["arc"][8] < h["arc"][7]          # spike before the end, quiet last line


def test_hindi_storyteller_profile_follows_owner_spec():
    P = load_profiles()["profiles"]; h = P["hindi_storyteller"]
    v = resolve_voice({"provider": "chatterbox", "profile": "auto", "default_mood": "horror"}, "horror")
    assert v["profile"] == "hindi_storyteller" and v["language"] == "hi" and v["lang"] == "hi" and v["fallback_id"].startswith("hm_")
    mt = h["mood_tempo"]                                                     # suspense / emotional slower, high energy faster
    assert mt["suspense"] < mt["conversational"] < mt["thriller"] and mt["emotional"] < 1 and mt["horror"] < 1
    slow = item_params("suspense", .5, h, "x")["tempo"]; fast = item_params("thriller", .5, h, "x")["tempo"]
    assert slow < item_params("conversational", .5, h, "x")["tempo"] < fast
    assert item_params("horror", .5, h, "उसकी लाश वहीं पड़ी थी")["pitch"] < item_params("horror", .5, h, "वह वहीं बैठा था")["pitch"]   # Hindi dark cue
    for name in ("mystery", "engineering", "short_history", "long_history", "what_if"):                  # other niches untouched
        assert "language" not in P[name] and "mood_tempo" not in P[name]
        assert "language" not in resolve_voice({"provider": "chatterbox", "profile": "auto"}, {"short_history": "history", "long_history": "history", "what_if": "mystery"}.get(name, name), {"long_history": "documentary", "what_if": "what_if"}.get(name))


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
    for p in P.values():
        if p.get("engine") != "kokoro_rate": assert len(p["arc"]) == 9 and all(0 <= a <= 1 for a in p["arc"])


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


def test_dialogue_shading_and_punchline_beat_chatterbox_profiles():
    from studio.voice import item_gap
    segs = [{"id": "n1", "text": "It began on a quiet street."}, {"id": "n2", "text": "\"I love broccoli.\" He grew an inch."},
            {"id": "n3", "text": "And the mayor said: \"Don't worry, this will be short.\"", "speaker": "mayor"}, {"id": "n4", "text": "And the speech? Still going."}]
    v = resolve_voice({"profile": "auto", "default_mood": "mystery", "characters": {"mayor": {"pitch": -1.2}}}, "mystery")
    items, prof = plan_items(segs, v)
    dl = [it for it in items if it["dialogue"]]
    assert [it["text"] for it in dl] == ['"I love broccoli."', "\"Don't worry, this will be short.\""]
    narr = next(it for it in items if it["seg"] == "n3" and not it["dialogue"])
    assert dl[1]["pitch"] < narr["pitch"]
    assert item_gap(narr, dl[1], .24, .3) == .12 and item_gap(dl[0], items[2], .24, .3) > .12
    assert [it["text"] for it in items if it["seg"] == "n4"] == ["And the speech?", "Still going."]


def test_roblox_profile_is_accelerated_kokoro_adam():
    P = load_profiles()["profiles"]["roblox_story"]
    assert P["engine"] == "kokoro_rate" and P["kokoro_voice"] == "am_adam" and 1.3 <= P["accel"] <= 1.4 and P["residual_pitch"] == 0
    v = resolve_voice({"provider": "chatterbox", "profile": "auto", "default_mood": "comedy"}, "roblox")
    assert v["profile"] == "roblox_story" and v["ref"] is None and v["sentence_pause"] == P["sentence_pause"]
    for p in [n for n, q in load_profiles()["profiles"].items() if n != "roblox_story"]: assert load_profiles()["profiles"][p].get("ref")  # other five unchanged


def test_roblox_narration_hits_pitch_and_pace(tmp_path):
    from studio.voice import narrate
    P = load_profiles()["profiles"]["roblox_story"]
    v = resolve_voice({"provider": "chatterbox", "profile": "auto", "default_mood": "comedy"}, "roblox")
    segs = [{"id": "n1", "text": "In this town, every time you tell a lie, you grow. Just a little.", "pause": .4},
            {"id": "n2", "text": "Max was the shortest kid in town. Too short for the roller coaster. Again.", "pause": 1.1}]
    tm = narrate(segs, v, tmp_path)
    assert tm["provider"] == "kokoro_rate" and P["f0"][0] - 8 <= tm["voice_metrics"]["f0_median_hz"] <= P["f0"][1]
    assert P["wpm"][0] - 10 <= tm["expressive"]["pace"]["wpm"] <= P["wpm"][1] + 25
    assert tm["segments"][1]["start"] - tm["segments"][0]["end"] <= P["pause_cap"] + 1e-6           # no long pauses
    again = narrate(segs, v, tmp_path); assert again["expressive"]["synthesized"] == 0               # cached
