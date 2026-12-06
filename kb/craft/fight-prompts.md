# Fight prompts: examples kept word for word (Nov 30, 2026)

Fight and action prompts from AI video posts Grace saved, transcribed from the screen recordings word for word, with what makes them work. The rhythm findings from the same clips are in `fight-rhythm.md` (R6 to R9). The moves they use are cards in `techniques.yaml` (source `aigczyb`).

Transcription: the text sat under TikTok's like, comment and save icons, so a few characters were hidden. Those are filled from the same passage seen at another moment where possible; where nothing showed them, the guess is in square brackets with a question mark, like [使?]. Nothing else is changed, including the source's own dashes.

## Contents

1. 月下无限连招 舞剑篇 (timed beats, one character, 15 s) · 2. 战斗篇 (crowd, 30 s) · 3. 高速追踪长镜头 (chase) · Tests (test 1 and its prompt, at the end of part one) · 4. 0.5 s beats with a named camera move · 5. a camera chain per segment · 6. continuous tracking shot · 7. nine wuxia moves with purpose · 8. name the moves, ACT view, anchor prompts, storyboard first · 9. time freeze · 10. follow the person or the blade · 11. 长枪 red energy: our reverse-engineered prompt, tested (beats it against a long-take prose prompt). · 12. 高燃仙侠打斗: a rhythm line on top, four acts, a late cut (24 s, one generation) · 13. 《枫桥决》: 30 s, 11 shots and the lines in one paragraph, effects that cling, the motion line · 14. fill-in effect templates, beat headers with where the camera stops · 15. ink effects that turn the world into a painting · 16. shot labels for a story fight (wedding betrayal to dragon). · 17. our own move dictionary: which named moves Seedance knows, and how to write the ones it doesn't (tested Dec 4). The rules these teach: `action-principles.md`.

## What these prompts do (the anatomy)

Both 月下无限连招 prompts (AIGC 作业本, Seedance 2.5) follow the same order. R8 shows the model following the 15 s one beat by beat in a single generation: side pose before the moon, the white curtain cut through, the rings in the air, the dive, the landing on the boardwalk, the shockwave, back to the first frame.

1. **Identity lock first.** `@图片1` (or `@参考图1`) is the only character reference; the face, hair, one costume, one weapon and the build are named, then "全程不变脸、不换装、不改变身体比例".
2. **One look paragraph.** Render spec (24fps, 8K, 次世代3D CG, PBR, global light, volumetric light, depth of field, light motion blur, real cloth and hair dynamics), then each colour gets a job: cold blue moonlit night, dark figure silhouettes, warm gold sparks, black ink trails, blue-white sword light. Physics: hair, sleeves and robe lag the motion; sword light follows the blade; energy rings are smooth light bands that never cover the character.
3. **Timed beats**, `【0.0-1.0秒】` style, 1 to 2.2 s each. Every beat is written in the same order: the camera (size, angle, move), then a chain of three to five named moves, then the effect and which way it travels, then a guard (人物必须始终可见 / 不得漂浮滑行 / 不能突然消失或跳位).
4. **The first second moves.** "1秒内直接进入冲刺，不要长时间摆姿势".
5. **Transitions are written in** as occlusions: ink and gold light, or dark cloth, sweep across the lens for a very short moment, then the next view is revealed (deck card `occlusion_cut`).
6. **Short wind-ups only.** "只进行极短蓄力", then the release.
7. **The ending returns to the first frame** so the clip loops: "回到开场相似构图……自然形成首尾回环".
8. **The whole move chain again at the end**, joined by arrows: 短起势→向右冲刺四连斩并撕裂白纱→……→回归首帧构图.
9. **For a crowd fight (战斗篇) add:** `@视频1` as the reference for rhythm, camera order and how the fight escalates; faceless ink-black shadow assassins who never take focus and only surround, block, take hits, fly back and change formation; no blood; "不要做成零散拼接"; the list of shot sizes to cut between; and the closing hero pose.

## 1. 月下无限连招 (舞剑篇), 15 s, one character

Source: @AIGC 作业本, 第419集, 8月8日, Seedance 2.5. File: `sources/fight-refs/20261130_aigczyb-moon-sworddance.mp4` (the prompt's clip is the first 12 s; the rest of the post is other clips).

```
使用@图片1作为视频首帧、唯一人物参考和核心场景参考，生成约15秒、16:9横版的新中式仙侠CG动作短片。严格保持同一位古风女侠客、同一张脸、同一发型、同一身材比例、同一套白灰色广袖长袍和同一把长剑，全程不变脸、不换装、不改变身体比例。
整体为24fps、8K超高清、次世代3D CG写实渲染，PBR物理材质、全局光照、电影体积光、自然景深、适度动态运动模糊、真实布料与发丝动力学。巨大满月始终作为核心背景，冷蓝月夜、深色人物剪影、暖金星火、黑色水墨拖尾与青白剑气形成统一视觉。人物长发、广袖、长袍和飘带随高速动作真实延迟摆动；剑光必须沿剑刃方向产生，环形能量场为平滑流体光带，带少量漂浮碎屑与朦胧辉光，不能遮挡人物。
【0.0-1.0秒】严格对齐@图片1首帧构图。女侠侧身朝右，长剑向右平举，剑尖闪烁冷白高光，满月位于身后，反光地面映出人物与月亮。镜头轻微稳定推进，她重心迅速下沉、身体前倾、握剑手收紧，1秒内直接进入冲刺，不要长时间摆姿势。
【1.0-3.0秒】中景右前侧同步跟拍。女侠低重心向右极速冲刺，长发、广袖和裙摆向左后方彻底拉开，拖出金色火焰与黑色水墨混合轨迹。她在奔跑中连续完成平剑直刺、水平横斩、反手回斩，再顺势侧身削斩，将前方掠过的一面巨大白色垂纱连续切开。布幔出现真实撕裂毛边与碎片，碎布沿运动方向向后飞散，动作不能停顿。
【3.0-5.2秒】她借冲刺惯性踏地腾空，镜头切至低角度全身仰拍并向上跟随。人物连续完成由下向上挑斩、提膝转体、头顶回旋斩、空中横斩和反手回斩。整套动作由同一次旋转惯性带动，剑锋先形成一道金白与青色交织的巨大环形轨迹，再形成第二道较小能量环。长发、广袖、裙摆和水墨拖尾围绕身体形成完整圆弧，地面保留能量环倒影。
【5.2-7.2秒】远景低角度仰拍，人物继续向上跃升，在巨大满月前形成清晰黑色剪影。她双手持剑连续完成斜向下劈、回身横扫、顺势上挑和空中点刺，多道青白色月牙剑气依次释放并带清晰拖尾。随后立刻翻身收剑，沿斜线高速俯冲；镜头转为高角度跟随，两侧白色布幔快速向上掠过，并被下坠过程中的连续剑气尽数斩碎。
【7.2-8.5秒】女侠重重落在深色木质栈道上，前脚先接触地面，膝盖弯曲卸力，剑势未收，顺势完成落地侧斩与低姿态压剑。落地瞬间，人物两侧同时冲起白色水浪与黑灰水墨混合巨浪，环形冲击气流向外扩散，地面保留清晰倒影。人物必须始终可见，不能被浪形和特效吞没。
【8.5-10.5秒】白灰水墨与暖金光斑快速掠过镜头形成极短遮挡转场。画面揭开时，女侠借落地反作用力再次拔地跃升，低角度镜头向上摇跟随。她穿梭在数面垂直悬挂的白色布幔之间，连续完成剑尖点地借力、拧身起立、提膝旋转、回身横斩和反身削斩，身前连续出现两道青色环形能量轨迹。布幔被气流猛烈掀动，部分边缘被剑气撕裂，碎屑和粒子沿动作方向飞散。
【10.5-11.7秒】镜头切至远景高角度俯拍并快速Dive-in。女侠双手持剑直指下方，身体与剑保持同一轴线，以极高速度垂直俯冲。画面四周出现白灰径向速度线和适度动态模糊，摄影机随着人物快速压下，人物始终保持在画面中心，不能突然消失或跳位。
【11.7-13.0秒】她落至倾斜的深色瓦片屋顶，脚步接触屋瓦后立即向右高速疾跑。低角度侧向Tracking稳定跟随，她在奔跑中连续完成拖剑带过、奔跑横斩、回身刺击和上挑收剑。身后金色火焰与黑色水墨轨迹被拉成长线，背景保留巨大满月、星空与屋顶下方云海，脚步必须真实落在屋脊上，不得漂浮滑行。
【13.0-14.2秒】深蓝色布料与黑色水墨从镜头前高速掠过形成短暂遮挡。低角度仰拍重新揭开人物，她身体前倾、长剑向右前方伸出，广袖、长发和裙摆在空中狂舞，只进行极短蓄力。随后她骤然向画面深处突进，剑势在前，一场放射状白色水墨能量冲击波从剑锋前方爆发，夹杂灰色水墨碎屑、暖金火星和透明空间波纹，向四周快速撕裂扩张，但人物轮廓必须清晰保留。
【14.2-15.0秒】远景水平镜头回到开场相似构图。女侠重新侧身站立，长剑向右平举，剑尖闪烁冷白光，巨大满月稳定悬于身后。长发、衣袖和裙摆逐渐恢复缓慢摆动，黑色水墨与暖金粒子缓缓消散，[地?]面重新呈现人物和月亮倒影。镜头轻微拉远，自然形成首尾回环。
完整动作链必须连续执行：
短起势→向右冲刺四连斩并撕裂白纱→踏地腾空五连旋斩→满月前月牙连击→高空俯冲破幔→落地爆发水墨巨浪→借力再次跃升并形成双重能量环→垂直Dive-in→屋脊疾行连斩→短蓄力突进→放射冲击波→回归首帧构图。
```

## 2. 月下无限连招 (战斗篇), 30 s, one character against a crowd

Source: @AIGC 作业本, 第420集, 8月8日, Seedance 2.5. File: `sources/fight-refs/20261130_aigczyb-moon-battle.mp4`. The recording ends before the last words of the prompt.

```
使用@参考图1作为唯一人物身份参考，严格保持同一位东方女剑客@参考图2的脸型、五官、黑色长发、银色发饰、白色轻纱古风长裙、持剑方式和整体气质一致，全程不变脸、不换装、不改变身材比例。使用@图片2作为整体视觉与氛围参考：巨大冷白满月、深蓝夜空、无边镜面水面战场，整体为高端动漫写实CG风格，融合东方玄幻剑术、水墨能量、冰蓝剑气与黑金龙形能量。画面干净通透，暗部纯净，动作极快但角色和刀光始终清晰。使用@视频1作为整体动作节奏、镜头顺序、战斗升级逻辑和能量演变参考。全片必须是30秒连续连贯高燃战斗，镜头切换快速但顺着人物位移方向、剑刃动势和能量轨迹自然衔接，不要做成零散拼接。敌人为大量墨黑色影子刺客，不抢夺女主视觉中心，主要承担围攻、遮挡、受击、击飞和阵型变化功能。无血腥表现。【0:00-0:03】开场即是月下包围战。巨大满月位于背景中央，女主站在镜面水面上，四周大量墨黑色影子刺客收缩包围。镜头快速推进穿过敌人之间，女主突然化作一道冰蓝剑光横向冲出，随后插入眼神与剑刃近景，冷静、凌厉、极具压迫感。【0:03-0:06】女主展开第一次高燃进攻。她旋身挥剑、腾空跃起，在满月前形成清晰剪影，随后踏水落下，再次切入敌群。镜头从侧面跟拍切到低机位，再切到高空俯视，开始出现完整的环形冰蓝剑气。【0:06-0:09】俯视高潮开始。女主位于敌群中心高速旋转与游走，冰蓝剑气逐渐混合黑金水墨能量，形成巨大的旋涡状图案。外围敌人围成环形阵列，镜头持续旋转拔高，黑金螺旋像龙身一样翻卷盘旋。【0:09-0:12】切回地面战斗。女主处于黑金能量与冰蓝剑光交织的中心，连续贴身斩击、横扫、旋身反切，始终在人群内部高速穿梭。镜头在中景、近景和大全景之间快速切换，敌人被击中后出现冰蓝延迟发光斩击线和暗影破碎效果。【0:12-0:15】进入微距节奏段。镜头贴近水面，表现脚步踏水、剑尖划水、水花高速飞溅。女主沿着水面低空突进，再次冲入更深的人群。随后拉回大全景，月下战场上敌潮继续涌来，她边移动边攻击，没有明显停顿和空挥。【0:15-0:18】第一轮密集围攻。多名影子刺客从左右和前方同时扑来，女主连续闪避、反击、斜劈、横斩、折返切换目标。镜头快速在近景、中景和全身景之间切换，强调她游走于人群中的连续命中和高速换位，而不是单人摆动作。【0:18-0:21】镜头突然拔高进入第二次高空俯视高潮。女主位于白色圆形能量中心，周围黑色水墨轨迹高速旋转，逐渐形成巨大的黑白漩涡。敌人和战场像被卷入一幅旋转的水墨书法圆盘中，镜头随漩涡旋转后再次俯冲回地面。【0:21-0:24】第二轮近身连斩。女主继续在人群中高速穿杀，围绕身体连续释放多重圆形剑气，冰蓝剑弧在头顶、胸前和腰侧不断出现。镜头快速切换正面中景、侧面近景、背后跟拍和大远景，白色轻纱与长发形成强烈的旋转惯性。【0:24-0:27】黑金能量升级为龙形大招。镜头再次升到高空俯视，黑金水墨螺旋围绕女主变得更完整、更密集，随后切回人物中近景，她挥剑时金色龙形能量从身后显现并迅速盘旋冲出。女主腾空挥剑，龙影沿她的剑势掠过满月上方，敌群持续逼近。【0:27-0:30】最终高潮与收束。多道巨大的冰蓝剑气像光刃阵列一样插入战场，大量黑影敌人被击飞、崩解、散成暗影残片，金色龙影横贯画面。最后镜头落回经典月下英雄定型：女主侧身立于满月前，修长剑刃平指前方，黑色水墨与金色龙气在她身后和裙摆间翻卷，镜面水面映出月光、人物和能量，剑尖闪出极亮冷白星芒，在最有力量感的瞬间结束。全片重点不是单人展示挥剑姿态，而是月下连续战斗、持续游走于敌群中的高速厮杀。镜头要有超大全景、大全景、中景、近景、眼神特写、脚步微距、剑尖微距和高空俯视的快速切换，但必须顺着动作动势自然衔接。冰蓝剑气负责高速攻击轨迹，墨黑水墨负责阴影与旋涡，暖金龙气负责升级高潮能量。巨大满月始终作为视觉锚点，镜面水面持续提供反射、水花、划水和踏水反馈
```

## 3. 高速追踪长镜头 (a chase, not a fight)

Source: @AIGC 作业本, 第416集, 8月6日, "5种影视级高阶实用运镜第二期", move 1 of 5. File: `sources/fight-refs/20261130_aigczyb-416-chase-longtake-prompt.png` (a screenshot; the video was not recorded). Useful for a 轻功 or flying-sword chase and for the `fpv` and `dive` cards.

```
镜头从无垠的雷暴肆虐的悬空仙山上方俯冲而下，穿过翻滚的金色云雾，聚焦于一道在参天浮空山峰间穿梭的细小剑光。镜头锁定：一名御剑信使以惊人的速度掠过一条隆起的白玉飞桥高速通道，暴雨如银色帷幕般拍打着他的长袍与护体灵光。镜头猛地向前穿过一道悬空瀑布帘幕，然后猛然回旋，紧贴着飞剑后部的灵力剑尾——青铜剑身喷出炽亮的金色灵焰，破碎花瓣和水雾呼啸而过，护身符灯在云雾中闪烁着朱红色光。狂风震断了一座巨大的悬空石门；它轰然坠落，白玉碎片和金色经幡四溅，御剑信[使?]在它下方做出一个惊险的翻身急转，然后以流畅的线条穿过由垂挂的[?]天桥、交错的仙树根须和中空倒塌的古塔构成的迷宫——受惊的赤羽[?]在金红和青蓝色的模糊光影中向外飞去。镜头穿梭于同样的缝隙间，紧[?]跟随运动，湿润的竹叶和破碎符纸拍打着镜头。绕过一棵被发光苔藓与古老符文覆盖的巨型神木，画面突然平静下来：镜头猛地冲出云层，展现[?]一片广阔的天界河谷，雷暴云海在河谷上方肆虐，金色天光穿透云雾，千尺银河瀑布从浮空宫殿群间倾泻而下，汇入下方的云海天河——仙山之[?]的灵雾升腾而起，折射出一道横跨诸峰的七彩祥虹。
```

## Not transcribed

- R6, @小王不AI干正事 第2集 "AI超写实武侠打斗 (附提示词版)", Seedance 2: the prompt is in the post's caption behind 展开, which the recording did not open. To keep it, open the caption and screenshot it.

## Tests

| Date | Prompt | Character | Model | Result |
|---|---|---|---|---|
| 2026-11-30 | 1. 舞剑篇, adapted (below) | 长风谣 swordswoman: `masters/swordswoman-turnaround.png` (image 1), `swordswoman-face.png` (image 2) | Dreamina Seedance 2.0, omni reference, 15 s, 16:9, 720p, 255 credits (about $0.84), run in Grace's Chrome | **Grace, 05:36: "wow this looks great".** Clip saved to her Downloads as `changfengyao_TEST_sworddance_seedance2_dreamina.mp4`. Identity held the whole way (face, top knot with indigo ribbons, sage cloak, oat robe, black belt, sabre at the hip). About 9 of 11 beats came out in order: side pose before the moon with its reflection, sprint with the fire trail past white curtains, two rings in the air, falling silhouette before the moon, landing on the boardwalk between ink waves, cyan ring between curtains, top-down dive onto a roof, run along the roof above the cloud sea, back to the first frame (loops). Weak: the curtain cut at 1 to 3 s does not read as a cut, and the 13 s radial shockwave became ink ribbons, so the last impact is soft. Sheets: `sources/fight-refs/20261130_test1_changfengyao-swordswoman_sworddance_sheet.png` and `_closeups.png`. The clip itself is in Grace's Dreamina account, not downloaded. |

### Test 1 prompt (adapted from 1)

Changes from the original, nothing else: image 1 is a turnaround, not the first frame, so the first line names it as the character reference and image 2 as the face, and the 0 s beat says 开场构图 instead of matching image 1; her costume replaces 白灰色广袖长袍; 剑 became 刀 (her weapon is a sabre); 广袖 became 斗篷 and 裙摆 became 袍摆; @ was dropped before 图片1 and 图片2 so Dreamina's mention menu would not open.

```
使用图片1作为唯一人物参考（全身三视图），图片2作为脸部参考，生成约15秒、16:9横版的新中式仙侠CG动作短片。严格保持同一位古风女侠客、同一张脸、同一发型、同一身材比例、同一套燕麦白圆领长袍配鼠尾草绿斗篷和深靛青发带、同一把单刃弯刀，全程不变脸、不换装、不改变身体比例。
整体为24fps、8K超高清、次世代3D CG写实渲染，PBR物理材质、全局光照、电影体积光、自然景深、适度动态运动模糊、真实布料与发丝动力学。巨大满月始终作为核心背景，冷蓝月夜、深色人物剪影、暖金星火、黑色水墨拖尾与青白刀气形成统一视觉。人物长发、斗篷、长袍和飘带随高速动作真实延迟摆动；刀光必须沿刀刃方向产生，环形能量场为平滑流体光带，带少量漂浮碎屑与朦胧辉光，不能遮挡人物。
【0.0-1.0秒】开场构图：女侠侧身朝右，长刀向右平举，刀尖闪烁冷白高光，满月位于身后，反光地面映出人物与月亮。镜头轻微稳定推进，她重心迅速下沉、身体前倾、握刀手收紧，1秒内直接进入冲刺，不要长时间摆姿势。
【1.0-3.0秒】中景右前侧同步跟拍。女侠低重心向右极速冲刺，长发、斗篷和袍摆向左后方彻底拉开，拖出金色火焰与黑色水墨混合轨迹。她在奔跑中连续完成平刀直刺、水平横斩、反手回斩，再顺势侧身削斩，将前方掠过的一面巨大白色垂纱连续切开。布幔出现真实撕裂毛边与碎片，碎布沿运动方向向后飞散，动作不能停顿。
【3.0-5.2秒】她借冲刺惯性踏地腾空，镜头切至低角度全身仰拍并向上跟随。人物连续完成由下向上挑斩、提膝转体、头顶回旋斩、空中横斩和反手回斩。整套动作由同一次旋转惯性带动，刀锋先形成一道金白与青色交织的巨大环形轨迹，再形成第二道较小能量环。长发、斗篷、袍摆和水墨拖尾围绕身体形成完整圆弧，地面保留能量环倒影。
【5.2-7.2秒】远景低角度仰拍，人物继续向上跃升，在巨大满月前形成清晰黑色剪影。她双手持刀连续完成斜向下劈、回身横扫、顺势上挑和空中点刺，多道青白色月牙刀气依次释放并带清晰拖尾。随后立刻翻身收刀，沿斜线高速俯冲；镜头转为高角度跟随，两侧白色布幔快速向上掠过，并被下坠过程中的连续刀气尽数斩碎。
【7.2-8.5秒】女侠重重落在深色木质栈道上，前脚先接触地面，膝盖弯曲卸力，刀势未收，顺势完成落地侧斩与低姿态压刀。落地瞬间，人物两侧同时冲起白色水浪与黑灰水墨混合巨浪，环形冲击气流向外扩散，地面保留清晰倒影。人物必须始终可见，不能被浪形和特效吞没。
【8.5-10.5秒】白灰水墨与暖金光斑快速掠过镜头形成极短遮挡转场。画面揭开时，女侠借落地反作用力再次拔地跃升，低角度镜头向上摇跟随。她穿梭在数面垂直悬挂的白色布幔之间，连续完成刀尖点地借力、拧身起立、提膝旋转、回身横斩和反身削斩，身前连续出现两道青色环形能量轨迹。布幔被气流猛烈掀动，部分边缘被刀气撕裂，碎屑和粒子沿动作方向飞散。
【10.5-11.7秒】镜头切至远景高角度俯拍并快速Dive-in。女侠双手持刀直指下方，身体与刀保持同一轴线，以极高速度垂直俯冲。画面四周出现白灰径向速度线和适度动态模糊，摄影机随着人物快速压下，人物始终保持在画面中心，不能突然消失或跳位。
【11.7-13.0秒】她落至倾斜的深色瓦片屋顶，脚步接触屋瓦后立即向右高速疾跑。低角度侧向Tracking稳定跟随，她在奔跑中连续完成拖刀带过、奔跑横斩、回身刺击和上挑收刀。身后金色火焰与黑色水墨轨迹被拉成长线，背景保留巨大满月、星空与屋顶下方云海，脚步必须真实落在屋脊上，不得漂浮滑行。
【13.0-14.2秒】深蓝色布料与黑色水墨从镜头前高速掠过形成短暂遮挡。低角度仰拍重新揭开人物，她身体前倾、长刀向右前方伸出，斗篷、长发和袍摆在空中狂舞，只进行极短蓄力。随后她骤然向画面深处突进，刀势在前，一场放射状白色水墨能量冲击波从刀锋前方爆发，夹杂灰色水墨碎屑、暖金火星和透明空间波纹，向四周快速撕裂扩张，但人物轮廓必须清晰保留。
【14.2-15.0秒】远景水平镜头回到开场相似构图。女侠重新侧身站立，长刀向右平举，刀尖闪烁冷白光，巨大满月稳定悬于身后。长发、衣袖和袍摆逐渐恢复缓慢摆动，黑色水墨与暖金粒子缓缓消散，地面重新呈现人物和月亮倒影。镜头轻微拉远，自然形成首尾回环。
完整动作链必须连续执行：
短起势→向右冲刺四连斩并撕裂白纱→踏地腾空五连旋斩→满月前月牙连击→高空俯冲破幔→落地爆发水墨巨浪→借力再次跃升并形成双重能量环→垂直Dive-in→屋脊疾行连斩→短蓄力突进→放射冲击波→回归首帧构图。
```

---

# Batch 3 (Nov 30, 07:41): camera-first fight prompts

Eight Douyin recordings Grace saved; text read by OCR (rapidocr) frame by frame, then checked by eye where the OCR broke. Files and the raw OCR (`_ocr.json`) are in `sources/fight-refs/` under the names below. These are kept as **templates to learn the structure from**, not to copy: the rules they teach are in `action-principles.md`. Characters in [square brackets] were hidden or misread and are filled from context.

## 4. Half-second beats with a named camera move each (@阿拉赛博警, "Seedance 2.5 30s持续打戏 运镜分解", 9月6日)

File `20261130_alasai-30s-fight-cameras.mp4`. Each beat is 0.5 s and opens with the camera move's name, then the shot size, then the action with its physical feedback (tiles, cloth, smoke, sparks). The video labels each beat's camera move on screen: 双轴心旋转环绕+碰撞点锁焦, 推镜→拉镜, 贴身平行极速横移→小半环绕锁焦, 拉镜→俯冲极速推近, 双体中心等距同步跟移, 贴地极速跟拍, 碰撞点锁焦定格, 坠落轨迹跟拍, 固定机位, 缓慢推镜, 特写锁焦定格. The recording shows 0 to 7 s and 9.5 to 10.5 s of the prompt.

```
0-0.5s，远景，鸟瞰镜头，固定机位，夜晚赛博魔城，雨后薄雾，红色霓虹灯海闪烁、光晕在雾气中弥漫，巍峨魔宫矗立，朱红宫墙与黑[瓦飞]檐在霓虹红光下明灭，红衣少年背对镜头立于魔宫瓦片房顶屋脊[，手握一]柄银剑，银剑以粗麻布层层裹住、外面缠绕着细绳、只露出剑柄，夜[风猛]烈，红衣衣袂与长发被风吹得猛烈翻飞。
0.5s-1s，极速推镜，近景，镜头极速推进至少年背后，银剑剧烈震动，粗麻布与细绳绷紧，剑身震颤低鸣，霓虹红光在雾气中缓缓流动，夜风[吹拂]着衣角，脚下瓦缝间的碎屑被风掀起。
1s-1.5s，推镜，特写，银剑感应到杀意开始剧烈震动，震碎裹剑粗麻布[与细]绳，粗布崩裂成不规则毛边碎布被夜风撕扯飞散，剑鸣震颤，红色微光[在布]缝间若隐若现，水汽在剑身上凝成细珠。
1.5s-2s，近景，粗布尽碎、银剑剑身尽显，少年背对镜头反手从背后拔剑，剑身泛起红色发光烟雾，红雾被夜风拉成飘带，对面屋脊暗处一团[黑烟]骤然凝实。
2s-2.5s，拉镜+推镜，魔宫瓦片房顶，红色霓虹光晕中白发少年自黑烟[中现]身，周身黑色烟雾翻涌，足尖点落屋脊、踏碎数片黑瓦，手持黑色玄铁[剑，]剑身燃着蓝色燃烧发光烟雾，踏瓦极速迎面冲来，瓦片在其脚下接连[碎裂]掀飞，长发与衣袍被狂风与气流扯得猎猎翻飞。
2.5s-3s，贴身平行极速横移运镜，红衣少年旋身挥剑格挡，银剑与玄铁[剑首]次碰撞迸发密集火星，红色发光烟雾与蓝色光焰炸开交融，冲击波震散[周遭]薄雾，两人脚下的瓦片被踏得碎块迸射掀飞，狂风掀起两人长发与衣摆甩动，白发少年周身黑烟随动作急剧翻腾。
3s-3.5s，碰撞点极速推镜+小半环绕锁焦，双剑交缠角力，红色烟雾与[蓝色]光焰粒子飞溅，两人近距对峙于屋脊，脚下瓦片不堪重压接连碎裂下陷，[霓]虹红光在剑刃上流动反射，白发少年五官冷峻、周身黑烟如焰升腾，与[红衣]少年燃着红光的凌厉面容形成对照，狂风吹拂两人长发。
3.5s-4s，绕身极速圆周环移运镜，红衣少年借力转身绕至白发少年侧方，[挥]剑横斩其腰际，白发少年身形一散化作黑烟急旋躲避，剑刃擦过烟躯拉[出一]道火星，黑烟被斩开又迅速聚拢，两人落脚处的瓦片被踩碎飞、碎块[四溅]。
4s-4.5s，低角度贴地跟拍运镜，红衣少年压低重心在瓦面上滑步，[带起]一串碎裂瓦片，红衣下摆被狂风掀得猎猎翻飞，银剑由下向上撩斩、剑[光]烟雾拖出轨迹，白发少年后仰堪堪避过，黑烟被剑风撕开一缕随即弥[合，]剑气掀飞身前数片黑瓦。
4.5s-5s，攻击轨迹全程跟拍运镜，白发少年向后飞跃落于飞檐翘角之上，[黑]烟在脚下翻卷，足下脊瓦被[震]碎坠落，黑色玄铁剑借力凌空劈下带出蓝[色]焰弧，红衣少年侧翻滚躲避，劈空剑光斩碎身后屋脊，黑瓦与脊兽碎片爆开四溅。
5s-5.5s，俯冲贴脸极速推进+定点小半径环绕运镜，红衣少年踏瓦腾空，踏碎脚下瓦片，长发与红色衣摆在空中画弧，双剑空中二次对撞，红[雾]、蓝焰、黑烟三色光弧撕裂霓虹氤氲的夜空，狂风卷动长发，冲击波将瓦片掀飞如浪。
5.5s-6s，垂直攻击轨迹跟拍运镜，白发少年空中翻转落回屋脊，玄铁[剑]划出火星槽痕、火星点燃瓦缝碎屑，周身黑烟如墨翻涌，红衣少年轻盈[落于]对面屋脊另一端，红衣下摆随风飘落，银剑红光明灭，两人衣发被夜风[吹动]。
6s-6.5s，双体中心等距同步跟移运镜，两人沿屋脊相向爆发冲刺，将瓦片踏得成排碎裂掀飞、瓦砾如浪在脚下翻卷，银剑与玄铁剑连续高[频密]集交击，红色发光烟雾与蓝色光焰火星如雨迸射，白发少年大幅动作间[黑烟]急剧翻腾，霓虹红光在急速旋转剑刃上拖出残影，狂风掀起衣摆。
6.5s-7s，碰撞点微距锁焦运镜，最后一记重击，银剑与玄铁剑全力碰撞，[红]色发光烟雾与蓝色光焰剧烈爆发，粒子光束四散迸射，冲击波将脚下整[片瓦]面掀飞如浪、碎瓦四射，白发少年被震得身形明灭、黑烟溃散又急速重[聚]，冲击波掀翻衣袍。
……
[9.5s?]-10s，双体中心等距同步跟移，两人沿朱红廊柱高速下滑互斩。[红]雾剑光与蓝焰高频交击、火星如雨，剑风在柱身拖出长长火花痕迹与木[屑轨]迹，朱漆被剑气削得成片剥落飞散，黑烟在身后拉成长长烟带，狂[风]掀[起衣]摆。
10s-10.5s，低角度贴地跟拍，白发少年反身横扫玄铁剑带起蓝色[火]焰弧……
```

## 5. One line per segment: a camera chain, then one action (@阿拉赛博警, 竹林侠影 9月19日 and 骑马篇 10月22日)

Files `20261130_alasai-bamboo-fight-cameras.mp4`, `20261130_alasai-horseback-fight-cameras.mp4`. The breakdowns label each 2 to 4 s segment with a chain of two or three camera moves and one action line. Both films are one arc of mini-phrases, each in a new place.

竹林侠影 (on-screen labels, in order; the camera type is the big word on the frame):

| Camera type | Chain | Action |
|---|---|---|
| 推拉 | 定场→出鞘→首撞 | 银剑碎布出鞘，旋身迎上白发少年双剑首撞 |
| 跟镜 | 贴身缠斗→竹林追击 | 贴身对攻斩竹林，红衣穿梭白发穷追 |
| 推拉 | 正面→回身→俯瞰 | 白发冲刺压制，红衣回身反击，最后震撼竹林 |
| (移镜) | 横移→连斩→横扫 | 两位少年相撞互格间连斩横扫 |
| 移镜 | 竹顶→对攻→穿云→追逐 | 两人竹顶对攻，白发化烟冲天穿云化作墨龙紧咬追击红衣少年 |
| 推进镜 | 格挡→坠落 | 两人在空中相撞，然后坠穿竹林后一追一逃 |
| 追逐镜 | 穿梭→鸟瞰→下压 | 竹林穿梭追逐 |
| (锁焦) | 横劈→定格 | 两人对轰，最后红衣少年[锁]喉胜出 |

骑马篇 (camera chain → action, in the order seen):

```
贴地侧移跟拍→双体中心锁焦｜黑衣男与红衣女侠各骑一马，全速朝镜头冲来
交缠点锁焦→贴地侧移跟拍→迎面推镜｜斗笠飞出露出窄道，两骑扎入，女侠丢弓甩披风
急速环绕→低角度仰跟→垂直上摇｜黑衣男[镫]里藏身又翻回鞍，甩出斗笠被女侠躲[过]
双体中心等距同步跟移→贴身平行极速横移｜黑衣男拔剑上撩，两剑[腾]空互格后擦身交[错]
主体锁焦→稳定器跟拍｜她落回红马鞍，前方沙地显出[布阵?]
俯冲跟拍→贴身极速横移｜女侠跃起扑上黑衣男后背，[揪]衣把他拽离马鞍一同坠落
贴地同步跟移→碰撞点极速推镜｜两人[于]墙[间]徒手缠斗，互[锁]腿[脚]
贴身平行极速横移+双体中心等距跟移→贴地同步跟移｜两人翻滚撞进断墙
主体锁焦→贴地仰角跟拍→低角度贴地滑行｜黑衣男拔起旗杆拖在身后，杆身扫倒红马前腿
（女侠弃马扑向石壁踏壁疾行）
```

## 6. One continuous tracking shot, timed (@羊羊Vincent 第21集 "3D国漫奔跑镜头提示词", 4月13日)

File `20261130_yangyang-guoman-running-tracking.mp4`. From the post's caption, complete.

```
核心镜头语言：持续后退的跟踪长镜头（Continuous Tracking Shot），镜头随角色轻功动作动态升降，结合国漫特有的运镜艺术，营造极致的灵动感与压迫感。
0:00 – 0:03：惊鸿开场 特写转中景。一名英气逼人的少女（身着干练的唐代劲装，发带飘扬）在长安城连绵的青瓦屋顶上疾驰。镜头紧贴她的面部，捕捉到她冷峻的眼神与被风吹乱的发丝，随后迅速后退拉开，展现她如惊鸿般掠过飞檐的动态。
0:03 – 0:06：乱箭避障 背景中密集的阁楼发生剧烈震动，无数带着火光的箭矢如雨点般射来。镜头随着她侧身躲避划破长空的箭簇而剧烈晃动，瓦片在脚下碎裂飞溅。远处巨大的红灯笼被切断，化作火球坠落，地面震颤，火光映射在她冷白色的皮肤上。
0:06 – 0:09：凌空飞跃 镜头角度急剧降低，斜向仰拍。女子面对两座高耸望楼间的断裂处，足尖轻点，纵身跃过数十米的悬空裂缝。此时镜头同步拉高，俯瞰下方万家灯火与追兵的火把汇聚成河，随后她平稳单手撑地，落在另一侧脊兽之上。
0:09 – 0:12：繁华穿梭 女子冲入灯火璀璨但布局复杂的雕梁画栋区域，镜头灵活地在密集的朱红支柱与摇晃的巨型灯笼间穿行。空气中弥漫着金色的灵力粒子或散落的桃花。她动作精准轻盈，在复杂的木质结构间进行极限穿梭。
0:12 – 0:15：华丽终局 镜头加速后退并转为广角视角。女子身后，一座宏伟的木质塔楼在连环爆炸中轰然倾塌，漫天火星与符咒残片如烟花般绽放。镜头在漫天尘埃与辉煌火光中保持倒退，女子逆着光影，向着明月映照下的城墙边缘狂奔，画面在极致的古风美学与动感中戛然而止。
画面风格设定：光影：浓郁的国漫3D渲染。冷色调的月光与夜空，对比高饱和度的暖色灯火与爆炸金红。细节：细腻的角色建模（丝绸质感、发丝纹理），夸张且华丽的动态模糊，富有节奏感的物理碎裂（瓦片、木纹），飞溅的金色火星与传统云纹烟雾。
```

## 7. Nine wuxia camera moves, each with its purpose (@我是刘大健 "武侠戏常用运镜", 10月24日)

File `20261130_liudajian-wuxia-9-moves.mp4`. Each move: what it does for the viewer, then a one-line prompt. Short and physical; the purpose line is the lesson.

| # | Move | What it does (on screen) | Prompt |
|---|---|---|---|
| 1 | 航拍俯冲 | 从天上扎进林子，人就进了现场 | 高空俯瞰雾中竹海，三个黑衣人在竹梢上飞掠，镜头从高空向下俯冲扎进竹林。 |
| 2 | 横移跟拍 | 跟她并排跑，竹子刷刷往后掠 | 女侠在竹林小路上全速向右奔跑，镜头在她侧面同样快地横移，前景竹竿飞速掠过，不断挡住画面。 |
| 3 | 前景穿越 | 穿过竹叶，像有人在暗处盯着她 | 镜头藏在一丛竹叶后，慢慢向前穿过竹叶，竹叶滑开，露出远处女侠的背影。 |
| 4 | 低机位跟拍 | 只拍脚步，危险追上来 | 镜头贴着地面，跟着刺客的黑色裤腿和黑靴快步追，踩进泥水，只拍到膝盖以下。 |
| 5 | 跟摇 | 跟着飞镖转过去，出手和招架一镜到底 | 飞镖从左边竹林飞出，镜头原地转动，跟着飞镖飞到女侠面前，她拔剑一挡。 |
| 6 | 正面后退跟拍 | 她迎面冲来，镜头一路后退 | 女侠迎着镜头全速冲过来，镜头在她正前方以同样的速度往后退，她始终在画面中间，身后黑影在竹林里跳跃。 |
| 7 | 滑动变焦 | 人不动，四周一下压过来 | 女侠胸部以上近景，镜头后退的同时变焦推近，她大小不变，身后的竹林和刺客越来越大。 |
| 8 | 顶拍旋转 | 从上往下看清包围圈，一转就乱了 | 镜头在正上方垂直往下拍，女侠在中间，三个刺客从三面扑上来，画面缓缓顺时针旋转。 |
| 9 | 降镜 | 从竹梢往下降，观众比刺客先知道答案 | 镜头从竹梢高处开始，画面一角闪过白衣角，垂直往下降，穿过竹叶，降到刺客头顶。 |

## 8. Name the moves, the ACT view, three camera-anchor prompts, storyboard first (@刺猬星球super-i 第9集, 6月17日)

File `20261130_ciweixingqiu-ai-fight-method.mp4` (102 s, voiceover). The method, in its order:

1. **Name every move first.** (Our test, section 17, refines this: a name alone works only for famous game skills; the description carries the move.) "很多人做不出打击感的原因，是因为你和AI都不知道这招到底是什么。" Make a move glossary per weapon, each move with its expected effect (预期), e.g. 红缨枪: 横扫千军 (横向范围伤害，压制对手), 挑枪破敌 (挑起防御，打乱节奏), 劈枪直下 (重力打击，击溃防线), 回身扫堂 (旋转扫击，清除周身敌人); 剑: 横斩·横扫千军, 下劈·断岳劈山, 撩·破空撩剑, 突刺·追魂刺剑, 旋斩·流星旋舞, 后撤·燕返. And a camera glossary with the expected effect of each move:

| 运镜 | 预期 |
|---|---|
| 环绕运镜 | 360绕场，展示对峙 |
| 急速推镜 | 冲向命中点，爆发更强 |
| 跟拍跟镜 | 贴身跟随，连招不断 |
| 急速拉镜 | 拉开空间，看清落点 |
| 高空俯拍 | 路线清楚，适合群战 |
| 低角度仰拍 | 人物更有压迫感 |
| 动作跟镜 | 空中细节更清楚 |
| 摇镜横移 | 左右拉扯，速度更强 |
| 甩镜闪切 | 击中瞬间更狠 |
| 升降运镜 | 起跳落地节奏明显 |
| 穿墙过物穿梭 | 空间感强，追击更[有感] |
| 眼神快速组合 | 用拳脚眼神快速组合 |

   Then ask the model to write the fight from the glossaries: "我现在要做一个打斗视频，需要紧张刺激的感觉，有打击感，图六是我的女主一，他用的是红缨枪，动作参数可以参考图二，图七是另外一个女主，用的是剑，招式可以参考图一，镜头运镜参考图三，特效参考图四和图[五]".
2. **One keyword if you know nothing else: ACT视角 (action-game camera, e.g. 黑神话悟空).** Three jobs: the camera follows the attack direction; the hit gets a stop (命中瞬间有停顿感); the camera feedback is strengthened (slight shake).
3. **Three camera-anchor prompts** (complete):

```
【跟随主角动量运镜】国漫CG动画风格，古风武侠打斗场景，画面不要出现字幕和文字。镜头始终紧贴主角侧后方，以主角的身体动量作为镜头锚点，镜头不是固定观察，而是像动作游戏ACT视角一样跟随主角的冲刺、闪避、转身、挥剑、跃起和落地连续移动。主角向前突进时，镜头同步向前推进，保持主角肩背和武器轨迹[处在]画面中心；主角侧身闪避时，镜头跟随身体横向滑移，制造擦身而过的速度感；主角旋身挥剑时，[镜头]顺着旋转方向轻微环绕，让衣袖、头发和剑光形成连续弧线；主角跃起下劈时，镜头从低角度快速抬升，再跟随落点向下俯冲。整段镜头运动要流畅连贯，不要突然跳切，不要变成远景监控视角。画面中要有明显速度线、动感模糊、衣袖拖影、发丝甩动、尘土飞扬和剑光残影。命中瞬间可以有轻微镜头震动和短暂停顿，但镜头核心始终跟随主角动量。预期效果是让观众感觉自己贴着主角一起冲进战场，动作速度更快，连招更顺，人物不再像原地摆动作，而是有明确的推进方向和攻击节奏。

【跟随敌人受力反馈运镜】国漫CG动画风格，古风武侠力量型打斗场景，画面不要出现字幕和文字。镜头以被击中的敌人为主要锚点，不要一直拍出招的人，而是重点跟随敌人被命中后的受力轨迹。主角完成蓄力出招后，镜头在命中瞬间快速切近或轻微推近，随后立刻锁定被击中的敌人身体。敌人被长剑、拳掌或枪势击中后，身体明显后仰，肩膀被震开，胸口或肩部出现冲击点，衣袖和头发因为惯性滞后甩动，脚步踉跄后退，或者整个人向后倒飞。镜头跟随敌人的倒飞方向移动，敌人撞到墙面、石柱、地面或其他障碍物时，画面出现尘土、碎石、火星、冲击波和短暂镜头震动。命中那一刻要有很短的停顿感，不要让动作完全丝滑滑过去，要让观众感到这一击有重量。镜头可以从近景跟随敌人后仰，再拉到中景展示敌人倒飞轨迹，最后[在]落[地时]再次轻微震动。重点表现受击反馈、身体失衡、重心被打散、撞击后的余震和环[境破]坏。预期效果是让打击感来自"被打的人"，观众能清楚看到敌人真的被打中、被震退、被击飞，[而不]是两个角色在画面里空挥动作。

【连续一镜到底】国漫CG动画风格，古风武侠完整打斗段落，画面不要出现字幕和文字。整段画面采用连续一镜到底运镜，不要频繁切镜，不要突然跳到无关角度，镜头从主角蓄力开始，一直跟随整场打斗的发展。开场镜头从主角侧后方缓慢靠近，主角压肩蓄力、握紧武器、眼神锁定敌人；随后主角突然向前冲刺，镜[头顺]势推进，跟随第一招出手；敌人闪避或格挡时，镜头绕过两人侧面，保持双方动作关系清楚；主角转身反击时，镜头自然环绕半圆，不中断动作；敌人被击中后，镜头短暂跟随受击方向，展示身体后仰、衣袖甩动和脚步后退；主角继续追击时，镜头再顺势回到主角侧后方，跟着第二段连招推进。整个镜头运动要像一条连续的线，从蓄力、出招、格挡、闪避、命中、受击、追击、落地完整串联起来。镜头可以有推进、横移、环绕、俯冲、低角度抬升，但每一次变化都必须跟随动作逻辑自然发生。画面中要有[速]度线、剑光残影、尘土、衣袖甩动和命中瞬间轻微震动，但不要过度混乱。预期效果是让整段打斗[像完]整动作片一样连贯，观众能看清前后招式关系，人物位置不乱，动作不跳，打戏更高级、更稳定，[也更]适合用来[做]……
```

4. **For a stable result, a storyboard.** Write five shots, each with 景别 / 画面内容 / 机位 / 运镜 / 视觉基调 (e.g. 镜头一 静谧一喝: 特写, 案几上青铜香炉青烟袅袅，前景为红缨枪头，背景为阳光洒入的古风室内, 低机位, 静止, 静谧古朴 → 镜头二 对决开局 → 镜头三 空间延展 → 镜头四 细节烘托 (近景，交手背景中掠过室内陈设：案几、茶具、博古架) → 镜头五 终极定格 (全景，两人居中定格，窗外梅花，唯美)). Render the storyboard as one image (GPT Image 2, 16:9), then give Seedance 2.0 the storyboard image plus the prompt. "生成的画面是最稳定的".
5. **Packaged as an agent skill**: give it two character images and it infers who is the hero and who the threat, then writes a sectioned prompt: 【画面质感与氛围】【光线布置】【镜头视角】【角色分析】【场景分析】【分镜内容】, the fight in 3 s acts (破局突袭, 借物反击, 失衡升级…) of two 1.5 s shots each, every shot named (【枪影破雾】【金袖贴刃】【廊柱封路】【湿阶坠落】【反刺灯火】) with its own 运镜 and 提示词, and the set used as weapons (廊柱, 石灯, 湿石板, 香炉, 雕花窗).

## 9. Time freeze inside a fight (@小鬼当家_第五帧 "零基础AI低帧慢动作", Hailuo, 4月10日)

File `20261130_xiaogui-hailuo-time-freeze.mp4`. Prompts per clip (cat swordsmen):

```
FPV运镜从宏观的远景快速推进，烈日，干漠，残石林立。数名黑衣猫从四面废石后现身跳起，将主角团团围住。主角背对镜头单手负后，衣袍无风自动，镜头推进到主角自信的特写。
他从容迈步穿行于冻结的人群之间，每经过一只猫，轻描淡写地点一下穴位、折一下手腕、抽走兵器，打击敌人。动作行云流水，之后时间恢复主角立定。时间一恢复，所有人同时软倒。
两人开始战斗，两只猫咪刀剑相碰，镜头不断从特写和中景，镜头来回切换，突出整张战斗的激烈和快速冻结时间，两人同时踏步、同时出剑——剑刃相触的零点瞬间，画面静止。停在空中。
从剑刃接触点开始，沿着两柄剑分别推向两人——主角的手在颤，对方的手也在颤。镜头最终在两人面部之间悬停，他们的眼神第一次真正看见了彼此。
时间突然恢复。一股爆炸性的无形气浪将两名剑客猛烈向后推开。他们各自向后滑行数步，在屋脊边缘停下，大口喘息。狂风剧烈吹动他们的衣物和头发。慢动作的碎瓦片掉落。
竹林中两人持械对峙，镜头仰拍竹梢随风摇，光影斑驳切割画面，两人突然发起攻击，动作流畅凶狠，节奏凌厉，武器不断交错碰撞，环绕旋转运镜配合快速切镜与丝滑跟焦，画面张力拉满。
对手跳起进攻——画面冻结。竹叶停在半空，像绿色的碎片阵。相机360°环绕运动，之后画面恢复落下，且回人物正面特写。
猫咪飞出去的特写，帽子被快要打飞，猫咪很吃惊的表情，没要料到这招，之后猫咪轰然倒地，香蕉猫站在对方前面，结束了这场战斗。
```

Sound: the loudness drops during the frozen moments (about 0.15 against 0.3 around them), so silence carries the freeze.

## 10. Follow the person or follow the blade (@AI研究院-爆老师 第20集 "AI打斗机位怎么选？跟人和跟兵器大不同", EP.104 真人武打分镜拆解)

File `20261130_baolaoshi-follow-person-vs-weapon.mp4`. No prompt shown; the on-screen rules are in `action-principles.md` (camera anchor).

## 11. 长枪 red-energy battle: reverse-engineered, then tested (@狐礼京-AICG, Douyin, seen Nov 30)

File `20261130_hulijing-spear-red-energy.mp4` (cropped from Grace's screen recording, 22 s; it starts and ends on the same face close-up, so the post loops). Contact sheet `20261130_hulijing-spear-red-energy_sheet.jpg`. Caption: 长枪 #AI打斗 #AI仙侠 #AIGC, marked 内容由AI生成. 3.8万 likes, 1.2万 saves. No prompt was shown; the model is not stated.

**How it was rebuilt:** contact sheets at 4 frames a second, a measured cut list (about 17 shots, median 1.2 s), then one timed beat per real shot in the format of 1 and 2. Original shot list (recording time): 0.0 face, spear sweep across the lens · 0.5 crimson crescent over a beast horde · 1.8 low rush, she spins two red rings · 4.4 slide leaning back, spear overhead · 5.7 leap, red pillar · 7.0 sabre-tooth roar · 7.5 red sphere bursts around her · 9.3 red streak through smoke · 11.0 crag, orange explosion · 12.1 behind charging brutes, red portal, she bursts out · 15.0 shoots into the storm · 16.5 spear in the ground, runes light · 17.5 fissure races · 18.3 red web, pull out to the planet · 19.2 giant her reaches for the planet · 20.6 hand crushes the crust · 21.8 her face.

**Tested Nov 30 (Grace's yes, 21:03):** Dreamina, Seedance 2.5, 22 s, 16:9 720p, 638 credits (Black Friday price; 814 list), one image: jiuweihu4 `masters/girl-turnaround-16x9.png` as the only character reference, her costume written into the identity lock, everything else unchanged. Result in Dreamina workspace 333740536333 (the website download did not reach Downloads; get it from there).

- **About 15 of 17 beats landed, in order, within about 0.5 s of their windows**, and her face, red dress, ribbons and forehead mark held for all 22 s. The ones that came closest: crescent over the horde, red pillar, roar close-up, sphere, crag explosion, hair-wipe transition, portal charge, spear in the ground with runes, fissure, radial web, giant her over the planet, hand crushing it, face to end.
- **Weak spots:** motion beats came out still (no ground rush; the slide became a held lunge; "she bursts out of the portal toward camera" became a still chest close-up). Transition beats ran about three times long (white flash and smoke gap about 0.75 s each). The look was cleaner 3D game CG than the original's grittier film look.
- **Same night, ChatGPT's prompt for the same video** (English, "one continuous long take", no timings, "[Character reference]" left as a placeholder while describing the original's silver-haired armoured warrior), Seedance 2.5, 20 s: about 7 events, each held 2 to 4 s, about 4 s of near-empty frames, and the wrong character (the text won over the image). Its spear strike and energy arc had the better film look. Grace (21:17): its quality "was far less than claude".

```
使用图片1作为唯一人物参考（全身三视图，不作为首帧），生成约22秒、16:9横版的东方玄幻CG长枪战斗短片。严格保持图片1中同一位女子、同一张脸、同一身材比例和同一套服装：黑色长发编发盘髻，戴白色珍珠与金色发簪，红色发带垂至腰下，额间一点红色花钿；绛红色交领广袖长裙绣金色梅枝，袖外笼半透明粉白长纱，腰间红色腰封与玉佩流苏。她手持一把黑红长枪（锯齿形枪刃，枪身刻有发红光的菱形符文）。全程不变脸、不换装、不改变身体比例。
整体为24fps、次世代3D游戏CG电影级写实渲染，PBR材质、电影体积光、浅景深、强烈动态运动模糊、真实发丝与布料动力学。色彩只有两种：冷灰蓝的暴风雨夜空与黑色岩石战场作为底色，猩红色能量是她长枪的唯一力量色，核心发白；只有山顶爆炸使用一次橙色火焰。敌人是成群的黑色魔兽（狼形巨兽、剑齿虎、披甲巨魔），只负责冲锋、围攻、被击飞，不抢主角视觉中心，无血腥。长发、红色发带、广袖和粉白长纱随高速动作延迟甩动；所有红色枪气沿枪刃方向产生，不能遮挡人物。画面不要出现字幕和文字。
【0.0-0.5秒】特写，她挥枪掠过镜头，猩红能量从枪刃甩出横扫整个画面，形成极短遮挡转场。
【0.5-1.8秒】超大全景低角度仰拍，暴风雨夜空下的黑色岩石荒原，魔兽潮从两侧涌来；一道巨大的猩红月牙枪气从左向右划出完整弧线，红色碎屑沿弧线飞散，弧光膨胀为整屏红白闪光转场。
【1.8-4.4秒】FPV贴地高速前冲，穿过碎石地面冲向远处的她；一道红色直线枪气迎面射来，她原地旋身横扫，枪尖在身周画出两道完整的红色圆环，冲击波掀起碎石，镜头持续前推。
【4.4-5.7秒】侧面中景同步跟移，她身体后仰贴地滑行，双手举枪过顶，长裙与长纱在身后拉成直线，枪刃擦地拖出红色火星。
【5.7-7.0秒】低角度全景，一头魔兽扑来，她拔地跃起，长枪竖直上挑，一道猩红光柱冲天。
【7.0-7.5秒】剑齿虎怒吼特写，双眼发光，猩红能量与火星包裹它。
【7.5-9.3秒】中远景，她在兽群中心旋枪，一个巨大的猩红能量球以她为中心爆开，把四周魔兽撑开，球面流动发光，随后收缩回她身边，灰尘翻涌。
【9.3-11.0秒】浓烟中，长枪化作一道红色光线斜穿画面，她随枪翻身追出，红色发带拖尾，飞向远处一座孤立的岩石山顶。
【11.0-12.1秒】中远景，她落在山顶，一个红色爆点之后整座山顶被橙色火焰爆炸吞没，烟尘升起，她持枪立于烟中；她的长发从镜头前掠过形成遮挡转场。
【12.1-15.0秒】跟在冲锋的披甲巨魔身后过肩跟拍，前方出现一个旋转的猩红传送门漩涡，白色冲击闪光不断把冲锋的魔兽击飞；她从漩涡中迎着镜头冲出，掠过最前面的巨魔。
【15.0-16.5秒】超大远景仰拍，她拖着红色尾迹垂直冲上暴风雨云层，越来越小直至消失。
【16.5-17.5秒】低角度微距，长枪从天而降插入岩石地面，枪身红色符文逐一亮起，红光沿地面裂缝溢出。
【17.5-18.3秒】镜头贴地沿裂缝高速前推，猩红裂缝向前撕开，沿线连续爆出红光。
【18.3-19.2秒】俯视，裂缝交织成放射状红色光网，镜头急速拉升穿过云层，红色光线铺满整片云海。
【19.2-20.6秒】继续拉远至太空，整颗星球表面布满红色光网；身形巨大的她出现在星球后方，长发与红色发带在太空中飘动，伸手慢慢探向星球。
【20.6-21.8秒】她的手按住星球表面，地壳碎裂，猩红熔岩从指缝间涌出。
【21.8-22.0秒】回到开场构图，她的脸部特写，长发被风吹乱，嘴角微扬，火星飘过，自然形成首尾回环。
完整动作链必须连续执行：
挥枪遮挡开场→月牙枪气横扫兽潮→FPV冲刺后旋身双环→后仰滑铲→跃起光柱→剑齿虎怒吼→能量球爆开→化光穿烟→山顶爆炸→随兽潮冲进传送门→冲天消失→长枪坠地→裂缝光网→拉到星球→巨手握碎星球→回到面部特写。
```

Next version, untested: put the camera move first in each motion beat (batch 3 format 4), shorten the flash and smoke beats to 0.3 s or trim them in the edit, and add a grit line to the look paragraph (胶片颗粒、粗粝写实质感) if the original's film look is wanted. Borrow for our worlds: one accent colour (rule 8), escalation by scale (rule 5), loop back to the face.

## 12. 高燃仙侠打斗: one 24 s generation with a rhythm line on top (@AI灵感捕手易陶, Douyin, 8月10日)

File `20261203_yitao-fan-vs-sword-24s.mp4`. A silver-haired swordsman against a woman with a folding fan, rain, a stone street, rooftops, a hall, a cliff. The end of the recording shows the tool: 全能参考 with two character images (银发剑客, 折扇女子), "16:9·720P·24s·1个", the whole prompt pasted as one script. So the 24 s film is one generation. Model not named on screen. 1,558 likes.

What it does: a **rhythm line first** that sets the speed grammar and three tiers of impact for the whole clip, then four acts by time, each a dense paragraph of named actions with arrows; the ending is a sheathe, a dead silence, then the cut arrives late and the hall collapses along the line of the cut.

```
节奏：全程TimeRamp快慢镜——蓄力短、出招快、碰撞顿、恢复疾。轻碰撞：黑白冲击帧+轴向微震；重碰撞：放射状冲击帧+蓝黑水流与粉色火焰三层爆散；终极攻击：全屏定格+负片闪白+环形冲击波。

【0-4s起手交锋】
暴雨青石街，银发剑客与折扇女子五米对峙。剑客[踏?]地爆起，凌空旋身斩出巨大蓝黑重水剑气。折扇女后仰以扇挡剑，错身瞬间高速甩镜锁定，剑扇擦碰处蓝白电弧与粉焰飞溅。折扇女脚下粉焰爆开，化作多层粉黑水墨残影高速瞬身逼近，扇面贴着剑客面门横扫而过，剑客极限侧身闪避。

【4-10.5s贴身缠斗】
两人距离压缩至半米，侧面高速短弧跟拍：直拳偏头→扇扫颈侧剑柄格挡→剑反击仰身回扇→剑扇正面重撞。每次接触极短卡顿，最后一击蓝黑重水与粉色火焰同时爆开，自然遮挡转场。剑客借爆炸退至护栏，踩栏腾空跃上屋顶。折扇女挥扇断柱追上屋顶。剑客高处双手持剑逆空下劈，折扇女张扇格挡沿屋顶极速后退。五米蓝黑剑弧与粉焰对撞，雨水碎瓦炸向四周。屋顶超高速平行跟拍，折扇女前冲横劈，剑客边退边刺撩抹截四式连防，最后一击重碰撞，蓝黑水浪沿湿瓦圆环扩散。

【10.5-16.5s攻防逆转】
剑客踩碎屋瓦跃向更高处，折扇女紧随腾空。剑客凌空转身，全身蓝黑重水与电弧汇于剑身，迎面劈出沉重一击。折扇女被冲击向下击退，砸穿屋顶坠入大殿，镜头垂直俯拍追随坠落。大殿废墟中，折扇女周身粉焰暴涨，气浪环形炸开，火焰凝聚成巨大东方凤凰虚影，扑面瞬间升格慢镜展示压迫感。凤凰直扑剑客，剑客极限后仰贴地滑铲从凤下穿过，转腕横扫出半月蓝白水刃。双方落地即反冲，扇锋与剑刃同时压缩能量，即将碰撞的一瞬高速横向甩镜[……]

【16.5-24s终极一击】
超广角硬切，大殿、悬崖与暗黑云海铺展纵深。银发剑客化为一道贯穿画面的蓝色残影，[一]记凌厉平斩与折扇女高速错身。触发全屏冲击帧、0.15秒定格、鱼眼畸变与Bloom高光，蓝黑重水拉出二十米水墨残影。追尾机位跟随剑客冲出大殿，悬崖边急停稳立。高速戛然而止。暴雨悬崖边，剑客背对折扇女子，银发与衣袍被风雨吹动，右手平稳收剑入鞘，剑鞘口只有细小蓝白电弧跳跃。焦点缓缓移向远处仍保持攻击姿势的折扇女。入鞘后短暂死寂。一道巨大蓝黑水墨剑罡斜贯背景，再次触发全屏冲击与环形冲击波。折扇女缓缓倒下，身后大殿沿同一斜向整齐断裂——木柱、青石、屋顶、铜钟同时延迟坍塌。镜头极慢后拉，暴雨中整座大殿大面积坠落，前景银发剑客背对废墟独自立于悬崖边缘，纹丝不动。
```

## 13. 《枫桥决》: a 30 s, 11-shot duel with lines in one paragraph (@几时烟雨AIGC 《水刃修罗》 制作思路, Douyin, 10月20日)

File `20261203_jishiyanyu-shuirenxiuluo-flova.mp4`. 4,318 likes, 6,583 saves. Workflow shown: the idea (师姐 and 小师妹, a fated duel on a maple bridge) → the Flova agent writes a 30 s, 11-shot script and asks to confirm it → the character and scene images are given to the agent, which binds them to the script → Seedance 2.5 generates. The post's two tips are what to keep:

- **Cheap-looking effects:** write each character's energy as clinging to their clothes and blade: `师妹：周身缠绕死死贴附在衣袂与刃身上的银白月华、青白电弧与冷白飞白；师姐：周身缠绕贴附在衣甲与刀身上的黑红浓墨煞气与暗金火星。`
- **Slow, soft action:** add the motion line `3A动作游戏惯性追尾机位，强动态模糊与TimeRamp结合`.

The one-paragraph version (OCR from a small screen; obvious misreads corrected, unsure characters marked [?]):

```
《枫桥决》一段版（30s·11镜一气呵成）：
写实3DCG动画，3A和风动作游戏CG质感，16:9，夕阳下的日式枫叶庭院，巨大古木桥横跨潺潺流水，两岸枫树红透如焚，全程逆光金红；两名女剑客生死相博——师妹【乌黑盘发齐刘海、耳畔猩红色彼岸花、藏青劲装、手持银白不死"神斩"、周身银白月华与青白电弧】对师姐【散发、半脸黑红煞纹、血红瞳孔、玄黑战损[胴?]甲、手持猩红不死"鬼斩"、周身黑红浓墨煞气与暗金火星】：镜头贴桥面逆光极速前推，两道剪影分踞桥两端同时出鞘相向疾冲，落叶被剑压卷成漩涡，师姐画外拖长轻笑"来了啊，师妹"，甩切刀身微距血纹对寒芒、眼部特写血红杀意对清冷如冰；桥心低机位第一刀相击，橙金火星炸成横线，弧形环移中两人镜像同步斜斩，双色剑气撞成竖直光墙崩裂蛛网飞白、枫叶环形震飞，高速侧面追尾进步突刺刀尖对刀尖绞成螺旋残影、两人反震后错，仰拍上撩削发瞬间升格慢镜，一缕黑发被剑压托起飘落；镜头急推交刃点，双刀架死四目相对火星滚落，师姐讥诮"你——也有不死斩"，师妹冷声"所以，今天只有一个人能走下这座桥"，交刃绞成滚烫光轮、桥板压出裂纹；随即两人错身同时收刀背对而立，风与枫叶骤停，声音全静只余流水，指尖在刀柄上极轻一动——下一瞬子弹时间同时居合拔刀，两道刀光交叉成贯穿桥面的X形，一片枫叶在交叉点被整齐切成两半，全屏闪白鱼眼畸变强光泛光环形冲击波，师姐画外低语"正合我意"；焦点从师妹平稳收刀的侧脸切至背景跪地的师姐，一缕血珠从鬼斩刃尖坠入流水荡开涟漪，黑红煞气如墨入水同步消散；镜头缓拉远至与开场严格对称的大远景，一立一跪两道剪影在金红落日中定格，彼岸花发簪被风掀落坠桥，师姐画外渐弱"斩断了……这不死的业"，画面渐暗，全程水墨飞白残影拖尾、高速动态模糊快慢镜交替、惯性追尾机位，声音为[铮?]鸣流水风声无配乐。
```

The agent's 11-shot table (names partly unreadable): 1. 0-3s 贴桥疾推 · 2. 3-5s [?] · 3. 5-7s 桥心首击 · 4. 7-9s [镜像同步?] · 5. 9-11s 刀尖[绞杀?] · 6. 11-13s 削发慢镜 · 7. 13-17s 交刃对峙 · 8. 17-19s 风止收刀 · 9. 19-23s [居合?] · 10. 23-27s 胜负已定 · 11. 27-30s [对称终景?].

## 14. Fill-in effect templates (@小鹿会点AIGC "试试这4种高燃打戏提示词", Douyin, 11月10日)

File `20261203_xiaolu-four-effect-templates.mp4`. 8,061 likes. Four signature effects (万剑归宗, 法相召唤, 漫天剑星, 能量冲击), each as a short template with slots and a long full prompt. Keep the templates; the full prompts are on screen in the file.

法相召唤 template:
```
[角色]身后轰然拔起顶天立地的[本体]法相——散发[颜色]光的半透明虚影，[颜色]流光粒子勾勒出巨人身躯轮[廓]，虚影通透、身后的云层与废墟清晰透出，头颅没入云层，法相双足踏碎废墟、双臂垂立，[角色]相对法相小[如]尘埃，屏幕强烈震颤
```
能量冲击 template:
```
[目标]立于[环境]中央，双手于胸前，袍袖烈烈狂舞，头发翻飞，漫天悬浮的[介质]骤然停滞，[介质]纹丝不动地悬停在半空，泛着[能量色]的[光感]；胸口浮现[能量色]纹路蔓延开来，[能量色]光纹逐层亮起、缓缓旋转。[能量色]爆闪的瞬间，停滞的[介质]炸裂成亿万残屑向四周激射，冲击波360°环形扩散，所过之处[地面]被掀翻，[介质]弯折飞溅
```
From the full prompts:
- **Beat header with where the camera stops:** `0-1.5s中近景·45°斜拍平视·急速推镜·推进至两人接触点前0.5米骤停。` and `12-15s特写·正面微侧平视·急速推镜·推进至修者面部定格0.2S。` (time · size · angle · move · where the move ends).
- **A chain of camera behaviours for one shot:** `全景·30°低仰·急速后拉跟镜→慢动作跟镜→定格定镜·跟随剑阵合一的贯穿弧线。`
- **Real martial-arts move names for the unarmed fighter** against named sword moves: 青龙出海, 天马行空 (sword); 搬拦捶, 日字冲拳, 八极顶心肘, 八卦圈步, 白蛇吐信, 踏罡步二起脚 (fists).
- **Global style:** `剑气与罡气特效具备真实体积感与流体粒子质感，气焰分三层（本体+内部纹理+外围光晕）`.
- **Negative constraints:** `无水印，无logo，无字幕，无屏幕文字，无多余肢体，无变形手掌……人物与法器边缘保持锐利，动态模糊只作用于背景，无漂浮装饰光效，无版权角色与品牌标识。`

## 15. Ink effects that turn the world into a painting (@星罗科技-妮妮子 "武学特效提示词拆解", 小红书)

File `20261203_xingluo-wuxue-ink-effects.mp4`. 7.7万 likes, 5.2万 saves, 1.1万 shares. Four named effects with their prompt lines on screen; the post ends on a file called `特效skill.md` (the effects packaged as a reusable skill).

- 瞬移墨步: `低着头缓慢向前走。裙摆与外套被轻风吹动……非常安静，没有任何传统"准备战斗"的姿态。……空间中连续完成[?]次折线高速位移：左→右……`
- 水镜折空: `在高速移动中突然停住，时间[速度?]：300%→25%……水雾仍继续惯性移动。空气中的水分瞬间聚集……出现：极薄的透明水幕，像悬浮的巨大玻璃宣纸`
- 黑莲登场: `即将接触地面前突然悬停。摄影机高速轨道270°……周围墨迹突然开始围绕旋转，第一层水雾，第二层黑墨飞白，第三层暗金细线，第四层巨大墨迹莲瓣逐层形成。`
- 天地倒悬: `所有墨迹静止，全屏黑白水墨冲击顿，镜头产生极强径向震动……整个地面数百米范围被水墨覆盖，像一幅巨大的中国山水画正在现实世界中瞬间展开，地面扬起的尘埃变成墨山，水雾形成远山。`

## 16. Shot labels for a story fight (@阿拉赛博警 仿真人仙侠打戏 3 "雪夜婚礼", Seedance 2.5, 30 s)

File `20261203_alasai-snow-wedding-dragon.mp4`. Same account as sections 4 and 5. Each shot is labelled on screen with its camera move and one action line; together they are a whole story:

极低仰角上摇 · 新人牵手走向高台，红喜服裙摆扫镜遮满画面 → 1/2侧面固定微推 · 男子掌心凝出剑，猛然刺入女子喜服 → 侧向极速推镜 · 女子一掌击出，男子被震飞出画 → 低角度环绕跟转下压 · 女子自转，喜服化红金光粒散尽，黑化妆长出 → 正面极速急推 · 女子眼中闪过愤怒 → 主体锁焦→交缠点半环绕 · 女子腾空转体斜劈，男子交叉步崩剑 → 低仰角贴地跟移 · 女子踏步连点逼退，男子滑铲挡剑 → 贴地跟移+急停拉镜 · 女子单膝跪地，剑尖杵在红毯上撑住身体 → 高空俯视下压转→机位拉升 · 女子被阵法困住，然后释放冲破了法阵 → 低角度仰拍急速上升 · 巨龙冲出，面向镜头怒吼 → 低角贴地跟拍 · 巨龙扑向镜头，男子持剑贴地斜掠腾空 → 贴背高速跟拍 · 落上龙背奔踏，又侧身贴鳞滑开避咬 → 第一视角极速环绕推进 · 刺剑贯穿龙背，龙鳞自剑口层层亮起金光

## 17. Move dictionary: our own tests (baojun sky palace, Dec 4, 2026)

Setup: Dreamina Seedance 2.0 Fast, 4 s, 9:16, one run each, 露娜 (图片1) alone or with 李白 (图片2), white jade palace roof above a sea of clouds at night, fixed full shot, "动作用正常速度，不要慢动作". Each move ran as the name alone, then name plus a description; five extras ran description only or as 起 / 出 / 收. Grace judged every clip. Sheets, prompts and her verdicts: `sources/move-tests/20261204/` (marks.md, move-test-prompts.json). 2.0 Fast gives a game-render look; judge motion here, not the look.

### How to write a move (what the test showed; scopes and priorities as Grace decided)
1. **Name plus description.** The name alone fails except for a famous game skill (月下无限连 came out fast and right from the name; 燕子抄水 and 苏秦背剑 did not). Description only works but is weaker than both together (11c, 12c, 04c). Keep the name as shorthand in front of the description.
2. **起 / 出 / 收 for power.** Where the force starts (沉肩、拧腰、后脚猛蹬), the fastest moment (像弹簧一样猛然伸直), where it stops (骤停、手腕一震、前脚重重踩实、衣摆仍在向前荡). Without it a move looks like day 1 of training, not day 100 (直刺, 白鹤亮翅).
3. **Describe both fighters in every exchange.** Whoever the prompt describes moves well; the other gets the model's default, wooden reaction (07a, 12b).
4. **Each contact in a series gets its own direction and height.** Three identical contacts read as clinking glasses (07b). Scope: blade contacts between two fighters. For one fighter's hits in a series, write a different kind of strike for each (直刺, 横斩, 挑斩, 劈, 旋斩) and move her to a new place or height between them (action-principles rules 5 and 13); "每一斩的方向和高度都不同" alone gave repeated circles (combo round 1, Dec 4). Strike types are not points, so rule 6 still holds.
5. **Fit the move to the weapon.** A curved sabre cannot lay a straight 一剑封喉 at the throat (10a, 10b); pick or write moves for the blade's shape.
6. **Describe the path, not every point.** "来回闪现" leaves the model room and stays fluid; too many exact points may make it jump (11b). Inside one move this wins over rule 4.
7. **A spin or swap works only if fast.** It isn't wrong in itself; slowness makes it read as staged (07a, Grace). Write it fast, or test speed in the edit; if neither works, drop it.
8. **Give each move its tested length.** Every move here was tested at 4 s; the multi-hit ones (月下无限连 four dashes, 青莲剑歌 five strikes) need about 4 s of their own inside a combo. Scope: a named multi-hit move written as one block. Single strikes inside a timed beat follow L073 (beats of 1 to 2 s with two to four strikes each, as in R8 and our 长风谣 test 1). Update with real numbers from the combo tests.

**Combo test round 1 (Dec 4, 2.0 Fast, 10 s, 燕子抄水 → 踏空连跃 → 月下无限连 → landing; one take vs model cuts; files in `pipeline/projects/baojun/media/tests/` and `structure/edit-plan-combo-*.md`).** Both just above the pass line. Which version won came from how the edit sat on the music (fight-rhythm phrase rule 10), not from one take versus model cuts: no rule on that yet. Inside the combo, 月下无限连 came out as three or four near-identical circles of light (vertical in one, horizontal in the other); "每一斩的方向和高度都不同" was not enough. Next: break down R7 and R8 (月下无限连招 战斗篇 and 舞剑篇) for why theirs carry 震撼.

**Combo test round 2 (Dec 4, our own scene: bamboo sea and waterfall cliff, the R8 rules applied; prompt `pipeline/projects/baojun/structure/combo-r2-bamboo-prompt.txt`).** Same prompt on two models.
- 2.0 Fast (80 credits): all 8 beats in order, the heights and the camera changed as written, the dive line and landing crescent came out; but rings came back three times, the 直刺 line and the cut bamboo hardly read, a moon appeared, the opening close-up ran 1.5 s with a flat face.
- 2.5 (290 credits): Grace (23:28) "2.5 came out better". The 直刺 reads as a line and the bamboo breaks with sparks, the climb leaves rising arcs, one small ring only at the top, the dive through the waterfall mist with radial blur, water walls on the landing, the face changes inside a 0.7 s insert, no moon. The pose at the end still holds about 1.7 s (trim in the edit).
So the rules travel to a new scene on both models; 2.0 Fast draws the places and the camera but not the strike shapes or what is hit. Use 2.0 Fast to check a combo's route, 2.5 for the take you keep.
9. **Speed is finished in the edit.** Most moves come out slower than a fight needs; 1.25x to 1.5x helped every usable one (12c usable at 1.5x). Landings stay light (02, 03): heavy landings are untested.

### The moves
| Move | Use | Tested wording or note |
|---|---|---|
| 月下无限连 | yes, best | 女侠使出「月下无限连」：她化作一道月光，连续四次突进斩击，每一次突进都在身后留下一道月白色弯月残影，身形在屋顶上来回闪现。 (11b) Fast from the name alone. |
| 青莲剑歌 | yes with both described | 男剑客对女侠使出「青莲剑歌」：他连续五剑直刺、斜挑、回斩、上撩、突刺，每一剑带出灰绿水墨剑气和青莲花瓣光，女侠横刀连挡。 (12b) Add her blocks with 起 / 出 / 收 and a direction each. Name alone: a lotus and a slow wave. Usable at 1.5x. |
| 燕子抄水 | yes, light 轻功 | 女侠使出「燕子抄水」：她贴着屋顶瓦面低空掠过，身体几乎与瓦面平行，刀尖轻点瓦面借力，像燕子掠过水面。 (04b) Name alone: two hops. |
| 踏空连跃 | yes | 女侠使出「踏空连跃」：她在半空中连续踏空三步，每一步脚下的空气泛起一圈淡淡的涟漪，借力越跳越高。 (05b) |
| 苏秦背剑 | yes | 女侠使出「苏秦背剑」：她转身把弯刀反手背在身后，刀身贴着后背斜向上，刀尖越过肩头，另一只手向前探出，目光越过肩头看向前方。 (09b) Name alone jumps frames. |
| 直刺 | yes as 起 / 出 / 收 | 女侠一记直刺。起：她沉肩、拧腰，后脚猛蹬瓦面，重心骤然前压。出：持刀的手臂像弹簧一样猛然伸直，刀尖破风直刺向前，衣袖和披风被拉成一条直线。收：刀尖在最远处骤停，手腕一震，刀身微微颤动，前脚重重踩实，衣摆和长发仍在向前荡。 (01d) Name alone: a gentle wave. |
| 白鹤亮翅 | yes as 起 / 出 / 收 | 女侠摆出「白鹤亮翅」。起：她屈膝下沉，双臂收拢在胸前，全身蓄力。出：猛地展臂，持刀的手向斜上方甩出，另一只手向斜下方劈开，双臂像鹤翼骤然张开，衣袖和披风被甩得猎猎作响。收：手臂停在最远处时肌肉绷紧，刀尖一震，重心稳稳压在后腿，目光凌厉看向前方。 (08d) |
| 上撩, 横扫 | yes, speed up | Come out from the name; add 起 / 出 / 收 for power. |
| 回身斩, 腾空俯冲下劈 | yes, needs edit weight | Moves come out; landings are light (02, 03). |
| 御剑飞行 | partly | The sword flies; she stands stiff on it. Write her balance and body motion. |
| 凌空对剑 | partly | Name alone OK (07a), but the side swap is slow; with description the three contacts were identical (07b). Rewrite with rules 3, 4, 7. |
| 一剑封喉 | no | Ends on his shoulder (10a); a straight push of a curved blade (10b). Replace with a sabre move. |

