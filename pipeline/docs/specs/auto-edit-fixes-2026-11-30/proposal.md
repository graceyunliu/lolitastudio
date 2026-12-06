# Auto-edit fixes: proposal v2 (four blockers, two edit modes)

Lead engineer, 2026-11-30 18:25 UTC. Scoping only, no code changed in `bin/` or any project. Replaces v1 (kept beside this file as `proposal.v1.md`). Source: `docs/reviews/auto-edit-2026-11-30/feedback.md` items 1 to 4, plus Grace's decisions of Nov 30 (A to E below).

## What changed from v1
- Item 2 is rewritten. The length of a shot comes from the plan (shots.yaml), or from the song's beats for a music video, never from an invented grid. v1's "shorten and re-land on the beat grid" is dropped.
- Item 1 now uses the feeling of the shot's focus character, not the strongest bucket.
- Item 3 loses the 70 bpm calm placeholder (non-music mode replaces it). Item 4 gets the 武侠 precision.
- Every item starts with a REPRODUCE-FIRST step. What is already reproduced is listed per item; the rest is a hypothesis.
- v1 was wrong on one point: `_words()` and `bucket()` do not crash on a dict (they call `str()`); the one crash is `edit_plan.py` line 255. They read the dict's text form, which is silently wrong, not fatal.

## 0. Two edit modes (Grace's rule, decision A)

| | Music video | Every other video |
|---|---|---|
| Order of work | Song first, then the script | Script first |
| Planned time per shot | Built on the song's beats; adds up to the song section length | `time` in shots.yaml is the baseline |
| Beat grid | The real beats from `edit/song.json` | None. No beats, no placeholder bpm |
| Auto-edit | Follows the plan; each cut point snaps to the nearest beat if within a small tolerance (proposal: the smaller of 0.15 s and a quarter beat), else cuts at the plan time and the card says "0.4 s off the beat" | Follows the plan; joins are timed in seconds |
| Real footage | The final cut follows it: short clip shortens that shot; spare footage can be used (see rule below) | Same |

**Footage rule (both modes).** Each shot has a planned length P and a real clean length R (clip length minus flaw windows).
1. R below P: the shot is shortened to R. Plain note on the plan card: "S10 has 4 s of picture, the plan wanted 8.9 s." Never trimmed silently. Offer: "Make a longer S10, or end the film on S09."
2. R above P: the plan length stays by default. Plain note: "S05 has 3 s more clean picture than planned." Under a calm direction (item 3) the planner spends spare picture on its own, up to half the planned length more, and says so. Otherwise it is an offer on the card, one tap to accept (recorded in `plan.changes`).
3. Engine clamp stays: plan, timeline and render report one number, the picture length (item 2 fix, part 1).
4. Music video, a shot shortened: its cut snaps to the last beat inside the real footage; the next shot starts there. Later cuts keep their own planned lengths and snap again, so every cut still sits on a beat and only the total moves. The card shows the song length only when it differs from the picture length.
5. Non-music, no grid to protect: shots just butt up; a join into the next shot is timed from the shortened end.

**How a project is marked (no new flag needed).** `project.format` already exists (`music_video | narrative_short | pov_short | explainer`) and Studio already sets it (`ui.py set_format`, `lgc.FORMATS`). Mode = `format == "music_video"`.
- Do NOT use `lgc.is_mv()` for this. It also returns true when `modules` contains `music_video`, and that module is a leftover on most projects: 17 of the 28 project folders are `narrative_short` with the module still listed (checked: baihu, eigen-bs/cd/cs/ed/pd/ss, eigenlab, eigenshorts, feixing, feixing169, formats, lenggong, linu, shuzhai, xueye, yumao). Run now: `is_mv(lenggong)` is True while its format is `narrative_short`. Only 6 projects are real music videos by format: changfengyao, jiuwanzi, jiuweihu2, jiuweihu3, jiuweihu4, yuxitan.
- `autoedit.make_plan` passes `music = (format == "music_video")` into `edit_plan.draft`. The planner stops deciding the mode from "does song.json have beats".

**Gating shot planning on a song (describe only, nothing built).** For `format: music_video`, the plan phase (`lgc.py` around line 770, the "shot ledger locked" check) and the NEXT list (`g_source`, already says "pick the song and its section") would add one soft blocker: "Pick the song first: shot times are built on its beats." Shots tab: when a song is measured, show each shot's time next to the nearest beats and warn when the shots add up to something other than the song section. Soft means Grace can waive it with a reason, the way every gate can, because jiuweihu3 uses a TikTok sound with no local file (`song.title` set, `guide_audio: null`). No hard lock.

**Existing music videos, so nothing breaks.** The new baseline applies only when a song with beats exists AND the shot times add up to the song section within 1 s. Otherwise the planner keeps today's beat allocation or the non-music baseline, and the card says why in one line. Checked against the files now:

| Project | Format | Song file and beats | Shots add up to | Song section | What the new planner does |
|---|---|---|---|---|---|
| jiuweihu4 | music_video | yes, `edit/song.json`, 24.0 s, 136 bpm | 88 s (target 85) | 24.0 s | Does not fit: keeps today's beat allocation, note "your shot times add to 88 s, the song section is 24 s; re-time the shots to the song to plan on your times". Approved `plan.json` (24.0 s, Nov 30 03:43) is untouched until Grace plans again; old plans carry no `mode` key and still render |
| changfengyao | music_video | guide mp3 in the project root (36.8 s), not in `source/`, so `song_candidates` does not find it | 39.5 s | 36.8 s | Does not fit by 2.7 s: same legacy path and note |
| jiuweihu3 | music_video | none (TikTok sound, no file) | 30 s (target 30) | none | No beats: non-music baseline on the shots' own times, note "no song file, so no beat snapping; add the song file to snap cuts to its beats". Replaces the 120 bpm placeholder |
| lenggong and other non-MV | narrative_short | none | 190 s | n/a | Non-music baseline: 190 s, not 210 |

The engine path needs no new feature: `edit_engine` already takes `xfade_in` (seconds) and `land_t` (seconds) next to the beat versions (`xfade_beats`, `land`), so non-music plans can be written in seconds. To confirm in the reproduce step.

## 1. Planner crashes on per-character feelings (decision B)
**Reproduce first.**
- Reproduced now: calling `edit_plan.draft` on jiuweihu3's real shot list (10 dict emotions, fake 120 bpm song) raises `AttributeError: 'dict' object has no attribute 'split'` at `edit_plan.py` line 255 (the `breathing_push` line). Log: `_review-scratch/proposal-v2/repro-run1.log`, script `_review-scratch/proposal-v2/repro.py` (a copy of `edit_plan.py`, real shots.yaml read only). The Nov 30 review run on the jiuweihu3 copy shows the same trace.
- Still a hypothesis: that line 255 is the only crash (the crash stops the run before the later lines are reached). The plan.md "Feeling" column and `plan.json` also carry the dict as is. Confirm on the copies after the helper is added, using the existing flat-emotion review script as the control.

**Data stays per-character; the helper only reads it.** `focus_feeling(shot) -> (who, text)`:
1. Optional `focus: <character id>` on the shot, if Grace or Studio ever writes one. None of the projects has it today.
2. Else the first character named in `emotion` that has a non-empty feeling. Evidence: shots.yaml has no focus, subject or "who is in frame" field. What it has: `emotion` keys and `blocking` keys name the same characters (jiuweihu3 10 of 10 shots, changfengyao 11 of 11, as sets), `camera_setup`, and `scenes.yaml` marks. The key order of `emotion` is the only focus-like signal, and on the 16 multi-character shots (6 in jiuweihu3, 10 in changfengyao) the first-named feeling falls in a different bucket from the old "strongest" in only 1 (changfengyao S01: swordswoman "still resolve" is steady, swordsman "weary calm" is quiet). Reproduced by `repro.py`.
3. Else (no focus info): a plain string (jiuweihu4 style, "her: quiet certainty; him: watching") uses the text before the first `;`, or the whole string when it has no "who:" prefix. An empty dict or empty string (lenggong, qiongqi) gives bucket `steady` and the card prints no feeling, as today.
4. The card's Feeling column shows "her: alert", the focus character, so Grace can see whose feeling drove the shot. Line 255's push text uses the same helper.
- Upgrade path, not now: pick the character whose blocking mark is nearest the camera's aim (`blocking.shot_layout` already computes frame positions).
- **Test:** jiuweihu3 and changfengyao shot lists (dict), a jiuweihu4 style string list, and a mixed list; no exception; the bucket follows the focus character; `focus:` overrides; the card shows the character.
- **Risk:** low. Open question for Grace: is "first named in `emotion`" really the one the shot is about? (S01 of changfengyao is the doubtful one.)

## 2. Plan, timeline and render disagree on length (decision A, rewritten)
**Reproduce first.**
- Reproduced now (a), the plan invents its length: lenggong has 190 s in shots.yaml (20 shots). `draft()` plans 210.0 s because `placeholder` mode sets the grid length to `project.yaml target_seconds` (210) at 120 bpm, and gives every shot `need = end - start` from `beats[...]` (6 s each, then the last shot L20 96 s). shots.yaml `time` is never read. Output in `repro-run1.log`.
- Reproduced now (b), new bug: the same lenggong run with no `target_seconds` (a 30 s grid for 20 shots) raises `IndexError` at `edit_plan.py` line 259. Not hit today only because the project sets 210. The non-music mode removes this path.
- Reproduced now (c), plan, timeline and file disagree, on the Nov 30 review previews (copies): map length against `ffprobe` of the file: lenggong 210.0 vs 108.0 s; jiuweihu3 24.009 vs 19.167 s; changfengyao 36.78 vs 13.5 s (partial clips). The fade-out never lands: jiuweihu3's file at 19.0 s, 0.17 s before its end, has mean brightness 87.6 (full picture) although the plan fades at 23 s.
- Still a hypothesis: the exact engine cause (`montage_segment` takes `D` from the piece numbers, not the file; `fit: last_piece` stretches `out` past the source; ffmpeg `trim` clips silently). Confirm first on a temp tree built like `tests/test_edit_plan.py`: a 4 s clip asked for 9 s, capture the map length, `timeline()` length and `ffprobe`. The three review numbers above already point to it, but the unit reproduction is the proof.
- Still a hypothesis: that seconds-based segments (`land_t`, `xfade_in`) render the same as beat-based ones. Confirm with a 3-shot temp plan written both ways and compared frame for frame.

**Fix.**
1. Engine (unchanged from v1, still right): clamp every piece's `out` to the source duration before computing `D` in `montage_segment` and `cut_length`; return a `clamped` note; `resolve()` fit raises a plain `RenderError` ("S10 has 4.0 s, the plan asks 8.9 s") instead of stretching. A no-op when pieces are in range.
2. Planner: `draft(..., music)` builds each shot's planned length from shots.yaml (`time` end minus start, else `seconds`), per section 0. Music mode: cut points from the song's beats, snapped within tolerance. Non-music: seconds, no `beats`, no `placeholder`, no "120 bpm placeholder grid" gap line, no `target_s` grid. The old `allocate()` stays only for the legacy music-video path in the table above.
3. `plan["length"]` = the picture length (sum of final shot lengths); `plan["song_end"]` kept for music videos. Gap lines become the two plain notes of the footage rule.
4. Fade out sits at the real end (follows from step 1).

- **Test (copies only):** lenggong-shaped temp tree: the plan adds up to 190 s, not 210; with `target_seconds` removed it no longer raises. A 4 s clip asked for 9 s: plan length, `timeline()` length and `ffprobe` agree within 1 frame; fade starts at length minus `fade_out_s`. A music-video temp tree with a fake song: every cut within tolerance of a beat or flagged. Regression: jiuweihu4 v12 still 720 of 720 identical frames, `test_edit_engine` 52/52, jiuweihu4's stored plan.json byte for byte the same until re-planned.
- **Risk:** medium (engine). The clamp is the only engine change; the planner change is new code on a new path, with legacy music videos left on the old path.

## 3. Direction words ignored ("quiet and slow") (decision C)
**Reproduce first.**
- Reproduced now: lenggong plan with direction "" and with "quiet and slow": mean shot length 10.55 s in both, identical moves and identical segments (`segments ==` is True). `calm` is computed at `edit_plan.py` line 117 and never read again. Log: `repro-run1.log`.
- Hypothesis: that every other effect of the mapping below is unconstrained by something else (for example a style lean that already forbids a move). Check per move when wiring the table.

**Mapping kept, one table `DIRECTION_PARAMS`; the 70 bpm placeholder is dropped.**

| Words | Extra footage | Weights | Peak entry | Hits | Join | Signature |
|---|---|---|---|---|---|---|
| calm, slow, quiet, gentle, still, breathe | spend spare picture, up to half the plan length more, never past the clip | quiet 1.5, steady 1.1 (who gets the spare picture first) | cut on action or a held beat, no flash | no punch, no burst | dissolve (`fade`), ink only if the style prefers it | freeze or none; never on shot 1 |
| energetic words (as now) | none, cut to the plan | as now | flash if the style allows | punch and burst, only where the style allows (item 4) | as now | step print |
| both or neither | none | as now | as now | as now | as now | as now |

Energy wins when both appear (as today). The first column replaces v1's "shot length cap in beats": the plan now owns shot length, so a direction can only change how spare footage is used. Card line at the top: "Your direction: quiet and slow, so spare picture is kept, soft joins, no flash or punch." Unknown words: "I did not recognise a direction word; using the style's defaults."
- **Test:** lenggong-shaped temp tree with spare footage on some shots: "" and "quiet and slow" differ in total length (calm longer), no `white_flash`, `punch_zoom` or `zoom_blur_burst` under calm, signature index above 0. Energetic output unchanged against a stored jiuweihu4 plan.json except new keys.
- **Risk:** medium, taste. Small word list on purpose.

## 4. Style "avoid" moves still used (decision D)
**Reproduce first.**
- Reproduced now: 武侠 plan on changfengyao's shot list (flattened emotions, fake 120 bpm song, loud 17 to 23 s): `lean(white_flash)` is `avoid`, yet S05 gets `white_flash` and `flash_in`. 现代 (`modern`) also uses an avoided `white_flash`. 仙侠 and no style show none. Log: `repro-run1.log`.
- Hypothesis: `light_leak` and `ink_bleed` fallbacks are ungated too. In the real deck 武侠 has no lean for them (reproduced as `None`), so no live failure yet; it matters only when a style marks them avoid.

**The precision.** 武侠 avoids the white flash between shots. A burst inside a shot is fine: it is the hit itself (`kb/craft/techniques.yaml`, `style_leans.wuxia.rules`: "A burst inside the shot is the hit itself and is fine; the white flash between shots is still avoided"). So the check is per move and per place: `white_flash` is a join, so it is barred in 武侠 and 现代; `zoom_blur_burst`, `punch_zoom` and `impact_burst` are in-shot moves and follow their own lean only. The avoid list lives in `techniques.yaml` under `style_leans`, filled from KB research with sources (xianxia/wuxia/modern entries already carry `evidence` and `sources`); the planner reads it and nothing else, with no avoid list in code.

**Fix.** `allowed(card)` = `lean(deck, style, card) != "avoid"`; every `_move(...)` for a join or an in-shot move passes through it. Peak entry order: `white_flash`, then `zoom_blur_burst`, then `cut_on_action`; first allowed wins. Card says what was skipped and why ("闪白 white flash is a no for 武侠, so the peak comes in on the cut; the burst inside the shot stays").
- **Test:** over the whole plan, for each style (仙侠, 武侠, 现代, none): no move or join id has lean `avoid`. 武侠: no `flash_in` in any segment, and the peak shot still carries its in-shot burst when the direction is energetic.
- **Risk:** low. The fallback chain always ends at a plain cut.

## Order of work and test rules
- **Step 0 (before any code), REPRODUCE-FIRST for each item:** on a throwaway copy, run the failing case, save the output, confirm the cause in a note under the item. Already done today for items 1 to 4 as listed above (`_review-scratch/proposal-v2/`). Still to do: the engine temp-tree case and the seconds-versus-beats render comparison (item 2). If a hypothesis fails, the fix for that item is re-scoped before any edit.
- Work order: 1 (unblocks every test), 4 (small, exact), 2 (engine clamp, then planner modes), 3 (last, taste). One writer on `bin/` at a time.
- Tests run on copies only. Before and after each run, a checksum of every real project folder (file list, sizes, mtimes) must match. Real projects are never planned, rendered or written by a test.

## What Grace sees (UX)
- One length on the plan card: "About 19 s of picture"; the song length only when it differs ("the song is 24 s").
- Mode line at the top: "Music video: cuts follow your plan and snap to the song's beats" or "No song: shots follow their planned length".
- Direction echo at the top of the card. Feeling column names the character. Notes are plain sentences with a next step; no file names, no ids, no em dashes.
- Skipped move lines use the Chinese and English names ("闪白 white flash").

## Seat notes (carried from v1, updated)
- UX and product: one length shown once; shortened-shot lines offer a next step; direction echo on top. Their v1 request for a "no song yet, shots follow their own length" mode is now this proposal's non-music mode, so the 70 bpm disagreement is closed.
- Design: calm joins are dissolves and no flash; check the dissolve against the teal and gold look with one join strip in the calm test; give the calm peak a longer hold (a two-beat slow push in music mode, 1 s in non-music) so it is not invisible. Step print stays off shot 1; for calm plans Lead keeps "freeze or none" and lets Grace opt in on the card.
- The seats should confirm or overwrite these; they were drafted by the Lead.

## Open questions for Grace
1. Is the first character named in `emotion` the one the shot is about? (Changfengyao S01 is the only shot where it changes the result.)
2. Old music videos whose shot times do not add up to the song (jiuweihu4: 88 s against 24 s; changfengyao: 39.5 against 36.8): keep today's beat allocation with a note until you re-time them, as proposed, or should the planner ask you to re-time first?
3. Calm direction spending spare footage (up to half the plan length): right reading of "extra footage can be used", or should extra always be an offer you accept?
