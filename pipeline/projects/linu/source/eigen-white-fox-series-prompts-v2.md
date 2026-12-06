# 《有狐绥绥》 A White Fox, Long Ago: eleven prompts (second version)

Revised 2026-11-22 after the first two fox clips came out worse than the cats and worse than the original sleeping fox. Grace picked the original fox clip (rainy study, asleep on the book) as the look she likes most. This version aims every prompt at that look. Nothing in this version has been run yet.

## What went wrong in the first version
One frame from each clip was compared side by side, then the Hangzhou creative director agent diagnosed it. Most likely causes first:

1. **The fox was described by its anatomy.** "吻部细长、耳朵尖而直立" pushed the model toward a realistic adult wild fox, with dark legs and ear tips. The original said only small, silver-white, fluffy, curled up asleep.
2. **It was awake and standing,** which exposes long legs and eyes.
3. **White on a pale background.** In mist or snow the model tinted the animal to separate it. The cat in the snow scene turned into a grey tabby for the same reason.
4. **"墨线勾边" in the style line** brought thick black outlines and flat color.
5. **Grey light words** ("冷灰晨光", "薄雾") drained the color.
6. Expansion being off is a minor factor: the cats were made with it off and look fine.

## The look to hit
From the clip Grace chose: a round baby fox with thick fluffy fur, curled up with its eyes closed, pure white, soft thin lines, set against dark wood and warm candlelight with cool blue rain light behind.

## The rules for this version
- **Fox line,** pasted unchanged into every prompt. It keeps the original wording ("小小的白狐", "银色毛发", "蓬松") and adds only what guards against the faults above:

> 一只小小的幼年白狐，银白色的毛又厚又蓬松，身体圆滚滚的，耳朵、四肢和尾巴都和身体一样雪白，只有一条又大又蓬松的白尾巴。

- **Style line** back to the original recipe: "手绘 2D 动画，柔和水彩质感，温柔线条", then one warm and one cool color.
- **Background:** dark or richly colored behind the fox. Snow and mist only in the distance.
- **Pose:** curled up or lying down, legs tucked under or covered by the tail, close to the camera. When awake, only the head, ears or tail move.
- **Light:** one warm light source near the fox, cool surroundings.

## Settings
eigen_h3, 9:16, 10 seconds, fixed camera. F00 is the control: run it with seed 2009763550, once with expansion on (how the original was made) and once with it off.

---

## F00 · 雨夜书房 · the original prompt with one tail (control)
The original wording and structure, changed only where it must be: one tail, and the page-corner line removed because the page passed through the animal.

```
手绘 2D 动画，竖版 9:16：柔和水彩质感，温柔线条，暖烛光映冷蓝雨色。深夜，一间中式旧书房：一扇圆形花格窗，雨水顺窗而下，窗外竹影摇动；一张低矮木案，摊开一本书、一方砚台、笔筒里几支毛笔，一支蜡烛。
狐：一只小小的白狐，银色毛发，一条又大又蓬松的白尾巴，蜷睡在摊开的书上，尾巴裹住身体。
音效：稳定的雨声、风中竹叶、蜡烛轻爆、缓慢沉睡的呼吸。无配乐，无人声。
直接从下方镜头开始。不要建立镜头。
一个连续的固定机位镜头，0 至 10 秒，无剪辑，无运镜：狐睡着，身体缓缓起伏。烛火微微摇曳。尾尖轻甩一下。一只耳朝远方一声闷雷的方向一抖。最后一帧与第一帧完全吻合，形成无缝循环。
```

## F01 · 淇水石梁
Source: 《诗经·卫风·有狐》 "有狐绥绥，在彼淇梁". Now at dusk, lying down, with dark reeds behind.

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖金夕阳映深绿水色。黄昏，一条安静的河，河上横着一道深色的旧石梁，身后是一片浓密的暗绿芦苇，水面映着最后一点金光。一只小小的幼年白狐，银白色的毛又厚又蓬松，身体圆滚滚的，耳朵、四肢和尾巴都和身体一样雪白，只有一条又大又蓬松的白尾巴。它趴卧在石梁上，离镜头很近，四肢收在身下，尾巴裹在身边。先是它闭着眼睛，身体随呼吸缓缓起伏，接着抬起头，朝水面看了一眼，最后把下巴搁回前爪上。镜头固定不动，一个连续镜头。芦苇在风里轻轻摇动，石梁下的河水缓缓流过，夕阳给白毛镶上一圈暖光。声音：潺潺的流水，芦苇沙沙，远处一声水鸟，没有人声。
```

## F02 · 风雪柴门
Source: 刘长卿《逢雪宿芙蓉山主人》 "柴门闻犬吠，风雪夜归人". Now facing the camera on a dark doorsill, with the snow kept in the distance.

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖黄灯光映深蓝雪夜。下雪的夜晚，山里一间茅屋的门口，深色的旧木门半开着，屋里的灯光暖暖地照出来，门槛是一块深色的厚木头，屋檐挡住了雪，远处的夜色里雪花静静地落。一只小小的幼年白狐，银白色的毛又厚又蓬松，身体圆滚滚的，耳朵、四肢和尾巴都和身体一样雪白，只有一条又大又蓬松的白尾巴。它面朝镜头蜷卧在门槛上，离镜头很近，四肢收在身下，尾巴绕在身前。先是它闭着眼睛，身体随呼吸缓缓起伏，接着一只耳朵朝门外的风声轻轻一抖，最后把鼻尖埋进尾巴里。镜头固定不动，一个连续镜头。屋里的灯影微微晃动，远处的雪不停地落，暖光照在白毛上。声音：屋外的风声，落雪的细响，远处一声犬吠，没有人声。
```

## F03 · 寒夜茶寮
Source: 杜耒《寒夜》 "寒夜客来茶当酒，竹炉汤沸火初红".

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖红炉火映深蓝夜色。寒冷的夜晚，一间简朴的茶寮，深色的木地板上放着一只竹编外壳的小茶炉，炉里炭火正红，炉上坐着一把陶壶，壶口冒着白汽，旁边的矮几上摆着两只茶盏。一只小小的幼年白狐，银白色的毛又厚又蓬松，身体圆滚滚的，耳朵、四肢和尾巴都和身体一样雪白，只有一条又大又蓬松的白尾巴。它团成一团睡在离茶炉一步远的深色草席上，离镜头很近，尾巴盖着鼻尖。先是它的身体随呼吸缓缓起伏，接着一只耳朵朝水壶的方向轻轻一抖，最后又安静下来。镜头固定不动，一个连续镜头。壶口的白汽一直在升，炉火忽明忽暗，火光映在白毛上。声音：水将沸的细响，炭火轻轻噼啪，没有人声。
```

## F04 · 板桥霜晨
Source: 温庭筠《商山早行》 "鸡声茅店月，人迹板桥霜". Now before dawn under a deep blue sky, lying on dark planks, with the frost kept in the distance.

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖黄窗灯映深蓝拂晓天色。天还没亮的深秋拂晓，山路边一家茅草顶的小客店，一扇小窗透出暖黄的灯光，店前一道深色的旧木板桥，远处的桥头结着一点白霜，深蓝的天上挂着一弯残月。一只小小的幼年白狐，银白色的毛又厚又蓬松，身体圆滚滚的，耳朵、四肢和尾巴都和身体一样雪白，只有一条又大又蓬松的白尾巴。它趴卧在桥板上，离镜头很近，四肢收在身下，尾巴裹在身边。先是它闭着眼睛，身体随呼吸缓缓起伏，接着远处传来一声鸡鸣，它抬起头，耳朵转向声音的方向，最后又慢慢趴下。镜头固定不动，一个连续镜头。窗里的灯影微微晃动，店门口的布幌在风里轻轻摆。声音：远处一声鸡鸣，微风，木板轻轻的吱呀，没有人声。
```

## F05 · 首丘
Source: 屈原《九章·哀郢》 "鸟飞反故乡兮，狐死必首丘". The caption should speak only of homesickness.

```
手绘 2D 动画，柔和水彩质感，温柔线条，橙红晚霞映深绿草色。黄昏，一面长满深绿长草的山坡，远处是一座圆圆的小山丘，丘后是一大片橙红的晚霞，几只归巢的鸟慢慢飞过。一只小小的幼年白狐，银白色的毛又厚又蓬松，身体圆滚滚的，耳朵、四肢和尾巴都和身体一样雪白，只有一条又大又蓬松的白尾巴。它卧在近处的深绿草丛里，离镜头很近，身体朝着那座山丘，四肢收在身下，尾巴裹在身边。先是它抬着头望向山丘，接着慢慢把头搁在前爪上，最后闭上眼睛。镜头固定不动，一个连续镜头。长草像波浪一样在风里起伏，晚霞给白毛镶上一圈暖光。声音：风吹过草坡，远处几声鸟叫，没有人声。
```

## F06 · 古寺晨钟
Source: 常建《题破山寺后禅院》.

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖金晨光映深棕木色。春天的清晨，一座山中古寺的木廊下，深色的旧木地板和廊柱，廊外一树开着的花，廊边立着一只小石香炉，炉里升起一缕青烟。一只小小的幼年白狐，银白色的毛又厚又蓬松，身体圆滚滚的，耳朵、四肢和尾巴都和身体一样雪白，只有一条又大又蓬松的白尾巴。它趴卧在廊下的木地板上，离镜头很近，离香炉几步远，四肢收在身下，尾巴裹在身边。先是它张嘴打了一个小小的哈欠，接着远处传来钟声，它把一只耳朵转向钟声的方向，最后眯起眼睛。镜头固定不动，一个连续镜头。一道晨光斜照在木地板和白毛上，香炉的青烟慢慢升起，偶尔落下一片花瓣。声音：悠长的寺钟，几声鸟鸣，没有人声。
```

## F07 · 夜泊
Source: 张继《枫桥夜泊》 "姑苏城外寒山寺，夜半钟声到客船".

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖橙渔灯映深蓝夜色。深秋的半夜，一条安静的河，岸边泊着一只带深色竹篷的小木船，船头挂着一盏小小的渔灯，远处的水面上有另一点渔火，岸上是枫树的暗影。一只小小的幼年白狐，银白色的毛又厚又蓬松，身体圆滚滚的，耳朵、四肢和尾巴都和身体一样雪白，只有一条又大又蓬松的白尾巴。它团成一团睡在船篷顶上，就在渔灯旁边，离镜头很近，尾巴盖着鼻尖。先是它的身体随呼吸缓缓起伏，接着远处传来一声钟响，它的耳朵动了一下，最后继续沉睡。镜头固定不动，一个连续镜头。渔灯的光在水里轻轻摇晃，水面的波纹一圈圈荡开，暖光照在白毛上。声音：水轻轻拍着船身，远处一声悠长的钟，没有人声。
```

## F08 · 雨夜书斋
Source: the scholar's-study foxes of 《聊斋志异》. The same room as F00, with the fox on a cushion beside the desk.

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖烛光映冷蓝雨色。深夜的中式旧书斋，一扇圆形花格窗，雨水顺窗而下，窗外竹影摇动；窗下一张深色的低矮木案，案上摊着一本书、一方砚台、一筒毛笔和一支点着的蜡烛。一只小小的幼年白狐，银白色的毛又厚又蓬松，身体圆滚滚的，耳朵、四肢和尾巴都和身体一样雪白，只有一条又大又蓬松的白尾巴。它团成一团睡在木案上、蜡烛旁边的一块深色软垫上，离镜头很近，尾巴裹住身体。先是它的身体随呼吸缓缓起伏，接着远处一声闷雷，它的一只耳朵抖了一下，最后尾尖轻轻一动，又安静下来。镜头固定不动，一个连续镜头。烛火微微摇曳，雨一直顺着窗格往下流，烛光照在白毛上。声音：稳定的雨声，风中的竹叶，蜡烛轻爆，缓慢的呼吸，没有人声。
```

## F09 · 午后药铺
Source: everyday life in an old town; no literary source.

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖金斜阳映深棕木色。晴朗的午后，一间老药铺，一张深色的旧木柜台，身后是一整面带小抽屉的深色药柜，柜台的另一头放着一杆小铜秤和几包用纸包好的药，屋檐下挂着一只小风铃。一只小小的幼年白狐，银白色的毛又厚又蓬松，身体圆滚滚的，耳朵、四肢和尾巴都和身体一样雪白，只有一条又大又蓬松的白尾巴。它趴卧在柜台上，离镜头很近，四肢收在身下，尾巴裹在身边。先是它抬起鼻子在空气里嗅了嗅，接着歪了一下头，最后舒服地眯起眼睛，把下巴搁在前爪上。镜头固定不动，一个连续镜头。一道阳光斜照在柜台和白毛上，光里的细小浮尘慢慢飘动，檐下的风铃轻轻转。声音：风铃清脆的轻响，远处一下一下的捣药声，没有人声。
```

## F10 · 青丘望月
Source: 《山海经·南山经》, the mountain of Qingqiu, home of the fox.

```
手绘 2D 动画，柔和水彩质感，温柔线条，暖黄月光映深蓝夜空。月夜，一座高山的山顶，一块深色的大岩石，岩边斜伸出一棵老松的暗影，深蓝的夜空里一轮又大又圆的暖黄满月，几缕薄云慢慢飘过。一只小小的幼年白狐，银白色的毛又厚又蓬松，身体圆滚滚的，耳朵、四肢和尾巴都和身体一样雪白，只有一条又大又蓬松的白尾巴。它蜷卧在岩石上，离镜头很近，四肢收在身下，尾巴裹在身边。先是它闭着眼睛，身体随呼吸缓缓起伏，接着抬起头望向月亮，最后把尾巴往身前拢了拢。镜头固定不动，一个连续镜头。云从月亮前缓缓飘过，松枝在风里轻轻摇动，月光把白毛的边缘照得发亮。声音：松林里的风声，远处夜鸟的一声叫，没有人声。
```

---

## What to look for
- **Baby proportions:** round body, fluffy, not a long-legged adult fox.
- **White everywhere:** legs, ears and tail the same white as the body.
- **One tail.**
- **The fox large in the frame,** against a dark or colorful background.
- **Soft thin lines,** not thick black outlines.
- **F00 with expansion on against off:** how much of the original look came from the expansion step.
