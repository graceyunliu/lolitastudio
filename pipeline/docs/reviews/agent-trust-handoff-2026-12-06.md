# Making Studio a codebase agents can be trusted in: handoff for the Lead engineer

From: Grace, written with Claude (卷卷 chat). For: Lead engineer, lolitagc Studio (pipeline chat). Date: 2026-12-06.

Source: the talk "All Code Is Slop (Except Mine)" by Lauren Tan, AI Engineer channel, https://www.youtube.com/watch?v=O_zcc6Xl12g. The summary below is in our own words. Watch the talk or read its transcript before you answer.

Code root: `/Users/graceliu/lolitagc/pipeline/` (all relative paths start here).

## 1. Your job

Write an adoption plan. Do not change code, tests, rules or team files yet.

1. Check the findings in section 4 against the live code. They come from a 20-minute read, not a full review. Say which are right, wrong or already fixed.
2. Answer the open questions in section 7.
3. Give Grace a ranked plan: each slice with what it changes, the problem it removes, rough effort, and the check that proves it worked.
4. Stop there. Grace approves slices one at a time.

Your one output is `docs/reviews/agent-trust-plan-2026-12-06.md`. House rules still apply to anything you later change (HISTORY row, CHANGELOG entry, backup, a "why").

## 2. The idea in one paragraph

Agents now write most of the code, so the job is keeping quality steady while volume grows. The talk's answer is to stop relying on written instructions and human review, and make the codebase police itself. Agents copy whatever patterns they find, so the codebase is the biggest prompt they get. Every time you correct an agent, the correction should become something that runs by itself (a design that makes the mistake impossible, or a check that fails), not one more line of prose.

## 3. The principles, as they apply here

Where to invest, most valuable first:

| Layer | What it means | Studio example |
|---|---|---|
| 1. Design | Shape the code so the wrong thing cannot be written | One module owns file writes; one module reads secrets |
| 2. Deterministic checks | Lint rules, types, tests that fail the same way every time | `tests/test_history.py` |
| 3. Verification | The agent runs the thing and shows evidence; review the evidence, not the diff | UI tests, contact sheets, export check |
| 4. Prose | Rules and cards, only for what needs judgment | `team/house-rules.md`, seat cards |

Working rules from the talk:

- A correction made twice becomes a check. Prose rules are the last resort.
- Ban what needs nuance to use well. If agents keep misusing an API, wrap it and forbid the raw form.
- Put context in the folder structure, and block imports that cross the boundary.
- Checks must explain the fix. The error message is what the next agent reads, so it names the root cause and the right way.
- Old patterns are weeds. Dead code, backups and workarounds get copied by the next agent, so they leave the tree.
- Comments and notes are not enforceable. They also give an agent a place to justify a shortcut.
- A shared map of features, in the user's words, so "the thing in the left panel" means one thing.
- Fix the inner loop before automating the outer one. Automating a sloppy loop makes more slop and costs more tokens.

## 4. What I found in Studio (verify each)

Already in the spirit of the talk. Keep these and copy the pattern:

- `tests/test_history.py` turns the logging rule into a failing test.
- `rules/capabilities.yaml` with the generated `docs/SYSTEM-MAP.md` and `docs/CAPABILITY-AUDIT.md` is a feature map, built from live code.
- `knowledge_gate.py`, cost tokens and the gates are deterministic boundaries, not requests.
- 40 test suites run against fakes, and five of them drive the UI.
- `studio_files.atomic_write` exists as the safe way to write.

Gaps, most important first:

1. **No version control that I could find.** No `.git` in `lolitagc/` or `pipeline/`. History lives in 263 `_to_delete/` folders, `.bak` files and two hand-kept logs (`CHANGELOG.md` 227 KB, `docs/HISTORY.md` 182 KB). Everything in the talk assumes reviewable diffs and cheap reverts. The backup-copy rule is prose doing a job a tool does for free.
2. **No linter, no type checker, no single test command.** No `pyproject.toml`, ruff, flake8 or mypy config, and no runner for all 40 suites. There is nowhere to put a new rule except prose or a one-off test.
3. **The safe path is optional.** About 40 direct write-mode `open()` calls remain across `bin/` (12 in `ui.py`, 6 in `room.py`, 6 in `lgc.py`) beside `atomic_write`. This is finding F6 from the Nov 30 review. A ban outside `studio_files.py` would close it for good.
4. **Secrets are read in many places.** 13 files in `bin/` touch the environment or `.env`. Finding F1 (the file route could return the secrets file) is the same class of problem. One module should own it, with a check that nothing else does.
5. **Weeds in the tree.** `bin/` holds six `.bak` files (`lgc.py.bak-cine`, `ui.html.bak-hidden` and others) and `tests/test_edit_engine.py.new`. An agent grepping `bin/` reads them as live patterns.
6. **Big files.** `ui.py` is 4,242 lines with 67 POST routes, `ui.html` 3,688, `room.py` 2,990, `lgc.py` 2,200, and 13 modules import `ui` or `lgc`. Hard for an agent to hold, easy to patch in the wrong place.
7. **Lessons are mostly prose.** `rules/lessons.yaml` has 81 lessons "that turn into checks", but only two ids (L011, L021) appear in `bin/`. Some are plainly checkable (L001 every shot has `transition_out`; L004 native 9:16; the set and sound fields). Many are craft judgment and should stay prose. Nobody can tell today which is which.

## 5. Suggested order (argue with it)

1. Version control for `pipeline/`, with media and `.env` ignored. Then decide what `_to_delete/` and the two logs still need to do.
2. One command that runs every suite, and one lint config. Start with zero custom rules.
3. First three custom checks, each with an error message that names the fix: no write-mode `open()` outside `studio_files.py`; no `.env` or environment reads outside one module; no `.bak`, `.new` or `.orig` files under `bin/` or `tests/`.
4. Label every lesson in `lessons.yaml` as `enforced_by: <check>` or `judgment`. Convert the checkable ones a few at a time.
5. Import boundaries, then split `ui.py` along them. Boundaries first, so the split cannot drift back.
6. A standing habit, written once in your card: when Grace corrects the same thing twice, propose the check.

## 6. What not to copy from the talk

- Formal verification (TLA+, Lean). Wrong size for a one-person local app.
- Agents merging their own changes. Grace's approval stays.
- Banning nearly all comments. Decide this on evidence from our own code, not by imitation.
- Volume as a goal. The measure here is fewer repeated corrections and fewer broken takes, not more changes.
- The seat room and creative work. Video craft is the judgment layer. This handoff is about Studio code and the mechanical parts of the lessons only.

## 7. Open questions for you

1. Is there version control anywhere I missed? If not, what breaks if `pipeline/` becomes a git repo tomorrow?
2. Which corrections has Grace made more than once in the last two weeks? `HISTORY.md` should show them. Those are the first checks.
3. Which of the 81 lessons are already enforced by code without citing the id?
4. Do the five UI suites run in the normal loop, or only by hand?
5. Does the write-and-secrets count in section 4 hold up, and are any of those calls legitimate?

## 8. Logging note

This file was added from a Claude chat while the pipeline chat was active, so it did not touch `docs/HISTORY.md` or `CHANGELOG.md`. Add the row when you pick it up.
