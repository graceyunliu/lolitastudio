# Edit plan: sky-palace combo test A, one take (TEST-combo-A), Dec 4 2026

## Sources read
- pipeline/team/cards/editor.md (edit plan first, own plan per take L083, fights: hit-stop, cut to what is hit)
- kb/craft/editing.md (section 0 plan, 0b repair, 1 feeling then rhythm and "one shot, one state", 4 night grade, 7 震撼 recipe, test log: speeds for 24 fps content, freeze `at` 2 frames before a piece ends, skip impact_frame when the clip already bursts, clip's own sound on contacts)
- kb/craft/techniques.yaml (cards: speed_ramp, hit_stop, punch_zoom, handheld, jump_cut, time_freeze, impact_frame)
- kb/craft/fight-rhythm.md (phases; phrase rule 1 fast fast fast STOP; 亮相 1.5 to 3 s with movement inside; one freeze at most)
- structure/beat-map.md and structure/edit-plan-duel-g03.md (the song: luz_roja_slowed from 0:24, kick every 0.535 s, dropout 7.5 to 9.37, kick return 9.37, full bass 13.1)
- edit log in editing.md: last film's signature was time_freeze, so this one is different

## The test (same for A and B, so only the material differs)
One-off chat test, not a film. Question: does the combo read better when the model cuts (B) or when the editor cuts a one-take (A)? Decided by Grace on the finished cuts: which is more connected and more powerful while each move still reads.
Held equal: grade, song section logic (the landing on the full bass at 13.1), effect strengths, sound (clip sound kept under the song, engine boom on hits; no extra whoosh layer), speeds 1.0, 1.25, 2.5 only plus one interpolated slow-in, length about 8 s.

## 1. Story
She skims the roof, springs up, dives into a flurry of crescent cuts and lands hard. The viewer should feel the build and the weight of the landing.

## 2. Material (sheets every 0.25 s and 0.125 s, media/qc/combo/)
- 0.00-1.60 燕子抄水 from behind and to the side, low over the tiles. Usable.
- 1.60-2.50 she stops on the eave and stands (dead), then jumps.
- 2.50-3.50 an air spin with a green ring (not our palette, not the 踏空 steps asked). Usable fast.
- 3.50-4.40 she drops toward the roof. Usable.
- 4.40-7.30 the flurry: angle changes inside the take, tiles break. Hits by eye: 4.50, 5.00, 5.37, 6.25, 6.75. Best stretch.
- 7.30-7.75 landing: blade strikes, roof cracks at 7.42. Best moment.
- 8.00-10.00 still pose, almost nothing moves (dead after about 1.2 s).

## 3. Feeling per section
skim: quiet tension (起势, in the song's dropout) · eave and spin: rising (攻) · flurry: thrill (攻, 震撼 hits) · landing: the one 击中 on the full bass · pose: 亮相, then end once.

## 4. Style and signature
Montage, 震撼 recipe on the flurry and landing. Signature: slow-into-snap on the landing (0.25x interpolated for 0.12 s of source, then real speed into the contact, 4 held frames, punch, heavy shake). Not reused from the last film (time_freeze).

| Section | Source | Speed | Moves and why |
|---|---|---|---|
| skim | 0.00-1.60 | 1.25 | tighten, keep the motion whole |
| eave | 1.60-2.50 | 2.5 | dead standing: one shot, one state |
| spin | 2.50-3.50 | 1.25 | green ring passes fast |
| drop | 3.50-4.40 | 1.25 | |
| flurry | 4.40-7.30 | 1.0 | hits 4.50 s2, 5.00 s2, 5.37 s1, 6.25 s2, 6.75 s1; punch and shake on s2; no impact_frame (the arcs already flash) |
| landing | 7.30-7.75 | 0.25 then 1.0 | signature; hit s3 at 7.42, 4 frames held with sound kept, punch 15%, shake 50 px |
| pose | 8.00-9.20 | 1.0 | 1.2 s 亮相, fade 0.3 |
Ruled out: breathing_push (pose is held, a push would stretch dead frames), white impact frames.

## 5. Gaps
The green ring and the missing 踏空 steps can't be fixed in the edit (generation). The pose has nothing moving inside it; trimmed to 1.2 s.

## 6. Length and sound
About 8.0 s. Song offset 30.56 s so the landing contact sits on the full bass (37.1 s of the song); the skim plays in the dropout.

Approved by Grace: 2026-12-04 20:36 ("ok go"). Cut as edit/combo-A.yaml v1.
