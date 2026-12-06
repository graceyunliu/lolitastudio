# Audience check (demand mining): tech spec

🛠️ Lead engineer, 2026-11-30, New York, for the pipeline chat. Version 1.1, aligned with ux-spec.md v2 and alignment.md. "To verify" means to verify in the first build.

## 1. What exists today

- Ideas: `pipeline/ideas.yaml`, edited through `idea_edit`, drawn in `ui.html` near line 1446.
- HTTP: `curl` in a subprocess (`_curl`). Keys: `pipeline/.env` through `lgc.env()`.
- Paid actions: `estimate`, a confirm window, `spend_now` with a single-use token, all per project.
- Durable jobs are per project; `_task` threads die on restart.
- Precedent: `bin/stillscheck.py`, a seat task with no Room turn.

## 2. Data model

One new module, `bin/audience.py`, and one new folder, `pipeline/audience/`.

| File | Fields |
|---|---|
| `budget.yaml` | `monthly_budget_usd` (starts at 5.00) |
| `pulls.jsonl`, one line per try that reached Apify | `at`, `idea`, `post_url`, `run_id`, `cap`, `approved_usd`, `charged_usd`, `charge_source`, `returned`, `repeats_dropped`, `sorted`, `seconds`, `outcome`, `error_code` |
| `jobs.jsonl` | see section 5 |
| `readings/<idea>-<date>/comments.csv` | `n`, `text`, `likes` |
| `readings/<idea>-<date>/reading.yaml` | `idea`, `post_url`, `post_why`, `pulled_at`, `charged_usd`, `sorted`, `unsure`, `model`, `themes`, `caveats`, `existing`, `test` |

Each idea in `ideas.yaml` gains `post_url`, `post_why` and `check` (`state`, `reading`, `reason`, `cost`, `at`, `seen`).

**No commenter name or id is ever written to disk.** Apify's reply is parsed in memory and never saved raw. `uniqueId`, `uid`, `cid`, avatar links and timestamps are dropped. After the sort check and before the names go, comments are grouped by `uid` and only the most liked one per person is kept, so every saved row is a separate commenter. Every @handle inside comment text becomes "[someone]" before saving. The post link, which names the poster, is allowed.

## 3. The Apify call

**Asynchronous route**, because the sync call times out at 300 seconds without stopping the run and Studio restarts itself whenever code changes. With the run id on disk within seconds, a restart picks up the same run and never pays twice.

1. Start: `POST https://api.apify.com/v2/acts/clockworks~tiktok-comments-scraper/runs?maxItems=<cap>&maxTotalChargeUsd=<approved>`, header `Authorization: Bearer <APIFY_TOKEN>`, body `{"postURLs": ["<link>"], "commentsPerPost": <cap>, "maxRepliesPerComment": 0}`. Both cost guards go on every call because the scraper's pricing model is unconfirmed. To verify: that zero replies is accepted. Replies that arrive anyway are dropped.
2. Poll `GET /v2/actor-runs/<runId>` every 5 seconds (each curl `-m 30`) for at most 10 minutes, then read `GET /v2/datasets/<defaultDatasetId>/items`. Confirm all three paths in Apify's reference at build time.
3. Real charge: the run's own cost figure if it has one (to verify), otherwise the change in `current.monthlyUsageUsd` from `GET /v2/users/me/limits`.

The token is scrubbed from every error and log line.

**One retry**, only when curl could not connect, the run ends as failed, or zero comments come back. Its dollar cap is the approved amount minus what the first try charged. No retry for a private post, a refused key or a run past 10 minutes, which may still be spending.

**Errors to plain words.** Codes stay in `pulls.jsonl`.

- No token: Not set up.
- Short share link: refused before any call, with its own words from Wording.
- `POST_NOT_FOUND_OR_PRIVATE`: Private or gone.
- Any other `errorCode`: Failed, "TikTok would not show this post's comments".
- Nothing back after the retry, or past 10 minutes: Failed, "the comment service did not finish".
- Key refused: Failed, "Apify did not accept your key". Apify's limit reached: Out of credit. Statuses to verify.
- Reading failed after a good pull: Studio reruns it once itself, then shows "Comments are in. The reading did not finish. You will not be charged again." The retry button is free.

**Sort check**, on the raw pull before the one-per-person step: most liked first when at most 5 percent of comments have more likes than the one before and the pull's most liked comment is among the first 10 returned. Under 20 comments the order is unknown. On fail or unknown, themes are marked unsure. These are starting values; the first real pull checks them.

## 4. Budget and estimate

- `monthly_budget_usd` sits in `audience/budget.yaml`. The month is Apify's billing cycle, because the free credit resets on it. The limits call gives the reset date, which the screen shows instead of "this month".
- Credit left is the smaller of two numbers: the budget minus this cycle's charges in `pulls.jsonl`, and Apify's `limits.maxMonthlyUsageUsd` minus `current.monthlyUsageUsd`. The estimate also says which one is smaller: when it is Apify's own limit, raising the budget cannot help, so the screen says so and points Grace to Apify. If the limits call fails there is no estimate and no spend.
- Price per comment `p` is the last real charge divided by the comments it returned. Before any real run it is $0.005, the highest listed price.
- Cap rule. The cap is what credit left buys at `p`. The first run asks for 200, and later runs stay at 200 only while the last sort check passed. After a fail or an unknown the 200 limit is lifted and the cost reads "up to", never past the budget.
- The approved amount is cap times `p`, rounded up to the cent. It shows on the confirm window and goes in `maxTotalChargeUsd`. A charge above it is shown on the idea and counted against credit left.
- Refusal. When credit left buys fewer than 200 comments, Studio makes no call, marks the idea `waiting` until the reset date, and spends nothing more unless Grace raises the budget in its own confirm window.

Reused from the project flow: `TOKENS`, `_sig` and the confirm window. Not reused: the project cap and `takes.csv`. The token is keyed to the idea id; whether `TOKENS` accepts that is to verify.

## 5. The job

One durable job kind that belongs to no project. Its state is `pipeline/audience/jobs.jsonl`, one line per finished step: `approved` (cap, amount), `started` (run id, usage before), `pulled` (comments saved, charge logged), `read` (reading saved), then `done` or `failed` (reason).

It runs as a `_task` thread. On server start `audience.resume()` continues any job whose last step is not final: a `started` job polls the same run id, a `pulled` job reruns only the seat. One job runs at a time.

No global Jobs view: for one pull a week that would be bloat.

To verify: where video jobs resume, that `_task` runs without a project id, that `/api/fp` watches the new folder.

## 6. The reading

A Research strategist seat task with no Room, built like `stillscheck.py`: Grace's plan, keys stripped (to verify that `APIFY_TOKEN` is covered), read-only tools, the reading folder passed with `--add-dir`.

- Given: `comments.csv`, the "why" line, the seat card and a new method file, `team/audience-read-method.md`. Phase 1 passes nothing else, so the first readings, the SIG-002 run included, are blind.
- Returns, under `--json-schema`: `themes` (`name`, `ask`, `comments` and `quotes` as row numbers), `caveats` (two lines), `existing` (name, row numbers), and `test` (`theme`, `change`, `metric`, `bar`, `bar_reason`, `read_day`, `views_floor`) or null.
- Checked in code: every row number exists; a row sits in one theme only; a theme passes with at least 3 rows, which are separate commenters, one of them among the pull's 20 most liked. Studio takes counts, likes and quote text from the file, never from the reply. At most three passing themes show, ordered by commenters then likes. When the sort check failed or is unknown, they are saved with `unsure: true` and shown as unsure with the "a sample, not the most liked" caveat; a test may still point at one, marked unsure. If none passes, the state is No theme and any test is dropped. A test must point at a passing theme and have every part.
- Model: `settings.models.audience_read`, falling back to `models.task`. Each call is logged in `team/usage.jsonl` and the model name is saved in `reading.yaml`.

## 7. Endpoints and UI changes

Routes, all behind the Origin check. `idea_edit` `update` gains `post_url` and `post_why`; only full `tiktok.com/@name/video/<number>` links pass. New under `/api/audience/`: `key` (saves and checks it), `estimate`, `spend`, `reading`, `reread` (a failed reading again, free) and `budget` (raise, after its confirm).

In `ui.html`: one block on each idea card (the state's sentence and one action); the existing confirm window, cost first, then credit left; a result card opened from the idea (not a Room card, so `roomapply.py` is untouched); and the three notices as one line above Video ideas, drawn from files. It stays one line however many ideas have news: it names one idea and adds "and 1 more". A notice clears when she opens that idea, and a failed pull that cost money stays until she does, across restarts. Row numbers and the model name stay in the files and never reach the screen. Nothing is added to the header or the tab row.

## 8. Carrying the test into a project and closing it

All of this is Phase 2, shipped together, so no test can be approved without a way to get a result.

**Decide and carry.** The idea gains `test` (the section 6 fields plus `from_reading`) and `check.decision`. A test missing a part is not saved. `new_project` copies `test` and the idea id into `project.yaml` and writes one Room pin, so every seat sees what the project tests (how a pin displays to Grace is to verify). The project's card in the Projects menu shows one line read from that file, so Grace sees it. After that the project's copy counts. The same-link check compares the video number with `pulls.jsonl`. The seat now also gets the old signal files as background.

**Close.** The project's `test` gains `released` and `result` (`count`, `views`, `verdict`, `source`). The two-number question on the read day is built unless Grace has decided on the release record and weekly read before Phase 2 starts; then those write the same fields and the question is not built. Decided later, they replace it. To verify: whether the release gate already stores a date.

## 9. Setup

Grace creates the Apify account and sets its hard monthly limit in Apify's console as the backstop. In Studio, "How to set it up" opens one masked field that reuses the TikTok box's code to write `APIFY_TOKEN` into `.env`. No file name shows on screen. On save Studio checks the key with the limits call (a read of the account, to verify that it carries no charge) and says "Key saved and working" or why not. The key is never shown again, logged or pasted in chat, and seats cannot read `.env`.

## 10. Tests

`tests/test_audience.py`, on a throwaway pipeline copy with no `.env`. A fake Apify replaces the module's one HTTP function and `LGC_CLAUDE` points the seat at a stand-in, so nothing touches real files, Apify or Claude.

- Setup and link (reqs 2, 3): no key; good and bad fake keys give the right words on save; a short link gets its words; the key in no file or log.
- Money (4 to 7): the smaller number and the reset date; the Apify words when its limit is smaller; the cap rule; both guards sent; refusal without a call; an overcharge shown and counted.
- Pull (8 to 11): no second run after a restart; retry limits; failed pulls save nothing; in saved files "@" appears only in the post link; two comments by one person save as one; sorted, unsorted and 19-comment sets give passed, unsure, unsure.
- Reading (9, 12 to 14, 18): a card with no project; a 2-commenter theme does not show; No theme; outside row numbers rejected; a seat failing twice shows the "Comments are in" words and the retry costs nothing.
- Screen and Phase 2 (1, 15 to 23): each state matches Wording; header and tabs unchanged; two ideas with news give one line; a paid failure survives a restart; three results; no build has "Use this test" without a way to record a result.

## 11. Phases with acceptance

Order: behind auto-edit Phases 3 and 4, fight wiring and perf.

- **Phase 1, one real reading.** In: sections 2 to 7 with a read-only card. Out: the test buttons, carrying, the old signal files. Accepted when Grace pastes a post link, says yes once and gets a card; `pulls.jsonl` shows the real charge, order and seconds; no saved file holds a commenter name. The first real reading may be a TikTok clip from an AI-made series, read for whether commenters talk about the look or the story (Grace, Nov 30, 12:56). The comparison of a blind reading with the hand-coded themes runs on the SIG-002 post when Grace supplies its link (the old file has none); it is a trust check and not part of acceptance.
- **Phase 2, decide, carry and close together** (reqs 15 to 21). Accepted when a used test shows on the idea, in `project.yaml`, as a Room pin and on the project's card, and that test can get a result: through the two-number question, or through the release record and weekly read if Grace has decided on them before this phase starts.

Every change gets a HISTORY row and a CHANGELOG entry, and `docs/TECHNICAL.md` is updated with each phase.

## 12. Risks and open items

- TikTok's terms: Grace's decision, made.
- Price: unknown until the first run.
- Scraper breakage: Studio fails closed and says why. ScrapeCreators is the fallback seen in research, named here and not designed.
- Comment order and the evidence numbers: starting values with no data behind them. If unsorted, the SIG-002 post may not fit one month's credit.
- Seat quality: code checks counts, not judgement. The bar and views floor are guesses until Grace's own post numbers exist.
- The raw pull, names included, stays in Grace's Apify account until Apify removes it. Deleting it after each pull is to verify.
