# STATE — Media Studio OS (sole progress record)

Spec: `MASTER_EXECUTION.md`. Map: `ARCHITECTURE_MAP.md`. Decisions: `docs/DECISIONS.md`. Baseline: `docs/BASELINE_REPORT.md`.
Repo root = `blocky-shorts/` (local git, never pushed). Python venv: `.venv` (uv). FFmpeg: winget Gyan build (see D-009).

## Active phase
**Phase 1 — Prototypes** (Phase 0 gate PASSED 2026-12-25, commit 452bd2b)

## Next executable task
See "Phase 1 plan" — first unchecked item.

## Phase status
| Phase | Status | Evidence |
|---|---|---|
| 0 Discovery | VERIFIED | clap-town reproduced to MP4 (`work/baseline/out/clap_town.mp4`), throughput + determinism measured, BASELINE_REPORT.md |
| 1 Prototypes | IN PROGRESS | — |
| 2 Foundation | NOT STARTED | — |
| 3 Production | NOT STARTED | — |
| 4 Intelligence | NOT STARTED | — |
| 5 Feedback | NOT STARTED | — |
| 6 Operations | NOT STARTED | — |
| 7 Capacity | NOT STARTED | — |

## Phase 1 plan
- [ ] Motion engine (`engines/motion/`, Canvas2D, same ENGINE API as blocky) + render.mjs `--engine` flag
- [ ] World map data (Natural Earth via world-atlas, public domain/ISC) vendored with license
- [ ] Voice: Kokoro TTS per narration segment → vo.wav + exact segment timing; whisper word timing for captions
- [ ] Prototype pipeline script: script.json → VO → scenes → frames → mix → MP4 → QA
- [ ] Prototypes: history, roblox (blocky engine + Kokoro VO), business, mystery/what-if, how-things-work, documentary segment (1920×1080)
- [ ] Visual review (contact sheets) + measurements per prototype; owner approval pending

## Verified environment facts
- Kokoro fp16 RTF ≈0.45 CPU; voices am_michael/af_heart/bm_george tested; whisper base.en round-trip intelligible (WER inflated by number formatting).
- GPU render 1080p ≈3 fps (2 workers); 720p ≈10 fps (1 worker). Frames deterministic per backend.

## Blockers / approvals pending
- Owner approval of channel identities and prototype visuals (Phase 1 gate) — pending.
- Real analytics exports — not supplied (Phase 5 real-data validation BLOCKED until supplied).

## Artifact index
- Baseline MP4: `work/baseline/out/clap_town.mp4` sha256 aaffd23b…b433 (gitignored, on disk)
- Models: `models/kokoro/` (fp16 onnx c1610a85…, voices bca610b8…), `models/whisper/` (base.en)
