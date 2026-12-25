# Batch production workflow (owner commands "start" / "approve")

## "start"
1. If `SCRIPTS_FOR_APPROVAL.md` holds an unapproved batch, show its titles and ask for approval. Otherwise write a new batch:
   - **6 scripts:**
     - four 50–70 s shorts: history, business, mystery, engineering (How It Works)
     - one 50–70 s roblox short (an original blocky story)
     - one ~2-minute history video (1920×1080)

     Aim for ~140–160 words per short and ~280–300 words for the long video.
   - Topics must not repeat earlier batches (`docs/scripts/`).
   - Verify every factual line against a fetched source (web-fetch Wikipedia or official pages; business uses a fresh FRED CSV with numbers computed in code). Use only verbatim-confirmed facts and cut anything that only appears in a summary.
   - Write the batch to `SCRIPTS_FOR_APPROVAL.md` (same format as `docs/scripts/batch1_approved.md`: per script, a heading with channel, title and duration estimate, a source line, then the narration as quoted lines). Stop for approval.

## "approve" (all or some, with edits)
2. Build `prototypes/batchN.py` following `prototypes/batch1.py` (scenes, claims, sources, metadata title and description, voice block from `channels/<channel>.json`). For each script:
   - Run `python -m studio produce output/batchN/<id> --preview-only`.
   - Fix lint, WER and length problems (target 50–70 s). Tune pauses and moods; never change approved words.
   - Check the contact sheet, then run a full `produce`.
3. Check frames from each final MP4 (an ffmpeg tile strip): subject in frame, no caption collisions, no empty shots. Fix and re-render if needed.
4. Deliver: copy `<id>.mp4` and `.srt` to `DELIVERY/batchN/`, with `TITLES_AND_DESCRIPTIONS.md` (title, alternatives, and a description with sources and an AI-voice disclosure).
5. Flush:
   - Move the approved scripts to `docs/scripts/batchN_approved.md`.
   - Write the next batch into `SCRIPTS_FOR_APPROVAL.md`.
   - Update the batch log in `docs/PROGRESS_LOG.md` and the status in `START.md`.
   - Commit locally (never push).

## Voice (details: `docs/VOICE_DIRECTION.md`)
- Every script's `voice` = the channel's `voice` block. It uses one narrator identity: `assets/voices/narrator_young_male_ref.wav`.
- Set the genre in `voice.default_mood`: `horror`, `mystery`, `thriller`, `emotional`, `comedy`, `adventure`, `tragedy` or `conversational`.
- `direct()` picks the delivery per line. Override a line with segment `"mood"` (the same names, plus `hook` and `reveal`).
- Write for the voice: put "..." before reveals and keep twist lines short.
- Chatterbox (`.venv-tts`) runs at roughly 8–12× realtime on CPU and caches per sentence. Each sentence is ASR-verified, then retried, then falls back to Kokoro (reported in `build/segments.json`).
- To tune length, use `pause` / `sentence_pause` and moods. `speed` affects Kokoro only.
