"""Content-addressed artifact store: artifacts/<sha[:2]>/<sha><ext>. Immutable: existing blobs are never overwritten."""
from __future__ import annotations
import hashlib, shutil
from pathlib import Path
from .env import ROOT
from . import db as DB

STORE = ROOT / "artifacts"


def sha256_file(p: Path, chunk=1 << 20) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(chunk): h.update(b)
    return h.hexdigest()


def put(con, src: Path, kind: str, store: Path = STORE) -> str:
    src = Path(src); sha = sha256_file(src); dst = store / sha[:2] / (sha + src.suffix.lower())
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True); tmp = dst.with_suffix(dst.suffix + ".tmp"); shutil.copyfile(src, tmp); tmp.replace(dst)
    elif sha256_file(dst) != sha: raise RuntimeError(f"store corruption: {dst} hash mismatch")
    con.execute("INSERT OR IGNORE INTO artifacts (sha256, kind, path, bytes, created_at) VALUES (?,?,?,?,?)", (sha, kind, str(dst.relative_to(store.parent) if store.parent in dst.parents else dst), dst.stat().st_size, DB.now_iso()))
    return sha


def path_of(con, sha: str, store: Path = STORE) -> Path:
    r = con.execute("SELECT path FROM artifacts WHERE sha256=?", (sha,)).fetchone()
    if not r: raise KeyError(sha)
    p = Path(r["path"]); return p if p.is_absolute() else store.parent / p


def verify(con, store: Path = STORE) -> list[str]:
    bad = []
    for r in con.execute("SELECT sha256, path FROM artifacts"):
        p = Path(r["path"]); p = p if p.is_absolute() else store.parent / p
        if not p.exists() or sha256_file(p) != r["sha256"]: bad.append(r["sha256"])
    return bad
