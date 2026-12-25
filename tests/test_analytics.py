"""Phase 5 with SYNTHETIC fixtures (tests/fixtures/youtube_synthetic.csv). Real owner exports: BLOCKED until supplied."""
import json, shutil
from pathlib import Path
import pytest
from studio import analytics as A

FX = Path(__file__).parent / "fixtures" / "youtube_synthetic.csv"
pillar = lambda r: "disasters" if "[disasters]" in (r.get("title") or "") else "myths"

def test_normalize_quarantine_and_nulls():
    n = A.normalize(FX, "youtube", "2026-12-21")
    assert len(n["ok"]) == 12 and len(n["quarantined"]) == 3
    reasons = " ".join(" ".join(q["reasons"]) for q in n["quarantined"])
    assert "not a YouTube video id" in reasons and "duplicate" in reasons and "formula-like" in reasons and "negative" in reasons
    r = n["ok"][0]; assert r["shares"] is None and r["impressions"] is None   # blank / absent stay NULL, not 0
    assert r["avg_view_duration_s"] == 40.0 and r["duration_s"] == 70.0

def test_import_idempotent(con, tmp_path, monkeypatch):
    monkeypatch.setattr(A, "IMPORTS", tmp_path / "imports")
    a = A.commit(con, FX, "history", "youtube", "2026-12-21"); assert a["status"] == "committed" and a["ok"] == 12
    b = A.commit(con, FX, "history", "youtube", "2026-12-21"); assert b["status"] == "duplicate"
    assert con.execute("SELECT COUNT(*) c FROM observations").fetchone()["c"] == 12
    assert (tmp_path / "imports").exists() and len(list((tmp_path / "imports").iterdir())) == 1

def test_observations_change_next_topic_and_rollback(con, tmp_path, monkeypatch):
    monkeypatch.setattr(A, "IMPORTS", tmp_path / "imports")
    cands = [{"id": "t-myth", "pillar": "myths", "scores": {"relevance": .8, "demand": None, "originality": .8, "feasibility": .8, "evidence": .8}},
             {"id": "t-disaster", "pillar": "disasters", "scores": {"relevance": .78, "demand": None, "originality": .78, "feasibility": .78, "evidence": .78}}]
    A.apply_strategy(con, "history", {"rules": {"pillar_weights": {"disasters": .5, "myths": .5}}, "rationale": "cold start: uniform", "risk": "low"})
    before = A.rank_topics(cands, strategy_rules=json.loads(A.active_strategy(con, "history")["rules_json"]))
    assert before[0]["id"] == "t-myth" and before[0]["missing"] == ["demand"]          # demand unknown: not imputed
    A.commit(con, FX, "history", "youtube", "2026-12-21")
    rep = A.weekly_report(con, "history", pillar_of=pillar); assert rep["by_pillar"]["disasters"]["n"] == 6
    prop = A.propose_strategy(con, "history", rep); assert prop and prop["rules"]["pillar_weights"]["disasters"] > .5
    v = A.apply_strategy(con, "history", prop)
    after = A.rank_topics(cands, strategy_rules=json.loads(A.active_strategy(con, "history")["rules_json"]))
    assert after[0]["id"] == "t-disaster"                                               # imported evidence changed the decision
    assert A.rollback_strategy(con, "history", "quality guardrail breached") == v - 1
    assert A.rank_topics(cands, strategy_rules=json.loads(A.active_strategy(con, "history")["rules_json"]))[0]["id"] == "t-myth"

def test_insufficient_sample_no_change(con):
    rep = {"by_pillar": {"a": {"n": 2, "median_pct_viewed": 80, "median_views": 1}, "b": {"n": 2, "median_pct_viewed": 20, "median_views": 1}}}
    assert A.propose_strategy(con, "history", rep) is None

def test_major_change_needs_approval(con):
    with pytest.raises(PermissionError): A.apply_strategy(con, "history", {"rules": {}, "rationale": "rebrand", "risk": "major"})

def test_retention_mapping_and_csv_escape():
    m = A.retention_to_scenes([(0, 1.0), (.5, .6), (1, .4)], 60, [{"id": "s1", "start": 0, "end": 30}, {"id": "s2", "start": 30, "end": 60}])
    assert m[0]["drop"] == pytest.approx(.4) and m[1]["drop"] == pytest.approx(.2)
    assert A.escape_csv_cell("=1+1") == "'=1+1" and A.escape_csv_cell("ok") == "ok"

def test_malformed_csv_rejected(tmp_path):
    p = tmp_path / "x.csv"; p.write_text("foo,bar\n1,2\n")
    with pytest.raises(A.ImportErrorStudio, match="no video id column"): A.preview(p)
    p.write_text(""); 
    with pytest.raises(A.ImportErrorStudio): A.preview(p)
