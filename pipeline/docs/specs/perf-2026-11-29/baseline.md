# Baseline: why Studio feels slower (perf pass 2026-11-29)

Lead engineer, with the Product designer and UX researcher. Measured 2026-11-29 on the code that is running now
(the 2026-11-28 19:30 version). No browser this pass: the browser numbers are the chair's from
docs/perf-notes-2026-11-28.md (Grace's Mac, Chrome); the rest comes from tools/probe.py, which imports bin/ui.py and
calls the same functions the routes call, against the real projects, with every write blocked and counted (none
happened on state, upcoming, fp or jobs). The probe runs in the Cowork VM through the shared folder, so absolute
times are a guide; the counts (files read, YAML parses, folder listings) are exact and are what the fixes change.

## Numbers per request

| Route | Mac, Chrome (chair, Nov 28) | VM probe, cold / warm | Files read | YAML parses | Folder listings | stat calls | Size |
|---|---|---|---|---|---|---|---|
| /api/state jiuweihu4 | 230 to 280 ms | 292 / 202 ms | 71 to 80 | 43 to 50 | 62 to 68 | 371 to 395 | 68 KB |
| /api/state changfengyao | | 328 / 229 ms | 75 to 84 | 46 to 53 | 103 to 109 | 379 to 403 | 61 KB |
| /api/upcoming (Projects menu) | about 1000 ms | 1077 / 720 ms | 134 to 167 | 107 to 140 | 29 to 594 | 689 to 843 | 13 KB |
| /api/fp (every 3 s per tab) | 84 ms | 30 ms | 6 | 4 | 9 | 119 to 142 | 0.1 KB |
| /api/jobs (5 or 20 s per tab) | 79 ms | 25 ms | 6 | 4 | 0 | 8 | 6.6 KB |
| /thumb, cache hit | | 50 ms (two full project loads) | 12 | 8 | | | |
| /thumb, cache miss | about 1340 ms | 120 ms + the hit cost | | | | | |

One `lgc.load` (project.yaml, shots.yaml, review.yaml, edit.yaml, takes.csv) is 24 ms; most routes do several.

## Where the time goes

1. **YAML parsing is 83% of /api/state** (cProfile) and 95% of /api/upcoming. Nothing is cached between calls: per
   state call prompts.yaml is parsed 21 times, project.yaml 13, review.yaml 6, takes.csv read 8 times, scenes.yaml 4.
   upcoming runs a full lgc.load for each of the 27 projects. The libyaml (C) loader is never used.
2. **Every new thumbnail reloads every open tab.** Thumbnails are cached in `media/.thumbs/`, and `fingerprint()`
   (behind /api/fp) hashes the modification time of every entry of `media/`, `.thumbs` included. Writing one thumbnail
   changes the fingerprint, so within 3 s every Studio tab runs `load()`: /api/state again plus a full re-render of
   every tab (board, beats, cut, story, refs, scenes, bridge, inbox, open drawer). The re-render asks for its
   thumbnails again, and any that are missing are made and change the fingerprint again. After the test runs of Nov 28
   touched stills' dates, every thumbnail key changed at once: that is the cascade the chair saw (27 thumbnails at
   about 1.3 s each in a few minutes).
3. **Thumbnails are never cached by the browser.** /thumb answers with no ETag, no Last-Modified and no cache header (the JSON routes say `no-store`), so the browser cannot ask "is it still this one?" and each re-render
   re-downloads every visible thumbnail; each one costs two full project loads on the server (`allowed_path` and
   `thumb` each call lgc.load), about 50 ms of server time even on a cache hit. /file (videos, with Range requests
   for every seek) also runs lgc.load per request. jiuweihu4 has 26 stills and 8 clips today.
4. **The thumbnail cache key is the path, the file date and the width.** A date change (a test run, a copy, a
   restore) throws away the cache for that still although the picture is the same.
5. **Polling multiplies by tabs.** Each open tab: /api/fp every 3 s (20 a minute, each a project load plus jobs.jsonl
   parse plus about 130 stats), /api/jobs every 5 or 20 s, the Room every 1.5 or 5 s while the Room tab is shown.
   Hidden tabs poll at the same rate. Python's ThreadingHTTPServer runs one request at a time for this kind of work
   (the GIL), so a 1 s upcoming or a burst of thumbnails delays everyone's polls and clicks.
6. **Other projects' jobs are never polled.** `_collector()` polls only the active project (H.pid). changfengyao S04
   and S05 (Dreamina, sent Nov 28 02:45 and 02:46) are still "submitted" in jobs.jsonl and will show "generating"
   until someone opens changfengyao; the stuck-job limit (45 min) only applies when a poll runs.

Growth matters less than these: ui.py has 167 functions (3,420 lines), lgc.py 96, room.py 164, but the per-request
cost comes from repeated parsing and the reload loop, not from the number of features.

## Code health scan

- Never referenced anywhere (bin, ui.html, tests): ui.py `_models()`, `_md_card()`; lgc.py `next_action_by_gates()`
  (60 lines); room.py `forced_seats()`.
- Same work done several times per request inside state(): `lgc.resolve_model(p, s)` twice per shot,
  `lgc.chain_end_state(...)` three times per shot, `lgc.stills_to_check(...)` twice per shot, `lgc.chain_from` three
  times; `lgc.load` three times per state call (state, scenes_info, still_info and others load again).
- Several functions with the same name in different files (estimate in ui.py and videogen.py, _cli in ui.py and
  autofix.py, sentences, style_suffix, cmd_prompts, cmd_ingest, cmd_frames in images.py and lgc.py): wrappers, not
  copies; left alone.
- Longest functions: lgc.next_steps 249 lines, lgc.progress 138, room.build_pack 139, room._turn_body 136,
  ui.state 125, ui.do_POST 125.
- Stray backups inside bin/: lgc.py.bak-cine, lgc.py.bak-edittools, ui.html.bak-2026-11-23, ui.html.bak-hidden,
  videogen.py.bak-credit, videogen.py.bak-refs (they also count in code_sig's folder listing; harmless otherwise).
- Tests that depend on the real projects: see tests-baseline below.

## Tests (baseline run on the current code, before any change, 2026-11-29 about 22:45)

17 suites, run one by one from the pipeline folder (outputs in /tmp/perfwork/before/). The guard snapshot of
projects/*/media/** and the project yaml, jobs.jsonl and takes.csv files was identical before and after.

| Suite | Result | Notes |
|---|---|---|
| test_history | 15 passed | |
| test_truth | 138 passed | copies real projects |
| test_shelves | 40 passed | copies real projects |
| test_oncall | 8 passed | frozen fixture |
| test_openai | 60 passed | made-up project |
| test_dreamina | 45 passed | copies real projects |
| test_stillsjob | 52 passed | |
| test_stillscheck | 41 passed, **2 failed** | real jiuweihu4: NEXT now says "post the final cut on TikTok" (Grace's data moved on) |
| test_room_apply | 40 passed | |
| test_room | 194 passed | 55 s |
| test_chain_end | 49 passed | copies real projects |
| test_drawer_steps | 44 passed, **6 failed** | same cause as test_stillscheck |
| test_autofix | 58 passed | 31 s |
| test_drawer_fix | 55 passed | (B7 passes today) |
| test_scenesheet | 155 of 156, **1 failed** | changfengyao axis line: real data changed |
| test_slice1 | 38 passed | browser checks **skipped** (no Playwright), exit 0 |
| test_ui_tabs | no checks ran | browser checks **skipped** (no Playwright), exit 0: the suite passes with nothing tested |

Total: 1,012 passed, 9 failed, 2 suites whose browser checks skip silently. All 9 failures come from tests reading
Grace's live project data. 12 suites copy real projects (autofix, chain_end, drawer_fix, drawer_steps, dreamina, room,
scenesheet, shelves, slice1, stillscheck, truth, ui_tabs), and most of them symlink files over 2 MB (clips) into the
copy instead of copying them, so a test that wrote to a clip would write to Grace's real clip.

## After (2026-11-29, all eight fixes landed)

See docs/usability/perf-2026-11-29/joint-test.md for the full table. Warm /api/state 202 to 57 ms, project switch 299
to 107, Projects menu 720 to 28 (first call moved to start), /api/fp 30 to 4, /thumb hit 50 to 0.3 plus 304s, no
reloads from Studio's own files, hidden tabs poll a tenth as often, other projects' jobs are checked. Tests: 1,080
passed, 1 failed (test_scenesheet changfengyao axis: a real sheet bug), browser checks skipped on purpose here
(LGC_SKIP_BROWSER=1; without it they fail loudly because the VM's Chromium cannot start).
