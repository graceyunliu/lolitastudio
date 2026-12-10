# lolitagc knowledge base: where to look, by gate and seat

Four libraries: `craft/` (how to shoot, prompt and cut), `guzhuang/` (costume, hair, eras, sets), `shenmei/` (palettes, artists, templates), `story/` (structure). Each has its own README with every file. This page says which file each seat opens at each gate, so nobody reads a whole folder. Every seat can read all of kb (team/settings.yaml `read_dirs`); the seat cards say what to open.

**Filing has to be mapped (Grace, Dec 7):** knowledge only gets used if a seat loads it at the right gate. So: (1) add to an existing file first, because existing files are already mapped; a new term goes into an existing vocabulary or deck as an entry, never into its own file or card. (2) A new file or a new kind of document only when no mapped home fits, and in the same change: say in its header who uses it, at which gate and for what; add it to the Studio task packs (`pipeline/rules/knowledge-packs.yaml`), ask for a record in `pipeline/rules/knowledge-lifecycle.yaml` (the pilot is fixed at 10 records, so a new record is a Studio decision), add it to the table below and to the seat cards, and propose the line for the production skill's gate table. (3) If it should be searched entry by entry, write the code ask for the Studio chat. A file that is not mapped is not done. (4) Every entry needs a trigger: the words in a beat, a shot field (`emotion`, `set`), a line or a caption that call it up, and the seat and task that use it. Knowledge with no trigger stays in the source notes, not in a library file.

**How references become knowledge (Grace, Nov 30):** a reference is studied for the rules that make it good, not copied. Raw material (screenshots, clips, OCR text) goes in a library's `sources/`; prompts worth keeping go word for word in a prompt file; the rules go in a principles file that says where each rule was seen; single moves go in `craft/techniques.yaml` as cards; then the seat cards and lessons point at them so production uses them.

| Gate | Seat | Open |
|---|---|---|
| source | Creative director | `shenmei/palettes.md`, `shenmei/artists.md`, `shenmei/templates.md`; music video: `shenmei/songs.md` (Grace's TikTok favorites); for a fight `craft/action-principles.md` rules 3, 6, 8 |
| structure | Showrunner, Claude | `story/structure.md`; the exact feeling of the story and each beat from `story/emotions.md` (情感词库); story concepts (one card per concept, what it can do in a story, how to shoot it) `story/concepts/README.md`; dialogue episode `craft/dialogue-scenes.md` rules 5, 8, 9; music video `craft/mv-edit-study-2026-11-30.md`; fight `craft/action-principles.md` rules 5 to 7 and `craft/fight-rhythm.md` (beat map with phases) |
| continuity | Production designer | `guzhuang/vocab.md`, `formulas.md` (F1, F2, F11, F13, F14, F18, F22), `eras.md`, `lessons.md`; fight: breakable set (`craft/action-principles.md` rule 3); modern series (现代言情): `shenmei/templates.md` 动物系脸型 casting sheet |
| plan | Cinematographer | `craft/composition.md`, `craft/techniques.yaml` (`tools/techniques.py plan`; fight cards by `phases:` and `anchor:`), `craft/camera-moves.md`; fight `craft/action-principles.md` rules 1, 4, 5 |
| plan | Production designer | `guzhuang/architecture.md` |
| plan | Script supervisor | `guzhuang/formulas.md` F11, F14; fight `craft/action-principles.md` rules 1, 4 |
| produce | Seedance engineer | `craft/seedance-prompting.md`; the move's card in `craft/techniques.yaml`; fight `craft/action-principles.md`, `craft/fight-prompts.md`; Seedream stills `craft/seedream-prompting.md` |
| produce | Script supervisor | `guzhuang/formulas.md` F11, F14, `guzhuang/lessons.md` |
| edit | Editor | `craft/editing.md`, `craft/techniques.yaml` (`tools/techniques.py edit`), `craft/ffmpeg-effects.md`; fight `craft/action-principles.md` rules 2, 6 and `craft/fight-rhythm.md` |
| release | Copywriter | `guzhuang/formulas.md` F6, F16, `guzhuang/vocab.md`; `craft/text-overlay.md`; `story/emotions.md` for the precise word or classical line in titles and captions |
| learn | Asset librarian | write back: `guzhuang/lessons.md`, the deck's `tested:` lines, the test logs in `craft/` |
| every creative gate | Showrunner, Creative director, Cinematographer, Editor | `shenmei/taste-profile.md`: Grace's confirmed taste (Dec 8), used to choose and rank the options proposed; never a default |

## Craft files by kind

- **Principles** (the rules, each with where it was seen): `craft/action-principles.md`, `craft/composition.md`, `craft/editing.md` (sections 1 to 3), `craft/fight-rhythm.md`.
- **Moves** (one card per move, with `anchor`, `phases`, styles and tests): `craft/techniques.yaml`, readable as `craft/techniques.md`.
- **Prompt formats per model**: `craft/seedance-prompting.md`, `craft/seedream-prompting.md`, `craft/flythrough.md` (Eigen one-takes), `craft/styles/`.
- **Prompts kept word for word**: `craft/fight-prompts.md`; prompt examples on each card.
- **Dialogue and 短剧**: `craft/dialogue-scenes.md` (only what matters when people talk, one section per seat; anything true for any film goes to the general file that seat reads), the case-of-the-week episode in `story/structure.md`; raw files in `craft/sources/narrative-refs/`.
- **Studies of references**: `craft/mv-edit-study-2026-11-30.md`, the study table in `craft/fight-rhythm.md`, raw files in `craft/sources/` (fight clips in `craft/sources/fight-refs/`).
- **Tools and effects**: `craft/tools.md`, `craft/ffmpeg-effects.md`, `craft/text-overlay.md`, `craft/to-try.md`.
