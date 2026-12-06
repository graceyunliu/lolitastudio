
## 2026-11-15

- Beats layout (2026-11-17, Grace): a beat's takes sit in a third column on the right of its card (start frame | shots and controls | takes), stacked, with "Takes appear here." or "Generating" when there are none. Below 1250 px wide they drop under the card as before.
- Sound in prompts (2026-11-17, Grace): every shot and beat prompt ends with a sound line built from the shots' sfx and spoken lines, never music: "Sound effects: ...; Dialogue: ... No music." Anything about music (music, song, score, BGM) is dropped from sfx and from the action text. 九尾狐 II's 14 shots got real sound effects instead of "none (music only)", and S14 no longer says "as the music fades".
- Beats (2026-11-17): with no start frame, Make beat take is greyed out with "Needs a start frame first: use Make start frame" and a separate link "Or try eigen_h3 from text only (no references)". The button no longer switches to eigen_h3 silently behind a seedance2 dropdown. A beat whose own model is text-only (Eigen, or allow_text_to_video projects) says "Make beat take with <model> (text only)". Prompts with no start frame no longer say "exactly as in the first frame" (lgc.group_info intro and the text-only submit).
- Story tab: lean layout (current step, one line, buttons; open questions and the story check report only when they exist).
- Bring your own script: drop a PDF, Word or text file on the Brief step (narrative projects). Saved as source/script.<ext> with a text copy in source/script-text.txt; Options and Locked story show "from your script". Script ↗ link in the header. The story check packet includes the script text.
- Story tab, Brief step: "What's the idea?" box (saved to source/idea.md, sent word for word in the request; the copy button waits until there is an idea or a script).
- References tab: Add reference (drop images, give each a short name and a type: character, set, prop, look). Saved to masters/, listed in project.yaml as approved. Approve, Unapprove and Remove on each card; removed files go to masters/_removed.
- Brief request for script projects also asks Claude to add Story (summary), Cast and Settings cards to the project bible, using the approved references (listed with their files).
- Shots tab, when a project has no shots: "Have a shot list?" (drop the director's shot list; saved as source/shotlist.<ext> plus a text copy; Copy request asks Claude to bring it in as written, with the director's intent as the feeling line, marked intent_by: director) and "Plan shots from the story" (Claude drafts; feeling lines left for Grace). Editing a director's feeling line in Studio makes it Grace's (intent_by removed); confirming it unchanged keeps it the director's.
- Beats tab, when a project has no beats: Copy request for Claude to group the shots into beats (groups.yaml); with no shots yet, a Go to Shots button instead.
- Open questions: a "N questions" badge above the budget opens them from any tab, each with an answer box (Enter saves). Answers are stored in answered_questions as {q, a, date} and sent as "Decisions Grace has made" in every Claude request (brief, shots, beats, story check). The Story tab's questions panel is gone; the NEXT line points to the badge; the cost window shows a one-line "Still open" note with an Answer link.
- Beats: an empty start-frame box now has Make start frame (frames for the anchor shot) or, once candidates exist, Pick one in <shot> (opens that shot's drawer).
- Scenes tab: scene sheets live in projects/<id>/scenes/<scene>/ (sheet.md, optional sheet.html shown as-is). Make master frame (GPT Image, the sheet's prompt and the references it names), Approve: the master becomes reference <scene>_master (set) and is added to every shot in the sheet's table, with the characters named in each row; empty start_frame/end_frame are filled from the row. Drop a .md/.html to add a scene.
- Frames: references now come from a shot's people (blocking or emotion), its set when it names a reference, and refs: (fixes shots with no blocking getting no references).

## 2026-11-14 00:15 · Projects home and New project
- Click the project title in Studio to open **Projects**: every pipeline project (stage, shots, spend, song), world seeds and creative hypotheses, with Read and Start as project. Replaces the project dropdown.
- **New project** form (title, folder, video type, 9:16 / 16:9 / both, length, budget, style from kb/craft/styles, universe, copy reference images from another project). Same result as `lgc.py init`, plus style suffixes in prompts.yaml, modules, seed and notes.
- API: GET /api/upcoming, GET /api/idea?path= (idea folders only), POST /api/newproject.
- Created projects/jiuweihu2 (九尾狐 II): music video, 9:16, 40 s, $15, Style B, shanhaijing; references are four frames from the first fox video. Open questions: song, and the fox already has nine tails in video 1.

## 2026-11-14 00:40 · Projects window: production, up next, ideas, done
- Projects window (click the title) now groups projects: In production, Up next (no shots, nothing spent, still at intent/source/structure), Done (release done or skipped).
- World seeds and hypotheses are no longer shown in Studio; they stay in 01-world-seeds and 03-creative-hypotheses for exploration work.
- New **Video ideas** list, stored in pipeline/ideas.yaml (id, title, note, status idea|ready|started|archived, folder). Add ideas inline, Show in Finder, Remove (archives), Start as project (marks the idea started and links the project). POST /api/ideas.
- Imported the idea slate from Grace's folders and notes: V01 QIONGQI, V02 PRINCESS, V03 邽山 sect and 穷奇, V04 bestie cauldron scene, V05 李清照, V06 same story two skins, V07 ink umbrella short.

## 2026-11-14 01:30 · Gothic look (personal skin)
- Studio has a Gothic skin (black velvet, wine, faded rose, Cormorant SC titles, blackletter wordmark, lace trim under the header, diamond stage markers, square corners). Switch it with "Gothic look: on/off" next to the rules button.
- The choice is saved in pipeline/studio.yaml (git-ignored, per install), so a shared copy starts on the plain look. Grace's install: skin: gothic. POST /api/skin.
- Design exploration (Classic, Gothic, Sweet) is on the "Studio · Lolita redesign" design canvas.

## 2026-11-14 01:25 · Tabs in creation order
- Tabs now run Story check, References, Shots, Beats, Cut, then a divider and the helpers ChatGPT and Jobs.
- Studio opens on the tab for the project's stage: intent/source/structure → Story check, continuity → References, plan/produce → Beats (Shots if no beats yet), later → Cut.

## 2026-11-14 01:35 · Look dropdown (Plain, Classic, Gothic, Sweet)
- The Gothic switch is now a "Look" dropdown on the Next bar: Plain (default), Classic Lolita (ivory, lace, burgundy, Cormorant Garamond, script wordmark), Gothic Lolita, Sweet Lolita (strawberry pink, mint, pill tabs, polka dots, Playfair italic). Saved per install in studio.yaml.

## 2026-11-14 01:45 · Looks: Plain, Gothic, 新中式, Pastels
- Replaced Classic and Sweet with 新中式 (rice paper, ink, cinnabar buttons, Noto Serif SC, seal-stamp wordmark, double cinnabar rule) and Pastels (lavender mist, periwinkle buttons, rounded cards, four-colour stripe, Nunito). Gothic and Plain unchanged.

## 2026-11-14 01:55 · 新中式 recoloured, Gothic lifted
- 新中式 moved to 天青 / 青绿 (celadon ground #EEF2EF, 黛蓝 ink, 石青 #2F5F7A actions, cinnabar seal wordmark kept) so it no longer overlaps Plain's warm paper and brick red.
- Gothic background lifted from near-black to plum charcoal (#231B21, cards #2D232A, lines #4A3A43).

## 2026-11-14 02:10 · Story tab: development steps, bible link, pitches
- "Story check" tab is now **Story**: a four-step strip (Brief, Options, Locked story, Check). A step is done when its file exists (source/brief.md or song-brief.md, structure/treatments.md, structure/story.md, structure/story-check.md) or is marked in project.yaml `development:` (a date, or `open` to reopen). Each step has "Copy request for Claude" (writes the file and the bible section), Open bible, Mark done/Reopen.
- Open questions panel: tick to answer; moves the line to `answered_questions:` with the date.
- Header shows "Bible ↗" when project.bible is set.
- Video ideas: "Pitch ↗" when ideas.yaml has `pitch:`, else "Ask Claude for a pitch" (copies a request). Starting a project from an idea with a pitch sets it as the project's bible.
- API: POST /api/devstep, /api/devrequest, /api/question, /api/pitchrequest.

## 2026-11-14 14:30 · The feeling line, craft hints, prompt improvements
- **One line per shot** (`intent:` in shots.yaml): "What should the audience feel here, and why?" Asked in the cost window for clips and beat takes (answer or skip; skips logged to feel_skips.jsonl). It goes into the motion prompt as "Mood: …" (off per shot with `mood_line: false`; for beats, each shot's line rides with that shot). A free keyword check (ui.FEELINGS, from craft-notes note 1) notes when the camera words fight the feeling. Shown on the shot card, in the drawer above the clips (editable), and in the reject prompt. Claude never fills it.
- **Craft hints** (ui.craft_hints, never blocking): nothing moving in the first 3 s; a shot over 4 s with nothing changing; two camera moves in one shot; vague words with no move named; AI weak spots (crowd in a wide, people touching, full-body action); a close-up straight after a wide; more than one model in a scene. Shown in the shot drawer and in the cost window.
- **Model keep rates** in the cost window, from all projects' take logs (reviewed takes only), overall and for close / medium / wide shots.
- **Reference labels:** frame requests (API and ChatGPT) now end with "Attached images, in order: image 1: …" naming each image's job.
- **Universe magic colours:** pipeline/universes/<universe>.yaml `magic:` is appended to every motion and beat prompt in that universe (off per project with `magic_line: false`). shanhaijing.yaml written from 九万字's bibles.
- **Story check** asks for an emotion curve (−10 to +10 per beat), the vertical checks (3 s hook, info every 3–5 s, end hooks), whether each shot adds something, and the human anchor; the shot list in the request includes Grace's feeling lines.
- Cost window shows kling4 at $0.143/s (was the stale $0.11).
- Checked: shot cards' frames were not missing; they load after about a second.
