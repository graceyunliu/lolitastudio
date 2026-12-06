# 一镜到底 review: cinematographer

All reads are from the 8-frame contact sheets, about 2 s apart. Anything I call a "jump" happens between two sheet frames, so it may be a hard cut or just a very fast move. Check those spots at full frame rate before treating them as cuts.

## 1. Per clip

**F01 v1 (round 1).** Flat, for the reasons in dp-round1: a centred overhead descent that reads as a zoom into a tiled map. It is kept here only as the baseline.

**F01 v2 (round 2, H3).** A big step up.
- Worked: frames 1 and 2 have horizon, clouds and a waterfall. Frame 3 is a real close pass, with the cliff and the little temple's eave right at the lens. That is the first time Eigen has given us something passing close in this project. Frames 4 to 6 bring the horizon back with depth (the pond, the brick pagoda, then the hall on its terrace), seen at a three-quarter angle instead of overhead.
- Failed:
  - A jump between frames 3 and 4: from the cliff face to an open city, with no river carrying us between them.
  - No visible bank. The horizon never tilts, so 侧身转弯 did nothing.
  - Frames 7 and 8 push in until 含元殿 fills the width and the horizon leaves. The landing is cramped, not "lower right".
  - The city behind is still a grid of small identical roofs.
- Edit: end the clip around frame 6, while the horizon and the pond are still in shot.

**F01 v3 (pro, same prompt).**
- Worked: the best cloud descent of the three, past stacked waterfalls. Frames 7 and 8 tilt up so the mountains come back at the top, which is a good ending instinct.
- Failed:
  - The same jump between frames 3 and 4, from waterfall to plain.
  - Frame 4 is the worst tiling in the set: identical courtyard houses to the horizon.
  - The landing is centred and frontal on the hall.
  - The render is more 3D than v2.
- Verdict: pro is richer but does not move the camera any better. I'd stay on H3 for motion tests.

**F02 v1 (round 1).** Flat, a centred one-point dolly, with the canal-to-street jump. Baseline only.

**F02 v2 (round 2). The best clip so far.**
- The swallow sits in the lower third as a guide the whole way.
- Frame 2 is a real pass under the bridge arch: the arch fills the top of frame.
- Frames 3 and 4 run along the canal off-axis, with willow fronds and laundry passing close.
- Frame 5 rises past a lantern and over the eaves.
- Frames 6 to 8 are high, with the horizon in, the canal receding as a vertical line and the pagoda on the right third. Height changes, the landing is off-centre and the horizon is kept.
- Only miss: no visible bank.
- Check frames 3 and 5: there is a small black-and-white shape near the boat and the balcony that may be a stray animal.

**F02B v1 (FPV structure, Chinese).**
- Worked: strong speed cues, with the wake, drops on the lens and a big water gate in frame 2.
- Failed:
  - The vanishing point is centred in almost every frame, a straight line down the canal.
  - Frame 5 is an unreadable smear of stone, a crash or a morph.
  - Frame 7 has two men in the boat, at near-frontal angles. The rice boat with oars implied rowers, and the prompt never said "no people".
  - Frame 8 ends on the pagoda filling the frame, with no sky or ground. That has no scale.
  - The "spiral up the pagoda" never happened.
  - The drops read as floating bubbles, not spray.

**F02B v2 (same prompt).**
- Cleaner: through the gate, then behind the boat with its oar wake, under the bridge. Frame 7 is a good reveal: the pagoda with the town and horizon around it.
- Then frame 8 pushes into a centred close-up of the pagoda's top. Centred and straight all the way, no spiral, bubble drops again.

**F02E v1 (English).**
- It started high and then dropped to the canal, the opposite of the prompt.
- Best close passes of the B group: blue cloth and laundry poles right at the lens in frames 2 to 4.
- Ends the same as B: a centred, frontal climb up the pagoda that fills the frame.
- English did not move the camera better. It changed the order, not the quality, and looks a little more CG.

**F05 v1 (pro, sideways handscroll).**
- The layered parallax worked exactly as written. Near pines and bamboo sweep past, the village slides, the far peaks and the sun stay put. Frame 3 is a real pass through the waterfall. It ends on the bridge pavilion with sails.
- The style went to 工笔 mineral painting (the 千里江山图 name pulled it there). It is beautiful but not the house watercolour; that is the stylist's call.
- It is busy with small people, which the prompt allowed.

**F05b v1 (vertical hanging-scroll dive).**
- Worked: a real descent with pines passing close.
- Failed:
  - The horizon goes at frame 2 and never comes back, so the back half is a wall of cliff.
  - The waterfall stays dead centre.
  - Frames 5 to 8 repeat the same tier: a cascade and a village, stamped down the cliff like vertical tiling.
  - The ending is sails in front of a wall: no depth, little scale.
- F05 beats it clearly.

**F06 v1 (桃花源, team structure).**
- Worked: blossom branches pass close in frames 1 and 2, the cave mouth is framed ahead in frame 3, and frame 4 looks out from the cave rim.
- Failed:
  - Frame 4 to 5 jumps from water level at the cave mouth straight to a high aerial view. The rise we asked for happened in one jump.
  - Frames 5 to 8 are almost static for about 7 s. 冲出洞口后放慢 plus 减速停稳 handed half the clip to the slow part.
  - The "dark cave" is only a rim at the top of one frame.
- Good: a high horizon over the fields, which is the right way to show land in 9:16.

**F06B v1 (桃花源, FPV structure).**
- Strong. A drifting boat is the guide in frames 1 to 3, with blossoms passing close. The cave rim passes overhead in frame 4, and frame 5 is inside the tunnel looking at the bright exit with petals: the best frame-within-frame we have.
- Then a gradual climb from the exit (frames 6 to 8): low over the stream, then over a farmhouse, then high with the horizon and fields.
- It ends still moving but open and wide. No people.
- Only weakness: centred framing for the first half.

## 2. A vs B: which structure wins

- **F02:** A (v2) wins. **F06:** B wins. So neither template wins on its own. The four things the winners share:
  1. **A moving guide subject in frame**: the swallow (F02 v2), the boat (F06B). Every clip without one went straight down the middle. F02B had a boat too, but the camera hit it and then the rowers took over.
  2. **One big gap, passed early or in the middle**: the bridge arch, the tunnel. F02B and F02E passed through gaps as well, so gaps alone are not enough.
  3. **A gradual rise in the last third**: "拉起, 越过屋檐" in F02 v2, "一路拉高" in F06B. In F06 A the rise collapsed into one jump and was followed by a long static hold.
  4. **A landing that is high and far, with the horizon in frame**. Every clip whose last verb was "飞向 / 冲向 / 盘旋 X" (F01 v2/v3, F02B, F02E) ended on X filling the frame, centred. Scale dies there.
- **What B adds:** more speed cues (wake, close blossoms, petals on the lens) and better continuity, because one chain of verbs describes one physical path.
- **What A adds:** off-centre, high, horizon-in landings, and fewer people.
- **Next template: a hybrid.**
  - From B: the opening shot-type line and the single chain of verbs with a place for each.
  - Then: a moving guide subject named as the thing we chase.
  - From A: one ending sentence with height, horizon and landmark on a third, and no 停稳 hold of more than about 1 s. Never end on "冲向 X".

## 3. The vertical question, in camera terms

**What 9:16 does to a flight.**
- A forward flight works in any aspect: the world comes at you from the centre, so it shows depth and height well.
- Breadth is what 9:16 loses: the far shore, both sides of a valley, a city wall running off to the sides.
- So in 9:16, scale has to come from depth and height instead: a horizon in frame, a long leading line running away from us (a canal, a road, a river), and a tall object for size reference.

**Which clips feel wide and which feel cramped.**

| Wide (scale reads) | Cramped |
|---|---|
| F02 v2 frames 6–8: high, horizon, canal running into the distance, pagoda on a third | F01 v2/v3 endings: the hall fills the width |
| F05: near, middle, far and sky stacked bottom to top, like a 立轴 | F02B/F02E endings: the pagoda fills the frame |
| F06 frames 5–8 and F06B frames 7–8: high horizon, fields receding | F05b: no horizon after frame 2, a wall of cliff |
| F01 v2 frames 1 and 4, F01 v3 frame 1: horizon and depth | F02B v1 frame 5: crash smear |

**So the cramped feeling is mostly the landing, not the format.** Every clip loses scale where the camera gets too close to the final landmark or loses the horizon. That can be fixed inside 9:16.

**What 16:9 costs (geometry):**
- **Cropping 9:16 out of 16:9** at full height keeps 81/256 = **32% of the frame width**. The thirds where we put landmarks and banks are the parts that get cut, and the move is no longer framed by design.
- **Resolution:** if Eigen's 768p means a 768 px short side, a 16:9 clip is 1365×768, and the 9:16 crop is only **432×768**. That is too soft to post. Please confirm what 768p means in Studio before deciding; this is my assumption.
- **Letterboxing** 16:9 inside a vertical screen keeps the whole world, but it fills only **32% of the screen**. It works for 小红书 and Bilibili audiences who turn the phone or watch in the feed. On TikTok it reads small next to native vertical.

**My recommendation, on the camera side: (a) with a little of (d).**
- **Stay 9:16 native for the flythroughs.** The motion we've learned to get out of Eigen is forward motion, a guide subject and a rise to a high horizon, and that fits vertical. Fix the scale problem with landing rules:
  - Land high and far, with the horizon in the top third.
  - The landmark takes up less than a third of the frame width.
  - A leading line runs from the bottom of frame to the landmark.
  - Use vertical subjects (pagodas, waterfalls, cliffs) at the end, never at the start of a dive with no horizon.
- **For the one or two truly panoramic ideas** (the F05 handscroll, a city wall or river bend), test a native 16:9 version for 小红书, Bilibili and YouTube, and post it letterboxed with a title band where a vertical frame is required.
- **Never crop 16:9 to 9:16.** If both aspects are needed, generate each one natively with its own framing words.

## 4. Wording to keep, test again or drop

**Keep (seen working):**
- 背后跟拍 + a moving guide (燕子, a boat)
- 钻过 / 钻进 + a named, large gap (桥洞, 山洞)
- 擦着镜头 / 从镜头旁飞快掠过 with a named object (晾着的布, 柳条, 桃花枝, 崖边小寺的屋檐)
- 拉起, 越过屋檐 and 一路拉高
- 画面右边三分之一 at a high landing
- The three-layer parallax sentence (近处飞快, 中间慢慢, 远山几乎不动)
- 穿过水雾

**Test again:**
- 俯冲 / 一头扎进云洞: the descent happened, but the cloud hole never read.
- 先慢后快: can't confirm from sheets.
- 广角镜头: harmless, unclear effect.

**Fix:**
- 侧身转弯 produced no bank in any clip. Either drop it, or test once with "画面随着转弯微微倾斜".
- Put any slow-down only in the last beat and name it as short ("最后一两秒慢下来"). F06 shows the model stretches 放慢 over half the clip.

**Drop:**
- 水花溅在镜头上 / 云雾打在镜头上: they render as floating bubbles.
- 绕着…盘旋上升: no spiral in any clip, only a centred push-in.
- Ending on 冲向 / 飞向 X: it gives a frame-filling close-up.

**Add:**
- **A wipe object between zones** (cloud bank, mist, an arch, a tunnel). Every place change that went through one read as continuous (F05 mist, F06B tunnel). Every one without one jumped (F01 mountain to city, F06 cave to aerial).
- **"画面里没有人" in any prompt that has boats or oars.**

## 5. Flags outside my lane

- **Style:** the 千里江山图 name pulled F05 and F05b to 工笔 mineral painting. The FPV/drone wording, plus pro, pulled F01 v3, F02B and F02E toward a 3D render. That's for the stylist and creative director to choose between.
- **Stray figures:**
  - Two men in F02B v1 (rowers implied by the rice boat and the oar sounds).
  - A possible black-and-white animal in F02 v2 frames 3 and 5: check at full resolution before posting.
- **Vertical tiling in F05b** (the same cascade and village repeated down the cliff) is a production-design issue, the vertical cousin of the city grid in F01.
- **Pro vs H3:** in this sample pro adds detail and tiling, not better camera motion. Worth noting for cost.
- **Format:** the 768p resolution meaning, and which platforms are the real targets, decide part of the format question. I've assumed a 768 px short side.
