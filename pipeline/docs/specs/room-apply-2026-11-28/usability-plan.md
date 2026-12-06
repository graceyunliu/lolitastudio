# Room proposals you can act on: usability plan

Author: 🗺️ UX researcher. Version 2, 2026-11-28 02:38 (New York); version 1 02:00. Reviewed by 🛠️ Lead engineer (review-of-usability-plan.md); see "Changes after review" at the end.

## Who and where

Grace, at her Mac, Chrome at 160% zoom (1890 CSS px window), Studio's Room tab on a production project, late at night, reading fast. She skims: she reads the first line of a bubble and the buttons. She hates walls of text and forms with many fields. She trusts a change once she has seen it once in the board or the drawer.

## How we test (tonight)

The three of us walk every task below in Chrome at 160%, in our own tab, never on Grace's real project files. Grace's Chrome reaches only her own Studio (127.0.0.1:8777), which keeps running the old ui.py until she restarts it, and we never switch its project. So in Chrome we use the real page (ui.html is read fresh) with the Room's lines, the card states and the answers of apply, dismiss, undo, started and estimate faked inside our tab: no request that writes or spends reaches the server. The drawer tasks are read-only on the real page (we look, we never click undo, Start only or a spend). The real write paths (apply, undo, dismiss, Start only, Use as start on an end still) are covered by the automated tests on throwaway copies.

Each task: one of us reads the task as Grace would say it, one drives, one watches for hesitation, wrong clicks and words that stop the reader. Screenshots go to `docs/usability/room-apply-2026-11-28/`. Feedback within 1 s is checked on the stubbed calls.

## Tasks (from tonight's rooms)

| # | Task, as Grace would say it | Starting state | Success |
|---|---|---|---|
| T1 | "can someone update the prompts for the clips generation with these new untested moves" | A turn with 4 edit cards (S04, S05, S07, S08 motion prompts) from the Cinematographer | She finds all four under one bubble, opens S07's change, and applies all four in under 60 s, without opening her Claude chat. Each card ends Applied; a Room line says what was applied. |
| T2 | "S08's push-pull is too busy, skip that one, do the rest" | 4 New cards | She applies three one by one and dismisses S08 with a reason. The reason shows on the card. |
| T3 | She changed S05's motion prompt in the drawer after the seat proposed | 1 card, the field changed since | She notices the card is out of date before applying, sees today's text, and decides (Apply anyway or Dismiss). She never overwrites without seeing it. |
| T4 | "it can replace the current S02, but we need a new still. so can someone go create one" | A make card: start stills for S02 (estimate stubbed) | She clicks once and lands in the frames window with the cost; she closes it without spending; the card is still there. We never click the spend button. |
| T5 | "waive the rules" then "that's fine" (Producer: clips for S04 to S08) | A make card: clips for 5 shots (estimate stubbed) | She opens the Make clip window with all five shots, the cost, and per row whether it sends start + end or start only; nothing is spent until she confirms there. |
| T6 | "update the girl's costume in the bible: red sash, not gold" | A passage edit card on a bible file | She can tell which file and which passage, applies it, and can find the change later. |
| T7 | "I applied the wrong one, put it back" | An applied card | She finds Undo on the applied card's one line; after it the card says Undone. (The change log `room/changes.md` and the backups are checked by the automated tests, not in Chrome.) |
| T8 | A seat named a shot that does not exist | Faint line "Proposal from Editor could not be used: shot S14 does not exist." | She is not confused: no card, no error box, one plain line. |

## Success criteria (all tasks)

- No raw JSON, field ids or file paths on a closed card.
- A closed card is at most three lines at 160%; buttons never wrap.
- She never has to scroll inside a card.
- Every click gives feedback within 1 s (Applying…, a toast, a state chip).
- Nothing spends money from a card. Every make card says so before the click.
- A wrong click can be recovered: a dismissed card says what was dismissed; an applied change says where the old text is.

## What would confuse Grace (watch for these)

1. Apply versus approve. In Studio "approve" means a still is chosen for a shot. A card's Apply must never sound like it approves stills or clips.
2. Does Apply spend money? Make cards must say "Nothing is spent until you confirm there" before she clicks.
3. Apply all on make cards. If Apply all opened five cost windows or spent anything, trust is gone. It must only apply text.
4. Out of date. "Stale" is jargon. Say "Changed since this was proposed".
5. Which shot. A row of cards that all say "motion prompt" must lead with the shot id.
6. Where did it go? After Apply she will look at the drawer. The drawer must show the new text.
7. Long text. Motion prompts are 40 to 80 words. Closed cards show two lines only.
8. The faint line. Today it says "Proposal noted" for things that never happen. With cards, the faint line must not also list the same proposals.
9. Seats still saying "no seat can write files". If a seat says that while a card sits under it, the bubble contradicts the card.
10. Chinese text. Bibles and some prompts are Chinese; the change highlight must work without spaces.
11. "start frame text" versus the START still. A card that edits the start frame text must not look like it changes the picture.
12. Old Studio. Until Grace restarts, Apply cannot work; the card must say "Restart Studio from the Dock to apply", not fail with an error.

## Part B: shot drawer tasks (Grace, 01:59)

| # | Task | Starting state | Success |
|---|---|---|---|
| D1 | "I kept the wrong clip, undo it" | A shot with a kept clip, drawer open on the first screen | She finds undo next to the kept clip in the first screen without opening Clips; after it the clip is back with the candidates (same as undo in Clips). |
| D2 | "which is start and end, and which is the video?" | A shot with start, end and kept clip | In one look (under 3 s) she can say which picture is the start, which the end and which the video, without hovering. The clip shows its length. |
| D3 | After tonight's test runs touched the stills' dates, open jiuweihu4 | Checked stills whose dates changed but whose pictures did not | No "a newer still came in after the check" line on those shots. A shot that really got a new still after the check still shows it. In Chrome only after Grace restarts Studio (the line comes from ui.py); the automated test covers it either way. |
| D4 | "S05 should start from its END still and have no end frame" | jiuweihu4 S05 as the chair set it (start S05_end_gpt1, end frame text "none: first frame only") | In one look she sees START is the end-named still and the END slot says no end frame. On a candidate end still she can find "Use as start". We look only; the click path is in the tests. |
| D5 | "does this clip send start and end, or only the start?" | Make clip window for a shot with both stills, and for S05 (estimate stubbed) | The window says "Sends: start still ... and end still ..." or "... only (no end frame)" without opening More options. |
| D6 | "the two stills don't match, will it morph?" | A shot with start and end stills | The one-line morph hint and the Start only button sit under the frames, no taller than one line at 160%. |

| D7 | "there's no button for me to create another video if I didn't like the current one" | jiuweihu4 S07 drawer (a clip, end cleared, plan names an end), scrolled to Clips | She finds "Make another take…" at the bottom of Clips in one look, and also in the first screen. We open the window only with the estimate stubbed. |

What would confuse her: Use as start and Use as end on every still making each card two buttons wider (they must not wrap at 160%); a play button that does nothing on click; START and END tags that cover the subject's face (keep them in the corner, small); the clip row pushing the stills check line below the fold at 160%.

## Changes after review (v2, 02:38)

From review-of-usability-plan.md (Lead engineer): 1 the Chrome walk uses the real page with faked Room state and stubbed write and estimate calls; 2 T4 and T5 stub the estimate and never click spend; 3 T3's stale card is faked; 4 T7 is now Undo, the change log moved to the automated tests; 5 D1 is checked by looking (button and its data attributes), not clicked; 6 D3 in Chrome only after a restart; 7 D4 to D6 added for B4; 8 feedback timing on the stubbed calls; 9 confusions 11 and 12 added.

v2.1 (02:20): D7 added for B5 (Grace 02:14). Lead engineer: agreed, read only on the real page.
