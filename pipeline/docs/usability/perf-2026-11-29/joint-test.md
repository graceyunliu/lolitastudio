# Joint test: perf pass (Lead engineer, Product designer, UX researcher, 2026-11-29)

**No browser this pass.** Claude in Chrome calls ended the session twice, so the coordinator asked for the joint test
by probe and code walk. Not checked in a browser: real Chrome timings at 160% zoom, screenshots, how the board looks
while thumbnails load, the hidden-tab rates in a real background tab, the Jobs button text for other projects.
Playwright was installed in the Cowork VM, but its Chromium lacks system libraries there, so the browser suites
could not run either (they now say so instead of passing). These are the first things to check on Grace's Mac after
the restart (list at the end).

Numbers: tools/probe.py and tools/flows.py (docs/specs/perf-2026-11-29/tools/), in-process against the real
projects with every write blocked (none happened). The VM is slower per file than the Mac; compare before and after,
not with the chair's Chrome numbers.

## Before and after (VM probe, ms)

| What | Before | After | Change |
|---|---|---|---|
| /api/state jiuweihu4, warm | 202 | 57 | 3.5x faster |
| /api/state changfengyao, warm | 229 | 80 | 2.9x |
| Switch project (state for changfengyao after jiuweihu4) | 299 | 107 | 2.8x |
| Open a shot (/api/shot jiuweihu4 S01) | 77 | 52 | 1.5x |
| Projects menu (/api/upcoming), warm | 720 | 28 | 26x; the first call (1,014 ms) now runs in the background at start |
| /api/fp (each tab, every 3 s) | 30 | 4 | 7x |
| /api/jobs | 25 | 2 | now also lists other projects |
| /thumb on a cache hit (server work) | 50 | 0.3 | and the browser gets a 304 instead of the picture |
| YAML parses per /api/state | 43 | 1 | |
| Files read per /api/state | 71 | 26 | |

Polling per Studio tab, per minute: in front, the same number of calls as before (fp 20, jobs 3 or 12, Room 12 or 40
when open), each much cheaper (fp: about 600 ms of server work a minute before, about 80 after). Hidden: fp 2 (was
20), jobs 1 (was 3 or 12), Room 2 (was 12 or 40).

The reload loop: before, a new thumbnail, a rewritten .jobs.lock (every collect while a clip generates) or Finder's
.DS_Store changed /api/fp, and every tab ran load(): /api/state plus a re-render of every tab and its thumbnails.
After: those never change the fingerprint (test_perf, 3 checks fail on the old code); a new still, inbox image, clip
or project file still does.

## Code walk of the flows she uses

- **Open Studio / open project**: page (13 ms, unchanged) then load() -> /api/state (57 ms warm; the first after a
  restart is warm too, because _warm() read every project at start). Thumbnails: one project load each, cached by
  picture, kept by the browser.
- **Switch project**: still a full page load to /?project=<id> (unchanged), state for the new project about 107 ms
  instead of about 300, and its thumbnails come from the browser's cache with a 304 when she has seen them before.
- **Open a shot**: /api/shot 52 ms (was 77); the drawer's stills are 304s after the first time.
- **Review clips**: /file is unchanged (videos stream with Range as before); each request is cheaper because the
  project load behind allowed_path is now a cache hit.
- **Room**: unchanged in front (1.5 s while a seat answers, 5 s otherwise); 30 s while the browser tab is hidden;
  polls at once when she comes back.
- **ChatGPT tab (bridge)**: no change in code; it renders from /api/state, so it gets the faster state and no
  longer re-renders on Studio's own cache writes.
- **Jobs**: the same list and buttons; a new line "Other projects: 2 generating in 长风谣: snow on the bamboo road. Open
  the project from Projects to check them or mark them as failed." and, when this project has nothing running, the
  Jobs button names the other project. After the restart the collector checks changfengyao S04 and S05 within about
  2 minutes; past Dreamina's 45-minute limit they become stuck with Check again and Mark as failed.

## What did not change visibly (ux-notes.md list)
Outside changes still appear by themselves in a front tab within 3 s; a still replaced under the same name gets a new
thumbnail (new ETag, tested); Jobs button place and wording for this project; Room pace in front; no layout change, no
new buttons; the stale-code bar still rides on /api/fp.

## To check on Grace's Mac after the restart (5 minutes)
1. Open jiuweihu4, open S01: the board should not flicker or redraw by itself while thumbnails load.
2. Open Projects: the list should appear at once.
3. Switch to changfengyao and back: thumbnails seen before should appear at once.
4. Jobs tab in jiuweihu4: the "Other projects" line, then changfengyao S04/S05 turning stuck within a few minutes.
5. Leave a Studio tab in the background for a minute, come back: it catches up at once.
