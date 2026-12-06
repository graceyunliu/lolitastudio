# Room proposals you can act on: UX spec

Author: 🖌️ Product designer. Version 2, 2026-11-28 02:35 (New York); version 1 02:00. Reviewed by 🛠️ Lead engineer (review-of-ux-spec.md); see "Changes after review" at the end.

## The problem, in Grace's words and screenshots (Nov 28, 01:47 to 01:48)

Grace: "can someone update the prompts for the clips generation with these new untested moves". The Producer answered "no seat can write files directly; this is a proposal", the Cinematographer described the moves in one long sentence, and Studio showed a faint line: "2 proposals noted: Producer, task S04, S05, S07, S08; Cinematographer, task Update shots.yaml motion text...". Nothing happened until the chair in her Claude chat wrote the four prompts by hand (HISTORY 01:55). At 01:22 the same thing happened with "can someone go create one [still]".

Goal: when a seat proposes a change, Grace sees the exact change under the seat's bubble and makes it happen with one click. Seats still never write on their own.

## Principles

1. One card per change, under the bubble of the seat that proposed it. Compact: two lines closed, details folded.
2. Apply does exactly what the card says. A text card writes text. A make card only opens Studio's usual window with the cost; nothing is spent from the card.
3. Never apply blindly: if the text changed since the seat read it, the card says so and shows what is there now.
4. Plain words. Grace never sees "proposal kind", JSON, field ids or file paths unless she opens the details.
5. No new pages, no new tabs. Everything happens in the Room column and the windows Studio already has.

## Two kinds of card

### Edit card (text changes)

What it can change: one text field of one shot in shots.yaml, or one passage in a project text file (a bible, the brief, the story, a treatment: `.md` or `.txt` inside the project folder; never a stills check, never anything under media, room or release).

| Field in shots.yaml | Card says |
|---|---|
| motion_prompt | motion prompt |
| camera | camera |
| framing | framing |
| composition | composition |
| subject_action | action |
| start_frame | start frame text |
| end_frame | end frame text |
| emotion | feeling |
| set (only when it is text) | set |
| sfx | sound |
| beat | beat title |
| lyric | lyric |
| notes | notes |

Never from a card: id, time, seconds, tier, model, status, join, transition_out, refs, locks, blocking, keeper and frame-file fields. "start frame text" and "end frame text" say "text" on purpose: START and END on the drawer's pictures are the stills.

Closed (default):

```
 ✏️ S04 · motion prompt                                  🎥 Cinematographer   [New]
 Rack focus from her fox-fire to his lit face as he kindles the ember, inside the arc...
 [Apply]  [Dismiss]  Show change
```

- Line 1: icon, target in plain words ("S04 · motion prompt", or "Girl bible · costume passage" shown as the file's name), who proposed it (avatar and name, small), state chip.
- Line 2: the new text, at most two lines, cut with "...". Words that are new compared with the current text are underlined in the accent colour.
- Line 3: buttons. Apply is the primary button. "Show change" is a text link.

Open (after "Show change"):

```
 Now:  Slow arc around the pair as she raises the fox-fire.          (removed words struck through)
 New:  Rack focus from her fox-fire to his lit face as he kindles... (added words underlined)
 Why:  Grace waived the one-new-move cap; untested, watch whether the focus pull lands on his face.
 shots.yaml, S04, motion_prompt                                     (13 px, grey)
```

### Make card (anything that makes something)

```
 🎞️ Clips for S04, S05, S07, S08                          👔 Producer   [New]
 Opens the Make clip window with the cost first. Nothing is spent until you confirm there.
 [Open Make clip…]  [Dismiss]
```

| Proposal | Button | Opens |
|---|---|---|
| start stills for a shot | Open frames… | the frames window (cost first), start stills |
| end still for a shot | Open frames… | the frames window, end still |
| clips for one or more shots | Open Make clip… | the Make clip window (cost first) |
| a beat take | Open Make clip… | the beat take window (cost first) |
| a stills check | Open stills check… | the Run stills check window |

When Grace confirms the spend in that window, the card becomes "Started 02:20" with the window's own toast text (for example "Sent 4 clips"). Known limit: the frames card opens the paid API frames window; the free ChatGPT job is still started from the Shots tab. If she closes the window, the card stays New.

## Several cards in one turn

When a turn has two or more edit cards that are New, a bar sits at the end of the turn, after the faint passed line:

```
 4 edits ready   [Apply all 4]
```

The bar shows only after the turn ends (no more cards can come). Apply all applies the cards one after another, top to bottom. Make cards are never part of Apply all (each needs its own cost window). If some fail or are out of date, the rest still apply, and the toast says so: "Applied 3. S07 changed since it was proposed: check its card."

## States

| State | Chip | Card shows | Buttons |
|---|---|---|---|
| New | New (accent) | target, new text, who | Apply, Dismiss, Show change |
| Applying | Applying… (grey) | same, buttons disabled | none |
| Applied | ✓ Applied 02:14 (green) | one line: "✓ Applied 02:14 · S04 motion prompt · Cinematographer" | Undo, Open shot (edit cards on a shot) |
| Undone | Undone 02:16 (grey) | one line: "Undone 02:16 · S04 motion prompt" | none |
| Dismissed | Dismissed (grey) | one line: "Dismissed · S04 motion prompt · 'too busy for 3 s'" | none |
| Out of date (stale) | Changed since (amber) | the card opens by itself and shows "Now" (the text in the file today) against "New" | Apply anyway, Dismiss |
| Failed | Not applied (red) | the reason in plain words, and "Nothing changed." | Try again, Dismiss |
| Started (make cards) | Started 02:20 (green) | one line with the window's result | none |

"Undo" on an applied card puts the old text back, only if the field still holds the text the card wrote; if it changed again since, the card says "Changed since it was applied: undo not possible." and nothing is written.

Two cards on the same field in one turn: after the first is applied, the second shows Changed since (the field now holds the first card's text). That is intended.

"Apply anyway" replaces today's text with the seat's text. It is a secondary button and only shows on an opened stale card, so Grace has seen what she is replacing.

## After Apply

- The card closes to its one-line Applied form.
- A Studio line in the Room: "Grace applied Cinematographer's edit: S04 motion prompt." Seats see it next turn.
- Toast: "Applied: S04 motion prompt." (for a motion prompt: "Applied: S04 motion prompt. The next clip uses it.")
- The board and the shot drawer show the new text the next time they draw (Studio reloads the project after Apply). Exception: if the open drawer is that shot and its video prompt box has unsaved typing, the drawer is left alone and the toast adds "The open drawer has unsaved text, so it was not refreshed."
- The change is written in the project's change log (`room/changes.md`): when, what, who proposed it, why, where the old text is kept.

## Dismiss

Click Dismiss: the button row becomes a one-line field "Why not? (optional)" with [Dismiss] and [Cancel]. Enter dismisses, Esc cancels. A half-typed reason survives the Room redrawing while seats talk. The reason (up to 120 characters) shows on the dismissed card and the seats see it next turn, so they do not propose the same thing again.

## Proposals Studio cannot use

Cards come only under a posted bubble. A seat whose reply became PASS (not the owner, or a repeat) gets no cards; its proposals stay in the faint line as "Proposal noted: ...", as today. A second seat proposing exactly the same edit in the same turn gets no second card; the faint line says "Producer proposed the same edit."

A proposal that names a shot that does not exist, a field that is not text, a file outside the project, or text that is already there, gets no card. It goes into the faint line under the turn: "Proposal from Editor could not be used: shot S14 does not exist." Other proposal kinds that are not edits or makes (task, gate, version and so on) stay as today: "Proposal noted: ..." in the faint line.

## What the seat must output

The seat's bubble stays two sentences. It says what it changed in plain words and points at the cards: "I wrote the four moves as edits below; S07 now drifts back to land on the approved end still." It never says "no seat can write files" or "this is a proposal": the card is the proposal.

For each change, the seat adds one item to `proposals` (up to 6 a reply):

- A shot field: `{"kind": "edit", "args": {"shot": "S04", "field": "motion_prompt", "text": "<the whole new text>"}, "why": "<one line>"}`. The whole new text, never a description of it.
- A passage in a project text file: `{"kind": "edit", "args": {"file": "bibles/girl.md", "find": "<the exact passage as it is now>", "text": "<the passage as it should be>"}, "why": "..."}`.
- Make: `{"kind": "frames", "args": {"shot": "S02", "end": false}}`, `{"kind": "clips", "args": {"shots": ["S04", "S05"]}}`, `{"kind": "beat", "args": {"beat": "B03"}}`, `{"kind": "stillscheck", "args": {}}`.

Untested moves stay welcome (house rules): the why line says "untested" and what to watch in the first take.

## Copy

| Where | Text |
|---|---|
| Edit card target | "S04 · motion prompt", "S02 · start frame text", "girl.md · passage" |
| Make card line 2 | "Opens the Make clip window with the cost first. Nothing is spent until you confirm there." (frames: "Opens the frames window with the cost first..."; stills check: "Opens Run stills check. It runs on your Claude plan; nothing is billed.") |
| Apply all bar | "N edits ready" [Apply all N] |
| Stale | "Changed since this was proposed. Now:" |
| Failed | "Not applied: <reason>. Nothing changed." |
| Dismiss field | placeholder "Why not? (optional)" |
| Room line | "Grace applied <Seat>'s edit: <target>." / "Grace started <Seat>'s <what>: <result>." |
| Old Studio running | Apply is disabled, line: "Restart Studio from the Dock to apply." |
| Undo not possible | "Changed since it was applied: undo not possible." |
| Toasts | "Applied: <target>." / "Applied N." / "Applied N. <target> changed since it was proposed: check its card." / "Dismissed." |

## Layout

- Cards sit in the bubble column, indented to the bubble text (past the 40 px avatar), max width the same as a bubble.
- Card text 15 px, line 1 and meta 13 px; buttons are the existing `btn small`. At Grace's 160% zoom (1890 CSS px window, Room column about 1200 px) a closed card is three lines and the buttons never wrap.
- Cards use the sunk panel colour with a 3 px left border in the state colour (accent New, green Applied or Started, amber stale, red failed, grey dismissed).

## Part B: shot drawer fixes (Grace, 01:59, screenshot of the drawer's first screen)

Added to this spec at the coordinator's request at 03:05; same review and joint test as the Room work.

### B1. Undo on the kept clip

Today the first screen shows Start frame and End frame with "undo" and the Kept clip with none; the Clips section has undo on the kept card. The kept clip in the first screen gets the same undo button (`data-a="unset" data-field="keeper_clip"`), so both places behave the same. Toast after it: "Undone" (as today for the frames).

### B2. Start, End and the clip read at a glance

Problem: three look-alike pictures in a row; the clip shows its poster frame with a small grey "Kept clip" caption. Grace "can't tell which is start and end frames and which is video".

Layout (first screen, a shot with frames and a kept clip):

```
 FRAMES
 [START]──────────┐   →   [END]────────────┐
 │  still        │        │  still        │
 └───────────────┘        └───────────────┘
 S04_start_gpt2.png undo   S04_end_gpt2.png undo

 KEPT CLIP
 ┌═════════════════════════════┐
 ║  ▶            [CLIP] [5.0 s] ║      (dark frame, play button in the middle)
 └═════════════════════════════┘
 S04_seedance2_t1.mp4 undo
```

- Each still has a corner tag on the picture: "START" and "END" (small caps, solid background), and a "→" between the two when both are there. The file name moves to the caption with undo.
- The clip gets its own row under the frames with a small heading "Kept clip". The video has a dark 3 px frame (not the thin grey line the stills have), a round play button in the middle (it plays on hover as today, or on click to zoom), a "CLIP" tag top left and the duration bottom right ("5.0 s", read from the video).
- Same sizes as today, so the first screen does not grow: stills keep their height; the clip row uses the same max height.
- With only a start frame: START tag alone, no arrow. With no kept clip: no clip row. Text-to-video shots (no frames): the clip alone, with the same frame and tags. A chained shot (starts from the shot before's last frame) with a kept clip shows the clip row too (today it shows no clip at all).
- The duration badge appears when the video has loaded its length; never "0.0 s".

### B3. Stills-check line

The line "a newer still came in after the check" must only show when a still really came in after the check (a new file or a file whose picture changed), never because a file's date was touched. No visual change; the wording stays.

### B4. Choose what the clip starts and ends on (Grace, 02:07)

Problem: Grace wanted jiuweihu4 S05 to start from its END still and have no end frame: start and end stills that do not match make Seedance morph the scene to reach the end (S05 v1: the cliff reshaped, the moon jumped right and back). Studio offers "Use as start" only on start-named stills and "Use as end" only on end-named ones, and has no way to say "no end frame".

1. **Any still can be the start or the end.** Every still that is not in use (candidates on the first screen, Other versions) shows both buttons: "Use as start" and "Use as end". The one that fits the file name comes first (and is the main button while picking); the other is a ghost button. "Use as end" shows once a start is set. Choosing as start the still that is now the end (or the other way round) moves it: toast "S05_end_gpt1.png is now the start (it was the end)."
2. **Start only, one click.** On the first screen, under the frames, when a start is set:
   - With an end still: one meta line and a button: "If the two stills don't match closely, the model may morph the scene to reach the end; try start only. [Start only]"
   - With no end still yet but the plan wants one: "[Start only] (no end frame)" next to the end slot, so Grace can skip making an end.
   Start only clears the end still (it goes back to the candidates), and writes the plan's end frame text as "none: start only (set in Studio <date>)"; the old text is kept and comes back on undo. Toast: "S05 is start only: the next clip starts on the start still and runs free."
3. **How start only looks.** The END slot becomes a dashed box with "No end frame. The clip starts here and runs free." and an "Add an end frame" link (undo: puts the old end frame text back; then Grace picks an end as usual). The drawer's Plan section shows the end frame text "none: start only ...". Shots already written as "none: ..." in the plan (S05 tonight: "none: first frame only ...") look the same.
4. **The Make clip window says what it sends**, one line under the model, for one shot: "Sends: start still S05_end_gpt1.png and end still S05_end_gpt2.png" / "Sends: start still S05_end_gpt1.png only (no end frame)" / "Sends: text only (no stills)". For several shots, each row ends with "start + end", "start only" or "text only". It comes from the same rule the clip uses.

Copy:

| Where | Text |
|---|---|
| Morph hint | "If the two stills don't match closely, the model may morph the scene to reach the end; try start only." |
| Button | "Start only" |
| End slot when start only | "No end frame. The clip starts here and runs free." + "Add an end frame" |
| Toast | "S05 is start only: the next clip starts on the start still and runs free." / "End frame text back; pick an end still." |
| Make clip | "Sends: start still X and end still Y" / "Sends: start still X only (no end frame)" / "Sends: text only (no stills)" |

### B5. Another take is always reachable (Grace, 02:14)

Problem: jiuweihu4 S07 has a clip (S07_v1), its end still was cleared, and the plan still names an end still. The drawer's step is "pick the end frame", which shows no clip button, and "Make another take…" only ever lives in the first screen's action row, never in Clips, where she is looking at the take she dislikes. She had no way to make another video.

1. Once a shot has a start frame (or is text to video), a missing end frame never hides the clip button. The step line still says "Next: pick the end frame." and the first screen's actions add a plain "Make another take…" (or "Make clip…" when there is no clip yet) next to it; the Make clip window then says "Sends: start still ... only (no end frame)".
2. At the bottom of Clips, next to the takes, always: "Make another take…" (or "Make clip…"), with the same window. Not for shots made as part of a beat (they keep "Made as part of beat B03").

## Changes after review (v2, 02:35)

From review-of-ux-spec.md (Lead engineer): 1 cards only under posted bubbles, passed replies stay "noted"; 2 and 3 field table with "start frame text" and "end frame text", never-editable list; 4 no seconding, duplicate goes to the faint line; 5 two cards on one field said; 6 Undo on applied cards with the stale rule in reverse; 7 Started shows the window's toast; 8 frames card known limit; 9 Apply all bar after the turn ends; 10 dismiss reason survives redraws; 11 no drawer redraw over unsaved typing; 12 never-touch files named; 13 clip row for chained shots; 14 no "0.0 s"; 16 B4 added. From review-of-tech-spec.md item 11: the "Restart Studio from the Dock to apply" state.

v2.1 (02:20, coordinator's 02:14 item): B5 added; Lead engineer read it against the step code (`drawerStep` pickend and makeend returned `clip: ""`) and agreed.
