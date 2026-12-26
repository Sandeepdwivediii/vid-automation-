# Authoring cheat sheet: write `prototypes/batchN.py` without rediscovering the engines

Copy `prototypes/batch2.py` as the template (helpers `voice()`, `seg()`, `WIKI()`, `C()`). **Replace its pinned `LEGACY_VOICE` helper** with the channel block: `v = deepcopy(json.load(channels/<channel>.json)["voice"])`, so new batches get the category narrators. The template it ends with `SCRIPTS = [...]` in delivery order, which `scripts/run_batch.py` consumes). Full name lists: `references/library.md` (blocky) and `engines/motion/layers.js` + `shapes.js` (motion). Read those only when this page lacks a name.

## script.json (both engines)
| key | value |
|---|---|
| `id` | `bN-<channel>-<slug>` (unique; used for folders and file names) |
| `channel` / `engine` | history·business·mystery·engineering·horror → `motion`; roblox → `blocky` |
| `voice` | `voice("<channel>", "<genre>")` = channel block (history/mystery/engineering carry `"profile": "auto"` → category narrator, see `docs/VOICE_DIRECTION.md`) + `default_mood`: horror · mystery · thriller · emotional · comedy · adventure · tragedy · conversational. Per-segment `"mood"` overrides (also `hook`, `reveal`). Put "..." before reveals. |
| `music` / `audio` | Background audio is automatic per category (`docs/AUDIO.md`). The old `music.mood` only matters for the legacy path. Optional `"audio"` overrides: `style`, `music_db`, `amb_db`, `sfx_db`, `seed`, `engine: legacy`. |
| `fiction` | `true` for horror (original fiction: no claims or sources needed, the description says "This is an original fictional story.", QA warns if missing). Add a small `label` `kind: "fiction"` on scene 1. Horror is narrated in **Hindi** (`hindi_storyteller`, the voice profile sets `language: hi`): write segment text in Devanagari, set per-segment `"mood"` where the story turns, and use `metadata.titles` / `description` in Hindi or Hinglish. |
| `duration_range` | shorts `[50, 70]`, long `[110, 150]`. The runner auto-tunes pauses to land inside. |
| `segments` | `[{id: n1.., text (approved words, verbatim), pause, claims: [cN], scene?: {...}, mood?}]` |
| `claims` | `type`: fact · data · hypothesis · analysis · forecast · fiction (nothing else validates). `sources: ["s1"]`. |
| `sources` | `[{id, title, publisher, url, accessed, tier}]`. Business data: FRED CSV in `work/data/`, numbers computed + `assert`ed in the generator. |
| `metadata` | `titles` (3: recommended + 2 alternatives), `description` (sources, labels used, "Narration voice is AI-generated.", hashtags; blocky adds "Not affiliated with or endorsed by Roblox Corporation.") |
| what if | `"format": "what_if"` on any channel → the `what_if` narrator. Label hypotheticals on screen (`label kind: hypothesis`) and in the narration ("What if…", "would"). |
| long video | `"format": "documentary"`, `"output": {"width": 1920, "height": 1080}`, `story: {width 1920, height 1080}`, captions `{"y": .86, "size": 50, "maxW": .7}`, brand `{x: .03, y: .06}` |

**Length (profile pace sets it):** for a 55–60 s short write roblox ~175–195 words (fast voice, short pauses), mystery ~135–150 words, horror (Hindi) ~120–150 Hindi words, short history ~145–160, engineering / what if ~155–170. Long history (130–155 wpm, longer pauses) needs ~270–290 words for 2:00. The tuner then adds or removes pauses only (≤ ~0.9 s per gap), never words.

## Motion engine (5 channels)
A segment with `"scene"` starts a scene that lasts until the next scene. `scene = {source?, transition: fade|cut|wipe|zoom|flash, camera: {zoom: [a, b], pan: [[x, y], [x, y]], shake}, layers: [...], sfx: [{at, name}]}`.
Every layer: `type`, `x`, `y` (0–1 of frame), `at` (seconds into scene, `"@word"` = when that word is spoken, `"@word#2"` = 2nd occurrence, `"n3"` = segment start, `±offset`), `dur`. `"*word*"` in text = accent colour.

| layer | keys |
|---|---|
| sky | `preset`: dawn day dusk night storm sepia parchment deep space ink blueprint studio fog desert · `stars` · `sun`/`moon` {x, y, r, color} |
| terrain | `kind`: mountains hills dunes forest city waves · `layers` `base` `color` `haze` `amp` `windows` |
| sea / particles | sea `y` `color` · particles `kind`: dust snow rain embers bubbles fog · `count` `speed` |
| silhouette | `shape`: ship steamship castle pyramid lighthouse tower person crowd tree house factory plane rocket temple iceberg island volcano submarine city column · `size` `color` `walk` `move {dx, dur}` `flip` `count` |
| text | `text` `size` `font`: body\|serif · `anim`: rise · `color` `maxW` |
| label | `kind` → colour: verified reported reconstruction illustrative hypothesis unverified fiction simplified analysis forecast · `text` |
| counter | `from` `to` `decimals` `prefix` `suffix` `label` `countDur` `color` |
| bars / line | `data [{label, value}]` / `series [{values, endLabel}]` · `title` `x` `y` `w` `h` `min` `max` `suffix` `highlight` `source` `asOf` `xlabels` `drawDur` `nullLabel` |
| map | `style: parchment` `center [lon, lat]` `zoom` `to {center, zoom}` `moveDur` `highlight [{name, color}]` `markers [{lon, lat, label, at}]` |
| diagram | `parts`: gear box circle wave piston spring bolt bulb battery magnet fan flame drop planet orbit arrow (`from` `to` `anim: flow`) label (`to` pointer) wire |
| timeline | `items [{year, label}]` `y` · document `title` `text` `size` `w` `cps` · icon `name`: question warning check cross clock eye search up down coin globe |

**No narration captions (owner rule, 2026-12-26).** Narration captions are off by default, so compose for the **full frame**, including the lower third. Use on-screen text only when it's needed to understand the scene (names, dates, numbers, labels, sources). A script can turn captions back on with `story.captions.enabled: true`; the caption-band lint then applies (keep layers ≤ .66 in shorts, ≤ .78 landscape).

**Look (automatic, `engines/motion/looks.js`).** Compile sets `story.look` from the narrator category: `mystery` (cool desaturated grade, low fog, slow creep), `engineering` (clean blue grade, faint blueprint grid and sweep, data specks), `short_history` / `long_history` (warm filmic grade, god rays under lit skies, dust motes, gentle Ken Burns), `what_if` (violet wash, drifting bokeh), `horror_story` (cold crushed grade, heavy vignette, fog, rare seeded light-flicker dips, slow creeping camera). Scenes without `camera` get the look's camera repertoire: push, pan, pull, rise, drift, and a fast settle-in on scene 1 for the hook. Every scene adds organic micro-motion. Opt out per story with `look: null`, `atmosphere: false`, `grade: false` or `micro: false`, or per scene with `atmosphere: false`. An explicit `camera` always wins.

## Blocky engine (Yawn Town)
- Story: `references/story-formula.md` (rule hook → exploit → rule of three → turn → chaos → authority → tension → trigger → payoff/button).
- `story.shots[].lines` must reproduce the narration words **in order** (1–3 chunks per line, `*hinge word*`). 1–3 lines per shot. A "..." beat is a longer segment `pause`, not a line. The lines drive timing only. They're **not drawn** unless `style.captions: true`.
- **Life layer (automatic, `engine/js/life.js`):**
  - Characters move naturally: idle breathing, weight shift and wandering glances; walk/run cadence matched to ground speed (no foot sliding); talk gestures while talking or in a `say` bubble.
  - Bystanders and crowds react: they look at whoever matters (speaker > event subject > camera subject) and flinch at nearby impacts, pops, stamps and slams.
  - The environment moves: light motes (day), fireflies (outdoor night), interior dust, birds in outdoor skies, drifting clouds, swaying trees.
  - The camera is directed: an organic drift on every non-raw shot. Shots without `move` get varied moves (push, orbit, crane, pull; orbit only for a single subject facing camera; first shot pushes in harder; last shot pulls out), and camera sides alternate cut to cut.
  - Opt out per story with `style.life`, `atmosphere`, `director`, `breathe` or `footsteps: false`. Explicit `camera.move` / `side` / `from` / `raw` always win.
- New action `knock` (`arm`, `rate`, with a knock SFX). Walks emit soft `step` SFX automatically.
- Shot: `set` (plaza street living_room bedroom classroom office farm clinic studio), `setOpts`, `mood` day|sunset|night, `in` cut|flash|fade|zoom|whip|glitch, `cast`, `extras: {walkers, crowd}`, `props`, `camera`, `fx`.
- Added in batch 2: `{"do": "grow", "to": 1.2, "dur": .45}` (animated scale, boing), cast `"scale"` (also in story cast), prop `clocktower`.
- Added in batch 4 (D-026, horror/suspense toolkit): set `playground` (spots swings, slide, seesaw, bench, gate); face extras `wrinkles` / `wrinkles2` (ageing); shot `grade {saturate, contrast, brightness, hue}` and `tint {color, alpha, blend}` (night blue, red escalation, desaturated morning); fx `phone {header, text, sub, size, countdown: {from, freeze, delay}}` (phone-screen close-up, notify SFX), `glow {color, x, y, r, alpha}` (red light leak), `glitch: 0-1` (+ `dur`/`until`), `flickerLight {every, max}`; all take `at` + `until`/`dur`. Use `hide`/`show` (silent) instead of `vanish`/`appear` (comic pop) for horror swaps. SFX `notify`, `buzz`, `chime`, `heartbeat`, `tick`.
- Segment keys (batch 4): `"mood": "whisper"` (D-025), `"beat": true` (suspense pause not capped or tuned), `"speed"` (per-line pace, honoured by the roblox voice too), `"music": "cut" | "main" | <style>` (silence or switch the music from that segment; styles include the new `musicbox`). Motion: layer `firework {x, y, colors, every, r, sparks, delay}`.
- Roblox voice + per-segment ASR mishears isolated 1–3 word lines: merge them with a neighbour segment (same words), and add a TTS-only respelling to `channels/pronunciation.json` only after testing it with ASR ("Fifty" → "Fiftee", "Silence" → "Silense").
- Camera: `on` actor/list/point · `shot` extreme close medium cowboy full wide establishing · `angle` eye low high top worm · `move` push pull static zoom-in/out crane-up/down track-left/right orbit-left/right handheld · `raw {from: {pos, look, fov}, to: {...}}` for exact framing.

## Known pitfalls (each cost a re-render once)
1. Blocky crowds go in `extras.crowd`; a top-level shot `crowd` is silently ignored.
2. In the plaza, a crowd stands between a front camera and the stage. For podium shots, use `raw` over their heads, e.g. `from {pos: [0, 8, 27], look: [0, 3.6, 8], fov: 30}`.
3. A cast name has one look for the whole video; shot-level `shirt` etc. are ignored. Use a second name (`maxs`) for a costume change.
4. Camera framing ignores actor `scale`, so frame giants with `raw` (see the batch-2 final shot) or `look`/wider shots.
5. `track-left/right` starts off-subject: the subject can be out of frame for the first second. Prefer `push`; early QA flags it.
6. Motion `space` sky + elements that only appear on a word = near-black frames, which fail the final gate. Use `deep`, or put something on screen at `at: 0`.
7. Claim `type` must be one of the six listed above.
8. Whisper writes "6.18" as "6 .18%"; WER uses the joined text now. Numbers are fine in narration.
9. The plaza sign/props near the frame edge get clipped in 9:16; keep x within about ±1.5 of the subject.
10. Classroom `teacher` spot stands between a front camera and the desks (back to camera, hides the kids). Place the teacher beside the subject (`at` + `face`). Early QA cannot see one actor hiding another; check the strip.
11. Very short lines with rare names ("Prescott Currier.") used to fail the ASR check and switch to the Kokoro voice. The check now gets the script's proper nouns as a vocabulary hint, and short lines keep their best Chatterbox take at WER ≤ .5. Any remaining fallback is listed as `LISTEN:` in SUMMARY.md.

## Review checklist (only what automation can't judge)
Early QA (`run_batch`) already checks black frames, narration WER, blocky framing (subject off-screen, head cut, face too low in frame), engine warnings and length. Final QA adds the audio checks (`docs/AUDIO.md`). A human or Claude still looks at:
- blocky contact sheet: expression at the key line, joke readable without sound, shot-size rhythm (wide → medium → close), nothing poking through
- every final strip (`output/batchN/strips/`): subject in frame, on-screen text readable, no empty shots
- feedback mapping: "too zoomed" → one shot size wider · "static" → bigger move / punch / whip · "joke doesn't land" → rewrite the line, highlight the hinge word, add a "..." beat · "characters look alike" → preset/shirt/hat

Legacy guided single-video workflow with a user-supplied voice-over (`bs.py align`, ElevenLabs): `SKILL.md`, `references/audio.md`.
