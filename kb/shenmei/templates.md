# Prompt templates

## 新中式珍宝海报 (Chinese treasure poster)
*From: cards/20261125_muli_zhenbao. Untested by Grace.*

One template, swap the object. Vertical 7:10. The post's own text (Chinese), lightly trimmed:

> 创作一幅超精致、高级梦幻的新中式传统工艺艺术海报。主体为【器物】，准确保留其历史形制、结构与传统工艺，不改变器物品类。整体呈现东方古典雅奢、非遗工艺美学与当代艺术摄影融合的视觉风格，具有珠宝级精细度和博物馆艺术品的质感。
> 竖版7:10，暖象牙白、奶油米白手工石膏墙面为背景，具有细腻纸张纤维、浅砂纹、刮刀纹与自然光影。背景融入雾蓝灰、黛青色矿物肌理，形成不规则斜向色域，表面散布极细的香槟金箔碎屑。
> 画面中上部或右侧设置一扇精致的中式圆形或海棠形木质花窗，浅金木框与传统几何窗棂，窗内隐约可见青灰色水墨远山、云雾、淡金山脊。
> 【器物】位于画面右侧偏中，斜向悬置，完整清晰，是唯一视觉焦点。真实呈现材质：鎏金花丝、掐丝珐琅、白玉、竹木、丝绸或瓷釉。
> 主体周围搭配白色梅花、玉兰或牡丹，花瓣温润半透，点缀蓝灰色叶片、珍珠与金丝纹样。首饰类可加细金链、珍珠流苏、透明水滴晶石和蝶形花丝配饰。几条极薄的透明绡纱从主体后方穿过，呈S形曲线，纱面带极淡金线刺绣。
> 柔和自然侧光，微距工艺摄影质感，突出金属光泽、珍珠虹彩、纱面透明度、花瓣层次与真实接触阴影。
> 左下留白处竖排四字中文主题【主题】，克制的东方书法字体，下方一枚小巧朱红印章。
> 主色：奶油白、浅雾蓝灰、珍珠白、香槟金。禁止荧光色、廉价塑料、卡通感、过饱和、杂乱装饰、随机漂浮珠宝、畸形器物、粗糙3D渲染。

Ten swaps from the post: 花丝步摇｜花影流金 · 蝴蝶金簪｜蝶梦芳华 · 白玉佩饰｜玉映清辉 · 山水折扇｜清风入画 · 桐木古琴｜琴韵悠然 · 青花瓷瓶｜瓷韵清华 · 鎏金香炉｜云烟凝香 · 雕漆宝盒｜锦匣藏珍 · 苏绣团扇｜锦绣芳华 · 琉璃宫灯｜灯影流光

**For Grace's pipeline:** drop the text line (render titles in a template afterward), translate to English for GPT Image. Fits Etsy listing hero images, a character's signature item card (guzhuang F14, F20), and 图鉴 carousels.

## 四视图角色设定 (four-view character sheet)
*From: accounts/aizaomeng.md (posts 08, 09, 18, 43), cards/20261125_huitong_dongfang5. Untested by Grace.*

Field order used across the AI 漫剧 community. Fill each bracket; keep the order.

> 16:9横版，精致半写实3D国漫游戏CG，[性别与年龄]四视图角色设定图，[背景色]纯净背景，柔和明亮棚拍光。左侧43%为正面面部及上半身大特写；右侧57%依次为正面全身、朝右90度侧面全身、背面全身，三个全身等高排列，头顶至鞋尖完整入镜，互不重叠。四视角五官、妆容、发型、发饰、服装与比例完全一致。
> [脸：脸型、肤色、眼色与眼型、睫毛、眼妆、鼻、唇、神情]
> [发：发型，然后按位置列出每件发饰：发冠、额饰、耳坠、流苏]
> [服装由上到下：领与上衣、袖、腰封及其挂饰、裙的层次；每层写颜色、面料、刺绣]
> [姿态：特写展示什么；正面自然站立；侧面展示什么；背面展示什么]
> 平视镜头，柔和均匀漫射光，低饱和[4到5个颜色]配色。PBR织锦与薄纱材质，高精度立体刺绣，发丝细腻，无文字、无水印。

English lead-in that the account pairs with it: `character design sheet, turnaround reference sheet, four views layout, large close-up portrait on left, full body front view, full body side view, full body back view, ...`

**For Studio:** this is a References-step image: one generation gives the face close-up and the turnaround for a character. Fill the face and costume fields from the bible (guzhuang F1, F11, F14).

## 动物系脸型 casting sheet (modern photoreal character, 现代言情)
*From: cards/20261205_liubai_animal-face-male (seven male types, 21K likes, 22.7K saves). Untested by Grace.*

A lineup template: hold every field but face, hair and wardrobe equal across the cast, so characters can be compared and later masters stay consistent. Field order, keep it:

> 9:16竖屏，超写实[高级时尚人像 / 清新时尚人像]，[年龄][东亚男性/女性]，[身材]，具有[两个气质词]的[天鹅/狐/鹿/蛇/兔/犬/猫]系脸特征。
> [脸：脸型，额头，颧骨，下颌线，下巴]
> [眼：眉形，眼型，眼尾方向（上扬 / 下垂），瞳色，眼神三个词]
> [鼻，唇，嘴角]
> [发：长度，颜色，造型]
> [服装：颜色和面料，与气质对应]
> 正面站立，头部端正，双眼平视镜头，[神情]。大半身构图，拍摄至大腿上部，灰色摄影棚背景，[柔和通透 / 冷调]布光，真实皮肤纹理，无动物特征、无文字、无水印。

What each type is made of (the face words live in `prompts/liubai-animal-face-male.md`):

| Type | Face | Eyes | Wardrobe and hair | Reads as |
|---|---|---|---|---|
| 天鹅 | long, clean jaw, long chin | narrow, level | white couture suit, hair swept back | proud, cool, distant |
| 狐 | narrow, high cheekbones, sharp jaw | long, tail lifts hard | apricot suit, silk shirt, shoulder-length | lazy, sly, alluring |
| 鹿 | soft, long, small chin | large, round almond | cream shirt, soft fringe | clean, gentle, a little innocent |
| 蛇 | narrow diamond, pointed chin | thin, slight lift, faint wine-red lids | black suit, low-tied long hair | cold, pressing |
| 兔 | small, round cheeks | round, tail drops, 卧蚕 | white knit, soft curls | sweet, shy, obedient |
| 犬 | squarer, solid chin, broad shoulders | almond, tail drops, thick flat brows | white tee, denim jacket, buzz cut | sunny, warm, loyal |
| 猫 | inverted triangle, V jaw | long, tail lifts | black sequin suit, silver-grey crop | aloof, sharp, judging |

Rules it teaches: name the archetype, then describe it only in geometry (`无动物特征` keeps ears and fur out); the eye-tail direction does most of the work (lifted reads cold or sly, dropped reads soft or warm); wardrobe colour and hair finish the type. For a series cast, pick types that contrast with each other.

**For Studio:** a continuity-gate image for a modern series: one sheet per lead in the same setup, then the four-view template above for the master. Write the bible's face field with these geometry words.

## Realism check: skin, cloth, props (no plastic look)
*From: `accounts/artillusio.md` (essays 2026-07-25, 08-02, 08-23). Untested.*

AI defaults to idealised average beauty: poreless skin, perfect symmetry, even light. Film texture comes from controlled flaws. Realism = material × physics × history.
- **Skin:** light should enter the skin at ears, nostrils and edges under side light (subsurface scattering); roughness and shine must vary across the face (dry patches, a little oil, soft highlights), not one even sheen; weathering that tells the life (sun, cold, age). More pores alone still reads as silicone.
- **Bone structure by role:** cast the face for the story (a worn father: deep-set eyes, hard weathered jaw, imperfect features); avoid strong expressions on a master sheet; lock it with a three-view sheet before video.
- **Cloth and props:** fabric falls by its weight; props show contact and use (worn handles, stains where hands go).
- **A real photoshoot as the reference** (Grace, Dec 8: "real, natural light"): sunlight through leaves in patches, a real place with real ground, loose cloth and hair moving in wind (slow motion helps), shallow depth of field, one white accent. Source: `sources/20261208_changan-olive-forest-shoot*` (live action). Palette `palettes.md` 林间橄榄.
- **Reference beats adjectives:** a short prompt with one well-chosen film still usually beats a long prompt of "more real, more detail".

Prompt phrasing: `natural skin with subtle subsurface scattering at the ears and nose under side light, uneven micro-roughness, faint dryness on the cheeks, no airbrushed smoothness`.

## Stills Grace kept (prompt log: what made them work)
*Every still Grace really likes is logged with its prompt word for word in the project's `source/kept-stills.md`; patterns that hold go here. First entries: aurora-lake, Dec 10, two ChatGPT stills (fire shockwave 9:16, wide plate 16:9). Seen once each; they confirm the Realism check above.*

- **Call it a photograph, not an image:** "an unretouched film photograph, shot on a 50mm lens at night, shallow depth of field, matte, visible film grain". The wide plate keeps the same line ("unretouched night photograph with fine grain").
- **List the flaws, then the no-list, in capitals if it matters:** "FACES MUST LOOK LIKE REAL PEOPLE: visible skin pores, uneven skin tone, faint freckles, snowflakes melting on skin, chapped lips, wet hair stuck to her cheek, tired real expressions; no airbrushing, no doll or game-character look, no perfect symmetry".
- **One light per face, named by its source:** his face side-lit by orange firelight, hers by the soft cold blue of the sky.
- **A power as a physical event, not an effect:** "real fire, not an effect": where it starts (his palm, at ground level), what the world does (steam off the ice, the ice cracking and heaving in a ragged circle, chunks caught mid-air, robes whipped), and a no-list for game effects ("no dome, no glowing ring, no rune, no transparent shell, no light streaks"). Same idea as the energy path and L074, for stills.
- **Colour by zone:** blue-white at the fire's core, orange only at its edges, dark grey night, dull scratched ice; one small red (a silk thread on her wrist).
- **Matte, worn materials:** "matte heavy fabric with worn embroidery"; ice "flat, dull and matte, scuffed grey-blue, powdery snow, hairline cracks, no sparkle, no glossy shine".
- **Turn the glow down by name:** aurora "a faint pale green band low behind the mountains, barely visible, not neon, with more visible stars".
- **Editing a plate you like: lock, then change two things.** "Same exact scene and layout as the last wide plate", every landmark named by its position, "same camera position and framing", then "Change only two things" as a numbered list.

## 大色域 + 微场景 poster (big color fields, tiny scene)
*From: cards/20261126_doris_dasheyu (1,056 likes, 898 saves); cards/20261127_tuolu_dongfanghaibao (same prompt in simplified Chinese, 5 more examples: 春茶采摘, 莲波采香, 染云成衣, 雪净庭阶, 晒粮时节). Untested by Grace.*

Abstract torn-paper color fields with a tiny human scene tucked between them; season and labor as the theme. The post's prompt (traditional Chinese as posted, trimmed):

> 設計一張現代東方編輯美學海報，主題【主題】，主色【色系】，9:16直式。
> 以大面積不規則手工紙色塊，透過層疊、圍合、穿插與負空間構築抽象場域，避免普通寫實風景與平行色帶。保留約四成暖白留白，遠看色彩與大形，近看人物故事。
> 融合細膩紙漿顆粒、天然纖維、水彩暈染及礦物顏料沉積，撕邊自然、薄透啞光，乾淨而有呼吸感，避免髒污、噪點與厚重陰影。
> 在色塊之間安排【微場景】，人物正自然地【動作】，人物與道具僅佔畫面2%–5%，不擺拍。少量【文化器物】真正參與勞作，以微小暖色點睛。
> 採用疏朗宋體排版，搭配含蓄的四字詩意標題、一行副標與兩行短句，讓文字呼應季節、動作與感官，不喊口號。

Swaps from the post: 採茶, 曬穀, 染布, 製陶, 採蓮, 掃雪. The examples: 春野逐趣 (girl and dog, green), 蓮塘採香 (boat in lotus pond), 歲晚橘香 (picking persimmons, orange), 雪庭初靜 (sweeping snow, navy).

**For Grace:** the "figure takes 2 to 5% of the frame, 40% warm white" rule is a strong establishing-shot recipe, and pairs with the `palettes.md` tables (pick a palette, then the season). Drop the text line for video stills; add titles in a template.

## 闪金山水 (glitter shan shui, a world look)
*From: 知意 云栖山亭 (`cards/20261210_zhiyi_yunqishanting.md`). Grace picked it as a look for a world (Dec 10). Untested by us.*

A calm painted world: layered mountains in mist and fine rain, thick oil-like strokes, glitter and gold-leaf flecks on ridges, clouds and water, a small red pavilion, egrets in still water. Palette `palettes.md` 云栖闪金; layout 北宋 全景式 (`../craft/composition.md`). Made as dance backgrounds, so it suits slow, still or looping shots behind a figure.

Prompt phrasing: `traditional Chinese shan shui painting in thick impasto, layered mountains stacked to the top of the frame in blush pink and slate blue, mist and fine rain, glitter and gold leaf flecks on the ridges and the water, a small red pavilion on a rocky shore, white egrets standing in still reflective water, calm, pale grey and warm white sky`.

## 电影风格复刻 (film-world still)
*From: accounts/artillusio.md (STYLE LAB series; 2049 post 1,532 likes, 1,835 saves). Midjourney, prompt only, RAW + Stylize 100. Untested by Grace.*

> A live-action [1970s 35mm motion-picture frame / cinematic still] inspired by [Film (year)] [and the [quality] of [director]], depicting [a specific place, what it was for and what it is now]. The space is built from [materials], with [props and structures] layered into [a spatial idea]. [Traces of use or abandonment: stains, wear, growth]. [Light in one clause: soft cold diffused skylight / late-afternoon subdued sunlight]. The palette should remain [mood], built around [five colors]. Frame the scene as a [shot size] with [composition], using a [40mm spherical] lens, slight optical softness and restrained film grain to preserve an authentic live-action quality rather than a polished digital look.

For games or stylized worlds the first line becomes `Create a high-end stylized 3D CGI animated cinematic still inspired by [game]`.

**Rules that come with it:** give the place a function and a history; describe what the style is, through its relationships (scale, material, wear, light logic), not a filter; keep anomalies, glow and saturated color local; after 20 or so stills of the known world, test 3 places the film never showed (reproduce, then transfer).
