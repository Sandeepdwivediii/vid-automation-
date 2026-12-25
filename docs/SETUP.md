# Setup and operations

Tested on: Windows 11 (Ryzen 5 5600H, iGPU, 15 GB RAM). macOS/Linux: commands provided but **UNTESTED** (no OS evidence yet).

## 1. Prerequisites
| Tool | Windows | macOS | Linux |
|---|---|---|---|
| Node ≥ 22 | `winget install OpenJS.NodeJS` | `brew install node` | distro / nodesource |
| Python 3.11 + uv | `winget install astral-sh.uv` | `brew install uv` | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| FFmpeg | `winget install Gyan.FFmpeg` (auto-detected, D-009) | `brew install ffmpeg` | `apt install ffmpeg` |
| Chrome / Chromium / Edge | installed browser, or `CHROME_PATH` | same | `apt install chromium` |

## 2. Install
```bash
uv venv .venv --python 3.11
uv pip install --python .venv/Scripts/python.exe numpy kokoro-onnx soundfile faster-whisper pydantic fastapi uvicorn jsonschema pillow pytest   # Windows path; use .venv/bin/python elsewhere
# Kokoro TTS weights (Apache-2.0), ~205 MB:
mkdir -p models/kokoro && cd models/kokoro
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.fp16.onnx
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
# expected sha256: c1610a85…0204 (fp16 onnx), bca610b8…7fbf7d (voices)
cd ../..
# whisper base.en downloads automatically into models/whisper on first alignment (~140 MB)
python -m studio doctor        # all required checks must be ok:true
python -m studio --json init   # creates state/studio.db, loads channels/*.json
python -m pytest tests -q      # 27+ tests; integration tests need Chrome + ffmpeg
```

### Expressive voice (Chatterbox, MIT) — separate env because it needs torch
```bash
uv venv .venv-tts --python 3.11
uv pip install --python .venv-tts/Scripts/python.exe chatterbox-tts soundfile "setuptools<81"   # ~1.9 GB; model weights download on first run
```
Output carries Chatterbox's built-in Perth watermark (marks audio as AI-generated); do not remove it. If `.venv-tts` is missing, narration falls back to Kokoro automatically.

## 3. Daily use
```bash
python -m studio plan --date 2026-12-27      # enqueue 5 shorts (+ documentary on Sundays); idempotent
python -m studio run                          # worker: claims jobs, produces, stops at REVIEW (owner) or BLOCKED
python -m studio queue                        # status
python -m studio review <job> approve --reviewer <name>   # or reject --notes "..."
python -m studio produce <project_dir> [--preview-only]   # direct production of one script.json
python -m studio verify <project_dir>         # re-run artifact QA on the MP4
python -m studio resume                       # list stale leases (crashed workers); `run` resumes them
```
Exit codes: 0 ok, 1 failure/QA fail, 2 environment not ready.

## 4. Scheduling (local; nothing publishes automatically)
- **Windows Task Scheduler**: `schtasks /Create /TN MediaStudioDaily /SC DAILY /ST 05:30 /TR "\"<repo>\.venv\Scripts\python.exe\" -m studio plan && \"<repo>\.venv\Scripts\python.exe\" -m studio run"` (run from repo dir; set "Start in" to the repo).
- **cron (Linux)**: `30 5 * * * cd <repo> && .venv/bin/python -m studio plan && .venv/bin/python -m studio run >> state/run.log 2>&1`
- **launchd (macOS)**: a LaunchAgent plist with `ProgramArguments` = the same two commands via `/bin/sh -c`, `StartCalendarInterval` Hour 5 Minute 30.
Timezone: channel configs default to Asia/Kolkata; the scheduler uses the host clock — set the host TZ accordingly.

## 5. Backup / restore
```bash
python -c "from studio import db; c=db.connect(); db.backup(c, __import__('pathlib').Path('state/backups/studio-YYYYMMDD.db'))"
# artifacts/ is content-addressed and immutable: copy it with any file sync tool; `studio.store.verify()` re-hashes every blob.
# restore: stop workers, copy the backup over state/studio.db, run `python -m studio queue` to confirm.
```

## 6. Concurrency note
Renders contend for the GPU. Measured: >2 render workers slows the iGPU. Another process rendering on the same machine (e.g. a second project copy) can make frames 5–10× slower — check before benchmarking.
