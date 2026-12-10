---
library_setting: any
---

# Fight prompts: how to write one, one example, our move dictionary

What the prompt step needs: the anatomy of a good fight prompt, one full example word for word (section 1), our tests, and the move dictionary (section 17). Fifteen more prompts from saved posts are kept word for word in `sources/fight-refs/fight-prompts-library.md` (index below; not loaded). Rhythm: `fight-rhythm.md`. Rules: `action-principles.md`. Moves as cards: `techniques.yaml`. Transcription guesses are in square brackets with a question mark, like [地?].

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

## Tests

| Date | Prompt | Character | Model | Result |
|---|---|---|---|---|
| 2026-11-30 | 1. 舞剑篇, adapted (prompt in `sources/fight-refs/fight-prompts-library.md`, "Test 1 prompt") | 长风谣 swordswoman: `masters/swordswoman-turnaround.png` (image 1), `swordswoman-face.png` (image 2) | Dreamina Seedance 2.0, omni reference, 15 s, 16:9, 720p, 255 credits (about $0.84), run in Grace's Chrome | **Grace, 05:36: "wow this looks great".** Clip saved to her Downloads as `changfengyao_TEST_sworddance_seedance2_dreamina.mp4`. Identity held the whole way (face, top knot with indigo ribbons, sage cloak, oat robe, black belt, sabre at the hip). About 9 of 11 beats came out in order: side pose before the moon with its reflection, sprint with the fire trail past white curtains, two rings in the air, falling silhouette before the moon, landing on the boardwalk between ink waves, cyan ring between curtains, top-down dive onto a roof, run along the roof above the cloud sea, back to the first frame (loops). Weak: the curtain cut at 1 to 3 s does not read as a cut, and the 13 s radial shockwave became ink ribbons, so the last impact is soft. Sheets: `sources/fight-refs/20261130_test1_changfengyao-swordswoman_sworddance_sheet.png` and `_closeups.png`. The clip itself is in Grace's Dreamina account, not downloaded. |

## Other prompts (word for word in `sources/fight-refs/fight-prompts-library.md`, not loaded)

Open the section when a project needs that kind of prompt. Section numbers are kept, so references like "fight-prompts.md 8" still point to the right one.

| # | What it is | Good for |
|---|---|---|
| 2 | 月下无限连招 战斗篇, 30 s, one hero against a crowd (Seedance 2.5) | crowd fights: faceless shadow enemies that only surround, block and fly back; `@视频1` as the rhythm reference |
| 3 | 高速追踪长镜头, a flying-sword chase | chases and 轻功 travel (cards `fpv`, `dive`) |
| Test 1 | our adaptation of 1 for 长风谣's swordswoman | the starting point for adapting the example to our own character |
| 4 | 0.5 s beats, each opening with a named camera move (@阿拉赛博警) | very fast two-person fights on Seedance 2.5 |
| 5 | one line per segment: camera chain, then one action (竹林侠影, 骑马篇) | fights that move through places; horseback |
| 6 | one continuous backward tracking shot, timed (@羊羊Vincent) | a single long take of a run with the world collapsing behind |
| 7 | nine wuxia camera moves, each with its purpose (@我是刘大健) | choosing a camera move by the feeling it gives |
| 8 | name the moves, the ACT view, three camera-anchor prompts, storyboard first (@刺猬星球super-i) | camera anchors (action rule 1) and storyboard plus prompt (rule 9) |
| 9 | time freeze inside a fight (Hailuo) | a freeze on the zero point of contact (`time_freeze`) |
| 10 | follow the person or the blade (no prompt shown) | see action rule 1 |
| 11 | 长枪 red-energy battle, reverse-engineered and tested by us | one hero, one accent colour, escalation to a scale jump |
| 12 | 高燃仙侠打斗, one 24 s generation with a rhythm line on top | the rhythm line and three impact tiers (action rule 12) |
| 13 | 《枫桥决》, a 30 s 11-shot duel with lines in one paragraph | a story duel with dialogue in one generation; effects that cling (rule 10) |
| 14 | fill-in effect templates: 万剑归宗, 法相召唤, 漫天剑星, 能量冲击 | big effects written as slots to fill |
| 15 | ink effects that turn the world into a painting | ink-style effects (rule 10) |
| 16 | shot labels for a story fight (雪夜婚礼) | a story fight with a reason before the first blow (rule 11) |

## 17. Move dictionary: our own tests (baojun sky palace, Dec 4, 2026)

**Moves still to try live in `moves-to-try.md`** (Dec 7). This section is the tested half: how to write a move, and what each tested move did. Seats surface untested moves from that file while making a film; each film's take review moves results here.

Setup: Dreamina Seedance 2.0 Fast, 4 s, 9:16, one run each, 露娜 (图片1) alone or with 李白 (图片2), white jade palace roof above a sea of clouds at night, fixed full shot, "动作用正常速度，不要慢动作". Each move ran as the name alone, then name plus a description; five extras ran description only or as 起 / 出 / 收. Grace judged every clip. Sheets, prompts and her verdicts: `sources/move-tests/20261204/` (marks.md, move-test-prompts.json). 2.0 Fast gives a game-render look; judge motion here, not the look.

### How to write a move (what the test showed; scopes and priorities as Grace decided)
1. **Name plus description.** The name alone fails except for a famous game skill (月下无限连 worked; 燕子抄水 and 苏秦背剑 did not). Description alone works but is weaker than both (11c, 12c, 04c). Keep the name as shorthand in front.
2. **起 / 出 / 收 for power**: where the force starts (沉肩、拧腰、后脚猛蹬), the fastest moment (像弹簧一样猛然伸直), where it stops (骤停、手腕一震、前脚重重踩实、衣摆仍在向前荡). Without it a move looks like day 1 of training (直刺, 白鹤亮翅). Travel too (Grace, Dec 7 A/B): running, landing and climbing get a body line (压低重心、身体前倾、几乎贴地疾冲，每一步都蹬得水花炸开); unwritten, the same run came out driving in one take and like casual frolicking in the other.
3. **Describe both fighters in every exchange**; the undescribed one gets a wooden default (07a, 12b).
4. **Each blade contact between two fighters gets its own direction and height**; three identical contacts read as clinking glasses (07b). One fighter's series of hits: strike types and place changes (`action-principles.md` rules 5 and 13).
5. **Fit the move to the weapon.** A curved sabre cannot lay a straight 一剑封喉 at the throat (10a, 10b).
6. **Describe the path, not every point.** "来回闪现" stays fluid; too many exact points may make it jump (11b). Inside one move this wins over rule 4.
7. **A spin or swap works only if fast**; slowness makes it read as staged (07a, Grace). Write it fast or speed it in the edit; if neither works, drop it.
8. **Length is a reference, not a minimum** (Grace, Dec 7: "we don't know if that can be improved"). Every move was first tested at 4 s because that was the test's length. 燕子抄水 then played in about 1 s inside a 2.5 combo beat and read well with the camera close on the water (`testing/jiuchongtian/combo-ab-review.md`). Shorten when the film needs pace and check the take. Named multi-hit moves written as one block (月下无限连, 青莲剑歌) needed about 4 s; single strikes inside a timed beat follow L073 (beats of 1 to 2 s, two to four strikes each).
9. **Speed is finished in the edit.** Most moves come out slower than a fight needs; 1.25x to 1.5x helped every usable one (12c at 1.5x). Landings stay light (02, 03); heavy landings are untested.

**Combo test round 1 (Dec 4, 2.0 Fast, 10 s, 燕子抄水 → 踏空连跃 → 月下无限连 → landing; `pipeline/projects/baojun/media/tests/`, `structure/edit-plan-combo-*.md`).** Both versions just above the pass line; which won came from how the edit sat on the music (fight-rhythm phrase rule 10). 月下无限连 came out as three or four near-identical circles; "每一斩的方向和高度都不同" was not enough.

**Combo test round 2 (Dec 4, bamboo sea and waterfall cliff, the R8 rules applied; `pipeline/projects/baojun/structure/combo-r2-bamboo-prompt.txt`).**
- 2.0 Fast (80 credits): all 8 beats in order with the heights and camera as written; but rings came back three times, the 直刺 and the cut bamboo hardly read, a moon appeared, the opening close-up ran 1.5 s with a flat face.
- 2.5 (290 credits), Grace: "2.5 came out better". The 直刺 reads as a line, the bamboo breaks with sparks, rising arcs on the climb, one ring only at the top, the dive through the waterfall mist, water walls on the landing, the face changes inside a 0.7 s insert. The end pose still holds about 1.7 s (trim in the edit).
So use 2.0 Fast to check a combo's route and 2.5 for the take you keep.

### The moves
| Move | Use | Tested wording or note |
|---|---|---|
| 云手 (no weapon, redirecting an element) | yes | 她一手攥着火苗贴在胸前，另一只手在身前画圆，河水顺着她的手腕绕成一圈银白水环，火带被她的掌心引着画了一道弧，偏开她的身子，一头扎进河里，嘶地炸起一团白汽。 九尾狐 part 5 take 1, Seedance 2.5, Dec 7; Grace: ok. The most original image of the take. |
| 推手 (two people, close) | yes, needs cutting | 她一手攥着火苗贴在胸前，另一只前臂贴上他的前臂；他右前臂推，她前臂贴着后引半圈，反推回去，再一圈，谁也甩不开谁…两人的脸越推越近。 Came out as palms pressing with little circling; Grace: ok. In the edit it reads as swatting unless cut as jump cuts on the beat. |
| 凌波微步 (轻功 on water) | yes | 左脚斜踏右前、右脚斜踏左前，步子轻巧古怪，身体随步子左右一晃，每一步脚尖点在水面上都荡开一圈小小的银白涟漪。 Came out as a close-up of the feet with clean ripples; the diagonal steps barely read. Grace: ok. |
| 擒拿 (no weapon, catching) | yes | 右手扣住她手腕向下一压，她手腕外翻、肘往下沉，想反拧挣开。 A clear wrist catch that turns into a pull. Grace: ok. |
| 水柱螺旋, 火带缠臂, 火环护身, 旋身入怀, 抢物追逐 | yes | Elemental and paired moves from the same take, wording in `testing/jiuweihu5/spar-30s-F.txt`. Grace: ok. |
| 狐影 | not yet | Did not render (a steam puff, no second her). Next try as its own short beat. |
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

