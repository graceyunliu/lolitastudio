# Alignment record: Audience check (Nov 30, 2026)

Kept by the chair. What the Product designer, UX researcher, Growth, Data analyst and Lead engineer have agreed after the engineer's review (review-of-ux-spec.md) and the UX researcher's review of the tech spec (review-of-tech-spec.md). Both docs must match this list.

| # | Agreed | From |
|---|---|---|
| A1 | Req 5: Studio cannot stop a run on Apify's servers. Studio sends the approved amount as Apify's cap on every pull, logs the real charge, and shows and counts any charge above the approval on the idea. | Engineer change 1, UX agrees |
| A2 | Req 11 and default 6: a post's comment total is not known before pulling, so there is no whole-post estimate. When comments are not most liked first, the next reading takes what the credit left buys, says "up to" that amount, and keeps the caveat. Studio never spends past the monthly budget to finish a post. | Engineer change 2, UX agrees |
| A3 | Evidence numbers (starting values, no data behind them yet): the pull keeps one comment per person, the most liked, before names are discarded; a theme passes with at least 3 separate commenters, one of them among the pull's 20 most liked; at most three passing themes show, ordered by commenters then likes. | Engineer change 3, Data analyst confirms |
| A4 | Sort check, run on the raw pull before the one-per-person step: most liked first when at most 5 percent of comments have more likes than the one before AND the pull's most liked comment is among the first 10 returned. Under 20 comments the order is unknown. When the check fails or is unknown, themes show as unsure, with the "a sample, not the most liked" caveat, instead of passed. | Data analyst |
| A5 | New state after a paid pull whose reading fails: Studio retries the reading once itself, then shows "Comments are in. The reading did not finish. You will not be charged again." with [Try the reading again], free. | Engineer change 4, UX addition |
| A6 | Req 18's test becomes: a theme citing a comment outside this pull's file is rejected. | Engineer change 5, UX agrees |
| A7 | Req 19: the test reaches the project as a Room pin (so every seat sees it) plus one line on the project's card in the Projects menu (so Grace sees it). How a pin displays to Grace is to verify in the first build. | Engineer change 6, UX check |
| A8 | Closing the test: no test can be approved without a way to get a result. The two-number question on the read day (req 21) ships in the same phase as "Use this test" and carrying the test into a project. If Grace decides on the release record and weekly read before that phase starts, those fill the result instead and the question is not built. Phases become: Phase 1 one real reading; Phase 2 decide, carry and close. | UX, Growth; consistent with tech spec section 11; replaces engineer change 7 |
| A9 | Handles inside comment text: every @handle in a comment is replaced with "[someone]" before saving. The test searches saved files for "@". The post link, which names the poster, is allowed. | UX, chair |
| A10 | Links: only full video links (tiktok.com/@name/video/number) pass. A short share link is refused with: "This is a short share link. Open the post in your Mac browser and copy the address." | Engineer, UX |
| A11 | Key field: one masked field in Studio, no file name on screen. On save Studio checks the key with a free call and says "Key saved and working" or why not. | UX |
| A12 | Words about money: show the date the credit resets instead of "this month". When Apify's own limit is the smaller number, "Raise the budget" cannot help; say so and point Grace to Apify. Row numbers and the model name never show on screen. | UX |
| A13 | The notice above Video ideas is one line however many ideas have news, and names the idea. A failed pull that cost money stays until she opens it. No notice system is built. | UX, engineer |
| A14 | Apify paths for the asynchronous route (from Apify's API docs, confirm in the reference at build time): start `POST /v2/acts/clockworks~tiktok-comments-scraper/runs`, poll `GET /v2/actor-runs/<runId>`, items `GET /v2/datasets/<defaultDatasetId>/items`. Query parameters `maxItems` and `maxTotalChargeUsd` are confirmed in the docs. | Chair |

## Still needs Grace

1. The release record and weekly read of her own post numbers: yes or no. Default if unanswered when Phase 2 starts: build the two-number question on the read day.
2. The SIG-002 post link, for the trust check against the hand-coded themes (the old signal file never saved it). Since Nov 30, 12:56 it no longer holds up the first reading, which may be a clip from an AI-made series.
3. Paying Apify beyond the free $5 a month if comments come back unsorted. Default: no; read what the credit buys and keep the caveat.
4. A project can start without an audience check. Default: yes, with one nudge.
