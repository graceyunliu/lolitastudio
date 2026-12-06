# Review of ux-notes.md (Lead engineer, 2026-11-29)

1. **Point 1 (redraws)**: agreed and confirmed in code: besides .thumbs, `.jobs.lock` in the project folder is
   rewritten (opened "w") on every collect, so while a clip is generating the page also reloads about every 20 s.
   Fix 1 covers both.
2. **Point 2 (thumbnails)**: the 1.3 s on the Mac was mostly waiting in line behind other requests (the VM encodes
   a 2 to 3 MB still in about 120 ms). Fix 3 stops the date-change misses and the re-downloads; a truly new still
   still pays one encode. Prebuilding thumbnails at ingest is not needed once the reload loop is gone; left for later.
3. **Point 3 (switching project)**: after fix 2 the first state call for a project not yet read pays its parse once;
   fix 6 (warm the Projects list at start) also warms every project's files, so a switch is warm too.
4. **"A still replaced under the same name must show the new picture"**: fix 3's ETag comes from the picture's
   content, so yes; a test is added.
5. **Room pace**: only the hidden rate changes; in front it stays 1.5 s while running and 5 s otherwise.
6. **Not changed**: stale-code bar (it rides on /api/fp, which still runs), Jobs button place, layout.

Verdict: agree.
