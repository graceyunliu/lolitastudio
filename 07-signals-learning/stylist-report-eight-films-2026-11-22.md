# Stylist report: styling the eight films from the 古装 knowledge base (2026-11-22)

The stylist pass for the eight films in `claude/watercolor-film-slate-research.md`. The aim is to make every film read as Chinese antiquity at first glance, through dynasty, dress, color, pattern and objects, so nobody mistakes it for Ghibli. Every item names its knowledge-base source (`kb/guzhuang/...`); anything marked **new** is not in the knowledge base.

## The short version

1. **Give each film one dynasty, and keep it.** `eras.md` rule: "never let the model mix eras." The picks are Ming for the palace films, Song for the scholar's study, Wei-Jin for the painter, and Tang 青绿山水 for the celestial film.
2. **Costumes must read from behind and at a distance.** Every costume line below is built from silhouette, two or three named traditional colors and one signature object. Fine jewelry and layered ornaments won't show in Eigen's wide shots, so none are used.
3. **The biggest Chinese tells are objects and architecture, not clothes.** Palace lanterns, carved-red-lacquer hand warmers, celadon, oil-paper umbrellas, lattice windows, red walls with glazed tiles. The knowledge base has the craft objects (`shiguangkui_feiyi`) but no architecture at all. That is its biggest gap.
4. **Name the patterns.** Each one carries a meaning (`_71_70_79_80_patterns`): 冰裂梅花 for the cold palace, 竹纹 for the scholar, 祥云 and 松鹤 for the celestial film. A named pattern is a Chinese tell that no Western style has.
5. **Optional style-line test:** add "工笔淡彩, 宣纸纹理, 留白构图" (fine-line pale color, rice-paper texture, empty space) to the style line. It moves the look toward Song painting and away from anime backgrounds. Test it on one shot first, since your current look is the one you like.

## Film by film

### 1. 《冷宫猫》 The Cold Palace Cat
- **Dynasty:** Ming. Its red walls, 立领袄 and 马面裙 read as the late imperial palace, and Ming is fully covered in the knowledge base (`_56_ming_futingyun`, `_20_women_by_era_colors`). Western fans picture the cold palace in Qing dress (Yanxi, Ruyi), but the knowledge base has no Qing garments. Ming is close enough to feel familiar while looking like our own.
- **Consort, base look (paste into every prompt):**
  `一位年轻女子，乌黑长发挽成一个低低的发髻，只插一支素银簪，穿月白色立领长袄，外罩一件褪色的豆绿比甲，下着素白马面裙，没有任何首饰。`
  Sources: 立领, 比甲, 马面裙 (`_56_ming_futingyun`); the plain silver pin as a disgraced woman's only ornament is a new idea built on 玉笄 (`_50_women_hair_ornaments`).
- **Winter layer, added on top:** `外披一件鸦青色的长披风，领口一圈白毛。` Source: the 玄月素雪 winter palette, a 披风 with fur (`_53_traditional_colors_women`), and 毛领 (vocab).
- **Cat:** pure white with a thin red cord and one small bronze bell round its neck. **New**, based on 玎珰 bells (`_60_62_waist_ornaments2`). The bell gives a sound cue and stays readable at a distance.
- **Colors:** 朱砂红 for the palace walls and the pardon lantern; 月白 and 豆绿 for her; 鸦青 for winter; 秋香黄 for the autumn ginkgo (`_53`).
- **Patterns and objects:**
  - 冰裂梅花 cracked-ice plum on the window lattice. It means enduring the cold (`_71_70_79_80_patterns`).
  - A carved red lacquer hand warmer, 剔红手炉 (`shiguangkui_feiyi` #8).
  - A woven bamboo seed basket (`shiguangkui_feiyi` #3, 道明竹编; `shiguangkui_zhongtian`).
  - A celadon lotus jar, 青瓷 (`shiguangkui_feiyi` #9).
  - The pardon lantern as a palace lantern with red silk tassels, 宫灯 (`shiguangkui_feiyi` #10).
- **Visual hooks:**
  - Red walls and yellow glazed tiles under snow.
  - The cracked-ice plum lattice.
  - A lone red lantern against white snow.
- **Knowledge base gaps:**
  - Palace architecture: walls, glazed tiles, cold-palace courtyards.
  - Qing palace dress.
  - 冬至 customs, such as dumplings and the 九九消寒图 plum-blossom chart.

### 2. 《夜雨书斋》 Rain Study
- **Dynasty:** Song. The exams, the scholar's robe and the four refined arts (`_40_19_flower_goddesses_song_arts`) all point there, and Song is the softest palette.
- **Scholar, leaving:**
  `一位年轻书生，穿素白襕衫，下摆一道深蓝色的襕边，系一条蓝色丝绦，头戴黑色软巾，背着一只竹编书箱。`
  Source: 襕衫秀才, plain white with a dark blue hem band, blue cord, black cap (`_18_song_men`). The bamboo book box is **new**.
- **Scholar, returning:**
  `一位白发老人，穿洗旧的灰白直裰，系同一条蓝色丝绦，头上裹着幅巾。`
  Sources: 直裰 and 幅巾 (`_18_song_men`, `_37_41_hairstyles`). Keeping the same blue cord lets viewers recognise him.
- **Cat:** the same white cat with its red cord and bell, so it becomes a recurring character.
- **Colors:** the 雨过天青 palette of 天青, 豆绿 and 牙白 (`_53`); 竹青 bamboo outside the window.
- **Objects:**
  - The Song four arts as set dressing: an incense burner, a 建盏 tea bowl, a flower vase, a hanging scroll (`_40_19`).
  - An inkstone and brush pot, matching the F08 clip you already like.
  - A round lattice window.
  - The bamboo-pattern motif, 竹纹 (`_71_70`).
- **Visual hooks:**
  - The round window with rain and bamboo shadow.
  - The incense smoke.
  - The 襕衫 hem band on a back view.
- **Knowledge base gaps:**
  - Song study furniture, 文房 objects and window lattice types.
  - Old age: white hair and older men's dress.

### 3. 《宫墙两猫》 Two Cats on the Palace Wall
- **Dynasty:** Ming, in the same palace as 《冷宫猫》, so the films share one world.
- **Cats:**
  - White cat: the red cord and bell, as in 《冷宫猫》.
  - Black cat: **new**, a gold-colored collar with a small round jade disc. It echoes the 羊脂玉连环佩 idea (`yaoshi` #3) and makes it a palace cat to the white cat's exile.
- **People:** only tiny, distant palace maids in 比甲 (`_56`), if any at all.
- **Colors:** 朱砂红 walls, 琉璃黄 tiles (**new**), 石青 sky, and a 玄黑 and 月白 pair for the two cats.
- **Objects:**
  - A bronze brazier (**new**).
  - The roof-ridge beasts, 脊兽, as a backdrop. **New.** The knowledge base only has 狻猊 as a buckle (`yaoshi` #4).
  - The palace lantern (`feiyi` #10).
- **Visual hooks:**
  - Roof ridges with their row of ridge beasts.
  - Red wall against yellow tile.
- **Knowledge base gaps:**
  - Roof beasts and palace roofs.
  - Pet culture in Chinese history, such as the Song cat-adoption custom 聘猫.

### 4. 《再遇》 We Have Met Before
- **Dynasty:** the man in 《白狐与他》 is stylized immortal 古风. The reincarnated scholar is Ming.
- **New scholar:**
  `一位年轻书生，穿石青色交领道袍，月白色里衣，鸦青色缘边，头顶束发戴一顶素木发冠，腰间系一条浅绿色丝绦。`
  Sources: the 青玄套 literatus colors of 石青, 月白 and 鸦青 (`_54_57_traditional_colors_men`); the Ming 道袍 with a plain wooden crown (`_32_men_by_era`). The pale green cord echoes the pale green sash from 《白狐与他》, a deliberate cross-life link.
- **Fox:** the silk streamer appears only inside the painting, and the fox wears nothing. **New** idea.
- **Objects:**
  - The hanging scroll.
  - The 博古 antiques shelf (`_71_70` 博古纹).
  - A celadon vase.
  - A candle.
- **Visual hook:** a scroll of the old world unrolled inside the new world.
- **Knowledge base gap:** how scrolls are mounted (handscroll versus hanging scroll).

### 5. 《雪夜报恩》 The Fox Repays
- **Dynasty:** stylized, the same world as 《白狐与他》, as a prequel.
- **The man:** his fixed line from 《白狐与他》, plus a winter layer: `外披一件鸦青色带兜帽的斗篷，戴一顶竹编斗笠。` Sources: 斗篷 for night travel (`_68_69_74_capes_shawls`); 竹编斗笠 (`shiguangkui_zhongtian`).
- **Colors:** 鸦青 night; the warm 栀子黄 lamp (`_53`); 牙白 snow kept only in the distance.
- **Objects:**
  - A wind lantern.
  - A gourd and a woven bamboo backpack basket (`shiguangkui_zhongtian`).
  - A bundle of herbs (**new**).
  - A mountain hut with a paper window (**new**).
- **Visual hook:** a straw hat and a lantern in deep blue snow.

### 6. 《非妖》 They Were Never Monsters
- **Dynasty:** Wei-Jin. That is the era of 《搜神记》 and the 志怪 tales, and its loose layers are the most distinctive silhouette.
- **Painter:**
  `一位清瘦的画师，长发半束，额上系一条黛青色额带，穿黛青色轻纱大袖衫，里面是素白长衣，衣带宽松，背着一只木画箱。`
  Sources: 黛青雅致款, the painter-poet in blue-black gauze over white (`_49_weijin_men`); 半束发, half-up hair, and 额带, a headband (`_32`, `_34_men_headwear`); 褒衣博带, loose robes and a wide sash (`_20`). The painting box is **new**.
- **Colors:** 黛青, 月白, 烟青, 苍绿 (`_53`, `_54_57`).
- **Objects:**
  - Brushes and a silk painting scroll, 绢本.
  - Bamboo slips (`_49_weijin_men`).
  - Cloud scrolls, 云纹, on the painted guardians.
- **Visual hooks:**
  - Wei-Jin wide sleeves in mountain mist.
  - The animals turning into ink drawings at the end.

### 7. 《石狮与猫》 The Kitten and the Stone Guardian
- **Dynasty:** Ming. Stone lions at temple gates are mainly Ming and Qing.
- **Kitten:** a small version of the white cat, already wearing the red cord and bell. That makes it the cold-palace cat's origin.
- **Colors:** 朱红 temple doors, 鸦青 night, 牙白 snow, grey-blue stone.
- **Objects:**
  - A stone lion: **new**. The knowledge base has nothing on stone lions. Ming lions come in pairs, and the female has a cub under her paw. That would fit the story beautifully: she shelters the kitten the way she holds her cub.
  - An incense burner.
  - Bronze bells on the eaves (玎珰, `_60_62`).
  - Red lacquer doors (漆器, `feiyi` #6).

### 8. 《云上天门》 Up to the Cloud Realm
- **Style:** fantasy, painted like Tang 青绿山水 (blue-green landscape painting, from the colors list in `vocab`). That is the strongest single move away from Ghibli: mineral blue-green mountains and gold-edged clouds.
- **Fox:** with the streamer, as in 《白狐与他》.
- **If an immortal appears:** a white crane-feather cloak, 鹤氅, which is the instant Daoist or immortal marker (`_18_song_men`, `_68`), with a white lotus crown, 白莲华冠 (F9 in `formulas.md`).
- **Colors:** 青绿, 天青, 月白, gold.
- **Patterns:**
  - 祥云 auspicious clouds.
  - 松鹤延年 pine and crane.
  - 海水江崖 waves and cliffs under the gate (`_71_70`).
- **Visual hooks:**
  - Blue-green mountains.
  - Cranes in flight.
  - A gate standing on 海水江崖 waves.

## Summary table

| Film | Dynasty | Main colors | Key objects |
|---|---|---|---|
| 冷宫猫 | Ming | 朱砂红, 月白, 豆绿, 鸦青 | palace lantern, carved red lacquer hand warmer, cracked-ice plum lattice, bamboo basket |
| 夜雨书斋 | Song | 天青, 豆绿, 牙白, 竹青 | round window, incense burner, inkstone, scholar's robe hem band |
| 宫墙两猫 | Ming | 朱砂红, 琉璃黄, 玄黑, 月白 | roof-ridge beasts, brazier |
| 再遇 | Ming, with an earlier life | 石青, 月白, 鸦青, pale green | hanging scroll, antiques shelf, celadon |
| 雪夜报恩 | Stylized | 鸦青, 栀子黄, 牙白 | hooded cloak, straw hat, wind lantern, gourd |
| 非妖 | Wei-Jin | 黛青, 月白, 烟青, 苍绿 | painting box, silk scroll, wide sleeves |
| 石狮与猫 | Ming | 朱红, 鸦青, 牙白 | stone lion pair, eave bells, lacquer doors |
| 云上天门 | Fantasy, Tang landscape style | 青绿, 天青, gold | auspicious clouds, cranes, waves-and-cliffs gate |

## Recurring characters
- **White fox:** the 薄纱飘带 silk streamer from 《白狐与他》.
- **White cat:** a thin red cord with one small bronze bell, in every film it appears in.
- **The man:** his fixed line from 《白狐与他》. A reincarnation keeps one link, the pale green sash or cord.

Rule: paste the identical character line into every prompt, and add seasonal layers on top. Never reword the base.

## What the knowledge base is missing, by priority
1. **Architecture:** palace walls and tiles, roof beasts, temples, pavilions, studies, windows.
2. **Animals:** what animals wore and how pets lived in historical China.
3. **Customs:** the 节气 and festival customs that set a scene (冬至, 七夕, 中秋).
4. **Qing palace dress:** what Western fans picture as the cold palace.
5. **Objects:** a 文房 and household-objects bank.
6. **Painting styles:** 工笔, 青绿山水, 宋画小品, usable as style lines.
7. **Age:** older characters' hair and dress.
