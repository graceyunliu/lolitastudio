# Eigen advisory board, round 3: the top-down map (Nov 23 2026)

Grace asked the board to stop refining one corner and work out, top down, what Eigen is for. Three AI advisors (Seedance engineer: the machine; text-to-video scientist: the method; 清华 professor: the strategy) wrote independent memos. Full memos: `pipeline/projects/eigenlab/source/advisors/round3-*.md`.

## The reframe (all three, independently)

- **Eigen makes picture, motion, sound, speech, on-screen text and cuts in one pass. We used picture and motion and muted or forbade the rest.** The engineer counts 2 of 42 cells explored on its map; the scientist puts nearly all of our 150 clips in one cell (a single silent shot, controlled by wording).
- **A free clip is not an edge when sold as a clip.** Minutes of AI video are no longer scarce (China contract rates fell from ¥3,000 to 5,000 a minute to ¥400 to 1,000; income per 10,000 plays down about 90% in a year, per the professor's sources). What Eigen makes cheap that stays expensive for others: **being wrong** (research and selection), **waiting** (a clip for one person or one comment within minutes), and **sound in one step**.
- **The natural unit is a 15 s scene with cuts and sound,** not a silent shot. Things made inside one generation agree with each other (voice, picture, character across cuts).
- **Work on targets a machine can score** (speech transcript, on-screen text, cut timing, loop seams, character identity). Rounds 1 and 2 went on ending composition, which has no reliable score.
- We were measuring ourselves against image-to-video creators. Stop.

## Where control can come from without image input

| Source of control | What it gives |
|---|---|
| Structure inside one generation | Multi-shot cuts, a consistent character and voice within 15 s |
| Repeated exact sentences ("world block") + locked seed | A series that holds together across clips |
| Selection | Generate many, score by instrument, keep few |
| Post-production | Layers (plates plus elements on black or green, composited), reverse, speed, stitching, loops, frame harvesting, stitched 长卷 |
| Templates with slots | Matched sets, personalised versions (a name, a greeting) |
| The audience | Comments as the prompt queue; votes breed the next episode |
| Other models, after | Paid image-to-video only for finishing keepers |

## The directions (merged from three shortlists; votes = how many advisors listed it)

| # | Direction | Votes | What it is | First probe |
|---|---|---|---|---|
| 1 | **Voice on: spoken 15 s scenes** | 3 | A character says a line to camera: the palace cat with opinions, a 古人 vlog, a recited couplet, bilingual one-liners. The professor's version: a voiced, bilingual recurring character (the white cat speaks one line per episode) | Speech census: lines × Mandarin and English × seeds, scored by transcript |
| 2 | **Sound-first shorts** | 3 | Sensory clips where sound is the hook: ink stick on stone, rain on banana leaves, abacus, "impossible" glass objects | 5 objects × 4 seeds; Grace listens on headphones |
| 3 | **Multi-shot micro-stories / a series held by repeated sentences** | 3 | Three shots inside one clip; the same character sentences reused across episodes | Same cat across three cuts, 4 seeds |
| 4 | **The census, published (Atlas / fieldbook)** | 3 | Test Eigen broadly once, score it, publish the measured map as bilingual how-to posts, later a paid pack | The census itself; first post = the camera grid |
| 5 | **Templates and matched sets (incl. the Etsy Lunar New Year loops)** | 3 | Slot templates give sets that match; the cash project doubles as the template test | Rebuild the loop prompt as a slot template |
| 6 | **Personalised by words** | 2 | A family name spoken and written in a greeting clip, made to order within the hour | 10 surnames spoken and on a scroll |
| 7 | **Reply with a clip / audience-bred series** | 2 | Comments become the prompt queue, answered within the hour | Dry run on 20 real comments, time to approved clip |
| 8 | **Layer machine** | 1 | Backgrounds and elements generated separately and composited: control without image input | One plate plus one element on black, composited in ffmpeg |
| 9 | **Frame and 长卷 harvesting, stickers** | 2 | Stills, carousels, stitched scrolls, 表情包 from clips | Stitch a truck shot into one long image |
| 10 | **Maker-backed styles and genres** | 2 | Papercraft, collage, 3D, product ads, music videos (what MiniMax itself showcases) | One clip per style |
| 11 | **Decision speed as a service / hook lab** | 2 | Sell "20 directions before lunch" to brands and drama teams, not finished minutes | 5 Upwork proposals with a 60 s reel |
| 12 | **Live or endless channel** | 3 | Audience prompt to air in about a minute; a festival-night stunt | Offline: play 30 queued prompts gaplessly |
| 13 | Branching fiction; video to 3D; Eigen as a free sound department | 1 to 2 each | Long shots; the professor expects branching to fail on face consistency | Cheap kill tests |

Left out on purpose (professor): producing 漫剧, a kids' channel, selling clips as training data, reselling access.

## The bets

- **Engineer:** turn the sound on (1 and 2). The genres text-to-video created (ASMR, character vlogs) came from native audio, the one area where no image input costs nothing.
- **Scientist:** scripted 15 s scenes with sound, built from templates, picked by instruments (1 + 3 + 5 as one machine). Fallback if Mandarin speech fails: sound-first plus matched sets.
- **Professor:** a voiced, bilingual recurring-character series with reply-with-a-clip as its growth engine (1 + 7). Platforms on both sides now punish templated volume and reward a persona.
- **Etsy loops:** keep, but smaller (a fifth to a third of effort). "A fair cash test, not what Eigen is for."

## Stop

Tuning flythrough endings (beyond one fix). Muting by default. One style. Seed-only best-of-N. Tests with no logged score. Comparing ourselves to image-to-video posts.

## Sequence

- **Days 1 to 2:** a broad census (speech, sound, names and text, multi-shot, styles, people) and reading Eigen's terms.
- **Week 1:** voice and sound probes scored; decide whether speech survives the speed-up.
- **Days 8 to 30:** six pilot episodes of the voiced series; one fieldbook post a week; the Lunar New Year set (capped) with the name upsell if it passes.
- **Days 31 to 90:** the series three times a week with replies; fieldbook as a paid pack; one service pitch a week; a live stunt for New Year's Eve.
- **Kill criteria (professor):** series: no episode at 3× account median after 12; fieldbook: no save signal after 4 posts; Etsy set: under 10 sales by Jan 25; service: no interview after 15 proposals.

## Corrections and unknowns

- **Throughput is lower than assumed.** In E1, 16 fifteen-second clips took about 10 minutes: the queue runs roughly one clip at a time (about 40 s each), not 20 at once. That is about 90 fifteen-second clips an hour, still fast and free, but not "1,400 an hour". Shorter clips should be quicker (untested).
- Whether Eigen kept H3's speech, languages and text rendering after the speed-up: unknown until census batch 1 is heard.
- The `[Chinese]` dialogue tag is unconfirmed in the guide.
- **Eigen's terms of use are still unread;** no public copy was found. H3's weight licence excludes the US, UK, EU and South Korea without an application and bars distilling from outputs.
- Exit route: Atlas lists `minimax/h3-fast` at $0.044/s; fal lists H3 at $0.06/s.

## Census batch 1: results (run Nov 23, Studio project `eigenlab`, shots C01 to C20)

20 clips with the sound on, three-field format, sent exactly as written. Speech checked with Whisper (a speech-to-text tool); pictures checked on contact sheets. **Grace still needs to listen** for voice quality, music and sound crispness: the main chat can't hear.

| Test | Result |
|---|---|
| Mandarin speech (talking white cat, 2 seeds) | **Correct, word for word,** both seeds: 今天又没人给我请安 |
| English speech (same cat) | **Correct:** "Nobody has come to greet me today." |
| Two shots, two languages, one speaker (tea master) | **Cut landed at 7 s as scripted;** 欲速则不达 then "More haste, less speed" both spoken |
| Off-screen narration of a couplet | Spoken (Whisper heard homophones of 孤舟蓑笠翁，独钓寒江雪, so likely right); **the model also drew the two lines as correct subtitles** |
| Photoreal 古装 woman to camera | **Correct:** 你来得正好，梅花刚开。 The face holds within the clip |
| 古人 vlog, English, comedy | **Correct,** with matching English subtitles drawn by the model |
| Surname greeting (goat + scroll) | **Spoken 刘府，新春大吉 correctly, and the scroll reads 刘府新春大吉 correctly** |
| English on-screen text | "HAPPY NEW YEAR" mostly right, letters wobble in some frames |
| Three-shot cat story (2 seeds) | **Two cuts at the scripted times; the same white cat with the red cord in all three shots,** both seeds |
| Sound-first (ink stick, rain on leaves, abacus, glass persimmon, guqin) | Pictures are right, including the "impossible" glass persimmon being sliced. Sound quality: Grace to judge |
| Papercraft night market | Strong look. A modern delivery truck drove through the first frames (add "no modern vehicles") |
| 3D fox, product shot (tea cake), 1:1 sleeping-goat loop | All worked; the tea cake's label is pseudo-characters |

**What this settles:** Eigen kept H3's speech (Mandarin and English), timed multi-shot cuts, character consistency across cuts inside one clip, Chinese on-screen text for short phrases, and styles well beyond watercolour. The `<d>[Chinese] …</d>` dialogue tag works. **New quirk:** when a character speaks, the model often burns subtitles into the picture (correct ones in these tests). Decide per format whether that's a feature; test "no subtitles, no on-screen text" if not.

**Throughput measured:** 20 clips (7 to 15 s) took about 14 minutes, one at a time: about 85 clips an hour.
