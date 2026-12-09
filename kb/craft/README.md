# Craft knowledge base (lolitagc)

How to make the shots: camera, lens, POV, seams, prompting, styles, faces, text overlays. Genre-independent. Costume, eras and lore live next door in `../guzhuang/`; palettes, artists and poster templates in `../shenmei/`.

| Path | What |
|---|---|
| `to-try.md` | **Start here.** Every saved technique not yet tested, ranked; pick one per video |
| `techniques.yaml` | The technique deck: one card per camera or edit move (92 cards), with aliases, prompt examples, edit settings, formats, style status and tests. `techniques.md` is generated from it by `pipeline/tools/techniques.py` |
| `camera-moves.md` | Camera rules, prompt order, speed words, lens table, shot sizes and the camera test log (the moves are cards in `techniques.yaml`) |
| `flythrough.md` | One-take flythroughs (一镜到底) on Eigen: the recipe that worked, a checklist, results, vertical vs horizontal |
| `dialogue-scenes.md` | Everything that only matters when people talk, one section per seat: Script (line marking, voiceover jobs, speech rate, pauses), Coverage and camera, Generation and prompts (lip sync, delivery), Cutting and sound, Release (subtitles, filters). Loaded for `dialogue` projects, like the fight files. General findings go to `composition.md`, `editing.md`, `seedance-prompting.md` or `../story/structure.md` instead |
| `composition.md` | Where to put things in the frame: over-the-shoulder, lead room, horizon, and when to break them |
| `camera-paths-no-3d.md` | Six ways to give a video model a camera path without building a 3D scene |
| `pov-and-seams.md` | Seven descriptor layers for first-person video, and how to hide joins between clips |
| `seedance-prompting.md` | How to put a Seedance video prompt together and send it (Dreamina, Atlas): references, timed beats, what it won't do |
| `seedream-prompting.md` | How Seedream wants to be prompted, including new angles of an existing scene |
| `style-openers.md` | Swapping art styles while keeping the subject fixed (国漫, US anime, JP anime, Arcane-style) |
| `faces.md` | Face description vocabulary in English and Chinese |
| `action-principles.md` | **Start here for any action:** nine rules for high-quality fights (camera anchor, force at both ends, the world answers the hit, readable space, escalation by place, stillness with a job, named moves, one colour per force, storyboard first) and which seat uses which |
| `fight-rhythm.md` | **Fights:** the 锣鼓 phases (定场 to 收势), timing per phase, phrase rules, which deck cards fit each phase; the fight-refs study log. Seed, untested |
| `fight-prompts.md` | Fight and chase prompts from AI posts, word for word (月下无限连招 舞剑篇 and 战斗篇, 高速追踪长镜头), what makes them work, and the test log |
| `editing.md` | **The edit:** rhythm and emotion, joins (proven rules), transitions designed into the shots, grade, export QC |
| `tools.md` | Open-source video tools and agent skills scouted from 小红书, ranked for Studio; nothing installed |
| `text-overlay.md` | Caption and carousel text specs that have worked |
| `styles/` | Full style libraries: 《影》 ink style; **stylized-cinematic-mythic-realism** (Style B, Grace's 山海经 universe house style) |
| `sources/` | Raw screenshots of posts that fed these files |

## Rules

1. Every file names where its content came from (post, chat date, or production).
2. Mark anything untested as **untested**. When a technique is tried, log the engine, the result and a clip name in the file's test log.
3. Physical terms beat mood words in prompts. "显朦胧氛围感" names a feeling; "steam drifting through the foreground, shallow depth of field" tells the model what to render.

## Filing bar (2026-11-27)

File only what is new. Each post is triaged before writing:
- **New:** adds terms, a pattern, a palette, a technique or a format we lack. Full card and file updates.
- **Confirms:** mostly repeats what is filed. Keep the images and add the card name to the matching `From:` line; no new card or section.
- **Skip:** off-topic, low quality, or nothing to learn. Not filed.

Never repeat a term or list item that already exists, and file new items under their topic, not in dated sections at the end. Duplicates found later go to `kb/_to_delete/`.
