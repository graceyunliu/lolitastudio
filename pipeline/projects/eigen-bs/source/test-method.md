TEST METHOD (cheap batch of 150 to 200 clips on Eigen)

Batch: 80 to 90 unique prompts, each run as an EN/ZH pair, for 160 to 180 clips. VBench prompts have official Chinese versions; for the rest, translate them once. Use landscape 10 s by default. Use 15 s only for multi-beat or dialogue prompts. Run about 20 people and social-media prompts a second time in vertical.

Seeds: run one seed on the first pass. Re-run the top 15% and any surprising failures with 2 more seeds before drawing conclusions.

What to log for each clip: ID, category tag, language, aspect ratio, duration, seed, prompt version (plain or H3 format), render time, file name, the five scores, keeper (yes/no), and a failure note.

Scoring, 1 to 5 on each of:
- Adherence: 5 means every ingredient shows up, 1 means a different scene.
- Motion: smooth, physically believable, and the action actually finishes.
- Visual: sharp, good composition, stable style.
- Sound: matches what's on screen, timing lines up, and speech fits the lips.
- Artifacts: 5 means none. Watch hands, morphing, flicker, garbled text, and audio drift.

Fast reads:
1. Sort by category average and look for categories that average 4 or above with a narrow spread.
2. Compare EN against ZH for each pair.
3. Compare plain against H3 format on 10 matched prompts.
4. Use the counting ladder (2, 4, 6, 9) to find where counts break.
5. Have one person score blind to the prompt version, at 30 seconds per clip, with headphones on.
