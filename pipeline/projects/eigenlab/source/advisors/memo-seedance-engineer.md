# Round 1 memo: the Seedance engineer

For Grace, Nov 23 2026. I am an AI advisor playing an engineer who has worked on production video models of the Seedance / 即梦 / 豆包 kind. "Found" means a linked source says it. "Inference" means it is my reading. Anything I could not verify is marked.

## 0. The headline: Eigen is almost certainly a sped-up MiniMax H3, and we have been writing to it in the wrong format

**Found, and it fits Eigen exactly:**
- **Frame counts.** H3 snaps durations to a "17-frame-per-block (17k+5) grid at 24fps" ([ComfyUI FastH3 docs](https://docs.comfy.org/tutorials/video/minimax/minimax-h3-fastvideo)). Eigen's 124 / 175 / 243 / 294 / 362 frames are exactly 17×7+5, 17×10+5, 17×14+5, 17×17+5 and 17×21+5. Every one fits. That is a fingerprint, not a coincidence.
- **Canvas.** H3's native canvas is a 768 px short side, 768×1344; 24 fps; native stereo audio; 4 to 15 s ([H3 model card](https://huggingface.co/minimaxai/minimax-h3)). Same as Eigen.
- **Text only.** The open fast versions of H3 (FastVideo's "FastH3", 4 or 8 steps) say "FL2VA and Ref2VA were not distilled": the sped-up model does text-to-video with audio only ([FastH3 4-step](https://huggingface.co/FastVideo/FastVideo-FastH3-4-step-v1.2)). That would explain why Eigen has no image input. **Unverified:** that Eigen is FastH3 itself, or another team's distillation of H3.
- **An internal format exists.** Eigen's own docs say "不必自行按内部格式组织" (you don't need to organise it in the internal format yourself), per `docs/eigen-hangzhou-team-prompts-v3-en.md`.

**What that internal format is (found).** H3 does not read user prompts directly. A hosted rewriter called **H3-Context-IR** turns your request into a structured English text, and MiniMax "strongly recommend[s]" using it or copying its format ([H3 model card](https://huggingface.co/minimaxai/minimax-h3)). The published guide ([H3 prompt guide](https://huggingface.co/minimaxai/minimax-h3/blob/main/docs/VIDEO_PROMPT_WRITING_GUIDE_base_en.md)) specifies three fields:

```
integrated_multimodal_description: [Shot 1] <style>, <framing> ... [Shot 2] At 00:05.000, the camera cuts to ...
overall_soundscape: <1 to 4 sentences of ambient and action sound>
non_diegetic_music: <music the characters can't hear, or N/A>
```

It also has a fixed camera vocabulary: Zoom In/Out (lens only) vs **Push In/Pull Out** (camera body moves), Pan, **Truck**, Tilt, **Pedestal Up/Down** (crane), **Arc Shot**, Tracking Shot, Static Shot, POV, Shake, and **Roll Clockwise/Counterclockwise**, each with optional "with small/large amplitude" and "at slow/fast speed". "Watercolor" and "2D-animated" are listed style words.

**Inference.** `use_pe` is very likely Eigen's version of this rewriter. When we turn it off, our Chinese prose goes straight into a model trained on English three-field text. The text encoder (Qwen3-VL-32B, per the card) understands Chinese, which is why our prompts work at all. But the model's "switches" (music off, push not zoom, roll, timed cuts) are tied to that format, and we never flip them. **This is the single biggest lever we haven't tried.**

## 1. Diagnosis: why each failure happens

Terms used once:
- **DiT:** the transformer that turns noise into video.
- **Text encoder:** the language model that turns the prompt into numbers the DiT reads.
- **Captions:** the descriptions written for each training clip. The model learns the language of its captions, not ours.
- **Distillation:** training a fast "student" to copy a slow "teacher" in 4 to 8 steps instead of about 50.
- **CFG:** a trick that runs the model twice per step to push harder toward the prompt.

**Background music in every clip.**
- The audio is generated jointly with the picture ("voice, sound effects, and music are all jointly modeled", [MiniMax blog](https://minimax.io/blog/minimax-h3)).
- Music has its own field, and "N/A" is the documented off switch.
- Our "无配乐" sentence is prose the format doesn't expect. Most training clips carry music, so the model fills the empty slot.
- Same seed, same soundtrack: picture and sound come from the same starting noise.

**Hidden cuts when the place changes.**
- Both H3 and Seedance are trained on multi-shot clips, each shot with its own caption. Seedance 1.0 extends its positional scheme so "shots are organized in the temporal order of actions and each shot has its own detailed caption" ([Seedance 1.0 report](https://arxiv.org/html/2506.09113v2), §2.2).
- H3's guide states the rule the model learned: "A cut should introduce new information about the subject, space, state, viewpoint, or time."
- So a new place in the text reads as a new shot. F02 v1 jumping from canal to street is the model doing what its captions taught it.

**Forward push reads as zoom.** Three causes stack.
1. **Noisy camera captions.** CameraBench found that even people confuse "zoom-in (a change of intrinsics) with translating forward", and VLMs (vision-language models, the AI captioners) "struggle to capture geometric primitives" ([CameraBench](https://arxiv.org/abs/2504.15376v1)). Captioners like Seedance's Tarsier2 learn from such labels, so 推镜 maps to a blur of push and zoom.
2. **Our style line pulls the motion too.** Real 2D animation rarely does a true forward dolly. Its camera pans, zooms and slides flat painted layers (multiplane). "手绘 2D 动画" brings that motion with it. This is why F05's three-layer sideways parallax worked (it is native 2D animation), and why FPV words dragged clips toward 3D. *Inference.*
3. **Distillation narrows motion.** Fast students trained with DMD-type losses are "mode-seeking": they keep the most common outcomes and drop the rest ([Data-Forcing Distillation](https://arxiv.org/html/2606.18478)). That paper cites lost diversity in "camera motion". FastH3's own card warns "difficult motion... may remain below the base".

**Banks and spirals ignored.**
- 侧身转弯 describes a bird or a pilot, not a camera term.
- In H3's vocabulary a bank is "Roll", and a spiral would be Arc plus Pedestal Up at once.
- Rare combined moves are what a distilled student drops first. *Inference.*

**Copied buildings (tiling).**
- A plural or generic noun ("白墙黛瓦的街巷") gives the model a category, not instances. It renders the most typical member and stamps it.
- A mode-seeking student makes the "typical house" even more typical.
- Watercolour shows the repeats because it lacks the photoreal noise that hides them. Pro adds detail, so it adds more visible repeats.
- This is not the known over-resolution repetition problem ([ScaleCrafter](https://arxiv.org/abs/2310.07702)): 768p is H3's native size.
- **Unverified hypothesis:** FastH3 uses 90% sparse attention (each patch looks at a few others). If Eigen does too, distant parts of the frame coordinate less, which favours local repeats.
- The real fix is what the rewriter does: it "may also supplement missing or underspecified semantic details". Unique details per object, written out.

**Famous places and 无人机 turn photoreal and modern.**
- Captions mentioning the Great Wall or a drone come overwhelmingly from photoreal travel and stock footage.
- A strong place or drone signal outweighs one style sentence, so the name wins.
- In the native format, style is the first words of [Shot 1]. Keep it there and keep drone words out.

**A big guide hogs the frame.**
- "Tracking shot" captions describe a subject the camera keeps central and readable. The model learned that tracking means a big centred subject.
- State the guide's size and frame position ("a tiny swallow low in the lower third, far ahead").

**Stray animals despite "没有动物".**
- Text encoders handle "no X" badly ([VLMs Do Not Understand Negation](https://arxiv.org/abs/2501.09425v1), CVPR 2025).
- The released H3 weights are "CFG-distilled" (card): guidance is baked in, so there is no separate negative-prompt input. Naming the animal adds it.

**Held endings partly obeyed.**
- The format times cuts ("At 00:12.000"), not events inside a shot. Time inside a shot is only implied by word order.
- Adaptive steps may also vary how much each clip settles. *Inference.*

**Nothing past 15 s.**
- 15 s is the native ceiling. Without image input we can't chain end frame to start frame.

## 2. Text-only solutions

**A. Write in the native format (do this first).**
- English, three fields, `non_diegetic_music: N/A`.
- One `[Shot 1]` for one-takes, or several timed shots when we want cuts.
- Camera moves in H3 words with amplitude and speed.
- Keep it under 1,024 tokens with expansion off (Eigen's docs, per the team file); about 1,500 to 1,900 English characters.

**B. Borrow the rewriter, then edit its output.**
- This is how ByteDance does it. Seedance 1.0's rewriter is a Qwen2.5-14B model fine-tuned on "user-prompt-to-caption pairs", then preference-tuned because the first version hallucinated ([report](https://arxiv.org/html/2506.09113v2) §2.4).
- Our version, three options:
  1. Check whether Eigen's API response returns the expanded prompt when `use_pe` is on.
  2. If not, have Claude write the three fields from the published guide (free).
  3. Or call MiniMax's paid Context-IR endpoint once per idea (price unverified).
- Then hand-edit: delete the establishing shot it adds, set music to N/A, then send with `use_pe` off.

**C. Planned multi-shot in one generation.**
- `[Shot 2] At 00:05.000, the camera cuts to...` gives a 3-shot mini-scene in one clip.
- Because it is one generation, the cat, costume and light stay consistent across the cuts.
- This is the only text-only route to character consistency, and it is how H3 and Seedance do "multi-shot".

**D. The text version of 首尾帧 and 智能多帧.**
- How these product features work:
  - 首尾帧 conditions the model on an image at second 0 and one at the end (H3 calls it FL2VA: "Picture 2... aligns with the S.SS-second mark").
  - 智能多帧 chains such segments. Dreamina's page says 2 to 10 keyframes, up to 54 s, built on Seedance 1.0 ([Dreamina](https://dreamina.capcut.com/resource/dreamina-multiframes)).
  - Smart edit regenerates a masked region.
  - Long takes are native longer training (Seedance 2.5, 30 s).
- Eigen has none of the image paths. The nearest text substitute is a strong opening sentence plus a precise landing sentence ("settles into a static high wide view: pagoda on the right third").

**E. Seed search with automatic scoring.**
- Twenty parallel jobs in under a minute make best-of-N nearly free. Test-time search measurably improves video quality ([Video-T1](https://arxiv.org/abs/2503.18942), ICCV 2025).
- Because a distilled model varies less across seeds, vary wording too: three paraphrases × 6 seeds.
- Automatic checks, all runnable in Python on the Mac:
  - **Cut detector** (PySceneDetect, or [TransNetV2](https://arxiv.org/abs/2008.04838)) to reject hidden cuts.
  - **Zoom-vs-push test** with optical flow (OpenCV). In a pure zoom, motion grows evenly outward from the centre. In a real push, near things move faster than far things at the same spot. Fit a zoom model and score what's left over: high means real travel.
  - **Motion amount** (as in [VBench](https://arxiv.org/abs/2311.17982) "dynamic degree").
  - A **VLM judge** (Claude reading the 8-frame contact sheet with our checklist: repeats, stray animals, photoreal drift, guide size, wide ending).
- Grace only watches the top 3.

**F. Post-production.**
- Reverse a rising clip into a dive (L003).
- Speed-ramp the dull middle.
- Frame-interpolate (RIFE) for slow motion.
- Upscale 768p to 1080p.
- Ping-pong (forward then reversed) or crossfade loops for Etsy.
- Join two 7 to 15 s clips on a white-out or black-out. Clip A: "flies into thick white mist until the frame is fully white". Clip B: "emerges from thick white mist". The physical seam hides the cut, as in `kb/pov-and-seams.md`.

**G. Sound.**
- Use `overall_soundscape` for diegetic sound and music N/A. If the ambience comes out clean, we skip rebuilding it, which saves editing time.

## 3. Unexplored Eigen levers

1. **The three-field English format**, with N/A music (section 0).
2. **H3 camera words:** Push In with large amplitude at fast speed (vs Zoom In), Pedestal Up, Truck, Arc Shot, Roll Counterclockwise with small amplitude (our missing bank).
3. **Timed multi-shot clips** for story films (冷宫猫) and character series.
4. **Style words that suit motion:**
   - "multiplane 2D animation with layered painted backgrounds" for sideways parallax.
   - "3D CG with watercolor paper texture and soft painted shading" for forward flights, to test whether real dolly motion returns while the look stays painted.
5. **Off-screen voice, on purpose.** H3 does dialogue in 11 languages, including Chinese, and has a documented voice-over line with "lips remain completely closed". A 15 s 古诗 recital over a watercolour scene, in one generation, is a native 小红书 / 抖音 format. Untested on Eigen.
6. **On-screen text.** The guide renders signs written in quotes ("a sign reading "营业中""). Test a title plaque or a calligraphy card. Risky; check the characters.
7. **1:1** for Etsy and Instagram, and **16:9** for handscroll pans (the multiplane style).
8. **480p drafts**, but only if a seed's composition carries over to 768p (test 9). Often it doesn't, because the noise shape changes with size.
9. **Pro for still lifes and close detail** (the Hangzhou craft clips), not for motion.

## 4. Experiments (free; all on Eigen; the main chat runs them)

Settings unless stated: eigen_h3, 9:16, 768p, `use_pe` off. Judge from contact sheets plus the scripts in 2E.

**Exp 1. Native format vs Chinese prose (the key test).**
- Procedure: F02 v2 as is, vs this English version. 4 seeds × 2 = 8 runs, using the same seeds for both.
- Judge: music present (yes/no); hidden cuts (detector); zoom-vs-push score; Grace's preference.
```
integrated_multimodal_description: [Shot 1] 2D-animated, hand-painted watercolor with soft wash edges, gentle ink lines and visible paper texture; dusk blue with warm yellow lamplight. A low tracking shot just above the water of a canal in a Song dynasty water town at dusk. A tiny black swallow skims the water in the lower third of the frame, well ahead of the camera. The camera tracks behind it at fast speed and pushes in with large amplitude through a dark stone water gate in the town wall; the shadow of the arch sweeps overhead. Past the gate the canal bends left. A whitewashed house stands beside a timber shopfront with board shutters; a length of indigo cloth on a bamboo pole sweeps past the right edge of the lens, then the wooden railing of a teahouse pavilion over the water rushes past on the left. In the last third the swallow climbs; the camera pedestals up with large amplitude at slow speed, rises over a grey tiled eave and settles into a static high wide view: a slender brick-and-timber pagoda on the right third against the evening glow, the canal curving away from the lower left, lamplight reflections rippling on the water.

overall_soundscape: Rushing air and lapping canal water, a hollow echo under the arch, one short swallow call, then a quiet evening wind over the rooftops.

non_diegetic_music: N/A
```

**Exp 2. Music off switch.**
- Procedure: one short scene (cat asleep by a rainy window), 4 variants × 4 seeds = 16 runs:
  - (a) Chinese with 无配乐
  - (b) native format, music N/A
  - (c) native format, music N/A and soundscape N/A (should be silence)
  - (d) `use_pe` on, Chinese
- Judge: listen; count clips with music.

**Exp 3. Camera vocabulary sweep.**
- Procedure: one fixed scene in native format ("a stone arch bridge ahead over a watercolor canal"). Eight moves:
  - Zoom In
  - Push In large/fast
  - Truck Left
  - Pedestal Up
  - Arc Shot
  - Roll Counterclockwise small
  - Tracking Shot behind a swallow
  - Push In then Pedestal Up

  2 seeds each = 16 runs.
- Judge: did the named move happen; zoom-vs-push score separates the first two.

**Exp 4. Planned multi-shot.**
- Procedure: a 15 s 冷宫猫 beat as `[Shot 1]` wide on the red wall, `[Shot 2] At 00:05.000` close-up of the same white cat with a black tail, `[Shot 3] At 00:10.000` high wide as it walks the wall. 4 seeds.
- Judge: cuts land within ±0.5 s of the stated times; same cat in all three shots (tail, face, no tabby marks).

**Exp 5. Does automatic scoring agree with Grace?**
- Procedure: the winner of Exp 1 × 20 seeds in one batch. Score with the four checks in 2E.
- Judge: Grace ranks the 20 blind; we compare with the scores. If the top 5 overlap by 3 or more, the scorer runs every batch from then on.

**Exp 6. Style vs motion.**
- Procedure: the Exp 1 text with three style openers (2D watercolor / multiplane 2D / 3D CG with watercolor texture). 3 seeds each = 9 runs.
- Judge: zoom-vs-push score; Grace's call on whether the look survives.

**Exp 7. Hidden join for 25 to 30 s.**
- Procedure: clip A ends in white mist, clip B starts from it, same style block and seed. 4 pairs, joined with a 6-frame white dissolve in ffmpeg.
- Judge: show 3 people who don't know; do they spot the join?

**Exp 8. What does the expander do?**
- Procedure: 5 of our prompts with `use_pe` on. Check the API response for an expanded-prompt field. If none, have a VLM caption each output and compare with the input: what did it add (an establishing shot, music, extra shots)?
- Judge: a short list of the rewriter's habits we keep or block.

**Exp 9. 480p drafts.**
- Procedure: 10 seeds at 480p and the same seeds at 768p.
- Judge: same composition and same move? If yes, all seed searches run at 480p first.

**Exp 10. Voice as content.**
- Procedure: a watercolour scene plus an off-screen voice reading four lines of a 古诗 in Chinese, in native format with the lips-closed line. 4 seeds.
- Judge: every character pronounced correctly; the voice sounds natural.

Order: 1, 2, 3 today (40 runs, about two batches), then 4, 5, 6. Change one thing per test (`kb/to-try.md` rule).

## 5. Value, 流量 and money

**What Eigen is actually good at:**
- Near-zero cost and fast volume.
- A watercolour look no other tool holds.
- Ambient motion.
- Joint sound.
- Short self-contained scenes.

**What it is bad at:** precise control.

So sell volume plus taste, not control.

1. **Etsy loops and stream backgrounds (already working).**
   - Seed search makes each listing a set: 9:16, 16:9 and 1:1, three times of day, all from one tested prompt.
   - Bundles raise the order value at no extra generation cost.
2. **Long ambient videos on YouTube and Bilibili** (one to three hours of a 古风 study in the rain, built from loops), with our own sound design.
   - **Caution:** since July 15, 2025, YouTube does not monetize "mass-produced or repetitive" content ([YouTube Help](https://support.google.com/youtube/answer/1311392), [Search Engine Journal](https://searchenginejournal.com/youtube-targets-mass-produced-content-in-monetization-update/550337/)).
   - Vary scenes, show curation, make original sound. Never upload near-duplicates.
3. **The method is the 流量.**
   - The trend study found saves follow how-tos.
   - A contrarian 小红书 series fits: "一镜到底 with no image, free model, here is the exact prompt". Show the three-field format and a before/after (Chinese prose vs native format).
   - Then sell a prompt pack or Studio template to the audience it builds.
4. **A recurring character via multi-shot clips** (白猫带路, weekly). If Exp 4 works, consistency inside each clip makes a serial possible on a free model.
5. **Free look, paid motion.**
   - Use Eigen seed search to find the look and composition for free.
   - Pull its best frames as stills for Kling 4.0 keyframes or Seedance 2.5 (`trend/rs-tools.md`, T4). The paid model only does motion, and you only pay for keepers.
6. **Fast previs for clients (Upwork).** Animatics and mood clips in an hour at near-zero cost. Sell the speed and the taste, finish on paid models when the client pays.

**Compliance:**
- China's AI content labelling rules took effect Sept 1, 2025, and platforms have their own rules ([Xinhua](https://www.xinhuanet.com/tech/20250909/fb164c6d092146aa8e13ddc283fe416a/c.html)). Label every 抖音 / 小红书 / Bilibili post.
- **Unverified and worth checking:** Eigen's own terms for commercial use of outputs. The H3 weights have a community licence, but that covers the weights, not Eigen's service.

## 6. Sources

- MiniMax H3 model card, architecture, Context-IR, CFG-distilled weights: https://huggingface.co/minimaxai/minimax-h3
- H3 prompt writing guide (three fields, camera vocabulary, N/A music): https://huggingface.co/minimaxai/minimax-h3/blob/main/docs/VIDEO_PROMPT_WRITING_GUIDE_base_en.md
- MiniMax H3 launch blog: https://minimax.io/blog/minimax-h3
- FastVideo FastH3 4-step (DMD2, text-to-audio-video only, 90% sparse attention): https://huggingface.co/FastVideo/FastVideo-FastH3-4-step-v1.2 and https://huggingface.co/FastVideo/FastVideo-FastH3-4-step-v1
- ComfyUI FastH3 docs (17k+5 frame grid, 768×1344 native, 8 steps): https://docs.comfy.org/tutorials/video/minimax/minimax-h3-fastvideo
- Seedance 1.0 technical report (dense captions, rewriter, distillation, multi-shot): https://arxiv.org/html/2506.09113v2
- Seedance 2.0 technical report (joint audio-video, references, 4 to 15 s): https://arxiv.org/abs/2604.14148
- CameraBench (zoom vs forward confusion): https://arxiv.org/abs/2504.15376v1
- Data-Forcing Distillation (DMD loses diversity incl. camera motion): https://arxiv.org/html/2606.18478
- Vision-Language Models Do Not Understand Negation: https://arxiv.org/abs/2501.09425v1
- ScaleCrafter (repetition above native resolution): https://arxiv.org/abs/2310.07702
- Video-T1, test-time scaling for video: https://arxiv.org/abs/2503.18942
- VBench: https://arxiv.org/abs/2311.17982 ; TransNetV2: https://arxiv.org/abs/2008.04838
- Dreamina multi-frame: https://dreamina.capcut.com/resource/dreamina-multiframes
- YouTube monetization policy: https://support.google.com/youtube/answer/1311392 ; https://searchenginejournal.com/youtube-targets-mass-produced-content-in-monetization-update/550337/
- China AI labelling rules in force: https://www.xinhuanet.com/tech/20250909/fb164c6d092146aa8e13ddc283fe416a/c.html

**Could not verify:**
- That Eigen is H3: strong evidence, no statement from Eigen.
- That `use_pe` produces the Context-IR format.
- Whether Eigen uses sparse attention.
- Whether Eigen's API returns the expanded prompt.
- The price of MiniMax's Context-IR endpoint (I couldn't open the page).
- Eigen's commercial terms.
