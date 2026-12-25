"""Batch 2 (owner-approved 2026-12-25, "approved all"): builds output/batch2/<slug>/script.json for all six videos.
Narration text is exactly the approved text in SCRIPTS_FOR_APPROVAL.md (batch 2). Voice = channel voice block (Chatterbox narrator)."""
import copy, csv, datetime as dt, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / "output" / "batch2"
ACC = "2026-12-25"
WIKI = lambda title, slug, sid="s1": {"id": sid, "title": title, "publisher": "Wikipedia", "url": f"https://en.wikipedia.org/wiki/{slug}", "accessed": ACC, "tier": "tertiary", "note": "facts confirmed against article text on access date"}
C = lambda cid, text, typ="fact": {"id": cid, "text": text, "type": typ, "sources": ["s1"], "status": "checked-tertiary"}
SHORT = {"width": 1080, "height": 1920, "fps": 30}
LS = {"width": 1920, "height": 1080, "fps": 30}

# Batch 2 was delivered with the original single narrator: pinned here so re-runs never re-voice it
# (channel files now carry "profile": "auto" for new batches; batch 3+ should use the channel block).
LEGACY_VOICE = {"id": "am_michael", "speed": 1.0, "provider": "chatterbox", "ref": "assets/voices/narrator_young_male_ref.wav", "fx": "studio", "fallback_id": "am_michael", "sentence_pause": 0.22}
def voice(channel, mood, **kw):
    v = copy.deepcopy(LEGACY_VOICE); v["default_mood"] = mood; v.update(kw); return v

def seg(i, text, scene=None, claims=(), pause=.3, **kw):
    d = {"id": f"n{i}", "text": text, "pause": pause, "claims": list(claims), **kw}
    if scene: d["scene"] = scene
    return d

# ------------------------------------------------------------------ 1 Dancing plague
dp = {"id": "b2-history-dancing-plague", "channel": "history", "engine": "motion", "authored_by": "dev-agent; owner-approved script 2026-12-25", "title": "The Summer a City Couldn't Stop Dancing",
 "voice": voice("history", "mystery"), "music": {"mood": "warm", "db": -25}, "duration_range": [50, 70],
 "story": {**SHORT, "brand": {"text": "HISTORY, ANIMATED"}, "theme": {"accent": "#e8a33d", "accent2": "#c9453a", "serif": True, "grain": .07, "vignette": .45}, "captions": {"y": .74, "size": 68}},
 "segments": [
  seg(1, "In July 1518, in the city of Strasbourg, a woman stepped into the street and started to dance.", {"source": "Wikipedia, Dancing plague of 1518", "camera": {"zoom": [1, 1.1]}, "layers": [
     {"type": "sky", "preset": "dusk"}, {"type": "terrain", "kind": "city", "layers": 2, "base": .66, "color": "#1d1410", "haze": "#7a4a3a"},
     {"type": "silhouette", "shape": "person", "x": .5, "y": .68, "size": 300, "color": "#140d0a", "walk": True},
     {"type": "text", "text": "*1518*", "y": .18, "size": 150}, {"type": "text", "text": "Strasbourg", "y": .3, "size": 70, "font": "body", "at": "@Strasbourg,"}]}, ["c1"]),
  seg(2, "And she didn't stop.", {"transition": "flash", "camera": {"zoom": [1.1, 1.2]}, "layers": [
     {"type": "sky", "preset": "night", "stars": 60}, {"type": "terrain", "kind": "city", "layers": 2, "base": .66, "color": "#0c0a12", "haze": "#3a2a4a"},
     {"type": "silhouette", "shape": "person", "x": .5, "y": .68, "size": 300, "color": "#06050a", "walk": True}, {"type": "text", "text": "She didn't *stop*", "y": .24, "size": 110}]}, ["c1"], pause=.45),
  seg(3, "According to most accounts, her name was Frau Troffea. She kept dancing for about a week, stopping only to sleep.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "parchment"}, {"type": "document", "title": "Strasbourg, July 1518", "text": "Frau *Troffea*: dancing for about a week.", "y": .3, "size": 52},
     {"type": "label", "kind": "reported", "text": "most accounts", "x": .5, "y": .52, "at": "@accounts,"}, {"type": "counter", "from": 0, "to": 7, "suffix": " days", "y": .6, "size": 90, "label": "about a week", "at": "@week,"}]}, ["c2"]),
  seg(4, "Within days, more than thirty people had joined her.", {"transition": "wipe", "layers": [
     {"type": "sky", "preset": "day"}, {"type": "terrain", "kind": "city", "layers": 2, "base": .68, "color": "#4a3628", "haze": "#c9a27a", "windows": False},
     {"type": "silhouette", "shape": "crowd", "x": .5, "y": .7, "size": 220, "count": 6, "color": "#2a1c12"}, {"type": "counter", "from": 1, "to": 30, "prefix": "30+", "y": .25, "size": 1, "label": "", "at": 0},
     {"type": "text", "text": "*30+* dancers", "y": .25, "size": 120, "at": "@thirty"}]}, ["c3"]),
  seg(5, "By August, somewhere between fifty and four hundred people were dancing in the streets.", {"transition": "wipe", "camera": {"zoom": [1, 1.12]}, "layers": [
     {"type": "sky", "preset": "dusk"}, {"type": "terrain", "kind": "city", "layers": 3, "base": .7, "color": "#1d120c", "haze": "#a0644a"},
     {"type": "silhouette", "shape": "crowd", "x": .5, "y": .72, "size": 240, "count": 12, "color": "#120a06"},
     {"type": "text", "text": "*50 to 400*", "y": .22, "size": 130, "at": "@fifty"}, {"type": "label", "kind": "reported", "text": "estimates vary", "x": .5, "y": .34, "at": "@hundred"}]}, ["c4"]),
  seg(6, "The city's physicians had a remedy: let them dance it out.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "parchment"}, {"type": "document", "title": "Physicians' advice", "text": "Remedy: let them *dance it out*.", "y": .32, "size": 54}]}, ["c5"]),
  seg(7, "There are even claims that halls were prepared, and musicians hired to keep them going.", {"transition": "wipe", "layers": [
     {"type": "sky", "preset": "sepia"}, {"type": "silhouette", "shape": "house", "x": .5, "y": .66, "size": 420, "color": "#2b1d12"},
     {"type": "label", "kind": "unverified", "text": "claim", "x": .5, "y": .16}, {"type": "text", "text": "Halls & *musicians*", "y": .28, "size": 96, "at": "@musicians"}]}, ["c6"]),
  seg(8, "It backfired. The council banned public dancing, and the dancers were sent to the shrine of Saint Vitus.", {"transition": "flash", "layers": [
     {"type": "sky", "preset": "storm"}, {"type": "silhouette", "shape": "temple", "x": .5, "y": .68, "size": 380, "color": "#15191f"},
     {"type": "text", "text": "It *backfired*", "y": .18, "size": 110}, {"type": "label", "kind": "verified", "text": "dancing banned", "x": .5, "y": .3, "at": "@banned"},
     {"type": "text", "text": "Shrine of Saint Vitus", "y": .4, "size": 58, "font": "body", "at": "@shrine"}]}, ["c7"]),
  seg(9, "By early September, the outbreak began to fade.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "dawn"}, {"type": "terrain", "kind": "city", "layers": 2, "base": .68, "color": "#1d2b3a", "haze": "#8e8aa0", "windows": False},
     {"type": "timeline", "y": .3, "items": [{"year": "July", "label": "first dancer"}, {"year": "August", "label": "50–400"}, {"year": "September", "label": "fades"}]}]}, ["c8"]),
  seg(10, "Did people dance to death? Some later accounts say so. But the city's records from the time don't mention any deaths.", {"transition": "wipe", "layers": [
     {"type": "sky", "preset": "ink"}, {"type": "icon", "name": "question", "x": .5, "y": .2, "size": 160},
     {"type": "label", "kind": "unverified", "text": "later accounts: deaths", "x": .5, "y": .38, "at": "@later"}, {"type": "label", "kind": "verified", "text": "records of the time: no deaths", "x": .5, "y": .48, "at": "@records"}]}, ["c9"]),
  seg(11, "The most popular explanation today is mass psychogenic illness, possibly driven by extreme stress. But no one knows for sure.", {"transition": "fade", "camera": {"zoom": [1, 1.15]}, "layers": [
     {"type": "sky", "preset": "night", "stars": 120}, {"type": "terrain", "kind": "city", "layers": 2, "base": .72, "color": "#05060a", "haze": "#2a2a40"},
     {"type": "label", "kind": "hypothesis", "text": "leading hypothesis", "x": .5, "y": .16}, {"type": "text", "text": "Mass *psychogenic* illness?", "y": .28, "size": 90, "at": "@psychogenic"},
     {"type": "text", "text": "No one knows for sure", "y": .42, "size": 60, "font": "body", "at": "@knows"}]}, ["c10"]),
 ],
 "claims": [C("c1", "Dancing plague of 1518, Strasbourg, began July 1518 when a woman began to dance in the street"), C("c2", "Frau Troffea (most accounts), danced for about a week, stopping only to sleep"),
  C("c3", "More than thirty people joined within days"), C("c4", "By August, 50 to 400 dancers (estimates)"), C("c5", "Physicians recommended letting them dance it out"),
  C("c6", "Claims that halls were opened/prepared and musicians hired"), C("c7", "Council banned public dancing; dancers sent to shrine of St Vitus"), C("c8", "Outbreak faded by early September"),
  C("c9", "Later sources claim deaths; contemporary city records do not mention deaths"), C("c10", "Popular modern explanation: mass psychogenic illness, possibly stress-induced; uncertain", "hypothesis")],
 "sources": [WIKI("Dancing plague of 1518", "Dancing_plague_of_1518")],
 "metadata": {"titles": ["The Summer a City Couldn't Stop Dancing", "The Dancing Plague of 1518", "In 1518, a Whole City Danced for Weeks"],
   "description": "In July 1518, a woman in Strasbourg started dancing in the street and didn't stop. Within weeks, dozens or even hundreds had joined her. Here is what the records say, and what remains uncertain.\n\nSource: Wikipedia, \"Dancing plague of 1518\" (accessed 25 Dec 2026). Claims and hypotheses are labelled. Visuals are illustrations.\nNarration voice is AI-generated.\n\n#history #dancingplague #strasbourg #shorts"}}
# segment 4 counter placeholder is redundant: drop it
dp["segments"][3]["scene"]["layers"] = [L for L in dp["segments"][3]["scene"]["layers"] if L["type"] != "counter"]

# ------------------------------------------------------------------ 2 Mortgage (data)
rows = [(d, float(v)) for d, v in list(csv.reader(open(ROOT / "work" / "data" / "MORTGAGE30US.csv")))[1:] if v not in (".", "")]
m = dict(rows); last_d, last_v = rows[-1]
pay = lambda rate, P=300000, n=360: P * (rate / 1200) / (1 - (1 + rate / 1200) ** -n)
since20 = [(d, v) for d, v in rows if d >= "2020-01-01"]
lo, hi = min(since20, key=lambda x: x[1]), max(since20, key=lambda x: x[1])
assert (last_d, last_v) == ("2026-12-24", 7.21) and m["2025-12-24"] == 6.18 and lo == ("2021-01-07", 2.65) and hi == ("2023-10-26", 7.79)
p_now, p_then = pay(7.21), pay(6.18)
assert round(p_now) == 2038 and round(p_then) == 1834 and round(p_now - p_then) == 205
SRC = "Freddie Mac PMMS via FRED (MORTGAGE30US)"
yr = [(d, v) for d, v in rows if d >= "2025-12-24"]
# monthly sample (first reading of each month) for the line since 2020
monthly, seen = [], set()
for d, v in since20:
    if d[:7] not in seen: seen.add(d[:7]); monthly.append(v)
mort = {"id": "b2-business-mortgage", "channel": "business", "engine": "motion", "authored_by": "dev-agent; owner-approved script 2026-12-25; numbers computed from data", "title": "Mortgage Rates Are 7.21%",
 "voice": voice("business", "conversational"), "music": {"mood": "bright", "db": -27}, "duration_range": [45, 70], "freshness_deadline": "next Freddie Mac PMMS release (weekly, Thursday)",
 "story": {**SHORT, "brand": {"text": "MONEY, MAPPED"}, "theme": {"accent": "#ffcf3f", "accent2": "#4fa3ff", "grain": .03, "vignette": .3}, "captions": {"y": .75, "size": 64}},
 "segments": [
  seg(1, "The average 30-year fixed mortgage rate in the US is 7.21 percent, as of December 24th, 2026.", {"source": f"{SRC}, week of 24 Dec 2026", "layers": [{"type": "sky", "preset": "studio"},
     {"type": "label", "kind": "reported", "text": "data as of 24 Dec 2026", "x": .5, "y": .15}, {"type": "counter", "from": 5, "to": 7.21, "decimals": 2, "suffix": "%", "y": .33, "size": 240, "label": "30-year fixed, US average"},
     {"type": "icon", "name": "up", "x": .5, "y": .55, "size": 110, "color": "#ff6b5a", "at": "@percent,"}]}, ["c1"]),
  seg(2, "A year ago, it was 6.18 percent.", {"transition": "wipe", "layers": [{"type": "sky", "preset": "studio"},
     {"type": "bars", "title": "30-year fixed rate, %", "x": .16, "y": .26, "w": .68, "h": .32, "decimals": 2, "suffix": "%", "highlight": 1, "data": [{"label": "Dec 2025", "value": 6.18}, {"label": "Dec 2026", "value": 7.21}], "source": SRC, "asOf": "24 Dec 2026"}]}, ["c2"]),
  seg(3, "Here's why that matters. On a 300 thousand dollar loan, the monthly payment for principal and interest is about 2,038 dollars at today's rate.", {"transition": "fade", "layers": [{"type": "sky", "preset": "ink"},
     {"type": "label", "kind": "illustrative", "text": "illustrative example", "x": .5, "y": .14}, {"type": "text", "text": "$300,000 loan · 30 years", "y": .24, "size": 64, "font": "body"},
     {"type": "counter", "from": 0, "to": 2038, "prefix": "$", "y": .42, "size": 170, "label": "per month at 7.21%", "at": "@2038"}]}, ["c3"]),
  seg(4, "At last year's rate, it was about 1,834. That's roughly 205 dollars more, every month.", {"transition": "wipe", "layers": [{"type": "sky", "preset": "ink"},
     {"type": "bars", "title": "Monthly payment, $ (illustrative)", "x": .16, "y": .2, "w": .68, "h": .28, "decimals": 0, "prefix": "$", "highlight": 1, "data": [{"label": "at 6.18%", "value": round(p_then)}, {"label": "at 7.21%", "value": round(p_now)}], "source": "computed", "asOf": "24 Dec 2026"},
     {"type": "text", "text": "*+$205* a month", "y": .6, "size": 100, "at": "@205"}]}, ["c4"]),
  seg(5, "For perspective: in January 2021, the rate hit a low of 2.65 percent. In October 2023, it reached 7.79 percent, the highest point since 2020.", {"transition": "zoom", "layers": [{"type": "sky", "preset": "studio"},
     {"type": "line", "title": "30-year fixed rate since 2020, %", "x": .14, "y": .22, "w": .76, "h": .3, "suffix": "%", "decimals": 0, "min": 0, "max": 9, "series": [{"values": monthly, "endLabel": "7.21%"}],
      "xlabels": ["2020", "", "", "", "", "", "2026"], "source": SRC, "asOf": "24 Dec 2026", "drawDur": 3},
     {"type": "text", "text": "Low *2.65%* · Jan 2021", "y": .6, "size": 52, "font": "body", "at": "@2.65"}, {"type": "text", "text": "High *7.79%* · Oct 2023", "y": .66, "size": 52, "font": "body", "at": "@7.79"}]}, ["c5", "c6"]),
  seg(6, "These are weekly averages from Freddie Mac's mortgage survey. Your own rate will differ.", {"transition": "fade", "layers": [{"type": "sky", "preset": "studio"},
     {"type": "text", "text": "Weekly *averages*", "y": .28, "size": 110}, {"type": "text", "text": "Freddie Mac Primary Mortgage Market Survey", "y": .4, "size": 42, "font": "body", "anim": "rise", "at": .5},
     {"type": "label", "kind": "reported", "text": "your rate will differ", "x": .5, "y": .52, "at": "@differ."}]}, ["c7"]),
  seg(7, "This is data, not financial advice.", {"transition": "fade", "layers": [{"type": "sky", "preset": "studio"},
     {"type": "text", "text": "Data, not *advice*", "y": .34, "size": 110}, {"type": "text", "text": "Source: Freddie Mac via FRED", "y": .46, "size": 44, "font": "body", "anim": "rise", "at": .4}]}),
 ],
 "claims": [dict(id="c1", type="data", text="MORTGAGE30US 2026-12-24 = 7.21%", sources=["s1"], status="computed", unit="percent", geo="US", as_of="2026-12-24"),
  dict(id="c2", type="data", text="MORTGAGE30US 2025-12-24 = 6.18%", sources=["s1"], status="computed"),
  dict(id="c3", type="data", text="Payment on $300k, 360 months, 7.21% = $2,038.40 (standard amortisation formula)", sources=["s1"], status="computed"),
  dict(id="c4", type="data", text="At 6.18% = $1,833.52; difference $204.88", sources=["s1"], status="computed"),
  dict(id="c5", type="data", text="Min since 2020: 2.65% on 2021-01-07", sources=["s1"], status="computed"), dict(id="c6", type="data", text="Max since 2020: 7.79% on 2023-10-26", sources=["s1"], status="computed"),
  dict(id="c7", type="data", text="Series is weekly average from Freddie Mac PMMS", sources=["s1"], status="computed")],
 "sources": [{"id": "s1", "title": "30-Year Fixed Rate Mortgage Average in the United States (MORTGAGE30US)", "publisher": "Freddie Mac via FRED, Federal Reserve Bank of St. Louis", "url": "https://fred.stlouisfed.org/series/MORTGAGE30US", "accessed": ACC, "tier": "primary data"}],
 "metadata": {"titles": ["Mortgage Rates Are 7.21%", "What 7.21% Mortgage Rates Cost You Each Month", "US Mortgage Rates: One Year Later"],
   "description": "The average 30-year fixed mortgage rate in the US was 7.21% in the week of 24 December 2026, up from 6.18% a year earlier. On an illustrative $300,000 loan, that is about $205 more per month in principal and interest.\n\nSource: Freddie Mac, 30-Year Fixed Rate Mortgage Average in the United States (MORTGAGE30US), via FRED, Federal Reserve Bank of St. Louis (accessed 25 Dec 2026). Payment figures computed with the standard amortisation formula.\nThis is data, not financial advice. Narration voice is AI-generated.\n\n#economy #mortgage #housing #shorts"}}

# ------------------------------------------------------------------ 3 Voynich
PAGE = lambda x, y, w=520, h=640, fill="#e2d2b0": {"shape": "box", "x": x, "y": y, "w": w, "h": h, "radius": 8, "color": "#6b4a2b", "fill": fill}
vy = {"id": "b2-mystery-voynich", "channel": "mystery", "engine": "motion", "authored_by": "dev-agent; owner-approved script 2026-12-25", "title": "The Book No One Can Read",
 "voice": voice("mystery", "mystery"), "music": {"mood": "mystery", "db": -24}, "duration_range": [50, 75],
 "story": {**SHORT, "brand": {"text": "THE UNEXPLAINED FILE"}, "theme": {"accent": "#7ee0d0", "accent2": "#8e6cff", "serif": True, "grain": .07, "vignette": .55}, "captions": {"y": .75, "size": 66}},
 "segments": [
  seg(1, "There is a book in a library at Yale University that no one in the world can read.", {"source": "Wikipedia, Voynich manuscript", "camera": {"zoom": [1, 1.12]}, "layers": [
     {"type": "sky", "preset": "ink"}, {"type": "particles", "kind": "dust", "count": 60}, {"type": "diagram", "parts": [PAGE(.5, .38)]},
     {"type": "text", "text": "?  ?  ?", "y": .38, "size": 110, "color": "#6b4a2b"}, {"type": "text", "text": "No one can *read* it", "y": .16, "size": 90, "at": "@read."}]}, ["c1"]),
  seg(2, "It's called the Voynich manuscript. Around two hundred and forty pages, handwritten in an undeciphered script nicknamed Voynichese, and filled with drawings of plants, stars, and strange bathing figures.", {"transition": "wipe", "layers": [
     {"type": "sky", "preset": "parchment"}, {"type": "text", "text": "The *Voynich* manuscript", "y": .14, "size": 80},
     {"type": "counter", "from": 0, "to": 240, "prefix": "~", "y": .27, "size": 120, "label": "pages", "at": "@forty"},
     {"type": "text", "text": "plants", "x": .25, "y": .5, "size": 56, "font": "body", "at": "@plants,"}, {"type": "text", "text": "stars", "x": .5, "y": .5, "size": 56, "font": "body", "at": "@stars,"},
     {"type": "text", "text": "*bathers*", "x": .75, "y": .5, "size": 56, "font": "body", "at": "@bathing"}, {"type": "label", "kind": "verified", "text": "undeciphered", "x": .5, "y": .62, "at": "@undeciphered"}]}, ["c2", "c3"]),
  seg(3, "In 2009, radiocarbon tests at the University of Arizona dated its parchment to between 1404 and 1438.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "blueprint"}, {"type": "label", "kind": "verified", "text": "radiocarbon dating, 2009", "x": .5, "y": .16},
     {"type": "timeline", "y": .36, "items": [{"year": 1404, "label": "earliest"}, {"year": 1438, "label": "latest"}]}, {"type": "text", "text": "University of Arizona", "y": .52, "size": 54, "font": "body", "at": "@Arizona"}]}, ["c4"]),
  seg(4, "It's named after Wilfrid Voynich, a book dealer who bought it in 1912. Its first confirmed owner was a seventeenth-century alchemist in Prague.", {"transition": "wipe", "layers": [
     {"type": "sky", "preset": "sepia"}, {"type": "particles", "kind": "dust", "count": 40},
     {"type": "timeline", "y": .3, "items": [{"year": "1600s", "label": "alchemist, Prague"}, {"year": 1912, "label": "Voynich buys it"}, {"year": "today", "label": "Yale"}]},
     {"type": "text", "text": "Wilfrid *Voynich*", "y": .5, "size": 80, "at": "@Voynich,"}]}, ["c5", "c6"]),
  seg(5, "Since then, it has beaten some of the best codebreakers who ever lived. American and British experts from both World Wars tried.", {"transition": "flash", "layers": [
     {"type": "sky", "preset": "ink"}, {"type": "diagram", "parts": [{"shape": "gear", "x": .35, "y": .36, "r": 110, "teeth": 12, "speed": .4, "color": "#7ee0d0"}, {"shape": "gear", "x": .6, "y": .44, "r": 80, "teeth": 9, "speed": -.55, "color": "#8e6cff"}]},
     {"type": "text", "text": "*Codebreakers*", "y": .16, "size": 100}, {"type": "text", "text": "World War I · World War II", "y": .6, "size": 52, "font": "body", "at": "@Wars"}]}, ["c7"]),
  seg(6, "William and Elizebeth Friedman. John Tiltman. Prescott Currier. All unsuccessful.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "ink"}, {"type": "text", "text": "William & Elizebeth Friedman", "y": .2, "size": 60, "font": "body", "at": "@William"},
     {"type": "text", "text": "John Tiltman", "y": .3, "size": 60, "font": "body", "at": "@John"}, {"type": "text", "text": "Prescott Currier", "y": .4, "size": 60, "font": "body", "at": "@Prescott"},
     {"type": "icon", "name": "cross", "x": .5, "y": .56, "size": 130, "color": "#e4572e", "at": "@unsuccessful."}]}, ["c7"], pause=.4),
  seg(7, "Many people have claimed to crack it. None of those solutions has been independently verified.", {"transition": "wipe", "layers": [
     {"type": "sky", "preset": "fog"}, {"type": "diagram", "parts": [PAGE(.5, .38, 480, 560)]},
     {"type": "label", "kind": "unverified", "text": "claimed solutions", "x": .5, "y": .3, "at": "@claimed"}, {"type": "label", "kind": "unverified", "text": "none verified", "x": .5, "y": .44, "at": "@None"}]}, ["c8"]),
  seg(8, "Is it a lost language? A cipher? An elaborate hoax?", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "night", "stars": 90}, {"type": "label", "kind": "hypothesis", "text": "open questions", "x": .5, "y": .14},
     {"type": "text", "text": "Lost *language*?", "y": .28, "size": 80, "at": "@language?"}, {"type": "text", "text": "A *cipher*?", "y": .4, "size": 80, "at": "@cipher?"}, {"type": "text", "text": "A *hoax*?", "y": .52, "size": 80, "at": "@hoax?"}]}, ["c9"], pause=.45),
  seg(9, "Around six hundred years later, the book is still keeping its secret.", {"transition": "fade", "camera": {"zoom": [1, 1.15]}, "layers": [
     {"type": "sky", "preset": "ink"}, {"type": "particles", "kind": "dust", "count": 60}, {"type": "diagram", "parts": [PAGE(.5, .38)]},
     {"type": "icon", "name": "question", "x": .5, "y": .38, "size": 220, "color": "#6b4a2b", "at": "@secret."}]}, ["c4"]),
 ],
 "claims": [C("c1", "Held at Yale University's Beinecke Rare Book & Manuscript Library; undeciphered"), C("c2", "About 240 pages, handwritten in unknown script ('Voynichese')"),
  C("c3", "Illustrations: plants (herbal), astronomical/astrological, 'balneological' bathing figures"), C("c4", "2009 University of Arizona radiocarbon dating of vellum: 1404–1438"),
  C("c5", "Named after Wilfrid Voynich, book dealer who bought it in 1912"), C("c6", "Earliest confirmed owner: Georg Baresch, 17th-century alchemist in Prague"),
  C("c7", "Studied by WWI/WWII codebreakers incl. William & Elizebeth Friedman, John Tiltman, Prescott Currier; none succeeded"),
  C("c8", "Many claimed decipherments; none independently verified"), C("c9", "Hypotheses: natural language, cipher, hoax", "hypothesis")],
 "sources": [WIKI("Voynich manuscript", "Voynich_manuscript")],
 "metadata": {"titles": ["The Book No One Can Read", "The Voynich Manuscript: 600 Years Undeciphered", "Codebreakers Couldn't Crack This Book"],
   "description": "A 15th-century book at Yale is written in a script no one has ever deciphered. Radiocarbon dating puts its parchment between 1404 and 1438, and the best codebreakers of both World Wars failed to read it.\n\nSource: Wikipedia, \"Voynich manuscript\" (accessed 25 Dec 2026). Theories are labelled as questions. Visuals are illustrations, not images of the manuscript.\nNarration voice is AI-generated.\n\n#mystery #voynich #unsolved #shorts"}}

# ------------------------------------------------------------------ 4 GPS
SAT = lambda x, y, at=None: {"shape": "box", "x": x, "y": y, "w": 70, "h": 40, "radius": 6, "color": "#cfd8e3", "fill": "#ffb400", **({"at": at} if at else {})}
gps = {"id": "b2-engineering-gps", "channel": "engineering", "engine": "motion", "authored_by": "dev-agent; owner-approved script 2026-12-25", "title": "How Your Phone Knows Where You Are",
 "voice": voice("engineering", "conversational"), "music": {"mood": "bright", "db": -28}, "duration_range": [50, 70],
 "story": {**SHORT, "brand": {"text": "HOW IT WORKS"}, "theme": {"accent": "#ffb400", "accent2": "#45b7ff", "grain": .03, "vignette": .3}, "captions": {"y": .76, "size": 64}},
 "segments": [
  seg(1, "Your phone knows exactly where you are, thanks to clocks in space.", {"source": "Wikipedia, Global Positioning System", "camera": {"zoom": [1.1, 1]}, "layers": [
     {"type": "sky", "preset": "space", "stars": 160}, {"type": "diagram", "parts": [{"shape": "planet", "x": .5, "y": .44, "r": 200, "color": "#3f7fd8"}, {"shape": "orbit", "x": .5, "y": .44, "rx": 380, "ry": 140, "speed": .25}]},
     {"type": "icon", "name": "clock", "x": .5, "y": .16, "size": 130, "color": "#ffb400", "at": "@clocks"}]}, ["c1"]),
  seg(2, "About thirty satellites circle the Earth, around twenty thousand kilometres up. Each one goes around twice a day.", {"transition": "wipe", "layers": [
     {"type": "sky", "preset": "space", "stars": 120}, {"type": "diagram", "parts": [{"shape": "planet", "x": .5, "y": .42, "r": 150, "color": "#3f7fd8"},
       {"shape": "orbit", "x": .5, "y": .42, "rx": 360, "ry": 130, "speed": .5}, {"shape": "orbit", "x": .5, "y": .42, "rx": 300, "ry": 220, "speed": .5, "phase": 2}, {"shape": "orbit", "x": .5, "y": .42, "rx": 400, "ry": 80, "speed": .5, "phase": 4}]},
     {"type": "counter", "from": 0, "to": 30, "prefix": "~", "x": .5, "y": .13, "size": 110, "label": "satellites", "at": "@thirty"},
     {"type": "counter", "from": 0, "to": 20000, "prefix": "~", "suffix": " km", "y": .62, "size": 80, "label": "altitude", "at": "@kilometres"},
     {"type": "label", "kind": "simplified", "text": "not to scale", "x": .82, "y": .7}]}, ["c2", "c3"]),
  seg(3, "They carry very stable atomic clocks, and constantly broadcast the time and their position.", {"transition": "wipe", "layers": [
     {"type": "sky", "preset": "blueprint"}, {"type": "diagram", "parts": [SAT(.5, .3), {"shape": "wave", "x": .5, "y": .45, "w": 600, "amp": 30, "freq": 5, "speed": 4, "color": "#45b7ff", "at": "@broadcast"}]},
     {"type": "icon", "name": "clock", "x": .3, "y": .3, "size": 100, "color": "#ffb400", "at": "@atomic"}, {"type": "text", "text": "time + *position*", "y": .6, "size": 80, "at": "@broadcast"}]}, ["c4"]),
  seg(4, "Your phone listens. The delay between when a signal is sent and when it arrives tells your phone how far away that satellite is.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "blueprint"}, {"type": "diagram", "parts": [SAT(.5, .14), {"shape": "box", "x": .5, "y": .56, "w": 70, "h": 120, "radius": 12, "color": "#cfd8e3", "fill": "#14385f"},
       {"shape": "arrow", "from": [.5, .18], "to": [.5, .5], "color": "#45b7ff", "anim": "flow", "at": "@signal"}]},
     {"type": "text", "text": "delay → *distance*", "x": .5, "y": .35, "size": 64, "at": "@far"}, {"type": "label", "kind": "simplified", "text": "simplified model", "x": .5, "y": .68}]}, ["c5"]),
  seg(5, "With distances from several satellites, there is only one point where they all agree. That's you.", {"transition": "wipe", "layers": [
     {"type": "sky", "preset": "blueprint"}, {"type": "diagram", "parts": [
       {"shape": "circle", "x": .38, "y": .36, "r": 200, "stroke": "#45b7ff", "lw": 5, "fill": "rgba(0,0,0,0)"}, {"shape": "circle", "x": .62, "y": .36, "r": 200, "stroke": "#ffb400", "lw": 5, "fill": "rgba(0,0,0,0)", "at": "@several"},
       {"shape": "circle", "x": .5, "y": .55, "r": 200, "stroke": "#3ddc84", "lw": 5, "fill": "rgba(0,0,0,0)", "at": "@satellites,"}, {"shape": "circle", "x": .5, "y": .4, "r": 22, "fill": "#ffffff", "at": "@you."}]},
     {"type": "text", "text": "That's *you*", "y": .14, "size": 100, "at": "@you."}]}, ["c6"]),
  seg(6, "But your phone's clock isn't perfect. So it needs at least four satellites: three for your position, and one more to work out its own clock error.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "blueprint"}, {"type": "counter", "from": 0, "to": 4, "y": .22, "size": 200, "label": "satellites minimum", "at": "@four"},
     {"type": "text", "text": "3 → *position*", "y": .44, "size": 70, "at": "@three"}, {"type": "text", "text": "+1 → *clock error*", "y": .54, "size": 70, "at": "@error."}]}, ["c7"]),
  seg(7, "And here's the wild part. Because of Einstein's relativity, the satellite clocks run about 38 microseconds faster per day than clocks on Earth. GPS is designed to correct for that.", {"transition": "zoom", "layers": [
     {"type": "sky", "preset": "deep", "stars": 120}, {"type": "diagram", "parts": [{"shape": "planet", "x": .5, "y": .62, "r": 90, "color": "#3f7fd8"}, {"shape": "orbit", "x": .5, "y": .62, "rx": 300, "ry": 90, "speed": .5}]}, {"type": "text", "text": "*Relativity*", "y": .16, "size": 110},
     {"type": "counter", "from": 0, "to": 38, "suffix": " μs", "y": .34, "size": 160, "label": "faster per day", "at": "@38"}, {"type": "label", "kind": "verified", "text": "corrected by design", "x": .5, "y": .55, "at": "@correct"}]}, ["c8"]),
  seg(8, "The system is owned by the U.S. Space Force, and it has been open for civilian use since 1988.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "sepia"}, {"type": "timeline", "y": .36, "items": [{"year": 1988, "label": "open to civilians"}, {"year": 2026, "label": "your phone"}]},
     {"type": "text", "text": "U.S. *Space Force*", "y": .18, "size": 90, "at": "@Space"}]}, ["c9"]),
 ],
 "claims": [C("c1", "GPS positioning depends on precise timing from satellite clocks"), C("c2", "Constellation of roughly 30+ operational satellites (31 in recent years)"),
  C("c3", "Medium Earth orbit ~20,200 km; orbital period ~12 h (two orbits per day)"), C("c4", "Satellites carry stable atomic clocks; broadcast time and position (ephemeris)"),
  C("c5", "Receiver uses signal time of flight to compute distance (pseudorange)"), C("c6", "Trilateration: position where distance spheres intersect (simplified)"),
  C("c7", "At least four satellites needed: three position coordinates plus receiver clock bias"), C("c8", "Relativistic effects: satellite clocks gain ~38 microseconds/day vs ground; compensated in design"),
  C("c9", "Owned by US Space Force; civilian use permitted from 1980s (opened 1988 per article wording)")],
 "sources": [WIKI("Global Positioning System", "Global_Positioning_System")],
 "metadata": {"titles": ["How Your Phone Knows Where You Are", "GPS Explained in 60 Seconds", "Your Phone Uses Clocks in Space"],
   "description": "GPS works by timing. Satellites carrying atomic clocks broadcast the time and their position, and your phone turns signal delays into distances. It needs four satellites, and Einstein's relativity has to be corrected for. Simplified model.\n\nSource: Wikipedia, \"Global Positioning System\" (accessed 25 Dec 2026).\nNarration voice is AI-generated.\n\n#howitworks #gps #science #shorts"}}

# ------------------------------------------------------------------ 5 Lying town (blocky)
lt_lines = [
 "In this town, every time you tell a lie, you grow. Just a little.", "Max was the shortest kid in town. Too short for the roller coaster. Again.", "So Max had an idea.",
 "\"I love broccoli.\" He grew an inch.", "\"I already did my homework.\" Another inch.", "\"Grandma, this sweater is perfect.\" Three inches.",
 "By Friday, Max was the tallest kid in town. He rode the roller coaster. Twice.", "But he forgot one thing... everyone had seen him do it.",
 "Soon, the whole town was lying. Doors got taller. Buses got taller. The bridge had to be raised.", "So the mayor made a new law: No. More. Lying.",
 "Everyone told the truth. For one whole week. It was awful.", "Then the mayor stood up to give a speech, and said: \"Don't worry, this will be short.\"",
 "He's now taller than the clock tower. And the speech? Still going."]
pauses = {3: .5, 8: .6, 10: .5, 12: 1.1, 13: .3}
GROW = lambda at, to, dur=.45: {"do": "grow", "at": at, "to": to, "dur": dur}
lie = {"id": "b2-roblox-lying-town", "channel": "roblox", "engine": "blocky", "authored_by": "dev-agent; owner-approved original story 2026-12-25", "title": "The Town Where Lying Makes You Grow",
 "voice": voice("roblox", "comedy"), "music": {"mood": "bright", "db": -26}, "duration_range": [45, 70],
 "segments": [seg(i + 1, t, pause=pauses.get(i + 1, .4)) for i, t in enumerate(lt_lines)],
 "story": {"title": "Lie Town", "fps": 30, "style": {"caption": {"size": 50, "y": .725}, "saturate": 1.15},
  "cast": {"max": {"preset": "kid", "shirt": "#2fa8ff", "shirtDesign": "stripe", "hat": "cap_back", "hatColor": "#e8352e", "scale": .72},
           "maxs": {"preset": "kid", "shirt": "#2e8b57", "shirtDesign": "star", "hat": "cap_back", "hatColor": "#e8352e"}, "grandma": {"preset": "grandma"}, "mayor": {"preset": "mayor"}, "friend": {"preset": "girl", "hair": "pony"}, "worker": {"preset": "worker"}},
  "shots": [
   {"set": "plaza", "mood": "day", "lines": ["In this town,", "every time you tell a *lie,*", "you *grow.*", "Just a little."],
    "cast": {"s1": {"spot": "front", "expr": "smirk", "do": [{"do": "talk", "at": "every time you tell a *lie,*", "dur": 1.2}, GROW("you *grow.*", 1.25)]}},
    "extras": {"walkers": 5}, "camera": {"on": "s1", "shot": "full", "move": "push"}, "fx": [{"say": "I'm fine!", "on": "s1", "at": "every time you tell a *lie,*", "dur": 1.2}, {"punch": .15, "at": "you *grow.*"}]},
   {"set": "plaza", "mood": "day", "in": "whip", "lines": ["Max was the *shortest* kid in town.", "Too short for the roller coaster.", "*Again.*"],
    "cast": {"max": {"at": [0, 0, 7], "expr": "sad"}, "worker": {"at": [2, 0, 6.5], "face": "max", "expr": "blank", "do": [{"do": "headshake", "at": "*Again.*"}]}},
    "props": [{"type": "sign", "text": "RIDE\nTHIS TALL", "at": [-0.9, 0, 5.0], "yaw": 10}],
    "camera": {"on": ["max", "worker"], "shot": "full", "move": "push"}, "fx": [{"icon": "cross", "on": "max", "at": "Too short for the roller coaster.", "dur": 1.2}]},
   {"set": "bedroom", "mood": "day", "lines": ["So Max had an *idea.*"], "cast": {"max": {"spot": "center", "expr": "smirk", "do": [{"do": "point", "dir": "up", "at": "So Max had an *idea.*", "dur": 1.2}]}},
    "camera": {"on": "max", "shot": "medium", "move": "push"}, "fx": [{"bulb": "max", "at": "So Max had an *idea.*"}]},
   {"set": "living_room", "mood": "day", "lines": ["\"I love *broccoli.*\"", "He grew an *inch.*"],
    "cast": {"max": {"spot": "center", "expr": "grin", "do": [{"do": "talk", "at": 0, "dur": 1.0}, GROW("He grew an *inch.*", .82)]}, "mom": {"spot": "tv", "face": "max", "expr": "surprised"}},
    "props": [{"type": "table", "at": [0, 0, 1.2]}], "camera": {"on": "max", "shot": "full", "move": "push"}, "fx": [{"sparkle": "max", "at": "He grew an *inch.*"}]},
   {"set": "classroom", "setOpts": {"board": "HOMEWORK\nDUE TODAY"}, "mood": "day", "lines": ["\"I already did my *homework.*\"", "Another *inch.*"],
    "cast": {"max": {"at": [0, 0, 2], "scale": .82, "expr": "grin", "do": [{"do": "talk", "at": 0, "dur": 1.2}, GROW("Another *inch.*", .92)]}, "teacher": {"at": [2.3, 0, 2.8], "face": "max", "expr": "sus"}},
    "camera": {"on": ["max", "teacher"], "shot": "full", "move": "push"}, "fx": [{"icon": "sweat", "on": "max", "at": "Another *inch.*", "dur": .8}]},
   {"set": "living_room", "mood": "sunset", "lines": ["\"Grandma, this sweater is *perfect.*\"", "*Three* inches."],
    "cast": {"maxs": {"spot": "center", "scale": .92, "expr": "cringe", "do": [{"do": "talk", "at": 0, "dur": 1.6}, GROW("*Three* inches.", 1.18, .6)]}, "grandma": {"spot": "sofa", "expr": "love"}},
    "camera": {"on": ["maxs", "grandma"], "shot": "full", "move": "push"}, "fx": [{"icon": "heart", "on": "grandma", "at": 0.3, "dur": 1.2}, {"punch": .18, "at": "*Three* inches."}]},
   {"set": "plaza", "mood": "day", "in": "flash", "lines": ["By Friday,", "Max was the *tallest* kid in town.", "He rode the roller coaster.", "*Twice.*"],
    "cast": {"max": {"at": [0, 0, 7], "scale": 1.18, "expr": "cool", "do": [{"do": "cheer", "at": "He rode the roller coaster.", "dur": 1.6}]}, "worker": {"at": [2.4, 0, 6.5], "face": "max", "expr": "shock"}, "k1": {"at": [-2, 0, 6.5], "face": "max", "expr": "surprised"}},
    "props": [{"type": "sign", "text": "RIDE\nTHIS TALL", "at": [-2.6, 0, 5.2], "yaw": 15}],
    "camera": {"on": "max", "shot": "wide", "angle": "low", "move": "push", "look": [0, .8, 0]}, "fx": [{"title": "FRIDAY", "dur": .8, "style": "banner", "at": 0}, {"glint": "max", "at": "*Twice.*"}]},
   {"set": "plaza", "mood": "day", "lines": ["But he forgot one thing...", "everyone had *seen* him do it."],
    "cast": {"max": {"at": [0, 0, 7], "scale": 1.18, "expr": "nervous", "do": [{"do": "look", "yaw": .6, "at": "everyone had *seen* him do it.", "dur": 1.4}]}},
    "crowd": {"n": 10, "rows": 2, "center": [0, 0, 11], "expr": "sus"}, "camera": {"raw": {"from": {"pos": [1.5, 8, 25], "look": [0, 2.5, 8], "fov": 50}, "to": {"pos": [1.2, 7.5, 22], "look": [0, 2.8, 8], "fov": 48}}},
    "fx": [{"icon": "exclaim", "on": "max", "at": "everyone had *seen* him do it.", "dur": 1.0}]},
   {"set": "street", "mood": "day", "in": "whip", "lines": ["Soon, the whole town was *lying.*", "Doors got taller.", "Buses got taller.", "The bridge had to be *raised.*"],
    "cast": {"a1": {"spot": "sidewalk", "do": [{"do": "talk", "at": 0, "dur": 1.2}, GROW("Soon, the whole town was *lying.*", 1.4, .5)]}, "a2": {"at": [2.2, 0, 3], "do": [GROW("Doors got taller.", 1.5, .5)]},
             "a3": {"at": [-2.2, 0, 3], "do": [GROW("Buses got taller.", 1.6, .5)]}},
    "props": [{"type": "car", "at": [0, 0, -1], "yaw": 0, "scale": 1.6}], "camera": {"on": ["a1", "a2", "a3"], "shot": "wide", "angle": "low", "move": "push"},
    "fx": [{"say": "Love your haircut!", "on": "a1", "at": 0, "dur": 1.2}, {"punch": .12, "at": "The bridge had to be *raised.*"}]},
   {"set": "plaza", "setOpts": {"stage": True}, "mood": "day", "lines": ["So the mayor made a new law:", "*No.*", "*More.*", "*Lying.*"],
    "cast": {"mayor": {"spot": "podium", "expr": "angry", "do": [{"do": "slam", "at": "*No.*", "times": 3, "dur": 1.6}]}}, "crowd": {"n": 14, "rows": 2},
    "camera": {"raw": {"from": {"pos": [0, 8, 27], "look": [0, 3.6, 8], "fov": 30}, "to": {"pos": [0, 7.6, 25], "look": [0, 3.8, 8], "fov": 26}}}, "fx": [{"sign": {"text": "NO\nLYING", "icon": "cross", "slash": True}, "at": "*No.*", "until": "end"}, {"shake": .1, "at": "*Lying.*"}]},
   {"set": "plaza", "mood": "day", "lines": ["Everyone told the *truth.*", "For one whole week.", "It was *awful.*"],
    "cast": {"grandma": {"at": [-1.2, 0, 7], "expr": "sad"}, "maxs": {"at": [1.2, 0, 7], "scale": 1.18, "expr": "strain", "do": [{"do": "tremble", "at": "It was *awful.*", "dur": 1.5}]}},
    "camera": {"on": ["maxs", "grandma"], "shot": "full", "move": "push"},
    "fx": [{"say": "This sweater is ugly.", "on": "maxs", "at": "Everyone told the *truth.*", "dur": 1.4}, {"icon": "clock", "pos": [.5, .22], "at": "For one whole week.", "dur": 1.0}, {"icon": "sweat", "on": "maxs", "at": "It was *awful.*", "dur": 1.0}]},
   {"set": "plaza", "setOpts": {"stage": True}, "mood": "sunset", "lines": ["Then the mayor stood up", "to give a speech,", "and said:", "\"Don't worry,", "this will be *short.*\""],
    "cast": {"mayor": {"spot": "podium", "hold": "paper", "expr": "smile", "do": [{"do": "talk", "at": "and said:", "dur": 2.4}, GROW("this will be *short.*", 1.6, .6), {"expr": "shock", "at": "this will be *short.*"}]}},
    "props": [{"type": "clocktower", "at": [-11, 0, 7]}], "crowd": {"n": 14, "rows": 2, "expr": "shock"}, "camera": {"raw": {"from": {"pos": [1, 8, 27], "look": [0, 3.8, 8], "fov": 28}, "to": {"pos": [1, 7.6, 25], "look": [0, 4.4, 8], "fov": 32}}}, "fx": [{"shake": .1, "at": "this will be *short.*"}]},
   {"set": "plaza", "setOpts": {"stage": True}, "mood": "sunset", "lines": ["He's now taller", "than the *clock tower.*", "And the speech?", "Still *going.*"],
    "cast": {"mayor": {"spot": "podium", "scale": 4.2, "hold": "paper", "expr": "talk", "do": [{"do": "talk", "at": 0, "dur": 8}]}},
    "props": [{"type": "clocktower", "at": [-11, 0, 7]}], "crowd": {"n": 14, "rows": 2, "expr": "sleepy"}, "camera": {"raw": {"from": {"pos": [1, 10, 42], "look": [-5, 9, 6], "fov": 58}, "to": {"pos": [1.5, 11, 48], "look": [-5, 9, 6], "fov": 58}}},
    "fx": [{"title": "3 WEEKS LATER", "dur": 1.0, "style": "banner", "at": 0}, {"icon": "zzz", "pos": [.5, .3], "at": "And the speech?", "dur": 1.2}, {"fade": "out", "at": "end", "dur": .5}]}]},
 "claims": [], "sources": [],
 "metadata": {"titles": ["The Town Where Lying Makes You Grow", "In This Town, Every Lie Makes You Taller", "Don't Lie or You'll Grow"],
   "description": "In this town, every time you tell a lie, you grow. Max is the shortest kid in town. You can guess what happens next.\n\nAn original blocky-animated comedy short. Not affiliated with or endorsed by Roblox Corporation. Narration voice is AI-generated.\n\n#animation #comedy #shorts #blocky"}}

# ------------------------------------------------------------------ 6 Tunguska (2 min, landscape)
TREES = lambda base=.74, col="#0e140f": {"type": "terrain", "kind": "forest", "layers": 3, "base": base, "color": col, "haze": "#4a5a50"}
tg = {"id": "b2-history-tunguska", "channel": "history", "format": "documentary", "engine": "motion", "authored_by": "dev-agent; owner-approved script 2026-12-25", "title": "The Sky Exploded Over Siberia",
 "voice": voice("history", "mystery"), "music": {"mood": "epic", "db": -25}, "duration_range": [110, 150], "output": {"width": 1920, "height": 1080},
 "story": {**LS, "brand": {"text": "HISTORY, ANIMATED", "x": .03, "y": .06}, "theme": {"accent": "#e8a33d", "accent2": "#7fb0d8", "serif": True, "grain": .06, "vignette": .45}, "captions": {"y": .86, "size": 50, "maxW": .7}},
 "segments": [
  seg(1, "On the morning of June 30th, 1908, something exploded in the sky over Central Siberia.", {"source": "Natural Earth; Wikipedia, Tunguska event", "layers": [
     {"type": "map", "style": "parchment", "center": [90, 55], "zoom": 1.6, "to": {"center": [101.9, 60.9], "zoom": 4.5}, "moveDur": 4, "highlight": [{"name": "Russia", "color": "#d9a441"}],
      "markers": [{"lon": 101.9, "lat": 60.9, "label": "Tunguska", "at": 3.4}]},
     {"type": "text", "text": "30 June *1908*", "y": .16, "size": 90}]}, ["c1"]),
  seg(2, "It happened at around 7:14 local time, above the forests near the Podkamennaya Tunguska River.", {"transition": "fade", "camera": {"pan": [[0, 0], [-60, 0]]}, "layers": [
     {"type": "sky", "preset": "dawn"}, TREES(), {"type": "icon", "name": "clock", "x": .12, "y": .2, "size": 110, "color": "#f1ede4", "at": "@7:14"},
     {"type": "text", "text": "*7:14* a.m.", "x": .26, "y": .2, "size": 80, "at": "@7:14"}, {"type": "text", "text": "Podkamennaya Tunguska River", "y": .4, "size": 56, "font": "body", "at": "@Podkamennaya"}]}, ["c2"]),
  seg(3, "Witnesses described an object brighter, and larger, than the Sun.", {"transition": "fade", "camera": {"zoom": [1, 1.1]}, "layers": [
     {"type": "sky", "preset": "dawn", "sun": {"x": .7, "y": .25, "r": 70, "color": "#fff3c4"}}, TREES(.78), {"type": "silhouette", "shape": "person", "x": .3, "y": .8, "size": 220, "color": "#05070a"},
     {"type": "label", "kind": "reported", "text": "eyewitness accounts", "x": .3, "y": .14}, {"type": "text", "text": "Brighter than the *Sun*", "x": .3, "y": .26, "size": 70, "at": "@brighter,"}]}, ["c3"]),
  seg(4, "Then came the blast.", {"transition": "flash", "camera": {"shake": 40, "zoom": [1.2, 1]}, "layers": [
     {"type": "sky", "preset": "storm"}, {"type": "particles", "kind": "embers", "count": 200, "speed": 3}, {"type": "diagram", "parts": [{"shape": "flame", "x": .5, "y": .45, "size": 280}]}],
     "sfx": [{"at": "@blast.", "name": "impact"}, {"at": "@blast.", "name": "night_hit"}]}, ["c1"], pause=.6, mood="thriller"),
  seg(5, "Its heat was felt up to about eighty kilometres away, sparking fires. Windows shattered nearly two hundred kilometres away. At similar distances, the shockwave knocked people to the ground.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "ink"},
     {"type": "counter", "from": 0, "to": 80, "prefix": "~", "suffix": " km", "x": .25, "y": .35, "size": 110, "label": "heat felt", "at": "@eighty"},
     {"type": "counter", "from": 0, "to": 200, "prefix": "~", "suffix": " km", "x": .6, "y": .35, "size": 110, "label": "windows shattered", "at": "@Windows", "color": "#f1ede4"},
     {"type": "icon", "name": "warning", "x": .85, "y": .35, "size": 120, "at": "@shockwave"}, {"type": "text", "text": "people knocked to the *ground*", "y": .62, "size": 60, "font": "body", "at": "@knocked"}]}, ["c4"]),
  seg(6, "In the forest below, several million trees were flattened, across more than two thousand one hundred square kilometres.", {"transition": "fade", "camera": {"pan": [[40, 0], [-40, 0]]}, "layers": [
     {"type": "sky", "preset": "fog"}, {"type": "terrain", "kind": "hills", "layers": 3, "base": .7, "color": "#3a2f24", "haze": "#9a958a"},
     {"type": "counter", "from": 0, "to": 2150, "suffix": "+ km²", "x": .5, "y": .3, "size": 120, "label": "of forest flattened", "at": "@square"},
     {"type": "text", "text": "*Millions* of trees", "y": .14, "size": 80, "at": "@million"}]}, ["c5"]),
  seg(7, "They fell outward from the centre, in a pattern shaped like a butterfly's wings. But right at the centre, the trees were stripped of their branches, and left standing.", {"transition": "wipe", "layers": [
     {"type": "sky", "preset": "parchment"}, {"type": "label", "kind": "reconstruction", "text": "simplified diagram", "x": .5, "y": .1},
     {"type": "diagram", "parts": [{"shape": "arrow", "from": [.5, .45], "to": [.25, .25]}, {"shape": "arrow", "from": [.5, .45], "to": [.75, .25]}, {"shape": "arrow", "from": [.5, .45], "to": [.25, .65]},
       {"shape": "arrow", "from": [.5, .45], "to": [.75, .65]}, {"shape": "arrow", "from": [.5, .45], "to": [.15, .45]}, {"shape": "arrow", "from": [.5, .45], "to": [.85, .45]},
       {"shape": "circle", "x": .5, "y": .45, "r": 30, "fill": "#c9453a", "at": "@centre,#2"}, {"shape": "label", "x": .62, "y": .58, "text": "trees left standing", "to": [.51, .47], "at": "@standing."}]},
     {"type": "text", "text": "Butterfly *wings*", "y": .82, "size": 1, "at": 0}]}, ["c6"]),
  seg(8, "The region was remote. At least three people were killed, along with many reindeer and dogs belonging to the Evenk people.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "dusk"}, TREES(.76, "#0b0d10"),
     {"type": "counter", "from": 0, "to": 3, "x": .3, "y": .3, "size": 140, "label": "people killed (at least)", "at": "@three"},
     {"type": "text", "text": "reindeer · dogs · *Evenk* herders", "x": .66, "y": .3, "size": 54, "font": "body", "at": "@reindeer"}]}, ["c7"]),
  seg(9, "It took years for scientists to arrive. The first expedition was organised in 1921, led by Leonid Kulik. He found the centre of the blast only in 1927.", {"transition": "wipe", "layers": [
     {"type": "sky", "preset": "sepia"}, {"type": "particles", "kind": "snow", "count": 80},
     {"type": "timeline", "y": .34, "items": [{"year": 1908, "label": "blast"}, {"year": 1921, "label": "first expedition"}, {"year": 1927, "label": "centre found"}]},
     {"type": "text", "text": "Leonid *Kulik*", "y": .58, "size": 90, "at": "@Kulik."}]}, ["c8"]),
  seg(10, "What he and later researchers found pointed to an explosion in the air, not on the ground.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "blueprint"}, {"type": "diagram", "parts": [{"shape": "flame", "x": .5, "y": .3, "size": 110, "at": "@air,"}, {"shape": "arrow", "from": [.5, .38], "to": [.5, .66], "anim": "flow"},
       {"shape": "box", "x": .5, "y": .7, "w": 1400, "h": 20, "fill": "#3a2f24", "color": "#3a2f24"}]},
     {"type": "text", "text": "*Airburst*", "x": .2, "y": .3, "size": 90, "at": "@air,"}, {"type": "label", "kind": "verified", "text": "no impact crater", "x": .8, "y": .3, "at": "@ground."}]}, ["c9"]),
  seg(11, "Today, the scientific consensus is that a small asteroid or comet, perhaps fifty to sixty metres across, exploded somewhere between five and ten kilometres up. The energy is often estimated at ten to fifteen megatons of TNT.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "deep", "stars": 140}, {"type": "terrain", "kind": "forest", "layers": 2, "base": .8, "color": "#0b120f", "haze": "#2a3c4c"}, {"type": "label", "kind": "analysis", "text": "scientific consensus", "x": .5, "y": .1},
     {"type": "text", "text": "Asteroid or comet", "y": .22, "size": 64},
     {"type": "counter", "from": 0, "to": 60, "prefix": "50–", "suffix": " m", "x": .2, "y": .38, "size": 100, "label": "object size", "at": "@fifty"},
     {"type": "counter", "from": 0, "to": 10, "prefix": "5–", "suffix": " km", "x": .5, "y": .38, "size": 100, "label": "burst altitude", "at": "@five", "color": "#f1ede4"},
     {"type": "counter", "from": 0, "to": 15, "prefix": "10–", "suffix": " Mt", "x": .8, "y": .38, "size": 100, "label": "energy (TNT)", "at": "@megatons", "color": "#ff9a3c"}]}, ["c10", "c11"]),
  seg(12, "Yet no fragment of the object has ever been formally identified, and whether it was an asteroid or a comet is still debated.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "night", "stars": 100}, {"type": "icon", "name": "search", "x": .3, "y": .4, "size": 180, "at": "@fragment"},
     {"type": "text", "text": "Asteroid or *comet*?", "x": .65, "y": .38, "size": 90, "at": "@asteroid"}, {"type": "label", "kind": "unverified", "text": "still debated", "x": .65, "y": .52, "at": "@debated."}]}, ["c12"]),
  seg(13, "It remains the most violent impact event on Earth recorded in modern times.", {"transition": "fade", "camera": {"zoom": [1, 1.12]}, "layers": [
     {"type": "sky", "preset": "dusk", "stars": 30}, {"type": "terrain", "kind": "hills", "layers": 3, "base": .7, "color": "#120d0a", "haze": "#5a3a3a"},
     {"type": "text", "text": "Tunguska · *1908*", "y": .3, "size": 120}, {"type": "text", "text": "largest impact event in recorded history", "y": .46, "size": 50, "font": "body", "anim": "rise", "at": 1}]}, ["c13"]),
 ],
 "claims": [C("c1", "Tunguska event: explosion over Central Siberia on 30 June 1908, morning"), C("c2", "~7:14 local time, near the Podkamennaya Tunguska River"), C("c3", "Witnesses reported an object brighter/larger than the Sun"),
  C("c4", "Heat felt ~80 km away; windows shattered ~200 km away; shockwave knocked people down at similar distances"), C("c5", "~80 million trees flattened over 2,150 km²"),
  C("c6", "Trees fell radially outward in butterfly pattern; at epicentre trees stood, stripped of branches"), C("c7", "At least three people killed; many reindeer and dogs of the Evenk"),
  C("c8", "First expedition organised 1921 led by Leonid Kulik; epicentre reached 1927"), C("c9", "Evidence pointed to an airburst rather than ground impact"),
  C("c10", "Consensus: stony asteroid or comet, ~50–60 m, burst at 5–10 km altitude"), C("c11", "Energy commonly estimated 10–15 Mt TNT"),
  C("c12", "No fragment formally identified; asteroid vs comet debated"), C("c13", "Largest impact event on Earth in recorded history")],
 "sources": [WIKI("Tunguska event", "Tunguska_event")],
 "metadata": {"titles": ["The Sky Exploded Over Siberia: The Tunguska Event", "The Biggest Impact in Recorded History", "What Flattened 80 Million Trees in 1908?"],
   "description": "On 30 June 1908, something exploded in the sky over Central Siberia and flattened millions of trees across more than 2,000 square kilometres. Here is what witnesses saw, what Leonid Kulik's expeditions found, and what scientists think it was.\n\nSource: Wikipedia, \"Tunguska event\" (accessed 25 Dec 2026). Diagrams are simplified reconstructions.\nNarration voice is AI-generated.\n\n#history #tunguska #asteroid #documentary"}}
# seg 7 placeholder text layer is redundant: drop it
tg["segments"][6]["scene"]["layers"] = [L for L in tg["segments"][6]["scene"]["layers"] if not (L["type"] == "text" and L.get("size") == 1)]

# crowds belong under shot "extras" (engine reads extras.crowd)
for _sh in lie["story"]["shots"]:
    if "crowd" in _sh: _sh.setdefault("extras", {})["crowd"] = _sh.pop("crowd")

# ---- length tuning after preview (pauses only; approved words unchanged)
mort["voice"]["sentence_pause"] = .38
for x in mort["segments"]: x["pause"] = .75
tg["voice"]["sentence_pause"] = .5
for x in tg["segments"]: x["pause"] = max(x["pause"], 1.0)
for x in tg["segments"]:
    if x["id"] in ("n4", "n12", "n13"): x["pause"] = 1.4

SCRIPTS = [dp, mort, vy, gps, lie, tg]  # delivery order, consumed by scripts/run_batch.py

if __name__ == "__main__":
    for s in (dp, mort, vy, gps, lie, tg):
        d = OUT / s["id"]; d.mkdir(parents=True, exist_ok=True); (d / "script.json").write_text(json.dumps(s, indent=1, ensure_ascii=False), encoding="utf-8"); print(d)
