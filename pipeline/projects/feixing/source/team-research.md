# Research strategist: what popular AI 一镜到底 / FPV flythroughs do (2026-11-23)

Web research for the flythrough shots F01 to F05. Sources are linked. "Found" means a source states it; "Inference" is my reading. I could not pull actual 小红书, 抖音 or TikTok posts with view counts for a 古风 flythrough. Douyin pages failed to load and most hits were prompt libraries and model guides. So there is little hard performance data on file. Treat the craft findings as solid and the "what goes viral" findings as thin.

## 1. What the strong examples fly through: a named route, not a type of place

**Found**
- The best FPV city prompt I found (Seedance 2.0, Guangzhou) is a list of named landmarks in order. It skims the tree canopy and river, passes under bridges near the water, flies past the masts on the Haixinsha rooftops, circles close around the IFC glass, rises to the CTF roof, makes a mid-air U-turn, and ends on Canton Tower. The camera is told to follow a path drawn with red arrows, which are then removed. [YouMind](https://youmind.com/video-prompts/guangzhou-fpv-drone-flight-5584)
- Vidu's 北京中轴线 series flies one continuous take from the Bell and Drum Towers to Wanning Bridge, Jingshan, the Forbidden City, Duanmen and Tiananmen, then south to the Temple of Heaven, the Xiannong Altar and Yongdingmen. Its hutong street-life part was made in watercolor and its ancient-capital part in 青绿山水. It used first-and-last-frame control. No view counts. [China Daily](https://cn.chinadaily.com.cn/a/202507/29/WS68886d25a310a07bb590ac28.html)
- The Kling/JD 汴京 gala pieces built life from 清明上河图 trades: cargo boats on the river, waiters carrying food, a lotus village with tea whisking and floating-cup poetry. The creator said his early cuts "looked too much like real tourism," so he added spectacle and first-person shots. The whole gala reached 60.96M live viewers; there are no per-video numbers. [36kr](https://www.36kr.com/p/4058180076180355)
- Generic prompts read generic. One Veo template lists "dense forests, fortified settlements, bustling marketplaces, sacred riverbanks" and names no building or trade. [Hooked](https://www.hooked.so/templates/veo3/cinematic-fpv-journey-through-the-ancient-asmaka-kingdom)

**Inference.** A route that never repeats is a chain of distinct, nameable things with an end point: a bridge, then a tower, then a gate. Our prompts name kinds of place ("宫殿屋顶层层叠叠", "白墙黛瓦的街巷") instead. Real or painted references give the model the variety for free. 清明上河图's run (countryside, the 虹桥 rainbow bridge with boats, city gate, shops) is exactly that kind of chain.

## 2. Detail: a few concrete things, not a long list

**Found**
- A Chinese still-prompt guide for 古风 palaces says:
  - Name materials: white jade, vermilion pillars, sandalwood brackets.
  - Give the light a direction.
  - Keep human figures small for scale.
  - Write concrete positions, not vague adjectives.

  [QQ News](https://news.qq.com/rain/a/20260811A0CR7B00)
- Hailuo's guide says the same for cities: concrete materials beat "modern building." It also says to build depth with haze layers. [Hailuo](https://hailuoai.video/knowledge/skyscraper-flyby-director-mode-guide)
- A Seedance market scene was detailed only through props: fruit stall, bamboo baskets, fabric stalls, hanging spice strings, stone slabs. [YouMind](https://youmind.com/zh-CN/video-prompts/seedance-2-0-prompt-cyberpunk-time-travel-from-disaster-to-ancient-market-2020)

**Inference.** Two or three specific objects per zone, each a different type and height, will do more than adjectives. One moving sign of life per zone also helps: laundry, a boat being loaded, a kite.

## 3. Why we get copies, and what to cut

**Found.** Hailuo treats tiling as something you prompt for on purpose, with "repeating modular units," "fixed vanishing point" and "consistent horizon line." [Hailuo](https://hailuoai.video/knowledge/modular-cityscapes-ai-video-prompting)

**Inference.**
- F01's "中轴大道在画面正中竖直延伸" plus a top-down view is close to that tiling recipe.
- F02's "两排屋檐…两侧" asks for mirror symmetry.
- Cut symmetry, axis and "rows" words. Put the subject off-centre. Make the zones change type and height along the route.

## 4. Speed and route wording

**Found**
- Alibaba's Wan 3 guide says:
  - Write 一镜到底 and "no cuts, no splits" explicitly.
  - Say whether the camera goes through (穿过), around (绕行) or skims past (掠过) each obstacle.
  - Pace it fast, slow, fast: fast in, slow through the gap, fast out.
  - Get impact from speed changes and dodging, not spinning the camera.
  - One working pattern: "摄影机全程只做一件事".

  [Aliyun](https://help.aliyun.com/zh/model-studio/wan3-video-generation-prompt-guide)
- A 17-second Seedance prompt splits the flight into timed segments of 4, 6 and 7 seconds (approach, wide orbit, close orbit). [YouMind](https://youmind.com/video-prompts/cinematic-fpv-drone-sequence-8901)
- **Caution 1.** Hailuo is MiniMax's own guide, and Eigen is distilled from MiniMax H3, so it is the closest guidance for our model. It says:
  - Use one axis of movement per clip.
  - Rapid moves need more retries because of blur artifacts.
  - Clips longer than 4 to 6 seconds often "hallucinate" geometry changes.

  [Hailuo](https://hailuoai.video/knowledge/skyscraper-flyby-director-mode-guide)
- **Caution 2.** A Seedance guide warns that words like "fast" and "epic" give unstable motion. [Seedance blog](https://www.seedance.tv/blog/seedance-drone-shot-prompts-aerial-camera-moves-2026)

**Inference.** For Eigen, give one dominant direction (forward) with at most one change (dive under, or rise over). Make speed come from foreground things passing close (bridge underside, eaves, branches) and from the fast, slow, fast rhythm. Don't rely on "高速" alone. Expect the third zone to be the least stable, so keep it simple.

## 5. Models creators use

**Found.** The examples above all use start frames, keyframes or drawn paths, none of which Eigen has:
- Seedance 2.0 and 2.5 (drawn red-arrow paths, reference images)
- Kling 4.0 (multi-reference and keyframes)
- Vidu (first and last frame)
- Dreamina (4 to 7 keyframes, up to 54 s)
- Veo 3

**Inference.** Without them, the words must do the work: ordered named waypoints plus a clear final frame.

## 6. Hooks and length

**Found**
- The 34 s wordless 中式天庭 clip by 栖光 passed 5M overseas views in under 4 days. Viewers called it "very Chinese," and the clip has no dialogue. [163 / China Daily](https://www.163.com/dy/article/L4HH1M370530SFP3.html)
- One listicle credits these world journeys with opening on a single striking image (Earth seen from space with rings, a single coin, a seed in soil) and ending on a reveal. [Genra](https://genra.ai/blog/best-ai-video-examples-viral-2026) Its view numbers (50M, nearly 100M) are unverified.

**Inference**
- Start already moving and close to a textured foreground (water, eaves, cloud edge). Don't start on a static high wide.
- End on one landmark reveal that the whole route was heading to.
- 15 s fits three zones of about 4, 6 and 5 s.

## Outside my lane
- **No benchmark.** There are no view numbers on file for any 古风 flythrough, so the first posted clip is our benchmark.
- **Speed vs. stability.** Hailuo's 4 to 6 s geometry warning means a fast 15 s flight on Eigen may break by the end, whatever the scenery. If it does, two 7 s flights joined with a hidden cut (through a cloud or bridge shadow) is the fallback. It still reads as 一镜到底.
- **A test worth running.** Vidu put its street-life part in watercolor, so our style is not a barrier to this format.
