"""Business prototype generator: US CPI inflation from FRED CPIAUCNS (BLS CPI-U, NSA). Every number is computed
from the downloaded CSV; missing months stay null. Usage: python prototypes/gen_business.py <csv> <out_dir> <fetched_utc>"""
import csv, json, sys
from pathlib import Path

csv_path, out, fetched = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
rows = [(d, float(v)) for d, v in list(csv.reader(open(csv_path)))[1:] if v not in (".", "")]
m = dict(rows)
def yoy(d):
    y, mo, _ = d.split("-"); p = f"{int(y) - 1}-{mo}-01"
    return round((m[d] / m[p] - 1) * 100, 1) if d in m and p in m else None
FULL = "January February March April May June July August September October November December".split()
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
last = rows[-1][0]; ly, lm = int(last[:4]), int(last[5:7])
months = []
for k in range(12, -1, -1):
    y, mo = ly, lm - k
    while mo <= 0: mo += 12; y -= 1
    months.append(f"{y}-{mo:02d}-01")
series = [(d, yoy(d)) for d in months]
cur, prev = yoy(last), yoy(f"{ly - 1}-{lm:02d}-01")
peak_d, peak_v = max(((d, yoy(d)) for d, _ in rows if d >= "2020-01-01" and yoy(d) is not None), key=lambda x: x[1])
gaps = [d for d in months if d not in m]
nulls = [d for d, v in series if v is None]
label = lambda d: f"{MON[int(d[5:7]) - 1]} {d[2:4]}"
as_of = f"{MON[lm - 1]} {ly}"
pk = f"{MON[int(peak_d[5:7]) - 1]} {peak_d[:4]}"
src = "BLS CPI-U via FRED (CPIAUCNS)"
segs = [
 {"id": "n1", "text": f"In {FULL[lm - 1]}, US consumer prices were {cur} percent higher than a year earlier.", "claims": ["c1"], "scene": {"source": f"{src}, {as_of}", "camera": {"zoom": [1.0, 1.06]}, "layers": [
   {"type": "sky", "preset": "studio"}, {"type": "label", "kind": "reported", "text": f"data as of {as_of}", "x": 0.5, "y": 0.16},
   {"type": "counter", "from": 0, "to": cur, "decimals": 1, "suffix": "%", "y": 0.34, "size": 260, "label": "annual inflation, all items CPI"},
   {"type": "icon", "name": "up" if cur > prev else "down", "x": 0.5, "y": 0.55, "size": 130, "color": "#ff7a59" if cur > prev else "#3ddc84", "at": 1.0}]}},
 {"id": "n2", "text": f"A year ago, that number was {prev} percent.", "claims": ["c2"], "scene": {"transition": "wipe", "layers": [
   {"type": "sky", "preset": "studio"},
   {"type": "bars", "title": "Annual inflation, %", "x": 0.14, "y": 0.3, "w": 0.72, "h": 0.3, "decimals": 1, "suffix": "%", "highlight": 1, "data": [{"label": f"{MON[lm - 1]} {ly - 1}", "value": prev}, {"label": f"{MON[lm - 1]} {ly}", "value": cur}], "source": src, "asOf": as_of}]}},
 {"id": "n3", "text": (f"Here is the last year, month by month. {FULL[int(nulls[0][5:7]) - 1]} is blank: the source data has no value for {FULL[int(nulls[0][5:7]) - 1]} {int(nulls[0][:4]) - 1}, so that comparison cannot be calculated." if nulls else "Here is the last year, month by month."), "claims": ["c3"], "scene": {"transition": "fade", "layers": [
   {"type": "sky", "preset": "ink"},
   {"type": "bars", "title": "Annual inflation by month, %", "x": 0.07, "y": 0.28, "w": 0.86, "h": 0.32, "decimals": 1, "valueSize": 26, "labelSize": 24, "stagger": 0.08, "highlight": len(series) - 1, "data": [{"label": label(d), "value": v} for d, v in series], "source": src, "asOf": as_of, "nullLabel": "n/a"}]}},
 {"id": "n4", "text": f"For context, the recent peak was {peak_v} percent, in {pk}.", "claims": ["c4"], "scene": {"transition": "zoom", "layers": [
   {"type": "sky", "preset": "studio"},
   {"type": "line", "title": "Annual inflation since 2020, %", "x": 0.14, "y": 0.3, "w": 0.76, "h": 0.28, "suffix": "%", "decimals": 0,
    "series": [{"values": [yoy(d) for d, _ in rows if d >= "2020-01-01"], "endLabel": f"{cur}%"}], "xlabels": ["2020", "", "", "", "", "", f"{ly}"], "source": src, "asOf": as_of},
   {"type": "text", "text": f"Peak *{peak_v}%* · {pk}", "y": 0.64, "size": 70, "font": "body", "at": "@peak"}]}},
 {"id": "n5", "text": "Inflation measures how fast prices rise on average. It is not the same as any single price you pay.", "scene": {"transition": "fade", "layers": [
   {"type": "sky", "preset": "studio"}, {"type": "label", "kind": "analysis", "text": "explainer", "x": 0.5, "y": 0.16},
   {"type": "text", "text": "Average price change, not *your* receipt", "y": 0.36, "size": 96}]}},
 {"id": "n6", "text": "This is data, not financial advice. Next update when the next official release is out.", "scene": {"transition": "fade", "layers": [
   {"type": "sky", "preset": "studio"}, {"type": "text", "text": "Data, not *advice*", "y": 0.36, "size": 110}, {"type": "text", "text": f"Source: {src}", "y": 0.48, "size": 40, "font": "body", "anim": "rise", "at": 0.6}]}},
]
script = {"id": "proto-business-cpi", "channel": "business", "format": "short", "engine": "motion", "authored_by": "dev-agent generator prototypes/gen_business.py (numbers computed from data)",
 "title": "US inflation update", "voice": {"id": "af_heart", "speed": 1.0}, "music": {"mood": "bright", "db": -26}, "duration_range": [30, 90], "freshness_deadline": "next BLS CPI release",
 "story": {"width": 1080, "height": 1920, "fps": 30, "brand": {"text": "MONEY, MAPPED"}, "theme": {"accent": "#ffcf3f", "accent2": "#4fa3ff", "grain": 0.03, "vignette": 0.3}, "captions": {"y": 0.75, "size": 66}},
 "segments": segs,
 "claims": [
  {"id": "c1", "type": "data", "text": f"CPI-U all items y/y {as_of}: {cur}% (computed from index {m[last]})", "sources": ["s1"], "status": "computed", "unit": "percent", "geo": "US", "as_of": last},
  {"id": "c2", "type": "data", "text": f"y/y {MON[lm - 1]} {ly - 1}: {prev}%", "sources": ["s1"], "status": "computed", "as_of": f"{ly - 1}-{lm:02d}-01"},
  {"id": "c3", "type": "data", "text": f"monthly y/y last 13 months; null (prior-year index absent in source): {nulls}", "sources": ["s1"], "status": "computed"},
  {"id": "c4", "type": "data", "text": f"max y/y since 2020: {peak_v}% in {peak_d}", "sources": ["s1"], "status": "computed"}],
 "sources": [{"id": "s1", "title": "Consumer Price Index for All Urban Consumers: All Items in U.S. City Average (CPIAUCNS), not seasonally adjusted", "publisher": "U.S. Bureau of Labor Statistics via FRED, Federal Reserve Bank of St. Louis", "url": "https://fred.stlouisfed.org/series/CPIAUCNS", "accessed": fetched, "tier": "primary data"}],
 "metadata": {"titles": [f"US Inflation Is {cur}%: What Changed", f"Prices Are Up {cur}% in a Year"], "description": f"US CPI-U annual inflation, {as_of}. Source: BLS via FRED. Not financial advice."}}
out.mkdir(parents=True, exist_ok=True); (out / "script.json").write_text(json.dumps(script, indent=1), encoding="utf-8")
print(json.dumps({"cur": cur, "prev": prev, "peak": [peak_d, peak_v], "gaps": gaps, "as_of": as_of}))
