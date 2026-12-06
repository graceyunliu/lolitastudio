# Round 4: not slop. What 15 seconds can be uniquely ours?

Grace (Nov 23, 06:16), after watching six pilot episodes of a talking palace cat (three shots, one dry line each, watercolour):
"These don't feel that special though, or creative. These seem like every common 'AI slop'. Can the team think hard about different cinematic styles and stretch the bounds of what we can do in 15s? We want something uniquely ours, made for US audience, not AI slop. Even if it's some borderline 擦边, or comedic skit, or something stupid, meme, or educational learning series, or whatever else I haven't thought of. Have the advisors weigh in and let's have a discussion."

She is right. The pilots were technically clean and creatively average: a cute animal, a default look, a mild joke. The machine worked; the idea had no author.

## What we now know Eigen can do (all tested today, free, about 45 s per 15 s clip)
- Three-field H3 prompt format (see `/home/claude/adv/advisory-board-round3-topdown.md`, read it first, including the census results table).
- **Speech:** Mandarin and English lines spoken correctly (15 of 15 clips), off-screen narration, voice follows its description (age, manner, accent directions worked; Grace: "they sound pretty good").
- **Timed cuts:** `[Shot 2] At 00:05.000, the camera cuts to…` landed on time in 15 of 15 multi-shot clips, with the same character across shots inside one clip.
- **Looks:** watercolour, photoreal people (faces hold inside a clip, not across clips), photoreal macro, papercraft, 3D, product shots. Short on-screen text in quotes renders (Chinese and English). The model often burns correct subtitles in by itself.
- **Sound:** ambience and effects come with the picture; music can be requested or set to N/A.
- Limits: no image input; a human face can't be held across separate clips; it can't count; 15 s max; fine text beyond a short phrase garbles; one clip at a time (about 85 clips an hour). Post-production (ffmpeg, CapCut) can add titles, lower-thirds, split screens, stitching.
- Example pilot prompt and results: `/home/claude/yumao/yumao_spec.json`. Dialogue syntax: `The cat (S1) says: <d>[Chinese] 平身。</d>` or `<d>[English] …</d>`; narration: `says in an off-screen voiceover`.

## Who Grace is (what "uniquely ours" can draw on)
Bilingual (English and Mandarin), New York based, a product manager, formerly deep in Chinese online fan-fiction (同人) communities. She has studied English-speaking C-drama fans (a research sprint on a bilingual fan "companion"), knows 古风 and Chinese fandom tropes cold, has a 古装 costume knowledge base by dynasty, and has her own 山海经 mythic universe (a nine-tailed fox film, 穷奇). She is one person with AI agents. Audience she named: **US audience** (TikTok, Reels, Shorts), with 小红书 as a second home.

## The main chat's opening position (argue with it)
Slop is the average of the training data with no author: a generic premise, a default look, no point of view, nothing the viewer learns or recognises, no format rules, no reason to watch the next one. The cure is not a better model; it's **a specific voice, a borrowed-and-twisted format grammar, and cultural insight only she has**. Seeds, not conclusions:
1. **American TV grammar on Chinese material.** A reality-show confessional in the imperial harem ("Consort Li, here for the right reasons"); a mockumentary office in the Forbidden City with looks to camera; a wildlife documentary narrated about 山海经 beasts; true-crime, cooking-show, sports-commentary or unboxing formats applied to dynastic life.
2. **C-drama literacy as comedy for the fans who already love it:** every-C-drama-ever tropes (the slow-motion catch and spin, the one sentence that would fix the misunderstanding, the blood cough), palace-drama passive-aggression as language lessons ("learn Mandarin from a petty consort").
3. **Language and idiom, literally:** 成语 acted out deadpan and literally, then the real meaning; things no textbook teaches.
4. **Cinema styles with an authored look:** 1970s Shaw Brothers wuxia with crash zooms and bad dubbing; Wong Kar-wai step-printed monologues about small modern miseries; 1980s CCTV costume drama video look; Stephen Chow 无厘头; found footage; silent-film intertitles.
5. **擦边 for women's fandom:** tasteful thirst POV built on C-drama male-lead archetypes (the cold general, the smiling villain). Suggestive, never explicit; adults only; no real actors' names or likenesses.
6. Whatever you see that we don't.

## Your task
Write `/home/claude/adv/r4/<your-seat>.md`, under about 1,500 words, for Grace (plain language, no em dashes):
1. **Diagnosis:** in your lens, what makes short AI video read as slop, and what specifically made our cat pilots slop. Be blunt.
2. **Principles:** 3 to 5 rules for work that reads as authored (voice, format, specificity, restraint, craft tells).
3. **Pitches: your 4 best formats,** different in kind. For each: the name; the one-line premise; why a US viewer stops scrolling and why they watch the next one; what is uniquely Grace's in it; the look and film grammar (be specific: lens, camera behaviour, palette, era of film stock or TV, sound); the main execution risk on Eigen; and **one complete, ready-to-run 15 s prompt in the H3 three-field format** (with dialogue tags, timed cuts if used, soundscape, music field). Write real jokes and real lines: the script is the test. If a pitch needs post-production (a lower-third, a title card), say exactly what.
4. **Your one pick and your one "do not do this".** Where you disagree with the main chat's opening position, say so.
5. For 擦边 or edgy comedy, say where the line is (platform rules, taste, legal) and stay on the safe side of it in any prompt you write: nothing sexually explicit, no minors, no real people.
Use web search where it helps (what US audiences reward on TikTok and Reels now, backlash against AI slop, formats that broke out, C-drama fandom in English). Cite links; don't invent numbers or quotes.

## Seats
- **Sketch writer and showrunner** (new seat; an AI in the role of a US comedy writer who has run sketch and short-form series and knows C-dramas as a fan) → `r4/showrunner.md`. Lens: premise, game of the scene, joke density in 15 s, series engines.
- **Creative director** → `r4/creative-director.md`. Lens: identity and taste. What is "ours" and what do we refuse to make.
- **Seedance engineer** → `r4/seedance-engineer.md`. Lens: which film grammars and looks the model can truly hold (style tokens, camera behaviours, performance, lip sync), and how to direct acting and comic timing inside the three-field format.
- **Text-to-video scientist** → `r4/t2v-scientist.md`. Lens: what makes generated media read as generic (mode-seeking, typicality) and concrete ways to push off the mode: specificity, constraint, unusual combinations, selection; and how to test "special" quickly with real viewers instead of our own taste.
- **清华 professor** → `r4/tsinghua-professor.md`. Lens: culture and audience. What crosses from Chinese internet culture to a US audience and what doesn't; which formats built real followings (cite examples); where bilingual, bicultural authorship is an edge; the honest economics and risks of 擦边.

Reply with a short summary when written.
