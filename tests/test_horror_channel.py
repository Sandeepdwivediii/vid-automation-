"""Horror fiction channel (D-027): registration, fiction labelling, category look/sound."""
import json
from pathlib import Path

from studio import qa
from studio.compile import look_of
from studio.contracts import CHANNELS, ChannelConfig

ROOT = Path(__file__).resolve().parent.parent
SEG = [{"id": "n1", "text": "Every night at three oh seven, the monitor picked up a second voice."}]


def test_channel_registered_and_config_valid():
    assert "horror" in CHANNELS
    cfg = ChannelConfig(**json.loads((ROOT / "channels" / "horror.json").read_text(encoding="utf-8")))
    assert cfg.engine == "motion" and cfg.voice.default_mood == "horror" and cfg.voice.profile == "auto"


def test_fiction_needs_no_claims_but_must_be_labelled():
    ok = qa.check_script({"channel": "horror", "fiction": True, "segments": SEG})
    assert ok["pass"] and not ok["warnings"]
    unlabelled = qa.check_script({"channel": "horror", "segments": SEG})
    assert unlabelled["pass"] and any("fiction" in w for w in unlabelled["warnings"])
    factual = qa.check_script({"channel": "mystery", "segments": SEG})
    assert any("no claims" in w for w in factual["warnings"])            # factual channels unchanged


def test_horror_look_and_sound_category():
    assert look_of({"channel": "horror", "format": "short"}) == "horror_story"
    looks = (ROOT / "engines" / "motion" / "looks.js").read_text(encoding="utf-8")
    assert "horror_story:" in looks and "flicker(c, X)" in looks
