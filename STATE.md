# STATE — Media Studio OS (sole progress record)

Spec: `MASTER_EXECUTION.md`. Map: `ARCHITECTURE_MAP.md`. Decisions: `docs/DECISIONS.md`. Baseline: `docs/BASELINE_REPORT.md`.
Repo root = `blocky-shorts/` (local git, never pushed). Python venv: `.venv` (uv). FFmpeg: winget Gyan build (see D-009).

## Active phase
**Phase 2 — Foundation** (Phase 1: 6 prototypes PASS automated QA; owner visual approval PENDING — approval boundary, not blocking infra work; do not scale output until approved)

## Next executable task
See "Phase 1 plan" — first unchecked item.

## Phase status
| Phase | Status | Evidence |
|---|---|---|
| 0 Discovery | VERIFIED | clap-town reproduced to MP4 (`work/baseline/out/clap_town.mp4`), throughput + determinism measured, BASELINE_REPORT.md |
| 1 Prototypes | PARTIALLY IMPLEMENTED (awaiting owner approval) | 6 MP4s in `work/proto/*/out/`, scripts in `prototypes/`, table in BASELINE_REPORT |
| 2 Foundation | NOT STARTED | — |
| 3 Production | NOT STARTED | — |
| 4 Intelligence | NOT STARTED | — |
| 5 Feedback | NOT STARTED | — |
| 6 Operations | NOT STARTED | — |
| 7 Capacity | NOT STARTED | — |

## Phase 1 (done except owner approval)
- [x] Motion engine `engines/motion/` (auto-selected when story.engine=="motion")
- [x] Map data, Playfair font (licenses vendored)
- [x] Kokoro narration per segment + whisper word alignment + WER gate
- [x] `studio/produce.py` pipeline with stages.json, qa.json, manifest.json, SRT/VTT, metadata
- [x] 6 prototypes produced and reviewed (see BASELINE_REPORT)
- [ ] OWNER: review `work/proto/*/out/*.mp4`, approve channel identities (provisional brands: HISTORY, ANIMATED / MONEY, MAPPED / THE UNEXPLAINED FILE / HOW IT WORKS / Yawn Town blocky)

## Phase 2 plan (foundation)
- [ ] `studio/contracts.py` pydantic models (ChannelConfig, Script/Segment/Claim/Source, SceneIntent, Timeline, QAReport, DeliveryManifest, Observation, Experiment, StrategyVersion) + JSON Schema export
- [ ] `studio/db.py` SQLite WAL + numbered migrations + all spec entities
- [ ] `studio/queue.py` job state machine, leases/heartbeats, retries/backoff, idempotency key, restart recovery
- [ ] `studio/store.py` content-addressed artifact store
- [ ] `studio/cli.py` (doctor, init, plan, produce, verify, resume, run-daily --dry-run, benchmark) JSON output + exit codes
- [ ] channel profiles `channels/*.json`
- [ ] tests/ (pytest): schema rejection, deterministic compile, migration, cache invalidation, restart recovery, duplicate prevention, legacy story.json compat

## How to run
`.venv/Scripts/python.exe -m studio.produce work/proto/<name>` (add `--preview-only` for contact sheet). Python must be the venv (kokoro/whisper).

## Verified environment facts
- Kokoro fp16 RTF ≈0.45 CPU; voices am_michael/af_heart/bm_george tested; whisper base.en round-trip intelligible (WER inflated by number formatting).
- GPU render 1080p ≈3 fps (2 workers); 720p ≈10 fps (1 worker). Frames deterministic per backend.

## Blockers / approvals pending
- Owner approval of channel identities and prototype visuals (Phase 1 gate) — pending.
- Real analytics exports — not supplied (Phase 5 real-data validation BLOCKED until supplied).

## Artifact index
- Baseline MP4: `work/baseline/out/clap_town.mp4` sha256 aaffd23b…b433 (gitignored, on disk)
- Models: `models/kokoro/` (fp16 onnx c1610a85…, voices bca610b8…), `models/whisper/` (base.en)
