# Round 2: the 清华 AI professor

To Grace, Nov 23, 2026. I read both memos, E1's results and prompts, and the four contact sheets myself, and the full lessons file (L044 to L054).

## 1. Where I agree and disagree

**We agree on the core,** and we got there independently: Eigen is a fast H3, and the three-field format is the main lever. The Seedance engineer found the strongest evidence. All five of Eigen's frame counts fit H3's 17k+5 frame grid, and FastH3 (the open 4 to 8 step version) was distilled for text-to-video with audio only, which would explain why Eigen takes no images. I now treat the H3 link as settled for practical purposes. That also makes his warning count: in FastH3, "difficult motion" stays below the full model. Banks and spirals may simply have been lost in the speed-up, so a fake roll in post may end up the reliable route.

**I disagree with three things:**
- **Seeds as camera paths (scientist's E4).** E1 shows that in the native format, all four seeds opened on almost the same picture and flew almost the same path. The prompt sets the path, not the seed. A library of tested *sentences* is worth more than a library of seeds.
- **"3D CG with watercolour texture" (engineer's Exp 6).** E1 just made the watercolour softer and truer. That look is the one asset nobody else has. I would not spend runs trading it for a better push.
- **Long YouTube ambience videos (both).** YouTube doesn't monetise "repetitive" content, and it takes months to build a channel. Not a 30-day move.

**Where I was wrong or overtaken:**
- My rewriter-harvest test is closed: Eigen returns no expanded prompt, and `use_pe` didn't move clips toward the three-field look (arm d), so Eigen's rewriter is not the published one.
- Drop `use_pe` for good. Claude writes the three fields from the published guide. The scientist's $1 fal probe isn't needed.

## 2. What E1 tells us

**What it settles:**
1. **The field structure is the switch, not the language.** b (English) and c (Chinese inside the fields) look almost the same. My reading: every training caption began with those field labels, so they work like a key that puts the model into the mode it was trained in. Grace can **keep writing Chinese inside the English labels**. Her precise Chinese nouns survive, and Chinese uses fewer characters, which leaves more of the 2,000.
2. **The vocabulary is obeyed.** "Tiny… in the lower third" gave a small guide. "Pedestals up with large amplitude" gave a much bigger rise. Amplitude words work.
3. **The softer watercolour** comes from the style line being read as a style label ("2D-animated, watercolor" are in the guide's style list). As loose prose, "手绘 2D 动画" drifts to glossy donghua.

**What it doesn't settle:**
- **Music.** Grace's listen is still pending. A music detector (YAMNet) on the 16 clips would give a number in minutes.
- **Hidden cuts.** E1 found 0 cuts in all 16 clips, but this route never changes place, so it doesn't test the cut theory.
- **Push vs zoom.** Not measured yet.

**Why the ending went centred, symmetrical and tiled.** Four causes stack:
1. **Height.** "Large amplitude" plus "from high above" lifted the camera far higher than a's "just above the eaves". A higher camera means more unnamed town in frame, and unnamed things tile (L045).
2. **Axis.** The prompt puts the pagoda at the end of the canal. From high up, that makes a one-point perspective with the canal as the centre line: the 中轴 our own rules ban.
3. **Postcard default.** A high, still shot of a landmark at sunset is drone postcard footage in the training data: landmark centred, sun behind it. "Right third" is a photographer's phrase that captioners rarely write, so it is only weakly obeyed. Sizes and named objects are obeyed; grid positions are not.
4. **Seed collapse.** The native format brings the prompt close to the training captions, and a guidance-distilled model then goes straight to its single most typical answer. That is why the seeds converge. The precision is the gain, and the typical answer is the cost.

**The fix:** keep everything in b and replace only the ending with things the model *does* obey:
- a lower rise;
- a named object in the foreground (an eave corner and a willow);
- the canal leaving the frame on the left, so it no longer points at the pagoda;
- the pagoda described by *place* ("on the far bank, away from the water"), not by grid;
- the sun on the other side;
- mist over everything past the first two houses.

## 3. Next 5 experiments, ranked

All on eigen_h3, 768p, `use_pe` off, with Studio's camera field and no-music line empty. E1's seeds are **S = 1744881140, 11, 2026, 777777**.

**1. Ending fix (12 runs).** Use prompt b, but replace everything from "Toward the end…" with one of three endings. b itself is the existing control (high rise, no anchor). 3 endings × S.
- **Low, no anchor:** `Toward the end the swallow rises out of frame and the camera pedestals up with small amplitude at slow speed until it is just above the grey tiled eaves, then holds a static shot through the end of the video: a slender brick-and-timber pagoda stands in the right third against the sunset, and the canal curves from the lower left into the distance.`
- **Low, with anchor:** `Toward the end the swallow rises out of frame and the camera pedestals up with small amplitude at slow speed until it is just above the grey tiled eaves, then holds a static shot through the end of the video: the dark corner of a tiled eave and a hanging willow branch fill the lower left foreground; the canal bends away and leaves the frame on the left; a slender brick-and-timber pagoda rises on the far bank to the right, away from the water; the setting sun glows low on the left behind thin clouds; the roofs beyond the first two houses dissolve into mist. Only the lamplight reflections on the water keep moving.`
- **High, with anchor:** the same text as "low, with anchor", but with "large amplitude", and "until it is high above the rooftops, looking diagonally across them" in place of "until it is just above the grey tiled eaves".

How to judge:
- Is the pagoda off-centre in the last frame?
- A mirror-symmetry score: compare the last frame with its own left-right flip.
- The tiling check.
- Grace's blind pick.

**Decides:** the standard ending sentence for every flythrough, and whether height or the anchor is what matters.

**2. Lunar New Year loops (20 runs, then winners re-run).** This serves the money bet below. 16:9, 10 s, S. Template:
```
integrated_multimodal_description: [Shot 1] 2D-animated, hand-painted watercolor with soft washes, gentle ink lines and visible paper texture; {palette}. {scene}. The camera holds a perfectly static shot throughout the entire video. {motion}. Nothing enters or leaves the frame.

overall_soundscape: {ambience}

non_diegetic_music: N/A
```
Five scenes:
1. A red lacquered courtyard gate at night with a diamond of red paper on the door reading "福"; two paper lanterns sway gently while snow falls.
2. A lattice window with a red paper-cut of a goat; one candle flickers behind it while snow falls outside.
3. A tea table with a steaming teapot, a plate of mandarin oranges and a plum branch in a vase.
4. A small white goat asleep in straw against a dark wooden wall, breathing slowly. White animal on dark wood, per L036.
5. Red lanterns reflected in a still canal at dusk, the reflections rippling.

Then re-run the 3 best in 9:16 and 1:1 with the same seeds. This also shows whether a seed carries over to another shape.

**Decides:** which 3 scenes become listings, whether "福" renders correctly, and whether Eigen's ambience is clean enough to sell as is.

**3. Camera vocabulary, in format (24 runs).** Base: `[Shot 1] 2D-animated, hand-painted watercolor…; a watercolor canal at dusk: a red wooden pillar close in the left foreground, a stone arch bridge in the middle distance, misty hills far behind. The camera {MOVE}. Only the water and mist move.` with `non_diegetic_music: N/A`.

Twelve moves, on seeds 11 and 2026:
- pushes in, large amplitude, slow speed
- zooms in, large amplitude, slow speed
- trucks left
- pedestals up, large amplitude
- tilts up
- pans right
- arc shot to the left
- arc shot to the left while pedestaling up
- rolls clockwise, small amplitude
- rolls counterclockwise, large amplitude
- tracking shot behind a tiny swallow
- static

Score with the scientist's flat-warp check (a zoom fits one flat image warp; a real push leaves parallax) and the roll angle.

**Decides:** a verified camera table for the kb, and whether banks have to be done in post.

**4. Reversed ending (8 runs).** E1 showed the model obeys its openings strongly. So open on the "low, with anchor" composition from test 1, then: `The camera pulls out and pedestals down with large amplitude at slow speed, sinking past the eave to water level between the canal walls.` No swallow, nothing falling. Seeds S, plus 2 more seeds of your choice. Reverse each clip in ffmpeg and compare with test 1's winner.

**Decides:** whether forward-with-anchor or reverse is the standard way to land a composed ending.

**5. Wording vs seed variety, plus the scorer (20 runs).** Take test 1's winner: 5 paraphrases × S.
- Each paraphrase keeps the meaning but changes one thing: the order of the middle sentences, the opening landmark, the gate type, the time of day, or the guide (a swallow or a drifting paper lantern).
- Measure how different the contact sheets are across seeds vs across paraphrases (image-feature distance).
- Grace ranks blind; compare with the automatic score.

**Decides:** whether best-of-N searches over wording or over seeds, and whether the scorer can filter before Grace looks.

Next after these: the three-shot white cat (both other memos propose it). It's the gate to a series.

## 4. Money and 流量: the best bet for the next 30 days

**A Lunar New Year loop collection on Etsy, for the Year of the Goat (Feb 6, 2027).**
- **Money arrives within the window.** Etsy is a storefront that already sells for Grace. Buyers need the files in January, so listings must be live by mid-December: exactly the next 30 days.
- **It plays to Eigen's strengths:** static camera, motion that swings back and forth, watercolour, ambient sound. It avoids the weaknesses (paths, endings, tiling; repeated lanterns read as plenty here, not as an error).
- **Cultural precision shows here.** A generic "Chinese New Year" stock loop gets the details wrong; hers won't.
- **Bundles cost nothing extra:** 16:9, 9:16 and 1:1 from the same seeds.
- **The same clips are the 流量 posts** on 小红书 and TikTok in the festival weeks, with the three-field prompt shown below, which is the how-to format people save.

The other options take longer to pay:
- The how-to series builds an audience that pays later.
- TikTok's rewards need 10K followers.
- Commissions need a portfolio and a sales cycle.

## 5. Outside my lane: what the board missed

1. **Freeze a test set.** "Free" models change without notice. Re-run E1's 16 clips monthly as a check. If the same seeds start giving different clips, Eigen has changed, and every saved lesson needs rechecking. Keep the paid image track ready as a backup.
2. **Log every run as data.** Record prompt, seed, arm, scores and Grace's verdict in one table. In six months that is her own preference dataset for this model: the same raw material VPO and Prompt-A-Video train on, and a moat in itself.
3. **Studio has to pass prompts through untouched.** Its "Camera:" prefix (L054) and its Chinese no-music line break the three-field format. Studio needs a raw mode.
4. **Licence:** still unchecked. Read Eigen's terms before the LNY listings go live.
