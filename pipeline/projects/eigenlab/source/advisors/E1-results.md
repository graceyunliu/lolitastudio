# E1 results (run by the main chat, Nov 23, Studio project `eigenlab`)

16 clips, eigen_h3, 768p, 9:16, 15 s. Four prompt forms × the same 4 seeds (1744881140, which made F02 v2; 11; 2026; 777777). Prompts exactly as sent: e1_prompts.json (a = current Chinese F02 v2 prose plus Studio's Chinese no-music line; b = the t2v scientist's English three-field H3 prompt; c = the same three fields with the description in Chinese; d = a with use_pe on).

Contact sheets: seed1_abcd.jpg … seed4_abcd.jpg (rows top to bottom: a, b, c, d; 8 frames start to end).

Hard cuts (ffmpeg scene > 0.35): **0 in all 16.**
Eigen's response has **no expanded-prompt field**, even with use_pe on (keys: aspect_ratio, created_at, download_url, duration, error, finished_at, hardware, id, inference_seconds, model, output, processing_seconds, request_origin, resolution, seed, stage, started_at, status, status_url, use_pe).
**Music: not yet judged.** Grace will listen (b and c have `non_diegetic_music: N/A`).

Main chat's read of the sheets (check it yourselves):
- **a (Chinese prose):** the swallow is large and centred in front of the lens; warm, glossy painterly-3D look; modest rise; ends with the pagoda off-centre (closest to the prompt's "right third"). a1 is near-identical to F02 v2 (same seed).
- **b (English three fields):** a different look: softer, misty, more watercolour wash; the swallow is small, as written ("tiny"); a much bigger rise, ending in a high aerial; the dark gap reads clearly in b1 and b2; but the ending puts the pagoda **dead centre** with the canal and rows of near-identical houses running symmetrically to it (tiling at the end). Very consistent across seeds: all four b clips open on almost the same composition (a pavilion bridge on the left, small swallow, centre).
- **c (three fields, Chinese description):** almost the same as b. The field format seems to matter more than the language.
- **d (Chinese + use_pe):** close to a in look (big swallow, warm), but the dark arch shows in d1, d3 and d4 and close passes are strong; endings vary. use_pe did not move it toward b.
