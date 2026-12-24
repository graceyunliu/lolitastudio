---
library_setting: any
---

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
- **Establish a city from the street, looking up** (Grace, Dec 8; establishing shots, 仙侠 cities too). Put the camera at a walker's height and tilt up into a world layered in height: bridges stacked over bridges, a rail line, things flying overhead, trees and one lit shop at street level. Slow push or tilt, about 4 s a shot. For a 仙侠 city: stacked 廊桥 and 飞阁, boats or 御剑 figures overhead, a lit 茶肆 below. Production designer writes the layers into the set line. *From: `sources/20261208_dreamora-scifi-city-streetlevel*` (AI, Instagram). Seen once.*
- **Shot ledger:** add a `composition` field per shot (thirds L/R, center-by-intent, OTS, lead room direction, horizon high/low) so QC can check it.

## Eastern composition: 三远, Northern vs Southern Song, three layouts
*From: 小红书 穿行 "北宋与南宋的审美差异" (2026-11-27, `../shenmei/cards/20261127_chuanxing_songshanshui.md`) and 严陵阿祖 "东方构图的高级感" (2026-11-25, 10 slides, sources `sources/20261127_yanling_dongfanggoutu_01.jpg` to `_10.jpg`). Untested.*

**三远 (郭熙):** 高远 looking up at the peak (power, awe) · 深远 looking into layer behind layer (depth, mystery) · 平远 looking across level distance (calm, open). Choose one per shot.

**Two Song framings:**
- **北宋 全景式:** whole mountain, main peak centered, layers stacked to the top, tiny people. For establishing shots and scale. Seen again Dec 10 in a glitter shan shui Grace likes (`../shenmei/cards/20261210_zhiyi_yunqishanting.md`): pavilion low on one side, egrets in the foreground water.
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

## Game concept art (three posts by 耿嘉辉 / 灯光狮)
Three 小红书 posts by one game concept artist, studied Nov 21 to Dec 7. They apply to any film. One check covers all three: the squint test (in "Shape relationships" below).

### Sets that tell a story
*From: 小红书 耿嘉辉 / 灯光狮 "游戏美术原画拆解（十三）", 2026-11-21 (172 likes, 70 saves). Five annotated concept paintings from Cyberpunk 2077: Phantom Liberty (Marthe Jonkers, Alexander Dudar, CD PROJEKT RED) and The Last of Us Part II (Naughty Dog, One Pixel Brush). Sources: `sources/20261129_dengguangshi_changjing13_01.jpg` to `_06.jpg`. Untested. The account posts a numbered series; later issues may be worth a look.*

1. **Ruin is structure, not dirt (环境叙事).** Show the roof broken open to the sky, cables sagging across the view, plants grown in from outside. Draw how it broke and what grew in first; add grime last.
2. **Give a size reference (尺度参照).** Put a person and a vehicle in the same frame as a huge thing, at their true scale; the hall feels vast without being drawn bigger. For a 山海经 creature: a person and a cart or a tree beside it.
3. **Leave a path for the eye (视线引导).** In a busy street, the road is one continuous shape running in from the near corner; buildings and clutter stay on the two sides. Lay the path first, then the buildings, clutter last.
4. **Frame the ruin, leave a bright gap (框景构图).** Dark trunks and walls close in the sides, a fallen bridge sits overhead like a heavy door frame, and the light opens in the middle where the person stands.
5. **A small warm accent wins (色彩焦点).** A grey-green city, a little orange fire, and heavy smoke wrapped around it: the distant fire still pulls the eye because it is the only warm color. Don't paint the whole city orange.

Check: the squint test below; the path, the frame and the bright gap should still read.

Prompt phrasing: `collapsed concrete bridge overhead framing the view like a heavy doorway, dark walls closing in on both sides, a bright open gap in the middle where a small figure stands` · `vast grey-green ruined city, one small orange fire in the distance wrapped in thick dark smoke, the only warm color in the frame`.

### Light that shapes and leads
*From: 耿嘉辉 / 灯光狮 "游戏美术原画拆解干货分享（十四）", 2026-11-29 (84 likes, 43 saves). Six annotated paintings from 007 First Light (Irene Andersen, Mees van Hout, Thomas Pulluelo). Sources: `sources/20261130_dengguangshi_changjing14_01.jpg` to `_07.jpg`. Untested. Same series as "Sets that tell a story" above.*

1. **Three lights, three jobs (灯光塑形).** Key light from one side sets the form (where the bright side sits gives direction); fill only lifts the dark side to show detail without flipping light and dark; rim light draws an edge along the neck and back to separate the subject from the background.
2. **Material decides the highlight (灯光与材质).** One lamp leaves three shapes: wet floor = a full mirror reflection; wall and fog = only a soft gradient; metal pipe = one narrow bright line. Set roughness per material: wet floor lowest, metal a narrow highlight, walls highest.
3. **Brightness gap leads the eye (高光差).** Give the target the one brightest patch; keep the surroundings lower; leave one small secondary highlight. Check: the squint test below; the centre must read brightest.
4. **Rim light separates (轮廓光).** When subject and background are close in brightness they blur together: in front of a bright background make the subject a dark silhouette; in front of a dark background add a narrow back rim only on the outline.
5. **Indoor soft light (室内柔光).** Soft light comes from a large source: long transitions, not a brighter room. Texture shows through relief, grilles and inlay; drop the floor roughness a little to keep one bright reflection so the soft light does not go grey.
6. **Ambient light has a direction (环境光).** Light enters from one side and falls off across the room; the middle ground carries the falloff; the shadow side stays dark but the foreground outline still reads. Don't fill evenly with skylight.

Prompt phrasing: `single key light from the left shaping the form, low fill on the shadow side, thin rim light along the shoulders separating him from the dark background` · `wet stone floor mirroring the lantern, matte walls with only a soft gradient, a single narrow highlight on the bronze` · `soft daylight entering from one side of the hall and falling off toward the back, the far side dark but the foreground silhouette still readable`.

### Shape relationships (构成关系)
*From: 耿嘉辉 / 灯光狮 "详解游戏美术中的构成关系", 小红书, 2026-11-17 (309 likes, 257 saves). 20 pages; examples from Control and Control Resonant (Remedy) and other concept art. Sources: `sources/20261207_dengguangshi_goucheng_01.jpg` to `_20.jpg`. Same author as the two parts above; general for any film (Grace, Dec 7). Untested on our generators. Where it repeats a rule above, it is marked "confirms".*

The point: two frames with the same detail and quality, and the one people pick first is the one that reads at a glance. The difference is not how well things are drawn but how the shapes relate.

1. **The squint test, with numbers.** Blur the frame, drop the colour, squeeze it to four grey levels. A good frame still reads as three or four big blocks of brightness and the brightest block is where the eye should go; a frame that breaks into many small pieces was never organized, and more detail will not save it. (This is the one check for all three posts; it replaces the separate blur-and-grey checks they had.)
2. **Point, line, area.** A lamp, a person or a window is a point; edges, roads and cables are lines; walls, sky and ground are areas. What a thing is in the frame depends on its share of the frame, not its real size: the same person is a point far away and an area up close.
3. **Big, medium, small (6:3:1).** Three equal shapes leave the eye bouncing with nowhere to start. Make one big, one medium, one small, by area roughly 6:3:1 (the same idea as 60-30-10 in interior colour): the big one sets the structure, the medium one the zones, the small one carries detail. The smallest is often the focus: size and importance are not the same thing.
4. **Light and dark first.** Brightness is read before colour and detail, so plan the frame in black, white and grey before colour (photographers call it 看影调). Light comes after composition: it strengthens the light and dark blocks you already have; it cannot rescue a frame without them. (Confirms "a small warm accent wins".)
5. **Busy and quiet (疏密).** Detail spread evenly reads as noise. Pack detail at the focus and leave rest areas elsewhere: big plain walls, ground, sky (疏可走马，密不透风).
6. **One direction.** Every line (perspective, roofs, roads, cables, how props lie) points the eye somewhere; lines that point everywhere make the eye wander. Gather them on the focus or the path. (Confirms "Leave a path for the eye".)
7. **Balance.** Symmetry reads stable and solemn: halls, gates, rituals, bosses. Off-balance, heavy near the pivot and light far out, reads natural and alive. Choose by what the viewer should feel.

Named layouts from the post (options): **all lines to the centre** (a domed hall, cables like spokes, one bright cold point at the end: a boss room or an altar); **frame plus scale** (V-shaped cliff walls, the brightest light in the gap, tiny figures on a bridge); **symmetry with a heavy top** (the darkest mass hangs overhead on thin supports, details squeezed into one bright floor strip: pressure); **frame plus one curve** (all straight lines and one elliptical ring that becomes the skeleton); **one-point perspective plus frame within frame** (every line runs to a red-lit doorway); **one pillar splits the space** (a giant column halves the frame, repeated motifs climb it to a skylight).

Its one-line summary: 大块先分，主次再定；疏密有致，方向归一；一处最强，其余让路。

**For our pipeline:** block the composition in the still or the layout guide before the look prompt; run the squint test at the stills check (three or four blocks, the brightest on the focus); shrink a frame to thumbnail size and check it still reads (a phone viewer sees it small).

## Framing that carries the plot (seen Dec 7; Grace keeps the idea)
Grace (Dec 7): camera choices should "resonate with the meaning of the plot", never be there "to make the video look more skillful". Before a framing or insert goes into the plan, answer: what does this tell us about the story right now? If the only answer is that it looks skilled, drop it.
- **Outsider through a gap.** In 悍妻进门 the heroine who woke up in a stranger's life watches her new family through a gap in the door (11, 23.5, 51.5 s): she has not stepped in yet. Deck: `frame_in_frame`.
- **Distance as an empty seat.** In 《徐徐赴新光-2》's back-seat wide (15 s) she sits against the far door holding funeral chrysanthemums, the empty middle seat between them; he faces her, she faces forward.
- **Push in at the line that lands.** 《年下舅舅》: the camera pushes to his eyes as the child says her mother's name (4.5 to 6 s).
- **The neglect nobody says.** 《年下舅舅》: the child's bare feet among broken bottles (28.5 s); the last crumbs in her palm (noodles part, 2 to 3 s); hands tight on a glass under a smile (44 s).
- **Crowd geography.** In a crowd the hero crosses the screen one way from start to end; every camera and every face in the crowd points at her; one overhead wide re-establishes the whole crowd with her at the centre (the umbrella), then back to her level (《我的超级女星》 1 to 37 s; Grace picked it, Dec 8; `sources/narrative-refs/20261208_zhoutianyu-*`).
- **Status gap in one wide.** He in rags and chains on the dark side of a wooden post, she in bright silk in the sunbeams on the other side; the post splits the frame (prisoner first sight, 0 and 10 s). Then his point of view at her through the bars. Deck: `frame_in_frame`.
- **Contrast in one frame.** A man in a black suit with a row of bodyguards, praying with eyes closed before a golden Buddha: power and humility at once, before anything happens (CEO temple, 0 to 4 s; 83.9K likes). Grace (Dec 8) picked it.
- **Height says the relationship.** He lands crouched on the railing right above her; she looks up at him (Boss Drama 20.5 to 23 s). Who is higher in the frame, and who looks up, shows the dynamic before a word.
*Sources: `sources/narrative-refs/20261207_tinycinema-*`, `_tb1king-*`, `_axin-*`, `20261208_pinedrama-bossdrama-entrance*`, `_pinedrama-prisoner-first-sight*`, `_ceo-temple-first-sight*`. Each seen once.*

## Showing a character's power: angle, light and the face (options; seen Dec 8)
*From: Boss Drama (PineDrama AI 短剧 ad, `sources/narrative-refs/20261208_pinedrama-bossdrama-entrance*`). Seen once. Grace (Dec 8) picked the light and the camera angles. **Use when** a character should read as powerful or arrive as a hero; any genre.*
- **Camera below her almost the whole way:** boots at ground level, torso and face from below, the bow and the knife against the sky.
- **One light per section, and the light touches the eye:** a gold ring of light sweeps behind her profile and crosses her eye (3.5 s); cold blue god rays in the forest; a sunburst straight behind the drawn bow. Write the light's path and where it hits the face into the prompt, not only its colour.
- **The biggest hero frame sits on the music drop** (bow into the sun at 9.8 s). Confirms `editing.md`: only the three or four biggest cuts on a beat. Deck: `music_build_reveal`.
- **A power wakes on the face, in macro** (any power awakening, hero or villain; Grace, Dec 8). The mark on the forehead ignites and settles into an ornament as he smiles (6.5 to 10.5 s); his hands cross over his face and pull away to reveal it, then hold a pose (20.5 to 25 s). Keep the effect on the face, not around the body. Deck: `mark_ignites`, `hands_reveal_face`. *From: a live-action 仙侠 fan edit, `sources/narrative-refs/20261208_veilofshadows-face-awakening*` (28.5K likes, 2,705 saves).*
- **A look into the lens, on purpose.** For a villain or a power awakening a seat may propose the character staring into the lens, marked as a choice (Grace, Dec 8; an exception to L079, which still holds everywhere else). Deck: `look_into_lens`.

## Group formations that tell power (options; seen Dec 10)
*From: 君蛟Ai, AIGC 短剧站位提示词 (小红书 carousel, 23 likes, 39 saves; `sources/20261210_junjiao-zhanwei-formations.md`, with the four prompts word for word). Seen once, untested. Grace (Dec 10) picked all four: the formation tells power, and the top-down group shots. **Use when** a group shares the frame in a story entrance, a court or power scene, or a fight or ambush. Power and position stay one tool, not a habit (`../shenmei/taste-profile.md`).*
- **Place the group so the layout says who protects, who commands and who is trapped,** and write the layout into the prompt and the blocking: who stands where, facing which way, how far apart. A named formation also keeps AI group shots from clumping.
- **品字形护卫 (triangle guard).** The lead at the back centre, one close guard on each side, a vanguard in front. The lead is the calm one behind the shield: an escort, a noble or 太子 arriving, a sect leader's patrol, the 盟主 entering.
- **环形防御阵 (rings of defence).** The lead or the precious object at the centre, two or three rings of guards round it, shot straight down or slightly above. The circle reads as siege and loyalty at once: guarding the master, a palace guard, a pill-refining array, a 镖 escort holding out.
- **双龙出水夹击 (pincer).** Two wings sweep in on curved paths from left and right onto the target in the centre; the commander stands behind the middle. The target is trapped before anyone strikes: an ambush, closing on a traitor, 逼宫, two sects against one demon.
- **一字长蛇阵 (long column).** One column, vanguard, guards, the lead just ahead of the middle, a rear guard. Shoot it from above, at a high diagonal or low and following from behind, so the line runs deep into the frame: a march, a caravan, a procession, a flying line of 御剑 cultivators.
- **Cast lineup (option).** The whole cast walks toward the camera side by side, spaced evenly, each in their own look (Donghua Ph trailer, end; Grace picked it Dec 10). An ending or a title beat for a series.
- Top-down suits the rings and the pincer best (Grace picked the top-down group shots); the column wants depth. The source prompts are 9:16 stills: rebuild them in our shot-line format rather than pasting them. Untested: `to-try.md` row 30. Deck: `top_down`.

## 仙侠 scene types: flight vs spell (rough guide, untested; Dec 10)
*From: an AI search answer on 小红书 summarising 15 posts (Grace's screenshots, `sources/20261210_xhs-ai-summary-xianxia-flight-spell.md`). Second-hand and unmeasured: the numbers are a rough guide to check on our first test, not targets (Grace, Dec 10). Grace picked the two templates, the energy path, the film study list and the failure checks (lesson L088).*

Before planning a 仙侠 scene, ask which kind it is. They want different framing, length and sound.

| | 御剑飞行 flight: space tells it | 法术爆发 spell: a drama arc |
|---|---|---|
| Feeling | freedom, smallness, the size of the world | force, pressure, impact; something is happening |
| Figure's share of the frame | about 5 to 15% | about 30 to 60% |
| Shot length | 3 to 8 s | 1 to 3 s; 3 or 4 shot sizes inside 10 s (wide, medium, close, extreme wide) |
| The environment | the lead: cloud sea, bamboo sea, a mountain gate, a waterfall; its changes show distance and time | answers the spell (L074): the ground cracks, trees bend, water shakes, rocks fly |
| Camera | slow, smooth, long: a one-take through a forest, an aerial dive in, FPV through cloud, top-down. Move with the flight, or against it for speed (she flies right, the camera trucks left) | fast: an orbit that shows the whole spell, a pull back from low with slow motion as the energy spreads, a crash push, fast cuts at the peak |
| Sound | wind, robes, a far bell; no lines, little or no music | dense: blasts, breaking, low rumble |

- **Spell beats:** charge, release, shockwave, aftermath (the summary gives 2 to 3, 1 to 2, 1 to 2 and 1 to 2 s), with a half beat of stillness before the next burst. In a video prompt keep the charge short (`fight-rhythm.md`, 起势: under 1 s or the model poses); a longer charge is built in the edit from inserts.
- **The energy path is written, not "she casts a spell":** see `seedance-prompting.md`, "Before sending".
- **To study (拉片) for how 仙侠 / 武侠 cinema should feel:** 《英雄》, 《十面埋伏》, 《刺客聂隐娘》, 《新龙门客栈》, 《卧虎藏龙》. Study for the instinct of which shot fits which moment, not to copy frames. 《英雄》's look is already a style file: `styles/zhang-yimou-ink/`.

## 仙侠 / 武侠 music videos and story fights (scoped; Dec 7, each seen once)
**Applies to: 仙侠 / 武侠 music videos and story fights only** (Grace, Dec 7: not for other video types such as dialogue 短剧 or 现实题材). Sources: `sources/fight-refs/20261207_suifeng-wukong-buddha-cinematic*` (R28), `sources/20261207_zetian-jiumen-mv30*`.
- **A witness for the fight.** Cut to a watching face when a hit must mean something (孙悟空: the monk at 0.6, 38.3, 87.2 s).
- **Eyes are the hero's will.** Plan open, shut and relit as beats; an eye closing or opening can mark each chapter (孙悟空 3.0, 13.6, 29.0, 42.4, 85.3 s; 武则天 7.4, 14.2, 20.4 s). Deck: `eye_chapter_mark`.
- **Eyes ignite on the line.** Time the eyes lighting up to the exact moment a key line or caption appears (孙悟空 无相: 应众生去 at 21 to 23 s; Grace picked it, Dec 8, 仙侠 / 武侠 only; `sources/fight-refs/20261208_suifeng-wukong-wuxiang*`). Use sometimes, not as a habit (taste profile).
- **Every beat has one face close-up and one very wide frame; the face sits on the turn** (武则天: six close-ups, 20% of the runtime).
- **Power by size in frame.** Small under something huge when weak; at the vanishing point with rows facing her when strong (武则天 1.2 s against 4.7 s).
- **Wonders: a tiny figure under something enormous** (a dragon in the clouds, a whirlpool sea, a phoenix, a giant demon, lightning wings). In the effects compilation Grace saved (Dec 8, `sources/20261208_xianxia-fx-showcase*`, live-action, 20.5K likes, 3,474 saves) nearly every shot is built this way; she picked the wonders and the scale. Inside a story film use a short wonder stretch; a standalone showcase post is fine too (Grace, Dec 10: both, by format). Seen again Dec 8 and 9: a tiny 哪吒 against a huge dragon (A2), and a cultivator before a black hole, a galaxy and a ring gate, cut from extreme close-ups of his eye and hands straight to tiny-figure wides (B4); Grace picked both, the cut from an extreme close-up for power showcases (`sources/20261209_review-packet-wuxia-and-guofeng-mood.md`). Deck: `wonder_stretch`.
- **Surreal set pieces as set design (option).** The strange thing is built into the set, not laid on top: a ring of water spinning round the swordsman, a girl behind cracked glass, a moon-sized yin-yang disc behind two silhouettes (神雕侠侣 surreal, A5). Grace picked them (Dec 8) for wuxia adaptations, fantasy or dream sequences and standalone concept trailers. Untested: `to-try.md` row 21.
- **Before every attempt, one wide of the speck against the giant (0.7 to 1.7 s), then straight to the face** (孙悟空 8.6, 22.0, 27.5, 97.3, 122.8 s; second sighting of "Wide, then close" in `action-principles.md` rule 13).

## Intimate moments: inserts or one take (seen Dec 6 and 7; options)
- **Inserts between faces** make it poetic: kiss close-ups of 1 to 2 s with a water drop and a white lotus cut between (青梧阙 ep 7). Deck: `cutaway`.
- **One unbroken take** makes it feel real: a couple on a sofa, she laughs, hides her face in her sweater, glances back (小酒儿, 15 s; one 0.2 s black blink hides a join, deck `black_blink`).
- **Restraint.** No confession, no touching; a look carries it (the 戏中人 opera short; Grace likes it, Dec 7). Fits 罗真与杨也.
Choose per scene. *Sources: `sources/narrative-refs/20261206_qingwuque-*`, `_xiaojiuer-*`, `20261207_mingxingnadianshi-*`.*

## Wides: rare and on purpose (a principle, not a rule; Grace's pick, Dec 19)

In a short drama or music video most shots are medium, close or extreme close. Use one or two wides to show where we are, and hold one back for the turn if the story has one. Give every wide a job; a wide with no job is a dead shot. At the shot plan, count the wides and name each one's job. From: @花海 《浅谈ai剧的学习心得》 (Douyin, 4,010 saves; source note `kb/craft/sources/20261219_huahai-ai-drama-talk.md`); This Guy Edits (save the big wide, use it once, at the moment that matters).

## Fixed visual anchor across scenes (Grace's pick, Dec 21)

When a piece repeats one beat across many places, give the hero the same framing every time: same size, same angle, same light on the face (Calliope: his face lit by the phone, centered, medium close, in a bedroom, on a motorbike, before a dragon, in space). The viewer reads "same beat, bigger world" instantly, and the changing background does the escalation. Source: `sources/narrative-refs/20261221_calliope-instant-reply-boyfriend_notes.txt`; structure in `../story/structure.md`, Running gag to a pattern break.

## Places that feel lived in (Grace's picks, Dec 23; seen once each)

A street reads as real when the people in it have their own errands: they carry, turn, pass close to the lens and block the lead for a moment (`sources/narrative-refs/20261223_beicheng-street-*` 0 to 7, 15 to 18 s). A plain setting reads as real when one natural light does the work (`sources/narrative-refs/20261223_zilangjun-*`). Ask what the background would be doing if the leads were not there.

## No dead areas

Every large area of the frame needs texture or motion, unless the stillness is planned and has a job (`action-principles.md` rule 6). A big region that is one flat colour and does not move reads as pasted in, and it makes a moving shot look like a still: sky inside a gate, a plain wall, an empty floor. Give it something that lives: cloud drifting through the opening, wind on water, mist, dust, cloth, a reflection that moves.

Write it into the prompt for any frame-within-a-frame (gates, windows, doors, rings): say what moves inside the opening. After a take, the measured check flags regions that stay unchanged for too long (AGE-408, not built yet); look at each flag and keep it only if the stillness was planned.

Examples (each one is a sighting, not a rule of its own):
- 九重天 take 1, Dec 6: in take B the first gate held a flat dark-blue disc of sky, and Grace said the opening "looks like a still"; take A filled the same ring with moving cloud and read as alive. Seen once.

## Test log

| Date | Engine | Shot | Rule | Result |
|---|---|---|---|---|
| | | | | |
