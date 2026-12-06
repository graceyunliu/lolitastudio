# Stills check: 九尾狐 IV: 山海经 journey (为你而来 part 4) (2026-11-28)

Claude, from Studio, checked the two current S02 start stills (`S02_start_gpt1.png`, `S02_start_gpt2.png`) against the S02 card in `shots.yaml`, the yaoshui geography and sun in `scenes.yaml`, the S02 layout guide and top-down map, the neighbouring shots S01 and S03, and the approved masters (girl turnaround with its three zoomed crops, man_full with two crops, the couple scale master with two crops, and the approved yaoshui_dawn reference `media/stills/S01_end_gpt1.png`). Note that the S02 guide and map in `media/qc/blocking/` are stale: they show the dropped walk on the water (camera c02_feet at 0.35 m, marks step_a and step_b), while the live card is the Nov 28 leap (camera c02_follow at 1.0 m, mark her_leap_a, he off frame). I judged both stills against the live card in `shots.yaml` and flag the stale guide below. Nothing was changed, moved or approved; approvals stay with Grace.

**Result: 0 KEEP, 1 FIX, 1 REDO.**

## Verdicts

| Shot | Still | Shape and framing | Who, where, facing | Direction, sun, geography | Identity and costume | Joins | Verdict |
|---|---|---|---|---|---|---|---|
| S02 | start gpt2 | 9:16, medium-wide low over the water, her full figure airborne, deep focus with a large lotus close in the foreground; matches the 低空掠镜 opening | She alone, body just left of centre with hair, gauze and ribbons trailing to frame left, three-quarter toward frame right, trailing foot just pushing off a glowing lotus, arms spread, gaze frame right; he is correctly out of frame | Travel is east toward frame right, ribbons stream back to frame left, low gold sun on the horizon at frame right with its gold column on the water, the lotus path leads away to the wooded far bank at frame right, thin mist, no splash | On model: braided crown with the pearl and flower band, gold pin with pearl drops, long red ribbons, red robe with pale plum embroidery, cream inner collar, sash with jade plaque and cream tassel, pink gauze oversleeves, cream shoes with red florals; the robe is the only saturated red; the forehead mark is below readable size at this figure scale | Water, mist, bank and sun all join S01 end, but the two lotuses nearest the lens are raised crystal flowers where S01 end has thin flat ripple blooms lying on the surface, so the path reads as a different effect across the cut | **FIX** |
| S02 | start gpt1 | 9:16, but the framing is a hem and feet detail at ankle height, roughly the old c02_feet at 0.35 m; the card asks for a medium-wide side follow at waist height with her full figure | Two people, not one: his cream and sage hem and boots at frame left, her red hem and shoe at frame right, both standing still on the water; the card wants her alone mid-leap and him off frame left | They stand facing away toward a low sun that sits near frame centre behind a mist line, not the low gold sun at frame right; no leap, no travel toward frame right; one warm gold lotus ripple under his foot and a thin line of small ones receding to centre | Costume reads right: his layered cream robe with the sage panel and wrapped cream boots match man_full, her red to white ombre skirt with pale plum embroidery and the cream shoe with red florals match the girl master and the couple crop; no competing saturated red | Light and water match S01, but it is the dropped walk on the water, so it cannot cut as the leap; S03 is a new place and is unaffected | **REDO** |

## Fix lines for ChatGPT (attach the still named, then paste the line)

**S02 start gpt2** (attach `media/stills/S02_start_gpt2.png`, then `media/stills/S01_end_gpt1.png`, then `masters/girl-turnaround-16x9.png`):

> Edit this image: keep her pose, face, hair ornaments, red robe, gauze and vermilion ribbons, the still water, the mist, the far wooded bank and the low gold sun at frame right exactly as they are; change only the two large glowing lotuses nearest the camera so they lie flat on the water surface as thin glowing lotus shaped ripple rings like the ones in the attached S01 end still, not raised crystal flowers. vertical 9:16, no text.

~~~autofix
S02 start gpt1 | REDO | auto | - | it is the dropped walk on the water: both of them at ankle height standing still, where the live card wants her alone mid-leap, full figure, camera at waist height, with him off frame left
S02 start gpt2 | FIX | auto | media/stills/S02_start_gpt2.png; media/stills/S01_end_gpt1.png; masters/girl-turnaround-16x9.png | Edit this image: keep her pose, face, hair ornaments, red robe, gauze and vermilion ribbons, the still water, the mist, the far wooded bank and the low gold sun at frame right exactly as they are; change only the two large glowing lotuses nearest the camera so they lie flat on the water surface as thin glowing lotus shaped ripple rings like the ones in the attached S01 end still, not raised crystal flowers. vertical 9:16, no text.
~~~

## Notes

- The S02 blocking guide, the map and the brief's layout line all describe the dropped walk on the water, including "exiting frame right by the end". The live card is the leap. Regenerate `S02_view.png` and `S02_map.png` from c02_follow and her_leap_a before the next check, or the guide will keep contradicting the plan.
- gpt1 is a good frame in itself and the costume detail is clean. It is simply the old shot. Grace may want to keep it as a cutaway somewhere rather than lose it.
- The lotus look is drifting between shots: S01 end has small flat warm gold ripple blooms, gpt2 has large white crystal flowers standing out of the water. Worth settling one look for the whole lotus path, since S01 and S02 cut straight together.
- Her forehead mark cannot be resolved at this figure size in gpt2, so it is not a fix here. Watch it on the clip, where L026 drift on a full body leap is the known risk.
- Screen direction holds in gpt2: she travels toward frame right, ribbons trail left, sun at frame right. That is right for the east rule and for the cut out of S01.
