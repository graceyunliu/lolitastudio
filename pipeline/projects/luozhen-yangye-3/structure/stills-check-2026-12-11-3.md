# Stills check: 罗真与杨也 · plan test (2026-12-11)

Claude, from Studio, checked one still (`S01_start_c4.png`) against the layout guide `media/qc/blocking/S01_view.png`, the camera, marks and room look in `scenes.yaml`, the S01 spec and locks in `shots.yaml`, the gallery look in `bibles/characters.yaml`, the approved character masters `masters/luozhen.png` and `masters/yangye.png` with their zoomed crops, the pair master, and the two approved prop masters for the artwork and the bench. Nothing was changed, moved, made or approved; approvals stay with Grace.

**Result: 0 KEEP, 0 FIX, 1 REDO.**

## Verdicts

| Shot | Still | Shape and framing | Who, where, facing | Direction, sun, geography | Identity and costume | Joins | Verdict |
|---|---|---|---|---|---|---|---|
| S01 | S01_start_c4.png | 16:9, 2048x1152, no text; wide master look consistent with 20mm, but the far wall reads about 6m from camera rather than the planned 14m to ARTWORK_FRONT, so the far figure is mid sized rather than tiny and the deep 留白 walk is much shallower than the plan | Far left third: a short haired figure in a dark long coat, profile toward frame right, standing several metres left of and short of the artwork. Near right: a woman with a low chignon in a charcoal coat, profile toward frame left, larger and pushed further right than the guide's placeholder, cropped at the right edge. The plan and the guide put 罗真 far at ARTWORK_FRONT and 杨也 near at ENTRANCE; this still has them the other way round | Diffuse cool white daylight from the one centred recessed skylight band, a soft spot on the artwork, no hard shadows, as the scene asks (no sun bearing for this interior). Geography right: bench on the left wall, lone artwork centred on the far wall, entrance behind camera. The two eyelines do cross, left figure looking right, right figure looking left | No camel coat anywhere in frame. 罗真's master and crops fix her gallery look as 驼陶色 single breasted wool coat over a cream turtleneck with long loose straight hair; the near woman wears what reads as 杨也's charcoal coat and a low bun. The far figure's hair is short and dark, matching nothing in 杨也's master (messy hair) nor 罗真's; his light grey crew neck under the coat is not readable at that size. The scene's one warm point is gone | Breaks the cut to S02, which holds 罗真 alone at the artwork on a 50mm single, right third, camel coat, hair down. From this frame the next shot would change both who is where and what she wears | **REDO** |

## Recurring props

| PROP | S01_start_c4.png | artwork | SAME | abstract blue grey ink wash canvas, thin dark frame, light mass top centre and dark mass down the right edge as in the master, lit by one soft spot from above; it spans about 40 percent of the far wall, which reads as about 1.8m to 2m on a roughly 5m wall, the stated size |
| PROP | S01_start_c4.png | bench | SAME | backless pale oak bench on the left wall, plank end legs with one low stretcher rail and a slightly live edged top, matching the master; sits in the first third of the left wall as the scene asks, empty |

## Fix lines for ChatGPT (attach the still named, then paste the line)

None. The one still is a REDO, not a one edit fix.

~~~autofix
S01 start | REDO | auto | - | the two people are swapped and miscostumed: the near figure on the entrance mark is a woman with a low bun in a charcoal coat, the far figure on the artwork mark reads as the man, and nobody wears 罗真's camel coat with long loose hair, so camera, costume and hair all need remaking from the card
~~~

## Notes

- There is no `media/qc/blocking/S01_map.png` in the project, only `S01_view.png`. The top down geometry was read from the `marks` and `cameras` blocks in `scenes.yaml` instead (camera at 2, 0.3 at 1.7m on 20mm; ENTRANCE at 2.5, 1; ARTWORK_FRONT at 2.5, 14).
- The room itself is right: matt white plaster, pale white oak floor, one continuous centred recessed skylight band, no other fittings, lone lit artwork on the far wall, pale wood bench on the left wall. It is the gallery, not another room. What is wrong is depth: the hall reads wide and shallow, not 一条狭长. The prop sizes are consistent with each other, so the remake should push the far wall back rather than shrink the painting.
- The near figure is both bigger and further right than the guide's placeholder, which sits centred on the right third line. Worth watching on the remake so that 杨也 does not get cropped by the right edge.
- `bibles/characters.yaml` and the approved masters agree on 罗真's gallery look (long loose hair, 驼陶色 coat, cream turtleneck), so there is no bible versus master conflict here and nothing on this shot needs Grace to decide.
- 杨也's light grey crew neck under the charcoal coat cannot be read at the planned distance. If that layer matters on screen, it will only ever be checkable from S03 and S04, not from this master.
