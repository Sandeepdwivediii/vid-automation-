# STATE — Media Studio OS (sole progress record)

Spec: `MASTER_EXECUTION.md`. Map: `ARCHITECTURE_MAP.md`. Decisions: `docs/DECISIONS.md`. Baseline: `docs/BASELINE_REPORT.md`.
Repo root = `blocky-shorts/` (local git, never pushed). Python venv: `.venv` (uv). FFmpeg: winget Gyan build (see D-009).

## Active phase
**Phase 3/4 — Production + Intelligence** (Phase 1: 6 prototypes PASS automated QA; owner visual approval PENDING — approval boundary, not blocking infra work; do not scale output until approved)

## Next executable task
Phase 4: research providers + topic ranking + scriptwriter (needs local LLM decision, see Blockers). Phase 3 items: see "Phase 3 backlog".

## Phase status
| Phase | Status | Evidence |
|---|---|---|
| 0 Discovery | VERIFIED | clap-town reproduced to MP4 (`work/baseline/out/clap_town.mp4`), throughput + determinism measured, BASELINE_REPORT.md |
| 1 Prototypes | PARTIALLY IMPLEMENTED (awaiting owner approval) | 6 MP4s in `work/proto/*/out/`, scripts in `prototypes/`, table in BASELINE_REPORT |
| 2 Foundation | VERIFIED (core) | 27 pytest pass; real kill/resume of a queued job → REVIEW (tests/manual_restart_recovery.py); duplicate plan → 0 new jobs |
| 3 Production | NOT STARTED | — |
| 4 Intelligence | NOT STARTED (ranking function exists in analytics.py) | blocked on runtime LLM decision for scriptwriter; research providers not built |
| 5 Feedback | PARTIALLY IMPLEMENTED | `studio/analytics.py`: import/quarantine/idempotency, weekly report, retention→scene map, versioned strategy + rollback, strategy-aware ranking; 7 tests on SYNTHETIC fixture. Real-data validation BLOCKED (no owner export yet). No CLI wiring / report rendering yet |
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
- [x] `studio/contracts.py` pydantic models (ChannelConfig, Script/Segment/Claim/Source, SceneIntent, Timeline, QAReport, DeliveryManifest, Observation, Experiment, StrategyVersion) + JSON Schema export
- [x] `studio/db.py` SQLite WAL + numbered migrations + all spec entities
- [x] `studio/queue.py` job state machine, leases/heartbeats, retries/backoff, idempotency key, restart recovery
- [x] `studio/store.py` content-addressed artifact store
- [x] `studio/cli.py` (doctor, init, plan, produce, verify, resume, run-daily --dry-run, benchmark) JSON output + exit codes
- [x] channel profiles `channels/*.json`
- [x] tests/ (pytest): schema rejection, deterministic compile, migration, cache invalidation, restart recovery, duplicate prevention, legacy story.json compat

## Phase 3 backlog (production quality)
- [ ] full 8–12 min documentary (chaptered, multi-script) — needs chapter assembly in produce
- [ ] Roblox Blocky C–D: foot locking/gait, camera overlay-awareness (sign over face), cry pose face visibility; story bible persistence (`channels/roblox_bible.json`)
- [ ] scene-level content hashes + scene-only rerender (currently frame cache is whole-video keyed)
- [ ] better illustration assets (tank/buildings), landscape layout templates
- [ ] multimodal/owner visual review screen

## Phase 2 notes
- Found by failure injection: lease expired during long stages → fixed with background Heartbeat thread.
- Found by tests: all-black video passed QA (fade allowance) → fixed.
- Another agent/process rendered `work\midnight-knock` from a different project copy concurrently, inflating render times ~10×; check before benchmarking.

## How to run
`.venv/Scripts/python.exe -m studio.produce work/proto/<name>` (add `--preview-only` for contact sheet). Python must be the venv (kokoro/whisper).

## Verified environment facts
- Kokoro fp16 RTF ≈0.45 CPU; voices am_michael/af_heart/bm_george tested; whisper base.en round-trip intelligible (WER inflated by number formatting).
- GPU render 1080p ≈3 fps (2 workers); 720p ≈10 fps (1 worker). Frames deterministic per backend.

## Blockers / approvals pending
- Runtime local LLM: none installed. Phase 4 scriptwriting needs either (a) owner approval to install Ollama + a ~2–5 GB model, or (b) template/deterministic scripts + human-authored scripts. Decision pending.
- Owner approval of channel identities and prototype visuals (Phase 1 gate) — pending.
- Real analytics exports — not supplied (Phase 5 real-data validation BLOCKED until supplied).

## Artifact index
- Baseline MP4: `work/baseline/out/clap_town.mp4` sha256 aaffd23b…b433 (gitignored, on disk)
- Models: `models/kokoro/` (fp16 onnx c1610a85…, voices bca610b8…), `models/whisper/` (base.en)
