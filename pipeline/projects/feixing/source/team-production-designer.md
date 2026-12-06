# Production design: what the flythroughs fly over (F01 to F05)

Production designer, round 1, 2026-11-23. Scope: the world, not the camera. The scene sentences below replace the "where we are" sentence in each prompt; the cinematographer's camera sentence (dp-round1.md) wraps around them. Each zone is also a waypoint, so the three zones line up one to one with the 先是 / 接着 / 最后 beats.

## 1. What the two sheets show

**F01.** The first three frames (青绿 peaks, cloud, a cliff temple, a winding river) are good because every element is different: a peak, a temple, a river bend. From frame 4 on, the city is one yellow-roof hall copied in rows along a dead-straight vertical axis, with matching side halls mirrored left and right and a white plaza between each. It reads as a Forbidden City texture tiled down the screen. Three things in the prompt asked for this: "中轴大道从城门一直通到正殿", "层层叠叠的宫殿屋顶", and the end frame "中轴大道在画面正中竖直延伸". In a 9:16 frame a centred vertical axis is the easiest thing for the model to repeat forever. Also, all-yellow 琉璃 roofs are a Ming and Qing imperial look; nothing in the prompt said which dynasty, so the model fell back on its default (the Forbidden City).

**F02.** One white house with one dark roof and one column of identical red lanterns, repeated on both sides, mirrored. The pagoda at the end is the only unique object, and it is the frame people remember. "白墙黛瓦的街巷" and "屋檐下挂满红灯笼" are each one object plus a plural, so the model makes one and stamps it. Rows of red lanterns are also a modern tourist-town image (乌镇, 西塘 at night), not Song. The jump from canal to street is where the prompt changed ground (water to street); keeping the whole route on water removes that seam (see flags).

## 2. Rules for a world that does not repeat (for all five)

1. **Name things, don't pluralise them.** Every zone gets 2 to 4 singular, nameable objects ("一座土黄色的方形砖塔", "一架水车"), never "a street of houses". A singular object can't be tiled.
2. **Put different kinds of thing next to each other.** "有的人家是白墙，有的是木板门面的小店" and "茅草屋和灰瓦的院子挨在一起" force two building types into one frame. The 有的…有的… and A和B挨在一起 patterns are the cheapest anti-copy device we have; worth testing on their own.
3. **Change material and colour between zones,** so even a low-detail render shows three places: F01 goes green mountain, then buff brick and grey roofs, then red columns on a rammed-earth terrace. Each scene sentence below has one dominant material per zone.
4. **Let terrain break the grid.** A lake, a river bend, a hill, an irregular city wall. Real capitals were not flat tiles: Chang'an had 曲江池 cutting into its south-east corner, Ming Nanjing's wall follows hills and lakes. Water and slopes stop the model from laying rows.
5. **Life and use, kept small:** one action per zone at most (camels walking, someone washing vegetables at the water steps, nets drying). More than that adds faces and odd animals.
6. **One unique landmark per zone, the biggest at the end.** The end frame should be one building or object with a silhouette nothing else in the shot has (含元殿 on its terrace, the 鸱吻 on 宣德门, the bridge pavilion).
7. **Pick one dynasty per shot** and only use things from it (eras.md: never mix eras). This also makes the five shots look like five worlds instead of one city five times.
8. **Ban the tiling words** in scene text: 中轴, 正中, 两侧, 两排, 一排排, 层层叠叠, 连成一片, 处处, 挂满, 整座, 鳞次栉比, 千家万户. Use 高高低低, 错落, 弯弯曲曲, 有的…有的…, 挨在一起, 夹着.
9. **Roof-form terms are probably weak on Eigen.** If we use 庑殿 / 歇山 / 悬山 / 硬山 / 攒尖 / 盝顶, pair each with a plain visual description (屋脊两头立着高高的鸱吻, 尖尖的伞形亭顶). The sentences below lean on plain description for that reason.

## 3. One era per shot

| Shot | Era and place | Main anchors | Dominant palette | Roof and material grammar |
|---|---|---|---|---|
| F01 | High Tang, 长安 and 大明宫 (c. 700s) | 大明宫 含元殿 reconstructions (high terrace, 龙尾道 ramps, 翔鸾阁 / 栖凤阁 que towers); 大雁塔; 曲江池; Tang 青绿 painting (李思训《江帆楼阁图》, 李昭道 attr.《明皇幸蜀图》); 佛光寺东大殿 for real Tang roof proportions; 敦煌 Tang 经变 murals for palace layouts | 青绿, buff earth, grey tile, cinnabar red, white wall | Low-pitched grey-tile 庑殿 roofs with deep eaves and big brackets, glazed tile only as green edging; rammed-earth terraces; square brick pagoda |
| F02 | Southern Song, 平江 (Suzhou) | 《平江图》 stele (1229) for the canal city; 瑞光塔 (Northern Song pagoda by 盘门); 盘门 water gate idea; 宝带桥 for the long many-arched bridge | dusk blue, whitewash and weathered timber, warm lamp light | Mix of whitewashed walls and timber shopfronts with board shutters, 悬山 roofs, stone steps into the water, brick-and-timber pagoda with wooden balconies |
| F03 | Northern Song, 汴京 (Kaifeng), 1110s | 宋徽宗《瑞鹤图》(1112, cranes over the 宣德门 roof, 石青 sky); 张择端《清明上河图》(虹桥, boats, 彩楼欢门, shops); 孟元老《东京梦华录》(樊楼 linked by flying bridges, night markets, 御街) | 石青 sky, grey roofs, warm lamp gold, cinnabar gate | Timber 虹桥 with no piers, multi-storey wine towers joined by 飞桥, gate tower on a high brick base with 鸱吻 on the ridge |
| F04 | Ming, 南京 | Ming city wall (irregular, follows terrain); 大报恩寺琉璃塔 (white glazed pagoda, Yongle era); 秦淮河 河房 and 画舫; scholar's courtyard (梅, 太湖石) | snow blue-white, grey brick, one warm window | Grey brick wall, white glazed pagoda, 硬山 courtyard houses, timber water pavilions, 冰裂纹 lattice |
| F05 | Northern Song landscape | 王希孟《千里江山图》(1113): the long bridge with a two-storey pavilion in the middle, water mills, fishing villages, thatch next to tiled courtyards, 栈道, waterfalls | 石青 and 石绿 on silk-ochre | Thatched cottages, 工字 courtyards, 攒尖 pavilions, timber bridge pavilion |

Note on F01: if Grace prefers the yellow-roof imperial look, it should be a deliberate Ming or Qing choice, and the route still has to approach off-axis with lake and hills breaking it. My recommendation is Tang: it is more period-correct for "古风 capital", it is visually distinct from every other AI palace flythrough (they are all Forbidden City), and grey and red on a high terrace can't be mistaken for a tiled texture.

## 4. Shot designs

### F01 云海降镜 · 唐长安 (was: 宫城全景)

| Zone / beat | What the camera passes (2 to 4 things) | Material, colour |
|---|---|---|
| 1. 终南山 (先是) | 青绿 peaks breaking out of the cloud sea; a white waterfall on a cliff; a small grey-tile temple stuck to the cliff edge (the sheet already got this right, keep it) | green, white |
| 2. 曲江池 and the city (接着) | a lake ringed with willows; a square buff brick pagoda (大雁塔 type) on the shore; grey roofs at different heights with temple trees between them; a camel train on a wide earth road | buff brick, water, grey |
| 3. 大明宫 (最后) | 含元殿 on a tall rammed-earth terrace; grey roof with green glazed edging, red columns, white walls; long ramps folding up to the hall; a lake behind it | red, earth, grey-green |

**Scene sentence (183 字):**

> 清晨，唐代长安。城南是终南山，青绿的山峰从云海里冒出来，一道白色瀑布挂在崖上，崖边贴着一座灰瓦小寺。山下是曲江池，柳树绕着湖岸，岸边立着一座土黄色的方形砖塔。往北是城里，灰瓦屋顶高高低低，夹着寺院的绿树，宽阔的土路上一队骆驼慢慢走着。最北边的高地上是大明宫含元殿，坐在高高的夯土台上，灰瓦屋顶镶着绿琉璃边，朱红柱子，白墙，长长的坡道一折一折爬上殿前，殿后是一片湖水。

**Waypoints for the beats:** 先是穿过终南山的云海，擦过瀑布和崖边小寺；接着掠过曲江池和砖塔，飞过城里的屋顶；最后飞上高地，停在含元殿的斜前方。

**Landing:** a three-quarter view of the hall on its terrace from the front-left, lake glimpsed behind. Not a top-down, not centred on an axis.

**Eigen risks:** "大明宫" may pull the Forbidden City anyway; if yellow roofs come back, drop the name and keep the description (test both). The que towers (翔鸾阁 / 栖凤阁) are the most striking Tang feature but describing a symmetrical pair invites mirroring, so I left them out of round 1; add "殿前左右伸出高高的阙楼" in round 2 if the hall reads well. Camels may render as horses or oddities; if so, cut them. The city middle zone is the tiling danger: keep it short and keep the camera moving over it.

### F02 水城穿越 · 宋平江

| Zone / beat | What the camera passes | Material, colour |
|---|---|---|
| 1. Outside the wall (先是) | a long stone bridge with many arches lying low on the canal (宝带桥 type); grain boats with bamboo-mat sails; a dark arched water gate in the city wall | stone grey, matting brown |
| 2. Inside the city canal (接着) | whitewashed houses next to timber shopfronts with board shutters; stone steps into the water with someone washing vegetables; indigo-print cloth drying on bamboo poles; a tea house's wooden water pavilion over the canal; a small humpback stone bridge ahead | whitewash, dark timber, indigo |
| 3. The pagoda pool (最后) | the canal opens to wider water; a slim brick-and-timber pagoda with wooden balconies on every storey (瑞光塔 type) against the sunset | brick, sunset |

**Scene sentence (183 字):**

> 黄昏，宋代的平江城。城外的运河上，一座很长的多孔石桥贴着水面伸向远方，运米的木船挂着竹席帆，城墙上开着一道黑洞洞的水城门。进了城，河道变窄，有的人家是白墙，有的是木板门面的小店，石阶一级级伸进水里，有人蹲着洗菜，竹竿上晾着蓝印花布，茶楼的木头水阁探到河面上，一座驼背的小石拱桥横在前面。河道尽头水面忽然变宽，一座细高的砖木佛塔立在晚霞里，每层都有木栏杆和挑出的檐角。

(If the camera rewrite needs fewer characters, drop the long bridge first.)

**Waypoints:** 先是贴着运河水面飞，穿过城墙的水城门；接着在窄窄的河道里穿行，从驼背石拱桥的桥洞下钻过；最后冲出河道，停在宽阔的水面上望着佛塔。

**Lamps:** no rows of red lanterns. If we want warm light, one specific source per zone: "暖黄的灯光从店铺的门板缝里透出来" or a single gardenia-shaped lamp (栀子灯, the Song sign of a wine shop) by the tea house.

**Eigen risks:** "多孔" may become a numbered count of arches or one huge arch; fine either way. The water gate is a second dark arch before the bridge arch; if Eigen can only manage one pass-through, keep the water gate and drop the bridge (the gate is bigger and easier to fly through). Pagoda may lose the balconies and become a generic Ming pagoda; acceptable.

### F03 白鹤引路 · 北宋汴京黄昏

| Zone / beat | What the crane and camera pass | Material, colour |
|---|---|---|
| 1. 汴河 and the wall (先是) | the timber 虹桥 arching over the river with stalls on it; boats moored below with lamps lit | wood brown, river |
| 2. 樊楼 (接着) | tall wine towers joined by flying bridges with railings and warm lamps; the crane threads under a flying bridge; night market below; a colourful 彩楼欢门 gateway at a shop door | warm gold on grey |
| 3. 宣德门 (最后) | a broad imperial avenue running to the palace gate; a red gate tower on a high base; the crane lands on a 鸱吻 at the end of the roof ridge, exactly as in 《瑞鹤图》 | cinnabar, 石青 sky |

**Scene sentence (163 字):**

> 黄昏，北宋汴京，石青色的天空。城墙外的汴河上，一座木头搭成的大虹桥拱在河上，桥上挤满小摊，桥下停着亮灯的货船。城里有一座最热闹的酒楼樊楼，几座高楼之间用架在半空的飞桥连着，栏杆上挂着暖黄的灯，楼下的夜市人来人往，店门口搭着彩色的门楼。一条宽宽的御街一直通向宫城的宣德门，朱红的城楼坐在高大的城台上，灰瓦屋脊两头立着高高的鸱吻。

**Waypoints:** 先是白鹤从汴河的虹桥上方飞进城；接着它从樊楼高楼之间的飞桥下面穿过；最后沿着御街飞到宣德门，落在屋脊一头的鸱吻上，收起翅膀。

**Why this is the strongest one:** the landing re-creates a famous painting (Huizong's cranes perched on the 宣德门 ridge ornaments). That gives the creative director a built-in reveal and gives the comments section something to recognise.

**Eigen risks:** "鸱吻" may not be known; the plain description "屋脊两头翘起的兽形装饰" is the fallback. 虹桥 may come out as a stone arch; fine. The 石青 sky is a colour word Eigen may ignore; keep 暮色 in the palette line. Keep the crane white against the grey roofs and blue sky (L036).

### F04 雪夜入窗 · 明南京

| Zone / beat | What the camera passes | Material, colour |
|---|---|---|
| 1. The city from high (先是) | a grey brick city wall winding along hills and a lake shore; a white glazed pagoda glowing faintly in the snow (大报恩寺琉璃塔) | blue-white, grey brick, one pale glow |
| 2. 秦淮河 (接着) | riverside houses with timber water pavilions; a painted pleasure boat with warm lamps sliding by; a snow-covered bridge | dark water, warm gold |
| 3. The courtyard (最后) | a quiet lane, a small courtyard, a red plum in bloom in the snow, a 太湖石 rock, a small upstairs study whose 冰裂纹 lattice window glows; through the window to her | red plum, white snow, one warm window |

**Scene sentence (149 字):**

> 雪夜，明代南京。灰色的砖城墙顺着山丘和湖岸弯弯曲曲地走，城南一座白色琉璃宝塔在雪里发着淡淡的光。秦淮河两岸的河房伸出木头水阁，一条画舫亮着暖黄的灯慢慢划过，桥上落满了雪。河边一条安静的巷子里有一座小院，院里一株红梅开在雪中，旁边立着一块太湖石，院角有一座小巧的阁楼，楼上的冰裂纹窗格透出暖黄的灯光。

**Waypoints:** 先是从高空俯视雪中弯弯曲曲的城墙和白塔；接着顺着秦淮河往下飞，从画舫上方掠过；最后落进小院，绕过红梅，穿过亮着的窗格进到屋里。

**Eigen risks:** the white pagoda against snow is low contrast; it glows only if the sky is dark (say 深蓝的夜空 in the palette line). Red plum in snow is a strong, simple colour cue and doubles as a foreground element passing the lens before the window. 冰裂纹 may be ignored; harmless. Her costume (Ming 立领长袄) matches the era, good.

### F05 青绿长卷 · 千里江山

| Zone / beat | What the camera passes, left to right | Material, colour |
|---|---|---|
| 1. Cliffs (先是) | steep 石青 peaks; a waterfall dropping into a deep pool; a plank road (栈道) pinned to the cliff; a small pavilion on the cliff top | blue-green rock, white water |
| 2. Valley village (接着) | thatched cottages next to grey-tile courtyards; a waterwheel turning by the stream; a bamboo grove; nets drying | thatch gold, grey, bamboo green |
| 3. The bridge and the river (最后) | a long timber bridge across the water with a two-storey pavilion in the middle (the famous one in 千里江山图); the wide river with white sails and small fishing boats; reed islets far off | open water, ochre sky |

**Scene sentence (172 字):**

> 清晨，像王希孟《千里江山图》一样的青绿山水。左边是陡峭的石青色山峰，一道瀑布从崖顶落进深潭，栈道贴着崖壁绕过去，崖上有一座小亭。中间的山谷里，茅草屋和灰瓦的院子挨在一起，溪边一架水车在转，竹林后面有人在晒渔网。右边山脚是一座很长的木桥跨过水面，桥中间立着一座有上下层的桥亭，桥外是开阔的大江，白帆的船和打鱼的小舟散在江上，远处是长着芦苇的小洲。

**Waypoints:** 先是横着飞过瀑布和崖上的栈道；接着飞过山谷里的村子和转动的水车；最后飞到长桥和桥亭前，大江在后面展开。

**Eigen risks:** "左边 / 中间 / 右边" ties the layout to the left-to-right move; if Eigen ignores it, the beats still carry the order. Naming the painting may help or may give a flat painting with no depth; test once with and once without the title. The waterwheel is the one moving mechanical thing and may glitch; cut it first if it does.

## 5. Flags outside my lane

1. **F02 seam (cinematographer):** the clip cut where the route left the water for the street. My route keeps all three zones on water. Suggest the camera sentence stays on the canal too.
2. **End frames (cinematographer):** "中轴大道在画面正中竖直延伸" is a composition order that produces the tiled look. Please land each shot off-axis or at three-quarter view on one landmark.
3. **Counting:** I removed 两层 / 单孔 / 八角 style words. "一座 / 一队 / 一架" stay (the current prompts already use 一座 without trouble). F05's "有上下层的桥亭" replaces 两层.
4. **No fire words:** I used 灯光 and 亮灯 only. I avoided 炊烟 (cooking smoke) even though it is the best "life" cue for villages, in case it triggers the fire filter. Worth one test on its own.
5. **Style drift (everyone):** the F01 city frames went semi-3D. Dense architecture seems to pull Eigen out of watercolour. Fewer, larger, simpler-shaped landmarks also help the style hold.
6. **Odd animals in F02:** likely from generic "busy street" filling. Naming the one living thing per zone (洗菜的人, 骆驼, 白鹤) gives the model something specific instead.
7. **Real names in prompts:** 大明宫, 樊楼, 宣德门, 千里江山图 are known in Chinese text data but we don't know what Eigen does with them. Suggest an A/B on one shot (F01 with and without "大明宫含元殿") before committing.
8. **Grace's KB** has costume and era rules but nothing on architecture yet. If these work, an `architecture.md` in kb/guzhuang with the era table from section 3 would save redoing this.

## 6. References consulted

- Daming Palace, Hanyuan Hall platform, flanking 翔鸾阁 / 栖凤阁, Taiye Pool: [Wikipedia: Daming Palace](https://en.wikipedia.org/wiki/Daming_Palace); reconstructions: [Sohu](https://www.sohu.com/a/419447405_501362), [163](https://www.163.com/dy/article/KCSHAPG70514ETGI.html)
- Glazed roof tiles in use since Tang, much wider for top-tier buildings in Ming and Qing: [Wikipedia: Chinese glazed roof tile](https://en.wikipedia.org/wiki/Chinese_glazed_roof_tile); Tang tiles: [Archaeology Wiki](https://www.archaeology.wiki/blog/2021/03/19/roof-tiles-in-imperial-China/)
- 《瑞鹤图》 over Kaifeng, 1112: [Smarthistory](https://smarthistory.org/?p=61978), [Sturman, "Cranes above Kaifeng"](https://arthistory.ucsb.edu/sites/secure.lsit.ucsb.edu.arth.d7/files/sitefiles/people/sturman/sturman_cranes_kaifeng_1990.pdf), [The Paper](https://www.thepaper.cn/newsDetail_forward_9714921)
- 樊楼 and 《东京梦华录》: [Hangzhou News](https://hznews.hangzhou.com.cn/content/2025-01/10/content_8839506.htm), [Gcores](https://www.gcores.com/articles/182849)
- 《平江图》, 盘门, 瑞光塔: [Asia Society: Map of Pingjiang](https://sites.asiasociety.org/education/VISIBLE_TRACES/maps/mp02.html), [Atlas Obscura](https://atlasobscura.com/places/map-of-pingjiang-suzhou), [Sohu](https://www.sohu.com/a/445974883_349673)
- 大报恩寺琉璃塔 and 秦淮: [The Paper](https://m.thepaper.cn/newsDetail_forward_32713208), [Bilibili](https://www.bilibili.com/opus/963173787993374740)
- 《千里江山图》 bridge and village details: [Bridge detail (Wikimedia)](https://download.osmand.net/wiki/File:Wang_Ximeng_-_A_Thousand_Li_of_River_(Bridge).jpg), [The Paper](https://www.thepaper.cn/newsDetail_forward_2125638), [Smarthistory](https://smarthistory.org/?p=61959)
- Fetched pages confirmed the Daming Palace details and the 1112 Kaifeng date. The rest are from these sources and standard references (Tang grey-tile roofs with glazed edging, 宣德门 and the cranes on the 鸱吻, the Yongle-era white glazed tower); I did not re-check every detail against each page.
