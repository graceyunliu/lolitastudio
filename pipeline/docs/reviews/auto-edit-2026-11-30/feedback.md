# Auto-edit review: Creative director, Cinematographer, Editor (2026-11-30)

Grace (04:53, 04:57 New York): review the auto-edit build, test it, log feedback; build nothing; not on jiuweihu4.

What was reviewed: Phase 1 and 2 as listed in `docs/specs/auto-edit-2026-11-29/progress.md` (engine, edit file, song and clip measures, repair pass, planner, plan card, edited-cut player, ink join, zoom-blur burst, one-look grade). Phase 3 (auto-cut job, scorecard, review screen) is not built; each seat says what they want from it.

How we tested: on throwaway copies only. A scratch Studio tree at `lolitagc/_review-scratch/tree/` (pipeline code, kb craft files, and copies of the chosen projects), built the way `tests/test_edit_plan.py` builds its temp tree. Frame sheets and renders sit in each seat's folder under `lolitagc/_review-scratch/`. No real project, no kb file and no Studio code was changed. No paid calls. Machine: the Cowork VM on Grace's Mac (ffmpeg 4.4, Python 3), not Studio's own Python or ffmpeg 9.

## Footage each seat chose

| Seat | Footage | Why |
|---|---|---|
| 🎬 Creative director | lenggong, 冷宫猫 The Cold Palace Cat (narrative short, Eigen clips, 20 shots planned) | A quiet, story-led film with no song in the project. Tests the "no song" rule (placeholder grid), a calm direction ("quiet and slow") instead of the Douyin one, and whether the plan card tells a story rather than a beat map. |
| 🎥 Cinematographer | jiuweihu3, 九尾狐 III the arrow (music video, Kling clips, 10 shots, alternate takes) | Action across cuts: the arrow's flight and the fox's run make screen direction and camera moves matter, and several shots have two or three takes, so shot choice is tested. Song: the sound of its own lab cut (montage-v4-lab.mp4), extracted into the copy's source folder. |
| ✂️ Editor | changfengyao, 长风谣 snow on the bamboo road (music video, Seedance clips) | A different song (changfengyao_liuyuning.mp3, 37 s) and very few clips (4 takes of 2 shots), so the planner has to hold long, loop or say there is a gap. Tests rhythm against an unfamiliar beat, holds, the repair pass and version handling. |

(Each seat's section follows as it is finished.)

## 🎬 Creative director: lenggong, 冷宫猫 The Cold Palace Cat

**Footage and why.** The copy of lenggong in `_review-scratch/tree/pipeline/projects/lenggong` (19 kept Eigen clips, L01 to L20 with L14 missing, 2:51 when compiled). It is the opposite of jiuweihu4: no song, no fight, a year passing in one courtyard. If the planner only knows how to make a Douyin cut, this film shows it.

**What I ran** (VM, Python 3, ffmpeg 4.4; folder `_review-scratch/cd-lenggong/`)
1. `python3 bin/autoedit.py plan lenggong` on the copy, no direction, no song. Measures for 19 clips took under 90 s on the first try (the run was cut by the tool's time limit, the cache survived and was reused); measure, repair pass, plan and 38 join and end sheets took 76 s on the second run. Output: `plan-v1-nodirection.md` and `.json`, `run1-plan.log`.
2. The draft edit (`draft_edit` in plan.json) rendered with Studio's engine at preview size: 19 segments in 58 s, the join in 45 s (`render1.log`, `render2.log`, `draft-v1-preview.mp4`).
3. Set a direction on the copy ("quiet and slow, a year passing in the cold palace, let each season breathe") and the style 仙侠 through `autoedit.set_direction`, then planned again: 0.4 s (`run2-plan-quiet-direction.log`).
4. Frame sheets: `sheet-every10s.jpg` (1 frame per 10 s), `sheet-6s.jpg` (each cut), `sheet-peak-88-100s.jpg` (into the peak, 2 per second), `sheet-end-100-108s.jpg`.

**What worked**
- The story reads. In story order the frames go snow, seeds, frost, spring planting, the lotus jar, summer rain, autumn leaves, the gate, the view over the wall, the winter night by the brazier (`sheet-every10s.jpg`). Keeping story order and never shuffling for energy is right for this kind of film.
- The planner chose a good peak without a song or any feelings in shots.yaml: L17, the view over the wall (越墙俯瞰), is the story's turn.
- It said "No song yet: placeholder grid" at the top of the gaps, and named L14 as having no clip. Honest.
- It never crashed on a film with no feelings, no song, no style and no edit-plan.md, and everything it wrote stayed in the copy's `edit/` folder.

**What did not work**
- The quiet direction changed nothing. Same shot lengths, same white flash into the peak, same step print signature, same 15 "cut on action" lines. In `edit_plan.py` the word list for calm directions is read into a variable that is never used. Only the style pick changed something (it added the teal and gold look).
- With no song the grid is 120 bpm and every shot is capped at 12 beats, so every shot is exactly 6 s (`plan-v1-nodirection.md`, section 3). A quiet film of 9 to 14 s Eigen shots gets cut like a metronome. The gap line then blames the clips ("not enough clean picture to fill 72 beats") when the real cause is the 12 beat cap; the clips have plenty of clean picture.
- The length came from project.yaml (210 s) and the last shot was asked to fill 102 s: "L20: 102.0 s needed, 15.2 s of clean picture". The engine quietly clipped it to 15 s, so the real file is 108 s while the plan, the map (`draft-v1-preview.map.json`) and the plan card all say 210 s, and the fade out set at 209 s never happens: the film stops on a full bright frame (brightness flat to the last frame).
- A white flash into the peak (`sheet-peak-88-100s.jpg`, third frame washed out) and a light leak "arrival" in a film about stillness. Both are jiuweihu4's grammar applied to every film.
- The signature, 抽帧 step print, lands on the opening shot (L01, the palace in snow) with the reason "the marked moment on her power". That sentence is from jiuweihu4; lenggong has a cat and a woman in a cold courtyard, no power. On a quiet opening, a stutter is the wrong first impression.
- The plan card's story line is just the title ("冷宫猫 (The Cold Palace Cat, 20 shots)"), because lenggong has no edit-plan.md. The story is in the project's own shot titles and in the 20-shot doc; the planner could read them.
- One section: "冷宫猫 · 雪中冷宫, 0.0 to 90.0 s" with 15 shots, because every shot has the scene 冷宫猫. The seasons are the film's real sections (winter, spring, summer, autumn, winter) and the plan cannot see them. Section names come from the first shot's title.
- With no style set, the plan went ahead with a blank style ("never tried in ; it fits the arrival") instead of asking once, as the spec says.
- Drafting again overwrote the earlier draft without a trace (only approved plans are kept in `plans/`). Grace cannot compare "before my direction" with "after".

**Feedback**
1. The direction must change the cut, not just the card. A calm direction should lengthen shots (up to 16 beats or the clip's clean length), drop the white flash and the punch, choose a quiet signature (a held freeze, a slow push or none) and prefer dissolves. Test: lenggong with "quiet and slow" gives a different plan from no direction. (blocker, bug)
2. No song should not mean 120 bpm. Without a song, plan in seconds from the clips' own lengths and the feeling (or offer a slow placeholder such as 70 bpm), and allow shots longer than 6 s. (important, craft rule)
3. The plan's length must be what the clips can fill. When the target is longer than the clean picture, say "this film is about 1:48 at normal speed; 210 s would need more shots", shorten the plan, and never hand the engine a 102 s segment from a 15 s clip. The engine should refuse or flag a segment longer than its source instead of clipping silently, and the map must match the rendered file (map 210 s, file 108 s). (blocker, bug)
4. The final fade must sit on the real end of the film. (important, bug)
5. Effects by genre, not by habit: no white flash and no "arrival" light leak by default in a quiet film; the peak can be marked by a longer hold or a slow push. (important, craft rule)
6. The signature never goes on the opening shot, and its reason must be written for this film (no "her power" unless the shot is about her power). (important, craft rule)
7. Story line and sections from what the project already has: shot titles, the brief doc, scenes in shots.yaml; for lenggong the seasons are the acts. When nothing gives sections, ask Grace for them in one line. (important, missing feature)
8. When the style is empty, ask once on the card before planning (仙侠, 武侠, 现代, or none), as the spec says, instead of planning with a blank. (nice to have, UX)
9. Keep every draft, not only approved ones, so "Draft again" is undoable and two drafts can be compared. (nice to have, missing feature)
10. Phase 3 wish: the seats' review of frame strips should include the Creative director asking one question per round, "does this still feel like the film Grace described?", with the direction quoted, so a habit cut like this one is caught before Grace sees it. (important, missing feature)

## 🎥 Cinematographer: jiuweihu3, 九尾狐 III the arrow

**Footage and why.** The copy of jiuweihu3 in `_review-scratch/tree/pipeline/projects/jiuweihu3`: 10 kept Kling clips (S01 to S10, 3 to 7 s each; S01, S05 and S06 have two or three takes). An action chain across cuts: hunters draw, the arrow flies, the fox leaps into its path, the arrow strikes, he catches her. Screen direction, the moment of action inside each clip and where the biggest image goes all matter here. Song: the sound of the project's own lab cut (`media/renders/montage-v4-lab.mp4`), extracted into the copy's `source/` (the real file was only read). It turned out to be the same 为你而来 section as jiuweihu4 (136 bpm, 53 beats, loudest 15.3 to 21.3 s), so the song side repeats the manual test; the footage and story are new.

**What I ran** (folder `_review-scratch/cin-jiuweihu3/`)
1. `python3 bin/autoedit.py plan jiuweihu3`: the song was found and measured on its own (the only audio in source/), 10 clips measured in a few seconds, then the planner **crashed** (`run1-plan.log`): `AttributeError: 'dict' object has no attribute 'split'` in edit_plan.py, because jiuweihu3's shots.yaml writes feelings per character (`emotion: {her: alert, man: calm}`), the format the newer projects use.
2. To keep reviewing, a test-only wrapper (`_review-scratch/scripts/plan_flat_emotion.py`) flattens those feelings to one line before the planner runs; Studio's code is untouched. Plan in 9.1 s (`run2-plan.log`, `plan-v1.md`, `plan-v1.json`).
3. Draft edit rendered at preview size in 18.5 s (`render1.log`, `draft-v1-preview.mp4`).
4. Frame sheets: `sheet-6fps-0-20s.jpg` (the whole draft at 6 frames a second, 2 s per row), `src-S05-3s-6fps.jpg` (the bow clip), `src-S10-4s-3fps.jpg` (the last clip).

**What worked**
- The action reads in order at MV pace: 9 shots in 15 s, 3 to 5 beats each, every landing on a beat (`plan-v1.json`, `land` 4, 7, 12, 15 ... 34).
- Inside short clips the piece it took held the action: S05 keeps the release, the arrow leaving frame left in the first 0.7 s (`src-S05-3s-6fps.jpg`); S09 keeps the white tails turning into her pink dress.
- The step print on S04 (she runs and becomes the fox) smears her run: a good use of the signature on this film (row 3 of `sheet-6fps-0-20s.jpg`).
- One look (teal and gold) on every frame, skin stays warm, the night bow shot stays blue-green: it holds the film together. The breathing push at 1.04 does not hurt framing; nothing important is cropped after the effects.
- A match cut was found where it is true: S09 into S10's first frame, 99% alike.

**What did not work**
- The crash above: any project with per-character feelings cannot be planned. In Studio the "Draft the plan" button would fail on jiuweihu3 and on any project made with the current shot template.
- The biggest image is in the wrong place. The planner put S10 (together on the riverbank, a wide top-down river shot, 4 s) on the loudest stretch with the one white flash, because with no "peak" word in the feelings it takes the most motion in the last two thirds, and the river's shimmer counts as motion. The story's peak is S06 to S07, the fox taking the arrow; it lands at 8 to 10.7 s in a quieter part of the song (`sheet-6fps-0-20s.jpg`, rows 5 to 6; the white frame at the start of row 9 is the flash into the river).
- The film is shorter than the plan. S10 was asked for 8.9 s and has 4.0 s; the gap is listed, but the draft was rendered anyway: the file is 19.2 s against a plan of 24.0 s, so the song would run 5 s past the picture. Same silent clipping as the Creative director's lenggong render.
- The draft has no sound (video stream only). The song is known to the plan (its beats are in the edit) but not laid under the render, so nobody can watch the draft against its music.
- Holds after the action: S05 keeps 0.6 s of empty bow after the arrow has gone (rule "one shot, one state" says cut on the release); S10's top-down shot has no story action at all and holds to the end.
- No screen direction data. The arrow leaves frame left (S05), the fox leaps to the right (S06), the man lunges to the left (S08) and holds her facing right (S09). This chain happens to work (opposite directions read as a collision), but nothing in the measures or the plan knows left from right, so the planner cannot protect it or warn about a flip.
- Alternate takes are never considered. S10 is too short for its slot and the plan says "4.0 s of clean picture" but does not look at the other takes of any shot or suggest one; S06 has three takes and the plan does not say why v3.
- Story line on the card: "Created 2026-11-26 from jiuweihu2/source/part3; S01_start_gpt1.png is ChatGPT's P3-01." (the project's notes, a file name on the card; R17 says no file names).
- Peaks in the clip measures are three moments 1 s apart in every clip (S01 0.3, 1.3, 2.4; S04 0.1, 1.2, 2.2): on 3 to 4 s clips they cover the whole clip and tell the planner nothing about where the action is.

**Feedback**
1. Fix the crash on per-character feelings (`emotion` as a map): read every character's feeling, and use the strongest one for the section's feeling. Add jiuweihu3 to the plan tests. (blocker, bug)
2. The peak should come from the story first: read the shots' beat text for the turn ("strikes", "catches", "becomes"), or ask Grace "which shot is the peak?" with a picker on the card when no feeling says it. Motion energy is the last resort, and wide landscape shimmer should not count as action. (important, craft rule)
3. Never render (and later never score as passing) a cut whose picture is shorter than the plan; when a shot is too short, offer: another take, a different shot in that slot, a held last frame or freeze (named as a move), or a shorter film. (important, bug)
4. Lay the song under every draft render so the draft can be watched with its music. (important, missing feature)
5. Measure where each clip's action starts and stops (first and last frame of real movement), trim the start-up and the stop as rule L says, and put the cut on the release, not after it. (important, craft rule)
6. Add screen direction to the clip measures (main motion left or right, from frame difference left half against right half, or a simple flow on a few frames) and a scorecard line in Phase 3: "direction holds across the action" or "flip at 0:08, intended?". (important, missing feature)
7. When a kept take is too short or flawed, look at the shot's other takes and say which one would fit ("S10 v1 is 4 s; there is no longer take; regenerate a 9 s S10 or end on S09"). (nice to have, missing feature)
8. Phase 3 wish: the Cinematographer's strip for each join should be the last 4 frames and first 4 frames at full height, with an arrow drawn for the main motion direction, plus one strip per effect (flash, burst, step print) so framing after the effect is checked. (nice to have, missing feature)

## ✂️ Editor: changfengyao, 长风谣 snow on the bamboo road

**Footage and why.** The copy of changfengyao in `_review-scratch/tree/pipeline/projects/changfengyao`: a 武侠 fight with its own song (`changfengyao_liuyuning.mp3`, 36.8 s, a slow pulse, not 为你而来), and only four Seedance takes so far (S04 v1 to v3, S05 v1) of an 11-shot plan. It tests a different beat, a film still in production, the 武侠 deck leans, and the new engine moves (burst, ink) on fight footage.

**What I ran** (folder `_review-scratch/ed-changfengyao/`)
1. As it is: `python3 bin/autoedit.py plan changfengyao` answered in 0.4 s "No kept clips yet: keep a clip on the Shots tab, or drop one in the inbox." (`run1-plan-as-is.log`). True (no keeper clip is set yet), but it also found no song (the mp3 sits in the project folder, not in `source/`) and no style (project style is empty, so 武侠 was not guessed).
2. In the copy only: S04 v3 and S05 v1 marked as kept in review.yaml, the mp3 copied into `source/`, direction "the Douyin feel, fast cuts on the fight", style 武侠. Planned with the test wrapper (changfengyao also has per-character feelings, so the plain command would crash like jiuweihu3): 15.7 s including the song measure (`run2-plan.log`, `plan-v1.md`, `plan-v1.json`). Song: 80.7 bpm, 49 beats, loudest 15.1 to 21.1 s.
3. Draft edit rendered at preview size in 32 s (`render1.log`, `draft-v1-preview.mp4`).
4. A hand-written two-segment edit to try the new moves the planner did not pick: S04 into S05 with `xfade_type: ink` over 1 s, a `burst` on the blades' bind, the teal and gold look (`ink-test-plan.json`, `ink-burst-test-preview.mp4`, 16 s to render, length exactly 3.9 + 4.5 − 1.0 = 7.4 s).
5. A second Studio from the copy on port 8791, `GET /api/edit/state`: what the plan card would show (`studio2.log`).
6. Frame sheets: `sheet-2fps-all.jpg`, `sheet-stepprint-4.0-5.6s-10fps.jpg`, `sheet-landing-6.9-8.5s-10fps.jpg`, `sheet-ink-burst-2.6-5.0s-10fps.jpg`.

**What worked**
- The song measure is quick and steady on a new song: 49 beats spaced 0.63 to 0.86 s, and it agrees with the librosa reading in the project's `source/song-map.md` (about 81 bpm). The tracked beats carry more onset strength than the whole seconds (3.9 against 3.4), so the cuts it proposes do sit on hits.
- Landings are exact: S05 lands on beat 10 at 7.477 s and the render puts the cut there.
- The step print on the chase (4.1 s) reads as a stutter on her run, not a glitch (`sheet-stepprint-4.0-5.6s-10fps.jpg`).
- The burst works in ffmpeg 4.4: untouched before the hit, one strong zoom-blur frame, gone in about 0.3 s (`sheet-ink-burst-...jpg`, row 3, second frame). The ink join renders and keeps the exact length.
- Repeat plans reuse the measures (0.4 s for lenggong's second plan); segment renders are cached by recipe, so a second render of the same edit only redoes the join.

**What did not work**
- A white flash marked **avoid** for 武侠 on the card was still used: the peak always gets the white flash, whatever the style's lean ("闪白 White flash: enters the peak section [avoid]", `plan-v1.md`). Rule 5 and the deck both say no.
- The peak and its effects land on an empty frame. S05's clip opens on an empty clearing and the fighters walk in about 0.8 s later; the flash, the punch and the burst all fire on landing beat 10 on that empty frame (`sheet-landing-6.9-8.5s-10fps.jpg`, row 2). Three hits stacked on one frame, none on the bind of the blades.
- The peak is not on the loudest stretch, but the card says it is: S04 ran out of picture after 10 beats, so S05 landed at 7.5 s (the loudest stretch is 15.1 to 21.1 s). The card reads "The peak: S05 ... from 7.5 to 36.8 s, on the loudest stretch."
- The card's numbers disagree: "S05 8 beats" for a section from 7.5 to 36.8 s (29 s, about 40 beats). The draft asks S05 for 29.3 s from a 6 s clip; the render is 13.5 s long against a 36.8 s plan (same silent clipping the other two seats found).
- A plan for 2 of 11 shots goes ahead as if it were a film. Nine "has no clip" lines in the gaps, but no sentence at the top saying "only 2 of 11 shots have clips; this would be a 14 s film on a 37 s song; plan when more shots are kept, or plan this part only".
- The ink join tints the whole frame brown. Over the 1 s join the picture turns sepia (the ink colour 0x3a2418 on top of everything), then snaps back to the blue-grey look on the first frame after the join (`sheet-ink-burst-...jpg`, rows 1 and 2). On a blue night film that colour pop is the most visible thing in the cut. The colour should come from the films' own darks, or the ink should only show in the mask's edge.
- Card words: section names cut mid-word ("first clash on the road; he breaks away into the bamboo and "); production tags on the card ("[CLASH-FX]"); the story line is the video-model note ("Video model: Seedance 2.0 Pro on Dreamina ... paid in Dreamina credits"); the signature's reason is again "the marked moment on her power".
- The song is only found in `source/` or the inbox. Grace's own changfengyao song sits in the project folder and was not offered.
- No version for a plan's draft. The edited-cut player lists renders by file name (`montage-v<n>*.mp4` in media/renders), so a draft from the plan cannot be watched in the player until Phase 3 makes and names it; and a render whose edit has song beats is labelled "beat-locked to the song" even when no song is laid under it (every draft here is silent).
- S04 v3 holds three framings in one clip (the sabre close-up, her face, the chase); the measures treat it as one state, and the plan took 0.5 to 8.0 s of it as one shot, so the opening is three shots in 7.5 s that the planner does not know about.

**Feedback**
1. Respect the style's "avoid" for every move, the peak's flash included; when the peak's usual entry is avoided, use the next allowed one (a cut on action or a burst alone). (blocker, bug)
2. Land the peak's effects on the action, not on the clip's first frame: when a clip opens empty (entry, start-up), start the piece where the action starts, or move the hit to the moment of contact; never stack flash, punch and burst on one frame. (important, craft rule)
3. Make the card true to the draft: when the peak cannot reach the loudest stretch, say so and offer the fix (stretch the shots before it, slow the run-up, or cut the song so the loud part comes earlier); beats on the card equal the section's time. (important, bug)
4. A film in production gets a partial plan: say "2 of 11 shots have clips" at the top, plan the song only as far as the clips go, and list the missing shots by where they would fall on the song, so the plan becomes a shopping list for generation. (important, missing feature)
5. The ink join: use a dark from the two shots (or black) instead of the fixed brown, and keep the tint inside the mask's edge; check it on a blue night film and a warm day film. (important, craft rule)
6. Clean card words: cut names at a word or "；", hide tags in square brackets, never use notes that are about tools or money as the story line. (nice to have, UX)
7. Look for the song in the project folder and offer any audio file there once ("Use changfengyao_liuyuning.mp3 as the song?"). (nice to have, UX)
8. Measure framings inside a clip (a scene change detector) and let the plan treat each framing as a piece it can cut on or skip. Seedance multi-shot clips will make this common. (important, missing feature)
9. Phase 3 wishes for the Editor: the scorecard should report "picture shorter than the song", "effect on an empty frame", "two hits on one frame", "avoid move used" as fails; every draft render goes in the player as a numbered version with the song under it; any two versions side by side with the same playhead; and a cut list view with each cut's beat number and how far off the beat it is in frames. (important, missing feature)

## Combined list, ranked

| # | Item | Seats | Severity, type |
|---|---|---|---|
| 1 | The planner crashes on per-character feelings (`emotion: {her: ..., man: ...}`), the format jiuweihu3, changfengyao and newer projects use. "Draft the plan" fails on them. | 🎥 ✂️ | blocker, bug |
| 2 | The plan and the render disagree on length: shots are asked for more seconds than their clips have (102 s from 15 s, 29 s from 6 s, 8.9 s from 4 s); the engine clips them silently, the map and card keep the planned length, the final fade never happens, and the song would run past the picture. Plan only what the clips can fill, flag the rest, and make the engine refuse or warn. | 🎬 🎥 ✂️ | blocker, bug |
| 3 | The direction does not change the cut. "Quiet and slow" gave the same plan as no direction (the calm word list is never used); only energetic words do anything. | 🎬 | blocker, bug |
| 4 | A move the style marks "avoid" is still used: the white flash into every peak, in 武侠 too. | ✂️ (🎬 on quiet films) | blocker, bug |
| 5 | The peak is chosen by motion, not story: the river shimmer (jiuweihu3 S10) beat the arrow strike; and the peak's hits fire on the clip's first frame, even when it is empty (changfengyao S05). The card then says "on the loudest stretch" when it is not. | 🎥 ✂️ | important, craft rule and bug |
| 6 | Every film gets jiuweihu4's grammar: white flash, light leak arrival, step print signature, "the marked moment on her power", 15 "cut on action" lines in a film with no action, 6 s metronome shots on a 120 bpm placeholder when there is no song. | 🎬 ✂️ | important, craft rule |
| 7 | Drafts are silent and invisible: no song under the draft render, and the edited-cut player only lists renders by file name, so a plan's draft cannot be watched with its music before Phase 3. | 🎥 ✂️ | important, missing feature |
| 8 | Clip measures miss what the editing needs: where the action starts and stops, framings inside one clip (Seedance multi-shot), screen direction. Peaks on short clips are uninformative. | 🎥 ✂️ | important, missing feature |
| 9 | The card's words: story line taken from project notes (file names, "paid in Dreamina credits"), or just the title; sections cut mid-word; tags like [CLASH-FX]; one section for a whole film when every shot has the same scene; beats that do not add up to the times. | 🎬 🎥 ✂️ | important, UX |
| 10 | The ink join tints the whole frame brown for its length, then snaps back to the film's look. | ✂️ | important, craft rule |
| 11 | Partial films: a plan for 2 of 11 shots goes ahead as a whole film; it should say so and become a list of what to generate, placed on the song. Alternate takes are never considered when a kept take is too short. | ✂️ 🎥 | important, missing feature |
| 12 | Setup gaps: a song in the project folder is not found; an empty style is not asked once; drafts that were not approved are overwritten without a trace. | 🎬 ✂️ | nice to have, UX |

What each seat wants first from Phase 3: the Creative director, a "does this still feel like the film Grace described?" check each round with her direction quoted; the Cinematographer, join strips with motion direction and one strip per effect; the Editor, scorecard fails for "picture shorter than the song", "effect on an empty frame", "two hits on one frame" and "avoid move used", and every draft as a numbered version with the song under it, compared side by side.

## Where the seats disagree

- **The step print signature.** The Cinematographer liked it on jiuweihu3's run (S04) and the Editor on changfengyao's chase; the Creative director wants the signature to be optional and never on an opening shot, and on quiet films a hold or nothing. All three agree its reason text must be written for the film.
- **Motion as a measure of the peak.** The Editor would keep motion energy as a tie-breaker inside the loudest stretch; the Cinematographer would drop it for wide landscape shots altogether; the Creative director would rather the card simply ask Grace which shot is the peak when no feeling says it.
- **No song.** The Editor holds rule 1 (no song, no final cut) and would keep the placeholder grid, slower; the Creative director wants quiet films planned in seconds from the clips' own lengths, with the song optional.

## Notes on the test

- All runs were on copies in `lolitagc/_review-scratch/` (about 1 GB: code and kb copies, three project copies, renders and frame sheets). Nothing was deleted (deleting is off); Grace can remove the folder whenever she likes. `_review-scratch/tree/_excluded/` holds the copies of team/setup.json and usage.jsonl that came with the code copy, moved aside so the scratch Studio would not use them.
- Grace's real projects, the kb, the rules and Studio's code were only read. The one real file read for material was `projects/jiuweihu3/media/renders/montage-v4-lab.mp4` (its sound was extracted into the copy).
- Test helpers (not part of Studio): `_review-scratch/scripts/render_draft.py` (renders a plan's draft edit with Studio's engine) and `plan_flat_emotion.py` (works around item 1 so the review could continue).
- Timings are from the Cowork VM (ffmpeg 4.4), not Grace's Mac with ffmpeg 9; the VM's tool calls stop at about 90 s, so the first lenggong measure ran twice (the cache made the second run instant). R4's "8 clips under 30 s on the Mac" is still unverified.
