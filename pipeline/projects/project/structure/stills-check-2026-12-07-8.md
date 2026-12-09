# Stills check: 罗真与杨也 (2026-12-07)

Claude, from Studio, checked thirteen start stills for S12, S13 and S17 against the layout guides in `media/qc/blocking/`, the shot specs and decisions in `shots.yaml`, the set geometry, marks, cameras and lighting in `scenes.yaml`, and the two approved character masters with their zoomed crops. The project shape is 16:9. Nothing was changed, moved or approved; every verdict below is a recommendation for Grace.

**Result: 0 KEEP, 4 FIX, 9 REDO.**

## Verdicts

| Shot | Still | Shape and framing | Who, where, facing | Direction, sun, geography | Identity and costume | Joins | Verdict |
|---|---|---|---|---|---|---|---|
| S12 | start c2 | 16:9, eye level, wide two shot, both inside frame | sides swapped: 罗真 near camera on the left, 杨也 far on the right; they do face each other | warm entry light, front door centre, hallway reads correctly | 罗真 wears the scene 1 camel coat with hair down, not the scene 2 loungewear and low bun; 杨也 correct | breaks the locked axis 杨也 left and 罗真 right carried from S07, S10, S11; one box only, not the last two | **REDO** |
| S12 | start c3 | 16:9, eye level, wide two shot, both inside frame | same swap as c2: 罗真 left, 杨也 right | warm entry light, front door centre, geography fine | same wardrobe break on 罗真, camel coat and loose hair; 杨也 correct | same axis break; single tall box instead of two stacked | **REDO** |
| S12 | start gpt2 | 16:9, eye level, 35mm feel, both figures comfortably inside frame | 杨也 left third by the door looking screen right, 罗真 right third against the wall arms crossed looking screen left | single warm pendant over the door, cool dusk only at the far right window, entry geometry correct | both match the masters: his dark brown turtleneck and jeans, her pink crew sweater, oatmeal wide leg trousers, low bun, no jewellery | axis matches S07, S10, S11; box count is four or five, not the last two the dialogue and S13 and S14 depend on | **FIX** |
| S12 | start gpt3 | 16:9, eye level, both inside frame, door at the left edge | 杨也 left by the open door looking screen right, 罗真 right against the wall looking screen left | warm lamp from the living room beyond, cool bleed at the door, geography correct | her loungewear, low bun and face all match; he wears a charcoal overcoat over the turtleneck, which is his scene 1 coat and breaks the scene 2 lock | exactly two kraft boxes stacked between them, correct for S13 and S14; the coat would not match S13 | **FIX** |
| S12 | start gpt1 | vertical 9:16, wrong shape for this project | 杨也 left, 罗真 right, facing each other, correct | warm lamp, door centre, boxes between them | both right: his turtleneck and jeans, her pink sweater, oatmeal trousers, low bun, slippers | blocking and axis are right, only the frame shape is wrong | **REDO** |
| S13 | start c2 | 16:9, eye level, medium shot, centred | 杨也 centred facing camera, door at frame right | cool hallway behind, warm interior at the left, readable | turtleneck and jeans correct, face matches the master | he carries a hard case, not the two kraft boxes the decision locks; nothing joins S12 | **REDO** |
| S13 | start c3 | 16:9, eye level, medium shot, centred | 杨也 centred facing camera, door at frame right, cat at the right edge | cool corridor through the door against warm entry lamp, correct | charcoal turtleneck and jeans correct, face matches | rolling suitcase again instead of the two kraft boxes; no join with S12 or S14 | **REDO** |
| S13 | start gpt1 | vertical 9:16, wrong shape for this project | 杨也 centred, hand on the door, stepping out, facing camera | cool corridor at frame left against warm interior, fine | turtleneck and jeans correct, face matches | one box only, not two; the frame shape is wrong whatever the camera side | **REDO** |
| S13 | start gpt3 | 16:9, eye level, medium shot from behind and slightly to the side | 杨也 centre, back to camera, left hand on the door, stepping out, not looking back | warm entry lamp and console at the right, cool corridor through the open door at the left, correct | two kraft boxes under his right arm, jeans visible, but he wears a charcoal overcoat that is not in the scene 2 wardrobe | matches the decision and S14 exactly on props and exit; the coat would break the join with S12 | **FIX** |
| S13 | start gpt2 | 16:9, eye level, medium shot | 杨也 centre right stepping through the door at frame left, face to camera | cool corridor left, warm sconce right, geography correct | turtleneck and jeans correct, face matches | one box only; and the camera sits in front of him, while the shot card and Grace's decision both put it inside the flat behind his shoulder, so this is the plan disagreeing with itself | **REDO** |
| S17 | start gpt1 | vertical 9:16, wrong shape for this project | hand only entering from the left, hovering over the keyring, no face | warm table lamp level light, dusk window behind, table corner correct | pink loungewear cuff correct, no rings or bracelet | keyring with two keys and worn leather fob is good, but the frame shape is wrong | **REDO** |
| S17 | start gpt3 | 16:9, extreme close insert at table height, 85mm feel, hand and prop both inside frame | right arm entering from the left, hand hovering with a clear gap above the fob, no face | warm key from the right, the metal ring carries the one narrow bright highlight, table corner reads | pink loungewear cuff, bare hand, no jewellery, all correct | the ring carries only the leather fob with no keys on it, so it is not yet the same prop as S09 and S18 need | **FIX** |
| S17 | start gpt2 | 16:9 but a medium close up, not the extreme close insert the shot asks for | her whole head and torso in frame on the left, hand reaching to the keyring at the right | warm pendant and door behind, dusk window left, geography fine | face, low bun and pink sweater all match the master | the decision says no face and only the hovering hand, so the camera is simply at the wrong distance; cannot be edited into an insert | **REDO** |

## Fix lines for ChatGPT (attach the still named, then paste the line)

**S12 start gpt2** (attach `media/stills/S12_start_gpt2.png`, then `masters/杨也_ref_c1.png`, `masters/罗真_ref_c1.png`):

> Edit this image: keep the two people, their faces, clothes, poses and positions, the room, the door and the warm lamp light exactly as they are, and change only the cardboard by the door so there are exactly two kraft paper boxes, one stacked squarely on the other, and no other boxes anywhere in the frame, horizontal 16:9, no text.

**S12 start gpt3** (attach `media/stills/S12_start_gpt3.png`, then `masters/杨也_ref_c1.png`):

> Edit this image: keep the woman, the two stacked kraft boxes, the room, the open door and the warm lamp light exactly as they are, and remove the man's long charcoal overcoat so he stands in only his dark brown turtleneck sweater and dark blue jeans, same pose and same position, horizontal 16:9, no text.

**S13 start gpt3** (attach `media/stills/S13_start_gpt3.png`, then `masters/杨也_ref_c1.png`):

> Edit this image: keep the camera behind him, his back to us, the two kraft boxes under his right arm, his left hand on the door, the open doorway and the cool corridor beyond exactly as they are, and remove his long charcoal overcoat so he wears only the dark brown turtleneck sweater and dark blue jeans, horizontal 16:9, no text.

**S17 start gpt3** (attach `media/stills/S17_start_gpt3.png`, then `media/stills/S17_start_gpt2.png`):

> Edit this image: keep the hand, the sleeve, the hovering gap, the table corner, the worn leather fob and the warm light exactly as they are, and add two plain brass house keys hanging from the metal ring and lying flat on the table beside the fob, horizontal 16:9, no text.

~~~autofix
S12 start c2 | REDO | auto | - | the left and right sides are swapped and 罗真 wears the scene 1 camel coat with her hair down instead of the scene 2 loungewear and low bun
S12 start c3 | REDO | auto | - | same swap of the locked axis and the same camel coat on 罗真 instead of the scene 2 loungewear
S12 start gpt1 | REDO | auto | - | the still is vertical 9:16 and this project is 16:9
S12 start gpt2 | FIX | auto | media/stills/S12_start_gpt2.png; masters/杨也_ref_c1.png; masters/罗真_ref_c1.png | Edit this image: keep the two people, their faces, clothes, poses and positions, the room, the door and the warm lamp light exactly as they are, and change only the cardboard by the door so there are exactly two kraft paper boxes, one stacked squarely on the other, and no other boxes anywhere in the frame, horizontal 16:9, no text.
S12 start gpt3 | FIX | auto | media/stills/S12_start_gpt3.png; masters/杨也_ref_c1.png | Edit this image: keep the woman, the two stacked kraft boxes, the room, the open door and the warm lamp light exactly as they are, and remove the man's long charcoal overcoat so he stands in only his dark brown turtleneck sweater and dark blue jeans, same pose and same position, horizontal 16:9, no text.
S13 start c2 | REDO | auto | - | he carries a hard case instead of the two kraft boxes the shot decision locks
S13 start c3 | REDO | auto | - | he pulls a rolling suitcase instead of carrying the two kraft boxes
S13 start gpt1 | REDO | auto | - | the still is vertical 9:16 and this project is 16:9, and he carries one box not two
S13 start gpt2 | REDO | needs Grace | - | the camera is in front of him and we see his face, but Grace's shot decision and the shot card both put the camera inside the flat behind his shoulder; scenes.yaml track_exit still sits out in the corridor looking back in, so the plan contradicts itself about which side the camera is on
S13 start gpt3 | FIX | auto | media/stills/S13_start_gpt3.png; masters/杨也_ref_c1.png | Edit this image: keep the camera behind him, his back to us, the two kraft boxes under his right arm, his left hand on the door, the open doorway and the cool corridor beyond exactly as they are, and remove his long charcoal overcoat so he wears only the dark brown turtleneck sweater and dark blue jeans, horizontal 16:9, no text.
S17 start gpt1 | REDO | auto | - | the still is vertical 9:16 and this project is 16:9
S17 start gpt2 | REDO | auto | - | it is a medium close up showing her whole face, while the shot asks for an extreme close insert of the hand alone at table height
S17 start gpt3 | FIX | auto | media/stills/S17_start_gpt3.png; media/stills/S17_start_gpt2.png | Edit this image: keep the hand, the sleeve, the hovering gap, the table corner, the worn leather fob and the warm light exactly as they are, and add two plain brass house keys hanging from the metal ring and lying flat on the table beside the fob, horizontal 16:9, no text.
~~~

## Notes

- Shape is the single biggest loss in this batch. Three of the thirteen stills came back vertical 9:16 while the project is 16:9. Every camera block in `scenes.yaml` still carries `aspect: '9:16'`, and the S17 layout guide is rendered portrait while the S12 and S13 guides are landscape. Worth correcting `scenes.yaml` before the next generation run, or the same three will come back vertical again.
- S13 camera side: `shots.yaml` says tracking from behind and slightly to the side, and Grace's decision today says the camera is inside the flat showing his back, but `scenes.yaml` puts `track_exit` at 1.5, 4 facing 256, which is out in the corridor looking back into the flat. That is why the brief's layout line reads "facing camera". I judged against the decision and the shot card, which agree with each other, and flagged gpt2 for Grace rather than auto remaking it.
- S12 depth: the brief's layout line puts 罗真 in the far background, while the decision and the layout guide both put the two of them at the same distance in a symmetric two shot. I judged against the decision. Worth reconciling the line so the next brief does not read as a third version.
- 杨也's scene 1 charcoal overcoat keeps leaking into scene 2. It appears in S12 gpt3 and S13 gpt3, both otherwise the strongest candidates in their shots. Adding "no overcoat, turtleneck and jeans only" to the scene 2 cards would stop this at source.
- The keyring is drifting. S17 gpt1 and gpt2 show the ring with two keys and the leather fob, gpt3 shows the fob alone. Since S09, S17 and S18 must all be the same object, and episode 2 reuses it, it is worth locking one keyring image as a prop master before S09 and S18 are generated.
- 罗真's scene 2 loungewear, low bun and bare hands came back correctly in every gpt still. The only wardrobe failures on her were the two c stills, which used the scene 1 camel coat.
