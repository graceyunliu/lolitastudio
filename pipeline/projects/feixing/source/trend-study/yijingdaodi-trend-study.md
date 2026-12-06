# 一镜到底 trend study: what the popular posts do, and what it means for us

Nov 23 2026. Grace shared 9 screenshots of popular 小红书 一镜到底 posts; the main chat opened seven posts in her browser (frames, on-screen prompts, comments), and the creative director, cinematographer, production designer, editor and research strategist reviewed them. Full notes: `pipeline/projects/feixing/source/trend-study/` (posts/notes.md, the contact sheets, and each seat's file).

## What the posts do

1. **Still first, then a drawn route, then image-to-video.** The most-saved posts (P03 「AI线控运镜，一镜到底」 10.1K likes, 4.1K saves; P05 「2步搞定电影级多人物FPV运镜」 6.3K likes, 2.3K saves; P06 韩熙载夜宴图) draw the camera route on a still in red or green, give the tool the still (or the still plus a marked copy) and a prompt that says "follow the line, remove the marks". Tools named in the posts: 即梦 (Seedance 2.0 首尾帧, "即梦 Video 2.5" up to 30 s), LibTV, 豆包 (Seedance).
2. **Single generations, 10 to 30 s.** Not stitched. Posts are longer only because a tutorial is wrapped around the clip (clip on top, the route still below, then the tool screens and the prompt).
3. **Timed, segmented prompts.** "0~2.5S at the woman in blue… 2.5~4.5S at the woman in pink…". A stop every 1.5 to 3.5 s; fast travel between short stops. The one steady nonstop glide (P07) drew "too fast, dizzy, a road that never ends" comments.
4. **The camera is motivated by people or a guide.** It is "drawn" to someone's action and hands off to the next (P01 burns its prompt in as captions), or follows a small creature (P02), or stops at each member of a cast (P03, P05).
5. **The look lives in the still.** Nearly everything is photoreal, CG or 国漫 3D; P06 turned the painting into live action. The closest to our look is P07 (painterly fantasy city, 豆包). No watercolour seen.
6. **Saves follow the how-to.** Comments ask for the tool and the prompt every time. Sparse "viewing spot" worlds (a railing or terrace in front, a vista beyond) get the most saves; dense markets get likes.
7. **Photoreal detail hides repetition; flat watercolour exposes it,** so our anti-tiling rules matter more for us.

## What Eigen can and can't do here

- **Can (tested):** one guided 10 to 15 s flight that rises to a wide ending, a small guide, one gap, named things passing close, the three-layer parallax truck, and holding the watercolour look (the only tool that has so far).
- **Probably can (untested):** a descend-in shape (open on the vista, fly down into a street); a relay of up to three subjects ("镜头被…吸引"); a dragonfly-scale flight; a 栖光-style view out through a moon gate; 20 to 30 s by joining two clips through a dark arch.
- **Can't:** take an image, follow a drawn route, hold a fixed cast in fixed places, timed stops, bring a specific painting to life, one take past 15 s.

## Tools (Atlas prices from Atlas's own model pages, Nov 23; Studio's settings are out of date)

| Model | Image-to-video on Atlas | Price | Notes |
|---|---|---|---|
| Wan 3.0 | 2 to 30 s, start and end frame | $0.04/s | Cheapest test of a drawn route |
| Kling 4.0 | 3 to 30 s, start, up to 8 keyframes, end | $0.11/s | Eigen makes watercolour keyframes free, Kling flies between them |
| Seedance 2.5 | 4 to 30 s, references (up to 30 images), 480p draft | $0.134/s | What 即梦 Video 2.5 runs |
| Dreamina (web) | Seedance 2.5, 首尾帧, smart edit (fix a boxed region) | 2 to 3× Atlas per second | Only for smart edit or copying a 即梦 tutorial by hand |

LibTV and 豆包: no international version found.

## Proposed direction

- **Two tracks.** Eigen (free, watercolour): 10 s fast flights, the descend-in shape, a relay, routes designed like a Chinese garden (移步换景, 障景, 框景, 借景, 曲径). Image track (paid): an Eigen watercolour frame as the still, 3 to 4 stops drawn on it, a timed prompt that says to remove the marks and keep the watercolour.
- **Concepts (creative director):** 走进画里, walking into a Chinese painting that stays a painting, guided by the white cat (start with paintings in US museums, e.g. 捣练图 at the MFA Boston, 照夜白图 at the Met; check image terms). 白猫带路, a weekly free Eigen episode ending at a place from our films. Drop the generic Tang palace city.
- **Post format (editor):** the tutorial wrapper (clip plus route still) is a post in itself; it needs 16:9 or a split layout.

## Tests, cheapest first

1. Free, Eigen: the relay; a stair descent into a night market; the moon-gate view; two 7 s clips joined through a dark arch.
2. Make one watercolour route still (9:16, a Song garden at dusk) and review it before any video.
3. Wan 3 with the route drawn on it, 10 s (about $0.40 to $0.80): does it follow the line, and does the watercolour survive?
4. Kling 4.0 keyframes between 3 or 4 Eigen watercolour stills, 15 s (about $1.65).
5. Seedance 2.5 with the clean and marked stills as references, 15 s (about $2; draft preview first).
6. Dreamina by hand only if smart edit is needed.

Check every test at the start, middle and end frames for lines, flat washes and steady paper texture. Draw the route in green or magenta (古风 scenes are full of red) and ban 写实, 电影级, 摄影, 无人机 in these prompts.
