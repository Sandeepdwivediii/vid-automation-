import time, pytest
from studio import orchestrator as O, db as DB

def test_migrations_idempotent(tmp_path):
    c = DB.connect(tmp_path / "m.db"); assert DB.schema_version(c) == len(DB.MIGRATIONS); assert DB.migrate(c) == []
    c2 = DB.connect(tmp_path / "m.db"); assert DB.schema_version(c2) == len(DB.MIGRATIONS)

def test_foreign_keys(con):
    with pytest.raises(Exception): con.execute("INSERT INTO jobs (idem_key, channel_id, slot, format, state, created_at, updated_at) VALUES ('k','nochan','s','short','QUEUED','t','t')")

def test_duplicate_enqueue(con):
    a, c1 = O.enqueue(con, "history", "2026-12-27", "short"); b, c2 = O.enqueue(con, "history", "2026-12-27", "short")
    assert a == b and c1 and not c2
    r, _ = O.enqueue(con, "history", "2026-12-27", "short", revision=2); assert r != a

def test_lease_exclusive_and_recovery(con):
    jid, _ = O.enqueue(con, "business", "d1", "short")
    j = O.claim(con, "w1", lease_s=60); assert j["id"] == jid
    assert O.claim(con, "w2", lease_s=60) is None            # leased elsewhere
    O.transition(con, jid, "SCRIPT", "w1"); O.transition(con, jid, "COMPILE", "w1")
    # simulate crash: lease expires; another worker reclaims at persisted state
    j2 = O.claim(con, "w2", lease_s=60, now=time.time() + 120); assert j2["id"] == jid and j2["state"] == "COMPILE" and j2["lease_owner"] == "w2"
    with pytest.raises(O.LeaseError): O.heartbeat(con, jid, "w1")

def test_retry_backoff_then_fail(con):
    jid, _ = O.enqueue(con, "mystery", "d1", "short", max_attempts=2)
    O.claim(con, "w"); O.transition(con, jid, "RENDER", "w")
    assert O.fail(con, jid, "w", "boom") == "RETRY_WAIT"
    assert O.claim(con, "w") is None                          # backoff not elapsed
    j = O.claim(con, "w", now=time.time() + 31); assert j["state"] == "RENDER"   # resumes at failed stage
    assert O.fail(con, jid, "w", "boom again") == "FAILED"

def test_illegal_transition_and_cancel(con):
    jid, _ = O.enqueue(con, "roblox", "d1", "short"); O.claim(con, "w")
    with pytest.raises(O.TransitionError): O.transition(con, jid, "READY", "w")   # cannot skip REVIEW
    O.cancel(con, jid); assert O.job(con, jid)["state"] == "CANCELLED"
    with pytest.raises(O.TransitionError): O.cancel(con, jid)

def test_review_not_claimable(con):
    jid, _ = O.enqueue(con, "engineering", "d1", "short"); O.claim(con, "w"); O.transition(con, jid, "REVIEW", "w")
    assert O.claim(con, "w2", now=time.time() + 10_000) is None
