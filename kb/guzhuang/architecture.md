# Architecture and cities by era

How to make a city or landscape look like one specific period, and not like one building copied across the frame. Source: the production designer's research for the `feixing` flythrough tests (Nov 23 2026, `pipeline/projects/feixing/source/team-production-designer.md`, which lists the references). Tested only on Eigen text-to-video; marked per row.

## Rules

1. **One dynasty per shot.** Use only things from it (see `eras.md`). It also makes several shots read as different worlds instead of one city repeated.
2. **Name single things, not types or plurals.** "一座土黄色的方形砖塔" renders once; "白墙黛瓦的街巷" or "挂满红灯笼" renders one house or lantern and stamps it everywhere. Tested on Eigen: confirmed (F01, F02; lesson L045).
3. **Put different kinds of building side by side:** 有的人家是白墙，有的是木板门面的小店; 茅草屋和灰瓦的院子挨在一起. Tested: worked in F02 v2.
4. **Change the main material and colour from zone to zone,** so even a soft render shows separate places.
5. **Let terrain break the grid:** a lake, a river bend, a hill, an irregular city wall. Never a centred straight axis (中轴): it tiles.
6. **Life and use, kept small:** at most one action per zone (someone washing vegetables at the water steps, camels on a road). More adds faces and stray animals.
7. **Hide unnamed filler in mist:** 城里的屋顶隐在薄雾里.
8. **Pair roof terms with a plain description,** since Eigen may not know the term: 屋脊的尽头立着高高翘起的鸱吻; 尖尖的伞形亭顶.
9. **Don't name famous real places or paintings** (大明宫, 西湖, 长城, 千里江山图). On Eigen they pulled the look toward photoreal tourism footage or flat 工笔 and brought in modern buildings (L047, L050). Describe the place instead.
10. **No modern things:** add 没有任何现代建筑、道路和电线 when a city is in frame.

## Banned words (they cause tiling)

中轴, 正中, 两侧, 两排, 一排排, 一座座, 层层叠叠, 连成一片, 处处, 挂满, 整座, 鳞次栉比, 千家万户. Use instead: 高高低低, 错落, 弯弯曲曲, 有的…有的…, 挨在一起, 夹着.

## By era

| Era and place | Look | Roofs and materials | Landmarks to describe (not name) | Tested |
|---|---|---|---|---|
| High Tang, 长安 | 青绿, buff earth, grey tile, cinnabar red, white wall | Low-pitched grey-tile hip roofs with deep eaves and big brackets; glazed tile only as green edging; rammed-earth terraces; square buff brick pagoda | A great hall on a tall rammed-earth terrace with long folding ramps; a willow-ringed lake with a square brick pagoda; a camel train on a wide earth road | F01 v2: grey roofs with green glaze came out (not the yellow Forbidden City); pro gilded the hall |
| Northern Song, 汴京 | 石青 sky, grey roofs, warm lamp gold, cinnabar gate | A timber arch bridge with no piers; multi-storey wine towers joined by flying bridges; a gate tower on a high brick base with ridge ornaments | The pier-less timber bridge with stalls; towers joined by sky bridges; the red gate tower with 鸱吻 (cranes perch there in 宋徽宗's 瑞鹤图) | Not generated yet (F03) |
| Southern Song, 平江 (Suzhou) | Dusk blue, whitewash and weathered timber, warm light through shutters | Whitewashed walls next to timber shopfronts with board shutters; stone steps into the water; a slim brick-and-timber pagoda with wooden balconies | A dark water gate in the city wall; laundry on bamboo poles; a teahouse water pavilion; a humpback stone bridge | F02 v2: worked, Grace's best clip. Red lanterns crept back in every version though not asked for |
| Ming, 南京 | Snow blue-white, grey brick, one warm window | Grey brick city wall following hills and lake; a white glazed pagoda; gabled courtyard houses; timber water pavilions; ice-crack lattice | The winding wall; the white pagoda glowing in snow; a red plum and a 太湖石 rock in a small courtyard | Not generated yet (F04) |
| Northern Song landscape (青绿山水) | 石青 and 石绿 on silk-ochre | Thatched cottages next to tiled courtyards, pavilions with pointed roofs, a timber bridge with a pavilion in the middle | Cliffs with a plank road, a waterfall into a pool, a waterwheel, a long bridge with a pavilion | F05 pro: right look but doubled a red Qing pavilion; naming the painting pulled it to 工笔 |

Ming and Qing palaces with all-yellow glazed roofs are the model's default "Chinese palace". Use them only on purpose.

## Interiors (first seen: cards/20261125_mingyue_woshi)

**古风 heroine's bedroom (闺房), fantasy-luxury version:** dark rosewood carved bed and lattice screens, celadon and blush silk bedding, sheer pearl-beaded curtains, painted silk folding screen (花鸟), celadon vases, cloisonné boxes, oval gilt mirror on a vanity, moon-gate window onto bamboo. Soft morning light through gauze. Keep one room in 9 angles as a set bible so shots match.

> ancient Chinese princess bedroom, dark rosewood lattice and carved canopy bed, celadon and blush silk bedding, sheer pearl-beaded curtains, painted silk folding screen, celadon vases, oval gilt mirror on a vanity, moon-gate window to a bamboo garden, soft morning light through gauze

## Location bible (F23)
*From: cards/20261127_qiyue_yaowanggu.* For a recurring place, draw overview map, building plan, interior plan and eye-level scene cards with shared numbers before writing scene sheets. Example set: 药王谷 (仙侠 medicine valley: bamboo maze, spirit waterfall and pool, three-courtyard main hall, herb terraces, pill furnace, clinic).

## Place list for 仙侠 / 古装 worlds (options, not a template)
*From: cards/20261207_dingdian_xuanhuan45 (45 places in five zones, each with shot size, what is in frame and a mood word). The render there is AI illustration; we take the places, not the look.*

When a story needs more places (a 30 s 仙侠 / 武侠 music video wants four or more, `../story/structure.md`), pick from the five zones so each place reads as a different world: 山川秘境 (cliff above cloud, waterfall gorge, bridge over a chasm, snow pass, cave lake, cliff plank road, bamboo after rain, twin peaks in a storm), 古城街巷 (gate, morning market, rain lane, teahouse, night market, ridge above the city, river landing, lantern street, wall), 宫廷殿宇 (golden hall, long corridor, garden, study, banquet hall, underground palace, star terrace, 冷宫, palace gate), 江湖驿途 (mountain path, tea shed, inn, ferry, arch bridge, post station, frontier gate, bamboo path, snow road home), 仙门宗派 (sect gate, cloud stairs, training ground, library, spirit pool, alchemy room, floating palace, forbidden ground, sword platform).
- Write each set line in the card's order: shot size, what is in frame, one mood word.
- Some places carry a beat by themselves (冷宫 a fall from favour, 风雪归途 going home, 雷雨双峰 a standoff, 禁地 a rule, 问剑台 a test): offer them to the Showrunner when a beat needs a place.
- Overlap: the 仙门宗派 zone covers the same kind of places as the 药王谷 sect valley (cards/20261127_qiyue_yaowanggu: scripture pavilion, spirit pool, pill furnace, forbidden ground). For a place that recurs across a series, build it as a location bible (formulas.md F23) rather than picking single shots from this list.
- Rules 1 to 10 above still apply: one era per shot, single named things, no famous real place names.
