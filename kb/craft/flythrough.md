---
library_setting: any
---

# One-take flythroughs (一镜到底) on Eigen

Source: the `feixing` (Eigen 一镜到底) and `feixing169` (16:9) tests, Nov 23 2026. The cinematographer, production designer, creative director and research strategist each reviewed the work; their notes are in `pipeline/projects/feixing/source/`. Matching lessons: L042 and L044 to L054 in `pipeline/rules/lessons.yaml`.

**Eigen only** (eigen_h3, text-to-video, no start frame). None of this has been checked on Kling, Wan or Seedance, which can take a start frame or a drawn path instead.

## What the trend is

A camera that starts far or high and travels without a cut through a whole world: over clouds, down a river, through a gate, ending on one place. Popular on 小红书, 抖音 and TikTok as AI "world" clips. The strong examples name a route of specific landmarks in order and fly to one end point. Most were made with tools that take a start frame or a drawn path, which Eigen lacks, so the prompt has to carry the route.

## The recipe that worked (F02 v2, Grace's best clip)

One paragraph, in this order:

1. **Style line first:** 手绘 2D 动画，柔和水彩质感，温柔线条，plus a palette line.
2. **The opening view only.** An invented place in a named dynasty (宋代的平江城), seen from low and enclosed (water level between the canal walls). Don't describe the final vista yet (L048), and don't name a famous real place (L047).
3. **Single named things** along the route, each different: 有的人家是白墙，有的是木板门面的小店; laundry, a teahouse water pavilion, one pagoda. Hide anything else in mist (L045).
4. **A small guide ahead:** 一只黑色的燕子贴着水面飞在镜头前方. Keep it small and let it go before the end (L049).
5. **No stray life:** 除了燕子，画面里没有别的动物 / 船上看不到人 (L051).
6. **Three beats:** 先是镜头贴着水面追着燕子向前冲，钻过黑洞洞的水城门 (one big gap, early); 接着…晾着的蓝布和水阁的栏杆擦着镜头向后飞走 (named things pass close); 最后燕子向上飞起，镜头跟着拉起，越过屋檐 (a slow rise in the last third).
7. **The ending, and only here the vista:** 停稳在屋檐上方，佛塔在画面右边三分之一，河道从左下方弯向远处 (high, far, horizon in frame, a leading line, the landmark on a third; L044).
8. **一个连续镜头，中间没有剪辑。** Then 停稳后只有X还在轻轻动 (about 1 s; drop the 2 s hold).
9. **Sound and voices:** 声音：… plus the no-voices line. Studio adds the no-music line.

Length: about 400 to 450 characters worked. Shorter prompts (about 250, the FPV structure) moved harder but drifted to 3D.

## Checklist before generating

- [ ] Style line first; no 无人机, no famous place name, no painting name
- [ ] Opening view is low and enclosed; the vista appears only in the last sentence
- [ ] One guide, small, a little ahead
- [ ] One big dark gap in beat 1 or 2
- [ ] Named single objects pass close in the fast beat (擦着镜头, 一闪而过)
- [ ] Every change of place goes through cloud, mist, sand or an arch (L046)
- [ ] One kind of ground for the whole route (water stays water)
- [ ] Ends high and far, horizon in the top third, landmark on a third; never ends on 冲向 / 飞向 X
- [ ] No tiling words (挂满, 两侧, 两排, 一排排, 层层叠叠, 中轴, 正中, 整座, 鳞次栉比), no counting, no fire words
- [ ] No people or animals unless named; 船上看不到人
- [ ] Camera field in Studio empty or clean Chinese (L054)
- [ ] eigen_h3, not pro (L052)

## Review checks (contact sheet, then the clip)

One continuous move with no cut; something passes close in the fast part; the height changes; the horizon comes back after a dive; the guide stays one creature or object; nothing repeats in the unnamed parts; no stray animals or modern people; the ending feels wide.

## Results so far

| Clip | What it tested | Result |
|---|---|---|
| F01 v1, F02 v1 | Round 1: steady straight flight, plural scenery, centred axis | Flat (a zoom into a map), tiled buildings, F02 jumped from canal to street, stray animals |
| F02 v2 | Round 2 recipe above | Best clip. Under the gate, laundry and pavilion close, rise to the pagoda, varied houses |
| F01 v2 | Round 2, Tang Chang'an, dive through a cloud hole | Real close pass by the cliff temple; grey-green Tang roofs worked; ends with the hall filling the frame (cut before it) |
| F01 v3 pro, F05 v1 pro | eigen_h3_pro | No better motion; more tiling in the filler; F05 doubled a red Qing bridge pavilion |
| F05 v1 pro | Sideways handscroll, three-layer parallax | Parallax worked as written; 9:16 shows only a narrow strip; drifted to 工笔 (painting named) |
| F05b | Vertical hanging-scroll dive down a waterfall | Feels wide; horizon lost early; the same tier and house repeated down the cliff |
| F06 | 桃花源, round 2 | Holds the watercolour look best; jumps from the cave mouth to high up, then nearly still for about 7 s |
| F06B | 桃花源, FPV structure | Second best: boat ahead, strong dark-to-bright cave exit, slow climb |
| F02B, F02E | FPV drone structure (Chinese, English) | Moved harder but straight down the middle, ended on a frame-filling pagoda, 3D drift, rowers in modern T-shirts, lens spray as bubbles. English no better than Chinese |
| N01 to N05 | Round 3 template: famous places, 无人机 header, all levels named up front, big guide | Photoreal tourism look, modern skyline and road, opened on the final vista, big centred guide, no reveal |

## Format: vertical or horizontal

- Eigen 9:16 clips are 768×1344. Make Shorts, Reels and TikTok natively vertical and design for height and depth (L053).
- 16:9 natively only for panoramic ideas: a handscroll (手卷), a horizon reveal, a pull-back. The creative director's framing: vertical clips are 立轴 (hanging scrolls), wide ones are 手卷 (handscrolls).
- Never crop 16:9 to 9:16 (about 432×768, and the landmarks on the thirds are cut off). Letterboxing fills a third of the screen; untested for reach.
- Platform facts (Nov 2026): YouTube counts only vertical or square videos up to 3 minutes as Shorts ([YouTube Help](https://support.google.com/youtube/answer/15424877)). 小红书 made landscape the default for mid-length and long videos from May 26, 2026 ([QQ News](https://news.qq.com/rain/a/20260527A09PBV00)). TikTok's 2024 landscape push is not current policy as far as we found ([Social Media Today](https://www.socialmediatoday.com/news/tiktok-is-encouraging-some-creators-to-post-videos-in-landscape-format/705914/)).

## Open questions

- The 16:9 set (`feixing169`, W01 to W07) is not generated yet. W01 and W07 are controls for F02 v2 and N03. W03 and W04 use famous places and the 无人机 header, so rewrite them first (L047).
- N01 to N05 to be rewritten with L047 to L049.
- If a full 15 s flight breaks, the fallback is two 7 s flights joined by a hidden cut through cloud, mist or a dark arch.
- Is 炊烟 (cooking smoke) safe with the no-fire rule? Untested.
