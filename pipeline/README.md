# lolitagc pipeline (v0)

The production kernel from the Shot Companion spec, Phase 1: plain files plus one script. Every project has the same four files, and the script always knows the phase and the one next action.

## Layout

```
pipeline/
  bin/lgc.py            the script (python3 + pyyaml + ffmpeg)
  templates/            blank project.yaml, shots.yaml, edit.yaml, takes.csv
  rules/lessons.yaml    lessons that turn into checks; shown only when their trigger matches
  projects/<id>/
    project.yaml        intent, song, budget, gates, open questions, masters
    shots.yaml          the shot ledger (single source of truth)
    takes.csv           every generation: tool, model, cost, keeper, why it failed
    edit.yaml           the cut as a list of operations; render rebuilds it exactly
    source/ structure/ bibles/ masters/ release/
```

Media (stills, clips, renders, QC frames) lives in the folder named by `media_root`, so big files stay out of the repo.

## Commands

| Command | What it does |
|---|---|
| `lgc.py init <id> --title T --target 40 --budget 15` | new project from templates |
| `lgc.py status <id>` | phase, gates, spend vs cap, shot counts, rules in play, NEXT action |
| `lgc.py brief <id>` | compact context to paste into any Claude or ChatGPT session |
| `lgc.py prompts <id> <key or shot>` | ready-to-paste ChatGPT prompt (bible + shot + blocking layout + style) and the list of approved images to attach |
| `lgc.py ingest <id> <key or shot>` | moves whatever you saved from ChatGPT into `media/inbox/` to stills as `<key>_gpt<n>`, logs it at $0, builds `qc/compare-<key>.jpg` |
| `lgc.py frames <id> <shot> [--end]` | shot frames through GPT Image 2.5 on Atlas ($0.044 each, 1152x2048), using approved reference images and the camera-view guide; `--fix FILE "change"` for small edits |
| `lgc.py contact <id> stills` | contact sheet of stills (or `clips`) in shot order |
| `lgc.py qc <id> <clip> --step 0.5` | frame strip for drift checks (0.1 for suspected defects) |
| `lgc.py video <id> <shot>` | image-to-video via Atlas (cheapest) or fal: cost estimate first, refuses over budget or `--max-cost`, forces 720p, keeps generated sound for SFX (`--no-audio` to skip), never resubmits an identical job; `--batch S01,S02`, `--dry-run`, `--test` |
| `lgc.py collect <id>` | polls running jobs, downloads clips to `<shot>_v<n>.mp4` with a .json sidecar (prompt, model, seed, cost), logs the take |
| `lgc.py blocking <id> --maps` | screen layout and prompt line per shot, continuity flags, top-down maps and camera-view guides |
| `lgc.py joins <id>` | last frame of each clip beside the first frame of the next |
| `lgc.py render <id>` | builds `<id>-vN.mp4` from edit.yaml; `--preview` for half size |
| `lgc.py check <id> [render] [--platform tiktok]` | export check before posting: spec, black and frozen spans by shot, sound, caption placement, a safe-zone sheet in `qc/` (specs from ffmpeg-skill, MIT) |
| `lgc.py card <id> --title T [--sub S] [--seal C] [--bg CLIP]` | title or end card rendered with HyperFrames from `templates/titlecard` (needs Node 22+) |

## The nine gates

intent → source → structure → continuity → plan → produce → edit → release → learn. A gate is `open`, `done` or `waived`. Open questions in project.yaml block the next action until answered.

## Rules of the road

1. The shot ledger drives everything: file names are `<shot>_start.png`, `<shot>_end.png`, `<shot>_v<n>.mp4`.
2. Log every take in takes.csv, kept or not, with the cost. The spend cap is checked on every status. Style and model tests use type `test`: they are tracked separately and never count toward the cap.
3. The cut is edit.yaml. If you change the cut, change the file and the ledger (L005).
4. Shot breakdown is Grace's. Claude's suggestion lives in `structure/claude-breakdown.md` and stays closed until asked.
5. API keys live only in `pipeline/.env` (git-ignored): `CF_ACCOUNT_ID`, `CF_API_TOKEN`, `ATLASCLOUD_API_KEY`, `FAL_KEY`. Never paste them into chat.
6. A lesson goes into rules/lessons.yaml with a trigger, so it shows up only where it applies.

Projects: `yuxitan` (虞兮叹, migrated reference) · `jiuwanzi` (九万字, first run on this pipeline).

## The app
Click **Studio** in the Dock (`~/lolitagc/Studio.app`), or run `python3 bin/lgc.py ui <id>`. It opens one window for the project: phase and budget, every shot, approvals, blocking maps, and the ChatGPT bridge. It reads and writes the same files as the commands.

## Documentation
- `docs/TECHNICAL.md`: what every step, file and command does today (source of truth)
- `docs/SPEC-STATUS.md`: built vs. the Shot Companion spec
- `docs/DECISIONS.md`: why things changed
- `CHANGELOG.md`: every code change, and which chat made it
