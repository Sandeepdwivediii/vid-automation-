# Master Voice Profile — Cinematic Hindi Storyteller

> Owner instruction, 2026-12-26, saved verbatim. **Permanent for every Storytelling (Writes, `yt_2`) video.** In this repo the
> Storytelling niche is channel id `horror` (`channels/horror.json`). Implementation map:
> narrator profile `hindi_storyteller` (`channels/voice_profiles.json`, Chatterbox Multilingual, `language: hi`),
> sound category `horror_story` (`studio/sound.py` PROFILES), writing rules `references/horror-formula.md`, decision D-028.
> Other channels keep their own profiles; nothing shared was changed for this.

## 0. Scope — Storytelling Niche Only

This voice profile must be applied exclusively to:

- Niche: Storytelling
- Channel Name: Writes
- Channel ID: yt_2

Do not apply this voice profile, narration style, background music configuration, sound effects or audio mixing settings to any other niche.

The existing voice profiles and audio configurations of SS Uploads, InfoEdge, History Talk, Fin Talk and Mystry Tale must remain completely unchanged.

Implement this as an isolated, storytelling-specific voice profile without modifying shared or global audio settings.

All instructions below apply exclusively to the Storytelling niche.

## 1. Voice Identity

- Voice profile name: Hindi Cinematic Storyteller
- Gender: Male
- Perceived age: 25–32 years
- Language: Natural conversational Hindi
- Accent: Neutral North Indian Hindi
- Voice texture: Warm, slightly deep, rich and expressive
- Personality: Curious, confident, emotionally intelligent and engaging
- Narration style: Cinematic storytelling
- Energy: Controlled, dynamic and situation-dependent

The narrator should sound like a real person telling an interesting story to a friend, not an AI reading a prepared script.

## 2. Language and Pronunciation

Use natural, everyday Hindi with occasional English words wherever they sound organic.

Avoid:

- Unnecessarily complicated Hindi vocabulary.
- Overly formal or textbook Hindi.
- Artificial pronunciation.
- Robotic sentence structures.
- News anchor-style narration.
- Unnecessary English words.
- Repetitive dramatic expressions.

Write sentences the way a real Hindi-speaking person would naturally speak.

For example:

Instead of:

"तत्पश्चात वहाँ एक अत्यंत रहस्यमयी घटना घटित हुई।"

Use:

"लेकिन उसके बाद वहाँ जो हुआ... उसने सबको हैरान कर दिया।"

Instead of:

"उस व्यक्ति को इस घटना का पूर्वानुमान नहीं था।"

Use:

"उसे ज़रा भी अंदाज़ा नहीं था कि आगे उसके साथ क्या होने वाला है।"

## 3. Emotional Voice Modulation

The narrator must understand the meaning and emotional context of every sentence before generating speech.

| Scene type          | Voice behaviour                                             |
| ------------------- | ----------------------------------------------------------- |
| Opening hook        | Curious, confident, attention-grabbing                      |
| Normal storytelling | Warm, conversational and relaxed                            |
| Suspense            | Slightly slower, quieter and deeper                         |
| Mystery             | Controlled curiosity with meaningful pauses                 |
| Thriller            | Increasing urgency and tension                              |
| Shocking revelation | Brief pause followed by emphasized delivery                 |
| Emotional scene     | Soft, warm and slightly vulnerable                          |
| Sad moment          | Restrained, slower and empathetic                           |
| Happy moment        | Brighter and naturally energetic                            |
| Climax              | Intense but controlled                                      |
| Ending              | Satisfying, thoughtful or mysterious depending on the story |

Do not maintain the same pitch, speed, volume or emotional intensity throughout the video.

Emotional transitions must feel gradual and believable.

## 4. Speaking Pace and Human Behaviour

- Normal narration: 135–155 words per minute.
- Suspense narration: 105–125 words per minute.
- High-energy sequences: 155–175 words per minute.
- Emotional sequences: 110–130 words per minute.

These are starting ranges, not rigid requirements.

Use natural breathing, sentence breaks, subtle pitch variations and occasional conversational hesitation where appropriate.

Use short pauses before important revelations.

Use slightly longer pauses after emotionally significant moments.

Do not insert artificial breathing sounds, excessive whispering, fake stuttering or unnecessary filler words.

Never overact.

## 5. Example Narration Style

"सोचो... रात के करीब दो बजे हैं।

चारों तरफ़ सन्नाटा है।

तुम अपने कमरे में अकेले बैठे हो।

तभी अचानक... दरवाज़े पर दस्तक होती है।

तुम उठते हो, दरवाज़ा खोलते हो...

लेकिन बाहर कोई नहीं है।

तुम्हें लगता है शायद कोई मज़ाक कर रहा होगा।

पर असली कहानी तो अब शुरू होने वाली थी।"

Delivery direction:

Start with calm curiosity. Gradually lower the pitch as suspense builds. Introduce a natural pause before the knock. Deliver the final sentence with controlled tension rather than shouting.

## 6. Background Music Profile

Every video must include subtle cinematic background music appropriate to its actual story, visuals and emotional progression.

The background music must support the narration without competing with it.

| Scene       | Music style                                                |
| ----------- | ---------------------------------------------------------- |
| Mystery     | Dark ambient textures and subtle piano                     |
| Suspense    | Low atmospheric drones and gentle tension                  |
| Thriller    | Controlled rhythmic pulses                                 |
| Emotional   | Soft piano and warm strings                                |
| Historical  | Cinematic orchestral ambience                              |
| Happy       | Light, uplifting instrumental music                        |
| Sad         | Minimal piano and soft ambient pads                        |
| Engineering | Clean, subtle technological ambience                       |
| Business    | Modern, understated instrumental music                     |
| Roblox      | Light, playful or suspenseful music according to the story |

Avoid using the same background track for every video.

Use instrumental music without distracting vocals.

Use original, royalty-free or appropriately licensed music suitable for YouTube monetization.

## 7. Audio Mixing

Narration must always remain the primary audio element.

- Keep background music approximately 18–24 dB below narration as a starting point.
- Automatically lower background music during spoken dialogue.
- Allow music to rise slightly during natural narration pauses.
- Use smooth fade-ins and fade-outs.
- Avoid abrupt music transitions.
- Apply gentle compression and de-essing to the narration where necessary.
- Maintain consistent perceived voice loudness.
- Avoid clipping, distortion and excessive bass.
- Target final integrated loudness around -14 LUFS.
- Keep true peak at or below -1 dBTP.

Adjust the mix according to the actual audio rather than blindly applying fixed values.

The voice must remain clearly understandable on mobile phone speakers.

## 8. Cinematic Sound Effects

Where appropriate, use subtle environmental sound effects synchronized with the visuals.

Examples:

- Gentle wind.
- Footsteps.
- Door creaking.
- Rain.
- Clock ticking.
- Distant thunder.
- Environmental ambience.
- Subtle cinematic transition sounds.

Sound effects must feel natural and must never overpower the narrator.

Do not unnecessarily add loud jumpscares or dramatic effects.

## 9. Scene-Aware Audio Generation

Before generating narration:

1. Understand the complete story.
2. Identify emotional transitions.
3. Identify suspense-building moments.
4. Identify important revelations.
5. Assign appropriate voice direction to each scene.
6. Select suitable background music.
7. Synchronize narration, visuals, music and sound effects.

Do not generate the entire narration using a single flat emotional setting.

Maintain the same narrator identity across all scenes while dynamically adjusting delivery.

## 10. Mandatory Audio Quality Check

Before final video delivery, verify:

- Hindi pronunciation sounds natural.
- Voice does not sound robotic.
- Emotional modulation matches the story.
- Narration speed feels comfortable.
- Suspense builds naturally.
- Pauses occur at meaningful moments.
- Background music matches the visuals.
- Background music never masks speech.
- Sound effects are appropriately balanced.
- Narrator identity remains consistent.
- No clipping or unnatural audio artifacts exist.

If the generated narration sounds artificial, monotonous or emotionally disconnected, regenerate the affected segments before final delivery.

## Final Creative Direction

The audience should feel that a talented human storyteller is personally narrating an interesting story to them.

The narration should create curiosity, emotional connection, suspense and immersion.

The background music should be felt more than consciously noticed.

Prioritize natural human storytelling over exaggerated cinematic effects.

Apply this voice profile to the existing video generation workflow without changing unrelated production or delivery requirements.

**This voice profile is exclusively for the Storytelling niche — All other five niches must continue using their existing voice profiles, background music, sound effects and audio mixing configurations without any modifications.**

Make this a permanent instruction for all future Storytelling video generations.
