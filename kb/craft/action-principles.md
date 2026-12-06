# Action principles: what makes a fight read as high quality

Status: **distilled from 22 references** (Nov 30 and Dec 3, 2026; batch 4 is R19 to R23: effects, a 24 s and a 30 s single-generation fight, a story fight): five 燕云十六声 clips (R1 to R5), four AI fights with prompts (R6 to R9), eight Douyin breakdowns of AI fight camera work (R10 to R17, batch 3). Studies and files: `fight-rhythm.md` (study table), `fight-prompts.md` (prompts word for word), `sources/fight-refs/`.

**The point of this file (Grace, Nov 30):** we are not copying finished prompts. We are looking for the rules that make action read as high quality, then applying them in our own worlds, characters and styles (Style B, 山海经, 长风谣). Every rule below names where it was seen, so a rule seen once is a hypothesis and a rule seen in many places is a habit worth keeping. When our own films test a rule, add the result here.

## The rules

### 1. Every shot has a camera anchor
The camera always rides on one thing, and the prompt says which. The breakdowns name it every time: the hero's momentum (主角动量, the ACT game view), the one being hit (敌人受力), the centre between two fighters (双体中心等距同步跟移), the contact point (碰撞点锁焦), the weapon's path (攻击轨迹跟拍, 坠落轨迹跟拍), the person or the blade (机位跟人 / 机位跟兵器). A shot with no anchor drifts into "a camera somewhere watching" (远景监控视角), which reads as weak. Seen in R10, R11, R12, R14, R16. Deck field `anchor`. In a combo the camera changes when the travel changes: side tracking for a run, low angle tilting up for a rise, high angle following down for a fall, top-down dive-in for a vertical drop; the cut falls on the change of direction and hides in the motion (R7's prompt: "镜头切换快速但顺着人物位移方向、剑刃动势和能量轨迹自然衔接，不要做成零散拼接"; R8 measured, Dec 4).

### 2. Force is shown at both ends
Impact is not in the swing; it is in where the force comes from and where it lands. Source: the wind-up and the wrist and blade in one frame (力有出处，手腕和刃同框, R14). Receiver: the one hit leans back, the shoulder is knocked open, feet stagger, the body flies and hits a wall or pillar, debris and a short shake (R16: "让打击感来自被打的人"). A fight where both sides swing at air reads as dance. Seen in R14, R16, R10. Write the attacker's power as 起 / 出 / 收 (where the force starts, the fastest moment, where it stops), and describe both fighters in every exchange: the one not described gets a wooden default reaction (our move test, Dec 4).

The eyes go with the force: in a fight still or clip each fighter looks at the opponent or along the blade, never at the camera except in a held 亮相 that asks for it. Review action first (eyes, body, force toward the target), errors second (长风谣, Nov 30: a frame with every limb correct failed because he looked into the lens; S07 and S10 ended posed to camera). Lesson L079.

### 3. The world answers every hit
Every contact leaves a mark on the set: tiles shatter in rows, a pillar splinters, red lacquer flakes off, a stone lamp falls, a lantern drops as a fireball, puddles splash. This is the cheapest way to sell weight in AI video, because debris is easy for the model and contact is hard. Seen in R10, R11, R13, R16, R17; and our `impact_burst` card.

### 4. Keep space readable before you break it
Show positions before the chaos: a wide held about 2 s with no cut (远景一镜两秒中间不切, R14); each fighter owns a side and the blades meet in the centre, sparks exploding mid-frame (R14); top-down to show an encirclement, then rotate to break it (R15); the opening 定场 of R1 to R5. Then any speed is followable.

### 5. Escalate by space, not only by speed
Each phrase moves to a new place, usually upward then down: road → rooftop → bamboo tops → through the clouds → falling back through the canopy → the decisive blow (R11, R12, R13). The location change is the act break.

**Inside one combo, the same rule at a smaller scale** (R8 broken down Dec 4, `sources/fight-refs/20261204_aigczyb-moon-breakdown.md`): change place or height about once a second, alternating up and down (ground, a leap, the top of the rise, a dive, a landing on a lower level, a run), and say where each move of place gets its force (借冲刺惯性踏地腾空, 由同一次旋转惯性带动, 借落地反作用力再次跃升). A combo that stays on one spot reads as the same circle drawn again (our sky-palace combo, Dec 4: four strikes on one ridge; Grace: "像三抡三个圆圈"). Seen in R8, R7, our 长风谣 test 1 (R8's prompt, Grace "wow"); the one-spot failure seen once. Reproduced in our own scene (bamboo sea and waterfall, Dec 4, combo round 2) on 2.0 Fast and 2.5. 长风谣 already does this (road → grove → clearing). R18 pushes it to scale: ground fight → crag → up through the clouds → the whole planet, which the hero, now giant, closes her hand on. The last escalation is a jump in scale, not another hit (reproduced on Seedance 2.5, Nov 30). R20 and R21 confirm: a duel turns into an array and a dragon (R20), a phoenix projection and a hall that falls (R21).

### 6. Stillness has jobs
Use stillness on purpose: the frozen zero-point where blades touch, then the camera travels along both blades to the two faces, "their eyes see each other for the first time" (R17, an emotional beat inside a freeze); the hero holds while the world is frozen; after the fight the camera stays on the empty field; the winner steps back into backlight (R14); a single 定格 on the decisive blow (R10, R11). Sound drops out in the freeze (R17).

Batch 4 adds the strongest use: **silence, then the late cut.** The winner sheathes, a dead silence, then the cut arrives and the hall collapses along the line of the stroke (R21); the wind and the leaves stop and only water is heard before both draw at once, and a leaf cut in two proves the stroke (R22); hanging dust stops dead before it bursts outward (R23 能量冲击); the hero walks in quietly with no fighting stance before the first effect (R19). The aftermath is shown after the stillness, not with the swing. Card `delayed_collapse`.

### 7. Name things
Moves and camera moves both get names, and every move also gets its description: the description carries the move, the name is shorthand. Our test (Dec 4, `fight-prompts.md` section 17) found a name alone works only for a famous game skill (月下无限连); 燕子抄水, 苏秦背剑 and 青莲剑歌 failed by name and worked with a description, and name plus description beat description alone. Vague action ("they fight fiercely") comes out as flailing (R16). Keep a move list per weapon and per character with its tested wording (section 17), and fit each move to the weapon's shape (a curved sabre cannot do a straight 一剑封喉). R20 and R22 name every camera move per shot.

Every move also needs a reason inside the fight: it answers an attack or is carried by a force. A move made for the shape of the shot reads as choreography (长风谣 S09, Nov 30: a full back-to-back spin planned only so the pair ended where they began; Grace: no reason to turn a full circle in a real fight). Lesson L077.

### 8. One colour per force
Two fighters, two energies, one collision colour: red glowing smoke against blue flame, the two mixing at contact (R10); ice-blue attack, black ink vortex, gold dragon climax (R7). The viewer reads who is winning by which colour fills the frame. With one hero and no rival force, one accent colour does it all (R18: cold grey-blue night and black rock, crimson only for her spear's power, orange used once for the one explosion). In our worlds the colours come from the project palette, never from the reference. Batch 4 confirms: blue-black water against pink fire (R21), silver-white moonlight and blue-white arcs against black-red ink and dark gold sparks (R22).

### 9. Plan in pictures before prompting
The most stable results came from a storyboard image plus the prompt (R16), the same idea as our stills-first pipeline. Write each shot as 景别 / 画面内容 / 机位 / 运镜 / 视觉基调, render the board, then send board and prompt together.

### 10. Effects cling to the body and the blade
Effects read as cheap when they float in the air around a fighter. Write each fighter's energy as wrapped around and stuck to their clothes and weapon (周身缠绕死死贴附在衣袂与刃身上的…, R22), build an effect from named layers (energy body, inner texture, outer glow, R23; mist, black ink, gold lines, lotus, R19), and forbid loose decoration (无漂浮装饰光效, R23). The strongest effects turn the world into the style rather than adding sparkles on top: dust becomes ink mountains, mist becomes far hills (R19). Seen in R19, R22, R23.

### 11. Give the fight a reason before the first blow
The best story fights state what is at stake before anyone moves: a groom stabs his bride at the altar (R20); a fated line between two sisters, "所以，今天只有一个人能走下这座桥" (R22). The turn is shown on the body: the wedding dress burns away to red-gold particles and dark makeup grows (R20). One line or one image is enough; then the fight carries it. Seen in R20, R22 (and the 暴君之争 story, where the curse says only one survivor inherits).

### 12. Say the rhythm once, at the top
Strong single-generation prompts open with one line that sets the speed grammar for the whole clip and the size of each kind of hit: "全程TimeRamp快慢镜——蓄力短、出招快、碰撞顿、恢复疾。轻碰撞：黑白冲击帧+轴向微震；重碰撞：放射状冲击帧+…三层爆散；终极攻击：全屏定格+负片闪白+环形冲击波" (R21). Soft, slow action is fixed with a motion line, "3A动作游戏惯性追尾机位，强动态模糊与TimeRamp结合" (R22), with the blur on the world only: "人物与法器边缘保持锐利，动态模糊只作用于背景" (R23). The three tiers match the strengths 1 to 3 of our 震撼 finishing recipe (`editing.md` section 7): ask the model for the tier, then finish it in the edit. Seen in R21, R22, R23; not yet tested by us.

### 13. Each strike draws a different shape
The light a strike leaves is the shape of the move, so write the kind of strike, not its direction: 直刺 leaves a straight line, 横斩 a flat arc, 挑斩 an arc going up, 劈 a falling crescent, 旋斩 a ring round the body, 俯冲 a line on the body's axis with radial speed lines, 突进 a radial burst. Never the same shape twice in a row; a ring comes back only after lines. R8 uses about eight shapes in 10 s; our sky-palace combo, written as "每一斩的方向和高度都不同", gave four near-identical circles (Dec 4). Seen in R8 and R7, the failure seen once. In our own scene (combo round 2, Dec 4) the shapes came out on 2.5 and mostly not on 2.0 Fast (rings returned).

### 14. Breathe with scale: inserts between the big moves
Between big moves, a short close insert every few seconds: the eyes, a foot landing in water, the blade with sparks (R7: 2.0, 4.0, 8.5, 10.5, 11.5, 12.5, 22.5 s). The biggest image (a top-down pattern, the vortex with enemies flung out) is held longest (R7, 1.4 s). Dark wipes split the acts, and the sound dips just before the first move and before the finale (R8 2.5 s, R7 28.75 s). With no enemies, the set takes the hits instead (R8: curtains tear and shred, water and ink waves, the roof). Seen in R7 and R8.

## How each seat uses this

| Seat | Gate | Reads | Does with it |
|---|---|---|---|
| Showrunner | structure | rules 5, 6, 7, 11; `fight-rhythm.md` phases | a fight as a chain of mini-phrases, each with a place and a verb chain (定场→出鞘→首撞); where the emotional beat sits (often inside a freeze); the decisive blow and what it changes |
| Creative director | source, continuity | rules 3, 6, 8, 10 | each fighter's colour and energy from the project palette; the set chosen for what it can break (tiles, lacquer, lanterns, water); the hero's backlight frame; what is never shown (blood, faces of killers) |
| Production designer | continuity, plan | rule 3 | breakable and reactive set dressing in the set lines (scenes.yaml): what shatters, splinters, splashes, falls |
| Cinematographer | plan | rules 1, 4, 5; the deck's camera cards with `anchor` and `phases` | an anchor per fight shot written in shots.yaml `camera`; a two or three move chain per beat; positions readable before speed |
| Seedance engineer | produce | rules 1, 2, 3, 5, 7, 9, 10, 12, 13, 14 (a combo: place and height change about once a second with the force named, strike types not directions, camera follows the travel); `fight-prompts.md`; `seedance-prompting.md` | named moves and named camera moves in the prompt; force at both ends; world feedback per hit; storyboard plus prompt when a sequence must hold |
| Script supervisor | plan, produce | rule 4 | sides and facings stay readable through the anchor changes; the contact point stays centre-frame |
| Editor | edit | rules 2, 6, 12, 14; `fight-rhythm.md` (phrase rule 10: heavy music accent on a heavy downward action) | cut to the one hit, not only the one swinging; a short hit-stop and slight shake on contact (`hit_stop`); silence in the freeze; hold the empty field at the end |

## Sound (batch 3 measurements)

- The fight posts sit on a steady, compressed music bed: loudness barely moves second to second (R10, R11, R12 about 0.2 to 0.3 throughout). The hits are carried by sound effects inside the clip, not by the music.
- Cuts land on the beat no more often than chance in most clips (R10: 33% against 36% chance; R11: 20% against 35%); the horseback film is the exception (R12: 47% against 29%). Cut on the action; put only the one decisive blow on a musical hit (fight-rhythm rule 3).
- In the time-freeze film the sound drops by about half during each freeze (R17). Silence is how a freeze is felt.

## Open

- Test rule 1 on 长风谣: write an anchor for each fight shot and compare a take with and without it.
- Rule 9 tested on 长风谣 S09 (Nov 30): ChatGPT storyboard frames beat Seedream for two-person action (Seedream: overlapped bodies, invented props, posed to camera; better at environment). Sent as references, a frame's FX and props came through into the clip (L078). The kept take (S09_v2) used one key frame and no FX in it.
- Candidate from R18 (seen once, reproduced once): end on a scale jump (the hero's power shown bigger than the fight), then cut back to her face so the clip loops.
- Rule 6's "look inside a freeze" fits 长风谣 S06b (the look and the nod).
