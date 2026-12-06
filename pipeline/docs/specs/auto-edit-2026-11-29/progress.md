# Auto-edit build: progress (Lead engineer, pipeline chat)

Scope of this run: tech-spec section 8, Phase 1 (R1, R2) and Phase 2 (R3 to R7, R16). Phases 3 and 4 are not in this run.

## Read so far (2026-11-30)
README, ux-spec v4, tech-spec, dryrun-jiuweihu4, review-of-ux-spec; editing.md sections 0, 0b, 1 and the edit log; techniques.yaml (67 cards, style leans, flaws) and techniques.py; tools/montage.py; jiuweihu4 montage.yaml (v11), montage-v12.yaml, edit.yaml, review.yaml, shots.yaml, edit-plan.md, tiktok-autocut-analysis.json; bin/ui.py Cut code (cut_list, set_cutfx, set_cutlook, render_compile, lock_cut).

Findings that shape the build:
- Grace's Mac: tools/python312 has no numpy, OpenCV or librosa. So the song measure is written in plain Python plus ffmpeg (no install needed); clip measures use the ffmpeg-only fallback the spec allows. analyze.py stays the fuller option once numpy and OpenCV are installed (needs Grace's yes).
- montage.py writes its temp files into projects/<id>/media/renders/_montage_tmp. The engine takes a work folder and an output path, so checks never write into a real project.
- jiuweihu4 has no per-clip Cut settings in review.yaml today; its Cut list is the kept clips in story order with defaults.
- The root `edit.yaml` is lgc.py render's file (ops list). The new edit file lives at `edit/edit.yaml`, so nothing collides.

## Plan
1. Cross review: review-of-tech-spec.md (Product designer, UX researcher), answers in tech-spec.md.
2. Phase 1, step by step: bin/edit_engine.py (montage keys plus compile's keys), migration (Cut settings, montage*.yaml, lgc edit.yaml into edit/edit.yaml), compile and lgc render call the engine, tests/test_edit_engine.py; checks on v11, v12 and the Cut settings by decoded frame checksums at sample points, rendered to a scratch folder.
3. Phase 2: song measure, clip measure (cached), direction, repair pass, plan card, inbox; endpoints and the Cut tab plan card; tests.
4. Joint test of the plan card on jiuweihu4 (probe, then Chrome if it works), screenshots in docs/usability/auto-edit-2026-11-29/.

## Done (times are New York)
1. **Cross review (02:32).** review-of-tech-spec.md: 12 items (6 Product designer, 6 UX researcher). All accepted; answers in tech-spec.md section 10, sections 4, 4b and 11 changed or added. Biggest catches: the song measure would have blocked on an install; the deck's style names (xianxia) don't match project styles; R2's test compared against files made by another ffmpeg; montage.py's temp files pile up in the project.
2. **Phase 1 engine and edit file (03:08).** bin/edit_engine.py and bin/edit_model.py; compile, lgc.py render and tools/montage.py call the engine. tests/test_edit_engine.py 42/42. Other suites unchanged (test_scenesheet 155/156, the known changfengyao axis failure). Project fingerprint (tests/checksum_projects.py) unchanged by every test run.
   - jiuweihu4 migrated (new folder projects/jiuweihu4/edit/, nothing existing touched): versions v11, v12, cut, lgc-v1; the current cut is v12.
   - Checks so far (VM, ffmpeg 4.4): v12 full and preview rendered by the engine are frame for frame the stored montage-v12.mp4 and -preview.mp4 (720 of 720 frames, sound the same). v11: engine = old montage.py on every frame (1340 of 1340, preview); against the stored montage-v11.mp4 1297 of 1340 frames match, the last 1.4 s differ because that file was rendered before a later change to the ending in montage.yaml. Cut settings (S01, S03): 302 of 302 frames = the old compile.
   - The stop at 08:10 left nothing half-written (one .part file in the VM's scratch folder only).

3. **Phase 1 acceptance (03:15), from projects/jiuweihu4/edit/ files, renders in the VM scratch folder only.**
   - v12 (edit/edit.yaml, the current cut): 720 of 720 frames identical to the stored montage-v12.mp4, sound identical (rendered with the stored file's encode settings, veryfast and CRF 19, read from the file).
   - v11 (edit/versions/v11): 1340 of 1340 frames identical to the old montage.py on the same recipe; 1297 of 1340 against the stored montage-v11.mp4 (that file predates a later change to the ending).
   - Cut settings (edit/versions/cut, S01 and S03): 302 of 302 frames identical to the old compile.
   - lgc render (edit/versions/lgc-v1): first 5 s at 42 dB PSNR against the old lgc render; later shots shift by a frame per cut, because cuts are straight cuts now.
4. **Phase 2, song measure (03:19).** bin/song.py: librosa's onset and beat tracker ported to plain Python (median onset across 128 mel bands, the tempogram, the dynamic programme). On the jiuweihu4 song: 136.0 bpm, 53 beats like the reference; 52 of 53 within 20 ms, the other one frame (23 ms) off. Loudest stretch 15.3 to 21.3 s. About 4 s in the VM.
5. **Phase 2, clip measures (03:21).** bin/measure.py: ffmpeg and plain Python, cached in edit/material.json. 8 jiuweihu4 clips in 10.4 s in the VM, 0.01 s the second time.

6. **Phase 2, repair pass, planner, plan card, inbox (03:43).** bin/edit_repair.py, bin/edit_plan.py, bin/autoedit.py; endpoints and the Cut tab card; tests/test_edit_plan.py 57/57 (song, measures, repair pass, plan rules, buttons, endpoints on a second Studio, inbox).
   - jiuweihu4's real plan drafted in 28 s (VM): projects/jiuweihu4/edit/plan.json and plan.md, song.json, material.json, flaws.yaml, sheets/ (4 frame sheets). Media untouched (fingerprint of media files the same before and after).
   - Acceptance: 136.0 bpm; the repair pass names S02 物理异常 odd physics (her drop from the sky, 0.9 to 2.4 s left out) and S05_v1 漂移 drift (the figures slide out of frame, cut at 4.4 s); opens on S01 with no hook; the ride S07 lands on beat 34 at 15.09 s and holds to 21.29 s (12 beats, then a 2-beat light leak into S09), on the loudest stretch 15.3 to 21.3 s.
   - Direction read from Grace's own note (edit-plan.md, Nov 29): "the Douyin feel, many cuts, movement, scenes flashing in and out"; style 仙侠 guessed from the project style. Both editable on the card.

7. **Joint test (03:47).** Probe: tests/test_edit_plan.py starts a second Studio on a throwaway copy and walks the card's calls (state, direction, draft the plan as a background task, approve). Look: a Studio started from a throwaway copy of jiuweihu4 in the cloud workspace, opened in headless Chrome at 1512 x 945; screenshots 01 to 07 in docs/usability/auto-edit-2026-11-29/. Claude in Chrome was not used: Grace's own Studio was the only one her Chrome could reach, and driving it would have meant working in her live project. Fixes from the look: song curve range, section shades, rule-picked transitions no longer marked "your direction", S05 v1 and v2, the Cut list's double numbers.
   - Found on the real project at 03:43 (New York): projects/jiuweihu4/edit/plan.json says approved, plan.md ends "Approved by Grace: 2026-11-30 03:43". This build never approved the real plan (its own approvals were on copies, and the VM writes UTC times). It came from Studio on the Mac, so Studio seems to have loaded the new code itself; Grace, please confirm it was you.

8. **Edited cut player (04:54), Grace 03:46.** The Cut tab plays the film after the edits beside "Clips in order": versions newest first (v13 lab, v12 marked current, v11, older in a menu), plain labels, a strip of segments with effect dots from the edit file (edit_engine.timeline), and "Build the cut" when nothing is rendered. Built as the start of the Phase 3 review screen (ux-spec step 6, R11): markers with 👍 👌 👎, notes and compare come with Phase 3. Screenshots 08 to 10.
9. **The three lab moves in the engine (04:51 to 04:53), Grace 03:57.** From projects/jiuweihu4/structure/remake-v13-lab.py and kb/craft/ffmpeg-effects.md:
   - `xfade_type: ink` (ink bleed join; `ink: {color, center}`; texture kb/craft/fx/ink-noise-540x960.png). Checked: frames outside the join are the shots' own, to the bit; inside, a mix; exact length.
   - `burst: {at, tau, amount}` (zoom-blur burst on a segment). Checked: untouched before the hit, a strong change on the hit (within a frame), decays after.
   - `grade: {look: teal_gold}` (or any named look, or a filter string). Checked: every frame graded, colour moves; an unknown look is refused in words.
   - The planner now uses them: ink for up to two changes of place where the style prefers it, the burst with a punch on the peak when the direction is energetic, the teal and gold look for 仙侠. Deck cards ink_bleed, zoom_blur_burst, one_look_grade point at the engine keys.
   - Two recipe differences, left as options: the ink colour is 0x3a2418 in the lab script (used, Grace liked v13) but #14100e in ffmpeg-effects.md; the burst decays over 0.3 s in the script, "about 0.28 s" in the page (0.3 used).
   - jiuweihu4's approved plan (03:43) was drafted before these; it is left as Grace approved it. The next "Draft the plan again" uses them.

Tests: test_edit_engine 52/52, test_edit_plan 65/65; every other suite as before (test_scenesheet 155/156, the known changfengyao axis failure; browser checks skip in the VM, Chromium does not start there). Media files unchanged through every run, apart from Studio's own thumbnail cache (media/.thumbs), which grew while Studio was open on the Mac.

## Next (not in this run)
- Phase 3: the auto-cut job from the approved plan (draft_edit in plan.json is its starting point), scorecard, seat review of the frame sheets, review screen, notes.
- Not verified on Grace's Mac: ffmpeg 9.1 with the montage filters (zoompan, gblur, rgbashift, tmix, geq, tpad, xfade, minterpolate) and the song measure's speed on Python 3.9; R4's "under 30 s for 8 clips" (10.4 s in the VM).

## Note from the jiuweihu4 production chat (2026-11-30 03:52 New York)
Grace asked for a remake of jiuweihu4 with the night's learnings: `projects/jiuweihu4/media/renders/montage-v13-lab.mp4` (24 s, 720x1280, song under it). Segments came from bin/edit_engine.py (render with segments_only, ffmpeg 9.0, land and fit and xfade_beats all used); three things the engine doesn't have yet were done in a lab script (`projects/jiuweihu4/structure/remake-v13-lab.py`, resolved edit in `montage-v13-resolved.json`): the ink bleed join, the zoom-blur burst on a segment start, and a whole-cut look filter (teal shadows, gold highlights; the engine's grade is eq only, and the per-segment vignette already darkens the corners, so the look adds none). Recipes in `kb/craft/ffmpeg-effects.md`. Candidates for the engine when Phase 1 is settled: `xfade_type: ink` (mask join), `burst {at, tau}` (segment), `look:` (a filter string or a named look) on the montage base. The wind wipe worked as a plain xfade type with ffmpeg 9 (not in the VM's 4.4).
