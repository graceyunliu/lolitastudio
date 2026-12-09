# Stills check: 罗真与杨也 (2026-12-07)

Claude, from Studio, checked the six current start stills for S17 against the layout guide in `media/qc/blocking/S17_view.png`, the shot spec, decision and motion prompt in `shots.yaml`, the scene 3 marks, camera `insert_hand` and lighting in `scenes.yaml`, the neighbouring shots S16 and S18 with the S18 start still, and the two approved character masters with their zoomed crops. This project has no `bibles/signatures.md`, so identity was read from the masters alone. The project shape is 16:9. Nothing was changed, moved or approved; every verdict below is a recommendation for Grace.

**Result: 0 KEEP, 1 FIX, 5 REDO.**

## Verdicts

| Shot | Still | Shape and framing | Who, where, facing | Direction, sun, geography | Identity and costume | Joins | Verdict |
|---|---|---|---|---|---|---|---|
| S17 | start c2 | 16:9 but a face led medium close up, not the extreme close insert the card asks for | her head and shoulder fill the left half, hand reaching to the keyring at centre, and a second 罗真 stands against the wall at frame right | flat grey studio wall and cool even light, no warm evening apartment, no dining room geography | the near figure wears the scene 1 camel coat and loose hair; the far figure wears the scene 2 pink loungewear and low bun | two 罗真 in one frame and the wrong scene wardrobe break S16 and S18 on both sides | **REDO** |
| S17 | start c3 | 16:9, same face led medium close up, not an insert | same arrangement, her face left, hand to the keyring at centre, second 罗真 against the wall at right | same grey studio wall and cool flat light, no apartment set | same camel coat on the near figure, loungewear and bun on the far one | same two person problem; the keyring here does carry ring, two keys and a leather fob | **REDO** |
| S17 | start gpt1 | vertical 9:16, wrong shape for this project; otherwise a true extreme close insert at table height | hand only, entering from the left, hovering above the keyring with a clear gap, no face | warm lamp level light, dusk window behind, table corner reads correctly | pink loungewear cuff, bare hand, no jewellery | keyring with ring, two keys and worn leather fob matches S18, but the container is wrong | **REDO** |
| S17 | start gpt2 | 16:9 but a medium close up, not the extreme close insert in the framing line and decision | her whole head and torso at frame left, hand reaching right to the keyring at the table edge | warm pendant lamp and entry door behind, dusk window left, apartment geography is right | low bun, pink loungewear, mole on the left jaw, all matching the master | the decision says no face and the hand alone, so the camera is simply at the wrong distance; the scale also repeats S16 instead of stepping in before S18 | **REDO** |
| S17 | start gpt3 | 16:9, extreme close insert at table height, 85mm feel, hand and prop both inside frame and slightly off centre | right arm entering from the left as the camera geometry and the guide put her, hand hovering with a clear gap, no face | warm key from the right, falls to near black around, metal ring carries the one narrow bright line, table corner reads | pink loungewear cuff, bare hand, no jewellery | the ring carries only the leather fob with no keys on it, so it is not yet the same object as S09 and S18 need | **FIX** |
| S17 | start gpt4 | 16:9, extreme close insert at table height, correct lens feel | hand and sleeve enter from frame right with the keyring at the left, which flips the shot; `insert_hand` sits in front of her with the keyring to her right, and the guide puts her mass on the left two thirds | warm low key, chair and vase behind, apartment reads, but the whole geography is mirrored against S16, where she arrives at the table from frame left | pink loungewear cuff, bare hand, no jewellery | the ring again carries only a leather fob and no keys, and the fob is a teardrop rather than the stitched tab in S18 | **REDO** |

## Fix lines for ChatGPT (attach the still named, then paste the line)

**S17 start gpt3** (attach `media/stills/S17_start_gpt3.png`, then `media/stills/S18_start_gpt1.png` for the keyring):

> Edit this image: keep the hand, the pink knit cuff, the hovering gap above the table, the dark wooden table corner, the worn brown leather fob with its metal stud, the split metal ring and the warm pool of light exactly as they are, and add two plain brass house keys hanging from the metal ring and lying flat on the table beside it, as in the attached reference, horizontal 16:9, no text.

~~~autofix
S17 start c2 | REDO | auto | - | it copies the master sheet, a face led medium in the scene 1 camel coat against a grey studio wall with a second 罗真 in loungewear behind; the card wants a hand only extreme close insert at table height in the warm evening apartment
S17 start c3 | REDO | auto | - | same master sheet copy, two 罗真 in one frame, camel coat and grey studio wall instead of the hand only insert at the dining table
S17 start gpt1 | REDO | auto | - | the still is vertical 9:16 and this project is 16:9
S17 start gpt2 | REDO | auto | - | it is a medium close up showing her whole face, while the framing line and the decision ask for an extreme close insert of the hand alone at table height with no face
S17 start gpt3 | FIX | auto | media/stills/S17_start_gpt3.png; media/stills/S18_start_gpt1.png | Edit this image: keep the hand, the pink knit cuff, the hovering gap above the table, the dark wooden table corner, the worn brown leather fob with its metal stud, the split metal ring and the warm pool of light exactly as they are, and add two plain brass house keys hanging from the metal ring and lying flat on the table beside it, as in the attached reference, horizontal 16:9, no text.
S17 start gpt4 | REDO | auto | - | the frame is mirrored, the arm enters from the right with the keyring at the left, against the insert_hand geometry, the layout guide and the approach from S16; the ring also carries no keys and the fob shape differs from S18
~~~

## Notes

- The two `c` stills are both near copies of the 罗真 master sheet, grey studio wall, camel coat portrait and the loungewear full figure together. The keyring was pasted into that layout rather than the layout being built for the shot. Whatever prompt path produced them is reading the master as a composition, not as an identity reference; worth fixing before more are made, because it is the same failure the earlier rounds logged.
- gpt3 is the only still close to the card, and it only lacks the keys on the ring. gpt4 looks like a remake of gpt3 that came back mirrored and still without keys, so the keys should be named explicitly in any remake prompt, not left to the model.
- The keyring still has no single canon image. S18 `start gpt1` is the clearest version, a split ring with two brass keys and a worn dark brown stitched leather fob, and the fix line above aims S17 at it. Locking that one still as a prop master would settle S09, S17, S18 and episode 2 in one move.
- Every camera block in `scenes.yaml` still carries `aspect: '9:16'` while `project.yaml` says `16:9`. The S17 layout guide now renders landscape, but the generation path produced a vertical gpt1, so the mismatch is still live.
- The table surface drifts across the batch: dark heavily distressed walnut in gpt3 and gpt4, medium walnut with open grain in S18, lighter wood in the earlier S09 work. Same table, same evening, so one finish should be picked.
