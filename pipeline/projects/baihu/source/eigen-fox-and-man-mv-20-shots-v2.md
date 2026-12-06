# 白狐与他: a 20-shot music video for Eigen (version 2)

Version 2, 2026-11-22. Twenty shots that run in order as one longer music video with the man and the white fox, in the hand-painted watercolor look. Each shot is generated on its own and joined with hard cuts.

Version 2 follows two notes from Grace: the clips need more time, because Eigen cuts a clip off when it cannot finish the prompt, and every shot should end on a frame that can cut straight to the next shot. The Hangzhou creative director and editor agents each re-checked the plan. Version 1 had 8 of 19 cuts that worked; the other 11 are changed here. None of the version 2 prompts has been run yet.

## The story
White fox and man set out together at dawn, lose each other in the fog in the afternoon, find each other at sunset through a silk streamer, and walk on the next morning.

- **起 Opening (1 to 5):** waking, setting out.
- **承 Journey (6 to 10):** down the mountain, onto the river, the fog comes in.
- **转 Turn (11 to 15):** separated; the wind takes one of his streamers; the fox finds it and carries it back to him.
- **合 Return (16 to 20):** the streamer goes to the fox, the night together, and the road again at sunrise.

## What changed in version 2

### Time
- Total length goes from 145 to 223 seconds. Nineteen shots are longer; V14 stays at 7 seconds.
- Every shot has at most three actions. Extra actions were removed instead of squeezed in: the ear shake (V02), his glance down (V03), boarding the raft (V07), shaking off water (V08), stepping ashore (V10), looking left and right (V11), jumping onto the rock (V13), jumping the boulder (V14), turning round (V15), tying a knot (V16), the fox walking over (V17).
- Several shots now start with the characters already in place, so the clip spends its time on the action that matters.
- V14 stays short on purpose. It is one continuous run, so nothing can be cut off, and fast motion breaks more the longer it lasts.

### An end frame for every shot
- Each prompt now ends its action with a held picture: the action is finished, the characters stay still, the camera has stopped, and only wind, light or fog still moves. That gives a second or two to cut in.
- Two shots end in motion instead: V04 (walking) and V14 (running). They are written so the characters never stop and never leave the frame.
- Whether Eigen obeys the "hold still" wording has not been tested. Run V13 and V16 first to check.

### Direction and position
- **Travel and wind:** together they always travel left to right, and the wind always blows left to right.
- **Getting lost and coming back:** the fox runs off to the right in V10. So it now runs right to left in V14 and enters V15 from the right. In version 1 it ran left to right both times, which reads as running further away.
- **Looking for each other:** he looks right (V11), the fox looks back left (V12, V13).
- **Positions:** in every two-shot he is on the left and the fox on the right. In the hand shots the hand is on the left.
- **The streamer, stated in every prompt:** he has two up to V11, one from V11 on. It is in the fox's mouth in V13 to V16, and round the fox's neck from the end of V16.

### Shots that changed more
- **V16** moves from night to sunset, in front of the pavilion. It now continues the reunion, and it fixes a mistake: version 1 had a lit lantern in V16 before he lit it in V17.
- **V17** starts on the whole pavilion at night and pushes in. Only two things happen: he lights the lantern, and the fox rests its head.
- **V15** keeps the arc but he no longer turns to face the camera. He kneels side-on with his hair beside his face.
- **V19** no longer shows a robe laid on the floor, which looked as if he had left.
- **V05, V06, V07, V10, V11** changed shot size so neighbouring shots differ more.

## The cuts
| Cut | How it works |
|---|---|
| V01 to V02 | Wide to close-up |
| V02 to V03 | Eyeline: the fox looks up toward him |
| V03 to V04 | Time jump, close to full shot |
| V04 to V05 | Cut on movement, full shot to close-up |
| V05 to V06 | Close-up to full shot |
| V06 to V07 | Eyeline: the fox looks back, cut to him |
| V07 to V08 | Wide to close-up |
| V08 to V09 | Close-up to aerial wide |
| V09 to V10 | Fog-out: ends on white fog |
| V10 to V11 | Ends on an empty forest, cut to him alone |
| V11 to V12 | Ends on empty treetops, cut to the fox |
| V12 to V13 | Eyeline: the fox looks up, cut to the streamer |
| V13 to V14 | Action to action: streamer in its mouth |
| V14 to V15 | Cut on movement: it never stops |
| V15 to V16 | Action to action, into a close-up |
| V16 to V17 | Time jump: sunset close-up to night full shot |
| V17 to V18 | Point of light: lantern to the lamp far away |
| V18 to V19 | Empty shot bridges night to morning |
| V19 to V20 | Eyeline: the fox looks right, toward the road |
| V20 to V01 | Ends like shot 1, so the video can loop |

## Settings
eigen_h3, 9:16, random seed, expansion off. Lengths are 7 to 15 seconds per shot and total 223 seconds, about 3 minutes 43, before trimming. Music is added in the edit; no prompt asks for it.

| # | Part | What happens | Shot size and camera | Was | Now |
|---|---|---|---|---|---|
| V01 | 起 | Sunrise over the sea of clouds, no characters | 远景 · 航拍 | 7 s | 10 s |
| V02 | 起 | The fox wakes, yawns and looks up | 特写 · 固定 | 5 s | 10 s |
| V03 | 起 | He adjusts his two streamers; the wind lifts them | 中景 · 推 | 7 s | 12 s |
| V04 | 起 | Setting out along the cliff walkway | 全景 · 平移 | 7 s | 12 s |
| V05 | 起 | Standing still, the fox nuzzles his hand | 特写 · 固定 | 5 s | 10 s |
| V06 | 承 | The fox leaps at a butterfly, then looks back for him | 全景 · 跟拍 | 5 s | 10 s |
| V07 | 承 | Already on the raft; he pushes off and it drifts out | 近景 · 拉到远景 | 10 s | 12 s |
| V08 | 承 | The fox dabs at a fish and watches the ripples | 特写 · 固定 | 5 s | 10 s |
| V09 ★ | 承 | The raft drifts into a gorge and the fog swallows it | 远景 · 航拍 | 10 s | 12 s |
| V10 | 承 | Already ashore; the fox runs into the fog | 中景 · 摇 | 7 s | 12 s |
| V11 | 转 | Alone, he looks right; the wind tears one streamer away | 近景 · 上摇 | 7 s | 12 s |
| V12 | 转 | The fox looks back left, nobody; then looks up | 近景 · 拉到远景 | 7 s | 10 s |
| V13 | 转 | Already on the rock; the fox pulls the streamer down and looks left | 特写 · 固定 | 5 s | 10 s |
| V14 | 转 | The fox runs the ridge right to left, back toward him | 远景 · 跟拍 | 7 s | 7 s |
| V15 ★ | 转 | The fox runs in from the right; he kneels and holds its head | 中景 · 环绕 | 12 s | 15 s |
| V16 | 合 | Still at sunset: his hands wrap the streamer round the fox's neck | 特写 · 固定 | 7 s | 12 s |
| V17 | 合 | Night: he lights the lantern; the fox rests its head on his robe | 全景 · 推 | 7 s | 10 s |
| V18 ★ | 合 | Fireflies fill the valley | 远景 · 升 | 10 s | 12 s |
| V19 | 合 | Morning light moves down the eave to the fox; it looks right | 空镜起 · 下摇到特写 | 5 s | 10 s |
| V20 | 合 | Walking on toward the mountains | 中景 · 拉到远景 | 10 s | 15 s |

★ marks the showpiece shots.

---

## V01 · 云海拂晓 · 10 s
起 Opening · 远景 · 航拍

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖金晨光映青蓝山色。拂晓，一座高耸的悬崖顶上长着一棵巨大的老松，崖下是无边的云海，远处一座座山峰像岛一样露出云面，天边一线金光。画面里没有人，也没有动物。先是云海在青蓝的晨色里缓缓流动，接着太阳从云海尽头升起，金光一点点铺满云面，最后金光照亮崖顶的老松，镜头停住，老松立在画面右侧，只有云海还在慢慢流动。镜头在高空，朝着老松和悬崖缓慢平稳地向前飞，最后停稳，一个连续镜头。云从画面左边向右边流动，松枝在风里轻轻摇。声音：高处的风声，远处一声鹤鸣。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## V02 · 白狐醒来 · 10 s
起 Opening · 特写 · 固定

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖金晨光映深灰石色。清晨，崖顶老松下的一块深色大石台，石台上铺着松针。一只优雅的白狐，通身雪白，毛又厚又蓬松，琥珀色的眼睛，身后一大簇蓬松的白尾巴像羽扇一样展开。它蜷睡在石台上。先是它闭着眼睛，身体随呼吸起伏，接着晨光照到它的脸上，它睁开眼睛，然后张嘴打了一个大大的哈欠，最后它抬起头，望向画面左上方，停住不动。特写，镜头固定不动，一个连续镜头。晨光给白毛镶上一圈金边，几根松针从左向右飘过。声音：松枝轻响，远处的鸟鸣。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## V03 · 系上飘带 · 12 s
起 Opening · 中景 · 推

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖金晨光映青蓝云色。清晨，崖顶的石台边，身后是老松深色的树干和远处的云海。一位高个子的年轻男子，头顶挽着小发髻，插一支金簪，长长的黑发披在背后，穿米白色层叠的宽袖长袍，外罩一层薄纱，系浅绿色腰带，肩后垂着两条长长的薄纱飘带，脚穿白色软靴。一只优雅的白狐，通身雪白，毛又厚又蓬松，琥珀色的眼睛，身后一大簇蓬松的白尾巴像羽扇一样展开。男子背对镜头站在画面左侧的石台边，白狐蹲坐在他右边的石台上。先是他抬手整理肩后的两条薄纱飘带，接着一阵风从左边吹来，飘带和长发一起向右扬起，最后白狐抬头望着飘动的飘带，两个都停住不动，只有飘带还在飘。镜头从中景开始，缓慢向前推近，停稳在他的背影和白狐的近景，一个连续镜头。薄纱飘带在晨光里半透明，随风起伏。声音：山风，衣料飘动的轻响。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## V04 · 栈道出发 · 12 s
起 Opening · 全景 · 平移

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖金阳光映青灰岩色。上午，一道木栈道贴着陡峭的崖壁向前延伸，崖壁是深青灰色的岩石，栈道外侧是翻涌的云海和远山，崖缝里长着一棵老松。一位高个子的年轻男子，头顶挽着小发髻，插一支金簪，长长的黑发披在背后，穿米白色层叠的宽袖长袍，外罩一层薄纱，系浅绿色腰带，肩后垂着两条长长的薄纱飘带，脚穿白色软靴。一只优雅的白狐，通身雪白，毛又厚又蓬松，琥珀色的眼睛，身后一大簇蓬松的白尾巴像羽扇一样展开。先是男子沿着栈道从左向右往前走，接着白狐从画面左边小跑着追上来，最后它在他身旁放慢脚步，两个并排一直向右走，直到结束都没有停步，也没有走出画面。全景，镜头在栈道外侧的空中，跟着他们从左向右匀速平稳地平移，一个连续镜头。他的长袍和飘带向右飘，云在栈道下流动。声音：木板上的脚步声，轻快的爪子声，山风。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## V05 · 手与狐 · 10 s
起 Opening · 特写 · 固定

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖金阳光映深绿竹色。上午，一片幽深的竹林，深绿的竹竿密密地立着，阳光从竹叶间漏下来。一只优雅的白狐，通身雪白，毛又厚又蓬松，琥珀色的眼睛，身后一大簇蓬松的白尾巴像羽扇一样展开。男子站着不动，画面左侧只看到他垂在身侧的一只手，从米白色的宽袖里露出来，白狐蹲坐在这只手的右边。先是白狐仰头用鼻尖碰了碰他的手，接着用头蹭了蹭手心，最后那只手轻轻落在白狐的两耳之间，白狐眯起眼睛，都停住不动。特写，镜头固定在白狐的高度，一个连续镜头。竹影在白毛和衣袖上晃动，几片竹叶缓缓飘落。声音：风吹竹叶的沙沙声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## V06 · 扑蝶 · 10 s
承 Journey · 全景 · 跟拍

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖金正午阳光映浓绿草色。晴朗的正午，山腰一条开着野花的小径，两旁是浓绿的草坡，远处是青色的山。一只优雅的白狐，通身雪白，毛又厚又蓬松，琥珀色的眼睛，身后一大簇蓬松的白尾巴像羽扇一样展开。先是白狐沿着小径从左向右小跑，接着一只黄色的蝴蝶从它面前飞过，它轻轻跳起来扑了一下，没有扑到，最后它落地站稳，回头望向画面左边，停住不动。全景，镜头在白狐的侧面跟着它向右平稳移动，白狐停下时镜头也停稳，一个连续镜头。蝴蝶忽高忽低地飞，野花在风里摇。声音：爪子踩在草上的沙沙声，远处的鸟鸣。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## V07 · 竹筏离岸 · 12 s
承 Journey · 近景 · 拉到远景

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖金午后阳光映青绿水色。午后，高山脚下一条宽阔的青绿色大河，岸边一个小小的石头渡口，对岸是陡峭的山崖和老松，远处的山谷里有淡淡的云。一位高个子的年轻男子，头顶挽着小发髻，插一支金簪，长长的黑发披在背后，穿米白色层叠的宽袖长袍，外罩一层薄纱，系浅绿色腰带，肩后垂着两条长长的薄纱飘带，脚穿白色软靴。一只优雅的白狐，通身雪白，毛又厚又蓬松，琥珀色的眼睛，身后一大簇蓬松的白尾巴像羽扇一样展开。男子已经站在渡口边的竹筏上，背对镜头，在画面左侧，手握一根竹篙，白狐已经蹲坐在他右边的筏头。先是他用竹篙在岸上一点，接着竹筏缓缓离开渡口，向画面右前方的河心漂去，最后竹筏在大河中央变得很小，镜头停住，只有河水在流。镜头从他们背后的近景开始，缓慢向后拉远，逐渐露出整条大河和两岸的高山，最后停稳在远景，一个连续镜头。河面的波纹向两边荡开，他的飘带向右飘。声音：竹篙点水的声音，河水轻轻拍着竹筏，远处的鸟鸣。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## V08 · 筏头看鱼 · 10 s
承 Journey · 特写 · 固定

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖金阳光映深绿水色。午后，竹筏的前端，深色的竹子贴着深绿清澈的河水，水里能看到卵石。一只优雅的白狐，通身雪白，毛又厚又蓬松，琥珀色的眼睛，身后一大簇蓬松的白尾巴像羽扇一样展开。它趴在竹筏的前端，头朝画面右边，低头看着水面。先是一条红色的鱼的影子从水下游过，接着白狐歪了一下头，然后伸出一只前爪轻轻点了一下水面，最后它收回爪子，低头看着一圈圈散开的水纹，停住不动。特写，镜头固定在筏头，一个连续镜头。水面漾开一圈圈波纹，阳光在水里闪动。声音：潺潺的水声，一声轻轻的水响。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## V09 · 入峡雾起 · 12 s
承 Journey · 远景 · 航拍

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖色天光映青灰雾色。午后，一道幽深的大峡谷，两侧是高耸的青灰色崖壁，崖上长着老松，谷底一条青绿的大河，河上一只小小的竹筏，筏上能看到一个米白色的小身影和一个白色的小点。先是竹筏沿着河向画面右上方缓缓漂进峡谷，接着白色的雾从两侧的山间涌下来，贴着水面铺开，最后竹筏漂进雾里看不见了，镜头停住，画面里只剩白雾和崖壁。远景，镜头在峡谷上方的高空，跟着竹筏缓慢向前飞，最后停稳，一个连续镜头。雾从画面左边向右边流动，崖壁上的松树时隐时现。声音：峡谷里空旷的风声，远处的流水声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## V10 · 上岸走散 · 12 s
承 Journey · 中景 · 摇

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖色天光映深绿林色。午后，河岸边一片古老的森林，深绿的大树长满青苔，林间飘着薄雾。一位高个子的年轻男子，头顶挽着小发髻，插一支金簪，长长的黑发披在背后，穿米白色层叠的宽袖长袍，外罩一层薄纱，系浅绿色腰带，肩后垂着两条长长的薄纱飘带，脚穿白色软靴。一只优雅的白狐，通身雪白，毛又厚又蓬松，琥珀色的眼睛，身后一大簇蓬松的白尾巴像羽扇一样展开。竹筏已经停在岸边，男子和白狐已经站在岸上，都背对镜头，男子在画面左侧，白狐在他右边。先是林子深处传来一声鸟叫，白狐转头望向画面右边的林子，接着它朝那个方向跑去，最后白色的身影跑进雾里看不见了，镜头停在空荡荡的林子上，没有人也没有动物，只有薄雾在动。中景，镜头位置固定，从左边的河岸跟着白狐缓慢向右摇到林子深处，最后停稳，一个连续镜头。雾在树干之间慢慢流动。声音：林中的鸟叫，爪子踩过落叶的声音。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## V11 · 飘带被风卷走 · 12 s
转 Turn · 近景 · 上摇

```
手绘 2D 动画，柔和水彩质感，温柔线条，冷白雾色里透着一点暖光。傍晚前，雾很浓的古老森林，深色的树干一根根立在白雾里。一位高个子的年轻男子，头顶挽着小发髻，插一支金簪，长长的黑发披在背后，穿米白色层叠的宽袖长袍，外罩一层薄纱，系浅绿色腰带，肩后垂着两条长长的薄纱飘带，脚穿白色软靴。他独自背对镜头站在雾林里，在画面左侧，身边没有白狐。先是他望向画面右边的林子深处，接着一阵大风从左边吹来，他肩后的一条飘带被风扯下，向右上方飞起，另一条还留在肩上，最后飘带越飞越高，消失在树梢的雾里，镜头停在雾中的树梢，画面里没有人。镜头从他背影的近景开始，跟着飞起的飘带缓慢向上摇，停稳在雾中的树梢，一个连续镜头。雾被风吹得翻动，落叶被卷起。声音：一阵大风，树叶哗哗作响。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## V12 · 回头无人 · 10 s
转 Turn · 近景 · 拉到远景

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖橙暮色映深青林影。暮色里的森林深处，深青色的树影，地上是深色的落叶，雾气淡淡的。一只优雅的白狐，通身雪白，毛又厚又蓬松，琥珀色的眼睛，身后一大簇蓬松的白尾巴像羽扇一样展开。白狐面朝画面右边站着。先是它回过头，望向画面左边，身后没有人，接着它的耳朵慢慢垂下来，最后一阵风从左边吹过，它抬起头，望向画面右上方，停住不动。镜头从白狐脸部的近景开始，缓慢向后拉远，露出它周围空荡荡的树林，白狐在画面里显得很小，最后停稳，一个连续镜头。暮色从树缝里斜照进来，雾慢慢飘过。声音：树林里空旷的风声，远处一声孤单的鸟叫。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## V13 · 松枝上的飘带 · 10 s
转 Turn · 特写 · 固定

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖橙夕阳映深褐松色。黄昏，一棵老松低垂的深褐色树枝，枝上挂着一条长长的薄纱飘带，树下有一块深色的大石头。一只优雅的白狐，通身雪白，毛又厚又蓬松，琥珀色的眼睛，身后一大簇蓬松的白尾巴像羽扇一样展开。白狐已经站在树下的石头上，仰头看着枝上的飘带，飘带被风吹着向右飘。先是它伸长脖子，轻轻叼住飘带的一端，接着把飘带从树枝上扯了下来，最后它叼着飘带转头望向画面左边，停住不动，飘带垂在嘴边轻轻飘。特写，镜头固定不动，一个连续镜头。夕阳照透薄纱飘带，松针轻轻晃动。声音：松枝轻响，薄纱被扯下的窸窣声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## V14 · 山脊奔跑 · 7 s
转 Turn · 远景 · 跟拍

```
手绘 2D 动画，柔和水彩质感，温柔线条，橙红落日映深紫山影。落日时分，一道长长的山脊，山脊是深色的剪影，身后是巨大的橙红色落日和层层远山。一只优雅的白狐，通身雪白，毛又厚又蓬松，琥珀色的眼睛，身后一大簇蓬松的白尾巴像羽扇一样展开。它嘴里叼着一条长长的薄纱飘带，画面一开始它已经在山脊上奔跑。白狐沿着山脊从画面右边向左边一直奔跑，飘带在它身后向右长长地飘起，直到结束它都没有停步，也没有跑出画面。远景，镜头在山脊的侧面跟着白狐向左匀速平稳地移动，一个连续镜头。落日的光给白狐和飘带镶上金边，草在风里伏倒。声音：急促的爪子声，山脊上的风。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## V15 · 孤亭重逢 · 15 s
转 Turn · 中景 · 环绕

```
手绘 2D 动画，柔和水彩质感，温柔线条，橙红夕阳映深青山色。夕阳西下，悬崖顶上一座孤零零的古老小亭，深色的木柱和飞檐，亭边一棵老松，亭外是染成橙红的云海。一位高个子的年轻男子，头顶挽着小发髻，插一支金簪，长长的黑发披在背后，穿米白色层叠的宽袖长袍，外罩一层薄纱，系浅绿色腰带，肩后只剩一条长长的薄纱飘带，脚穿白色软靴。一只优雅的白狐，通身雪白，毛又厚又蓬松，琥珀色的眼睛，身后一大簇蓬松的白尾巴像羽扇一样展开。男子背对镜头站在亭前，在画面左侧，望着云海。先是白狐叼着飘带从画面右边跑进来，接着它跑到他右边的脚旁停下，仰起头，最后他侧身蹲下，长发垂在脸旁，伸出双手捧住白狐的头，两个都停住不动。镜头从他们背后的中景开始，以他们为中心，保持同样的距离缓慢向右环绕大约四分之一圈，最后停稳在他侧身蹲在左边、白狐在右边、落日在两者之间的位置，一个连续镜头。夕阳把两个身影和飘带染成金红色，云海在崖下流动。声音：轻快的爪子声渐渐停下，晚风，远处的归鸟。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## V16 · 飘带易主 · 12 s
合 Return · 特写 · 固定

```
手绘 2D 动画，柔和水彩质感，温柔线条，橙红夕阳映深灰石色。夕阳下，小亭前深色的石板地，远处是染成橙红的云海。一只优雅的白狐，通身雪白，毛又厚又蓬松，琥珀色的眼睛，身后一大簇蓬松的白尾巴像羽扇一样展开。白狐蹲坐在画面右侧，嘴里叼着一条长长的薄纱飘带，男子的一双手从画面左侧伸进来，从米白色的宽袖里露出来，画面里看不到他的脸。先是白狐松开嘴，把飘带放进摊开的手心，接着那双手把飘带在白狐的脖子上松松地绕了一圈，最后一只手停在白狐的头顶，飘带的两端垂在它胸前，都停住不动。特写，镜头固定不动，一个连续镜头。夕阳照透半透明的薄纱，给白毛镶上一圈金边。声音：衣料的窸窣声，晚风。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## V17 · 亭中点灯 · 10 s
合 Return · 全景 · 推

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖黄灯光映深蓝夜色。夜晚，崖顶的小亭里，深色的木柱和栏杆，亭外是深蓝的夜空和几颗星。一位高个子的年轻男子，头顶挽着小发髻，插一支金簪，长长的黑发披在背后，穿米白色层叠的宽袖长袍，外罩一层薄纱，系浅绿色腰带，肩后只剩一条长长的薄纱飘带，脚穿白色软靴。一只优雅的白狐，通身雪白，毛又厚又蓬松，琥珀色的眼睛，身后一大簇蓬松的白尾巴像羽扇一样展开，脖子上系着一条长长的薄纱飘带。男子背对镜头坐在亭中，在画面左侧，白狐已经蜷在他右边的长袍旁，他面前的一盏纸灯笼还没有亮。先是他点亮灯笼，暖光亮起来，接着白狐把头搁在他的衣摆上，闭上眼睛，最后镜头停在他的背影和白狐的近景，都不动，只有灯火轻轻晃。镜头从能看到整座亭子的全景开始，缓慢向前推近，停稳在他的背影和白狐的近景，一个连续镜头。灯笼的光轻轻晃动，他的长发和飘带垂在身后。声音：灯芯轻爆，夜风，虫鸣。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## V18 · 萤火漫谷 · 12 s
合 Return · 远景 · 升

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖黄萤火映深蓝夜色。深夜，一道幽深的山谷，两侧是深蓝色的山影，远处崖顶上的小亭亮着一点暖黄的灯，谷底是黑色的树林和一条反着微光的河。画面里看不到人和动物，只有远处亭中的那一点灯。先是谷底的草丛里亮起几点萤火，接着萤火越来越多，像一条发光的河一样向上漫开，最后萤火铺满了整个山谷，镜头停住，远处亭中一点灯，天上是星星。远景，镜头从谷底缓慢平稳地向上升起，一直升到能看到整个山谷、远处的小亭和满天星星，最后停稳，一个连续镜头。萤火从左向右缓缓飘动，星空在山影上方展开。声音：夜里的虫鸣，谷底的流水声，轻轻的风。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## V19 · 次晨睁眼 · 10 s
合 Return · 空镜起 · 下摇到特写

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖金晨光映深褐木色。第二天清晨，小亭的飞檐和深色的木梁，檐外是拂晓的天空，亭里是深色的木地板。一只优雅的白狐，通身雪白，毛又厚又蓬松，琥珀色的眼睛，身后一大簇蓬松的白尾巴像羽扇一样展开，脖子上系着一条长长的薄纱飘带。它蜷睡在一片米白色的衣摆旁。先是金色的晨光照在亭檐上，接着光慢慢往下移，照到白狐的身上，最后白狐睁开眼睛，抬起头，耳朵竖起，望向画面右边，停住不动。镜头从亭檐开始，跟着晨光缓慢向下摇，停稳在白狐脸部的特写，一个连续镜头。晨光里有细小的浮尘，飘带的一端在风里轻轻动。声音：清晨的鸟鸣，木头轻微的吱呀声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

## V20 · 再上路 · 15 s
合 Return · 中景 · 拉到远景

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖金日出映青蓝山色。日出时分，一道长长的山脊通向远方，前面是层层叠叠的青蓝色群山和金色的云海，山脊上长着一棵老松。一位高个子的年轻男子，头顶挽着小发髻，插一支金簪，长长的黑发披在背后，穿米白色层叠的宽袖长袍，外罩一层薄纱，系浅绿色腰带，肩后只剩一条长长的薄纱飘带，脚穿白色软靴。一只优雅的白狐，通身雪白，毛又厚又蓬松，琥珀色的眼睛，身后一大簇蓬松的白尾巴像羽扇一样展开，脖子上系着一条长长的薄纱飘带。男子在左，白狐在右，都背对镜头，并肩沿着山脊走向画面右前方。先是他们一起往前走，接着白狐抬头看了他一眼，他低头看了看它，最后他们继续走向群山，两个身影在山脊上变得很小，没有走出画面，镜头停住，只有云海慢慢流动。镜头从他们背后的中景开始，缓慢向后拉远并微微升高，露出整道山脊、群山和初升的太阳，最后停稳，一个连续镜头。白狐脖子上的飘带和他的飘带一起向右飘动，金光铺满云海。声音：山风，远处一声鹤鸣，轻轻的脚步声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。
```

---

## What to look for
- **Finished actions:** does each clip complete its steps before it ends?
- **The held ending:** do the last one to two seconds stay still enough to cut on?
- **Direction:** left to right when together; the fox right to left in V14 and in from the right in V15.
- **The streamer:** two on him to V11, then one; in the fox's mouth V13 to V16; on the fox's neck from V17.
- **The man across clips:** robe, hair and sash close enough at a distance.
- **No voices** in any clip.
