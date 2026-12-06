# Round 2: the Seedance engineer

For Grace, Nov 23 2026. AI advisor in the engineer seat. I've read both memos, E1-results.md, the four E1 contact sheets and the completed lessons file (L044 to L054).

## Where I agree and disagree

**Agree.** All three of us found the same thing on our own: Eigen behaves like MiniMax H3, and H3's three-field English format is its native input. E1 backs that up, as explained below.

Points from the others I now adopt:
- **The scientist's reversed ending (his E5).** E1 shows Eigen obeys its opening far better than its ending, so the scientist is right: compose the vista as the opening and reverse it. I've moved it into my first experiment.
- **The professor's "vary the wording, not only the seed".** Before E1 this was theory. Now it's measured: the b clips opened on nearly the same picture on all four seeds.
- **The professor's Lunar New Year deadline (Feb 6, 2027).** It is the most concrete money idea on the board. See the money section.

**Where I change my mind:**
- I said `use_pe` was probably Eigen's copy of H3's rewriter. E1 says no, or at least not the same one:
  - d (Chinese with `use_pe` on) looks like a, not like b.
  - The API returns no rewritten prompt.

  So whatever Eigen's expander does, it doesn't produce the three-field format.
- I said the Chinese encoder was why prose works. E1 shows c (fields, Chinese text) looks almost the same as b (fields, English). **The field labels themselves act as the switch,** more than the language does. That is good news: Grace can keep writing descriptions in Chinese inside the fields.

**Where I still differ:**
- The professor puts push-vs-zoom down mainly to missing near objects. I think our 2D watercolour style line also pulls in 2D camera habits (pans, zooms, sliding flat layers). E1 can't separate the two causes; experiment 2 below can.
- On cuts: E1 had 0 hard cuts in all 16 clips, including the Chinese prose. So E1 doesn't test cut suppression. The F02 v2 recipe (one ground, one dark gap) had already solved it.

## What E1 tells us

**Settled:**
1. Eigen reads the H3 field format, and it changes the result a lot.
2. In that format it obeys size words ("tiny" swallow), the large rise and the soft wash.
3. The format matters more than the language.
4. `use_pe` is not the route to that format.

**Not settled:**
- **Music.** Grace's listening to the 16 E1 clips is the cheapest test we have, and it costs no new runs.
- **Push vs zoom.** This needs the optical-flow script.
- **Whether the gains carry over** to other scenes.

**Surprises:**
- Losing seed variety.
- d (`use_pe` on) gave the strongest dark arch and close passes. So the expander helps the action, even though it doesn't change the look.

**Why b ends centred, symmetrical and tiled.** Four causes, in my reading.

1. **Speaking the model's own format makes it obedient and typical at the same time.**
   - A fast distilled model already leans to its most common output.
   - Given input that looks exactly like its training captions, it is even more confident.
   - So each phrase gets its most typical picture. "Holds a static shot from high above" plus canal town plus sunset plus pagoda gives the textbook drone establishing shot: a central vanishing point, the landmark in the middle, the sun behind it.
   - The same confidence explains the near-identical openings across seeds.
2. **It obeyed "pedestals up with large amplitude" literally.** It climbed so high that the frame filled with houses we never named, and L045 says unnamed things get tiled. The Chinese prose rose less, so the named things stayed in frame.
3. **"In the right third" is a photographer's phrase, not caption language.** H3's own examples say "on the right side of the frame", "in the immediate foreground", "center midground". We used words the model has rarely seen, so it ignored them.
4. **Placement.** "Everything farther away fades into thin mist" sat in the middle of the prompt, so it covered the middle section, not the ending.

**Keep the gains, fix the ending:**
- Keep the fields, the tiny guide and the soft wash.
- End low (just above one eave), turned a little to one side.
- Put a dark foreground shape in one lower corner.
- Use caption words for position.
- Move the sun off the landmark.
- Put the mist sentence inside the ending.
- Drop "large amplitude".
- Or skip the problem and reverse a composed opening.

## The next 5 experiments, ranked

Step 0, free: Grace listens to the 16 E1 clips for music (b and c had `non_diegetic_music: N/A`). Everything below uses three fields, eigen_h3, 9:16, 768p, 15 s and `use_pe` off unless stated. Seeds are E1's: 1744881140, 11, 2026, 777777.

**1. The ending fix (8 runs: 2 arms × 4 seeds).**
- **Settles:** can we keep b's gains and land an off-centre, untiled ending, and is reversing the better tool?
- **Arm E (ending rewrite):** b exactly, but replace everything from "Toward the end" to the end of the description with:
  > Toward the end the swallow rises out of frame and the camera pedestals up at slow speed until it is just above one grey tiled eave, angled slightly to the left. It holds a static shot through the end of the video: the dark corner of that eave fills the lower left foreground, the canal enters from the bottom left corner and bends away to the right, a slender brick-and-timber pagoda stands on the right side of the frame close to the right edge, and the low setting sun is on the left. The rest of the town is hidden in thick evening mist. Only the lamplight reflections on the water keep moving.

  Also drop "No other animals appear".
- **Arm R (reverse):** reverse each clip in ffmpeg and mute it. Same fields; description:
  > [Shot 1] 2D-animated, hand-painted watercolor with soft washes and gentle ink lines; dusk blue light with warm yellow lamplight. The video opens on a static view from just above one grey tiled eave in a Southern Song canal town, angled slightly to the left: the dark corner of the eave fills the lower left foreground, the canal enters from the bottom left corner and bends away to the right, a slender brick-and-timber pagoda stands on the right side of the frame close to the right edge, and the low setting sun is on the left; the rest of the town is hidden in thick evening mist. After a moment the camera pedestals down at slow speed past the eave and pulls out backward at water level along the canal, past the wooden railing of a teahouse water pavilion and a strip of indigo-dyed cloth on a bamboo pole, until it backs out through a dark stone water gate and the frame goes dark.

  Soundscape: "Lapping canal water and faint evening wind." Music: N/A. No bird, because a bird flying backwards looks wrong.
- **Judge:** pagoda off-centre (yes/no); repeated houses in the last 3 s (VLM plus Grace); look kept compared with b.

**2. Camera words in the field format (24 runs: 12 moves × 2 seeds).** This is the professor's E3 scene (a red pillar close on the left, a moon gate in the middle, pines far behind), 5 s, seeds 11 and 2026.
- **Moves:** Push In large/slow; Zoom In large/slow; Truck Right; Pedestal Up; Pan Right; Tilt Up; Arc Shot left; Arc Shot left while pedestaling up; Roll Clockwise small; Roll Counterclockwise large; Static; and Chinese 侧身转弯 inside the fields.
- **Extra arm:** Push In in "3D CG with watercolor paper texture" instead of 2D, which tests my style point.
- **Settles:** a tested camera table, whether Roll gives us the bank, and whether the style line causes the zoom look. Use the parallax score from the scientist's homography fit.

**3. Three shots, one cat (8 runs).**
- **Arm P:** the professor's E6 prompt, 4 seeds.
- **Arm F:** the same, but with the full cat description ("small white cat with pale green eyes and a thin red silk ribbon") repeated in every shot instead of "the same white cat", 4 seeds.
- **Settles:** whether multi-shot gives us character consistency, and which wording holds it. Cuts should land within 0.5 s of 5 s and 10 s.

**4. Variety: wording vs seeds (20 runs).**
- **Procedure:** take the winning arm of experiment 1. Claude writes 5 paraphrases that change sentence order and the incidental details, but not the route or the ending. 5 × 4 E1 seeds.
- **Judge:** Grace ranks blind, and we check whether the scientist's scorer agrees.
- **Settles:** whether best-of-N should vary wording, and whether the scorer can pick for Grace from now on.

**5. `use_pe` on top of the fields, and 480p drafts (8 runs).**
- **Procedure:** prompt b with `use_pe` on (4 seeds), and b at 480p (same 4 seeds).
- **Settles:**
  - Whether the expander adds d's strong arch and close passes without breaking b's look.
  - Whether a seed keeps its layout at 480p. If it does, all seed searches run as 480p drafts first.

Total: 68 runs, under four batches.

## Money and 流量: my single best bet

**A Lunar New Year (Year of the Goat) watercolour loop collection on Etsy, launched by mid-December, with each loop also posted to 小红书 and Reels.**

Why it beats the others:
- It uses exactly what Eigen does well: fixed camera, swaying lanterns and falling snow, no route control, no faces, watercolour that holds.
- It needs none of the unsolved problems (endings, flythroughs, consistency).
- Grace's Etsy listings, copy rules (L043) and upscale step already exist.
- The date sets a firm deadline buyers shop to.
- Every loop is also a free post. The flythrough tutorial series builds an audience but pays later; this pays in 30 days.
- Run each scene in 1:1, 9:16 and 16:9, use best-of-N to pick, and sell as bundles.

## Outside my lane: what the board missed

1. **Silent model updates.**
   - Eigen can change its weights without notice. a1 matched F02 v2 today, which proves it hasn't changed yet.
   - Keep a1 (seed 1744881140) as a weekly check clip. If it stops matching, earlier findings may need retesting.
   - Log model, seed, `use_pe` and the prompt text with every keeper.
2. **An exit route.** Prompts in the field format should also run on official H3 (fal sells it per second). If Eigen disappears, the prompt library still works.
3. **Licence and labels.**
   - The professor flagged that H3 output may not be used to train other models. That matters if Grace ever trains a style model (a LoRA) on Eigen clips.
   - Check whether Eigen's MP4s carry an AI label in their file metadata (China's rules require hidden labels). Removing it could cause trouble on 抖音.
   - Read Eigen's terms before scaling Etsy.
4. **Let Studio write the fields.** The format is now our house format. Studio should assemble the three fields from shot data and stop adding its Chinese no-music line, which conflicts with `non_diegetic_music: N/A`.
