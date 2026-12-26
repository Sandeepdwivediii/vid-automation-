# Writing the script: the Writes (yt_2) storytelling formula

Original **fiction**: horror, thriller, suspense. **Written and narrated in natural Hindi** (Devanagari), told in the **third person**. No facts are needed, but nothing may pretend to be true. The goal is a story people cannot scroll past and want to watch twice.

**Voice and audio are fixed by the owner's permanent spec, `references/writes-voice-profile.md`. Read it before writing.** Narrator `hindi_storyteller` (Chatterbox Multilingual, `language: hi`).

## Hindi language rules (from the spec, §2)
- Write the way a real Hindi speaker talks to a friend: everyday words, short sentences. Use an English word only where people really say it (फ़ोन, कॉल, लिफ़्ट, मैसेज), and write it in Devanagari.
- No textbook or news-anchor Hindi. Write "लेकिन उसके बाद वहाँ जो हुआ... उसने सबको हैरान कर दिया।", not "तत्पश्चात वहाँ एक अत्यंत रहस्यमयी घटना घटित हुई।"
- No repeated dramatic phrases (not "और फिर..." in every line). No filler words or fake stutters.
- End sentences with `।`, and use `...` before a reveal. Spell numbers the way they're spoken where that matters ("तीन बजकर सात मिनट"), and use digits only on screen.
- Third person with a plain name (रिया, आरव, नेहा, कबीर). Occasionally address the viewer ("सोचो...") in the hook, as in the spec's example.
- **Length:** 50–70 s is ~120–150 Hindi words. The narrator reads ~120–150 wpm because suspense is slower (105–125 wpm).
- **Title and description:** natural Hindi or Hinglish. The description carries "This is an original fictional story." (added automatically) and hashtags such as `#horrorstory #hindikahani #shorts`.

## The shape (50–70 s, ~120–150 Hindi words, hindi_storyteller narrator)
1. **Hook: a wrong detail in an ordinary place (0–2 s).** The first sentence holds the whole premise and one thing that should not be there. Start with no name, no setting-up, no "this is a story about". Examples: "हर रात तीन बजकर सात मिनट पर, बेबी मॉनिटर में एक दूसरी आवाज़ आती थी।" / "नए फ़्लैट का एक ही नियम था: अगर दरवाज़े के बाहर से तुम्हारी अपनी आवाज़ आए... तो दरवाज़ा मत खोलना।"
2. **Normality and rules (2–8 s).** One or two lines that make the setting real and give the viewer a rule to hold onto: a time, a number, a routine. Rules make the viewer predict, and prediction keeps them watching.
3. **Escalation × 3 (8–35 s).** Three steps, each closer, each breaking the rule a little more: heard, then seen, then touching her life. Every line ends on an open question the next line answers. A useful pattern is distance: the sound is in the hallway, then outside the door, then in the room.
4. **The rational explanation (35–40 s).** The character, or the viewer, finds a reasonable answer: interference, a neighbour, a prank, sleep-walking. It is a false relief.
5. **The twist (40–55 s).** One line that recontextualises the hook. The best twists change *who* or *where*: the voice was never on the monitor, the caller is already inside, she is the one being warned about. Put `...` right before the key word, and cut the music on the line before it.
6. **Last line: short and lingering (55–65 s).** It is 3–8 words, quiet, often a callback to the hook's number or object. Ideally it loops: the last line leads naturally back into the first, so a replay feels like part of the story. Example: hook "at 3:07" → last line "Her alarm clock said 3:06."

Minimum: hook → escalation × 3 → twist → last line.

## Line rules
- **Short sentences, past tense, third person.** Name one character early (a plain first name); extra characters are mostly faceless ("someone", "the neighbour").
- **Concrete over adjectives.** Write "three slow knocks", not "a terrifying sound". Numbers, times and small objects (a key, a doll, a voicemail) scare more than descriptions.
- **Withhold.** Never show or describe the monster fully. The scariest thing is the one the narrator stops short of saying.
- **Open loops.** Every line should make the viewer need the next one. Cut any line that only describes.
- **Vary the rhythm.** Run three short lines, then one long one, then a pause. Silence is a tool.
- **Write for the ear.** Spell numbers the way they are spoken ("three oh seven"), and put `...` before reveals.

## Voice and sound tools (`docs/AUTHORING.md`, spec §3–§9)
- `voice("horror", "horror")`. The narrator `hindi_storyteller` is picked automatically. Every scene type has its own pace (suspense and horror ~0.86×, emotional and sad ~0.86×, thriller ~1.1×), plus a story arc that peaks at ~80 % and ends quieter. Hindi dark words (लाश, खून, मौत, गायब, चीख, भूत...) deepen the voice automatically.
- **Direct the scenes** (spec §9): set a segment `"mood"` wherever the story turns, e.g. `"mystery"` for a curious beat, `"suspense"`/`"horror"` for dread, `"thriller"` for a chase, `"emotional"`/`"tragedy"` for a soft or sad moment, `"reveal"` for the twist. Don't leave a whole story on one mood.
- Use a `"beat": true` segment for a held silence before the twist. It is not tuned away.
- `"music": "cut"` on the line before the twist, then `"music": "main"` after it. The music follows the genre (`suspense` drones, `dark_drone` for mystery and sad, `warm` for emotional, `curious` for happy), switches with `"music": "<style>"`, and differs per video.
- At most one `"mood": "whisper"` line per story (the spec forbids excessive whispering).
- SFX (soft, spec §8): `door_creak`, `thunder_far`, `wind_gust`, `knock`, `step`, `tick`, `heartbeat`, `whoosh_soft`, as scene `sfx: [{at, name}]`. Ambience: `rain`, `storm`, `wind`, `clock`. No loud jumpscares.

## Picture each line (motion engine, `horror_story` look: cold grade, fog, flicker, slow creep camera)
| beat | what works visually |
|---|---|
| hook | `sky night` with a low `moon`, a `silhouette house` with a lit window, slow push. One key object as `icon` (`eye`, `clock`, `warning`) or short `text` ("3:07"). |
| rules | `document` (a note, a lease rule, a text message, typed with `cps`), `counter` for times and nights ("NIGHT 1 → 3") |
| escalation | the same frame repeated with one thing changed (a `silhouette person` that moves closer each time). `particles rain`/`dust`, `shade` darkening, scene `camera.shake` rising |
| false relief | a warmer or brighter scene (`sky dusk`/`studio`), slower camera |
| twist | a `flash` or `cut` transition, a black `shade` with one line of `text`, a silhouette appearing where it should not be, an SFX hit |
| last line | near-black frame, a small `text` callback (the time, the object), long hold |
Add a `label` with `kind: "fiction"` ("काल्पनिक कहानी") on the first scene, small, at the **bottom** (`y` ≈ .94; the brand badge sits at the top).

Tested on a look preview (`work/horror_look_test/`, 2026-12-26): keep skies dark (`night`, `ink`, `storm`, `deep`). The `fog` sky preset reads pale grey, not scary. The look already draws fog, so extra `particles fog` washes dark skies grey; use rain or dust instead. `silhouette person` is a simple geometric figure, so keep it small, far away, or partly in shadow (`shade`), because suggestion is scarier than a full view.

## Guardrails (non-negotiable)
- Fiction only: no real people, real crimes, real victims or real disasters. Never claim "this really happened". Set `"fiction": true` in the script (QA warns without it).
- No gore, torture, self-harm or suicide. Children can be in mild suspense only, never harmed.
- No brands or recognisable third-party characters or creepypasta canon (no retelling someone else's story). The story must be original.

On-screen text may be Hindi (Devanagari renders through Nirmala UI and was checked on a test frame). Keep it short.

## Idea starters (all original; write them in Hindi)
- A baby monitor that hears a second voice at 3:07 every night.
- A night-shift guard whose CCTV shows the building one minute in the future.
- A voicemail from her own number, recorded tomorrow.
- A lease rule: "Do not answer the door if they knock in threes."
- A family photo where someone in the back gets closer in every copy.
- A late-night driver whose passenger asks to be dropped at the driver's own address.
- A town where everyone stopped dreaming, except one boy who dreams of a door.

## Self-check before scoring (WORKFLOW step 4)
Would someone stop scrolling within 2 s? Does every line open a question? Is there a moment of false relief? Does the twist change the meaning of the hook? Is the last line short, and does it make people want to replay? If any answer is no, rewrite.
