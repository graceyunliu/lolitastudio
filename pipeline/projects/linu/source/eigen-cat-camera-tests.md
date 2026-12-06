# 《狸奴不出门》 camera tests: ten 15-second cat prompts, one camera technique each

Made 2026-11-22. A second batch for the cat series. Each clip has more going on (four or five small actions in order, enough to fill 15 seconds) and each tests one camera technique from the 16-move vocabulary in `kb/craft/camera-moves.md`. The point is to find out which moves Eigen can do. Nothing here has been run yet.

## How these are built
- **One move per shot,** as the knowledge base says. Each prompt names the move in plain words with its direction, speed, and where the framing starts and ends.
- **Actions in order.** Tonight's comparison showed that "先是…接着…然后…最后…" gets performed step by step. Eigen has been giving each action roughly 2.5 to 3 seconds, so five steps should fill 15.
- **Same cat, same look.** The cat line and the style line are unchanged from the first batch, so these sit in the same series.
- **Dark or colorful behind the cat.** A white animal on a pale background came out tinted grey in earlier clips.
- **Nothing moves through the cat.** Moving objects are kept beside it.

## Settings
eigen_h3, 9:16, 15 seconds, random seed, expansion off (try on for any that fail).

## The ten tests

| Shot | Camera technique | Risk in the knowledge base |
|---|---|---|
| K01 | 跟拍 tracking, from the side | Moderate |
| K02 | 跟拍 follow, from behind | Moderate |
| K03 | 推镜 dolly in | Safe |
| K04 | 拉镜 dolly out | Moderate |
| K05 | 摇镜 pan | Moderate |
| K06 | 倾斜 tilt up | Safe |
| K07 | 升镜 crane up | Establishing |
| K08 | 降镜 crane down | Establishing |
| K09 | 环绕 arc, about 90° | High |
| K10 | 主观视角 POV at cat height | Safe if allowed |

Not included: whip pan, dolly zoom, handheld and speed changes. The knowledge base says to do shake and speed ramps in the edit, and the other two are for shock moments that don't suit this series.

---

## K01 · 侧面跟拍 · 廊下散步
```
手绘 2D 动画，柔和水彩质感，温柔线条，暖黄灯笼光映深蓝夜色。夜晚，一条长长的中式木廊，深色的木地板和廊柱，廊檐下每隔几步挂着一盏纸灯笼，廊外是暗绿的竹丛。一只小小的白猫，通身雪白，只有一条尾巴是纯黑的，圆脸，琥珀色眼睛。中景，镜头在猫的侧面，与猫同高。先是猫从画面左侧沿着木廊向右慢慢走，接着它停下来，抬头看了一眼头顶的灯笼，然后继续往前走，经过第二盏灯笼时尾巴高高竖起，最后它在一根廊柱旁坐下，舔了舔前爪。镜头从侧面跟着猫向右平稳移动，速度和猫的步子一样，猫始终在画面中间，猫停下时镜头也停下，一个连续镜头。灯笼在风里轻轻摇，暖光一段一段扫过白毛。声音：猫爪踩在木板上的轻响，风吹竹叶，灯笼轻轻的吱呀声，没有人声。
```

## K02 · 背后跟拍 · 穿过月洞门
```
手绘 2D 动画，柔和水彩质感，温柔线条，暖金夕阳映深绿园色。黄昏，一座中式园林，一道白墙上开着圆形的月洞门，门内是一条青石小路，两旁是深绿的芭蕉和太湖石，尽头有一座小亭子。一只小小的白猫，通身雪白，只有一条尾巴是纯黑的，圆脸，琥珀色眼睛。镜头在猫的身后，略高于猫，能看到它的背和竖起的尾巴。先是猫沿着石路朝月洞门走去，接着它跨过门槛，穿过月洞门，然后在门内停了一下，左右看了看，再沿着小路继续走，最后在一块太湖石前停下，回头望了一眼镜头。镜头从背后跟着猫平稳向前移动，保持同样的距离，跟着它一起穿过月洞门，猫停下时镜头也停下，一个连续镜头。夕阳从门里照出来，芭蕉叶在风里轻轻晃。声音：猫爪踩在石板上的细响，风吹芭蕉，远处几声鸟叫，没有人声。
```

## K03 · 推镜 · 窗边洗脸
```
手绘 2D 动画，柔和水彩质感，温柔线条，暖金晨光映深棕木色。清晨，一间中式旧屋，一扇木格窗，窗下一张深色的木榻，榻上一只蒲团，旁边的小几上一只青瓷茶杯冒着热气。一只小小的白猫，通身雪白，只有一条尾巴是纯黑的，圆脸，琥珀色眼睛，坐在蒲团上。先是猫打了一个大大的哈欠，接着它抬起一只前爪舔了舔，然后用这只爪子从耳后往前慢慢洗脸，洗了两下，再放下爪子抖了抖耳朵，最后它眯起眼睛，面朝着窗外的晨光。镜头从能看到整张木榻和窗户的中景开始，非常缓慢地向前推近，全程匀速，到最后停在猫的脸部特写，一个连续镜头。晨光斜照在白毛上，茶杯的热气慢慢升起，光里有细小的浮尘。声音：远处的鸟叫，猫舔毛的细响，木头轻微的吱呀，没有人声。
```

## K04 · 拉镜 · 雪夜的窗
```
手绘 2D 动画，柔和水彩质感，温柔线条，暖橙炉火映深蓝雪夜。下雪的夜晚，一间中式旧屋的里面，深色的木地板，一只陶火盆里炭火正红，火盆旁一块厚毛毡，身后一扇大大的木格窗，窗外深蓝的夜里雪花静静地落，远处有几点人家的灯火。一只小小的白猫，通身雪白，只有一条尾巴是纯黑的，圆脸，琥珀色眼睛，团在毛毡上。先是猫闭着眼睛睡着，身体缓缓起伏，接着它的耳朵动了一下，然后它睁开眼睛，抬起头看了看火盆，再慢慢伸了一个长长的懒腰，最后重新团成一团，把尾巴盖在鼻子上。镜头从猫的脸部特写开始，非常缓慢地向后拉远，全程匀速，逐渐露出火盆、毛毡和整扇落雪的窗，最后停在能看到整个房间的全景，一个连续镜头。炉火忽明忽暗，窗外的雪一直在落。声音：炭火轻轻噼啪，屋外的风，猫细细的呼噜声，没有人声。
```

## K05 · 摇镜 · 走过书案
```
手绘 2D 动画，柔和水彩质感，温柔线条，暖烛光映冷蓝雨色。雨夜，一间中式书房，一张很长的深色木案从画面左边一直伸到右边，案上从左到右依次摆着一摞线装书、一方砚台、一只笔筒、一卷摊开的画和一支点着的蜡烛，身后是一扇雨水顺流而下的花格窗。一只小小的白猫，通身雪白，只有一条尾巴是纯黑的，圆脸，琥珀色眼睛。先是猫从木案的最左端跳上案面，接着它沿着案边向右慢慢走，绕过那摞书，然后在砚台前停下，低头闻了闻，再继续往前走，从笔筒旁边经过，最后在蜡烛旁边坐下，望着烛火。镜头的位置固定不动，只是从左向右缓慢转动，一直把猫留在画面里，一个连续镜头。烛火微微摇曳，雨一直在窗上流，烛光照在白毛上。声音：稳定的雨声，猫爪落在木案上的轻响，蜡烛轻爆，没有人声。
```

## K06 · 上摇 · 柿子树下
```
手绘 2D 动画，柔和水彩质感，温柔线条，暖橙柿子色映深蓝秋空。深秋的傍晚，一座老院子的一角，一棵叶子落尽的老柿子树，深色的树干和枝条上挂满了橙红的柿子，树顶的枝头停着一只喜鹊，身后是深蓝的天和一面深灰的瓦墙。一只小小的白猫，通身雪白，只有一条尾巴是纯黑的，圆脸，琥珀色眼睛，坐在树根旁边。先是猫坐在树下舔了舔前爪，接着树上传来一声喜鹊叫，猫停下来，耳朵竖起，然后它慢慢抬起头，一直往树顶看，尾尖左右摆动，最后树顶的喜鹊歪着头往下看，一片枯叶缓缓飘落。镜头从树根旁的猫开始，在猫抬头的时候跟着它的视线沿树干缓慢向上摇，经过挂满柿子的枝条，最后停在树顶的喜鹊上，一个连续镜头。柿子在风里轻轻晃，晚霞给枝条镶上一圈暖光。声音：喜鹊的叫声，风吹枯枝，一片叶子落地的轻响，没有人声。
```

## K07 · 升镜 · 屋脊上的黄昏
```
手绘 2D 动画，柔和水彩质感，温柔线条，暖橙晚霞映深青瓦色。黄昏，一座江南小镇，一片连着一片的深青色瓦屋顶，白墙黛瓦，一条小河从镇子中间穿过，河上一座石拱桥，家家窗里亮起暖黄的灯，天边是橙红的晚霞。一只小小的白猫，通身雪白，只有一条尾巴是纯黑的，圆脸，琥珀色眼睛，蹲坐在近处一道深青色的屋脊上，背对镜头。先是猫坐在屋脊上望着远处，接着它的尾巴慢慢从左摆到右，然后它转头看了一眼旁边烟囱里升起的炊烟，再转回去，最后几只归巢的鸟从它头顶飞过，它抬头看着鸟飞远。镜头从猫身后的近景开始，缓慢平稳地向上升起，越升越高，逐渐露出整片屋顶、小河、石桥和万家灯火，猫在画面下方变得很小，一个连续镜头。炊烟缓缓升起，河面映着晚霞。声音：远处的人声市井，几声鸟叫，晚风，没有对白。
```

## K08 · 降镜 · 灯笼下的门口
```
手绘 2D 动画，柔和水彩质感，温柔线条，暖红灯笼光映深蓝夜色。元宵节的夜晚，一座老宅的大门口，深色的木门和门楣，门楣上高高挂着一排红灯笼，灯下垂着流苏，门前几级深色的石阶，夜空里有几点远处的灯火。一只小小的白猫，通身雪白，只有一条尾巴是纯黑的，圆脸，琥珀色眼睛，坐在最上面一级石阶上。先是高处的红灯笼在风里轻轻摇晃，流苏摆动，接着镜头降下来看到猫坐在石阶上仰头望着灯笼，然后猫站起来伸了个懒腰，往下走了一级台阶，再坐下，最后它把尾巴绕到脚边，抬头又看了一眼灯笼。镜头从门楣上那排红灯笼的特写开始，缓慢平稳地向下降，经过门楣和木门，最后停在与猫同高的位置，一个连续镜头。灯笼的红光落在白毛和石阶上。声音：远处零星的爆竹声，风吹流苏，猫爪落在石阶上的轻响，没有人声。
```

## K09 · 环绕 · 棋盘旁
```
手绘 2D 动画，柔和水彩质感，温柔线条，暖油灯光映深棕木色。夜晚，一间安静的中式茶室，深色的木地板和木墙，屋子中间一张矮木桌，桌上一盏油灯、一副围棋盘和两只茶杯，墙上挂着一幅山水画。一只小小的白猫，通身雪白，只有一条尾巴是纯黑的，圆脸，琥珀色眼睛，端坐在矮桌旁边的蒲团上，面朝棋盘。先是猫安静地看着棋盘，接着它歪了一下头，然后伸出一只前爪，轻轻碰了一下棋盘边上的一颗黑棋子，再把爪子收回去，最后它舔了舔那只爪子，继续看着棋盘。镜头从猫的正侧面开始，以猫为中心，贴着同样的距离缓慢向右环绕大约四分之一圈，最后停在猫的正面偏侧的位置，全程匀速，一个连续镜头。油灯的火苗轻轻跳动，灯光在白毛和棋子上移动。声音：油灯灯芯轻爆，棋子在木盘上的一声轻响，屋外隐约的虫鸣，没有人声。
```

## K10 · 主观视角 · 猫眼里的池塘
```
手绘 2D 动画，柔和水彩质感，温柔线条，暖晨光映清凉水绿色。初夏的清晨，一座园子里，一片深绿的草丛通向一方小池塘，池里有圆圆的荷叶和一支尖尖的小荷，池边一块深色的青石。这是一只小白猫自己眼睛看到的画面，镜头贴近地面，和猫的眼睛一样高，画面最下方偶尔能看到两只雪白的前爪。先是镜头在高高的草叶之间慢慢向前走，草叶从两边擦过，接着走出草丛，池塘出现在眼前，然后镜头停在池边的青石上，低头看了一眼水里自己的倒影，一张圆圆的白猫脸，再抬起来，最后一只红蜻蜓飞来，落在小荷的尖上，镜头跟着蜻蜓轻轻转过去。全程是猫的第一视角，移动的速度像猫在走路，带着一点点轻微的起伏，一个连续镜头。水面漾着细细的波纹，晨光照在荷叶上。声音：草叶沙沙，几声蛙鸣，细小的水声，蜻蜓翅膀的轻响，没有人声。
```

---

## What to look for
For each clip, three questions:
1. **Did the camera do the named move,** in the right direction, at a steady speed, and stop where asked?
2. **Did the cat do all the steps in order,** and did they fill the 15 seconds, or did it finish early and freeze?
3. **Did the picture hold up while the camera moved:** the cat's shape and tail, the background as new parts came into view, no cut added.

Record the results in the test log at the bottom of `kb/craft/camera-moves.md`, which is still empty.
