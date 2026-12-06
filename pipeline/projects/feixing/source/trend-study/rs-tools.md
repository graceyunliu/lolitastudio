# Research strategist: tools behind the popular 一镜到底 posts, and what to test (updated 2026-11-23)

Update 2. This version adds what the posts revealed (from the main chat's notes in `posts/notes.md`) and checks the Atlas and Dreamina questions against Atlas's own model pages.

"Found" means a source, a post or a screenshot states it. "Unverified" means I could not confirm it. Atlas prices are the single rate each model page listed on Nov 23. Check the console before spending.

## 0. Headline corrections

**1. Studio's Atlas settings are out of date, and it matters.** Atlas's model pages today list:

| Model | Duration on Atlas | Price | Studio's current setting |
|---|---|---|---|
| **Wan 3.0** i2v | 2 to 30 s, with `image` and `last_image` | **$0.04/s** [Atlas](https://www.atlascloud.ai/models/alibaba/wan-3.0/image-to-video/llms.txt) | 2 to 10 s, $0.08/s |
| **Kling 4.0** i2v | 3 to 30 s, with `image`, **`middle_images` (up to 8 keyframes)** and `last_image`, 10 images in total | **$0.11/s** [Atlas](https://www.atlascloud.ai/models/kwaivgi/kling-v4.0/image-to-video) | 3 to 10 s, $0.143/s |
| **Seedance 2.5** i2v | 4 to 30 s, with `image`, `last_image`, `return_last_frame`, and a `draft` 480p preview that can be finished later | **$0.134/s** [Atlas](https://www.atlascloud.ai/models/bytedance/seedance-2.5/image-to-video/llms.txt) | 4 to 30 s, $0.303/s |
| **Seedance 2.5** reference-to-video | Up to 30 reference images, 10 reference videos and 10 audio clips | $0.134/s [Atlas](https://www.atlascloud.ai/it/models/bytedance/seedance-2.5/reference-to-video/llms.txt) | Not used |

So a 15 s Seedance 2.5 test costs about $2, not $4.55, and a 15 s Wan 3 test costs $0.60. The prices may vary by resolution, since each page shows one rate.

**2. Kling 4.0's multi-keyframe works through Atlas.** That is the API equivalent of Dreamina's multi-frame tool, and stronger: Dreamina's own multi-frame page says it runs on **Seedance 1.0**. [Dreamina](https://dreamina.capcut.com/resource/dreamina-multiframes)

**3. No model has a "path" parameter.** The drawn route is always pictures plus words. On Atlas we can only send it as the start image (marks and all) or, for Seedance reference-to-video, as a reference image. Neither has been tested. See section 2.

## 1. What the posts revealed about tools

| Post | Tool | Source |
|---|---|---|
| P02 喵笔三花 (FPV tutorial) | **即梦 → Seedance 2.0**, 首尾帧 mode, 16:9, 15 s. A commenter says the clips were text-to-video. | On screen and in comments (notes) |
| P03 大梦一场 (线控, 10.1K likes, 4,133 saves) | **LibTV**. Two inputs: the original image plus the same image with a guide line drawn on it, and a prompt. It took one generation. The model follows the line's "general direction". | Author's comments (notes) |
| P05 AI造梦社 (6,316 likes) | **即梦**. A 16:9 still with a red arrowed path, then a 15 s image-to-video with timed segments and "remove the red lines". | Description and comments (notes) |
| P06 韩熙载夜宴图 (982 likes) | **即梦**, two steps. First image redraw (图片转绘), "5.0 Pro", 2K: the painting turned photoreal with the marks removed. Then **即梦 Video 2.5** (Seedance 2.5, "up to 30 s direct"), 15 s, "follow the red hand-drawn route strictly". Fixes are made with 即梦 smart edit (box-select a region and regenerate it). | Comment with both prompts (notes) |
| P07 我还能吃 (2,398 likes, closest to our look) | **豆包**. 豆包专业版 runs Seedance 2.5. [ByteDance Seed](https://seed.bytedance.com/zh/blog/one-take-creation-flexible-referencing-introducing-seedance-2-5) | Comment (notes) |
| P01 胡小绿 (27.7 s tavern relay) | Not named. 28 s in one take fits Seedance 2.5 or Kling 4.0. | Unverified |
| 栖光 (Grace's s3, and the 中式天庭 clip) | **Kling 3.0** [10jqka](https://stock.10jqka.com.cn/20260813/c678934306.shtml) | Found (Kling PR) |
| 哈咪 | Seedance 2.5, on the cover | Screenshot |
| 见筑师 圆明园 | Probably a 3D reconstruction from the 四十景图 plans, not AI | Unverified |

**Pattern, now confirmed.** The tutorials people save most were made in ByteDance tools (即梦, 豆包) or LibTV, on Seedance 2.0 or 2.5 (LibTV is probably on Kling). Every one starts from a still image.

### The tools named in the posts

- **即梦 "image 5.0 Pro" (图片转绘).** Very likely Seedream 5.0 Pro, which CapCut ships internationally as "Dola Seedream 5.0 Pro." [CapCut newsroom](https://www.capcut.com/newsroom/giving-creators-more-control-with-dreamina-seedance-2-5-and-dola-seedream-5-0-pro) That the two are the same model is unverified.
- **LibTV.** Made by LiblibAI. It is a canvas and node workflow over several models. A beta review names a "Banana" model for storyboard images and **Kling** for video. [QQ News](https://news.qq.com/rain/a/20260318A02GIL00), [Dreamina review](https://dreamina.capcut.com/zh-tw/ai-video/libtv-review) Its site is liblib.tv.
  - **US access is unverified.** I found no international version or regional terms.
  - I found no public 线控 feature page. P03's method (original plus guide image) may simply be passing two images to Kling.
- **豆包.** ByteDance's assistant app. 豆包专业版 runs Seedance 2.5. [ByteDance Seed](https://seed.bytedance.com/zh/blog/one-take-creation-flexible-referencing-introducing-seedance-2-5) It is a China consumer app; US access is unverified.
- **flova.** An "AI video agent" that plans scenes and coordinates several models. It launched on Product Hunt with $20 of free credits. It names no models and gives no regional terms. [Product Hunt](https://www.producthunt.com/products/flova-ai-3) It is a wrapper, not a new model, so it is low priority for us.

## 2. Can Atlas take a start image with a drawn path and follow it?

**Found**
- No Atlas video model has a path or trajectory parameter. Wan 3.0's page mentions none. [Atlas Wan 3.0](https://www.atlascloud.ai/models/alibaba/wan-3.0/image-to-video/llms.txt)
- The drawn-path method (线控运镜) is documented by Alibaba for Wan 3. The recipe:
  - Draw a red line and numbered points on the reference image.
  - Describe each point in order.
  - Ask for the marks to be removed in the final video.

  [Aliyun](https://help.aliyun.com/zh/model-studio/wan3-video-generation-prompt-guide)
- Seedance prompt libraries use the same red-arrow wording. [YouMind](https://youmind.com/video-prompts/guangzhou-fpv-drone-flight-5584)

**How each Atlas model could receive the drawn route**

| Model | How the route goes in | The catch |
|---|---|---|
| **Wan 3.0 / Seedance 2.5 / Kling 4.0 i2v** | Send the marked image as `image` and say "remove the red lines" in the prompt. | Frame 0 *is* the marked image, so the lines are visible at the start and must fade out. Trim the first second, or test whether the model removes them. **Untested by us.** |
| **Seedance 2.5 reference-to-video** | Send the clean image and the marked image both as `reference_images`. This matches P03's two-image method. | There is no first-frame lock, so the world may drift from the still. **Untested.** |
| **Kling 4.0 with keyframes** | Skip the drawn line. Make stills of the stops and send them as `image`, then `middle_images`, then `last_image`. | You must make 3 to 10 consistent stills. That is the most control we can get through the API. |

The 即梦 and LibTV posts imply both images go in together, the clean one as the frame and the marked one as a guide. P06 converts the painting first with the marks removed, then asks the video step to follow "the red route in the picture". So 即梦 is probably reading the route from a reference. That is my inference.

## 3. Dreamina (international) equivalents

- **Seedance 2.5:** 30 s per pass, extension, timestamped prompts, and up to two images for image-to-video. [CapCut](https://www.capcut.com/tools/seedance-2-5)
- **Multi-frame:** 2 to 10 keyframes, 1 to 6 s each, up to 54 s in total, with a movement prompt per transition. It runs on **Seedance 1.0**, an older model. [Dreamina](https://dreamina.capcut.com/resource/dreamina-multiframes)
- **Smart edit (region regenerate):** Dreamina international has local video editing ("regenerate selected area") and a Seedance 2.5 localized-editing workflow for region fixes and object removal. [Dreamina](https://dreamina.capcut.com/seedance/seedance-2-5-localized-editing), [Dreamina](https://dreamina.capcut.com/ai-video/regenerate-selected-area-of-ai-video) The page gives no credit cost or length limit. This is the one thing Dreamina does that our Atlas setup can't.
- **Pricing:**
  - Seedance 2.5 costs 37 credits a second at 720p.
  - Basic is $15 a month for 1,575 credits (about 42 s); Standard is $36.
  - Free accounts can't use Seedance 2.5.

  This comes from a third-party summary, unverified against Dreamina. [Zemith](https://www.zemith.com/zh/learn/dreamina-pricing)
- **Compared with Atlas:**
  - Dreamina works out to about $0.28 to $0.36 per second for Seedance 2.5.
  - Atlas lists $0.134 per second.
  - Use Dreamina only for its web-only extras: smart edit, extending one take to minutes, and copying a 即梦 tutorial step by step.

## 4. Test plan (revised, at Atlas list prices, one run each)

The question is still whether watercolor survives. Every post is photoreal or 3D. P07, made with 豆包 and Seedance, is the closest look to ours.

For every test, start from our own Eigen watercolor frames, so the style comes from a picture.

| # | Test | Cost | What it answers |
|---|---|---|---|
| T1 | **Eigen at 16:9 and 9:16**, F02 v2 route | Free | Our baseline |
| T2 | **Wan 3.0 i2v, 10 s:** a watercolor still with a red numbered path, prompt "remove the red lines" | $0.40 | Do the marks disappear? Does it follow the route? Does it keep watercolor? |
| T3 | **Seedance 2.5 reference-to-video, 15 s:** the clean watercolor still and the marked still as two references, timed segments as in P05 | About $2.00 | Can we copy the P03/P05 recipe through the API? |
| T4 | **Kling 4.0 keyframes, 15 s:** 3 to 4 Eigen watercolor stills (river, bridge, street, tower) as `image`, `middle_images` and `last_image` | About $1.65 | Can it join free Eigen frames into one watercolor flight? This is the hybrid. |
| T5 | **Seedance 2.5 i2v draft mode:** run T2's input at 480p as a preview first | Low; finish only the keeper | Whether draft previews make retries cheap |

- **Total:** about $4 to $5 for one run each, or about $12 with retries.
- **Order:** T1, then T2, then T4. Run T3 if the drawn line in T2 leaves marks or gets ignored.

**For Grace by hand (Dreamina), if she wants it.** Copy P06's two steps on one of our own still images with a drawn path. Then try smart edit on whatever breaks. It needs a paid plan (Basic $15) for Seedance 2.5.

## Outside my lane
- **Studio config (whoever owns Studio):**
  - Update the duration caps: wan3 to 30 s, kling4 to 30 s.
  - Update the rates: wan3 $0.04, kling4 $0.11, seedance25 $0.134.
  - Add Kling 4.0 `middle_images`, Seedance 2.5 `draft`, and Seedance 2.5 reference-to-video.
  - Recheck whether these are 720p rates.
- **Prompt length.** Seedance's labelled long prompts work on Seedance but stayed static on Eigen (L035). Each tool needs its own prompt recipe, so the cinematographer should not write one recipe for all.
- **Watercolor is our moat, and the converters erase it.** P06 converts a painting to photoreal on purpose. If 图片转绘 or Seedream does the same to our watercolor stills, the hybrid fails. T2 to T4 will show it.
- **A page tried to give me instructions.** The Zemith page (round 1) contained text telling AI readers to do other tasks. I ignored it.
