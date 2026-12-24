# lolitagc knowledge base: where to look, by gate and seat

Four libraries: `craft/` (how to shoot, prompt and cut), `guzhuang/` (costume, hair, eras, sets), `shenmei/` (palettes, artists, templates), `story/` (structure). Each has its own README with every file. This page says which file each seat opens at each gate, so nobody reads a whole folder. Every seat can read all of kb (team/settings.yaml `read_dirs`); the seat cards say what to open.

**Filing has to be mapped (Grace, Dec 7):** knowledge only gets used if a seat loads it at the right gate. So: (1) add to an existing file first, because existing files are already mapped; a new term goes into an existing vocabulary or deck as an entry, never into its own file or card. (2) A new file or a new kind of document only when no mapped home fits, and in the same change: say in its header who uses it, at which gate and for what; add it to the Studio task packs (`pipeline/rules/knowledge-packs.yaml`), ask for a record in `pipeline/rules/knowledge-lifecycle.yaml` (the pilot is fixed at 10 records, so a new record is a Studio decision), add it to the table below and to the seat cards, and propose the line for the production skill's gate table. (3) If it should be searched entry by entry, write the code ask for the Studio chat. A file that is not mapped is not done. (4) Every entry needs a trigger: the words in a beat, a shot field (`emotion`, `set`), a line or a caption that call it up, and the seat and task that use it. Knowledge with no trigger stays in the source notes, not in a library file.

**Principles over fixed rules (Grace, Dec 23):** "Universal rules don't seem to work well because every story is different, but a principle can help our production agents think with more precision." Write a lesson as what it does for the viewer and why, then the examples as different ways to get there, with their numbers. Before filing "always" or "never", look for a good film that breaks it. Keep a fixed rule only where there is one right answer that can be checked: picture quality, sound levels, sync, rights, platform limits, approvals.

**How references become knowledge (Grace, Nov 30):** a reference is studied for the rules that make it good, not copied. Raw material (screenshots, clips, OCR text) goes in a library's `sources/`; prompts worth keeping go word for word in a prompt file; the rules go in a principles file that says where each rule was seen; single moves go in `craft/techniques.yaml` as cards; then the seat cards and lessons point at them so production uses them.

**Platform scope (Grace, Dec 19):** every production names its platform(s) at the intent gate (`project.yaml` `platform`). A finding learned from one platform's data (retention, titles, openings, lengths) is tagged with that platform in its file, e.g. "YouTube Shorts:", and is used only for that platform until a test on another platform agrees. Untagged findings are craft for any platform. When one cut goes to several platforms, the team actively chooses, with Grace, between one version for all (and says which platform's findings it follows) or a version per platform built from each platform's findings; the choice is written in `project.yaml` and the release notes. Seen in: the first YouTube Short lost viewers at an early wide (Dec 19) while the TikTok post that opened on a wide held better (Dec 12), so the same choice can be right on one platform and wrong on another.

**Form scope (Grace, Dec 23):** every production names its form at the intent gate, because what is good enough for a music video is often not good enough for a film. Studio: `project.yaml` `format` (`music_video`, or `narrative_short` for a film, plus the `dialogue` module when people talk). Quick mode: `quick/gate.py form <folder> music_video|film`.
- **Music video** (also trailers, remixes and text-over-song Shorts): the song holds it together. It may jump between places and times.
- **Film** (episodes and scenes, usually with dialogue): the scene holds it together. Place, light, positions, clothes and cause and effect have to match.
- **Labels, everything by default:** a lesson has no label and applies to every video unless there is a reason to limit it. Three cases:
  1. **Everything:** no label. Most craft belongs here.
  2. **Same principle, different setting:** write the principle once with no label, then one line under it for each form that needs it ("Film: ..." / "Music video: ..."). Every seat uses the principle, plus the line for its form.
  3. **One form only:** the whole lesson starts with "Film:" or "Music video:". Use it only when following the lesson would hurt the other form, or it has no meaning there. A seat skips lines labelled for the other form.
  Where a lesson was learned is not a reason to label it: something seen in a film can still be true for everything. Unsure: leave it unlabelled, say where it was seen, and let a test decide.
- **Where film findings go:** when people talk, `craft/dialogue-scenes.md`, in that seat's section; everything else in the general file the seat already reads, with the label.
- The form belongs to the piece, not the story: a Short cut from film footage to a song is a music video.

| Gate | Seat | Open |
|---|---|---|
| source | Creative director | `shenmei/palettes.md`, `shenmei/artists.md`, `shenmei/templates.md`; music video: `audio.md`, `shenmei/songs.md` (Grace's TikTok favorites); for a fight `craft/action-principles.md` rules 3, 6, 8 |
| structure | Showrunner, Claude | `story/structure.md`; the exact feeling of the story and each beat from `story/emotions.md` (情感词库); story concepts (one card per concept, what it can do in a story, how to shoot it) `story/concepts/README.md`; dialogue episode `craft/dialogue-scenes.md` rules 5, 8, 9; music video `craft/mv-edit-study-2026-11-30.md`; fight `craft/action-principles.md` rules 5 to 7 and `craft/fight-rhythm.md` (beat map with phases) |
| structure, screening, learn | Showrunner, Independent checker | YouTube Shorts story pieces: `craft/quality-gates.md` section 2c, the two-question check and the story score; log in `testing /story-scores.csv` |
| continuity | Production designer | `guzhuang/vocab.md`, `formulas.md` (F1, F2, F11, F13, F14, F18, F22), `eras.md`, `lessons.md`; fight: breakable set (`craft/action-principles.md` rule 3); modern series (现代言情): `shenmei/templates.md` 动物系脸型 casting sheet |
| plan | Cinematographer | `craft/composition.md`, `craft/techniques.yaml` (`tools/techniques.py plan`; fight cards by `phases:` and `anchor:`), `craft/camera-moves.md`; fight `craft/action-principles.md` rules 1, 4, 5 |
| take check, cut check, release | Script supervisor, Cinematographer, Independent checker, Editor, Seedance engineer | `craft/quality-gates.md` (every clip and every cut; stills: `pipeline/team/stills-check-method.md`) |
| plan | Production designer | `guzhuang/architecture.md` |
| plan | Script supervisor | `guzhuang/formulas.md` F11, F14; fight `craft/action-principles.md` rules 1, 4 |
| produce | Seedance engineer | `craft/seedance-prompting.md`; the move's card in `craft/techniques.yaml`; fight `craft/action-principles.md`, `craft/fight-prompts.md`; Seedream stills `craft/seedream-prompting.md` |
| produce | Script supervisor | `guzhuang/formulas.md` F11, F14, `guzhuang/lessons.md` |
| edit | Editor | `audio.md`, `craft/editing.md`, `craft/techniques.yaml` (`tools/techniques.py edit`), `craft/ffmpeg-effects.md`, `craft/fx/frame_scan.py` (first-pass full-rate review, editing.md section 0c); fight `craft/action-principles.md` rules 2, 6 and `craft/fight-rhythm.md` |
| release | Copywriter | `guzhuang/formulas.md` F6, F16, `guzhuang/vocab.md`; `craft/text-overlay.md`; `story/emotions.md` for the precise word or classical line in titles and captions |
| learn | Asset librarian | write back: `guzhuang/lessons.md`, the deck's `tested:` lines, the test logs in `craft/` |
| every creative gate | Showrunner, Creative director, Cinematographer, Editor | `shenmei/taste-profile.md`: Grace's confirmed taste (Dec 8, updated Dec 24), used to choose and rank the options proposed; never a default |

## Craft files by kind

- **Principles** (the rules, each with where it was seen): `craft/action-principles.md`, `craft/composition.md`, `craft/editing.md` (sections 1 to 3), `craft/fight-rhythm.md`.
- **Moves** (one card per move, with `anchor`, `phases`, styles and tests): `craft/techniques.yaml`, readable as `craft/techniques.md`.
- **Prompt formats per model**: `craft/seedance-prompting.md`, `craft/seedream-prompting.md`, `craft/flythrough.md` (Eigen one-takes), `craft/styles/`.
- **Prompts kept word for word**: `craft/fight-prompts.md`; prompt examples on each card.
- **Dialogue and 短剧**: `craft/dialogue-scenes.md` (only what matters when people talk, one section per seat; anything true for any film goes to the general file that seat reads), the case-of-the-week episode in `story/structure.md`; raw files in `craft/sources/narrative-refs/`.
- **Studies of references**: `craft/mv-edit-study-2026-11-30.md`, the study table in `craft/fight-rhythm.md`, raw files in `craft/sources/` (fight clips in `craft/sources/fight-refs/`).
- **Tools and effects**: `craft/tools.md`, `craft/ffmpeg-effects.md`, `craft/text-overlay.md`, `craft/to-try.md`.
