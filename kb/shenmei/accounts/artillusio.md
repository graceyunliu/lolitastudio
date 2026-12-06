# Art iIIusio (小红书) · account page

Grace asked for a full review of this account. Full capture done 2026-11-30.

## Profile

- rednote ID qq862270229 (user `5d5df2f70000000001009a70`), IP Beijing. 2K followers, 14.1K likes and saves when captured. Bio: 硅基重构银幕 · 专注电影级质感 · 先锋AIGC视听叙事; tagged 影视博主, AI知识博主. Says it works in "AIGC 工业级短剧视效".
- 81 posts, 2026-05-16 to 2026-11-29: 73 videos, 8 image posts. Since mid-September, about one a day.
- **Main series: STYLE LAB (numbered, 01 to 67+), "视觉风格测试".** One film or game per post: a slideshow video of 20 to 30 generated stills of that world, a cover with the full English prompt, and a caption with 影视情绪, 核心视觉关键词, 提示词示例 and 测试结论. Also FRAME LAB 01 (one emergency-room scene).
- Tool: Midjourney, "纯提示词生成，未垫图" (prompt only, no image reference), RAW + Stylize 100 for film looks; 3D CGI wording for games (原神, 王者荣耀). Earlier posts (May to Oct): WebUI and ComfyUI tutorials, MJ + After Effects live-stream gift animations, and four essays on AI realism.

## The archive

- **All 132 images saved** in `../sources/20261130_artillusio_<postdate>_nNN_MM.jpg` (NN = order on the profile page, pinned posts first; the cover is `_01`).
- **All post text and cover prompts:** `../prompts/artillusio.md` (one section per post; cover prompts read by OCR).

## Top posts (by saves)

| Post | Date | Likes | Saves |
|---|---|---|---|
| 银翼杀手2049 冷雾废墟感 (STYLE LAB 10) | 09-30 | 1,532 | 1,835 |
| 胡金铨侠女 邵氏武侠 (STYLE LAB 08) | 09-28 | 227 | 337 |
| 湮灭 (STYLE LAB 05) | 09-24 | 201 | 254 |
| 赛博朋克2077 | 11-12 | 209 | 184 |
| 阿凡达水之道 | 10-18 | 209 | 183 |
| 蜘蛛侠：平行宇宙 | 11-11 | 206 | 181 |
| 王者荣耀 山海奇境 | 11-28 | 189 | 175 |
| 十面埋伏 国风武侠 | 09-26 | 150 | 174 |
| 地平线 | 11-04 | 169 | 167 |
| 水浒传 一半烟火一半肃杀 | 10-17 | 122 | 158 |

Chinese worlds covered (most useful to Grace): 侠女 (胡金铨), 十面埋伏, 笑傲江湖 (徐克), 倩女幽魂, 霸王别姬 (民国), 水浒传, 三国演义, 白鹿原, 天将雄师 (西汉边塞), 大话西游, 原神, 王者荣耀, 无尽火域.

## How the prompts are built

Every film prompt follows one shape (see `../templates.md`, 电影风格复刻):
1. `A live-action [era] 35mm motion-picture frame / cinematic still inspired by [Film (year)]` and, for auteurs, `the [quality] of [director]`.
2. A specific place **with a function and a history**: "a hidden Ming-dynasty rural paper workshop ... once used for paper production, now a covert hideout".
3. What it is built from, and what is left of its use: materials, wear, traces of abandonment.
4. Light, one short clause, natural and restrained.
5. `The palette should remain [mood], built around [5 colors]`.
6. Framing: shot size, angle, lens (`40mm spherical lens`), `slight optical softness and restrained film grain ... rather than a polished digital look`.
Games swap line 1 for `a high-end stylized 3D CGI animated cinematic still inspired by [game]`.

## What the account teaches (its own 测试结论, condensed)

1. **A style is a set of relationships, not a color or a filter.** 沙丘: scale of nature, restrained man-made space, scarcity; 权游: old stone, wood, black iron, wear, natural light; 倩女幽魂: the colors change from dry day to red underworld but the space, material age, light logic and HK film texture stay. Hold the relationships and the color can move.
2. **Reproduce, then transfer (复现 vs 迁移).** After 20 or so stills from the film, make 3 original places the film never showed; if they still belong to that world, the style is captured (哈利波特, 星球大战9). This is how to build a world bible for an original IP.
3. **Restraint makes it real.** 2049: the more restrained the future, the more it looks like the film. 湮灭: real nature first, anomaly only in patches, no strong glow. 十面埋伏: color can be strong but must obey real light and historical texture. 银河护卫队: the future needs a sense of time, worn traces.
4. **Fantasy needs a real base.** 霍比特人 "why AI fantasy looks like game CG": material, light, weather, scale and spatial relations first; dragons and magic after.
5. **For 武侠, people in real space beat 仙气.** 胡金铨: real forests, bamboo, temples, where people stand, action and empty space matter more than an immortal glow.
6. **A world needs its full chain of places.** 风之谷: settlement → ruins → toxic jungle → coast → relics; 侏罗纪: nature plus the park's facilities; 疯狂的麦克斯: forts, vehicles, industry, settlements.
7. **Continuity across stills (战锤40K, 10 frames of one fight):** "the hard part is making frame 10 remember frame 1": same people, place, action direction, light and color, while the shot size changes.
8. **Testing method (水浒传):** fix the seed and the composition, change only the stylize value, compare architecture, material, perspective and mood.
9. **Essays on realism (Jul to Sep):** a 100-word prompt plus one good film still beats a 1,000-word prompt; AI defaults to idealised average beauty, real film texture comes from flaws; build your own reference image library. Characters: pick the base model for its texture, cast the bone structure for the role, lock it with a three-view sheet. Realism = Material × Physics × History (skin SSS, uneven roughness, weathering; cloth physics; props with contact and wear). VISTA: judge a frame by the gap between intent and what the viewer gets, not by "which one is cooler".

## For Grace

- The film-prompt shape is the strongest reusable piece: it already matches our KB rules (physical terms over mood words, five-color palette, lens and grain). Added to `../templates.md`.
- Reproduce-then-transfer is the method for a 山海经 house style: write the relationships, test on known places, then on places no one has seen.
- Realism QC for faces and skin added to `../../craft/faces.md`.
- The 2049 post's numbers (1,835 saves) came from one sharp idea: "the opposite of the cyberpunk you expect". A title that names what the style is *not* is worth trying for her own posts.
