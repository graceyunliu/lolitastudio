# Composition (构图)

Where to put things in the frame so the shot reads as cinema, not CCTV. Pairs with `camera-moves.md` (how the camera moves) and `pov-and-seams.md` (first-person shots).

Source: a 94-second 运镜构图 video Grace shared on 2026-11-11, plus its top comments. Prompt lines below are ours. **All untested** until the test log has a row.

## The core idea

"Looks like surveillance" vs "looks like a film" is not about equipment. It is composition: **composition decides where the viewer's eye goes.**

## Three rules

| Situation | Wrong | Right | Prompt line |
|---|---|---|---|
| **Dialogue** | both people in profile, centered, flat to camera: looks like an interrogation; the viewer doesn't know who to watch | **over-the-shoulder (过肩)**: one person's blurred shoulder in the foreground, focus on the other, who sits on a third. Depth and presence, like standing beside them | `over-the-shoulder shot from behind [A], [A]'s shoulder and hair blurred in the foreground, focus on [B] placed on the right third, shallow depth of field` |
| **Movement** | person walking dead center with no space ahead: feels like they're about to hit a wall | **lead room (呼吸空间)**: leave empty space in the direction they look or move. The viewer imagines where they're going | `[subject] on the left third, walking toward screen right, open space ahead of her in the frame` |
| **Horizon** | horizon across the middle, half sky half ground; the person has nowhere to sit | **horizon off-center**: low horizon for vast sky, high horizon to stress the land stretching away | vast: `low horizon in the bottom third, wide sky`; land: `high horizon in the top third, ground stretching into the distance` |

## Three-line summary

1. Don't keep the subject centered; put it on a third (黄金点).
2. Leave space on the side the person looks or moves toward.
3. Horizon never in the middle: go high or go low.

## The counterpoint (top comments)

The video is too absolute. Composition serves the story, not the other way round:

- A **centered, CCTV-like** frame can be the right choice when the scene is about loneliness, being watched or being small and controlled.
- **Over-the-shoulder** can read as spying or eavesdropping, not presence. Use it on purpose when that's the feeling.
- **Blocked lead room** (space behind, wall ahead) is how you show a character trapped or with nowhere to go.

So: default to the three rules, and break them only when the emotion asks for it. Write the reason in the shot list.

## How this maps to our work

- **First-person / 梦女 POV shots:** there is no shoulder to shoot over; the viewer is the hero. The POV version of rule 1 is a foreground element of "your" body (sleeve edge, hand, fan, teacup) soft in the frame, with the other character on a third looking at the lens. See `pov-and-seams.md`.
- **Palace and court scenes:** centered symmetry is correct for power (the throne, a ceremony). Save it for those moments so it keeps its weight; use thirds everywhere else.
- **Landscape establishing shots** (楚汉 battlefield, 大明宫): low horizon for the sky and scale before a battle; high horizon for an army or road stretching away.
- **Shot ledger:** add a `composition` field per shot (thirds L/R, center-by-intent, OTS, lead room direction, horizon high/low) so QC can check it.

## Eastern composition: 三远, Northern vs Southern Song, three layouts
*From: 小红书 穿行 "北宋与南宋的审美差异" (2026-11-27, `../shenmei/cards/20261127_chuanxing_songshanshui.md`) and 严陵阿祖 "东方构图的高级感" (2026-11-25, 10 slides, sources `sources/20261127_yanling_dongfanggoutu_01.jpg` to `_10.jpg`). Untested.*

**三远 (郭熙):** 高远 looking up at the peak (power, awe) · 深远 looking into layer behind layer (depth, mystery) · 平远 looking across level distance (calm, open). Choose one per shot.

**Two Song framings:**
- **北宋 全景式:** whole mountain, main peak centered, layers stacked to the top, tiny people. For establishing shots and scale.
- **南宋 截景式:** one corner of a cliff or shore, subject pushed to one side, the rest empty. For loneliness, longing, the end of a film.

**Three layouts (严陵阿祖, slide 9):**
| Layout | Space | Feeling | Use |
|---|---|---|---|
| 中轴式 axial | symmetric, layered toward a center line | 庄重, 宏大, 正统 | palace, ceremony, a title |
| 偏置式 offset | subject on one side (about 0.38 / 0.62) | 灵动, 叙事 | most story shots |
| 留白式 negative space | big empty area, small subject | 空灵, 含蓄 | mood, endings, poems |

**Depth tools (slide 7):** foreground occlusion (遮挡), scale change (尺度), haze with distance (雾化), repetition receding (重复, e.g. gate after gate).
**Text with image (slide 6):** text can sit behind the mountain (穿插), be partly covered by it (遮挡), or align to the building's lines (对位). Use for `lgc.py card` title cards.
**Negative space (slide 4):** 留白 is a pause, not an absence; it tells the eye where to rest.

Prompt phrasing: `Southern Song cropped composition, a single cliff corner on the left third, a lone boat, vast empty misty water filling the right, ink wash` · `Northern Song panoramic composition, monumental central peak, layered mountains rising to the top of the frame, tiny travelers at the bottom`.

## Sets that tell a story (game concept art)
*From: 小红书 耿嘉辉 / 灯光狮 "游戏美术原画拆解（十三）", 2026-11-21 (172 likes, 70 saves). Five annotated concept paintings from Cyberpunk 2077: Phantom Liberty (Marthe Jonkers, Alexander Dudar, CD PROJEKT RED) and The Last of Us Part II (Naughty Dog, One Pixel Brush). Sources: `sources/20261129_dengguangshi_changjing13_01.jpg` to `_06.jpg`. Untested. The account posts a numbered series; later issues may be worth a look.*

1. **Ruin is structure, not dirt (环境叙事).** Show the roof broken open to the sky, cables sagging across the view, plants grown in from outside. Draw how it broke and what grew in first; add grime last.
2. **Give a size reference (尺度参照).** Put a person and a vehicle in the same frame as a huge thing, at their true scale; the hall feels vast without being drawn bigger. For a 山海经 creature: a person and a cart or a tree beside it.
3. **Leave a path for the eye (视线引导).** In a busy street, the road is one continuous shape running in from the near corner; buildings and clutter stay on the two sides. Lay the path first, then the buildings, clutter last.
4. **Frame the ruin, leave a bright gap (框景构图).** Dark trunks and walls close in the sides, a fallen bridge sits overhead like a heavy door frame, and the light opens in the middle where the person stands.
5. **A small warm accent wins (色彩焦点).** A grey-green city, a little orange fire, and heavy smoke wrapped around it: the distant fire still pulls the eye because it is the only warm color. Don't paint the whole city orange.

How to check a still: blur it and turn it grey; the path, the frame and the bright gap should still read.

Prompt phrasing: `collapsed concrete bridge overhead framing the view like a heavy doorway, dark walls closing in on both sides, a bright open gap in the middle where a small figure stands` · `vast grey-green ruined city, one small orange fire in the distance wrapped in thick dark smoke, the only warm color in the frame`.

## Light that shapes and leads (game concept art)
*From: 耿嘉辉 / 灯光狮 "游戏美术原画拆解干货分享（十四）", 2026-11-29 (84 likes, 43 saves). Six annotated paintings from 007 First Light (Irene Andersen, Mees van Hout, Thomas Pulluelo). Sources: `sources/20261130_dengguangshi_changjing14_01.jpg` to `_07.jpg`. Untested. Same series as "Sets that tell a story" above.*

1. **Three lights, three jobs (灯光塑形).** Key light from one side sets the form (where the bright side sits gives direction); fill only lifts the dark side to show detail without flipping light and dark; rim light draws an edge along the neck and back to separate the subject from the background.
2. **Material decides the highlight (灯光与材质).** One lamp leaves three shapes: wet floor = a full mirror reflection; wall and fog = only a soft gradient; metal pipe = one narrow bright line. Set roughness per material: wet floor lowest, metal a narrow highlight, walls highest.
3. **Brightness gap leads the eye (高光差).** Give the target the one brightest patch; keep the surroundings lower; leave one small secondary highlight. Check: turn it grey; the center must still read brightest.
4. **Rim light separates (轮廓光).** When subject and background are close in brightness they blur together: in front of a bright background make the subject a dark silhouette; in front of a dark background add a narrow back rim only on the outline.
5. **Indoor soft light (室内柔光).** Soft light comes from a large source: long transitions, not a brighter room. Texture shows through relief, grilles and inlay; drop the floor roughness a little to keep one bright reflection so the soft light does not go grey.
6. **Ambient light has a direction (环境光).** Light enters from one side and falls off across the room; the middle ground carries the falloff; the shadow side stays dark but the foreground outline still reads. Don't fill evenly with skylight.

Prompt phrasing: `single key light from the left shaping the form, low fill on the shadow side, thin rim light along the shoulders separating him from the dark background` · `wet stone floor mirroring the lantern, matte walls with only a soft gradient, a single narrow highlight on the bronze` · `soft daylight entering from one side of the hall and falling off toward the back, the far side dark but the foreground silhouette still readable`.

## Test log

| Date | Engine | Shot | Rule | Result |
|---|---|---|---|---|
| | | | | |
