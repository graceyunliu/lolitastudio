# Plan: fixes ranked by gain against risk (Lead engineer, 2026-11-29)

From baseline.md. Each step is small, lands on its own (backup, HISTORY row, CHANGELOG entry, all suites, guard
diff), and is measured with tools/probe.py before and after. Code must stay Python 3.9 (Studio runs /usr/bin/python3
on the Mac). Every step needs a Studio restart from the Dock except the ui.html-only ones (a page reload).

| # | Fix | Expected gain | Risk | Measured by |
|---|---|---|---|---|
| 1 | **Fingerprint ignores dot entries** (`.thumbs`, `.jobs.lock`, `.DS_Store`) in every folder it lists. | Ends the reload loop: a new thumbnail, a jobs lock or Finder no longer reloads every tab. Biggest felt gain. | Very low: no real project file starts with a dot. | probe: fp unchanged after writing a file in a copy's media/.thumbs and media/.jobs.lock; changed after a new still. New test. |
| 2 | **Parse cache**: `lgc.yload(path)` and `lgc.read_csv(path)` keep the parsed file keyed by (size, mtime_ns, inode) and hand out a deep copy; used by lgc.load, _prompts_yaml and the plain `yaml.safe_load(open(f))` reads in ui.py and lgc.py. | /api/state and /api/upcoming lose most of their parse time (83% and 95%). | Low: a changed file has a new size or mtime_ns; callers get copies, so nobody edits the cached value. Writes are untouched. | probe: yaml parses per state call 43 -> 0 warm; ms cold/warm; all suites. |
| 3 | **Thumbnails**: one lgc.load per /thumb (not two); cache key from the picture's content (sha1, worked out once per path, size and mtime) plus width, so a date change keeps the cache; answers with an ETag and `Cache-Control: no-cache`, so a re-render costs a 304, not a download and re-encode. | /thumb hit 50 ms -> a few ms; misses only for new pictures. | Low. ETag means the browser asks every time (no stale picture after an in-place edit). | probe: thumbs route ms each; a test that a date change keeps the key and a content change makes a new one; 304 on If-None-Match. |
| 4 | **Polling**: in ui.html, /api/fp every 3 s while the tab is visible, every 30 s while hidden, and once at once when it comes back; /api/jobs at most every 60 s while hidden; the Room poll 30 s while hidden. | A hidden or background tab costs 1/10 of today. | Very low; visible behaviour is the same. | Code walk and the ui.html static checks (no browser this pass). |
| 5 | **Other projects' jobs**: the collector polls every project that has a submitted job, the active one every 20 s as now, the others every 2 minutes, so stuck limits apply everywhere; /api/fp and /api/jobs add `others` (project, generating, stuck) and the Jobs button says "2 generating in changfengyao" when the active project has none. | changfengyao S04/S05 become stuck (or download) without opening the project. | Medium: a background collect writes to another project's jobs.jsonl and takes.csv, the same writes as today when it is open. Polling is free; nothing is sent. | Test on a copy with a fake provider: a submitted job in a non-active project is collected; the active project's rate unchanged. |
| 6 | **Warm upcoming at start**: build the Projects list once in a background thread when Studio starts. | First Projects menu after a restart about 0.1 s instead of about 1 s (with fix 2). | Very low. | probe. |
| 7 | **Dead code**: remove ui._models, ui._md_card, lgc.next_action_by_gates, room.forced_seats (never referenced). | Less to read. | Very low; grep of bin, ui.html, tests and docs first. | All suites. |
| 8 | **Tests**: browser checks fail loudly when Playwright is missing (message says how to install, or set LGC_SKIP_BROWSER=1 to skip on purpose); the suites failing on live data (drawer_steps, stillscheck, scenesheet) read a frozen fixture of jiuweihu4 and changfengyao (tests/fixtures/projects-2026-11-29/, yaml, csv, structure; small stand-in images and clips with the same names); copies of clips are real copies, never links. | Tests stop breaking when Grace works; a skipped browser check is visible. | Low (tests only). | Suite counts before and after. |

Not in this pass (later): splitting ui.state() into cached pieces with fingerprints (fix 2 removes most of its cost;
re-measure first); deduping chain_end_state/resolve_model calls per shot; libyaml loader (needs a check that the
Mac's PyYAML has it); pruning old .thumbs folders (15 MB in jiuweihu4: size is not the problem).

## Revisions after the cross review (agreed by all three, 2026-11-29)
- Fix 1: also ignores `.jobs.lock` (rewritten on every collect: a reload every 20 s while a clip generates). Test: a
  new inbox image changes fp, a new .thumbs file and a rewritten .jobs.lock do not.
- Fix 2: cache capped at 600 files (oldest dropped); copy time measured.
- Fix 3: test that a changed picture under the same name gets a new ETag and a new cache file.
- Fix 4: a hidden tab polls fp, jobs and the Room at once when it becomes visible.
- Fix 5: other projects named by title; a short line in the Jobs tab, and in the Jobs button only when this project
  has nothing running or stuck; never counted in this project's numbers. Collect goes through the CLI `collect`
  (same jobs lock).
- Probe gets "switch": state for project B right after project A (cold for B).
- Fix 8: fixture a few MB at most, stand-in images only.

Order: 1, 2, 3, 4, 5, 6, 7, 8. After each: probe numbers into progress.md.
