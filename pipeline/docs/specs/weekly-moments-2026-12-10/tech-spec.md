# Weekly moments: technical spec

Dec 10, 2026 (v2). Owner: 🛠️ Lead engineer. Design and flow: [README.md](README.md). If the two disagree, README.md wins on what Grace sees; this file wins on how it is built.

## Pieces

| # | Piece | Where |
|---|---|---|
| 1 | Fetcher: gets new report.json artifacts from GitHub | `bin/moments_fetch.py` (new) |
| 2 | Moment store: merges weeks, counts support, holds decisions | `bin/moments.py` (new), data in `demand_research/moments/` (gitignored) |
| 3 | Matcher: decides if a new want is an old moment or an existing idea | inside `bin/moments.py`, one small Claude call per report |
| 4 | Weekly moments list in Demand Research, idea card states | `bin/demand.html`, `bin/ui.html` (Video ideas), routes in `bin/ui.py` |
| 5 | Make this: idea, project, build chain | `bin/moments_build.py` (new), reusing existing steps |
| 6 | Cleanup: quotes past 30 days | inside `bin/moments.py`, runs on every fetch |
| 7 | Workflow change | `.github/workflows/yt-topic-mining.yml`: stop uploading `raw.json` |

## 1. Fetcher

- Token: a read-only fine-grained GitHub token (Actions: read on `graceyunliu/lolitastudio`) in a masked Settings field, stored like the Apify key. The test button calls the list-artifacts endpoint and says "Token saved and working" or why not. No screen or log shows the token.
- When: on Studio start, then every 24 hours while running. Also on opening Demand Research if the last check is over 6 hours old.
- How: list artifacts named `topic-mining-*`, newest first, skip ids already in `demand_research/moments/fetched.json`, download the zip, read `report.json`, ignore anything else.
- Missing run: if no new artifact exists by Tuesday 12:00 New York for the week, set the page state "run didn't arrive" and keep checking. If the workflow run failed, use its conclusion in plain words.
- Never fails loudly: network or token errors go to the page state only.

## 2. Moment store

`demand_research/moments/moments.yaml`, one entry per moment, kept across weeks:

| Field | Meaning |
|---|---|
| `id` | `M001`… |
| `title`, `want`, `angle`, `lane`, `tag`, `tag_note`, `ai_note` | latest wording from the miner |
| `weeks[]` | per report: `run_date`, `support`, `samples[]` (text, likes, date, video, url), `fetched_at` |
| `support_total` | sum of `weeks[].support` |
| `state` | `building_up` (under bar), `shown`, `later`, `dismissed`, `picked`, `matched_idea` |
| `later_new_support` | true when support arrived after the Later; puts it back under New for one week |
| `dismiss_reason` | one of the four picks or empty |
| `idea_id` | the Video idea, once picked or matched |
| `decided_by`, `decided_at` | Grace in the UI, or which agent or script (house rule on approvals) |

Evidence bar: `support_total >= 3` AND at least one sample, across all weeks, is among the 20 most liked comments of its run. Use the miner's sample likes. Under the bar: state `building_up`, not shown.

`cant_make[]`, the funnel, cost and `videos[]` are kept per run in `demand_research/moments/runs/<run_date>.yaml` for How found.

## 3. Matcher

- One seat call per new report through the existing `claude -p` path (Grace's Claude plan, low effort, tiny prompt): given the new moments' `title` + `want`, the open moments' `title` + `want`, the dismissed ones, and Video ideas' `title` + `note`, return for each new moment: `same_as: M0xx | idea: V0x | dismissed: M0xx | new`.
- Studio checks each returned id exists. Unknown ids count as `new`.
- `same_as`: append a week to that moment. `idea`: append the week to a moment in state `matched_idea` and set `+N this week` on the idea. `dismissed`: append the week, stay hidden.
- Log the call in the run file. On a plan limit, retry after the reset (limit_retry); the new rows wait as unmatched until then.

## 4. UI

- Routes: `GET /api/moments?filter=new|later|making|dismissed|all&sort=people|trend` (page state + rows), `POST /api/moments/decide` `{id, decision: make|later|dismiss, reason?}`, `POST /api/moments/dig-deeper` `{id}` (creates a study with the brief prefilled; collection still needs its own approval), `GET /api/moments/how-found`.
- `demand.html`: a Weekly moments item in the left rail above Your studies; selecting it fills the main area with the list. Filter pills reuse the Video ideas pill style. Studies are unchanged.
- Top bar: the Demand Research link shows a count of undecided moments.
- Trend: people per week for the last up to 6 weeks, arrow up when the latest week is above the mean of the earlier ones, down when it is below half of it.
- The Make this button has no price on it. The build cap comes from `team/settings.yaml` `moments_build.max_usd` (default 3.00) and appears only when a build reaches it.
- Ideas: `ideas.yaml` gets `source: weekly_moments`, `moment_id`, and `support_note` ("+6 this week"). The Video ideas card renders the source chip and the build row.

## 5. Make this

`moments_build.py` drives the existing pipeline. It adds no new production step, schema or approval path.

1. `idea_edit` op add with title, note (want + angle), `source: weekly_moments`, `moment_id`. Idempotent on `moment_id`.
2. `new_project` with the idea id. Folder name from the title (pinyin or English slug), format from the lane, length from the angle, aspect 9:16, budget = `moments_build.max_usd`. Each guess becomes a Room card ("Studio guessed").
3. Set story mode to `suggest` and run `capability_runner.run_preproduction(project, "develop_source")`.
4. From then on, watch the project's preproduction state (`p.next`, each stage's task status):
   - task `needs_approval`, or a choice the page asks for (setting): do nothing. The idea card shows "Waiting for you: <step>" and links to the existing Review. Grace approves there, as today.
   - stage approved and `p.next` set: start `p.next` with the same call the Assign button makes.
   - task `failed`: retry once with the same call as Try again; on a second failure stop with its plain reason.
   - `p.complete`: build the stills job for every still in the plan (`stills_job` with all keys) and start it the way "Make stills with ChatGPT" does; the stills check and auto-fix run as they already do after stills arrive.
5. Write the build state to the idea after each change; notify on "waiting for you", "ready", "stopped".

Rules:
- The build never approves anything. Every approval is Grace's, recorded as today.
- Setting: prefill the select from the lane, but if the page asks, it waits for Grace like any other choice.
- One build at a time; a second Make this queues with "Waiting for the build before it".
- Plan limit: use the `limit_retry` pause from AGE-443. Pause with the reset time, resume after it, never repeat a finished step.
- Studio restart: on start, `moments_build` rereads every idea with an unfinished build and continues from the project's actual state. It keeps no separate copy of progress.
- Image spend across the build never passes `moments_build.max_usd`. Stills through ChatGPT are free; the cap mainly limits auto-fix. At the cap: stop, keep everything, "cap reached".
- No clip, no video model call, nothing posted.

## 6. Cleanup

On every fetch: for each `weeks[]` entry with `fetched_at` over 30 days ago, delete `samples[].text` and keep likes, date, url. Delete runs' `videos[]` comment counts older than 30 days too. Also delete downloaded zips right after reading them. Ideas created from a moment copy the want and angle only, never comment text, so nothing in `ideas.yaml` needs cleanup.

## 7. Workflow

In `yt-topic-mining.yml`, upload only `topic-mining-out/report.json` (drop `raw.json` from the artifact). Update the README to match.

## Tests (fixtures only; never the real GitHub or Claude)

| Test | Pass |
|---|---|
| Fetch with a fake artifact list and zip | New report read once; same artifact not read twice |
| Bad and good fake tokens | Right words; token never in output or logs |
| No artifact by Tuesday noon | Strip state "run didn't arrive" |
| Two weeks of the same want, support 2 then 2 | Hidden in week 1, shown in week 2 with "Seen 2 weeks" |
| Want matching an existing idea | No card; idea shows "+N this week" |
| Matcher returns an unknown id | Treated as new |
| Later, then new support next week | Back under New for that week; without new support it stays under Later |
| Not for me with a reason, then a matching want next week | Hidden; reason counted in How found |
| Make this, stand-in seats | Idea and project made; develop_source runs in suggest mode; build waits at its review |
| Grace approves a stage | Next stage starts with no click; build waits at its review |
| Every review in the pipeline | Build waits at each one; nothing is approved by the build (approval log shows only Grace) |
| Plan limit during a stage | Paused with reset time; resumes after; no stage run twice |
| Studio restarted mid-build | Continues from the project's state |
| plan_shots approved | Stills job for all stills starts; stills check and auto-fix follow |
| A stage failing twice | Stopped with its reason; Try again resumes there |
| Dig deeper | New study with the brief filled; no collection without approval |
| Build spend reaches the cap | Stops, keeps stills, "cap reached" |
| Quotes older than 30 days | Text gone, counts and links kept |
| Decisions | Every decision records who made it |

## Logging

Every change gets a HISTORY.md row and a CHANGELOG.md entry with the reason (house rule).

## Open for Grace

- Build cap per moment: $3.00 proposed (story options cost little; nearly all of it is stills).
