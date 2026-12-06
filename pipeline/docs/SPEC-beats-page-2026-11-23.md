# Studio Beats page: one-page spec

Ship in order.

## 1. Problem

- G8: a new start frame picked on the shot did not reach the beat, because the beat keeps its own saved copy.
- S13/G10: the row shows a start frame and a take. The overlay for the same beat says "Clips (0)", "No start frame" and has a second generate button.
- A take can be made from a replaced still unnoticed. That wastes money.

## 2. Principles

1. Frames and generation belong to the beat.
2. One copy of each still.
3. Rows only on the Beats page.
4. No new manual steps.

## 3. Changes

"Anchor shot" = the shot in the row's "Start from" dropdown.

**a. One source of truth for start and end frame (MUST)**
- Sees: the row always shows the anchor shot's current start and end still (on a chain join, the previous kept take's last frame).
- Rule: the beat stores no image of its own. It reads the anchor shot's choice at display and at generate time.
- Check: on Shots, set S13's start to the other candidate. Reload Beats. G10 shows the new still, and the next take uses that file.

**b. Rows only, no overlay on Beats (MUST)**
- Sees: each row reads left to right: start frame, takes, end frame. Clicking a frame opens nothing. If the anchor shot has several candidates, a small "a / b" control on the slot swaps in place.
- Rule: the swap writes to the shot, as in (a).
- Check: click G10's start frame; no overlay. Click "b"; the slot changes and Shots shows S13 start = b.

**c. No generate button on a beat's shot (MUST)**
- Sees: in a project whose cut mode is beats, the shot overlay on Shots shows "Made as part of beat G10", linking to that row, in place of "Make clip from text only".
- Rule: one generate button per beat, in its row.
- Check: open S13 from Shots. No generate button. The link scrolls to G10.

**d. Each take shows what it was made from (MUST)**
- Sees: under each take, a small thumbnail and filename of its start image (and end image if any). If that differs from the beat's current start, a tag reads "made from an earlier start frame".
- Rule: read the existing side file; compare by filename.
- Check: swap G10's start to b. G10_v1_kling4 shows S13_start_a.png with the tag. Swap back; the tag goes.

**e. Joins readable in the row (SHOULD)**
- Sees: beside the end frame (or the kept take's last frame if there is no end still), the next beat's start frame, labelled "next: G11".
- Rule: display only.
- Check: G10's row shows G11's start without scrolling.

## 4. Out of scope tonight

- Multiple keyframes
- Join labels as data
- Any redesign of the Shots tab
- Any change to how generation calls the models

## 5. Open question for Grace

When stills come in from ChatGPT as a and b, how should Studio know which one you chose?


## 6. Implementation notes from the chief of staff (read before coding)

- Existing data: many beats in groups.yaml carry their own `keeper_still` while the anchor shot has no approved still (jiuweihu2 G1 to G5, G7, G9 to G11). Do not break them. Precedence for change (a): the anchor shot's approved start still if it has one, otherwise the beat's legacy `keeper_still`. Whenever a start still is picked for a shot (from Shots or from the a/b control), write it to the shot and remove the beat's legacy `keeper_still` for every beat anchored on that shot. No bulk migration.
- The same precedence applies in `bin/lgc.py` where a beat's start frame is resolved for generation (around the line `start, start_src = g.get("keeper_still") or anchor.get("keeper_still")`), so the UI and the generator can never disagree.
- Chain joins keep working as today.
- Take sources come from the `.json` file saved beside each clip (`start`, `end`).
