# Studio mock test script (phase 0, Nov 26, 2026)

From the 🗺️ UX researcher and the 🖌️ Product designer. Goes with `studio-home-mock.html` in this folder. Source: our design review (`REVIEW-studio-design-2026-11-26.md`, section 8) plus Grace's notes from tonight (19:53 to 20:01).

## Setup

- **Mock:** open `/Users/graceliu/lolitagc/pipeline/docs/mock/studio-home-mock.html` in Finder and double-click it. It opens in your browser from disk, with no server. The stills load from `../../projects/jiuweihu3/media/stills/`. If they ever fail, the page uses small thumbnails it carries inside.
- **Today's Studio (baseline):** `Open Studio.command`, then jiuweihu3 at http://127.0.0.1:8777/.
- **Data:** a one-time snapshot of jiuweihu3 at 21:00 tonight (project.yaml, shots.yaml, scenes.yaml, review.yaml, the stills check, kit v3). The mock never reads or writes Studio's files. Its buttons change only the page. Copy buttons do put real ChatGPT text on your clipboard.
- **Mock controls** (bottom left, folded): "21:00 tonight" or "19:06, before approvals", "A new S03 still lands", and "Reset". The moderator sets these before a task; Grace does not touch them.
- **Order:** run the mock first, then today's Studio, so the baseline cannot teach the mock. Reset the mock between tasks.
- **Moderator (the chair) says only the task line.** No hints. Grace thinks aloud. Start the timer when the task is read, stop it when she says the answer or clicks the pass target.
- **Record per task:** seconds, clicks, areas or tabs opened, did she go to chat (yes or no), what she said she expected to find, and any "where", "what next" or "did it run" question.

## The tasks

### Task 1. What next
"Tell me what you need to do next on part 3."
- Mock setup: 21:00 tonight. Start on Home.
- **Pass:** under 10 seconds, no chat, names at least one "Needs you" card (fix S03 and S07 in ChatGPT, make S04 end, S09 end and S10 start, or say yes to the video test plan).
- **Note too:** does she read the progress strip, and does she think the song question blocks the stills (it should be clear it does not).

### Task 2. Why S03 is not approved
"Why is S03 not approved, and what do you do about it?"
- Mock setup: 21:00 tonight. Start on Home.
- **Pass:** finds the FIX line (she is far too small and too far back) and the Copy for ChatGPT button, under 30 seconds, no chat. Either path counts: the Home card, the "Stills at a glance" strip, or Shots then the S03 drawer.
- **Note too:** whether she looks at the scene sheet to understand "too far back".

### Task 3. Approve what the check liked
"Approve the stills the check liked."
- Mock setup: switch to **19:06, before approvals** (tonight the 7 were already approved in chat at 19:11, so the task needs the earlier state). Start on Home.
- **Pass:** one click ("Approve 7 stills"), no help, and she can say which 2 were left out and why.

### Quick check 4. Which still is in use (from Grace's 19:53 note)
Part a. "On S01, which still are you using, and what is the other one?"
- Mock setup: 21:00 tonight. Start on Shots.
- **Pass:** under 10 seconds she names gpt2 as the frame in use with its KEEP verdict, and says the other is an older version from the old card kept as a fallback, without opening it to guess. She does not look for Use as start or Reject on the old one (they are not there).

Part b. "A new S03 still just came back. What do you do with it?"
- Mock setup: turn on **A new S03 still lands**. Start on Home.
- **Pass:** she reaches S03 and finds Use as start, Use as end and Reject on the new still only, and understands that it is not checked yet.

### Quick check 5. Is the clip prompt ready (from Grace's 19:55 note)
"Is the clip prompt for S06 ready?"
- Mock setup: 21:00 tonight. Start on Shots.
- **Pass:** under 15 seconds she says no: the prompt is missing and Studio would use the one-line action. She does not need to open "See the full prompt" to answer.

### Layout check (from Grace's 20:01 note)
Open the mock on her widest screen and on the laptop. Click through Home, Plan and Shots, and open a shot.
- **Pass:** every area sits at the same width and in the same place on both screens; on the wide screen the Shots grid adds columns and the cards keep their size; the shot drawer slides over the board and nothing jumps sideways; she does not call anything "weird". Note anything that looks stretched, squeezed or empty.

## Baseline: the same tasks on today's Studio

Same wording, same timer, jiuweihu3 open in today's Studio. Grace may use any tab. If she turns to chat, note it and stop the clock there (that is a fail, not an error).

| Task | How to run it on today's Studio | What we expect to learn |
|---|---|---|
| 1. What next | Open jiuweihu3, start the clock. | NEXT says "Answer the open questions first", which hides the stills work. Does she find the fixes at all? |
| 2. Why S03 | Start on the project page. | No screen shows the FIX verdict; S03 reads "planned". Does she need the check file or chat? |
| 3. Approve the check's picks | Dry run: the 7 are already approved, so she points at what she would click and says it, without clicking. Count screens and clicks. | Approval is one shot at a time in the drawer, away from the verdicts. How many steps, and where does she get the list of KEEPs? |
| 4a. Which S01 still | Open S01's drawer. | "Other candidates (1)" with three equal buttons and no label. Does she know which is in use? |
| 4b. New S03 still | Not runnable without changing files. Ask: "Where would a new S03 still show up, and how would you know it is new?" | Whether she would know at all. |
| 5. S06 prompt ready | Open S06's drawer, Video prompt section. | Whether "using the shot's action" reads as missing or as ready. |
| Layout | Same two screens. | The drawer push on wide screens and the narrow centered tabs she called weird. |

**Decision rule:** if the mock passes tasks 1 to 3 and today's Studio fails at least two of them, build phases 1 to 3 of the review. If both pass or both fail, we learned it in an evening and we rethink before any code.

## Five questions for Grace (after the tasks)

1. When you open Studio, do you want "what needs me" for one project, or across all projects first?
2. Is a short list of up to 3 "Needs you" items enough, or do you want to see every open step?
3. Which steps would you be happy to see run by themselves with no click (inbox filing, check sheet, maps), and which must always ask?
4. Do you want to answer questions in the Room in your own words, with Studio offering "this answers X", or only through the question card?
5. Which of today's tabs would you miss if they were hidden behind "More" for a week?

Two short debrief prompts on the mock itself: Is the river_bend scene sheet (top-down, lettered camera spots, cones, the dashed line) easier to review than today's metre map and red view block? Would you open "Shot spec (feeds the prompts)" ever, and if so when?

## Rules the mock follows (meant for every production, not just part 3)

1. **One layout.** Every area uses the same content width (max 1280 px, centered). The shot drawer overlays the board; it never pushes it. Grids add columns on wide screens instead of stretching cards. Only reading text is narrower.
2. **Home shows decisions, not data.** "Needs you" (max 3, one main button each), "In motion" (what ChatGPT, a seat or Studio is doing) and "What changed" (who did what, in New York time, with evidence). Progress comes from the files (approved stills, clips), never from clicked gates.
3. **Step cards** always have an owner, a state (needs you, waiting on ChatGPT, running, done), one main button, an evidence link, what it blocks and "done when".
4. **Questions block only what they name**, shown beside the work, never in front of it.
5. **Shot drawer, top to bottom:** one plain summary line and the scene sheet with this shot's camera lit; the still with its check verdict and one action; the clip with one prompt line. The full shot spec folds under "Shot spec (feeds the prompts)" with author and date, open by default only in Plan. Bookkeeping (which file was approved, when, by whom, why; take log) lives in History.
6. **Stills:** show only the frame in use with its verdict. Older versions fold into one line. Use as start, Use as end and Reject appear only on a new still nobody has checked. Other ways to make a still sit behind "Make another".
7. **Clip prompt:** one line on the clip step ("Prompt ready, written by the Seedance engineer" or "Prompt missing: using the one-line action"), with "See the full prompt". World colours show only when a shot uses a world power; look and hold are silent defaults.
8. **Blocking for people:** one top-down sheet per scene with landmarks, people as coloured dots with names and facing, lettered camera spots with view cones on one side of the dashed line, dashed movement paths, a legend, and a plain shot table (shot, spot, who is in frame left to right, looking at, start, end).
9. **Anything that spends, posts or deletes asks first.**
