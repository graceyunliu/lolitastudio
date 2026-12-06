# Edit plan: 九尾狐 IV, the journey (Editor; v2 drafted by the auto-edit dry run, Nov 30 2026)

v2 is the first plan drafted the way the auto-edit spec describes (docs/specs/auto-edit-2026-11-29): moves picked from the technique deck by each section's feeling and the 仙侠 scores, one exploration move, Grace's project direction on top. v1 is kept as edit-plan.v1.md.

Written by kb/craft/editing.md section 0. Written after v7 existed, so it also judges v7 against the story. Read: the treatment, beat-map.md, edit-review-v1.md (frame-by-frame notes on every clip), editing.md sections 0 to 4, camera-moves.md edit moves. Creative director and Cinematographer to read; Grace approves the last line.

## 1. Story
After the arrow they leave together; each place in the 山海经 world shows a power, growing from tender (her lotus light) to vast (his phoenix), and they arrive at 扶桑 where the sun rises. The viewer should end feeling **arrival and peace**: he came for her, and now they go east together. Peak: the phoenix and the ride (the song's peak goes here).

## 2. Material (keepers, frame by frame; full notes in edit-review-v1.md)
| Clip | Usable | Best moment | Dead parts | Joins inside | Colour |
|---|---|---|---|---|---|
| S01 lotus path | 0.8 to 5.4 | lotus blooms 1.5 to 3.0; the rise from 3.75 | 0 to 0.8 near static | none | pale dawn, neutral |
| S02 her dance | 0 to 7.9 | mid leap 4.2; landing 6.4 to 6.9; her face 7.6 | none | she drops in from top of frame | pale dawn, neutral |
| S03 dusk climb | 0.4 to 2.5 | none strong | most of it: walking from behind, no move | none | warm dusk (+40) |
| S05_v1 cliff rise | 1.0 to 6.0 | pine sweeps the lens 1.5 to 2.25; spire 3.75 to 5.25 | after 6 | pine occlusion | cool night (-17) |
| S05_v2 cloud sea | 5.0 to 9.2 | approach to the two from behind | 0 to 5 static wide | last frame matches S06 first | cool night (-9) |
| S06 summon | 1.0 to 10.0 | wings rise 5.25 to 6.75; wings open about 8 | hovering after 10 | none | warm fire (+23) |
| S07 the ride | 0.2 to 11.6 | roll 3.75 to 6; dive 6.75; sunrise line 9.75 on | none | cloud whiteout at start | cool sky (-17) to sunrise |
| S09 扶桑 tree | 0 to 9.4 | crane down to the two; phoenix passes at 1.5 and 7.5 | none | none | warm gold (+52) |

Flags: no riders on the phoenix in S07. His fire is only seen once (S06), because beat 4 (his ember, her lanterns) has no clip.

## 3. Feeling per section (section 1 recipes)
| Section | v7 time | Feeling | Recipe |
|---|---|---|---|
| Hook | 0 to 3.5 | thrill, a promise | cut on the beat, hard hits |
| Lotus path (S01) | 3.5 to 6.5 | wonder | slow, one push in, white space |
| Her power (S02) | 6.5 to 13.2 | joy | match the action, one marked moment |
| Journey (S03, S05 x2) | 13.2 to 20.7 | anticipation, slow to fast | quicker cuts, joins through the places, end on scale |
| Summon (S06) | 20.7 to 29.4 | awe, held back then released | hold, then release on the beat |
| Ride (S07) | 29.4 to 38.4 | exhilaration, the peak | the fastest rhythm, cut on the beat |
| Arrival (S09) | 38.4 to 46.2 | breath, peace | slow, no effects, held last frame |

## 4. Style and signature
- Style: **montage** (Grace asked for the Douyin feel). It applies to the hook, journey, summon and ride. The lotus path and the arrival stay quiet, so the busy parts have something to push against.
- Signature move: **step-print burst on her lotus landing** (her power marked, then her face sharp). Edit log: first montage film; parts 1 to 3 were straight cuts, so no conflict.
- Techniques per section, and what changes from v7:
  - Hook: 6 hits with punch zooms, white flash into the story. Keep.
  - Lotus path: ramp past the static start. **Remove the punch zoom** (wonder needs stillness, not a hit).
  - Her power: ramp in, slow on the landing, step print. **Remove the colour split** at 1.0 s, so the step print is the only marked moment.
  - Journey: whip out of dusk, pine occlusion join, ramps. Keep. It ends on the wide of the two above the cloud sea.
  - Summon: **add a 时间凝滞 freeze** (0.4 s hold on the frame before the wings open, then release); the treatment asked for it and it is the held breath before the release. Punch and shake on the wings. **Remove the colour split here**: three hits on one moment is noise.
  - Ride: ramps on the roll and the dive, one colour split on the roll, white flash out. Keep.
  - Arrival: crane down, hold, fade to black. No effects. Keep.
- Ruled out: reverse; a step print anywhere else; shake outside the summon; colour split more than once; flashes inside the quiet sections except as their entry.
- Grade (section 4, not yet done in v7): shape a colour arc instead of flattening it. Dawn pearl silver for S01 and S02 (her silver-white power; her vermilion stays the only strong red) → amber dusk S03 → one shared night blue for S05_v1, S05_v2 and the start of S07 (now -17 and -9, they don't match) → gold fire S06 → sunrise gold rising through the end of S07 into S09. Tools: ffmpeg-skill `color.py` or per-segment `eq` and `colorbalance` in the montage tool.

## 4b. Moves from the deck (v2)

Style 仙侠 (seeded scores, no film verdicts yet). Project direction from Grace (Nov 29): the Douyin feel, many cuts, movement, scenes flashing in and out. That direction lets moves the style is unsure about (punch zoom, whip, speed ramp, shake) into this film; it does not change the style's scores.

| Section | Feeling | Moves | Score (仙侠) | Why |
|---|---|---|---|---|
| Hook | thrill, a promise | 6 hits cut on the beat, 冲击推近 punch zoom on each, 闪白 white flash into the story | punch: unsure (project direction); flash: prefer | the Douyin open Grace asked for |
| Lotus path (S01) | wonder | 呼吸推拉镜 slow push, 变速 ramp past the static start | push: prefer; ramp: unsure (project direction) | stillness; no hit here |
| Her power (S02) | joy | 变速 ramp in, 抽帧 step print on the landing, sharp on her face | step print: prefer | the film's signature |
| Journey (S03, S05) | anticipation, slow to fast | 甩镜 whip out of dusk, 遮挡无缝转场 pine occlusion join, ramps | whip: unsure (project direction); occlusion: prefer | joins through the places |
| Summon (S06) | awe, held then released | 匹配剪辑转场 match cut in, 时间凝滞 0.4 s freeze before the wings, punch and 手持 shake on the release | freeze: prefer; match: unsure; shake: unsure, allowed at the one release | held breath, then release |
| Ride (S07) | exhilaration, the peak | ramps on the roll and the dive; **exploration: 光效擦除 light wipe** on the sunrise flare into 扶桑 | light wipe: unsure, never tried | the one new move this film |
| Arrival (S09) | peace | 呼吸推拉镜 slow push, hold, fade to black | prefer | breath |

Dropped by the deck: 色散 colour split (avoid in 仙侠), which v1 kept once on the ride.

## 5. Gaps (not to be covered with effects)
1. Beat 4 missing (his ember, her lanterns). His power appears only once, hers twice. Needs clip S04 (the job is stuck). Not fixable in the edit.
2. No riders on the phoenix in S07. The story says they ride; the footage shows the bird alone. Regenerate, or accept that the arrival shot implies it.
3. Beat 9 (her bloom meets his fire, she smiles at him) has no clip; S09 ends with them facing camera, which works as a held ending.
4. S11 pull-up ending missing; the fade to black on S09 stands in.
5. No song file: tempo unknown (120 bpm placeholder), and the song's peak can't be placed yet.

## 6. Length and sound
- Length: 46 s now. project.yaml says 85 s (Grace, Nov 28: longer shots for the camera moves; was 30). With eight clips (about 75 s of usable footage) and a montage style, 85 s would mean long stretches of unmarked footage. Recommend 40 to 50 s, and change the target to match. Grace to decide.
- Sound: 为你而来, added in TikTok. Once Grace gives the song section (or audio), measure the beats with ffmpeg-skill `scenes.py --beats` and snap the cuts; the wings opening goes on the song's peak.

Approved by Grace: not yet
