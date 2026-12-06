# Studio code review: handoff for ChatGPT

From: Lead engineer, lolitagc Studio. For: ChatGPT (code reviewer). Date: 2026-11-30.

Everything you need is on disk. Nothing is attached. Read the files at the paths below.

Root: `/Users/graceliu/lolitagc/`
Code root: `/Users/graceliu/lolitagc/pipeline/` (all relative paths below start here)

## 1. Your job

Review the Studio codebase and write ranked findings. This is a review, not a rewrite.

- Default mode is **read only**. Do not change code, tests, rules, team files or projects.
- Your one output is a single Markdown file (section 6).
- Fixes are written as proposals inside that file (file, line, what to change, why). Grace decides which ones get applied.

## 2. Where your work goes (hard rule)

**Do not create any new folder, anywhere.** No `review/`, `chatgpt/`, `notes/`, `out/`, `tmp/`, no new subfolder under `docs/reviews/`, nothing in your home folder or the desktop.

Use only these existing places:

| What | Path (already exists) |
|---|---|
| Your findings report (the only file you create) | `pipeline/docs/reviews/code-review-chatgpt-2026-11-30.md` |
| Scratch output from running tests, if you need it | Do not save it. Paste the relevant lines into the report. |
| Backups, only if Grace later approves a fix | single files directly in `/Users/graceliu/lolitagc/_to_delete/`, named `<file>.chatgpt-2026-11-30.bak` (no subfolder) |
| Change log, only if Grace later approves a fix | add a row at the top of `pipeline/docs/HISTORY.md` and an entry at the top of `pipeline/CHANGELOG.md` |

Note: `team/house-rules.md` asks for a new backup subfolder per change. For this review, Grace's rule wins: no new folders, so backups are loose files in the existing `_to_delete/` folder.

If you think a new file or folder is truly needed, write that as a proposal in the report instead of creating it.

## 3. Never touch

- `pipeline/.env` or any file with keys, tokens or secrets (also `.tiktok_token.json`). Never open, print or quote them.
- `~/.ssh`, `~/.codex`, `~/.claude`, and anything outside `/Users/graceliu/lolitagc/`.
- Anything under `_to_delete/` (both `lolitagc/_to_delete/` and `pipeline/_to_delete/`) except writing backups as described above.
- `pipeline/projects/*/media/` (real videos and stills). Do not move, rename, rewrite or delete them.
- No paid API calls. Do not run anything that calls Kling, Seedance, Dreamina, OpenAI, Claude or TikTok for real. Tests use fakes; keep it that way.
- No installs, no `pip install`, no upgrading Python, ffmpeg or Node.
- No git commits, pushes or branch changes.

## 4. Read first (context)

1. `pipeline/docs/TECHNICAL.md`: source of truth for architecture. Partly out of date: it still describes Python 3.9 only and an ffmpeg 7.1 stand-in. Current state is in item 3 and in `CHANGELOG.md`.
2. `pipeline/CHANGELOG.md`: newest first. The top 30 entries cover the last week.
3. `pipeline/tools/README.md`: bundled tools: ffmpeg 9.1 (`tools/ffmpeg`), Python 3.12 (`tools/python312/`), ffmpeg-skill (`tools/ffmpeg-skill/`), the `tools/ff` launcher.
4. `pipeline/docs/SPEC-STATUS.md`: what is built and what is planned.
5. `pipeline/docs/DECISIONS.md`: why things are the way they are. Do not flag a documented decision as a bug unless you think the decision itself is wrong; say so explicitly.
6. `pipeline/team/house-rules.md` and `pipeline/team/cards/lead_engineer.md`: engineering rules.
7. `pipeline/README.md`

Specs for recent work (read the one that matches the code you are reviewing):

- `pipeline/docs/specs/auto-edit-2026-11-29/` (incl. `ux-spec.md`)
- `pipeline/docs/specs/auto-edit-fixes-2026-11-30/`
- `pipeline/docs/specs/audience-check-2026-11-30/`
- `pipeline/docs/specs/fight-wiring-2026-11-30/`
- `pipeline/docs/specs/perf-2026-11-29/` and `pipeline/docs/perf-notes-2026-11-28.md`
- `pipeline/docs/specs/room-apply-2026-11-28/`
- `pipeline/docs/SPEC-studio-room-v1-2026-11-26.md`, `pipeline/docs/ROOM-first-run.md`
- Earlier review, do not repeat its findings: `pipeline/docs/REVIEW-studio-design-2026-11-26.md` and `pipeline/docs/reviews/auto-edit-2026-11-30/`

## 5. What to review

### How Studio works in one paragraph
Studio is a local Python web app (`bin/ui.py` serving `bin/ui.html` on port 8777, launched by `Open Studio.command`). It runs Grace's AI video pipeline: story, beats, stills, video generation, edit and export, all stored as plain files (YAML, CSV, Markdown) under `pipeline/projects/<id>/`. There is no database. "Seats" are team roles run as headless Claude Code with read-only tools; their proposals show as cards Grace applies with one click (`bin/room.py`, `bin/roomapply.py`). `bin/lgc.py` is the command-line entry point.

### Code, in priority order (about 19.5k lines in `pipeline/bin/`)

High priority:
- `bin/ui.py` (~3550 lines): web server, routes, file writes from the browser
- `bin/room.py` (~2880): seat runner: builds the Claude Code command, permissions, `--add-dir`, deny rules
- `bin/roomapply.py` (~530): applies seat proposals to project files
- `bin/lgc.py` (~2020): CLI
- `bin/videogen.py` (~1150): video generation calls to paid services
- `bin/edittools.py`: new: `lgc.py check` (export check) and `lgc.py card` (HyperFrames title cards)

Auto-edit and engine:
- `bin/edit_engine.py`, `bin/edit_model.py`, `bin/edit_plan.py`, `bin/edit_repair.py`, `bin/autoedit.py`, `bin/autofix.py`, `bin/song.py`, `bin/measure.py`

Stills and scenes:
- `bin/images.py`, `bin/stillsjob.py`, `bin/stillscheck.py`, `bin/scenesheet.py`, `bin/blocking.py`, `bin/masterroles.py`

Other:
- `bin/ui.html` (~2300, front end), `bin/eigenlab_run.py`, `bin/tierb_weather.py`

Config the code reads:
- `rules/lessons.yaml`, `rules/models.yaml`, `rules/story-check.yaml`
- `templates/project.yaml`, `templates/shots.yaml`, `templates/edit.yaml`, `templates/takes.csv`, `templates/titlecard/index.html`
- `team/roster.yaml`, `team/settings.yaml`, `team/claude-settings.json`, `team/presets.yaml`, `team/setup.json`
- `studio.yaml`, `ideas.yaml`, `.gitignore`

Ignore: `bin/*.bak*`, `bin/__pycache__/`, `tests/test_edit_engine.py.new`.

### What to look for, in this order
1. **Safety and secrets.** Can any path leak `.env` or keys to a seat, a log or the browser? Do seat deny rules (`room.py`, `team/claude-settings.json`) really block `.env`, `_to_delete`, `~/.ssh`, `~/.codex`, `~/.claude`? Path traversal in `ui.py` routes. Shell injection in any `subprocess` call (especially `edittools.py`, `videogen.py`, `room.py`).
2. **Data loss.** Any write that can overwrite or delete a real project file, still, master or take without a backup. Non-atomic writes to YAML or CSV. Tests that could touch real projects (a past test overwrote a real still through a link; see `team/cards/lead_engineer.md`).
3. **Money.** Any path where a paid generation can fire twice, fire without Grace's approval, or retry in a loop.
4. **Correctness.** Bugs in the auto-edit engine, edit ops, timing math, takes.csv handling, roomapply.
5. **Compatibility.** Code must run on Python 3.9 (`/usr/bin/python3` on the Mac). Flag 3.10+ syntax (`match`, `X | Y` types, etc.). `tools/python312/` exists for tools only.
6. **Maintainability.** Dead code, duplicated logic across modules, very long functions in `ui.py` and `room.py`. Keep this section short; it matters least.

## 6. Tests

Run from `/Users/graceliu/lolitagc/pipeline/` with the system Python:

```
python3 tests/test_truth.py
python3 tests/test_room.py
python3 tests/test_room_apply.py
python3 tests/test_edit_engine.py
python3 tests/test_edit_plan.py
python3 tests/test_autofix.py
python3 tests/test_stillsjob.py
python3 tests/test_stillscheck.py
python3 tests/test_scenesheet.py
python3 tests/test_ui_tabs.py
python3 tests/test_perf.py
python3 tests/test_history.py
python3 tests/test_oncall.py
python3 tests/test_shelves.py
python3 tests/test_slice1.py
python3 tests/test_drawer_fix.py
python3 tests/test_drawer_steps.py
python3 tests/test_chain_end.py
python3 tests/test_dreamina.py
python3 tests/test_openai.py
```

`tests/checksum_projects.py` checks that real projects were not changed: run it before and after the suites and report any difference. Fixtures live in `tests/fixtures/` (including a fake Claude). Tests make their own temp folders; do not save their output anywhere.

Report which suites pass, which fail, and the failing lines. Also flag tests that are weak or missing for the high-priority files.

## 7. Report format

One file: `pipeline/docs/reviews/code-review-chatgpt-2026-11-30.md`

```
# Studio code review (ChatGPT, 2026-11-30)

## Summary
3 to 5 lines: overall state, the top risks.

## Test run
Table: suite, pass/fail, notes. checksum_projects before/after.

## Findings
One block per finding, ranked most severe first:

### F1. <short title>
- Severity: critical | high | medium | low
- Area: safety | data loss | money | correctness | compatibility | maintainability
- Where: bin/<file>.py:<line>
- What happens: concrete input or state, and the wrong result
- Proposed fix: exact change, small as possible
- Test to add: one line

## Not reviewed
Files or areas you skipped and why.
```

Rules for the report:
- Plain English, short sentences. No em dashes.
- Every finding has a file and line number. No finding without a concrete failure case.
- Say "not verified" when you inferred something without running it.
- Do not repeat findings already in `docs/REVIEW-studio-design-2026-11-26.md` or `docs/reviews/auto-edit-2026-11-30/` unless they are still unfixed; then mark them "still open".

## 8. When you finish

Tell Grace the path of the report and the top three findings in one line each. Nothing else gets created.
