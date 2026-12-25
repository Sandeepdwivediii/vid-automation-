# Media Studio OS — agent instructions (thin adapter)
Canonical spec: `MASTER_EXECUTION.md` (do not duplicate it). Progress record: `STATE.md` — read it first every session.
Python: `.venv/Scripts/python.exe`. Health check: `.venv/Scripts/python.exe -m studio doctor`.

## Owner command: "start"
1. Read `STATE.md` (holds, batch log). If `SCRIPTS_FOR_APPROVAL.md` holds an unapproved batch, show its titles and ask for approval. Otherwise write a new batch:
   - 6 scripts: one 50–70 s short each for history, business, mystery, engineering (How It Works), roblox (original blocky story), plus one ~2-minute history video (1920×1080). Aim ~140–160 words per short, ~280–300 words for the long video.
   - Topics must not repeat earlier batches (`docs/scripts/`).
   - Verify every factual line against a fetched source (web-fetch Wikipedia/official pages; business = fresh FRED CSV, numbers computed in code). Use only verbatim-confirmed facts; cut anything summary-only.
   - Write them to `SCRIPTS_FOR_APPROVAL.md` (same format as `docs/scripts/batch2.md`) and stop for approval.
2. Owner says "approve" (all or some, with edits) → build `prototypes/batchN.py` following `prototypes/batch1.py` (scenes, claims, sources, metadata titles+description, voice direction) → for each: `python -m studio produce output/batchN/<id> --preview-only`, fix lint/WER/length (target 50–70 s; tune voice speed/pauses, never change approved words), check the contact sheet, then full `produce`.
3. Check frames from each final MP4 (ffmpeg tile strip): subject in frame, no caption collisions, no empty shots. Fix and re-render if needed.
4. Deliver: copy `<id>.mp4` and `.srt` to `DELIVERY/batchN/` with `TITLES_AND_DESCRIPTIONS.md` (title, alternatives, description with sources + AI-voice disclosure).
5. Flush: move approved scripts to `docs/scripts/batchN_approved.md`, write the next batch into `SCRIPTS_FOR_APPROVAL.md`, update `STATE.md` batch log, commit locally (never push).

## Voice (voiceover management) — follow `docs/VOICE_DIRECTION.md` (owner's voice brief)
- One narrator identity on every channel: youthful American male, warm, conversational (`assets/voices/narrator_young_male_ref.wav`). Every script's `voice` = the channel's `channels/<channel>.json` → `voice` block.
- Set the story's genre in `voice.default_mood`: `horror`, `mystery`, `thriller`, `emotional`, `comedy`, `adventure`, `tragedy`, `conversational`. The narrative director (`studio/voice.py` `direct()`) then picks per line: hook opener, `reveal` after "..." and on the final twist, dark lines → horror/tragedy, "!" → urgent. Override any line with segment `"mood"` (same names, plus `hook` and `reveal`).
- Write for the voice: put "..." before reveals and keep twist lines short.
- Chatterbox runs in `.venv-tts` (CPU ≈ 8–12× realtime: ~10 min narration per short, cached per sentence). Each sentence is ASR-verified; failures retry, then fall back to Kokoro (reported in build/segments.json → expressive).
- Length tuning with Chatterbox: adjust `pause`/`sentence_pause` and moods (suspense = slower). `speed` only affects Kokoro.

## Rules
No paid services, no publishing, no fabricated facts or quotes, label reconstructions/hypotheses/fiction. Respect "ON HOLD" items in STATE.md. Only one MP4 per video (no extra playback copies).
