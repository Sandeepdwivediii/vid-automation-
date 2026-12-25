# Progress log (durable history; current status lives in START.md)

## Phase evidence
| Phase | Status | Evidence |
|---|---|---|
| 0 Discovery | VERIFIED | clap-town reproduced to MP4 (`work/baseline/out/clap_town.mp4`, sha256 aaffd23b…b433); throughput and determinism in `docs/BASELINE_REPORT.md` |
| 1 Prototypes | VERIFIED (owner approved 2026-12-25) | 6 MP4s in `work/proto/*/out/`, scripts in `prototypes/`, table in BASELINE_REPORT |
| 2 Foundation | VERIFIED (core) | pytest suite (35 pass); real kill/resume of a queued job → REVIEW (`tests/manual_restart_recovery.py`); duplicate plan → 0 new jobs |
| 3 Production | PARTIALLY IMPLEMENTED | batch workflow produces and QA-passes shorts and 2-min videos (batch 1); full 8–12 min documentary not built |
| 4 Intelligence | NOT STARTED | topic ranking exists in `studio/analytics.py`; research providers and scriptwriter not built (Ollama qwen2.5:7b installed, not wired) |
| 5 Feedback | PARTIALLY IMPLEMENTED | `studio/analytics.py`: import/quarantine/idempotency, weekly report, retention→scene map, versioned strategy + rollback, ranking; tested only on a synthetic fixture. No CLI wiring or report rendering |
| 6 Operations | NOT STARTED | — |
| 7 Capacity | NOT STARTED | — |

## Owner decisions (2026-12-25)
- Prototypes approved as "clear and nice"; provisional brands accepted: HISTORY, ANIMATED / MONEY, MAPPED / THE UNEXPLAINED FILE / HOW IT WORKS / Yawn Town.
- Targets: shorts 50–70 s; long videos ~2 min for now.
- Workflow: "start" → 6 scripts → approval → one video each (`docs/WORKFLOW.md`).
- All permissions granted for local tools (Ollama installed). Paid services still need explicit approval.
- "No sound" report: the audio was present (AAC, −14 LUFS); the VS Code preview can't decode AAC. Play in VLC or Windows Media Player. Only one MP4 per video (no MP3 copies).
- Voice: VoiceStudio rejected (default OmniVoice weights are CC-BY-NC). Chatterbox (MIT) adopted (D-016). The owner's voice brief was applied as one young male narrator with genre moods (`docs/VOICE_DIRECTION.md`).

## Batch log
| Batch | Status | Videos | Notes |
|---|---|---|---|
| 1 | delivered 2026-12-25 (Kokoro voice) | emu 69.3 s, unemployment 50.6 s, dyatlov 74.1 s (over the 70 s target), noise-cancel 56.0 s, float-town 49.9 s, halifax 140.1 s | `docs/scripts/batch1_approved.md`; generator `prototypes/batch1.py`; `DELIVERY/batch1/` |
| voice test | 2026-12-25 | dyatlov (Chatterbox) 62.5 s; float-town (young narrator) 47.9 s, QA pass | `DELIVERY/voice_test/`; the new voice runs slightly faster, so pad pauses to reach 50 s |
| 2 | scripts awaiting approval | dancing plague, mortgage 7.21%, voynich, GPS, sneeze-freeze (blocky), tunguska (2 min) | facts verified via Wikipedia/FRED 2026-12-25; `SCRIPTS_FOR_APPROVAL.md` |

## Backlog (detail)
- [ ] Blocky camera occlusion: desks block the subject in classroom shots; a held paper prop is not visible.
- [ ] Full 8–12 min documentary: chapter assembly in `produce`.
- [ ] Blocky polish:
  - foot locking and gait
  - overlay-aware camera (no sign over a face)
  - cry-pose face visibility
  - story bible persistence (`channels/roblox_bible.json`)
- [ ] Scene-level content hashes for scene-only re-renders (the frame cache is currently keyed to the whole video).
- [ ] Better illustration assets (tank, buildings) and landscape layout templates.
- [ ] Owner visual review screen; Phase 4 research agents; Phase 5 CLI wiring + real data; Phases 6–7.

## Lessons found by testing
- Failure injection: a lease expired during long stages. Fixed with a background Heartbeat thread.
- Tests: an all-black video passed QA because of the fade allowance. Fixed.
- Another process rendering from a different project copy (`work\midnight-knock`) slowed renders about 10×. Check for this before benchmarking.

## Measured environment facts
- Host: Ryzen 5 5600H, 15.4 GB RAM, AMD iGPU (no CUDA), Windows 11.
- Kokoro fp16 RTF ≈ 0.45 on CPU. Chatterbox ≈ 8–12× realtime on CPU. Whisper base.en round-trips intelligibly.
- GPU render: 1080p ≈ 3 fps (2 workers); 720p ≈ 10 fps (1 worker). Frames are deterministic per backend.
- Ollama qwen2.5:7b: 6.7 tok/s, 14 s cold load, valid JSON with `format: json`. Output is generic (drafts only).
- Models: `models/kokoro/` (fp16 onnx c1610a85…, voices bca610b8…), `models/whisper/` (base.en).
