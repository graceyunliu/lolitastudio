# Review of ux-spec.md v1 (Audience check)

🛠️ Lead engineer, 2026-11-30. Checked against code-facts.md and the context pack.

**Verdict:** buildable and the right size. Seven changes first; none moves it off the idea card.

## Changes I ask for

1. **Req 5, not testable as written.** Studio cannot stop a run on Apify's servers. The stop is Apify's own (`maxItems`, `maxTotalChargeUsd`), and which one binds here is unconfirmed. I ask for: Studio sends the approved amount as Apify's cap on every pull, logs the real charge, and shows any charge above the approval on the idea. Test: both caps are on the request; a fake overcharge is shown and counted.
2. **Req 11 and default 6, costlier than it looks.** Nothing in the pack gives a post's comment total before pulling, so a whole-post estimate cannot be exact. At the highest listed price the SIG-002 post (1,416 comments) costs about $7, over the $5 default budget. I ask for: when comments are not most liked first, the next reading takes what the credit left buys, says "up to" that amount, and keeps the caveat if the post was bigger.
3. **Req 13 and 14, no number to test.** My starting numbers: three separate people, and one of their comments among the pull's 20 most liked. Data analyst to confirm.
4. **Req 9 and 23, a missing state.** A good pull followed by a failed seat call has already spent. Add: "Comments are in. The reading did not finish." [Try the reading again], free.
5. **Req 18, test not repeatable.** Two model runs never group identically. Test instead: a theme citing a comment outside this pull's file is rejected.
6. **Req 19.** Rooms have pins, which reach every seat. Say "a Room pin", not "first card". How a pin displays is to verify in the first build.
7. **Req 21.** Its question is thrown away once the weekly read lands. Hold Phase 3 until Grace answers on the release record.

## Build notes (the designer's five)

1. A seat task with no Room is cheap; `stillscheck.py` is the pattern. The durable pull outside a project is the real cost: a new jobs file, a resume step, and Apify's asynchronous route so a restart never pays twice.
2. Dollar cap: yes, through Apify's two parameters, backed by the account limit Grace sets in Apify's console. Comment total before pulling: not known, see change 2.
3. Yes. In memory Studio keeps one comment per person, the most liked, then discards names. Every saved comment is then a separate commenter. Only a count of dropped repeats is saved.
4. Whether the release click records a date was not read. If it does not, Phase 3 adds one date field. Fixed card: see change 6.
5. The budget month is Apify's billing cycle, because the free credit resets on it. The Projects menu line is drawn from files. I will not build a notice system.

Also, req 3: only full video links pass, because opening a short share link would be Studio calling TikTok. Grace must supply the SIG-002 post link, which the old file lacks.

## What I could not check

I did not read the repo; code-facts.md is my only source. Unknown until a real run: price, pricing model, comment order, pull time, whether failed runs charge, where the run reports its cost. Not read: the release gate's storage, how pins display, whether `TOKENS` and `_task` accept a non-project key.
