# Stills check: 罗真与杨也 (2026-12-07)

Claude, from Studio, checked the one still listed in the brief (S17 start c2) against the S17 card in `shots.yaml` (framing, composition, camera, action, locks and the Studio decision line of 2026-12-07), the scene 3 geometry, marks, cameras and lighting in `scenes.yaml`, the camera view guide `media/qc/blocking/S17_view.png` (no `S17_map.png` exists in the project), the approved master `masters/罗真_ref_c1.png` with its three zoomed crops, and the neighbouring shots S16 and S18 plus the existing stills `media/stills/S09_start_c1_fix_c1.png` and `media/stills/S18_start_c1.png` for the keyring and dining table continuity. Nothing was changed, moved, made or approved; approvals stay Grace's.

**Result: 0 KEEP, 0 FIX, 1 REDO.**

## Verdicts

| Shot | Still | Shape and framing | Who, where, facing | Direction, sun, geography | Identity and costume | Joins | Verdict |
|---|---|---|---|---|---|---|---|
| S17 | start c2 | 16:9 at 2048x1152, correct shape. The plan wants an extreme close insert at table height, 85mm, only the hand and the keyring; this is a medium close-up led by her face filling the left half, with the hand and keyring as a secondary element. Camera height does read near table top and the no-touch gap above the ring is clearly readable, which are the only two points that land | Two 罗真 in one frame: one close to camera on the left in three-quarter, one standing far right against a bare wall with arms crossed. The card has one person at dining_table and no face in shot. The background figure is not in the plan at all | Scene 3 is evening interior, warm lamp dominant with only a cool dusk edge from the window, so no sun bearing applies. The still is flat cool grey studio light from frame left, no practical lamp, no window, no living room or dining area behind. The background is the plain grey wall and grey floor of the master sheet, not the apartment | Face, almond eyes, the small mole left of the chin and the hair all read as the approved 罗真, but the plan asks for no face. Wardrobe is the scene 1 camel coat over a white turtleneck, five years later, where the card and the decision line call for the scene 2 pink loungewear sleeve. The background figure wears the loungewear and low bun, so the frame is reproducing the two looks of the master sheet instead of the scene | Breaks the cut on action from S16, which ends on her head lowering to the keyring, since this opens on a full face in the wrong costume. The keyring also fails the S09 and S18 lock: here a long worn leather strap fob on a dark distressed walnut table, in S09 a small ring and two keys on honey wood, in S18 a round flat metal disc fob | **REDO** |

## Fix lines for ChatGPT (attach the still named, then paste the line)

No FIX stills this run. The single still is a REDO and is made again from the shot card.

~~~autofix
S17 start | REDO | auto | - | the frame copies the master sheet, a face led close up in the scene 1 camel coat with a second 罗真 in loungewear against a grey studio wall; the card wants an extreme close insert at table height, only her right hand hovering over the keyring, no face, scene 2 loungewear sleeve, warm evening apartment light
~~~

## Notes

- The brief's layout line for S17 (罗真 on the left third, close to camera, three-quarter, looking toward frame right, low angle 85mm) contradicts the shot card and Grace's decision line of today, which say an insert at table height with only her hand and no face. `media/qc/blocking/S17_view.png` shows the same stale reading, a full figure block filling the left two thirds. If the remake is run against that layout line and guide it will likely repeat this error; the blocking line and guide want rebuilding as a hand and prop insert first.
- The keyring now exists in three different forms across the shots that lock it as one object: S09 a small ring with two keys and no visible fob on honey wood, S17 c2 a long worn leather strap fob on dark distressed walnut, S18 a small round metal disc fob on dark wood. `scenes.yaml` specifies a small metal ring, two to three keys and a clearly used old leather fob. Which exact object is the hero prop for episode 2 is worth settling before any of S09, S17 or S18 are remade, since all three must match.
- The dining table surface itself drifts too: light honey wood in S09, dark heavily distressed walnut in S17 c2. Same table, same evening, so one of them is wrong.
- Both character masters are two-look sheets (portrait plus a full body figure on a grey studio wall). This still pulled the whole sheet layout, including the second figure and the grey wall, into the shot. Worth watching on every remake that uses the masters as references.
- `scenes.yaml` lists every scene 3 camera as aspect 9:16 while `project.yaml` and the brief set the project at 16:9. The still is 16:9, which I judged as correct per the brief, but the camera entries should be corrected so the two do not disagree.
