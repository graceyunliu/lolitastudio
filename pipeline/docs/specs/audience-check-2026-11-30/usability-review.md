# Usability review: where demand mining lives in Studio

UX researcher seat, Nov 30, 2026.

## 1. Verdict

Demand mining belongs on the idea, in Projects > Video ideas, not in a tenth project tab.
It happens before a project exists, so no tab, Room or Jobs list can hold it today.
Build it from parts Grace already knows (cost-first confirm, result card, one-click apply) while Shots and Cut settle.

## 2. Where it sits on the process diagram

The diagram starts at gate 1 (intent). Mining sits before it, in space the diagram does not draw.

| Step | Grace does | Studio does on its own | Grace decides |
|---|---|---|---|
| 1. She notices a post while browsing | Pastes the link onto an idea | Checks old signal notes for that post | Nothing |
| 2. The idea is about to enter production | Asks for the mine | Estimates cost, shows credit left this month | Yes or no to the spend |
| 3. The pull runs | Nothing | Fetches, retries once, saves nothing if empty | Nothing |
| 4. The reading | Reads one card | A seat groups themes, counts repeats and likes, proposes one test with a metric | Accept, edit or drop the test |
| 5. A project starts | Clicks "Start a project" | Carries the test into the project | Gate 1, as today |

Gate touched: it feeds gate 1, and its test is answered at gate 9 (learn). The diagram is missing a box before gate 1 (idea, signal, test) and an arrow from learn back to that test. Without the arrow the test is a record-only field, which Grace's rules forbid.

One clarification, not a disagreement: the reading must finish before "Start a project", because the test picks what the project changes. I disagree with no room decision.

## 3. Findings, ranked by impact

| # | Where | Finding | Evidence from the pack |
|---|---|---|---|
| 1 | Idea vs project | Mining happens before a project exists, yet tabs, Room, Jobs and the budget cap all live inside one. A mine has no progress view and no seat chat, and its monthly budget is a second money idea beside the project cap. | "No Room outside a project"; budget cap per project; ideas live in `ideas.yaml` |
| 2 | Tabs | A tenth tab sits at the wrong level, grows a structure the Nov 26 review said to shrink, and would be empty most days. | 9 tabs, much unused; about one mine a week |
| 3 | Shots, Cut | Grace is still learning two changed surfaces, and Cut is half built. She can absorb close to no new surface now. | Six Shots changes Nov 26 to 28; Cut Phases 3 and 4 in backlog; her own words |
| 4 | Project start | The project has no slot for the test, and learn has never closed. A test attached at start goes nowhere. | `seed` field only; no post log; SIG-002's test has no result |
| 5 | Idea states | Seven states can confuse her: no key yet, running (up to 300 seconds), ready, failed after one retry, post private or gone, out of credit until next month, already mined. Each needs one plain sentence and one next action. | Guards in section 3; sync limit; only Grace sets the key |
| 6 | Alerts | A weekly action should speak twice at most: the reading is ready, or it failed and why. No progress pings, nothing added to the header. | Alerts must be spec'd; header rule |
| 7 | Browsing | The noticing happens outside Studio. If saving a link takes effort, signals stop again. | Nothing collected for three weeks |

## 4. What she sees, decides, and never sees

See: the post she picked; cost in dollars and credit left, before any spend; one card with at most three themes, each with a couple of real comments and their likes; one proposed test with one metric.

Decide: which post; yes to the spend; accept, edit or drop the test; whether to raise the monthly budget.

Never see: ids, JSON, error codes, raw comment dumps, comment caps, prices per thousand (the pack found three), usernames, the Apify key.

## 5. Open questions for Grace

1. Can a project start without a mine? Default: yes. None of her 7 ideas names a signal, so blocking would freeze them all.
2. Is she on her phone or her Mac when she notices a post? Default: Mac. She pastes the link later.
3. How much of the comments does she want to read? Default: three themes, two quotes each, the rest behind one click.

## 6. What I could not check

I have not seen Studio's screens tonight. I worked from the pack, and the diagram was described, not shown. No real pull has run, so the wait, the true cost and the comment order are unknown. Nothing here has been tested with a mock.
