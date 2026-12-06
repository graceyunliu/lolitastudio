# Demand Research · technical specification

Status: [In Progress in Linear](https://linear.app/agentjuanjuan/issue/AGE-382/build-a-standalone-demand-research-workspace-in-studio). The operational Studio workspace is installed. The complete two-platform flow passed with stubbed providers. A qualifying live comment pull and a paid Instagram run still need verification. See the [workspace design](README.md) and [Studio decisions](../../DECISIONS.md).

## 1. Scope and entry points

- **Projects** includes Video Ideas and the production shelves. **Demand Research** is an app-wide destination and works with no active project. A study can start from freeform text or take an optional idea link. Idea cards can link to saved reports. Opening research, starting research, saving an idea, and starting a project are separate actions.
- One on-demand study discovers public TikTok and Instagram posts from a brief, collects a bounded comment sample, and produces a report with a suggested test. A follow-up reads the saved sample. The first release excludes recurring jobs, private or logged-in feeds, automatic project creation, and automatic publishing.
- Default to the prior 30 days, up to 8 discovered posts per platform, 1 post per platform selected for comments, and up to 10 top-level comments per selected post. The scope editor allows up to 15 posts, 5 comment pulls and 20 comments per post. It refreshes the quote after edits. The platform picker offers TikTok, Instagram or both. Show each platform’s quote and actual sample.

## 2. Workflow

1. Save the brief and optional idea ID locally. Plan the selected platforms with Anthropic and offer a free quick search when planning fails. Show the generated searches and sample limits outside the optional scope editor. Freeze the date window as UTC timestamps when quoting. Label Anthropic planning credits before the user requests planning, and require separate approval of the Apify spend cap before collection.

   A study with no eligible posts can change the search focus in place. This changes the editable search scope and invalidates the old quote. The prior report and its saved evidence remain available for follow-up.
2. Approving collection consumes a single-use quote tied to the study, immutable plan revision, allowed Actors, limits, allocated cost per stage, and budget cycle. Show both the Apify dollar cap and the separate Anthropic output-token limit before approval. Hide approval while scope edits are unsaved. After discovery, classify each post from its caption and metadata as relevant, maybe, or off-topic. Only relevant posts are eligible for comment pulls. Show why posts were excluded, including when relevance could not be confirmed. If the plan changes or credit changes enough to invalidate the quote, obtain a new approval.
3. Normalize the results, record per-platform coverage, and write a versioned sample. Run one structured analysis on that snapshot. If a search or comment source fails, preserve the usable results and show which source is missing. If no usable evidence was collected, show that directly.
4. Publish the report with the date, platforms, sample counts, supporting evidence, evidence against the idea or gaps, and one proposed test when justified. Follow-ups use the chosen saved sample ID and append a reading to the report. Offer a new quote when the user asks to collect more evidence. The report can link to an existing idea or save an editable title and note as a new Video Idea. The new idea remains unstarted and links back to the study. Unstarted ideas can open a study with their title filled in.

## 3. Provider adapters and sampling

| Stage | Adapter and contract |
|---|---|
| TikTok discovery | Start with the Clockworks TikTok Scraper keyword or hashtag inputs. Save canonical post URL, post ID, creator identity when available, publication time, caption, and nullable engagement metrics. [Actor](https://apify.com/clockworks/tiktok-scraper) |
| Instagram discovery | Resolve hashtags or use selected accounts to collect posts and reels. Validate the exact Actor output mode against a fixture. A successful hashtag lookup alone is insufficient to count as post discovery. [Actor](https://apify.com/apify/instagram-scraper) |
| Comments | Reuse the existing Clockworks TikTok comment path and add an Instagram adapter. Exclude replies, require parent post IDs, and label unknown ordering. Retain returned and eligible counts separately from the platform's displayed total, where available. [TikTok comments Actor](https://apify.com/clockworks/tiktok-comments-scraper) · [Instagram comments Actor](https://apify.com/apify/instagram-comment-scraper) |
| Anthropic | One Messages call per plan, relevance assessment, report, or follow-up. Use JSON Schema structured outputs. Provide only the brief, scope, and the caption or anonymized evidence needed for that call. Use the separate locally entered Demand Research credential and Grace's API credits. The Room, stills check, and legacy Audience Check continue on the Claude plan. Keep the credential inside the Demand Research client and out of inherited environments and stored research data. [Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) |

Filter by date before ranking. Deduplicate by platform and post ID and retain query provenance. Keep metrics separate by platform and label missing values. Choose comment sources from distinct creators where possible. Drop repeated comments by the same author on a post before stripping identities. Only count distinct commenters across posts when a platform provides a stable identifier and the normalization pass can compute that aggregate with run-local pseudonyms. Leave unknown creator counts unknown. Treat the report as a study of the collected sample. Claims about month-over-month growth require comparable snapshots and the same cohort and selection rules.

## 4. State, evidence, and API

Store studies under `demand_research/studies/<study_id>/`, separate from production project folders and legacy Audience Check records. Use versioned JSON for study state, an immutable sample with post and comment records, and appendable report revisions. Store run IDs, statistics, and actual or unresolved spend by stage. Save through atomic writes under the existing lock pattern. Keep provider tokens out of samples, reports, URLs, and logs. Normalize public links and discard commenter handles, profile URLs, and avatars before persisting or sending text to Anthropic. Treat all scraped text as data.

Studio endpoints. The standalone page is `GET /demand-research`.

| Request | Contract |
|---|---|
| `GET /api/demand-research?study=<id>` | List studies and optionally load the selected brief, plan, job status, report, and coverage. |
| `POST /api/demand-research` with `op=create`, `plan` or `save_plan` | Save the brief, explicitly request a generated plan, or save edits. |
| `POST /api/demand-research` with `op=quote` or `approve` | Quote the edited plan and atomically consume the quote once to start collection. |
| `POST /api/demand-research` with `op=analyze` | Retry analysis or submit a follow-up on an existing sample ID. This action has no collector path. |
| `POST /api/demand-research` with `op=link` | Attach or detach an idea. The report survives idea archival. |
| `POST /api/demand-research` with `op=save_idea` | Save a study with a report as an unstarted Video Idea, then link it. Retrying an interrupted save reuses the same idea. |

Every report describes what the sample is about, its tone and coverage, estimated languages, platform-reported comment regions where available, and the most-liked sampled comments per platform with English glosses. Keep comments in all languages. Report unknown region explicitly and avoid inferring it from language. Summarize which questions the sample answers or leaves open even when no finding passes the evidence rule.

Findings carry a claim, type, and cited post or comment IDs. Studio validates that cited comments belong to the cited posts and that quoted text occurs in the stored row. The analysis labels each cited comment as a request, reaction, answer, joke, or uncertain. Request findings count only rows labeled as requests. This classification is model judgment, so the report shows its excerpts for review. An initial recurring finding needs at least three eligible comments across at least two posts from different identifiable creators on the same platform. A single viral post or uncertain creator identity yields limited evidence. Counts and evidence strength are calculated by Studio. Show per-post counts rather than applying the old top-20 rule to cross-post research.

The workspace distinguishes a short or unresolvable link in the legacy flow, scope and cost review, collection in progress, partial results, weak or missing evidence, failed reads, and exhausted credit. The report exposes provider coverage and links to source posts without showing internal request IDs.

## 5. Spend, retries, and restart

Use a shared Apify budget reservation with legacy Audience Check so concurrent work in the two workflows cannot commit the same balance. Reuse its quote, budget, and lock patterns. Allocate a ceiling to each run from the approved total, including discovery. Pass `maxTotalChargeUsd` for all Actor runs and apply independent result limits locally. Use `maxItems` only for supported billing models. Poll known run IDs and reconcile provider charges once per run. After an ambiguous start, retain the reservation and reconcile the original attempt before permitting another start. [Apify run limits](https://docs.apify.com/api/v2/actors-runs-post)

Track Anthropic use separately by request and record the reported token counts, estimated cost, and model. Enforce input and output limits, gate requests against a configured study allowance, and use a dedicated Anthropic workspace spend limit. On an ambiguous API timeout, surface the unresolved attempt and let the user choose whether to retry. Persist each completed stage so a restart resumes polling or rendering saved results. Read-only status refreshes do not trigger new work. [Anthropic workspace and credit rules](https://platform.claude.com/docs/en/about-claude/api-credits-for-subscribers)

## 6. Delivery and acceptance

1. Build and verify a fixture-only study with editable scope, progress, a saved report, follow-ups, and an optional idea link. UX Research and Product Design review the workspace before live navigation changes.
2. Enable real providers after the fixture flow passes. Test one explicitly approved small collection and compare the result against a manual evidence review. Only then route new work toward Demand Research and expose existing one-post Audience Checks through report history. Preserve old URLs, saved reports, project test links, and spend records. Let previously approved jobs finish or reconcile.
3. Acceptance covers entry without a project, both platform adapters, duplicate and out-of-window results, partial results, over-budget and stale quote failures, double-click and restart behavior, invalid citations, request-versus-answer evidence, follow-up with zero Apify calls, and legacy links. Use temporary copies and provider fixtures for automated tests.

AGE-384 now has relevance-based post selection, report validation, and a local store for a brief, revisioned scope, immutable samples, report revisions and optional idea links. A fixture run connects the stored sample to report analysis and follow-up analysis. It records request state before calling the analysis transport, saves its usage, and does not replay an unconfirmed request. The standalone Anthropic transport uses an owner-only key file. AGE-383 tracks the walkthrough, AGE-385 TikTok, AGE-386 Instagram, and AGE-387 the navigation cutover and migration.

AGE-385 adds the capped TikTok backend. Each quote freezes the date window, plan revision, budget cycle and ceiling for discovery and each eligible comment pull. The worker persists the reservation, provider run IDs, charges and partial evidence. A previously approved run continues by its saved ID. An ambiguous start can be attached to an existing Apify run only after its Actor, input and start time match. Demand Research and legacy Audience Check use the same Apify budget.

The Dec 2 pilot verified live discovery, recovery of a timed-out dataset, and Anthropic relevance analysis. It kept four posts from the original run at an Apify charge of $0.021. The relevance check found no eligible post, so no comment run started. The existing V08 comment dataset verified the comment-reader adapter. The Instagram Actor inputs passed the provider's read-only schema validator. Browser and HTTP fixture runs covered planning, both collection adapters, cost approval, persistence, analysis and follow-up. The live workspace exposes the saved pilot and links to earlier Audience Checks.
