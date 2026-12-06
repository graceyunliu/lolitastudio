# 一镜到底 posts: cinematographer's review (Nov 23)

**Sources.** I read the 7 post sheets (p01 to p07), the p05 prompt, the p04 screen and Grace's 9 screenshots (s1 to s9), plus notes.md, rs-tools.md and kb-flythrough.md.

**How to read the numbers.** Times come from the yellow stamps on the sheets. Sheets sample only 8 frames, so a stop length is approximate. Anything marked "untested" has not been run on Eigen.

## 1. Frame-level camera analysis

| Post | Aspect, length, look | Height | Speed and stops | Handoffs | Ending |
|---|---|---|---|---|---|
| **P01** 胡小绿 tavern | 16:9, 27.7 s, photoreal | Head height, stated as "约2.15米", 24mm. Dips low once, to a tray | Walking pace. A new subject about every 3.5 s, 8 beats | **People pull the camera**: each enters from a side and the camera "is drawn" (顺势转向, 甩转接住, 被…吸引). At 15.6 s and 19.0 s a dark shoulder fills the foreground and works as a wipe between groups | Slow arc and push to a ⅔ profile on the right third, 稳定落幅 |
| **P02** 喵笔三花 FPV (Seedance 2.0, text) | 16:9, 15 s each, CG | Subject scale: the camera is as small as the creature it follows | Fast, with physical verbs (过山车式滑行, 急转, 弹跳加速), a slow-motion climax, then a burst | A small guide creature throughout | A quiet close-up on one detail (a feather) |
| **P03** 大梦一场 cast tour (LibTV, drawn path) | 9:16, 12.1 s, 国漫 3D | Eye level throughout | About 3 s per character (pairs of frames 1.5 s apart show the same person). Four stops | An S-curve weave between standing characters, numbered ①–④ on the still | The last character, seated, at medium. A portrait gallery more than a flight |
| **P04** 小太阳 桃花源 (drawn path) | 16:9 in the post, near-photoreal painterly | Low, a few metres over a stone bridge | Fast: the bridge rail streaks past the lens with motion blur | The red path **zigzags** across the valley again and again, so the camera keeps changing direction | Not visible |
| **P05** AI造梦社 six-person tour (即梦, drawn path, timed) | 16:9 generated, 15 s, photoreal | Changes **in every segment**: 贴地起步 → 抬升 → 低空掠过船舷 → 高空爬升 → 穿过亭檐飞出 | 7 segments of 1.5 to 2.5 s. Each segment has a stop with an arc around that person | Left and right alternate along the drawn red arrows (a slalom) | **Exit**: up through the eave corner and out over the river, pulling wide |
| **P06** 韩熙载夜宴图 (即梦 Video 2.5, drawn path) | 15 s, photoreal from a painting | Seated eye height, rising once above the table | Glides between groups with 短暂停顿 at each | Arcs down and around the tables; each group does one small action | Arcs down and pushes in on the last standing maid, 画面静止结束 |
| **P07** 我还能吃 glowing city (豆包) | 9:16, 10.2 s, painterly 2.5D | **Starts high on the vista, descends** down long stairways to pedestrian height on the plaza | One constant glide, no stops. Foliage (3.2 s) and eaves (4.5 s) pass close. Comments call it too fast and dizzying | No guide | Still moving, at street level among small figures |
| **s2** TOMATO bamboo | 16:9, CG | Just above the ground | Very fast: heavy motion blur, bamboo trunks whipping past | No guide visible | n/a |
| **s3** 栖光 (Kling 3.0, 11.2K likes) | 16:9 | Eye level inside a hall | Probably a slow push | Frame within a frame: pillars and a moon gate opening onto a cloud sea, three small figures from behind at the rail | A symmetrical reveal |
| **s6** 见筑师 圆明园 (61.2K) | 16:9, 12:54, probably 3D, not AI | High aerial | Slow | None | n/a |
| **s9** 沐阳 history tour | Drawn path on one high oblique still | Low, then climbing | n/a | A red loop from a stone-age camp to a modern skyline | n/a |

**What the sheets show, beyond the main chat's six patterns:**
1. **Rhythm.** Every successful post changes subject, height or direction every 1.5 to 3.5 s. Our Eigen flights have three beats in 15 s, about 5 s a beat. That is a big part of why they feel slower than the trend, independent of camera speed.
2. **Stops are shot-size changes.** In P01, P03, P05 and P06 the camera arrives at a person and the frame becomes a composed medium or medium close-up for a moment, then leaves. One take contains several shots (一镜多景). Flight between stops is short.
3. **Two shapes, not one.**
   - **Rise-out**, which is ours: low and enclosed, then a gap, then rise to the vista. P05's exit through the eave is the same shape.
   - **Descend-in** (P07, P04, s9): open high on the vista, which is also the hook frame, then drop into the street and the life.

   Our L048 says don't open on the vista. That stays true for Eigen *prompt order*, but the descend-in shape deserves its own recipe.
4. **Height and direction carry the motion, not speed.** P05 changes height in every segment and P04 zigzags. Our 侧身转弯 never produced a bank on Eigen. These creators get the same feeling from a path that keeps turning, drawn on a still.
5. **Constant speed tires viewers.** P07 is the one post with a single constant glide, and it is the one with "太快, 晕了" comments. Grace asked for "fast". The trend's answer is fast travel *between* short stops.
6. **What reads in each aspect.** The 9:16 hits are people at eye level (P03) or a vertical descent down stairs (P07). The 16:9 hits are vistas through a frame (s3) and high aerials (s6). That matches our 立轴 / 手卷 rule.

## 2. How a drawn route and a timed prompt change camera craft

**Drawn path vs words.** With text alone I describe a path relative to things the model hasn't drawn yet ("向左弯", "越过屋檐"), and the model invents the geography as it goes. That's where our jumps and tiling come from. With a still plus a drawn line:
- **The world exists before the camera moves.** The model mainly moves the camera through a fixed picture, so it has less to invent. That is why P03's characters and P06's room stay put.
- **The DP's job becomes blocking on a plan.** You place the stops, the gaps and the layers on the picture, the way an operator walks a Steadicam route on a floor plan.
- **Curves come free.** An S-curve or zigzag gives constant parallax and a sense of banking that text never gave us.

**What the drawing does not carry**, so the text must:
- **Height.** A 2D line can't say 贴地 or 高空; P05 writes height into every segment.
- **Speed and pauses.** Seconds per segment set the rhythm (stop 2 to 2.5 s, travel 1 to 2 s).
- **What each subject does,** one small action per stop (P06's raised cups, P01's waving).
- **The ending type:** a stable landing (画面静止结束, 稳定落幅) or an exit to the sky (亭檐飞出).
- **Removing the marks** (成片自动抹除红线和箭头) and keeping the style.

**Limits I'd design around:**
- **The drawn path is followed only in general** ("大方向会"). Timestamps drift (rs-tools says about 0.3 s on Seedance 2.5).
- **A route can only use space the still shows.** Going behind a building or turning more than about 90° from the still's view makes the model invent the far side, and the tiling and jumps come back. It's the same as our arc rule: arcs over 90° need a reverse plate.
- **The still's camera angle decides which routes are possible:**
  - A **high oblique view (30 to 45° down)** is the canvas for flights: the route is visible in plan and in depth (P04, s9).
  - An **eye-level wide view** is the canvas for character tours (P03, P05, P06).
  - A frontal view or a close-up gives no route at all.
- **Stops put faces at medium close-up.** That's fine for the photoreal tours. For us it means costume, hair and face consistency at every stop, and a decision on whether a 古风 flythrough shows faces at all.

## 3. What Eigen can do from text alone, and what needs an image

| Camera idea | Eigen, text only | Needs image input |
|---|---|---|
| Follow a small guide from behind | **Proven** (F02 v2 swallow, F06B boat) | |
| One big gap early, named things passing close | **Proven** (F02 v2, F06B, F01 v2 cliff temple) | |
| Rise to a high, wide ending | **Proven** (F02 v2) | |
| Three-layer parallax truck | **Proven** (F05) | |
| **Descend-in** (open on the vista, crane down stairs or a waterfall into the street) | **Untested as a flight.** 降镜 worked in K08; F05b descended but lost the horizon | Better with a start frame, because the opening frame is the hook |
| **Relay of up to 3 subjects** (the camera drawn from the guide to a person to an object, as in P01) | **Untested.** Fits Eigen's three beats. Wording to test: 镜头被…吸引，转向… | Needed for more than 3 stops |
| A brief pause at a subject mid-flight | **Untested.** Eigen tends to treat 停 as the end of the clip | Easy with timed segments |
| **Creature-scale FPV** (camera as small as a dragonfly, as in P02) | **Untested.** Plausible, and small worlds have no buildings to tile | |
| S-curves and zigzags, real banking | No: 侧身转弯 and 盘旋上升 failed | Drawn path |
| 4 to 7 timed stops, a fixed cast in fixed places | No: Eigen can't count, has three beats at most, and labelled sections stay static (L035) | Drawn path plus timed segments |
| An exact first-frame composition (the hook) | No guarantee | Start frame |
| 名画复活 (fly into a specific painting) | No: painting names drift the style and invent the layout | The painting as the start frame; the style risk is in section 5 |
| Over 15 s without a hidden cut | No (15 s max) | Seedance 2.5 (30 s), Kling 4.0 first and last frame |
| 20 to 30 s from free clips | **Yes, with a planned hidden cut:** clip A ends going into darkness (an arch, a cave, P01's dark shoulder), clip B opens coming out of it | |

## 4. The flythrough recipe, rewritten

**Track E: Eigen, text only (free). The kb-flythrough recipe stays, with these changes:**
1. **Use the 10 s tier for fast flights.** Three beats in 10 s is about 3.3 s a beat, the trend's rhythm (P01 3.5 s, P03 3 s, P07 10.2 s total). Keep 15 s only when the last beat is a long rise or descent.
2. **Two shapes, chosen per idea:**
   - **Rise-out (proven):** low and enclosed, gap, close passes, rise, vista on a third.
   - **Descend-in (new, untested):** open high on the vista with the horizon in the top third. Crane down along one vertical line: a stairway, a waterfall or a street dropping away (P07's stairs are the template). Pass one named thing close on the way down and land at eye level beside one subject doing one small action.

   In the prompt, the opening vista sentence comes first and is short. The life at the bottom is named in beat 3 only.
3. **Beats are a relay** where possible: each beat names one different subject that draws the camera (the guide, a person, a thing), at most three. This tests P01's "被…吸引" wording.
4. **Ease between beats, not one speed.** Write the fast part as travel (冲, 钻过) and the arrival as a short slow-down beside the subject (在她身旁慢下来). Never a constant 10 to 15 s glide.
5. **For longer posts, chain Eigen clips through a planned dark wipe:** "最后钻进黑洞洞的门洞" / "从黑暗的门洞里冲出来". The editor cuts in the dark.
6. Everything else in kb-flythrough.md stands: no tiling words, small guide, no fire words, no famous names, 一个连续镜头, ending on a third.

**Track I: image to video (paid), the trend's method with our look:**
1. **The still is an Eigen watercolour frame** (style by picture, not by words), pulled at full resolution (768×1344) with ffmpeg from a keeper clip. Use a high oblique frame for flights (for example F06 v1's valley frames, or F01 v2 frame 4 with the pond and pagoda) and an eye-level wide frame for character tours.
2. **Draw the route** in red with arrows and numbered stops: 3 to 4 stops in 10 s, at most 6 in 15 s. Keep it inside the visible picture, with no turn of more than about 90° from the still's view. Zigzag rather than straight.
3. **Prompt structure** (from P05 and P06, with sections, which is fine on these models though not on Eigen):
   - the route line: 运镜路线：①… → ②… → ③…
   - one timed line per stop: seconds, height word, move word, the subject's one action
   - the ending type
   - 成片去除全部红线、箭头和数字
   - 保持原图的手绘水彩画风和柔和线条，不要变成写实或三维
   - 全程一镜到底，不跳切
4. **No spoken lines** (P05 has each person speak). Ambience only; the editor rebuilds the sound.

Sample (for T2, 10 s, on an F06 valley frame; untested):
> 运镜路线：①左下角溪口 → ②田埂上的农夫 → ③池塘边的茅草屋 → ④右上方远山。0~3秒：镜头贴着溪面从左下角起步，沿红线向右上方飞，桃花枝从镜头旁掠过。3~5秒：低空掠过田埂，绕到戴斗笠的农夫身旁，放慢，他抬头。5~8秒：沿红线向左转，擦过池塘水面，从茅草屋檐下穿过。8~10秒：向右上方慢慢升高，停稳在山谷上方，远山在画面上方三分之一。成片去除全部红线、箭头和数字。保持原图的手绘水彩画风和柔和线条，不要变成写实或三维。全程一镜到底，不跳切，没有人声。

## (a) What Eigen can and can't do for this trend

- **Can:** the guided rise-out flight in our watercolour look, for free. It is still the only route that reliably keeps the watercolour. Probably also descend-in, a three-subject relay and creature-scale FPV (all untested). 20 to 30 s through chained clips with dark wipes.
- **Can't:**
  - the trend's signature: a tour of a fixed place or cast along a drawn, timed route with 4 to 7 stops
  - S-curve banking
  - a guaranteed hook frame
  - flying into a specific painting
  - a single take over 15 s

## (b) Tools to test, and the cheapest test

Free first (Eigen, 10 s each):
- **E1, relay:** the F02 v2 canal with swallow, then a washerwoman at the steps, then the pagoda rise (镜头被…吸引).
- **E2, descend-in:** a stairway descent from a vista into a night market, P07's shape in watercolour.
- **E3, creature scale:** a dragonfly's-eye flight through a lotus pond.
- **E4, chained pair:** two 7 s clips joined in a dark arch.

Paid, in this order (agreeing with rs-tools):
- **T2, Wan 3 drawn path** on an Eigen watercolour still, 10 s, about $0.80. It answers both questions at once: does the route follow the line, and does the watercolour survive? Run it with the sample prompt above on a high oblique frame.
- If the watercolour survives, **T4, Seedance 2.5, 15 s** with 4 to 5 timed stops (about $4.55).
- If it doesn't, **T3, Kling 4.0 first and last frame** between two Eigen keepers (about $1.43), so the paid model only fills the motion.
- **Dreamina by hand** only for its 智能多帧 or smart edit, after T2.

## (c) Outside my lane, missed so far

- **Aspect of the still.** Image-to-video probably takes its aspect from the start image, and the drawn-path stills in P04 to P06 are 16:9. Make the still at the target aspect (our Eigen frames are already 9:16), or the "vertical" test isn't vertical. Unverified; check which parameter Atlas uses.
- **Faces.** The character tour, the most-saved format, puts faces at medium close-up at every stop. Grace and the creative director should decide whether our 古风 flythroughs show faces, and the stylist should lock hair and costume lines if they do.
- **Painting to photoreal.** P06's 韩熙载夜宴图 came out live-action. A 名画复活 idea in our look depends entirely on T2's watercolour answer. Don't plan one before that.
- **The hook frame on 小红书 is the cover.** Descend-in clips open on their best frame, rise-out clips end on it. The editor or the brand seat should choose the cover frame per clip, not default to frame 1.
- **Speed comfort.** P07's dizziness comments suggest checking a fast cut on a phone at full screen before posting.
- **Pulling stills.** Studio saves each clip's last frame, but the best canvas is often mid-clip (F06 v1 around 9 s). Studio needs a "save frame at time" option, or the main chat pulls frames by hand with ffmpeg.
