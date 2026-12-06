# AI造梦画坊 (小红书) · account page

Grace asked for everything this account posts. Full capture done 2026-11-25.

## Profile

- rednote ID 94514114391 (user `6aa0bf1f0000000013032800`), IP Guangdong. 666 followers, 5.3K likes and saves when captured.
- Bio: 每天分享一个人物形象, take requests in comments; points to @小漫的ai漫剧笔记 for AI video lessons.
- 43 posts from 2026-09-21 to 2026-11-25, close to one a day. 40 image posts, 3 videos.
- Every post is an AI character for AI 漫剧 (AI short drama) with the full prompt, either in the caption or printed on the last image.
- Models named in posts: image2 (Day2), image2.5 (posts 04, 08, 09). Video post 02 is a reference-video remake prompt.

## The archive

- **All 253 images saved** in `../sources/20261125_aizaomeng_NN_MM.jpg` (NN = post number, 01 = newest).
- **All prompts, verbatim:** `../prompts/aizaomeng.md` (55 KB, one section per post).

## Style families

| Family | Posts | What it looks like |
|---|---|---|
| 3D国漫 game CG portrait (the house style) | most: 01, 03 to 06, 11, 14, 16, 17, 19 to 24, 31 to 35 | 半写实3D国漫游戏CG, porcelain skin, huge eyes with catchlights, layered sheer sleeves, dense gold-and-pearl hair ornaments, soft glow |
| Character sheet (四视图 / 三视图) | 06 to 10, 13, 15, 18, 20, 25, 27, 30, 37, 38, 42, 43 | 16:9; left 40 to 43% face and upper-body close-up, right front, 90° side and back full bodies at equal height; pale grey background; same face and costume in all views |
| Profile card (资料卡) | 39, 40, 41 | modern campus leads: turnaround + face expressions + outfit swatches + name and stats, realistic 3D |
| Photoreal 古风 portrait | 26 | "不是AI模板脸", slight asymmetry, visible skin texture, 50 or 85 mm, black background, rim light |
| Mood portrait with story caption | 01, 03, 11, 17, 24, 33, 34, 35 | one emotional hook in the title (破碎感, 战损, 女帝, 小道姑下山) |
| Video | 02 (remake: swap people and background from reference images), 12 (POV: which boat would you sleep in), 36 (top-down bird's-eye interior, snow outside) | |

Themes: 仙侠 male and female leads, 神女, 西域 dancer and princess, 苗疆 boy and girl, 藏风 girl (6 looks), 鲛人, 九尾狐, 采药女主, 唐风少女, 雪境美人, 小道姑, 女帝, 魔尊 vs 仙君 pair, gothic, a blond Korean-style boy, campus leads.

## Engagement

| Post | Likes | Saves | Note |
|---|---|---|---|
| 08 采药女主 (green, 4-view + 10 scene shots) | 283 | 168 | best: a whole character pack in one post |
| 31 深海鲛人 | 203 | 103 | |
| 14 公子世无双 | 184 | 135 | male lead |
| 23 偷得浮生半日闲 | 149 | 69 | |
| 34 女帝 | 135 | 62 | |
| 43 Day1 仙侠男主 sheet | 127 | 108 | 85% saves: the plain sheet + bilingual prompt |
| 26 真人感 photoreal | 109 | 105 | 96% saves |

Save rates run 50 to 100%. People save this account for the prompts.

## How the prompts are built (the reusable part)

Their character-sheet prompts follow one order. Template in `../templates.md` (四视图角色设定).

1. **Canvas and render:** aspect (16:9 sheet, 9:16 or 2:3 portrait), 精致半写实3D国漫游戏CG, background color.
2. **Layout:** left 43% face and upper body, right 57% front, 90° side, back full bodies, equal height, head to toe in frame, no overlap; "四视角五官、妆容、发型、发饰、服装与比例完全一致".
3. **Face:** age (约20岁, 年轻成年), face shape, skin, eye color and shape, lashes, eye makeup, nose, lips, expression. Very specific (灰茶色杏眼, 眼尾微扬).
4. **Hair and ornaments:** hairstyle, then every ornament by position (发冠, 额饰, 耳坠, 流苏).
5. **Costume top to bottom:** collar and top, sleeves, waist (腰封 with its jewels and hangings), skirt layers, with fabric and embroidery each time (F1 in words).
6. **Pose per view:** what the close-up shows, how each full body stands.
7. **Camera and light:** 平视, 柔和漫射光 or 棚拍光, palette named as 4 to 5 colors with 低饱和.
8. **Quality and bans:** PBR 织锦与薄纱, 高精度刺绣, 无文字、无水印.

Other techniques worth stealing:
- **One prompt, many variants** (post 37): keep the base, change one field to get five 立绘.
- **Same character, many outfits** (post 13): lock face and makeup, change garment cut, brocade, headwear and jewelry.
- **Portrait framing in words** (post 01): face width about half the frame, eyes as the first focus, head cropped at top, a few fingers entering from the left edge.
- **Bilingual prompt** (post 43): Chinese then the same in English with "character design sheet, turnaround reference sheet" leading.
- **Pose fix for male sheets** (post 39): write in 双肩自然放松下沉、膝盖放松不绷直 to avoid stiff or hunched poses.

## Fit for Grace

- Same audience and tools as Grace (AI 漫剧, image2.x). This is a near-competitor and a prompt reference in one.
- The 4-view layout is exactly what Studio's References step needs for a character: one image gives the face close-up and the turnaround.
- Translate the template to English for GPT Image; keep the field order.
