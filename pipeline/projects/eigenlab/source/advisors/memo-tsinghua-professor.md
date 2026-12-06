# Round 1 memo: the 清华 AI professor

To Grace. From the professor seat (an AI advisor playing a Tsinghua professor of generative and multimodal models). Nov 23, 2026. I read the brief, `kb/` (lessons L034 to L043; L044 to L054 are referenced but missing from this copy of `lessons.yaml`), the flythrough and camera logs, the trend study and post notes, and looked at the contact sheets (F01 v1, F02 v1 and v2, F02B, F05, F06, N03, L17). "Verified" means I read the source. "Inference" means my reasoning.

## 0. The one finding that changes the plan

Eigen is very probably built on **MiniMax H3**. The facts fit: text plus native audio, 24 fps, 4 to 15 s, a 768p base resolution ([MiniMax H3 model card](https://huggingface.co/MiniMaxAI/MiniMax-H3)). H3 is not trained on plain prose. It is trained on prompts rewritten by a hosted module called **H3-Context-IR** into three English fields: `integrated_multimodal_description`, `overall_soundscape` and `non_diegetic_music`. MiniMax calls Context-IR "critical to the quality of the final output" and publishes the format in a [prompt writing guide](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/docs/VIDEO_PROMPT_WRITING_GUIDE_base_en.md). Eigen's `use_pe` is probably its own version of that rewriter. When we turn it off and send Chinese prose, we speak to the model in a dialect it was not trained on.

The guide answers three of our failures directly:
- **Music:** background music has its own field. The guide says to write `non_diegetic_music: N/A` when there is none. A Chinese "no music" sentence is not that switch.
- **Hidden cuts:** in the guide, a cut is how you show "new information about the subject, space, state, viewpoint, or time". So in the model's training captions, *a new place meant a new shot*. Our flythroughs describe new places, so it cuts.
- **Camera:** it lists the camera words the model knows: zoom, push/pull, pan, truck, tilt, pedestal up/down, arc, tracking, static, shake, POV and **roll clockwise / counterclockwise** (our missing bank), each with "small/large amplitude" and "slow/fast speed".

That Eigen is H3 is still unverified. Experiment E1 tests it in an afternoon, for free.

## 1. Diagnosis: why each failure happens

**First principles.** A 15 s, 768p clip is about 8.8 million numbers in H3's compressed form (16× spatial, 4× temporal, 24 channels, per the model card). A 2,000-character prompt holds a few kilobytes. So nearly everything on screen comes from the model's habits, not your words. Language is good at *what* (things, materials, mood), weak at *where* (layout) and weakest at *how it moves* (a camera path is a smooth curve in six dimensions over 362 frames). Text can only *pick* camera behaviours that training captions named consistently. Control means finding that list and writing inside it.

| Failure | Mechanism | Evidence |
|---|---|---|
| Forward push reads as zoom | With no near objects there is no parallax, so a push looks like a zoom. Training captions often mix the two up. HunyuanVideo's camera labeller has "zoom in" but no push or dolly class at all. | [HunyuanVideo](https://arxiv.org/abs/2412.03603) lists its 14 camera classes; [CameraBench](https://arxiv.org/abs/2504.15376) shows novices confuse zoom-in with moving forward, and caption datasets mislabel camera motion |
| Banks and spirals ignored | Neither word is in the trained vocabulary. "Roll" is, and a spiral is an arc plus a pedestal up. | H3 guide, section 4.3 |
| Hidden cuts on a change of place | Captions describe new spaces as new shots (see section 0). Real footage that travels through several places is mostly edited. | H3 guide, section 4.2 |
| Tiling with plural or generic nouns | *Inference.* One word like "houses" gives one concept and no instruction to vary it. Few-step distillation (Eigen's "加速版 · 自适应步数") favours the most likely output and loses variety, so the simplest answer is one house stamped many times. Watercolour has no surface detail to hide the copies. | [Data-Forcing Distillation](https://arxiv.org/abs/2606.18478) on the diversity drop in DMD-style distillation; [T2V-CompBench](https://arxiv.org/abs/2407.14505) finds counting and binding hard for all models |
| Famous places and 无人机 pull to photoreal and modern | *Inference.* A proper noun carries the look of its training clips: tourism and drone stock footage. That prior is stronger than a style line. | Your N01 to N05 sheets (N03 is a photoreal Guilin river) |
| Big guide hogs the frame | In real tracking footage the followed subject is centred and large. | CameraBench |
| Held endings only partly obeyed | The model's own timing phrases are "Throughout the remainder of the clip…" and "holds on… through the end of the video", not "停住两秒". | H3 guide examples |
| Music in every clip | One shared audio path generates voice, music and effects together; the music field is filled unless it says N/A. | [The Batch](https://www.deeplearning.ai/the-batch/minimaxs-state-of-the-art-video-model-is-only-minimally-open); H3 guide 4.7 |
| "没有X" brings X in | Negation is a known weakness: vision-language models score near chance on negated queries. Naming a thing activates it. | [NegBench, CVPR 2025](https://arxiv.org/abs/2501.09425) |
| No control past 15 s | Positions are encoded for up to 15 s of training clips. Nothing in a prompt extends that. | Model card (3D MM-RoPE, 4 to 15 s) |
| Watercolour holds best on Eigen | *Inference.* Style is a "what", and "what" is the one thing text carries well. Image tools take their look from the still, so they drift to photoreal. | Trend study: no watercolour seen in the popular posts |

## 2. Text-only solutions

1. **Write in the model's own caption dialect.** That means the three fields, English, `[Shot 1]` for one shot, style first, camera in the vocabulary with amplitude and speed, timing phrases from the guide, `non_diegetic_music: N/A`. Keep Chinese nouns in brackets where English loses the precision (鸱吻, 水城门). OpenAI did the same for Sora: detailed captions at training and longer prompts at inference ([OpenAI](https://openai.com/index/video-generation-models-as-world-simulators/)).
2. **Harvest the rewriter.** On fal, H3 returns an `expanded_prompt` field ([fal H3 API](https://fal.ai/models/minimax/h3/text-to-video/llms.txt)). Check whether Eigen's response JSON holds one. If it does, run `use_pe` on 20 short ideas and you have 20 examples of the house style, free. If it doesn't, Claude can play Context-IR, using the published guide.
3. **Say what is there, not what isn't.** Replace "画面里没有动物" with "the swallow is the only animal". Hide filler in mist instead of banning it.
4. **Best-of-N with automatic scoring.** Eigen gives 20 parallel jobs in under a minute, so pick by machine, then by eye. Every score below is free on your Mac:
   - Cuts: [PySceneDetect](https://www.scenedetect.com/) or [TransNetV2](https://arxiv.org/abs/2008.04838).
   - Motion: optical-flow size (VBench measures "dynamic degree" with RAFT optical flow).
   - Push vs zoom: near and far parts of the frame move at different speeds in a real push.
   - Roll: the flow turns around the centre.
   - Tiling: how much patches in one frame repeat each other.
   - Style drift: a "watercolour or photograph?" check per frame.
   - Final say: a VLM (Claude, Gemini or Qwen-VL) on the contact sheet with your review checklist.

   ([VBench](https://arxiv.org/abs/2311.17982) defines most of these measures.) Zhipu and Tsinghua's [VPO](https://arxiv.org/abs/2503.20491) and ByteDance's [Prompt-A-Video](https://arxiv.org/abs/2412.15156) show that improving prompts against scores on the finished video beats rewriting them blind. At our scale that is a weekly loop.
5. **Vary the wording, not only the seed.** Distilled models give less variety per seed, so 5 paraphrases × 4 seeds will probably search wider than 20 seeds. The starting noise mostly decides layout and motion ([FreeInit](https://arxiv.org/abs/2312.07537)), so a seed is a layout. It won't carry over to another resolution or duration, because the noise has a different shape. (Inference; E5 checks it.)
6. **Fix the camera in post.** Fake the bank with an eased rotate-and-crop in ffmpeg, then upscale. Speed-ramp the dull middle. Add slow motion with [RIFE](https://arxiv.org/abs/2011.06294) interpolation. Reverse clips (L003): ask for the move the model does well (rising to a vista) and reverse it for the descend-in. Avoid falling water and birds, which look wrong backwards.
7. **Join clips through featureless frames.** Two text-only clips can only match exactly on frames with nothing in them: black (a gate, a cave mouth), white (mist, waterfall spray), sky, a close water surface. End every clip in one and start the next from the same one, and chains of 30 to 60 s become routine.
8. **Use limits as style.** 留白 and 写意 are what a text-only model does well: mist where control ends, one subject, empty space, a strong palette. A recognisable look that image-to-video tools erase is worth more than a perfect 一镜到底.

## 3. Eigen levers we haven't tried

- **Several shots in one generation for consistency.** The format supports `[Shot 2] At 00:05.000, the camera cuts to…`. Shots made in one generation share one context, so the white cat should stay the same cat across three shots. Cut them apart in the edit. This is the nearest thing to character reference that text allows.
- **Sound as a usable asset.** With music set to N/A and a specific `overall_soundscape`, the native audio may be a usable ambience bed, synced to on-screen events (the gate echo, a single bell).
- **1:1 and 16:9.** 1:1 for Etsy and Instagram. 16:9 handscrolls for 小红书, which made landscape the default for mid-length videos ([QQ News](https://news.qq.com/rain/a/20260527A09PBV00)), and for Bilibili.
- **480p, 5 s drafts** to scout *prompts* (not seeds) at maximum speed.
- **Loops.** A fixed camera with repeating nature (rain on tiles, a swaying lantern, snow, koi), crossfaded. A forward-then-reverse "boomerang" works for symmetric motion.
- **Text-native genres.** A poem a clip (唐诗, bilingual subtitles). The 二十四节气, which gives you a posting calendar. "Window" ambience (雨打芭蕉, 雪落红墙).

## 4. Experiments (all free on Eigen; the main chat runs them)

Use the same seeds across the arms of each test. Judge from contact sheets plus the automatic scores in section 2.4, then Grace's eye, blind to the arm where possible.

**E1. Dialect test (does Context-IR format help?).** 3 arms × 4 seeds = 12 runs, eigen_h3, 9:16, 768p, 15 s, `use_pe` off.
- A = F02 v2 as is.
- B = the prompt below.
- C = B with Chinese terms in brackets (water gate (水城门), pagoda (砖木佛塔), eave (屋檐)).

Score: music present, cut count, motion, close passes, tiling, watercolour hold.

```
integrated_multimodal_description: [Shot 1] 2D-animated, hand-painted watercolor with soft washes, gentle ink lines and visible paper texture; dusk blue light with warm yellow lamplight. A low shot just above the water of a canal inside an invented Song-dynasty water town. A single small black swallow, the only animal in the video, flies a little ahead of the camera, skimming the water. The camera tracks the swallow at fast speed through the pitch-dark arch of a water gate in the city wall; the frame goes briefly dark as the gate passes overhead. As the clip progresses into the middle seconds, the canal bends left past a whitewashed house, then a wooden shopfront with board shutters and stone steps into the water. A length of indigo cloth drying on a bamboo pole and the wooden railing of a teahouse pavilion sweep past very close to the lens. In the final third, the swallow climbs and the camera pedestals up with large amplitude at slow speed over a dark grey tiled eave. The camera holds on this high view through the end of the video: a slender brick-and-timber pagoda on the right third against the sunset, the canal curving from the lower left into the distance, the far roofs fading into thin mist. The whole video is one continuous shot.

overall_soundscape: Air rushing past the lens and canal water lapping, a hollow echo under the gate, one chirp from the swallow, then faint wind over the rooftops.

non_diegetic_music: N/A
```

**E2. Music switch.** One simple loop scene (rain on a tiled roof, fixed camera, 10 s), 4 arms × 3 seeds = 12 runs:
- (a) no audio line;
- (b) your Chinese no-music line;
- (c) `non_diegetic_music: N/A`;
- (d) (c) plus `overall_soundscape: N/A`.

Grace listens blind. If (c) works, the Studio "mute and rebuild" step becomes optional.

**E3. Camera dictionary.** The scene is a watercolour courtyard: a red pillar close on the left, a moon gate in the middle, pines and mountains far behind, 768p, 5 s. One run per move, 14 runs in one batch:
- pushes in, large amplitude, slow;
- zooms in, large, slow;
- trucks right, large;
- pedestals up, large;
- pans right;
- tilts up;
- arc shot left around the moon gate;
- arc shot left while pedestaling up (spiral);
- rolls clockwise, small amplitude;
- rolls counterclockwise, large amplitude;
- shakes slightly while pushing in;
- static;
- POV;
- your Chinese 侧身转弯 as a control.

Output: a verified Eigen camera table for `kb/camera-moves.md`.

**E4. Rewriter harvest.** Run 10 one-line ideas with `use_pe` on. Save the full API response each time. If an expanded prompt comes back, file it and compare it with Studio's prompts. 10 runs.

**E5. Where the variety is.** Run F02 v2 (or E1's winner) with 10 seeds, then 5 paraphrases × 2 seeds. 20 runs. Measure the score spread on each axis, and whether the auto-score's top 3 match Grace's top 3. Add 2 runs: the same seed at 480p and 768p, to see whether layouts carry over.

**E6. Three shots, one cat.** 4 seeds, 15 s. Judge: is it the same cat in all three shots, and do the cuts land within 0.5 s of 5 s and 10 s (PySceneDetect)?

```
integrated_multimodal_description: [Shot 1] 2D-animated, soft watercolor, red palace walls and dark wood, falling snow. A small white cat with pale green eyes and a thin red silk ribbon at its neck sits on a dark wooden veranda; the camera holds a static shot as it watches the snow. [Shot 2] At 00:05.000, the camera cuts to a close-up of the same white cat lifting its head toward a red plum branch; the camera pushes in with small amplitude at slow speed. [Shot 3] At 00:10.000, the camera cuts to a wide shot from behind as the same white cat walks along the top of the red wall toward one lit window; the camera tracks it at slow speed and holds on the window through the end of the video.

overall_soundscape: The hush of falling snow, faint wind, the creak of old wood, one soft meow in the second shot.

non_diegetic_music: N/A
```

**E7. Featureless joins.** Three 15 s clips:
- clip 1 ends "flies into the dark mouth of a cave until the frame is completely black";
- clip 2 starts "the frame is completely black, then the camera emerges from a cave mouth into…" and ends in white waterfall mist;
- clip 3 starts in the white mist.

4 seeds each, best of each joined. Judge: can a viewer spot the seams in a 45 s one-take?

**E8. Reverse for the descend-in.** 4 runs of "rise from a lantern-lit alley to a vista", reversed. 4 runs of the descend-in as written. Grace picks blind.

## 5. Value, 流量 and money

**What the market pays (China, verified).** An AI ad is quoted at ¥5,000 to ¥30,000 a minute; one studio quotes ¥300 per 15 s for basic product video. Of 100 creators who try, about 10 get steady brand deals and 1 or 2 get well-paid production work. Tool makers pay incentives of up to ¥60,000 to ¥100,000 per hit (即梦/小云雀, LibTV, Seko), but only for work made with their own tools ([36Kr, Sep 2026](https://eu.36kr.com/zh/p/4004440486547591); [人人都是产品经理, Oct 2026](https://www.woshipm.com/ai/6482660.html)). Eigen work won't qualify. One solo creator, 栖光, made the 中式天庭 clip in about 5 hours and passed 5 million overseas views in under 4 days ([163/CCTV](https://www.163.com/dy/article/L4HH1M370530SFP3.html)). Chinese 古风 aesthetics travel abroad without words.

**What the platforms allow.**
- YouTube stopped paying for "mass-produced or repetitive" content from July 2025 ([TechCrunch](https://techcrunch.com/2025/07/09/youtube-prepares-crackdown-on-mass-produced-and-repetitive-videos-as-concern-over-ai-slop-grows)).
- TikTok's Creator Rewards pays only for videos over a minute, from accounts with 10K followers ([TikTok](https://newsroom.tiktok.com/introducing-the-new-creator-rewards-program?lang=en)).
- In China, visible AI labels have been required since Sep 1, 2025, and 抖音 adds them itself ([Xinhua](https://www.xinhuanet.com/tech/20250909/fb164c6d092146aa8e13ddc283fe416a/c.html)).
- Adobe Stock takes labelled AI video, but only at frame sizes like 1920×1080 and 1080×1920, and discourages resizing ([Adobe](https://helpx.adobe.com/stock/contributor/submit-your-content/submit-videos/technical-requirements-for-video-submissions.html)). Stock is a poor fit for 768p output.

So volume alone is penalised. Volume *inside a series with an author* is what pays.

**Where a one-person studio can defend itself:**
1. **Cultural precision is the control signal.** For a text-only model, better nouns make better video. Your era-by-era architecture table, your banned-word list and your bilingual vocabulary are proprietary prompt assets that an English-only creator can't write.
2. **Bilingual arbitrage.** Chinese formats reach English audiences with a lag. One clip, two captions: 小红书/抖音 in Chinese, TikTok/Shorts in English with a one-line cultural note ("This is a Song-dynasty water gate").
3. **Speed and volume as research, not as spam.** Generate 20, publish 1. Then publish the method: the trend study found people *save* how-tos. A "same idea, 20 seeds, why I picked this one" post is content in itself.

**A money ladder, cheapest first:**
- (a) **Etsy loops now.** A Lunar New Year collection for the Year of the Goat (Feb 6, 2027, [Royal Museums Greenwich](https://www.rmg.co.uk/stories/time/lunar-new-year-dates-animals-zodiac)), 10 weeks out. Add 1:1 and 16:9 stream backgrounds.
- (b) **One series account** for 流量: 白猫带路 or 二十四节气, in 60 to 90 s episodes made from stitched clips (E7), so they qualify for TikTok rewards.
- (c) **Eigen as free previz for paid commissions.** Show a 文旅 or brand client 20 directions in an hour, then finish the chosen one on the paid image track (Kling keyframes, Seedance). The market rate above makes one commission a month a real income.
- (d) **Teach the method** on 小红书 and Upwork ("AI video pipelines with automatic selection").

**Risk to check before selling more.** If Eigen is a distillation of H3, its legal footing is unclear. H3's licence excludes the US for the weights and bars using H3 output to train other models ([The Batch](https://www.deeplearning.ai/the-batch/minimaxs-state-of-the-art-video-model-is-only-minimally-open); [licence Q&A](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/docs/QA-about-License.md)). Read Eigen's own terms on commercial use of outputs. Unverified: who runs Eigen, and on what licence.

**Context.** Vidu's 北京中轴线 heritage series (生数科技) used watercolour and 青绿山水, driven by 首尾帧 ([China Daily](https://cn.chinadaily.com.cn/a/202507/29/WS68886d25a310a07bb590ac28.html)). Text-only won't match its geography, but it can match its mood at no cost and at a volume they can't.

## 6. Sources (all opened Nov 23, 2026)

- MiniMax H3 model card and prompt guide: https://huggingface.co/MiniMaxAI/MiniMax-H3 ; https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/docs/VIDEO_PROMPT_WRITING_GUIDE_base_en.md ; licence Q&A: https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/docs/QA-about-License.md
- H3 release and weights: https://rits.shanghai.nyu.edu/ai/minimax-releases-h3-2k-video-with-native-audio-open-weights-promised/ ; https://rits.shanghai.nyu.edu/ai/minimax-ships-h3-weights-with-the-us-and-eu-excluded/ ; https://www.deeplearning.ai/the-batch/minimaxs-state-of-the-art-video-model-is-only-minimally-open
- fal H3 API (expanded_prompt, prompt_expansion_mode): https://fal.ai/models/minimax/h3/text-to-video/llms.txt
- HunyuanVideo: https://arxiv.org/abs/2412.03603 · CameraBench: https://arxiv.org/abs/2504.15376 · CogVideoX: https://arxiv.org/abs/2408.06072 · Vidu: https://arxiv.org/abs/2405.04233 · Wan: https://arxiv.org/abs/2503.20314
- Sora report: https://openai.com/index/video-generation-models-as-world-simulators/
- VBench: https://arxiv.org/abs/2311.17982 · VPO: https://arxiv.org/abs/2503.20491 · Prompt-A-Video: https://arxiv.org/abs/2412.15156
- T2V-CompBench: https://arxiv.org/abs/2407.14505 · NegBench: https://arxiv.org/abs/2501.09425 · FreeInit: https://arxiv.org/abs/2312.07537
- Distillation and diversity: https://arxiv.org/abs/2606.18478 ; https://arxiv.org/abs/2603.21864 ; https://arxiv.org/abs/2511.21592 ; https://arxiv.org/abs/2410.06084
- Tools: TransNetV2 https://arxiv.org/abs/2008.04838 · RIFE https://arxiv.org/abs/2011.06294 · PySceneDetect https://www.scenedetect.com/
- Market: https://eu.36kr.com/zh/p/4004440486547591 ; https://www.woshipm.com/ai/6482660.html ; https://www.163.com/dy/article/L4HH1M370530SFP3.html ; https://cn.chinadaily.com.cn/a/202507/29/WS68886d25a310a07bb590ac28.html
- Platforms and rules: https://www.xinhuanet.com/tech/20250909/fb164c6d092146aa8e13ddc283fe416a/c.html ; https://techcrunch.com/2025/07/09/youtube-prepares-crackdown-on-mass-produced-and-repetitive-videos-as-concern-over-ai-slop-grows ; https://newsroom.tiktok.com/introducing-the-new-creator-rewards-program?lang=en ; https://helpx.adobe.com/stock/contributor/submit-your-content/submit-videos/technical-requirements-for-video-submissions.html ; https://helpx.adobe.com/stock/contributor/submit-your-content/submit-generative-ai-content/generative-ai-video-submission-guidelines.html ; https://news.qq.com/rain/a/20260527A09PBV00 ; https://www.rmg.co.uk/stories/time/lunar-new-year-dates-animals-zodiac

Not verified: that Eigen is H3 or a distillation of it; who operates Eigen and its terms; whether Eigen's API returns an expanded prompt; that 栖光 used Kling (from our research strategist's source, which I could not open).
