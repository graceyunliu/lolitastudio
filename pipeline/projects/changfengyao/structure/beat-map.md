# 长风谣 beat map v3 (Dec 3, 2026)

Fight beat map in the 锣鼓 shape (定场, 起势, 攻, 挡, 击中, 亮相, 收势). v3 re-times v2 to the 36.8 s song and adds S08b, the crowd fight, from the released hand cut (structure/recut/recut_v11.py). Times match `shots.yaml` so Studio's planner can apply the cues. The cold open is an edit choice, not a row. v2 is in _to_delete/autoedit-beatmap-test-2026-12-03/beat-map.v2.md. If this file and shots.yaml disagree, shots.yaml wins.

36.8 s, 19 beats, 5 impacts; the main impact is S09 on the song's last hit, 33.9 s.

| # | Shot | In | Dur | Phase | Action | Speed (edit) | Song cue | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | S01 | 0.0 | 1.0 | 定场 | he walks out of the dusk glow | normal | full band from 0 s | no clip yet |
| 2 | S02 | 1.0 | 2.0 | 起势 | he stops; snow between them | normal | steady drive | no action: speed up 2.5x in the edit (the map has no fast cue) |
| 3 | S03 | 3.0 | 1.5 | 起势 | she draws the sabre | normal | lead-in | cut on the draw |
| 4 | S04 | 4.5 | 0.5 | 攻 | last step of the charge | ramp up | lead-in | |
| 5 | S04 | 5.0 | 1.0 | 击中 | first clash [CLASH-FX] | slow-mo | hit near 5 s | spark hides contact; punch zoom and a 3-frame hit stop in the edit |
| 6 | S04 | 6.0 | 4.5 | 攻 | he breaks into the bamboo, she chases | normal | steady drive | 1.25x in the edit (the map has no fast cue) |
| 7 | S05 | 10.5 | 1.0 | 击中 | they collide in the grove | normal | drive | |
| 8 | S05 | 11.5 | 1.0 | 亮相 | blades locked in an X | normal | holds | jump cut past the dead sparring |
| 9 | S06 | 12.5 | 2.0 | 攻 | killers drop from the canopy | normal | build | reversal |
| 10 | S06b | 14.5 | 1.0 | 亮相 | the look and the nod | normal | holds | trust moment |
| 11 | S07 | 15.5 | 1.0 | 起势 | they break the lock, back to back | normal | build to 17 s | trim before they face the camera |
| 12 | S08 | 16.5 | 1.0 | 起势 | killers close in | normal | loudest moment 17 s | no action: speed up 2.5x in the edit |
| 13 | S08b | 17.5 | 1.0 | 攻 | whip into the crowd fight | normal | loudest stretch 15 to 21 s | |
| 14 | S08b | 18.5 | 6.0 | 攻 | wave after wave, his strike, her strike | normal | drive | punch on the two spark hits |
| 15 | S08b | 24.5 | 1.0 | 击中 | a killer flung, snow burst [CLASH-FX] | normal | hit | hit stop and punch zoom in the edit (the map has no hit-stop cue) |
| 16 | S08b | 25.5 | 4.0 | 挡 | regroup back to back; the last wave | normal | dip | breath before the finale |
| 17 | S09 | 29.5 | 2.9 | 攻 | killers rush in; both cut outward | ramp down | build to 32 s | the one slow-motion beat goes on the cut |
| 18 | S09 | 32.4 | 2.1 | 击中 | killers flung, bamboo falls [CLASH-FX] | freeze | hits 32.4, 33.1, 33.9 s | main impact; freeze at 33.9 s |
| 19 | S10 | 34.5 | 2.3 | 收势 | they stand among the fallen | normal | fades by 36.8 s | slow push |

## What the map shows

- Five impacts: 5, 10.5, 24.5 and 32.4 to 33.9 s, plus the small bursts. The crowd fight fills the old gap from 17 to 33.9 s.
- No action shots (S02, S08) are fast; the one slow-motion beat and the one freeze are both on S09.

## Small bursts (Grace, Nov 30 04:42: yes)

From the fight-refs study: the cut-montage references put a burst on nearly every hit (deck card `impact_burst`). Here they fill the 17 to 33.9 s stretch with small hits, made as overlays in the edit, so no new generation. Each is small and short (0.2 to 0.3 s), so the four big impacts still read bigger. Film time, on the song's whole-second pulse.

| Time (s) | Shot | Burst |
|---|---|---|
| 12, 14, 16 | S04 chase | snow clumps knocked off the bamboo as they pass |
| 19, 21 | S05 lock | a spark off the grinding blades (keeps the 5 s lock alive on the loud stretch) |
| 23, 24 | S06 | a snow puff on each killer's landing (hit at 23, push at 24) |
| 25 to 26.5 | S06b | none: the look stays clean |
| about 27 | S07 | a spark as the blades are thrown apart |
| 30 | S08 | snow puffs under the killers' feet (hit at 30) |

Editor: place them at the edit gate, after the clips are kept; move each to the frame where the contact actually happens in the kept take, staying on the nearest pulse.
