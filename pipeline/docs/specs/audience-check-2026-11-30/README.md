# Audience check (demand mining): handoff to the pipeline chat (Nov 30, 2026)

From the digital arts chat. Grace, 04:50: "ok let's setup their api to hook into studio. we will need to handoff a tech spec in the studio team chat for engineer to pickup the work after its current backlog." She asked for a usability review by the Product designer and UX researcher (with Growth), functional requirements, a tech spec by the Lead engineer, and an alignment pass before the handoff. All of that is in this folder. Nothing in `bin/` was touched and nothing was built.

**What it is.** Before Grace starts a video, Studio pulls the comments of one TikTok post (someone else's) through Apify, the Research strategist reads them into at most three themes, and the idea leaves with one test that later gets a result. On screen it is "Audience check"; the team calls it a mine. It lives on the idea card in Projects > Video ideas. No new tab, page or header item.

**Greenlit.** Grace, Nov 30, 08:27: "I want you to go ahead to build the audience check." At 08:40 she confirmed it is built in the pipeline chat, not in the digital arts chat. She has moved her own focus to the front end of the process (选题, market, testing), so ask her where this sits against auto-edit Phases 3 and 4, fight wiring and perf before starting. Two phases, each shipped alone.

## Read in this order

1. `ux-spec.md` (v2): goal, principles, the process, rules, requirements 1 to 23 with a test each, the exact words for every state, defaults, non-goals, what still needs Grace.
2. `tech-spec.md` (v1.1): data model, the Apify call, budget and estimate, the durable job, the reading, routes and screen changes, carrying and closing the test, setup, tests, phases with acceptance, risks.
3. `alignment.md`: the fourteen points the seats agreed (A1 to A14). Both docs match it. If the docs and this list ever disagree, the list wins.

Background, if you want the reasoning:
- `usability-review.md` (UX researcher): the review against the production process diagram.
- `placement-options.md` (Product designer): the options weighed and why the idea card won.
- `growth-input.md` (Growth): what a reading must deliver to be worth the credit.
- `review-of-ux-spec.md` (Lead engineer on requirements v1) and `review-of-tech-spec.md` (UX researcher on the tech spec).

## Before Phase 1 can be accepted, Grace has to

1. Create the Apify account and set its hard monthly limit in Apify's console.
2. Paste the key into Studio's masked field once it exists (never in chat).
3. For the trust check only: give the link to the SIG-002 post ("pov: you and your bestie reincarnated into a historical manhwa..."), so the Research strategist can compare a reading with the themes coded by hand. The old signal file never saved it. The first real reading does not wait for it: it may be a TikTok clip from an AI-made series (Grace, Nov 30, 12:56).

## Open decisions (defaults are in ux-spec.md, "Needs Grace")

1. The release record and weekly read of her own post numbers: yes or no. If unanswered when Phase 2 starts, the two-number question on the read day is built.
2. Paying Apify beyond the free $5 a month if comments come back unsorted. Default: no.
3. Starting a project without an audience check. Default: yes, with one nudge.

## Facts checked on the web on Nov 30, and what is still unknown

- Scraper: TikTok Comments Scraper by Clockworks on Apify (the listing says "Maintained by Apify").
- Checked in Apify's API docs: the run endpoints, the `Authorization: Bearer` header, the 300 second limit on the synchronous call, the query parameters `maxItems` and `maxTotalChargeUsd`, and `GET /v2/users/me/limits`.
- Unknown until the first real run: the true price per comment on the free plan (the listing gives two different figures), whether a failed run is charged, how long a 200-comment pull takes, the order comments come back in, and where the run reports its cost.
- TikTok's terms bar automated extraction without its approval. Grace decided on Nov 30 to go ahead with a hosted service; her TikTok account is not involved in the pull.

## Rules that apply to the build

Every change gets a row at the top of `docs/HISTORY.md` and an entry at the top of `CHANGELOG.md`, with the reason. Tests never touch a real project file, Apify or Claude. `docs/TECHNICAL.md` is updated with each phase.
