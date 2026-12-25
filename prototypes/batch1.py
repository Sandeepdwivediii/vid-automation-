"""Batch 1 (owner-approved 2026-12-25): builds output/batch1/<slug>/script.json for all six videos.
Narration text is exactly the approved text in SCRIPTS_FOR_APPROVAL.md (batch 1)."""
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / "output" / "batch1"
WIKI = lambda title, slug: {"id": "s1", "title": title, "publisher": "Wikipedia", "url": f"https://en.wikipedia.org/wiki/{slug}", "accessed": "2026-12-25", "tier": "tertiary", "note": "facts confirmed against article text on access date"}
C = lambda cid, text, typ="fact": {"id": cid, "text": text, "type": typ, "sources": ["s1"], "status": "checked-tertiary"}
SHORT = {"width": 1080, "height": 1920, "fps": 30}

def seg(i, text, scene=None, claims=(), pause=.3):
    d = {"id": f"n{i}", "text": text, "pause": pause, "claims": list(claims)}
    if scene: d["scene"] = scene
    return d

# ------------------------------------------------------------------ 1 Emu War
emu = {"id": "b1-history-emu-war", "channel": "history", "engine": "motion", "authored_by": "dev-agent; owner-approved script 2026-12-25", "title": "Australia Lost a War to Birds",
 "voice": {"id": "bm_george"}, "music": {"mood": "warm", "db": -24}, "duration_range": [50, 70],
 "story": {**SHORT, "brand": {"text": "HISTORY, ANIMATED"}, "theme": {"accent": "#e8a33d", "accent2": "#7fb0d8", "serif": True, "grain": .06, "vignette": .4}, "captions": {"y": .74, "size": 70}},
 "segments": [
  seg(1, "In 1932, Australia sent soldiers into battle against an enemy they could not beat. Emus.", {"source": "Wikipedia, Emu War", "camera": {"zoom": [1, 1.1]}, "layers": [
     {"type": "sky", "preset": "desert", "sun": {"x": .75, "y": .2, "r": 80}}, {"type": "terrain", "kind": "dunes", "layers": 3, "base": .7, "color": "#8a5a2b", "haze": "#e8c48a"},
     {"type": "silhouette", "shape": "crowd", "x": .5, "y": .76, "size": 200, "count": 7, "color": "#3a2a1a"}, {"type": "text", "text": "*1932*", "y": .2, "size": 150},
     {"type": "text", "text": "The *Emu* War", "y": .34, "size": 100, "at": "@Emus."}]}, ["c1"]),
  seg(2, "Many wheat farmers in Western Australia were First World War veterans. Then around twenty thousand emus arrived. They ate the crops, and broke fences, letting rabbits in.", {"transition": "wipe", "layers": [
     {"type": "map", "style": "parchment", "center": [134, -26], "zoom": 2.6, "to": {"center": [118.5, -31.5], "zoom": 5}, "moveDur": 3, "highlight": [{"name": "Australia", "color": "#d9a441"}],
      "markers": [{"lon": 118.5, "lat": -31.3, "label": "Wheatbelt, WA", "at": 2}]},
     {"type": "counter", "from": 0, "to": 20000, "prefix": "~", "y": .58, "size": 150, "label": "emus", "at": "@twenty", "countDur": 1.4}]}, ["c2", "c3"]),
  seg(3, "The farmers asked for machine guns. The government said yes.", {"transition": "flash", "layers": [
     {"type": "sky", "preset": "parchment"}, {"type": "document", "title": "Request", "text": "Farmers ask for *machine guns*. Request approved.", "y": .34, "size": 50},
     {"type": "label", "kind": "verified", "text": "approved", "x": .5, "y": .55, "at": "@yes."}]}, ["c4"]),
  seg(4, "In November, Major Meredith of the Royal Australian Artillery set out with two Lewis guns and ten thousand rounds of ammunition.", {"transition": "wipe", "camera": {"pan": [[40, 0], [-40, 0]]}, "layers": [
     {"type": "sky", "preset": "day"}, {"type": "terrain", "kind": "hills", "layers": 3, "base": .72, "color": "#6b7a2e", "haze": "#c9d6a0"},
     {"type": "silhouette", "shape": "person", "x": .3, "y": .74, "size": 260, "color": "#2c3320", "walk": True, "move": {"dx": .25}},
     {"type": "text", "text": "Major *Meredith*", "y": .18, "size": 96}, {"type": "counter", "from": 0, "to": 10000, "y": .36, "size": 130, "label": "rounds of ammunition", "at": "@ten"}]}, ["c5"]),
  seg(5, "It did not go to plan. On one day, a gun jammed after just twelve birds. Observers wrote that each flock seemed to have its own leader, keeping watch.", {"transition": "zoom", "layers": [
     {"type": "sky", "preset": "dusk"}, {"type": "terrain", "kind": "dunes", "layers": 2, "base": .7, "color": "#3a2416", "haze": "#a0644a"},
     {"type": "text", "text": "Gun *jammed*", "y": .2, "size": 110, "at": "@jammed"}, {"type": "counter", "from": 0, "to": 12, "y": .36, "size": 140, "label": "birds", "at": "@twelve"},
     {"type": "label", "kind": "reported", "text": "observers' report", "x": .5, "y": .56, "at": "@Observers"}]}, ["c6", "c7"]),
  seg(6, "Within a week, the soldiers were pulled out. They came back, and by December, Meredith reported 986 kills, using almost ten thousand rounds. Historians say even that number is likely inflated.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "ink"}, {"type": "timeline", "y": .2, "items": [{"year": "2 Nov", "label": "Start"}, {"year": "8 Nov", "label": "Pulled out"}, {"year": "13 Nov", "label": "Back"}, {"year": "10 Dec", "label": "Ended"}]},
     {"type": "counter", "from": 0, "to": 986, "y": .42, "size": 160, "label": "claimed kills", "at": "@986"}, {"type": "label", "kind": "unverified", "text": "likely inflated", "x": .5, "y": .6, "at": "@inflated."}]}, ["c8", "c9"]),
  seg(7, "His verdict? The emus could face machine guns, quote, \"with the invulnerability of tanks.\"", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "sepia"}, {"type": "document", "title": "Major Meredith", "text": "\"...with the invulnerability of *tanks*.\"", "y": .36, "size": 56}]}, ["c10"]),
  seg(8, "The operation was abandoned. The emus stayed.", {"transition": "fade", "camera": {"zoom": [1, 1.15]}, "layers": [
     {"type": "sky", "preset": "dusk", "sun": {"x": .5, "y": .62, "r": 120, "color": "#ffb36b"}}, {"type": "terrain", "kind": "dunes", "layers": 3, "base": .74, "color": "#1c120c", "haze": "#8a4a3a"},
     {"type": "text", "text": "Winner: the *emus*", "y": .3, "size": 110, "at": "@emus"}]}, ["c11"]),
 ],
 "claims": [C("c1", "Emu War: 2 Nov–10 Dec 1932, Australia"), C("c2", "Soldier-settler WWI veterans among Western Australian wheat farmers"), C("c3", "~20,000 emus; ate crops, left gaps in fences for rabbits"),
  C("c4", "Farmers requested machine guns; Defence Minister Pearce agreed"), C("c5", "Maj. G.P.W. Meredith, Royal Australian Artillery; two Lewis guns, 10,000 rounds"), C("c6", "A gun jammed after 12 birds were killed on 4 Nov"),
  C("c7", "Observers: each pack seemed to have its own leader keeping watch"), C("c8", "Troops withdrawn 8 Nov, resumed 13 Nov; Meredith reported 986 kills with 9,860 rounds"), C("c9", "Historian Beyer: figure highly disputed, likely inflated"),
  C("c10", "Meredith quote: 'They can face machine guns with the invulnerability of tanks.'"), C("c11", "Cull abandoned; largely ineffective")],
 "sources": [WIKI("Emu War", "Emu_War")],
 "metadata": {"titles": ["Australia Lost a War to Birds", "The Emu War: When Machine Guns Lost to Emus", "The Weirdest War in History"],
   "description": "In 1932, Australia sent soldiers with machine guns against around 20,000 emus in Western Australia. It did not go to plan.\n\nSources: Wikipedia, \"Emu War\" (accessed 25 Dec 2026).\nNarration voice is AI-generated (local TTS). Animation is original.\n\n#history #emuwar #australia #shorts"}}

# ------------------------------------------------------------------ 2 Unemployment (data)
rows = [(d, float(v)) for d, v in list(csv.reader(open(ROOT / "work" / "data" / "UNRATE.csv")))[1:] if v not in (".", "")]
m = dict(rows); MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
assert m["2026-11-01"] == 4.0 and m["2025-11-01"] == 4.5 and m["2026-02-01"] == 4.4 and m["2020-04-01"] == 14.8 and m["2023-04-01"] == 3.4 and "2025-10-01" not in m
months = [f"{y}-{mo:02d}-01" for y, mo in [(2025, k) for k in (11, 12)] + [(2026, k) for k in range(1, 12)]]
since = [d for d, _ in rows if d >= "2020-01-01"]; allmon = []
y, mo = 2020, 1
while (y, mo) <= (2026, 11):
    allmon.append(f"{y}-{mo:02d}-01"); mo += 1
    if mo == 13: y, mo = y + 1, 1
SRC = "BLS via FRED (UNRATE)"
unemp = {"id": "b1-business-unemployment", "channel": "business", "engine": "motion", "authored_by": "dev-agent; owner-approved script 2026-12-25; numbers computed from data", "title": "US Unemployment Just Hit 4%",
 "voice": {"id": "af_heart"}, "music": {"mood": "bright", "db": -26}, "duration_range": [45, 70], "freshness_deadline": "next BLS Employment Situation release",
 "story": {**SHORT, "brand": {"text": "MONEY, MAPPED"}, "theme": {"accent": "#ffcf3f", "accent2": "#4fa3ff", "grain": .03, "vignette": .3}, "captions": {"y": .75, "size": 66}},
 "segments": [
  seg(1, "America's unemployment rate fell to 4.0 percent in November 2026.", {"source": f"{SRC}, Nov 2026", "layers": [{"type": "sky", "preset": "studio"},
     {"type": "label", "kind": "reported", "text": "data as of Nov 2026", "x": .5, "y": .15}, {"type": "counter", "from": 6, "to": 4.0, "decimals": 1, "suffix": "%", "y": .34, "size": 260, "label": "US unemployment rate"},
     {"type": "icon", "name": "down", "x": .5, "y": .56, "size": 120, "color": "#3ddc84", "at": "@fell"}]}, ["c1"]),
  seg(2, "A year earlier, it was 4.5 percent.", {"transition": "wipe", "layers": [{"type": "sky", "preset": "studio"},
     {"type": "bars", "title": "Unemployment rate, %", "x": .16, "y": .26, "w": .68, "h": .32, "decimals": 1, "suffix": "%", "highlight": 1, "data": [{"label": "Nov 2025", "value": 4.5}, {"label": "Nov 2026", "value": 4.0}], "source": SRC, "asOf": "Nov 2026"}]}, ["c2"]),
  seg(3, "Here's how this year looked, month by month. It drifted down, from 4.4 percent in February to 4.0 percent now.", {"transition": "fade", "layers": [{"type": "sky", "preset": "ink"},
     {"type": "bars", "title": "Unemployment rate by month, %", "x": .06, "y": .24, "w": .88, "h": .32, "decimals": 1, "valueSize": 26, "labelSize": 22, "stagger": .08, "highlight": 12,
      "data": [{"label": MON[int(d[5:7]) - 1], "value": m.get(d)} for d in months], "source": SRC, "asOf": "Nov 2026", "max": 5}]}, ["c3"]),
  seg(4, "For perspective: in April 2020, at the start of the pandemic, the rate jumped to 14.8 percent. The lowest point since then was 3.4 percent, in April 2023.", {"transition": "zoom", "layers": [{"type": "sky", "preset": "studio"},
     {"type": "line", "title": "Unemployment rate since 2020, %", "x": .14, "y": .24, "w": .76, "h": .3, "suffix": "%", "decimals": 0, "min": 0, "max": 16, "series": [{"values": [m.get(d) for d in allmon], "endLabel": "4.0%"}],
      "xlabels": ["2020", "", "", "", "", "", "2026"], "source": SRC, "asOf": "Nov 2026", "drawDur": 3},
     {"type": "text", "text": "Peak *14.8%* · Apr 2020", "y": .64, "size": 56, "font": "body", "at": "@14.8"}]}, ["c4", "c5"]),
  seg(5, "One month on this chart is blank. The source data has no value for October 2025, so we leave it empty instead of guessing.", {"transition": "fade", "layers": [{"type": "sky", "preset": "ink"},
     {"type": "bars", "title": "Unemployment rate, %", "x": .06, "y": .24, "w": .88, "h": .32, "decimals": 1, "valueSize": 26, "labelSize": 22, "stagger": .04, "max": 5, "nullLabel": "no data",
      "data": [{"label": MON[int(d[5:7]) - 1], "value": m.get(d)} for d in ["2025-08-01", "2025-09-01", "2025-10-01", "2025-11-01", "2025-12-01"]], "source": SRC, "asOf": "Nov 2026"},
     {"type": "label", "kind": "reported", "text": "missing = left blank", "x": .5, "y": .64, "at": "@empty"}]}, ["c6"]),
  seg(6, "This is data, not financial advice. Source: the U.S. Bureau of Labor Statistics.", {"transition": "fade", "layers": [{"type": "sky", "preset": "studio"},
     {"type": "text", "text": "Data, not *advice*", "y": .34, "size": 110}, {"type": "text", "text": "Source: BLS via FRED", "y": .46, "size": 44, "font": "body", "anim": "rise", "at": .6}]}),
 ],
 "claims": [dict(id="c1", type="data", text="UNRATE Nov 2026 = 4.0%", sources=["s1"], status="computed", unit="percent", geo="US", as_of="2026-11-01"),
  dict(id="c2", type="data", text="UNRATE Nov 2025 = 4.5%", sources=["s1"], status="computed"), dict(id="c3", type="data", text="Feb 2026 4.4% → Nov 2026 4.0%", sources=["s1"], status="computed"),
  dict(id="c4", type="data", text="Apr 2020 = 14.8% (max since 2020)", sources=["s1"], status="computed"), dict(id="c5", type="data", text="Min since Apr 2020: 3.4% Apr 2023", sources=["s1"], status="computed"),
  dict(id="c6", type="data", text="Oct 2025 value absent in source data", sources=["s1"], status="computed")],
 "sources": [{"id": "s1", "title": "Unemployment Rate (UNRATE), seasonally adjusted", "publisher": "U.S. Bureau of Labor Statistics via FRED, Federal Reserve Bank of St. Louis", "url": "https://fred.stlouisfed.org/series/UNRATE", "accessed": "2026-12-25T09:22Z", "tier": "primary data"}],
 "metadata": {"titles": ["US Unemployment Just Hit 4%", "US Jobs: Unemployment Falls to 4.0%", "Unemployment Is Down. Here's the Chart"],
   "description": "The US unemployment rate was 4.0% in November 2026, down from 4.5% a year earlier. October 2025 has no value in the source data and is shown blank.\n\nSource: U.S. Bureau of Labor Statistics, Unemployment Rate (UNRATE), via FRED, Federal Reserve Bank of St. Louis (accessed 25 Dec 2026).\nThis is data, not financial advice. Narration voice is AI-generated.\n\n#economy #jobs #unemployment #shorts"}}

# ------------------------------------------------------------------ 3 Dyatlov
dy = {"id": "b1-mystery-dyatlov", "channel": "mystery", "engine": "motion", "authored_by": "dev-agent; owner-approved script 2026-12-25", "title": "Nine Hikers, One Night",
 "voice": {"id": "am_michael", "speed": .95}, "music": {"mood": "mystery", "db": -24}, "duration_range": [50, 75],
 "story": {**SHORT, "brand": {"text": "THE UNEXPLAINED FILE"}, "theme": {"accent": "#7ee0d0", "accent2": "#8e6cff", "serif": True, "grain": .07, "vignette": .55}, "captions": {"y": .75, "size": 66}},
 "segments": [
  seg(1, "February 1959. Nine experienced hikers, led by 23-year-old Igor Dyatlov, are camped on a mountain slope in the northern Ural Mountains. None of them will survive the night.", {"source": "Wikipedia, Dyatlov Pass incident", "camera": {"zoom": [1, 1.12]}, "layers": [
     {"type": "sky", "preset": "night", "stars": 140, "moon": {"x": .78, "y": .16, "r": 50}}, {"type": "terrain", "kind": "mountains", "layers": 4, "base": .7, "color": "#0e1626", "haze": "#5b6e8c", "amp": .18},
     {"type": "particles", "kind": "snow", "count": 160}, {"type": "text", "text": "*1959*", "y": .2, "size": 140}, {"type": "counter", "from": 0, "to": 9, "y": .36, "size": 120, "label": "hikers", "at": "@Nine", "color": "#f1ede4"}]}, ["c1", "c2"]),
  seg(2, "There were supposed to be ten. Yuri Yudin turned back days earlier, with knee and joint pain. It saved his life.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "fog"}, {"type": "terrain", "kind": "forest", "layers": 3, "base": .74, "color": "#1d2620", "haze": "#8f9a94"},
     {"type": "silhouette", "shape": "person", "x": .5, "y": .74, "size": 280, "color": "#151a18", "walk": True, "move": {"dx": -.2}, "flip": True},
     {"type": "text", "text": "Yuri *Yudin*", "y": .2, "size": 100}, {"type": "label", "kind": "verified", "text": "turned back", "x": .5, "y": .32, "at": "@turned"}]}, ["c3"]),
  seg(3, "Weeks later, searchers find the tent, half torn down and covered in snow. It had been cut open from the inside. Their shoes were still there.", {"transition": "wipe", "layers": [
     {"type": "sky", "preset": "fog"}, {"type": "particles", "kind": "snow", "count": 120},
     {"type": "diagram", "parts": [{"shape": "box", "x": .5, "y": .44, "w": 560, "h": 220, "radius": 10, "color": "#c9d1d9", "fill": "#4a5560"}, {"shape": "label", "x": .5, "y": .28, "text": "cut from the inside", "to": [.62, .42], "at": "@inside."}]},
     {"type": "label", "kind": "reconstruction", "text": "illustration", "x": .5, "y": .14}]}, ["c4"]),
  seg(4, "Footprints led down the slope toward the forest. Some were made in socks. Some by a single shoe. Some barefoot.", {"transition": "fade", "camera": {"pan": [[0, -40], [0, 40]]}, "layers": [
     {"type": "sky", "preset": "night", "stars": 60}, {"type": "terrain", "kind": "forest", "layers": 3, "base": .62, "color": "#0b120f", "haze": "#3a4c5c"},
     {"type": "diagram", "parts": [{"shape": "arrow", "from": [.2, .25], "to": [.7, .58], "color": "#7ee0d0", "anim": "flow"}]},
     {"type": "text", "text": "socks", "x": .3, "y": .4, "size": 56, "font": "body", "at": "@socks."}, {"type": "text", "text": "one shoe", "x": .55, "y": .3, "size": 56, "font": "body", "at": "@shoe."}, {"type": "text", "text": "*barefoot*", "x": .7, "y": .44, "size": 56, "font": "body", "at": "@barefoot."}]}, ["c5"]),
  seg(5, "Under a large pine, searchers found the remains of a small fire. The last four hikers were found in May, in a ravine, under four metres of snow. Some had severe fractures, but no external wounds.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "night", "stars": 40}, {"type": "silhouette", "shape": "tree", "x": .5, "y": .7, "size": 700, "color": "#050807"}, {"type": "diagram", "parts": [{"shape": "flame", "x": .5, "y": .66, "size": 60, "at": "@fire."}]},
     {"type": "counter", "from": 0, "to": 4, "suffix": " m", "y": .2, "size": 130, "label": "of snow", "at": "@four", "color": "#f1ede4"}]}, ["c6", "c7", "c8"]),
  seg(6, "In 1959, investigators blamed \"a compelling natural force.\"", {"transition": "flash", "layers": [
     {"type": "sky", "preset": "parchment"}, {"type": "document", "title": "Inquest, 1959", "text": "Cause: \"a *compelling natural force*.\"", "y": .36, "size": 54}]}, ["c9"]),
  seg(7, "In 2020, a Russian review concluded that an avalanche most likely forced them out of the tent and into the cold.", {"transition": "wipe", "layers": [
     {"type": "sky", "preset": "storm"}, {"type": "terrain", "kind": "mountains", "layers": 3, "base": .7, "color": "#1a2230", "haze": "#8796ab"}, {"type": "particles", "kind": "snow", "count": 220, "speed": 2.5},
     {"type": "label", "kind": "analysis", "text": "official review, 2020", "x": .5, "y": .16}, {"type": "text", "text": "*Avalanche*?", "y": .3, "size": 120, "at": "@avalanche"}]}, ["c10"]),
  seg(8, "A 2021 study suggested a slab avalanche could explain some of the injuries.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "blueprint"}, {"type": "label", "kind": "hypothesis", "text": "scientific hypothesis", "x": .5, "y": .16},
     {"type": "diagram", "parts": [{"shape": "box", "x": .5, "y": .4, "w": 600, "h": 90, "radius": 4, "color": "#e6eef7", "fill": "rgba(230,238,247,.25)", "label": "slab of snow"}, {"shape": "arrow", "from": [.3, .3], "to": [.6, .5], "at": "@slab"}]}]}, ["c11"]),
  seg(9, "But for many people, the questions never went away.", {"transition": "fade", "camera": {"zoom": [1, 1.15]}, "layers": [
     {"type": "sky", "preset": "night", "stars": 160}, {"type": "terrain", "kind": "mountains", "layers": 3, "base": .74, "color": "#05080e", "haze": "#2a3850"},
     {"type": "icon", "name": "question", "x": .5, "y": .3, "size": 220, "at": "@questions"}]}),
 ],
 "claims": [C("c1", "1–2 Feb 1959, northern Urals, Kholat Syakhl"), C("c2", "Nine trekkers led by Igor Dyatlov, 23"), C("c3", "Yuri Yudin turned back with knee and joint pain"),
  C("c4", "Tent half torn down, covered in snow, cut open from inside; shoes left behind"), C("c5", "Footprints in socks, single shoe or barefoot leading to the woods"),
  C("c6", "Remains of a small fire under a large Siberian pine"), C("c7", "Last four found 4 May under 4 m of snow in a ravine"), C("c8", "Major skull/chest fractures with no external wounds"),
  C("c9", "Official 1959 conclusion: 'a compelling natural force'"), C("c10", "2020 Russian review: avalanche most likely forced them out"), C("c11", "2021 EPFL/ETH study: slab avalanche could explain some injuries", "hypothesis")],
 "sources": [WIKI("Dyatlov Pass incident", "Dyatlov_Pass_incident")],
 "metadata": {"titles": ["Nine Hikers, One Night: The Dyatlov Pass Mystery", "They Cut Their Tent Open From the Inside", "What Happened at Dyatlov Pass?"],
   "description": "In February 1959, nine hikers died on a slope in the northern Ural Mountains. Their tent was cut open from the inside. Here is what investigators concluded, and what remains debated.\n\nSource: Wikipedia, \"Dyatlov Pass incident\" (accessed 25 Dec 2026). Theories are labelled as hypotheses. Visuals are illustrations.\nNarration voice is AI-generated.\n\n#mystery #dyatlovpass #unsolved #shorts"}}

# ------------------------------------------------------------------ 4 Noise cancelling
W = lambda x, y, amp, col, at=None, speed=3, w=700: {"shape": "wave", "x": x, "y": y, "w": w, "amp": amp, "freq": 3, "speed": speed, "color": col, **({"at": at} if at is not None else {})}
anc = {"id": "b1-engineering-noise-cancelling", "channel": "engineering", "engine": "motion", "authored_by": "dev-agent; owner-approved script 2026-12-25", "title": "How Headphones Delete Noise",
 "voice": {"id": "am_adam"}, "music": {"mood": "bright", "db": -28}, "duration_range": [50, 70],
 "story": {**SHORT, "brand": {"text": "HOW IT WORKS"}, "theme": {"accent": "#ffb400", "accent2": "#45b7ff", "grain": .03, "vignette": .3}, "captions": {"y": .76, "size": 66}},
 "segments": [
  seg(1, "How do headphones delete noise? By adding more sound.", {"source": "Wikipedia, Active noise control", "camera": {"zoom": [1.1, 1]}, "layers": [{"type": "sky", "preset": "blueprint"},
     {"type": "text", "text": "Delete noise by *adding* sound", "y": .3, "size": 100}, {"type": "icon", "name": "question", "x": .5, "y": .52, "size": 160}]}),
  seg(2, "Sound is a wave of pressure, pushing and pulling the air around you.", {"transition": "wipe", "layers": [{"type": "sky", "preset": "blueprint"},
     {"type": "diagram", "parts": [W(.5, .38, 70, "#45b7ff")]}, {"type": "text", "text": "Sound = pressure *wave*", "y": .18, "size": 90}, {"type": "label", "kind": "simplified", "text": "simplified model", "x": .5, "y": .56}]}, ["c1"]),
  seg(3, "Noise-cancelling headphones have a built-in microphone that listens to that noise.", {"transition": "wipe", "layers": [{"type": "sky", "preset": "blueprint"},
     {"type": "diagram", "parts": [{"shape": "circle", "x": .5, "y": .4, "r": 170, "fill": "#14385f", "stroke": "#cfd8e3", "lw": 10}, {"shape": "circle", "x": .34, "y": .32, "r": 26, "fill": "#ffb400", "at": "@microphone"},
       {"shape": "label", "x": .2, "y": .2, "text": "microphone", "to": [.33, .31], "at": "@microphone"}, W(.75, .3, 30, "#ff7a59", w=300)]}]}, ["c2"]),
  seg(4, "A circuit analyses the wave, then creates its mirror image: the same size, but flipped upside down. Engineers call this antiphase.", {"transition": "fade", "layers": [{"type": "sky", "preset": "blueprint"},
     {"type": "diagram", "parts": [W(.5, .25, 60, "#ff7a59"), {**W(.5, .43, -60, "#3ddc84"), "at": "@mirror"}, {"shape": "label", "x": .2, "y": .15, "text": "noise", "color": "#ff7a59"}, {"shape": "label", "x": .22, "y": .53, "text": "anti-noise", "color": "#3ddc84", "at": "@mirror"}]},
     {"type": "text", "text": "*Antiphase*", "y": .64, "size": 80, "at": "@antiphase."}]}, ["c3"]),
  seg(5, "The speaker plays that anti-noise together with your music. When a peak meets a matching trough, they cancel out. It's called destructive interference.", {"transition": "fade", "layers": [{"type": "sky", "preset": "blueprint"},
     {"type": "diagram", "parts": [W(.5, .22, 50, "#ff7a59"), W(.5, .34, -50, "#3ddc84"), {"shape": "arrow", "from": [.5, .39], "to": [.5, .46], "at": "@cancel"}, {**W(.5, .52, 2, "#ffffff", at="@cancel"), "lw": 8}]},
     {"type": "text", "text": "Destructive *interference*", "y": .64, "size": 72, "at": "@destructive"}]}, ["c4"]),
  seg(6, "It works best on low, steady sounds, like the drone of an engine, because repeating waves are easier to cancel.", {"transition": "wipe", "layers": [{"type": "sky", "preset": "blueprint"},
     {"type": "silhouette", "shape": "plane", "x": .5, "y": .26, "size": 520, "color": "#cfe3ff"}, {"type": "diagram", "parts": [{**W(.5, .46, 50, "#3ddc84", speed=1.5), "freq": 2}]},
     {"type": "label", "kind": "verified", "text": "low + steady = easiest", "x": .5, "y": .6}]}, ["c5"]),
  seg(7, "Higher-pitched, sudden sounds are much harder, so passive materials do more of that work.", {"transition": "wipe", "layers": [{"type": "sky", "preset": "blueprint"},
     {"type": "diagram", "parts": [{**W(.5, .3, 40, "#ff7a59", speed=8), "freq": 14}, {"shape": "box", "x": .5, "y": .48, "w": 520, "h": 110, "fill": "#4a5a70", "color": "#cfd8e3", "label": "passive padding", "at": "@passive"}]}]}, ["c6"]),
  seg(8, "And the idea is older than you might think. The first patent went to Paul Lueg, in 1936. Commercial noise-cancelling headsets arrived in the late 1980s, and some ran straight off aircraft power.", {"transition": "fade", "layers": [{"type": "sky", "preset": "sepia"},
     {"type": "timeline", "y": .4, "items": [{"year": 1936, "label": "Lueg patent"}, {"year": "late 1980s", "label": "first headsets"}, {"year": 2026, "label": "today"}]},
     {"type": "text", "text": "Since *1936*", "y": .2, "size": 110, "font": "serif"}]}, ["c7", "c8"]),
 ],
 "claims": [C("c1", "Sound as pressure wave (ANC article explanation section)"), C("c2", "ANC headphones: built-in microphone measures ambient noise"), C("c3", "Same amplitude, inverted phase (antiphase)"),
  C("c4", "Waves cancel: destructive interference"), C("c5", "ANC best suited for low frequencies; periodic sounds easier to cancel"), C("c6", "Passive treatments more effective at higher frequencies"),
  C("c7", "First patent to Paul Lueg, 1936 (US 2,043,416)"), C("c8", "First commercial ANR headsets late 1980s; powered by NiCad or aircraft power")],
 "sources": [WIKI("Active noise control", "Active_noise_control")],
 "metadata": {"titles": ["How Headphones Delete Noise", "Noise Cancelling Explained in 60 Seconds", "Your Headphones Fight Sound With Sound"],
   "description": "Noise-cancelling headphones remove noise by adding an inverted copy of it. Here is how antiphase and destructive interference work, and why low, steady sounds are easiest to cancel. Simplified model.\n\nSource: Wikipedia, \"Active noise control\" (accessed 25 Dec 2026).\nNarration voice is AI-generated.\n\n#howitworks #science #headphones #shorts"}}

# ------------------------------------------------------------------ 5 Float Town (blocky)
B = "MATH TEST\n7 x 8 = ?"
flt = {"id": "b1-roblox-float-town", "channel": "roblox", "engine": "blocky", "authored_by": "dev-agent; owner-approved original story 2026-12-25", "title": "The Town Where Laughing Makes You Float",
 "voice": {"id": "af_bella"}, "music": {"mood": "bright", "db": -26}, "duration_range": [45, 70],
 "segments": [seg(i + 1, t, pause=p) for i, (t, p) in enumerate([
   ("In this town, if you laugh, you float.", .35), ("Mia found out on her first day of school, when her best friend told the worst joke ever.", .25), ("She giggled. Her feet left the ground.", .3),
   ("By lunch, half the class was floating near the ceiling.", .3), ("The teacher was furious. No laughing until three o'clock!", .3), ("So everyone held it in. All morning. All afternoon.", .35),
   ("Then the principal walked in, tripped over a backpack, and landed face first in a birthday cake.", .5), ("Silence.", .6), ("Then one tiny snort.", .4),
   ("And the whole school floated up into the sky, laughing all the way.", .4), ("The next morning, the mayor banned jokes.", .3),
   ("But on Mia's desk, someone had left a note. It said: Why did the chicken cross the road?", .4), ("Mia smiled... and started to rise.", .3)])],
 "story": {"title": "Float Town", "fps": 30, "style": {"caption": {"size": 50, "y": .725}, "saturate": 1.15},
  "cast": {"mia": {"preset": "girl", "hair": "buns", "shirt": "#ff5fa2"}, "friend": {"preset": "boy", "hat": "cap"}, "teacher": {"preset": "teacher"}, "principal": {"preset": "boss"}, "mayor": {"preset": "mayor", "expr": "angry"}},
  "shots": [
   {"set": "plaza", "mood": "day", "lines": ["In this town,", "if you *laugh,*", "you *float.*"], "cast": {"mia": {"spot": "front", "do": [{"do": "laugh", "at": "if you *laugh,*", "dur": 1.2}, {"expr": "laugh", "at": "if you *laugh,*"}, {"do": "float", "height": 2.2, "at": "you *float.*"}]}},
    "extras": {"walkers": 5}, "camera": {"on": "mia", "shot": "wide", "move": "push"}, "fx": [{"icon": "laugh", "on": "mia", "at": "if you *laugh,*", "dur": 1.0}, {"sparkle": "mia", "at": "you *float.*"}]},
   {"set": "classroom", "setOpts": {"board": B}, "mood": "day", "in": "whip", "lines": ["Mia found out", "on her first day of school,", "when her best friend", "told the *worst joke ever.*"],
    "cast": {"mia": {"spot": "desk2", "expr": "nervous"}, "friend": {"spot": "desk3", "expr": "grin", "do": [{"do": "talk", "at": "when her best friend", "dur": 2}]}},
    "camera": {"on": ["mia", "friend"], "shot": "medium", "move": "push"}, "fx": [{"say": "Knock knock...", "on": "friend", "at": "when her best friend", "dur": 1.4}]},
   {"set": "classroom", "setOpts": {"board": B}, "mood": "day", "lines": ["She *giggled.*", "Her feet left the ground."],
    "cast": {"mia": {"at": [0, 0, 2], "do": [{"do": "laugh", "at": 0, "dur": 1.2}, {"expr": "laugh", "at": 0}, {"do": "float", "height": 2.2, "at": "Her feet left the ground."}]}},
    "camera": {"on": "mia", "shot": "wide", "move": "crane-up"}, "fx": [{"icon": "laugh", "on": "mia", "at": 0.1, "dur": 1.0}, {"punch": 0.15, "at": "Her feet left the ground."}]},
   {"set": "classroom", "setOpts": {"board": B}, "mood": "day", "lines": ["By lunch,", "half the class was floating", "near the *ceiling.*"],
    "cast": {"k1": {"at": [-2, 0, 1], "expr": "laugh", "do": [{"do": "float", "height": 2.2, "at": 0}]}, "k2": {"at": [1.5, 0, 0], "expr": "grin", "do": [{"do": "float", "height": 2.2, "at": 0.3}]}, "mia": {"at": [0, 0, 2], "expr": "happy", "do": [{"do": "float", "height": 2.2, "at": 0}]}},
    "camera": {"on": ["k1", "mia"], "shot": "wide", "angle": "low", "move": "pull"}, "fx": []},
   {"set": "classroom", "setOpts": {"board": B}, "mood": "day", "lines": ["The teacher was *furious.*", "No laughing", "until three o'clock!"],
    "cast": {"teacher": {"spot": "teacher", "expr": "furious", "do": [{"do": "slam", "at": "No laughing", "times": 1}]}}, "camera": {"on": "teacher", "shot": "wide", "move": "push"},
    "fx": [{"sign": {"text": "NO\nLAUGHING", "icon": "laugh", "slash": True}, "at": "No laughing", "until": "end"}]},
   {"set": "classroom", "setOpts": {"board": B}, "mood": "day", "lines": ["So everyone held it in.", "All morning.", "All *afternoon.*"],
    "cast": {"mia": {"spot": "desk2", "expr": "strain", "do": [{"do": "tremble", "at": 0, "dur": 4}]}, "friend": {"spot": "desk3", "expr": "strain", "do": [{"do": "tremble", "at": 0, "dur": 4}]}},
    "camera": {"on": "mia", "shot": "close", "move": "push"}, "fx": [{"icon": "sweat", "on": "mia", "at": "All morning.", "dur": 1.0}, {"icon": "clock", "pos": [.5, .22], "at": "All *afternoon.*", "dur": 1.0}]},
   {"set": "classroom", "setOpts": {"board": B}, "mood": "day", "lines": ["Then the principal walked in,", "tripped over a backpack,", "and landed *face first*", "in a birthday cake."],
    "cast": {"principal": {"at": [2.5, 0, 1], "do": [{"do": "walk", "at": 0, "to": [0, 0, 1.5], "dur": 1.2}, {"do": "fall", "dir": "forward", "at": "tripped over a backpack,", "dur": 1.0, "hold": True}, {"expr": "dizzy", "at": "and landed *face first*"}]}},
    "props": [{"type": "cake", "at": [-1.6, 0, 1.6]}], "camera": {"on": [-0.6, 1.2, 1.5], "shot": "full", "move": "static"}, "fx": [{"shake": 0.12, "at": "and landed *face first*"}]},
   {"set": "classroom", "setOpts": {"board": B}, "mood": "day", "lines": ["*Silence.*"], "cast": {"mia": {"spot": "desk2", "expr": "shock"}, "friend": {"spot": "desk3", "expr": "shock"}},
    "camera": {"on": ["mia", "friend"], "shot": "medium", "move": "static"}, "fx": [{"icon": "dots", "on": "mia", "at": 0.1, "dur": 1.0}]},
   {"set": "classroom", "setOpts": {"board": B}, "mood": "day", "lines": ["Then one tiny *snort.*"], "cast": {"friend": {"spot": "desk3", "expr": "grin", "do": [{"do": "laugh", "at": "Then one tiny *snort.*", "dur": 1.0}]}},
    "camera": {"on": "friend", "shot": "close", "move": "push"}, "fx": [{"icon": "laugh", "on": "friend", "at": "Then one tiny *snort.*", "dur": 0.8}]},
   {"set": "plaza", "mood": "day", "in": "flash", "lines": ["And the whole school", "floated up into the sky,", "laughing all the way."],
    "cast": {"mia": {"at": [0, 0, 6], "expr": "laugh", "do": [{"do": "float", "height": 2.2, "at": 0}, {"do": "laugh", "at": 0, "dur": 3}]}, "friend": {"at": [2, 0, 5], "expr": "laugh", "do": [{"do": "float", "height": 2.2, "at": 0.2}]}, "teacher": {"at": [-2.5, 0, 5], "expr": "laugh", "do": [{"do": "float", "height": 2.2, "at": 0.4}]}},
    "camera": {"on": ["mia", "friend"], "shot": "wide", "angle": "worm", "move": "crane-up"}, "fx": [{"sparkle": "mia", "at": 0.3}]},
   {"set": "plaza", "setOpts": {"stage": True}, "mood": "sunset", "lines": ["The next morning,", "the mayor banned *jokes.*"], "cast": {"mayor": {"spot": "podium", "do": [{"do": "slam", "at": "the mayor banned *jokes.*", "times": 1}]}},
    "crowd": {"n": 14, "rows": 2}, "camera": {"on": "mayor", "shot": "wide", "angle": "low", "move": "push"}, "fx": [{"stamp": "NO JOKES!", "at": "the mayor banned *jokes.*"}]},
   {"set": "classroom", "setOpts": {"board": "NO JOKES\nALLOWED"}, "mood": "day", "lines": ["But on Mia's desk,", "someone had left a note.", "It said:", "Why did the chicken", "cross the *road?*"],
    "cast": {"mia": {"spot": "center", "hold": "paper", "expr": "sus", "do": [{"do": "show", "at": "It said:", "dur": 3}]}}, "camera": {"on": "mia", "shot": "medium", "from": "front", "move": "push"},
    "fx": [{"icon": "question", "on": "mia", "at": "Why did the chicken", "dur": 1.2}]},
   {"set": "classroom", "setOpts": {"board": "NO JOKES\nALLOWED"}, "mood": "day", "lines": ["Mia *smiled...*", "and started to *rise.*"],
    "cast": {"mia": {"at": [0, 0, 2], "expr": "grin", "do": [{"do": "float", "height": 2.2, "at": "and started to *rise.*"}]}}, "camera": {"on": "mia", "shot": "wide", "move": "pull"},
    "fx": [{"glint": "mia", "at": "Mia *smiled...*"}, {"fade": "out", "at": "end", "dur": 0.5}]}]},
 "claims": [], "sources": [],
 "metadata": {"titles": ["The Town Where Laughing Makes You Float", "In This Town, Laughing Is Dangerous", "Don't Laugh or You'll Float Away"],
   "description": "In this town, if you laugh, you float. Mia finds out the hard way.\n\nAn original blocky-animated comedy short. Not affiliated with or endorsed by Roblox Corporation. Narration voice is AI-generated.\n\n#animation #comedy #shorts #blocky"}}

# ------------------------------------------------------------------ 6 Halifax (2 min, landscape)
LS = {"width": 1920, "height": 1080, "fps": 30}
hx = {"id": "b1-history-halifax", "channel": "history", "format": "documentary", "engine": "motion", "authored_by": "dev-agent; owner-approved script 2026-12-25", "title": "Twenty Minutes in Halifax",
 "voice": {"id": "bm_george", "speed": .97}, "music": {"mood": "epic", "db": -25}, "duration_range": [110, 150], "output": {"width": 1920, "height": 1080},
 "story": {**LS, "brand": {"text": "HISTORY, ANIMATED", "x": .03, "y": .06}, "theme": {"accent": "#e8a33d", "serif": True, "grain": .06, "vignette": .45}, "captions": {"y": .86, "size": 50, "maxW": .7}},
 "segments": [
  seg(1, "On the morning of December 6th, 1917, the harbour of Halifax, in Canada, was busy with the traffic of war.", {"source": "Natural Earth; Wikipedia, Halifax Explosion", "layers": [
     {"type": "map", "style": "parchment", "center": [-75, 45], "zoom": 2, "to": {"center": [-63.6, 44.65], "zoom": 5.5}, "moveDur": 4, "markers": [{"lon": -63.6, "lat": 44.65, "label": "Halifax", "at": 3.4}]},
     {"type": "text", "text": "6 December *1917*", "y": .16, "size": 90}]}, ["c1"]),
  seg(2, "The Norwegian ship Imo was leaving. She was empty, heading to New York to collect relief supplies for Belgium. She was running late, and moving faster than the harbour speed limit.", {"transition": "wipe", "camera": {"pan": [[0, 0], [-60, 0]]}, "layers": [
     {"type": "sky", "preset": "dawn"}, {"type": "terrain", "kind": "hills", "layers": 2, "base": .58, "color": "#2b3140", "haze": "#8e8aa0"}, {"type": "sea", "y": .6},
     {"type": "silhouette", "shape": "steamship", "x": .3, "y": .66, "size": 300, "color": "#101318", "move": {"dx": .3}}, {"type": "label", "text": "IMO · Norway", "x": .25, "y": .2, "color": "#4f7cc9"},
     {"type": "label", "kind": "reconstruction", "text": "illustration", "x": .85, "y": .1}]}, ["c2"]),
  seg(3, "Coming the other way was the French cargo ship Mont-Blanc. She was fully loaded with explosives: TNT, picric acid, guncotton, and highly flammable benzol.", {"transition": "wipe", "layers": [
     {"type": "sky", "preset": "dawn"}, {"type": "sea", "y": .6}, {"type": "silhouette", "shape": "steamship", "x": .75, "y": .66, "size": 300, "color": "#1a0e0a", "flip": True, "move": {"dx": -.2}},
     {"type": "label", "text": "MONT-BLANC · France", "x": .72, "y": .2, "color": "#c9453a"},
     {"type": "text", "text": "TNT", "x": .2, "y": .3, "size": 60, "font": "body", "at": "@TNT,"}, {"type": "text", "text": "picric acid", "x": .2, "y": .4, "size": 50, "font": "body", "at": "@picric"},
     {"type": "text", "text": "guncotton", "x": .2, "y": .5, "size": 50, "font": "body", "at": "@guncotton,"}, {"type": "text", "text": "*benzol*", "x": .2, "y": .6, "size": 50, "font": "body", "at": "@benzol."}]}, ["c3"]),
  seg(4, "In the narrows, both captains sounded their whistles, signalling past each other. At 8:45, Imo's bow pushed into Mont-Blanc's side. The collision was slow, about one knot. But barrels of benzol broke open, and sparks lit the vapours.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "day"}, {"type": "sea", "y": .58}, {"type": "silhouette", "shape": "steamship", "x": .3, "y": .64, "size": 280, "color": "#101318", "move": {"dx": .12, "dur": 4}},
     {"type": "silhouette", "shape": "steamship", "x": .7, "y": .64, "size": 280, "color": "#1a0e0a", "flip": True, "move": {"dx": -.1, "dur": 4}},
     {"type": "icon", "name": "clock", "x": .12, "y": .22, "size": 120, "color": "#f1ede4", "at": "@8:45,"}, {"type": "text", "text": "*8:45*", "x": .24, "y": .22, "size": 80, "at": "@8:45,"},
     {"type": "diagram", "parts": [{"shape": "flame", "x": .52, "y": .56, "size": 70, "at": "@sparks"}]}], "sfx": [{"at": "@pushed", "name": "thud"}]}, ["c4", "c5"]),
  seg(5, "Mont-Blanc's crew abandoned ship. Burning, she drifted toward the Halifax waterfront, and came to rest at Pier 6, beside the neighbourhood of Richmond.", {"transition": "fade", "camera": {"zoom": [1, 1.1]}, "layers": [
     {"type": "sky", "preset": "storm"}, {"type": "terrain", "kind": "city", "layers": 2, "base": .6, "color": "#1c1f26", "haze": "#5a5f6b", "windows": False}, {"type": "sea", "y": .62},
     {"type": "silhouette", "shape": "steamship", "x": .55, "y": .68, "size": 260, "color": "#1a0e0a", "move": {"dx": -.08}}, {"type": "diagram", "parts": [{"shape": "flame", "x": .53, "y": .58, "size": 110}]},
     {"type": "particles", "kind": "embers", "count": 60}, {"type": "label", "text": "PIER 6 · RICHMOND", "x": .5, "y": .16, "at": "@Pier"}]}, ["c6"]),
  seg(6, "A few hundred feet away, train dispatcher Vince Coleman was warned about the cargo. He left, then went back to his telegraph, to stop a passenger train heading into the city.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "sepia"}, {"type": "particles", "kind": "dust", "count": 50}, {"type": "text", "text": "Vince *Coleman*", "y": .2, "size": 100},
     {"type": "text", "text": "train dispatcher", "y": .32, "size": 46, "font": "body", "anim": "rise", "at": .6}, {"type": "icon", "name": "warning", "x": .5, "y": .56, "size": 180, "at": "@warned"}]}, ["c7"]),
  seg(7, "His message read: Hold up the train. Ammunition ship afire in harbour making for Pier 6 and will explode. Guess this will be my last message. Good-bye, boys.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "parchment"}, {"type": "document", "title": "Telegraph, 6 Dec 1917", "text": "Hold up the train. Ammunition ship afire in harbour making for Pier 6 and will explode. Guess this will be my last message. *Good-bye, boys.*", "y": .42, "w": .6, "size": 40, "cps": 16},
     {"type": "label", "kind": "reported", "text": "accepted version of the message", "x": .5, "y": .78}]}, ["c8"]),
  seg(8, "At 9:04 and 35 seconds, Mont-Blanc exploded.", {"transition": "flash", "camera": {"shake": 40, "zoom": [1.2, 1]}, "layers": [
     {"type": "sky", "preset": "storm"}, {"type": "particles", "kind": "embers", "count": 200, "speed": 3}, {"type": "diagram", "parts": [{"shape": "flame", "x": .5, "y": .55, "size": 300}]},
     {"type": "text", "text": "*9:04:35*", "y": .2, "size": 130}], "sfx": [{"at": "@exploded.", "name": "impact"}, {"at": "@exploded.", "name": "night_hit"}]}, ["c9"]),
  seg(9, "It was the largest human-made explosion the world had ever seen, about 2.9 kilotons of TNT. Nearly everything within half a mile was obliterated. More than twelve thousand buildings were destroyed or badly damaged. A wave rose as high as eighteen metres. The blast was felt more than two hundred kilometres away.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "ink"},
     {"type": "counter", "from": 0, "to": 2.9, "decimals": 1, "suffix": " kt", "x": .2, "y": .35, "size": 110, "label": "TNT equivalent", "at": "@2.9"},
     {"type": "counter", "from": 0, "to": 12000, "suffix": "+", "x": .5, "y": .35, "size": 110, "label": "buildings damaged", "at": "@twelve", "color": "#f1ede4"},
     {"type": "counter", "from": 0, "to": 18, "suffix": " m", "x": .8, "y": .35, "size": 110, "label": "wave height (max)", "at": "@eighteen"},
     {"type": "counter", "from": 0, "to": 200, "suffix": "+ km", "x": .5, "y": .66, "size": 90, "label": "blast felt", "at": "@felt", "color": "#7fb0d8"}]}, ["c10", "c11"]),
  seg(10, "At least 1,782 people were killed. About nine thousand were injured. Vince Coleman was among the dead. The passenger train he warned, carrying nearly three hundred people, had been stopped outside the city.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "night", "stars": 40}, {"type": "counter", "from": 0, "to": 1782, "x": .3, "y": .3, "size": 140, "label": "killed (at least)"},
     {"type": "counter", "from": 0, "to": 9000, "prefix": "~", "x": .7, "y": .3, "size": 140, "label": "injured", "color": "#f1ede4", "at": "@nine"},
     {"type": "text", "text": "Train No. 10 · ~300 passengers · *stopped*", "y": .64, "size": 54, "font": "body", "at": "@passenger"}]}, ["c12", "c13"]),
  seg(11, "Help began almost immediately. But relief trains racing toward Halifax were slowed by blizzards.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "fog"}, {"type": "particles", "kind": "snow", "count": 300, "speed": 2}, {"type": "terrain", "kind": "forest", "layers": 3, "base": .72, "color": "#2a3038", "haze": "#c9d0d6"},
     {"type": "text", "text": "*Blizzards*", "y": .25, "size": 110, "at": "@blizzards."}]}, ["c14"]),
  seg(12, "It took twenty minutes for a slow collision to become the largest human-made explosion of its time.", {"transition": "fade", "camera": {"zoom": [1, 1.12]}, "layers": [
     {"type": "sky", "preset": "dusk", "stars": 20}, {"type": "sea", "y": .64, "color": "#0a0f1c", "color2": "#1b2338"}, {"type": "terrain", "kind": "city", "layers": 2, "base": .64, "color": "#0c0d14", "haze": "#3b3a52"},
     {"type": "text", "text": "*20* minutes", "y": .28, "size": 130}, {"type": "text", "text": "Halifax · 1917", "y": .44, "size": 56, "font": "body", "anim": "rise", "at": 1}]}, ["c15"]),
 ],
 "claims": [C("c1", "Halifax Explosion, 6 Dec 1917"), C("c2", "SS Imo, Norwegian, chartered by Commission for Relief in Belgium, unladen, above harbour speed limit"),
  C("c3", "SS Mont-Blanc, French, fully loaded with TNT, picric acid, benzol and guncotton"), C("c4", "Both captains blowing whistles; collision at 8:45 at about one knot"),
  C("c5", "Benzol barrels broke; sparks ignited vapours"), C("c6", "Mont-Blanc abandoned, beached at Pier 6 near Richmond"), C("c7", "Vince Coleman, dispatcher, a few hundred feet from Pier 6, returned to telegraph to stop inbound trains"),
  C("c8", "Accepted version of Coleman's message (quoted)"), C("c9", "Exploded at 9:04:35"), C("c10", "Largest human-made explosion at the time, ~2.9 kt TNT"),
  C("c11", "Nearly all structures within half mile obliterated; >12,000 buildings destroyed or badly damaged; tsunami up to 18 m; felt 207 km away"),
  C("c12", "At least 1,782 killed, ~9,000 injured"), C("c13", "Coleman killed; No. 10 train (~300 passengers) stopped at Rockingham before explosion (historians debate role of his message)"),
  C("c14", "Relief trains impeded by blizzards"), C("c15", "~20 minutes between collision (8:45) and explosion (9:04:35)")],
 "sources": [{**WIKI("Halifax Explosion", "Halifax_Explosion")}, {"id": "s2", "title": "Vince Coleman (train dispatcher)", "publisher": "Wikipedia", "url": "https://en.wikipedia.org/wiki/Vince_Coleman_(train_dispatcher)", "accessed": "2026-12-25", "tier": "tertiary"}],
 "metadata": {"titles": ["Twenty Minutes in Halifax: The 1917 Explosion", "The Largest Explosion Before the Atomic Age", "How a Slow Collision Destroyed a City"],
   "description": "On 6 December 1917, two ships collided in Halifax harbour. Twenty minutes later, the French cargo ship Mont-Blanc exploded, killing at least 1,782 people. This is the story of those twenty minutes, and of train dispatcher Vince Coleman.\n\nSources: Wikipedia, \"Halifax Explosion\"; Wikipedia, \"Vince Coleman (train dispatcher)\" (accessed 25 Dec 2026). Ship scenes are illustrations.\nNarration voice is AI-generated.\n\n#history #halifax #1917 #documentary"}}
for c in hx["claims"]:
    if c["id"] in ("c7", "c8", "c13"): c["sources"] = ["s2"]

# ---- voice direction (owner request: natural, situation-aware, suspense where it fits)
emu["voice"].update(fx="warm", sentence_pause=.22, speed=1.05)
unemp["voice"].update(speed=.9, sentence_pause=.35)
for x in unemp["segments"]: x["pause"] = .6
dy["voice"].update(speed=1.12, sentence_pause=.26, fx="suspense")
anc["voice"].update(sentence_pause=.24)
flt["voice"].update(speed=.9, sentence_pause=.32)
for x in flt["segments"]: x["pause"] = max(x["pause"], .45)
hx["voice"].update(sentence_pause=.24, fx="documentary", speed=1.06)
def slow(script, ids, sp):
    for x in script["segments"]:
        if x["id"] in ids: x["speed"] = sp
slow(dy, ("n1", "n6", "n9"), 1.0); slow(hx, ("n7", "n8", "n12"), .96); slow(emu, ("n8",), .92); slow(flt, ("n8", "n9", "n13"), .88)
for x in dy["segments"]: x["pause"] = .4 if x["id"] in ("n1", "n3", "n5", "n8") else .25
for x in hx["segments"]: x["pause"] = .6 if x["id"] in ("n7", "n8", "n10") else .28
for c in hx["segments"]:
    for L in c.get("scene", {}).get("layers", []):
        if L.get("type") == "label" and L.get("y") == .78: L["y"] = .7
        if L.get("type") == "document" and L.get("y") == .42: L["y"] = .38
for s in (emu, unemp, dy, anc, flt, hx):
    d = OUT / s["id"]; d.mkdir(parents=True, exist_ok=True); (d / "script.json").write_text(json.dumps(s, indent=1, ensure_ascii=False), encoding="utf-8"); print(d)
