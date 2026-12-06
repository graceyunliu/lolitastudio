# Audience check (demand mining): functional requirements

Owners: 🖌️ Product designer with 🗺️ UX researcher and 📈 Growth. 🛠️ Lead engineer owns tech-spec.md.
Version 2, 2026-11-30, New York. Aligned with tech-spec.md and alignment.md.
Reviewed by 🛠️ Lead engineer, 🗺️ UX researcher, 📊 Data analyst.

On screen this is "Audience check" and "Read a post's comments". The team's word for it is a mine.

## Goal

Before starting a video, Grace reads what one TikTok post's audience asked for, on the idea itself, and leaves with one test that later gets a result.

## Principles

1. One home: the idea card in Projects > Video ideas. No tab, page or header item.
2. Grace decides twice: the spend, and the test. The rest runs on its own.
3. A reading counts only if it ends in one test that gets a result.
4. Nothing spends without her yes, cost first.
5. Plain words. No ids, file names, paths, JSON, error codes, row numbers, model names, comment caps or prices per thousand.

## The process

| Step | Who | What happens |
|---|---|---|
| 1. Save | Grace | Pastes a full post link and one line on why. Free. |
| 2. Ask | Grace | Clicks "Read a post's comments". |
| 3. Check | Studio | Finds earlier readings and credit left. |
| 4. Confirm | Grace | Says yes or no to the cost. |
| 5. Pull | Studio | Fetches in the background, retries once, checks comment order. |
| 6. Read | Research strategist | Groups themes, counts commenters and likes, proposes one test. |
| 7. Decide | Grace | Uses, changes or drops the test. |
| 8. Start | Studio | Carries the test into the new project. |
| 9. Close | Grace, Studio | On the read day Grace gives two numbers and Studio gives the result, unless the release record and weekly read fill it. |

## Rules

- Evidence rule: a theme passes with at least 3 separate commenters, one among the pull's 20 most liked.
- Earlier readings and old notes are background, never new evidence.
- The monthly budget is separate from any project's cap. Studio never spends past it to finish a post.
- No test is approved without a way to get a result.
- Changes are logged with reasons. Tests never touch real files or the real service.

## Requirements

| # | Requirement | Test | Priority | Phase |
|---|---|---|---|---|
| 1 | One block on each idea card, one confirm window, one result card. | Header, tab row and Projects shelves are unchanged. | Must | 1 |
| 2 | With no Apify key the block shows "not set up" and no spend button. One masked field tests the key with a free call and says "Key saved and working" or why not. | Good and bad fake keys give the right words. No screen or log shows a key or file name. | Must | 1 |
| 3 | One post link and one "why this post" line can be pasted on any idea. Only full video links pass. A short share link gets its own words. | Full link saves. Short link shows its words. Others are refused. | Must | 1 |
| 4 | One monthly budget in dollars. Before any spend Studio shows credit left and its reset date: the smaller of Studio's budget left and Apify's limit left. | The window shows the smaller number and the date. No project cap moves. | Must | 1 |
| 5 | The confirm window shows cost first. Studio sends the approved amount as Apify's cap on every pull, logs the real charge, and shows and counts any charge above it on the idea. | Both caps are on the request. A fake overcharge shows on the idea and comes off credit left. | Must | 1 |
| 6 | When credit cannot cover a reading, Studio refuses, spends nothing and marks the idea waiting until the reset date. Only Grace's confirmed "Raise the budget" lifts it. If Apify's limit is the smaller number, Studio says so and points her to Apify. | At zero credit no call is made. With Apify's limit smaller, the Apify words show. | Must | 1 |
| 7 | The first reading asks for 200 comments at the highest listed price. Later caps and estimates use the last real charge and credit left. | The next cap matches the tech spec's rule. No cap shows on screen. | Must | 1 |
| 8 | The pull runs in the background, survives a restart without paying twice, and retries once. | Restart mid-pull: no second run starts. | Must | 1 |
| 9 | An empty, failed or private-post pull saves no reading. The idea shows why, and any cost. If the reading fails after a good pull, Studio retries once, then offers a free retry. | Fake each: nothing is saved. A seat failing twice shows the words. Retrying costs nothing. | Must | 1 |
| 10 | Studio saves comment text, likes, the post link, date and real charge. It keeps one comment per person, the most liked, then discards names. Every @handle becomes "[someone]". No replies. | In saved files "@" appears only in the post link. Two comments by one person save as one. | Must | 1 |
| 11 | Order check on every raw pull: most liked first when at most 5 percent of comments have more likes than the one before and the most liked is among the first 10. Under 20 comments, unknown. On fail or unknown, themes show as unsure with the caveat, and the next reading takes what credit left buys, cost shown as "up to". | Sorted, unsorted and 19-comment fakes give passed, unsure, unsure. The next estimate says "up to" and stays inside credit left. | Must | 1 |
| 12 | A good pull starts a Research strategist seat task, with no Room, that returns the result card. | An idea with no project gets a card. | Must | 1 |
| 13 | The card has the post link and why; up to three passing themes, ordered by commenters then likes, each with commenters, likes and two or three quotes; two caveat lines; one proposed test; the full comment list, closed. Existing supply shows only when commenters name it. | Every part shows. Card counts equal the saved comments. | Must | 1 |
| 14 | The card never shows usernames, poll votes, raw totals as evidence, percentages, sentiment, failing themes, row numbers, the model name or a second test. If none passes, it says so and proposes no test. | A 2-commenter theme does not show. None passing gives the "no theme" card. | Must | 1 |
| 15 | "Use this test" makes it the idea's one live test. "Change the test" lets her edit first. "Not convincing" keeps the reading, no test. A later test replaces it after one question. | The idea's two lines appear only after the first two buttons. | Must | 2 |
| 16 | A test has the one change, the metric, the bar, the read day and a views floor. The seat gives its reason for the bar. | A test missing a part cannot be saved. | Must | 2 |
| 17 | Before spending, Studio checks its own readings for the same link. Same idea: reopen free. Another idea: greyed, dated background, or read again. | No confirm window until "Read it again". | Must | 2 |
| 18 | The hand-written signal files are not imported or matched. The seat may read them as background. | A theme citing a comment outside this pull is rejected. | Should | 2 |
| 19 | At "Start a project" the live test becomes a Room pin, for every seat, plus one line on the project's card in the Projects menu, for Grace. Pin display to her is checked in the first build. | Both exist after starting. | Must | 2 |
| 20 | "Start a project" with no live test asks once and never blocks. It says if a reading is running or waiting. | "Start without" creates the project. | Must | 2 |
| 21 | On the read day Studio asks for the count and views, then states pass, fail, or no read under the views floor. Ships with 15 and 19. | All three results show. No build has "Use this test" without a way to record a result. | Must | 2 |
| 22 | Studio speaks three times only: reading ready, pull failed and why, read day arrived. Each shows on its card and in one line above Video ideas that names the idea, one line however many have news. A paid failure stays until she opens it. | Two ideas with news give one line. A paid failure survives a restart. | Must | 1, 2 |
| 23 | Every state shows its words from Wording and one next action. | Each forced state matches Wording. | Must | 1, 2 |

**Phases.** Phase 1 is one real reading (1 to 14), the card's test read-only. Its first real reading may be a TikTok clip from an AI-made series, with a "why" line asking whether commenters talk about the look or the story (Grace, Nov 30, 12:56). The SIG-002 post is read later, without the old files, to compare with the hand-coded themes, once Grace has its link. That comparison is a trust check and does not hold up Phase 1. Phase 2 is decide, carry and close together (15 to 21).

**What waits.** The release record and weekly read. Decided before Phase 2 starts, they fill the result and the two-number question is not built. Decided later, they replace it.

## Wording

Dollar amounts are examples. No file name or path shows anywhere.

| State | Words | Next action |
|---|---|---|
| Not set up | "Audience check is not set up. It needs your Apify key." | [How to set it up] |
| Key checked | "Key saved and working." Or "Apify did not accept your key." | [Paste it again] if refused |
| Nothing yet | "Audience check: none yet." | [Add a post link], then [Read a post's comments] |
| Short link | "This is a short share link. Open the post in your Mac browser and copy the address." | [Paste the full link] |
| Confirm | "Read this post's comments? Costs up to $1.00. $5.00 left until [date]." | [Cancel] [Yes, spend $1.00] |
| Running | "Reading this post's comments. You can leave this page." | None |
| Ready | "The reading is ready." | [Open the reading] |
| Themes unsure | "Unsure. These comments are a sample, not the most liked." | None |
| No theme | "No request was repeated enough to trust. No test proposed." | [Try another post] |
| Reading did not finish | "Comments are in. The reading did not finish. You will not be charged again." | [Try the reading again] |
| Failed | "Could not read this post: [reason]. Nothing was saved." | [Try again] |
| Private or gone | "This post is private or was removed. Nothing was saved." | [Try another post] |
| Cost more | "This cost $1.20, more than the $1.00 you approved. It counts against your credit." | [Open the reading] |
| Out of credit | "Your credit is used up. This idea waits until [date]." | [Raise the budget] |
| Apify's limit is smaller | "Apify's own limit is lower than your budget here. Raise it in your Apify account." | [Check again] |
| Already read, or an earlier reading | "This post was read on [date]. Background only, not new evidence." | [Use the earlier reading] [Read it again] |
| Test live | "Audience asked for: [theme]. Testing: [the one change]." | [Start a project] |
| Start, no check | "This idea has no audience check." | [Read a post's comments first] [Start without] |
| Read day | "Day 7 for [title]. How many comments [metric], and how many views?" | [Save the result] |
| Result | "Pass: the bar was met." "Fail: the bar was missed." "No read: too few views to judge." | None |
| Above Video ideas | "[idea]: the reading is ready." With more news: "and 1 more." | Opens the idea |

## Defaults for open questions

Grace can change each one.

1. The monthly budget starts at $5, the free plan's credit.
2. The budget month follows Apify's billing cycle, when the free credit resets.
3. The evidence and order-check numbers are starting values.
4. The read day is day 7 after release. The seat proposes the bar and views floor.
5. An unsure theme may still carry the proposed test, marked unsure.

## Non-goals

- No dashboards, charts, sentiment or comment viewer as a main screen.
- No scheduled, bulk or watchlist mining, other platforms, phone capture, Room outside projects or notice system.

## How we know it works

- The first real reading gives a card Grace can act on, and the real charge and comment order are known. When the SIG-002 post is read, it holds up against the hand-coded themes.
- Every reading ends in a decision, and every live test gets a result.

## Needs Grace

1. The release record and weekly read: yes or no. Default if unanswered when Phase 2 starts: the two-number question.
2. The SIG-002 post link, for the trust check against the hand-coded themes. The old file never saved it. It no longer holds up the first reading.
3. Paying Apify beyond the free $5 a month if comments come back unsorted. Default: no.
4. Starting a project without an audience check. Default: yes, with one nudge.
