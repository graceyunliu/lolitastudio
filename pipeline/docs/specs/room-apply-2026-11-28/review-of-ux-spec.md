# Review of ux-spec.md (version 1)

Reviewer: 🛠️ Lead engineer, 2026-11-28 02:20 (New York), against the code as it is tonight (bin/room.py, bin/ui.py, bin/ui.html). Each item: the issue, what I found in the code, what I ask for.

## Part A, Room cards

1. **Proposals from a reply that became PASS have no bubble.** `gate_reply()` and `drop_repeat()` turn a non-owner's reply into PASS but `_turn_body()` still collects its `proposals`. The spec says "under the bubble of the seat that proposed it". Ask: say what happens. Proposed: only a posted bubble gets cards; proposals of a passed reply stay in the faint line as "noted", as today.
2. **"start frame" collides with the START tag of B2.** A card "S02 · start frame" reads like the start still, which B2 now labels START. Ask: call the text fields "start frame text" and "end frame text" on cards.
3. **Field names are not all listed.** shots.yaml in jiuweihu4 also has `emotion` and `set` as plain text, and `subject_action` (the page calls it "action"). Ask: one table of field to plain words, and say `join`, `transition_out`, ids, time, keeper fields, refs, locks and status are never editable from a card.
4. **Seconding.** Two seats proposing the same text in one turn would give two identical cards. The tech spec v1 has a "seconded" state the UX spec never shows. Ask: drop seconding; a duplicate gets no card and the faint line says "Producer proposed the same edit."
5. **Two cards on the same field in one turn.** When the first is applied the second is out of date. That is right, but say it, so the joint test checks it.
6. **No undo for an applied edit.** Grace asked for undo on the kept clip tonight (B1); an applied edit should have it too. We keep the old text for the backup anyway. Ask: "Undo" on the applied one-line card; it puts the old text back only if the field still holds the applied text, else it says "Changed since: undo not possible" and nothing is written.
7. **Started state needs the window's answer.** `costFlow(body, after)` calls `after()` with no argument and the Run stills check window has no callback at all. Fine to change, but the card can only show "Sent" and the toast text, not a cost breakdown. Ask: the Started line shows the window's own toast text, nothing more.
8. **The frames card opens paid API stills only.** Most of Grace's stills come from the ChatGPT job (free). Not for tonight; ask to note it as a known limit so nobody thinks the card chose paid on purpose.
9. **Apply all bar timing.** Cards post as each seat finishes; the bar must wait for `turn_end` or it jumps while seats still talk. Ask: say "after the turn ends".
10. **Dismiss while the log redraws.** The Room log is redrawn on every poll that brings lines (1.5 s while a turn runs). A half-typed reason would be lost. Ask: say the reason box survives redraws (engineering keeps it in `RM.ui`).
11. **Drawer refresh after Apply.** If the drawer's video prompt box for that shot has unsaved typing, a redraw would throw it away. Ask: when the open drawer has unsaved text, it is not redrawn and the toast says so.
12. **Which files a passage edit may touch.** "a bible, the brief, the story, a treatment" is fine for Grace, but `structure/stills-check-*.md` is also `.md` in the project and editing it would change verdicts. Ask: name the files a passage edit may never touch (the stills checks, anything under media, room, release).

## Part B, drawer

13. **B2 misses chained shots.** In `renderDrawer` the kept clip only shows in the `keeper_still` branch. A chained shot (start from the last frame of the shot before) with a kept clip shows no clip at all on the first screen. Ask: the clip row shows for every shot with a kept clip, whatever the frames branch.
14. **B2 duration.** `loadedmetadata` gives the duration, fine; until it loads, show nothing (no "0.0 s").
15. **B3 wording** is fine. Note for the joint test: jiuweihu4's check rows name versions ("start gpt2, end gpt2"), so the fix can be seen on the real page without writing anything.
16. **B4 (added 02:07 by the coordinator) is not in the spec yet.** Needs: Use as start and Use as end on any still regardless of name; "Start only" (no end frame) as one click with undo; the plan's end_frame text showing start only; the Make clip window saying "start + end" or "start only"; the morph hint when both stills exist.

Verdict: agree with the shape. Items 1 to 4, 6, 13 and 16 must be in the spec before build; the rest are wording.

## Second read (v2, 02:47)

All items are in ux-spec v2. Checked against tech-spec v2: labels, states (new, applying, applied, undone, dismissed, changed since, not applied, started), the Restart line, B4 copy and the "Sends:" line match. Agreed: build.
