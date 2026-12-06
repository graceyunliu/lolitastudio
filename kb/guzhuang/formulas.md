# Formulas

Patterns pulled from sources. Each says where it came from, so it can be dropped if it stops working.

## F1. Costume design sheet (format)
*From: 20261111_xianqingouji_yaoshi, _fuyan; 20261124_guguguangu_song7look (full figure with leader lines to flat-lay garment drawings, 89% saves); 20261125_jiangyuebai_nankuan, _xianqingouji_fuyan_nan (men's sheets with fabric close-ups); 20261126_touyishu_shougao (the same sheet made by an AI image model; labels must be added afterward)*

**As an image prompt:** the four-view character sheet template in `../shenmei/templates.md` turns an F1 legend into one generation (face close-up plus front, side and back).

Colored-pencil drawing on off-white paper. Headless dress form, full outfit, front view. Calligraphy title at the top. Right side: 4 to 7 swatches with leader lines to the garment. Optional enlarged detail of the key accessory.

**Use in production:** one sheet per character per costume = the costume entry in the character bible. Generate the garment image with no text, then add the title, swatches and labels with an HTML template (tier A), so the Chinese text is always correct.

**Prompt skeleton:**
> Colored-pencil fashion design sketch on off-white paper, a headless dress form wearing [outer layer: color + fabric + pattern], [inner layer], [sleeves], [skirt], [belt and pendants], soft hand-drawn shading, fine pencil texture, front view, full length, plain background, no text.

## F2. The belt is the class badge
*From: 20261111_xianqingouji_yaoshi; 20261125_jiangyuebai_nankuan (leather with beast plaques = noble, rope = scholar, red woven band + wrist guards = 江湖); 20261126_touyishu_shougao post C (蹀躞带, 连环佩, 错银带钩 with belt insets)*

Keep the robe silhouette; change the waist to change who the person is.

| Archetype | Waist | Palette |
|---|---|---|
| Immortal, cool scholar | silver 蹀躞带, jade and tooth pendants, pale tassels | 月白, silver grey |
| Daoist, exorcist | silk cord 绦带, peachwood carving, sachet | 鸦青, deep purple |
| Gentle noble (公子) | linked jade rings, pearls, double tassels | 石青, sheer white |
| Prince, general | gilded beast buckle, leather, amber, bells | 赭红, black edging |
| Scholar-official | silver-inlaid bronze hook, 玉璜 | silver brocade |
| Dark royalty | black jade dragon plaques on heavy leather | 玄色, gold weave |
| Hunter, frontier fighter | beast tooth, knife hanger, sharkskin belt | 墨绿, bronze |
| 侠客 | leather 蹀躞带 with old bronze, hemp cords | 竹青, cotton-linen |

## F3. Genre palette and tag order
*From: 20261111_shiguangkui_zhongtian*

Tag order that works as a prompt: **3 colors → garment pieces → hair → props → archetype word.**

| Genre | Colors | Fabric | Props |
|---|---|---|---|
| 种田 village heroine | plant dyes: 姜黄, 豆绿, 脏粉, 赭石, 奶黄 | cotton-linen, hemp, tie-dye | woven bamboo baskets, straw hat (斗笠), gourds, fans, braids |
| 侠女 within any genre | off-white + ink black | round-collar robe | wide black belt, leather bracers, high ponytail |

## F4. Craft → whole look
*From: 20261111_shiguangkui_feiyi; 20261124_tanniang_cixiu (embroidery as a 7-step process); 20261125_yanhong_wumian (five crafts, five lives: 苏绣, 云锦, 蓝染, 剪纸, 青瓷)*

Pick one 非遗 craft. It becomes the hairpin, the earrings, the held prop, the embroidery motif and the hem or edge pattern. Add 2 mood phrases.

> [hairstyle] with [craft] hairpin and [craft] earrings, holding a [craft object], [garment pieces with colors], embroidered with [craft motif], [mood 1], [mood 2].

## F5. Layered banquet look
*From: 20261111_xianqingouji_fuyan*

Women's formal dress in 3 to 4 layers, each its own color: top layer (比甲 / 半臂 / 大袖) → sleeves → skirt → ornament (璎珞). One contrast color per look, the rest tonal.

## F6. Formats that earn saves (content ideas)
*From: engagement on the cards above; 20261125_xianqingouji_fuyan_nan (men, 459 comments), _mingyue_woshi (bedrooms)*

- "If you time-traveled to ancient China, which would you wear?" with 4 to 8 numbered looks: high comments.
- "Prompt pack" grids where the tag list is the prompt: high saves (72% to 85% of likes).
- English version for TikTok or a carousel: the same looks, with what each piece is called and what it means. Nobody explains these to English audiences.
- **Second-person scenario beats a plain question.** "Your maid picked outfits for tomorrow's banquet, which will you wear?" drew 1,005 comments on 2,776 likes; the plain "which would you wear to a banquet?" drew 44 on 160. Cast the viewer as the heroine and give her a choice. *From: 20261111_xianqingouji_binv vs _fuyan.*
- **图鉴 (encyclopedia) grids earn saves** (50% saves on the crown post). *From: 20261111_xianqingouji_touguan.*

- **Three post types, three jobs** (all 80 闲情偶寄 posts): drama wardrobes win likes (~4.7K, ~30% saved), second-person choice posts win comments (up to 2,031), era and anatomy 图鉴 win saves (70% to 88% of likes). Plan a mix on purpose. *From: accounts/xianqingouji/INDEX.md.*
- **Save rates from the 2026-11-24 batch:** Song week-of-looks 89%, head-ornament catalog 90% (small account), embroidery process 82% (tiny), hairpins 74%, AI hairstyle prompt sheet 67% (but 6,683 likes and 246 shares, the biggest), identity cards 61%, game consort roster 33%. Reference sheets with named parts get saved; fan art of one game's characters doesn't. *From: the seven 20261124 cards.*

## F7. 图鉴 slide (format)
*From: 20261111_xianqingouji_touguan, _meixing; 20261127_aitujian_wenfang100 (100-cell numbered grid, 85% saves), _luobo_neiyi (2,915 likes)*

Cover: calligraphy title, 2×4 grid of portraits, item name under each (era in red for the brow post). Detail slide per item: big title (plus a red seal stamp), hero portrait on the left, two boxed insets on the right (front structure; side or material detail), then a text box (what it's made of, what it means, who wore it). Brow version uses 形制 (shape) and 气韵 (feeling) headings.

**Use:** a bilingual carousel template. Generate the hero portrait and the two close-ups as images (no text), render the title, labels and text box in an HTML template with Chinese and English side by side. Fits the C-drama companion idea directly: "8 crowns from Chinese dramas and what they mean."

## F8. Soft color clash (柔撞色)
*From: 20261111_xianqingouji_binv (looks 1 and 3)*

Pair two pastels from opposite sides of the color wheel at the same lightness: blush pink + sky blue + a pale mint tie; cream + nude pink + taro-purple trim. The post names it 粉青柔撞色 / 低对比柔撞色. Reads young, soft and expensive; avoids the flatness of a single pastel.

> pale pink wide-sleeve robe with sky-blue collar bands over a pale blue skirt, a pale mint sash, soft low-contrast pastel color clash

## F9. The crown is a woman's class badge
*From: 20261111_xianqingouji_touguan; 20261124_bumoyu_xianzong35fei (partly: only the empress's crown and the lowest rank's sparse pins read clearly; middle ranks blur)*

| Wearer | Crown | Palette |
|---|---|---|
| Empress, highest rite | 龙凤金冠 (gold dragon and phoenix, rubies, long tassels) | gold, red |
| Consort, titled lady | 金凤华冠, 点翠宝冠 | gold, jade green or kingfisher blue, pearls |
| Palace lady, noble daughter | 珍珠花冠, 柔粉花冠, 花簪珠帘冠 | pink, white, lilac, pearls |
| Noblewoman at a great occasion | 莲瓣珠冠 | sapphire blue, gold filigree |
| Immortal, priestess, purity | 白莲华冠 | white, gold, a touch of ruby |

Pairs with F2 (belt for men). For period work, check `eras.md`: these are 古风 designs; real Ming 凤冠 differ.

## F10. Brows set era and mood
*From: 20261111_xianqingouji_meixing*

Pick the brow with the era, then let it carry the emotion: 远山眉 (Han, gentle sadness), 柳叶眉 (any era, gentle), 桂叶眉 / 月棱眉 (Tang, bold), 八字眉 (Tang, sorrow). Name the brow in every portrait prompt for a recurring character; it is one of the first things that drifts.


## F11. Five-field look spec
*From: 20261111_xianqingouji_53 (traditional color outfits); 20261125_jiangyuebai_nankuan (three-swatch box per look)*

Describe every look in five fields, in this order. It works as a character-bible entry and as a prompt.

1. **配色** palette: three named colors (main + secondary + light neutral such as 月白, 牙白, 米白)
2. **形制** garments: top + skirt or robe + outer layer, using `vocab.md` terms
3. **暗纹** woven pattern: one or two motifs (see the pattern list; each has a meaning)
4. **配饰** accessories: one hair piece + one waist or neck piece
5. **气质** feeling and occasion: two words + where she wears it

Men's version (#54): **main color · secondary (inner, sleeves) · edging** + archetype.

## F12. Props and hanging gear tell the archetype
*From: #24 Tang men, #49 Wei-Jin men, #9 宣夜, #72 / #78 waist; 20261124_qiyuetujie_shenfen (ten women's roles, each with a 视觉识别 prop list); 20261125_xiaoran_zhongtian (commoner jobs by prop)*

Before choosing a robe, choose what the character carries and hangs from the belt:
official (鱼袋, 笏, 印绶), rider (knife, flask, quiver), dandy (sachet, wine flask, fan pouch), recluse (wine cup, orchid, hemp rope belt), 江湖 hero (studded belt, braided sword strap, gourd), lady (禁步, 香囊, 佩帨), girl (toy: kite, rattle drum, butterfly net).

## F13. Headwear is a job title
*From: #11 谢征, #34, #37, #7 裴文宣; 20261130_shuidong_xiezheng (逐玉 谢征 wardrobe, 8 looks: 展脚幞头 with a round-collar robe for office, silver-plated armor, dark embroidered robes, a coarse brown 交领 robe, a fur-edged moon-white robe; sources `sources/20261130_shuidong_xiezheng_01.jpg` to `_09.jpg`). Women's version: F18*

Same face, different head = different role: 幞头 or 乌纱帽 (official), 梁冠 / 进贤冠 (court), 獬豸冠 (judge), 小冠 + pin (noble at home), ponytail or braid (fighter, commoner), 网巾 (Ming man), 逍遥巾 or loose hair (recluse), feathers or helmet (warrior). Use this to show a character changing station without changing actors.

## F14. One signature per character, kept in every shot
*From: #14 魏娆 hair, #66 / #67 花钿, #44 / #39 eyes; 20261124_bumoyu_xianzong35fei (35 consorts told apart by peony color + robe palette + gold or silver metal)*

Pick and lock: eye shape (#44 / #39), brow (F10), one 花钿, one hair ornament, one waist piece. Name all five in every portrait prompt. These are what drift between shots; they are also what fans recognize.

## F15. Wedding by era, not cliché
*From: #25, #59, #12, #7*

All-red bride with 凤冠霞帔 is Ming and later. Tang is 红男绿女 (green bride, red groom). Pre-Qin and Han are black with red bands. Props: bride's 却扇 (fan before the face), groom's 红绣球 (red silk flower ball).

## F16. Post formats ranked by job (all 80 闲情偶寄 posts)
*From: accounts/xianqingouji/INDEX.md*

| Job | Format | Example |
|---|---|---|
| Reach (likes) | current-drama wardrobe or hair 一览 | #14, #17: ~4.7K likes |
| Comments | second-person choice sheet | #10: 2,031 comments; #5: 1,746 |
| Saves | structure 图鉴 (sleeves, waist, eyes, era by role) | #77: 1,809 saves; #49: 88% save rate |
| Shares | "find your birth-month X" | #40: 38 shares |
| Low | flat motif collages with no figure | #79, #80: under 20 likes |

## F17. Rank-ladder roster (format)
*From: 20261124_bumoyu_xianzong35fei; 20261127_xiaodangao_gongzhu20 (20 real princesses, one story prop each)*

A whole cast in rank order, one bust portrait each, 2×2 grids on white, vertical calligraphy label beside each (rank above, name below). The caption lists the roster by rank and marks who is dead or who is whose mother, which turns a portrait grid into a story. Fans answer by naming favorites.

To make rank actually visible (the source post doesn't), step the ornaments down the ladder:

| Tier | Head | Metal and flower |
|---|---|---|
| 皇后 | full crown with hanging side pendants | gold, pearls, no flower |
| 妃 | phoenix tiara on the bun, long 步摇 | gold and kingfisher blue |
| 仪 / 婕妤 | gold comb or flower crest plus pins | gold, one peony |
| 美人 / 才人 | pins and one peony | gold or mixed |
| 宝林 / 御女 | a few small pins, long loose strands | silver or plain, small flower |

**Use:** a cast-reveal post or carousel for any palace project (one character per frame, labels added in a template afterward, never in the generated image). Also works as a video: a slow push down the ladder, one portrait per beat.

## F18. A woman's hairstyle is cast by role
*From: 20261124_qingliangtu_faxing (45 styles, each tagged 适配 X); 20261125_shiguangkui_liuyang, _xiaoran_zhongtian (role name + 3 or 4 tags, same face); 20261127_yueliang_faxing (27 more, role pairs in vocab)*

Pick the role first, then the hair. Same face, different hair = different character.

| Role | Hair | Prompt phrasing |
|---|---|---|
| empress, palace consort | 盘龙髻, 鸾凤髻, 凌云髻, 高椎髻, 望仙九鬟髻 | very tall coiled updo with heavy gold phoenix ornaments and long tassels |
| favored consort | 堕马髻 | soft bun slipping to one side, loose strands, flower pin |
| matriarch (主母) | 盘桓髻 | layered coiled bun, neat and heavy, few dangling pieces |
| princess in full dress | 花冠髻 | bun set inside a flower crown |
| great-family daughter | 朝云髻, 百合髻, 垂云髻, 螺髻垂珠, 宝髻 | high cloud-rolled bun with pearls and a jade pin |
| new bride | 元宝髻, 同心髻 | two round lobes side by side, red ornaments |
| young girl | 双环髻, 双丫髻, 双螺髻, 垂鬟分肖髻 | two small loops or buns with ribbons, hair hanging behind |
| gentle girl, 江南 | 倭堕髻, 低盘簪花, 半挽垂髻, 涵烟芙蓉髻 | low loose bun, half the hair down, one flower pin |
| scholar's daughter | 反绾髻, 十字髻 | hair swept back and knotted simply |
| immortal, goddess | 飞仙髻, 瑶台髻, 云髻 | high soaring bun, silver and pale ornaments, ribbons |
| dancer | 凤尾髻, 惊鸿髻 | bun swept up like wings or a tail, long tassels |
| swordswoman, general | 朝天髻, 双刀髻, 单螺髻 | tall upswept knot or two blade loops, red ribbon, no dangles |
| foreign or borderland beauty | 灵蛇髻, 乌蛮髻 | heavy tall coiled bun with beads and a forehead chain |

**Use:** in a character bible, write the hair as "[name] ([English description])" and keep it in every prompt (F14). Many names are invented 古风 terms; for period work check `eras.md` and the hairstyle list in `vocab.md`.

## F19. Identity card (format)
*From: 20261124_qiyuetujie_shenfen; 20261130_yuguang_lingshi (item version: 品阶 · 材质 · 功效 · 适用 plus four close-ups)*

One slide per role: title "第N种: X" with a one-line hook, a half-length figure in her setting holding her prop, a hanging banner with a 4-character label, four numbered boxes (是什么 · 常见来源 · 身份特点 · 视觉识别), and a round seal with one sentence. Status is shown by setting and frame position too (嫡女 centered in the main hall in red; 庶女 off-center in a side room in lilac).

**Use:** casting slides and character-bible pages for a drama ("meet the women of the house"). Also an English explainer series: "10 kinds of women in a C-drama and how to spot them."

## F20. Poetic item names
*From: 20261124_xiaopu_fazan, _qingyeji_toushi; 20261125_yanhong_wumian (苏绣·百花引), ../shenmei palettes and 珍宝 posters*

Name a piece as **image or color (2) + feeling or action (2) + item**: 琼蕊白梅簪, 桃夭灼华簪, 金桂浮月簪, 紫藤挂云簪, 翠鸟飞舞步摇, 珠玉垂帘步摇. Group pieces by mood (清冷如仙 · 温婉灵动 · 梦幻缱绻 · 人间富贵), which maps to character types (cold immortal, gentle girl, romantic lead, rich lady).

**Use:** naming a character's signature hairpin (F14), Etsy or product titles, chapter titles.

## F21. Week of looks (format)
*From: 20261124_guguguangu_song7look*

Cover: seven full figures in a diagonal labeled Monday to Sunday, garment icons around them, bilingual title. Then for each day, a look slide (F1 style with leader lines to flat-lays and a big 周X stamp) and a text slide explaining each piece. End by asking what to cover next. 89% saves.

**Use:** "A week in a Song (or Tang, or Ming) wardrobe" in English, one era per post. Works as a 7-shot video too: same woman, one outfit per day, one setting per day.

## F22. The commoner heroine kit (种田, 江南, market)
*From: 20261125_xiaoran_zhongtian; 20261124_qiyuetujie_shenfen (绣娘, 医女); 20261127_manshuo_songnvzhiye (nine Song jobs with props), _xiaoman_shihe (food boxes by class)*

A working girl reads as working from five things, whatever the colors:

1. **Fabric:** cotton and linen in soft pastels (sage, lilac, butter yellow, pale blue), never brocade or gold.
2. **Sleeves:** narrow, or wide ones rolled or tied back.
3. **Apron or overskirt:** the clearest single signal.
4. **Hair:** braid, low bun, two buns with ribbon, or a headscarf or straw hat. Few or no pins.
5. **One work prop:** basket, steamer, herb pouch, tea tray, round fan.

Trousers under a short top = extra active (双丫髻少女). For a rise in station later in the story, change the fabric and add pins; keep her signature color (F14).

> young woman in a soft sage cotton crossed-collar top with sleeves tied back, cream linen skirt with a dark green apron, hair in a single braid under a faded headscarf, carrying a woven basket of herbs, morning light

## F23. Location bible: one place in three scales (format)
*From: 20261127_qiyue_yaowanggu (药王谷, 423 likes, 279 saves)*

Draw a world's key place before shooting it, in one style, numbered so the numbers carry across sheets:
1. **Overview map** from above: every spot numbered, a north / center / south key.
2. **Building plan**: the main compound, each building numbered.
3. **Interior plan**: the main room, each piece of furniture numbered.
4. **Eye-level scene cards**: 2 or more views with 4 to 5 labelled spots each, matching the map numbers.

**Use:** for any recurring location (a 山海经 valley, a palace, a sect), make this set first, then write scene sheets and blocking against it so every shot agrees on where things are. It is also a post format writers and readers save.
