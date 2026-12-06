# Move-name test, Dec 4 2026 (Seedance 2.0 Fast, 4 s, 9:16, sky palace roof at night, fixed full shot)
Grace's verdicts, in her words where given.

| Test | Term | Variant | Verdict | Grace's note |
|---|---|---|---|---|
| 01 | 直刺 / 上撩 / 横扫 | name | 2 of 3 | 直刺 no: looks like gently waving the blade, no power from the wrist; speeding up in the edit won't fix it because the force isn't there. 上撩 and 横扫 yes: the moves are there, usable if sped up in the edit. |
| 02 | 回身斩 | name | partly | The spin-cut came out, but the legs are wrong: the landing has no heavy impact, she touches down lightly. Not sure the edit can add a landing that shakes the ground; test later. |
| 03 | 腾空 + 俯冲下劈 | name | yes, needs edit | The basic moves are there. Same problem as 02: no sense of body power. Edit effects should be able to add it. |
| 04a | 燕子抄水 | name | no | Not sure what it is: she just hops in place twice. The model probably doesn't understand the term. |
| 04b | 燕子抄水 | name + description | yes | Has the light, floating 轻功 feel; landing lightly on the roof fits this move. Will look good sped up. Same term as 04a, but this one worked: the description carried it. |
| 05a | 踏空连跃 | name | weaker | Same pattern as 04: the description version is better. |
| 05b | 踏空连跃 | name + description | better than 05a | "还是有描述的话会更好一些". |
| 06 | 御剑飞行 | name | yes, needs body | The sword flies fine, but she stands on it like a stick figure that doesn't move; the body's balance and motion need describing. |
| 08 | 白鹤亮翅 | name | partly | The motion itself is right, but it looks like day 1 of training, not day 100: no power when the arm flings out, no build-up and finish at the start and end of the move, no muscles engaged. A trained move has speed on the draw and force at every joint of the motion; we'll have to write that out. |
| 09a | 苏秦背剑 | name | no | Grace isn't sure what the move is herself (swinging the sword behind the back?). The clip has a jump: the sword is at her right side, then cuts straight to behind her back with the frames in between missing. |
| 09b | 苏秦背剑 | name + description | yes, better | The sword swings over the shoulder to behind the back with no jump, and has a little more force than 09a. |
| 11a | 月下无限连 | name | yes, fast | Much faster than every other move: the speed a fight needs. The earlier moves can't get this speed from the model; only the edit could speed them up. Likely because the model reads the name as game CG footage, so it comes out fast even with no description. |
| 11b | 月下无限连 | name + description | yes, best | Overall much better: the moves and where she is in frame. "来回闪现" leaves the model room; not precise, but acceptable because the motion stays fluid. If the points were written too precisely, the model might chase them and produce breaks or hallucinations, so the level of detail needs controlling (maybe test). This wording is good. |
| 07a | 凌空对剑 | name | acceptable, could be finer | Overall OK. She reads better than he does: his blocks and moves have no impact, hers a little. Not sure whether it's the characters (costume, build), the amount of description, or something else. The side swap around 2 s has no purpose: like 长风谣, they spin a full turn and do nothing before the contact. At very high speed that can look cool; if it isn't fast enough it reads as awkward. Not sure the edit can speed it up enough, or whether generation can make it fast; if neither, don't use it. Edit test (2.5x on 1.65 to 2.85 s, in-browser preview): a little better, barely acceptable on its own; judge again inside a full combo with other moves. |
| 07b | 凌空对剑 | name + description | no | The three blade contacts look identical: same direction, same angle, same picture, like a flat 2D image. In a real combo each contact comes at a slightly different angle because the bodies move. This reads like clinking glasses three times. |
| 10a | 一剑封喉 | name | no | The blade never reaches his throat: she swings toward his neck, but it ends on his shoulder. No effect at all. |
| 10b | 一剑封喉 | name + description | no | The blade goes out straight along her arm, but her sabre is curved (crescent). To lay a curved blade at the throat the hand has to angle the blade; here it stands upright on his shoulder, with no sense of the blade crossing his neck. Stiff. Not sure finer description would fix it; this move is weaker than the others overall. |
| 12a | 青莲剑歌 | name | no | Just a lotus appears and he waves the sword; nothing of 李白, and too slow. Maybe the model has too little training material for this skill, so it comes out much weaker than 月下无限连; or the two people in frame changes it. |
| 12b | 青莲剑歌 | name + description | partly, much better | His moves are good, but her answering moves look wooden: the reverse of 07a. Whoever the prompt describes moves precisely; the other person only gets the model's default reaction, which is wooden. |

## Extra runs (Dec 4, 17:50 to 17:55), same setup
- 04c, 11c, 12c: description only, no move name (Grace 17:46: does the name add anything, or is it just our shorthand?).
- 01d 直刺 and 08d 白鹤亮翅 written as 起 / 出 / 收 (where the force starts, the fastest moment, where it stops), after Grace's "第一天 vs 第一百天" note.
  - 01d: 女侠一记直刺。起：她沉肩、拧腰，后脚猛蹬瓦面，重心骤然前压。出：持刀的手臂像弹簧一样猛然伸直，刀尖破风直刺向前，衣袖和披风被拉成一条直线。收：刀尖在最远处骤停，手腕一震，刀身微微颤动，前脚重重踩实，衣摆和长发仍在向前荡。
  - 08d: 女侠摆出「白鹤亮翅」。起：她屈膝下沉，双臂收拢在胸前，全身蓄力。出：猛地展臂，持刀的手向斜上方甩出，另一只手向斜下方劈开，双臂像鹤翼骤然张开，衣袖和披风被甩得猎猎作响。收：手臂停在最远处时肌肉绷紧，刀尖一震，重心稳稳压在后腿，目光凌厉看向前方。
- Credits: 5 extra runs, 32 each (160). The balance first read 192 lower; that was display lag, only one 12c exists.

| Test | Term | Variant | Verdict | Grace's note |
|---|---|---|---|---|
| 04c | 燕子抄水 | description only | no | Unclear what it's for: the blade lightly drags across the tiles; doesn't look like the 04b move at all. |
| 11c | 月下无限连 | description only | OK | Moves are fine, but not as good as 11b (name + description). |
| 12c | 青莲剑歌 | description only | OK | Works from the description. Speed test (browser preview 1x, 1.25x, 1.5x): 1.5x is acceptable and usable. |
| 01d | 直刺 | 起 / 出 / 收 | better than 01 | |
| 08d | 白鹤亮翅 | 起 / 出 / 收 | better than 08 | The power comes through now; sped up it should look good. |
