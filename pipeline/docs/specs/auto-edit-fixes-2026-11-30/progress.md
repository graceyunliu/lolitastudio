# Auto-edit fixes: progress

2026-11-30 19:12 UTC  Alive. Reproduced all four on copies; confirmed item 2 engine cause (4 s clip asked for 9 s: map and timeline say 14.0 s, the file is 9.0 s, segment file is 4.0 s) and that seconds-based joins render with the same ffmpeg commands as beat-based ones. Backups in _to_delete/auto-edit-fixes-2026-11-30/. Now editing bin/edit_plan.py (items 1, 4, 3, planner side of 2) and bin/edit_engine.py (clamp).
Note: background test runs get killed when a tool call ends (that is why base-plan.log was empty); tests run in chunks under 90 s. test_edit_engine baseline: all parts PASS except test_cut_base, which takes over 80 s and is run alone.
2026-11-30 19:35 UTC  Code in place (edit_plan.py, edit_engine.py clamp, autoedit.py, ui.py, ui.html); new tests/test_auto_edit_fixes.py 45/45. Now running regression suites in chunks.

## Done (14:50 New York)
Reproduced on copies (_review-scratch/proposal-v2/repro-run1.log, _review-scratch/build/eng/):
- Item 1: dict emotion crashed edit_plan line 255 (AttributeError on .split).
- Item 2: engine cause confirmed. A 4 s clip asked for 9 s: timeline and render map said 14.0 s, the file was 9.0 s, because montage_segment takes its length from the piece numbers and ffmpeg trim silently gives less. Seconds-based joins (land_t, xfade_in) give the same ffmpeg commands as beat-based ones, so the hypothesis about render parity is closed. Planner invented 210 s for a 190 s script and crashed with no target_seconds.
- Item 4: 武侠 got white_flash and flash_in; 现代 too.
- Item 3: "quiet and slow" gave an identical plan; calm was computed and never read.
Changed: bin/edit_plan.py, bin/edit_engine.py (clamp_to_footage), bin/autoedit.py, bin/ui.py, bin/ui.html. Backups in _to_delete/auto-edit-fixes-2026-11-30/.
Decisions applied: all feelings used; conflict = peak against quiet, review item + neutral move; old music videos keep legacy allocation with a note; spare footage is only an offer; no-spare dissolves hold the first frame under the overlap (freeze at 0) instead of shortening the shot.
Tests: tests/test_auto_edit_fixes.py 45/45; test_edit_plan 69/69 (21 + 48 in two chunks); test_edit_engine 45 in chunks (all but test_cut_base, which runs over 90 s and could not be run inside this tool's call limit; the cut base code path is untouched); test_history 15/15.
Real projects: checksum differs only by 6 new changfengyao S09 media files and its shots.yaml/takes.csv from the S09 storyboard chat; my runs wrote nothing under projects/.
Not done: UX and Design seat wording check (optional); accepting an offer is by Change text, no new button.
2026-11-30 20:00 UTC  Grace's decision applied: no held frame, no-spare dissolves shorten the shot with a plain note; test_auto_edit_fixes 46/46. Now: test_cut_base alone, v12 frame check, then test_edit_plan and test_history.
2026-11-30 20:15 UTC  v12 frame check: 720 of 720 frames identical to stored montage-v12.mp4, sound identical (new engine, copy renders in _review-scratch/build/v12). Next: test_cut_base in pieces.

## Change after Grace's decision (2026-11-30 15:27 New York)
No spare picture for a dissolve: the shot is shortened by the overlap, plain note on the card ("S02 has 6.0 s of picture, the plan wanted 6.0 s plus 0.8 s under the dissolve, so it is shortened to 5.2 s. Make a longer S02 to restore it."). The held first frame is gone. Effect to know: clips cut exactly to the planned time lose the overlap length per dissolve; clips with a little spare keep the plan.
Checks after the change: test_auto_edit_fixes 46/46; test_edit_plan all pass (21 + 48 in chunks); test_history 15/15; test_edit_engine all parts pass including test_cut_base (run as 5 single-case pieces, all pass); jiuweihu4 v12 rendered on a copy by the new engine: 720 of 720 frames identical to the stored montage-v12.mp4, sound identical.
