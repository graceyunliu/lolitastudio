# Stills check: 罗真与杨也 (2026-12-07)

Claude, from Studio, checked three new start stills (S09, S12, S13, all the `c1` pass) against `shots.yaml`, `scenes.yaml`, the three layout guides in `media/qc/blocking/`, the two approved character masters and their zoomed crops, and the neighbouring shots S08, S10, S11 and S14 in the plan. This project has no `bibles/signatures.md`, so identity was read from the masters alone. Nothing was changed, moved or approved; every verdict below is a recommendation for Grace.

**Result: 0 KEEP, 1 FIX, 2 REDO.**

## Verdicts

| Shot | Still | Shape and framing | Who, where, facing | Direction, sun, geography | Identity and costume | Joins | Verdict |
|---|---|---|---|---|---|---|---|
| S09 | start c1 | 16:9, close up, 50mm feel, eye level, matches the guide: she fills the lower centre close to camera | 罗真 centre, close, back to camera, looking down the flat toward the living room; keyring on the dining table right of centre, several metres deeper | warm practicals through the flat, entrance door at the left edge, clear unblocked sightline from the entrance wall to the table corner as scenes.yaml asks | low nape bun with loose strands reads as the master, but her knit top is cream where the scene 2 look is the dusty rose knit in the master and in S05, S08 and S11 | depth now carries a rack focus, unlike the earlier S09 pass; keyring sits a little right of her sightline axis, which still reads; the fob cannot be resolved at this size, see notes | **FIX** |
| S12 | start c1 | 16:9, medium wide two shot, 35mm feel, eye level, symmetric | 罗真 on the left looking screen right, 杨也 on the right looking screen left, both mid ground; the plan and the guide put 杨也 left and 罗真 right | one ceiling downlight plus a table lamp, entrance door centre, box on the floor between them | 罗真 in a long red outdoor coat with a shoulder bag, 杨也 in a dark overcoat over a crew sweater; the masters give her a bun and the dusty rose homewear and him a brown turtleneck with jeans; neither face reads as its master | breaks the locked axis of 杨也 left and 罗真 right held by S07, S10 and S11; she is away from the wall mark; one large box where S05 sets exactly two kraft boxes | **REDO** |
| S13 | start c1 | 16:9, medium, 40mm feel, eye level, 杨也 centre and close as the guide shows | 杨也 centre, close, facing camera, one box under his left arm, right hand on the door handle at frame right | the open door and the cool corridor with its railing sit behind him and the warm flat is at frame left, so he reads as stepping in from the corridor; the plan has him stepping out of the warm flat with the corridor ahead toward frame left | dark overcoat over a dark crew sweater and dark trousers; scene 2 locks the brown turtleneck and jeans worn in S07, S10 and S12 and shown in the master | the door is already wide open at the start, where the plan opens it during the shot; he opens it with his right hand where the spec says left; the cat at the lower left is a brown tabby, not the cow patterned cat locked in S06 and S14 | **REDO** |

## Fix lines for ChatGPT (attach the still named, then paste the line)

**S09 start c1** (attach `media/stills/S09_start_c1.png`, then `masters/罗真_ref_c1.png`, `media/stills/S05_start_gpt2.png`):

> Edit this image: keep the woman seen from behind, her low bun and loose strands, her pose, the hallway, the dining table, the keyring and every warm lamp exactly as they are, and change her cream knit top to the same dusty rose pink knit sweater she wears in the attached references, horizontal 16:9, no text.

~~~autofix
S09 start c1 | FIX | auto | media/stills/S09_start_c1.png; masters/罗真_ref_c1.png; media/stills/S05_start_gpt2.png | Edit this image: keep the woman seen from behind, her low bun and loose strands, her pose, the hallway, the dining table, the keyring and every warm lamp exactly as they are, and change her cream knit top to the same dusty rose pink knit sweater she wears in the attached references, horizontal 16:9, no text.
S12 start c1 | REDO | auto | - | 杨也 and 罗真 are on the wrong sides of frame against the locked axis, and both wear outdoor coats instead of the scene 2 wardrobe in the masters
S13 start c1 | REDO | auto | - | the cool corridor is behind him so he reads as stepping in rather than out, the door is already open at the start, and he wears an overcoat instead of the locked brown turtleneck and jeans
~~~

## Notes

- All three `c1` stills were made with the layout guide as the only attached reference, according to their sidecar json files. No character master went to the model, which is the likeliest reason S12 and S13 drifted into coats and unfamiliar faces. Both masters, plus `S05_start_gpt2.png` and `S07_start_gpt2.png` for the scene 2 wardrobe, should go with every remake in this scene.
- S12 and S13 from the earlier `gpt2` pass still sit closer to the plan than these `c1` stills on axis, wardrobe and exit direction. The two fixes listed for them in the previous check, the box count in S12 and the cat markings in S13, do not appear to have been applied yet.
- The layout guides are still drawn 9:16 while the project is 16:9, and the figure colours follow the order of names in each shot's blocking, not identity. In the S12 guide the red figure is 杨也 and the blue one is 罗真, and both sit at the frame edges only because the guide is narrower than the real frame.
- S09 still carries the plan contradiction raised last time: the shot spec opens sharp on her face as she turns to look, while the brief's layout line and the guide both put her back to camera. The still follows the layout line. Worth settling before the clip, since the whole shot is a rack focus with no camera move.
- The keyring in S09 `c1` reads as a metal ring with two or three keys; the worn dark brown leather fob locked across S09, S17 and S18 is not readable at this size. Worth a look at full resolution before the clip, because the rack focus ends on this object.
- Light drifts toward night in S09 `c1`: a lit city skyline through the windows and several lamps burning, where scene 2 and scene 3 ask for dusk and a single warm practical. It reads as evening either way, so I did not send it for an edit, but it is warmer and busier than S05, S15 and S18.
- The box count still needs watching: two kraft boxes in S05, one carried in S13 `c1`, which reads, and one large unbranded box on the floor in S12 `c1` where two should be stacked.
