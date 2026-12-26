# Scripts for approval — batch 4 (2026-12-26)

Owner request: **5 shorts** (history, business, mystery, How It Works, blocky). The ~2-min landscape video is skipped for this batch.
Topic discovery: the trend search found no niche-specific Shorts signals (only generic YouTube 2026 recaps). The picks use timely hooks instead: the Flannan Isles discovery anniversary (26 Dec), the 1922 insulin anniversary (11 Jan), New Year's Eve fireworks, holiday credit card debt. No performance data (analytics BLOCKED). No repeats of batches 1–3 (`docs/scripts/`).

---

## 1. HISTORY, ANIMATED — "The Boy Who Got the First Shot of Insulin" (short, est. ~60 s)
Source: Wikipedia, *Leonard Thompson (diabetic)* and *Insulin* (History, Patent and Nobel sections), fetched 2026-12-26. His age is left out because the two pages disagree (13 vs 14), so the script says "teenage boy". The story of a ward of comatose children waking up was not found on either page, so it is not used.
Score: 88/100 (hook 17 · retention 18 · accuracy 20 · story 14 · originality 12 · share/visual 7). Life-or-death stakes, a failure before the success, a turn with the $1 patent, and an ending that calls back to "death sentence". Anniversary: 11 January.

> On January 11th, 1922, in a Toronto hospital, a teenage boy was dying.
> His name was Leonard Thompson. He had diabetes. And back then, diabetes was a death sentence. Sometimes within days.
> That day, Leonard was given the first injection of insulin.
> It went wrong. The extract was so impure that he had a severe allergic reaction. The injections were stopped.
> But a scientist on the team, James Collip, worked day and night for twelve days to improve the extract, made from ox pancreas.
> On January 23rd, they tried again. This time... it worked. The sugar in his urine disappeared.
> The next year, the Nobel Prize went to Frederick Banting and John Macleod. Banting shared his prize with his partner, Best. Macleod shared his with Collip.
> And the patent? It was handed to the University of Toronto... for one dollar.
> Leonard lived until he was twenty-six. Thirteen more years, from a disease that, until that winter, was a death sentence.

---

## 2. MONEY, MAPPED — "Your Credit Card Charges 21.19%" (short, est. ~55 s)
Source: Federal Reserve, Commercial Bank Interest Rate on Credit Card Plans, All Accounts (TERMCBCCALLNS) via FRED, downloaded 2026-12-26 to `work/data/TERMCBCCALLNS.csv`. Latest value is for August 2026 (quarterly). Every number was computed from the CSV in code. The $5,000 example is simple annual interest, labelled illustrative. A CNBC report of a December Fed hike was seen only in a search snippet, so it is not used.
Score: 86/100 (hook 18 · retention 17 · accuracy 20 · story 11 · originality 12 · share/visual 8). The hook is personal and timely right after the holidays, the dollar comparison makes the rate concrete, and the record-high line adds tension.

> If your holidays went on a credit card... here's the number you need to know. Twenty-one point one nine percent.
> That's the average rate on US bank credit card accounts, according to the Federal Reserve, as of August 2026.
> In August 2014, it was eleven point eight two percent.
> Say you carry a five thousand dollar balance for a full year. At today's rate, that's roughly one thousand and sixty dollars in interest.
> In late 2021, when the rate was fourteen point five one percent, it would have been about seven hundred and twenty-five. That's over three hundred dollars more, for the same balance.
> And the highest rate since this data began in 1994? Twenty-one point seven six percent, in August 2024. We're not far off.
> This is simplified math. It ignores compounding and payments, and your card's rate will differ.
> This is data, not financial advice.

---

## 3. THE UNEXPLAINED FILE — "Three Keepers, One Empty Lighthouse" (short, est. ~60 s)
Source: Wikipedia, *Flannan Isles Lighthouse*, and National Records of Scotland, *The mystery of the Flannan Islands Lighthouse*, fetched 2026-12-26. The famous "strange log entries" are named as later inventions (Wikipedia, citing Mike Dash in Fortean Times). The overturned chair and the uneaten meal from Gibson's poem are not used, because Wikipedia calls them erroneous. Superintendent Muirhead's explanation ("an extra large sea had rushed up the face of the rock") is narrated as what the investigator blamed.
Score: 89/100 (hook 19 · retention 18 · accuracy 20 · story 13 · originality 12 · share/visual 7). It is a well-known case, but the fresh angle is debunking the spooky logbook and leaving the real open question. Anniversary: discovered 26 December 1900.

> On December 26th, 1900, a ship reached a lighthouse off the coast of Scotland... and all three keepers were gone.
> Eleven days earlier, a passing ship had noticed the light was out.
> Bad weather held back the relief ship. When it arrived, its captain fired a flare. No answer.
> One man, Joseph Moore, went ashore alone.
> The gate and the door were closed. The beds were unmade. The clock had stopped.
> And one set of oilskins was still there... as if one man had left without his coat.
> At the west landing, iron railings were bent. A rock of more than a ton had been moved.
> James Ducat, Thomas Marshall and Donald McArthur were never found.
> The investigator blamed a huge wave. But leaving the light unattended broke the rules. So why did all three go?
> And those eerie logbook entries you may have heard about? Invented later.
> The truth? No one knows.

---

## 4. HOW IT WORKS — "Why Blue Fireworks Are So Hard" (short, est. ~60 s)
Source: Wikipedia, *Pyrotechnic colorant*, *Flame test* and *Fireworks* (history section), fetched 2026-12-26. "Excited atoms emit a characteristic colour" is a simplified model and gets the on-screen simplified-model label. The colour chemistry uses only the colorant and flame-test pages, because the Fireworks page's colour sections were read only in summary.
Score: 87/100 (hook 17 · retention 18 · accuracy 20 · story 12 · originality 13 · share/visual 7). It is timely for New Year's Eve. The "why is blue hard?" question carries the second half, and each element gets its own colour on screen.

> Every colour in a fireworks show comes from a metal. And one colour is famously hard to make.
> Inside a firework are little pellets called stars. They're packed with fuel, an oxidizer, and metal salts.
> When a star burns, the heat excites the metal's atoms. As they settle back down, they give off light, in a colour that's characteristic of that element.
> Strontium burns red. Barium, green. Calcium, orange. Sodium, a bright yellow, so strong it overpowers other colours.
> But blue... blue is notoriously difficult. It comes from copper, together with chlorine.
> And it needs the right temperature. Too hot, and the copper compound breaks apart, and the pure blue is lost.
> That's why a deep, rich blue is seen as the mark of an experienced fireworks maker.
> And the silver-white sparks? That's metal too: aluminium, magnesium, titanium.
> The earliest fireworks came from China, during the Song dynasty, more than a thousand years ago.
> So when you look up this New Year's Eve... you're watching chemistry.

Accuracy note: "packed with fuel, an oxidizer and metal salts" is supported for stars only in the summarised part of the Fireworks page. If that isn't good enough, the fallback line is: "Inside a firework are little pellets called stars, packed with metal salts" (colorant page: "Metal salts are commonly used").

---
## 5. YAWN TOWN WORLD (blocky) — "The Town Where Your Phone Steals Your Life" (original story, est. ~60 s)

Original fiction. No real brands. Hero: Mia. Genre: supernatural mystery, suspense, psychological thriller. The rule is that checking your phone makes you one year older. The story begins playfully before transitioning into an increasingly disturbing mystery. The central twist is that the phones become autonomous, and the final revelation suggests the entire town is trapped inside a repeating supernatural game.

> In this town, every time you check your phone... you get one year older.
> Everyone knew the rule.
> But nine-year-old Mia wanted to grow up.
> She checked her phone nine times. Suddenly, she was eighteen.
> She smiled.
> No school. No bedtime. No rules.
> But that night, her phone buzzed.
> A message from an unknown number.
> "Don't open the next message."
> Another buzz.
> Mia couldn't resist.
> She kept checking. Thirty. Forty. Fifty.
> She threw her phone away.
> But outside, something terrifying was happening.
> Children had gray hair. Parents could barely walk. The entire town was aging.
> Every phone displayed the same countdown.
> Ten seconds remaining.
> The mayor ordered everyone to lock their phones inside a giant box.
> Silence.
> The countdown stopped.
> Everyone thought they were safe.
> Until midnight.
> Every phone lit up simultaneously.
> "You have one unread message."
> Nobody touched them.
> But the messages opened themselves.
> The town went dark.
> The next morning, everyone was ninety.
> Except Mia.
> She was nine again.
> Her phone buzzed one last time.
> "NEW GAME STARTED."
> And somewhere, another child picked up a phone.

**Shot notes (for the generator):** plaza, colourful blocky town, Mia walks toward camera holding `phone`, slow `push` followed by sudden `punch` on "older", Mia briefly flashes into elderly version before returning to normal · Mia close, `smirk`, `bulb`, playful expression · bedroom, rapid phone-checking montage, `stamp` ages "10", "14", "18", Mia celebrates · living room, Mia throws away schoolbooks, ignores `alarm`, confident `cool` expression · transition from bright daytime to dark midnight bedroom, phone glowing beside bed, slow `push`, background music cuts · extreme close-up of `phone`, `shake`, `title` "UNKNOWN NUMBER", message "DON'T OPEN THE NEXT MESSAGE", Mia `shock` · silent beat, second notification, Mia slowly reaches toward phone, extreme close-up of hand · rapid whip montage, `stamp` "30", "40", "50", progressive aging using gray `hairColor`, wrinkles, glasses and darker clothes, escalating `crash` effects · Mia throws `phone` away, frightened expression, camera tracks toward bedroom window · `establishing` shot of town at night, deserted playground, flickering streetlights, gray-haired children, elderly parents, walkers with `beard`, dark blue and purple lighting · close-up of multiple phones displaying identical red countdown "00:00:10", `punch`, camera `shake`, frightened townspeople · plaza podium, mayor `shock`, `slam` gavel, townspeople urgently drop phones into giant `box` · extreme close-up of countdown freezing, music cuts, complete silence, crowd exchanges relieved expressions · clock approaches midnight, slow `push` toward box, dark shadows, subtle `shake`, one notification breaks silence · box vibrates violently, red light leaks through edges, all phones illuminate simultaneously, `title` "YOU HAVE ONE UNREAD MESSAGE" · townspeople step backward, nobody touches phones, extreme close-up of messages opening automatically, escalating glitch effects, sudden `crash`, hard cut to black · morning, desaturated town, slow `track-right` revealing elderly townspeople, gray hair and long beards, unsettling silence · reveal Mia standing alone, restored to nine years old, confused `shock`, looks at her hands · phone buzzes, slow `push`, extreme close-up, `title` "NEW GAME STARTED", subtle red screen glow · hard cut to unfamiliar child's dark bedroom, anonymous blocky child reaches toward glowing `phone`, freeze immediately before contact, match-cut into opening shot for seamless loop.

**Sound notes (for the generator):** opening distorted notification with deep bass impact · playful music during Mia's initial transformation · abrupt music cut at first nighttime notification · low-frequency suspense drone during unknown message · accelerating heartbeat during aging montage · metallic ticking during countdown · complete silence when countdown freezes · distant clock chimes at midnight · layered notification sounds as box activates · distorted cinematic impact followed by silence during blackout · eerie music-box melody during morning reveal · final isolated notification synchronized with loop transition.

**Visual direction:** vertical 9:16, Roblox-inspired blocky 3D characters, expressive faces, consistent character identity across age transformations, cinematic camera movement, strong foreground-background separation, bright saturated opening gradually transitioning into dark blue, purple and red lighting. No gore, no realistic violence, no real brands. Prioritize visual storytelling over excessive text overlays.

**Retention direction:** establish supernatural rule within first three seconds, introduce visual or narrative changes every 3–5 seconds, progressively increase tension, use the unknown message as the first mystery, expand the threat from Mia to the entire town, introduce a countdown, create a false resolution, reveal autonomous phones, finish with an unexpected age reversal and unresolved supernatural game. Final frame must connect naturally to the opening.

**Narration direction:** energetic storytelling at the beginning, gradually become quieter and more serious, accelerate during the aging montage, whisper during the warning message, introduce deliberate suspense pauses before "Until midnight", "Except Mia" and "NEW GAME STARTED".

**Video title:** This Town Has One Rule... NEVER Check Your Phone 💀

**Thumbnail text:** DON'T OPEN IT

**Estimated length:** Approximately 190 words, targeting 55–65 seconds depending on narration speed and suspense pauses. Preserve the final twist and seamless loop when adjusting duration.
