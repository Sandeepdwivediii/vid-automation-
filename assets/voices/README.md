# Voice references (all synthetic, no real person's likeness)

| file | origin | use |
|---|---|---|
| `narrator_young_male_ref.wav` | Kokoro-82M (Apache-2.0) style blend 0.5 am_puck + 0.5 am_michael, median F0 ≈ 114 Hz | Original single narrator: batch 1/2 scripts, business, blocky comedy (youthful 18–25 American male, medium-low, warm, conversational). See `docs/VOICE_DIRECTION.md`. |
| `profile_mystery_ref.wav` · `profile_engineering_ref.wav` · `profile_short_history_ref.wav` · `profile_long_history_ref.wav` · `profile_what_if_ref.wav` | Kokoro style blends listed in `channels/voice_profiles.json` (`blend`, `ref_text`); built by `scripts/make_voice_refs.py`, measured F0 96–128 Hz | category narrator profiles (`docs/VOICE_DIRECTION.md`) |
| `narrator_male_ref.wav` | Kokoro am_onyx | legacy (batch 1 era) |
| `explainer_male_ref.wav` | Kokoro am_michael | legacy |
| `playful_male_ref.wav` | Kokoro am_puck | legacy |

Regenerate: Kokoro `create(text, voice=0.5*get_voice_style("am_puck")+0.5*get_voice_style("am_michael"), speed=1.0)` with the text "Okay, so this actually happened to me. I walked into class, and something felt... off. Nobody was talking. Not one person. And then I saw it, sitting right there on my desk. Honestly? I still can't believe it." then trim silence.
