# 夜雨书斋: a 20-shot film for Eigen (Rain Study)

Made 2026-11-22. One film of 20 shots joined with hard cuts, about 3 minutes 26 seconds before trimming, in the hand-painted watercolor look of 白狐与他. No dialogue, no voices; sound effects in the prompts, music added in the edit. Planned by the Hangzhou team: the team chose this film as one of the top three, the stylist picked the styling from the 古装 knowledge base, and the creative director planned the story, camera and cuts. The editor has planned every join (see Edit plan) and the shots were revised until every join works. Nothing has been run yet.

## The story

- **起 Opening (1 to 5):** on a spring rain night the scholar sets down a cup of hot tea and leaves for the imperial exams; the tea goes cold; at dawn an apricot petal falls into the empty cup.
- **承 Journey (6 to 10):** summer: a firefly drifts in, a storm comes and goes, and the cat keeps the window as the room grows dark and empty.
- **转 Turn (11 to 15):** geese cross the autumn sky, snow falls in winter, and another spring rain comes. The study looks as it did in shot 1, but the apricot branch is dry and the candle unlit.
- **合 Return (16 to 20):** on a night of heavy snow the door opens; a white-haired man comes in wearing the same blue cord; the candle is lit and the tea cup steams again.

## Styling

Song, from the stylist report: the scholar's white 襕衫 with a dark blue hem band, blue silk cord and black soft cap, and the same blue cord on the old man's worn 直裰; the round lattice window; the four Song arts as set dressing (incense burner, 建盏 tea cup, flower vase, hanging scroll); the 雨过天青 palette of 天青, 豆绿 and 牙白. The white cat wears its red cord and bell, the same cat as 冷宫猫.

## How the shots hold together

- **Layout:** the door is on the left of the frame; the round lattice window is in the middle of the back wall with the desk under it.
- **Positions:** the cat is always on the right of the desk and looks left toward the door. Rain and wind blow left to right.
- **The round window is in every room shot** (and a corner of it in the door shots), with the 雨过天青 palette, so it cannot be mistaken for another studio's look.
- **Recurring prop: the 建盏 tea cup.** It steams in 1, goes cold in 4, catches an apricot petal in 5, a firefly lands on it in 6, a yellow leaf falls in in 12, and it steams again in 19. The candle is lit only at the start and the end.
- **Peak move:** shot 13, a quarter arc to the right around the desk on an autumn rain night, ending with the closed door still on the left.

## Rules every prompt follows
- At most three actions per shot, in order, then a held ending: the action is finished, everyone is still, the camera has stopped, and only wind, light, rain or snow moves.
- Neighbouring shots differ in shot size by two steps or in camera move.
- The character lines are pasted identically into every prompt that uses them.
- eigen_h3, 9:16, random seed, expansion off.

## Risks

- **Shot 13:** an indoor arc can scramble the room. Fallback: a slow slide along the desk that ends facing the door.
- **Shot 16:** a figure facing the camera in the doorway. The prompt keeps him a backlit silhouette; fallback: show only the light and his shadow falling into the room, and let him appear in shot 18.
- **The two cat films (冷宫猫 and this one)** are kept apart on purpose: this one is about waiting for someone and stays indoors; 冷宫猫 is about choosing to stay and lives in the courtyard.


## Edit plan

The Hangzhou team's editor planned every join in two rounds. In round 1, some joins didn't cut cleanly: the team rewrote those shots, and these prompts are the rewritten ones. In round 2 every join passed. Shots that changed: 03, 05, 10, 13, 15 and 20.

**Approach**
- **Transitions:** hard cuts within the same night or day. Every change of season or year is a dissolve, six in all, each one showing time passing.
- **Sound:** rain and snow never stop. The cat's bell is the only sharp sound in the film and is saved for 17, where it rings out clearly.
- **Music:** sparse through 起, lifting with the geese in 11. In 16 the music drops out completely, leaving only the door hinge and the snow. It returns with the bell in 17 and settles through 19 and 20.

**Defaults (the table lists only what differs):**
- **In-point:** start every clip at 1.0 s to skip the settling first second. The exception is shot 1, which starts at 0 under the fade-in.
- **Out-point, hard cut:** keep 1 to 1.5 s of the held still, so cut at the clip length minus 0.5 s.
- **Out-point, dissolve:** keep the clip to its end, so the held still feeds the dissolve.
- **Notation:** "A 1–9.5" means keep the outgoing clip from 1 s to 9.5 s.
- **Assumption:** these points assume each clip finishes its actions on time and holds still for the last 2 s. That hold is untested, so generate one held-ending shot first and adjust the points to the real clips.

| Join | Keep (out / in) | Technique | Why it works |
|---|---|---|---|
| Opening | 1 s of black, then V01 from 0 s | Rain comes in 1.5 s before the picture; 1.5 s fade in |  |
| 01→02 | A 0–11.5 (he stops at the door) | Hard cut, full shot to close shot | The cat's eyeline follows him |
| 02→03 | A 1–6.5 | Hard cut after the bell | Eyeline to the door; the blue cord is planted here for 18 |
| 03→04 | A 1–9.5 (the empty rain curtain) | Hard cut; the rain continues | Back to the desk |
| 04→05 | A 1–7 | Cross dissolve 1.5 s; the rain turns into drips and early birds | Night to dawn; the cold tea carries across |
| 05→06 | A 1–10 | Cross dissolve 1.5 s | The tea cup carries through: spring to summer |
| 06→07 | A 1–11.5; B in about 1 s before the lightning | Hard cut; thunder leads by 0.5 s | The lightning is its own flash: a different day |
| 07→08 | A 1–9.5 | Hard cut; wind leads by 0.5 s | Full shot to extreme close-up |
| 08→09 | A 1–6.5 | Hard cut; the last thunder trails into 09, fading into birds returning | Sound tells us the rain has stopped |
| 09→10 | A 1–9.5 | Hard cut; the birds trail 1 s into the evening wind | From the cat to the empty corner: the absence made visible |
| 10→11 | A 1–12 | Cross dissolve 1.5 s; the music lifts | Summer to autumn |
| 11→12 | A 1–11.5 | Hard cut on the falling leaf | A leaf outside becomes a leaf in the cup |
| 12→13 | A 1–6.5 | Hard cut; rain leads by 1 s | Day to rainy night |
| 13→14 | A to the end (15 s) | Cross dissolve 1.5 s | The quarter arc keeps the door on the left, so space doesn't flip; autumn to winter |
| 14→15 | A 1–10 | Cross dissolve 2.0 s | Years pass; the room has aged |
| 15→16 | A to the end (12 s) | Cross dissolve 1.5 s; the music drops out inside the dissolve | The cat settles down, then the snowy night years later |
| 16→17 | A 1–11.5 (the backlit silhouette) | Hard cut on the bell | The door opens; the cat reacts |
| 17→18 | A 1–6.5 (the cat looks left) | Hard cut | The robe enters from the left on the cat's eyeline; the blue cord pays off |
| 18→19 | A 1–6.5 | Hard cut that skips him sitting down | Extreme close-up to medium |
| 19→20 | A 1–11.5 | Hard cut, medium to the smoke close-up | A new subject and size, so no jump |
| Ending | V20 to the end, then a 2 s freeze | Fade out 2.5 s; the snow sound runs 1 s past the picture | The final room mirrors shot 1: the young scholar in spring, the old man in snow |

**Runtime after trims:** about 2:54 (174 s, including a 2 s freeze at the end). To pass 3 minutes, lengthen the opening black to 2 s and hold the last frame for 3 to 4 s. Don't lengthen any shot.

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
| 01 | 起 | 春雨夜辞别 | 全景 · 固定 | 12 s | Hard cut, full shot to close shot |
| 02 | 起 | 猫望门 | 近景 · 推 | 7 s | Hard cut after the bell |
| 03 | 起 | 走进雨里 | 中景 · 固定 | 10 s | Hard cut; the rain continues |
| 04 | 起 | 茶凉 | 特写 · 固定 | 7 s | Cross dissolve 1.5 s; the rain turns into drips and early birds |
| 05 | 起 | 杏花落盏 | 近景 · 下摇 | 10 s | Cross dissolve 1.5 s |
| 06 | 承 | 萤火入窗 | 中景 · 推 | 12 s | Hard cut; thunder leads by 0.5 s |
| 07 | 承 | 夏日暴雨 | 全景 · 固定 | 10 s | Hard cut; wind leads by 0.5 s |
| 08 | 承 | 风翻宣纸 | 特写 · 平移 | 7 s | Hard cut; the last thunder trails into 09, fading into birds returning |
| 09 | 承 | 窗台黄昏 | 近景 · 固定 | 10 s | Hard cut; the birds trail 1 s into the evening wind |
| 10 | 承 | 空书斋 | 全景 · 拉 | 12 s | Cross dissolve 1.5 s; the music lifts |
| 11 | 转 | 秋雁 | 中景 · 上摇 | 12 s | Hard cut on the falling leaf |
| 12 | 转 | 黄叶落盏 | 特写 · 固定 | 7 s | Hard cut; rain leads by 1 s |
| 13 | 转 | 秋雨夜 | 中景 · 环绕四分之一圈 ★ | 15 s | Cross dissolve 1.5 s |
| 14 | 转 | 冬雪 | 近景 · 固定 | 10 s | Cross dissolve 2.0 s |
| 15 | 转 | 又一年春雨 | 全景 · 推 | 12 s | Cross dissolve 1.5 s; the music drops out inside the dissolve |
| 16 | 合 | 雪夜门开 | 中景 · 固定 | 12 s | Hard cut on the bell |
| 17 | 合 | 铃响 | 近景 · 推 | 7 s | Hard cut |
| 18 | 合 | 蓝丝绦 | 特写 · 平移 | 7 s | Hard cut that skips him sitting down |
| 19 | 合 | 烛光重亮 | 中景 · 固定 | 12 s | Hard cut, medium to the smoke close-up |
| 20 | 合 | 雪夜书斋 | 全景 · 拉 | 15 s | Fade out 2.5 s; the snow sound runs 1 s past the picture |

Total 206 seconds of clips; about 3 minutes after trims.

---

## 01 · 春雨夜辞别 · 12 s
起 Opening · 全景 · 固定

```
手绘 2D 动画，柔和水彩质感，温柔线条，天青雨色映暖黄烛光。春雨夜，一间宋式书斋，后墙正中是一扇圆形花格窗，窗外是细雨和竹青色的竹影，窗下一张深色的木案，案上有砚台、笔筒、一只香炉、一支点着的蜡烛和一个插着杏花的瓷瓶，墙上挂着一幅山水挂轴，门在画面左侧。一位年轻书生，穿素白襕衫，下摆一道深蓝色的襕边，系一条蓝色丝绦，头戴黑色软巾，背着一只竹编书箱。一只小小的白猫，通身雪白，圆脸，琥珀色的眼睛，脖子上系着一根细细的红绳，挂着一只小铜铃。他背对镜头站在木案前画面左侧，白猫坐在木案右侧。先是香炉升起一缕青烟，接着他把一只冒着热气的建盏放在笔筒旁，最后转身走到画面左侧的门边，停住。全景，镜头固定不动，一个连续镜头。雨水顺着圆窗外的竹叶滴落，烛光微微摇曳。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有烛光和雨还在轻轻动。声音：细雨声，蜡烛轻爆。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 02 · 猫望门 · 7 s
起 Opening · 近景 · 推

```
手绘 2D 动画，柔和水彩质感，温柔线条，天青雨色映暖黄烛光。书斋深色的木案上，背后是虚化的圆形花格窗和雨。一只小小的白猫，通身雪白，圆脸，琥珀色的眼睛，脖子上系着一根细细的红绳，挂着一只小铜铃。白猫坐在木案右侧。先是它望向画面左边，接着耳朵竖了起来，最后脖子上的小铜铃轻轻一响。近景，镜头缓慢向前推近，停稳，一个连续镜头。烛光在白毛上轻轻跳动。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有烛光还在轻轻动。声音：雨声，铜铃一声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 03 · 走进雨里 · 10 s
起 Opening · 中景 · 固定

```
手绘 2D 动画，柔和水彩质感，温柔线条，天青雨幕映深色门框。书斋的门在画面左侧敞开着，门外是密密的雨幕和竹林，画面右侧露出圆形花格窗的一角。一位年轻书生，穿素白襕衫，下摆一道深蓝色的襕边，系一条蓝色丝绦，头戴黑色软巾，背着一只竹编书箱。他背对镜头站在门口。先是他撑开一把油纸伞，接着腰间的蓝色丝绦被风吹向右边，最后撑着伞走进雨里，门口只剩一片雨帘。中景，镜头固定不动，一个连续镜头。蓝色丝绦的穗子垂在腰侧，在一片素白里很显眼，油纸伞的伞面画着淡淡的山水。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有雨帘还在轻轻动。声音：门外的雨声变大，油纸伞撑开的一声轻响。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 04 · 茶凉 · 7 s
起 Opening · 特写 · 固定

```
手绘 2D 动画，柔和水彩质感，温柔线条，天青雨色映深色木案。深色木案上的一只黑褐色建盏，背后是虚化的圆形花格窗和雨。先是建盏里的热气一缕缕升起，接着热气越来越淡，最后完全消失。特写，镜头固定不动，一个连续镜头。盏面上细细的兔毫纹闪着光。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有雨还在轻轻动。声音：雨声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 05 · 杏花落盏 · 10 s
起 Opening · 近景 · 下摇

```
手绘 2D 动画，柔和水彩质感，温柔线条，拂晓天青映竹青。拂晓，雨停了，圆形花格窗外的竹叶上挂着水珠，窗下的深色木案上放着一只盛着凉茶的建盏。先是竹叶上滴下一滴水，接着一片杏花瓣从窗外飘进来，最后花瓣落进盛着凉茶的建盏里。近景，镜头从圆窗缓慢向下摇到建盏，停稳，一个连续镜头。晨光透过窗格照进来。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有晨光还在轻轻动。声音：水滴声，早鸟的鸣叫。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 06 · 萤火入窗 · 12 s
承 Journey · 中景 · 推

```
手绘 2D 动画，柔和水彩质感，温柔线条，竹青夜色映萤火金点。夏夜，书斋里没有点灯，只有月光从圆形花格窗照进来，窗外竹影摇动，萤火点点，窗下是深色的木案。一只小小的白猫，通身雪白，圆脸，琥珀色的眼睛，脖子上系着一根细细的红绳，挂着一只小铜铃。白猫蜷睡在木案右侧的砚台旁边。先是一只萤火虫从窗外飘进来，接着停在建盏的边沿上一闪一闪，最后白猫睁开一只眼睛。中景，镜头缓慢向前推近，停稳在白猫和建盏，一个连续镜头。月光在案上投下窗格的影子。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有萤火还在轻轻动。声音：夏虫鸣叫，竹叶沙沙。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 07 · 夏日暴雨 · 10 s
承 Journey · 全景 · 固定

```
手绘 2D 动画，柔和水彩质感，温柔线条，昏暗天青映雨幕。夏日午后的暴雨，书斋里很暗，后墙正中是一扇圆形花格窗，窗下一张深色的木案，门在画面左侧，圆窗外的雨幕像帘子一样，木案上放着砚台、笔筒和建盏。一只小小的白猫，通身雪白，圆脸，琥珀色的眼睛，脖子上系着一根细细的红绳，挂着一只小铜铃。白猫坐在木案右侧，望着窗外。先是一道闪电照亮窗格，接着雨下得更大了，最后白猫的耳朵向后一贴，又慢慢竖了起来。全景，镜头固定不动，一个连续镜头。雨水从窗格上流下来。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有雨还在轻轻动。声音：暴雨，一声远雷。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 08 · 风翻宣纸 · 7 s
承 Journey · 特写 · 平移

```
手绘 2D 动画，柔和水彩质感，温柔线条，昏暗天青映牙白宣纸。深色木案上，一张牙白色的宣纸压在铜镇纸下，旁边是插着几支毛笔的笔筒，背后是虚化的圆形花格窗。先是一阵风从窗外吹进来，接着宣纸的边角掀起又落下，最后笔筒里的毛笔轻轻一晃。特写，镜头沿着案面从左向右缓慢平移，停稳，一个连续镜头。宣纸上没有字。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有宣纸的边角还在轻轻动。声音：风声，纸张的哗响。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 09 · 窗台黄昏 · 10 s
承 Journey · 近景 · 固定

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖橙暮光映竹青竹林。黄昏，圆形花格窗深色的窗台，窗外是一片竹林。一只小小的白猫，通身雪白，圆脸，琥珀色的眼睛，脖子上系着一根细细的红绳，挂着一只小铜铃。白猫背对镜头趴在窗台上，望着竹林。先是它静静望着窗外，接着尾巴垂下窗台轻轻摆动，最后低下头趴好。近景，镜头固定不动，一个连续镜头。夕光穿过竹叶落在白毛上。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有竹影还在轻轻动。声音：竹叶沙沙，归鸟的鸣叫。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 10 · 空书斋 · 12 s
承 Journey · 全景 · 拉

```
手绘 2D 动画，柔和水彩质感，温柔线条，暮色转暗，天青转鸦青。一间宋式书斋，后墙正中是一扇圆形花格窗，窗下一张深色的木案，门在画面左侧，木案上砚台和笔筒还在，蜡烛没有点，墙角原来放书箱的地方空着。一只小小的白猫，通身雪白，圆脸，琥珀色的眼睛，脖子上系着一根细细的红绳，挂着一只小铜铃。白猫趴在圆窗的窗台上。先是窗外的夕光慢慢变暗，接着屋里暗了下来，最后地上只剩窗格的影子。镜头从画面左侧墙角原来放书箱的那块空地开始，缓慢向后拉远，露出整间书斋和趴在圆窗窗台上的白猫，停稳在全景，一个连续镜头。墙角的地上留着书箱压出的一块方形印子，四周落了薄灰。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有窗格的影子还在轻轻动。声音：晚风，远处的更鼓。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 11 · 秋雁 · 12 s
转 Turn · 中景 · 上摇

```
手绘 2D 动画，柔和水彩质感，温柔线条，牙白秋光映泛黄竹叶。秋天，圆形花格窗外的竹叶泛黄，天空是淡淡的牙白色，窗下是深色的木案。一只小小的白猫，通身雪白，圆脸，琥珀色的眼睛，脖子上系着一根细细的红绳，挂着一只小铜铃。白猫坐在木案右侧。先是一行大雁从右向左飞进窗格，接着白猫抬起头跟着看，最后雁群飞出窗框，白猫仍然望着空空的天。镜头从白猫的中景缓慢向上摇到圆窗，停稳，一个连续镜头。几片黄叶在窗外飘。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有黄叶还在轻轻动。声音：远处的雁鸣，秋风。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 12 · 黄叶落盏 · 7 s
转 Turn · 特写 · 固定

```
手绘 2D 动画，柔和水彩质感，温柔线条，牙白秋光映黑褐建盏。深色木案上的一只黑褐色建盏，盏里积着薄薄一层灰，背后是虚化的圆形花格窗。先是一片黄竹叶从窗外飘进来，接着落进建盏里，最后轻轻转了半圈，停住。特写，镜头固定不动，一个连续镜头。灰尘在光里飘。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有灰尘还在轻轻动。声音：秋风，叶子落下的轻响。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 13 · 秋雨夜 · 15 s
转 Turn · 中景 · 环绕四分之一圈 ★

```
手绘 2D 动画，柔和水彩质感，温柔线条，冷蓝秋雨映深色木案。秋雨夜，书斋里没有点灯，后墙正中是一扇圆形花格窗，窗下一张深色的木案，门在画面左侧，圆窗外落着雨，香炉冷着，门紧紧关着。一只小小的白猫，通身雪白，圆脸，琥珀色的眼睛，脖子上系着一根细细的红绳，挂着一只小铜铃。白猫蜷在木案右侧。先是窗外的秋雨落下，接着镜头绕着书案缓缓转过一个角度，最后停住，书案在画面右前方，紧闭的门在画面左侧深处。中景，镜头以书案为中心，缓慢向右环绕大约四分之一圈，停稳时书案在画面右前方，紧闭的门在画面左侧深处，一个连续镜头。雨光在案面上流动。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有雨还在轻轻动。声音：秋雨声，窗格滴水。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 14 · 冬雪 · 10 s
转 Turn · 近景 · 固定

```
手绘 2D 动画，柔和水彩质感，温柔线条，冷蓝雪光映深色木案。冬夜，圆形花格窗外远处落着雪，冷蓝的雪光照在深色的木案上，案上堆着一摞旧书。一只小小的白猫，通身雪白，圆脸，琥珀色的眼睛，脖子上系着一根细细的红绳，挂着一只小铜铃。白猫蜷在那摞旧书上。先是雪静静地落，接着白猫的一只耳朵抖了一下，最后把尾巴裹紧。近景，镜头固定不动，一个连续镜头。窗格上结着霜花。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有雪还在轻轻动。声音：寒风，落雪。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 15 · 又一年春雨 · 12 s
转 Turn · 全景 · 推

```
手绘 2D 动画，柔和水彩质感，温柔线条，天青雨色，没有烛光。又一年的春雨夜，和当年同样的宋式书斋：后墙正中是圆形花格窗，窗外竹影摇动，窗下的深色木案上，瓷瓶里的杏花枝已经枯了，墙上的挂轴泛了黄，香炉没有烟，蜡烛没有点，门在画面左侧。一只小小的白猫，通身雪白，圆脸，琥珀色的眼睛，脖子上系着一根细细的红绳，挂着一只小铜铃。白猫坐在木案右侧。先是窗外的雨落下，接着白猫抬头望了一眼画面左边的门，最后低下头，慢慢趴了下来。全景，镜头缓慢向前推近，停稳在木案和白猫，一个连续镜头。雨水顺着窗外的竹叶滴落。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有雨还在轻轻动。声音：细雨声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 16 · 雪夜门开 · 12 s
合 Return · 中景 · 固定

```
手绘 2D 动画，柔和水彩质感，温柔线条，鸦青雪夜映门缝暖黄。大雪夜，书斋的门在画面左侧，画面右侧露出圆形花格窗的一角。先是门缝里透进一线暖黄的灯光，接着门被慢慢推开，最后门口站着一个逆光的身影，只看得到轮廓，身后大雪纷飞。中景，镜头固定不动，一个连续镜头。几片雪从门外飘进来。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有雪还在轻轻动。声音：门轴的吱呀声，风雪声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 17 · 铃响 · 7 s
合 Return · 近景 · 推

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖黄门光映白毛。书斋深色的木案上，背后是圆形花格窗。一只小小的白猫，通身雪白，圆脸，琥珀色的眼睛，脖子上系着一根细细的红绳，挂着一只小铜铃。白猫坐在木案右侧。先是它脖子上的小铜铃一响，接着它抬头望向画面左边，最后站了起来。近景，镜头缓慢向前推近，停稳，一个连续镜头。门外的暖光照在它的脸上。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有暖光还在轻轻动。声音：铜铃一声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 18 · 蓝丝绦 · 7 s
合 Return · 特写 · 平移

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖黄灯光映灰白衣摆。书斋深色的木地板，画面里只看到一位老人的腰间：洗旧的灰白直裰的衣摆，系着一条蓝色丝绦。先是衣摆走进画面，接着蓝色丝绦轻轻一晃，最后停在木案前。特写，镜头在腰间的高度从左向右缓慢平移，停稳，一个连续镜头。衣摆上沾着几片雪。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有丝绦的穗子还在轻轻动。声音：缓慢的脚步声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 19 · 烛光重亮 · 12 s
合 Return · 中景 · 固定

```
手绘 2D 动画，柔和水彩质感，温柔线条，栀子黄烛光映天青窗色。书斋里，圆形花格窗外落着大雪，窗下的深色木案上放着建盏和一支蜡烛。一位白发老人，穿洗旧的灰白直裰，系同一条蓝色丝绦，头上裹着幅巾。一只小小的白猫，通身雪白，圆脸，琥珀色的眼睛，脖子上系着一根细细的红绳，挂着一只小铜铃。老人背对镜头坐在木案前画面左侧，白猫在木案右侧。先是蜡烛亮了起来，暖光铺满书案，接着建盏里升起热气，最后白猫走到他的右手边，蜷了下来。中景，镜头固定不动，一个连续镜头。烛光映在窗格上。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有烛光和热气还在轻轻动。声音：蜡烛轻爆，窗外落雪，铜铃一声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## 20 · 雪夜书斋 · 15 s
合 Return · 全景 · 拉

```
手绘 2D 动画，柔和水彩质感，温柔线条，栀子黄烛光映鸦青雪夜。一间宋式书斋，点着暖暖的烛光，香炉里重新点起了一支香，后墙正中的圆形花格窗外大雪纷飞，墙上挂着山水挂轴。一位白发老人，穿洗旧的灰白直裰，系同一条蓝色丝绦，头上裹着幅巾。一只小小的白猫，通身雪白，圆脸，琥珀色的眼睛，脖子上系着一根细细的红绳，挂着一只小铜铃。老人背对镜头坐在窗下的木案前，白猫蜷在他身边。先是香炉里的青烟慢慢升起，接着青烟飘过圆窗前，最后窗外的雪继续落着。镜头从香炉上升起的青烟的特写开始，缓慢向后拉远，停稳在能看到整间书斋的全景，一个连续镜头。烛光照着挂轴和书案。动作做完后画面停住两秒，人物和动物都不再动，镜头停稳，只有烛光、青烟和雪还在轻轻动。声音：落雪，蜡烛轻爆。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```
