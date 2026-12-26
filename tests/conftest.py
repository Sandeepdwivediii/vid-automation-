import json, shutil, sys
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

@pytest.fixture
def con(tmp_path):
    from studio import db
    c = db.connect(tmp_path / "t.db")
    for ch in ("history", "roblox", "business", "mystery", "engineering", "horror"):
        c.execute("INSERT INTO channels (id,name,config_json,updated_at) VALUES (?,?,?,?)", (ch, ch, "{}", "now"))
    return c

@pytest.fixture
def proto():
    return {p.name.split(".")[0]: json.loads(p.read_text(encoding="utf-8")) for p in (ROOT / "prototypes").glob("*.script.json")}
