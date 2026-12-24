# Stills check: 罗真与杨也 · plan test (2026-12-12)

Claude, from Studio, checked the four start stills of S17 and S23 against `shots.yaml` (spec, blocking, prop states, decision lines), `scenes.yaml` (玄关 look, marks, the 玄关定机位广角 camera), `bibles/characters.yaml`, the approved room and setup master `media/stills/S07_start_c11.png`, the approved same scene still `media/stills/S26_start_c6.png`, the character masters with their zoomed crops, and the prop masters for two_boxes and front_door. No layout guide or map exists on disk for either shot, so blocking was read from the marks, the camera entry and the master. Nothing was changed, moved or approved; approvals stay Grace's.

**Result: 0 KEEP, 3 FIX, 1 REDO.**

## Verdicts

| Shot | Still | Shape and framing | Who, where, facing | Direction, sun, geography | Identity and costume | Joins | Verdict |
|---|---|---|---|---|---|---|---|
| S17 | S17_start_c3.png | 2048x1152, 16:9; wide 20mm depth frame, same lens feel, height and framing as the S07 master; door left, arch centre, grey wall right | 杨也 at 玄关门侧 holding the stack at chest height, turned three quarters to camera looking frame right at her; 罗真 at 玄关灰墙, arms crossed, barefoot, looking frame left at him; cat sitting on the floor at his feet, not on the sofa, as the decision asks | Camera position, room depth and the gap between the two read the same as S07; one warm brass ceiling lamp overhead, warm pool on the left wall, cool window light beyond the arch, shadows fall as in S07 | Both match their masters and S07: her high messy bun, deep berry red knit, black high waist trousers, bare feet; his longish fringe, dark charcoal brown turtleneck, blue jeans; cat white with black mask, saddle and tail tip. Hands and faces at 200 percent are whole, fingers countable | Screen direction holds with S16 and S18, she stays frame right facing left, he stays frame left facing right | **FIX** |
| S17 | S17_start_c4.png | 2048x1152, 16:9; same wide as c3 and as the S07 master, same scale for both people | Same blocking as c3, his head turned further to profile; cat a step closer to his feet, same mark | Same light, same geography, same distances as S07 | Same as c3, consistent with the masters and S07; faces and hands clean at 200 percent | Same as c3, cuts cleanly with S16 and S18 | **FIX** |
| S23 | S23_start_c3.png | 2048x1152, 16:9; same wide setup as S07, door in the left middle ground as the spec asks | 杨也 at 前门, back to camera, head turned to the door, not looking back; his left hand is on the black bar handle, door still closed, boxes braced on his right side; 罗真 unmoved at the grey wall; cat sitting where he stood, watching him | Hinges left, door opens inward, handle right, as scenes.yaml and the door master; same warm overhead light and cool window light beyond the arch | Both read as their masters; his dark brown shoes match the master full length figure; her look matches S07 and S26. Hands and faces clean at 200 percent | Follows S22 and sets up S24 with the door shut and the cat parked | **FIX** |
| S23 | S23_start_c4.png | 2048x1152, 16:9; same wide setup as S07 | Same staging as c3, but his left fist is pressed flat on the door panel roughly 40cm to the left of the black bar handle, so he is not about to pull the door open | Door, hinges, light and geography as the master | Costume and faces match the masters and S07 | Would cut with S22, but the start of the door action does not read | **REDO** |

## Fix lines for ChatGPT (attach the still named, then paste the line)

**S17 start c3** (attach `media/stills/S17_start_c3.png`, then `masters/prop-9a20f79186922c3759b25e9b72b2862f75d9ff5ef935c128243b8decc61872ab.png` and `media/stills/S07_start_c11.png`):

> Edit this image: keep the room, the camera, the light, both people, the cat and his pose exactly as they are, and open the top cardboard box so its flaps are splayed out and a row of plain blue grey book spines shows inside, as in the box reference, horizontal 16:9, no text.

**S17 start c4** (attach `media/stills/S17_start_c4.png`, then `masters/prop-9a20f79186922c3759b25e9b72b2862f75d9ff5ef935c128243b8decc61872ab.png` and `media/stills/S07_start_c11.png`):

> Edit this image: keep the room, the camera, the light, both people, the cat and his pose exactly as they are, and open the top cardboard box so its flaps are splayed out and a row of plain blue grey book spines shows inside, as in the box reference, horizontal 16:9, no text.

**S23 start c3** (attach `media/stills/S23_start_c3.png`, then `masters/prop-9a20f79186922c3759b25e9b72b2862f75d9ff5ef935c128243b8decc61872ab.png` and `media/stills/S07_start_c11.png`):

> Edit this image: keep the room, the camera, the light, both people, the cat, his turned back and his left hand on the black bar handle exactly as they are, and open the top cardboard box so its flaps are splayed out and a row of plain blue grey book spines shows inside, as in the box reference, horizontal 16:9, no text.

~~~autofix
S17 start | FIX | auto | media/stills/S17_start_c3.png; masters/prop-9a20f79186922c3759b25e9b72b2862f75d9ff5ef935c128243b8decc61872ab.png; media/stills/S07_start_c11.png | Edit this image: keep the room, the camera, the light, both people, the cat and his pose exactly as they are, and open the top cardboard box so its flaps are splayed out and a row of plain blue grey book spines shows inside, as in the box reference, horizontal 16:9, no text.
S17 start | FIX | auto | media/stills/S17_start_c4.png; masters/prop-9a20f79186922c3759b25e9b72b2862f75d9ff5ef935c128243b8decc61872ab.png; media/stills/S07_start_c11.png | Edit this image: keep the room, the camera, the light, both people, the cat and his pose exactly as they are, and open the top cardboard box so its flaps are splayed out and a row of plain blue grey book spines shows inside, as in the box reference, horizontal 16:9, no text.
S23 start | FIX | auto | media/stills/S23_start_c3.png; masters/prop-9a20f79186922c3759b25e9b72b2862f75d9ff5ef935c128243b8decc61872ab.png; media/stills/S07_start_c11.png | Edit this image: keep the room, the camera, the light, both people, the cat, his turned back and his left hand on the black bar handle exactly as they are, and open the top cardboard box so its flaps are splayed out and a row of plain blue grey book spines shows inside, as in the box reference, horizontal 16:9, no text.
S23 start | REDO | auto | - | two faults in one still, media/stills/S23_start_c4.png: his left fist is flat on the door panel about 40cm from the black bar handle, and the top box is sealed shut instead of open with the blue grey book spines
~~~

## Recurring props

| PROP | S17_start_c3.png | two_boxes | DIFFERENT | Same two kraft boxes, same size against the door and the man, same soft corners and clear tape patches, but the top box is sealed shut with its flaps folded down and no blue grey book spines show; the master and the approved S07 both have the top box open with the spines visible |
| PROP | S17_start_c4.png | two_boxes | DIFFERENT | Same as c3: right boxes, right size and material, top box closed and taped instead of open with the book spines |
| PROP | S23_start_c3.png | two_boxes | DIFFERENT | Same stack, same proportions and wear, but the top box is closed; the open flaps and blue grey spines of the master and S07 are gone |
| PROP | S23_start_c4.png | two_boxes | DIFFERENT | Same as c3: top box sealed shut, no spines, otherwise the same kraft boxes at the same size |
| PROP | S23_start_c3.png | front_door | SAME | Deep walnut slab with the same grain, black bar handle on the right at the same height, black hinges on the left, closed, right height and width for the hallway |
| PROP | S23_start_c4.png | front_door | SAME | Same walnut slab, same black bar handle on the right, hinges left, closed, same size in the room |

## Notes

- All four stills seal the top box shut. The box master and the approved S07 show it open with plain blue grey book spines, and nothing in the plan closes it. The S17 and S23 decision lines do not mention the open box at all, so a remake from the card will drift the same way again. Worth one line in both decisions.
- 杨也's turtleneck in these stills is the dark charcoal brown of his character master and of S07, not the bible's 雾藕灰 #B9A8A3, which is a light warm grey. The master and both approved stills agree with each other, so I did not mark the stills down for it, but the bible line is now the odd one out for the whole apartment scene and only Grace can retire it.
- S17's `prop_states` still says half his face is hidden by the box, while the 2026-12-12 decision line just has him holding the boxes. The stills follow the decision and his face is visible, which also agrees with S15 where he shows his face for the first time. The stale prop state line is worth deleting so it does not steer the next remake.
- In both S23 stills the stack is clamped under his right arm with nothing under the lower box. It reads as carried at the hip in a frame this wide, but it is the weakest physical moment in the two shots and will be the first thing to break once it moves.
- S23_start_c3 has a pale throw draped over the sofa arm beyond the arch that is not in S07 or in the other three stills. Too small to read at this width on its own, but it will show if the cut puts S17 and S23 back to back.
- Light, colour temperature, camera height and the distance between the two people match S07 in all four stills, so the 玄关 setup itself is holding.
