# Round 2: text-to-video research scientist

For Grace, Nov 23 2026. An AI advisor playing a research scientist. "Hypothesis" means not yet tested.

## 1. Where I agree and disagree

**Agree, and I've moved toward the others:**
- **Eigen is H3.** The engineer's frame-count fingerprint (every Eigen length on H3's 17k+5 grid) and the text-only fast H3 versions are stronger than my evidence. Working assumption: Eigen is a fast, distilled H3. Still unconfirmed by Eigen.
- **Vary the words, not only the seed.** E1 supports the other two: in the three-field format, seeds barely vary. My best-of-20-seeds becomes "a few phrasings × a few seeds".
- **The professor's frame** ("text is good at *what*, weak at *where*, weakest at *how it moves*") predicted E1's ending failure better than my memo did.

**Disagree, or would add:**
- **The engineer thinks the 2D style itself pulls motion toward flat, layered 2D-animation moves.** E1's English watercolour clips made the biggest rise we've had, so a 2D style does not block big camera moves. I'd drop the "3D CG with watercolour texture" style test until the ending is fixed.
- **On money**, we split three ways: series account, previz commissions, Etsy. My pick is in section 4.

## 2. What E1 tells us

**Settled:**
- **Format matters more than language.**
  - b (English, three fields) and c (Chinese inside the same three fields) came out almost the same.
  - a (Chinese prose) and d (prose with expansion on) also came out alike, but different from b and c.
  - So the model reads the field structure itself. That fits a model trained on Context-IR captions.
- **Eigen's expander doesn't produce this format and hides its output.** d did not move toward b, and the API returns no expanded prompt. We write the fields ourselves; the paid probe (E9) is no longer needed.
- **No hidden cuts in any of the 16.** One route on one kind of ground, through one dark gap, is enough (L046).

**Not settled:**
- **Music.** Grace's listen decides it.
- **Real travel or zoom?** We haven't run the parallax score, so we don't know whether the bigger rise is real camera travel or a scale change.

**Why each change happened:**
- **Softer watercolour.** In the fields, the style words sit exactly where training captions put them, the first words of `[Shot 1]`. So style binds harder.
- **Smaller guide.** "tiny … in the lower third" gives a size and a position, the kind of composition detail those captions contain.
- **Bigger rise.** "pedestals up with large amplitude" is a vocabulary term the model executes literally. With "from high above" it went all the way to aerial height.
- **Less seed variety.** A prompt that matches the training captions leaves the model little doubt, and fast distilled models pick the most likely answer (the engineer's DMD point), so every seed lands near the same picture. Bad for best-of-N, **good for series and stitching**: same words, same world.

**Why the ending is centred, symmetrical and tiled (three causes, one fix each):**
1. **Geometry.** The camera flies along the canal, so the point everything streams away from, the vanishing point, sits mid-frame. The canal becomes a centre axis and the pagoda at its end lands on it.
   - "Right third" is a spatial instruction, the weakest kind for these models (T2V-CompBench).
   - L045 already says a centred axis tiles. Here the camera's own path created the axis.
   - Fix: turn the camera off the canal's line as it rises (a small pan).
2. **Height.** Large amplitude reached aerial height, which reveals the whole unnamed town. Unnamed filler tiles (L045).
   - Fix: a small rise that just clears one eave, so a near roof corner fills one side of the frame. Prompt a did this by accident; that's why its endings were off-centre.
3. **Mist in the wrong place.** "Fades into thin mist" sat mid-paragraph, so the ending was clear.
   - Fix: put the mist in the ending sentence.
   - Also stop naming the canal at the end. It invites the axis.

## 3. Next five experiments, ranked

Settings for all: eigen_h3, 768p, 15 s, `use_pe` off, Studio camera field empty. Seeds S = 1744881140, 11, 2026, 777777. Scoring:
- **Symmetry score:** how alike the last frame and its mirror image are. High means centred and tiled. A short Python script.
- **VLM checks** on the last frame: where the pagoda sits, and how many near-identical roofs there are.
- **Grace picks blind.**

**R1. Fix the ending (16 runs).** Take E1 b exactly. Replace everything from "Toward the end" through "keep moving." with one of four endings. Each ending runs on all 4 seeds.
- **V0:** unchanged (the control).
- **V1 (low rise, near roof):**
  > Toward the end the swallow rises out of frame and the camera pedestals up with small amplitude at slow speed until it just clears one dark tiled eave, then holds a static shot: the corner of that eave fills the lower left foreground, and a slender brick-and-timber pagoda stands in the right third against the sunset, half veiled in evening mist. Only the lamplight reflections keep moving.
- **V2 (turn off the axis):** V0, but "the camera pedestals up with large amplitude at slow speed and pans right with small amplitude as it rises".
- **V3 (both, plus mist):** V1 with "and pans right with small amplitude" after "slow speed", ending with:
  > Below, the rest of the town is hidden under thick evening mist; only the nearest roof and the pagoda are clear.

Decision: the ending wording for the flythrough template. Success means a symmetry score below V0's, the pagoda off-centre in 3 of 4 seeds, and the gains kept: soft wash, tiny guide, a visible rise.

**R2. The music switch (12 runs; skip if E1's listening is decisive,** i.e. b and c music-free in all 8 and a and d with music in all 8). A 10 s fixed shot of rain on a tiled roof, seeds 11, 2026, 777777, four arms: Studio's Chinese no-music line; three fields with `non_diegetic_music: N/A`; the same plus `overall_soundscape: N/A`; three fields with the music field left out. Score with YAMNet and Grace's ear. Decision: drop mute-and-rebuild, and make three fields the default for every Eigen prompt.

**R3. Camera dictionary with a parallax score (28 runs).** The professor's courtyard (red pillar close left, moon gate middle, pines far) in three fields, 5 s, seeds 2026 and 11; change only the camera sentence across 14 moves: Push In vs Zoom In (large, slow), Truck Right, Pedestal Up, Pan Right, Tilt Up, Arc Shot, Arc + Pedestal Up (spiral), Roll Clockwise small, Roll Counterclockwise large, Push In + Shake Slightly, Static, POV, and 侧身转弯 as a control. Parallax = leftover error after fitting one flat-image warp between frames; roll angle from the same fit. Decision: a tested camera table for `kb/camera-moves.md`; is Push In real travel, is Roll our bank.

**R4. Where the variety lives (22 runs).** R1's winner on 10 seeds (S plus 1 to 6), vs 5 rewordings × 2 seeds (change the named things and their order, never the structure), plus seeds 11 and 2026 at 480p. Measure the score spread and whether the automatic top 3 match Grace's. Decision: seeds or wording for best-of-N; can the scorer do Grace's first pass; can 480p serve as a draft.

**R5. Etsy Lunar New Year loops (10 runs; this is the money test).** 1:1 and 9:16, seeds S plus 1, all 15 s:
```
integrated_multimodal_description: [Shot 1] 2D-animated, hand-painted watercolor with soft washes, gentle ink lines and visible paper texture; deep winter blue with warm red and gold. A static shot of a round moon gate in a white garden wall on a snowy night during the Spring Festival. One red paper lantern with a gold tassel hangs from the top of the gate and sways gently from side to side. Snow falls slowly and evenly through the whole frame. Beyond the gate, one red plum tree in bloom stands beside one dark garden rock, and one warm window glows in the distance. The camera holds a static shot through the end of the video; only the lantern, its tassel and the falling snow move, repeating the same gentle motion.

overall_soundscape: Soft wind, the faint creak of the lantern cord, snow settling.

non_diegetic_music: N/A
```
A script finds the two frames at least 8 s apart that look most alike, then crossfades 12 frames between them.

Decision:
- The keeper rate, which sets how many runs one listing needs.
- Whether the native sound is good enough to ship.
- Whether three fields beat the old Chinese loop prompts. Compare with one of those on the same seeds if there's time.

Next after these: the multi-shot cat (one cat across three shots in one clip). It's the key to a series, but it earns nothing this month.

## 4. Money and 流量: my single bet for the next 30 days

**A Lunar New Year watercolour loop collection on Etsy.** The professor dates the Year of the Goat to Feb 6, 2027; I didn't check it.
- Stream backgrounds and wallpapers in 9:16, 16:9 and 1:1.
- Each design in 2 or 3 colourways.
- Built with the R5 recipe and a loop-point script.

Why it beats the others: it extends listings Grace already has; demand arrives on a known date; it uses everything Eigen is good at (fixed camera, repeating motion, watercolour, no faces); and E1's low seed variety makes matched sets easy. A series account needs months to reach TikTok's 10K-follower payout bar, and commissions need a sales effort Eigen doesn't shorten. Post the making-of on 小红书 for 流量 at no extra cost.

## 5. Outside my lane, missed by the board

- **Dependence on Eigen.** "Nearly free" can end without notice. Three-field prompts should run unchanged on official H3 via fal ($0.05 to $0.06/s), so save every prompt with its seed in Studio now.
- **One success metric per channel** before posting (saves on 小红书, completion on TikTok, conversion on Etsy), or nobody can tell whether a test became 流量.
- **Buyer licence** for the loops (personal or streaming use, no resale), checked against Eigen's still-unread terms.
