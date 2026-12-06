# Dry run: jiuweihu4 through the auto-edit flow (Nov 30, 2026)

Grace, 00:34: "before we build it, let's run our draft video through this to test out." Run by hand in the jiuweihu4 chat, step by step as the spec describes.

| Step | What happened | What it changed in the spec |
|---|---|---|
| Measure | analyze.py on 8 clips (done Nov 29). Found dead stretches and peaks; missed meaning (her face, a boring moving clip). | Measures only point where to look (already in v2). |
| Plan card | Planner picked moves by section feeling and 仙侠 scores. Scores alone would have dropped the Douyin feel Grace asked for (punch, whip, ramp, shake are "unsure" in 仙侠). Colour split dropped (avoid). Exploration: light wipe. Grace approved. | R19 project direction. |
| Auto-cut | Round 1: freeze worked; light wipe read as a white smear and doubled with a flash. Round 2: gold wipe that fills the frame at the cut; team signed off. Engine gained `freeze` and `light_wipe`; `--out` bug fixed. | Review loop works as written. |
| Review | v10 sent with 13 numbered markers for 👍 👌 👎. | Markers work as a list too. |
| Grace, 00:48 | Drift, mismatched start and end frames, weak joins and continuity breaks inside a scene must be fixed in the edit; "our goal isn't to retain every second". | R18 repair pass, R20; editing.md 0b; repair cards and a flaw list in the deck. |
| Repair pass | Same-scene joins checked frame by frame. Fixed in v11: S02 began with her dropping in from the sky alone right after standing at the shore with him (trimmed: lotus close-up straight to her dancing); S05_v1's figures slide out of frame and blur after 4.6 s (cut at 4.4). Checked and kept: S05_v2 into the ring (positions and moon match). Corrected an earlier flag: the phoenix does carry a small rider from about 2.6 s in S07. | Repairs written on segments. |
| TikTok benchmark (01:19) | Grace ran TikTok's autocut on the raw clips with 为你而来. 136 bpm; cuts on beats and half-beats; 2.5 to 3 s holds; three beat-locked transitions (shape dissolve, mirror split, light leak); the ride on the loudest stretch. Better rhythm than v11; too aggressive on the ride (2.5 s); the mirror read as an error; kept her drop-in that our repair removed. | R14 raised to Must (song analysis drives structure); deck cards shape_dissolve, light_leak, mirror_split (avoid in 仙侠). |
