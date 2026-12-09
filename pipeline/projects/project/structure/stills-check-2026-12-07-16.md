# Stills check: 罗真与杨也 (2026-12-07)

Claude, from Studio, checked the one still listed in the brief for S17 (`S17_start_gpt5_fix_c1.png`, the new still made from the earlier fix line) against the S17 entry and decision line in `shots.yaml`, the scene 3 marks, camera and lighting in `scenes.yaml`, the layout guide `media/qc/blocking/S17_view.png`, the approved character master `masters/罗真_ref_c1.png` with its three zoomed crops, and the neighbouring shots S16 and S18 (including the existing S18 keyring stills, read for prop continuity only). Nothing was changed, moved, made or approved; approvals stay with Grace.

**Result: 1 KEEP, 0 FIX, 0 REDO.**

## Verdicts

| Shot | Still | Shape and framing | Who, where, facing | Direction, sun, geography | Identity and costume | Joins | Verdict |
|---|---|---|---|---|---|---|---|
| S17 | start gpt5 fix c1 | 2048x1152, horizontal 16:9, no text; extreme close insert on a long lens, viewpoint essentially at tabletop height with the table edge read almost edge-on, hand and keyring sit a little off centre as the plan asks | Only the right hand and wrist, entering from the upper left, palm down, fingers draped over the table corner; a clear visible gap under every fingertip, nothing touches the keyring; no face, the head is out of frame above the top edge | Warm evening lamp from the left, lampshade visible as a soft glow in the upper left, the rest of the room falling to near dark; the keyring and the hand are the single brightest patch, narrow bright line on the metal ring, the leather fob stays low matte, which is the brightness gap the composition line asks for | Dusty rose ribbed knit cuff reading as the scene 2 and 3 loungewear in the master crops, no rings, no bracelet, no watch, bare natural nails, skin tone consistent with the master under warm light | Picks up the end of S16, her head lowering to the keyring on the table corner, with the same corner and the same warm lamp key; two worn brass keys now hang from the ring beside the fob, as the earlier fix line asked, so the bunch matches S18 gpt1 in metal and key count; carries forward to S18 as the last lit object | **KEEP** |

## Fix lines for ChatGPT (attach the still named, then paste the line)

None this run.

~~~autofix
~~~

## Notes

- The earlier fix landed: the keys are present, flat on the table, hanging from the ring, catching the same warm highlight, and the framing, cuff, lamp and table corner are unchanged from `S17_start_gpt5.png`.
- The keyring object still drifts across the three shots that lock it. S17 now has a wide rounded rectangular dark leather fob; `S18_start_gpt1.png` has a narrow rectangular leather fob; `S18_start_c1.png` has a round metal disc instead of leather; the keys in `S09_start_c1_fix_c1.png` are too small on screen to settle anything. S17 is the one that matches the written prop in `scenes.yaml` (small metal ring, two to three keys, visibly used dark leather fob), so it is the natural reference, but choosing the object is a design call and S18 is not in this brief. Worth Grace picking one and treating it as the prop master before S18 is remade, since episode 2 reuses it.
- `media/qc/blocking/S17_view.png` carries only flat colour blocks and the label "S17 camera view 85mm", with no hand, keyring, table or mark drawn, and there is no `S17_map.png`. For this insert the guide gave nothing to check against, so the blocking was judged from the scene 3 marks, the camera entry `insert_hand` and the shot decision line.
- `scenes.yaml` still records `aspect: '9:16'` on every camera, including `insert_hand`, while `project.yaml` and this brief are 16:9. The still is correctly 16:9; the stale field in `scenes.yaml` is worth cleaning so it does not mislead a later run.
- The viewpoint sits a touch above the tabletop rather than exactly level with it, enough that a little of the table surface shows behind the keys. It reads as the planned table height insert and does not hurt the untouched gap, so it is not a fix.
