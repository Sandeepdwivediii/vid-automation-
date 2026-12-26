"""Batch 4 (owner-approved 2026-12-26, "script approved create only 5 shorts"): five shorts, no long video.
Builds output/batch4/<slug>/script.json. Narration text is exactly the approved text in SCRIPTS_FOR_APPROVAL.md (batch 4;
script 5 was rewritten by the owner). Voice = channel voice block (category narrator via "profile": "auto")."""
import copy, csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / "output" / "batch4"
ACC = "2026-12-26"
SHORT = {"width": 1080, "height": 1920, "fps": 30}
WIKI = lambda title, slug, sid="s1": {"id": sid, "title": title, "publisher": "Wikipedia", "url": f"https://en.wikipedia.org/wiki/{slug}", "accessed": ACC, "tier": "tertiary", "note": "facts confirmed against fetched article text on access date"}
C = lambda cid, text, typ="fact", src=("s1",): {"id": cid, "text": text, "type": typ, "sources": list(src), "status": "checked-tertiary"}


def voice(channel, mood, **kw):
    v = copy.deepcopy(json.loads((ROOT / "channels" / f"{channel}.json").read_text(encoding="utf-8"))["voice"])
    v["default_mood"] = mood; v.update(kw); return v


def seg(i, text, scene=None, claims=(), pause=.3, **kw):
    d = {"id": f"n{i}", "text": text, "pause": pause, "claims": list(claims), **kw}
    if scene: d["scene"] = scene
    return d


# ------------------------------------------------------------------ 1 Insulin (history)
SNOW = {"type": "particles", "kind": "snow", "count": 70, "alpha": .5}
ins = {"id": "b4-history-insulin", "channel": "history", "engine": "motion", "authored_by": "dev-agent; owner-approved script 2026-12-26", "title": "The Boy Who Got the First Shot of Insulin",
 "voice": voice("history", "emotional"), "duration_range": [50, 70],
 "story": {**SHORT, "brand": {"text": "HISTORY, ANIMATED"}, "theme": {"accent": "#e8a33d", "accent2": "#7fb0d8", "serif": True, "grain": .07, "vignette": .45}},
 "segments": [
  seg(1, "On January 11th, 1922, in a Toronto hospital, a teenage boy was dying.", {"source": "Wikipedia, Leonard Thompson (diabetic); Insulin", "layers": [
     {"type": "sky", "preset": "night", "stars": 40}, {"type": "terrain", "kind": "city", "layers": 2, "base": .7, "color": "#0d1018", "haze": "#3a4a66"}, SNOW,
     {"type": "text", "text": "11 January *1922*", "y": .17, "size": 100}, {"type": "text", "text": "Toronto General Hospital", "y": .27, "size": 56, "font": "body", "at": "@Toronto"},
     {"type": "silhouette", "shape": "person", "x": .5, "y": .66, "size": 260, "color": "#06070b", "at": "@boy"}]}, ["c1"]),
  seg(2, "His name was Leonard Thompson. He had diabetes. And back then, diabetes was a death sentence. Sometimes within days.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "ink"}, {"type": "text", "text": "Leonard *Thompson*", "y": .18, "size": 96}, {"type": "text", "text": "diabetes", "y": .3, "size": 70, "font": "body", "at": "@diabetes."},
     {"type": "icon", "name": "warning", "x": .5, "y": .45, "size": 150, "color": "#c9453a", "at": "@sentence."}, {"type": "text", "text": "a *death sentence*", "y": .58, "size": 84, "at": "@sentence."},
     {"type": "label", "kind": "verified", "text": "before insulin", "x": .5, "y": .68, "at": "@back"}]}, ["c2", "c3"]),
  seg(3, "That day, Leonard was given the first injection of insulin.", {"transition": "wipe", "layers": [
     {"type": "sky", "preset": "blueprint"}, {"type": "diagram", "parts": [{"shape": "drop", "x": .5, "y": .4, "size": 200, "color": "#7fb0d8", "at": "@injection"}]},
     {"type": "text", "text": "The *first* injection", "y": .18, "size": 90}, {"type": "text", "text": "of insulin", "y": .62, "size": 80, "font": "body", "at": "@insulin."}]}, ["c1"]),
  seg(4, "It went wrong. The extract was so impure that he had a severe allergic reaction. The injections were stopped.", {"transition": "flash", "camera": {"shake": 12}, "layers": [
     {"type": "sky", "preset": "storm"}, {"type": "text", "text": "It went *wrong*", "y": .18, "size": 110},
     {"type": "text", "text": "too *impure*", "y": .34, "size": 80, "font": "body", "at": "@impure"}, {"type": "text", "text": "severe allergic reaction", "y": .44, "size": 58, "font": "body", "at": "@allergic"},
     {"type": "icon", "name": "cross", "x": .5, "y": .6, "size": 160, "color": "#e4572e", "at": "@stopped."}]}, ["c4"], mood="tragedy"),
  seg(5, "But a scientist on the team, James Collip, worked day and night for twelve days to improve the extract, made from ox pancreas.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "dusk"}, {"type": "diagram", "parts": [{"shape": "flame", "x": .5, "y": .5, "size": 140}, {"shape": "circle", "x": .5, "y": .36, "r": 90, "stroke": "#e8a33d", "lw": 6, "fill": "rgba(0,0,0,0)"}]},
     {"type": "text", "text": "James *Collip*", "y": .15, "size": 96, "at": "@Collip,"}, {"type": "counter", "from": 0, "to": 12, "suffix": " days", "y": .66, "size": 120, "label": "day and night", "at": "@twelve"},
     {"type": "text", "text": "ox pancreas extract", "y": .76, "size": 50, "font": "body", "at": "@ox"}]}, ["c5"]),
  seg(6, "On January 23rd, they tried again. This time... it worked. The sugar in his urine disappeared.", {"transition": "wipe", "layers": [
     {"type": "sky", "preset": "dawn", "sun": {"x": .5, "y": .5, "r": 80, "color": "#ffe7a8"}}, {"type": "text", "text": "23 January *1922*", "y": .16, "size": 96},
     {"type": "icon", "name": "check", "x": .5, "y": .38, "size": 190, "color": "#3ddc84", "at": "@worked."}, {"type": "text", "text": "It *worked*", "y": .55, "size": 110, "at": "@worked."},
     {"type": "label", "kind": "verified", "text": "sugar in urine gone", "x": .5, "y": .66, "at": "@disappeared."}]}, ["c6"], mood="reveal"),
  seg(7, "The next year, the Nobel Prize went to Frederick Banting and John Macleod. Banting shared his prize with his partner, Best. Macleod shared his with Collip.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "parchment"}, {"type": "text", "text": "*1923* Nobel Prize", "y": .14, "size": 90},
     {"type": "text", "text": "Banting", "x": .3, "y": .32, "size": 76, "at": "@Banting"}, {"type": "text", "text": "Macleod", "x": .7, "y": .32, "size": 76, "at": "@Macleod."},
     {"type": "diagram", "parts": [{"shape": "arrow", "from": [.3, .37], "to": [.3, .5], "color": "#e8a33d", "at": 5.2}, {"shape": "arrow", "from": [.7, .37], "to": [.7, .5], "color": "#e8a33d", "at": 7.0}]},
     {"type": "text", "text": "Best", "x": .3, "y": .56, "size": 70, "font": "body", "at": "@Best."}, {"type": "text", "text": "Collip", "x": .7, "y": .56, "size": 70, "font": "body", "at": "@Collip."},
     {"type": "label", "kind": "verified", "text": "prizes shared", "x": .5, "y": .68, "at": "@shared"}]}, ["c7"]),
  seg(8, "And the patent? It was handed to the University of Toronto... for one dollar.", {"transition": "zoom", "layers": [
     {"type": "sky", "preset": "ink"}, {"type": "document", "title": "Insulin patent", "text": "Assigned to the University of *Toronto*", "y": .26, "size": 50},
     {"type": "counter", "from": 0, "to": 1, "prefix": "$", "y": .56, "size": 240, "label": "token payment", "at": "@dollar."}]}, ["c8"], pause=.45),
  seg(9, "Leonard lived until he was twenty-six. Thirteen more years, from a disease that, until that winter, was a death sentence.", {"transition": "fade", "camera": {"zoom": [1, 1.12]}, "layers": [
     {"type": "sky", "preset": "dawn"}, {"type": "terrain", "kind": "city", "layers": 2, "base": .72, "color": "#2a2230", "haze": "#c99a7a", "windows": False},
     {"type": "timeline", "y": .3, "items": [{"year": 1922, "label": "first injection"}, {"year": 1935, "label": "dies at 26"}]},
     {"type": "text", "text": "*13* more years", "y": .5, "size": 100, "at": "@Thirteen"}]}, ["c9"]),
 ],
 "claims": [C("c1", "11 Jan 1922: Leonard Thompson given the first injection of insulin at Toronto General Hospital (age 13 per his article, 14 per Insulin article; script says 'teenage')", src=("s1", "s2")),
  C("c2", "Leonard Thompson had diabetes", src=("s1",)), C("c3", "Before clinical insulin, a diabetes diagnosis was a death sentence, usually within months, frequently within weeks or days", src=("s1",)),
  C("c4", "Extract so impure that Thompson had a severe allergic reaction; further injections cancelled", src=("s2",)),
  C("c5", "Over the next 12 days, Collip worked day and night to improve the ox-pancreas extract", src=("s2",)),
  C("c6", "Second dose 23 Jan 1922 eliminated the glycosuria", src=("s1", "s2")),
  C("c7", "1923 Nobel Prize in Physiology or Medicine to Banting and Macleod; Banting shared his prize with Best, Macleod with Collip", src=("s2",)),
  C("c8", "Patent assigned to the University of Toronto for a token payment of $1 (Jan 1923)", src=("s2",)),
  C("c9", "Thompson lived until dying of bronchopneumonia at age 26 (1908-1935)", src=("s1",))],
 "sources": [WIKI("Leonard Thompson (diabetic)", "Leonard_Thompson_(diabetic)"), WIKI("Insulin", "Insulin", "s2")],
 "metadata": {"titles": ["The Boy Who Got the First Shot of Insulin", "January 1922: The First Insulin Injection", "Insulin Was Sold for One Dollar"],
   "description": "On 11 January 1922, a dying teenager in Toronto, Leonard Thompson, received the first injection of insulin. It went wrong. Twelve days later, a purer extract worked.\n\nSources: Wikipedia, \"Leonard Thompson (diabetic)\" and \"Insulin\" (accessed 26 Dec 2026). Visuals are illustrations.\nNarration voice is AI-generated.\n\n#history #insulin #medicine #shorts"}}

# ------------------------------------------------------------------ 2 Credit card APR (data)
rows = [(d, float(v)) for d, v in list(csv.reader(open(ROOT / "work" / "data" / "TERMCBCCALLNS.csv")))[1:] if v not in (".", "")]
m = dict(rows); last_d, last_v = rows[-1]; top = max(rows, key=lambda x: x[1])
assert (last_d, last_v) == ("2026-08-01", 21.19) and m["2014-08-01"] == 11.82 and m["2021-11-01"] == 14.51 and top == ("2024-08-01", 21.76) and rows[0][0][:4] == "1994"
i_now, i_2021 = 5000 * last_v / 100, 5000 * m["2021-11-01"] / 100
assert round(i_now) == 1060 and int(i_2021) == 725 and i_now - i_2021 > 300
SRC = "Federal Reserve via FRED (TERMCBCCALLNS)"
cc = {"id": "b4-business-credit-card-apr", "channel": "business", "engine": "motion", "authored_by": "dev-agent; owner-approved script 2026-12-26; numbers computed from data", "title": "Your Credit Card Charges 21.19%",
 "voice": voice("business", "conversational"), "duration_range": [45, 70], "freshness_deadline": "next G.19 consumer credit release with a new quarterly value",
 "story": {**SHORT, "brand": {"text": "MONEY, MAPPED"}, "theme": {"accent": "#ffcf3f", "accent2": "#4fa3ff", "grain": .03, "vignette": .3}},
 "segments": [
  seg(1, "If your holidays went on a credit card... here's the number you need to know. Twenty-one point one nine percent.", {"source": f"{SRC}, Aug 2026", "layers": [{"type": "sky", "preset": "studio"},
     {"type": "diagram", "parts": [{"shape": "box", "x": .5, "y": .3, "w": 560, "h": 340, "radius": 30, "color": "#ffcf3f", "fill": "#1d2a44"}]},
     {"type": "text", "text": "holiday *debt*", "y": .3, "size": 70, "font": "body"},
     {"type": "counter", "from": 15, "to": 21.19, "decimals": 2, "suffix": "%", "y": .55, "size": 220, "label": "average credit card rate", "at": "@Twenty-one"}]}, ["c1"]),
  seg(2, "That's the average rate on US bank credit card accounts, according to the Federal Reserve, as of August 2026.", {"transition": "wipe", "layers": [{"type": "sky", "preset": "studio"},
     {"type": "text", "text": "*21.19%*", "y": .24, "size": 170}, {"type": "text", "text": "all credit card accounts, US commercial banks", "y": .36, "size": 44, "font": "body", "maxW": .8},
     {"type": "label", "kind": "reported", "text": "Federal Reserve data, Aug 2026", "x": .5, "y": .48, "at": "@Federal"}]}, ["c1"]),
  seg(3, "In August 2014, it was eleven point eight two percent.", {"transition": "wipe", "layers": [{"type": "sky", "preset": "studio"},
     {"type": "bars", "title": "Credit card rate, %", "x": .16, "y": .22, "w": .68, "h": .34, "decimals": 2, "suffix": "%", "highlight": 1, "data": [{"label": "Aug 2014", "value": 11.82}, {"label": "Aug 2026", "value": 21.19}], "source": SRC, "asOf": "Aug 2026"}]}, ["c2"]),
  seg(4, "Say you carry a five thousand dollar balance for a full year. At today's rate, that's roughly one thousand and sixty dollars in interest.", {"transition": "fade", "layers": [{"type": "sky", "preset": "ink"},
     {"type": "label", "kind": "illustrative", "text": "illustrative example", "x": .5, "y": .14}, {"type": "text", "text": "$5,000 balance · 1 year", "y": .24, "size": 66, "font": "body"},
     {"type": "counter", "from": 0, "to": 1060, "prefix": "$", "y": .44, "size": 180, "label": "interest at 21.19%", "at": "@thousand#2"}]}, ["c3"]),
  seg(5, "In late 2021, when the rate was fourteen point five one percent, it would have been about seven hundred and twenty-five. That's over three hundred dollars more, for the same balance.", {"transition": "wipe", "layers": [{"type": "sky", "preset": "ink"},
     {"type": "bars", "title": "Interest on $5,000 for a year, $ (illustrative)", "x": .16, "y": .2, "w": .68, "h": .3, "decimals": 0, "prefix": "$", "highlight": 1, "data": [{"label": "at 14.51% (Nov 2021)", "value": 725}, {"label": "at 21.19% (Aug 2026)", "value": 1060}], "source": "computed", "asOf": "Aug 2026"},
     {"type": "text", "text": "*+$300* or more", "y": .62, "size": 96, "at": "@over"}]}, ["c4"]),
  seg(6, "And the highest rate since this data began in 1994? Twenty-one point seven six percent, in August 2024. We're not far off.", {"transition": "zoom", "layers": [{"type": "sky", "preset": "studio"},
     {"type": "line", "title": "Credit card rate since 1994, %", "x": .14, "y": .22, "w": .76, "h": .3, "suffix": "%", "decimals": 0, "min": 10, "max": 23, "series": [{"values": [v for _, v in rows], "endLabel": "21.19%"}],
      "xlabels": ["1994", "", "", "", "", "", "2026"], "source": SRC, "asOf": "Aug 2026", "drawDur": 3},
     {"type": "text", "text": "Record *21.76%* · Aug 2024", "y": .62, "size": 56, "font": "body", "at": "@Twenty-one"}]}, ["c5"]),
  seg(7, "This is simplified math. It ignores compounding and payments, and your card's rate will differ.", {"transition": "fade", "layers": [{"type": "sky", "preset": "studio"},
     {"type": "label", "kind": "simplified", "text": "simplified math", "x": .5, "y": .22}, {"type": "text", "text": "no compounding · no payments", "y": .34, "size": 58, "font": "body", "at": "@compounding"},
     {"type": "text", "text": "your rate will *differ*", "y": .44, "size": 80, "at": "@differ."}]}, ["c3"]),
  seg(8, "This is data, not financial advice.", {"transition": "fade", "layers": [{"type": "sky", "preset": "studio"},
     {"type": "text", "text": "Data, not *advice*", "y": .34, "size": 110}, {"type": "text", "text": "Source: Federal Reserve via FRED", "y": .46, "size": 44, "font": "body", "anim": "rise", "at": .4}]}),
 ],
 "claims": [dict(id="c1", type="data", text="TERMCBCCALLNS 2026-08-01 = 21.19%", sources=["s1"], status="computed", unit="percent", geo="US", as_of="2026-08-01"),
  dict(id="c2", type="data", text="TERMCBCCALLNS 2014-08-01 = 11.82%", sources=["s1"], status="computed"),
  dict(id="c3", type="data", text="Simple annual interest on $5,000 at 21.19% = $1,059.50 (illustrative; ignores compounding and payments)", sources=["s1"], status="computed"),
  dict(id="c4", type="data", text="At 14.51% (2021-11-01) = $725.50; difference $334", sources=["s1"], status="computed"),
  dict(id="c5", type="data", text="Series maximum since 1994: 21.76% on 2024-08-01", sources=["s1"], status="computed")],
 "sources": [{"id": "s1", "title": "Commercial Bank Interest Rate on Credit Card Plans, All Accounts (TERMCBCCALLNS)", "publisher": "Board of Governors of the Federal Reserve System via FRED, Federal Reserve Bank of St. Louis", "url": "https://fred.stlouisfed.org/series/TERMCBCCALLNS", "accessed": ACC, "tier": "primary data"}],
 "metadata": {"titles": ["Your Credit Card Charges 21.19%", "What Credit Card Interest Costs You in 2026", "Credit Card Rates Are Near a Record"],
   "description": "The average interest rate on credit card accounts at US commercial banks was 21.19% in August 2026, up from 11.82% in August 2014 and close to the 21.76% record set in August 2024. On an illustrative $5,000 balance carried for a year, that is roughly $1,060 in interest.\n\nSource: Board of Governors of the Federal Reserve System, Commercial Bank Interest Rate on Credit Card Plans, All Accounts (TERMCBCCALLNS), via FRED (accessed 26 Dec 2026). Interest figures are simple annual interest, illustrative only.\nThis is data, not financial advice. Narration voice is AI-generated.\n\n#money #creditcards #economy #shorts"}}

# ------------------------------------------------------------------ 3 Flannan Isles (mystery)
SEA = lambda col="#0b1622": {"type": "sea", "y": .72, "color": col}
LH = lambda x=.62, lit=False, at=None: {"type": "silhouette", "shape": "lighthouse", "x": x, "y": .72, "size": 520, "color": "#05080c", **({"at": at} if at else {})}
fl = {"id": "b4-mystery-flannan-isles", "channel": "mystery", "engine": "motion", "authored_by": "dev-agent; owner-approved script 2026-12-26", "title": "Three Keepers, One Empty Lighthouse",
 "voice": voice("mystery", "mystery"), "duration_range": [50, 70],
 "story": {**SHORT, "brand": {"text": "THE UNEXPLAINED FILE"}, "theme": {"accent": "#7ee0d0", "accent2": "#8e6cff", "serif": True, "grain": .07, "vignette": .55}},
 "segments": [
  seg(1, "On December 26th, 1900, a ship reached a lighthouse off the coast of Scotland... and all three keepers were gone.", {"source": "Wikipedia, Flannan Isles Lighthouse; National Records of Scotland", "camera": {"zoom": [1, 1.1]}, "layers": [
     {"type": "sky", "preset": "storm"}, SEA(), LH(), {"type": "silhouette", "shape": "steamship", "x": .18, "y": .73, "size": 200, "color": "#05080c", "move": {"dx": .12, "dur": 6}},
     {"type": "text", "text": "26 December *1900*", "y": .16, "size": 96}, {"type": "text", "text": "Flannan Isles, Scotland", "y": .26, "size": 54, "font": "body", "at": "@Scotland..."},
     {"type": "text", "text": "*3* keepers · gone", "y": .38, "size": 80, "at": "@gone."}]}, ["c1", "c2"]),
  seg(2, "Eleven days earlier, a passing ship had noticed the light was out.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "night", "stars": 30}, SEA("#070d16"), LH(), {"type": "silhouette", "shape": "steamship", "x": .2, "y": .73, "size": 180, "color": "#05080c", "move": {"dx": .15, "dur": 5}},
     {"type": "text", "text": "15 December", "y": .18, "size": 90}, {"type": "text", "text": "the light was *out*", "y": .3, "size": 76, "at": "@out."}]}, ["c3"]),
  seg(3, "Bad weather held back the relief ship. When it arrived, its captain fired a flare. No answer.", {"transition": "wipe", "camera": {"shake": 8}, "layers": [
     {"type": "sky", "preset": "storm"}, {"type": "particles", "kind": "rain", "count": 180, "speed": 1.4}, SEA("#0a121c"), LH(.7),
     {"type": "silhouette", "shape": "steamship", "x": .28, "y": .73, "size": 220, "color": "#05080c"},
     {"type": "particles", "kind": "embers", "count": 40, "color": "#ff5a3c", "at": "@flare."}, {"type": "text", "text": "No *answer*", "y": .2, "size": 110, "at": "@answer."}]}, ["c4"]),
  seg(4, "One man, Joseph Moore, went ashore alone.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "fog"}, {"type": "terrain", "kind": "hills", "layers": 2, "base": .74, "color": "#1a2026", "haze": "#5a6670"}, LH(.72),
     {"type": "silhouette", "shape": "person", "x": .3, "y": .74, "size": 200, "color": "#05080c", "walk": True, "move": {"dx": .14, "dur": 4}},
     {"type": "text", "text": "Joseph *Moore*", "y": .18, "size": 96}, {"type": "text", "text": "relief keeper", "y": .27, "size": 52, "font": "body"}]}, ["c5"]),
  seg(5, "The gate and the door were closed. The beds were unmade. The clock had stopped.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "ink"}, {"type": "text", "text": "gate & door: *closed*", "y": .2, "size": 70, "at": "@closed."},
     {"type": "text", "text": "beds: *unmade*", "y": .32, "size": 70, "at": "@unmade."}, {"type": "icon", "name": "clock", "x": .5, "y": .5, "size": 170, "color": "#7ee0d0", "at": "@clock"},
     {"type": "text", "text": "clock: *stopped*", "y": .64, "size": 70, "at": "@stopped."}]}, ["c6"]),
  seg(6, "And one set of oilskins was still there... as if one man had left without his coat.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "fog"}, {"type": "silhouette", "shape": "person", "x": .5, "y": .62, "size": 300, "color": "#2a3440"},
     {"type": "text", "text": "one set of *oilskins*", "y": .18, "size": 80}, {"type": "label", "kind": "analysis", "text": "suggests one man left without them", "x": .5, "y": .3, "at": "@if"}]}, ["c7"]),
  seg(7, "At the west landing, iron railings were bent. A rock of more than a ton had been moved.", {"transition": "wipe", "camera": {"shake": 10}, "layers": [
     {"type": "sky", "preset": "storm"}, {"type": "terrain", "kind": "waves", "layers": 3, "base": .7, "color": "#0b1622", "haze": "#3a5066"},
     {"type": "text", "text": "west landing", "y": .16, "size": 80}, {"type": "text", "text": "railings *bent*", "y": .27, "size": 70, "font": "body", "at": "@bent."},
     {"type": "counter", "from": 0, "to": 1, "suffix": "+ ton", "y": .42, "size": 140, "label": "rock moved", "at": "@ton"}]}, ["c8"]),
  seg(8, "James Ducat, Thomas Marshall and Donald McArthur were never found.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "fog"}, {"type": "particles", "kind": "fog", "count": 10},
     {"type": "text", "text": "James Ducat", "y": .22, "size": 70, "font": "body", "at": "@James"}, {"type": "text", "text": "Thomas Marshall", "y": .31, "size": 70, "font": "body", "at": "@Thomas"},
     {"type": "text", "text": "Donald McArthur", "y": .4, "size": 70, "font": "body", "at": "@Donald"}, {"type": "text", "text": "never *found*", "y": .54, "size": 96, "at": "@found."}]}, ["c9"], pause=.45),
  seg(9, "The investigator blamed a huge wave. But leaving the light unattended broke the rules. So why did all three go?", {"transition": "wipe", "layers": [
     {"type": "sky", "preset": "night", "stars": 40}, SEA(), LH(),
     {"type": "label", "kind": "hypothesis", "text": "official conclusion: an extra large sea", "x": .5, "y": .16}, {"type": "text", "text": "a huge *wave*", "y": .26, "size": 90, "at": "@wave."},
     {"type": "text", "text": "light left *unattended*", "y": .38, "size": 64, "font": "body", "at": "@unattended"}, {"type": "icon", "name": "question", "x": .5, "y": .5, "size": 150, "at": "@why"}]}, ["c10", "c11"]),
  seg(10, "And those eerie logbook entries you may have heard about? Invented later.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "parchment"}, {"type": "document", "title": "\"Log book\"", "text": "Storm ended, sea calm. *God is over all.*", "y": .26, "size": 50},
     {"type": "label", "kind": "unverified", "text": "later invention", "x": .5, "y": .5, "at": "@Invented"}]}, ["c12"]),
  seg(11, "The truth? No one knows.", {"transition": "fade", "camera": {"zoom": [1, 1.15]}, "layers": [
     {"type": "sky", "preset": "night", "stars": 70}, SEA("#05090f"), LH(), {"type": "particles", "kind": "fog", "count": 8},
     {"type": "text", "text": "No one *knows*", "y": .2, "size": 110, "at": "@knows."}]}, ["c13"]),
 ],
 "claims": [C("c1", "Relief vessel Hesperus reached the island at noon on 26 December 1900"), C("c2", "The three keepers (Ducat, Marshall, McArthur) were not found; no bodies ever found"),
  C("c3", "15 Dec 1900: steamer Archtor noted the light was not operational (11 days before the relief visit)", src=("s1", "s2")),
  C("c4", "Weather delayed the relief; captain sounded the whistle and fired a flare without response"), C("c5", "Relief keeper Joseph Moore was put ashore alone"),
  C("c6", "Entrance gate and main door closed, beds unmade, clock unwound/stopped"), C("c7", "A set of oilskins found, suggesting one keeper left without them", "analysis"),
  C("c8", "West landing: iron railings bent over; a rock weighing more than a ton displaced"), C("c9", "Keepers James Ducat, Thomas Marshall, Donald McArthur never found"),
  C("c10", "Superintendent Muirhead concluded an extra large sea had rushed up the rock", "hypothesis"), C("c11", "Leaving the light unattended was in breach of NLB rules"),
  C("c12", "The unusual logbook entries were fictional later additions (Mike Dash, Fortean Times, per Wikipedia)"), C("c13", "No definitive explanation; remains a mystery", src=("s1", "s2"))],
 "sources": [WIKI("Flannan Isles Lighthouse", "Flannan_Isles_Lighthouse"),
  {"id": "s2", "title": "The mystery of the Flannan Islands Lighthouse", "publisher": "National Records of Scotland", "url": "https://nrscotland.gov.uk/learning-and-events/research-guides/lighthouses/the-mystery-of-the-flannan-islands-lighthouse", "accessed": ACC, "tier": "secondary", "note": "National Records of Scotland research guide to its lighthouse records"}],
 "metadata": {"titles": ["Three Keepers, One Empty Lighthouse", "The Flannan Isles Mystery", "They Vanished From a Lighthouse in 1900"],
   "description": "On 26 December 1900, a relief ship reached the Flannan Isles lighthouse off Scotland and found all three keepers gone. Here is what was actually found, and the famous detail that turned out to be invented.\n\nSources: Wikipedia, \"Flannan Isles Lighthouse\"; National Records of Scotland, \"The mystery of the Flannan Islands Lighthouse\" (accessed 26 Dec 2026). The official explanation is labelled as a conclusion, not proof. Visuals are illustrations.\nNarration voice is AI-generated.\n\n#mystery #unsolved #lighthouse #shorts"}}

# ------------------------------------------------------------------ 4 Fireworks (How It Works)
FW = lambda x, y, cols, at=None, **kw: {"type": "firework", "x": x, "y": y, "colors": cols, **({"at": at} if at else {}), **kw}
CITY = {"type": "terrain", "kind": "city", "layers": 2, "base": .78, "color": "#05060c", "haze": "#1a2040"}
ATOM = lambda col, at=None: {"type": "diagram", "parts": [{"shape": "planet", "x": .5, "y": .38, "r": 60, "color": col, **({"at": at} if at else {})}, {"shape": "orbit", "x": .5, "y": .38, "rx": 200, "ry": 200, "speed": .6}, {"shape": "orbit", "x": .5, "y": .38, "rx": 290, "ry": 290, "speed": .4, "phase": 2}]}
fw = {"id": "b4-engineering-blue-fireworks", "channel": "engineering", "engine": "motion", "authored_by": "dev-agent; owner-approved script 2026-12-26", "title": "Why Blue Fireworks Are So Hard",
 "voice": voice("engineering", "conversational"), "duration_range": [50, 70],
 "story": {**SHORT, "brand": {"text": "HOW IT WORKS"}, "theme": {"accent": "#45b7ff", "accent2": "#ffb400", "grain": .03, "vignette": .3}},
 "segments": [
  seg(1, "Every colour in a fireworks show comes from a metal. And one colour is famously hard to make.", {"source": "Wikipedia, Pyrotechnic colorant; Flame test; Fireworks", "layers": [
     {"type": "sky", "preset": "night", "stars": 60}, FW(.3, .28, ["#ff3b30", "#34c759", "#ffcc00"], every=1.3), FW(.72, .22, ["#ff9500", "#ffffff", "#ff3b30"], delay=.6, every=1.3), CITY,
     {"type": "text", "text": "one colour is *hard*", "y": .5, "size": 84, "at": "@hard"}]}, ["c1"]),
  seg(2, "Inside a firework are little pellets called stars. They're packed with fuel, an oxidizer, and metal salts.", {"transition": "wipe", "layers": [
     {"type": "sky", "preset": "blueprint"}, {"type": "diagram", "parts": [{"shape": "circle", "x": .5, "y": .32, "r": 220, "stroke": "#45b7ff", "lw": 6, "fill": "rgba(0,0,0,0)"},
       *[{"shape": "circle", "x": .5 + dx, "y": .32 + dy, "r": 38, "fill": c, "at": "@stars."} for (dx, dy), c in zip([(-.1, -.04), (.08, -.06), (0, .05), (-.07, .07), (.1, .04)], ["#ff3b30", "#34c759", "#ffcc00", "#ff9500", "#ffffff"])]]},
     {"type": "text", "text": "*stars*", "y": .14, "size": 96, "at": "@stars."}, {"type": "text", "text": "fuel", "x": .22, "y": .6, "size": 60, "font": "body", "at": "@fuel,"},
     {"type": "text", "text": "oxidizer", "x": .5, "y": .6, "size": 60, "font": "body", "at": "@oxidizer,"}, {"type": "text", "text": "metal *salts*", "x": .78, "y": .6, "size": 60, "font": "body", "at": "@salts."}]}, ["c2", "c3"]),
  seg(3, "When a star burns, the heat excites the metal's atoms. As they settle back down, they give off light, in a colour that's characteristic of that element.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "deep", "stars": 40}, ATOM("#ffb400"), {"type": "diagram", "parts": [{"shape": "wave", "x": .5, "y": .66, "w": 620, "amp": 26, "freq": 6, "speed": 4, "color": "#ff3b30", "at": "@light,"}]},
     {"type": "text", "text": "heat → *excited* atoms", "y": .12, "size": 70, "at": "@excites"}, {"type": "text", "text": "→ light of one *colour*", "y": .76, "size": 64, "at": "@characteristic"},
     {"type": "label", "kind": "simplified", "text": "simplified model", "x": .5, "y": .84}]}, ["c4"]),
  seg(4, "Strontium burns red. Barium, green. Calcium, orange. Sodium, a bright yellow, so strong it overpowers other colours.", {"transition": "wipe", "layers": [
     {"type": "sky", "preset": "night", "stars": 50}, CITY,
     FW(.28, .2, ["#ff2a2a"], at="@Strontium", every=9), {"type": "text", "text": "Sr · *red*", "x": .28, "y": .36, "size": 56, "at": "@red."},
     FW(.72, .2, ["#2fe05a"], at="@Barium,", every=9), {"type": "text", "text": "Ba · *green*", "x": .72, "y": .36, "size": 56, "at": "@green."},
     FW(.28, .5, ["#ff8c1a"], at="@Calcium,", every=9), {"type": "text", "text": "Ca · *orange*", "x": .28, "y": .66, "size": 56, "at": "@orange."},
     FW(.72, .48, ["#ffe14d"], at="@Sodium,", every=9, r=330), {"type": "text", "text": "Na · *yellow*", "x": .72, "y": .66, "size": 56, "at": "@yellow,"}]}, ["c5", "c6"]),
  seg(5, "But blue... blue is notoriously difficult. It comes from copper, together with chlorine.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "night", "stars": 40}, CITY, FW(.5, .26, ["#3b6cff"], every=2.2, r=200, sparks=36),
     {"type": "text", "text": "*blue*", "y": .5, "size": 140, "at": "@difficult."}, {"type": "text", "text": "Cu + Cl", "y": .62, "size": 90, "font": "body", "at": "@copper,"}]}, ["c7", "c8"]),
  seg(6, "And it needs the right temperature. Too hot, and the copper compound breaks apart, and the pure blue is lost.", {"transition": "wipe", "layers": [
     {"type": "sky", "preset": "blueprint"}, {"type": "diagram", "parts": [{"shape": "flame", "x": .5, "y": .44, "size": 200}]},
     {"type": "text", "text": "the *right* temperature", "y": .14, "size": 74}, {"type": "text", "text": "too hot → CuCl breaks apart", "y": .64, "size": 58, "font": "body", "at": "@breaks"},
     {"type": "icon", "name": "cross", "x": .5, "y": .76, "size": 110, "color": "#e4572e", "at": "@lost."}]}, ["c8"]),
  seg(7, "That's why a deep, rich blue is seen as the mark of an experienced fireworks maker.", {"transition": "flash", "layers": [
     {"type": "sky", "preset": "night", "stars": 70}, CITY, FW(.5, .3, ["#1f4fff", "#2b6bff"], every=1.4, r=380, sparks=90),
     {"type": "text", "text": "a deep, rich *blue*", "y": .62, "size": 84, "at": "@blue"}]}, ["c9"]),
  seg(8, "And the silver-white sparks? That's metal too: aluminium, magnesium, titanium.", {"transition": "fade", "layers": [
     {"type": "sky", "preset": "night", "stars": 40}, CITY, FW(.5, .26, ["#ffffff", "#e8eef5"], every=1.2, r=300, sparks=80),
     {"type": "text", "text": "Al · Mg · Ti", "y": .56, "size": 96, "at": "@aluminium,"}]}, ["c10"]),
  seg(9, "The earliest fireworks came from China, during the Song dynasty, more than a thousand years ago.", {"transition": "wipe", "layers": [
     {"type": "sky", "preset": "parchment"}, {"type": "timeline", "y": .3, "items": [{"year": 960, "label": "Song dynasty begins"}, {"year": 1279, "label": "ends"}, {"year": 2026, "label": "today"}]},
     {"type": "text", "text": "*China*", "y": .5, "size": 110, "at": "@China,"}]}, ["c11"]),
  seg(10, "So when you look up this New Year's Eve... you're watching chemistry.", {"transition": "fade", "camera": {"zoom": [1, 1.12]}, "layers": [
     {"type": "sky", "preset": "night", "stars": 80}, FW(.25, .24, ["#ff2a2a", "#2fe05a"], every=1.1), FW(.5, .16, ["#2b6bff", "#ffffff"], delay=.4, every=1.1), FW(.75, .26, ["#ffe14d", "#ff8c1a"], delay=.8, every=1.1), CITY,
     {"type": "text", "text": "you're watching *chemistry*", "y": .52, "size": 80, "at": "@chemistry."}]}, ["c4"]),
 ],
 "claims": [C("c1", "Flame colour depends on the metal cation; blue is notoriously difficult to produce", src=("s1",)),
  C("c2", "Fireworks casings are often filled with pyrotechnic stars", src=("s3",)), C("c3", "Stars contain fuel, oxidizer and metal salts (Fireworks article, read in summary; colorants are metal salts per s1)", src=("s3", "s1")),
  C("c4", "Heat excites ions/atoms; on relaxing they emit photons with energy characteristic of the element (simplified)", "fact", ("s2",)),
  C("c5", "Strontium red, barium green, calcium orange, sodium yellow", src=("s1", "s2")), C("c6", "Sodium emission is very strong and overpowers other colours", src=("s1",)),
  C("c7", "Blue comes from copper compounds; CuCl formed in presence of chlorine emits strongly in blue", src=("s1",)),
  C("c8", "At higher temperatures CuCl dissociates; temperature control required for blue", src=("s1",)), C("c9", "A deep rich blue is viewed as the mark of an experienced fireworks maker", src=("s1",)),
  C("c10", "Aluminium, magnesium, titanium powders give silver/white", src=("s1",)), C("c11", "Earliest fireworks came from China during the Song dynasty (960-1279)", src=("s3",))],
 "sources": [WIKI("Pyrotechnic colorant", "Pyrotechnic_colorant"), WIKI("Flame test", "Flame_test", "s2"), WIKI("Fireworks", "Fireworks", "s3")],
 "metadata": {"titles": ["Why Blue Fireworks Are So Hard", "How Fireworks Get Their Colours", "The Hardest Colour in Fireworks"],
   "description": "Every colour in a fireworks show comes from a metal: strontium for red, barium for green, sodium for yellow. Blue, made with copper and chlorine, is the hardest, because the right temperature is everything. Simplified model.\n\nSources: Wikipedia, \"Pyrotechnic colorant\", \"Flame test\" and \"Fireworks\" (accessed 26 Dec 2026).\nNarration voice is AI-generated.\n\n#howitworks #fireworks #chemistry #newyear #shorts"}}

# ------------------------------------------------------------------ 5 Phone town (blocky horror, owner-written)
# Segments = approved lines; the shortest lines are merged with a neighbour (same words, same order) because the fast
# roblox voice + per-segment ASR misheard 1-3 word lines in isolation (early QA 2026-12-26). (text, options)
PH = [
 ("In this town, every time you check your phone... you get one year older.", {"pause": .35, "music": "playful"}),
 ("Everyone knew the rule.", {}), ("But nine-year-old Mia wanted to grow up.", {}),
 ("She checked her phone nine times. Suddenly, she was eighteen. She smiled.", {}),
 ("No school. No bedtime. No rules.", {"pause": .5}),
 ("But that night, her phone buzzed.", {"music": "cut"}),
 ("A message from an unknown number.", {"music": "main"}),
 ("\"Don't open the next message.\"", {"mood": "whisper", "pause": .6, "beat": True}),
 ("Another buzz. Mia couldn't resist.", {}),
 ("She kept checking. Thirty. Forty. Fifty.", {"pause": .35}),
 ("She threw her phone away.", {}), ("But outside, something terrifying was happening.", {}),
 ("Children had gray hair. Parents could barely walk. The entire town was aging.", {}),
 ("Every phone displayed the same countdown.", {}), ("Ten seconds remaining.", {"pause": .4}),
 ("The mayor ordered everyone to lock their phones inside a giant box.", {"pause": .4}),
 ("Silence. The countdown stopped.", {"music": "cut", "pause": .35}),
 ("Everyone thought they were safe.", {"pause": .8, "beat": True}),            # owner: pause before "Until midnight"
 ("Until midnight.", {"mood": "horror", "pause": .45}),
 ("Every phone lit up simultaneously.", {}),
 ("\"You have one unread message.\"", {"mood": "whisper", "pause": .45}),
 ("Nobody touched them. But the messages opened themselves.", {}),
 ("The town went dark.", {"mood": "horror", "pause": .6, "beat": True, "music": "cut"}),
 ("The next morning, everyone was ninety.", {"music": "musicbox", "pause": .7, "beat": True}),   # owner: pause before "Except Mia"
 ("Except Mia.", {"mood": "horror", "pause": .4}), ("She was nine again.", {}),
 ("Her phone buzzed one last time.", {"mood": "horror", "pause": .7, "beat": True}),             # owner: pause before "NEW GAME STARTED"
 ("\"NEW GAME STARTED.\"", {"mood": "reveal", "pause": .5}),
 ("And somewhere, another child picked up a phone.", {})]
ph_lines = [x for x, _ in PH]
def pseg(i, t):
    o = dict(PH[i - 1][1]); d = seg(i, t, pause=o.pop("pause", .3)); d.update(o); return d

MIA = {"preset": "girl", "shirt": "#7b4fd6", "shirtDesign": "star", "pants": "#2b2d55", "hair": "pony", "hairColor": "#3a2414"}
age = lambda **kw: {**MIA, **kw}
NIGHT_IN = {"tint": {"color": "#2a2f8a", "alpha": .38, "blend": "multiply"}, "grade": {"saturate": .9, "contrast": 1.1}}
NIGHT_OUT = {"tint": {"color": "#3a1f6e", "alpha": .42, "blend": "multiply"}, "grade": {"saturate": .85, "contrast": 1.14}}
RED = {"tint": {"color": "#7a0a1a", "alpha": .36, "blend": "multiply"}, "grade": {"saturate": .9, "contrast": 1.18}}
MORNING = {"grade": {"saturate": .22, "contrast": .95, "brightness": 1.04}}
RGLOW = lambda at=0, x=.5, y=.62, r=.5, a=.5, until="end": {"glow": {"color": "#ff1a2e", "x": x, "y": y, "r": r, "alpha": a}, "at": at, "until": until}
def swap(a, b, at):
    """Silent age swap (no comic pop): a hides, b shows at the same instant."""
    return {"do": "hide", "at": at}, {"do": "show", "at": at}
HB = lambda ts: [{"sfx": "heartbeat", "gain": .9, "at": t} for t in ts]

h1, s1 = swap("mia", "miaold", "you get one year *older.*")
h1b, s1b = swap("miaold", "mia", "you get one year *older.*+0.45")
h4a, s4a = swap("mia", "mia18", "she was *eighteen.*")
h30, s30 = swap("mia18", "mia30", "*Thirty.*"); h40, s40 = swap("mia30", "mia40", "*Forty.*"); h50, s50 = swap("mia40", "mia50", "*Fifty.*")
pt = {"id": "b4-roblox-phone-town", "channel": "roblox", "engine": "blocky", "authored_by": "owner-written story (rewritten 2026-12-26); generator by dev-agent", "title": "The Town Where Your Phone Steals Your Life",
 "voice": voice("roblox", "thriller"), "duration_range": [50, 70],  # thriller pace (profile window) + same suspense music; key lines set to horror
 "segments": [pseg(i + 1, t) for i, t in enumerate(ph_lines)],
 "story": {"title": "Phone Town", "fps": 30, "style": {"caption": {"size": 50, "y": .725}, "saturate": 1.15},
  "cast": {"mia": {**MIA, "scale": .82}, "miaold": age(hair="bun", hairColor="#e6e6e6", extras=["glasses", "wrinkles2"], scale=.82), "mia9": {**MIA, "scale": .82},
           "mia18": age(hair="long"), "mia30": age(hair="long", shirt="#5b3fb0", shirtDesign="plain"), "mia40": age(hair="bob", hairColor="#5a463a", shirt="#4a3590", shirtDesign="plain", extras=["glasses", "wrinkles"]),
           "mia50": age(hair="bun", hairColor="#a9a9a9", shirt="#3a2a6a", shirtDesign="plain", extras=["glasses", "wrinkles2"]),
           "mayor": {"preset": "mayor"}, "mayorold": {"preset": "mayor", "beard": "#e6e6e6", "extras": ["stache", "wrinkles2"]},
           "gk1": {"preset": "boy", "hairColor": "#d2d2d2", "extras": ["wrinkles"]}, "gk2": {"preset": "girl", "hairColor": "#d2d2d2", "extras": ["wrinkles"]},
           "gp1": {"preset": "dad", "hairColor": "#dcdcdc", "beard": "#dcdcdc", "extras": ["wrinkles2"]}, "gp2": {"preset": "mom", "hairColor": "#dcdcdc", "extras": ["glasses", "wrinkles2"]},
           "e1": {"preset": "grandpa", "beard": "#eeeeee"}, "e2": {"preset": "grandma"}, "e3": {"preset": "dad", "hairColor": "#eeeeee", "beard": "#eeeeee", "extras": ["wrinkles2"]},
           "e4": {"preset": "boy", "hairColor": "#eeeeee", "beard": "#eeeeee", "extras": ["wrinkles2"], "scale": .82}, "e5": {"preset": "teacher", "hairColor": "#eeeeee", "beard": "#eeeeee", "extras": ["glasses", "wrinkles2"]},
           "kid2": {"preset": "boy", "shirt": "#1fbf6a", "shirtDesign": "stripe", "hair": "spiky", "hairColor": "#1a1a1a", "scale": .82}},
  "shots": [
   # 1 rule hook: Mia flashes old for a beat
   {"set": "plaza", "mood": "day", "lines": ["In this town,", "every time you check your *phone...*", "you get one year *older.*"],
    "cast": {"mia": {"at": [0, 0, 7.6], "hold": "phone", "expr": "smile", "do": [{"do": "walk", "to": [0, 0, 8.6], "at": 0, "dur": 1.4}, {"do": "hold", "at": "every time you check your *phone...*", "dur": 1.4}, h1, s1b]},
             "miaold": {"at": [0, 0, 8.6], "hold": "phone", "expr": "shock", "do": [{"do": "hide", "at": 0}, s1, h1b]}},
    "extras": {"walkers": 4}, "camera": {"on": "mia", "shot": "full", "move": "push"},
    "fx": [{"punch": .16, "at": "you get one year *older.*"}, {"glitch": .7, "at": "you get one year *older.*", "dur": .3}, {"sfx": "boom_soft", "gain": .8, "at": "you get one year *older.*"}]},
   {"set": "plaza", "mood": "day", "lines": ["Everyone knew the *rule.*"],
    "cast": {"t1": {"at": [-1.6, 0, 7.5], "expr": "sus", "do": [{"do": "nod", "at": 0, "dur": .9}]}, "t2": {"at": [1.6, 0, 7.5], "expr": "nervous", "do": [{"do": "headshake", "at": 0, "dur": .9}]}},
    "fx": [{"sign": {"text": "1 CHECK =\n1 YEAR", "icon": "phone"}, "at": 0.15, "until": "end"}], "camera": {"on": ["t1", "t2"], "shot": "full", "move": "push"}},
   {"set": "bedroom", "mood": "day", "lines": ["But nine-year-old Mia", "wanted to *grow up.*"],
    "cast": {"mia": {"spot": "center", "hold": "phone", "expr": "smirk", "do": [{"do": "point", "dir": "up", "at": "wanted to *grow up.*", "dur": 1.0}]}},
    "camera": {"on": "mia", "shot": "medium", "move": "push"}, "fx": [{"bulb": "mia", "at": "wanted to *grow up.*"}]},
   {"set": "bedroom", "mood": "day", "lines": ["She checked her phone", "*nine times.*", "Suddenly,", "she was *eighteen.*"],
    "cast": {"mia": {"spot": "center", "hold": "phone", "expr": "grin", "do": [{"do": "hold", "at": 0, "dur": 2.6}, h4a]},
             "mia18": {"spot": "center", "hold": "phone", "expr": "happy", "do": [{"do": "hide", "at": 0}, s4a, {"do": "cheer", "at": "she was *eighteen.*+0.1", "dur": 1.0}]}},
    "camera": {"on": "mia18", "shot": "full", "move": "push"},
    "fx": [{"stamp": "10", "at": "*nine times.*"}, {"stamp": "14", "at": "Suddenly,"}, {"stamp": "18", "at": "she was *eighteen.*"}, {"punch": .14, "at": "she was *eighteen.*"}]},
   {"set": "bedroom", "mood": "day", "lines": ["She *smiled.*"],
    "cast": {"mia18": {"spot": "center", "hold": "phone", "expr": "smile", "do": [{"expr": "grin", "at": "She *smiled.*"}]}},
    "camera": {"on": "mia18", "shot": "close", "move": "push"}, "fx": [{"sparkle": "mia18", "at": "She *smiled.*"}]},
   {"set": "living_room", "mood": "day", "in": "whip", "lines": ["No *school.*", "No *bedtime.*", "No *rules.*"],
    "cast": {"mia18": {"spot": "center", "expr": "cool", "do": [{"do": "flex", "at": "No *rules.*", "dur": 1.0}]}},
    "props": [{"type": "book", "at": [-1.2, 2.2, 1.8], "move": {"to": [-3.5, 0, 3.5], "at": "No *school.*", "dur": .5}}, {"type": "alarm", "at": [1.6, 0, 1.6]}],
    "camera": {"on": "mia18", "shot": "full", "move": "push"},
    "fx": [{"icon": "cross", "pos": [.25, .3], "at": "No *school.*", "dur": .8}, {"icon": "zzz", "pos": [.75, .3], "at": "No *bedtime.*", "dur": .8}, {"glint": "mia18", "at": "No *rules.*"}]},
   # 2 night: the unknown message
   {"set": "bedroom", "mood": "night", "in": "fade", **NIGHT_IN, "lines": ["But that night,", "her phone *buzzed.*"],
    "cast": {"mia18": {"spot": "bed", "expr": "asleep", "do": [{"expr": "surprised", "at": "her phone *buzzed.*"}]}},
    "props": [{"type": "phone", "at": [.6, 2.0, -5.3]}], "camera": {"raw": {"from": {"pos": [3.2, 5.2, 3.5], "look": [-2.2, 1.8, -3.2], "fov": 46}, "to": {"pos": [2.6, 4.8, 2.4], "look": [-2.2, 1.8, -3.4], "fov": 42}}},
    "fx": [RGLOW("her phone *buzzed.*", .62, .42, .22, .6), {"sfx": "buzz", "gain": 1, "at": "her phone *buzzed.*"}]},
   {"set": "bedroom", "mood": "night", **NIGHT_IN, "lines": ["A message", "from an *unknown number.*"],
    "cast": {"mia18": {"spot": "bedside", "hold": "phone", "expr": "shock", "do": [{"do": "hold", "at": 0, "dur": 3}]}},
    "camera": {"on": "mia18", "shot": "medium", "move": "push"},
    "fx": [{"phone": {"header": "UNKNOWN NUMBER", "text": "1 new\nmessage", "sub": "sender: ???"}, "at": "from an *unknown number.*", "until": "end"}, {"sfx": "riser_soft", "gain": .6, "at": 0}]},
   {"set": "bedroom", "mood": "night", **NIGHT_IN, "lines": ["\"Don't open", "the next *message.*\""],
    "cast": {"mia18": {"spot": "bedside", "hold": "phone", "expr": "scared"}}, "camera": {"on": "mia18", "shot": "close", "move": "push"},
    "fx": [{"phone": {"header": "UNKNOWN NUMBER", "text": "DON'T OPEN\nTHE NEXT\nMESSAGE", "size": 96}, "at": 0, "until": "end"}, RGLOW(0, .5, .5, .6, .35)]},
   {"set": "bedroom", "mood": "night", **NIGHT_IN, "lines": ["Another *buzz.*"],
    "cast": {"mia18": {"spot": "bedside", "hold": "phone", "expr": "nervous", "do": [{"do": "hold", "at": 0, "dur": 2}]}},
    "camera": {"on": "mia18", "shot": "close", "move": "push", "amount": .4}, "fx": [{"sfx": "buzz", "gain": 1, "at": "Another *buzz.*"}, {"shake": .05, "at": "Another *buzz.*"}]},
   {"set": "bedroom", "mood": "night", **NIGHT_IN, "lines": ["Mia couldn't *resist.*"],
    "cast": {"mia18": {"spot": "bedside", "hold": "phone", "expr": "strain", "do": [{"do": "tremble", "at": 0, "dur": 1.4}]}},
    "camera": {"on": "mia18", "shot": "medium", "move": "push"}, "fx": [{"icon": "sweat", "on": "mia18", "at": 0.2, "dur": 1.0}]},
   # 3 ageing montage
   {"set": "bedroom", "mood": "night", "in": "whip", **NIGHT_IN, "lines": ["She kept checking.", "*Thirty.*", "*Forty.*", "*Fifty.*"],
    "cast": {"mia18": {"spot": "center", "hold": "phone", "expr": "nervous", "do": [h30]}, "mia30": {"spot": "center", "hold": "phone", "expr": "scared", "do": [{"do": "hide", "at": 0}, s30, h40]},
             "mia40": {"spot": "center", "hold": "phone", "expr": "scared", "do": [{"do": "hide", "at": 0}, s40, h50]}, "mia50": {"spot": "center", "hold": "phone", "expr": "shock", "do": [{"do": "hide", "at": 0}, s50]}},
    "camera": {"on": [1.5, 1.6, 1.5], "shot": "full", "move": "push", "crash": {"at": "*Fifty.*", "dur": .35, "shot": "medium"}},
    "fx": [{"stamp": "30", "at": "*Thirty.*"}, {"stamp": "40", "at": "*Forty.*"}, {"stamp": "50", "at": "*Fifty.*"}, {"glitch": .6, "at": "*Thirty.*", "dur": .2}, {"glitch": .8, "at": "*Forty.*", "dur": .2},
           {"glitch": 1, "at": "*Fifty.*", "dur": .3}, {"shake": .1, "at": "*Fifty.*"}] + HB([0, .7, 1.3, 1.8, 2.2, 2.55, 2.85, 3.1])},
   {"set": "bedroom", "mood": "night", **NIGHT_IN, "lines": ["She *threw* her phone away."],
    "cast": {"mia50": {"spot": "center", "expr": "scared", "do": [{"do": "scared", "at": "She *threw* her phone away.", "dur": 1.2}]}},
    "props": [{"type": "phone", "at": [1.9, 2.3, 2.0], "move": {"to": [3.6, .1, -3.5], "at": "She *threw* her phone away.", "dur": .35}}],
    "camera": {"on": "mia50", "shot": "full", "move": "push"}, "fx": [{"sfx": "thud", "gain": .8, "at": "She *threw* her phone away.+0.35"}]},
   # 4 the whole town
   {"set": "street", "mood": "night", "in": "fade", **NIGHT_OUT, "lines": ["But outside,", "something *terrifying*", "was happening."],
    "cast": {"w1": {"at": [-3, .3, 6.2], "expr": "scared", "do": [{"do": "walk", "to": [3, .3, 6.2], "at": 0, "dur": 3.5}]}},
    "camera": {"on": [0, 1, 2], "shot": "establishing", "angle": "high", "move": "push"},
    "fx": [{"flickerLight": {"every": .08, "max": .5}, "at": 0, "until": "end"}, {"sfx": "riser_soft", "gain": .7, "at": 0}]},
   {"set": "playground", "mood": "night", **NIGHT_OUT, "lines": ["Children had *gray hair.*"],
    "cast": {"gk1": {"spot": "swings", "expr": "sad"}, "gk2": {"at": [-3.2, 0, -1.6], "expr": "scared"}},
    "camera": {"on": ["gk1", "gk2"], "shot": "full", "move": "push"}, "fx": [{"flickerLight": {"every": .11, "max": .45}, "at": 0, "until": "end"}]},
   {"set": "street", "mood": "night", **NIGHT_OUT, "lines": ["Parents could barely *walk.*", "The entire town", "was *aging.*"],
    "cast": {"gp1": {"at": [-1.2, .3, 6.2], "expr": "sad", "do": [{"do": "walk", "to": [-.4, .3, 6.2], "at": 0, "dur": 3}]}, "gp2": {"at": [1.4, .3, 6.2], "expr": "dizzy", "do": [{"do": "walk", "to": [1.9, .3, 6.2], "at": 0, "dur": 3}]}},
    "extras": {"walkers": 4}, "camera": {"on": ["gp1", "gp2"], "shot": "full", "move": "push"},
    "fx": [{"flickerLight": {"every": .09, "max": .5}, "at": 0, "until": "end"}, {"glitch": .5, "at": "was *aging.*", "dur": .25}]},
   # 5 countdown
   {"set": "plaza", "mood": "night", **NIGHT_OUT, "lines": ["Every phone displayed", "the same *countdown.*"],
    "extras": {"crowd": {"n": 10, "rows": 2, "center": [0, 0, 7.5], "yaw": 0, "expr": "shock"}},
    "camera": {"raw": {"from": {"pos": [0, 4, 24], "look": [0, 2, 8], "fov": 44}, "to": {"pos": [0, 3.8, 21], "look": [0, 2.1, 8], "fov": 42}}},
    "fx": [RGLOW("the same *countdown.*", .5, .58, .6, .55), {"punch": .12, "at": "the same *countdown.*"}, {"sfx": "notify", "gain": .7, "at": "Every phone displayed"}]},
   {"set": "plaza", "mood": "night", **NIGHT_OUT, "lines": ["*Ten seconds*", "remaining."],
    "extras": {"crowd": {"n": 10, "rows": 2, "center": [0, 0, 7.5], "yaw": 0, "expr": "scared"}},
    "camera": {"raw": {"from": {"pos": [0, 4, 24], "look": [0, 2, 8], "fov": 40}, "to": {"pos": [0, 3.8, 22], "look": [0, 2.1, 8], "fov": 38}}},
    "fx": [{"phone": {"header": "ALL PHONES", "countdown": {"from": 10}}, "at": 0, "until": "end"}, {"shake": .06, "at": 0}] + [{"sfx": "tick", "gain": .8, "at": k * .5} for k in range(6)]},
   {"set": "plaza", "setOpts": {"stage": True}, "mood": "night", **NIGHT_OUT, "lines": ["The mayor ordered everyone", "to lock their phones", "inside a *giant box.*"],
    "cast": {"mayor": {"spot": "podium", "expr": "furious", "hold": "gavel", "do": [{"do": "slam", "at": "The mayor ordered everyone", "times": 2, "dur": 1.2}]}},
    "props": [{"type": "box", "at": [0, 0, 5.5], "scale": 2.6, "color": "#2b2d31"}], "extras": {"crowd": {"n": 12, "rows": 2, "expr": "scared"}},
    "camera": {"raw": {"from": {"pos": [0, 8, 27], "look": [0, 3.4, 7], "fov": 34}, "to": {"pos": [0, 7.6, 25], "look": [0, 3.6, 7], "fov": 30}}},
    "fx": [{"shake": .08, "at": "inside a *giant box.*"}] + [{"sfx": "thud", "gain": .5, "at": "inside a *giant box.*+" + str(k * .18)} for k in range(4)]},
   {"set": "plaza", "mood": "night", **NIGHT_OUT, "lines": ["*Silence.*", "The countdown *stopped.*"],
    "extras": {"crowd": {"n": 10, "rows": 2, "center": [0, 0, 7.5], "yaw": 0, "expr": "nervous"}},
    "camera": {"raw": {"from": {"pos": [0, 4, 23], "look": [0, 2, 8], "fov": 40}, "to": {"pos": [0, 3.9, 22], "look": [0, 2, 8], "fov": 39}}},
    "fx": [{"phone": {"header": "ALL PHONES", "countdown": {"from": 4, "freeze": .7}}, "at": 0, "until": "end"}]},
   {"set": "plaza", "mood": "night", **NIGHT_OUT, "lines": ["Everyone thought", "they were *safe.*"],
    "extras": {"crowd": {"n": 12, "rows": 2, "center": [0, 0, 7.5], "yaw": 0, "expr": "smile"}},
    "props": [{"type": "box", "at": [0, 0, 3.5], "scale": 2.6, "color": "#2b2d31"}],
    "camera": {"raw": {"from": {"pos": [0, 5, 25], "look": [0, 2.2, 6], "fov": 46}, "to": {"pos": [0, 5, 23], "look": [0, 2.2, 6], "fov": 44}}}},
   {"set": "plaza", "mood": "night", **NIGHT_OUT, "lines": ["Until *midnight.*"],
    "props": [{"type": "box", "at": [0, 0, 5], "scale": 2.6, "color": "#2b2d31"}, {"type": "clocktower", "at": [-3.8, 0, -4.5]}],
    "camera": {"raw": {"from": {"pos": [0, 4, 20], "look": [-2, 3, 2], "fov": 50}, "to": {"pos": [0, 3.6, 15], "look": [0, 2.4, 5], "fov": 46}}},
    "fx": [{"sfx": "chime", "gain": 1, "at": 0}, {"sfx": "chime", "gain": .8, "at": 1.6}, {"shake": .04, "at": "Until *midnight.*"}]},
   # 6 the box wakes up
   {"set": "plaza", "mood": "night", **RED, "lines": ["Every phone lit up", "*simultaneously.*"],
    "props": [{"type": "box", "at": [0, 0, 5], "scale": 2.6, "color": "#2b2d31"}],
    "camera": {"raw": {"from": {"pos": [0, 4.5, 21], "look": [0, 1.6, 5], "fov": 40}, "to": {"pos": [0, 4.0, 17], "look": [0, 1.6, 5], "fov": 40}}},
    "fx": [RGLOW("*simultaneously.*", .5, .62, .55, .7), {"shake": .1, "at": "*simultaneously.*"}, {"glitch": .5, "at": "*simultaneously.*", "dur": .25}]
          + [{"sfx": "notify", "gain": .5 + .1 * k, "at": "*simultaneously.*+" + str(round(k * .09, 2))} for k in range(5)]},
   {"set": "plaza", "mood": "night", **RED, "lines": ["\"You have one", "unread *message.*\""],
    "extras": {"crowd": {"n": 10, "rows": 2, "center": [0, 0, 7.5], "yaw": 0, "expr": "scared"}},
    "camera": {"raw": {"from": {"pos": [0, 4, 23], "look": [0, 2, 8], "fov": 40}, "to": {"pos": [0, 3.9, 22], "look": [0, 2, 8], "fov": 38}}},
    "fx": [{"phone": {"header": "ALL PHONES", "text": "YOU HAVE ONE\nUNREAD\nMESSAGE", "size": 90}, "at": 0, "until": "end"}, RGLOW(0, .5, .5, .65, .4)]},
   {"set": "plaza", "mood": "night", **RED, "lines": ["Nobody *touched* them."],
    "props": [{"type": "box", "at": [0, 0, 5], "scale": 2.6, "color": "#2b2d31"}],
    "cast": {"c1": {"at": [-1.6, 0, 8.4], "face": "front", "expr": "scared", "do": [{"do": "walk", "to": [-2.0, 0, 9.4], "at": 0, "dur": 1.3}]}, "c2": {"at": [1.6, 0, 8.4], "face": "front", "expr": "scared", "do": [{"do": "walk", "to": [2.0, 0, 9.4], "at": 0, "dur": 1.3}]}},
    "camera": {"on": ["c1", "c2"], "shot": "full", "move": "pull"}, "fx": [RGLOW(0, .5, .66, .5, .5)]},
   {"set": "plaza", "mood": "night", **RED, "lines": ["But the messages", "opened *themselves.*"],
    "props": [{"type": "box", "at": [0, 0, 5], "scale": 2.6, "color": "#2b2d31"}],
    "camera": {"raw": {"from": {"pos": [0, 4, 22], "look": [0, 1.5, 5], "fov": 40}, "to": {"pos": [0, 3.6, 18], "look": [0, 1.5, 5], "fov": 40}}},
    "fx": [RGLOW(0, .5, .6, .6, .75), {"glitch": .6, "at": "But the messages", "dur": .4}, {"glitch": 1, "at": "opened *themselves.*", "until": "end", "density": .9}, {"shake": .12, "at": "opened *themselves.*"}]},
   {"set": "plaza", "mood": "night", **RED, "lines": ["The town went *dark.*"],
    "extras": {"crowd": {"n": 12, "rows": 2, "center": [0, 0, 7.5], "yaw": 0, "expr": "scared"}},
    "camera": {"on": [0, 1, 4], "shot": "establishing", "angle": "high", "move": "push", "crash": {"at": "The town went *dark.*", "dur": .3, "shot": "wide"}},
    "fx": [{"glitch": 1, "at": 0, "until": "The town went *dark.*"}, {"flickerLight": {"every": .06, "max": .7}, "at": 0, "until": "end"}, {"sfx": "boom_soft", "gain": 1, "at": "The town went *dark.*"},
           ], "out": {"type": "fade", "dur": .22}},
   # 7 morning: everyone is ninety, except Mia
   {"set": "plaza", "mood": "day", "in": {"type": "fade", "dur": .2}, **MORNING, "lines": ["The next morning,", "everyone was *ninety.*"],
    "cast": {"e1": {"at": [-4.2, 0, 7], "expr": "blank"}, "e2": {"at": [-2.1, 0, 7.4], "expr": "sad"}, "mayorold": {"at": [0, 0, 7], "expr": "blank"}, "e3": {"at": [2.1, 0, 7.4], "expr": "sad"}, "e4": {"at": [4.2, 0, 7], "expr": "blank"}},
    "camera": {"raw": {"from": {"pos": [-6, 3.6, 18], "look": [-3.5, 3.0, 7], "fov": 44}, "to": {"pos": [5, 3.6, 18], "look": [3.5, 3.0, 7], "fov": 44}}}},
   {"set": "plaza", "mood": "day", **MORNING, "lines": ["Except *Mia.*"],
    "cast": {"mia9": {"at": [0, 0, 8], "expr": "shock", "do": [{"do": "hold", "at": "Except *Mia.*", "dur": 2}]}, "e5": {"at": [-2.6, 0, 6.8], "face": "mia9", "expr": "blank"}, "e2": {"at": [2.6, 0, 6.8], "face": "mia9", "expr": "sad"}},
    "camera": {"on": "mia9", "shot": "full", "move": "push"}},
   {"set": "plaza", "mood": "day", **MORNING, "lines": ["She was *nine* again."],
    "cast": {"mia9": {"at": [0, 0, 8], "expr": "scared", "do": [{"do": "hold", "at": 0, "dur": 1.8}]}}, "camera": {"on": "mia9", "shot": "medium", "move": "push"}, "fx": [{"icon": "question", "on": "mia9", "at": "She was *nine* again.", "dur": 1.0}]},
   {"set": "plaza", "mood": "day", **MORNING, "lines": ["Her phone buzzed", "one last *time.*"],
    "cast": {"mia9": {"at": [0, 0, 8], "hold": "phone", "expr": "nervous", "do": [{"do": "hold", "at": "Her phone buzzed", "dur": 2.5}]}},
    "camera": {"on": "mia9", "shot": "medium", "move": "push", "amount": .4}, "fx": [{"sfx": "buzz", "gain": 1, "at": "Her phone buzzed"}, RGLOW("Her phone buzzed", .5, .62, .3, .4)]},
   {"set": "plaza", "mood": "day", **MORNING, "lines": ["\"NEW GAME", "*STARTED.*\""],
    "cast": {"mia9": {"at": [0, 0, 8], "hold": "phone", "expr": "shock"}}, "camera": {"on": "mia9", "shot": "close", "move": "push"},
    "fx": [{"phone": {"header": "SYSTEM", "text": "NEW GAME\nSTARTED", "size": 110}, "at": 0, "until": "end"}, RGLOW(0, .5, .5, .6, .45), {"glitch": .5, "at": "*STARTED.*\"", "dur": .25}]},
   # 8 loop: another child, another phone
   {"set": "bedroom", "mood": "night", "in": "fade", **NIGHT_IN, "lines": ["And somewhere,", "another child", "picked up a *phone.*"],
    "cast": {"kid2": {"spot": "bedside", "expr": "surprised", "do": [{"do": "hold", "at": "picked up a *phone.*", "dur": 3}]}},
    "props": [{"type": "phone", "at": [.6, 2.0, -5.3]}], "camera": {"on": "kid2", "shot": "medium", "move": "push"},
    "fx": [RGLOW(0, .6, .45, .3, .6), {"sfx": "notify", "gain": .9, "at": "picked up a *phone.*+0.5"}]}]},
 "claims": [], "sources": [],
 "metadata": {"titles": ["This Town Has One Rule... NEVER Check Your Phone 💀", "The Town Where Your Phone Steals Your Life", "Never Check Your Phone in This Town"],
   "thumbnail_text": "DON'T OPEN IT",
   "description": "In this town, every time you check your phone, you get one year older. Mia is nine, and she wants to grow up. Then a message arrives from an unknown number.\n\nAn original blocky-animated horror short. Not affiliated with or endorsed by Roblox Corporation. Narration voice is AI-generated.\n\n#animation #horror #shorts #blocky"}}

SCRIPTS = [ins, cc, fl, fw, pt]  # delivery order, consumed by scripts/run_batch.py

if __name__ == "__main__":
    for s in SCRIPTS:
        d = OUT / s["id"]; d.mkdir(parents=True, exist_ok=True); (d / "script.json").write_text(json.dumps(s, indent=1, ensure_ascii=False), encoding="utf-8"); print(d)
