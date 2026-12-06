# Research strategist: aspect ratio by platform, and how vertical flythroughs show scale (2026-11-23)

"Found" means a source states it. "Inference" is my reading. I could not pull real view counts for any 9:16 versus 16:9 flythrough on any platform. Platform pages blocked fetching, as in the last round. So the platform rules below are solid, and the performance claims are thin or unsourced.

## 1. What each platform wants

| Platform | Found | Status |
|---|---|---|
| **YouTube Shorts** | Only square or vertical videos up to 3 minutes count as Shorts. A 16:9 upload becomes a normal long-form video, and Google advises 16:9 to keep a video out of Shorts. [YouTube Help](https://support.google.com/youtube/answer/15424877?) | Official rule |
| **TikTok** | The platform is vertical-first. In Jan 2024 TikTok offered some creators "increased views" for 72 hours on landscape posts, under conditions. [Social Media Today](https://www.socialmediatoday.com/news/tiktok-is-encouraging-some-creators-to-post-videos-in-landscape-format/705914/) I found no 2026 policy. | Old and partial |
| **TikTok / Shorts, letterboxed 16:9** | A creator blog says letterboxed posts get lower watch time and reach. It gives no source, and its own screen numbers contradict each other. [Blitzcut](https://blitzcutai.com/blog/vertical-vs-horizontal-video) | Unverified |
| **小红书** | On May 26, 2026 it made landscape the default for mid-to-long videos and made 4K free. Mid-to-long uploads top 10M a month, and their watch time rose 43% year on year in April. [QQ News](https://news.qq.com/rain/a/20260527A09PBV00) | Found. It says nothing about short clips. |
| **Bilibili** | Its core is landscape, PC-style viewing. Its vertical Story mode grew fast in 2022: daily plays up 400%, used by 20% of daily users. [Jiemian](https://www.jiemian.com/article/8061764.html) | Data from 2022 |
| **抖音** | I found nothing on a 2026 landscape push. Over 55% of traffic for its curated 精选 videos longer than 3 minutes comes from that channel, but the source doesn't give the aspect ratio. [Huxiu](https://www.huxiu.com/article/4893102.html) | Not confirmed |

**Inference.**
- TikTok, Reels and Shorts are 9:16 platforms, and Shorts is 9:16 by rule.
- 小红书 and Bilibili now favour 16:9 for anything longer, such as a 3-minute film or a compilation of flythroughs.
- A 15 s single clip on 小红书 is probably still fine vertical, but I could not verify that.

## 2. What real drone creators do

**Found**
- DJI now builds drones that rotate the camera to shoot native vertical, because cropping 16:9 to 9:16 means "sacrificing image quality or cutting out parts of your scene." [DroneDJ](https://dronedj.com/2026/07/24/dji-drone-vertical-instagram-tiktok/)
- One creator's fix for vertical is to "fly a bit further back to fit more in the frame vertically." [DroneXL](https://dronexl.co/2024/09/03/how-to-shoot-vertical-video-with-any-drone-for-social)

**The geometry, worked out by me:**
- Cropping 16:9 to 9:16 at full height keeps about 32% of the width, so you lose about two thirds of the frame.
- Letterboxing 16:9 inside a 9:16 screen fills about 32% of the screen.

So option (c), cropping, throws away most of the landscape. Option (b), letterboxing, shows all of it but at a third of the phone screen.

## 3. How vertical shots show scale

**Found**
- A drone cinematography guide says a pedestal rise "reveals height and grandeur." [The Drone U](https://www.thedroneu.com/blog/types-of-shots-in-drone-cinematography/)
- The same guide says:
  - The pull-back reveal "reveals scale."
  - The tilt-down reveal is used for "big landscape reveals."
  - A parallax move "creates powerful depth."
  - Top-down "flattens the scene into graphic shapes and patterns."

**Inference for our clips**
- In 9:16, scale comes from depth and height, not width:
  - Climbing past something tall.
  - Diving down a cliff or waterfall.
  - A tilt-down that opens onto a valley.
  - A foreground subject (crane, pagoda eave, pine) with the land stacked behind it toward a high horizon.
- Avoid top-down. It flattens the scene and invites the tiled grid we already fought in F01.
- The 34 s 中式天庭 clip (5M overseas views) is built on stairs and towers climbing into cloud, which is a vertical composition. I could not confirm what aspect ratio it was posted in.

## 4. What this suggests for the format decision (my lane only)
- **TikTok, Shorts, Reels:** stay 9:16 native and design for it (option a). Shorts gives no choice.
- **小红书 and Bilibili:** for a 3-minute 一镜到底 film or compilation, 16:9 now matches the platform default.
- **Mixed (option d)** is the only option that serves both, but it means generating world-scale shots twice. Eigen is free, so the cost is time, not money.
- **Letterbox (option b):** I found no evidence for or against it. It would be a test, not a known win.

## Outside my lane
- Before choosing (c), check how Eigen composes at 16:9. A 16:9 frame may just give a wider version of the same flat move.
- Test one prompt at both ratios, for example F02 v2's route, since that one worked. That will answer this better than any web source.
