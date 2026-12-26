# Blocky Shorts Engine — Architecture Map

Compact single-pass map of first-party code (vendor Three.js code excluded).

## Repository Layout
- `START.md` — session entry point (status, index). `SKILL.md` — legacy guided single-video workflow (user-supplied voice-over).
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
| `engine/js/life.js` | Life layer: organic idle, talk gestures, attention/gaze, reactions (`shotBeats`, `focusAt`, `gazeYaw`, `reactionAt`), camera director (`direct`, `breathe`), atmosphere (motes/fireflies/dust, birds), tree sway. | `idleLife`, `talkGesture`, `flinch`, `direct`, `breathe`, `makeAtmosphere`, `sway` |
| `engine/js/util.js` | Math, easing (`E`), seeded PRNG (`rng`, `hash`), `canvasTex`, procedural textures (`tex`), cached materials (`M`), mesh helpers (`box`, `cyl`, `sph`, `emissive`, `textPlane`, `fitText`). | `clamp`, `lerp`, `inv`, `smooth`, `E`, `rng`, `hash`, `V`, `toV`, `deg`, `pick`, `noise1`, `canvasTex`, `noiseFill`, `tex`, `M`, `mesh`, `box`, `cyl`, `sph`, `emissive`, `textPlane`, `fitText` |
| `scripts/render.mjs` | Zero-dependency HTTP static server + raw CDP Chrome driver. Commands: `check`, `preview`, `scan` (early-QA luma + blocky framing → `build/scan.json`), `frames`, `eval`. | CLI |
| `scripts/bs.py` | Audio + assembly CLI (Python + numpy + ffmpeg): `init`, `script`, `estimate`, `align` (energy DP / ElevenLabs JSON / SRT), `mix` (VO + SFX + ducked music + loudnorm -14 LUFS), `encode` (H.264/AAC MP4), `sfx-pack`. | CLI |
| `scripts/sfx_synth.py` | Deterministic numpy synthesizer for the 27 built-in WAV SFX files. | `build(out)` |
| `scripts/elevenlabs.py` | Optional stdlib-only ElevenLabs API client (`voices`, `tts`, `align`, `sfx`). Not required for core local pipeline. | CLI |
| `scripts/setup.sh` | Bash dependency check/installer (Linux/macOS oriented). | Shell script |

## Known engine limitations (open)
- `engine/js/engine.js`: camera multi-target yaw is multiplied by 0 (averaging disabled); `life.direct` therefore avoids orbits on multi-actor shots.
- `engine/js/poses.js`: `blend` has no joint ownership (life.js tracks neck/arm use per frame instead). Walk/run cadence is now speed-matched.
- `evalActor` caches on `A.nowT === t`, which can mismatch after `stageFrame` jumps.
- `scripts/render.mjs` `close()` SIGKILLs Chrome and deletes the temp dir after 150 ms (Windows file locks are ignored).
- `scripts/bs.py`: story.json/line writes are UTF-8 now; other legacy writes are ASCII-only content.
- Unknown story names only warn and fall back silently (no JSON schema for legacy `story.json`).
Fixed since the initial audit: Windows `fileURLToPath`, content-addressed frame cache, ffmpeg availability (D-009).

## Media Studio OS layer (added Phases 1–2)
| Path | Plane | Responsibility |
|---|---|---|
| `studio/cli.py`, `studio/__main__.py` | control | `python -m studio doctor|init|plan|queue|run|produce|verify|validate|review|resume` |
| `studio/orchestrator.py` | control | job state machine, idempotency key, leases + background heartbeat, retry/backoff, cancel, `run_job` |
| `studio/db.py` | control | SQLite WAL, numbered migrations, all spec entities, audit, backup |
| `studio/store.py` | control | content-addressed immutable artifact store (`artifacts/`) |
| `studio/contracts.py` | all | pydantic contracts (Script, ChannelConfig, StrategyVersion, Experiment, AnalyticsObservation…); layer capability manifest read from engine source; `schemas/*.schema.json` export |
| `studio/voice.py` | production | Kokoro + Chatterbox providers, narrative director `direct()`, MOODS (intensity/pace/pitch), per-sentence cache + ASR verify + fallback, narration assembly (authoritative timing) |
| `studio/tts_chatterbox_worker.py` | production | runs in `.venv-tts`; loads Chatterbox once per video |
| `studio/align.py` | production/eval | faster-whisper word timing mapped onto script words, number/abbrev normalisation, WER |
| `studio/compile.py` | production | script + measured timing → motion story or legacy blocky story/timing; narration time anchors; caption-band layout lint |
| `studio/produce.py` | production | stage pipeline → MP4, SRT/VTT, metadata, qa.json, manifest.json; `on_stage` callback for the queue |
| `scripts/run_batch.py` | control | one-command batch: generator `SCRIPTS` → preview → auto length tuning → early QA → render → final QA → strips → DELIVERY + titles; resumable state `output/batchN/run_state.json`, logs `work/batchN_logs/`, `SUMMARY.md` |
| `studio/tune.py` | production | duration tuning by inter-segment pause delta (+ sentence_pause when capped); never touches words or TTS |
| `studio/early_qa.py` | evaluation | pre-render gate: near-black runs from `render.mjs scan` luma, narration WER, blocky framing heuristic, engine warnings |
| `studio/qa.py` | evaluation | editorial gate (claims/sources/rights), narration WER gate, ffprobe/blackdetect/freezedetect/ebur128/silence checks |
| `studio/music.py` | production | legacy single procedural bed (`audio.engine: legacy`) |
| `studio/sound.py` | production/eval | category audio: 8 procedural music styles (intensity-driven layers), 18 ambience beds, soft SFX pack, level-targeted mix (ducking + voice pocket + 2-pass loudnorm), audio QA (levels, speech-band SNR, clipping, sync, ASR) → `build/audio_qa.json`; see `docs/AUDIO.md` |
| `engines/motion/looks.js` | production | category looks: blend-mode grade, grain/vignette, atmosphere (fog, motes, dust, rays, grid, specks, bokeh), default camera repertoire + micro-motion |
| `engines/motion/` | production | Canvas2D motion engine (sky, terrain, sea, particles, silhouettes, text, labels, counters, bars, line, map, diagram, timeline, document, icon, image); same ENGINE API as blocky; selected by `story.engine == "motion"` |
| `channels/*.json` | config | 5 provisional channel profiles (ChannelConfig) |
| `prototypes/` | evidence | Phase 1 scripts + `gen_business.py` data-driven generator |
| `tests/` | evaluation | pytest gate suite; `manual_restart_recovery.py` failure injection |
Flow implemented so far: plan → queue → (script must exist) → editorial gate → narration → alignment → compile → check/preview → frames → music → mix → encode → QA → REVIEW → owner approve → READY. Research/scriptwriter (Phase 4), analytics CLI wiring (Phase 5), dashboard/export (Phase 6) not yet built. `studio/analytics.py` implements import, weekly report, strategy versions and ranking.
