# Stills check: 罗真与杨也 (2026-12-07)

Claude, from Studio, checked the two stills in this run (S12 start c3 and S13 start c3) against the layout guides `media/qc/blocking/S12_view.png` and `S13_view.png`, the brief's layout lines, the shot specs in `shots.yaml` (framing, composition, camera, action, set, locks), the marks and camera geometry in `scenes.yaml`, the neighbouring shots S11, S12, S13 and S14, and the approved masters `masters/罗真_ref_c1.png` and `masters/杨也_ref_c1.png` through the zoomed crops listed in the brief (this project has no `bibles/signatures.md`; the masters alone were used). No top-down maps exist for these shots, so the blocking was read from the camera views plus the marks in `scenes.yaml`. Nothing was changed, moved, made or approved; approvals stay Grace's.

**Result: 0 KEEP, 0 FIX, 2 REDO.**

## Verdicts

| Shot | Still | Shape and framing | Who, where, facing | Direction, sun, geography | Identity and costume | Joins | Verdict |
|---|---|---|---|---|---|---|---|
| S12 | start c3 | 16:9, medium wide two shot, both figures centred left and right with the box between them, reads as 35mm; feet are cut at the bottom edge where the card asks both figures to sit fully inside frame | Reversed against the guide: 罗真 is on the left third and very close to camera, 杨也 is on the right third in the mid ground; the guide and the layout line put 杨也 left in the mid ground and 罗真 right in the far background; she is three quarter looking frame right, he is three quarter looking frame left, so they do face each other but from the wrong sides | Interior scene, one warm practical is the plan; the still has broad even ambient light down a wide corridor with a small lamp mid left; the geography is not the 玄关 of S05, there is no wall for 罗真 to lean on, and the two stacked kraft boxes with the open top and book spines are replaced by one large sealed box standing close to camera | Both faces read as the masters, his heavy brows and hair over the brow, her almond eyes and lower left jaw mole; his brown grey turtleneck and jeans match the 杨也 master; 罗真 is in the camel coat, cream turtleneck and loose hair, which is her scene 1 gallery look, not the scene 2 blush loungewear top and bun shown in the master crop | Breaks the locked axis shared with S07, S10 and S11 (杨也 left, 罗真 right), so the cut from S11 crosses the line; her costume also breaks with S05 through S11; the door seen centre background is light oak, S13 shows a dark wood door | **REDO** |
| S13 | start c3 | 16:9, medium shot, 杨也 centred and close to camera, reads near 40mm, matches the single large centred figure in the guide | 杨也 centre, facing camera, left hand on the door handle at frame right, which fits the brief's layout line; the card asks for a low side tracking shot from behind and slightly to the side | Warm interior with lamp, console and coat hook sits on the camera side, the cool corridor sits behind him through the open door, so he reads as coming in rather than stepping out; the card's落幅 is him crossing out without looking back, which this camera side cannot show | Face, hair and the charcoal brown turtleneck with jeans match the 杨也 master; the cat at the right edge is a grey tabby, the locked cat is the black and white cow pattern | He pulls a hard shell rolling suitcase; the plan has him carrying the two kraft boxes through S06, S07 and S12, and the action is his weight shifting onto the right leg under the boxes; the door and 玄关 geometry also do not match the door seen in S12 | **REDO** |

## Fix lines for ChatGPT (attach the still named, then paste the line)

None this run: both stills are REDO.

~~~autofix
S12 start | REDO | auto | - | the left and right are swapped against the locked axis, 罗真 is nearest camera instead of far, and she wears the scene 1 camel coat and loose hair instead of the scene 2 loungewear and bun
S13 start | REDO | needs Grace | - | the card wants the camera behind and to the side so he steps out without looking back, but the track_exit camera sits outside the door facing him, and he pulls a suitcase instead of carrying the two kraft boxes
~~~

## Notes

- The S12 axis is the main thing to settle. S07, S10 and S11 lock 杨也 left and 罗真 right; this still mirrors it, so the climax two shot would cut across the line from S11.
- 罗真's wardrobe needs watching across scene 2. The master sheet holds two looks: the camel coat with loose hair for the gallery (scene 1) and the blush knit with oatmeal wide trousers and a loose bun for the apartment (scenes 2 and 3). This S12 still used the gallery look.
- The boxes are drifting. The plan has two stacked kraft boxes with the top one open showing book spines, carried by 杨也 from S06 onward. S12 shows one large sealed box standing close to camera and S13 replaces them with a rolling suitcase.
- S13's camera side is a plan contradiction, not a generation slip: `track_exit` at (1.5, 4) sits past the hallway mark, outside the door, while the shot text asks for a tracking shot from behind him. Grace should pick one before the shot is made again.
- The two stills do not share a front door: light oak with a black handle in S12, dark wood with an electronic lock plate in S13. Whichever S05 established should govern both.
- The cat at the right edge of S13 is a grey tabby. The locked cow pattern (black mask over the left eye and ear, large back patch, near black tail, white around the right eye) matters here because the same cat carries S14.
