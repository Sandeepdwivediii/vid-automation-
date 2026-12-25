"""Environment discovery: tool paths, versions, hardware. Used by `studio doctor` and every subprocess call."""
from __future__ import annotations
import glob, json, os, platform, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / "models"


def _winget_ffmpeg() -> str | None:
    base = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    hits = sorted(glob.glob(str(base / "Gyan.FFmpeg*" / "*" / "bin" / "ffmpeg.exe")))
    return hits[-1] if hits else None


def tool(name: str) -> str | None:
    """Resolve an executable; FFmpeg also checked in the winget package dir (see DECISIONS D-009)."""
    env = os.environ.get(f"STUDIO_{name.upper()}")
    if env and Path(env).exists():
        return env
    p = shutil.which(name)
    if p:
        return p
    if name in ("ffmpeg", "ffprobe") and platform.system() == "Windows":
        f = _winget_ffmpeg()
        if f:
            cand = Path(f).with_name(name + ".exe")
            return str(cand) if cand.exists() else None
    return None


def ensure_path() -> None:
    """Put ffmpeg's directory on PATH for child processes (legacy bs.py calls bare `ffmpeg`)."""
    ff = tool("ffmpeg")
    if ff:
        d = str(Path(ff).parent)
        if d not in os.environ.get("PATH", ""):
            os.environ["PATH"] = d + os.pathsep + os.environ.get("PATH", "")


def run(args: list[str], timeout: float | None = None, **kw) -> subprocess.CompletedProcess:
    """Subprocess with argument arrays only (no shell), explicit timeout, captured text."""
    ensure_path()
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, **kw)


def doctor() -> dict:
    ensure_path()
    out: dict = {"os": f"{platform.system()} {platform.release()} {platform.version()}", "python": sys.version.split()[0], "machine": platform.machine(), "checks": {}}
    def ver(cmd):
        try:
            r = run(cmd, timeout=20)
            return (r.stdout or r.stderr).strip().splitlines()[0] if r.returncode == 0 else None
        except Exception:
            return None
    checks = out["checks"]
    for name, cmd, required in [("node", ["node", "-v"], True), ("ffmpeg", [tool("ffmpeg") or "ffmpeg", "-version"], True), ("ffprobe", [tool("ffprobe") or "ffprobe", "-version"], True)]:
        v = ver(cmd)
        checks[name] = {"ok": bool(v), "version": v, "required": required}
    chrome = None
    for c in [os.environ.get("CHROME_PATH"), "C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", shutil.which("google-chrome") or "", shutil.which("chromium") or ""]:
        if c and Path(c).exists():
            chrome = c; break
    checks["chrome"] = {"ok": bool(chrome), "path": chrome, "required": True}
    for mod in ["numpy", "kokoro_onnx", "faster_whisper", "pydantic", "fastapi", "soundfile"]:
        try:
            m = __import__(mod); checks[f"py:{mod}"] = {"ok": True, "version": getattr(m, "__version__", "?"), "required": mod in ("numpy", "pydantic")}
        except Exception as e:
            checks[f"py:{mod}"] = {"ok": False, "error": type(e).__name__, "required": mod in ("numpy", "pydantic")}
    kok = MODELS / "kokoro" / "kokoro-v1.0.fp16.onnx"
    checks["model:kokoro"] = {"ok": kok.exists(), "path": str(kok), "required": False, "fix": "see docs/SETUP.md (download kokoro-v1.0.fp16.onnx + voices-v1.0.bin)"}
    checks["model:whisper"] = {"ok": (MODELS / "whisper").exists(), "required": False}
    try:
        import urllib.request
        with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=1.5) as r:
            checks["ollama"] = {"ok": True, "models": [m["name"] for m in json.load(r).get("models", [])], "required": False}
    except Exception:
        checks["ollama"] = {"ok": False, "required": False, "note": "no local LLM server; FakeProvider/template mode only"}
    du = shutil.disk_usage(ROOT)
    out["disk_free_gb"] = round(du.free / 1e9, 1)
    out["ok"] = all(v["ok"] for v in checks.values() if v.get("required"))
    return out
