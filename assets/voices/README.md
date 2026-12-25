# Voice references (all synthetic, no real person's likeness)

| file | origin | use |
|---|---|---|
| `narrator_young_male_ref.wav` | Kokoro-82M (Apache-2.0) style blend 0.5 am_puck + 0.5 am_michael, median F0 ≈ 114 Hz | **Default narrator identity for every channel** (youthful 18–25 American male, medium-low, warm, conversational). See `docs/VOICE_DIRECTION.md`. |
| `narrator_male_ref.wav` | Kokoro am_onyx | legacy (batch 1 era) |
| `explainer_male_ref.wav` | Kokoro am_michael | legacy |
| `playful_male_ref.wav` | Kokoro am_puck | legacy |

Regenerate: Kokoro `create(text, voice=0.5*style(am_puck)+0.5*style(am_michael))` with the conversational reference line in the batch-3 commit message; trim silence.
