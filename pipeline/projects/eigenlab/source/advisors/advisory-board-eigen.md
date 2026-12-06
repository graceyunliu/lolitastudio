# Eigen advisory board: findings and plan (Nov 23 2026)

Three AI advisors (a Seedance engineer, a text-to-video research scientist and a 清华 AI professor; AI advisors in these roles, citing published sources) reviewed everything we had done with Eigen, then read each other's memos and the first experiment. Full memos: `pipeline/projects/eigenlab/source/advisors/`.

## What they agree on

1. **Eigen is, for practical purposes, MiniMax H3** (sped up). Evidence: all five Eigen clip lengths (124, 175, 243, 294, 362 frames) fit H3's frame grid; 768p native size, 24 fps, built-in audio, 15 s cap all match; the public fast H3 is text-to-video only. Unconfirmed by Eigen.
2. **We were writing outside its training format.** H3 is trained on prompts in three fields: `integrated_multimodal_description` (with `[Shot 1]`, `[Shot 2] At 00:05.000…` for cuts), `overall_soundscape`, `non_diegetic_music` (`N/A` = no music), with a fixed English camera vocabulary (Push In vs Zoom In, Pedestal Up, Truck, Arc, Roll, with amplitude and speed). Source: MiniMax's H3 prompt guide and README on GitHub.
3. **E1 (16 clips, run Nov 23 in Studio project `eigenlab`):** the three-field form changed the result more than anything we've tried: softer watercolour, a small guide as written, a much bigger rise, the dark gap clearer. **The field labels matter, not the language:** Chinese inside the fields looked the same as English. **`use_pe` is not H3's rewriter** (it didn't move clips toward this look, and Eigen returns no rewritten prompt), so drop it. No hidden cuts in any of the 16.
4. **The new problem:** the three-field clips all end on the same typical drone postcard: the pagoda dead centre, the canal as a centre line, rows of unnamed houses copied. And all four seeds open on nearly the same picture (less variety between seeds). Causes: the format makes the model obedient and typical; the big rise shows unnamed town; flying along a canal puts the vanishing point in the centre; "right third" is not caption language; the mist sat mid-clip.
5. **The fix for the ending:** a smaller rise that just clears one eave, a dark eave corner or willow in one lower corner, the canal leaving the frame on one side, the pagoda "on the far bank, away from the water", the sun on the opposite side, mist in the ending sentence. Or compose the vista as the opening and reverse the clip.
6. **Vary the wording, not only the seed,** when we need options (seeds converge in this format). A library of tested sentences is worth more than a library of seeds.
7. **Keep the watercolour.** It is the one thing the popular one-take posts don't have.

## Where they disagree

- Whether the 2D watercolour style line weakens camera travel (the engineer says yes; the scientist says E1's watercolour gave our biggest rise). The camera-vocabulary experiment tests it.

## Next experiments (free on Eigen, ranked)

1. **Ending fix:** 3 or 4 new endings on the E1 seeds (12 to 16 runs), b as the control. Score the last frame for symmetry and repeated buildings.
2. **Lunar New Year loop batch:** 5 static watercolour scenes (20 runs), the best 3 re-run in 9:16 and 1:1 on the same seeds; a script finds the best loop point.
3. **Camera vocabulary in the three-field format:** 12 to 14 moves × 2 seeds (24 to 28 runs), including Roll, and a test of whether the style line weakens travel.
4. **Reversed pull-out** for a composed ending (8 runs).
5. **Wording vs seed,** plus whether an automatic scorer agrees with Grace's blind ranking (20 runs).
Skip a separate music test if Grace's listen to E1 is clear.

## Money: the board's unanimous 30-day bet

**A watercolour Lunar New Year loop collection on Etsy** (Year of the Goat, Feb 6, 2027), live by mid-December, with each loop also posted to 小红书 and Reels in the festival weeks. It uses only what Eigen already does well (fixed camera, repeating motion, watercolour, no faces), sells through a shop that already works, and has a hard date. Low seed variety even helps (matching sets).

Later: a series with an author (白猫带路), the "一镜到底 from text only" tutorial angle (saves follow how-tos), Eigen as free previz to win paid commissions finished on Kling or Seedance. Not: mass-produced volume (YouTube stopped paying for repetitive content; TikTok rewards need videos over a minute; China requires visible AI labels since Sep 2025).

## What the board says we missed

- **Read Eigen's terms** on commercial use before listings go live; H3's licence treats the US separately and bars training other models on its output. Etsy buyers need a short licence too.
- **Drift check:** re-run E1 clip a1 (seed 1744881140) regularly; free models change silently.
- **Exit route:** save every prompt with its seed; the three-field prompts also run on official H3 (fal, about $0.05/s) if Eigen goes away.
- **Log every run as data** (prompt, seed, scores, Grace's verdict): her own preference dataset.
- **Studio needs a raw mode / three-field builder:** its "Camera:" prefix and appended Chinese no-music line break the format.
- **Pick one success measure per channel** before posting (saves on 小红书, completion on TikTok, conversion on Etsy).
