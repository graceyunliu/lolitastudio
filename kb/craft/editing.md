# Editing (after the clips are generated)

How to cut, pace, join, grade and check Grace's films. The Editor seat reads this at the edit gate. Rules marked **proven** come from Grace's own productions (and live in `pipeline/rules/lessons.yaml`); everything else is from saved posts and is **untested** until a test log line says otherwise.

**Techniques are vocabulary, not defaults (Grace, Dec 6 2026):** "There's no universal default; they should be well versed in the common transition types and propose the one that fits the story at hand." The same for music and silence moves: know what can work and propose it for the piece. Transitions, sound moves and inserts live as cards in `techniques.yaml`, each with where it was seen.

## The edit, in order (Nov 30, 2026)
*Formalised from the jiuweihu4 dry run, Grace's notes and TikTok's autocut. Studio runs it (spec: `pipeline/docs/specs/auto-edit-2026-11-29/ux-spec.md`).*

0. **Inputs:** the kept clips, the song section, a one-line project direction, the format and style.
1. **Measure** the clips and the song (beats, half-beats, loudness).
2. **Repair pass** (section 0b): trim, then hide, then bridge.
3. **Plan** (section 0): feeling per section, placed on the song, moves from `techniques.yaml`, one signature, one exploration.
4. **Grace approves the plan.**
5. **Auto-cut:** build, score, team review, revise, three rounds at most.
6. **Grace reviews:** markers, 👍 👌 👎, notes at a time.
7. **Revise on notes**, asking once if a note is for this film, this style or always.
8. **Lock:** export check, verdicts, edit log, scores.

Planner rules: no song, no final cut; shots start on a beat or half-beat (for vocal songs, on the singing) and last whole beats (about 6; from 1 when the music pulses, up to 16 for a slow song when something moves inside the shot); the cutting rate follows the loudness (faster when loud, longer when it softens) and the first big effect lands on the music's entrance; one look per film, a change of tint only to mark a section; lyrics on screen line by line when the song has them, and a new line can bring a new shot (mv-edit-study-2026-11-30.md); the biggest image on the loudest stretch; no hook unless the direction asks; transitions of 1 to 2 beats that connect images (shape dissolve, light leak, match, occlusion) before white flashes; inside shots, the signature once and at most one more effect per section; repairs first; normal speed unless a ramp serves the feeling; the direction can bring in moves the style is unsure about, for this film only; one shot, one state (it moves the whole time or holds the whole time); say each thing once and end once.

## 0. Edit plan (before the first cut)
*From: Grace, 2026-11-29. Every edit starts with a plan, so no two films get the same effects by habit.*

The Editor writes `structure/edit-plan.md` before any `edit.yaml` or `montage.yaml`. The Creative director and Cinematographer read it; Grace approves it (the last line). No cut until it is approved.

1. **Story.** Read the treatment and the beat map. One line: what the film is about and what the viewer should feel at the end. Where the peak is (the song's peak).
2. **Material.** Watch every keeper frame by frame (a contact sheet every 0.5 s). Per clip: the usable range, the best moment (with its time), the dead parts, joins already inside the clip (occlusion, match), and flags (missing shots, story gaps).
3. **Feeling per section.** Name the feeling of each section and pick its recipe from section 1.
4. **Edit style and signature.** Pick the style (straight and painterly with section 2's rules, or a montage) and say why. Pick **one signature move** for this film; check the edit log below and do not reuse the last film's signature. List the techniques per section with the reason for each, and the techniques ruled out.
5. **Gaps.** What the material cannot do. Send it back to the beat plan or ask for clips; do not paper over it with effects.
6. **Length and sound.** Target length, the song section, the tempo.

Last line of the plan: `Approved by Grace: <date>` (or `not yet`).

## 0b. Repair pass (before the style moves)
*From: Grace, 2026-11-30: "our goal isn't to retain every second of video generated, it's to create a good finished product."*

The edit's other job is to hide what generation got wrong inside a scene, so the viewer never notices it. (A cut between two different scenes is meant to be seen; that is not a flaw.) Before choosing style moves, the Editor runs a repair pass:

1. **Find.** Look at every join between two shots of the same scene at frame level (a few frames before and after the cut), and at the end of every long clip, where drift collects. `tools/analyze.py` points at dead stretches and sudden jumps; the eye finds drift, identity changes and geometry changes. The flaw list is in `techniques.yaml` (`flaws`): drift, background drift, join mismatch, hidden jump, scene geometry, identity change, contact break, physics oddity, dead stretch, story gap.
2. **Trim first.** Drop the frames where the flaw shows, even if the shot gets short (`trim_to_clean`).
3. **Then hide.** Crop it out of frame, cut on the action, cover it with an occlusion, a whip, a flash or a light wipe, or freeze before it breaks (`python3 pipeline/tools/techniques.py repair <flaw>` lists the moves).
4. **Then bridge.** A cutaway from the same place, or a match cut, when the two sides of a join won't meet.
5. **Say what can't be fixed.** A story gap or a flaw that fills the shot goes back to production as a regeneration, with the shot and the flaw named; the edit does not paper over it with effects.

Write each repair on the segment (`repair:` in montage.yaml: the flaw and what was done), so the team review can check it and the lesson can be learned.

## 1. Decide the feeling, then the rhythm
*From: 森漫AIGC "剪辑节奏×情绪" mind map (2026-08-31). Source: `sources/20261126_senman_jiezou_01.jpg`.*

- **Rhythm = how time is spent + how much information + where the emotion is going.** Viewers feel the change between tight and loose, not speed itself. Good rhythm breathes, has a focus, and has a peak.
- **What sets the rhythm:** shot length (shorter = faster) · cut frequency · camera speed inside the shot · how much is in the frame · where the music beats fall · sound effects and silence (silence is rhythm too).
- **Tempo and feeling:** fast = tension, excitement · medium = natural, clear storytelling · slow = immersion, restraint, loneliness, sorrow. Holding back then releasing lands best.

| Feeling | Recipe |
|---|---|
| tension | short shots + fast cuts + strong beats |
| tenderness | slow cuts + soft movement + white space |
| sorrow | pauses + empty shots (空镜) + quiet music |
| thrill (热血) | cut on the beat + match the action + build |
| suspense | delay the information + eyeline lead + sudden cut |
| romance | breathing rhythm + detail close-ups + gentle transitions |

- **Structures:** steady → speeding up → climax · fast → slow (loss, aftertaste) · slow → fast (anticipation) · alternating (contrast) · repetition (a motif to remember).
- **Working order:** set the emotion first, then the rhythm · lay the music first, then find cut points · give important information time on screen · set up before a peak, let it land after · never fast the whole way; leave breathing room · rhythm serves content, not show-off.
- **Mistakes:** fast cuts ≠ good rhythm · cutting on the beat ≠ emotion delivered · a full frame ≠ information · constant high intensity = fatigue.
- **One line:** shot length sets the body feel, sound level sets the mood, rhythm change sets the emotional curve.

**Rules an editor gives an AI cutter** (楊凡SuperAI "AGI 来了，剪辑师还能活多久？", 2026-11-28, 298 likes, 234 saves; sources `sources/20261130_yangfan_jianjishi_01.jpg` to `_09.jpg`; untested):
- **One shot, one state:** if it moves, it moves the whole time; if it holds, it holds. Trim off the start-up and the slow-down.
- **Music first, key shots on its turning points** (matches the planner rules above).
- **Sound leads picture by 0.3 to 0.5 s** (J-cut). Applies when the film carries its own sound; most of Grace's songs are added at posting.
- **Say each thing once; end once.** No second ending.
- When the same image was shot several times, prefer the last two takes (live footage; for AI clips the equivalent is the newest keeper).
- His numbers: the AI picks 70 to 80% of usable shots; his final was 26% shorter than the AI's rough cut (196 s to 145 s). What he cut was rhythm and imprecise shots. The rules were collected one film at a time from his own corrections, which is what Studio's notes and verdicts do.

For Grace's quiet 古风 films: mostly slow and medium, one release per film, empty shots and silence for sorrow, and the peak earned by a held shot before it.

## 1b. Faces the model played flat (proven once, Dec 4)
*From: baojun desert duel v1 to v3. Grace, 05:36: "her expressions look kind of dull... feels slow every time it's zoomed on her". Lesson L084.*

- Video models play faces calm in fights; the edit cannot add acting, it can only choose frames.
- Watch each close-up at 8 frames a second and mark the frames where the face changes. Keep those; drop the rest even if the shot gets very short.
- No slow push (`breathing_push`) on a flat face: it stretches the dead frames and reads as slow. Instead freeze on the changed frame (`time_freeze`, clip sound out) and release with a punch or a hard cut into the next action.
- End once, on the strongest image. A quiet face after the payoff is a second ending.
- If the face is still flat, it goes back to production: regenerate the close-up solo with the expression written as physical action (seedance-prompting.md, Faces in fights).

## 2. Joins between clips (proven)
Straight cut by default. Blend (dissolve, or fade through white when both sides are bright or misty) only where place, time or shot size jumps and no person is the same size in both frames. Never blend a continuation, two shots of one person at similar size, or a look answered by a look. Fade to black only at the end. No wipes, slides, zooms, shakes or flashes on a calm painterly film. An effect between clips can't land on an event inside a clip. Full rule and the jiuweihu2 numbers: lessons.yaml (joins rule, 2026-11-23). Check joins with `lgc.py joins` before cutting.

## 3. Transitions built into the shots (plan at the beat stage, not in the edit)
*From: 技镜AI教学 "AI漫剧转场提示词大全", 8 pages, ~100 transitions (2026-08-16, 263 saves). Sources: `sources/20261126_jijing_zhuanchang_01.jpg` to `_08.jpg`.*

An AI clip can't be dissolved into something it doesn't contain. The strong transitions are designed into the end of one clip and the start of the next: the edit only joins them. Useful families for Grace:

- **Occlusion (遮挡):** a sleeve, hand, door, curtain, falling snow, mist, petals or paper fills the frame at the end of clip A; clip B starts behind the same thing. E.g. 衣袖拂过转场, 门框隔景, 雨幕遮挡, 花瓣飘落, 迷雾吞没, 窗帘拂过.
- **Match (匹配):** same shape, color or position across the cut. 遮挡物匹配 (a red lantern fills the frame, then a red city gate in the same place), 图形匹配, 动作匹配 (a swing of the sword continues in the next place), 视线引导 (she looks up; the next shot is what she sees).
- **Camera-move carries over:** push in to the eye then out of a new eye, rise and descend into a new place, pass through a doorway (穿廊长镜).
- **Light and atmosphere:** flash of lightning, sunrise flare, candle blown out, fire filling the frame.
- **Time (时空流变):** same framing, the seasons or the city change (四季变迁, 昼夜流转, 岁月蒙太奇: the same person young to old); 记忆闪回 (edges warm and blur).
- **Sound first (声音先行):** the bell or whisper of the next scene starts under the end of the current one (an edit-only transition: J-cut).
- **Openers:** 背影揭面 (back to camera, slow turn), 瞳眸苏醒 (closed eyes snap open), 重门启幕 (doors pushed open, light floods), 雨幕登场, 高台俯临.

- **Done in the edit, not the shot** (cards in `techniques.yaml`; first listed in the 24 漫剧 moves post): 回忆叠化 (crossfade), 碎片闪回 (a run of 0.3 s pieces with grain), 暗角收缩 (vignette closing at the end), 诺兰式 time play (speed ramp and reverse). All runnable with `pipeline/tools/ff`.

Formula from the post: **[A's ending element] + [shared shape, color or movement] + [B's opening]**. Write both halves into the two shots' prompts.

## 4. Grade (look of the edit)
*From: 小土豆 "镜头语言图鉴" color grading sheet (2026-07-22, 1,455 likes, 1,530 saves). Sources: `sources/20261126_xiaotudou_jingtou_01.jpg` to `_04.jpg`.*

| Grade | Main and support | Use |
|---|---|---|
| 暖色调 | gold #D99B52, #E8C98A, green #6B7B45 | love, memory, healing |
| 冷色调 | blue #425A72, grey #78889A, #30343A | parting, war, oppression |
| 低饱和电影灰 | grey #8C8F94, muted green #A1A69A, #4A4D44 | realism, drama |
| 高饱和 | green #4CAF50, sky blue #2E86C1, yellow #FFD244 | youth, fantasy |
| 暗黑电影色 | dark blue #1B2A36, deep grey #2C2F36, black #0E0F12 | crime, horror, suspense |
| 青橙色 | teal #1E6F7A, orange #F49A44, #F7C38A | blockbuster, action |

"Color isn't decoration, it's emotion." Genre LUT starting points (可乐 "做漫剧要练到什么地步", 2026-11-19, `sources/20261130_kele_manju_01.jpg`): 古风 warm yellow, 玄幻 cool blue, 都市 film. For Grace's films, grade to the project's chosen palette (`../shenmei/palettes.md`), and match all clips to one look before adding effects.

**Night scenes (Dec 4 to 5):** `film_hard` plus a vignette crushed a moonlit desert to near black (baojun G02). `teal_gold` is no fix either: on Seedance's moonlit blue it pulls blue out of the highlights and saturation down, so the night turns grey-green and reads darker though the brightness barely moves (baojun G04 v2, Grace 02:18: "为甚看起来还是很暗"). When the clip already carries the project's palette, use no look: contrast 1.0, saturation 1.0, grain 2 at most, no vignette, and compare RGB means against the source on a few frames before sending (G04 v3 matched within a few points). Output size follows the source: Seedance 720p clips render at 720x1280; no upscale to 1080 (Grace 02:18: "原视频720就够清晰了"). A grade is chosen per film from its light, never carried over from the last film (L083).

## 5. Automate the boring parts, never the judgment
*From: Gali先生 "Codex 剪视频，不是让 AI 瞎剪" (2026-07-11). Sources: `sources/20261126_gali_codexjianji_01.jpg` to `_07.jpg`.*

Give scripts the repeatable work; keep taste human. The pipeline, each step with an input and output:

1. Ingest (rename by project, date, source) → 2. Transcode and pull frames (same aspect, resolution, frame rate) → 3. Rough assembly from a cut list → 4. Subtitles and title cards → 5. Cover export per platform → 6. QC.

**QC checklist for every export (add to Studio):** black frames · silent stretches or clipping · missing subtitles · duration out of range · mixed aspect or resolution (jiuweihu2 had 9:16 and 1064×1478 frames mixed) · leftover model watermark or garbled text · music still on clips that should be muted (Eigen).

**How to brief a script:** footage path, platform and aspect, length range, keep or delete rules, naming, QC items. Not "make it viral". Always watch the final once before posting (rights, faces, facts).

**Now built (2026-11-27):**
- `lgc.py check <project>` runs this checklist on the newest render: platform spec (TikTok by default, `--platform reels|shorts`), black and frozen spans named by op and shot, sound and loudness, caption positions against the app's UI, and `media/qc/<render>-safe-tiktok.jpg` with the UI shaded red. Planned fades and holds from edit.yaml are reported as INFO, not errors. Specs come from ffmpeg-skill (`../../pipeline/tools/ffmpeg-skill`, MIT).
- `lgc.py card <project> --title 为你而来 --sub "九尾狐 · 山海经" --seal 狐` renders a title or end card with HyperFrames over the last 4 s of the render (`--bg`, `--from`, `--dur` to change). Chinese text goes on in the edit like this, never in generated images.

## 6. Finishing pass (after the cut is locked)
Ask what would make the film feel like a finished show: title or end card, a series mark per world, one English line for TikTok, the cover frame and its text, a held last beat or sound tag. The Creative director and the Editor each suggest at most three; Grace picks. Cards are made with `lgc.py card`. Start from what the 国风 accounts in `../shenmei/` do at the open and close.

## 7. Feel recipe: 震撼 (impact), proven Dec 1, 2026
*From: the finishing pass on the step 1 fight remake (Grace's 九尾狐 girl against the 长风谣 swordsman, a timed-beat reconstruction of @luckynearon's 打戏). Grace, 00:26: "it looks much better". Script: `fx/finish_pass.py`. Clip: `pipeline/projects/learning material/20261201_step1-fight-finishing-pass-v1.mp4`.*

**Why the edit has to do it.** A video model hedges toward the middle when it is unsure, and fast motion, one-frame events, blown highlights and fine texture are where it is least sure. It also compresses about 4 frames into one internal step, so a one-frame flash cannot exist in a raw generation. 震撼 lives in those extremes, so a raw clip always comes in under a finished reference. The edit puts the extremes back.

**The recipe (apply together, in this order).** Each move is a card in `techniques.yaml` with 震撼 in its `feeling`.

| Order | Card | What | Setting that worked |
|---|---|---|---|
| 1 | `speed_ramp` | remove dead time; hits stay real speed | dull stretches 1.4 to 1.7x (holds, wide establishing shots, slow stand-ups) |
| 2 | `hit_stop` | hold the contact frame | 2 to 3 frames on the biggest hits only |
| 3 | `impact_frame` | blow the contact frame out toward white | strength 1 to 3; the 2 or 3 biggest hits go fully white |
| 4 | `punch_zoom` | camera jumps in on the hit | up to 10%, eases back over 8 frames |
| 5 | `handheld` (edit shake) | camera reacts to the blast | 6 to 20 px random, dying over 8 frames |
| 6 | `film_grain` | hard grade, grain, vignette | S-curve, saturation 0.88, grain 9 |
| 7 | `sub_boom` | low hit under each contact | 55 Hz falling, 0.45 s; silent during the hold |

To use it on a clip: watch the clip once, list the contact times with a strength (1 small, 2 clear, 3 the big ones) and the dull stretches, put them in `HITS` and `SEGMENTS` at the top of `fx/finish_pass.py`, run it. Mark hits by eye or from the brightness and motion spikes (a frame-difference peak is usually a contact or a cut).

**Measured (reference / raw generation / after the recipe):** flash frames 16 / 5 / 12; seconds of near-stillness 5.0 / 5.8 / 2.8; motion at the peaks (p90 frame difference) 38 / 24 / 31; contrast 53.7 / 43.6 / 46.6; fine detail 15.2 / 11.4 / 11.4.

**What the edit cannot fix (the remaining gap), so it goes into the prompt and the stills:**
- Detail and realism: the edit does not add texture. Photoreal first-frame stills per shot, full Seedance 2.5 (not Flash or Draft), live-action words in the prompt, no "CG" or "国漫".
- Framing: generations come out centred, level and whole, pulled toward the turnaround sheets. Ask for Dutch angles, wide lens close, bodies cut by the frame edge; use in-scene stills as references instead of turnaround sheets where possible.
- Density: the reference fills the foreground with leaves, sparks and debris; ours stays clean. Write the foreground into every action beat.
- Bodies: the reference's fighters are off balance and stretched; ours pose. Name off-balance, physical actions; nobody looks at the camera except a held 亮相.
- Hard light: rim and back light with crushed blacks must be in the generation; the grade only adds part of it.
- Still possible in the edit, not tried yet: speed ramps that ease into a hit and snap out (curves, not flat speeds), motion smear on fast moves (frame blending), whooshes before hits and a metal clash on contact, a red or inverted variant of the impact frame, chromatic split on the biggest hit.

**How it is triggered (no new UI).** The feeling is the trigger and the cards are the vocabulary. When a scene's `emotion` in shots.yaml, Grace's note, or the brief says 震撼 (also 燃, 爆, impact, epic), the Editor applies this recipe to the fight stretches. The planner already picks deck moves by feeling; it does not yet know 震撼 or bundles (see the open code ask in CHANGELOG, Dec 1).

## Edit log (one row per posted or finished film; the Editor checks it before step 4 of the plan)

| Date | Project | Feeling | Style | Signature move | Other techniques |
|---|---|---|---|---|---|
| 2026-12-04 | baojun desert duel v3 (not locked; Grace's verdict pending) | thrill, suspense and a jolt, his combo, awe then threat | montage, 震撼 recipe on the fight stretches, teal_gold night grade | time_freeze: silent freeze on the changed face frame, punch on release | cut on action, punch zoom, shake, sub boom per clash, one hit-stop and impact frame (chest block), 1.25x on dead frames, ending reordered to end once (ruled out: breathing_push on her) |
| 2026-11-30 | jiuweihu3 v4 (lab remake; Grace: better than the posted cut) | quiet build, the strike on the loud entrance, a tender ending | beat-locked to the song, one look (rose-gold highlights, cool shadows), repairs first | none | slow pushes, cut on action, slow-motion before the hit, zoom-blur burst and punch on the arrow's flash, a chain cut kept invisible, ending on her face (round 2 dropped the aerial: never let a transition swallow the payoff) |
| 2026-11-30 | jiuweihu4 v13 (lab remake, Grace liked it) | calm, then thrill on the loud stretch, then arrival | beat-locked to the song, one look (cool shadows, gold highlights), effects on the joins | no signature yet (Grace: still learning) | ink bleed, wind wipe, match cut, freeze and release, zoom-blur burst, jump cuts on the beat in the ride, light leak, step print |
| 2026-11-29 | jiuweihu4 | wonder, then thrill, then arrival | montage (Douyin feel, Grace's call; overrides section 2 for this film) | step-print burst on her lotus landing | 6-hit flash hook, speed ramps, whip pans, punch and shake on the wings, colour split, match cut into the ring |

## Test log

- 2026-11-27, ffmpeg-skill tests on jiuweihu3 (grid, speed ramp, smooth slow-mo, loop, 16:9 blur, 3:4 crop, English captions, GIF): commands and results in `tools.md`; outputs in `pipeline/projects/jiuweihu3/media/tests/ffmpeg-skill-20261127/`.

- 2026-11-27 03:29, after the switch to ffmpeg 9.1: doctor 88 capabilities; vidstab missing, so `tools/ff stabilize.py` does not work with this build (the old 7.1 in `pipeline/_to_delete/` had it). Studio `lgc.py check jiuweihu3`: 0 failed, same as before.

- 2026-11-27, full ffmpeg-skill via `tools/ff` on Grace's Mac: doctor 90 capabilities, 0 required missing (optional whisper/parakeet missing; no fontconfig, so text tools need a font file). check.py on jiuweihu3-v3: 11 checks, 0 failed, 2 warnings (no subtitles, no audio; both planned). Doctor warns bundled ffmpeg 7.1 predates the CVE-2026-8461 fix (MagicYUV decoder).

- 2026-11-27, jiuweihu3-v3, `lgc.py check`: 0 failed. No audio track (planned: 为你而来 added at posting), 0.13 s black at the end (the planned fade). Safe-zone sheet: at 13.2 s the archer's hand and bow sit in TikTok's right-side button column.
- 2026-11-27, HyperFrames end card test over the jiuweihu3 aerial: Ma Shan Zheng vertical title, subtitle, red seal; inside the TikTok safe area; 4 s rendered in about 40 s.
- 2026-12-04, baojun desert duel (G02): montage `skip_hit_effects` names are `hit_stop`, `punch_zoom`, `handheld`, `impact_frame`, `sub_boom`. A wrong name ("flash") is ignored without an error, so v2's white frames stayed on. When the clip already bursts on a clash, skip `impact_frame` and keep punch, shake and boom. A `freeze` silences only the clip's sound; the song keeps playing.
- 2026-12-04, baojun duel G03: a montage `freeze` whose `at` falls on or after the segment's last frame freezes nothing (the trim after `at` is empty), so the cut came out 0.5 s short and the song drifted. Keep `at` at least 2 frames (0.07 s) before the piece ends, and check the render's video length against the log's total. A 22-segment montage takes about 2 to 3 minutes; through the remote bridge (3 minute call limit) render it in the cloud copy and bring the file back.
- 2026-12-04, baojun duel G03, clash sound test (`pipeline/projects/baojun/media/tests/clash-test-round1.mp4`): 1 the Seedance clip's own clash lifted on the hit, 2 a clash made in code (sine partials and noise), 3 no clash. **Grace picked 1** ("the ring like sound... sounds bad, like not very natural" for 2). Rule for now: blade contacts use the clip's own clash, found near the contact and raised (`projects/baojun/edit/impact_sfx.py`, `native_clash`); never a synthesised metal ring. Recorded libraries (Mixkit) not tested yet. Seen once.
- 2026-12-04, baojun sky-palace combo test (`baojun-combo-A-v1`, `-B-v1`, same treatment: landing on the full bass, slow-in then snap, 4 held frames, punch, shake): Grace preferred A because the heavy music accent fell on a heavy action (a flip into the landing), while in B a hit of the music fell on a light upward jump. Rule in `fight-rhythm.md` phrase rule 10: put heavy, downward actions on heavy accents. Seen once.
- 2026-12-05, baojun G04 cut: Grace: "why does it look darker when you cut it?". Measured on the lotus-array frame: centre 157 raw vs 163 cut, top and bottom edges 98 raw vs 50 cut. The montage engine adds `vignette=PI/5` to every segment (bin/edit_engine.py, montage base) whatever the edit file says, so the night-grade rule "no vignette" above is not being followed; on a 9:16 frame it halves the top and bottom. The teal_gold look itself brightens a little. Fixed the same night at Grace's word (02:09, "这个暗角不要自动给所有视频加"): the montage engine adds a vignette only when the edit file sets `grade: {vignette: 1}` (or an angle). Cuts before Dec 5 (G02, G03, the combo tests) still carry it.
- 2026-12-05, baojun bamboo combo (2.5) v1 to v2: the slow-in before the landing looked stuck (Grace 00:05: "at 5 seconds the affect makes it look like the video is stuck"). The landing shot opens with her almost still above the rock, so 0.25x stretched 0.1 s of near-still frames to 0.4 s, and the freeze fell on her feet touching the rock, before the splash (6.10 against the impact at 6.13 to 6.17). Rule: slow down only frames that visibly travel toward the contact (the fall, the swing); find the impact frame at 60 fps and put the freeze on it, never before. If the shot starts at the landing, play it at real speed and let the freeze do the work. Seen once. Before a cut goes to Grace, check the render for stalls: frame difference per frame, and look at every run of near-still frames longer than about 0.3 s that the plan did not ask for (here 5.20 to 5.36 frozen before the impact, plus the slow drift before it). A 4 fps contact sheet hides a stall.
(date · project · what was tried · result)

## Sample first, then the full cut (from 20261127_lizhi_openfilm, OpenFilm workflow, untested)

1. Brief: topic, audience, platform, length, ratio, references, what must be kept.
2. Script and shot table: opening, body, ending.
3. Cut a 10 to 15 s sample first (opening hook plus one transition). Grace approves the look, rhythm and text style on the sample.
4. Only then the full cut.
5. Revise by timecode, one line per fix: `00:08–00:12: caption covers her hand, move it up`.
6. Export MP4 1080p 30fps, keep the project editable, run the export QC checklist above.
Tools that could run this are listed in `tools.md`.

- 2026-11-30, 长风谣 v10: Seedance clips are 24 fps. In a 30 fps edit, use speeds 1.0, 1.25 or 2.5 only; 1.3x to 1.7x drop and double frames unevenly and Grace saw it as choppy. For slow motion, use minterpolate (mci), not frame repeats. Grace accepted 1.5x on a move test in a browser preview (baojun 12c, Dec 4); to export 1.5x, render at 36 fps or interpolate.
