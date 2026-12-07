# Studio verification: the system checks itself (Dec 6, 2026)

Grace's target: Studio checks its own work, and she spends her time evaluating outputs that have already passed a checker. She is asked only what no rule or check can decide, and each answer becomes a check.

## Grace's five rules
1. Done means proved: a step is done when its check passes, not when its file exists.
2. Use it like a real person: proof is evidence from the user's side (videos, screenshots, check results), not "tests pass".
3. The builder never grades: the agent that made the work never marks it passed. For now the checker is a fresh Claude agent; a Codex checker comes later (Grace, Dec 6).
4. Guard the one-way doors: sending, deleting, publishing get logged; agents archive to `_to_delete/` instead of deleting. Dreamina spend is not a concern (Grace, Dec 6).
5. Every correction becomes a check: a line in a file can be skipped; a check in code runs every time and passes or fails. Each check names the correction it came from, and is labelled code, proxy or judge.

## What the code does today (read Dec 6)
| After | Who checks | Gap |
|---|---|---|
| Edit preview | Editor seat, automatically (`autoedit._auto_review`) | Editor proposes the fix, Studio builds it, the same Editor reviews it. Sees up to 16 frame strips plus a scorecard, never the sound |
| Video take | Script supervisor, only on a button (`capability_runner.run_video_review`) | Not automatic. One 6x5 contact sheet at 2 fps, 270 px. Browser takes never reach it |
| Studio UI changes | Unit tests | Screenshot tests skip when Playwright is missing; nobody judges usability or looks |
| All seats | Sonnet, same house rules | Different card, not a different mind |

## Checker design
- A checker is separate from the maker by role and by information: it gets the output, the rubric and Grace's past corrections, never the maker's reasoning.
- Checkers run on their own after every take, every edit round and every UI change.
- Grace sees the output only after the checker passed it, with the evidence attached.

## Studio UX (Grace: "giant blocks of text… my brain hurts")
Studio is for Grace, not for sale. Target: show, don't explain. Picture first, status as a tag, one main button, detail behind "why?".
Deterministic check: `rules/ux-budget.yaml`, run by `bin/ux_check.js` in the live page.

Baseline, Dec 6, primary buttons counted on the first screen only (project baojun, 1710x897 CSS px window; first screen only), after removing lesson codes from sentences:
| Tab | First-screen words | Primary buttons | Result |
|---|---|---|---|
| Room | 214 | 1 | fail: words; "gates", "seats" |
| Story | 143 | 1 | pass |
| References | 107 | 5 | fail: buttons |
| Scenes | 91 | 0 | fail: ".yaml" on screen |
| Shots | 212 | 0 | fail: words |
| Beats | 285 | 2 | fail: words, buttons |
| Cut | 114 | 2 | fail: buttons |
| ChatGPT | 188 | 2 | fail: words, buttons |
| Jobs | 128 | 0 | pass |

Other observations from screenshots: the Shots tab shows "no frame yet" on every shot while the header says "7 of 9 · edit in progress" (browser takes never imported); the Cut tab says it needs an approved edit plan while the Producer says to check the latest render there; the Room shows old auth errors inline.

## Order of work
1. UX: cut text on the failing tabs until `ux_check.js` passes; independent checker reviews screenshots.
2. Edit checker: separate Cut checker after each preview round; graded against Grace's notes on 长风谣.
3. Take checker: runs automatically on every take, denser frames per action beat.
4. Studio logs which tabs Grace opens, so later priorities come from use.

## Two kinds of check (Grace, Dec 6, from her Dreamina A/B test)
- **Did we build it right?** Frames match the prompt: look, faces, sides, timing, moves. This is what the Script supervisor review does today.
- **Did we build the right thing?** A viewer gets the story. Nothing in Studio checks this on the output today.

Grace's procedure, to become Studio's:
1. Fair test: two takes that differ in one thing only.
2. Takes come into Studio from the provider (today she downloaded from Dreamina and renamed by hand).
3. Prompt match: one frame per second, every shot compared with the plan.
4. Cold read: a fresh agent sees only the frames, no plan, no story, and says what is happening, who wants what, who stands in the way, what is at stake, and the one-sentence story.
5. Meaning gap: a separate step compares the cold read with the intended meaning per part and lists each gap.
6. Root cause: each gap names the stage it started at (story, plan, prompt, model, edit). A story-stage gap stops re-prompting and goes back to the outline.

Build:
- `cold_read` capability: runs on its own after a take is imported and after each edit preview round. Inputs are frames only. The seat gets no card knowledge of the project.
- `meaning_gap` capability: inputs are the cold read and the intent (story, beat meanings, Grace's feeling lines). Output is a gap list with the stage for each.
- Same cold read on the plan before generation, from shot descriptions with intent lines removed, so story-stage gaps are caught before any spend.
- Rubric change made now: `rules/story-check.yaml` common checks gain "opposition and stakes" and "cold read on the plan".

## Independent check of the first UX change (Dec 6)
A fresh agent that did not write the change checked commit 15603b7 in the live app.
- Claim 1 (lesson codes out of sentences): FAIL. Codes still showed in the questions window, shot drawer flags and Room chat, and "(L062 CHAIN)" escaped the pattern. Fixed: one `noCodes` helper now runs on the Next banner, questions, flags, hints, Room chat and markdown panels; house rules tell seats not to cite codes. Trade-off: a real "(L100 lens)" would also be stripped.
- Claim 2 (UX check): PASS. Numbers matched on all 9 tabs. Fixed: primary buttons counted on the first screen only; chat bubbles excluded from the banned-word scan. Still open: windows and drawers are not measured.
- Top usability problems found: (1) the tabs disagree about the project's stage (header "edit", Cut "build your first cut", Beats "make S01's start frame", Room "check the latest render"); (2) the latest take cannot be found anywhere, because browser takes are not imported; (3) the Next banner leads with a posting-only question and hides the real next step behind "+3 more". These are the next fixes.
- Re-check of e14f204: FAIL on one leak (shot drawer notes row) and regex edge cases (line breaks eaten in markdown, [L029](path) links, "(S01, L011)", bare "L062 CHAIN", file paths like release/post-log.md in the Next banner). All fixed in the next commit; file paths now read as plain names ("the post log").
- Fifth check: lesson codes PASS everywhere. Fixed after it: Answered rows in the questions window, list wording, Chinese citations, and tidying now only touches spacing around a removal (markdown indentation and "fn()" untouched). Scenes no longer names its source files.
- Out of scope for the text filter, moved to the tab redesign: still captions ("S01_start_gpt1.png") and Jobs file names. These need a designed label ("Start frame · option B"), not a regex.
