# Stills check: 罗真与杨也 · 再见 (fresh start) (2026-12-09)

Claude, from Studio, checked one still (S2-08a start c16) against the shot spec in `shots.yaml`, the scene 2 marks, cameras and room look in `scenes.yaml`, the look notes in `bibles/characters.yaml`, the approved masters `masters/luozhen.png`, `masters/yangye.png`, `masters/height_pair.png` with the six zoomed crops, the layout guide `media/qc/blocking/S2-08a_view.png` (no top down map exists for this shot), the set and setup master for the same camera `media/stills/S2-03a_start_c6.png`, and the approved cat still `media/stills/S2-07c_start_c8_fix_c1.png`. Nothing was changed, moved or approved; approvals stay Grace's.

**Result: 0 KEEP, 0 FIX, 1 REDO.**

## Verdicts

| Shot | Still | Shape and framing | Who, where, facing | Direction, sun, geography | Identity and costume | Joins | Verdict |
|---|---|---|---|---|---|---|---|
| S2-08a | start c16 | 16:9, right shape. Wide with big empty floor, the 南宋截景式 negative space the plan asks for, but the camera sits far further back than the approved cam_A_wide master S2-03a, where the same mark reads as a medium shot; the door is small and pushed right of centre instead of filling the centre of frame | Luozhen in the left third, back to the left wall, arms folded, head turned screen right to the door, as the guide and the card ask; the cow cat sits upright, back to camera, facing the door, but out in the middle of the floor rather than at the door as in S2-07c and the mark mark_cat_sit | Scene 2 has no sun entry, it is a dusk interior on the ceiling lamp; here the light is a dark amber wash from an unseen lamp at the far left edge, no ceiling fitting in frame, much deeper and more orange than S2-03a and S2-07c. Screen direction holds, she looks right at the door, the cat looks the same way; the geography does not, the hall opens into a wide floor and the door has moved right | Face is small but the bone structure, loose long dark hair and no rings read as the master; dusty rose knit, oatmeal wide leg trousers and beige slippers match the master full body, though the knit reads pinker and lighter than the mauve grey turtleneck in the approved S2-03a | Door closed after S2-07d is right, and her folded arms carry from S2-01; but the walls, floor, skirting and dressing do not join S2-03a or S2-07c, and the boxes are stacked and closed at the right instead of side by side with one open showing the worn finance books | **REDO** |

## Fix lines for ChatGPT (attach the still named, then paste the line)

None. The single verdict is a REDO, so there is no edit line.

~~~autofix
S2-08a start | REDO | auto | - | ROOM: dark glossy walnut floor, caramel brown walls and dark stained wood skirting and door casing, while the set master S2-03a and the approved S2-07c are light oak floor with off white plaster walls and pale skirting; no shoe rack and no coat hook, and the two kraft boxes are stacked and closed at the right instead of side by side on the floor with one open showing the worn finance hardcovers; also the camera sits much further back than cam_A_wide in S2-03a, so Luozhen on the same mark_luozhen_wall reads as a small full figure down the hall instead of the same medium size as in the master, and the door must sit at frame centre as it does there
~~~

## Notes

- This is take 16 on S2-08a and the room keeps drifting warm, dark and timber heavy. The approved S2-03a (same camera) and S2-07c (same hall, cat) should be attached as references on every regeneration, and the words light oak floor, off white plaster walls, pale skirting, shoe rack, coat hook should be in the prompt as hard requirements.
- The plan contradicts itself on scale and Grace may want to settle it once. `shots.yaml` calls S2-08a a WS at 35mm from cam_A_wide with Luozhen on mark_luozhen_wall, and calls S2-03a an MS at 35mm from the same camera with her on the same mark. From one camera, one lens and one mark she can only be one size. The brief rules that the master wins, so this check treats the master size as right, but if Grace wants the emptier wide she needs either a new mark further down the hall or a separate wider camera in `scenes.yaml`.
- Small continuity drift worth watching across scene 2: her knit reads mauve grey in the approved S2-03a and dusty rose in this take, and the slippers appear here for the first time in the scene although they are in the luozhen master. Not what sends this still back, but worth locking the wording so later takes stop wandering.
- The cat sits too far from the door. In S2-07c it is right beside the door frame on mark_cat_sit; keeping it there also helps the cut to the S2-08b close up.
