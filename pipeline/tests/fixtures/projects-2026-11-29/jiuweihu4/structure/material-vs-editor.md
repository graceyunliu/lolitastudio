# Layer 1 test: do the numbers find what the Editor found? (Nov 29 2026)

tools/analyze.py on the eight clips (8 s to run) against the Editor's frame-by-frame notes in edit-review-v1.md.

| Clip | Editor (by eye) | Numbers (material.json) | Match |
|---|---|---|---|
| S01 | near static start; bloom 1.5 to 3.0; pull back and rise from 3.75 | dead 0 to 1.6; peak 2.8; pull out from 2 | yes |
| S02 | mid leap 4.2; landing 6.4 to 6.9; face 7.6 | peaks 1.0 (drop in), 2.5, 4.7 | partly: found the leap, missed the landing and the face |
| S03 | weakest clip, no camera move | no dead parts, "push in", evenly spread peaks (her steps) | no: motion is not interest |
| S05_v1 | pine sweeps the lens 1.5 to 2.25; spire 3.75 to 5.25; dead after 6 | rise 0 to 3; peaks 2.3, 3.5, 4.7; dead only from 9.2 | mostly; the pine was not flagged as an occlusion |
| S05_v2 | static wide 0 to 5 | slow push in 1 to 9, short dead bits | no: a slow push reads as static to the eye |
| S06 | ring slow 0 to 5; wings rise 5.25 to 6.75; hover from 8.25 | dead 0 to 5.2; pull out 5 to 8; peak 7.2; dead from 10.3 | yes |
| S07 | roll 3.75 to 6; dive 6.75; settle from 9.75 | peaks 4.0, 5.5, 6.5; dead from 12.2 | yes on timing; the roll itself (rotation) has no label |
| S09 | crane down 0 to 5; phoenix passes 1.5 and 7.5 | push in 1 to 8; peaks 3.5, 6.3 | partly |
| Joins | S05_v2 last frame matches S06 first | top matches S05_v1→S05_v2 (0.97), S01→S02 (0.93); S05_v2→S06 only 0.81 | partly: pixel comparison misses a composition match |
| Colour | cool night to warm sunrise | same numbers | yes |

Verdict: the numbers find timing (dead parts, peaks, camera moves, colour) about as well as the eye in 5 of 8 clips and run in seconds. They miss meaning: the landing and the face, a clip that moves but is boring, a slow push that feels static, a composition match. So layer 1 = numbers to find where to look, then a model look at frames at those times for what they mean. Fixes to try: perceived-speed threshold (scale by shot size), occlusion by local drop not clip median, rotation for rolls, a face model, a composition match (edges, not pixels).
