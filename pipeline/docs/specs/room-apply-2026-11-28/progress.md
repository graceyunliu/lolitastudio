# Progress notes (room apply, drawer fixes, stuck jobs)

- 19:30 HISTORY.md (6 rows) and CHANGELOG.md entry written; test_history passes.
- Built: Room cards (A), drawer B1 to B8, clip length (C), stuck jobs. Specs v2 and the three reviews are in this folder.
- Next: joint walk in Chrome on faked page state, screenshots in docs/usability/room-apply-2026-11-28/, then the report.
- 19:40 joint test J1 fixed: morph hint and Start only hidden for Dreamina reference-mode shots (end never sent); END caption says not sent (reference mode).
- 19:45 J2: Dreamina code 40011 ('No final result was observed within this wait period', exit 20) is 'not finished yet' (running, still subject to the 45 min stuck limit), not 'couldn't check'. J3: drawer stuck note names Dreamina and links the canvas. Both need a Studio restart (videogen.py, ui.py).
