# Stills check: 罗真与杨也 (2026-12-07)

Claude, from Studio, checked the one still listed in the brief for S17 (`media/stills/S17_start_c3.png`) against the shot card in `shots.yaml` (framing, composition, camera, subject_action, locks, and the Studio decision line), the camera and marks in `scenes.yaml` (scene 3, `insert_hand` at table height, 85mm), the layout guide `media/qc/blocking/S17_view.png` and the brief's layout line, the neighbouring shots S16 and S18 (with `media/stills/S18_start_c1.png` and the established keyring in `media/stills/S09_start_c1_fix_c1.png`), the scene 3 wardrobe as it stands in `media/stills/S15_start_gpt2.png`, and the approved master `masters/罗真_ref_c1.png` with its zoomed crops. There is no `bibles/signatures.md` in this project and no `S17_map.png`, so the master and the view guide were used alone. Nothing was changed, moved or approved; approvals stay with Grace.

**Result: 0 KEEP, 0 FIX, 1 REDO.**

## Verdicts

| Shot | Still | Shape and framing | Who, where, facing | Direction, sun, geography | Identity and costume | Joins | Verdict |
|---|---|---|---|---|---|---|---|
| S17 | start c3 | 16:9, correct shape; but it is a medium close two-shot, not the 特写/大特写 insert the card asks for; her head, shoulder, coat and most of her torso fill the left half, the keyring is a small object low right; camera sits near table height yet the 85mm insert framing is not there | Two figures: 罗真 large in the left half leaning in, eyes down toward the keyring at frame right; a second woman stands centre right in the deep background, arms crossed, facing camera; the card and the decision want her hand only, no face, and nobody else in frame | Interior geography does not read as scene 3: flat grey wall with cool daylight patches behind, no warm single lamp, no dining area, no living room beyond; scene 3 is evening interior with warm lamp dominant and only a touch of cool dusk at the edges, so the light is the wrong key and the wrong colour | Foreground face reads close to the master (long loose waves, same brows and lip shape), but she wears the scene 1 camel coat over the cream turtleneck, not the scene 2 and 3 loungewear named in the decision; the background woman wears the pink loungewear and loose bun, so the same character appears twice in two different scenes' costumes; hand carries no jewellery, which is right | Keyring is a metal ring with two keys and a worn brown leather fob, which matches the props spec and is readable, but S18 shows the same ring with a small flat round metal disc instead of a leather fob, so the prop drifts between S17 and S18; the table is a red brown heavy grain top here, dark walnut in S18, mid oak in S09; the hover gap above the ring is clean and does read as not touching | **REDO** |

## Fix lines for ChatGPT (attach the still named, then paste the line)

None. The single still is a REDO.

~~~autofix
S17 start | REDO | needs Grace | - | the still is a two-person medium shot with her face and a second 罗真 in scene 2 loungewear behind, while the framing, the decision and the motion prompt all want a hand-only extreme close insert at table height; the shot card contradicts itself, since its layout line and layout guide place a near-camera full figure on the left third, so remaking from the card as it stands will repeat the same error
~~~

## Notes

- The contradiction is inside the card, not only in the generated image. `framing`, `composition`, `motion_prompt` and the Studio decision of 2026-12-07 all say hand only, no face, extreme close insert at table height. The brief's layout line and `S17_view.png` say 罗真 on the left third, close to camera, three-quarter, looking toward frame right, and the generation prompt in `media/stills/S17_start_c3.json` carries both. The model followed the layout line. For S17 the blocking guide and layout line should be dropped or replaced with a hand and prop layout before the next attempt; that is a change to the plan, so it goes to Grace.
- The second figure in the background is 罗真 again, in the scene 3 loungewear, while the foreground 罗真 wears the scene 1 camel coat. Two timelines of the same character in one frame. Whichever framing Grace settles on, only the scene 2 and 3 loungewear sleeve belongs in this shot.
- Keyring fob continuity needs a ruling. `scenes.yaml` props describe a worn old leather fob, S17 c3 shows a brown leather tag, S18 c1 shows a flat round metal disc. The lock says S09, S17 and S18 must be the same object, and this prop carries into episode 2, so one version should be fixed as canon and the other shot remade against it.
- Light and set in this still belong to no scene in the plan: cool grey daylight on a bare wall. Scene 3 is evening interior, warm lamp dominant, with the dining table and living room as established in S09 and S15.
- The one element worth carrying forward is the hover itself: a clear readable gap between fingertips and the ring, bare hand, no jewellery, with the metal catching the single narrow bright line the composition note asks for.
