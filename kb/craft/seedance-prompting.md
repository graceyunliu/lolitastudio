---
library_setting: any
---

# Seedance prompting (Dreamina and Atlas)

How Seedance wants to be prompted, from what has worked and failed in Studio. Sources: fight prompt test 1 (Nov 30, 2026), the AIGC 作业本 prompts in `fight-prompts.md`, 长风谣's S04 takes (Nov 28), `rules/models.yaml`, lessons L026, L032, L062 to L066, L073. The camera words themselves are cards in `techniques.yaml`; this file is about how a prompt is put together and sent.

## Where it runs

| Route | Models | When | How files come back |
|---|---|---|---|
| Studio on Grace's Mac (`lgc.py video`, provider dreamina) | the model in `DREAMINA_MODEL`, else Seedance 2.0 | production shots: logged in takes.csv, budget checked, masters sent from `refs:` | the clip lands in the project's `media/clips` |
| Dreamina website in Grace's Chrome (Claude in Chrome) | 2.0 Mini, 2.0 Fast, 2.0, 2.5, 2.5 Draft, Recreate | one-off tests outside a shot list | saved to Downloads; Claude needs that folder shared to file it |
| Atlas (`lgc.py video --provider atlas`) | seedance2, seedance25 | when Dreamina is down; costs dollars, not credits | the project's `media/clips` |

Credits per second are in `rules/models.yaml` (2.0: 17, 2.5: 37). 15 s on 2.0 is 255 credits. Lengths: 2.0 takes 4 to 15 s, 2.5 takes 4 to 30 s; Studio's minimum is 4 s, so a 2 s shot is made at 4 s and trimmed.

## References

- **Omni reference** takes many images (up to 50 on the website). They are numbered in upload order: the first upload is image 1. Name each one's job in the prompt: "图片1作为唯一人物参考（全身三视图），图片2作为脸部参考". Studio's Dreamina call writes these labels for you from the shot's `refs:` (one list, so the numbers can't drift; fixed Nov 28).
- **First frame or reference, not both meanings at once.** A turnaround or face sheet is a reference, never a first frame. If the prompt says "严格对齐图片1首帧构图", image 1 must be a real opening frame.
- On the website, typing "@" opens a mention menu. Plain "图片1" worked (test 1).
- **Storyboard frames are references, not first or end frames** (Grace, Nov 30). Stills never match each other exactly, and Seedance morphs or jumps to join them (S07 to S10, Nov 28). Give at most one first frame; name the other frames "动作和站位参考", and say what not to copy from them (FX trails, grain): "不要弧光特效，画质按首帧".

## Structure that works (test 1, Nov 30)

1. Identity lock: who image 1 and 2 are, then the costume, hair and weapon in the project's own words (bible, F11 five-field costume, F14 signature), then "全程不变脸、不换装、不改变身体比例".
2. One look paragraph: the project's palette and style block (`prompts.yaml`, `kb/craft/styles/`), with a job per colour.
3. Timed beats `【a-b秒】` of 1 to 2 s, each: camera (size, angle, move), then three to five named actions, then the effect and its direction, then a guard (stays visible, feet land, no jump in position).
4. Transitions written in as occlusions; wind-ups under 1 s; for a loop, the last beat back on the first frame.
5. For a sequence, the action chain once more at the end, joined by arrows.

Full examples word for word: `fight-prompts.md`.

- **A fast montage is written as timed beats, one beat per real shot, never as "one continuous take".** Nov 30 spear remake (`fight-prompts.md` 11): a 22 s, 17-beat Chinese prompt on 2.5 landed about 15 beats in order and on time; ChatGPT's English long-take prose for the same video gave about 7 events held 2 to 4 s each. To rebuild a reference, measure its cuts first (contact sheet at 4 fps) and give each shot its own window.
- **The text must describe the person in the image.** Describing a different character than image 1 (ChatGPT's prompt, Nov 30) made the text win: the reference girl was replaced by the described warrior.

## Group shots into one generation (default on Seedance 2.x)

**Rule:** the unit of generation is a group, not a shot. One generation covers one continuous stretch in one place and one light, written as timed beats, one beat per shot, cuts included. Length by model: on 2.0 up to 15 s (2 to 5 shots); on 2.5 up to 30 s, where batch 4 shows 11 to 14 shots in one generation (R20 雪夜婚礼 30 s, 14 shots; R21 24 s; R22 《枫桥决》 30 s, 11 shots, `fight-prompts.md` 12, 13, 16). Longer groups cost more per failed take (2.5 is 37 credits a second), so start a new place or a risky hero move as its own group. Inside a group the room, the light, the costumes and the voices stay the same across the cuts, and the edit cuts the group into its shots.

**Generate a shot on its own only when:**
- a line needs its speaker's face in lip sync (a `face` line, `dialogue-scenes.md` rule 1);
- it is the hero moment and needs a precise pose or framing the group would blur (the one hit, a reveal);
- it is in another place or time (a flashback, a cut to another room), or the light changes on purpose.

**How to cut a scene into groups:** split where the place, the time or the light changes, or before a solo shot; otherwise keep consecutive shots together up to the model's length. Shots under about 2 s (inserts, glances, a flash of memory) only exist inside a group: no model returns a 0.7 s clip. Send the same references (masters, set still or previs frame) with every group of a scene, and start the next group on the last frame of the kept one when the action continues (L063 chains).

**Evidence:** 长风谣 sword-dance test 1 (15 s, 11 beats, one generation: identity held, about 9 of 11 beats in order; L073); the spear remake (22 s, 17 beats, about 15 landed); Grace (Dec 2): "we had better luck doing one longer video of action that strings together a few shots". Against: 长风谣 S04's 15 s merged take broke when written as loose prose, so a group only works written as timed beats. Seedance 2.5 on Dreamina (baojun G02, Dec 4): 20 s, 21 timed beats of 0.3 to 1.6 s, two master sheets as the only references: all 21 shots came out in order as hard cuts, both armies stayed back, identity held; the file is 60 fps with 24 fps content. Dialogue: inferred from 长安有妖 (shots of 0.66 to 0.83 s inside a conversation, runs of 3 or 4 shots adding up to about 14 s); not tested on our own dialogue yet. Lesson L076.

- **A montage of places is one group per place** (武则天 edit, Dec 7: seven places in 7.4 s). Budget for it: seven places at the 4 s minimum is 28 s generated for 7 s used. 仙侠 / 武侠 music videos.

## Other formats that work (fight refs batch 3)

- **0.5 s beats, camera move first** (R10, Seedance 2.5): `a-bs，[named camera move]，[shot size]，[action with its physical feedback]`. The move's name is the first words of the beat.
- **A chain per segment** (R11, R12): two or three camera moves joined by arrows, then one action line (`贴地同步跟移→碰撞点极速推镜｜两人…`).
- **One anchor for the whole clip** (R16): name what the camera rides on for all of it (the hero's momentum, the one hit, or one continuous take) and describe how it moves with each action.
- **Storyboard image plus prompt** (R16): a five-shot board (景别 / 画面内容 / 机位 / 运镜 / 视觉基调) rendered as one image and sent as a reference with the prompt; reported as the most stable.
- **Live-action look (seen once, chenglou C01 vs C02, Dec 5 2026; Grace: "this new version came out better").** C01 read as game CG: full-screen orange fire as key light, three game skill names, glowing 刀气/剑气/残影. C02 changed only that, as one package: no game skill names (moves by description), no glowing effects (force shown by real sparks, debris, ash and cloth), moonlight as key with fire as a background light, and live-action words (实拍古装武侠电影, 真人演员实拍质感, 35mm, handheld on action beats only, shallow focus, skin texture and pores, sweat and soot). Mean saturation fell from 15.1 to 11.5. Not separated yet: which of the four did most. G04 kept two skill names and glow effects and still read fairly real under cool moonlight, so light colour is the first suspect. Prompts: `pipeline/projects/chenglou/structure/duel-chenglou-30s-prompt.txt` vs `-A-realism.txt`.
- **Moves: name plus description**, the tested wording in `fight-prompts.md` section 17. A name alone works only for famous game skills; power comes from 起 / 出 / 收; describe both fighters in every exchange. 2.0 Fast renders a game-CG look: use it to test motion, not the look. In a combo it follows the route and the camera but drops strike shapes and what is hit; 2.5 draws them (combo round 2, Dec 4). 2.0 Fast to check a route, 2.5 for the keeper.
- **No on-screen text**: the AI fight prompts add "画面不要出现字幕和文字". Titles and move names go on in the edit (`lgc.py card`).

## What it won't do

- **Micro-timings and numbers inside a beat** ("freeze 0.3 s", "30% transparent"): not followed. Beat windows in whole or half seconds are followed. Freezes, ramps, flashes and shake go in the edit (长风谣 plan, L071).
- **"Hold position"** freezes people stiffly (L032). Keep them on their side of the frame and ask for natural movement instead.
- **A long take written as loose prose**: 长风谣 S04's 15 s merged take (Nov 28) froze at the clash, lost both fighters in the trees and fused the blades. The same length written as timed beats held (test 1).
- Contact between blades or hands melts; hide it with a spark, a burst or a cut (`impact_burst`, `cut_on_action`).

- **Objects and compositions land; motion often doesn't** (spear remake, Nov 30): crescents, domes, a spear in the ground, a planet all came out as written, but a ground-skimming rush, a slide and "bursts out toward camera" came out held or still. Put the camera move first in a motion beat and keep its verbs physical.
- **Flash, smoke and other transition beats run long** (about 0.75 s for a 0.25 s window, Nov 30). Write them as short as possible and plan to trim in the edit.

## Faces

Face features and the fixed wording for a character's face: `faces.md`. How a face acts inside a clip:

- **Write the expression as a physical action at a time, not a mood** (seen once, baojun G02 and G03, Dec 4). The model plays faces calm in fights: in G02 her close-ups barely changed and the edit could only pick frames (`editing.md` 1b). G03 wrote 咬紧牙关, 瞳孔骤缩, 眉头一压, 嘴角绷紧, 鼻翼翕动, 下颌收紧 at times inside the beat and the faces changed (takes.csv); one take, confirm on the next. A close-up that must carry a feeling is its own short generation.
- **One face, several emotions** (seen once in live action; untested on Seedance). In the 戏中人 opera short one close-up of about 7 s carries 震惊 (a sudden freeze), 欣喜 (joy breaking in the eyes), 动容 (understanding what the other means), 决绝 (resolve). Grace likes it (Dec 7). To try: each step a timed beat inside one close-up, written as what the eyes and mouth do, enough seconds for all of them, generated alone. *Source: `sources/narrative-refs/20261207_mingxingnadianshi-*`.*
- **Describe the muscles, not the image of the feeling** (principle, Grace Dec 8). The model draws whatever the words picture: a poetic image ("light in his eyes") becomes a literal effect on the face. Write the feeling as what the brows, lids, eyes, mouth and jaw physically do, at a time. Then read the result as the viewer would, between these two people and from where the camera sits: the same muscle change can read as charmed or as leering, brave or as cruel. Choose the actions that carry the meaning the story needs. *Seen: 初见 T1, a bright-pupils, wide-eyes-and-grin look from above read 猥琐 to Grace. Eye test the same day (four 5 s runs, one change each, `testing /chujian/eyetest/`): the light line did not bring the sparkle back, but in a calm face it put round light blobs on his cheeks, so light words leak as light somewhere; the muscle wording (lazy lids, brow lifts a little, eyes narrow slightly, half smile) read relaxed and amused and was Grace's pick ("C feels the best"); B, C and D all passed her bar. One run each.*
- **Direct the eyes as a path** (Grace's pick, Dec 23; seen once, untested in our prompts). In one 14 s speech her eyes go down (remembering), away (what is hard to find in this world), up to him, wet, on the line about someone right in front of you, then down again. Write where the eyes are on each phrase; the look arriving is the moment. *`sources/narrative-refs/20261223_beicheng-old-lovers*` 18 to 32 s.*
- **Restraint: one thing moves, the rest holds** (Grace's pick, Dec 23). One tear takes over 2 s to fall while the brows and mouth barely change. Ask for one slow change and a still face. *`sources/narrative-refs/20261223_chengchengxiaolizi-*` 3.8 to 6.2 s.*
- **A feeling is a change: from A to B in one shot** (Grace's pick, Dec 23; also answers the "one face, several emotions" line above). Name the start state, the end state and what the eyes, brows and mouth do between, in about 6 s, with a slow push in. The reference prompts are poetic, and at least one missed: 失望落寞 asks for the smile to fade and she ends smiling. So keep their A to B shape and write the muscles. *`sources/narrative-refs/20261223_aiyishujia-*_notes.txt` (all eight prompts).*
- **A smile gets its meaning from what surrounds it** (Grace's picks, Dec 23). Fixed and unchanging while he says outrageous things, it is comedy (`sources/narrative-refs/20261223_chengzi-*` 2 to 11 s); arriving after a long silence on a bruised face, it is a threat (`sources/narrative-refs/20261223_yitianbugan-*` 20 s).
- **Calm or straining follows the character** (situational, Grace Dec 7). A calm face in a fast combo reads as mastery and ease (李白 in R29: never strained; the speed is in the cutting); a straining face reads as cost and stakes. Choose per character and beat from the character bible; neither is the default.

## What broke in the last duel (baojun G02, Dec 4), so the next duel prompt handles it
Seen in the take and the edit; each fix is untested until the next take is reviewed.
- Faces flat in every close-up: the section above.
- Her sabre straight in close-ups, though the words said curved: the master sheet's sabre is nearly straight (L080, L078). Fix the reference, not only the words.
- A dodge became a fly-over (she crossed him at 9.9 s): name where the attacker stays during the other's dodge (L081).
- The big ring went fully white for a moment (4.0 s in the cut): ask for a translucent ring that never fills the frame (半透明光环，不铺满画面，人物始终看得清).
- The two time-stops held faces that do not change: if a held beat is on a face, write the change inside it (from calm to 瞳孔骤缩 at the last half second), or hold on the weapons instead.

## One lever per beat (a principle, not a rule; Grace, Dec 19)

The feeling picks the craft choice; don't fight the model's defaults everywhere, only where the feeling depends on it. Take the lever from the beat card (quality-gates.md 2b) and write only that choice, plainly, in the shot's line: for example a long lens (85 to 135 mm) for an emotional close-up, because the model tends to give 22 to 35 mm, which flattens it. Do not add lens, light and angle to every beat: long prompts bury the one choice that matters. From: @花海 《浅谈ai剧的学习心得》 (Douyin, 4,010 saves; source note `kb/craft/sources/20261219_huahai-ai-drama-talk.md`). Grace, Dec 19: "I can imagine I will have these very, very, very long prompts." Untested as a format.

## Where everyone is and what they hold (any scene with people; Grace's picks, Dec 23)

Open a multi-shot prompt with a block that stays true for every shot, before the shot list:
- **Places:** who is left, who is right, who kneels or stands, who looks up at whom; what is behind them; where the door is, and that shots of the door are the reverse angle of the same room.
- **State carried over:** hair, clothes and wounds continue from the last shot, and nothing is added.
- **Props as a chain:** which hand holds it, when it leaves, and where it stays afterwards ("the gun stays on the floor and is not in his hand again"). Do the same for our glow: when it goes out, and that it stays out.

Then each shot: number and time, size and subject, action, face, sound, and what must not happen. Seen once, read from the maker's own screen; the finished video holds sides and props well. Untested by us. Full text: `sources/narrative-refs/20261223_sansanye-*_notes.txt`.

## Before sending

- Each still and clip at the project's frame shape (L064); the prompt says which side each person is on and which way they face (L066).
- One camera move per beat; the camera word from its card.
- Check the cost line Studio or Dreamina shows against the cap.
- Written or checked through the Seedance engineer card's five sources (L082).
- Every person's eyeline is written, above all in a still or held ending (L079). A look into the lens only when chosen on purpose for a villain or a power awakening (Grace, Dec 8; deck `look_into_lens`).
- Two armed people: each weapon's shape and each scabbard's state written (L080).
- Every reference image is one you want copied whole: its FX, props and grain come through (L078).
- No two people swapping places inside one clip (L081). Lock left and right in the shots where a swap is likely (the camera turns past them, they pass each other, an inverted dive); in the others name a dynamic camera angle (身后斜侧) and leave the staging free. Dec 7 A/B: the shots written as "机位在两人身后，女侠在画面左侧…" came out safe and flat; the free shots on the ring walls came out more original (Grace).
- Every move gets about the length it was seen working at (`fight-prompts.md` section 17, rule 8: a reference, not a minimum).
- Every opening in the frame (gate, window, door, ring) says what moves inside it; no large flat, still area unless the stillness is planned (`composition.md` "No dead areas").
- A spell or power shot writes the energy path: the starting pose, the continuous action, where the energy gathers, the path it travels, where it lands, and what the environment does in answer (an AI search summary, Dec 10, picked by Grace; untested; `composition.md`, "仙侠 scene types"). Not just "she casts a spell".
- One-off tests in a chat count too: same card, same list (L082).

## Self-check, then fix, then show (L082)

After the draft, the engineer reads it against every rule it used, then:
0. **Every fix names the failure it prevents in this shot.** A rule is a reason to check, not a reason to add a line: if the shot has no sign of that failure, leave it free. Added constraints cost originality (Dec 7 A/B: the checked prompt won overall, but the shots it over-specified lost what the first draft had; Grace: "absorb the good parts of version 1").
1. **Fixes on its own** whatever a written rule already decides: a missing line, a rule used outside its scope, a move shorter than its tested length, two rules whose priority is written. Lists the fixes in one line under the prompt, for information, not for review.
Reviewing a take checks quality, not only whether the prompt came through: body quality (day 1 or day 100: low centre, lean, force), whether each move is original, and the joins. One run per prompt cannot separate the prompt from the model's variance: the same unchanged shot can come out differently (Dec 7, the opening run).
2. **Brings to Grace only** what no written rule decides: two rules that pull opposite ways with no priority written, something untested that changes the result, and spend.
3. **Files her answer** as a scope or priority next to the rule it belongs to, so the same question never comes back.
A prompt for a long or costly run (2.5, or over about 300 credits) is also read by a second agent that did not write it.

## Tests

A test changes one thing against a baseline (the version it is compared with) and says up front what will decide it. Keep everything else the same as the baseline; a production-form prompt is compared with another production-form prompt, not with a stripped single-move test.
