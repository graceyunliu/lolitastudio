# S09 fight draft, Nov 30 (rules 1 and 9 test)

Draft only, nothing spent. Shot: S09, the shared hero move, 31.5 to 34.5 s, hits on the song at 32.4, 33.1, 33.9 s (beat-map rows 14 and 15).
Rules from kb/craft/action-principles.md: 1 camera anchor, 2 force at both ends, 3 the world answers, 8 one colour per force, 9 storyboard first.

## Camera anchor (rule 1)
Anchor: pair_center. The two turning back to back are the axis; the camera stays static, low, side-on from the south-east (shots.yaml), so the spin carries the shot.

## Storyboard (rule 9): Seedream in Dreamina
Correction (12:51): Grace's free pass is on Dreamina itself: Seedream 5.0 Flash, subscription bonus, Nov 11 to Dec 11, 1.5K only. It applies only with resolution 1.5K and the Unlimited switch on (the cost line then reads 0/image). At 2K it charges 6 credits per image.
Three 16:9 frames, one per hit. Reference images, uploaded in this order:
- 图片1 media/stills/S09_start_gpt1.png (ChatGPT still: camera, light, render look; the consistency anchor)
- 图片2 masters/swordsman-turnaround.png
- 图片3 masters/swordswoman-turnaround.png
- 图片4 masters/swordsman-face.png
- 图片5 masters/swordswoman-face.png
- 图片6 masters/killer-turnaround.png

Shared opening line for every frame:
以图片1为画面基准：同一机位（低角度、东南侧面）、同一竹林雪地空地、同一逆光与画质色调。男剑客的脸、发型、服装和直剑参照图片2和图片4；女刀客的脸、发型、服装和弯刀参照图片3和图片5，弯刀在她右手，刀鞘在左胯；蒙面刺客参照图片6。16:9，写实次世代游戏渲染，低饱和，无文字无水印。

- F1 (hit 1, 32.4 s): 两人背靠背开始旋转，女刀客的弯刀横扫，迎上左侧扑来的刺客的刀，刀刃相撞处迸出一团暖橙色火星；刺客身体向后折，脚下雪粉扬起。
- F2 (hit 2, 33.1 s): 旋转过半，男剑客的直剑扫出一道弧线，击中右侧两名刺客，刺客被击飞离地，雪粉炸开成扇形。
- F3 (hit 3, 33.9 s): 转满一圈，两人回到起始站位（他在画左，她在画右）；刺客撞进竹林，竹竿被撞弯，竹梢积雪成片倾泻，一圈雪雾和火星在两人周围落下。

Consistency check before anything else: run the stills check on F1 against 图片1 and the masters (faces, costume, sabre side, render look). If faces or costume drift, fall back to ChatGPT cards built from Studio.

## Seedance prompt: Dreamina, Seedance 2.0, 5 s, 16:9, omni reference (about 85 credits)
Refs in order: 图片1 S09_start_gpt1 (first frame), 图片2 to 图片6 the masters as above, 图片7 to 图片9 storyboard F1 to F3.

镜头：固定机位，低角度，从东南侧面拍，镜头锚点是两人背靠背的中心轴，全程不推不摇。慢动作。
【0-1秒】雪地空地中央，两人背靠背，男剑客在画左面朝左，女刀客在画右面朝右；蒙面刺客从画面两侧扑进来。
【1-2秒】两人同时开始转身（见图片7）：女刀客右手弯刀横扫，迎上左侧刺客的刀，刀刃相撞迸出一团暖橙色火星，刺客身体向后折。
【2-3秒】继续旋转（见图片8）：男剑客右手直剑扫出一道弧线，击中右侧两名刺客，刺客被击飞离地，雪粉炸开。
【3-4秒】刺客撞进竹林，竹竿被撞弯，竹梢积雪成片倾泻而下。
【4-5秒】两人转满一圈，回到起始站位，他在画左、她在画右（见图片9）；一圈雪雾和火星在周围缓缓落下，两人静止。
守则：只有这两位主角和刺客；脸、服装、发型、兵器与参考图一致；她的刀鞘在左胯；兵器不融合；无字幕无文字。

Why each line: force at both ends (rule 2) is the killers folding and flying; the world answers (rule 3) is the bamboo bending and the snow pouring; one colour per force (rule 8): warm orange sparks are the only warm note in a cold, low-saturation frame, the same warmth as the glow behind the bamboo.

## Edit
The model will not land the hits on 32.4, 33.1, 33.9. The Editor ramps the clip so the three contacts sit on those times (beat-map rows 14 and 15), freeze on the third.

## Seedream test, Nov 30 08:45 (Grace: use Seedream 5.0 Flash on Dreamina)
F1 made with Seedream 5.0 Flash, 6 credits, 16:9 2K, refs 图片1 to 图片6 in the order above (JPEG copies in media/upload/s09ref/).
Look and identity held: same render, palette and backlight as the ChatGPT still; both faces, hair, costumes and the killers read as the masters; her scabbard on the left hip, sparks warm orange.
Off: they are not back to back (she overlaps in front of him), and she strikes the killer on frame RIGHT, not the left one.
Fix for F2 and F3: say 背靠背、两人后背贴在一起 first, and name the killer's side once.

## Outcome log, Nov 30 12:20 to 13:26 (feed to kb and skills)

### What was made
| Frame | Tool | Settings | Cost | Verdict |
|---|---|---|---|---|
| F1 v1, v2 | Dreamina Seedream 5.0 Flash | 2K, Unlimited off | 6 credits each (12) | not used: not back to back, legs tangled |
| F1, F2, F3 (two options) | ChatGPT, Grace's Chrome, Free account | same chat, six refs uploaded once | free tier, no limit hit | **picked: F1, F2, F3 Option 2** |
| F1, F2, F3 | Dreamina Seedream 5.0 Flash | 1.5K, Unlimited on | 0 | comparison only |
Screenshots only so far; originals still in ChatGPT and Dreamina, to be downloaded to media/inbox/ as S09_hit1 to S09_hit3.

### Comparison (Grace's call, 13:11, and the redone review, 13:12)
- ChatGPT won as a set: same camera, look and render as the ChatGPT S09 start still; both fighters in lunges with eyes on their own blade or target; four legs readable. Weak: all three frames hold nearly the same pose (no mid-turn in F2), heavy grain in F2 and F3, a white arc FX trail in F2.
- Seedream: cleaner render and the best environment answer (bamboo bent, snow pouring in F3). Weak: two-person blocking (overlap, a third boot, head cropped), draws a hilt still in his back scabbard while he holds the jian (two swords; the turnaround master wears the jian on his back, so once drawn that scabbard must be empty), poses people to camera (F2: he looks into the lens, reads as a poster), and shifts the camera between frames.
- My first review picked Seedream for F2 and F3 because I checked only for errors (heads in frame, legs countable, no overlap). Grace caught it: in F2 he looks at the camera, so it is not a hit. Review fighting stills for action first (where the eyes, body and force go), errors second.

### Decisions
- Storyboard frames go to Seedance as **reference images only**, never first or end frames (Grace, 13:25). Mismatched first/end stills make Seedance morph or jump (Nov 28). One first frame at most (F1 or S09_start_gpt1); F2 and F3 named as "动作和站位参考", with "不要弧光特效，画质按首帧" so the model does not copy the FX trail or grain.
- Bamboo bending and snow pouring go into the prompt text, not the image.
- Mid-turn (F2) is described in words; no new image for it.

### Candidates for kb, skills and lessons (not yet promoted)
1. **Lesson candidate (fight stills check):** a fight still passes only if the eyes and body go toward the target or the blade's path; nobody looks at the camera except in a held 亮相. Owner: Script supervisor, stills check. Fits action-principles rule 2.
2. **Lesson candidate (storyboards as refs):** storyboard frames are references, not first/end frames; at most one first frame per clip.
3. **Tool note:** ChatGPT image for two-person action and for matching ChatGPT-made stills; Seedream Flash (free at 1.5K with Unlimited on) for environment variants and quick looks. Check the cost line reads 0 before generating.
4. **Prompt pattern that worked in ChatGPT:** upload base still plus masters once, say "用第1张图作为画面基准", give each person's side, facing, weapon hand and "两人的头都完整在画面内、四条腿分开清楚可数"; later frames in the same chat as short follow-ups ("保持同一机位...这是第二下重击").
5. **Skill update (lolitagc-production-process, produce gate):** add the storyboard step for fight shots (rule 9) and the reference-only rule; ChatGPT on the Free account works through Claude in Chrome (upload by file input, no cards from Studio yet, so the stills must still be ingested).

### Files and stills check, 13:55
- Originals saved by Grace from ChatGPT into the project folder, moved to media/inbox and ingested: media/stills/S09_hit1_gpt1, S09_hit2_gpt1, S09_hit3_gpt1 (Option 2), S09_hit3_gpt2 (Option 1). Duplicate download in _to_delete/s09-storyboard-2026-11-30/.
- Ingest slip: `lgc.py ingest <id> <key>` files **every** inbox image under that key, so all four first landed as S09_hit1_gpt1 to gpt4. Renamed by hand and takes.csv fixed. With several images named by shot, run `lgc.py ingest <id>` with no key (files each by its own name). Candidate note for the production-process skill, section 3.
- Stills check: structure/stills-check-2026-11-30-S09.md. All three picks KEEP; approval is Grace's.

### Prompt v2 written into shots.yaml, 14:05 (not sent)
- S09 `refs`: the four character masters, the killer master, then S09_hit1_gpt1, S09_hit2_gpt1, S09_hit3_gpt1 as references with Chinese notes. The road-A set ref is dropped (the first frame carries the clearing). Upload order checked with videogen.dreamina_images: 1 S09_start_gpt1 (first frame), 2 to 6 masters, 7 to 9 storyboard.
- `motion_prompt`: reference-only line, identity lock (his back scabbard empty), look line, static low side-on camera anchored on the pair's centre, five 1 s beats, guard (heads and four legs whole, eyes on blades and opponents, never the camera). v1 kept in `notes`.
- Make: Studio, Dreamina, Seedance 2.0, 5 s from S09_start_gpt1, about 85 credits (about $0.28). Waiting for Grace's yes.

### Prompt v3 by the Seedance engineer card, 14:20 (not sent)
Grace, 14:13: "did you use our kb ... or pull our seedance engineer in". v2 used seedance-prompting.md, action-principles.md, shots.yaml and the beat map, but skipped the seat's five sources. Running the card's list changed:
- L071: v2 asked the model for slow motion; fight shots get normal speed, ramps and slow motion in the edit. (Conflicts with L002 "ask for slow, deliberate motion"; for fights L071 wins. Worth a note on L002.)
- L073: named moves per beat, a wind-up under 1 s, the move chain at the end, back on the first frame's positions.
- L013, L014: each character's costume and signature written out. `bibles/` is empty, so the words come from source/changfengyao-casting-kit.md Messages 4 and 5 (the turnaround prompts); killer from project.yaml's master note.
- Look: the 画质 from Message 1 (no grain or haze, snow keeps detail, no gold rim light, no light pillars, no glow), and a job per colour (his terracotta, her sage, the sparks the only bright warm).
- Test 1 (fight-prompts.md): the big final effect came out soft. If the third hit is soft here, give it its own short shot (L073).
Lesson candidate: before any video prompt is sent, it is written or checked through the Seedance engineer card's five sources, not from memory of one or two kb files.
Gaps for Grace: `bibles/` has no files (costume lines live only in the casting kit); project.yaml has no `look:` palette line.

### S09_v1, sent through Studio 14:57, downloaded about 15:03
- Route: Studio's own estimate and spend (the Make clip path), so Studio's prompt is the one used: motion_prompt v3 plus the sound line; Dreamina's labels for images 1 to 9 come from `refs:` notes. jobs.jsonl logs the full prompt and the nine images. 85 credits quoted. keeper_still set to S09_start_gpt1.png first (takes.csv keeper yes, Nov 28).
- Frame sheet: media/qc/S09_v1_sheet.jpg (4 per second).
- What held: same faces, costumes, look and light the whole way; static camera; hit 1 (her sabre on the right-hand killer, a big orange spark) and killers flung on the right; the last second returns to the first frame's positions (L073), so S10 can chain.
- What did not: the white arc trail from storyboard frame 2 came through although the prompt said not to copy it (refs win over a "don't copy" line: a frame with an FX you don't want should not be sent); two killers fill the frame in the foreground at about 0.75 s; the turn happens with the two of them apart (3 to 4 s), not back to back; bamboo bending and snow pouring are weak (snow puffs at the edges only); all the hits land on the right-hand side.
- Next options: (a) edit: use 1.5 to 3 s for the hits and 4 to 5 s for the 亮相; (b) v2 without storyboard frame 2 as a reference and with "背靠背贴紧旋转"; (c) the third hit as its own short shot (L073).
- Grace, 15:04, on v1: the spin looks staged; in a real fight there is no reason to turn a full circle for nothing. The full turn came from planning (end where we began, so S10 chains and the cold open loops), not from the fight. Candidate for action-principles (fits rule 7, moves with a purpose): every move answers an attack or is carried by a force; a move made for the shape of the shot reads as choreography.

### Options A and B, 15:27 to 15:55 (Grace: try 1 and 2 and compare)
- Key frames from the same ChatGPT chat (free): media/stills/S09_optA_gpt1 (she blocks a heavy chop and is turned by it, he turns with her and cuts the killer coming at her back; a sheathed hilt shows on his back), S09_optB_gpt1 (both cut outward at once, sparks both sides). Sheet: media/qc/S09_optAB_keys.jpg.
- Prompts: structure/S09-prompt-optA.txt, S09-prompt-optB.txt (v3's identity, look and colour lines; one key frame as the only action reference; no arc FX; "the half turn is carried by the chop's force, not performed" in A). Refs: 5 masters + the key frame; start S09_start_gpt1.
- Sent through Studio, Seedance 2.0 on Dreamina, 5 s, 85 credits each (about $0.13 each at the new $0.0015 per credit). A at 15:32:19, B at 15:32:54. shots.yaml S09 now holds B's prompt and refs (the last sent); backup _to_delete/s09-storyboard-2026-11-30/shots.before-S09-optAB.yaml.
- B came back first as S09_v2 (sheet media/qc/S09_v2_optB_sheet.jpg): killers close from both sides (0 to 1.5 s), both cut outward together at about 1.5 s with a spark on each side, both killers flung, bamboo poles fall across the frame, killers lie in the snow; the pair hold the outward pose from about 2.5 s to the end (good as a 亮相 or freeze, stiff if played long). No arc trail. Again two killers fill the foreground early (0.5 to 1.3 s), and the two stand side by side more than back to back.
- A (expected S09_v3) still rendering on Dreamina at 15:55, no errors.
- Job cost line: one S09 row in jobs.jsonl shows est 0.2833 although the estimate said $0.13; check the logged cost after A lands (the server process may hold the old rate until restarted).
- A finished on Dreamina but Studio marked the job stuck ("still no result"); downloaded by hand from the canvas at 16:25 as media/clips/S09_v3_seedance_dreamina.mp4, sheet media/qc/S09_v3_optA_sheet.jpg, takes row added by hand. Backlog note: Studio's poller can miss a finished Dreamina job when two run on the same canvas.
- A (S09_v3): the killer raises a chop (1 to 1.5 s), big spark as she blocks (about 1.5 s), the swap at 1.75 to 2 s is a blur of overlapping bodies (her face briefly to camera), then he cuts the killer at the right who is flung, killers end on the ground; final pose her left facing left, him right facing right, backs together. Foreground killers cover the edges longer than in B. A sheathed hilt shows on his back again (came from the key frame). If A is picked, S10's locks (him frame LEFT) must flip.
- takes.csv S09_v2 cost set to 0.1275 (85 credits at the new rate); Studio had logged 0.2833 at the old rate. Check where the old rate is still read (server process started before the change?).

### Decision, 16:26
Grace: B is usable. S09 keeper_clip = S09_v2 (option B), status clip_ready, takes.csv keeper yes. Edit plan: use about 1.2 to 3 s, put the outward cut on the 33.9 s hit, freeze or hold the 亮相 after (L071, L072). S10 chains from S09_v2's last frame; facings unchanged (him left, her right).
Learnings to promote once the cut is in: (1) every move needs a reason in the fight; no move made for the shape of the shot (Grace 15:04); (2) a reference frame carries its FX and props into the clip even with a "don't copy" line, so send only frames you want copied; (3) a swap of two bodies in one clip blurs; split it into two shots; (4) Studio's poller can miss a finished Dreamina job on a shared canvas.

### Promoted, Dec 2 23:30
Learnings above became lessons L077 (a reason for every move), L078 (references carry everything; storyboards as references), L079 (eyelines; action before errors), L080 (weapon shapes and scabbards), L081 (no swaps inside a clip), L082 (prompts through the Seedance engineer card); L002 got a note (fights: L071 wins). Also in kb/craft/action-principles.md rules 2 and 7, seedance-prompting.md 'Before sending', and the Script supervisor and Seedance engineer cards.
