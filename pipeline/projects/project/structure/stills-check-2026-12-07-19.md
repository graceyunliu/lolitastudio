# Stills check: 罗真与杨也 (2026-12-07)

Claude, from Studio, checked the three current start stills for S11 (`S11_start_gpt1.png`, `S11_start_gpt2.png`, `S11_start_gpt3.png`) against the S11 card in `shots.yaml` and its Studio decision line, the scene 2 marks, cameras and lighting in `scenes.yaml`, the camera view guide `media/qc/blocking/S11_view.png`, the approved character masters with the zoomed crops listed in the brief, and the neighbouring shots S10 and S12 in `shots.yaml` (with the current S10 still `S10_start_gpt4.png` read for the reverse angle join). Nothing was changed, moved or approved; all approvals stay with Grace.

**Result: 1 KEEP, 0 FIX, 2 REDO.**

## Verdicts

| Shot | Still | Shape and framing | Who, where, facing | Direction, sun, geography | Identity and costume | Joins | Verdict |
|---|---|---|---|---|---|---|---|
| S11 | start gpt1 | Vertical 9:16, not the project's 16:9; a medium close shot down to the waist with both arms crossed, not the 85mm head and shoulders close-up the card asks for | 罗真 alone, but centred in frame rather than on the right third; head near frontal, eyes close to camera rather than clearly off to frame left | Warm interior, single practical plus a second table lamp on a cabinet at frame left; a dark wooden entry door fills the wall directly behind her, so the door reads on her side of the room instead of behind camera | Bun, dusty rose knit, no jewellery, face reads as the master; arms crossed is the S05 wall pose, not the S11 beat | Breaks the S10 mirror: her gaze does not clearly go screen left to 杨也, and the door behind her contradicts the door side established in S10 | **REDO** |
| S11 | start gpt3 | 16:9, correct; 85mm head and shoulders close-up, shallow background, eye level as the camera entry asks | 罗真 alone in frame, head and shoulders on the right third, eyes turned off frame left toward 杨也, breathing space left open on the side she looks | Warm single practical: a lit sconce on the entry wall behind her at frame left, warm key from that side, no window and no daylight, interior evening as scene 2 asks | Loose bun with stray strands, dusty rose knit, almond eyes with the outer corners slightly down, the small mole on her left jaw, bare of jewellery, all matching the master crops | Mirrors S10 exactly: he is left looking screen right, she is right looking screen left; wall tone and warm practical carry over, and she is in the scene 2 loungewear S12 continues | **KEEP** |
| S11 | start gpt2 | 16:9, correct; over the shoulder medium close, wider than the 85mm single the card asks for | 罗真 on the right third looking screen left, correct, but a dark haired figure in a dark turtleneck sits out of focus in the left foreground, which the decision bans outright (no back of a head, no shoulder in the foreground) | Warm wall sconce and a console at frame left; the entry door with its lock hardware stands directly behind her, so the door is on her side of the frame while S10 puts it on his | Bun, dusty rose knit, lips and brows read as the master; no jewellery | Duplicates the S07 over the shoulder look instead of the clean reverse of S10, and the door behind her crosses the left and right geography held since S07 | **REDO** |

## Fix lines for ChatGPT (attach the still named, then paste the line)

No FIX stills this round.

~~~autofix
S11 start gpt1 | REDO | auto | - | vertical 9:16 in a 16:9 project, and a waist up arms crossed medium instead of the 85mm head and shoulders close-up on the right third
S11 start gpt2 | REDO | auto | - | an out of focus head and shoulder sits in the left foreground although the decision asks for 罗真 alone, and the entry door stands behind her instead of behind camera
~~~

## Notes

- `S11_start_gpt3.png` is the only one of the three that matches the S11 decision line, and it holds the S10 reverse cleanly. If Grace takes it, the two REDO lines are only worth running if she wants alternates.
- The plan contradicts itself on shape. `project.yaml` and this brief say 16:9, but every scene 2 camera in `scenes.yaml` carries `aspect: '9:16'`, and the guide `S11_view.png` is drawn 9:16. That is the likely reason gpt1 came back vertical. Worth correcting the aspect fields before more stills are made.
- There is no `S11_map.png` in `media/qc/blocking`, and `S11_view.png` is a flat fill with only the thirds lines and a sliver of floor, so it confirms the 85mm tightness and nothing else. The geography was read from the scene 2 marks instead: camera at -1.5, -1.5 facing her mark at -1, -2, with the door at 1, 2 behind camera.
- The 玄关 practical drifts between shots: S10 shows a hanging copper dome pendant, gpt3 shows a wall sconce. Both read as one warm practical, and the S11 decision does ask for a sconce, but the fixture should be settled as one object before the clips, since scene 2 is built on a single source.
- Left and right hold across the run of dialogue shots: 杨也 left, 罗真 right, from S07 through S10, gpt3 and on to S12.
