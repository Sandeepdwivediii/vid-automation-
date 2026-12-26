# Batch workflow (owner commands "start" / "approve")

Spend model effort on research and writing; production is mechanical and runs without Claude.
Use the strongest available model at high effort for "start". Any model, or none, can run "approve" (it is one command).

## "start": research and write 7 scripts
If `SCRIPTS_FOR_APPROVAL.md` already holds an unapproved batch, list its titles and ask for approval instead.

**Slate:** four 50–70 s shorts (history, business, mystery, engineering "How It Works"), one 50–70 s original blocky "In this town" story, one 50–70 s original **horror / thriller / suspense** story in **Hindi** (Writes, yt_2: fiction, third person, ~120–150 Hindi words, `references/horror-formula.md` + the owner's permanent voice spec `references/writes-voice-profile.md`), one ~2-min history video (1920×1080). Shorts ~140–160 words; long ~320–340 words (see `docs/AUTHORING.md` on length).

### 1. Discover topics (breadth first, then depth)
- **Trend signals** from accessible public sources: web search (standard, then extended for recent or niche items) for what is trending or rising in YouTube Shorts / Reels / TikTok in each niche (history, money, mystery, science/engineering, animated comedy, horror/scary stories: look at which *premises and hook styles* are trending, never copy a story); public YouTube search and channel pages; news from the last 2–4 weeks; anniversaries in the coming 2–4 weeks; recurring evergreen hits. TikTok and Instagram trend pages are mostly behind login walls, so use reporting about them and do not scrape logged-in content.
- **Underserved angle:** for each candidate, check whether the top results already tell the story the same way. Prefer a known-curiosity subject with a fresh angle, or an under-told story with a strong hook.
- **Past performance:** when real analytics exports exist (`studio/analytics.py`; currently BLOCKED, none supplied), rank candidates by what retained and shared best. Otherwise note "no performance data".
- **Avoid repeats:** check `docs/scripts/` (every past batch).
- Make a shortlist of ~3 candidates per slot, then pick 1 per slot for curiosity, emotional impact, visual potential (what the engines can show, see AUTHORING), shareability and diversity across the seven.

### 2. Verify facts (non-negotiable)
- Fetch the source pages (web-fetch Wikipedia plus official or primary pages; business uses a fresh FRED CSV saved to `work/data/` with numbers computed in code). Use only facts confirmed verbatim on a fetched page. Cut anything seen only in a summary or snippet.
- Label reconstructions, hypotheses and claims as such. A factual problem you cannot resolve means the line is cut, or the script is rejected.
- **Horror slot:** no fact verification, because it is original fiction. Instead check that it names no real people, crimes, victims or places as if the story happened, that it does not copy an existing story, and that it follows the guardrails in `references/horror-formula.md`. Set `"fiction": true`.

### 3. Write for retention
- **Hook in the first 1–3 s:** a concrete, surprising claim or image, not a preamble. Then progressive curiosity (each line opens a small question the next line answers), emotional variation, and a satisfying reveal or twist. End with a callback or a short final line.
- Write for the voice: short sentences, "..." before reveals, numbers spoken naturally. Give each line a picture (what the shot shows).
- Blocky: follow `references/story-formula.md`; original characters, no brands.
- Horror: follow `references/horror-formula.md` (hook with a wrong detail → rules → escalation × 3 → false relief → twist → short looping last line).

### 4. Score each script, then revise until ≥ 85
| criterion | points |
|---|---|
| Hook strength (first 1–3 s stop the scroll) | 20 |
| Retention (curiosity chain, pacing, no dead lines) | 20 |
| Factual accuracy and labelling (any unresolved error = reject, whatever the score) | 20 |
| Storytelling and emotion (arc, variation, payoff/twist) | 15 |
| Originality / fresh angle | 15 |
| Shareability and visual potential | 10 |
Horror: replace *Factual accuracy* with **Dread and payoff** (20): does the twist recontextualise the hook, and does the last line linger or loop? Guardrail breaches = reject. Revise anything below 85 and re-score. Record the score and one line of reasoning per script.

### 5. Write the batch for approval
Write `SCRIPTS_FOR_APPROVAL.md` in the format of `docs/scripts/batch2_approved.md`: per script, a heading (channel, title, duration estimate), a source line, the score line, then the narration as quoted lines. Stop for approval.

## "approve" (all, or some with edits)
1. Write `prototypes/batchN.py` from the approved scripts using `docs/AUTHORING.md` (copy `prototypes/batch2.py`; end with `SCRIPTS = [...]`). Never change approved words. Design scenes, camera and moods per story.
2. Run (Claude is not needed while this runs; about 10–15 min per short, mostly TTS on CPU):
   ```
   .venv/Scripts/python.exe scripts/run_batch.py N
   ```
   It writes scripts → previews → auto-tunes length (pauses only) → early QA (black frames, narration WER, blocky framing, engine warnings) → full renders only for videos that passed → final QA → frame strips → `DELIVERY/batchN/` + `TITLES_AND_DESCRIPTIONS.md`. It resumes where it stopped; retry one video with `--only <id>`, force a stage with `--redo preview|render`, stop before rendering with `--stage preview`.
3. Read `output/batchN/SUMMARY.md` (≤ 10 lines per video). Look only at the images it lists under `review:` (the blocky contact sheet, any flagged sheet, and every final strip). Fix flagged items in the generator and rerun the same command; only changed videos redo work.
   The delivery file `TITLES_AND_DESCRIPTIONS.md` follows the owner's permanent format: a `# Defaults` block (Privacy, Made For Kids, Paid Promotion, AI Disclosure; `channels/youtube_channels.json`), then per video `## N`, `Channel: yt_X`, File, Title, Publish At, Tags, then the kept fields and the Description. Channels: yt_1 SS Uploads (roblox), yt_2 Writes (horror/storytelling), yt_3 InfoEdge (engineering), yt_4 History Talk (history shorts + long), yt_5 Fin Talk (business), yt_6 Mystry Tale (mystery). Put `publish_at`, `tags` or a default override (`privacy`, `made_for_kids`, `paid_promotion`, `ai_disclosure`) in the script's `metadata` when a video needs it. Rebuild only this file with `run_batch.py N --deliver-only`.
4. Flush: move the approved scripts to `docs/scripts/batchN_approved.md`, add the batch row to `docs/PROGRESS_LOG.md`, update `START.md` status, and commit locally (never push). Write the next batch only on the next "start".

## Voice (details: `docs/VOICE_DIRECTION.md`)
Category narrator profiles are chosen automatically (mystery, engineering, short history, long history = `format: documentary`, what if = `format: what_if`, horror/Writes = `hindi_storyteller`, Hindi, see `references/writes-voice-profile.md`); business and blocky comedy use the original narrator. Set the genre in `voice.default_mood`; `direct()` + the profile arc pick per-section delivery; segment `"mood"` overrides. Every sentence is ASR-verified, retried, then falls back to Kokoro (counted in SUMMARY.md).
