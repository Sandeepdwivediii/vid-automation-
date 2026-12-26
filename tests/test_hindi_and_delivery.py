"""Hindi narration helpers (Writes / yt_2) and the delivery metadata format (channel ids + Defaults)."""
import importlib.util, json
from pathlib import Path

from studio.align import norm_tokens, wer
from studio.voice import direct, split_sentences

ROOT = Path(__file__).resolve().parent.parent


def test_hindi_normalisation_ignores_spelling_variants():
    a, b = norm_tokens("दरवाज़े पर दस्तक होती है।", "hi"), norm_tokens("दरवाजे पर दस्तक होती है", "hi")
    assert a == b == ["दरवाजे", "पर", "दस्तक", "होती", "है"] and wer(a, b) == 0
    assert norm_tokens("वहाँ", "hi") == norm_tokens("वहां", "hi")                    # chandrabindu vs anusvara
    assert norm_tokens("The 6.18% rate") == ["the", "six", "point", "one", "eight", "percent", "rate"]   # English unchanged


def test_hindi_sentences_split_on_danda_and_ellipsis():
    assert split_sentences("सोचो... रात के दो बजे हैं। चारों तरफ़ सन्नाटा है।") == ["सोचो...", "रात के दो बजे हैं।", "चारों तरफ़ सन्नाटा है।"]
    assert split_sentences("It was late. Nobody came.") == ["It was late.", "Nobody came."]


def test_hindi_direction_hook_dark_reveal():
    segs = [{"id": "n1", "text": "सोचो... रात के दो बजे हैं।"}, {"id": "n2", "text": "सुबह उसकी लाश मिली।"}, {"id": "n3", "text": "वह कभी वापस नहीं आया।"}]
    m = direct(segs, "horror")
    assert m[("n1", 0)] == "hook" and m[("n2", 0)] == "horror" and m[("n3", 0)] == "reveal"


def _run_batch():
    spec = importlib.util.spec_from_file_location("run_batch", ROOT / "scripts" / "run_batch.py"); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod


def test_delivery_metadata_has_defaults_and_channel_ids():
    rb = _run_batch(); m = json.loads((ROOT / "channels" / "youtube_channels.json").read_text(encoding="utf-8"))["channels"]
    assert {k: v["id"] for k, v in m.items()} == {"roblox": "yt_1", "horror": "yt_2", "engineering": "yt_3", "history": "yt_4", "business": "yt_5", "mystery": "yt_6"}
    q = {"width": 1080, "height": 1920, "duration": 61.8}
    entries = [(1, "1-b9-history-x", {"id": "b9-history-x", "channel": "history", "metadata": {"titles": ["T1", "Alt"], "description": "d\n\n#history #emu"}}, q),
               (2, "2-b9-history-doc", {"id": "b9-history-doc", "channel": "history", "format": "documentary", "metadata": {"titles": ["T2"], "description": "x", "publish_at": "2026-12-28 18:00", "made_for_kids": True}}, q),
               (3, "3-b9-horror-y", {"id": "b9-horror-y", "channel": "horror", "metadata": {"titles": ["T3"], "description": "y", "tags": ["story", "horror"]}}, q)]
    md = rb.titles_md(9, entries)
    assert md.startswith("# Defaults\nPrivacy: public\nMade For Kids: no\nPaid Promotion: no\nAI Disclosure: yes\n\n---\n\n## 1\nChannel: yt_4\nFile: 1-b9-history-x.mp4\nTitle: T1\n")
    assert md.count("Channel: yt_4") == 2 and "Channel: yt_2" in md                               # short + long history both yt_4
    assert "Tags: history, emu" in md and "Tags: story, horror" in md and "Publish At: 2026-12-28 18:00" in md
    assert md.count("Made For Kids:") == 2 and "Made For Kids: yes" in md                         # override only where it differs
    assert "Privacy:" not in md.split("## 1")[1]                                                  # defaults not repeated


def test_hindi_cer_separates_asr_spelling_from_wrong_speech():
    from studio.align import error_rate, hi_cer
    assert hi_cer("रात के करीब दो बजे हैं।", "राद के करीब 2 बजे हैं") < .2                     # ASR spelling + digit: good take
    assert hi_cer("तुम अपने कमरे में अकेले बैठे हो।", "तुम अपने कम्रे में अखेले बैठे हो") < .1
    assert hi_cer("रात के करीब दो बजे हैं।", "दरवाजा खोलते हो") > .5                           # different words: rejected
    assert hi_cer("तभी अचानक...", "तवी अचानक मन्त भारि करता, और भारगार के भेशपास परता है") > 1  # babble: rejected
    assert error_rate("the cat sat", "the cat sat") == 0 and error_rate("the cat sat", "a dog sat") > .5   # English = WER as before


def test_short_hindi_fragments_are_merged_not_synthesized_alone():
    from studio.voice import plan_items, resolve_voice
    v = resolve_voice({"provider": "chatterbox", "profile": "auto", "default_mood": "horror"}, "horror")
    segs = [{"id": "n1", "text": "सोचो... रात के करीब दो बजे हैं।"}, {"id": "n2", "text": "तभी अचानक... दरवाज़े पर दस्तक होती है।"}]
    assert [it["text"] for it in plan_items(segs, v)[0]] == ["सोचो... रात के करीब दो बजे हैं।", "तभी अचानक... दरवाज़े पर दस्तक होती है।"]
    en = resolve_voice({"provider": "chatterbox", "profile": "auto", "default_mood": "mystery"}, "mystery")   # English: beat kept
    assert len(plan_items([{"id": "n1", "text": "Then... silence. It was gone."}], en)[0]) >= 2
