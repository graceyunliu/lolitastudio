# Perf and tech debt pass: progress (Lead engineer, Product designer, UX researcher)

Started 2026-11-29 about 20:20 after Grace's "yes start it" (20:15). Session stopped once (about 20:35); resumed after Grace's "ok go" (21:40). Read this first if the session stopped.

## Done
- Folder made: docs/specs/perf-2026-11-29/, backups go to _to_delete/perf-2026-11-29/.
- tools/guard.py (snapshot of projects/*/media/** stat and *.yaml, jobs.jsonl, takes.csv sha1; diff) and tools/probe.py (read-only in-process probe of the GET routes: blocks writes inside projects/, counts reads, listdir, stat, yaml parses; --profile for cProfile). Scratch: /tmp/perfwork (the VM home is full).
- First probe numbers (VM, jiuweihu4): state 292 ms cold, 202 warm, 68 KB, 43 to 50 yaml parses, 71 file reads, 371 stats. upcoming 1077 cold, 720 warm, 107 to 140 yaml parses (27 projects, lgc.load each = 95% of the time). fp 30 ms (lgc.load + jobs.jsonl each poll). jobs 25 ms. No writes on any GET route.
- cProfile of state: yaml parsing is 83% of the time (prompts.yaml read 21 times, project.yaml 13, takes.csv 8, review.yaml 6 per call; scenes_info/generated_sheets 135 ms).
- Found in code (to confirm in Chrome): (1) the .thumbs folder sits in media/, and fingerprint() hashes the mtime of every entry of media/, so every new thumbnail changes /api/fp and reloads the whole page in every tab (reload loop); (2) /thumb and /file call lgc.load twice each (allowed_path + thumb), about 5 yaml parses per image; (3) /thumb answers Cache-Control: no-store, so each re-render refetches every thumbnail; (4) the collector only polls the active project (H.pid), so other projects' jobs stay "generating"; (5) Studio runs /usr/bin/python3 on the Mac (Apple 3.9): code must stay 3.9-compatible.

## Next
- Step 1: baseline.md written (no browser this pass, per coordinator). Waiting for the baseline test run (/tmp/perfwork/before, tools/runall.sh) to append its counts. Then Step 2: plan.md and ux-notes.md.
- Baseline tests run (1,012 passed, 9 failed on live data, 2 suites skip browser checks silently); baseline.md done.
- Step 2: plan.md (8 ranked fixes) and ux-notes.md written. Next: Step 3 cross review.
- Step 3: review-of-plan.md and review-of-ux-notes.md written; plan revised (see its Revisions). Agreed. Next: Step 4 build, fix 1 (fingerprint ignores dot entries).
- Fix 1 LANDED (2026-11-29 22:49): fingerprint skips dot entries. Suites: same as baseline plus test_perf 7/7; guard clean; logged in HISTORY and CHANGELOG. Next: fix 2 (parse cache in lgc.py).
- Fix 2 LANDED (2026-11-29 22:53): parse cache (lgc.yload, lgc.read_csv). state warm 202->60 ms, upcoming warm 720->35, fp 30->5, jobs 25->1; JSON identical to old code (tools/same.py, old copy in /tmp/perfwork/oldpipe). Suites as baseline; test_perf 13/13; guard clean. Next: fix 3 (thumbnails: one load, content key, ETag).
- Fix 3 LANDED (2026-11-29 22:56): thumbnails (one load, sha1 key, old keys reused, atomic write, ETag/304). Hit 50 -> 0.3 ms server work. Suites as baseline; test_perf 21/21; guard clean. Next: fix 4 (ui.html polling slows when the tab is hidden).
- Fix 4 LANDED (2026-11-29 22:57): ui.html polling hidden-aware (fp 3/30 s, jobs 60 s hidden, Room 30 s hidden, catch-up on visible). test_perf 27/27; slice1, ui_tabs, drawer_fix, room_apply unchanged. Next: fix 5 (collector polls other projects; others in fp/jobs; Jobs line).
- Fix 5 LANDED (2026-11-29 23:00): collector covers other projects (2 min), /api/jobs others, Jobs button/tab line. Deviation from the revised plan: others ride on /api/jobs only, not /api/fp (fp stays minimal; jobs already polls). Suites as baseline; test_perf 36/36; guard clean. Next: fix 6 (warm upcoming at start) and fix 7 (dead code).
- Fixes 6 and 7 LANDED (2026-11-29 23:03): _warm() at start; 4 dead functions removed. Suites as baseline; guard clean. Next: fix 8 (tests: loud browser checks, frozen fixtures for drawer_steps, stillscheck, scenesheet, no symlinks).
- Fix 8 LANDED (2026-11-29 23:12): frozen fixture (6.8 MB) for 8 suites, no symlinks, loud browser checks (LGC_SKIP_BROWSER=1 to skip). drawer_steps 50/50, stillscheck 43/43. scenesheet changfengyao axis: real bug (grove_chase_1 line outside view), left for later. Playwright installed in the VM (/tmp/pylib) but Chromium lacks system libs, so browser checks cannot run here. Next: Step 5 joint test (probe after numbers, code walk), then report.
- Step 5 joint test (probe + code walk): docs/usability/perf-2026-11-29/joint-test.md. Next: final report; update baseline with an After section.

## DONE (2026-11-29, about 23:20)
All 8 fixes landed and logged (HISTORY and CHANGELOG, 7 entries). Final suites: 1,080 passed, 1 failed (test_scenesheet
changfengyao axis: real bug), browser checks skipped on purpose with LGC_SKIP_BROWSER=1 (they fail loudly without it,
since Chromium cannot start in the VM). Guard: no project file changed by any test run.
Grace must restart Studio from the Dock (ui.py, lgc.py, room.py, images.py changed); ui.html comes with the restart.
Left for later: scenesheet grove_chase_1 line of action outside its sketch; split ui.state() into cached pieces (now
57 ms warm, re-measure first); duplicate per-shot calls in state(); test_ui_tabs, test_drawer_fix, test_room_apply,
test_scenesheet and test_stillsjob still read live projects (copies only, no links); browser checks on a machine with
Chromium; Chrome timings and screenshots on Grace's Mac (list in docs/usability/perf-2026-11-29/joint-test.md);
lgc._SHA grows without a cap (small); old .thumbs files are never pruned.
