"""Batch 3 (owner-approved 2026-12-26, "approved"): blocky video only, by owner request.
Builds output/batch3/<slug>/script.json. Narration text is exactly the approved text in SCRIPTS_FOR_APPROVAL.md (batch 3).
Voice = channel voice block (category narrator via "profile": "auto")."""
import copy, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / "output" / "batch3"

def voice(channel, mood, **kw):
    v = copy.deepcopy(json.loads((ROOT / "channels" / f"{channel}.json").read_text(encoding="utf-8"))["voice"])
    v["default_mood"] = mood; v.update(kw); return v

def seg(i, text, scene=None, claims=(), pause=.3, **kw):
    d = {"id": f"n{i}", "text": text, "pause": pause, "claims": list(claims), **kw}
    if scene: d["scene"] = scene
    return d

# ------------------------------------------------------------------ 1 Hiccup town (blocky)
ht_lines = [
 "In this town, when you hiccup... you teleport. Hic. Just a few steps away.",
 "Leo hated waiting. For anything. So Leo learned to hiccup on purpose.",
 "Lunch line? Hic. Front of the line.",
 "Traffic jam? Hic. Other side of the road.",
 "Math test? Hic. Right next to the smartest kid in class.",
 "By Friday, Leo hadn't waited for a single thing. Not once.",
 "But he forgot one thing... the more you hiccup, the farther you go.",
 "And Leo couldn't stop.",
 "Hic. The library. Hic. The fountain. Hic. The roof of the school. Hic. The penguins at the zoo. Hic... The mayor's bathtub.",
 "The mayor was not happy.",
 "So the mayor made a new law: No. More. Hiccups.",
 "Leo held his breath. He drank water upside down. He counted to a thousand. Backwards. The whole town watched him. For one whole week... nothing.",
 "Then the mayor threw a party to celebrate. And handed Leo... a fizzy soda.",
 "Leo took one sip.",
 "Hic.",
 "That was three years ago. Last week, the mayor got a postcard. From the moon.",
 "It said: \"No line up here.\""]
pauses = {1: .4, 7: .6, 9: .5, 11: .5, 12: .5, 13: .5, 14: 1.1, 15: .7, 16: .4}

LEO = {"preset": "kid", "shirt": "#ff8c1a", "shirtDesign": "number:7", "pants": "#2b4fb8", "hat": "beanie", "hatColor": "#2fa8ff", "freckles": True}
HIC = "*Hic.*"
def tp(a, b, at=HIC, b_extra=None):
    """Teleport: actor a poofs out and its twin b (same look) pops in at the same moment."""
    return {"do": "vanish", "at": at}, {"do": "appear", "at": at, **(b_extra or {})}
def hic_fx(at=HIC):
    return [{"flash": True, "at": at}, {"punch": .12, "at": at}, {"sfx": "boing", "gain": .6, "at": at}]

v1, a1 = tp("leo", "leo2")
ht = {"id": "b3-roblox-hiccup-town", "channel": "roblox", "engine": "blocky", "authored_by": "dev-agent; owner-approved original story 2026-12-26", "title": "The Town Where Hiccups Teleport You",
 "voice": voice("roblox", "comedy"), "music": {"mood": "bright", "db": -26}, "duration_range": [45, 70],
 "segments": [seg(i + 1, t, pause=pauses.get(i + 1, .4)) for i, t in enumerate(ht_lines)],
 "story": {"title": "Hiccup Town", "fps": 30, "style": {"caption": {"size": 50, "y": .725}, "saturate": 1.15},
  "cast": {"leo": LEO, "leo2": LEO, "mayor": {"preset": "mayor"}, "mayorp": {"preset": "mayor", "hat": "party", "hatColor": "#e8352e"},
           "nerd": {"preset": "girl", "hair": "bun", "extras": ["glasses"], "shirt": "#7b4fd6"}, "teacher": {"preset": "teacher"}, "lunch": {"preset": "chef"}},
  "shots": [
   # 1 rule hook
   {"set": "plaza", "mood": "day", "lines": ["In this town,", "when you *hiccup...*", "you *teleport.*", HIC, "Just a few steps away."],
    "cast": {"leo": {"at": [-1.3, 0, 8], "expr": "surprised", "do": [{"do": "walk", "to": [-1.3, 0, 9], "at": 0, "dur": 1.2}, {"do": "jump", "at": "when you *hiccup...*"}, v1]},
             "leo2": {"at": [1.6, 0, 9], "expr": "dizzy", "do": [a1]}},
    "extras": {"walkers": 5}, "camera": {"on": [-0.0, 0.8, 9], "shot": "full", "move": "push"}, "fx": hic_fx()},
   # 2 exploit
   {"set": "plaza", "mood": "day", "in": "whip", "lines": ["Leo hated *waiting.*", "For anything."],
    "cast": {"leo": {"spot": "center", "face": 0, "expr": "sleepy", "do": [{"do": "sleepstand", "at": "For anything.", "dur": 1.2}]}},
    "camera": {"on": "leo", "shot": "full", "move": "push"}, "fx": [{"icon": "clock", "on": "leo", "at": 0.2, "dur": 1.4}]},
   {"set": "bedroom", "mood": "day", "lines": ["So Leo learned", "to hiccup", "on *purpose.*"],
    "cast": {"leo": {"spot": "center", "expr": "smirk", "do": [{"do": "point", "dir": "up", "at": "on *purpose.*", "dur": 1.0}]}},
    "camera": {"on": "leo", "shot": "full", "move": "push"}, "fx": [{"bulb": "leo", "at": "on *purpose.*"}]},
   # 3 rule of three
   {"set": "plaza", "mood": "day", "in": "flash", "lines": ["*Lunch* line?", HIC, "Front of the line."],
    "cast": {"lunch": {"at": [-3, 0, 8], "face": "front", "expr": "blank", "hold": "pizza"},
             "q1": {"at": [-1.6, 0, 8], "face": -90, "expr": "sleepy"}, "q2": {"at": [-0.4, 0, 8], "face": -90, "expr": "sleepy"}, "q3": {"at": [0.8, 0, 8], "face": -90, "expr": "sleepy"},
             "leo": {"at": [2.2, 0, 8], "face": -90, "expr": "smirk", "do": [tp("leo", "leo2")[0]]},
             "leo2": {"at": [-2.0, 0, 9.2], "face": "front", "expr": "cool", "do": [tp("leo", "leo2")[1]]}},
    "props": [{"type": "table", "at": [-3, 0, 7]}],
    "camera": {"on": [-0.4, 0.8, 8.4], "shot": "wide", "move": "push"}, "fx": hic_fx() + [{"stamp": "FRONT!", "at": "Front of the line."}]},
   {"set": "street", "mood": "day", "in": "whip", "lines": ["*Traffic* jam?", HIC, "Other side of the road."],
    "cast": {"leo": {"at": [-1.5, .3, 6.2], "face": 180, "expr": "sus", "do": [tp("leo", "leo2")[0]]},
             "leo2": {"at": [1.5, .3, -5.6], "face": "front", "expr": "cool", "do": [tp("leo", "leo2")[1], {"do": "wave", "at": "Other side of the road.", "dur": 1.0}]}},
    "props": [{"type": "car", "at": [-4, 0, 2.2], "yaw": 0}, {"type": "car", "at": [0.5, 0, 2.2], "yaw": 0, "color": "#ffcc00"}, {"type": "car", "at": [5, 0, 2.2], "yaw": 0, "color": "#1fbf6a"}],
    "camera": {"raw": {"from": {"pos": [0, 5, 16], "look": [0, 1, 0], "fov": 52}, "to": {"pos": [0, 4.6, 14], "look": [0, 1, 0], "fov": 50}}},
    "fx": hic_fx() + [{"sfx": "alert", "gain": .5, "at": 0.1}]},
   {"set": "classroom", "setOpts": {"board": "MATH TEST\n7 x 8 = ?"}, "mood": "day", "lines": ["*Math* test?", HIC, "Right next to", "the *smartest* kid in class."],
    "cast": {"leo": {"spot": "desk5", "expr": "nervous", "do": [tp("leo", "leo2")[0]]},
             "leo2": {"spot": "desk2", "expr": "smirk", "do": [tp("leo", "leo2")[1], {"do": "look", "yaw": -.6, "at": "the *smartest* kid in class.", "dur": 1.2}]},
             "nerd": {"spot": "desk1", "expr": "sus"}, "s4": {"spot": "desk4", "expr": "sleepy"}},
    "camera": {"on": ["leo2", "nerd", "leo"], "shot": "full", "move": "push"},
    "fx": hic_fx() + [{"glint": "leo2", "at": "the *smartest* kid in class."}]},
   {"set": "plaza", "mood": "day", "in": "flash", "lines": ["By Friday,", "Leo hadn't waited", "for a *single* thing.", "Not once."],
    "cast": {"leo": {"spot": "center", "expr": "cool", "do": [{"do": "flex", "at": "for a *single* thing.", "dur": 1.2}]}},
    "extras": {"walkers": 4}, "camera": {"on": "leo", "shot": "full", "angle": "low", "move": "push"},
    "fx": [{"title": "FRIDAY", "dur": .8, "style": "banner", "at": 0}, {"glint": "leo", "at": "Not once."}]},
   # 4 turn
   {"set": "plaza", "mood": "day", "lines": ["But he forgot one thing...", "the more you hiccup,", "the *farther* you go."],
    "cast": {"leo": {"spot": "center", "expr": "smile", "do": [{"expr": "shock", "at": "the *farther* you go."}]}},
    "camera": {"on": "leo", "shot": "full", "move": "push", "crash": {"at": "the *farther* you go.", "dur": .35, "shot": "medium"}},
    "fx": [{"icon": "exclaim", "on": "leo", "at": "the *farther* you go.", "dur": 1.0}]},
   {"set": "plaza", "mood": "day", "lines": ["And Leo", "couldn't *stop.*"],
    "cast": {"leo": {"spot": "center", "expr": "scared", "do": [{"do": "panic", "at": 0, "dur": 1.6}]}},
    "camera": {"on": "leo", "shot": "cowboy", "move": "handheld"}, "fx": [{"shake": .1, "at": "couldn't *stop.*"}, {"icon": "sweat", "on": "leo", "at": 0.2, "dur": 1.2}]},
   # 5 chaos montage (one stop per shot)
   {"set": "classroom", "setOpts": {"board": "LIBRARY\nSHHH!"}, "mood": "day", "in": "whip", "lines": [HIC, "The *library.*"],
    "cast": {"leo": {"spot": "center", "expr": "shock", "do": [{"do": "appear", "at": HIC}]}, "teacher": {"at": [2.2, 0, 3.6], "face": "leo", "expr": "angry", "hold": "book"}},
    "props": [{"type": "book", "at": [-1.6, 1.3, 2.2]}, {"type": "book", "at": [-1.2, 1.3, 2.2], "color": "#2b7bf0"}],
    "camera": {"on": ["leo", "teacher"], "shot": "full", "move": "push"}, "fx": hic_fx() + [{"say": "Shhh!", "on": "teacher", "at": "The *library.*", "dur": .9}]},
   {"set": "plaza", "mood": "day", "in": "whip", "lines": [HIC, "The *fountain.*"],
    "cast": {"leo": {"at": [0, 0, 5.4], "expr": "shock", "do": [{"do": "appear", "at": HIC}, {"do": "scared", "at": "The *fountain.*", "dur": .9}]}},
    "camera": {"on": "leo", "shot": "full", "angle": "high", "move": "push"}, "fx": hic_fx() + [{"icon": "sweat", "on": "leo", "at": "The *fountain.*", "dur": .9}]},
   {"set": "studio", "setOpts": {"color": "#7cc4ff"}, "mood": "day", "in": "whip", "lines": [HIC, "The roof of the *school.*"],
    "cast": {"leo": {"at": [0, 4.8, 4], "expr": "scared", "do": [{"do": "appear", "at": HIC}, {"do": "tremble", "at": "The roof of the *school.*", "dur": 1.2}]}},
    "props": [{"type": "box", "at": [0, 0, 4], "scale": 4, "color": "#c9453a"}, {"type": "sign", "text": "SCHOOL", "at": [-2.2, 0, 7], "yaw": 10}],
    "camera": {"on": "leo", "shot": "full", "angle": "low", "move": "push", "look": [0, -1.2, 0]}, "fx": hic_fx()},
   {"set": "studio", "setOpts": {"color": "#d8f1ff"}, "mood": "day", "in": "whip", "lines": [HIC, "The *penguins*", "at the zoo."],
    "cast": {"leo": {"spot": "center", "expr": "cringe", "do": [{"do": "appear", "at": HIC}, {"do": "tremble", "at": "The *penguins*", "dur": 1.2}]}},
    "props": [{"type": "sign", "text": "ZOO\nPENGUINS", "at": [-1.8, 0, 5], "yaw": 10}],
    "camera": {"on": "leo", "shot": "full", "move": "push"},
    "fx": hic_fx() + [{"icon": "🐧", "pos": [.3, .5], "at": "The *penguins*", "dur": 1.2}, {"icon": "🐧", "pos": [.72, .45], "at": "The *penguins*+0.15", "dur": 1.1}, {"icon": "🐧", "pos": [.55, .6], "at": "at the zoo.", "dur": .8}]},
   {"set": "studio", "setOpts": {"color": "#9fd9e8"}, "mood": "day", "in": "whip", "lines": ["*Hic...*", "The mayor's *bathtub.*", "The mayor", "was *not* happy."],
    "cast": {"mayor": {"at": [-0.9, 0, 4], "expr": "happy", "do": [{"do": "sit", "at": 0}, {"expr": "shock", "at": "The mayor's *bathtub.*"}, {"expr": "furious", "at": "was *not* happy."}]},
             "leo": {"at": [1.0, 0, 4.6], "face": "mayor", "expr": "cringe", "do": [{"do": "appear", "at": "*Hic...*"}]}},
    "props": [{"type": "box", "at": [-0.9, 0, 5.0], "scale": 1.1, "color": "#ffffff"}],
    "camera": {"on": ["mayor", "leo"], "shot": "full", "move": "push", "crash": {"at": "was *not* happy.", "dur": .35, "shot": "close"}},
    "fx": hic_fx("*Hic...*") + [{"say": "HEY!", "on": "mayor", "at": "The mayor's *bathtub.*", "dur": 1.0}, {"icon": "anger", "on": "mayor", "at": "was *not* happy.", "dur": 1.2}]},
   # 6 authority
   {"set": "plaza", "setOpts": {"stage": True}, "mood": "day", "lines": ["So the mayor made a new law:", "*No.*", "*More.*", "*Hiccups.*"],
    "cast": {"mayor": {"spot": "podium", "expr": "angry", "hold": "gavel", "do": [{"do": "slam", "at": "*No.*", "times": 3, "dur": 1.6}]}}, "extras": {"crowd": {"n": 14, "rows": 2}},
    "camera": {"raw": {"from": {"pos": [0, 8, 27], "look": [0, 3.6, 8], "fov": 30}, "to": {"pos": [0, 7.6, 25], "look": [0, 3.8, 8], "fov": 26}}},
    "fx": [{"sign": {"text": "NO\nHICCUPS", "icon": "stop", "slash": True}, "at": "*No.*", "until": "end"}, {"shake": .1, "at": "*Hiccups.*"}]},
   # 7 tension
   {"set": "living_room", "mood": "day", "lines": ["Leo held his *breath.*", "He drank water", "*upside down.*"],
    "cast": {"leo": {"spot": "center", "expr": "strain", "hold": "cup", "do": [{"do": "tremble", "at": 0, "dur": 1.2}, {"do": "pose", "at": "*upside down.*", "dur": 1.2, "pose": {"aR": [-2.6, 0.2, 0]}}]}},
    "camera": {"on": "leo", "shot": "full", "move": "push"}, "fx": [{"icon": "sweat", "on": "leo", "at": 0.3, "dur": 1.0}, {"icon": "question", "on": "leo", "at": "*upside down.*", "dur": 1.0}]},
   {"set": "bedroom", "mood": "night", "lines": ["He counted to a thousand.", "*Backwards.*"],
    "cast": {"leo": {"spot": "center", "expr": "strain", "do": [{"do": "tremble", "at": 0, "dur": 2.5}]}},
    "camera": {"on": "leo", "shot": "medium", "move": "push"}, "fx": [{"say": "999... 998...", "on": "leo", "at": 0.1, "dur": 1.6}, {"icon": "clock", "pos": [.5, .22], "at": "*Backwards.*", "dur": 1.0}]},
   {"set": "plaza", "mood": "day", "lines": ["The whole town", "watched him.", "For one whole week...", "*nothing.*"],
    "cast": {"leo": {"at": [0, 0, 11], "face": "front", "expr": "strain", "do": [{"do": "tremble", "at": 0, "dur": 4}]}},
    "extras": {"crowd": {"n": 10, "rows": 2, "center": [0, 0, 7.5], "yaw": 0, "expr": "sus"}},
    "camera": {"raw": {"from": {"pos": [0, 4, 27], "look": [0, 2, 9], "fov": 44}, "to": {"pos": [0, 3.8, 25], "look": [0, 2.1, 9], "fov": 42}}},
    "fx": [{"title": "ONE WEEK", "dur": .8, "style": "banner", "at": "For one whole week..."}, {"icon": "dots", "on": "leo", "at": "*nothing.*", "dur": 1.0}]},
   # 8 trigger
   {"set": "living_room", "mood": "sunset", "in": "flash", "lines": ["Then the mayor threw a *party*", "to celebrate."],
    "cast": {"mayorp": {"spot": "center", "expr": "happy", "do": [{"do": "cheer", "at": 0, "dur": 1.6}]}, "k1": {"at": [-0.9, 0, 2.2], "expr": "happy", "do": [{"do": "dance", "at": 0, "dur": 2}]}, "k2": {"at": [3.9, 0, 2.2], "expr": "happy", "do": [{"do": "dance", "at": 0.2, "dur": 2}]}},
    "props": [{"type": "balloon", "at": [-1.6, 0, -0.5]}, {"type": "balloon", "at": [4.6, 0, -0.5], "color": "#2fa8ff"}, {"type": "cake", "at": [1.5, 0, -1.2]}],
    "camera": {"on": ["mayorp", "k1", "k2"], "shot": "full", "move": "push"}, "fx": [{"sparkle": "mayorp", "at": 0.2}]},
   {"set": "living_room", "mood": "sunset", "lines": ["And handed Leo...", "a *fizzy soda.*"],
    "cast": {"mayorp": {"at": [0.3, 0, 1.5], "face": "leo", "expr": "smile", "hold": "cup", "do": [{"do": "hold", "at": 0, "dur": 2}]}, "leo": {"at": [2.7, 0, 1.5], "face": "mayorp", "expr": "nervous"}},
    "camera": {"on": ["mayorp", "leo"], "shot": "full", "move": "push", "amount": .35}, "fx": [{"icon": "sweat", "on": "leo", "at": "a *fizzy soda.*", "dur": 1.0}]},
   {"set": "living_room", "mood": "sunset", "lines": ["Leo took", "one *sip.*"],
    "cast": {"leo": {"spot": "center", "expr": "nervous", "hold": "cup", "do": [{"do": "eat", "at": "one *sip.*", "dur": .8}, {"expr": "blank", "at": "one *sip.*+0.8"}]}},
    "camera": {"on": "leo", "shot": "cowboy", "move": "push", "amount": .4}},
   # 9 payoff + button
   {"set": "living_room", "mood": "sunset", "lines": [HIC],
    "cast": {"leo": {"spot": "center", "expr": "shock", "do": [{"do": "vanish", "at": HIC}]}, "mayorp": {"at": [-0.6, 0, 2.2], "face": "leo", "expr": "shock"}, "k1": {"at": [3.6, 0, 2.2], "face": "leo", "expr": "shock"}},
    "camera": {"on": ["mayorp", "k1"], "shot": "full", "move": "static"}, "fx": hic_fx() + [{"shake": .14, "at": HIC}]},
   {"set": "plaza", "mood": "night", "in": "fade", "lines": ["That was three years ago.", "Last week,", "the mayor got a *postcard.*"],
    "cast": {"mayor": {"spot": "center", "expr": "sad", "do": [{"expr": "surprised", "at": "the mayor got a *postcard.*"}, {"do": "hold", "at": "the mayor got a *postcard.*", "dur": 2.5}], "hold": {"type": "paper", "text": "FROM\nTHE MOON"}}},
    "camera": {"on": "mayor", "shot": "full", "move": "push"}, "fx": [{"title": "3 YEARS LATER", "dur": 1.2, "style": "card", "at": 0}]},
   {"set": "plaza", "mood": "night", "lines": ["From the *moon.*", "It said:", "\"No line up here.\""],
    "cast": {"mayor": {"spot": "center", "expr": "shock", "hold": {"type": "paper", "text": "NO LINE\nUP HERE"}, "do": [{"do": "hold", "at": 0, "dur": 4}, {"expr": "blank", "at": "\"No line up here.\""}]}},
    "camera": {"on": "mayor", "shot": "cowboy", "angle": "low", "move": "push", "crash": {"at": "\"No line up here.\"", "dur": .35, "shot": "medium"}},
    "fx": [{"icon": "star", "pos": [.5, .2], "at": "From the *moon.*", "dur": 1.2}, {"say": "No line up here. -Leo", "on": "mayor", "at": "\"No line up here.\"", "dur": 1.6},
           {"glint": "mayor", "at": "\"No line up here.\"+0.6"}, {"fade": "out", "at": "end", "dur": .5}]}]},
 "claims": [], "sources": [],
 "metadata": {"titles": ["The Town Where Hiccups Teleport You", "In This Town, Every Hiccup Teleports You", "Never Hiccup in This Town"],
   "description": "In this town, when you hiccup, you teleport. Leo hates waiting. You can guess what happens next.\n\nAn original blocky-animated comedy short. Not affiliated with or endorsed by Roblox Corporation. Narration voice is AI-generated.\n\n#animation #comedy #shorts #blocky"}}

SCRIPTS = [ht]  # delivery order, consumed by scripts/run_batch.py

if __name__ == "__main__":
    for s in SCRIPTS:
        d = OUT / s["id"]; d.mkdir(parents=True, exist_ok=True); (d / "script.json").write_text(json.dumps(s, indent=1, ensure_ascii=False), encoding="utf-8"); print(d)
