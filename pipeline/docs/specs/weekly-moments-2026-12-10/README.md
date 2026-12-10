# Weekly moments in Demand Research

Design and UX spec, Dec 10, 2026 (v2). Owners: 🖌️ Product designer (screens) and 🗺️ UX researcher (flow), with 🔎 Research strategist (evidence). 🛠️ Lead engineer owns [tech-spec.md](tech-spec.md).

Screens: the "Weekly moments in Demand Research" design canvas (https://claude.ai/artifact/AtBzE9bi55MZoaXogVAe4K), drawn over Studio as it looked on Dec 10.

## Goal

Every Monday, demand comes to Grace instead of Grace hunting for it. She decides on each new moment in about two minutes. For the ones she picks, Studio builds a real project on its own, stopping once for her to pick the story and then again when the stills are ready.

## Decisions Grace made (Dec 10)

| Question | Decision |
|---|---|
| Where the miner runs | GitHub Actions, Mondays 8 AM New York (`yt-topic-mining.yml`). Studio fetches the report itself. Artifact kept 14 days (merged Dec 10). |
| Strip or list | One persistent list. "New" is a filter on it, not a separate strip. |
| Separate backlog | No. A picked moment becomes a Video idea in `ideas.yaml`. `backlog.json` is retired. |
| How far Studio builds alone | Through stills on the existing preproduction pipeline, stopping at every review that stops today (story pick, script and beats, bibles, shots). It stops before any clip. |
| Weak moments | Hidden from the list until they clear the bar. Their support still adds up across weeks. |

## Principles

1. **One list; triage is a view of it.** Nothing ever disappears. "New" shows only what waits on her.
2. **Follow the existing pipeline.** Every stop Grace has today stays; only the no-decision clicks between them are automated. The build cap is a setting; it shows only if a build reaches it.
3. **One ideas list.** After Make this, the moment is also a Video idea, and the project lives in Projects.
4. **Same evidence bar as Audience check.** A moment shows once at least 3 separate commenters ask for it, counted across weeks.
5. **Short words on screen.** Two lines per row. Detail opens in place.
6. **Plain words.** No ids, file names, JSON, model names or error codes.

## Screens

### 1. Demand Research, Weekly moments (Monday view)

Demand Research keeps its layout: a left rail, and the selected item in the main area.

- **Left rail:** New research, then a new **Weekly moments** item ("5 new · Mon Dec 14" in red while anything is undecided, "All decided" otherwise), then Your studies as today.
- **Top bar:** the Demand Research link shows a small red count while new moments wait.
- **Main area header:** "Weekly moments", one line on where they came from (date, videos read, cost) and a **How this was found** link.
- **Filter pills** (same style as Video ideas): New · Later · Making · Not for me · All, with counts. Sort: People or Trend. Opens on New when anything is new, otherwise on All.
- **A row, closed:** a red dot if undecided; title; lane · tag · N people · "new" or "↑ N weeks running"; one line with the want; buttons **Make this**, Later, Not for me.
- **A row, open** (click the title): a box with The angle, Can AI do it, Why it's a gap/flip/fresh, and one viewer quote with likes. Under it, the buttons plus **Dig deeper as a study**, which starts a new study with the brief filled from the moment.
- **Footer line:** which wants matched her existing ideas and how many are still building up.

### 2. Same list, All filter, sorted by trend

Rows show title, lane · tag · people, a trend of people per week (for example ↑ 2 · 4 · 5 · 15), and a status chip: Making (with the build step), Later · Decide now, On your idea V12, Not for me (with her reason).

### 3. Projects › Video ideas

Picked moments appear as normal idea cards with a "from weekly moments" tag:

| Card state | Card shows | Her action |
|---|---|---|
| Waiting for you | The step's name ("Pick a story", "Review the beats", "Review the bibles", "Review the shots"); for the story pick, the directions as one-line buttons | Open the review, or tap a story |
| Building | Step and progress bar, spend against the cap | None |
| Stills ready | "N stills passed the check · $X · Studio guessed N things" | Look at the stills |
| Stopped | "Stopped at [step]: [plain reason]" | Try again |
| Matched idea (her own idea) | "+N this week" tag | None |

## How it works

### Grace's Monday

1. Monday after 8 AM she opens Studio. Demand Research in the top bar shows a red count.
2. She opens Weekly moments. It's on the New filter.
3. One click per row: **Make this**, **Later** or **Not for me**. Click a title first if she wants the detail.
   - **Later** moves it to Later. It shows in New again next Monday if new support arrives.
   - **Not for me** asks for one optional pick: Not my style · Too big for AI · Seen it everywhere · Just not feeling it. Wants that match it stay hidden from then on.
4. The New filter is empty. About two minutes.

### After Make this

The build follows Studio's existing preproduction pipeline (Grace, Dec 10: "follow the existing pipeline and not recreate anything new. If it stops today, do the same"). Nothing new is built for the steps themselves.

| Step | Existing piece | Today | In a moment build |
|---|---|---|---|
| 1. Idea and project | `idea_edit`, `new_project` (Start as project) | Grace clicks Start as project and fills the form | Runs on its own. Folder name, format, length, budget and 9:16 are filled from the moment; each is a "Studio guessed" Room card |
| 2. Story directions | develop_source (Showrunner) | Grace picks Keep my story or Suggest directions, then clicks Assign | Runs on its own in Suggest mode (a moment has no story of hers yet) |
| 3. Review and pick a story | develop_source, needs approval | **Grace reviews and picks** | **Stops for Grace**, same review |
| 4. Setting | Setting select | Grace chooses period or modern | **Stops for Grace** if the pipeline asks, prefilled from the lane (古风/仙侠 = period, 现实向文艺 = modern) |
| 5. Script and beats | design_structure (Showrunner) | Assign, then **Grace reviews** | Starts on its own; **stops for Grace's review** |
| 6. Bibles and references | build_bibles (Production designer) | Assign, then **Grace reviews** | Starts on its own; **stops for Grace's review** |
| 7. Shots and blocking | plan_shots (Cinematographer) | Assign, then **Grace reviews** | Starts on its own; **stops for Grace's review** |
| 8. Stills | Make stills with ChatGPT, stills check, auto-fix | Grace picks stills and starts the job | Starts on its own for every still in the plan; the stills check and auto-fix run as today, inside their own caps |
| 9. Ready | | | Idea card: "Stills ready". Clips wait for Grace, as today |

The rule: every review or approval that stops for Grace today stops for her here, in the same place and the same way. What the build removes is only the clicks that need no decision (Start as project, Assign, starting the stills job). When she approves a step, the next one starts without her.

- Nothing is transferred: every step writes into the project's own files, the same ones she uses by hand.
- **Where she reviews:** the project's existing preproduction steps and Room, exactly as today. The idea card mirrors the state ("Waiting for you: review the beats") with a button that opens that review.
- A step that fails twice stops with a plain reason and **Try again**, as the pipeline's own Try again does.
- Seats run on Grace's Claude plan. If a plan limit is hit, the build pauses with the reset time and continues after it, without redoing finished steps.
- The build only runs while Studio is open. When Studio restarts, it picks up where it stopped.
- A build takes about one to two hours of seat time, plus however long each review waits for her.

### Across weeks

- A want that returns adds its new commenters to the same moment ("↑ 3 weeks running").
- A want that matches one of her Video ideas adds "+N this week" to that idea and makes no new row.
- A want under the bar is counted quietly and appears in the week its total clears it.
- Comment text is deleted 30 days after the run that fetched it. Titles, wants, angles, counts and links stay.

## States of the Weekly moments page

| State | What it says |
|---|---|
| New moments | Rail: "5 new · Mon Dec 14". Opens on New |
| All decided | Rail: "All decided". Opens on All |
| Nothing cleared the bar | "No new moments this week. 4 wants are building up." |
| Run not found by Tuesday noon | "This week's run didn't arrive. Studio will keep checking." (with the reason if GitHub gives one) |
| GitHub not connected | "Weekly moments aren't connected yet." One masked field for a read-only GitHub token, with a test button |
| Run stopped at its cost cap | "The run stopped at its $1.50 cap; some videos weren't read." |

## Done means

- On a Monday, without touching anything, Grace opens Studio and sees this week's moments.
- She can decide every row without leaving the page.
- After Make this, Studio asks her only what the pipeline asks today, and she never clicks a button that needs no decision.
- How this was found shows four numbers for the last 8 weeks: moments shown, Make this, stills approved, posted.

## Not in this version

- Clips.
- Completion rates from posted videos (the report keeps the slot).
- Editing the miner's searches or lane from Studio. Not for me reasons are counted in How this was found so the team can propose changes to `research/topic-mining/config.json`.
