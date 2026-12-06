# Production design review: round 1, round 2 and 2B clips

Production designer, 2026-11-23. Read from the 8-frame contact sheets only, not the clips, so small details (a stray animal, a short morph) need a check at full size.

## 1. Short answer

- **The single-landmark method worked for landmarks.** Every named thing came out once and different: the cliff temple, the waterfall, the lake and pagoda, 含元殿 with grey-green roofs (no more yellow Forbidden City), the swallow, the water gate, the Song pagoda, the waterwheel, the cave. F01 went from a tiled texture (v1) to a real route (v2).
- **The copying moved to whatever we didn't name.** It now shows up in three places:
  1. **Filler fabric.** The city between landmarks (F01 v2 and especially v3 pro) and the riverside houses (F02 end frames) are one house type stamped to the horizon.
  2. **Things the prompt describes in the plural or as a type.** The F02B arches: water gate, a bridge, another bridge, all the same stone arch.
  3. **Empty height in a vertical frame.** When there aren't enough named things to fill a 9:16 frame top to bottom, Eigen stacks copies of the last one. F05b's waterfall became a staircase of identical cascades with identical white houses on each ledge. F05 pro doubled the bridge pavilion side by side.
- **Rule for round 3:** name a different thing for every part of the frame that will be on screen for more than a second, including the filler. Where we can't, hide the filler with mist, trees or water rather than leaving it to the model.

## 2. Per clip

| Clip | Variety and detail | Period and design | Strays, oddities | Verdict |
|---|---|---|---|---|
| **F01 v1** (round 1) | Mountains good; the city is one yellow hall tiled on an axis | Forbidden City default, no era | none | Superseded |
| **F01 v2** | Big improvement. Peaks, waterfall, a close pass by the cliff temple (frame 3), a curved lake with a pagoda, 含元殿 on its terrace with stepped ramps. Eigen even added small corner towers on the terrace (like the 阙 we left out). But the city behind is one grey courtyard house repeated to the horizon, and walled blocks form a grid. | Grey-green roof, red columns, white walls, rammed-earth terrace: reads Tang. The "square buff brick pagoda" came out as a timber-look tower on an island in the lake. | small people on the ramps, fine | Keeper for design; fix the filler |
| **F01 v3 pro** | More detail made it worse where it matters: frame 4 is a sea of identical houses to the horizon, the most tiled image of the round. Landmarks are richer (bigger waterfall, buff pagoda closer to brick). | Hall gets gold ornament on the roof and ridge, drifting toward a Ming-Qing look. Mountains reappear behind the palace (geography flipped). | people on ramps | Pro adds detail to the fabric, not to the landmarks. Not worth it for city shots. |
| **F02 v1** (round 1) | One white house, one lantern column, mirrored | Tourist-town look | odd animals in street | Superseded |
| **F02 v2** | Best of the round. The arch pass (frame 2), laundry on lines, a wooden water pavilion, a moored boat with greens, a willow, a slender balconied pagoda landing in the right third with the sunset. The swallow gives the eye a guide. End frames: the riverside houses repeat (same white wall and grey roof, both banks), but at that height it reads as a town, not a texture. | Pagoda reads as Song (瑞光塔 type). Red lanterns came back although we only asked for warm light: Eigen's canal-town default is 乌镇. | A black-and-white shape on the left bank in frames 3 to 5 might read as a panda. Check at full size. | Keeper |
| **F02B v1** | Gatehouse, the arch, the pagoda early, then frame 5 is an unreadable blur (camera smashed into stone), then a boat roof, then two men rowing. Pagoda close-up dead centre at the end. | Gate plaque with fake characters. The rowers wear what look like modern white T-shirts and are drawn semi-realistic. Pagoda gets chains and red lanterns, Ming-Qing ornate. | modern-looking people | Fails on design and style |
| **F02B v2** | Indigo cloth with a real blue-white pattern (best prop of the round), a boat rowing ahead (good moving event). But three near-identical stone arches in a row (gate, bridge, bridge), and the finale circles the pagoda with the town below as tiled roofs. | Fake-text plaque again. 3D render look. | none | Good motion, weak variety |
| **F02E v1** (English) | Opens high on the canal town (both banks one repeated house), then gatehouse, laundry on poles standing in the water (very literal), boats, the arch, pagoda centred. | Same fake plaque, same ornate pagoda. Slightly more painterly than F02B. | none | Not better than Chinese for design; English adds no detail |
| **F05 v1 pro** | Strong. Waterfall with a figure on the plank road, thatch next to tile, a waterwheel, people with nets, sails, pine branches crossing the lens. Then the bridge pavilion comes out twice, side by side, as matching red-lacquered Qing garden pavilions with lanterns. Background peaks are a row of similar karst cones. | Mineral-pigment look closest to 千里江山图 of any clip. The bridge pavilion is wrong: 千里江山图's is a plain timber bridge pavilion, not red lacquer. | none | Keeper candidate if the pavilion is fixed |
| **F05b v1** | Top half excellent (old pine, sun, waterfall, plank road). Bottom half fails: the waterfall multiplies into stacked tiers, the same white house with a grey roof repeats on each ledge, two identical sailboats at the end. | Painting style good. | none | The clearest example of vertical-frame stacking |
| **F06 v1** | Peach blossom foreground, stream, a cave mouth (came out small, like a culvert under rocks), a framed look-through, then the valley: fields, ponds, farmhouses, a farmer. The valley repeats ponds, field strips and one small farmhouse. In farmland this reads as natural, not as an error. | Closest to house watercolour of the round. Houses are mostly tile; the 土墙茅草 mix was thin. | farmer appears in several places; small, fine | Postable look; landing is generic |
| **F06B v1** | Boat with oar ahead (good), a big rock arch, a dark tunnel with petals, then the valley lower down: thatched house, fence, bamboo, a small bridge, golden fields, a pond. Lower landing means fewer, larger, more varied things and almost no repetition. | 3D render look, less watercolour. Sun flare. | none | Best variety at the landing |

## 3. A vs B, from the design side

- **F02:** round 2 (F02 v2) wins clearly. Its scene sentence gives every object a material and a place (白墙 / 木板门面, 蓝印花布 on 竹竿, 木头水阁), and those all showed up. The B prompt gives each object one clause inside a verb chain. Eigen rendered them as generic types, repeated the arch, invented fake signage and modern-looking rowers, and lost the watercolour look. F02E (English) is no better than F02B on design.
- **F06:** B wins on variety at the landing, because it lands low and close so only a few big different things are in frame. A wins on look and on the classic reveal, but its high landing shows many small copies.
- **What to take from each:**
  - From B: a moving event (boat), objects passing close to the lens, a lower and closer landing.
  - From A: material and colour for every named object, a written order of zones, the off-centre landing, and the style line weighted first.
  - B's ending ("绕着塔盘旋上升", "越过整个山谷") puts the landmark dead centre with tiled fabric below; A's off-centre landing is better.

## 4. The vertical frame, from the set side

**What 9:16 does to the set.** A vertical frame shows less width and more height, so the model has to fill the top and bottom of the frame. Whatever fills the top of the frame (the far city, the horizon) and the sides (the canal banks, street walls) becomes most of the picture. Those are exactly the zones we described least, so they come out as copies.

**Which clips feel wide:**
- **F01 v2 frames 1 and 2:** high altitude, horizon near the top, river winding up the frame.
- **F05 pro:** near, middle and far layers.
- **F06 landing:** high oblique over the valley.
- **F05b top half:** a tall subject fills the tall frame.

**Which feel cramped:**
- **F02B and F02E at water level:** two walls and a strip of sky.
- **F01 end frames:** the hall fills the frame, so we lose the sense of a capital.
- **F05 as a sideways move:** a handscroll is a horizontal form, and 9:16 shows a narrow slice of it at a time.

**How set design should change if we stay 9:16:**
1. **Build the world in height.** Name what sits at each level, top to bottom, and make each level a different kind of thing. For F05b: a pine in the clouds, then a cliff temple, then a waterfall, then a water mill, then a ferry landing. Four or five distinct levels, or the model stacks copies.
2. **Prefer tall landmarks,** like pagodas, gate towers, que towers, waterfalls, cliffs, tall pines and 牌坊. Long, low things (halls, bridges, city walls) only work seen from high and at an angle.
3. **Give the frame a curving line running up it,** such as a river, a road, a wall or a stair. It must bend. A straight vertical axis is what tiled F01 v1.
4. **Make left and right different** wherever the route has two sides (canals, streets, gorges): "左岸是…，右岸是…". In 9:16 the two side walls are most of the frame.
5. **Hide the filler.** Morning mist, haze, trees or water between landmarks: "远处的城笼在晨雾里，只露出几处塔尖和屋脊". It is period-true for watercolour, and the model can't tile what it can't see.
6. **Land on one tall subject with depth behind it,** placed in a third: the pagoda over the town, the crane on the 鸱吻, the hall on its terrace with mist behind.

**Format options, from the set side.** The cinematographer and creative director own the call; this is input.
- **(a) Stay 9:16** for routes that are naturally vertical or narrow: canals, streets, gorges, waterfalls, towers, windows (F02, F04, F05b, the F06 cave). With the rules above, these work.
- **(d) 16:9 for world-scale shots only:** the F05 handscroll, F01's capital overview, the F06 valley reveal. Wide is the native form of a handscroll and of a capital seen from the hills. One warning: a wider frame has more width to fill, so the same filler problem comes back sideways unless we name things left to right (as F05 already does).
- **(c) Generate 16:9 and crop to 9:16:** a centre crop keeps about a third of the width. It would cut off the landmarks we deliberately place on the thirds. If we go that way, the set has to put the main landmark near centre-frame for the crop, which fights the off-centre rule.

My recommendation is (d), with F05 as the first 16:9 test because it is the clearest case. Run F05 at 16:9 against F05b at 9:16 and see which holds more distinct things without stacking.

## 5. Fixes for round 3 (scene text only)

- **F01:**
  - Replace the open city zone with mist and terrain: "曲江池往北，城里的屋顶笼在晨雾里，只露出寺院的塔尖和一道土黄色的坊墙".
  - Keep the hall but say "屋脊上没有金饰" or "朴素的灰瓦屋顶" to stop the gilding.
  - Skip pro for city shots.
- **F02 (v2 is the base):**
  - Name the light source so the lanterns stop defaulting to red rows: "纸罩的小灯" or the existing "灯光从门板缝里透出来".
  - Write the two banks differently: "左岸是白墙人家，右岸是木板门面的店铺和茶楼".
  - For the end, put mist over the far town so only the pagoda stands clear.
- **F02B and F02E:**
  - If the B structure carries on, give each object its material, and make the two arches different kinds of thing (a dark wall gate in grey brick vs a humpback bridge with a willow on it).
  - Add "人物穿宋代的粗布短衣" if people appear, or "画面里没有人".
  - Fake-text plaques: say "门上没有匾额" or accept and cover in post.
- **F05:**
  - "桥正中只有一座朴素的木桥亭，灰瓦，没有红漆，没有灯笼".
  - Give the far peaks different shapes: "远处一座尖峰，一座平顶的山，一座被云遮住的山".
- **F05b:**
  - Replace the generic mid-levels with distinct levels: 峰顶老松 → 崖上的小庙 → 一道瀑布 → 瀑布下的水碾房 → 江边的渡口和一条渡船.
  - Say "只有一道瀑布" once, or name what the water does at each level so it can't restack ("瀑布落进深潭，再化成一条小溪流过水碾").
- **F06:**
  - The cave mouth needs scale: "山脚一个只容一条小船进去的黑洞口，洞口长着藤蔓".
  - For the landing, follow F06B: lower, one thatched house with a fence, bamboo and a pond in the foreground, fields beyond.

## 6. Flags outside my lane

1. **Style drift is now the bigger problem than variety.** F02B, F02E and F06B all went semi-3D, and F01 v3 pro went gilded and glossy. The B structure starts with "第一人称无人机穿越飞行" before the style line, which probably weights it toward drone footage realism. The cinematographer and creative director should decide whether the style line goes first in B.
2. **Fisheye and "water spray on the lens"** came out as round bubbles stuck on the frame (F02B v1 and v2). It looks like a bug, not spray. Suggest dropping it.
3. **F02B v1 frame 5** is a blur that reads like a crash or a cut. Worth checking whether it's a seam.
4. **Possible panda in F02 v2** (left bank, frames 3 to 5). Check before posting.
5. **Red lanterns return** in every F02 version without being asked for. That's a strong model default; we may need to accept a few and write the light around them.
6. **Pro model:** more detail goes into filler, not landmarks. For city shots it made tiling worse. Worth a lesson line.
7. **Suggested lesson for kb lessons.md (needs main chat to write it):** "2026-11-23, feixing: named landmarks render once; unnamed filler (city fabric, canal banks, empty frame height in 9:16) tiles. Name every on-screen zone or hide it with mist, trees or water. Vertical frames stack copies when the prompt has too few distinct levels (F05b)."
