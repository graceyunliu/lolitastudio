# Stills check: 罗真与杨也 (2026-12-07)

Claude, from Studio, checked three start stills (S09 after its edit, S12 and S13 in the new `c2` pass) against `shots.yaml`, `scenes.yaml`, the three layout guides and maps in `media/qc/blocking/`, the two approved character masters with their zoomed crops, and the neighbouring shots S08, S10, S11 and S14 in the plan. This project has no `bibles/signatures.md`, so identity was read from the masters alone. Nothing was changed, moved or approved; every verdict below is a recommendation for Grace.

**Result: 1 KEEP, 0 FIX, 2 REDO.**

## Verdicts

| Shot | Still | Shape and framing | Who, where, facing | Direction, sun, geography | Identity and costume | Joins | Verdict |
|---|---|---|---|---|---|---|---|
| S09 | start c1 fix c1 | 16:9, close back view at 50mm feel, eye level, figure centred and close as the guide shows | 罗真 centre, close to camera, back to camera, head and shoulders filling the near frame | warm entry and table lamps indoors, cool city dusk through the far windows, dining table and keyring at frame right along her sightline, entry door at far left | low bun with loose strands and dusty rose knit now match the scene 2 wardrobe in the master; the earlier cream top is gone; face not visible from behind | wardrobe and bun carry from S08 and S11; keyring sits on the table corner it must keep for S16, S17 and S18 | **KEEP** |
| S12 | start c2 | 16:9, but not the centred symmetric two shot the spec asks for: 罗真 is huge in the near foreground and cut at the bottom edge, 杨也 is small and far | sides are swapped against the locked axis: 罗真 left and close looking frame right, 杨也 right and deep looking frame left, where the plan and the guide put 杨也 left and 罗真 right at the same distance | warm pendant over the entrance door at centre back, warm lamp left, corridor light right; one big sealed box standing in the middle of the floor instead of two kraft boxes stacked by the door | 杨也 reads as the master in brown turtleneck and jeans; 罗真 wears her scene 1 tan coat with long loose hair, not the bun, dusty rose knit and beige trousers locked for scene 2 | breaks the 杨也 left and 罗真 right axis held by S07, S10 and S11; her wardrobe jumps back to scene 1; the box count does not match S05 | **REDO** |
| S13 | start c2 | 16:9, medium at 40mm feel, eye level, figure centred and close as the guide shows | 杨也 centre, close to camera, facing camera, left hand on the open door at frame right | the cool corridor with its railing sits behind him through the doorway and the warm interior is on the near left, so the camera reads as inside the flat and his way out is frame right; the plan puts the camera in the corridor with the warm interior behind him and has him exit frame left | face, thin build, hair over the brows, brown turtleneck and jeans all match the master | he carries a hard leather briefcase where scene 2 is built on the last two kraft boxes from S05, S06, S07 and S12; door hardware does not match the entry door in S09 or S12 | **REDO** |

## Fix lines for ChatGPT (attach the still named, then paste the line)

No FIX stills this run.

~~~autofix
S12 start | REDO | auto | - | 杨也 and 罗真 are on the wrong sides against the locked axis, she is huge in the near foreground instead of symmetric with him, and she wears her scene 1 coat and loose hair instead of the scene 2 bun and dusty rose knit
S13 start | REDO | auto | - | the cool corridor is behind him and the warm interior beside the camera, so he reads as facing into the flat with his exit at frame right, where the plan shoots from the corridor and has him exit frame left, and he carries a briefcase instead of the two kraft boxes
~~~

## Notes

- The S09 edit landed: the top is now the dusty rose knit of the master and nothing else in the frame moved.
- S09 keyring: at this size I can read a metal ring and keys but cannot tell whether the worn dark brown leather fob is there. S18 gpt1 sets the prop as a silver split ring, two keys and a worn dark brown leather fob with one stud, and the rack focus ends on this object. Worth a look at full resolution before the clip.
- S09 still carries the plan contradiction from the earlier checks: the shot spec opens sharp on her face as she turns to look, while the layout line and the guide put her back to camera. The still follows the layout line. Worth settling before the clip, since the shot is a rack focus with no camera move.
- S12 card contradicts itself. `shots.yaml` asks for a centred symmetric two shot with both figures the same size, and by the marks both stand about 8.3 metres from the camera, but the layout line sent to the model puts 罗真 in the far background. That line is the likeliest reason she keeps landing at a different depth from him.
- Both remakes attached the two masters, which is an improvement, but the 罗真 master leads with her scene 1 tan coat and long loose hair, and that is exactly what came back in S12. Every scene 2 remake should also carry `media/stills/S05_start_gpt2.png` and `S07_start_gpt2.png`, and name the bun, the dusty rose knit and the beige trousers in words.
- S13 was given no box reference at all, only the master and the guide, and the model invented a briefcase. The remake should attach the same scene 2 stills and name two stacked kraft paper boxes with worn tape.
- The entry door drifts across the three stills: dark metal with several locks in S09, mid wood with a lever handle in S12, dark wood with a brass plate in S13. Scene 2 and scene 3 share one door, and S14 holds on it closed.
- The layout guides are still drawn 9:16 while the project is 16:9, and every camera in `scenes.yaml` still carries `aspect: '9:16'`. Figure colours in the guides follow the order of names in each shot's blocking, not identity.
