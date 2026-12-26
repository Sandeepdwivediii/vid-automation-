# Voice direction (owner briefs 2026-12-25), canonical for all audio

## Category narrator profiles (`channels/voice_profiles.json`)
Selected automatically from the script's channel and format when `voice.profile` is `"auto"` (the default in the history, mystery and engineering channel files). Scripts without a profile (batch 1/2, business, blocky comedy) keep the original single young narrator (`assets/voices/narrator_young_male_ref.wav`).

| profile | used for | narrator | tone | pace (wpm) | pauses |
|---|---|---|---|---|---|
| `mystery` | mystery channel | youthful 20–28, medium-low, slightly grainy, subtle breath | intimate, curious, unsettling; a secret being told | 145–165 | suspenseful (sentence .30 s, +.35 before reveals) |
| `engineering` | engineering channel | confident 22–30, medium, crisp | curious, authoritative, enthusiastic friend-explainer | 165–185 | minimal (.16 s) |
| `short_history` | history shorts | warm, moderately deep 25–35, slightly cinematic | intriguing, immersive, expressive, not over-dramatic | 155–175 | strategic (.24 s, +.25 before reveals) |
| `long_history` | history `format: documentary` | mature 30–45, rich, warm, medium-low, controlled resonance | authoritative, thoughtful documentary | 130–155 | natural, longer (.38 s; ≥ .6 s between segments) |
| `roblox_story` | roblox channel ("In this town") | Kokoro `am_adam` accelerated ×1.40, pitch rising naturally (≈170 Hz): youthful, fast, crisp, casual, slightly deadpan | first-person creator; quick transitions; same narrator for dialogue | 185–220 | short (≤ .45 s between lines) |
| `what_if` | any channel with `format: what_if` | youthful 20–28, medium, smooth and crisp | curious, energetic, increasingly suspenseful | 165–185 | brief (.18 s) |
| `horror_story` | (unused since D-028; English horror variant kept for reference) | 25–35, low, slightly breathy, controlled third-person storyteller | calm dread tightening to a peak at ~80 %, quiet chilling last line | 140–160 | long (.32 s, reveal gap .45 s) |
| `hindi_storyteller` | horror = Writes / yt_2, **Hindi** (owner spec `references/writes-voice-profile.md`) | male 25–32, neutral North Indian Hindi, warm, slightly deep, rich; Chatterbox Multilingual (`language: hi`, local weights `models/chatterbox_mtl`), ref from Kokoro hm_omega/hm_psi | hook curious, normal warm, suspense slower/deeper, thriller urgent, reveal pause + emphasis, emotional soft; `mood_tempo` per scene type, never overacted | 120–150 overall (normal ≈135–155, suspense ≈105–125, thriller faster) | .30 s, reveal gap .45 s; ASR check: whisper small (hi), folded character error rate ≤ .30 (`align.hi_cer`), babble guard (take > words × .9 s + 1.2 s rejected), fragments under 4 words merged | Sample 2026-12-26: 138 wpm, 0 Kokoro fallback, 7/7 items verified |

Business uses the `engineering` profile (clear, confident explainer with number emphasis). Roblox uses `roblox_story`.

### Roblox voice (owner brief + researched PlotBlox method)
Kokoro `am_adam` is generated slightly slow (speed .79 × per-mood factor), then accelerated ×1.40 with `asetrate` so pitch rises naturally (no pitch preservation, no extra pitch shift). A/B at 1.30/1.35/1.40× (`DELIVERY/voice_profiles/ROBLOX_AB.md`): only 1.40× reached the 170–213 Hz target (171 Hz, 194 wpm, WER .03); the PlotBlox example sample measures 174 Hz at ~290 wpm. Scene adaptation: per-mood Kokoro speed (reveal .93, horror .95, thriller 1.06, comedy 1.02) and pause shaping; Kokoro has no emotion control, so the voice stays deliberately deadpan. Engine: `engine: kokoro_rate` in `channels/voice_profiles.json`; A/B tool `scripts/roblox_voice_test.py`.

### Mapping the owner's TTS table to Chatterbox (local, MIT)
| owner setting | Chatterbox implementation |
|---|---|
| Stability | `temperature = 1 − 0.5 × stability` (mystery .83, engineering .75, short history .78, long history .70, what if .80) |
| Style exaggeration | `exaggeration = .35 + .8 × style` (.63 / .51 / .59 / .47 / .59) |
| Speed | starting rubberband tempo, then one global correction into the wpm window (scale .78–1.15, absolute tempo ≥ .8). Chatterbox clones speak faster than their references, so the table's speeds were lowered after measuring (mystery .95, short history .98, what if 1.0); the wpm window is the binding spec. |
| Pitch | reference voice choice + formant-preserving shift. Measured on the samples: long history 100 Hz < short history 116 ≈ mystery 117 < what if 129 ≈ engineering 131 |
| Energy | cfg weight (higher = more drive) and the intensity arc |
| Similarity | no Chatterbox equivalent (zero-shot cloning always uses the full reference) |

## Adaptive direction (`studio/voice.py`)
1. **Story arc:** every profile has a 9-point intensity curve (hook → development → climax → ending), interpolated by sentence position. Intensity moves exaggeration, tempo and pitch within the profile's bounds.
2. **Scene mood (`direct()`):** first line = `hook`; the line after a "..." beat and the final line = `reveal` (`comedy` punchline in comedies); dark content = `horror` (mystery/thriller genres) or `tragedy`; "!" urgent; "?" curious. An explicit segment `"mood"` always wins. `"mood": "whisper"` (explicit only, never inferred) whispers that line in the narrator's own voice: `whisperize()` after synthesis, ASR-checked with 3 seeds, normal-voice fallback reported as LISTEN in early QA and SUMMARY (D-025). Put a whisper line in its own segment on the kokoro_rate (roblox) path.
3. **Content cues:** dark content lowers pitch further in mystery; numbers and comparisons get extra clarity (slightly more emphasis, slightly slower) in engineering, history and what if.
4. **Coherent sections:** consecutive sentences of a segment with the same mood are generated together (≤ 220 chars, ≤ 3 sentences) so intonation flows naturally; a failing section is regenerated sentence by sentence (only that section).
5. **Limits:** exaggeration ≤ .8, tempo .85–1.2, pitch −1.6…+.6 semitones, so it never over-acts or sounds processed. No bass boost, no echo (`fx: studio`), loudness −14 LUFS.

## Validation before rendering (only defective audio is regenerated)
- Every section/sentence is ASR-checked with the script's proper nouns as vocabulary (names like "Prescott Currier" are no longer misread). A failing item gets two fresh takes; short lines (≤ 4 words) keep their best take at WER ≤ .5 and are flagged; Kokoro is the last resort and is always listed as `LISTEN:` in `output/batchN/SUMMARY.md`.
- Early QA (`studio/early_qa.py`): narration WER, clipping, unscripted silences inside speech, pace vs profile window, duration window (auto-tuned with pauses), caption sync (alignment).
- Pronunciation overrides: `channels/pronunciation.json` (`"Word": "respelling"`), applied to the TTS input only; captions keep the real spelling. Add an entry only after hearing a mispronunciation.
- Verified audio is cached (`.ok` markers); reruns make no TTS calls for unchanged text.

## Narrator identity rules
All reference voices are synthetic Kokoro style blends (no real person's likeness), rebuilt with `scripts/make_voice_refs.py`. Listening samples per profile: `scripts/voice_samples.py` → `DELIVERY/voice_profiles/`. The owner approves how each profile sounds; measurements only check that the brief's relative pitch, brightness and pace are met.
