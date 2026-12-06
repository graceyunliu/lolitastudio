# Script spec for the autonomous pipeline (lessons from EXP-003)

Source: EXP-003, the 嫁金钗 "bestie wakes up as Wei Rao and Jun Dai" short, Nov 6 to 7, 2026. The v1 script was a 13-row table (time, picture, audio, text). It went through about 20 rounds of changes before the first frame was locked. Almost every change was information that existed before writing started. The script was not wrong so much as underspecified.

## 1. What changed, and why

| # | Change | Category | Could the script have caught it? |
|---|---|---|---|
| 1 | "Babe" replaced with "It's me, Jessie" | Voice / register | Yes: character voice notes |
| 2 | Opening text rewritten | Hook copy | Partly: give 2 to 3 options |
| 3 | Jun Dai "why are we waiting" became "wait": logic hole | Story logic | Yes: per-line intent check |
| 4 | "Original Jun Dai" wording | Story logic | Yes |
| 5 | Mother needed a face (was a silhouette) | Cast | Yes: list every on-screen person |
| 6 | Room setup missing | Set | Yes: set bible |
| 7 | Sound effects missing (same as episode 1) | Sound | Yes: sound per shot |
| 8 | Mother's title 丽昭仪, form of address 阿母 | Names / address | Yes: source research |
| 9 | 母亲，等等？ became 阿母，且慢。 | Period register | Yes: register check |
| 10 | "Courtyard" line changed when the setting moved to a palace, then back | Setting | Yes: source research |
| 11 | Recording replaced by TTS | Production | Yes: voice source field |
| 12 | Budget cap $15 | Production | Yes: constraint field |
| 13 | Mother too old (should be mid-30s, a known beauty) | Character look | Yes: age and look from source |
| 14 | Night and blue became day | Time of day | Yes: source research |
| 15 | Courtyard became the 花厅 at 闲庄 | Location | Yes: source research |
| 16 | 表哥 霍玦 and 寿安君 added | Cast | Yes: source research |
| 17 | Ending: 陆濯 arrives and carries her out | Plot beat | Yes: source research |
| 18 | Costumes brighter; Jun Dai vivid red | Costume / palette | Yes: source research |
| 19 | Wide shots, not POV only | Framing | Yes: framing plan |
| 20 | "Cousin" became the name "Rao" in English | Localization | Yes: English naming rule |
| 21 | Cauldron read as a wok | Prop scale | Yes: prop spec with scale |
| 22 | 陆濯 hair up in armor | Costume | Yes: per-scene costume |
| 23 | Start and end frames per moving shot (same as episode 1) | Shot design | Yes: motion spec |

**Root causes, in order of cost:**
1. **No source research before writing** (rows 8, 10, 13 to 18, 22). The biggest one. For a 二创, the scene's ground truth has to be gathered first: where, when, who, what happens, how it ends, what people wear.
2. **No set, sound or motion spec** (6, 7, 21, 23). Rows 7 and 23 repeated episode 1's mistakes, so they must be required fields, not memory.
3. **No character bible** (1, 5, 8, 13, 20). Names, titles, address, age, look and voice per character.
4. **No logic pass on the dialogue** (3, 4). Each line needs a speaker intent that fits the beat before and after.
5. **No production constraints in the script** (11, 12).

## 2. Required structure for every script

Pipeline rule: the script is not "locked" until every section below is filled and the open questions are answered by Grace. Steps after 写剧本 do not start until then.

### A. Source brief (research step, before any writing)
- Show, episode number, scene name; links to recaps and stills.
- Location (estate, room, indoor/outdoor), time of day, weather, season.
- Everyone present, and who arrives or leaves when.
- What happens, beat by beat, in the original; how the scene ends.
- What the audience already knows going in.
- Costume and color notes per character, from stills or press ("vivid red, gilded ornaments").
- A list of **open questions** the research could not answer, for Grace.

### B. Premise and changes
- One-line premise of the fan version.
- Exactly what changes from the original, and what stays.
- Target length, platform, format (9:16), language plan.

### C. Character bible (one card per on-screen person, including silent ones)
- Name in Chinese and English; title; how others address them, in both languages.
- English naming rule: use names, not kinship terms ("Rao", not "cousin").
- Relationship to every other character in the scene.
- Apparent age and look (e.g. "mid-30s, known for beauty").
- Costume for this scene: colors, fabrics, hair, ornaments, props carried.
- How to tell them apart from look-alikes (same-face characters).
- Face source: reference image, likeness check rule.
- Voice: register, pace, emotion; voice source (TTS model, recorded, none).

### D. Set bible
- Room map: where everyone stands (marks), entrances and exits.
- Fixed props with scale ("a cauldron big enough to fit a person").
- Light: time of day, main source and direction, mood and saturation ("bright, not dark and moody").
- One layout sentence to paste into every image prompt.

### E. Beat sheet with logic check
- Per beat: time, what happens, who speaks, the line in both languages.
- For each line: intent (what the speaker wants), and a check that it agrees with the lines before and after.
- Plausibility check: can this character do or order this in this world?
- Period register check for Chinese lines; natural-English check for English lines.

### F. Shot list
- Per shot: number, time, duration, framing (wide / medium / close / POV / insert / reverse), still or video.
- What is in frame from the set; who is in frame; face visible or not.
- **Motion spec:** what moves. Moving shots get a **start frame and an end frame** (H3 `end_image_url`). Note chains where one shot's end must match the next shot's start.
- Mouth rule (closed; lines as voice over) or a lip-sync plan.
- Reference images per shot, in Figure order.

### G. Sound per shot
- Continuous bed and its levels over time (ducks, cuts, fades).
- Per shot: cues tagged H3 (goes into the video prompt), library (edit), TTS / recorded (voices).
- Music plan; silence points.

### H. On-screen text
- Opening hook (2 to 3 options), subtitles style, end card, disclosure line.

### I. Production constraints
- Budget cap; models and price per image / clip; candidate count per frame.
- Approval gates in order (e.g. set → key characters → likeness check → first frames → video).
- IP and likeness rules; fan-made label.

## 3. Pipeline implications

1. **Add a research node before 写剧本** that fills section A from recaps and stills, and outputs the open questions. It is the cheapest place to remove most revisions.
2. **Make the spec a template with required fields**, so a script cannot pass with a missing set, sound or motion section.
3. **Run an automatic consistency pass** over dialogue (intent, plausibility, register, English naming) before showing the script.
4. **Ask Grace the open questions in one batch**, then lock. Do not generate images until then.
5. **Generate the cast and set masters as a separate gate** before shot frames. Look changes (age, color, time of day) are cheap at that stage and expensive later.
