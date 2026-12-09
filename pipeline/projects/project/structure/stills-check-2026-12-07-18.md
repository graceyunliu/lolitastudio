# Stills check: 罗真与杨也 (2026-12-07)

Claude, from Studio, checked the four start stills for S10 (`S10_start_gpt1` to `gpt4`) against the S10 camera view guide, the shot spec and decision line in `shots.yaml`, the scene 2 geometry, marks and lighting in `scenes.yaml`, the neighbouring shots S09 and S11 (with the current S09 stills), and the approved character masters with the zoomed crops listed in the brief. Nothing was changed, moved, approved or created; these are verdicts only, and approvals stay with Grace.

**Result: 1 KEEP, 1 FIX, 2 REDO.**

## Verdicts

| Shot | Still | Shape and framing | Who, where, facing | Direction, sun, geography | Identity and costume | Joins | Verdict |
|---|---|---|---|---|---|---|---|
| S10 | start gpt1 | vertical 9:16 in a 16:9 project, CU on a long lens, close to the plan's size but the wrong shape | 杨也 alone, head near centre, no 罗真 in the right foreground that the decision asks for | he looks screen right toward her side, warm wall lamp visible top left keying his face from the front, 玄关 door behind him | reads as the master, messy hair over the brow, dark turtleneck, but the face is full frontal and evenly lit, not the mid turn the start asks for, and no shadow under the eyes | screen axis 杨也 left and 罗真 right is not readable without her, so it cannot be matched to S09 or S11 | **REDO** |
| S10 | start gpt2 | 16:9, CU on a long lens, him on the left third with breathing space to the right | 杨也 left third, 罗真 as a soft right foreground shoulder and low bun, he faces and looks screen right toward her | 玄关 with the entry door behind him, warm pendant lamp above the door, cool panel only at the far left edge, no outdoor window | master face, dark brown turtleneck, her dusty rose knit and low bun match the scene 2 masters, face slightly lean | holds the 杨也 left and 罗真 right axis from S07 and S11, her costume and bun match S09, but the head is already fully turned and front lit, so the push has nothing left to reveal | **FIX** |
| S10 | start gpt4 | 16:9, CU on a long lens, him left of centre with the right third given to the foreground shoulder | 杨也 left, shoulders away from camera, head turned back over his shoulder toward screen right, 罗真 a soft right foreground low bun and shoulder | 玄关 wall and door edge at the left, single warm pendant lamp behind him, thin warm rim on his hair and ear, warm low key on the turning face, no window | master face, heavy brows, straight nose, lean cheeks, faint darkness under the eyes, hair strands across the brow, warm brown turtleneck, her dusty rose knit and low bun match the master | reads as the start of the push, 杨也 left and 罗真 right as in S07 and S11, her look and the warm source match S09 | **KEEP** |
| S10 | start gpt3 | 16:9, CU on a long lens, him on the left third, breathing space right | 杨也 left, head turned back toward screen right, 罗真 a right foreground back of head and shoulder | wrong place, a large window with cool dusk light and bare branches fills the left background and keys his face cool, the 玄关 is specified with a single warm lamp and no window, the warm lamp is pushed to the deep background | his face and hair read as the master, sweater a washed mauve rather than the dark brown, her knit is mustard yellow, not the dusty rose of the scene 2 master | her costume breaks with S09 and with S12, and the cool key breaks the single warm source held across S05 to S14 | **REDO** |

## Fix lines for ChatGPT (attach the still named, then paste the line)

**S10 start gpt2** (attach `media/stills/S10_start_gpt2.png`, then `masters/杨也_ref_c1.png`):

> Edit this image: keep the same room, camera, framing and lens, the warm pendant lamp above the door, 罗真's dusty rose knit shoulder and low bun soft in the right foreground, and his dark brown turtleneck and messy hair exactly as they are; turn his head further away from the camera into a side profile facing the door, a few strands of hair across his brow, so the lamp only rims his hair and ear and his face stays in soft warm shadow instead of being lit from the front, horizontal 16:9, no text.

~~~autofix
S10 start gpt2 | FIX | auto | media/stills/S10_start_gpt2.png; masters/杨也_ref_c1.png | Edit this image: keep the same room, camera, framing and lens, the warm pendant lamp above the door, 罗真's dusty rose knit shoulder and low bun soft in the right foreground, and his dark brown turtleneck and messy hair exactly as they are; turn his head further away from the camera into a side profile facing the door, a few strands of hair across his brow, so the lamp only rims his hair and ear and his face stays in soft warm shadow instead of being lit from the front, horizontal 16:9, no text.
S10 start gpt1 | REDO | auto | - | vertical 9:16 in a 16:9 project, and 罗真's foreground shoulder is missing while his face is already full frontal
S10 start gpt3 | REDO | auto | - | a cool dusk window keys the shot in a 玄关 that has no window and one warm lamp, and 罗真's knit is mustard instead of dusty rose
~~~

## Notes

- `scenes.yaml` still carries `aspect: '9:16'` on every camera, and the S10 layout guide was drawn vertical, while `project.yaml` and this brief say 16:9. I judged 16:9 per the brief. Worth correcting the aspect fields so later guides and stills do not drift back to vertical.
- The S10 decision puts 罗真's shoulder in the right foreground, but her mark 罗真_wall sits behind the `cu_yangye_push` camera position, so that over the shoulder foreground cannot come from the marks as written. The stills follow the decision, which is the better frame; the camera or her mark needs a small move on paper to match.
- No map was supplied for S10 (`media/qc/blocking/S10_map.png` does not exist), so the blocking was read from the camera view guide plus the scene 2 marks and camera entries.
- The pendant fixture differs between stills (a woven glass shade in gpt2, a copper dome in gpt4) and from the cream dome seen in the current S09 stills. The 玄关 and the dining area can carry different fixtures, but if Grace wants one 玄关 lamp design it should be pinned before S12 and S14, which share this wall.
- Across the set, the face state the plan locks for 杨也 (thinner, hair over the brows, blue under the eyes) is only faintly present. gpt4 carries it best; worth watching when the clip is generated, since this is his first full face in the film.
