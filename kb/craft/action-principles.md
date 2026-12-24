---
library_setting: any
---

# Action principles: what makes a fight read as high quality

From references R1 to R29 (`fight-rhythm.md` study table, prompts in `fight-prompts.md`, clips in `sources/fight-refs/`). We take the rules, never the finished prompts, and apply them in our own worlds and styles (Grace, Nov 30). Brackets name where a rule was seen; a rule seen once is a hypothesis. When our films test a rule, add the result here.

## The rules

### 1. Every shot has a camera anchor
The camera rides on one thing and the prompt names it: the hero's momentum (主角动量, the ACT view), the one being hit (敌人受力), the centre between two fighters (双体中心等距同步跟移), the contact point (碰撞点锁焦), the weapon's path (攻击轨迹跟拍), the person or the blade (机位跟人 / 机位跟兵器). With no anchor the shot drifts into a watching camera (远景监控视角) and reads weak [R10, R11, R12, R14, R16]. Deck field `anchor`. In a combo the camera changes when the travel changes (side tracking for a run, low angle tilting up for a rise, high angle following down for a fall, top-down dive-in for a drop), and the cut hides in the motion: "镜头切换快速但顺着人物位移方向、剑刃动势和能量轨迹自然衔接，不要做成零散拼接" [R7, R8].

**Follow the force (a principle, not a rule; Grace, Dec 17).** For each beat, first ask what the viewer must see at that moment, then let the camera ride on whoever carries the force right then, and hand off (usually on a cut) when the force passes to someone else: the attacker as he comes, the one hit as he takes it, falls and gets up. The moves in the deck are answers to that question, not a menu. Grace: "I don't want super stringent rules because every scene is different, but I want the agents on the team to have a principle to follow when coming up with the camera techniques and prompts". So no fixed recipe: each beat in a shot plan or prompt says what must be seen and what the camera rides on, and the seat chooses the move from that.
*Seen in:* R34 (a live-action battle, Dec 17). A rider kicks a man down in 7 shots over 12 s: the camera starts on the ground looking up as the horse leaps over the lens, rolls through his fall, stays low as he slides and rolls up (2.7 s), then rides on with the rider. A man leaps off his horse, charges and hits in 6 shots over 6.6 s, and a handheld camera then sways with the one hit as he stumbles back (2.2 s). The hit itself lasts 0.6 to 0.7 s; the one hit gets 2 to 3 s. Other things seen there and not yet confirmed: the camera rolling or shaking with the force and carrying it across cuts, and one fixed object in frame (a planted sword) keeping the space readable.
*Tested:* Nordic film, Seedance 2.5, one 9 s generation (Dec 17, `testing /nordic-film/follow-force-test-review.md`). The beats named what the camera rides on: the prince, then the fire, then the soldier. The camera handed off on the cut at the hit and stayed with the soldier for 2.9 s, through the crash into the snow and his push up on his sword. Grace's verdict pending.

### 2. Force is shown at both ends
Impact lives where the force starts and where it lands, not in the swing. Source: the wind-up, wrist and blade in one frame (力有出处，手腕和刃同框) [R14]. Receiver: leans back, shoulder knocked open, feet stagger, body flies into a wall or pillar, debris, a short shake ("让打击感来自被打的人") [R16, R10]. Both sides swinging at air reads as dance. Write the attacker's power as 起 / 出 / 收 and describe both fighters in every exchange; the one not described gets a wooden default (our move test, Dec 4). Eyelines follow the force (L079).

### 3. The world answers every hit
Every contact marks the set: tiles shatter in rows, a pillar splinters, lacquer flakes, a lantern drops as a fireball, puddles splash. Debris is easy for the model and contact is hard, so this is the cheapest weight [R10, R11, R13, R16, R17]. Card `impact_burst`.

### 4. Keep space readable before you break it
Show positions first: a wide held about 2 s with no cut (远景一镜两秒中间不切); each fighter owns a side and the blades meet mid-frame [R14]; top-down to show an encirclement, then rotate to break it [R15]; the 定场 of R1 to R5.

### 5. Escalate by space, not only by speed
Each phrase moves to a new place, usually up then down: road, rooftop, bamboo tops, clouds, falling back through the canopy, the decisive blow [R11, R12, R13]. The place change is the act break.
- **Inside one combo:** change place or height about once a second, alternating up and down, and name where each move gets its force (借冲刺惯性踏地腾空, 由同一次旋转惯性带动, 借落地反作用力再次跃升) [R8, R7; `sources/fight-refs/20261204_aigczyb-moon-breakdown.md`]. A combo on one spot reads as the same circle drawn again (sky palace, Dec 4: "像三抡三个圆圈"). Reproduced in our bamboo-sea scene on 2.0 Fast and 2.5 (Dec 4).
- **The last escalation is a jump in scale, not another hit:** the hero turns giant and closes her hand on the planet [R18, reproduced on 2.5]; a duel becomes an array and a dragon [R20]; a phoenix projection and a falling hall [R21].

- **Escalate by place and light together (Grace's pick, Dec 21).** Each act of a fight moves somewhere bigger and the light changes with it: night sea, then a cloud vortex, then dawn above the clouds, then orbit [R35]. The viewer feels the fight grow even when the moves repeat. Plan it at the beat stage: name the place and the light for each act.

### 6. Stillness has jobs
The frozen zero-point where blades touch, the camera travelling along both blades to the two faces [R17]; the empty field after the fight; the winner stepping back into backlight [R14]; one 定格 on the decisive blow [R10, R11]. Sound drops out in the freeze [R17].
- **Silence, then the late cut:** the winner sheathes, dead silence, then the hall collapses along the stroke [R21]; wind and leaves stop before both draw, a leaf cut in two proves it [R22]; hanging dust stops before it bursts [R23]; the hero walks in with no stance before the first effect [R19]. The aftermath comes after the stillness, not with the swing. Card `delayed_collapse`.

### 7. Name things
Every move gets a name and a description; the description carries it. A name alone works only for a famous game skill (月下无限连); 燕子抄水, 苏秦背剑 and 青莲剑歌 failed by name and worked with a description, and name plus description beat description alone (`fight-prompts.md` section 17). Vague action ("they fight fiercely") comes out as flailing [R16]. Fit each move to the weapon's shape (a curved sabre cannot do a straight 一剑封喉). Name every camera move per shot [R20, R22]. Every move needs a reason inside the fight (L077).

### 8. One colour per force
Two fighters, two energies, one collision colour; the viewer reads who is winning by which colour fills the frame [R10, R21, R22]. Give each energy one job: ice-blue sword light for the attack trails, ink black for shadow and vortex, warm gold for the climax [R7, R8]. One hero and no rival force: one accent colour does it all, orange used once for the one explosion [R18]. The colours merge at the turn, and the last frame may flip the brightness [R28, the flip seen once]. Colours come from the project palette, never the reference.

### 9. Plan in pictures before prompting
Storyboard image plus prompt gave the most stable results [R16]: write each shot as 景别 / 画面内容 / 机位 / 运镜 / 视觉基调, render the board, send board and prompt together. Tested on 长风谣 S09 (Nov 30): ChatGPT boards beat Seedream for two-person action; a board's FX and props come through into the clip (L078), so send only frames you want copied whole.

### 10. Effects cling to the body and the blade
Floating effects read cheap. Write energy as wrapped around and stuck to clothes and weapon (周身缠绕死死贴附在衣袂与刃身上的…) [R22]; build an effect from named layers (energy body, inner texture, outer glow [R23]; mist, black ink, gold lines, lotus [R19]); forbid loose decoration (无漂浮装饰光效) [R23]. The strongest effects turn the world into the style: dust becomes ink mountains, mist becomes far hills [R19].

### 11. Give the fight a reason before the first blow
State the stake before anyone moves: a groom stabs his bride at the altar [R20]; "所以，今天只有一个人能走下这座桥" [R22]. Show the turn on the body: the wedding dress burns to red-gold particles, dark makeup grows [R20]. One line or one image is enough.

### 12. Say the rhythm once, at the top
Open a single-generation prompt with one line of speed grammar and impact tiers: "全程TimeRamp快慢镜——蓄力短、出招快、碰撞顿、恢复疾。轻碰撞：黑白冲击帧+轴向微震；重碰撞：放射状冲击帧+…三层爆散；终极攻击：全屏定格+负片闪白+环形冲击波" [R21]. Fix soft, slow action with "3A动作游戏惯性追尾机位，强动态模糊与TimeRamp结合" [R22], blur on the world only: "人物与法器边缘保持锐利，动态模糊只作用于背景" [R23]. The three tiers match strengths 1 to 3 of the 震撼 recipe (`editing.md` section 7): ask the model for the tier, finish it in the edit. Untested by us.

### 13. Each strike draws a different shape
Write the kind of strike, not its direction: 直刺 a straight line, 横斩 a flat arc, 挑斩 an arc going up, 劈 a falling crescent, 旋斩 a ring round the body, 俯冲 a line on the body's axis with radial speed lines, 突进 a radial burst. Never the same shape twice in a row; a ring comes back only after lines [R8: about eight shapes in 10 s]. "每一斩的方向和高度都不同" gave four near-identical circles (Dec 4); strike types worked on 2.5, mostly not on 2.0 Fast (combo round 2, Dec 4).
- **Wide, then close, for long travel** (Grace, Dec 7 A/B): a static wide with small fighters reads as a still while they move. Show a fall or long leap wide for a beat, then cut close to the body falling or flying. Seen once.

### 14. Breathe with scale: inserts between the big moves
A short close insert every few seconds (eyes, a foot landing in water, the blade with sparks) [R7: 2.0, 4.0, 8.5, 10.5, 11.5, 12.5, 22.5 s], always between big moves, never inside one continuous move (Dec 7 A/B: a boot insert inside the jump broke it; Grace). Hold the biggest image longest [R7, 1.4 s]. Dark wipes split the acts, and the sound dips before the first move and before the finale [R8 2.5 s, R7 28.75 s]. With no enemies, the set takes the hits [R8]. How much of a story fight runs fast, and where slow motion goes: `fight-rhythm.md` phrase rule 4 and `editing.md` section 1 (仙侠 / 武侠 music videos and story fights).

## How each seat uses this

| Seat | Gate | Reads | Does with it |
|---|---|---|---|
| Showrunner | structure | rules 5, 6, 7, 11; `fight-rhythm.md` phases | a chain of mini-phrases, each with a place and a verb chain (定场→出鞘→首撞); where the emotional beat sits (often inside a freeze); the decisive blow and what it changes |
| Creative director | source, continuity | rules 3, 6, 8, 10 | each fighter's colour from the project palette; a set chosen for what it can break; the hero's backlight frame; what is never shown (blood, faces of killers) |
| Production designer | continuity, plan | rule 3 | breakable set dressing in scenes.yaml: what shatters, splinters, splashes, falls |
| Cinematographer | plan | rules 1, 4, 5; deck cards by `anchor` and `phases` | an anchor per fight shot in shots.yaml `camera`; a two or three move chain per beat; positions readable before speed |
| Seedance engineer | produce | rules 1, 2, 3, 5, 7, 9, 10, 12, 13, 14; `fight-prompts.md`; `seedance-prompting.md` | named moves and camera moves; force at both ends; world feedback per hit; place and height change about once a second; strike types, not directions; storyboard plus prompt when a sequence must hold |
| Script supervisor | plan, produce | rule 4 | sides and facings readable through anchor changes; the contact point centre-frame |
| Editor | edit | rules 2, 6, 12, 14; `fight-rhythm.md` phrase rule 10 | cut to the one hit, not only the one swinging; mark the contact with timing first (the cut landing on the contact frame, a short hit-stop, the take's own sound); add a zoom or shake only where timing can't make the hit land, because each softens the frame (`editing.md` 1c, L098); silence in the freeze; hold the empty field at the end |

## Sound

The fight posts sit on a steady, compressed music bed (loudness about 0.2 to 0.3 throughout [R10, R11, R12]); the hits are carried by sound effects in the clip. Cuts on the beat: `fight-rhythm.md` phrase rule 3. In a freeze the sound drops by about half [R17].

## Open

- Test rule 1 on 长风谣: a take with an anchor per fight shot against one without.
- Rule 6's look inside a freeze fits 长风谣 S06b (the look and the nod).

### 15. Earn the turn (Grace's pick, Dec 21)
Before the hero turns the fight, let the loss land: a real beating (R35: 27 s of it), a beat of near silence on the beaten hero (2 to 3 s, small in a dark wide), then the transformation with its own light (R35: 6 s, purple floods the frame) and one line that names the reversal ("Then I'll crush you with your own rules."). A 1-second loss-then-power reads as a switch, not a turn. Scale it to the piece: in a 30 s MV the beating can be 5 s, the silence 1 s, but all three steps stay. [R35]
*Tested:* hunt MV v2 (Dec 21, `testing /nordic-mv/hunt-mv/cuts/hunt-G-v2-escalation.mp4`), re-cut from existing takes; Grace: "whoa this feels a lot better" (Dec 22). Loss 4 s, a held beat, an eye close-up, then the fire on the drop.
