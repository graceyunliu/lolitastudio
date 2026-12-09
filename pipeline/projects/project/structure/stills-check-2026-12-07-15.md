# Stills check: 罗真与杨也 (2026-12-07)

Claude, from Studio, checked the nine current start stills for S17 (c2, c3, c4, c5, gpt1 to gpt5) against the S17 card in `shots.yaml` and its Studio decision line, the scene 3 geometry, marks and `insert_hand` camera in `scenes.yaml`, the layout guide `media/qc/blocking/S17_view.png`, the approved masters for 罗真 and 杨也 with the six zoomed crops, and the keyring as it is established in the neighbouring stills S09 and S18. There is no map file for S17 and no `bibles/signatures.md` in this project, so the masters alone were used for identity. Nothing was changed, moved or approved.

**Result: 0 KEEP, 2 FIX, 7 REDO.**

## Verdicts

| Shot | Still | Shape and framing | Who, where, facing | Direction, sun, geography | Identity and costume | Joins | Verdict |
|---|---|---|---|---|---|---|---|
| S17 | start c2 | 16:9 but a medium close two layer shot, not the extreme close insert; camera well above table height | 罗真 fills the left half with her whole face in frame; a second 罗真 stands against the wall in the right background | Light is cool and flat across a pale wall; no single warm lamp, the room behind is bright not dark | Scene 1 camel coat and white rollneck, long loose hair; the background double wears the scene 2 knit | Breaks the plan outright (no face was wanted) and contradicts S15 and S16 where she is alone | **REDO** |
| S17 | start c3 | 16:9, medium close shot with the table edge low; not an insert at table height | 罗真 left of frame with her full face; the same duplicated 罗真 standing at the right rear | Cool grey wall with a hard window patch; warm single source of scene 3 missing | Camel coat again, loose hair, keyring with two keys and a brown fob | Same duplicate figure problem; cannot cut with S16 or S18 | **REDO** |
| S17 | start c4 | 16:9, medium shot of head and torso, camera above the table looking down | 罗真 centred, face and both shoulders in frame, hand reaching from the left | Warm low key, dark room behind, window slats at the right; geography acceptable | Dusty rose knit is right for scenes 2 and 3; hair loose rather than the bun of the master and of S05 and S12 | The plan asks for hand and wrist only with the head above the top edge, so it does not join S18 as an insert | **REDO** |
| S17 | start c5 | 16:9, medium close shot, camera above table height | 罗真 right of frame, full face, left arm reaching across to the keyring | Warm interior, dark background; readable geography | Scene 1 camel coat and white rollneck, wrong timeline wardrobe; loose hair | Face in frame and wrong costume break both the plan and scene 2 and 3 continuity | **REDO** |
| S17 | start gpt1 | Vertical 9:16; the project and this brief are 16:9 | Hand and wrist hovering, shoulder and a strand of hair at the top left corner | Camera at table height, warm lamp behind, dusk window at the right rear, room dark | Dusty rose knit cuff, no jewellery, keyring with two keys and a tan leather fob | Content is close to the plan, but the shape alone stops it cutting into a 16:9 timeline | **REDO** |
| S17 | start gpt2 | 16:9, wide medium shot of a whole dining corner, camera above the table | 罗真 left of frame, full face and torso, reaching to the keyring at centre right | Warm ceiling lamp, entry door and window visible; the room behind is bright | Dusty rose knit and a low bun, correct for scenes 2 and 3 | Not an insert at all; reads as a second version of S16 rather than S17 | **REDO** |
| S17 | start gpt3 | 16:9, extreme close insert, camera at table height, keyring and hand slightly off centre | Hand and wrist only, entering from the left as the layout guide puts her mass; head out of frame; a clear gap above the keyring, no contact | Warm light from the right, room falling to near black, table corner at the lower left | Dusty rose knit cuff reading slightly pinker than the master, no jewellery, no face to check | The keyring carries the worn dark leather fob and metal ring but no keys, where S09 and S18 both show two brass keys on the ring | **FIX** |
| S17 | start gpt5 | 16:9, extreme close insert, camera at table height, keyring and hand off centre to the left | Hand and wrist only entering from the upper left, head out of frame, clear gap above the keyring | Warm lamp visible at the top left as the single practical source, room behind dark, table corner at the lower left | Dusty rose knit cuff, no jewellery; the near side thumb reads as her left hand where the plan says right | Same keyring as gpt3 and missing the two keys that S09 and S18 establish | **FIX** |
| S17 | start gpt4 | 16:9, extreme close insert at table height, framing itself is right | Hand and wrist enter from the right of frame with the keyring at the left, the mirror of the layout guide; the hand sits beside rather than over the ring | Background wall, chair and vase are clearly lit, so the brightness gap no longer lands on hand and keyring | Dusty rose knit cuff, no jewellery | Wrong side of frame against S16 and the guide, and the keys are missing from the ring; more than one change | **REDO** |

## Fix lines for ChatGPT (attach the still named, then paste the line)

**S17 start gpt3** (attach `media/stills/S17_start_gpt3.png`, then `media/stills/S18_start_gpt1.png`):

> Edit this image: keep the hovering hand, the pink knit cuff, the table corner, the lighting and the framing exactly as they are, and add two worn brass keys hanging from the metal ring beside the leather fob, lying flat on the table and catching the same warm highlight, matching the keyring in the reference, horizontal 16:9, no text.

**S17 start gpt5** (attach `media/stills/S17_start_gpt5.png`, then `media/stills/S18_start_gpt1.png`):

> Edit this image: keep the hovering hand, the pink knit cuff, the lamp, the table corner and the framing exactly as they are, and add two worn brass keys hanging from the metal ring beside the leather fob, lying flat on the table and catching the same warm highlight, matching the keyring in the reference, horizontal 16:9, no text.

~~~autofix
S17 start c2 | REDO | auto | - | a second 罗真 stands against the wall behind her and she wears the scene 1 camel coat with her whole face in frame
S17 start c3 | REDO | auto | - | the same duplicated 罗真 in the background, camel coat, and a medium shot instead of a table height insert
S17 start c4 | REDO | auto | - | medium shot with her face and torso in frame; the plan wants hand and wrist only with the head above the top edge
S17 start c5 | REDO | auto | - | scene 1 camel coat and her full face fill the frame, wrong wardrobe and wrong framing for the insert
S17 start gpt1 | REDO | auto | - | the frame is vertical 9:16 and this project is 16:9
S17 start gpt2 | REDO | auto | - | wide medium shot of her face, the entry door and the window, not the table height insert
S17 start gpt4 | REDO | auto | - | the arm enters from the right with the keyring at the left, mirrored against the layout guide, and the room behind is lit instead of dark
S17 start gpt3 | FIX | auto | media/stills/S17_start_gpt3.png; media/stills/S18_start_gpt1.png | Edit this image: keep the hovering hand, the pink knit cuff, the table corner, the lighting and the framing exactly as they are, and add two worn brass keys hanging from the metal ring beside the leather fob, lying flat on the table and catching the same warm highlight, matching the keyring in the reference, horizontal 16:9, no text.
S17 start gpt5 | FIX | auto | media/stills/S17_start_gpt5.png; media/stills/S18_start_gpt1.png | Edit this image: keep the hovering hand, the pink knit cuff, the lamp, the table corner and the framing exactly as they are, and add two worn brass keys hanging from the metal ring beside the leather fob, lying flat on the table and catching the same warm highlight, matching the keyring in the reference, horizontal 16:9, no text.
~~~

## Notes

- The keyring is the locked prop across S09, S17 and S18. S18 shows a split ring with two brass keys and a small dark leather fob with pale stitching, and S09 shows keys on the table corner. All three hand inserts (gpt3, gpt4, gpt5) drop the keys and keep only ring and fob, which is why they carry a fix rather than a keep.
- Handedness: the shot decision asks for her right hand. In gpt5 a thumb sits on the near side of the hand, which reads as the left hand. In gpt3 no near side thumb is visible, which is what the right hand looks like from this angle. If the right hand is to be taken strictly, gpt3 is the better base of the two.
- `scenes.yaml` gives every camera, including `insert_hand`, `aspect: '9:16'`, while `project.yaml` and this brief are 16:9. gpt1 came back vertical. Worth correcting in the plan so it does not recur.
- The whole c series puts her face in frame and two of them (c2, c3) generate a second 罗真 standing in the background. None of them follow the S17 decision of a hand only insert, so none are salvageable by one edit.
- Wardrobe drift: c2, c3 and c5 dress her in the scene 1 camel coat and white rollneck. Scenes 2 and 3 are the dusty rose knit of the master. Only c4, gpt2 and the three hand inserts have the right sleeve.
- The S17 layout guide is a flat block diagram with no figure detail. All it settles is the 16:9 shape and that her mass sits on the left of frame, close to camera. That is the basis for calling gpt4 mirrored; if Grace wants the arm entering from the right, the guide and the mark need changing first.
