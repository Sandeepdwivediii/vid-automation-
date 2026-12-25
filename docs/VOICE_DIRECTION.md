# Voice direction (owner-approved, 2026-12-25), canonical for all audio

## Narrator identity (same on every channel)
Youthful male narrator, about 18–25, natural American English, medium-low pitch, warm texture, subtle breathiness, expressive and conversational. It should sound like a real person telling the audience something that happened, not an announcer or an AI reading a script. Each performance is unique to its story, but the narrator stays recognizable across all videos.

## Adapt to the story
| genre / situation | delivery |
|---|---|
| horror | eerie, unsettling, slightly breathy; controlled fear, gradual tension |
| mystery | curious, intriguing, investigative, increasingly suspenseful |
| thriller | urgent, intense, energetic; slightly faster at high stakes |
| emotional | warm, vulnerable, sincere, expressive |
| comedy | playful, lively, spontaneous, natural comic timing |
| adventure | excited, confident, energetic, full of anticipation |
| tragedy | soft, reflective, slightly slower, emotionally restrained |

- Open with a strong, attention-grabbing delivery in the first 2–3 s.
- Keep a natural storytelling rhythm, build intensity gradually and emphasize important words.
- Use strategic micro-pauses before major discoveries, shocking revelations and plot twists.
- Speed up in urgent moments, slow down for emotional revelations, and lower the voice for disturbing secrets.
- Deliver the climax and final twist with maximum impact, but without exaggeration.
- Avoid: robotic or monotone delivery, over-dramatization, unnatural breathing, exaggerated bass, overly long pauses.
- Keep: clear pronunciation, smooth transitions, natural variation, clean studio-quality audio, and narration that fits the video's duration.

## How the system implements it
| requirement | implementation |
|---|---|
| Identity | `assets/voices/narrator_young_male_ref.wav`: a synthetic young male voice (Kokoro blend, median F0 ≈ 114 Hz). Chatterbox (MIT) clones it for every channel. |
| Genre | Script `voice.default_mood` (channel defaults: history/mystery = mystery, business/engineering = conversational, roblox = comedy). Set it per script when the story calls for another genre (e.g. horror, thriller, emotional, adventure, tragedy). |
| Per-line delivery | `studio/voice.py` `direct()`: the first line is `hook`; the line after a "..." beat and the final line are `reveal` (`comedy` punchline in comedies); dark content (death, vanished, ...) is `horror` in horror/mystery/thriller and `tragedy` otherwise; "!" is urgent; "?" is curious; everything else follows the genre. An explicit segment `mood` always wins. |
| Intensity, pace, pitch | `MOODS`: Chatterbox exaggeration (capped at 0.78, no over-acting) and cfg (pacing), plus subtle rubberband tempo (0.94–1.07) and pitch (−0.6…+0.3 semitones, formants preserved). Thriller is faster; tragedy and reveals are slower and lower. |
| Micro-pauses | `sentence_gap`: +0.38 s after "...", +0.2 s before a reveal, +0.25 s after one/two-word lines. Capped at base + 0.6 s. |
| Clean studio audio | `fx: "studio"`: high-pass 75 Hz, slight low-mid cut, presence +1.5 dB at 3.2 kHz, de-esser, gentle 2.5:1 compression, no bass boost and no echo. The mix is then loudness-normalized to −14 LUFS. |
| Fits the duration | Narration is authoritative and visuals are timed to its words. Shorts are tuned to 50–70 s with pauses and moods, never by changing approved words. |
| Quality gate | Each sentence is ASR-verified. A failure triggers a retry with a new seed, then a Kokoro fallback, both reported in `build/segments.json`. |

Script writers should place "..." before reveals and keep twist lines short. Those cues drive the director.
