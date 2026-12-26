# Background audio (studio/sound.py)

Every video gets category-aware music, scene ambience and soft scene SFX, mixed under the narration at fixed relative levels and validated before export. All audio is generated locally from math: original, license-clean, no samples, no paid services, no LLM calls. It's deterministic per seed and cached in `work/audio_cache/`.

## Levels (dB relative to narration, K-weighted RMS over speech frames)
| stem | target | notes |
|---|---|---|
| music | −25 … −18 (per category, see `PROFILES`) | follows the story's emotional intensity; +3–4 dB in narration gaps > 0.35 s |
| ambience | about −27 to −29 (range −30 … −24) | per-scene beds, 1.5 s crossfades, +2 dB in gaps |
| scene SFX | −24 … −15 | from the engine event's gain; −3 dB extra when it lands on a word |

- **Ducking:** smooth look-ahead (150 ms before words, 120 ms attack, 700 ms release), no steps above 1 dB per 10 ms.
- **Voice pocket:** an extra −4.5 dB on 0.9–4.5 kHz of music and ambience while the narrator speaks.
- **Final stage:** two-pass linear loudnorm to −14 LUFS, then a limiter at −1.8 dBTP.

## Category direction
| category | music style | default ambience | auto effects |
|---|---|---|---|
| roblox_story | comedy `playful` (soft plucks/bells), horror `suspense` (phrygian drone, bells, soft pulse), emotional `warm` (pad + felt piano) | from the set: plaza → park birds/fountain, street → city, interiors → room tone, night → crickets | footsteps (speed-matched), knocks, riser + soft boom into "..." reveals (horror/mystery/thriller) |
| mystery | `dark_drone` (minor drone, sparse felt piano, tremolo strings at high intensity) | low wind + subtle clock tick | riser + soft hit into "..." reveals |
| engineering | `futuristic` (dorian soft arpeggio, bass-free pulse) | electronic hum + sparse data blips; machine hum when gears/pistons/fans are on screen | engine transitions |
| short_history | `cinematic` (string ensemble, felt piano, restrained) | low wind; scene cues (sea, storm, fire, city, forest) | riser into dark reveals |
| long_history | `documentary` (piano + pad, new progression every section, sparse to avoid fatigue) | low wind; scene cues | none (smooth) |
| what_if | `curious` (lydian shimmer pad + bell arpeggio, builds with intensity) | airy shimmer | riser into reveals |
| horror_story (Writes / yt_2 only, owner spec `references/writes-voice-profile.md`) | per genre: suspense/horror/thriller `suspense` (low drones, soft pulse), mystery/sad `dark_drone` (dark ambient + sparse piano), emotional `warm` (pad + felt piano), happy `curious` (light shimmer); music −24…−18 dB under the voice, gap boost 3.5 dB; a different seed per video (from the id) so no two videos share a track | low wind + clock; `rain`/`storm`/`wind` per scene | own soft pack (`ensure_story_sfx`, stamp `.story-v1`): `door_creak`, `thunder_far`, `wind_gust`, plus riser + soft boom into "..." reveals; no loud jumpscares |

- **Ambience cues:** motion sky presets, terrain, particles, sea and diagram parts, plus a few narration keywords (rain, storm, sea/ship, fire, city, forest, factory/engine, clock/midnight, space, crowd, snow/desert, night). Dark-mood scenes never get birdsong.
- **No repetition:** music has no loops. Every 4 chords it re-picks the progression, inversion and register, and layers (pad → motif → rhythm → top voice) enter as intensity rises.
- **Bass:** cut below about 95 Hz (measured under 8 % of energy below 100 Hz). No lyrics, no jumpscares.
- **Repeated SFX:** thinned (same sound ≥ 0.12 s apart, at most 14 per 10 s, strongest kept).

## Script overrides (optional `"audio"` block)
`{"engine": "legacy"}` (old single bed + bs.py mix) · `"category"` · `"style"` (any of the 8) · `"music_db": [lo, hi]` · `"amb_db"` · `"sfx_db": [lo, hi]` · `"seed"` · `"asr_check": false`.
Engine events still accept `"sfx": "<name>"` / `"sfx": false` / `"gain"`. New soft SFX names: `step` (3 variants), `knock`, `whoosh_soft`, `riser_soft`, `hit_soft`, `boom_soft`, `tick_soft`, `servo`, `mech_click`, `pulse_soft`, `paper`, `shimmer`, `heartbeat`.

## Validation (`build/audio_qa.json`, also in `out/qa.json` → `audio`; fails the video on fatal)
- **Relative levels:** music and ambience against their targets. Fatal if music is above −15 dB or ambience above −18 dB; also checks the SFX maximum.
- **Intelligibility:** speech-band (300–4000 Hz) voice-to-background ratio on voiced frames. Fatal if the median is under 15 dB; warning if the 10th percentile is under 8 dB.
- **Clipping:** clipped samples (fatal), and true peak estimated with 4× oversampling (warning above −0.8 dBTP).
- **Sync:** each isolated SFX onset must land within 50 ms of its visual event.
- **ASR:** Whisper transcribes the dry narration and the final mix. Fatal if the mix's WER is more than 0.03 worse.

To audition, run `python -m studio.sound <style|ambience> [seconds]`, which writes `work/audition_<name>.wav`. Each production also writes `build/stem_music.wav`, `stem_ambience.wav` and `stem_sfx.wav`, boosted +12 dB for listening.
