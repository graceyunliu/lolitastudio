# 一镜到底 flythrough tests (Eigen), round 2

Studio project **Eigen 一镜到底** (folder `feixing`). Round 2, 2026-11-23, after Grace's notes: the aerial motion was flat, and the landscapes repeated the same buildings. Reviewed by the cinematographer, production designer, creative director and research strategist (their notes are in the project's source folder). Eigen only.

## What changed and why

- **Camera:** every shot now chases a guide (a swallow, the crane, a river, a petal) instead of pushing forward. Speed comes from one named object passing close to the lens, with a slow, fast, slow curve. Each shot has one height change, one gap to fly through early, and an off-centre landing. The words 平稳 and 缓缓 are gone, and the 2 s hold is now about 1 s.
- **Scenery:** one dynasty and one real city per shot, so the set reads as different worlds. Each beat passes a different zone with a few named, different things. Banned the words that make Eigen copy one building: 层层叠叠, 挂满, 两侧, 两排, 中轴, 正中, 整座.
- **Fixes:** dropped 人物和动物都不再动 (it seems to invite animals) and added an explicit no-animals line. No fire words or counting words. The `camera` field is clean Chinese, since Studio puts it at the front of the prompt.
- **Research warning:** MiniMax's own guide (Eigen is distilled from MiniMax H3) says one main direction per clip and warns that geometry drifts after 4 to 6 s. If a full 15 s flight breaks, the fallback is two 7 s flights joined by a hidden cut through cloud, mist or a dark arch.

| Shot | Idea | Camera | Notes |
|---|---|---|---|
| F01 | 云洞俯冲 · 唐长安 | 大远景 · 穿云俯冲 · 沿河转弯 | Tang Chang'an instead of a generic palace (grey roofs with green glaze, not the yellow Forbidden City). Camera: dive through a cloud hole, follow the river with a right bank, land off-centre at a three-quarter view. New words: 俯冲, 一头扎进, 拉平, 侧身转弯, 几乎擦着镜头, 先慢后快. |
| F02 | 追燕入城 · 宋平江 | 低空 · 贴水追燕 · 拉起 | Song Suzhou, and the whole route stays on the water (the old F02 jumped from canal to street). Follows a swallow from behind, the move that worked in K02, instead of 第一人称. One gap: the dark water gate. New words: 钻过, 一闪而过, 擦着镜头, 拉起. |
| F03 | 瑞鹤落吻 · 北宋汴京 | 背后跟拍 · 白鹤俯冲 · 落吻 | Northern Song Kaifeng, landing on the gate's roof ornament like 宋徽宗's 瑞鹤图. Follows the crane through a turn and a dive, with the camera above it so it stays against dark roofs. New words: 收翅俯冲, 跟拍 through a turn, 一闪而过. |
| F04 | 雪夜入窗 · 明南京 | 城墙滑行 · 入巷 · 穿窗 | Ming Nanjing in snow: winding wall, white glazed pagoda, red plum, then through an open window to her back (no face or hands). Starts at wall height so the path is shorter. New words: 向下一沉, 钻进窄巷, 迎面扑向镜头, 穿过窗扇. |
| F05 | 千里江山 · 横移长卷 | 侧面横移 · 三层视差 · 穿雾 | The 千里江山图 world, left to right: cliffs and plank road, a village of thatch next to tile with a waterwheel, then the famous bridge pavilion. Near, middle and far layers move at different speeds. New words: 三层视差, 穿过水雾, 画面一白. |
| F05b | 千里江山 · 立轴俯冲 | 降镜 · 沿瀑布俯冲 · 立轴 | The same 青绿 world as a vertical hanging scroll, which fits 9:16 better than a sideways move. Uses 降镜, which worked in K08, stretched to 15 s with a speed curve. Run next to F05 and keep the better one. |
| F06 | 桃花源 · 初极狭，豁然开朗 | 贴水追花 · 钻洞 · 出洞升起 | New, from the creative director: 桃花源记. The story's 初极狭，才通人…豁然开朗 is the narrow-gap-then-open-space moment these flythroughs are built on. New words: 钻进山洞, 冲出洞口, 豁然开朗, 一边向前一边升高. |

**Review checks:** one continuous move with no cut; something passes close to the lens in the fast part; the height changes; the horizon comes back after a dive; the landing is off-centre; no repeated buildings; no stray animals.

## Prompts

**F01 云洞俯冲 · 唐长安** (大远景 · 穿云俯冲 · 沿河转弯)

手绘 2D 动画，柔和水彩质感，温柔线条，青绿山色映暖金晨光。清晨，唐代长安城外，青绿的终南山从云海里冒出来，云海中间裂开一个深深的云洞，崖上挂着一道白色瀑布，崖边贴着一座灰瓦小寺。山下一条河弯弯曲曲流向长安，流过柳树环绕的曲江池，池边立着一座土黄色的方形砖塔。城北高地上，大明宫含元殿坐在高高的夯土台上，灰瓦屋顶镶着绿琉璃边，朱红柱子，白墙，长长的坡道一折一折爬上殿前。画面里没有人，也没有动物。先是镜头贴着云海顶上慢慢向前滑行，接着突然俯冲，一头扎进云洞，白云从镜头四周飞快掠过，崖边小寺的屋檐几乎擦着镜头，最后冲出云层拉平，顺着河流向右侧身转弯，掠过砖塔，飞向含元殿。大远景，从地平线在画面上方三分之一处开始，先慢后快，最后减速停稳在含元殿的左前方高处，大殿在画面右下方，一个连续镜头，中间没有剪辑。停稳后只有云还在轻轻动。声音：高空的风声，俯冲时风声变急，远处一声钟响。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。

**F02 追燕入城 · 宋平江** (低空 · 贴水追燕 · 拉起)

手绘 2D 动画，柔和水彩质感，温柔线条，暮色青蓝映暖黄灯光。黄昏，宋代的平江城。城墙上开着一道黑洞洞的水城门，运河从门洞穿进城里，在前方向左弯过去。河边有的人家是白墙，有的是木板门面的小店，石阶伸进水里，有人蹲着洗菜，竹竿上晾着蓝印花布，茶楼的木头水阁探到河面上，暖黄的灯光从门板缝里透出来。河道尽头水面变宽，一座细高的砖木佛塔立在晚霞里。一只黑色的燕子贴着水面飞在镜头前方，除了燕子，画面里没有别的动物。先是镜头贴着水面追着燕子向前冲，钻过黑洞洞的水城门，门洞的阴影从头顶一闪而过，接着顺着河道向左侧身转弯，晾着的蓝布和水阁的栏杆擦着镜头向后飞走，最后燕子向上飞起，镜头跟着拉起，越过屋檐。背后跟拍燕子，从贴近水面的低处开始，和燕子一样快，最后减速停稳在屋檐上方，佛塔在画面右边三分之一，河道从左下方弯向远处，一个连续镜头，中间没有剪辑。停稳后只有水面的灯影还在轻轻动。声音：掠过的风声，流水声，燕子的一声鸣叫。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。

**F03 瑞鹤落吻 · 北宋汴京** (背后跟拍 · 白鹤俯冲 · 落吻)

手绘 2D 动画，柔和水彩质感，温柔线条，暮色石青映暖黄灯光。黄昏，北宋汴京。一只白鹤，通身雪白，翅尖乌黑，头顶一点朱红。城外汴河上，一座木头搭成的大虹桥拱在河上，桥下停着亮灯的货船。城里的酒楼樊楼，几座高楼之间用架在半空的飞桥连着，栏杆上挂着暖黄的灯。一条宽宽的御街通向宫城的宣德门，朱红的城楼坐在高大的城台上，灰瓦屋脊的尽头立着高高翘起的鸱吻，屋脊上已经站着另一只白鹤。画面里没有人，除了白鹤没有别的动物。先是白鹤从虹桥上方飞进城，贴着深灰的屋脊向前滑翔，接着向左侧身转弯，收翅俯冲，从樊楼高楼之间的飞桥下面穿过，最后沿着御街飞向宣德门，张开翅膀减速，落在屋脊一头的鸱吻旁边。背后跟拍，镜头始终在白鹤身后稍高处，往下能看到它身下深灰的屋瓦，和它一样快，飞桥的栏杆从头顶一闪而过，最后减速停稳在它身后上方，城楼在画面右边三分之一，一个连续镜头，中间没有剪辑。停稳后只有远处的灯光还在轻轻动。声音：翅膀扇动声，俯冲时的风声，远处一声钟响。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。

**F04 雪夜入窗 · 明南京** (城墙滑行 · 入巷 · 穿窗)

手绘 2D 动画，柔和水彩质感，温柔线条，深蓝雪夜映暖黄窗光。雪夜，明代南京，深蓝的夜空。灰色的砖城墙顺着山丘和湖岸弯弯曲曲地走，城南一座白色琉璃宝塔在雪里发着淡淡的光。秦淮河边一条安静的巷子里有一座小院，院里一株红梅开在雪中，旁边立着一块太湖石，院角小阁楼上一扇木窗推开着，透出暖黄的灯光。屋里一位年轻女子，乌黑长发挽成一个低低的发髻，只插一支素银簪，穿月白色立领长袄，背对窗户坐在案前，案上一盏纸罩灯。巷子里没有人，也没有动物。先是镜头贴着覆雪的城墙垛口向前滑行，雪花迎面扑向镜头，白塔在远处发光，接着向下一沉，钻进窄巷压低飞行，挂着冰凌的屋檐从镜头旁边擦过，越过红梅的枝头，最后对准那扇推开的窗，减速穿过窗扇进到屋里。先快后慢，停稳在她身后的中景，她低头写字，纸罩灯在画面右侧，一个连续镜头，中间没有剪辑。停稳后只有窗外的雪还在轻轻动。声音：风雪声，进屋后变成毛笔落在纸上的沙沙声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。

**F05 千里江山 · 横移长卷** (侧面横移 · 三层视差 · 穿雾)

手绘 2D 动画，柔和水彩质感，温柔线条，石青石绿映淡金天光。清晨，像《千里江山图》一样的青绿山水。近处是松枝和竹叶。左边是陡峭的石青色山峰，一道瀑布从崖顶落进深潭，栈道贴着崖壁绕过去。中间的山谷里，茅草屋和灰瓦的院子挨在一起，溪边一架水车在转，有人在晒渔网。右边山脚一座很长的木桥跨过水面，桥中间立着一座有上下层的桥亭，桥外是开阔的大江，白帆的船散在江上。画面里没有动物。先是镜头在半山腰从左向右慢慢横移，掠过栈道，接着加快，穿过瀑布的水雾，画面一白，冲出水雾后飞过山谷里的村子，最后一边横移一边降到桥亭前方的江面上。侧面横移，近处的松枝和竹叶飞快地从镜头前划过，中间的村子慢慢移过，远山几乎不动，最后减速停稳，桥亭在画面右边三分之一，大江在后面展开，一个连续镜头，中间没有剪辑。停稳后只有江水和帆还在轻轻动。声音：瀑布声，风吹竹林声，水车的吱呀声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。

**F05b 千里江山 · 立轴俯冲** (降镜 · 沿瀑布俯冲 · 立轴)

手绘 2D 动画，柔和水彩质感，温柔线条，石青石绿映淡金天光。清晨，一幅竖着展开的青绿山水立轴：峰顶云中有一棵探出崖边的老松，一道长长的瀑布从峰顶落下，崖壁上贴着栈道，山腰有茅草屋和灰瓦小院挨在一起，山脚是一条大江，江上有白帆的船。画面里没有人，也没有动物。先是镜头从峰顶老松的枝叶间慢慢探出，接着贴着瀑布向下俯冲，水花和崖边的松枝从镜头旁飞快掠过，栈道一闪而过，最后经过山腰的村子，降到江面上方，慢慢减速。降镜，从峰顶的近景开始，先慢后快，越接近江面越慢，最后停稳在江面上方的远景，江面占画面下半部，帆船在画面右边三分之一，一个连续镜头，中间没有剪辑。停稳后只有瀑布和江水还在轻轻动。声音：瀑布声，松风，江上的水声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。

**F06 桃花源 · 初极狭，豁然开朗** (贴水追花 · 钻洞 · 出洞升起)

手绘 2D 动画，柔和水彩质感，温柔线条，粉白桃花映青绿春色。春天的清晨，一条清溪弯弯曲曲穿过一大片桃花林，花瓣漂在水面上。溪水尽头是一座青绿的小山，山脚有一个窄窄的洞口，隐隐透出光亮。山洞另一头是一片宽阔的山谷：平平的田地，亮晶晶的池塘，桑树和竹林之间散着茅草屋和土墙小院，田埂弯弯曲曲，一个戴斗笠的农夫走在田埂上。除了农夫，画面里没有人，也没有动物。先是镜头贴着溪水追着漂流的花瓣向前飞，桃花枝从镜头旁边飞快掠过，接着冲向山脚的洞口，钻进窄窄的山洞，四周一下子暗下来，最后冲出洞口，眼前豁然开朗，镜头一边向前一边升高，俯看整个山谷。从贴近水面的低处开始，先快，在洞里最暗，冲出洞口后放慢，最后减速停稳在山谷上方的远景，村子在画面右下方，一个连续镜头，中间没有剪辑。停稳后只有花瓣还在轻轻飘。声音：溪水声，风吹桃林声，出洞后变成开阔的风声和远处的鸟鸣。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。

## Round 2B: Grace's FPV structure

Grace's monsoon-city FPV prompt (English, about 60 words) gave decent motion. Its structure: the shot type first (FPV drone flight, 15 s, one continuous shot, no cuts), the drone as the subject with one chain of verbs and a place for each, a lens line (wide lens, slight fisheye, rain on the lens), one moving event (a train passing), and it ends on the move. Its weak spot was plural generic nouns (yellow taxis), which repeated. The B versions use that structure with the production designer's single named landmarks, about 250 characters each, and no camera field (so Studio adds no prefix). F02E is the same as F02B in English, to test language.

**F01B 云海俯冲 · 唐长安 (B)**

第一人称无人机穿越飞行，15秒，一个连续镜头，中间没有剪辑。手绘 2D 动画，柔和水彩质感，温柔线条。清晨，唐代长安。无人机从终南山顶的云海里一头俯冲下去，擦过崖边一座灰瓦小寺的檐角，贴着弯弯的河面飞过柳树环绕的曲江池，一队骆驼正从土黄色的方形砖塔下走过，然后猛地拉起，冲向高台上朱红柱子、灰瓦镶绿琉璃边的含元殿，越过屋脊飞进金色的朝阳。广角镜头，轻微鱼眼，云雾打在镜头上。除了骆驼，画面里没有别的动物。声音：呼啸的风声，驼铃声，远处一声钟响。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。

**F02B 水城穿越 · 宋平江 (B)**

第一人称无人机穿越飞行，15秒，一个连续镜头，中间没有剪辑。手绘 2D 动画，柔和水彩质感，温柔线条。黄昏，宋代平江城。无人机贴着运河水面冲进城墙上黑洞洞的水城门，掠过竹竿上晾着的蓝印花布和茶楼探出水面的木头水阁，一条运米的乌篷船正从驼背石拱桥下划出来，无人机擦着船篷钻过桥洞，然后猛地拉起，绕着一座细高的砖木佛塔盘旋上升，冲进晚霞。广角镜头，轻微鱼眼，水花溅在镜头上。画面里没有动物。声音：呼啸的风声，水声，船桨声，塔上的风铃声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。

**F02E Canal city · Song (English)**

FPV drone flight, 15 s, one continuous shot, no cuts. Hand-drawn 2D animation, soft watercolor texture, gentle lines. A Song dynasty canal city at dusk. The drone skims the canal and shoots through a dark water gate in the city wall, whips past indigo cloth drying on bamboo poles and a wooden teahouse pavilion over the water, clips over the roof of a rice boat sliding out from under a humpback stone bridge, threads the bridge arch, then pulls up hard and spirals up a slender brick-and-timber pagoda into the sunset. Wide lens, slight fisheye, water spray on the lens. No animals. Sound: rushing wind, water, oars, wind chimes on the pagoda. No voices: no narration, no voice-over, no dialogue.

**F06B 桃花源 · 钻洞出谷 (B)**

第一人称无人机穿越飞行，15秒，一个连续镜头，中间没有剪辑。手绘 2D 动画，柔和水彩质感，温柔线条。春天的清晨。无人机贴着清溪冲过一大片桃花林，花瓣扑向镜头，一条小渔船顺流漂着，无人机从船头掠过，钻进山脚一个窄窄的洞口，四周一下子黑下来，然后冲出洞口，眼前豁然开朗：平平的田地，亮晶晶的池塘，桑树和竹林之间的茅草屋，无人机一路拉高，越过整个山谷飞向远山。广角镜头，轻微鱼眼，花瓣打在镜头上。画面里没有动物。声音：呼啸的风声，溪水声，出洞后远处的鸟鸣。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。

## Round 3: new ideas from the round 2 review (Nov 23)

What the review found: F02 v2 was the best clip. Scale in 9:16 comes from the ending (high, far, horizon in frame, a leading line, one tall thing for size), not from the aspect ratio. Clips that ended on "fly towards X" or skimmed between walls felt cramped. Named landmarks render once; unnamed filler tiles. Changes between zones that pass through cloud, mist or an arch stay continuous. 侧身转弯, 盘旋上升 and spray on the lens didn't work. Painting names pulled the look to 工笔. The pro model added filler and tiling, not better motion. Style line first.

Template: style line, then 一个连续的无人机长镜头, a moving guide followed from behind, each level of the tall frame named (top, middle, bottom), one big gap, mist between zones, a slow rise in the last third, and an ending high and far with the horizon in frame and one landmark on a third. No people on boats.

| Shot | Idea | Guide | Gap |
|---|---|---|---|
| N01 | 雪岭长城 (Ming) | a black hawk | the watchtower arch |
| N02 | 莫高窟 (Tang) | a flying apsara, from behind | under the cave-temple eave |
| N03 | 漓江晨雾 | a white egret | the water hole under the rock arch |
| N04 | 西湖上元 (Southern Song) | a rising sky lantern | the stone bridge arch |
| N05 | 华山秋色 | a red maple leaf | a crack between boulders |

**N01 雪岭长城 · 明 · 追鹰**

手绘 2D 动画，柔和水彩质感，温柔线条，雪后青灰映淡金晨光。一个连续的无人机长镜头，15秒，中间没有剪辑。雪后的清晨，明代长城。一只黑色的鹰贴着城墙飞在镜头前方。画面上方是远处起伏的雪山，城墙顺着山脊弯弯曲曲爬向天边；画面中间是覆雪的垛口和一座方方的砖砌敌楼；画面下方是长着枯松的悬崖和山谷里的薄雾。画面里没有人，除了鹰没有别的动物。先是镜头背后跟拍黑鹰，贴着覆雪的垛口向前飞，枯松的枝头擦着镜头掠过，接着跟着鹰钻过敌楼黑洞洞的拱门，穿过门外的一团山雾，最后鹰向上飞起，镜头跟着慢慢升高，停在高处的远景：长城从画面左下方沿着山脊弯向远处，地平线在画面上方，敌楼在画面右边三分之一，鹰在高处变成一个小黑点。一个连续镜头，中间没有剪辑。停稳后只有雾还在轻轻动。声音：寒风声，鹰的一声长鸣，垛口上的积雪簌簌落下。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。

**N02 莫高窟 · 唐 · 追飞天**

手绘 2D 动画，柔和水彩质感，温柔线条，赭黄沙色映石青天光。一个连续的无人机长镜头，15秒，中间没有剪辑。唐代敦煌，黄昏。一位飞天仙女背对镜头飞在前方，长长的朱红和石绿飘带在身后飘舞。画面上方是起伏的金色沙丘和远处一弯月牙形的泉水；画面中间是一面赭黄色的崖壁，崖壁上的洞窟有的大有的小，一座朱红的木构窟檐楼贴着崖壁高高立起；画面下方是崖下的小河和白杨树。画面里没有别的人，也没有动物。先是镜头背后跟拍飞天，贴着崖壁向前飞，洞窟口的彩绘一闪而过，接着跟着她从窟檐楼的檐角下面穿过，穿过一阵扬起的金色沙尘，最后飞天向上飞起，镜头跟着慢慢升高，越过崖顶，停在高处的远景：沙丘一直延伸到天边，月牙泉在画面右下方，地平线在画面上方，飞天在画面左边三分之一变得很小。一个连续镜头，中间没有剪辑。停稳后只有飘带和沙尘还在轻轻动。声音：风吹沙的声音，崖上风铎的叮当声。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。

**N03 漓江晨雾 · 追白鹭**

手绘 2D 动画，柔和水彩质感，温柔线条，青绿山色映清晨薄雾。一个连续的无人机长镜头，15秒，中间没有剪辑。清晨的漓江。一只白鹭贴着深绿的江面飞在镜头前方。画面上方是远近不同的石灰岩山峰，有的像竹笋，有的像倒扣的碗，消失在晨雾里；画面中间，一座天然的石拱横在江上，像大象把鼻子伸进水里；画面下方是深绿的江水、岸边的凤尾竹和一座木头的风雨桥。江上没有船，画面里没有人，除了白鹭没有别的动物。先是镜头背后跟拍白鹭，贴着江面向前飞，凤尾竹的枝叶擦着镜头掠过，接着跟着它钻过石拱下面的水洞，穿过江上的一团晨雾，最后白鹭向上飞起，镜头跟着慢慢升高，停在高处的远景：江水从画面左下方弯弯曲曲流向远处的山峰之间，地平线在画面上方，石拱在画面右边三分之一，白鹭变成一个小白点。一个连续镜头，中间没有剪辑。停稳后只有晨雾还在轻轻动。声音：江水声，竹叶沙沙声，白鹭的一声鸣叫。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。

**N04 西湖上元 · 南宋临安 · 追孔明灯**

手绘 2D 动画，柔和水彩质感，温柔线条，深蓝夜色映暖黄灯光。一个连续的无人机长镜头，15秒，中间没有剪辑。南宋临安，上元节的夜晚，西湖。一盏纸糊的孔明灯从湖面上慢慢升起，透出暖黄的光，飘在镜头前方。画面上方是远处黑黢黢的山影，山顶有一座小亭；画面中间，一座砖砌的古塔立在湖边的山上，塔檐亮着灯；画面下方是湖面上漂着的荷花灯和一座长长的石桥，桥中间有一个大大的拱洞。岸上的人只在远处，小得看不清，湖上没有船，也没有动物。先是镜头贴着湖面，从荷花灯之间追着孔明灯向前飞，一盏荷花灯擦着镜头漂过，接着钻过石桥的拱洞，穿过湖上的一团夜雾，最后孔明灯向上飘起，镜头跟着慢慢升高，经过古塔的塔尖，停在高处的远景：西湖在画面下半部，岸边城里的灯光沿着湖岸弯向远方，地平线在画面上方，古塔在画面右边三分之一，孔明灯在高处变成一个小光点。一个连续镜头，中间没有剪辑。停稳后只有湖面的灯影还在轻轻动。声音：湖水轻拍声，夜风声，远处一声钟响。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。

**N05 华山秋色 · 追红叶**

手绘 2D 动画，柔和水彩质感，温柔线条，青灰山石映秋日金光。一个连续的无人机长镜头，15秒，中间没有剪辑。深秋的华山。一片朱红的枫叶被风吹着，飘在镜头前方。画面上方是从云海里冒出来的尖峭花岗岩山峰，峰顶有一座小小的道观；画面中间，一条木板栈道钉在笔直的崖壁上，崖缝里一棵老松斜斜地伸出去；画面下方是翻滚的白色云海。画面里没有人，也没有动物。先是镜头背后跟着枫叶贴着崖壁向前飞，老松的枝叶擦着镜头掠过，栈道的木板从下方一闪而过，接着跟着枫叶钻过巨石之间的一道窄缝，穿过一团云雾，最后枫叶被风托着向上飘起，镜头跟着慢慢升高，越过峰顶的道观，停在高处的远景：远近的山峰从云海里冒出来，一直排到天边，地平线在画面上方，道观在画面右边三分之一，枫叶变成一个小红点。一个连续镜头，中间没有剪辑。停稳后只有云海还在轻轻动。声音：山风呼啸声，松涛声，道观里一声钟响。全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。

