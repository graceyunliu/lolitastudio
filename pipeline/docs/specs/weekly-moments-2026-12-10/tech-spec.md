# Weekly moments: technical spec

Dec 10, 2026. Owner: 🛠️ Lead engineer. Design and flow: [README.md](README.md). If the two disagree, README.md wins on what Grace sees; this file wins on how it is built.

## Pieces

| # | Piece | Where |
|---|---|---|
| 1 | Fetcher: gets new report.json artifacts from GitHub | `bin/moments_fetch.py` (new) |
| 2 | Moment store: merges weeks, counts support, holds decisions | `bin/moments.py` (new), data in `demand_research/moments/` (gitignored) |
| 3 | Matcher: decides if a new want is an old moment or an existing idea | inside `bin/moments.py`, one small Claude call per report |
| 4 | Strip and card UI | `bin/demand.html`, routes in `bin/ui.py` |
| 5 | Make this: idea, project, build chain | `bin/moments_build.py` (new), reusing existing steps |
| 6 | Cleanup: quotes past 30 days | inside `bin/moments.py`, runs on every fetch |
| 7 | Workflow change | `.github/workflows/yt-topic-mining.yml`: stop uploading `raw.json` |

## 1. Fetcher

- Token: a read-only fine-grained GitHub token (Actions: read on `graceyunliu/lolitastudio`) in a masked Settings field, stored like the Apify key. The test button calls the list-artifacts endpoint and says "Token saved and working" or why not. No screen or log shows the token.
- When: on Studio start, then every 24 hours while running. Also on opening Demand Research if the last check is over 6 hours old.
- How: list artifacts named `topic-mining-*`, newest first, skip ids already in `demand_research/moments/fetched.json`, download the zip, read `report.json`, ignore anything else.
- Missing run: if no new artifact exists by Tuesday 12:00 New York for the week, set strip state "run didn't arrive" and keep checking. If the workflow run failed, use its conclusion in plain words.
- Never fails loudly: network or token errors go to the strip state only.

## 2. Moment store

`demand_research/moments/moments.yaml`, one entry per moment, kept across weeks:

| Field | Meaning |
|---|---|
| `id` | `M001`… |
| `title`, `want`, `angle`, `lane`, `tag`, `tag_note`, `ai_note` | latest wording from the miner |
| `weeks[]` | per report: `run_date`, `support`, `samples[]` (text, likes, date, video, url), `fetched_at` |
| `support_total` | sum of `weeks[].support` |
| `state` | `building_up` (under bar), `shown`, `later`, `dismissed`, `picked`, `matched_idea` |
| `later_count` | after 3, the moment stops returning to the strip |
| `dismiss_reason` | one of the four picks or empty |
| `idea_id` | the Video idea, once picked or matched |
| `decided_by`, `decided_at` | Grace in the UI, or which agent or script (house rule on approvals) |

Evidence bar: `support_total >= 3` AND at least one sample, across all weeks, is among the 20 most liked comments of its run. Use the miner's sample likes. Under the bar: state `building_up`, not shown.

`cant_make[]`, the funnel, cost and `videos[]` are kept per run in `demand_research/moments/runs/<run_date>.yaml` for How found.

## 3. Matcher

- One Claude call per new report (Haiku, low effort, tiny prompt): given the new moments' `title` + `want`, the open moments' `title` + `want`, the dismissed ones, and Video ideas' `title` + `note`, return for each new moment: `same_as: M0xx | idea: V0x | dismissed: M0xx | new`.
- Studio checks each returned id exists. Unknown ids count as `new`.
- `same_as`: append a week to that moment. `idea`: append the week to a moment in state `matched_idea` and set `+N this week` on the idea. `dismissed`: append the week, stay hidden.
- Log the call's cost in the run file. Budget: under $0.05 a week.

## 4. UI

- Routes: `GET /api/moments` (strip state + shown cards), `POST /api/moments/decide` `{id, decision: make|later|dismiss, reason?}`, `GET /api/moments/how-found`.
- The strip renders above Your studies in `demand.html`. It reuses the existing card and notice styles.
- The one-line notice above Projects reuses the existing notice line (one line however many things have news).
- Make this button shows the build cap from `team/settings.yaml` `moments_build.max_usd` (default 3.00, Grace to confirm).
- Ideas: `ideas.yaml` gets `source: weekly_moments`, `moment_id`, and `support_note` ("+6 this week"). The Video ideas card renders the source chip and the build row.

## 5. Make this

`moments_build.py` runs as a background job with the existing capped-job pattern:

1. `idea_edit` op add with title, note (want + angle), `source: weekly_moments`, `moment_id`. Idempotent on `moment_id`.
2. Start a project from the idea the way Start as project does.
3. Story brief: Showrunner with the want, angle and lane as the idea text. Existing story check.
4. Beats: existing beats request and plan checks.
5. Stills: existing stills job, stills check, auto-fix inside its own `max_usd`.
6. Write build state to the idea after each step; stop and notify on "ready", "stopped" or "cap reached".

Rules:
- One build at a time; a second Make this queues with "Waiting for the build before it".
- Every guess a seat makes where it would normally ask Grace is saved on the project as `studio_guessed: [{field, value, step}]` and shown on review.
- A step that fails twice stops the build with a plain reason. Try again resumes at that step.
- The total spend across steps never passes `moments_build.max_usd`. At the cap: stop, keep everything made, state "cap reached".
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
| Later 3 times | Not shown in week 4 |
| Not for me with a reason, then a matching want next week | Hidden; reason counted in How found |
| Make this, stand-in seats and stills | Idea, project, brief, beats, stills in order; idea row ends "Stills ready to look at" |
| Make this with a step failing twice | Stopped at that step; Try again resumes there |
| Build spend reaches the cap | Stops, keeps stills, "cap reached" |
| Quotes older than 30 days | Text gone, counts and links kept |
| Decisions | Every decision records who made it |

## Logging

Every change gets a HISTORY.md row and a CHANGELOG.md entry with the reason (house rule).

## Open for Grace

- Build cap per moment: $3.00 proposed.
- Whether a picked moment's project starts in Grace's default style for its lane, or asks the Creative director to choose.
