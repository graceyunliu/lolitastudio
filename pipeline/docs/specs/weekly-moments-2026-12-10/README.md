# Weekly moments in Demand Research

Design and UX spec, Dec 10, 2026. Owners: 🖌️ Product designer (screens) and 🗺️ UX researcher (flow), with 🔎 Research strategist (evidence). 🛠️ Lead engineer owns [tech-spec.md](tech-spec.md).

## Goal

Every Monday, demand comes to Grace instead of Grace hunting for it. She decides on each moment in about two minutes, and Studio builds the ones she picks through stills on its own.

## Decisions Grace made (Dec 10)

| Question | Decision |
|---|---|
| Where the miner runs | GitHub Actions, Mondays 8 AM New York (`yt-topic-mining.yml`). Studio fetches the report itself. Artifact kept 14 days. |
| Separate backlog | No. A picked moment becomes a Video idea in `ideas.yaml`. `backlog.json` is retired. |
| How far Studio builds alone | Through stills, with the stills check and auto-fix. It stops before any clip. |
| Weak moments | Hidden from the strip. Their support still adds up across weeks, and they show once they clear the evidence bar. |

## Principles

1. **Triage, not a report.** Each card asks for one decision. The strip is empty when she is done.
2. **One tap is the last decision before money.** Make this shows its cost cap on the button, and nothing else asks her until stills are ready.
3. **One ideas list.** Moments live on the Demand Research page until she picks one; after that they are Video ideas.
4. **Same evidence bar as Audience check.** A moment shows when at least 3 separate commenters ask for it, counted across weeks.
5. **Short words on screen.** Nothing she has to read in a block. Detail opens on tap.
6. **Plain words.** No ids, file names, JSON, model names or error codes.

## What it looks like

### The page

The strip sits at the very top of Demand Research, above Your studies. Studies and Reports stay as they are below it.

```
Demand Research
┌──────────────────────────────────────────────────────────────────────┐
│ This week's moments · Dec 14 · 5 new                     How found ▸ │
│                                                                      │
│ ┌──────────────────────────┐ ┌──────────────────────────┐ ┌────────┐ │
│ │ 她说过会回来               │ │ 坟前的安静，比报仇更痛       │ │ ...    │ │
│ │ Viewers want the promise │ │ The quiet grief, not the │ │        │ │
│ │ to come back answered.   │ │ revenge fight.           │ │        │ │
│ │ "she said she would      │ │ "that quiet grief hit    │ │        │ │
│ │  return"                 │ │  harder than any battle" │ │        │ │
│ │ 古风/仙侠 · Gap · 21 people │ │ 古风/仙侠 · Gap · 5 people  │ │        │ │
│ │                          │ │ Seen 3 weeks             │ │        │ │
│ │ [Make this · up to $3]   │ │ [Make this · up to $3]   │ │        │ │
│ │  Later   Not for me      │ │  Later   Not for me      │ │        │ │
│ └──────────────────────────┘ └──────────────────────────┘ └────────┘ │
└──────────────────────────────────────────────────────────────────────┘
Your studies …
```

### A card, closed

| Line | Content | Rule |
|---|---|---|
| 1 | Moment title | As the miner wrote it |
| 2 | The want | One sentence, in Grace's language for the UI (English) |
| 3 | One viewer quote | The most liked sample, cut to about 15 words. After 30 days: "Quote removed after 30 days" in grey |
| 4 | Chips | Lane, tag (Gap, Flip or Fresh), "N people". "Seen N weeks" only when N is 2 or more |
| 5 | Buttons | **Make this · up to $X** (primary), Later, Not for me |

### A card, open (tap anywhere but the buttons)

It grows in place, no pop-up. It adds three short blocks:

- **The angle:** style, length, the key moment.
- **Why it's a gap / flip / fresh:** one line.
- **Can AI do it:** one line, with the hard part named.
- Up to two more quotes, each with likes and a link to the video.

### "How found" (one link, top right of the strip)

This opens a quiet panel: the funnel (videos, comments read, wants found, moments shown), cost this week, the "Wanted but can't make yet" list with reasons, and the videos read. She opens it only when she doubts a card.

### Other places it shows

| Where | What |
|---|---|
| Line above Projects (the existing one-line notice) | "5 new moments this week. Open Demand Research." Only on the first open after a new report. Gone once she opens the strip. |
| Video ideas card, for a picked moment | Source chip "From weekly moments", and the build status row (see States). Support from later weeks shows as "+6 this week". |
| Video ideas card, for an idea that already matched | Same "+N this week" line. No new moment card appears for it. |

### States of the strip

| State | What the strip says | Next |
|---|---|---|
| New report, undecided cards | "This week's moments · 5 new" | Decide each card |
| All decided | One line: "All decided. Next moments Monday." | None |
| Nothing cleared the bar | "No new moments this week. 4 wants are building up." | How found |
| Monday run not found by Tuesday noon | "This week's run didn't arrive. Studio will keep checking." | None, unless it says why |
| GitHub not connected | "Weekly moments aren't connected yet." One masked field for a read-only GitHub token, with a test button | Paste token |
| Run stopped at its cost cap | Cards that made it, plus "The run stopped at its $1.50 cap; some videos weren't read." | None |

## How it works (UX)

### Grace's Monday, step by step

1. **Monday after 8 AM** she opens Studio. The line above Projects says "5 new moments this week."
2. **Demand Research.** She reads each closed card. If she wants more, she taps it open.
3. **One tap per card:**
   - **Make this.** The card says "Starting…" and then leaves the strip. A Video idea appears with the moment's title, want and angle, and Studio starts building (below).
   - **Later.** The card leaves this week's strip and comes back next Monday with any new support. After 3 Laters it stops coming back and stays under How found.
   - **Not for me.** It asks for one optional reason as picks: Not my style · Too big for AI · Seen it everywhere · Just not feeling it. The card leaves. Wants that match it are hidden from now on.
4. **Done.** The strip shrinks to one line. About two minutes.

### What Studio does after Make this (on its own)

| Step | Who | Done when |
|---|---|---|
| 1. Idea | Studio | Video idea saved with source "weekly moments", the want, angle, support and quotes |
| 2. Project | Studio | Project created from the idea, as Start as project does today |
| 3. Story brief | Showrunner | A brief built from the want and angle, passes its own story check |
| 4. Beats | Showrunner, Cinematographer | Beats saved, plan checks pass |
| 5. Stills | Studio | Stills made, stills check run, auto-fix rounds within its cap |
| 6. Stop | Studio | Idea card: "Stills ready to look at." One line above Projects names it |

Grace isn't asked anything between step 1 and step 6. Any choice the seats would normally bring to her gets a reasonable guess, written on the project as "Studio guessed: …" so she can change it when she reviews. If a step fails twice, the build stops and the idea card says which step and why in plain words, with **Try again**.

### Build states on the idea card

| State | Row on the card | Next |
|---|---|---|
| Building | "Building: story brief (1 of 4)" … "stills (4 of 4)" | None |
| Ready | "Stills ready to look at" | Open project |
| Stopped | "Stopped at beats: [plain reason]" | Try again |
| Cap reached | "Stopped at $3.00 cap with 6 of 9 stills" | Approve more / Look at what's there |

### Across weeks

- A want that shows up again adds its new commenters to the same moment ("Seen 3 weeks"), instead of making a second card.
- A want that matches an existing Video idea adds "+N this week" to that idea and makes no card.
- A weak want (under 3 people) is kept quietly and counted each week. It appears as a card in the week its total clears the bar.
- Quotes and comment text are deleted 30 days after the run that fetched them. Titles, wants, angles and counts stay.

## What success looks like

- On a Monday, without touching anything, Grace opens Studio and sees this week's cards.
- She can decide every card without opening anything else.
- After Make this, the next time Studio asks her anything is "Stills ready to look at."
- Measured over time: moments shown → Make this → stills approved → posted. The How found panel shows these four numbers for the last 8 weeks.

## Not in this version

- Clips. They still wait for her yes in the project.
- Completion rates from posted videos (the report keeps the slot).
- Changing the miner's searches or lane from Studio. "Not for me" reasons are counted and shown in How found so the team can propose changes to `research/topic-mining/config.json`.
