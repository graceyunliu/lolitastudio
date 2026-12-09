# Stills check: 罗真与杨也 (2026-12-07)

Claude, from Studio, checked the one current still for S17 (`media/stills/S17_start_c4.png`) against the shot card in `shots.yaml` (framing, composition, camera, action, locks, and the Studio decision of 2026-12-07), the scene 3 geometry, marks, camera `insert_hand` and lighting in `scenes.yaml`, the blocking guide `media/qc/blocking/S17_view.png`, the neighbouring shots S16 and S18, and the approved master `masters/罗真_ref_c1.png` through the zoomed crops listed in the brief. Nothing was changed, moved or approved; approvals stay with Grace.

**Result: 0 KEEP, 0 FIX, 1 REDO.**

## Verdicts

| Shot | Still | Shape and framing | Who, where, facing | Direction, sun, geography | Identity and costume | Joins | Verdict |
|---|---|---|---|---|---|---|---|
| S17 | start c4 | 16:9 as the project asks, but the framing is a medium close-up of head, shoulders and arm, not the 特写/大特写 insert the card asks for; the camera sits well above the table looking down, not at table height as `insert_hand` sets it (height 0.9) | 罗真 fills the upper half of frame with her whole face; the card and the Studio decision say only her right hand and the keyring, no face; her right hand does hover with a readable gap, up and to the left of the ring rather than directly over it | Table corner and warm highlight read correctly and the brightest patch is the metal ring plus her hand; the ambient is wrong for the scene though, a daylight window with blind stripes glows on the right while scene 3 is evening interior with the warm lamp dominant and only a cool dusk edge; no sun bearing applies, interior | Hair hangs long and loose, which is the scene 1 present-day look; scene 2 and 3 lock the low bun seen in the loungewear master crop; the dusty pink knit top matches the scene 2 loungewear and the hand carries no jewellery as locked | Keyring reads as metal ring, two keys and a worn leather fob, matching the scene 3 prop note; it does not match the round metal disc fob in the existing S18 still, so one of the two will have to give; a face this size also breaks the cut from S16, whose end is her head lowering toward the table | **REDO** |

## Fix lines for ChatGPT (attach the still named, then paste the line)

None. The one still is a REDO.

~~~autofix
S17 start | REDO | auto | - | the camera is above the table and her whole face fills the upper frame; the card and the decision want an extreme close insert at table height showing only her right hand hovering over the keyring, no face, and the scene 2 low bun rather than loose hair
~~~

## Notes

- The keyring prop is the real cross-shot risk. S17_start_c4 shows the worn leather fob that `scenes.yaml` describes for scene 3 and that S09, S17 and S18 all lock to the same object; the current S18 still has a plain round metal disc instead. Whichever one is kept, the other needs remaking, and the choice carries into episode 2.
- The blocking material for this shot is thin: `media/qc/blocking/S17_map.png` does not exist, and `S17_view.png` is degenerate, the subject block overflows the left two thirds because at 85mm the dining table mark sits about two metres from the camera. The guide cannot tell anyone how much of her should be in frame, which is probably why the generator kept her face in.
- Lighting drift to watch across scene 3: this still reads as a neutral daylight room with a bright blind-striped window, while S15 reads as a warm evening interior with a dusk window. Scene 3 asks for the warm lamp to dominate with only a cool edge, so the remake should match S15, not this one.
