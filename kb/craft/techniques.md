---
library_setting: any
---

# Technique deck (generated from techniques.yaml; edit the YAML, not this page)

115 cards, camera and edit moves in one deck (Grace, Nov 29 2026). Deduped from the six lists that were in `camera-moves.md`, plus `editing.md` and the montage tool. `where` says if a move is written into the shot (prompt), done after (edit) or both. Styles not listed are untested. Run `python3 pipeline/tools/techniques.py` after any change: it refuses a second card for a name that already exists.

## Index

| Card | Kind | Where | Feeling | Tried or proven in |
|---|---|---|---|---|
| 固定镜头 Static | camera | prompt | calm, observation |  |
| 推镜 Dolly in | camera | prompt | rising emotion, pressure, focus |  |
| 拉镜 Dolly out | camera | prompt | reveal, loneliness, loss, parting |  |
| 摇镜 Pan | camera | prompt | space, scale |  |
| 倾斜 Tilt | camera | prompt | presence, detail |  |
| 平移 Truck (side move) | camera | prompt | process, travel |  |
| 跟拍 Tracking (follow) | camera | prompt | immersion, travel, pursuit, chase |  |
| 升镜 Crane up (rise) | camera | prompt | reveal, entrance, power shift, ending |  |
| 降镜 Crane down | camera | prompt | entering the story |  |
| 推近并上升 / 拉远并上升 Move plus rise | camera | prompt | reveal, ending |  |
| 航拍 Aerial | camera | prompt | geography, epic scale |  |
| 上帝视角 Top-down | camera | prompt | scale, overview, aftermath |  |
| 环绕 Arc | camera | prompt | hero halo, shock, confession, losing control |  |
| 360°环绕 360° hero orbit | camera | prompt | energy, a signature move |  |
| 变焦 Zoom | camera | both | grab a detail |  |
| 推轨急镜 Crash push | camera | both | sudden impact, sudden realization |  |
| 推拉变焦 Dolly zoom (Hitchcock) | camera | prompt | vertigo, shock, fear, dream, reveal |  |
| 主观视角 POV | camera | prompt | the viewer is the character |  |
| 手持镜头 Handheld | camera | both | tension, panic, documentary, breakdown, 震撼 | xianxia tried |
| 甩镜 Whip | transition | both | energy, a change of place or person | xianxia tried |
| 越顶穿行 Over the top | camera | prompt | reveal, flight |  |
| 路径运镜 Path moves | camera | prompt | travel, discovery |  |
| 横移并反摇 Move plus counter-pan | camera | prompt | keep the subject while the world moves |  |
| 镜头滚转 Roll and bank | camera | prompt | vertigo, dream, flight |  |
| 螺旋 Spiral | camera | prompt | falling, dream |  |
| 飞跃俯冲镜 Dive and pull up | camera | prompt | leap, scale of space, thrill |  |
| FPV穿越机 FPV fly-through | camera | prompt | chase, speed, flying through |  |
| 贴地滑行 Ground skim | camera | prompt | speed, a powerful arrival, battle |  |
| 一镜到底 Long take | camera | both | immersion, continuous time, a journey |  |
| 碰撞点锁焦 Contact-point lock | camera | both | impact, a clash of wills |  |
| 双体中心等距同步跟移 Pair-centre tracking | camera | prompt | a duel on the move, both sides equal |  |
| 贴身平行极速横移 Close parallel rush | camera | prompt | speed, a glancing pass |  |
| 攻击轨迹跟拍 Weapon-path follow | camera | prompt | threat arriving, one unbroken action |  |
| 主角动量跟随 Momentum follow (ACT view) | camera | prompt | being in the fight, drive |  |
| 受力反馈跟随 Follow the one hit | camera | prompt | weight, consequence |  |
| 穿透透视镜 Through a surface (impossible move) | camera | prompt | reveal, a secret, a hidden world |  |
| 后备箱镜头 Trunk shot (Tarantino) | camera | prompt | a hook, menace |  |
| 对称低机位跟拍 Low symmetrical tracking (Kubrick) | camera | prompt | order, dread |  |
| 打斗穿梭镜 Fight weave | camera | prompt | a fight |  |
| 时间凝滞镜 Impact freeze | effect | both | impact, awe, a held breath | xianxia tried |
| 收刀后延迟崩塌 The late cut (delayed collapse) | effect | prompt | mastery, awe, finality |  |
| 空间折叠镜 Space fold | effect | prompt | dream, a portal |  |
| 分身残像镜 Afterimages | effect | both | speed |  |
| 呼吸推拉镜 Breathing push | camera | both | tenderness, inner struggle, quiet monologue | xianxia tried |
| 多镜组合序列 Three-shot opening | camera | prompt | a big opening |  |
| 记忆闪回镜 Memory dissolve | transition | both | memory, dream, flashback |  |
| 低角度仰拍 Low angle | shot | prompt | power, threat, a strong entrance |  |
| 压迫俯拍 High angle | shot | prompt | powerless, trapped, helplessness, smallness |  |
| 虚实焦切换 Rack focus | shot | prompt | reveal, a clue, a reversal |  |
| 框架式构图 Frame within a frame | shot | prompt | point of view, watching |  |
| 前景遮挡 Foreground drift | shot | prompt | depth, layering, a threat kept on screen |  |
| 长焦压缩 Long-lens compression | shot | prompt | crowding, distance collapsing |  |
| 定格凝视 Look into the lens | shot | prompt | silent grief, a held moment |  |
| 侧移窥视 Watched from the side | camera | prompt | being watched, danger near |  |
| 明暗转换 Light change as story | shot | prompt | a turn, a secret |  |
| 急停 Abrupt stop, then silence | camera | both | tension before a line |  |
| 抽帧 Step print (Wong Kar-wai) | edit | edit | a marked moment, memory, dream | xianxia tried |
| 变速 Speed ramp | edit | edit | energy, emphasis, time play, 震撼 | xianxia tried |
| 冲击推近 Punch zoom | edit | edit | impact, hype, 震撼 | xianxia tried |
| 物件连锁 Object chain (inserts that cause the climax) | edit | both | inevitability, dread, decision |  |
| 凌空定格群击 Hero hang (held in the air while opponents strike in turn) | shot | both | endurance, the moment before the turn |  |
| 披挂蒙太奇 Arming montage (the new form assembles piece by piece) | edit | both | resolve, return bigger |  |
| 天降入场 Drop-in entrance (the second character arrives from the sky into the first's frame) | shot | prompt | a meeting, tension, the dynamic between two people |  |
| 奇观段 Wonder stretch (a few shots of the world's wonders inside a story film) | edit | both | awe, scale, the size of the world |  |
| 额印燃起 The forehead mark ignites (a power wakes on the face) | shot | prompt | a power waking, menace, a true form |  |
| 双手掩面揭面 Hands cross over the face and pull away to reveal it | shot | prompt | a power waking, a mask coming off, a true face |  |
| 身后擦肩 The other passes behind (the hero hasn't seen yet) | shot | prompt | anticipation, fate, a first sight about to happen |  |
| 看见与眼神变化 See, then react (the look told through the eyes) | edit | both | first sight, longing, a heart moving |  |
| 慢拔刀特写 Slow draw insert (hands drawing the blade, held between bursts) | shot | both | resolve, the calm before the strike |  |
| 闭眼睁眼分章 Eye closes or opens to mark a chapter | edit | both | a decision, a new chapter |  |
| 多角度连切 Angle cycle (one action seen from many angles, ending on a wide) | edit | both | mastery, the whole body at work |  |
| 闪白 White flash | transition | edit | a jump in place or time, energy | xianxia tried |
| 色散 Colour split | edit | edit | a glitch, a jolt | xianxia tried |
| 碎片闪回 Fragment flashback | edit | edit | trauma, a twist, memory |  |
| 暗角收缩 Vignette close | edit | edit | mystery, an ending freeze |  |
| 遮挡无缝转场 Occlusion transition | transition | both | seamless travel |  |
| 匹配剪辑转场 Match cut | transition | both | continuity across a jump | xianxia tried |
| 光效擦除转场 Light wipe | transition | both | a time jump | xianxia tried |
| 跳剪 Jump cut | edit | edit | energy, urgency, time passing, speed | xianxia tried |
| 动作剪辑 Cut on action (match on action) | edit | both | impact, speed, clarity in a fight | xianxia tried |
| 剪掉问题段 Trim to the clean part | edit | edit | any | xianxia tried |
| 裁切重构图 Reframe (crop in) | edit | edit | focus |  |
| 插入镜头 Cutaway (insert) | edit | edit | breath, bridging |  |
| 台词压在反应镜头上 Line over the listener (off-screen line) | edit | both | dialogue, tension, listening |  |
| 形变叠化 Shape dissolve (beat-locked) | transition | edit | flow, memory, travel |  |
| 漏光转场 Light leak dissolve | transition | edit | wonder, arrival, a big moment |  |
| 镜像分屏转场 Mirror split | transition | edit | energy, a jolt |  |
| 水墨晕染转场 Ink bleed | transition | edit | mystery, the past, a 古风 opening | xianxia tried |
| 径向模糊冲刺 Zoom-blur burst | edit | edit | impact, the music coming in | xianxia tried |
| 冲击特效爆点 Impact burst | effect | both | impact, power, 震撼 |  |
| 刀气外放 Sword-qi wave (light thrown off the blade) | effect | prompt | speed, direction, power |  |
| 环身法相 Power ring around the body | effect | prompt | power, a peak, a shield |  |
| 环形光波 Ring or wall of light (shock ring) | effect | prompt | scale, a turning point, 震撼 |  |
| 命中顿帧 Hit-stop | edit | both | weight, impact, 震撼 |  |
| 冲击帧 Impact frame | edit | edit | impact, 震撼 |  |
| 胶片颗粒 Film grain and hard grade | edit | edit | realism, 震撼, film |  |
| 低频冲击音 Sub boom on hits | edit | edit | weight, impact, 震撼 |  |
| 歌词字幕 Lyric subtitles | edit | edit | any |  |
| 书法字动画 Animated calligraphy | edit | edit | poetry, stillness that still moves |  |
| 片名卡 Title card | edit | edit | a promise, the series |  |
| 黑场 Dip to black | transition | edit | a pause, an ending, a breath before the last image |  |
| 统一调色 One look per film | edit | edit | unity, mood | xianxia tried |
| 风痕擦除 Wind wipe | transition | edit | wind, 仙气, movement | xianxia tried |
| 柔边擦除 Soft wipe | transition | edit | travel, a gentle change of place |  |
| 模糊叠化 Blur dissolve | transition | edit | dream, memory |  |
| 褪色转场 Fade through grey | transition | edit | the past, ink, memory |  |
| 圆形展开 Iris open | transition | edit | a reveal, a moon or lantern shape |  |
| 推入转场 Zoom-in transition | transition | edit | energy, a jump forward |  |
| 黑场眨眼 Black blink | transition | edit | a held breath, one unbroken moment |  |
| 音乐铺垫到揭示 Music builds to the reveal | sound | edit | awe, a reveal |  |
| 撞击后的静默 Silence after the impact | sound | edit | shock, comedy, the moment sinking in |  |
| 揭纱 Reveal through a veil | camera | prompt | a face revealed, held breath |  |
| 交叉剪辑 Cross-cutting (parallel action) | edit | both | dread, fate, two people apart |  |
| 大小对比镜 Scale contrast (a giant in the foreground, the hero tiny) | shot | prompt | scale, threat, awe |  |
| 升入画面 Rise-into-frame reveal (an empty frame, then the giant rises from below its edge) | shot | prompt | dread, awe, a turn of power |  |

## Camera moves

### 固定镜头 Static
`static` · camera · where: prompt · risk: safe  
Also listed as: s16 #12 固定镜头  
Feeling: calm, observation  
Use: Let things move inside the frame. The default; lip-sync shots stay static or a very slow dolly in.  
Fight phases: 定场, 亮相  
Tested: Eigen lenggong v1: too many static and push/pull shots made the film read as static (L034)  
Tested: Review packet (other agent, Grace ticked; `sources/20261209_review-packet-wuxia-and-guofeng-mood.md`): B2 storybook tableaux (TikTok, 25.4K likes, 4,671 saves, 4,329 shares): locked-off extreme wides, the person under about 5% of the frame height, a child with a gentle giant animal; Grace picked it (Dec 9) for healing or calm posts, children's stories or fables, standalone posts  
Sources: s16, pkt1209

### 推镜 Dolly in
`dolly_in` · camera · where: prompt · risk: safe  
Also listed as: s16 #1 推镜 · c100 #3 推近 · c100 #16 斜向推近 · mj24 缓慢推近 · vocab 推 · vocab 推近压迫 · vocab 慢速推镜 · weiya 推  
Feeling: rising emotion, pressure, focus  
Use: Focus on eyes or emotion; slowly from medium to a face close-up for rising emotion; pressure, a secret exposed. Not the same as zoom (background perspective).

> 全景 + 推镜头 = 聚焦主要特征 (weiya formula example)

Fight phases: 定场, 起势  
Tested: Eigen H3 linu K03 kept; on its own it reads as zoom; overused in lenggong v1  
Sources: s16, c100, mj24, vocab, weiya

### 拉镜 Dolly out
`dolly_out` · camera · where: prompt · risk: moderate  
Also listed as: s16 #2 拉镜 · c100 #4 拉远 · c100 #17 斜向拉远 · mj24 急速后拉 · vocab 拉 · vocab 后撤疏离  
Feeling: reveal, loneliness, loss, parting  
Use: Reveal scale or leave someone small and alone; fast from close to very wide for loneliness or disaster; the ending revealed, a relationship drifting.  
Tested: Eigen H3 linu K04 kept  
Sources: s16, c100, mj24, vocab

### 摇镜 Pan
`pan` · camera · where: prompt · risk: moderate  
Also listed as: s16 #3 摇镜 · c100 #1 横摇 · vocab 摇  
Feeling: space, scale  
Use: Unroll a wide scene like a scroll; space, several people.  
Tested: Eigen H3 linu K05 kept  
Sources: s16, c100, vocab

### 倾斜 Tilt
`tilt` · camera · where: prompt · risk: safe  
Also listed as: s16 #4 倾斜 · c100 #2 俯仰摇镜 · 上摇 following a gaze · 倒影俯仰 (tilt down to the reflection and back)  
Feeling: presence, detail  
Use: Up for presence, down for detail; tilt up following a gaze.  
Tested: SansanYe rescue (`sources/narrative-refs/20261223_sansanye-*`), 32.4 to 34.6 s, seen, not ours; Grace picked it (Dec 23): a power entrance in one move, camera low, from her heels stepping into the light up legs, waist and shoulders to a face just above the lens, moving back as she walks in  
Tested: Eigen H3 linu K06 and lenggong L08 v2 kept (v1 barely moved)  
Tested: Review packet (other agent, Grace ticked; `sources/20261209_review-packet-wuxia-and-guofeng-mood.md`): B1 lotus pond, 9 to 12.5 s: the camera tilts down to her upside-down reflection where the petal lands and rings spread, then back up; Grace picked it (Dec 9) for guofeng mood loops, standalone posts, quiet beats in a story  
Sources: s16, c100, pkt1209

### 平移 Truck (side move)
`truck` · camera · where: prompt · risk: moderate  
Also listed as: s16 #5 平移 · c100 #5 横向平移 · vocab 移 · weiya 平移 · 侧面横移  
Feeling: process, travel  
Use: Glide past a row of things; walking, a process. Name three depth layers for parallax.

> 侧面横移, 近处飞快, 中间慢慢, 远山几乎不动 (three named layers; Eigen F05)

Tested: Eigen H3 pro feixing F05: parallax worked as written; in 9:16 shows a narrow strip  
Sources: s16, c100, vocab, weiya

### 跟拍 Tracking (follow)
`tracking` · camera · where: prompt · risk: moderate  
Also listed as: s16 #6 跟拍 · mj24 稳定跟拍 · vocab 跟 · vocab 跟随沉浸 · c100 #41 后方跟拍 · c100 #42 前方引拍 · c100 #43 侧向跟拍 · c100 #44 斜后方跟拍 · c100 #45 定点摇跟 · c100 #47 脚步跟拍 · c100 #48 手部跟拍 · c100 #49 追近转跟拍 · c100 #50 逐渐被甩开 · aigc12 反向跟随 · mj15 #1 疾速追尾镜 · 背后跟拍 · 侧面跟拍 · liudajian 正面后退跟拍 · yangyang 持续后退的跟踪长镜头 (Continuous Tracking Shot) · 跟随引导物 (follow a small object to the subject) · 身后飞近 (fly in from behind)  
Feeling: immersion, travel, pursuit, chase  
Use: Follow the lead; strongest immersion. Variants: from behind, leading from the front (反向跟随), from the side, diagonal behind, pan-follow from a fixed point, feet, hands, catch up then follow, the subject pulls away (逐渐被甩开). Fast chase: 疾速追尾镜. In a flythrough chase a small guide, not a big one (L049).

> 镜头后退，人物迎面走来，保持距离 (aigc12 反向跟随 ★4)
> camera 3 to 5 m behind the subject, inertia lag on sharp turns, motion-blurred background (mj15 #1 疾速追尾镜: chase, first-person pressure)

Camera anchor: hero  
Fight phases: 攻  
Tested: Eigen H3 linu K01 side tracking kept; K02 from behind kept  
Tested: Eigen H3 feixing F02 v2 and F06B: following a small guide (swallow, drifting boat) were the two best flythroughs; a big guide hogged the frame (L049)  
Tested: Review packet (other agent, Grace ticked; `sources/20261209_review-packet-wuxia-and-guofeng-mood.md`): A1 炮灰 comedy (Douyin, 9,343 likes, 1,539 saves): the camera flies in from behind to the subject; Grace picked it (Dec 8) for 仙侠 / 武侠 comedy. B1 lotus pond in rain (TikTok, 1,027 likes): a falling petal is followed down to her and guides the whole 15 s take; Grace picked it (Dec 9) for guofeng mood loops, standalone posts and quiet beats in a story  
Tested: Grace's favourites (Dec 10, her picks): lansenai wuxia cyberpunk: the camera chases from behind the whole 42 s take, the figure centred and small; Grace picked it (Dec 10)  
Sources: s16, mj24, vocab, c100, aigc12, mj15, pkt1209

### 升镜 Crane up (rise)
`crane_up` · camera · where: prompt · risk: establishing  
Also listed as: s16 #7 升镜 · c100 #6 垂直升降 · vocab 升降 · aigc12 无人机拉升远景  
Feeling: reveal, entrance, power shift, ending  
Use: Rise to reveal the whole place; ending or big reveal. On Eigen do not write 无人机; describe the rise (L047).

> 垂直匀速上升，视野逐渐开阔 (aigc12 无人机拉升远景 ★4)

Tested: Eigen H3 linu K07 kept; lenggong L17 v2 held the architecture all the way up, the best shot in that film  
Sources: s16, c100, vocab, aigc12

### 降镜 Crane down
`crane_down` · camera · where: prompt · risk: establishing  
Also listed as: s16 #8 降镜  
Feeling: entering the story  
Use: Descend into the story.  
Fight phases: 定场  
Tested: Eigen H3 linu K08, lenggong L01 kept  
Tested: Eigen H3 feixing F05b down a waterfall: feels wide; horizon lost early; the same tier repeated  
Sources: s16

### 推近并上升 / 拉远并上升 Move plus rise
`rise_combo` · camera · where: prompt  
Also listed as: c100 #18 推近并上升 · c100 #19 拉远并上升 · c100 #20 横移并上升  
Feeling: reveal, ending  
Use: A push, pull or side move combined with a rise. 拉远并上升 is the ending rise for flythroughs.  
Sources: c100

### 航拍 Aerial
`aerial` · camera · where: prompt · risk: establishing  
Also listed as: s16 #10 航拍 · vocab 超远景  
Feeling: geography, epic scale  
Use: Geography, no faces. On Eigen describe the view, do not write 无人机 (L047).  
Camera anchor: environment  
Fight phases: 定场  
Tested: Review packet (other agent, Grace ticked; `sources/20261209_review-packet-wuxia-and-guofeng-mood.md`): A3 desert caravan (9:16, 豆包, 1,736 likes, 687 saves): an aerial descent to the station (0 to 9.8 s) runs into a sideways track through the camp; Grace picked it (Dec 8) for historical or wuxia openings and episode cold opens  
Sources: s16, vocab, pkt1209

### 上帝视角 Top-down
`top_down` · camera · where: prompt  
Also listed as: mj24 上帝视角 · vocab 鸟瞰 · vocab 俯拍定格 · c100 #46 正上方跟拍 · liudajian 顶拍旋转  
Feeling: scale, overview, aftermath  
Use: Straight down 90°, people tiny; scale, crowds, a group or the aftermath; can follow from directly above.  
Camera anchor: environment  
Fight phases: 定场, 攻  
Tested: 《烨焖长月》 ep 1 (Grace likes its camera and effects, Dec 6): opens straight down on a white funeral line and a red bridal line passing each other in the snow (0 to 2 s)  
Tested: Review packet (other agent, Grace ticked; `sources/20261209_review-packet-wuxia-and-guofeng-mood.md`): A4 神雕侠侣 MV, 4.0 to 7.7 s: straight down on her spin, the white robe opening like a flower, a hard stare up into the lens; B3 blossom lyric video, 7.5 to 10.7 s: a top-down glide over a boat among koi. Grace picked both (Dec 8, 9) for character MVs, mood reels, flashbacks, guofeng lyric videos and scenery posts  
Tested: 君蛟Ai 站位公式 (小红书, Dec 10): rings of guards round the lead and a pincer closing on a target, seen straight down or slightly above; Grace picked the top-down group shots for story entrances, court and power scenes, fights and ambushes (composition.md, Group formations)  
Tested: Grace's favourites (Dec 10, her picks): 《Blossom in Darkness》: straight down on a gold blast round him lying in the grass (5 to 6 s) and on his fall along the green cliff face with her leaping after (17 to 22 s); Grace picked it (Dec 10)  
Sources: yunjian, mj24, vocab, c100, pkt1209

### 环绕 Arc
`arc` · camera · where: prompt · risk: high  
Also listed as: s16 #11 环绕 · c100 #10 弧线环绕 · c100 #23 上升环绕 · c100 #24 下降环绕 · c100 #27 椭圆环绕 · mj24 轨道弧形推镜 · vocab 环绕眩晕 · alasai 双轴心旋转环绕  
Feeling: hero halo, shock, confession, losing control  
Use: Hero halo. Keep at or under 90° unless a side or reverse plate and an end frame exist. Arc while pushing in for standoffs. Check against the 180° line.

> 镜头从人物侧后方缓慢绕到正面，与人物保持相近距离，最后停在正面中景。 (c100 template example)

Camera anchor: subject  
Fight phases: 攻, 亮相  
Tested: Eigen H3 linu K09 kept; lenggong L19 v2: the arc barely showed in a close-up  
Tested: Review packet (other agent, Grace ticked; `sources/20261209_review-packet-wuxia-and-guofeng-mood.md`): A6 救郭芙: from a blade close-up the camera swings round and pulls back into a waist-up two-shot; Grace picked it (Dec 8) for rescue or entrance beats and romance pairing clips  
Sources: s16, c100, mj24, vocab, pkt1209

### 360°环绕 360° hero orbit
`orbit_360` · camera · where: prompt · risk: high  
Also listed as: dir8 Michael Bay 360° hero orbit · c100 #11 360°环绕 · mj15 #4 旋转攻击镜 · alasai 绕身极速圆周环移  
Feeling: energy, a signature move  
Use: Low camera circles the hero, energy builds. Cut to a 90 to 120° arc ending on a sharp medium shot; a full 360 makes the model invent the back. In a fight, spin around the attacker on the strike rhythm.

> 360° spin around the attacker matched to the strike rhythm, new angle each turn (mj15 #4 旋转攻击镜: signature move)

Camera anchor: hero  
Fight phases: 攻, 亮相  
Sources: dir8, c100, mj15

### 变焦 Zoom
`zoom` · camera · where: both · risk: safe  
Also listed as: s16 #13 变焦 · c100 #8 变焦推近 · c100 #9 变焦拉远  
Feeling: grab a detail  
Use: Lens change only, grab a close-up. Models blur zoom and dolly in; check in clip QC. A slow zoom can also be added in the edit.  
Edit: montage `zoom: [1.0, 1.05]`  
Sources: s16, c100

### 推轨急镜 Crash push
`crash_push` · camera · where: both  
Also listed as: aigc12 推轨急镜 · c100 #14 突进变焦 · vocab 极速推进  
Feeling: sudden impact, sudden realization  
Use: Fast push that stops dead at the subject. In the edit a punch zoom gives a similar hit.

> 高速推进到主体前骤然停住 (aigc12 推轨急镜 ★4)

Edit: montage `punch`  
Camera anchor: contact_point  
Fight phases: 击中  
Repairs: background_drift  
Tested: 孙悟空 cinematic (R28): the crash push to his face carries the only two in-shot speed ramps (110.4, 116.6 s)  
Sources: aigc12, c100, vocab, wukong1207

### 推拉变焦 Dolly zoom (Hitchcock)
`dolly_zoom` · camera · where: prompt · risk: high  
Also listed as: s16 #14 推拉变焦 · dir8 Hitchcock dolly zoom · aigc12 希区柯克变焦 · c100 #15 推轨变焦 · mj24 希区柯克变焦 · weiya 希区柯克 · liudajian 滑动变焦  
Feeling: vertigo, shock, fear, dream, reveal  
Use: Subject stays the same size while the background warps. One 2 to 3 s clip on a shock beat, pose locked.

> 镜头前推的同时变焦后拉，主体大小不变，背景空间扭曲 (aigc12 ★5)

Camera anchor: subject  
Fight phases: 起势  
Sources: s16, dir8, aigc12, c100, mj24, weiya

### 主观视角 POV
`pov` · camera · where: prompt · risk: safe  
Also listed as: s16 #15 主观视角 · mj24 POV主观视角 · vocab 主观  
Feeling: the viewer is the character  
Use: First person, slight handheld; walking, searching. One human-eye lens, about 35mm (16mm for exaggerated body POV).  
Tested: Eigen H3 linu K10 kept; lenggong L03 v2 (cat) and L15 v2 (her) moved clearly (v1 static)  
Sources: s16, mj24, vocab

### 手持镜头 Handheld
`handheld` · camera · where: both · risk: moderate  
Also listed as: s16 #16 手持镜头 · aigc12 手持晃动镜头 · mj24 晃动手持镜 · vocab 手持崩溃 · mj15 #5 躲避晃动镜  
Feeling: tension, panic, documentary, breakdown, 震撼  
Use: Real shake for war, documentary or panic; a fight, a breakdown; violent shake on a dodge then steady. Shake can also be added in the edit.

> 模拟手持呼吸感，晃动幅度小而自然 (aigc12 手持晃动镜头 ★4)
> violent shake as the hero dodges, then 0.3 s steady (mj15 #5 躲避晃动镜: near miss)

Edit: montage `shake`  
Camera anchor: hero  
Fight phases: 攻  
Formats: mv yes, vlog yes, drama maybe  
Styles: xianxia tried  
Tested: Dec 1 2026 finishing pass on the step 1 fight remake (finish_pass.py): Grace, 00:26: it looks much better; edit shake after each hit, 6 to 20 px, dying over 8 frames  
Tested: jiuweihu4 v4 to v8: shake on the phoenix wings (edit)  
Sources: s16, aigc12, mj24, vocab, mj15

### 越顶穿行 Over the top
`over_the_top` · camera · where: prompt  
Also listed as: c100 #25 垂直弧线 · c100 #26 越顶穿行  
Feeling: reveal, flight  
Use: Arc vertically over the top of the subject, or fly over it. Flythrough candidate.  
Sources: c100

### 路径运镜 Path moves
`path_moves` · camera · where: prompt  
Also listed as: c100 #28 S形靠近 · c100 #29 L形移动 · c100 #30 绕角转弯 · c100 #31 越障移动 · c100 #33 侧旁掠过 · c100 #34 掠过后回望  
Feeling: travel, discovery  
Use: The camera's route has a shape: S approach, L move, turn a corner, over an obstacle, pass by, pass and look back. Flythrough candidates: 越障移动, 掠过后回望.  
Sources: c100

### 横移并反摇 Move plus counter-pan
`move_counter_pan` · camera · where: prompt  
Also listed as: c100 #37 横移并反摇 · c100 #38 前进并仰摇 · c100 #39 后退并俯摇  
Feeling: keep the subject while the world moves  
Use: Track one way and pan the other to keep the subject; push forward while tilting up; pull back while tilting down.  
Sources: c100

### 镜头滚转 Roll and bank
`roll` · camera · where: prompt  
Also listed as: c100 #7 镜头滚转 · c100 #35 压倾转弯 · c100 #36 前进并滚转 · c100 #40 横移并滚转 · aigc12 旋转运镜 · 侧身转弯  
Feeling: vertigo, dream, flight  
Use: The camera rotates on its lens axis; banking turns in flight.

> 镜头沿光轴旋转，画面角度持续变化 (aigc12 旋转运镜 ★4)

Tested: Eigen H3 feixing round 2: no bank showed in any clip (L050)  
Sources: c100, aigc12

### 螺旋 Spiral
`spiral` · camera · where: prompt  
Also listed as: c100 #21 螺旋推近 · c100 #22 螺旋拉远 · aigc12 螺旋下降镜头 · 盘旋上升  
Feeling: falling, dream  
Use: Spiral in, out or down around the subject.

> 螺旋式下降环绕，边旋转边下降 (aigc12 螺旋下降镜头 ★3)

Tested: Eigen H3 feixing F02B 盘旋上升: no spiral; flew straight at the pagoda (L050)  
Tested: R35 (Dec 21): spirals down a vortex in the sea, orange coils circling, 20 to 24 s; again through the clouds 24 to 27 s  
Sources: c100, aigc12, lyq1221

### 飞跃俯冲镜 Dive and pull up
`dive` · camera · where: prompt  
Also listed as: mj15 #2 飞跃俯冲镜 · mj24 360°俯冲螺旋 · 俯冲 through a cloud hole · liudajian 航拍俯冲 · alasai 俯冲贴脸极速推进  
Feeling: leap, scale of space, thrill  
Use: Dive from high and pull up hard near the ground; spiral dive from the sky to the subject for openings and battlefields.

> camera dives from high, pulls up hard near the ground, speed lines (mj15 #2 飞跃俯冲镜: leaps, scale of space)
> 一头扎进云洞 (Eigen F01 v2)
> 镜头切至远景高角度俯拍并快速Dive-in。女侠双手持剑直指下方，身体与剑保持同一轴线，以极高速度垂直俯冲。画面四周出现白灰径向速度线和适度动态模糊，摄影机随着人物快速压下，人物始终保持在画面中心，不能突然消失或跳位。 (aigczyb 第419集, Seedance 2.5)

Fight phases: 定场, 攻  
Tested: Eigen H3 feixing F01 v2: did the dive; a real close pass by the cliff temple  
Tested: fight ref R8 (Seedance 2.5): the dive done as written inside a 15 s fight  
Sources: mj15, mj24, aigczyb

### FPV穿越机 FPV fly-through
`fpv` · camera · where: prompt  
Also listed as: aigc12 FPV 穿越机镜头 · mj24 FPV穿越机视角  
Feeling: chase, speed, flying through  
Use: First-person high-speed flight weaving past obstacles, through buildings and canyons. Speed comes from near objects passing the lens. See flythrough.md.

> 第一人称高速飞行视角，灵活穿梭障碍 (aigc12 ★4)
> 第一人称无人机穿越飞行 (Eigen F02B structure)
> 高速追踪长镜头: the full flying-sword chase prompt is in fight-prompts.md section 3 (aigczyb 第416集)

Tested: Eigen H3 feixing F02B, F02E, F06B: moved harder; drifted to 3D, ended on a frame-filling landmark, lens spray as bubbles; English no better  
Sources: aigc12, mj24

### 贴地滑行 Ground skim
`ground_skim` · camera · where: prompt  
Also listed as: aigc12 低空掠镜 · c100 #32 贴地前进 · mj24 贴地滑行 · alasai 贴地极速跟拍 · alasai 低角度贴地跟拍 · liudajian 低机位跟拍 (只拍脚步)  
Feeling: speed, a powerful arrival, battle  
Use: Camera skims the ground forward at speed. Flythrough candidate.

> 贴近地面高速平移，地面景物快速后退 (aigc12 低空掠镜 ★4)

Camera anchor: hero  
Fight phases: 攻  
Sources: aigc12, c100, mj24

### 一镜到底 Long take
`long_take` · camera · where: both  
Also listed as: aigc12 一镜到底长镜头 · dir8 Cuarón immersive long take · dir8 Scorsese journey long take  
Feeling: immersion, continuous time, a journey  
Use: Continuous movement with no cut. Split into segments: end frame of N = start frame of N+1, cut on the move. Cuarón circling people: high drift risk, later. Scorsese journey (back door, kitchen, stage) suits a bride entering a higher household once chaining is reliable.

> 单镜头连续拍摄无剪辑，全程连续运动 (aigc12 ★5)

Fight phases: 定场, 攻  
Tested: fight refs R2, R3, R5 (gameplay, not AI): a whole fight in one wide take, small figures in a huge landscape. For AI keep fight takes to 3 to 5 s; 长风谣 S04's 15 s fight take broke (Nov 28)  
Tested: Review packet (other agent, Grace ticked; `sources/20261209_review-packet-wuxia-and-guofeng-mood.md`): A3: a 10 s one-take world tour (aerial descent into a sideways track); A6 救郭芙 (1,068 likes): a whole rescue beat in one 9.5 s take (her blade close with the rider far off, his leap and flip, the arms-wide landing, the army appearing behind); B1: one flowing 15 s move. Grace picked all three (Dec 8, 9): openings, wuxia rescue or entrance beats, romance pairing clips, short hooks, guofeng mood loops  
Tested: Grace's favourites (Dec 10, her picks): lansenai wuxia cyberpunk (IG, AI, `sources/20261210_lansenai-wuxia-cyberpunk-onetake.mp4`): one 42 s take chasing a hooded swordsman from tiled roofs into a neon city, over cars, under a hologram, along a moving train roof, up glass towers to a dusk rooftop; Grace picked the long one-take chase as a move, for fights in a story, standalone showcases and an ancient-meets-modern world  
Sources: aigc12, dir8, fightrefs, pkt1209

### 碰撞点锁焦 Contact-point lock
`collision_lock` · camera · where: both  
Also listed as: alasai 碰撞点极速推镜+小半环绕锁焦 · alasai 碰撞点微距锁焦 · alasai 交缠点锁焦 · alasai 特写锁焦定格 · alasai 小半环绕锁焦  
Feeling: impact, a clash of wills  
Use: The camera rushes to the point where the blades meet and locks there, often with a small half orbit, or a macro hold on the last heavy blow. The contact itself is hidden by sparks or a burst.  
Needs: a clear contact point; each fighter on their own side so the contact sits mid-frame (action-principles rule 4)

> 3s-3.5s，碰撞点极速推镜+小半环绕锁焦，双剑交缠角力，红色烟雾与蓝色光焰粒子飞溅…… (alasai, Seedance 2.5)
> 6.5s-7s，碰撞点微距锁焦运镜，最后一记重击，银剑与玄铁剑全力碰撞…… (alasai)

Camera anchor: contact_point  
Fight phases: 挡, 击中  
Repairs: contact_break  
Tested: fight ref R10 (Seedance 2.5): used on both blade locks and the final blow  
Tested: Grace's favourites (Dec 10, her picks): lansenai lightning vs fire (IG, AI, 13K likes, 3,248 shares; `sources/fight-refs/20261210_lansenai-lightning-fire-duel.mp4`, R31): blade and fire locked between the two faces in a two-shot close-up, 19 to 21 s; Grace picked it (Dec 10)  
Sources: alasai

### 双体中心等距同步跟移 Pair-centre tracking
`pair_center_track` · camera · where: prompt  
Also listed as: alasai 双体中心锁焦 · two-shot centred tracking  
Feeling: a duel on the move, both sides equal  
Use: The camera holds the midpoint between two fighters at a fixed distance and moves with them as they charge or slide together, so both stay readable at the same size.

> 6s-6.5s，双体中心等距同步跟移运镜，两人沿屋脊相向爆发冲刺，将瓦片踏得成排碎裂掀飞…… (alasai)
> 双体中心等距同步跟移→贴身平行极速横移｜黑衣男拔剑上撩，两剑腾空互格后擦身交错 (alasai 骑马篇)

Camera anchor: pair_center  
Fight phases: 攻, 挡  
Tested: fight refs R10, R12: the main move for two-person runs and exchanges  
Sources: alasai

### 贴身平行极速横移 Close parallel rush
`body_parallel_truck` · camera · where: prompt  
Also listed as: alasai 贴身极速横移 · alasai 贴地侧移跟拍  
Feeling: speed, a glancing pass  
Use: The camera runs right beside the fighter at the same speed, close, so blows and dodges pass the lens; foreground (bamboo, posts) whips by.

> 2.5s-3s，贴身平行极速横移运镜，红衣少年旋身挥剑格挡，银剑与玄铁剑首次碰撞迸发密集火星…… (alasai)
> 女侠在竹林小路上全速向右奔跑，镜头在她侧面同样快地横移，前景竹竿飞速掠过，不断挡住画面。 (liudajian 横移跟拍)

Camera anchor: hero  
Fight phases: 攻, 挡  
Tested: fight refs R10, R12, R15  
Tested: R35 Mewtwo vs. Rayquaza (Dec 21): the camera tracks along the dragon's scales while Mewtwo runs on its back, 47 to 50 s, about 3 s, no cut. Grace picked ride-along tracking for all fights  
Sources: alasai, liudajian, lyq1221

### 攻击轨迹跟拍 Weapon-path follow
`attack_path_follow` · camera · where: prompt  
Also listed as: alasai 攻击轨迹全程跟拍 · alasai 垂直攻击轨迹跟拍 · alasai 坠落轨迹跟拍 · liudajian 跟摇 · follow the projectile  
Feeling: threat arriving, one unbroken action  
Use: The camera follows the blade, the thrown dart or the falling body along its path, so attack and parry land in one take.

> 4.5s-5s，攻击轨迹全程跟拍运镜，白发少年向后飞跃落于飞檐翘角之上…… (alasai)
> 飞镖从左边竹林飞出，镜头原地转动，跟着飞镖飞到女侠面前，她拔剑一挡。 (liudajian 跟摇)

Camera anchor: weapon_path  
Fight phases: 攻  
Tested: 半盏月 《我有一剑》 ep 5 (R26): the camera rides the fire arrow from the bow into the army, and later across outer space; Grace (Dec 6) likes riding the arrow  
Tested: fight refs R10, R15  
Tested: 孙悟空 cinematic (R28): the thrown staff followed across cuts, 86.2 to 95.0 s  
Sources: alasai, liudajian, wukong1207

### 主角动量跟随 Momentum follow (ACT view)
`momentum_follow` · camera · where: prompt  
Also listed as: ACT视角 · 动作游戏视角 · 跟随主角动量运镜 · action game camera  
Feeling: being in the fight, drive  
Use: The camera sits behind the hero's shoulder and moves with their momentum: pushes with a lunge, slides with a dodge, orbits with a spin, rises with a leap and dives with the landing. Hits get a short stop and slight shake. One keyword if nothing else: ACT视角.

> 镜头始终紧贴主角侧后方，以主角的身体动量作为镜头锚点，镜头不是固定观察，而是像动作游戏ACT视角一样跟随主角的冲刺、闪避、转身、挥剑、跃起和落地连续移动…… (ciweixingqiu, full in fight-prompts.md 8)

Camera anchor: hero  
Fight phases: 起势, 攻  
Tested: fight ref R16 (Seedance 2.0)  
Tested: R35 (Dec 21): the camera follows Mewtwo's fall into the dark sea, 7 to 12 s, one move. Grace picked ride-along tracking  
Sources: ciweixingqiu, lyq1221

### 受力反馈跟随 Follow the one hit
`reaction_follow` · camera · where: prompt  
Also listed as: 跟随敌人受力反馈运镜 · follow the receiver  
Feeling: weight, consequence  
Use: At the hit the camera leaves the attacker and follows the one hit: lean back, shoulder knocked open, stagger or flight, the crash into a wall or pillar with dust and a short shake. Impact comes from the receiver (action-principles rule 2).

> 镜头以被击中的敌人为主要锚点，不要一直拍出招的人，而是重点跟随敌人被命中后的受力轨迹…… (ciweixingqiu, full in fight-prompts.md 8)

Camera anchor: receiver  
Fight phases: 击中  
Tested: fight ref R16  
Sources: ciweixingqiu

### 穿透透视镜 Through a surface (impossible move)
`through_surface` · camera · where: prompt  
Also listed as: dir8 Fincher impossible move · mj15 #12 穿透透视镜  
Feeling: reveal, a secret, a hidden world  
Use: Through a keyhole or a letter to land on the secret; through a surface into the inner structure. Chain 2 to 3 segments.

> camera passes through a surface into the inner structure (mj15 #12: reveals of mechanisms or hidden worlds)

Sources: dir8, mj15

### 后备箱镜头 Trunk shot (Tarantino)
`trunk_shot` · camera · where: prompt  
Also listed as: dir8 Tarantino trunk shot  
Feeling: a hook, menace  
Use: Camera inside a container looking up (inside the cauldron, faces over the rim). Keeps restraints out of frame.  
Sources: dir8

### 对称低机位跟拍 Low symmetrical tracking (Kubrick)
`symmetric_track` · camera · where: prompt  
Also listed as: dir8 Kubrick low symmetrical tracking  
Feeling: order, dread  
Use: Low, strict one-point perspective down a corridor. Vertical suits palace corridors; once per video at most.  
Sources: dir8

### 打斗穿梭镜 Fight weave
`fight_weave` · camera · where: prompt  
Also listed as: mj15 #3 打斗穿梭镜  
Feeling: a fight  
Use: Camera weaves between two fighters.

> camera weaves between two fighters, cutting wide to close detail, impact shake (mj15 #3: fights)

Camera anchor: pair_center  
Fight phases: 攻, 挡  
Sources: mj15

### 呼吸推拉镜 Breathing push
`breathing_push` · camera · where: both  
Also listed as: mj15 #15 呼吸推拉镜 · mj24 呼吸运镜  
Feeling: tenderness, inner struggle, quiet monologue  
Use: Slight drift in and out like breathing; dialogue, monologue. In the edit a slow zoom on a quiet shot gives a gentler version.  
Needs: a quiet shot with something to look at

> push in 1 s, hold 0.3 s, pull back 1 s, in time with the character's breath (mj15 #15: inner struggle, quiet monologue)

Edit: montage `zoom: [1.0, 1.05]` on a quiet shot  
Fight phases: 起势, 亮相  
Formats: mv yes, drama yes, vlog yes  
Styles: xianxia tried  
Tested: jiuweihu4 lotus path: slow push (edit)  
Tested: Grace, Nov 30: jiuweihu3 lab remake (v4) is better than the posted version; used here  
Tested: AGAINST, baojun desert duel v1 and v2 (Dec 4): a 1.08 slow push on her flat close-ups in a fight read dull and slow (Grace). Not for fights or for a face the model played flat (editing.md 1b, L084)  
Sources: mj15, mj24

### 多镜组合序列 Three-shot opening
`multi_shot_sequence` · camera · where: prompt  
Also listed as: mj15 #14 多镜组合序列  
Feeling: a big opening  
Use: Three shots, each with its own move, for an opening.

> shot 1 slow push (mood) → shot 2 fast truck (setting) → shot 3 rotating pull-out (reveal) (mj15 #14: big openings)

Sources: mj15

### 侧移窥视 Watched from the side
`side_peek` · camera · where: prompt  
Also listed as: vocab 侧移窥视  
Feeling: being watched, danger near  
Use: A slow side move from behind cover, as if someone is watching.  
Sources: vocab

### 急停 Abrupt stop, then silence
`abrupt_stop` · camera · where: both  
Also listed as: ll3 an abrupt camera stop  
Feeling: tension before a line  
Use: The camera stops abruptly, then silence, then the line.

> Camera moves backward at his walking speed, then stops abruptly when he stops. (prompt order example)

Sources: ll3

### 揭纱 Reveal through a veil
`veil_reveal` · camera · where: prompt  
Also listed as: veil lift reveal · 红盖头揭开  
Feeling: a face revealed, held breath  
Use: The camera pushes in while a veil or sheer fabric in front of the face lifts or thins away, so the face arrives through the fabric.  
Tested: 《烨焖长月》 ep 1: the bride's red veil lifts as the camera pushes in on her tearful face (7 s); Grace (Dec 6) likes its camera and effects  
Sources: yunjian

## Angle, focus and framing

### 低角度仰拍 Low angle
`low_angle` · shot · where: prompt  
Also listed as: mj24 低角度仰拍 · vocab 低角度 · vocab 低角压强 · weiya 仰拍  
Feeling: power, threat, a strong entrance  
Use: From the ground up; a villain entrance, authority.  
Fight phases: 亮相  
Tested: 《烨焖长月》 ep 1 (Grace likes its camera and effects, Dec 6): ground-level shots carry the story: white paper money blowing across red 囍 cut-outs on the snow (4 to 5.5 s), hooves in deep snow (25.5 s), her red hem and embroidered shoes running (33.5 s)  
Tested: shiyanpei 功夫 drill (live action, Dec 8): a very wide lens on the floor so kicks and leaps tower over the camera; Grace picked it as a move seats can propose for fights  
Sources: yunjian, mj24, vocab, weiya, shiyanpei1208

### 压迫俯拍 High angle
`high_angle` · shot · where: prompt  
Also listed as: mj24 压迫俯拍 · vocab 高角度 · vocab 俯拍孤立  
Feeling: powerless, trapped, helplessness, smallness  
Use: Looking down on someone.  
Sources: mj24, vocab

### 虚实焦切换 Rack focus
`rack_focus` · shot · where: prompt  
Also listed as: mj24 虚实焦切换 · vocab 拉焦转移  
Feeling: reveal, a clue, a reversal  
Use: Focus pulls from foreground to background to reveal a key thing. In dialogue, hold focus on the clue with the speaker's face a soft blur behind it.

> 把焦点落到系绳纸包上，后方人脸只留一团暖色 (长安有妖 028 纸包与焦外人脸)

Formats: drama yes  
Tested: 长安有妖 (ref, not Grace's): the fake medicine shown as a parcel in focus during the interrogation (dialogue-scenes.md rule 4)  
Tested: Review packet (other agent, Grace ticked; `sources/20261209_review-packet-wuxia-and-guofeng-mood.md`): A7 寻找大哥哥 (Douyin, 1.9万 likes, 3,901 saves, the most saved in the batch): two focus pulls tell the story, swords sharp then her face (23.5 to 24.5 s), fingers on the broken blade then her wet eyes (29.7 to 30.3 s); Grace picked both moments and the move (Dec 8) for wuxia epilogues and standalone emotional shorts  
Sources: mj24, vocab, changanyouyao, pkt1209

### 框架式构图 Frame within a frame
`frame_in_frame` · shot · where: prompt  
Also listed as: ll3 frame inside the frame · xiaotudou 框架式 · 隔着窗格看进去  
Feeling: point of view, watching  
Use: Open through parted bed curtains, a doorway or a lattice so the first image is a point of view.

> 隔着窗格看进去 (Eigen lenggong L18 v2)

Tested: 《烨焖长月》 ep 1 (Grace likes its camera and effects, Dec 6): her point of view through the carriage window curtains to the coffin (10 to 11 s)  
Tested: Eigen H3 lenggong L18 v2: lattice framed all four sides, snow in front; held still at the end  
Tested: 悍妻进门 (TinyCinema): the transmigrated heroine watches her new family through a gap in the door (11, 23.5, 51.5 s): she is still an outsider. Grace (Dec 7) likes camera that carries the plot  
Tested: prisoner first sight (PineDrama AI ad): his point of view at her through wooden bars, 4.9 to 7.5 s; Grace (Dec 8) picked it  
Sources: yunjian, ll3, xiaotudou, duanju1207

### 前景遮挡 Foreground drift
`foreground_drift` · shot · where: prompt  
Also listed as: ll3 something drifts through the foreground · vocab 前景遮挡 · liudajian 前景穿越 · 前景框景 (blurred flowers framing a wide) · 道具前景 (prop close, deep background)  
Feeling: depth, layering, a threat kept on screen  
Use: Steam, smoke or petals drift through the foreground while the camera holds still: depth for free. Also the start of an occlusion transition.  
Fight phases: 定场, 起势  
Tested: Review packet (other agent, Grace ticked; `sources/20261209_review-packet-wuxia-and-guofeng-mood.md`): Picked five times (Dec 8, 9), held still or drifting: a blurred candle in the foreground (A4), her blade close with the rider far behind (A6 0 to 1.9 s), blurred red flowers framing a wide (A7), blurred blossom in the foreground (B3 16.1 to 18.4 s), the girl behind cracked glass (A5). Uses Grace ticked: character MVs, rescue beats, emotional shorts, lyric videos  
Sources: ll3, vocab, pkt1209

### 长焦压缩 Long-lens compression
`lens_compression` · shot · where: prompt  
Also listed as: vocab 长焦压缩 · vocab 变焦压缩  
Feeling: crowding, distance collapsing  
Use: A long lens flattens depth so layers stack up.  
Sources: vocab

### 定格凝视 Look into the lens
`look_into_lens` · shot · where: prompt  
Also listed as: vocab 定格凝视 · vocab 特写定格  
Feeling: silent grief, a held moment  
Use: The character looks into the lens and holds; or hold on a key prop or the lead in close-up. A seat may propose it on purpose for a villain or a power awakening, marked as a choice (Grace, Dec 8); everywhere else nobody looks at the camera (L079).  
Tested: live-action 仙侠 fan edit (veilofshadows): he stares into the lens at 1.6, 12.3 and 28 s; Grace (Dec 8): allow it on purpose  
Sources: vocab, veil1208

### 明暗转换 Light change as story
`light_change` · shot · where: prompt  
Also listed as: ll3 light change as story  
Feeling: a turn, a secret  
Use: Push from a bright corridor into a dark room (见不得光), or the reverse.  
Tested: 武则天 30 s edit: one hard change of light at the turn splits the film into two acts (11.13 s). 孙悟空 cinematic: his eyes relight at 85.3 s  
Sources: ll3, zetian1207

### 凌空定格群击 Hero hang (held in the air while opponents strike in turn)
`hero_hang` · shot · where: both  
Also listed as: mid-air hold · 凌空受击  
Feeling: endurance, the moment before the turn  
Use: Hold the hero nearly still in the air for about 3 s, in slow motion, while several opponents strike in turn, one colour of burst each. It is a consequence beat, not a contact: the strikes land at speed, the hero's body is what is slowed. 仙侠 / 武侠 music videos and story fights.  
Needs: entered by a hard cut from a fast wide; a clear silhouette of the hero  
Fight phases: 击中  
Tested: 孙悟空 cinematic (R28): 107.42 to 110.43 s. Untested on Seedance  
Sources: wukong1207

### 天降入场 Drop-in entrance (the second character arrives from the sky into the first's frame)
`drop_in_entrance` · shot · where: prompt  
Also listed as: sky drop entrance · 从天而降  
Feeling: a meeting, tension, the dynamic between two people  
Use: After one character has been fully introduced, the other arrives from far and high: a wide from below with a tiny figure crossing the sky, then a cut to him landing close, crouched above her, while she looks up. The height between them states the dynamic. Option for a character entrance or a first meeting.  
Needs: two shots: the wide from below (the leap) and the landing two-shot from her level; eyelines written  
Tested: Boss Drama (PineDrama AI 短剧 ad): 19.9 to 23 s; Grace (Dec 8) likes the entrance and the dynamic. Untested in our films  
Sources: bossdrama1208

### 额印燃起 The forehead mark ignites (a power wakes on the face)
`mark_ignites` · shot · where: prompt  
Also listed as: 眉心印亮起 · 花钿发光 · awakening mark · 熔纹上臂 (molten veins glow up the arm)  
Feeling: a power waking, menace, a true form  
Use: Macro on the face: the mark or ornament on the forehead lights up as the power wakes, then settles to a small glow while the expression changes (a smile, a hardening). Any power awakening, hero or villain (Grace, Dec 8).  
Needs: macro or close-up, face lit from the front or side; write how the light grows and settles and what the face does  
Tested: live-action 仙侠 fan edit (veilofshadows): 6.5 to 10.5 s, a gold mark flares behind the staff and fades as he smiles; Grace (Dec 8) picked it. Untested on Seedance  
Tested: Grace's favourites (Dec 10, her picks): 《Blossom in Darkness》 (Youku, live action, 22.9K likes; `sources/narrative-refs/20261210_youku-blossomindarkness-sacrifice.mp4`): molten veins glow up his forearm as the power wakes, then an extreme close-up of his eyes (1 to 4 s); Grace picked it (Dec 10), so the mark can be on the arm, not only the face  
Sources: veil1208

### 双手掩面揭面 Hands cross over the face and pull away to reveal it
`hands_reveal_face` · shot · where: prompt  
Also listed as: hand reveal · 掩面一抹  
Feeling: a power waking, a mask coming off, a true face  
Use: Both hands cross over the face, then pull apart (a thread of light can follow the fingers) and the face is revealed changed; end on a held hand pose. Any power awakening (Grace, Dec 8).  
Needs: front close-up; write each hand's path and where the eyes look at the end  
Tested: live-action 仙侠 fan edit (veilofshadows): 20.5 to 25 s, hands cross, pull away with light, then an X pose; Grace (Dec 8) picked it. Untested on Seedance  
Sources: veil1208

### 身后擦肩 The other passes behind (the hero hasn't seen yet)
`pass_behind` · shot · where: prompt  
Also listed as: 擦肩而过 · 转身过人 · unseen pass  
Feeling: anticipation, fate, a first sight about to happen  
Use: The hero holds still in the foreground, eyes closed or turned away; the other person crosses behind in the background, in focus enough to read. The viewer sees her before he does. Next shot: his eyes open, then he turns. Any first sight, 仙侠 too (Grace, Dec 8).  
Needs: foreground hero still, background path clear; both in one shot  
Tested: CEO temple (AI 短剧, 83.9K likes): 4.0 to 6.8 s, a schoolgirl with incense passes behind his praying hands; Grace (Dec 8) picked it. Untested in our films  
Sources: ceotemple1208

### 慢拔刀特写 Slow draw insert (hands drawing the blade, held between bursts)
`slow_draw_insert` · shot · where: both  
Also listed as: 拔刀特写 · 出鞘特写 · draw close-up  
Feeling: resolve, the calm before the strike  
Use: A close hold, about 1.5 s, on the hands slowly drawing the blade out of the scabbard (the grip, the veins, the blade sliding out), placed between bursts of fast weapon work. The stillness makes the bursts around it feel faster.  
Needs: a close shot of hands and hilt, the scabbard visible; the draw written as slow and the rest of the clip at speed  
Fight phases: 起势  
Tested: shiyanpei 功夫 drill (live action): 17.5 to 19 s between spinning-blade bursts; Grace (Dec 8) picked it. Untested on Seedance  
Tested: Grace's favourite (Dec 11, her picks): 雪中悍刀行 move sampler (R33): the sword drawn from its scabbard in close-up, at the open and again at the loop point; Grace picked it (Dec 11)  
Sources: shiyanpei1208

### 大小对比镜 Scale contrast (a giant in the foreground, the hero tiny)
`scale_contrast` · shot · where: prompt  
Also listed as: giant vs tiny · 以小见大  
Feeling: scale, threat, awe  
Use: Put the giant's jaw, eye or body huge in the foreground and the hero small in the same frame, or go top-down with the hero a speck against a vortex or a coil. Tells the viewer the odds without a word. Use at the threat and again after the turn, when the hero is the one filling the frame.  
Camera anchor: hero  
Fight phases: 定场, 起势, 亮相  
Tested: R35 Mewtwo vs. Rayquaza (Dec 21): the roaring jaw with tiny Mewtwo in front (2.0 s); top-down vortex with Mewtwo a speck (20 to 23, 45 s); the Earth's curve at the end. Grace picked it for all fights  
Sources: lyq1221

### 升入画面 Rise-into-frame reveal (an empty frame, then the giant rises from below its edge)
`rise_into_frame` · shot · where: prompt  
Also listed as: empty sky reveal  
Feeling: dread, awe, a turn of power  
Use: Hold an empty sky or horizon for a beat (about 0.5 s), then let the creature or the hero rise into frame from below the bottom edge, filling it. The empty beat makes the entrance. Good after a fall or a blast, when the viewer thinks the fight is over.  
Fight phases: 起势, 亮相  
Tested: R35 (Dec 21): empty sky at 54 s, the dragon rises from below the frame 54.5 to 57 s. Grace picked it for all fights  
Sources: lyq1221

## Effects

### 时间凝滞镜 Impact freeze
`time_freeze` · effect · where: both  
Also listed as: mj15 #6 时间凝滞镜 · mj24 子弹时间 · 剑刃相触零点冻结 (xiaogui)  
Feeling: impact, awe, a held breath  
Use: Everything freezes, then a slow restart; the killing blow, the highlight of a fight. Bullet time adds a 360° orbit on the frozen moment. In the edit: hold the peak frame.  
Needs: a peak frame (strike, wings, a look)

> full freeze for 2 s, every element sharp, then slow restart (mj15 #6: killing blow)

Edit: ffmpeg-skill `freeze.py`, or a montage piece holding one frame  
Fight phases: 击中, 亮相  
Formats: mv yes, drama yes  
Styles: xianxia tried  
Repairs: contact_break, drift  
Tested: baojun desert duel v3 (Dec 4): signature; edit freeze on the frame where her eyes widen, clip sound out, released by a hard cut into the chest block with the one hit-stop (editing.md 1b); Grace verdict pending  
Tested: planned for jiuweihu4 v9, before the wings open (edit-plan.md)  
Tested: Grace, Nov 30: liked jiuweihu4 v13 (lab remake), where this was used  
Tested: fight ref R17 (Hailuo): freeze at the zero point where blades touch, the camera travels along both blades to the two faces, then time restarts with a blast; the sound drops during each freeze  
Note: The mj24 post that lists 子弹时间 has a 武侠 look.  
Sources: mj15, mj24

### 收刀后延迟崩塌 The late cut (delayed collapse)
`delayed_collapse` · effect · where: prompt  
Also listed as: 入鞘后短暂死寂 · 延迟坍塌 · 斩后一拍才断 · 居合后一片叶子断成两半  
Feeling: mastery, awe, finality  
Use: The decisive stroke shows nothing at first. The winner stops, sheathes or stands back to back, a beat of dead silence, then the result arrives: the opponent falls, the building behind splits along the same line and collapses in a delayed chain, or a single leaf falls in two. Hold the winner still in the foreground while the world breaks behind.  
Needs: a still beat before the payoff, and something in the set that can break along a line

> 右手平稳收剑入鞘……入鞘后短暂死寂。一道巨大蓝黑水墨剑罡斜贯背景……身后大殿沿同一斜向整齐断裂——木柱、青石、屋顶、铜钟同时延迟坍塌。镜头极慢后拉 (yitao)
> 风与枫叶骤停，声音全静只余流水……同时居合拔刀，两道刀光交叉成贯穿桥面的X形，一片枫叶在交叉点被整齐切成两半 (jishiyanyu)

Fight phases: 击中, 收势  
Formats: drama yes, mv yes  
Styles: xianxia untested, wuxia untested  
Tested: fight refs R21, R22 (refs, not Grace's)  
Sources: yitao, jishiyanyu

### 空间折叠镜 Space fold
`space_fold` · effect · where: prompt  
Also listed as: mj15 #10 空间折叠镜  
Feeling: dream, a portal  
Use: Space folds like paper to reveal another dimension.

> push in, space folds like paper to reveal another dimension, light bends (mj15 #10: dreams, portals)

Sources: mj15

### 分身残像镜 Afterimages
`afterimages` · effect · where: both  
Also listed as: mj15 #11 分身残像镜  
Feeling: speed  
Use: Trailing ghosts of a fast move. In the edit, a frame blend (tmix) gives a similar trail.

> 3 to 4 afterimages, each 30% more transparent, trailing 0.2 s behind (mj15 #11: speed)

Edit: montage `step_print` with `smear`, or ffmpeg tmix  
Sources: mj15

### 冲击特效爆点 Impact burst
`impact_burst` · effect · where: both  
Also listed as: [CLASH-FX] (changfengyao) · hit spark · 打击特效  
Feeling: impact, power, 震撼  
Use: A burst inside the picture on the hit itself: sparks, a light arc, fire, a shatter, snow or water thrown out. It marks the hit and hides blade or body contact. Not a transition: it lives in the shot, unlike white_flash between shots.  
Needs: a hit inside the clip. Write it into the prompt as a physical thing (sparks off the blades, a ring of snow), or add it in the edit as an overlay on the impact frame

> 敌人被击中后出现冰蓝延迟发光斩击线和暗影破碎效果 (aigczyb 第420集)
> 一场放射状白色水墨能量冲击波从剑锋前方爆发，夹杂灰色水墨碎屑、暖金火星和透明空间波纹，向四周快速撕裂扩张，但人物轮廓必须清晰保留 (aigczyb 第419集)

Fight phases: 击中  
Tested: fight refs R18 and the luckynearon reconstruction (Dec 1 2026): energy bursts on contact read as 震撼 but also as CG; prefer physical sparks and debris for realism  
Tested: fight ref R1 (game trailer): a burst on nearly every hit, about one every 0.45 s at the peak  
Tested: fight refs R2 and R5 (gameplay): one or two big bursts per clip  
Tested: fight ref R4 (live action): fire and light overlays added in the edit  
Sources: fightrefs

### 刀气外放 Sword-qi wave (light thrown off the blade)
`sword_qi_wave` · effect · where: prompt  
Also listed as: 剑气 · 月牙气 · 月牙枪气 · 刀气 · slash wave · crescent wave · 剑弧  
Feeling: speed, direction, power  
Use: A crescent or streak of light leaves the blade and travels along the swing, then breaks into sparks where it lands. Use it on attacks: it shows who strikes and which way the force goes, which keeps a fast exchange readable. Give each fighter a different shape and colour (her long sweeping crescents, his short straight ink stabs). Pair with impact_burst on the clash; keep ring waves (shock_ring) for one or two big moments. Write it clinging to the blade as it leaves (action-principles rule 10) and say where it ends.  
Needs: a swing with a clear direction; the fighter's energy colour from the project palette

> 一道巨大的猩红月牙枪气从左向右划出完整弧线，红色碎屑沿弧线飞散 (fight-prompts.md 11)
> 五米蓝黑剑弧与粉焰对撞 (yitao, fight-prompts.md 12)
> 多道青白色月牙剑气依次释放并带清晰拖尾 (aigczyb, fight-prompts.md 1)

Fight phases: 攻  
Formats: drama yes, mv yes  
Tested: baojun G02 (Dec 4, Seedance 2.5, 20 s): written as A with B on every clash and C twice; her crescents and his short ink stabs both came out and read differently  
Tested: fight refs R7, R8, R18, R21 (seen, frames in sources/fight-refs/); not tested by us on its own. First planned use: the 露娜 and 李白 desert duel prompt (Dec 4), with impact_burst on every clash and shock_ring twice  
Sources: hulijing, aigczyb, yitao

### 环身法相 Power ring around the body
`power_ring` · effect · where: prompt  
Also listed as: 火龙环绕 · 火环隧道 · fire ring tunnel · dragon coil ring  
Feeling: power, a peak, a shield  
Use: An element or a creature coils into a ring around the subject and holds there: a fire dragon circling a purple vortex, a ring of fire wrapped round a fighter like a tunnel. It wraps; shock_ring spreads outward. Use at the peak of a power or once per duel.  
Needs: the ring's material and colour, where it starts and how it closes, what the face does inside it; the set answers (L074)  
Fight phases: 起势, 亮相  
Tested: Grace's favourites (Dec 10, her picks): two queens duel (lansenai, IG, AI; `sources/fight-refs/20261210_lansenai-two-queens-duel.mp4`, R32): a fire dragon coils into a ring round the purple vortex, 16 to 17 s; lightning vs fire (R31): a ring of fire wraps round him like a tunnel, 21 to 26 s. Grace picked it as a move (Dec 10). Untested by us  
Sources: lansenai1210

### 环形光波 Ring or wall of light (shock ring)
`shock_ring` · effect · where: prompt  
Also listed as: 环形冲击波 · 光墙 · 竖直光墙 · 环形扩散 · shockwave ring  
Feeling: scale, a turning point, 震撼  
Use: A ring or vertical wall of light spreads out from the fighter or the hit and the world answers it (sand, banners, water, tiles). A big-moment effect: use it once or twice in a film, where the fight changes scale or turns. On every hit it reads as CG and stops meaning anything.  
Needs: something in the set for the ring to push (sand, banners, water, debris)

> 蓝黑水浪沿湿瓦圆环扩散 (yitao, fight-prompts.md 12)
> 双色剑气撞成竖直光墙崩裂蛛网飞白、枫叶环形震飞 (fight-prompts.md 13)
> 冲击波360°环形扩散，所过之处[地面]被掀翻 (xiaolu template, fight-prompts.md 14)

Fight phases: 击中, 亮相  
Formats: drama yes, mv yes  
Tested: baojun G02 (Dec 4): the prompt limited rings to two named time spans and the model kept to it (ring at 4.6 s, lotus array at 16.8 s, none elsewhere)  
Tested: fight refs R7, R8, R18, R21, R22 (seen); not tested by us. Grace (Dec 4): 'A plus B with C twice' for the desert duel  
Tested: Grace's favourites (Dec 10, her picks): lansenai wuxia cyberpunk: a ring of dust bursts out every time he lands (0 to 42 s, about eight times); Grace picked it (Dec 10)  
Sources: hulijing, aigczyb, yitao

## Transitions

### 甩镜 Whip
`whip` · transition · where: both · risk: high  
Also listed as: s16 #9 甩镜 · c100 #12 快速甩摇 · c100 #13 快速甩俯仰 · aigc12 甩镜闪切 · mj24 甩镜急摇  
Feeling: energy, a change of place or person  
Use: Fast blur transition; switch people or place. Use as a join.  
Needs: motion across frame, or a cut between places

> 快速甩动产生运动模糊，用于转场 (aigc12 甩镜闪切 ★3)

Edit: montage `whip_in`, `whip_out`  
Fight phases: 攻  
Formats: mv yes, drama yes, vlog yes  
Styles: xianxia tried  
Repairs: join_mismatch, scene_geometry  
Tested: jiuweihu4 v4 to v8: whip out of the dusk climb into the cliff (edit)  
Tested: Review packet (other agent, Grace ticked; `sources/20261209_review-packet-wuxia-and-guofeng-mood.md`): A4: a whip through white cloth (3.3 to 4.0 s); B4 cultivator and the cosmos (5,117 likes, 1,041 saves): whip blurs at 12.4, 22.4 and 47.5 s. Grace picked both (Dec 8, 9)  
Sources: s16, c100, aigc12, mj24, pkt1209

### 记忆闪回镜 Memory dissolve
`memory_dissolve` · transition · where: both  
Also listed as: mj15 #13 记忆闪回镜 · mj24 回忆叠化  
Feeling: memory, dream, flashback  
Use: Edges yellow and blur, another time fades in; or a soft overlap of two shots.

> edges yellow and blur, another time fades in, overlap 3 s, then full switch like a ripple (mj15 #13: flashback)

Edit: crossfade (`fade` in edit.yaml)  
Repairs: join_mismatch  
Tested: 许雾青 (椰小鱼): past-life memories superimposed over the present for seconds at a time, under a song with vocals; Grace (Dec 6) likes the memory overlays  
Sources: yexiaoyu, mj15, mj24

### 闪白 White flash
`white_flash` · transition · where: edit  
Also listed as: fadewhite · flash · glow flash · 负片闪白 (yitao, final hit) · 全屏闪白鱼眼畸变 (jishiyanyu)  
Feeling: a jump in place or time, energy  
Use: Flash through white where the place jumps; quick flashes between hook hits. No style prefers or avoids it (Grace, Dec 8 2026: there is no universal rule, it depends on the video); propose it where it fits and say why.  
Edit: montage `flash_in`, `flash_out`; edit.yaml `fadewhite`  
Styles: xianxia tried  
Repairs: join_mismatch, scene_geometry, story_gap  
Tested: 《烨焖长月》 ep 1 (Grace likes its camera and effects, Dec 6): a white flash (0.2 s) into the flashback, opening on her hand holding his letter (14 s)  
Tested: jiuweihu4 v4 to v8  
Tested: 煎饼果仔 & 夏天妹妹 戏中人 fan cut (龙辰 Cuts): four white flashes (5, 27, 45.5, 60 s), each entering fire or the next stage of the climax, in a fast cut (median shot 1.1 s). Grace (Dec 7) likes the fast cuts with white flashes  
Tested: 孙悟空 cinematic (R28): five whiteouts of 0.3 to 0.55 s carry the contacts at real speed; each is a door between sections and is followed by stillness, about one per 26 s. 武则天 30 s edit: two flashes, both inside the payoff (仙侠 / 武侠 music videos and story fights)  
Tested: Review packet (other agent, Grace ticked; `sources/20261209_review-packet-wuxia-and-guofeng-mood.md`): B4 cultivator and the cosmos: flash frames at 4.8, 16.1 and 48.5 s between shots; Grace picked flash or whip between shots (Dec 9) for 仙侠 power showcases, trailers and titles, standalone posts, breakthrough scenes  
Sources: yunjian, grace, xizhongren, wukong1207, pkt1209

### 遮挡无缝转场 Occlusion transition
`occlusion_cut` · transition · where: both  
Also listed as: mj24 遮挡无缝转场 · jijing occlusion  
Feeling: seamless travel  
Use: A pillar, wall, person, mist or petals fill the frame at the end of one shot and open the next. Written into both shots' prompts, cut in the edit (editing.md section 3).  
Needs: both shots designed with the fill

> 白灰水墨与暖金光斑快速掠过镜头形成极短遮挡转场。画面揭开时，…… (aigczyb 第419集, Seedance 2.5)
> 深蓝色布料与黑色水墨从镜头前高速掠过形成短暂遮挡。低角度仰拍重新揭开人物，…… (aigczyb 第419集)

Fight phases: 攻  
Repairs: join_mismatch, hidden_jump, scene_geometry  
Tested: Dear Enemy (`sources/narrative-refs/20261223_luzhile-*`), 98 to 106 s, seen, not ours; Grace picked it (Dec 23): the camera circles to the back of her head in the courtroom and comes out through a wedding veil, so one turn carries present to past  
Tested: Dec 6 refs, seen (not ours), 7 times in 5 clips: cape whipped into the lens and the black wave filling the frame to black (R24 6.4 s, 10.3 s), dark fur filling the frame (R24 25 s), white hair sweeping over the 法相 wolf (yunwu 10.5 s), red silk across the frame into the 婚书 scroll (kaixin 5.8 s), a red sleeve over the light array (kaixin 24 s), the falling body swallowed by cloud (xiaojuchang 10.5 s)  
Tested: jiuweihu4: the pine sweeping the lens in S05_v1 used as a join  
Tested: fight ref R8 (Seedance 2.5): two occlusions written inside one 15 s generation, both done  
Tested: 孙悟空 cinematic (R28): joins hidden by whatever is already flying: dust, an arm, the staff head, cloud (6.85, 7.8, 34.35, 120.3, 125.0 s)  
Tested: prisoner first sight (PineDrama AI ad): a dark shape crosses the lens 3.0 to 4.0 s; Grace (Dec 8) wants seats able to propose it  
Tested: Review packet (other agent, Grace ticked; `sources/20261209_review-packet-wuxia-and-guofeng-mood.md`): A4 神雕侠侣 MV: a whip through white cloth hides the cut (3.3 to 4.0 s), and a cloth wipe carries her into the fall (about 20.3 s); Grace picked it (Dec 8)  
Sources: leif, yunwu, kaixin, xiaojuchang, mj24, jijing, aigczyb, wukong1207, pkt1209

### 匹配剪辑转场 Match cut
`match_cut` · transition · where: both  
Also listed as: mj24 匹配剪辑转场 · jijing match  
Feeling: continuity across a jump  
Use: Match on shape, colour or motion between the last frame of one shot and the first of the next (editing.md section 3).  
Styles: xianxia tried  
Repairs: join_mismatch  
Tested: jiuweihu4: S05_v2 last frame into the S06 ring  
Tested: Grace, Nov 30: liked jiuweihu4 v13 (lab remake), where this was used  
Tested: 武则天 30 s edit: the same gesture by several versions of the character, 0.15 to 0.4 s each (25.43 to 26.24 s) (仙侠 / 武侠 music videos and story fights)  
Sources: mj24, jijing, zetian1207

### 光效擦除转场 Light wipe
`light_wipe` · transition · where: both  
Also listed as: headlight blowout · mj24 光效擦除转场 · jijing light · diagonal light sweep  
Feeling: a time jump  
Use: A bright light streak or a flare wipes across into the next scene (editing.md section 3).  
Styles: xianxia tried  
Repairs: join_mismatch, story_gap  
Tested: Moonlit Diary 12.4 s: oncoming headlights flare the frame to white, cut on the flare (R25)  
Tested: Grace, Nov 30: liked jiuweihu4 v13 (lab remake), where this was used  
Sources: moonlit, mj24, jijing

### 形变叠化 Shape dissolve (beat-locked)
`shape_dissolve` · transition · where: edit  
Also listed as: rhythm-locked visual metamorphosis · double-exposure dissolve · beat dissolve  
Feeling: flow, memory, travel  
Use: A 1 to 2 beat dissolve where a shape in the outgoing shot sits where a shape sits in the incoming one (her red dress becoming the red of the couple walking), so one image turns into the next. Start on a beat, land the new shot on the next beat or half-beat.  
Needs: a shape or colour at about the same place in both shots  
Edit: montage `xfade_in` on the incoming segment (needs the engine's crossfade join)  
Repairs: join_mismatch, scene_geometry  
Tested: TikTok autocut of jiuweihu4: S02 dance into S03 walk, 1.2 s  
Sources: tiktok

### 漏光转场 Light leak dissolve
`light_leak` · transition · where: edit  
Also listed as: prism flare transition · rainbow light leak  
Feeling: wonder, arrival, a big moment  
Use: Streaks of warm or rainbow light wash over the outgoing shot while it dissolves into the next. TikTok put it on the loudest beat of the song, phoenix into the tree.  
Edit: light wipe plus a short crossfade; or a light-leak overlay  
Repairs: join_mismatch, story_gap  
Tested: TikTok autocut of jiuweihu4: S07 ride into S09 tree  
Sources: tiktok

### 镜像分屏转场 Mirror split
`mirror_split` · transition · where: edit  
Also listed as: mirror transition · kaleidoscope mirror  
Feeling: energy, a jolt  
Use: The frame is mirrored into two copies for a few frames at the join. With people in frame it shows two of each person, which reads as a continuity error (Grace couldn't tell if it was on purpose).  
Edit: ffmpeg hflip and hstack for 0.2 to 0.3 s  
Tested: TikTok autocut of jiuweihu4: S05 cloud sea into S06 phoenix; Grace, Nov 30: confusing  
Sources: tiktok

### 水墨晕染转场 Ink bleed
`ink_bleed` · transition · where: edit  
Also listed as: ink reveal · 墨染转场 · brush stroke transition  
Feeling: mystery, the past, a 古风 opening  
Use: Black or white ink spreads across the frame and the next image appears through it; or a brush stroke wipes the frame. Suits 水墨 and 古风 looks; strong as an opening or a section change.  
Edit: engine (Nov 30): `xfade_type: ink` on the incoming segment with `xfade_in` or `xfade_beats` (2 beats), optional `ink: {color: '0x3a2418', center: [0.5, 0.45]}`. Recipe: maskedmerge of the two shots by an animated mask (radial gradient mixed with the ink texture kb/craft/fx/ink-noise-540x960.png, thresholded by progress in geq), then a dark ink colour along the mask's edge; ffmpeg-effects.md  
Fight phases: 收势  
Styles: xianxia tried  
Repairs: join_mismatch, scene_geometry  
Tested: mv refs 1 and 5 (Nov 30)  
Tested: lab Nov 30: S02 into S03, 1.4 s, ffmpeg 9.0 (sources/20261130_fx_ink_bleed_demo.mp4)  
Tested: Grace, Nov 30: likes it; keep for later; not a signature (still learning)  
Tested: Grace, Nov 30: liked jiuweihu4 v13 (lab remake), where this was used  
Sources: mvrefs

### 黑场 Dip to black
`dip_to_black` · transition · where: edit  
Also listed as: fade through black · fadeblack · black frame  
Feeling: a pause, an ending, a breath before the last image  
Use: A beat of black between two shots, or before the last shot.  
Edit: xfade fadeblack, or a short black segment  
Repairs: join_mismatch, story_gap  
Tested: 《玄霜令》 trailer: 10 dips to black between its movements, each with a dip in loudness (dialogue-scenes rule 19)  
Tested: mv refs 1 and 6  
Tested: Review packet (other agent, Grace ticked; `sources/20261209_review-packet-wuxia-and-guofeng-mood.md`): A1 炮灰 comedy: a fade through black to the payoff; Grace picked it (Dec 8) for 仙侠 / 武侠 comedy  
Sources: hansong, mvrefs, pkt1209

### 风痕擦除 Wind wipe
`wind_wipe` · transition · where: edit  
Also listed as: hlwind · hrwind · vuwind · vdwind · wind transition  
Feeling: wind, 仙气, movement  
Use: The next shot blows in as streaks, like wind. Fits sleeves, mist and wind; pick the direction of the motion in the shot.  
Edit: xfade transition hlwind, hrwind, vuwind or vdwind (ffmpeg 6.1 or newer)  
Styles: xianxia tried  
Repairs: join_mismatch  
Tested: lab Nov 30, ffmpeg 9.0  
Tested: Grace, Nov 30: liked jiuweihu4 v13 (lab remake), where this was used  
Sources: ffmpeg

### 柔边擦除 Soft wipe
`soft_wipe` · transition · where: edit  
Also listed as: smoothleft · smoothright · smoothup · smoothdown · soft-edged wipe  
Feeling: travel, a gentle change of place  
Use: A wipe with a wide soft edge, closer to a light sweep than a slide.  
Edit: xfade transition smoothleft, smoothright, smoothup or smoothdown  
Repairs: join_mismatch, scene_geometry  
Tested: lab Nov 30, ffmpeg 9.0  
Sources: ffmpeg

### 模糊叠化 Blur dissolve
`blur_dissolve` · transition · where: edit  
Also listed as: hblur · dreamy dissolve  
Feeling: dream, memory  
Use: Both shots blur through each other.  
Edit: xfade transition hblur  
Repairs: join_mismatch, identity_change  
Tested: lab Nov 30, ffmpeg 9.0  
Tested: Review packet (other agent, Grace ticked; `sources/20261209_review-packet-wuxia-and-guofeng-mood.md`): A4 神雕侠侣 MV (523 likes): four dissolves in 43 s, each opening a new colour chapter; Grace picked dissolves between chapters (Dec 8) for character MVs, mood reels and flashbacks inside a story  
Sources: ffmpeg, pkt1209

### 褪色转场 Fade through grey
`grey_fade` · transition · where: edit  
Also listed as: fadegrays · monochrome fade  
Feeling: the past, ink, memory  
Use: The colour drains to grey and comes back as the next shot; an ink-painting feel.  
Edit: xfade transition fadegrays  
Tested: lab Nov 30, ffmpeg 9.0  
Sources: ffmpeg

### 圆形展开 Iris open
`iris_open` · transition · where: edit  
Also listed as: circleopen · soft iris  
Feeling: a reveal, a moon or lantern shape  
Use: The next shot opens from the centre in a soft circle; strongest when a round shape (moon, round window, lantern) is at the centre.  
Edit: xfade transition circleopen  
Tested: lab Nov 30, ffmpeg 9.0  
Sources: ffmpeg

### 推入转场 Zoom-in transition
`zoomin_transition` · transition · where: edit  
Also listed as: zoomin · crash zoom transition  
Feeling: energy, a jump forward  
Use: The outgoing shot zooms in hard and the next takes over. Use sparingly; it reads as hype.  
Edit: xfade transition zoomin (ffmpeg 5 or newer)  
Tested: 《烨焖长月》 ep 1 (Grace likes its camera and effects, Dec 6): extreme close-up of her tearful eye, radial zoom blur straight into the aerial palace (20.2 s)  
Tested: lab Nov 30, ffmpeg 9.0  
Sources: yunjian, ffmpeg

### 黑场眨眼 Black blink
`black_blink` · transition · where: edit  
Also listed as: hidden join blink · music-stop blink  
Feeling: a held breath, one unbroken moment  
Use: A 0.1 to 0.3 s black frame with the music cut to silence for the same beat, then the moment continues. Joins two generations of one continuous moment so it still reads as one take.  
Edit: a short black segment; mute the music under it  
Repairs: join_mismatch, hidden_jump  
Tested: 小酒儿 sofa clip 12.4 s, inside a 15 s 'one take'; Grace (Dec 6) likes the natural chemistry and the unbroken take  
Tested: Review packet (other agent, Grace ticked; `sources/20261209_review-packet-wuxia-and-guofeng-mood.md`): A2 哪吒 vs a dragon (豆包, 792 likes): a black flash as a breath between bursts; Grace picked it (Dec 8) for myth or fantasy fights, standalone showcase clips and a climax inside a story  
Sources: xiaojiuer, pkt1209

## Edit moves

### 抽帧 Step print (Wong Kar-wai)
`step_print` · edit · where: edit  
Also listed as: dir8 Wong Kar-wai step-printing  
Feeling: a marked moment, memory, dream  
Use: Dropped frames, streaking, two time speeds, for 0.5 to 1 s inside smooth motion.  
Needs: visible motion in the window  
Edit: montage `step_print: {at, dur, fps: 8, smear: 6}`  
Fight phases: 击中  
Formats: mv yes, drama maybe, vlog maybe  
Styles: xianxia tried  
Repairs: contact_break  
Tested: jiuweihu4 v8: her lotus landing (Grace liked the demo, Nov 29)  
Tested: Grace, Nov 30: liked jiuweihu4 v13 (lab remake), where this was used  
Sources: dir8

### 变速 Speed ramp
`speed_ramp` · edit · where: edit  
Also listed as: mj24 诺兰式时间操控 · speed ramp  
Feeling: energy, emphasis, time play, 震撼  
Use: Change speed inside a shot: fast through the dull part, slow on the moment. Slow, normal and reversed pieces cut together for mystery or many timelines (诺兰式).  
Edit: montage `pieces: [[in, out, speed], ...]`, `reverse`; ffmpeg-skill `speedramp.py`, `reverse.py`  
Fight phases: 击中  
Styles: xianxia tried  
Repairs: dead_stretch, contact_break, drift  
Tested: Dec 1 2026 finishing pass on the step 1 fight remake (finish_pass.py): Grace, 00:26: it looks much better; dull stretches at 1.4 to 1.7x, hits at 1x  
Tested: jiuweihu4 v4 to v8 (every story segment)  
Tested: Grace, Nov 30: jiuweihu3 lab remake (v4) is better than the posted version; used here  
Tested: 孙悟空 cinematic (R28): a ramp inside a shot only twice in 132 s, both when the camera itself crash-pushes to his face (110.4, 116.6 s); every other slow stretch is entered by a hard cut (仙侠 / 武侠 music videos and story fights)  
Sources: mj24, wukong1207

### 冲击推近 Punch zoom
`punch_zoom` · edit · where: edit  
Also listed as: punch  
Feeling: impact, hype, 震撼  
Use: A quick zoom hit that eases off, on a beat or a hit.  
Needs: a hit moment  
Edit: montage `punch: {at, amount, tau}`  
Fight phases: 击中  
Formats: mv yes, vlog yes, drama maybe  
Styles: xianxia tried  
Tested: Dec 1 2026 finishing pass on the step 1 fight remake (finish_pass.py): Grace, 00:26: it looks much better; up to 10% on the hit, back over 8 frames  
Tested: jiuweihu4 v4 to v8: hook hits and the wings  
Tested: Grace, Nov 30: liked jiuweihu4 v13 (lab remake), where this was used  
Tested: Grace, Nov 30: jiuweihu3 lab remake (v4) is better than the posted version; used here  
Sources: grace

### 物件连锁 Object chain (inserts that cause the climax)
`object_chain` · edit · where: both  
Also listed as: cause-and-effect inserts · 因果插入  
Feeling: inevitability, dread, decision  
Use: Show the climax as three to five close inserts of one object, each causing the next: the object in a hand, the hand letting go, the object hitting the floor, what it sets off. Each insert 0.5 to 1.5 s. The audience sees the decision before the result, so the climax feels chosen, not accidental. Plan the object early (seen in the scene before) so the chain pays it off.  
Needs: the object established earlier; inserts in the same light as the scene  
Tested: 煎饼果仔 & 夏天妹妹 戏中人 fan cut (龙辰 Cuts): the oil lamp in her hand (40 s), her hand opens (41 s), the glass breaks by her embroidered hem (42 s), fire runs up the hem (43.5 to 45 s), white flash into the pair standing in fire. Grace (Dec 7) likes it  
Tested: 孙悟空 cinematic (R28): the staff carried across many cuts to cross a big space fast (86.2 to 95.0 s). 武则天 edit: a hit shown as its chain and its mark on the ground, the body never on screen (16.3 to 18.05 s)  
Sources: xizhongren, wukong1207

### 披挂蒙太奇 Arming montage (the new form assembles piece by piece)
`arming_montage` · edit · where: both  
Also listed as: suit-up montage · 披甲  
Feeling: resolve, return bigger  
Use: The turn shown on the body: the new form assembles in macro, about 5 shots of 1 to 3.5 s (bracer, shoulder, crown, weapon), ending on the eyes. Sits right after the loss and before the return. 仙侠 / 武侠 music videos and story fights.  
Needs: each piece its own close insert in one light; the eyes last  
Fight phases: 起势  
Tested: 孙悟空 cinematic (R28): 74.58 to 86.22 s, five shots, ending on the eyes relighting. Untested in our own films  
Sources: wukong1207

### 奇观段 Wonder stretch (a few shots of the world's wonders inside a story film)
`wonder_stretch` · edit · where: both  
Also listed as: world showcase · 奇观蒙太奇 · spectacle montage  
Feeling: awe, scale, the size of the world  
Use: Three to eight short shots of the world's wonders (a dragon in the clouds, a whirlpool sea, a phoenix, a floating blossom branch), each a tiny figure under something enormous and the camera moving inside the shot. Sits inside a story film: at the open, or when the story enters a new realm. Inside a story film keep it a stretch; a standalone showcase post is fine too (Grace, Dec 10: both, by format).  
Needs: one wonder per shot, a human for scale; short shots, so generate them grouped (one place and light per group)  
Tested: 仙侠 effects compilation (live-action, TikTok, 20.5K likes): about 50 shots in 50 s, nearly all tiny figure vs huge; Grace (Dec 8) picked the wonders and the scale. Untested in our films  
Tested: Review packet (other agent, Grace ticked; `sources/20261209_review-packet-wuxia-and-guofeng-mood.md`): A2: a tiny 哪吒 against a huge dragon; B4: a cultivator before a black hole, a galaxy and a ring gate, cut from extreme close-ups of his eye and hands straight to tiny-figure wides. Grace picked both (Dec 8, 9); on Dec 10 she allowed standalone showcase posts as well as stretches inside a story  
Sources: xxfx1208, pkt1209

### 看见与眼神变化 See, then react (the look told through the eyes)
`see_react_eyes` · edit · where: both  
Also listed as: eyeline then reaction · 看到她 · eyes light up  
Feeling: first sight, longing, a heart moving  
Use: Three beats: an eye peeks or opens; his point of view at her (often through a frame: bars, lattice, a door); an extreme close-up of his eyes as they lift and catch the light, held 2.5 to 3 s. Then the wide or her face. Any first sight, 仙侠 too (Grace, Dec 8).  
Needs: the eye close-up generated solo, the change written as physical action (lids lift, the catchlight grows); the POV shot from his height  
Tested: prisoner first sight (PineDrama AI ad): 4.0 to 10.1 s; Grace (Dec 8) picked the see-react loop and his eyes lighting up.  
Tested: 初见 T1 (Seedance 2.5, Dec 8): rendered, but the bright pupils, wide eyes and grin in a sideways extreme close-up read 猥琐 (Grace); see scope  
Tested: 初见 eye test (Dec 8, 4 x 5 s): muscle wording (lazy lids, brow, eyes narrow, half smile) picked by Grace; light words leaked as light blobs on the cheeks  
Sources: prisoner1208

### 闭眼睁眼分章 Eye closes or opens to mark a chapter
`eye_chapter_mark` · edit · where: both  
Also listed as: eye open chapter mark · 睁眼转场  
Feeling: a decision, a new chapter  
Use: An extreme close-up of an eye closing or opening marks each chapter of a short story film; use it at most three times, on the turns. 仙侠 / 武侠 music videos and story fights.  
Needs: the eye generated solo, with what the lid and pupil do written as physical action  
Tested: 武则天 30 s edit: 7.43, 14.23, 20.35 s  
Tested: 孙悟空 cinematic (R28): 13.6 shut, 29.0 open, 85.3 relit  
Tested: CEO temple (AI 短剧): his eyes open as the turn of a first sight (6.8 to 10.1 s); Grace (Dec 8) picked 'eyes open on cue', for any first sight  
Tested: Grace's favourites (Dec 10, her picks): Donghua Ph red-gold trailer (TikTok, 3D 国漫; `sources/20261210_donghuaph-trailer-redgold.mp4`): a dragon's eye ignites yellow in close-up (9 to 10 s); Grace picked it (Dec 10)  
Tested: R35 (Dec 21): an extreme close-up of glowing eyes at each turn: purple eyes 30 s (rage), giant red eyes 39 s (the reversal line), the dragon's red eye 52 s. Grace picked 'eye ECU at each turn' for all fights  
Sources: zetian1207, wukong1207, lyq1221

### 多角度连切 Angle cycle (one action seen from many angles, ending on a wide)
`angle_cycle` · edit · where: both  
Also listed as: multi-angle burst · 多机位连切  
Feeling: mastery, the whole body at work  
Use: Situational, not a default (Grace, Dec 7). Use when the point of the burst is the character's skill, not who wins: inside one burst cut through blade close-up, hand on the hilt, behind the back, face, low angle and top-down, 0.2 to 0.4 s each, and end by pulling out to a wide with the figure small. Skip it when the fight needs readable geography between two opponents.  
Needs: the same action covered from several angles in one light; a wide to land on  
Fight phases: 攻  
Tested: 李白 portrait edit (R29): 28.3 to 32.4 s, 12 shots, ending on the wide with the sword raised; the first 8 s do the same slowly as an introduction  
Sources: libai1207

### 色散 Colour split
`colour_split` · edit · where: edit  
Also listed as: rgb hit  
Feeling: a glitch, a jolt  
Use: A 0.16 s red/blue split on one moment. Once per film at most (edit-plan.md jiuweihu4).  
Edit: montage `rgb_hit`  
Styles: xianxia tried  
Tested: jiuweihu4 v4 to v8; the edit plan keeps it only on the ride's roll  
Sources: grace

### 碎片闪回 Fragment flashback
`fragment_flashback` · edit · where: edit  
Also listed as: mj24 碎片闪回  
Feeling: trauma, a twist, memory  
Use: 3 to 5 very short shots with grain and blur.  
Needs: 3 to 5 earlier shots to reuse  
Edit: montage: a run of 0.3 s segments with grain  
Formats: drama yes, mv maybe, vlog no  
Repairs: story_gap  
Sources: mj24

### 暗角收缩 Vignette close
`vignette_close` · edit · where: edit  
Also listed as: mj24 暗角收缩  
Feeling: mystery, an ending freeze  
Use: The vignette closes toward the center.  
Edit: ffmpeg vignette with a rising angle  
Sources: mj24

### 跳剪 Jump cut
`jump_cut` · edit · where: edit  
Also listed as: zoom jump cut · 跳切  
Feeling: energy, urgency, time passing, speed  
Use: Cut between two moments of the same shot or angle so time skips. The signature of vlogs and talking-head videos (cut the pauses); paired with a small zoom on each cut for energy. In 武侠, King Hu used a bold jump cut to give a fighter blinding speed.  
Needs: one continuous shot (talking, walking, a move) to cut inside  
Edit: montage: two pieces of the same clip with a gap; optional `punch` on the second  
Fight phases: 攻, 挡  
Formats: vlog yes, drama maybe, mv maybe  
Styles: xianxia tried  
Repairs: drift, physics_oddity, dead_stretch  
Tested: Grace, Nov 30: liked jiuweihu4 v13 (lab remake), where this was used  
Sources: vlog_web, bordwell

### 动作剪辑 Cut on action (match on action)
`cut_on_action` · edit · where: both  
Also listed as: match-on-action · constructive editing · cut on impact  
Feeling: impact, speed, clarity in a fight  
Use: Cut in the middle of a movement or exactly on the impact, so the action carries across the cut. Hong Kong action films build fights from rapid shots joined this way (constructive editing), aiming at impact on the viewer more than realism. Vlogs cut on action or on the musical downbeat.  
Needs: a clear movement or hit at the cut point in both shots  
Edit: hard cut placed on the motion peak (analyze.py peaks) or on a beat  
Fight phases: 攻, 挡  
Formats: mv yes, drama yes, vlog yes  
Styles: xianxia tried  
Repairs: join_mismatch, hidden_jump  
Tested: R24, R25 (Dec 6): action cuts follow the movement, not the music beat (8 of 28 and 24 of 53 near a beat, about chance)  
Tested: Grace, Nov 30: jiuweihu3 lab remake (v4) is better than the posted version; used here  
Tested: 李白 portrait edit (R29): one combo continues across five places in 4.1 s (clouds, red ruin, sunset, snow peaks, bamboo); the body and the blade line carry over, the world changes on every cut. Grace (Dec 7): universal  
Tested: Review packet (other agent, Grace ticked; `sources/20261209_review-packet-wuxia-and-guofeng-mood.md`): A2 哪吒 vs a dragon: about 37 shots, median 0.43 s, action cut in pieces under half a second; Grace picked it (Dec 8) for myth or fantasy fights, standalone showcase clips, a climax inside a story (fight-rhythm R30)  
Sources: leif, moonlit, gravestock, vlog_web, libai1207, pkt1209

### 剪掉问题段 Trim to the clean part
`trim_to_clean` · edit · where: edit  
Also listed as: cut out the drift · trim the tail  
Feeling: any  
Use: First repair to try: drop the frames where the flaw shows (drift at the end of a clip, a morph, a person appearing from nowhere) and keep the clean part, even if the shot gets short. Losing two seconds beats showing a flaw.  
Needs: a clean stretch long enough for the section's rhythm  
Edit: montage `pieces`: end before the flaw, or start after it  
Styles: xianxia tried  
Repairs: drift, background_drift, physics_oddity, identity_change, dead_stretch, contact_break  
Tested: jiuweihu4 v11: S05_v1 cut at 4.4 s before the figures drift; S02 starts on her landing, not her drop from the sky  
Tested: Grace, Nov 30: jiuweihu3 lab remake (v4) is better than the posted version; used here  
Sources: grace

### 裁切重构图 Reframe (crop in)
`reframe_crop` · edit · where: edit  
Also listed as: punch-in crop · crop out the mistake  
Feeling: focus  
Use: Crop in so a drifting background person, a broken hand or an extra object at the frame edge leaves the frame. Keep it under about 1.3x on 1080x1920 sources or it softens.  
Needs: the flaw near the edge, the subject near the centre  
Edit: montage `zoom: [z, z]` held, or `crop_pos` in the Cut tab  
Repairs: background_drift, contact_break, identity_change  
Sources: grace

### 插入镜头 Cutaway (insert)
`cutaway` · edit · where: edit  
Also listed as: insert shot · B-roll · 空镜  
Feeling: breath, bridging  
Use: Cut away for 0.5 to 1.5 s to another shot from the same place (lotus, clouds, the moon, a hand, an empty landscape), then come back. Hides a jump inside a scene and gives the cut a breath.  
Needs: a shot from the same place and light  
Edit: montage: a short segment from another clip between the two halves  
Repairs: hidden_jump, join_mismatch, scene_geometry, identity_change  
Tested: 《烨焖长月》 ep 1 (Grace likes its camera and effects, Dec 6): the pouch she gave him raised against the tiger head on his armour (39.5 s), held as the token insert  
Tested: 青梧阙 ep 7: a water drop and a white lotus (0.3 to 1 s) cut between kiss close-ups; Grace (Dec 6) likes the inserts between faces  
Tested: 《被裁掉的女孩2》 NYC reunion fan edit (@桃不掉衡): walk sign red then green, a traffic light turning green as he decides, the jacket pin, hands finding each other; ordinary objects of the place carry the feeling between 13 short lines. Grace (Dec 6) likes it  
Tested: 《徐徐赴新光-2》: 10 s with no words after 日子定在明天 (suitcase handle, funeral chrysanthemums, she smells them, gets in the car); 《年下舅舅》: 10 s after 舅舅马上就到 (bare feet among broken bottles, her hand in his, the mother's photo). Grace (Dec 7) keeps the wordless object stretch  
Sources: yunjian, qingwuque, grace, mj24, caidiao2, duanju1207

### 台词压在反应镜头上 Line over the listener (off-screen line)
`line_over_listener` · edit · where: both  
Also listed as: 画外台词 · 反应镜头 · reaction shot · off-screen dialogue · 过肩说话  
Feeling: dialogue, tension, listening  
Use: Play a line over the person hearing it, the speaker's back or shoulder, the group, or a hand on the table, instead of the speaker's mouth. Keep lip-synced front close-ups for the few lines that need a face. In 长安有妖 about one line in five lands on a front close-up; four lines of the confession play over the culprit's hand.  
Needs: the line recorded or generated as audio on its own; a reaction, over-the-shoulder, group or detail shot as long as the line

> 从坐着的人肩后看向站立的差役，以暗色砖墙和悬物作背景 (长安有妖 025)
> 细节近景突出橙色手背、深青袖口和粗绳纹理 (长安有妖 064, under the confession)

Formats: drama yes  
Repairs: identity_change  
Tested: 长安有妖 (ref, not Grace's): 20 of 90 sampled line moments on a front face close-up (dialogue-scenes.md rule 1)  
Tested: 孙悟空 cinematic (R28): a witness (the monk) is cut to when a hit must mean something (0.6, 38.3, 87.2 s) (仙侠 / 武侠 music videos and story fights)  
Sources: changanyouyao, wukong1207

### 径向模糊冲刺 Zoom-blur burst
`zoom_blur_burst` · edit · where: edit  
Also listed as: radial blur · speed burst  
Feeling: impact, the music coming in  
Use: A short radial blur that rushes toward the centre, placed exactly on the music's entrance or drop.  
Edit: engine (Nov 30): `burst: {at, tau: 0.3, amount: 0.035}` on a segment (segment time), with `punch` at the same moment. Recipe: five centre-cropped copies scaled 1.035 to 1.175, averaged with blend, mixed over the clip by an envelope that jumps at the hit and decays; ffmpeg-effects.md  
Fight phases: 击中  
Styles: xianxia tried  
Tested: mv ref 1: on the music's entrance at 3.8 s  
Tested: lab Nov 30: S06 wings opening (sources/20261130_fx_zoom_burst_demo.mp4)  
Tested: Grace, Nov 30: likes it; keep for later  
Tested: Grace, Nov 30: liked jiuweihu4 v13 (lab remake), where this was used  
Tested: Grace, Nov 30: jiuweihu3 lab remake (v4) is better than the posted version; used here  
Sources: mvrefs

### 命中顿帧 Hit-stop
`hit_stop` · edit · where: both  
Also listed as: 命中瞬间停顿感 · hitstop · 顿帧 · 碰撞顿 (yitao 节奏行) · 每次接触极短卡顿 (yitao)  
Feeling: weight, impact, 震撼  
Use: Hold the contact frame for 2 to 4 frames (about 0.1 s), with a slight shake, then let the motion go on. From action games; it stops the hit sliding past. In a prompt ask for 命中瞬间短暂停顿和轻微镜头震动; in the edit, hold_last or a duplicated frame.  
Edit: hold 2 to 4 frames at the impact, then 3 to 5 frames of small shake  
Fight phases: 击中  
Tested: Dec 1 2026 finishing pass on the step 1 fight remake (finish_pass.py): Grace, 00:26: it looks much better; 2 to 3 frames held on the biggest hits, sound silent in the hold  
Tested: fight ref R16: named as one of the three jobs of the ACT view  
Sources: ciweixingqiu

### 冲击帧 Impact frame
`impact_frame` · edit · where: edit  
Also listed as: #冲击帧 · impact flash · blow-out frame · 黑白冲击帧 (yitao, light hit) · 放射状冲击帧 (yitao, heavy hit) · 全屏冲击帧 (yitao)  
Feeling: impact, 震撼  
Use: On the contact frame, blow the picture out toward white for one frame (shapes still faintly visible), the next frame half as much; the biggest hits go fully white. Not white_flash, which is a transition between shots: this lives on the hit inside a shot.  
Needs: a contact frame. The model cannot make it: video models compress about 4 frames into one latent step, so a one-frame event is averaged away (5 flash frames raw against 16 in the reference).  
Edit: finish_pass.py `HITS` (time, strength 1 to 3): frame gain 1 + 2.5a plus 0.6a white, a = 0.55, 0.8, 1.0  
Fight phases: 击中  
Tested: Dec 1 2026 finishing pass on the step 1 fight remake (finish_pass.py): Grace, 00:26: it looks much better; flash frames 5 to 12 (reference 16)  
Tested: 孙悟空 cinematic (R28): whiteouts at 9.80, 36.08, 73.98 s hold the hit at real speed; the slow motion comes after, on the consequence  
Sources: luckynearon, finish1201, wukong1207

### 胶片颗粒 Film grain and hard grade
`film_grain` · edit · where: edit  
Also listed as: grain · 硬对比 · 压暗部  
Feeling: realism, 震撼, film  
Use: Give clean AI frames the texture and contrast of film: an S-curve (blacks near black, highlights lifted), saturation slightly down, light sharpening, a vignette, moving grain. Makes the picture read less like CG; it cannot add real detail.  
Edit: ffmpeg: curves=all='0/0.02 0.08/0.04 0.5/0.48 0.85/0.93 1/1',eq=saturation=0.88,unsharp=5:5:0.6,noise=alls=9:allf=t,vignette=PI/5  
Tested: Dec 1 2026 finishing pass on the step 1 fight remake (finish_pass.py): Grace, 00:26: it looks much better; contrast 43.6 to 46.6 (reference 53.7)  
Sources: finish1201

### 低频冲击音 Sub boom on hits
`sub_boom` · edit · where: edit  
Also listed as: boom · 低音炮 · hit thump  
Feeling: weight, impact, 震撼  
Use: A short low hit under every contact: a 55 Hz tone falling to 35 Hz plus a burst of noise, about 0.45 s, louder for bigger hits. Pair with hit_stop: the sound drops during the held frames.  
Edit: finish_pass.py builds it from `HITS` and mixes it under the clip's own sound  
Fight phases: 击中  
Tested: Dec 1 2026 finishing pass on the step 1 fight remake (finish_pass.py): Grace, 00:26: it looks much better  
Sources: finish1201

### 歌词字幕 Lyric subtitles
`lyric_subtitles` · edit · where: edit  
Also listed as: lyrics on screen · bilingual lyrics · 歌词  
Feeling: any  
Use: The lyrics on screen, line by line, timed to the singing; often two languages (Chinese plus pinyin or a translation; for Grace's TikTok audience, Chinese plus English). A new shot can come with each new line. Inside TikTok's safe area.  
Needs: the lyric lines and their times (Grace supplies the lines)  
Edit: HyperFrames text overlay (lgc.py card style), timed from the song; never inside a generation prompt  
Tested: mv refs 2 to 7 (six of seven)  
Sources: mvrefs

### 书法字动画 Animated calligraphy
`calligraphy_text` · edit · where: edit  
Also listed as: brush-written lyrics · ink text  
Feeling: poetry, stillness that still moves  
Use: Calligraphy writes itself in and fades out over a long held shot, so the text carries the motion.  
Edit: HyperFrames text animation over the clip  
Tested: mv ref 5: one 14 s shot  
Tested: fight ref R4: each move's name written on screen as the move lands (斩月, 秋风扫落叶, 燎原百斩)  
Tested: 李白 portrait edit (R29): calligraphy labels in the corners (谪仙, 凡间, 世间, 长安) mark the chapters; his own poem lines run as subtitles, one couplet per section  
Tested: Grace's favourite (Dec 11, her picks): 雪中悍刀行 donghua move sampler (TikTok beautiful house, 11.6K likes, 1,704 saves; `sources/fight-refs/20261211_beautifulhouse-xuezhong-lichungang-moves.mp4`, R33): each sword move named in large brush calligraphy beside the action with a small subtitle (梦龙旋, 刀断沧海, 北凉风起, 刀劈); Grace picked named-move title cards as a move, for character showcases, fights in a story, series intros and trailers, and the 露娜 / 李白 videos  
Sources: mvrefs, fightrefs, libai1207

### 片名卡 Title card
`title_card` · edit · where: edit  
Also listed as: glowing title · opening title · 片名 · name card · 人物名卡 · character name on first appearance  
Feeling: a promise, the series  
Use: The title over the first shots (glowing letters in 6). Studio already makes these with `lgc.py card` (HyperFrames).  
Edit: lgc.py card  
Fight phases: 收势  
Tested: mv ref 6  
Tested: 《年下舅舅》 and 我妈的闺蜜 (Dec 7): each character's name on screen at first appearance (李遇, 糖糖; 奖励哥, 惩罚哥) instead of a voiceover introduction; Grace keeps it  
Tested: Dec 8: name cards with age or job (《冬屿来信》 陆时茵 28岁), role (《漂亮的恶意》 张知安 · 四川留学生) or role in two languages (《我的超级女星》 沈叙遥 超级巨星); Grace picked name cards for modern dramas  
Tested: Review packet (other agent, Grace ticked; `sources/20261209_review-packet-wuxia-and-guofeng-mood.md`): A5 神雕侠侣 surreal (@大西, 2,395 likes, 554 saves): 25.5 s of images, then the title card as the hinge into a plain scene; Grace picked montage open before the title (Dec 8) for wuxia adaptations, fantasy or dream sequences, standalone concept trailers (`../story/structure.md`)  
Sources: mvrefs, duanju1207, pkt1209

### 统一调色 One look per film
`one_look_grade` · edit · where: edit  
Also listed as: monochrome grade · sepia · single grade  
Feeling: unity, mood  
Use: Commit the whole film to one grade (green monochrome, sepia, cool with red accents). Change the tint only to mark a new section.  
Edit: engine (Nov 30): global `grade: {look: teal_gold}` (teal shadows, gold highlights, the v13 look) or another named look (storm, warm, tealorange, mythic), or a filter string (colorbalance, curves, lut3d)  
Styles: xianxia tried  
Tested: mv refs 1 to 7  
Tested: Grace, Nov 30: liked jiuweihu4 v13 (lab remake), where this was used  
Tested: Grace, Nov 30: jiuweihu3 lab remake (v4) is better than the posted version; used here  
Tested: 武则天 30 s edit: the look changes once, on the turn (11.13 s, mean brightness 157 to 44), and the last shot returns to the first look (仙侠 / 武侠 music videos and story fights)  
Sources: mvrefs, zetian1207

### 交叉剪辑 Cross-cutting (parallel action)
`cross_cut` · edit · where: both  
Also listed as: parallel editing · 平行剪辑  
Feeling: dread, fate, two people apart  
Use: Alternate two places happening at once (one waits, one fights) so each makes the other worse. Plan both strands in the beat map; the cuts can rhyme by shape or colour.  
Tested: 《归来》 (豹裂漫元): her praying and embroidering cut against his last battle; Grace (Dec 6) likes the cross-cutting  
Tested: 《被裁掉的女孩2》 ep 25 (@菲菲飞): a garden photo shoot cut against her bedroom, tied by one object (the lipstick) that goes missing; Grace (Dec 6) likes it  
Tested: 《漂亮的恶意》 ep 3 (167.7万 likes): her walk through the mansion intercut with him swimming until they meet at 35 s; Grace (Dec 8) picked it for modern dramas  
Tested: 地铁搭子 (@一颗薯糖, 12.3万 likes): a split screen of their two mornings (12 to 24 s) that merges when they board the same train; Grace (Dec 8) liked it as the hook  
Sources: baolie, caidiao2, piaoliang1208

## Sound moves

### 音乐铺垫到揭示 Music builds to the reveal
`music_build_reveal` · sound · where: edit  
Also listed as: sound: swell to reveal  
Feeling: awe, a reveal  
Use: Start near silence and let the score climb so its peak lands on the reveal (a 法相, a transformation, a first full view). Related to the planner rule that the first big effect lands on the music's entrance.  
Edit: pick the music section by its loudness curve; place the reveal frame on the peak  
Tested: 云雾漫漫 《夫君，你的无情道修歪了》 teaser: about -45 dB at 0 s rising to -8 dB as the spectral white wolf forms (8 to 10 s); Grace (Dec 6) likes the 法相 reveal and the music build  
Tested: 孙悟空 cinematic (R28): the arming montage 74.6 to 86.2 s builds to the eyes  
Tested: Boss Drama (PineDrama AI 短剧 ad): the build ends at 9.8 s on the bow drawn into a sunburst from a very low angle; Grace (Dec 8) picked it  
Sources: yunwu, wukong1207, bossdrama1208

### 撞击后的静默 Silence after the impact
`silence_after_impact` · sound · where: edit  
Also listed as: sound: music drop-out  
Feeling: shock, comedy, the moment sinking in  
Use: Drop the music for 2 to 5 s right after the decisive hit; keep only ambience; bring sound back with the next line or the narrator.  
Edit: duck or cut the music bed for the span; keep clip ambience  
Tested: Stay invisible 44 to 49 s, after the ball hits the captain, then the narrator's punchline (dialogue-scenes rule 14)  
Sources: maggie

## Style leans (seeded from research and the kb; updated after each film)

| Style | Prefer | Allow | Avoid |
|---|---|---|---|
| xianxia (seeded) | breathing_push, occlusion_cut, step_print, time_freeze, ink_bleed |  | colour_split, mirror_split |
| wuxia (seeded) | cut_on_action, jump_cut, speed_ramp, whip, handheld | hero_hang, arming_montage, eye_chapter_mark, time_freeze, step_print, impact_burst, calligraphy_text, long_take, collision_lock, pair_center_track, body_parallel_truck, attack_path_follow, momentum_follow, reaction_follow, hit_stop | memory_dissolve |
| modern (seeded) | jump_cut, cut_on_action, punch_zoom, match_cut | whip, speed_ramp | memory_dissolve |

**xianxia.** No grade or look by default (Grace, Dec 10 2026: the teal and gold look read darker and greyer on night footage); add a look only when the footage needs it or Grace asks. Mostly slow and medium with one release; joins through mist and cloud (the style's world dissolves into cloud and mist); one marked moment per film (step print or freeze). Shake only at the one release. Never slow motion to hide a weak action.  
Evidence: kb style.md (stylized-cinematic-mythic-realism: restraint, mist, mood over detail); editing.md section 1 (quiet 古风 films); jiuweihu4 v8 (Grace liked the step print); viewer backlash in 2025 to 2026 against slow motion and 闪白 used to cover weak fight scenes

**wuxia.** Build fights from short shots cut on the impact (constructive editing); jump cuts for speed; show the hit, don't stretch it. One freeze at most, on the decisive blow. Step printing has a 武侠 precedent (Wong Kar-wai's 东邪西毒 fights), so it is allowed, not preferred. Never slow the contact itself, and never use slow motion or a flash to hide a weak action; viewers call this out. Slow motion on the consequence of a hit (the fall, the face, the last wind-up) is fine and may run long (Grace, Dec 7 2026; fight-rhythm.md phrase rule 4, R28). Fight refs (Nov 30): two modes, the cut montage (short shots, a burst on every hit) and the scale take (one wide take, small figures, one or two big bursts); see fight-rhythm.md. A burst inside the shot is the hit itself. Batch 3 (Nov 30): every fight shot names its camera anchor (hero, receiver, pair centre, contact point, weapon path); see action-principles.md.  
Evidence: Gravestock 2011 thesis on Hong Kong wuxia editing; Bordwell on King Hu's jump cut; 2025 to 2026 Chinese viewer and press criticism of slow-motion fight scenes (雨霖铃 praised for real impact)

**modern.** Vlogs: jump cuts to remove dead space, a small zoom on the cut for energy, cut on action or the downbeat. Transitions (whip, ramp, match) only when they follow real movement or the music, never as decoration.  
Evidence: vlog editing guides (jump cuts as the vlog signature, zoom jump cuts, Neistat cutting on action and downbeats, transitions only when they match movement or music)

## Generation flaws and the moves that repair them

Order: trim first, then hide, then bridge.

| Flaw | What it looks like | Repair moves |
|---|---|---|
| drift | a person, costume or prop slowly changes or moves off its mark inside a clip (L026) | 时间凝滞镜 Impact freeze, 变速 Speed ramp, 跳剪 Jump cut, 剪掉问题段 Trim to the clean part |
| background_drift | background people or objects rearrange, duplicate or vanish | 推轨急镜 Crash push, 剪掉问题段 Trim to the clean part, 裁切重构图 Reframe (crop in) |
| join_mismatch | the end of one clip and the start of the next don't line up: position, size, light or pose jumps (L062, L063, L065) | 甩镜 Whip, 记忆闪回镜 Memory dissolve, 闪白 White flash, 遮挡无缝转场 Occlusion transition, 匹配剪辑转场 Match cut, 光效擦除转场 Light wipe, 动作剪辑 Cut on action (match on action), 插入镜头 Cutaway (insert), 形变叠化 Shape dissolve (beat-locked), 漏光转场 Light leak dissolve, 水墨晕染转场 Ink bleed, 黑场 Dip to black, 风痕擦除 Wind wipe, 柔边擦除 Soft wipe, 模糊叠化 Blur dissolve, 黑场眨眼 Black blink |
| hidden_jump | the model cut or jumped inside one clip (L046) | 遮挡无缝转场 Occlusion transition, 动作剪辑 Cut on action (match on action), 插入镜头 Cutaway (insert), 黑场眨眼 Black blink |
| scene_geometry | the same place looks different from one shot to the next (cliff shape, tree, room layout) | 甩镜 Whip, 闪白 White flash, 遮挡无缝转场 Occlusion transition, 插入镜头 Cutaway (insert), 形变叠化 Shape dissolve (beat-locked), 水墨晕染转场 Ink bleed, 柔边擦除 Soft wipe |
| identity_change | a face, hairstyle or costume detail differs between shots (L013) | 剪掉问题段 Trim to the clean part, 裁切重构图 Reframe (crop in), 插入镜头 Cutaway (insert), 台词压在反应镜头上 Line over the listener (off-screen line), 模糊叠化 Blur dissolve |
| contact_break | hands, weapons or body contact melt or pass through each other (L017) | 碰撞点锁焦 Contact-point lock, 时间凝滞镜 Impact freeze, 抽帧 Step print (Wong Kar-wai), 变速 Speed ramp, 剪掉问题段 Trim to the clean part, 裁切重构图 Reframe (crop in) |
| physics_oddity | someone appears from nowhere, floats wrong or moves impossibly for the story | 跳剪 Jump cut, 剪掉问题段 Trim to the clean part |
| dead_stretch | nothing moves for too long (measured by analyze.py) | 变速 Speed ramp, 跳剪 Jump cut, 剪掉问题段 Trim to the clean part |
| story_gap | an action the story needs never happens on screen (boarding the phoenix) | 闪白 White flash, 碎片闪回 Fragment flashback, 光效擦除转场 Light wipe, 漏光转场 Light leak dissolve, 黑场 Dip to black |

## Sources

- `piaoliang1208`: 《漂亮的恶意》 ep 3, @海底蟹黄堡 (Douyin, AI, 即梦), Dec 8 2026; narrative-refs/20261208_haidixie-piaoliangdeeyi-ep3
- `shiyanpei1208`: shiyanpei0323 功夫 sabre-and-scabbard drill (Instagram, live action), Dec 8 2026; sources/fight-refs/20261208_shiyanpei-dao-qiao-drill
- `veil1208`: live-action 仙侠 fan edit, #veilofshadows (TikTok), Dec 8 2026; narrative-refs/20261208_veilofshadows-face-awakening
- `prisoner1208`: Boss Drama ad #2, prisoner first sight (PineDrama, TikTok, AI), Dec 8 2026; narrative-refs/20261208_pinedrama-prisoner-first-sight
- `ceotemple1208`: CEO at the temple, #转身过人 (TikTok, AI, 83.9K likes), Dec 8 2026; narrative-refs/20261208_ceo-temple-first-sight
- `bossdrama1208`: Boss Drama, PineDrama AI 短剧 ad (TikTok), Dec 8 2026; narrative-refs/20261208_pinedrama-bossdrama-entrance
- `xxfx1208`: 仙侠 effects compilation (live-action drama VFX, TikTok, Tiểu tam thúi), Dec 8 2026; sources/20261208_xianxia-fx-showcase
- `luckynearon`: @luckynearon (Douyin) 豆包 + skill 打戏, swordsman against monk in a red maple forest (seen Nov 30, 2026); reconstructed and remade with Grace's characters
- `finish1201`: Finishing pass on the step 1 remake, Dec 1 2026: kb/craft/fx/finish_pass.py, editing.md section 7
- `s16`: 16-move vocabulary, a 小红书/Douyin post Grace shared 2026-11-09
- `dir8`: Eight director moves, Seko tutorial, shared 2026-11-09
- `ll3`: Lens-and-light guide, shared 2026-11-09
- `aigc12`: 小红书 🍼品牌设计 'AI运镜提示词', 2026-11-04 (833 likes, 1,058 saves); sources/20261126_pinpai_aigcyunjing_01 to _04; stars are the author's rating
- `c100`: 小红书 cyber藏宝阁 '100个Ai视频运镜技巧提示词（上篇）', 2026-11-12 (1,405 likes, 2,157 saves); sources/20261126_cyber_yunjing100a_01 to _05; part 2 (51 to 100) not captured
- `vocab`: 小红书 小江想做短视频 '导演运镜术语', 2026-11-13 (920 likes, 1,127 saves); sources/20261126_xiaojiang_yunjingshuyu_01 to _04
- `mj15`: 小红书 🍼品牌设计 '15个神级运镜 告别ppt式播放' (AI 漫剧), 2026-11-20 (50 likes, 86 saves); sources/20261126_pinpai_yunjing15_01 to _05; skips 7 to 9
- `mj24`: 小红书 老于的AI动画工坊 '24种漫剧常用运镜', 2026-11-06 (681 likes, 913 saves; 武侠 look); sources/20261127_laoyu_yunjing24_01 to _25
- `weiya`: 微芽AI '漫剧运镜提示词'; sources/20261126_weiya_yunjing_01 to _06
- `xiaotudou`: 小土豆 '镜头语言图鉴'; sources/20261126_xiaotudou_jingtou_01 to _04
- `jijing`: 技镜AI教学 'AI漫剧转场提示词大全' (editing.md section 3)
- `grace`: Grace's direction for jiuweihu4, Nov 29 2026 (Douyin feel)
- `gravestock`: Peter Gravestock, 'Cutting Action: Appreciating Hong Kong's Wuxia Films Through an Analysis of Constructive Editing', PhD thesis, Flinders University, 2011
- `bordwell`: David Bordwell, 'Sometimes a jump cut…' (2013), on King Hu, davidbordwell.net
- `cn_slowmo`: Chinese press on slow-motion fight scenes: Sina 万象观测站 (2026-07-14), HK01 on 雨霖铃, Huxiu (2025-10-27)
- `vlog_web`: Vlog editing guides: captions.ai 'cuts in editing', Kapwing '12 video editing techniques', Vidpros '7 editing styles', Livecounts on Casey Neistat's B-roll cuts
- `style_b`: kb/craft/styles/stylized-cinematic-mythic-realism/style.md
- `ffmpeg`: ffmpeg 9.0 filters and xfade transitions, tested on jiuweihu4 clips (Nov 30, 2026); kb/craft/ffmpeg-effects.md
- `mvrefs`: 7 music video edits Grace saved from TikTok (Nov 30, 2026); kb/craft/mv-edit-study-2026-11-30.md
- `alasai`: @阿拉赛博警 (Douyin) Seedance 2.5 fight camera breakdowns: 30s持续打戏 (9月6日), 竹林侠影 (9月19日), 骑马篇 (10月22日), 仿真人仙侠打戏 3 雪夜婚礼 (Dec 3 batch); fight-prompts.md 4, 5 and 16
- `xingluo`: @星罗科技-妮妮子 (小红书) 武学特效提示词拆解, four ink effects (Grace, Dec 3, 2026); fight-prompts.md 15
- `hulijing`: @狐礼京-AICG (Douyin) 长枪 red-energy battle, 22 s (Grace, Nov 30, 2026); reverse-engineered and tested in fight-prompts.md 11
- `yitao`: @AI灵感捕手易陶 (Douyin) 高燃仙侠打斗, a 24 s single generation with a rhythm line (Grace, Dec 3, 2026); fight-prompts.md 12
- `jishiyanyu`: @几时烟雨AIGC (Douyin) 《水刃修罗》 制作思路, Flova agent plus Seedance 2.5, 《枫桥决》 30 s 11 shots (Grace, Dec 3, 2026); fight-prompts.md 13
- `xiaolu`: @小鹿会点AIGC (Douyin) 4种高燃打戏提示词, fill-in effect templates (Grace, Dec 3, 2026); fight-prompts.md 14
- `liudajian`: @我是刘大健 (Douyin) 武侠戏常用运镜, nine moves with purpose and prompt (10月24日); fight-prompts.md 7
- `ciweixingqiu`: @刺猬星球super-i (Douyin) 第9集 AI打戏秘籍: move glossaries, ACT视角, three anchor prompts, storyboard first (6月17日); fight-prompts.md 8
- `baolaoshi`: @AI研究院-爆老师 (Douyin) 第20集 机位跟人 vs 机位跟兵器 (EP.104); action-principles.md rule 1
- `yangyang`: @羊羊Vincent (Douyin) 第21集 3D国漫奔跑 Continuous Tracking Shot prompt (4月13日); fight-prompts.md 6
- `xiaogui`: @小鬼当家_第五帧 (Douyin) Hailuo time-freeze cat fight prompts (4月10日); fight-prompts.md 9
- `aigczyb`: @AIGC 作业本 (Douyin), AI video tutorials with prompts: 第416集 five camera moves, 第419集 and 第420集 月下无限连招 (Seedance 2.5); saved by Grace Nov 30, 2026; kb/craft/fight-prompts.md
- `xiaowang`: @小王不AI干正事 (Douyin) 剑气长歌 第2集, realistic AI wuxia fight on Seedance 2 (Grace, Nov 30, 2026); prompt not recorded
- `fightrefs`: 5 燕云十六声 fight clips Grace saved from TikTok (Nov 30, 2026; game trailer, gameplay and live-action cosplay, none AI); kb/craft/fight-rhythm.md, files in sources/fight-refs/
- `changanyouyao`: @小夏和大明湖 (小红书) 长安有妖, AI 短剧 episode with its full 69-shot table and lines (saved by Grace Dec 1, 2026); kb/craft/dialogue-scenes.md, files in sources/narrative-refs/
- `tiktok`: TikTok autocut of jiuweihu4 to 为你而来 (Grace, Nov 30 2026); analysis in projects/jiuweihu4/structure/tiktok-autocut-analysis.json
- `xizhongren`: 煎饼果仔 & 夏天妹妹 民国 opera short (Enemy, 今我夫妻二人): 龙辰 Cuts fan cut and 明星那点事 commentary (TikTok), Dec 7 2026; narrative-refs
- `duanju1207`: Six TikTok 短剧 (阿新 《年下舅舅》, TinyCinema 悍妻进门, sisi cat 《黄大仙》, Ai小说工作室 我妈的闺蜜, Tb1king 《徐徐赴新光-2》), Dec 7 2026; narrative-refs
- `wukong1207`: 孙悟空 against the mountain Buddha, studio cinematic (TikTok repost by 随风起舞 SHAN), Dec 7 2026; fight-rhythm R28; measured by an evaluator agent
- `zetian1207`: 武则天 30 s fan edit on 《辞·九门回忆》 (TikTok), Dec 7 2026; kb/craft/sources/20261207_zetian-jiumen-mv30*; measured by an evaluator agent
- `libai1207`: 李白 character portrait, fan edit of 王者荣耀 CG (TikTok, 随风起舞 SHAN), Dec 7 2026; fight-rhythm R29
- `leif`: @iam.leif.ai wolf shadow army (TikTok repost by saya afri), Dec 6 2026; fight-rhythm R24
- `moonlit`: Moonlit Diary, AI K-drama school bike chase (TikTok), Dec 6 2026; fight-rhythm R25
- `maggie`: Maggie, Stay invisible campus episode (TikTok), Dec 6 2026; dialogue-scenes 11 to 16
- `hansong`: Han松 《玄霜令》 teaser (小红书), Dec 6 2026; dialogue-scenes 17 to 21
- `qingwuque`: @青梧阙 ep 7 lotus kiss (Douyin), Dec 6 2026; narrative-refs
- `xiaojiuer`: @小酒儿3333 sofa one-take (Douyin), Dec 6 2026; narrative-refs
- `huisheng`: @回声 冥神错恋 oath (Douyin), Dec 6 2026; narrative-refs
- `xiaojuchang`: @小剧场 虐心片段 stab and fall (Douyin), Dec 6 2026; narrative-refs
- `yunwu`: @云雾漫漫 《夫君，你的无情道修歪了》 ep 1 teaser (Douyin), Dec 6 2026; narrative-refs
- `kaixin`: @开心超人 修仙 ep 2 celestial wedding (Douyin), Dec 6 2026; narrative-refs
- `yunjian`: @云间AI日记 《烨焖长月》 ep 1 (Douyin, Aug 1), Dec 6 2026; narrative-refs
- `yexiaoyu`: @椰小鱼 许雾青 SOS (Douyin, Sep 12), Dec 6 2026; narrative-refs
- `baolie`: @豹裂漫元AIGC 《归来》 原创AI写实古偶短片 (Douyin, Mar 10), Dec 6 2026; narrative-refs
- `caidiao2`: 《被裁掉的女孩2》 (@菲菲飞 ep 25, Aug 28; @桃不掉衡 fan edits), Douyin, Dec 6 2026; narrative-refs
- `shiqu`: @拾趣漫剧 她纵身挡咒他一瞬白头 (Douyin, Nov 7), Dec 6 2026; narrative-refs
- `pkt1209`: Other agent's review packet with Grace's ticks, 11 clips: 7 Douyin 武侠 AI clips (A1 to A7, Dec 8) and 4 TikTok 国风 mood clips (B1 to B4, Dec 9); clips not filed; craft/sources/20261209_review-packet-wuxia-and-guofeng-mood.md
- `lansenai1210`: lansenai (Instagram, AI-generated profile): two queens duel, wuxia cyberpunk one take, lightning vs fire duel; saved by Grace Dec 10 2026
- `lyq1221`: lyq__017 Mewtwo vs. Rayquaza (Instagram Reels, AI content, 32.8K likes), Dec 21 2026; fight-refs R35
