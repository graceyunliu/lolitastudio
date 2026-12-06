# 《狸奴不出门》 The Cat Who Stays In: the sleeping-fox prompt, with a cat, plus 10 more

Made 2026-11-22. Grace's Chinese prompt for the fox asleep in the rainy study (Z10) came out well in its hand-painted look, but Eigen could not keep nine tails. The Hangzhou team's creative director and editor agents reviewed that prompt, swapped the fox for a cat, and built ten more scenes on the same recipe. Nothing here has been run yet.

## Why the original worked (the team's reading)
- **The look comes first and is hand-painted.** A 2D watercolor style sidesteps realistic anatomy.
- **The camera never moves.** No camera move and no physics to get wrong.
- **The subject is asleep.** Only a few tiny, unrelated movements: a flame, a tail tip, a page corner.
- **It is an animal.** No human face.

Why the tails failed: the model cannot count, and fluffy tails wrapped around a body overlap into a blur.

## One thing nobody can tell yet
The good take was made while Eigen's prompt expansion was still on. It is now off. So the credit may belong to the prompt's structure, or to the expansion step. The creative director wants to keep the winning wording untouched; the editor wants to drop the lines that were written for the expander ("直接从下方镜头开始", "0 至 15 秒"). The team settled on a comparison: clip 1 is written twice, once in the original structure (1A) and once as a single paragraph in the order Eigen's documentation suggests (1B). Run both on the same seed first, then write the rest in whichever wins. Clips 2 to 11 below use the original structure, since that is the one with a result behind it.

## The cat: 雪里拖枪
One fixed description, pasted unchanged into every prompt: a small cat, pure white all over, with only its tail pure black; a round face; amber eyes. "雪里拖枪" (a spear dragged through snow) is the traditional Chinese name for a white cat with a black tail, usually cited from the 《相猫经》 as quoted in Huang Han's Qing-dynasty 《猫苑》. The black tail also gives the model one tail that is easy to tell from the body.

The editor's rules for cats: say "one tail" and where it lies; tuck the paws under the body; do not mention whiskers (they flicker).

## Settings
eigen_h3, 9:16, 15 seconds each, expansion off, random seed (same seed for 1A and 1B). The loop join is finished in the edit: cut on two frames where the breathing is at the same point and add a short dissolve.

Series name: 《狸奴不出门》 The Cat Who Stays In. One line for the bio: "One small white cat with an ink-black tail, keeping quiet company through the Chinese seasons."

---

## 1A · 书房雨夜 · the original with only the animal changed
Source: Lu You, 《赠猫》 "尽护山房万卷书" (the cat that guards ten thousand books).

```
手绘 2D 动画，竖版 9:16：柔和水彩质感，温柔线条，暖烛光映冷蓝雨色。深夜，一间中式旧书房：一扇圆形花格窗，雨水顺窗而下，窗外竹影摇动；一张低矮木案，摊开一本书、一方砚台、笔筒里几支毛笔，一支蜡烛。
猫：一只小小的白猫，通身雪白，只有一条尾巴是纯黑的，圆脸，蜷睡在摊开的书上，爪子收在身下，那条黑尾巴绕在身前。
音效：稳定的雨声、风中竹叶、蜡烛轻爆、缓慢沉睡的呼吸。无配乐，无人声。
直接从下方镜头开始。不要建立镜头。
一个连续的固定机位镜头，0 至 15 秒，无剪辑，无运镜：猫睡着，身体缓缓起伏。烛火微微摇曳。黑色的尾尖轻甩一下。一只耳朝远方一声闷雷的方向一抖。一页纸角被风吹起又落下。最后一帧与第一帧完全吻合，形成无缝循环。
```

## 1B · 书房雨夜 · the same scene as one paragraph (comparison)
```
手绘 2D 动画，柔和水彩质感，温柔线条，暖烛光映着冷蓝的雨色。深夜的中式旧书房里，一只小小的白猫蜷睡在木案上一本摊开的书上，通身雪白，只有一条尾巴是纯黑的，圆脸，爪子收在身下，黑尾巴绕在身前。案上还有一方砚台、一筒毛笔和一支蜡烛，后面是一扇圆形花格窗，雨水顺窗而下，窗外竹影摇动。先是猫的身体随呼吸缓缓起伏，接着黑色的尾尖轻甩一下，一只耳朵朝远处的闷雷一抖，最后一页纸角被风吹起又落下，一切回到安静。镜头固定不动，一个连续镜头。烛火微微摇曳，在书页和白毛上投下暖光。声音：稳定的雨声，风中的竹叶，蜡烛轻爆，缓慢的呼吸，没有人声。
```

---

## 2 · 风雨夜，火盆边
Source: Lu You, 《十一月四日风雨大作》 "溪柴火软蛮毡暖，我与狸奴不出门". This line gives the series its name.

```
手绘 2D 动画，竖版 9:16：柔和水彩质感，温柔线条，暖橙火光映冷蓝夜色。风雨交加的冬夜，一间山村小屋：纸糊的木格窗被风吹得微微鼓动，一只陶火盆里柴火正红，火盆边铺着一块厚厚的毛毡，旁边放着一把茶壶。
猫：一只小小的白猫，通身雪白，只有一条尾巴是纯黑的，圆脸，侧卧在毛毡上睡着，爪子收在身下，那条黑尾巴绕在身前。
音效：屋外的风雨声、柴火噼啪、窗纸轻响、缓慢沉睡的呼吸。无配乐，无人声。
直接从下方镜头开始。不要建立镜头。
一个连续的固定机位镜头，0 至 15 秒，无剪辑，无运镜：猫睡着，身体缓缓起伏。火盆里迸出一点火星，慢慢熄灭。窗纸随风鼓动一下。一只耳朵朝风声的方向一抖。茶壶口冒着细细的白气。最后一帧与第一帧完全吻合，形成无缝循环。
```

## 3 · 谷雨，牡丹花下
Source: the Song-dynasty painting 《富贵花狸图》 (a cat beneath peonies).

```
手绘 2D 动画，竖版 9:16：柔和水彩质感，温柔线条，暖金午后阳光映淡粉花色。暮春午后，一座中式庭院的一角：一丛盛开的粉色牡丹，一块太湖石，青砖地面上落着几片花瓣。
猫：一只小小的白猫，通身雪白，只有一条尾巴是纯黑的，圆脸，琥珀色眼睛，端坐在牡丹花下，仰头看着花，那条黑尾巴绕在脚边。
音效：远近的鸟鸣、微风拂过花叶、一只蜜蜂的嗡嗡声。无配乐，无人声。
直接从下方镜头开始。不要建立镜头。
一个连续的固定机位镜头，0 至 15 秒，无剪辑，无运镜：猫安静地仰头坐着。一片花瓣缓缓飘落，落在它的头顶，它轻轻抖了一下耳朵。牡丹在微风里轻轻摇动。黑色的尾尖慢慢摆了一下。最后一帧与第一帧完全吻合，形成无缝循环。
```

## 4 · 春日石阶，一只蝴蝶
Source: the folk motif 猫蝶 (cat and butterfly), a pun on 耄耋, a wish for long life.

```
手绘 2D 动画，竖版 9:16：柔和水彩质感，温柔线条，暖黄春日阳光映浅绿草色。春日午后，一段长着青苔的旧石阶，石缝里开着几朵小黄花，阶旁一丛兰草。
猫：一只小小的白猫，通身雪白，只有一条尾巴是纯黑的，圆脸，琥珀色眼睛，趴在石阶上，下巴贴着前爪，眼睛盯着面前的一只白色蝴蝶，那条黑尾巴平放在身后。
音效：轻柔的风声、草叶沙沙、远处的鸟叫。无配乐，无人声。
直接从下方镜头开始。不要建立镜头。
一个连续的固定机位镜头，0 至 15 秒，无剪辑，无运镜：蝴蝶停在一朵小黄花上，翅膀缓缓开合。猫的眼睛跟着它，黑色的尾尖左右慢慢摆动。蝴蝶飞起，绕了一小圈，又落回同一朵花上。兰草在风里轻轻晃动。最后一帧与第一帧完全吻合，形成无缝循环。
```

## 5 · 初夏小池，蜻蜓
Source: Yang Wanli, 《小池》 "小荷才露尖尖角，早有蜻蜓立上头".

```
手绘 2D 动画，竖版 9:16：柔和水彩质感，温柔线条，暖晨光映清凉水绿色。初夏的清晨，一方小小的池塘：水面上几片圆圆的荷叶，一支还没展开的尖尖小荷，池边一块平整的青石。
猫：一只小小的白猫，通身雪白，只有一条尾巴是纯黑的，圆脸，琥珀色眼睛，趴在池边的青石上，看着那支小荷，那条黑尾巴垂在石头边。
音效：几声蛙鸣、细小的流水声、蜻蜓翅膀的轻响。无配乐，无人声。
直接从下方镜头开始。不要建立镜头。
一个连续的固定机位镜头，0 至 15 秒，无剪辑，无运镜：一只红蜻蜓落在小荷的尖上，翅膀轻轻颤动。水面漾开一圈细细的波纹。猫歪了一下头，黑色的尾尖轻轻一甩。蜻蜓飞起一点，又落回尖上。最后一帧与第一帧完全吻合，形成无缝循环。
```

## 6 · 梅雨夜，棋盘旁
Source: Zhao Shixiu, 《约客》 "有约不来过夜半，闲敲棋子落灯花".

```
手绘 2D 动画，竖版 9:16：柔和水彩质感，温柔线条，暖油灯光映冷蓝雨色。梅雨时节的深夜，一间临窗的小屋：窗外雨帘不断，窗内一张木桌，桌上一盏油灯，一副围棋盘，盘上散着几颗黑白棋子，旁边两只没动过的茶杯。
猫：一只小小的白猫，通身雪白，只有一条尾巴是纯黑的，圆脸，琥珀色眼睛，蹲坐在棋盘旁边，那条黑尾巴绕在脚边。
音效：连绵的雨声、远处的蛙声、棋子轻碰棋盘的一声脆响、灯芯轻爆。无配乐，无人声。
直接从下方镜头开始。不要建立镜头。
一个连续的固定机位镜头，0 至 15 秒，无剪辑，无运镜：猫看着棋盘，伸出一只前爪，轻轻碰了一下一颗黑棋子，棋子挪了一格，它把爪子收回去。油灯的灯花轻轻落下一点。窗外的雨一直在下。最后一帧与第一帧完全吻合，形成无缝循环。
```

## 7 · 七夕，晒书
Source: the old custom of airing books in the sun on the seventh day of the seventh month.

```
手绘 2D 动画，竖版 9:16：柔和水彩质感，温柔线条，暖白盛夏阳光映浓绿树荫。盛夏的晴日，一个安静的小院：一张竹席铺在地上，席上摊着一排排线装旧书，一棵大树的影子落在书上。
猫：一只小小的白猫，通身雪白，只有一条尾巴是纯黑的，圆脸，团成一团睡在一摞晒暖的书上，爪子收在身下，那条黑尾巴绕在身前。
音效：远处的蝉鸣、书页被风翻动的轻响、树叶沙沙。无配乐，无人声。
直接从下方镜头开始。不要建立镜头。
一个连续的固定机位镜头，0 至 15 秒，无剪辑，无运镜：猫睡着，身体缓缓起伏。风把旁边一本书的书页翻过去一页，又翻回来。树影在书上轻轻晃动。猫的一只耳朵抖了一下。最后一帧与第一帧完全吻合，形成无缝循环。
```

## 8 · 中秋，檐下望月
Source: the Mid-Autumn custom of watching the moon.

```
手绘 2D 动画，竖版 9:16：柔和水彩质感，温柔线条，暖黄灯笼光映清冷银白月色。中秋的夜晚，一座老屋的屋檐下：木廊上挂着一盏纸灯笼，廊边一棵开满小黄花的桂花树，天上一轮又大又圆的满月。
猫：一只小小的白猫，通身雪白，只有一条尾巴是纯黑的，圆脸，背对镜头端坐在木廊边上，仰头望着月亮，那条黑尾巴垂在廊沿外。
音效：秋夜的虫鸣、微风、桂花落在木板上的细响。无配乐，无人声。
直接从下方镜头开始。不要建立镜头。
一个连续的固定机位镜头，0 至 15 秒，无剪辑，无运镜：猫安静地望着月亮。一小片薄云慢慢从月亮前飘过。几朵桂花飘落下来。垂着的黑色尾尖轻轻摆动。灯笼在风里微微摇晃。最后一帧与第一帧完全吻合，形成无缝循环。
```

## 9 · 雪晨，墙角梅花
Source: Wang Anshi, 《梅花》 "墙角数枝梅，凌寒独自开".

```
手绘 2D 动画，竖版 9:16：柔和水彩质感，温柔线条，暖粉晨光映冷白雪色。下雪的清晨，一处白墙黛瓦的墙角：几枝红梅从墙边斜伸出来，枝上积着薄雪，地上一层新雪，没有脚印。
猫：一只小小的白猫，通身雪白，只有一条尾巴是纯黑的，圆脸，琥珀色眼睛，蹲坐在梅枝下的雪地里，那条黑尾巴卷在身边，在雪地上格外显眼。
音效：雪落的细微声响、枝头积雪滑落的一声轻响、远处一声鸟叫。无配乐，无人声。
直接从下方镜头开始。不要建立镜头。
一个连续的固定机位镜头，0 至 15 秒，无剪辑，无运镜：雪花缓缓飘落。猫呼出一小团白气。一小团雪从梅枝上滑落，掉在它身旁，它转头看了一眼，又转回来。一片红色的花瓣落在雪上。最后一帧与第一帧完全吻合，形成无缝循环。
```

## 10 · 元宵，兔子灯
Source: the Lantern Festival custom of rabbit lanterns.

```
手绘 2D 动画，竖版 9:16：柔和水彩质感，温柔线条，暖红灯笼光映深蓝夜色。元宵节的夜晚，一条老宅的木廊下：廊柱边放着一盏白纸糊的兔子灯，灯里烛光透亮，灯下垂着红色的流苏，远处的夜空里有几点别家的灯火。
猫：一只小小的白猫，通身雪白，只有一条尾巴是纯黑的，圆脸，琥珀色眼睛，蹲坐在兔子灯前，歪着头看它，那条黑尾巴绕在脚边。
音效：远处零星的爆竹声、风吹流苏的轻响、烛火轻爆。无配乐，无人声。
直接从下方镜头开始。不要建立镜头。
一个连续的固定机位镜头，0 至 15 秒，无剪辑，无运镜：兔子灯里的烛光轻轻跳动，把猫的白毛映成暖色。流苏在风里摆动。猫伸出鼻子凑近闻了闻灯，又坐回去。黑色的尾尖轻轻一甩。最后一帧与第一帧完全吻合，形成无缝循环。
```

## 11 · 冬至，窗边的阳光
Source: the winter solstice, the shortest day of the year. (Added to bring the set to ten new scenes; the creative director's list had nine beyond the study.)

```
手绘 2D 动画，竖版 9:16：柔和水彩质感，温柔线条，暖金冬日阳光映淡蓝阴影。冬日的午后，一间中式旧屋的窗边：一扇木格窗，一道斜斜的阳光照在窗下的木榻上，榻上一只蒲团，旁边的小几上一盆水仙开着白花。
猫：一只小小的白猫，通身雪白，只有一条尾巴是纯黑的，圆脸，团成一团睡在蒲团上的那一小块阳光里，爪子收在身下，那条黑尾巴绕在身前。
音效：安静的屋内底噪、远处隐约的人声市井、木头轻微的吱呀声、缓慢沉睡的呼吸。无配乐，无人声。
直接从下方镜头开始。不要建立镜头。
一个连续的固定机位镜头，0 至 15 秒，无剪辑，无运镜：猫睡着，身体缓缓起伏。阳光里的细小浮尘慢慢飘动。水仙的叶子轻轻晃了一下。猫在睡梦里伸了一下前爪，又收回去。最后一帧与第一帧完全吻合，形成无缝循环。
```

---

## What to look for
- **The tail:** one tail, black, in every clip. If two tails or an extra ear appear, that take is out.
- **Same cat:** round face, all white, black tail across all eleven.
- **The look:** does the watercolor style hold now that expansion is off? Compare 1A with the fox clip made earlier.
- **1A against 1B:** which wording gives the better picture on the same seed.
- **Camera:** it should not move at all.
