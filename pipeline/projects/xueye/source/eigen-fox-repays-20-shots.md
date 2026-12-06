# 雪夜报恩: a 20-shot film for Eigen (The Fox Repays)

Made 2026-11-22. One film of 20 shots joined with hard cuts, about 3 minutes 25 seconds before trimming, in the hand-painted watercolor look of 白狐与他. No dialogue, no voices; sound effects in the prompts, music added in the edit. Planned by the Hangzhou team: the team chose this film as one of the top three, the stylist picked the styling from the 古装 knowledge base, and the creative director planned the story, camera and cuts. The editor has planned every join (see Edit plan) and the shots were revised until every join works. Nothing has been run yet.

## The story

- **起 Opening (1 to 5):** years ago, on an autumn evening, he frees a fox cub caught in a vine and binds its leg with a strip of pale gauze; the cub limps into the forest.
- **承 Journey (6 to 10):** years later, on a snowy night, he carries herbs home; the wind blows out his lantern and he is lost in the dark pines. A pair of amber eyes appears.
- **转 Turn (11 to 15):** the white fox leads him through the valley to a ridge above a lit paper window.
- **合 Return (16 to 20):** he reaches the hut; the fox slips back into the pines; the lantern is lit again; next morning the old strip of gauze and a branch of red berries lie on the step.

## Styling

The 白狐与他 world (a prequel): the man's fixed line plus a 鸦青 hooded cloak and a woven bamboo hat in winter; a wind lantern, a gourd, a bamboo back basket and a bundle of herbs; 鸦青 night and warm 栀子黄 lamplight; snow kept in the distance. The cub and the grown fox are both pure white.

## How the shots hold together

- **Direction:** all travel is right to left (toward home). The wind blows left to right, into his face, the same wind as in 白狐与他.
- **Positions:** the fox is always ahead of him on the left and looks back to the right.
- **The white fox** appears only against black pines, black rock and warm windows; snow stays in the distance.
- **Recurring props:** the pale gauze (on the cub's leg in 3 and 4, returned faded in 20) and the lantern (lit in 4 and 5, still lit in 7, blown out in 8, lit again indoors in 19).
- **Peak move:** shot 13, an aerial shot of the fox leading him through the valley.
- **Motion endings:** shots 7 and 13 end while they are still walking; both prompts say they never stop and never leave the frame.

## Rules every prompt follows
- At most three actions per shot, in order, then a held ending: the action is finished, everyone is still, the camera has stopped, and only wind, light, rain or snow moves.
- Neighbouring shots differ in shot size by two steps or in camera move.
- The character lines are pasted identically into every prompt that uses them.
- eigen_h3, 9:16, random seed, expansion off.

## Risks

- **Shot 2:** untying the vine would need his hands, so the shot ends as he leans in and shot 3 opens with the leg already bound.
- **Shot 13:** two small moving subjects from the air. Fallback: a fixed wide shot with both already on the path, walking slowly.
- **Shot 19:** if the fox's shadow on the paper window breaks, keep only the lamp.


## Edit plan

The Hangzhou team's editor planned every join in two rounds. In round 1, some joins didn't cut cleanly: the team rewrote those shots, and these prompts are the rewritten ones. In round 2 every join passed. Shots that changed: 08, 09, 15, 17 and 20.

**Approach**
- **Transitions:** a journey, carried almost entirely by hard cuts and eyelines. Two dissolves only: 05→06 for "years later" (2 s) and 19→20 for night to morning.
- **Sound:** one continuous wind-and-snow bed runs from 06 to 15.
- **Music:** warm through 起. When the lantern goes out in 08 the music drops away and only the wind is left. It comes back softly when the fox's eyes appear in 10, lifts through the 转, peaks on the aerial in 13, and settles from 16.

**Defaults (the table lists only what differs):**
- **In-point:** start every clip at 1.0 s to skip the settling first second. The exception is shot 1, which starts at 0 under the fade-in.
- **Out-point, hard cut:** keep 1 to 1.5 s of the held still, so cut at the clip length minus 0.5 s.
- **Out-point, dissolve:** keep the clip to its end, so the held still feeds the dissolve.
- **Notation:** "A 1–9.5" means keep the outgoing clip from 1 s to 9.5 s.
- **Assumption:** these points assume each clip finishes its actions on time and holds still for the last 2 s. That hold is untested, so generate one held-ending shot first and adjust the points to the real clips.

| Join | Keep (out / in) | Technique | Why it works |
|---|---|---|---|
| Opening | 1 s of black, then V01 from 0 s | Pine wind comes in first; 1.5 s fade in |  |
| 01→02 | A 0–11.5 | Hard cut; the crows trail into 02 | The push-in on the pine, then the roots |
| 02→03 | A 1–9.5 | Hard cut that skips the untying | The cub's cry stops and the leg is already bound; no hands on screen |
| 03→04 | A 1–6.5 (the cub looks right) | Hard cut | Eyeline to him, on the right |
| 04→05 | A 1–11.5 | Hard cut, full shot to extreme close-up | The same lantern |
| 05→06 | A 1–7 | Cross dissolve 2.0 s; wind and snow lead by 1.5 s; reposition V06 so its point of light sits where the flame was | The flame becomes a distant light: years later |
| 06→07 | A 1–11.5; B in at 1.5 s | Hard cut on a gust | Both shots travel right to left; he is already mid-stride |
| 07→08 | A 1–9.5, cut mid-stride; B in at 0.5 s | Hard cut on movement; footsteps stop at the cut | He walks in 07 and has just stopped in 08 with the lantern still swinging, so the stop happens across the cut |
| 08→09 | A 1–6.5, keyframe the last 0.5 s darker | Hard cut out of the dark | The lantern dies, then we see him lost |
| 09→10 | A 1–11.5 | Hard cut to his point of view; the wind trails into 10 and fades | He ends looking ahead left; the POV is ahead left |
| 10→11 | A 1–9.5 | Hard cut in on the same axis, same rock; the wind eases |  |
| 11→12 | A 1–9.5 (the fox looks back right) | Hard cut, reverse shot | The fox looks right, he looks left: eyelines meet |
| 12→13 | A 1–6.5 | Hard cut; the music lifts | Close shot to aerial |
| 13→14 | A 1–14, cut while moving; B in at 0.5 s | Hard cut on the sound of the boot in the snow | The walking carries from the air to the ground |
| 14→15 | A 1–6.5 (the boot has stopped) | Hard cut | Both are already standing when 15 opens, so nothing repeats |
| 15→16 | A 1–11.5 | Hard cut | Eyeline to the hut below; the figure arrives from the right |
| 16→17 | A 1–9.5 | Hard cut, wide to medium |  |
| 17→18 | A 1–9.5 | Hard cut, reverse shot | He looks left at the forest; the fox looks right at the window |
| 18→19 | A 1–9.5 (the empty rock) | Hard cut indoors; the wind trails 1 s into the crackle of the fire | The fox's shadow on the window says it hasn't gone far (if it breaks, keep only the lamp) |
| 19→20 | A 1–10 | Cross dissolve 1.5 s; birdsong leads by 1 s | The lamp close-up becomes the gauze close-up: the two keepsakes of the film |
| Ending | V20's held still | Fade out 2 s | Keep the gauze in the lower part of the last frame |

**Runtime after trims:** about 2:55 (174.5 s). To pass 3 minutes, lengthen the opening black to 2 s and hold the last frame for 3 to 4 s. Don't lengthen any shot.

## Assembly in 剪映 (CapCut), step by step
1. **Project:** new 9:16 project at 1080×1920 and 24 fps, matching the Eigen clips so nothing stutters.
2. **Rough assembly:** put the 20 clips on the main track in order and watch it once. Regenerate any broken clip before trimming.
3. **Trims:** split and delete to the in and out points in the table.
4. **Detach audio:** detach every clip's audio onto its own track, so sound can lead or trail a cut (J-cuts and L-cuts).
5. **Transitions:** add only the dissolves and fades listed, at the listed lengths. Everything else is a hard cut.
6. **Ambience bed:** for each section, loop the cleanest rain, wind or snow bed under the whole section and lower each clip's own ambience under it. Raise the key sounds on their own: the bell, the door, the lantern going out.
7. **Music:** mark the beats. Nudge hard-cut out-points by up to 0.3 s so cuts land on a beat. Line up the lift and the release with the shots named above, and duck the music under key sounds.
8. **Colour:** see the colour notes below.
9. **Check and export:** watch the whole film on a phone at full screen, once with sound and once without, and keep clear of the platform's on-screen buttons. Then export at a high bitrate.

## Making 20 clips look like one film
- **Grade by light group:** sort the clips into day, dusk, night and snowy morning. In each group, pick the best clip as the reference and match the rest of the group to its white balance, temperature, saturation and brightness. Don't flatten the groups into each other; the seasonal shifts are on purpose.
- **White is the reference:** the white cat and the white fox are the white-balance standard. If the white matches from clip to clip, the whole film matches.
- **One texture over everything:** a rice-paper texture layer over the whole film, set to multiply or soft light at 10 to 20% opacity, plus very light grain. This is the strongest way to hide drift in line and texture between clips. Also pull saturation down 5 to 10%, and don't use film-look filters.
- **Line up matched props:** where a cut matches on a prop (the window lattice, the lantern, the tea cup), scale clip B by 102 to 108% and reposition it so the prop sits in the same place on both sides of the cut.

## Shots

| # | Part | Shot | Shot size and camera | Length | Join to the next shot (final) |
|---|---|---|---|---|---|
| 01 | 起 | 秋暮山路 | 远景 · 推 | 12 s | Hard cut; the crows trail into 02 |
| 02 | 起 | 松根下的幼狐 | 中景 · 固定 | 10 s | Hard cut that skips the untying |
| 03 | 起 | 腿上的薄纱 | 特写 · 推 | 7 s | Hard cut |
| 04 | 起 | 放归山林 | 全景 · 拉 | 12 s | Hard cut, full shot to extreme close-up |
| 05 | 起 | 风灯 | 特写 · 固定 | 7 s | Cross dissolve 2.0 s; wind and snow lead by 1.5 s; reposition V06 so its point of light sits where the flame was |
| 06 | 承 | 多年后的雪夜 | 远景 · 固定 | 12 s | Hard cut on a gust |
| 07 | 承 | 顶风前行 | 中景 · 跟拍 | 10 s | Hard cut on movement; footsteps stop at the cut |
| 08 | 承 | 灯灭 | 近景 · 固定 | 7 s | Hard cut out of the dark |
| 09 | 承 | 迷路 | 全景 · 拉 | 12 s | Hard cut to his point of view; the wind trails into 10 and fades |
| 10 | 承 | 黑林里的眼睛 | 远景 · 主观推 | 10 s | Hard cut in on the same axis, same rock; the wind eases |
| 11 | 转 | 回头的白狐 | 中景 · 固定 | 10 s | Hard cut, reverse shot |
| 12 | 转 | 抬头 | 近景 · 推 | 7 s | Hard cut; the music lifts |
| 13 | 转 | 领路穿谷 | 远景 · 航拍 ★ | 15 s | Hard cut on the sound of the boot in the snow |
| 14 | 转 | 爪印 | 特写 · 固定 | 7 s | Hard cut |
| 15 | 转 | 坡顶望屋 | 全景 · 拉 | 12 s | Hard cut |
| 16 | 合 | 山脚小屋 | 远景 · 固定 | 10 s | Hard cut, wide to medium |
| 17 | 合 | 门口回望 | 中景 · 推 | 10 s | Hard cut, reverse shot |
| 18 | 合 | 隐入松影 | 近景 · 固定 | 10 s | Hard cut indoors; the wind trails 1 s into the crackle of the fire |
| 19 | 合 | 灯重新点亮 | 特写 · 推 | 10 s | Cross dissolve 1.5 s; birdsong leads by 1 s |
| 20 | 合 | 石阶上的旧纱 | 特写到中景 · 拉 | 15 s | Fade out 2 s |

Total 205 seconds of clips; about 3 minutes after trims.

---

## 01 · 秋暮山路 · 12 s
起 Opening · 远景 · 推

```
手绘 2D 动画，柔和水彩质感，温柔线条，琥珀色秋暮映深绿松色。深秋黄昏，层层叠叠的山林和老松，远山顶上有一线初雪，一条山路蜿蜒在林间，山路上一个小小的人影背着竹编背篓，从画面右边向左边走。先是夕阳的光铺满山林，接着一群归鸦从左向右飞过天空，最后那个小小的人影在一棵老松下停住。远景，镜头缓慢向前推近，停稳在老松，一个连续镜头。松枝在风里轻轻摇。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有松枝还在轻轻动。声音：风过松林，远处的鸦鸣。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 02 · 松根下的幼狐 · 10 s
起 Opening · 中景 · 固定

```
手绘 2D 动画，柔和水彩质感，温柔线条，琥珀色暮光映深褐树根。老松粗大的深褐色树根下，枯草和落叶间缠着一团藤蔓，旁边的地上放着一盏亮着的风灯。一位高个子的年轻男子，头顶挽着小发髻，插一支金簪，长长的黑发披在背后，穿米白色层叠的宽袖长袍，外罩一层薄纱，系浅绿色腰带，肩后垂着两条长长的薄纱飘带，脚穿白色软靴。一只小小的白狐幼崽，通身雪白，毛又厚又蓬松，琥珀色的眼睛。小狐缩在树根间，后腿被藤蔓缠住。男子背对镜头蹲在画面右侧。先是小狐缩紧了身体，接着男子把竹编背篓放在地上，最后他慢慢俯下身，靠近小狐。中景，镜头固定不动，一个连续镜头。风灯的暖光照在小狐的白毛上。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有灯光还在轻轻动。声音：落叶轻响，小狐细细的叫声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 03 · 腿上的薄纱 · 7 s
起 Opening · 特写 · 推

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖黄灯光映深褐树根。深色的树根前，藤蔓已经解开，散落在地上。一只小小的白狐幼崽，通身雪白，毛又厚又蓬松，琥珀色的眼睛。小狐的一条后腿上缠着一截米白色的薄纱。先是它低头舔了舔腿上的薄纱，接着抬起头，最后望向画面右边。特写，镜头缓慢向前推近，停稳在小狐的脸，一个连续镜头。灯光在它琥珀色的眼睛里闪着。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有灯光还在轻轻动。声音：风声，落叶。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 04 · 放归山林 · 12 s
起 Opening · 全景 · 拉

```
手绘 2D 动画，柔和水彩质感，温柔线条，琥珀色暮光映深绿松林。松林边缘，深色的树干一根根立着，地上放着一盏亮着的风灯。一位高个子的年轻男子，头顶挽着小发髻，插一支金簪，长长的黑发披在背后，穿米白色层叠的宽袖长袍，外罩一层薄纱，系浅绿色腰带，肩后垂着两条长长的薄纱飘带，脚穿白色软靴。一只小小的白狐幼崽，通身雪白，毛又厚又蓬松，琥珀色的眼睛。男子背对镜头站在画面右侧，小狐在画面左侧，腿上缠着米白色的薄纱。先是小狐一瘸一拐地向左走去，接着停下来回头望了他一眼，最后走进左边深色的树影里，看不见了，林边只剩风灯亮着。镜头从中景缓慢向后拉远，停稳在全景，一个连续镜头。暮色一点点变暗。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有灯光还在轻轻动。声音：爪子踩过落叶，风声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 05 · 风灯 · 7 s
起 Opening · 特写 · 固定

```
手绘 2D 动画，柔和水彩质感，温柔线条，栀子黄火光映深色暮色。地上一盏旧风灯，灯罩里一团栀子黄的火苗，背后是深色的树影。先是火苗被风吹得向右一偏，接着一片雪花落在灯罩上慢慢化开，最后火苗重新稳住。特写，镜头固定不动，一个连续镜头。灯罩上的水珠闪着光。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有火苗还在轻轻动。声音：风声，火苗轻响。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 06 · 多年后的雪夜 · 12 s
承 Journey · 远景 · 固定

```
手绘 2D 动画，柔和水彩质感，温柔线条，鸦青雪夜映一点暖黄灯光。多年后的一个雪夜，鸦青色的天空下，远山都盖着雪，一条山路在黑色的松林间盘旋。山路上只有一点暖黄的灯光，是一个提着风灯的小小人影，正从画面右边向左边走。先是大雪从左向右斜斜地飘，接着那点灯光沿着山路慢慢向左移动，最后停在山路的拐弯处。远景，镜头固定不动，一个连续镜头。雪落在黑松上，松枝微微下垂。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有雪还在轻轻动。声音：呼啸的风雪声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 07 · 顶风前行 · 10 s
承 Journey · 中景 · 跟拍

```
手绘 2D 动画，柔和水彩质感，温柔线条，鸦青雪夜映暖黄灯光。黑松林间的山路，地上积着薄雪，两旁是深色的松树干。一位高个子的年轻男子，头顶挽着小发髻，插一支金簪，长长的黑发披在背后，穿米白色层叠的宽袖长袍，外罩一层薄纱，系浅绿色腰带，肩后垂着两条长长的薄纱飘带，脚穿白色软靴。外披一件鸦青色带兜帽的斗篷，戴一顶竹编斗笠。他背对镜头，一手提着风灯，竹编背篓里装着一捆草药，腰间挂着一只葫芦。先是他低着头顶风向画面左边走，接着斗篷被风吹得向右扬起，最后他抬手压住斗笠，继续向左走，直到结束都没有停步，也没有走出画面。中景，镜头在他的侧后方，跟着他向左匀速平稳地移动，一个连续镜头。雪从左向右扑在斗篷上。声音：踩雪的脚步声，呼啸的风。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 08 · 灯灭 · 7 s
承 Journey · 近景 · 固定

```
手绘 2D 动画，柔和水彩质感，温柔线条，栀子黄火光映黑松。他刚刚停下脚步，一盏风灯提在他垂下的手里，还在前后晃荡，宽大的斗篷袖子遮住了手，画面里只看到风灯和一截鸦青色的斗篷下摆，背后是黑松和飞雪。先是一阵猛风扑来，风灯猛地一晃，接着火苗被吹得贴向右边，最后火苗熄灭了，只剩一缕白烟。近景，镜头固定不动，一个连续镜头。火灭之后画面暗成一片鸦青。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有白烟和雪还在轻轻动。声音：一阵猛烈的风，火苗熄灭的轻响。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 09 · 迷路 · 12 s
承 Journey · 全景 · 拉

```
手绘 2D 动画，柔和水彩质感，温柔线条，一片鸦青的雪夜。漆黑的松林里，四周只剩鸦青色的夜和飞雪，看不见路。一位高个子的年轻男子，头顶挽着小发髻，插一支金簪，长长的黑发披在背后，穿米白色层叠的宽袖长袍，外罩一层薄纱，系浅绿色腰带，肩后垂着两条长长的薄纱飘带，脚穿白色软靴。外披一件鸦青色带兜帽的斗篷，戴一顶竹编斗笠。他背对镜头站在画面中央，手里提着熄灭的风灯。先是他向右看，接着向左看，最后停在原地，望着画面左前方的黑松林。镜头从他背后的中景缓慢向后拉远，他在画面里显得很小，最后停稳，一个连续镜头。风雪从左向右扑过他的身体，斗篷和斗笠上积着雪。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有风雪还在轻轻动。声音：呼啸的风雪，松枝断裂的一声轻响。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 10 · 黑林里的眼睛 · 10 s
承 Journey · 远景 · 主观推

```
手绘 2D 动画，柔和水彩质感，温柔线条，鸦青雪夜里一对琥珀色的光。他的视角：左前方黑色的松林深处，树影重重，有一块黑色的大岩石。一只优雅的白狐，通身雪白，毛又厚又蓬松，琥珀色的眼睛，身后一大簇蓬松的白尾巴像羽扇一样展开。先是风雪稍稍停歇，接着树影深处亮起一对琥珀色的光，最后白狐从黑影里走出来，站上那块黑岩。以他的视角，镜头缓慢向前推进，停稳，一个连续镜头。白狐身后是黑松，画面里只有它是亮的。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有雪还在轻轻动。声音：风声变小，一声轻轻的爪子落地声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 11 · 回头的白狐 · 10 s
转 Turn · 中景 · 固定

```
手绘 2D 动画，柔和水彩质感，温柔线条，鸦青夜色映雪白狐影。黑岩上，身后是一片黑色的松林。一只优雅的白狐，通身雪白，毛又厚又蓬松，琥珀色的眼睛，身后一大簇蓬松的白尾巴像羽扇一样展开。白狐侧身站在黑岩上，头朝画面左边。先是它朝画面右边竖起耳朵，接着大尾巴轻轻一摆，最后向左走了几步，停下来回头望向右边。中景，镜头固定不动，一个连续镜头。细雪落在它的毛上。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有雪还在轻轻动。声音：风声，爪子踩雪的轻响。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 12 · 抬头 · 7 s
转 Turn · 近景 · 推

```
手绘 2D 动画，柔和水彩质感，温柔线条，鸦青夜色映斗笠上的白雪。黑松林里飞着细雪。一位高个子的年轻男子，头顶挽着小发髻，插一支金簪，长长的黑发披在背后，穿米白色层叠的宽袖长袍，外罩一层薄纱，系浅绿色腰带，肩后垂着两条长长的薄纱飘带，脚穿白色软靴。外披一件鸦青色带兜帽的斗篷，戴一顶竹编斗笠。他侧身站着，斗笠的檐遮住了脸。先是他抬起头，接着向左迈出一步，最后停住，望着左前方。近景，镜头缓慢向前推近，停稳，一个连续镜头。斗笠边缘挂着冰凌，雪落在肩上。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有雪还在轻轻动。声音：风声，踩雪的一步。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 13 · 领路穿谷 · 15 s
转 Turn · 远景 · 航拍 ★

```
手绘 2D 动画，柔和水彩质感，温柔线条，鸦青雪夜映一白一黑两个小点。从高空俯看雪夜的山谷，黑色的松林之间有一条细细的小路。小路上一个白色的小点在左前方，一个深色的小身影跟在后面，两个从画面右边向左边穿过山谷。先是白点向左走，接着深色的身影跟上，最后两个保持同样的距离一直向左走，直到结束都没有停下，也没有走出画面。远景，镜头在山谷上方的高空，跟着他们向左缓慢平稳地飞行，一个连续镜头。雪从左向右斜飘，松林在下方缓缓移动。声音：高处的风声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 14 · 爪印 · 7 s
转 Turn · 特写 · 固定

```
手绘 2D 动画，柔和水彩质感，温柔线条，冷蓝雪光映深色冻土。深色的冻土和石块上覆着一层薄雪。先是一串小小的爪印向左延伸，接着一只白色的软靴踩在爪印旁边，最后靴子停住。特写，镜头固定不动，一个连续镜头。细雪落进爪印里。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有细雪还在轻轻动。声音：踩雪的一声轻响。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 15 · 坡顶望屋 · 12 s
转 Turn · 全景 · 拉

```
手绘 2D 动画，柔和水彩质感，温柔线条，鸦青雪夜映山下一点暖黄。坡顶一块黑色的大岩石，身后是黑松，山下远处有一扇亮着的纸窗。一位高个子的年轻男子，头顶挽着小发髻，插一支金簪，长长的黑发披在背后，穿米白色层叠的宽袖长袍，外罩一层薄纱，系浅绿色腰带，肩后垂着两条长长的薄纱飘带，脚穿白色软靴。外披一件鸦青色带兜帽的斗篷，戴一顶竹编斗笠。一只优雅的白狐，通身雪白，毛又厚又蓬松，琥珀色的眼睛，身后一大簇蓬松的白尾巴像羽扇一样展开。白狐已经站在画面左边，他已经站在白狐的右后方，两个都背对镜头。先是两个一起望着山下那扇亮着的纸窗，接着雪慢慢小了，最后他的斗篷被风轻轻吹向右边。镜头从他们背后的中景缓慢向后拉远，最后停稳在全景，一个连续镜头。雪小了，风也轻了。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有细雪还在轻轻动。声音：风声渐弱。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 16 · 山脚小屋 · 10 s
合 Return · 远景 · 固定

```
手绘 2D 动画，柔和水彩质感，温柔线条，栀子黄窗光映鸦青雪夜。山脚下一座小木屋，纸窗透出栀子黄的光，屋檐下挂着冰凌，四周是黑色的松树。先是窗里的光微微跳动，接着屋顶的烟囱冒出一缕白烟，最后一个深色的身影从画面右边走到门前。远景，镜头固定不动，一个连续镜头。细雪落在屋顶上。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有炊烟还在轻轻动。声音：风声变轻，远处松枝上的雪落下。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 17 · 门口回望 · 10 s
合 Return · 中景 · 推

```
手绘 2D 动画，柔和水彩质感，温柔线条，栀子黄门光映鸦青雪夜。小木屋的门开着，暖黄的光洒在门前深色的石阶上。一位高个子的年轻男子，头顶挽着小发髻，插一支金簪，长长的黑发披在背后，穿米白色层叠的宽袖长袍，外罩一层薄纱，系浅绿色腰带，肩后垂着两条长长的薄纱飘带，脚穿白色软靴。外披一件鸦青色带兜帽的斗篷，戴一顶竹编斗笠。他背对镜头站在门口的光里。先是他把背上的竹编背篓放在石阶上，接着侧过头，望向画面左边的松林，最后停住不动。中景，镜头缓慢向前推近，停稳在他的背影，一个连续镜头。斗篷上的雪在暖光里闪着光。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有暖光和细雪还在轻轻动。声音：门轴轻响，屋里炭火的噼啪声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 18 · 隐入松影 · 10 s
合 Return · 近景 · 固定

```
手绘 2D 动画，柔和水彩质感，温柔线条，鸦青夜色映远处暖窗。林边一块黑色的岩石，身后是黑松。一只优雅的白狐，通身雪白，毛又厚又蓬松，琥珀色的眼睛，身后一大簇蓬松的白尾巴像羽扇一样展开。白狐蹲坐在黑岩上，望向画面右边的暖窗。先是它眨了眨眼，接着把尾巴绕到身前，最后转身走进身后的松影里，看不见了，只剩黑岩。近景，镜头固定不动，一个连续镜头。暖窗的光在它的眼睛里闪了一下。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有细雪还在轻轻动。声音：风声，爪子踩雪的轻响。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 19 · 灯重新点亮 · 10 s
合 Return · 特写 · 推

```
手绘 2D 动画，柔和水彩质感，温柔线条，栀子黄灯光映纸窗。小屋里，纸窗下的木案上，那盏风灯重新点亮了，旁边放着一捆草药和一只葫芦。先是灯里的火苗稳稳地亮着，接着纸窗外映出一个毛茸茸的狐狸影子，从右向左缓缓走过，最后窗纸上只剩淡淡的雪光。特写，镜头缓慢向前推近，停稳，一个连续镜头。窗纸上有细细的雪影。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有火苗还在轻轻动。声音：火苗轻响，窗外很轻的爪子声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 20 · 石阶上的旧纱 · 15 s
合 Return · 特写到中景 · 拉

```
手绘 2D 动画，柔和水彩质感，温柔线条，金色晨光映雪后山林。雪停后的清晨，金色的阳光照在小木屋的屋檐上，门前深色的石阶上放着一截褪了色的米白色薄纱和一枝挂着红果的树枝，一串小小的爪印通向左边的松林。小屋的门在画面右边，松林在左边。一位高个子的年轻男子，头顶挽着小发髻，插一支金簪，长长的黑发披在背后，穿米白色层叠的宽袖长袍，外罩一层薄纱，系浅绿色腰带，肩后垂着两条长长的薄纱飘带，脚穿白色软靴。外披一件鸦青色带兜帽的斗篷，戴一顶竹编斗笠。先是晨光照到石阶上的薄纱，接着他从画面右边的门里走出来，背对镜头走到石阶前，最后蹲下身，望向左边的松林。镜头贴着石阶，从褪色的薄纱和红果枝的特写开始，缓慢向后拉到中景，停稳，一个连续镜头。屋檐的冰凌滴着水。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有冰凌的水滴还在轻轻动。声音：清晨的鸟鸣，冰凌滴水。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```
