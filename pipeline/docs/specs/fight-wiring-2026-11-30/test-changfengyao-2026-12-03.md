# Test: does the auto-edit planner use the fight beat map? (长风谣, Dec 3 00:16)

Grace, 00:16: "test it now". Ran `bin/autoedit.py plan changfengyao` (the same planner as the Cut tab's Draft the plan; free, nothing rendered, plan not approved). Kept clips used: S02, S03, S04_v2, S05, S06b, S07, S08, S09_v2, S10. Output: projects/changfengyao/edit/plan.md (the Nov 30 draft is in _to_delete/autoedit-beatmap-test-2026-12-03/edit-before/). Compared with the hand cut that was released (structure/recut/recut_v11.py).

## Result: the map is read but not applied
- The planner sees the map: "The fight map timing differs from this cut on S04, S09. Review their speed and freeze cues before applying them." It applied no map cue.
- Why: the shot times in shots.yaml add up to 54.5 s (S08b, 15 s, was added after the map) against a 36.78 s song, so the planner uses its own beat allocation and the map rows no longer line up with any cut.

## Other problems in the draft (against v11 and the fight rules)
1. **Direction read backwards.** "output feels too slow and not enough action" gave "soft dissolves, no flash, punch or burst". It reads the word "slow" as a calm mood. v11 answered the same note with speed ramps, punch zooms and hit stops.
2. **Dissolves on a fight.** Seven shape dissolves and a light leak; L071 and the wuxia lean prefer cut_on_action and hard cuts.
3. **Peak in the wrong place.** S09 sits on the song's loudest stretch (15 to 21 s); the map puts its hits on 32.4, 33.1, 33.9 s (the song's last three hits). The freeze went on S04 instead of the 33.9 s hit.
4. **Ending stretched.** S10 is asked to fill 17.3 s from 5 s of picture.
5. **Missing material.** S06 and S08b have clips but are not kept, so the planner cannot use the crowd fight Grace liked; S01 has no clip.

## What would make the next run a real test
- Project (Grace's call): keep S06_v1 and S08b_v1; re-time shots.yaml to the song (or drop S08b's slot to its used length); add S08b rows to structure/beat-map.md.
- Pipeline chat: (a) don't read "slow" in a direction as "calm" (a complaint about pace means more energy); (b) fight projects default to hard cuts and cut_on_action, dissolves only between places; (c) when the map and the shot times disagree, offer to re-time the shots to the map rather than drop the cues; (d) the signature freeze follows the map's 击中 row marked freeze.

## Second run, 00:21 (in Studio, Cut tab, Draft the plan again)
Changed first: S06_v1 and S08b_v1 kept in Studio (Shots tab); shots.yaml re-timed to the 36.8 s song from the released v11 (backup _to_delete/autoedit-beatmap-test-2026-12-03/shots.before-retime.yaml); beat map v3 with S08b rows and times that match shots.yaml, using only the speed words the parser knows (normal, ramp up, ramp down, slow-mo, freeze; "fast" and "hit stop" are not cues).
- Better: the planner now plans on our times ("cuts follow your plan and snap to the song's beats"); S06 and the S08b crowd fight are in; the only gap is S01.
- Still no map cue applied ("timing differs from this cut on S04, S09"). Two causes: (1) the misread direction puts dissolves on every join, and the overlaps eat time (S09 cut to 2.7 s, peak 28.5 to 31.1 s instead of 32.4 to 33.9 s); (2) S01 has no clip, so everything after it starts about 1 s early (33.5 s of picture for a 36.8 s song).
- Next for a clean test: a direction that does not say "slow" (for example "打戏要快，硬切，跟着鼓点"), or the pipeline fix (a), and S01 either made or its slot set to 0 in the map and shots.
- Also for the pipeline chat: the map has no words for fast (a speed-up) or a hit stop; v11 relied on both.
