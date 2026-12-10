---
library_setting: any
---

# Camera moves (运镜): rules, prompt writing and the test log

The moves themselves are cards in the technique deck: `techniques.yaml` (readable page `techniques.md`), one card per move with every alias and every prompt example from the posts. The six lists that used to be here (16-move vocabulary, eight director moves, AIGC advanced moves, 100 moves part 1, AI 漫剧 15 moves, 24 漫剧 moves) and the director's vocabulary were deduped into it on 2026-11-29 (59 cards from about 120 entries; the old page is in `lolitagc/_to_delete/kb-camera-dedupe-2026-11-29/`). Find a move: `python3 pipeline/tools/techniques.py find 甩镜`. **All moves are untested unless a card or the test log below says otherwise.**

## Rules

- One move per shot; one peak move per video.
- Lock `camera_move` at script approval with direction, speed, start and end framing, and invariants.
- Default to Static. Lip-sync shots stay Static or a very slow Dolly In so the camera doesn't fight the mouth.
- Spell the move out: "slow dolly in from medium to close-up, she stays kneeling", never just "Dolly In".
- Zoom and Dolly In are different (background perspective). Models blur them; check in clip QC.
- Arcs over about 90° need a side or reverse plate of the set first, plus an end frame showing the final background. One plate doesn't cover what an arc reveals.
- Long takes: split into segments, end frame of N = start frame of N+1, cut on the move.
- Speed ramps and shake: do them in the edit, not in the prompt.
- Never cross the axis in a third-person scene. Check any arc against the room's 180° line.
- Coverage order for a scene with dialogue or action (AIGC爱好者 "好莱坞六大分镜体系", 2026-11-30, `sources/20261130_aigc_haolaiwufenjing_01.jpg` to `_06.jpg`): master shot first (whole space and blocking), then shot / reverse shot on the 180° line, beat-by-beat breakdown for fights, POV chains for suspense; a one-take replaces the master only when the path is planned.
- Keyword stuffing doesn't fix stiffness. In EXP-003 the stiffness came from blocking, emotion arcs and continuity, not missing camera words.

## Prompt order

Scale → angle → lens → depth of field → direction → speed → start and end framing → foreground or light interaction → invariants.

> Medium shot, low angle, 50mm, shallow depth of field. Camera moves backward at his walking speed, then stops abruptly when he stops. His face stays sharp and evenly lit by daylight. Armor, cloak and topknot stay unchanged.

**Speed words (the useful extra):** 极慢速度 / 极其缓慢 (compressed, ritual) · 缓慢速度 / 慢慢移动 (lyrical, gentle) · 中等速度 / 匀速移动 (neutral) · 快速移动 / 高速运动 (tense, exciting) · 急速晃动 / 剧烈晃动 (extreme chaos). Put one in every camera sentence.

**Prompt template from the post:** 镜头动作 + 主体动作 + 运动方向 + 速度 + 结束状态. Example: 镜头从人物侧后方缓慢绕到正面，与人物保持相近距离，最后停在正面中景。 (Matches Grace's Eigen camera sentence: start, path, speed, end.)

Note for Eigen: the earlier test log says not to write 无人机 (L047); describe the rise instead.

## Lens table

| Framing | Lens | Note |
|---|---|---|
| Wide | ~35mm | Avoid ultra-wide indoors; distortion worsens room proportions |
| Medium | ~50mm | |
| Close-up | ~85mm | Shallow depth also gives the model less background to get wrong |
| POV | one human-eye lens, ~35mm (16mm for exaggerated body POV) | Macro or 85mm stops it feeling like a body |

Lighting note: backlit doorways blur faces. Light a character's face front or side as soon as they clear a door, unless the face is meant to stay hidden.

## Shot size and angle vocabulary (reference)
*From: 小红书 小江想做短视频 "导演运镜术语", 2026-11-13. The moves from the same post are cards in the deck.*

- **Shot size:** 特写 (emotional outburst, secret revealed) · 大特写 (eyes, lips, fingers: standoff, a clue) · 中近景 (daily talk, warming) · 中景 (two people) · 全景 (entrance) · 远景 (lonely walk, mood) · 超远景 (epic scale) · 过肩 (dialogue, confrontation) · 主观 (POV) · 低角度 (power, threat) · 高角度 (smallness) · 鸟瞰 (overview).

## Test log

Every row so far is **Eigen only** (eigen_h3, text-to-video, no start frame). These results don't carry over to Wan, Kling or Seedance: test there separately before relying on them. The prompts that worked are in `pipeline/projects/linu/shots.yaml` (K01 to K10) and `pipeline/projects/lenggong/source/eigen-cold-palace-cat-20-shots.md` (camera table). The matching Eigen rules are L034 to L042 and L044 to L054 in `pipeline/rules/lessons.yaml`. Flythroughs have their own page: `flythrough.md`.

| Date | Move | Engine | Shot | Result | Clip |
|---|---|---|---|---|---|
| 2026-11-22 | 侧面跟拍 (side tracking) | Eigen H3 | linu K01, cat along a corridor | Did the move; Grace kept it | K01_v1_eigen_h3.mp4 |
| 2026-11-22 | 背后跟拍 (follow from behind) | Eigen H3 | linu K02, cat through a moon gate | Did the move; kept | K02_v1_eigen_h3.mp4 |
| 2026-11-22 | 推镜 (dolly in) | Eigen H3 | linu K03 | Kept. On its own it reads as zoom; overused in lenggong v1 | K03_v1_eigen_h3.mp4 |
| 2026-11-22 | 拉镜 (dolly out) | Eigen H3 | linu K04 | Kept | K04_v1_eigen_h3.mp4 |
| 2026-11-22 | 摇镜 (pan) | Eigen H3 | linu K05 | Kept | K05_v1_eigen_h3.mp4 |
| 2026-11-22 | 上摇 following a gaze | Eigen H3 | linu K06; lenggong L08 v2 | Kept; L08 v2 moved clearly (v1 barely) | K06_v1, L08_v2 |
| 2026-11-22 | 升镜 (crane up) | Eigen H3 | linu K07; lenggong L17 v2, over the palace wall | Kept. L17 v2 held the architecture all the way up, the best shot in the film | K07_v1, L17_v2 |
| 2026-11-22 | 降镜 (crane down) | Eigen H3 | linu K08; lenggong L01 | Kept | K08_v1, L01_v3 |
| 2026-11-22 | 环绕 ≤ 90° (arc) | Eigen H3 | linu K09; lenggong L19 v2 | K09 kept. L19 v2: the arc barely showed in a close-up | K09_v1, L19_v2 |
| 2026-11-22 | 主观视角 (POV, animal) | Eigen H3 | linu K10; lenggong L03 v2 (cat), L15 v2 (her) | Kept; L03 and L15 moved clearly (v1 static) | K10_v1, L03_v2, L15_v2 |
| 2026-11-22 | Window frame, fixed (隔着窗格看进去) | Eigen H3 | lenggong L18 v2 | Lattice framed all four sides, snow in front; held still at the end | L18_v2 |
| 2026-11-22 | Static, lots of fixed + push/pull in one film | Eigen H3 | lenggong v1, all 20 | Film read as static: 7 clips barely moved, most others only changed scale. Fixed in v2 by a camera pass (see L034) | L01_v1 to L20_v1 |
| 2026-11-23 | 背后跟拍 a bird through a flythrough (gap, bank, near objects, rise) | Eigen H3 | feixing F02 round 1 vs round 2 | Round 1 (steady straight flight, plural houses) flat, repeated, cut from canal to street. Round 2 (chase a swallow, through the water gate, bank left, laundry and pavilion passing close, rise over eaves) much better (Grace). See L042. The FPV-structure B versions are still to compare | F02_v1, F02_v2 |
| 2026-11-23 | 背后跟拍 a small guide in a flythrough (a swallow, a drifting boat) | Eigen H3 | feixing F02 v2, F06B | Kept; the two best flythroughs. A big guide (N01 to N05: hawk, 飞天, sky lantern, maple leaf) sat centred and hogged the frame instead (L049) | F02_v2, F06B_v1, N01_v1 |
| 2026-11-23 | 俯冲 through a cloud hole (一头扎进云洞) | Eigen H3 | feixing F01 v2 | Did the dive; a real close pass by the cliff temple | F01_v2 |
| 2026-11-23 | 侧身转弯 (bank) | Eigen H3 | feixing round 2, several shots | No bank showed in any clip (L050) | F01_v2, F02_v2 |
| 2026-11-23 | 盘旋上升 (spiral up) | Eigen H3 | feixing F02B | No spiral; flew straight at the pagoda (L050) | F02B_v1, F02B_v2 |
| 2026-11-23 | 侧面横移 with three named layers (近处飞快, 中间慢慢, 远山几乎不动) | Eigen H3 pro | feixing F05 | Parallax worked as written; in 9:16 shows a narrow strip | F05_v1 |
| 2026-11-23 | 降镜 down a waterfall (立轴) | Eigen H3 | feixing F05b | Feels wide; horizon lost early; the same tier repeated down the cliff | F05b_v1 |
| 2026-11-23 | FPV drone structure (第一人称无人机穿越飞行 first, drone as subject, lens line) | Eigen H3 | feixing F02B, F02E, F06B | Moved harder; drifted to 3D, ended on a frame-filling landmark, lens spray as bubbles. English no better | F02B_v1, F02E_v1 |

## Note: two more camera references (2026-11-26)
- 小土豆 "镜头语言图鉴": angle (low, high, eye level), shot size (大远景 to 大特写) and composition (三分法, 中心, 引导线, 框架式, 前景遮挡, 留白) sheets, each with lens, distance and the feeling it gives; summary line "镜头不是记录画面，而是在控制观众情绪". Sources: `sources/20261126_xiaotudou_jingtou_01.jpg` to `_04.jpg`.
- 微芽AI "漫剧运镜提示词": the 8 basic moves (全景, 中景, 近景, 特写, 推, 平移, 仰拍, 希区柯克) with the formula **[景别] + [运动方式] = [结果]**, e.g. 全景 + 推镜头 = 聚焦主要特征. Sources: `sources/20261126_weiya_yunjing_01.jpg` to `_06.jpg`.
