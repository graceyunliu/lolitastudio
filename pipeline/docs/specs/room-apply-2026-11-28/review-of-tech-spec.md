# Review of tech-spec.md (version 1)

Reviewers: 🖌️ Product designer and 🗺️ UX researcher, 2026-11-28 02:25 (New York). Read against ux-spec v1, usability-plan v1, and the code.

## Missing

1. **Part C is not in the spec** (clip length rounding). `lgc.py` line 1596 `int(round((t1 - t0) + 0.99))` gives 11 for a 10 s slot; tonight S05 and S06 went to Dreamina as 11 s and S07 as 13 s (takes.csv shows "720p 11.0s" and "13.0s"). The same kind of rule is at line 1428 (beats) and ui.py line 1122 (`billed_s`). Ask: one function, used by all three; the Make clip window gets its number from the same dry run, say so.
2. **B4 is not in the spec** (start and end on any still, start only, what the clip sends). Ask: server action, where the old end_frame text is kept, how `lgc.end_needed` and the clip read it, and how the Make clip window learns "start + end" or "start only" from the same rule the clip uses.

## Part A

3. **Card label "start frame"** (designer): use "start frame text" and "end frame text", see review-of-ux-spec item 2. The label is built server side, so fix it there.
4. **`set` and `emotion`** (researcher): both are free text in jiuweihu4 and seats will propose them. Allow them when the current value is text; refuse when it is a list or a map.
5. **`seconded`** (designer): drop it (UX spec v2 has no seconding); a duplicate goes to the faint line.
6. **Passed replies** (researcher): say that cards come only from posted bubbles, so the faint line still "notes" the proposals of a passed reply. Otherwise `aside_text` lists them twice or never.
7. **Undo** (designer): UX v2 adds Undo on an applied card. Needs a route and the same stale rule in reverse (the field must still hold the applied text).
8. **`structure/` files** (researcher): add `structure/stills-check*` to the never-touch list.
9. **The drawer's unsaved typing** (researcher): Apply then `load()` redraws an open drawer; if Grace is typing in that shot's video prompt box her text is lost, or worse, she saves over the applied text without knowing. Ask: no redraw when the box is dirty, and a toast.
10. **Fake runner for the seat side** (researcher): the tests must show that a real seat reply shape (structured output with 4 edits) becomes 4 cards, using fake_claude `replay`, not by writing proposal lines by hand only.
11. **Old Studio, new page** (designer): ui.html is read fresh, ui.py is not. Until Grace restarts, the page will see proposal lines with no `proposals` state in /api/room, and /api/room/apply answers 404. Ask: the page shows cards as New with a disabled Apply and the line "Restart Studio from the Dock to apply" in that case, never an error box.

## Part B

12. **B3: the check file order also uses file dates** (researcher). `lgc.stills_verdicts()` sorts the check files by mtime, so a touched old check can win over a newer one. Sort by the name (date, then -2, -3). Also, in a check with two rows for one shot (jiuweihu4 stills-check-2026-11-28-4.md has S02 gpt2 and S02 gpt1), the versions named must be the union of the rows, not the last row only.
13. **B3 version rule needs the kind** (researcher): a row "start gpt2" says nothing about end stills. Match versions per kind (start, end); a kind the row does not name falls to the takes.csv date rule.
14. **B3 takes.csv dates are days only** (designer): every jiuweihu4 still and every check is dated 2026-11-28, so the date rule can only say "newer" when the still's day is after the check's day. Say that a same-day still with no manifest and no named version counts as covered (we prefer no false alarm; the manifest makes new checks exact).
15. **autofix.py still uses file dates** (researcher, lines 144, 240 to 304): out of scope tonight; name it as a known gap in HISTORY.
16. **B2 chained shot with a kept clip** (designer): same as review-of-ux-spec item 13.

## Tests

17. **Copies** (both): the new tests must build their project from scratch or with `shutil.copy`, never `copytree` with links, and must not touch jiuweihu4's media at all (clips are generating). Ask: a synthetic project with tiny PNGs, plus a copy of jiuweihu4's yaml and stills-check files only for B3.

Verdict: not ready to build until 1, 2, 4, 6, 7, 11, 12 and 13 are in.

## Second read (v2, 02:48)

Designer: the labels, the Undo state, the old-Studio state and the B4 "Sends:" rule match ux-spec v2. Researcher: every task in usability-plan v2 has a path (faked in the page or tested on copies); D3 depends on a restart, said in both. Agreed: build.
