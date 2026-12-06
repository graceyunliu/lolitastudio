# Round 1 memo: text-to-video research scientist

For Grace, Nov 23 2026. I am an AI advisor playing a research scientist who works on video diffusion models. Every paper below was checked on arXiv or the project's own page. Anything I could not verify is marked **(unverified)** or **(hypothesis)**.

## 0. The one finding that changes the plan

Grace was told Eigen is distilled from MiniMax H3. I can't prove that, but the public H3 facts fit Eigen closely:
- **Same native sizes:** 480p and 768p native, with 2K made by upscaling.
- **Same lengths:** 5 to 15 s.
- **Same audio:** generated in the same pass as the picture.
- **The same kind of rewriter:** H3 ships one, and Eigen's docs say you "don't need to organise the prompt in the internal format" (不必自行按内部格式组织). [fal H3](https://fal.ai/models/minimax/h3/text-to-video/llms.txt), [H3 model card](https://huggingface.co/MiniMaxAI/MiniMax-H3)

**H3's internal format is public.** MiniMax calls it the Context-IR and says it is "critical to the quality of the final output." It has three English fields:
- `integrated_multimodal_description: [Shot 1] <style>, <shot size>, <camera move>. …`
- `overall_soundscape: …`
- `non_diegetic_music: …` (background music only the audience hears). The guide says to write **`N/A` when there is no music**.

The guide also gives a fixed camera vocabulary: Push In vs Zoom In, Truck, Pedestal Up/Down, Arc Shot, Tracking Shot, **Roll Clockwise/Counterclockwise**, POV. Each can take "with small/large amplitude" and "at slow/fast speed". Cuts are written as `[Shot 2] At 00:05.000, the camera cuts to…`. [H3 README](https://raw.githubusercontent.com/MiniMax-AI/MiniMax-H3/main/README.md), [H3 prompt guide](https://raw.githubusercontent.com/MiniMax-AI/MiniMax-H3/main/skills/h3-prompt-writing/references/base-en.txt)

With `use_pe` off, we have been feeding the model Chinese prose. It was most likely trained on, and normally receives, this English three-field format. Matching the prompt to the training captions is one of the best-documented levers in the field (DALL-E 3's recaptioning, the prompt rewriters in CogVideoX, Movie Gen and Wan, and VPO). Most of the fixes below follow from that.

## 1. Diagnosis: why each failure happens

**Flat motion (a forward push reads as a zoom).** Three causes stack up:
- **The captions mix the two moves.** Models learn camera moves from captions. In CameraBench, novices confused zoom-in (a lens change) with moving forward (a camera move), and VLM captioners are weak on geometric motion. So "向前推" lands on a blurred zoom/dolly concept. H3's own vocabulary separates `Push In` from `Zoom In`. We have never used those exact words.
- **The art style removes depth cues.** AC3D finds that video transformers quietly estimate the camera's position from the picture, and that camera motion is low-frequency. A flat watercolour has few depth cues to estimate from. That fits F05: parallax appeared only when we named three depth layers.
- **Distillation (hypothesis).** Distilled few-step models settle the whole layout at the first step (Distilling Diversity). So one seed fixes one camera path, and the prompt barely changes it. That fits pro and H3 moving the same amount.

**Copied buildings (tiling).** A plural or generic noun gives every patch of the frame the same text signal, and self-attention then copies whichever patch formed first. Benchmarks show these models are weak at counting and at placing things in space (T2V-CompBench), and that tokens get neglected or mis-bound (Attend-and-Excite). Photoreal texture hides the repeats; flat watercolour shows them. Our "name single things, hide the rest in mist" rule is the right fix.

**Jumps (hidden cuts) when the place changes.** Training clips are cut at shot changes (as in Panda-70M), but many still contain cuts. H3's format labels every cut as `[Shot N]`. A prose description that moves through very different places reads like a multi-shot caption, so the model cuts. **Hypothesis:** a single `[Shot 1]` with "one continuous tracking shot" plus an occluder (a dark gate) suppresses cuts.

**Photoreal and modern drift from famous places and 无人机.** The text encoder is Qwen3-VL-32B (per the H3 card). It knows 长城 and "drone" very well, and the matching training video is almost all photoreal tourism and drone footage. A strong content cluster outvotes a weak style word. In H3's format the style comes first ("[Shot 1] 2D-animated, watercolor, …"), which is where it carries the most weight.

**Big guide hogging the frame.** In real footage a "tracking shot" keeps a centred, medium-sized subject; CameraBench notes that tracking is defined by its subject. Give size and position in words: "tiny, in the lower third".

**Banks and spirals ignored.** Neither is in the camera vocabulary. A bank is a `Roll`, and a spiral is an `Arc Shot` plus `Pedestal Up`. We have never tried either.

**Background music in every clip.** The audio branch is trained on video whose music field is nearly always filled. A Chinese "没有音乐" inside the description is not the music field. `non_diegetic_music: N/A` is the documented switch. Vision-language models also handle negation poorly in general (NegBench).

**Held endings only partly obeyed.** "Hold for 2 s" is not in the vocabulary. The H3 examples use "the camera holds a static shot" and "toward the end". This one is cheaper to fix in the edit.

**Nothing past 15 s.** H3 is trained for 4 to 15 s. The long-video methods (FreeNoise, FIFO-Diffusion, StreamingT2V, Gen-L-Video, RIFLEx) all need the model weights or video input. So past 15 s our tools are stitching and the edit.

## 2. Text-only solutions

1. **Write in the model's own dialect.** Claude drafts the three-field English prompt from Grace's Chinese brief, using MiniMax's own prompt-writing skill as the template.
   - Keep the Chinese brief as the source of truth.
   - Keep the whole prompt under 2,000 characters, and leave Studio's extra lines out.
2. **Read the expander instead of guessing.**
   - First, check whether Eigen's API response or Studio's job log contains a rewritten prompt. fal's H3 endpoint returns one as `expanded_prompt`.
   - If Eigen hides it, a paid probe would show H3's rewrite of our briefs: about four 5 s clips at 480p on fal, about $1 at its $0.05/s rate. Main chat's call.
3. **Seed search with automatic scoring (best-of-N).** Searching over starting noise reliably beats a single sample, for images (Ma et al. 2025) and for video (Video-T1). Eigen is free, takes 20 jobs at once and honours seeds, so N = 20 costs about a minute. Use two kinds of judge:
   - **Measurements for geometry,** because VLMs are weak at camera motion:
     - Cut detection with PySceneDetect.
     - Motion size from optical flow.
     - A **parallax score**: fit one homography (a flat-image warp) between frames. A zoom, pan or tilt fits almost perfectly; real travel through 3D space leaves a large leftover error.
     - Roll angle, from the same fit.
   - **A VLM (Claude or Gemini) for content,** looking at the 8-frame sheet: repeated buildings, modern objects, guide size, ending composition.
   - **Learned scorers as tie-breaks,** if one is easy to run: VideoScore or VideoAlign.
4. **The seed as a reusable camera path (hypothesis).** Since distilled models settle the layout at step one, the same seed with only set-dressing words changed may keep the same motion. That would let us bank good seeds as camera-path presets.
5. **Reverse a pull-out to get a composed ending.** Eigen obeys its **opening** best; the N01 to N05 clips opened on the vista exactly as described. So describe the hero vista as the opening, ask for `Pedestal Down` and `Pull Out`, then reverse the clip in ffmpeg (as in L003). The result rises and ends exactly on the composed frame.
   - Avoid anything that falls or flows in one direction (petals, smoke, birds). Mist, still water and lamplight reverse cleanly.
6. **Stitch through occluders.** Clip A ends flying into darkness, clip B starts in the same darkness. Keep the style and world sentences word-for-word identical, and pick the A/B pair whose colours match best. Generating many candidates and choosing between them is cheaper than any kind of continuation.
7. **Post-production tools that need no model.**
   - Speed ramps: fast in the middle, slow at the end, which also fixes the held endings.
   - Frame interpolation with RIFE or FILM, for slow motion.
   - Loops: find the two most similar frames and crossfade between them (the classic "video textures" method).

## 3. Unexplored Eigen levers

- **`non_diegetic_music: N/A` plus a detailed `overall_soundscape`.** If it works, Eigen's own foley may be good enough to keep. That saves the sound rebuild on every clip.
- **Several shots inside one 15 s clip** (`[Shot 2] At 00:05.000, the camera cuts to a close-up of…`). Inside one generation the model shares context across the cuts, so a cat or a woman can stay the same from wide to close. That is **character consistency by text**, which we don't get across separate clips (Long Context Tuning works on this problem).
- **A voice reading a poem.** H3 does speech in Chinese with `<d>[Chinese] 初极狭，才通人。</d>` and the "says in an off-screen voiceover … lips remain closed" pattern. A recited classical line over a watercolour flight is a format the posts we studied don't have.
- **Text inside the picture.** The guide says visible text goes in double quotes, kept word for word, for shop signs and scroll titles. Untested for Chinese calligraphy.
- **`Roll` for banks, `Arc Shot` + `Pedestal Up` for spirals,** with amplitude and speed words.
- **Formats.** 1:1 for Etsy and the Instagram grid. 16:9 only for handscroll ideas. 5 to 7 s clips: the same path in less time moves faster per second, which suits hooks. 480p for drafts only if the test in E7 shows a seed keeps its look across resolutions (it may not, because the noise has a different shape at each size).
- **Words for oscillating motion** (candle, steam, rain, a swaying lantern). These are the motions models do best (Generative Image Dynamics), and they make the best loops.

## 4. Experiments (all on Eigen, free; main chat runs them)

Common setup:
- eigen_h3, 9:16, 768p, `use_pe` off unless stated. Send prompts through the API with Studio's extra fields empty.
- Log the seed of every run.
- Score with one shared script on Grace's Mac (OpenCV, PySceneDetect, YAMNet for music) plus a Claude contact-sheet judge.
- In E1, E4 and E6, Grace ranks blind before seeing the scores, so we also learn whether the judge agrees with her.

**E1. Prompt format (the big one).** F02 v2's content in four forms, each on the same 4 seeds (16 runs):
- (a) Grace's current Chinese prose, as the control.
- (b) English three-field format.
- (c) The same as (b), but with the description in Chinese.
- (d) Current Chinese with `use_pe` on.

Measures: music present (YAMNet's music score on the audio), cuts, parallax score, the VLM tiling score, and Grace's blind rank. The (b) prompt:

```
integrated_multimodal_description: [Shot 1] 2D-animated, hand-painted watercolor with soft washes and gentle ink lines; dusk blue light with warm yellow lamplight. One continuous low tracking shot at water level in a Southern Song canal town. A tiny black swallow skims the water in the lower third of the frame, just ahead of the camera. The camera tracks the swallow at fast speed straight into a dark stone water gate in the city wall; the shadow of the arch flashes overhead and the frame goes briefly dark. The camera emerges into the canal as it bends left. One whitewashed house stands beside one timber shopfront with board shutters, and stone steps lead down into the water. A strip of indigo-dyed cloth on a bamboo pole and the wooden railing of a teahouse water pavilion sweep past very close to the lens. Everything farther away fades into thin mist. Toward the end the swallow rises out of frame and the camera pedestals up with large amplitude at slow speed over the grey tiled eaves, then holds a static shot from high above: a slender brick-and-timber pagoda stands in the right third against the sunset, and the canal curves from the lower left into the distance. Only the lamplight reflections on the water keep moving. No other animals appear.

overall_soundscape: Rushing air and lapping water, a hollow echo inside the water gate, a single chirp from the swallow, then quiet evening water.

non_diegetic_music: N/A
```

The result tells us whether Eigen speaks H3's format. If (b) drops the music, that is also the strongest evidence of the H3 link.

**E2. Camera vocabulary sweep.** One simple watercolour courtyard (a pavilion, one pine, mist). Change only the camera sentence:
- English moves: Push In, Zoom In, Truck Left, Pedestal Up, Tilt Up, Arc Shot, Roll Clockwise with small amplitude, Tracking Shot behind a walking cat. 8 moves × 2 seeds = 16 runs.
- Chinese controls: 推镜, 变焦推进, 环绕, 侧身转弯. 4 × 2 = 8 runs.
- Measures: parallax score (Push In should beat Zoom In), measured roll angle, and a blind label of which move it was.
- Output: a tested table of camera moves for `camera-moves.md`.

**E3. Best-of-20 and the keeper rate.** Run the E1 winner on 20 seeds at once.
- Score them all, then Grace watches the top 5 and the bottom 5.
- What we learn:
  - The keeper rate (how many of 20 she would use).
  - Whether the scores agree with her.
  - Whether the seed or the prompt is now the bottleneck. If about 1 in 5 are keepers, best-of-20 becomes the default step for every hero shot.

**E4. Seed as camera path.** Take the 3 best seeds from E3. Change only the set dressing, 4 variants each (12 runs): snow instead of dusk; a pavilion instead of the pagoda; Tang grey-green roofs; night with lanterns. Measures:
- How closely each variant's optical-flow path matches the original's, frame by frame.
- Grace's yes or no on "same move?".

If the move holds, we bank a library of seeds as camera paths.

**E5. Reversed ending.** Open on the F02 ending vista, then: "the camera pedestals down with large amplitude at slow speed and pulls out backward, sinking below the eaves to water level between the canal walls." No swallow, no falling things.
- 6 seeds; reverse each in ffmpeg (`-vf reverse -af areverse`, then mute).
- Compare with 6 forward F02 runs on ending composition (the landmark on the right third, the horizon in the top third) and on any reverse-physics artefacts.

**E6. Stitching through darkness, 22 to 25 s.**
- A (7 s): through the canal, ending "flies into the black mouth of the water gate until the whole frame is black".
- B (10 s): "[Shot 1] The frame begins completely black inside the stone tunnel; a bright arch grows ahead…", then the rise.
- 4 seeds each give 16 possible pairs. A script picks the pair whose colour histograms match best around the dark frames, then joins them with a 6-frame dip.
- Grace judges the top 3 pairs blind: can she find the join?

**E7. Multi-shot consistency and 480p drafts.**
- (a) One 15 s clip in three shots of the same white cat with a black tail: wide (0 s), medium (`At 00:05.000`), close (`At 00:10.000`). 4 seeds.
- Question: does the cat stay the same cat across the cuts? Compare with 3 separate clips.
- (b) Re-run 5 seeds from E3 at 480p. Question: does each seed keep its composition across resolutions? If not, drop 480p drafts.

**E8. Ambient loops for Etsy.** A static shot of oscillating motion only: rain on a lotus pond, a candle, steam from tea.
- 10 seeds × 3 scenes, at 1:1 and 9:16.
- A script finds the frame pair at least 8 s apart that looks most alike, then crossfades 12 frames.
- Measure: seam difference, plus whether Grace can spot the loop point blind.

**E9 (optional, about $1, main chat decides). Expander probe.** Four of our Chinese briefs on fal H3 at 480p for 5 s, with `prompt_expansion_mode: quality`. We save the `expanded_prompt` text as a set of examples of the format. Do this only if Eigen's response has no rewritten prompt.

## 5. Value, 流量 and money

Eigen's economics turn the bottleneck from money into **selection**. A one-person studio wins by generating wide and choosing well, automatically. So:

1. **Build the scorer once (E3) and use it everywhere.** Grace watches only the top 3 of 20. That is the real saving, and it is also a portfolio piece for her AI-automation freelancing (a seed search with automatic QC for video teams).
2. **Lean into what Eigen does that the paid tools don't:**
   - Watercolour that holds (every trend post was photoreal or 3D).
   - Animals over faces.
   - Ambient motion.
   - Unlimited variations of one world.

   The formats that fit:
   - **白猫带路**, a weekly flythrough series. The fixed seed-path library makes episodes feel like one camera.
   - **A classical line, recited, over a watercolour flight** (if the voice lever works).
   - **Ambient loops:**
     - Etsy stream backgrounds and wallpapers.
     - Long YouTube "rain in a Song town" videos built from looped and stitched clips. Long watch time is what earns money there.
     - 治愈 posts on 小红书 and 抖音.
3. **Saves follow tutorials.** "一镜到底 with text only, no image, free model" is a new angle on a trend people already save as a how-to. Post the clip with the three-field prompt shown underneath, as P05 and P06 do.
4. **Hybrid, later:** pull the best watercolour frames from Eigen clips and use them as keyframes for Kling 4.0 or Wan 3.0. This is already the team's plan; E3's scorer can choose the frames too.
5. **Risk to check before selling.** H3's community license has a separate application form for the USA, EU, UK and South Korea. If Eigen is built on H3, Grace should read Eigen's own terms on commercial use before scaling Etsy or stock sales. (unverified how this applies to Eigen)

Note on our files: the copy of `kb/lessons.yaml` in this folder stops at L043. L044 to L054 are cited elsewhere but missing here. I worked from `flythrough.md` for those.

## 6. Sources

**Eigen and H3**
- MiniMax H3 model card: https://huggingface.co/MiniMaxAI/MiniMax-H3
- H3 README (Context-IR, CFG-distilled checkpoints, IR examples): https://raw.githubusercontent.com/MiniMax-AI/MiniMax-H3/main/README.md
- H3 prompt-writing guide (three fields, camera table, `N/A` music): https://raw.githubusercontent.com/MiniMax-AI/MiniMax-H3/main/skills/h3-prompt-writing/references/base-en.txt
- fal H3 text-to-video (native 480p/768p, prompt expansion modes, `expanded_prompt`): https://fal.ai/models/minimax/h3/text-to-video/llms.txt
- H3 release news: https://rits.shanghai.nyu.edu/ai/minimax-releases-h3-2k-video-with-native-audio-open-weights-promised/
- H3 4/8-step distillation (lightx2v): https://raw.githubusercontent.com/ModelTC/MiniMax-H3-Turbo/main/README.md

**Captions and prompt rewriting**
- DALL-E 3, better captions: https://cdn.openai.com/papers/dall-e-3.pdf
- CogVideoX: https://arxiv.org/abs/2408.06072
- Movie Gen (camera-motion classifier labels added to captions; LLaMA3 rewrite): https://arxiv.org/abs/2410.13720
- Wan: https://arxiv.org/abs/2503.20314
- HunyuanVideo: https://arxiv.org/abs/2412.03603
- VPO: https://arxiv.org/abs/2503.20491
- Prompt-A-Video: https://arxiv.org/abs/2412.15156
- Promptist: https://arxiv.org/abs/2212.09611

**Camera control**
- CameraBench: https://arxiv.org/abs/2504.15376
- AC3D: https://arxiv.org/abs/2411.18673
- CameraCtrl: https://arxiv.org/abs/2404.02101
- MotionCtrl: https://arxiv.org/abs/2312.03641
- MotionMaster: https://arxiv.org/abs/2404.15789
- Camera control in video transformers: https://arxiv.org/abs/2410.10802

**Composition, timing and long video**
- T2V-CompBench: https://arxiv.org/abs/2407.14505
- VBench: https://arxiv.org/abs/2311.17982
- Attend-and-Excite: https://arxiv.org/abs/2301.13826
- Mind the Time (MinT): https://arxiv.org/abs/2412.05263
- FreeNoise: https://arxiv.org/abs/2310.15169
- FIFO-Diffusion: https://arxiv.org/abs/2405.11473
- StreamingT2V: https://arxiv.org/abs/2403.14773
- Gen-L-Video: https://arxiv.org/abs/2305.18264
- RIFLEx: https://arxiv.org/abs/2502.15894
- Long Context Tuning: https://arxiv.org/abs/2503.10589
- Panda-70M: https://arxiv.org/abs/2402.19479

**Distillation and seeds**
- Distilling Diversity and Control: https://arxiv.org/abs/2503.10637
- Guided-model distillation: https://arxiv.org/abs/2210.03142
- Consistency Models: https://arxiv.org/abs/2303.01469
- Adversarial Diffusion Distillation: https://arxiv.org/abs/2311.17042
- Motion Consistency Model: https://arxiv.org/abs/2406.06890
- T2V-Turbo: https://arxiv.org/abs/2405.18750
- FreeInit: https://arxiv.org/abs/2312.07537
- Good Seed Makes a Good Crop: https://arxiv.org/abs/2405.14828

**Best-of-N and judges**
- Inference-time scaling: https://arxiv.org/abs/2501.09732
- Video-T1: https://arxiv.org/abs/2503.18942
- VideoScore: https://arxiv.org/abs/2406.15252
- VideoAlign: https://arxiv.org/abs/2501.13918
- NegBench: https://arxiv.org/abs/2501.09425

**Post-production and loops**
- RIFE: https://arxiv.org/abs/2011.06294
- FILM: https://arxiv.org/abs/2202.04901
- Generative Image Dynamics: https://arxiv.org/abs/2309.07906
- Video Textures: https://www.microsoft.com/en-us/research/publication/video-textures/

**Tools**
- PySceneDetect: https://www.scenedetect.com/docs/0.6.3/
- YAMNet: https://www.tensorflow.org/hub/tutorials/yamnet?hl=en
