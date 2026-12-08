# More verification for the same usage: problem brief for the Lead engineer

From: Grace, written with Claude (卷卷 chat). For: Lead engineer, lolitagc Studio (pipeline chat). Date: 2026-12-07.

Code root: `/Users/graceliu/lolitagc/pipeline/` (all relative paths start here).

## 1. Your job

Propose how to solve the problem in section 2. The design is yours. This brief gives you the goal, the limits, the principles and the evidence, and no solution.

1. Check the evidence in section 5 against `team/usage.jsonl` and the live code. It comes from a short read. Say what is right, wrong or already fixed.
2. Propose a solution, with the options you considered and why you chose this one.
3. Break it into slices Grace can approve one at a time: what each changes, what it should save, what it does for quality, rough effort, and how we will know it worked.
4. Change nothing until Grace approves a slice.

Your one output is `docs/reviews/usage-budget-plan-2026-12-07.md`.

## 2. The problem

Grace agrees with the talk that most tokens should go to verification. The problem is waste. A single check costs so much today that her usage runs out after she has tested about 3 of the 50 things she wants to test. Tokens go to large contexts a task does not need, to checks that did not need a model, and to runs that repeat work already done.

The goal is more verification for the same usage. Every token spent on testing should buy a real check.

What success looks like to Grace:

- She can test everything on her list in a session, not the first few items.
- A check loads only what it needs.
- No model call is spent on something code can check, or on a result that is already known.
- Quality goes up: fewer corrections she has to repeat, fewer takes and prompts redone for a mistake a check could have caught.

Propose the measures and targets you would hold yourself to, including how many checks fit in one session today and after your change.

## 3. Limits on the solution

- **It lives in the code.** It must hold whichever model writes the code (Claude, Codex or another) and whichever model Studio calls. Nothing may depend on a chat remembering to be careful.
- **Do not get there by verifying less.** The target is waste, not checks.
- **Grace's approvals, the knowledge gate and the cost window stay.**
- **No change to a seat's model or thinking effort without a before and after on the same cases.**
- **A bigger plan is not the answer.**

## 4. The principles to design by

These are the principles from Lauren Tan's talk, set out in `docs/reviews/agent-trust-handoff-2026-12-06.md` and adopted in `docs/reviews/agent-trust-plan-2026-12-06.md`. Your proposal should show how it follows them.

1. Invest in this order: design that makes the mistake impossible, then deterministic checks, then verification by running the thing, then prose last.
2. A correction made twice becomes a check, never another line of prose.
3. Agents copy what they find, and the codebase is the biggest prompt they get. Keep it small, clean and free of weeds.
4. Ban what needs nuance to use well. Wrap it and forbid the raw form.
5. Put boundaries in the structure and enforce them.
6. A check's error message names the root cause and the right fix.
7. Review evidence, not diffs.
8. Fix the inner loop before automating more of it.

How this fits the talk: verification is where the tokens should go, so the aim is not to verify less. Show where today's testing tokens are wasted (context a task did not use, work code could have done, runs that repeated a known result), and how your design turns that waste into more things verified.

## 5. Evidence (`team/usage.jsonl`, Dec 7 up to 19:59, verify each)

Cost figures are the `total_cost_usd` Studio logs. Grace is on subscriptions, so treat them as a measure of load, not a bill.

Totals for Dec 7: 636 logged calls, about 14.0M tokens written to cache, 37.4M read from cache, 1.94M output tokens (1.20M of them thinking), about $84 logged, 420 minutes of model time. The heaviest earlier day (Nov 26) logged about $11.

| Seat (kind `task`) | Calls | Succeeded | Logged cost | Typical successful call |
|---|---|---|---|---|
| seedance_engineer | 81 | 71 | about $42 | 87K written, 220K cache read, 13K out (8K thinking), 162 s |
| script_supervisor | 297 | 30 | about $17 | 84K written, 321K cache read, 13K out (9K thinking), 170 s |
| creative_director | 25 | 13 | about $9 | 86K written, 465K cache read, 10K out (5K thinking), 144 s |
| cinematographer | 3 | 3 | about $2 | 56K written, 51K out (36K thinking), 567 s |
| production_designer | 254 | 3 | about $2 | 48K written, 14K out (9K thinking), 202 s |

Other findings:

- **Room chat is not the problem.** Seat and chair turns were 130 calls for under $1. Tasks are almost all of it.
- **Thinking is about 60% of output.** 1.20M of 1.94M output tokens.
- **Every task rebuilds a large context.** About 85K tokens written fresh per task, then two to five times that re-read from cache, which suggests the seat is opening files with tools turn after turn (`task_max_turns: 40`).
- **About 500 calls failed.** 270 hit the session limit and retried a minute later. The 18:43 change ("session limit") addresses this. Those calls logged no tokens. Check that the 250 failures with an empty error are the same storm.
- **The smoke check sometimes loads a huge context.** Of nine `setup` calls on Dec 7, four wrote 630K to 810K tokens to return four output tokens (01:55, 03:53, 09:40, 14:25). The other five wrote about 7K. Together they logged about $11. `smoke_args` in `bin/room.py` asks for one word with no tools, so something in the launch environment differs.
- **Reviews fire automatically.** `auto_review_takes` in `bin/ui.py` gives every new beat take a Script supervisor review. `bin/autoedit.py` has its own `_auto_review`.
- **Every seat runs on Sonnet.** All 28 roster entries have `model: null`, and `team/settings.yaml` sets `task: sonnet`.

On the pipeline-chat side there is no log I could read, so this part is inference. `CHANGELOG.md` shows about 40 entries on Dec 7. Each change edits `docs/HISTORY.md` (272 KB) and `CHANGELOG.md` (255 KB), usually touches `bin/ui.py` (254 KB) or `bin/ui.html` (402 KB), and there are now 67 test suites.

More facts from the code:

- Ten files in `bin/` launch or call a model or provider (`room.py`, `stills_codex.py`, `demand_anthropic.py`, `images.py`, `videogen.py`, `audience.py`, `audience_jobs.py`, `demand_tiktok.py`, `demand_workspace.py`, `ui.py`). Only `room.py` logs usage.
- Tests already have a fake Claude (`tests/fixtures/fake_claude`, `LGC_CLAUDE`) and a live flag (`LGC_TESTS_LIVE`).
- There is no `AGENTS.md` or `CLAUDE.md` in `lolitagc/` or `pipeline/`.

## 6. Questions your proposal should answer

1. Of Dec 7's 121 successful tasks, how many were testing a Studio change and how many were real production work?
2. Where does a model call do work that code could do, and where is the model truly needed?
3. What makes each task so large (about 85K tokens written, then several times that re-read), and what should it be?
4. What differs between the four large smoke checks and the five small ones?
5. How many seedance_engineer tasks were rewrites of a prompt already written that day, and what would have caught the cause earlier?
6. On the coding side, which steps of a normal change make an agent read the large files in full?
7. How will Grace see usage while she works, before she hits the limit?

## 7. Logging note

This file was added from a Claude chat while the pipeline chat was active. It did not touch `docs/HISTORY.md` or `CHANGELOG.md`, and it is not committed. Add the row and commit it when you pick it up.
