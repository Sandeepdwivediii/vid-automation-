# STATE — Media Studio OS (sole progress record)

Spec: `MASTER_EXECUTION.md`. Map: `ARCHITECTURE_MAP.md`. Decisions: `docs/DECISIONS.md`. Baseline: `docs/BASELINE_REPORT.md`.
Repo root = `blocky-shorts/` (local git, never pushed). Python venv: `.venv` (uv). FFmpeg: winget Gyan build (see D-009).

## Active phase
**Phase 3/4 — Production + Intelligence** (Phase 1: 6 prototypes PASS automated QA; owner visual approval PENDING — approval boundary, not blocking infra work; do not scale output until approved)

## Next executable task
Batch 1 DELIVERED (6 videos, all QA pass) → `DELIVERY/batch1/` + TITLES_AND_DESCRIPTIONS.md. Batch 2 scripts in `SCRIPTS_FOR_APPROVAL.md` — WAITING on owner approval → then write `prototypes/batch2.py` (scenes) like batch1.py and produce into output/batch2/. Phase 3 items: see "Phase 3 backlog".

## Owner decisions (2026-12-25)
- Prototypes approved as "clear and nice"; channel brands accepted. Owner reported "no sound": root cause = VS Code preview cannot decode AAC (audio verified present: AAC stereo −14 LUFS, whisper transcribes the MP4 audio). Fix: pipeline now also writes `<id>_play.mp4` (MP3 audio); sound-check copies in `SOUND_CHECK/`.
- Targets: shorts 50–70 s; long videos 2 min (for now).
- Workflow: owner says start → agent delivers 6 scripts (5 shorts + 1 two-minute video) in `SCRIPTS_FOR_APPROVAL.md` → owner approves → agent produces one video per approved script.
- All blockers/permissions granted: Ollama 0.40.26 installed (winget), pulling qwen2.5:7b for the runtime scriptwriter.

## Phase status
| Phase | Status | Evidence |
|---|---|---|
| 0 Discovery | VERIFIED | clap-town reproduced to MP4 (`work/baseline/out/clap_town.mp4`), throughput + determinism measured, BASELINE_REPORT.md |
| 1 Prototypes | VERIFIED (owner approved 2026-12-25) | 6 MP4s in `work/proto/*/out/`, scripts in `prototypes/`, table in BASELINE_REPORT |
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

## ON HOLD (owner, 2026-12-25)
- Voice: RESOLVED 2026-12-25 → Chatterbox (MIT) expressive male narration with situation moods (D-016); channel voice blocks in channels/*.json. Previously considered VoiceStudio (github.com/debpalash/VoiceStudio, AGPL-3.0 app, Electron + local API/CLI, CPU OK on Windows). BLOCKER: default OmniVoice weights are CC-BY-NC (non-commercial) — owner must confirm commercial intent / pick a commercially licensed engine before integration. Not installed yet. Original note — owner wants a voice file that uses voice information and handles voiceover by situation; keep a MALE voice. Owner will provide details — do NOT build until received. Current state: per-channel Kokoro voices + sentence pacing (Kokoro remains the active provider) + FX in studio/voice.py & produce.py.
- Voice brief APPLIED 2026-12-25 (owner text in docs/VOICE_DIRECTION.md): single narrator identity for all channels (assets/voices/narrator_young_male_ref.wav, synthetic young American male), genre via voice.default_mood, narrative director `direct()` (hook/reveal/genre/dark/urgent per sentence), MOODS with exaggeration+cfg+rubberband tempo/pitch, reveal micro-pauses, fx `studio` (clean, no bass boost/echo). Test render: output/voice_test/float-town -> DELIVERY/voice_test/.
- Batch 2 approval also pending (owner said "wait").

## Batch log
| batch | status | videos | notes |
|---|---|---|---|
| 1 | delivered 2026-12-25 | emu 69.3s, unemployment 50.6s, dyatlov 74.1s (over 70 target), noise-cancel 56.0s, float-town 49.9s, halifax 140.1s | scripts archived docs/scripts/batch1_approved.md; generator prototypes/batch1.py |
| 2 | scripts awaiting approval | dancing plague, mortgage 7.21%, voynich, GPS, sneeze-freeze (blocky), tunguska (2 min) | facts verified via Wikipedia/FRED 2026-12-25 |

Voice direction (owner request): sentence-level synthesis with situation-aware pauses, per-segment speed, channel voice FX (warm/suspense/documentary) — `studio/voice.py`, `studio/produce.py`.

## Phase 3 backlog (production quality)
- [ ] blocky camera occlusion: desks block subject in classroom shots (camera should avoid occluders); held paper prop not visible
- [ ] blocky `float` now supports `height` (engine change, backward compatible)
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
- Runtime LLM: approved; Ollama installed; qwen2.5:7b pulled. Benchmark (CPU, this laptop): 6.7 tok/s generation, 14 s cold load, valid JSON with `format: json`. ~2–3 min per full script draft. Output quality: generic/plain — usable for drafts/outlines, must pass editorial gate + owner approval; not yet wired as ModelProvider.
- Phase 1 gate: owner approved visuals (2026-12-25).
- Real analytics exports — not supplied (Phase 5 real-data validation BLOCKED until supplied).

## Artifact index
- Baseline MP4: `work/baseline/out/clap_town.mp4` sha256 aaffd23b…b433 (gitignored, on disk)
- Models: `models/kokoro/` (fp16 onnx c1610a85…, voices bca610b8…), `models/whisper/` (base.en)
