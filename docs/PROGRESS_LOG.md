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
| 2 | delivered 2026-12-25 (Chatterbox narrator, all segments Chatterbox, no Kokoro fallback; all QA pass) | dancing plague 57.8 s, mortgage 52.5 s, voynich 65.4 s, GPS 59.1 s, lying-town (blocky; replaced sneeze-freeze before approval) 54.6 s, tunguska 110.1 s | `docs/scripts/batch2_approved.md`; generator `prototypes/batch2.py`; `DELIVERY/batch2/`; mortgage numbers re-computed from `work/data/MORTGAGE30US.csv` with asserts |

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
- Generators that read channel files are not frozen: changing a channel voice block would re-voice an old batch on re-run. Batch 2 now pins its voice (`LEGACY_VOICE`); a test checks every batch-2 voice block is unchanged.
- 2026-12-25 batch runner regression on batch 2: early QA framing caught 2 off-frame `track-right` shots in the delivered lying-town short; the runner summary exposed 2 Kokoro-fallback sentences in the delivered Voynich short ("Prescott Currier.", "An elaborate hoax?"), missed by the manual check. Cause: Whisper mishears rare names in very short lines. Fixed with a proper-noun ASR vocabulary hint + best-of-3 Chatterbox takes + short-line acceptance; both videos re-rendered.
- Blocky crowds must sit under a shot's `extras.crowd`; a top-level shot `crowd` is silently ignored (batch 1's mayor shots had no crowd). Crowds stand between a front camera and the stage, so podium shots need a raised `raw` camera over their heads.
- A blocky cast look is fixed per name for the whole video; shot-level `shirt` etc. are ignored. Use a second cast name for a costume change.
- QA blackdetect flags `space`-sky scenes before their first element animates in. Use `deep` sky or show something from frame 0.
- Whisper writes decimals as "6 .18%"; segment WER is now computed on the joined ASR text (`studio/align.py`). Delete `build/align.json` to re-check after align changes (it is cached).
- Chatterbox narration runs ~10% shorter than the word-count estimate: the 2-min script came out at 99 s before pause tuning (sentence_pause .5, segment pause ≥1.0 s).
- Failure injection: a lease expired during long stages. Fixed with a background Heartbeat thread.
- Tests: an all-black video passed QA because of the fade allowance. Fixed.
- Another process rendering from a different project copy (`work\midnight-knock`) slowed renders about 10×. Check for this before benchmarking.

## 2026-12-26 batch 3 + engine upgrade
- Batch 3 = blocky only (owner request): "The Town Where Hiccups Teleport You", 69.9 s. Delivered by manual override: per-segment ASR can't transcribe "Hic" (TTS respelling Hic→Hick in `channels/pronunciation.json`). Fixed: bs.py read story.json without UTF-8, so an emoji crashed encode.
- Audio system `studio/sound.py` (`docs/AUDIO.md`). Measured on 5 projects: music -22.9…-24.6 dB, ambience -27…-29 dB vs narration, speech-band SNR median 22–23 dB (p10 ≈ 13), mix WER = dry WER, 0 clipped samples, -14.5 LUFS / -1.7 dBTP after the gain + 4x-oversampled limiter stage.
- Engines: blocky `life.js` (idle/gaze/reactions/atmosphere/director, speed-matched walk, footsteps, knock) and motion `looks.js` (category grade/atmosphere/camera). Motion grade rewritten from canvas filter (+123 % render time) to blend-mode fills (≈0 %); blocky life ≈0 % overhead. Captions off by default.
- Pitfall: the blocky director's orbit + side swing showed backs on two-person profile shots, so orbits are now solo/facing-camera only.

## Measured environment facts
- Host: Ryzen 5 5600H, 15.4 GB RAM, AMD iGPU (no CUDA), Windows 11.
- Kokoro fp16 RTF ≈ 0.45 on CPU. Chatterbox ≈ 8–12× realtime on CPU. Whisper base.en round-trips intelligibly.
- GPU render: 1080p ≈ 3 fps (2 workers); 720p ≈ 10 fps (1 worker). Frames are deterministic per backend.
- Ollama qwen2.5:7b: 6.7 tok/s, 14 s cold load, valid JSON with `format: json`. Output is generic (drafts only).
- Models: `models/kokoro/` (fp16 onnx c1610a85…, voices bca610b8…), `models/whisper/` (base.en).
