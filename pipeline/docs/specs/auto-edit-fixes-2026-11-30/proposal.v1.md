# Auto-edit fixes: proposal for the four blockers

Lead engineer, 2026-11-30 17:05 UTC. Scoping only, no code changed. Source: `docs/reviews/auto-edit-2026-11-30/feedback.md` items 1 to 4. Order of work: 1, 2, 4, 3 (1 unblocks every test; 2 and 4 are small and exact; 3 is the only one with taste in it). One writer on `bin/` at a time. All tests run on throwaway copies built the way `tests/test_edit_plan.py` builds its temp tree; the checksum of real projects must be unchanged after every run.

## 1. Planner crashes on per-character feelings
- **Root cause:** `edit_plan.py` `_words()` and `bucket()` call `.split()` on `emotion`, and `draft()` line ~255 does `emotion.split(';')`. Newer shots.yaml has `emotion: {her: alert, man: calm}`. The dict goes in untouched from `autoedit.py` `make_plan`.
- **Fix:** one helper `feeling_text(emotion)` in `edit_plan.py`: str stays, dict becomes "her: alert; man: calm". `bucket()` scans all words and takes the strongest bucket (peak, awe, lift, quiet, steady in that order). Call it once in `draft()` when building `items`, so every later use sees a string.
- **Test:** add jiuweihu3 and changfengyao style shots (dict emotions, plus a mixed dict and str project) to `test_plan`; assert no exception, bucket is the strongest, plan.md shows "her: alert; man: calm". Also run the plan on the review's copies of both projects.
- **Risk:** low. A dict with an empty value, or a list; handle both (join non-empty values).

## 2. Plan, timeline and render disagree on length
- **Root cause:** (a) `draft()` hands each shot `need = end - start` from the beat grid and `pick_pieces()` returns less (`got < need`), but the segment keeps the full grid length; the gap is only a text line. (b) `edit_engine.resolve()` `fit: last_piece` stretches the last piece's `out` past the source; ffmpeg `trim` clips silently. (c) `montage_segment()` computes `D` from the piece numbers, not the file, so `montage_join`'s fade-out time, the map `length` and `timeline()` all report the planned length; the real file is shorter and the final fade lands after the picture ends.
- **Decision:** the plan clamps to real clip length, and plan, timeline and render report one number: the picture length.
- **Fix:** (1) engine: in `montage_segment` and `cut_length`, clamp every piece's `out` to `src_info['duration']` before computing `D`; if it clamped, return a `clamped` note. `resolve()` fit raises a plain `RenderError` ("S10 has 4.0 s, the plan asks 8.9 s") instead of stretching; `render` and `timeline` use the clamped `D`, so map, fade and file agree. (2) planner: after `pick_pieces`, if `got < need`, shorten that segment to `got`, push the next landing earlier (re-run beat landings from there), and set `plan["length"] = min(song_end, last segment end)`; `plan["song_end"]` kept separately. Gap line: "S10 has 4.0 s of picture, 8.9 s planned: shortened, the film is 19.2 s on a 24.0 s song." (3) fade out sits at the real end (follows from the engine fix).
- **Test:** unit, on a temp tree with a 4 s clip asked for 9 s: plan length equals sum of segment ends; `edit_engine.timeline()` length equals plan length; render to scratch and `ffprobe` duration within 1 frame of the map; fade starts at length minus `fade_out_s` (last frame brightness below the frame one second earlier). Regression: jiuweihu4 v12 still 720 of 720 identical frames (existing check); `test_edit_engine` 52/52.
- **Risk:** medium. Touches the engine that Phase 1 proved frame for frame; clamp must be a no-op when pieces are in range (the v12 check proves it). A shortened plan moves landings off the song's beats after the shortened shot; accept for now, and list the missing seconds as a gap (Phase 3 can fill with another take).

## 3. Direction words ignored ("quiet and slow")
- **Root cause:** `draft()` computes `calm` from `CALM_DIR` and never reads it again. Only `energy` is used (fw weights, burst, punch).
- **Small mapping (one table, `DIRECTION_PARAMS`):**

| Words | Shot length cap (beats) | Weights | Peak entry | Hits | Join | Signature |
|---|---|---|---|---|---|---|
| calm, slow, quiet, gentle, still, breathe | 16 (and clean length) | quiet 1.5, steady 1.1 | cut on action or a held beat, no flash | no punch, no burst | dissolve (`fade`), ink only if style prefers | freeze or none; never on shot 1 |
| energetic words (as now) | 12 | as now | flash if allowed | punch and burst | as now | step print |
| both or neither | 12, no change | as now | as now | as now | as now | as now |

  If both calm and energetic words appear, energy wins (as today). No song: placeholder grid uses 70 bpm for calm, 120 for the rest, and the cap above, so lenggong is no longer a 6 s metronome.
- **Fix:** replace the literal `12` at `cap =` and `nb_c =` with `P.cap`, `fw` from `P.weights`, gate the burst/punch block and the flash entry on `P.hits`, pick the join from `P.join`, and keep the signature off index 0 in all cases. Card shows "Your direction: quiet and slow, so longer shots, soft joins, no flash or punch."
- **Test:** lenggong-shaped temp tree, no song: plan with "" and with "quiet and slow" must differ in mean shot length (calm longer), contain no `white_flash`, `punch_zoom` or `zoom_blur_burst` in `moves`, have signature index above 0. Energetic direction output unchanged against a stored jiuweihu4 plan.json (diff only in new keys).
- **Risk:** medium, taste. Word list is small on purpose; unknown words change nothing and the card says so ("no direction words I know: using the style's defaults").

## 4. Style "avoid" moves still used
- **Root cause:** `draft()` line ~227 sets `tr = _move(deck, style, "white_flash", ...)` for the peak with no `lean()` check. `light_leak` (arrival) and `ink_bleed` fallbacks are also not gated. Only `sig_cands`, burst and punch check `lean(...) != "avoid"`.
- **Fix:** one function `allowed(card)` = `lean(deck, style, card) != "avoid"`; every `_move(...)` call for a transition or move passes through it. Peak entry order: white_flash, then zoom_blur_burst alone, then cut_on_action; first allowed wins; the card says which was skipped and why ("white flash is a no for 武侠, so the peak comes in on the cut").
- **Test:** assert over the whole plan: for each style in the deck (仙侠, 武侠, 现代, none), no move or transition id in `plan` has lean "avoid". Specific: 武侠 plan has no `flash_in` key in any segment.
- **Risk:** low. If a deck lists a card as both avoid and the only peak entry, the fallback chain always ends at a plain cut, so a plan always exists.

## UX note (what Grace sees)
- Plan card length is the picture length, shown once: "About 19 s of picture (the song is 24 s)". Timeline, plan card and rendered file say the same number. No "planned" and "real" pair.
- Shortened shot: one plain line in the gaps: "S10 has 4 s of clip, the plan wanted 9 s." Offer, not a warning: "Make a longer S10, or end the film on S09."
- Direction line on the card echoes what was understood. Unknown words: "I did not recognise a direction word; using the style's defaults."
- Skipped move line uses 武侠 and the move name in Chinese and English ("闪白 white flash"). No file names, no ids. No em dashes in any new wording.

## Seat reviews (drafted by the Lead in each seat's voice from their standing rules; the seats should confirm or overwrite)

**UX researcher / Product designer:**
1. Good that the plan card shows one length. Do not show both numbers when they match; show the song length only when it differs.
2. "Shortened" lines must tell Grace what she can do next, not only what happened. Keep the two offers.
3. The direction echo is the most valuable line here: it proves the words were heard. Put it at the top of the card, not in the notes.
4. Unknown-word message is right; do not add a word list to the card.
5. Disagreement with Lead: designer wants the 70 bpm calm placeholder dropped and a "no song yet, shots follow their own length" mode instead (matches Creative director item 2); Lead keeps 70 bpm for this round to avoid a new planner mode, and suggests it as the next ticket.

**Design (visual) seat:**
1. Calm mapping is sound: dissolve joins and no flash is the right quiet grammar; the freeze is fine if held at least 0.5 s.
2. Check the dissolve against the teal and gold look so the join does not wash out; add a join strip to the test for one calm plan.
3. Peak entry for a calm film should be a longer hold, not just "no flash", otherwise the peak is invisible; add a 2 beat slow push on the peak shot.
4. Disagreement: Design wants step print dropped entirely for calm plans; Lead allows freeze or none (as in the table) and lets Grace opt in on the card.
