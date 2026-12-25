"""Loop B/C: analytics import (owner-uploaded exports), per-video analysis, weekly report, versioned strategy + rollback,
and strategy-aware topic ranking (so imported observations change the next topic decision — without inventing data).

Rules: raw files stored immutably by sha256; re-import of the same file is a no-op; missing values stay NULL (never 0);
ambiguous rows are quarantined, not guessed; cells are data (never evaluated) and formula-like cells are flagged/escaped.
"""
from __future__ import annotations
import csv, hashlib, io, json, re, shutil, statistics
from pathlib import Path
from . import db as DB
from .env import ROOT

IMPORTS = ROOT / "state" / "imports"
MAX_BYTES = 20 * 1024 * 1024
# canonical metric -> accepted header aliases (YouTube Studio "Content" export, Instagram export, manual template)
ALIASES = {
    "platform_video_id": ["content", "video", "video id", "media id", "post id", "platform_video_id"],
    "title": ["video title", "title", "caption", "description"],
    "published_at": ["video publish time", "publish time", "published", "date posted", "published_at"],
    "duration_s": ["duration", "duration (s)"],
    "views": ["views", "plays", "video views"],
    "impressions": ["impressions", "reach"],
    "ctr": ["impressions click-through rate (%)", "ctr", "ctr (%)"],
    "avg_view_duration_s": ["average view duration", "avg view duration", "average watch time"],
    "avg_pct_viewed": ["average percentage viewed (%)", "avg % viewed", "average percentage viewed"],
    "likes": ["likes"], "comments": ["comments added", "comments"], "shares": ["shares"],
    "subscribers": ["subscribers", "subscribers gained", "follows"],
    "revenue": ["estimated revenue (usd)", "estimated revenue", "revenue"],
    "watch_time_h": ["watch time (hours)"],
    "swiped_away_pct": ["stayed to watch (%)", "viewed vs swiped away (%)"],
}
INT_FIELDS = {"views", "impressions", "likes", "comments", "shares", "subscribers"}
FLOAT_FIELDS = {"ctr", "avg_pct_viewed", "revenue", "watch_time_h", "duration_s", "swiped_away_pct"}


class ImportErrorStudio(ValueError): pass


def _num(v: str):
    v = (v or "").strip().replace(",", "")
    if v in ("", "—", "-", "n/a", "N/A"): return None
    if re.fullmatch(r"\d+:\d{2}(:\d{2})?", v):  # h:mm:ss or m:ss durations
        parts = [int(x) for x in v.split(":")]; return float(sum(p * 60 ** i for i, p in enumerate(reversed(parts))))
    v = v.rstrip("%")
    try: return float(v)
    except ValueError: return "INVALID"


def preview(path: Path, mapping: dict | None = None) -> dict:
    """Column mapping preview — owner confirms before commit. Never executes cell contents."""
    raw = Path(path).read_bytes()
    if len(raw) > MAX_BYTES: raise ImportErrorStudio(f"file too large ({len(raw)} bytes > {MAX_BYTES})")
    text = raw.decode("utf-8-sig", errors="replace"); rows = list(csv.reader(io.StringIO(text)))
    if not rows: raise ImportErrorStudio("empty file")
    header = [h.strip() for h in rows[0]]; low = [h.lower() for h in header]
    m = dict(mapping or {})
    for canon, al in ALIASES.items():
        if canon in m: continue
        for a in al:
            if a in low: m[canon] = header[low.index(a)]; break
    unmapped = [h for h in header if h not in m.values()]
    if "platform_video_id" not in m: raise ImportErrorStudio(f"no video id column found; headers: {header}. Supply mapping={{'platform_video_id': '<column>'}}")
    return {"sha256": hashlib.sha256(raw).hexdigest(), "header": header, "mapping": m, "unmapped": unmapped, "rows": len(rows) - 1}


def normalize(path: Path, platform: str, observed_at: str, window: str = "lifetime", mapping: dict | None = None) -> dict:
    pv = preview(path, mapping); m = pv["mapping"]; text = Path(path).read_bytes().decode("utf-8-sig", errors="replace")
    ok, quarantined, seen = [], [], set()
    for i, r in enumerate(csv.DictReader(io.StringIO(text)), start=2):
        r = {k.strip(): (v or "") for k, v in r.items() if k}
        vid = r.get(m["platform_video_id"], "").strip()
        if not vid or vid.lower() == "total": continue  # YouTube adds a Total row
        reasons = []
        if re.match(r"^[=+\-@]", vid) or any(re.match(r"^[=+\-@\t\r]", r.get(m.get(f, ""), "") or "") and f not in INT_FIELDS | FLOAT_FIELDS for f in ("title",)): reasons.append("formula-like cell (treated as text, flagged)")
        if platform == "youtube" and not re.fullmatch(r"[A-Za-z0-9_-]{11}", vid): reasons.append(f"not a YouTube video id: {vid!r}")
        if vid in seen: reasons.append("duplicate row for video id");
        rec = {"platform_video_id": vid, "title": r.get(m.get("title", ""), None) or None, "published_at": r.get(m.get("published_at", ""), None) or None}
        for f in INT_FIELDS | FLOAT_FIELDS | {"avg_view_duration_s"}:
            col = m.get(f)
            if not col: rec[f] = None; continue  # column absent -> NULL, never 0
            v = _num(r.get(col, ""))
            if v == "INVALID": reasons.append(f"{f}: unparseable {r.get(col)!r}"); v = None
            elif v is not None and v < 0: reasons.append(f"{f}: negative"); v = None
            rec[f] = int(v) if (v is not None and f in INT_FIELDS) else v
        if rec.get("ctr") is not None and rec["ctr"] > 100: reasons.append("ctr > 100%")
        (quarantined if reasons else ok).append({"row": i, **rec, **({"reasons": reasons} if reasons else {})}); seen.add(vid)
    return {**pv, "platform": platform, "observed_at": observed_at, "window": window, "ok": ok, "quarantined": quarantined}


def commit(con, path: Path, channel: str, platform: str, observed_at: str, window: str = "lifetime", mapping: dict | None = None) -> dict:
    """Idempotent import: same file hash -> no-op. Raw kept immutably; normalized rows in observations."""
    n = normalize(path, platform, observed_at, window, mapping)
    if con.execute("SELECT id FROM imports WHERE file_sha256=?", (n["sha256"],)).fetchone(): return {"status": "duplicate", "sha256": n["sha256"]}
    IMPORTS.mkdir(parents=True, exist_ok=True); raw = IMPORTS / f"{n['sha256']}{Path(path).suffix.lower()}"
    if not raw.exists(): shutil.copyfile(path, raw)
    con.execute("BEGIN IMMEDIATE")
    try:
        cur = con.execute("INSERT INTO imports (channel_id, platform, file_sha256, raw_path, mapping_json, rows_total, rows_ok, rows_quarantined, status, imported_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
                          (channel, platform, n["sha256"], str(raw), json.dumps(n["mapping"]), n["rows"], len(n["ok"]), len(n["quarantined"]), "committed", DB.now_iso()))
        iid = cur.lastrowid
        for r in n["ok"]:
            vid = con.execute("SELECT video_id FROM publication_receipts WHERE platform=? AND platform_video_id=?", (platform, r["platform_video_id"])).fetchone()
            metrics = {k: v for k, v in r.items() if k not in ("row", "platform_video_id")}
            con.execute("INSERT OR REPLACE INTO observations (import_id, platform, platform_video_id, video_id, observed_at, window, metrics_json) VALUES (?,?,?,?,?,?,?)",
                        (iid, platform, r["platform_video_id"], vid["video_id"] if vid else None, observed_at, window, json.dumps(metrics)))
        DB.audit(con, "owner-import", "analytics_import", f"import:{iid}", {"ok": len(n["ok"]), "quarantined": len(n["quarantined"])})
        con.execute("COMMIT")
    except Exception:
        con.execute("ROLLBACK"); raise
    return {"status": "committed", "import_id": iid, "ok": len(n["ok"]), "quarantined": n["quarantined"]}


def escape_csv_cell(v) -> str:
    """For any CSV we export: neutralise spreadsheet formula injection."""
    s = "" if v is None else str(v); return "'" + s if s[:1] in ("=", "+", "-", "@", "\t", "\r") else s


# ---------------------------------------------------------------- analysis
def video_metrics(con, channel: str, platform: str | None = None) -> list[dict]:
    q = """SELECT o.platform, o.platform_video_id, o.video_id, o.observed_at, o.window, o.metrics_json, v.topic_id, v.hook, v.format, v.experiment_id
           FROM observations o JOIN imports i ON i.id=o.import_id LEFT JOIN videos v ON v.id=o.video_id WHERE i.channel_id=?""" + (" AND o.platform=?" if platform else "")
    return [{**dict(r), **json.loads(r["metrics_json"])} for r in con.execute(q, (channel, platform) if platform else (channel,))]


def weekly_report(con, channel: str, pillar_of=None) -> dict:
    """Per-channel summary with sample sizes and null counts. Pillar comparison is descriptive, not causal."""
    rows = video_metrics(con, channel); pillar_of = pillar_of or (lambda r: None)
    def stat(key, rs):
        vals = [r[key] for r in rs if r.get(key) is not None]
        return {"n": len(vals), "nulls": len(rs) - len(vals), "median": statistics.median(vals) if vals else None}
    groups: dict = {}
    for r in rows: groups.setdefault(pillar_of(r) or "unassigned", []).append(r)
    return {"channel": channel, "videos": len(rows), "metrics": {k: stat(k, rows) for k in ("views", "avg_pct_viewed", "avg_view_duration_s", "ctr", "shares")},
            "by_pillar": {g: {"n": len(rs), "median_pct_viewed": stat("avg_pct_viewed", rs)["median"], "median_views": stat("views", rs)["median"]} for g, rs in groups.items()},
            "caveats": ["descriptive only; no causal claims", "small samples are unreliable", "platforms not mixed in comparisons"]}


def retention_to_scenes(retention: list[tuple[float, float]], duration: float, scenes: list[dict]) -> list[dict]:
    """Map a retention curve (fraction-of-video, audience ratio) onto scene ids; report the drop inside each scene."""
    out = []
    pts = sorted(retention)
    def at(f):
        for (a, ra), (b, rb) in zip(pts, pts[1:]):
            if a <= f <= b: return ra + (rb - ra) * (f - a) / ((b - a) or 1)
        return pts[-1][1] if f > pts[-1][0] else pts[0][1]
    for s in scenes:
        a, b = s["start"] / duration, s["end"] / duration; out.append({"scene": s["id"], "start_ratio": round(at(a), 4), "end_ratio": round(at(b), 4), "drop": round(at(a) - at(b), 4)})
    return out


# ---------------------------------------------------------------- strategy versions
def active_strategy(con, channel: str) -> dict | None:
    r = con.execute("SELECT * FROM strategies WHERE channel_id=? AND active=1", (channel,)).fetchone(); return dict(r) if r else None


def propose_strategy(con, channel: str, report: dict, min_n: int = 6, max_shift: float = .15) -> dict | None:
    """Low-risk update: shift pillar weights toward pillars with higher median % viewed, only if every compared pillar has n >= min_n.
    Bounded shift; returns None (no change) when evidence is insufficient."""
    cur = active_strategy(con, channel); rules = json.loads(cur["rules_json"]) if cur else {"pillar_weights": {}}
    pil = {g: v for g, v in report["by_pillar"].items() if g != "unassigned" and v["median_pct_viewed"] is not None}
    if len(pil) < 2 or any(v["n"] < min_n for v in pil.values()): return None
    w = dict(rules.get("pillar_weights") or {g: 1 / len(pil) for g in pil}); best = max(pil, key=lambda g: pil[g]["median_pct_viewed"]); worst = min(pil, key=lambda g: pil[g]["median_pct_viewed"])
    if best == worst: return None
    shift = min(max_shift, w.get(worst, 0) * .5); w[best] = w.get(best, 0) + shift; w[worst] = w.get(worst, 0) - shift
    tot = sum(w.values()); w = {k: round(v / tot, 4) for k, v in w.items()}
    return {"rules": {**rules, "pillar_weights": w}, "rationale": f"{best} median %viewed {pil[best]['median_pct_viewed']} vs {worst} {pil[worst]['median_pct_viewed']} (n={pil[best]['n']},{pil[worst]['n']}); bounded shift {shift:.3f}", "risk": "low"}


def apply_strategy(con, channel: str, proposal: dict, approved_by: str | None = None) -> int:
    if proposal["risk"] != "low" and not approved_by: raise PermissionError("major strategy change requires owner approval")
    cur = active_strategy(con, channel); v = (con.execute("SELECT MAX(version) m FROM strategies WHERE channel_id=?", (channel,)).fetchone()["m"] or 0) + 1
    con.execute("BEGIN IMMEDIATE")
    con.execute("UPDATE strategies SET active=0 WHERE channel_id=?", (channel,))
    con.execute("INSERT INTO strategies (channel_id, version, parent, rules_json, rationale, risk, active, approved_by, created_at) VALUES (?,?,?,?,?,?,1,?,?)",
                (channel, v, cur["version"] if cur else None, json.dumps(proposal["rules"]), proposal["rationale"], proposal["risk"], approved_by, DB.now_iso()))
    con.execute("COMMIT"); DB.audit(con, approved_by or "system", "strategy_apply", f"{channel}:v{v}", proposal); return v


def rollback_strategy(con, channel: str, reason: str) -> int:
    cur = active_strategy(con, channel)
    if not cur or cur["parent"] is None: raise ValueError("nothing to roll back to")
    con.execute("BEGIN IMMEDIATE"); con.execute("UPDATE strategies SET active=0 WHERE channel_id=?", (channel,))
    con.execute("UPDATE strategies SET active=1 WHERE channel_id=? AND version=?", (channel, cur["parent"])); con.execute("COMMIT")
    DB.audit(con, "system", "strategy_rollback", f"{channel}:v{cur['version']}->v{cur['parent']}", {"reason": reason}); return cur["parent"]


# ---------------------------------------------------------------- topic ranking (consumes strategy)
DEFAULT_W = {"relevance": .25, "demand": .25, "originality": .20, "feasibility": .15, "evidence": .15}


def rank_topics(candidates: list[dict], weights: dict | None = None, strategy_rules: dict | None = None) -> list[dict]:
    """candidates: {id, pillar, scores:{relevance,demand,originality,feasibility,evidence} in 0..1 or None, rejected?}.
    Missing demand stays missing: its weight is redistributed, never imputed. Strategy pillar weights act as a bounded multiplier."""
    w = weights or DEFAULT_W; pw = (strategy_rules or {}).get("pillar_weights") or {}; n_p = max(1, len(pw)); out = []
    for c in candidates:
        if c.get("rejected"): continue
        s = c["scores"]; avail = {k: v for k, v in w.items() if s.get(k) is not None}; tot = sum(avail.values()) or 1
        base = sum(s[k] * v for k, v in avail.items()) / tot
        mult = 1 + (pw.get(c.get("pillar"), 1 / n_p) * n_p - 1) * .5 if pw else 1.0  # 1.0 when pillar weight is uniform
        out.append({**c, "base": round(base, 4), "multiplier": round(mult, 4), "score": round(base * mult, 4), "missing": sorted(set(w) - set(avail))})
    return sorted(out, key=lambda x: (-x["score"], x["id"]))
