# Blocky Shorts Engine — Architecture Map

Compact single-pass map of first-party code (vendor Three.js code excluded).

## Repository Layout
- `SKILL.md` — Guided 11-stage production workflow prompt (to be redesigned in Phase B draft / Phase D final, target 500–800 words).
- `engine/index.html` — Boot page, `@font-face` (`BS Bold`, `BS Black`), import map for `/engine/vendor/three.module.js`, error capture (`window.ENGINE_ERROR`).
- `engine/js/` — Core browser-side deterministic renderer (ES modules).
- `scripts/` — Local CLI drivers (Node + Python).
- `assets/sfx/` — 27 synthesized WAV sound effects (`clap_1..3`, `whoosh`, `impact`, `night_hit`, `day_chime`, etc.).
- `examples/clap-town/story.json` — Reference 9-shot, 24-line Short.
- `references/` — Human/LLM docs (`library.md`, `storyboard.md`, `audio.md`, `story-formula.md`, `qa-and-iteration.md`).

## First-Party Modules

| File | Responsibility | Key Exports / Interface |
|---|---|---|
| `engine/js/engine.js` | Timeline, shot/line timing, WebGL renderer (`EffectComposer` + `UnrealBloomPass` + `OutputPass`), mood/sky/lighting, actor/crowd/walker evaluation, camera solver (`SHOTSIZE`, `FROM`, `applyMove`, `whip`, `crash`, `punch`, `shake`), 2D overlay compositor, SFX event extraction. | `estimateLine()`, `window.ENGINE = { info(), events(), frame(i), frameAt(t), sheet(times, cols, tw), debugCam(t) }`, `window.READY` |
| `engine/js/characters.js` | Rounded-cylinder head, wrapped face decal, torso + canvas shirt decals (`shirtMaterial`), arms/hands, legs/shoes/skirt, hats/hair/accessories, 21 presets (`PRESETS`), seeded `randomSpec`. | `PRESETS`, `SKINS`, `SHIRTS`, `PANTS`, `randomSpec()`, `makeCharacter()`, `applyFace()`, `setTint()` |
| `engine/js/poses.js` | Flat pose dictionary (`hipY`, `hipDY`, `up`, `neck`, `aL`, `aR`, `lL`, `lR`, `body`, `bodyY`, `scale`), linear `blend`, 6 `BASES` (`idle`, `walk`, `run`, `sit`, `lie`, `float`), 34 `ACTIONS`, `applyPose`, `clapTimes`, `slamTimes`. | `REST()`, `blend()`, `BASES`, `ACTIONS`, `ACTION_NAMES`, `clapTimes()`, `slamTimes()`, `applyPose()` |
| `engine/js/faces.js` | 512×320 canvas face decal renderer (`eyes`, `brows`, `mouth`, `extras`), 29 `EXPRESSIONS`, blink/mouthOpen swap, cached materials. | `FW`, `FH`, `EXPRESSIONS`, `EXPRESSION_NAMES`, `faceMaterial()`, `faceParts()` |
| `engine/js/sets.js` | 9 environments (`plaza`, `street`, `living_room`, `bedroom`, `classroom`, `office`, `farm`, `clinic`, `studio`). Each returns `{ group, spots, interior, walkZone?, crowd?, setMood(m), update?(t), nightLight?, noSky? }`. | `SETS`, `SET_NAMES` |
| `engine/js/props.js` | 29 props/animals (`bulb`, `phone`, `book`, `paper`, `cup`, `pizza`, `trophy`, `money`, `gavel`, `mic`, `balloon`, `cake`, `alarm`, `laptop`, `sign`, `box`, `ball`, `car`, `chicken`, `rooster`, `dog`, `cat`, `tv`, `table`, `chair`, `podium`, `bed`, `tree`, `rock`, `sword`). | `PROPS`, `PROP_NAMES`, `makeProp()` |
| `engine/js/overlays.js` | 2D Canvas overlay layer: captions (`*highlight*`), 25 vector `ICONS`, `drawSign`, `drawStamp`, `drawSparkles`, `drawGlint`, `drawBurst`, `drawFloatIcon`, `drawBubble`, `drawTitle`, `vignette`, `flash`, `progressBar`. | `parseCaption()`, `plain()`, `drawCaption()`, `ICONS`, `drawIcon()`, `drawSign()`, `drawStamp()`, `drawSparkles()`, `drawGlint()`, `drawBurst()`, `drawFloatIcon()`, `drawBubble()`, `drawTitle()`, `vignette()`, `flash()`, `progressBar()` |
| `engine/js/util.js` | Math, easing (`E`), seeded PRNG (`rng`, `hash`), `canvasTex`, procedural textures (`tex`), cached materials (`M`), mesh helpers (`box`, `cyl`, `sph`, `emissive`, `textPlane`, `fitText`). | `clamp`, `lerp`, `inv`, `smooth`, `E`, `rng`, `hash`, `V`, `toV`, `deg`, `pick`, `noise1`, `canvasTex`, `noiseFill`, `tex`, `M`, `mesh`, `box`, `cyl`, `sph`, `emissive`, `textPlane`, `fitText` |
| `scripts/render.mjs` | Zero-dependency HTTP static server + raw CDP Chrome driver. Commands: `check`, `preview`, `frames`, `eval`. | CLI |
| `scripts/bs.py` | Audio + assembly CLI (Python + numpy + ffmpeg): `init`, `script`, `estimate`, `align` (energy DP / ElevenLabs JSON / SRT), `mix` (VO + SFX + ducked music + loudnorm -14 LUFS), `encode` (H.264/AAC MP4), `sfx-pack`. | CLI |
| `scripts/sfx_synth.py` | Deterministic numpy synthesizer for the 27 built-in WAV SFX files. | `build(out)` |
| `scripts/elevenlabs.py` | Optional stdlib-only ElevenLabs API client (`voices`, `tts`, `align`, `sfx`). Not required for core local pipeline. | CLI |
| `scripts/setup.sh` | Bash dependency check/installer (Linux/macOS oriented). | Shell script |

## Target V2 Logical Layers (Incremental)
1. **Orchestration** — `SKILL.md` + CLI entrypoints (`bs.py`, `render.mjs`, `v2_cli.py`).
2. **Intent** — Compact versioned intent JSON (`schemas/intent.schema.json`).
3. **Compiler** — Deterministic `intent -> story.json` compiler (`scripts/compiler.py`).
4. **Asset Registry** — Machine-readable `registry/assets.json` (exported/verified against engine).
5. **Motion** — Layered pose evaluation in `engine/js/poses.js` (posture, locomotion, action, emotion/gaze/speech, secondary motion) with joint ownership and deterministic easing/contact.
6. **Camera** — Narrative-aware framing & shot template helpers (`engine/js/engine.js` + `registry/templates.json`).
7. **Audio Timeline** — Authoritative VO integrity, alignment source tagging (`estimate|energy|srt|elevenlabs`), mix diagnostics (`scripts/bs.py`).
8. **Renderer** — Deterministic Three.js frame evaluation (`engine/js/engine.js`) with explicit seed/time and quality profiles.
9. **QA** — Pre-compile intent validation, post-compile story validation, frame/contact-sheet inspection, post-render integrity checks (`scripts/qa.py`).
10. **Cache** — Content-addressed manifest (`build/cache_manifest.json`) invalidating only affected frames/artifacts.

## Confirmed Defects / Limitations (Initial Code Audit)
- **Confirmed defect (Windows)**: `scripts/render.mjs` line 13 uses `new URL(import.meta.url).pathname` instead of `fileURLToPath`, producing `/C:/...` on Windows.
- **Confirmed defect (determinism)**: `sets.js` `plaza` `update(t)` creates a fresh `rng(99)` inside the update loop (okay), **but** `engine.js` `evalWalkers(n, t, set, offset)` calls `rng(500 + i)` per frame — deterministic per `i` and `t`, good; however `evalActor` relies on `A.nowT === t` caching across calls in `anchorOf` which can mismatch after `stageFrame` jumps.
- **Confirmed defect (cache/invalidation)**: `render.mjs frames` skips any existing `00000.jpg` without checking whether `story.json`, `timing.json`, engine code, resolution, or FPS changed (stale frames risk). Also does not validate non-empty/non-corrupt JPEGs.
- **Confirmed defect (typo/regex)**: `engine.js` line 25 `normalize` has broken Unicode range `[^a-z0-9À-]+` (replacement char).
- **Confirmed defect (cleanup)**: `render.mjs` `close()` kills Chrome with `SIGKILL` and immediately removes temp dir without waiting/handling Windows file locks (`rmSync` silently ignores). Also `openEngine` lacks per-frame timeout and proper error handling on worker crash.
- **Confirmed defect (camera)**: `engine.js` line 183 `const yaw = ... (tg[0].yaw + (tg[1]?.yaw ?? tg[0].yaw)) / 2 * 0` always zeroes multi-target yaw instead of averaging cleanly.
- **Confirmed defect (motion/lip-sync)**: `poses.js` `walk`/`run` use fixed sinusoidal cadence regardless of actual ground speed (foot sliding). `blend` lacks joint ownership / smooth expression transitions. Lip sync is pure `Math.sin(t * 17)` instead of speech-activity/audio-energy envelope.
- **Confirmed limitation (environment)**: `ffmpeg` and `ffprobe` are not installed on this Windows host; blocks `bs.py mix` loudnorm, `bs.py align` audio decode, and `bs.py encode` H.264/AAC MP4.
- **Confirmed limitation (validation)**: No JSON schemas for `story.json`, `intent.json`, or `timing.json`; unknown names only emit warnings and silently fall back.
- **Confirmed defect (cross-platform)**: `scripts/bs.py` writes files with default platform encoding (cp1252 on Windows) instead of explicit `encoding='utf-8'`, which can fail on Hindi/emoji/Unicode scripts.

## Media Studio OS layer (added Phases 1–2)
| Path | Plane | Responsibility |
|---|---|---|
| `studio/cli.py`, `studio/__main__.py` | control | `python -m studio doctor|init|plan|queue|run|produce|verify|validate|review|resume` |
| `studio/orchestrator.py` | control | job state machine, idempotency key, leases + background heartbeat, retry/backoff, cancel, `run_job` |
| `studio/db.py` | control | SQLite WAL, numbered migrations, all spec entities, audit, backup |
| `studio/store.py` | control | content-addressed immutable artifact store (`artifacts/`) |
| `studio/contracts.py` | all | pydantic contracts (Script, ChannelConfig, StrategyVersion, Experiment, AnalyticsObservation…); layer capability manifest read from engine source; `schemas/*.schema.json` export |
| `studio/voice.py` | production | VoiceProvider contract, Kokoro local TTS, per-segment cache, narration assembly (authoritative timing) |
| `studio/align.py` | production/eval | faster-whisper word timing mapped onto script words, number/abbrev normalisation, WER |
| `studio/compile.py` | production | script + measured timing → motion story or legacy blocky story/timing; narration time anchors; caption-band layout lint |
| `studio/produce.py` | production | stage pipeline → MP4, SRT/VTT, metadata, qa.json, manifest.json; `on_stage` callback for the queue |
| `studio/qa.py` | evaluation | editorial gate (claims/sources/rights), narration WER gate, ffprobe/blackdetect/freezedetect/ebur128/silence checks |
| `studio/music.py` | production | procedural original ambient beds |
| `engines/motion/` | production | Canvas2D motion engine (sky, terrain, sea, particles, silhouettes, text, labels, counters, bars, line, map, diagram, timeline, document, icon, image); same ENGINE API as blocky; selected by `story.engine == "motion"` |
| `channels/*.json` | config | 5 provisional channel profiles (ChannelConfig) |
| `prototypes/` | evidence | Phase 1 scripts + `gen_business.py` data-driven generator |
| `tests/` | evaluation | pytest gate suite; `manual_restart_recovery.py` failure injection |
Flow implemented so far: plan → queue → (script must exist) → editorial gate → narration → alignment → compile → check/preview → frames → music → mix → encode → QA → REVIEW → owner approve → READY. Research/scriptwriter (Phase 4), analytics (Phase 5), dashboard/export (Phase 6) not yet built.
