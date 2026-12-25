import copy, json, pytest
from pydantic import ValidationError
from studio.contracts import Script, ChannelConfig

def test_prototypes_valid(proto):
    assert len(proto) == 6
    for s in proto.values(): Script.model_validate(s)

@pytest.mark.parametrize("mutate,msg", [
    (lambda s: s["segments"][0]["scene"]["layers"].append({"type": "hologram"}), "unsupported layer type"),
    (lambda s: s["segments"][0].__setitem__("claims", ["nope"]), "unknown claim"),
    (lambda s: s["segments"].append(dict(s["segments"][0])), "duplicate segment"),
    (lambda s: s.__setitem__("channel", "cooking"), "channel"),
    (lambda s: s.__setitem__("bogus", 1), "Extra inputs"),
    (lambda s: s["claims"][0].__setitem__("sources", ["s404"]), "unknown source"),
    (lambda s: s["segments"][0].pop("scene"), "first segment must define a scene"),
])
def test_invalid_rejected(proto, mutate, msg):
    s = copy.deepcopy(proto["history"]); mutate(s)
    with pytest.raises(ValidationError, match=msg): Script.model_validate(s)

def test_channel_weights_must_sum(tmp_path):
    from studio.env import ROOT
    d = json.loads((ROOT / "channels" / "history.json").read_text()); ChannelConfig.model_validate(d)
    d["ranking_weights"] = {"relevance": .9, "demand": .25, "originality": .2, "feasibility": .15, "evidence": .15}
    with pytest.raises(ValidationError, match="sum to 1"): ChannelConfig.model_validate(d)
