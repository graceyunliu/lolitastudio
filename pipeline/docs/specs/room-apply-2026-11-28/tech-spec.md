# Room proposals you can act on, drawer fixes, clip length: tech spec

Author: 🛠️ Lead engineer. Version 2, 2026-11-28 02:45 (New York); version 1 02:00. Reviewed by 🖌️ Product designer and 🗺️ UX researcher (review-of-tech-spec.md); see "Changes after review" at the end. Builds on SPEC-studio-room-v1-2026-11-26.md section 6.2 and section 7.

## Today (read in the code)

- `SEAT_SCHEMA.proposals`: up to 2 items `{kind, args, why}`. `read_reply()` keeps 2; `_post_result()` copies them to the bubble's `meta.proposals`; `_turn_body()` gathers all of them (posted or passed) and `aside_text()` makes one faint line. Nothing else reads them.
- House rules line 15: "You have read tools only ... is a proposal for Grace to approve"; line 28 lists kinds.
- Drawer write paths in `bin/ui.py`: `set_motion_prompt(pid, sid, text)` and `set_shot_field(pid, sid, field, value, after)`, both under `ui.LOCK` (`threading.Lock`), no backup.
- `review()` (`/api/review`): start, end, clip, unset, reject; writes review.yaml and takes.csv.

## A. Proposals

### A1. Seat reply

`SEAT_SCHEMA.proposals.maxItems` 2 to 6, `read_reply()` keeps 6. Item shape unchanged `{kind, args, why}`.

| kind | args | card |
|---|---|---|
| edit (shot field) | `shot`, `field`, `text` | edit |
| edit (file passage) | `file` (relative to the project folder), `find`, `text` | edit |
| frames | `shot`, `end` (bool), `n` (optional) | make |
| clips | `shots` (list) or `shot` | make |
| beat | `beat` (a beat id in groups.yaml) | make |
| stillscheck | none | make |

A `beat` proposal without a `beat` id, and every other kind (task, gate, version, apply_draft, move, park, post_tiktok, unknown), is "noted" in the faint line as today.

`bin/roomapply.py` (new, no Studio imports at module level) has `normalize(p)`: kind lower case; `edit_text`, `set`, `update`, `set_field` become `edit`; `new`, `new_text`, `value` become `text`; `old`, `from` become `find`; `shot_id` becomes `shot`; a one-item `shots` list on an edit becomes `shot`; field lower case, spaces and hyphens to `_`, then aliases `motion`, `prompt`, `motion_text`, `video_prompt` to `motion_prompt`; `camera_line`, `camera_move` to `camera`; `action` to `subject_action`; `start`, `start_frame_text` to `start_frame`; `end`, `end_frame_text` to `end_frame`; `sound` to `sfx`; `feeling` to `emotion`; `beat_title` to `beat`. An edit with field `beat` is a text edit, never a beat take.

`EDIT_FIELDS` (field to card words): motion_prompt motion prompt, camera, framing, composition, subject_action action, start_frame start frame text, end_frame end frame text, emotion feeling, set, sfx sound, beat beat title, lyric, notes. `set` and `emotion` only when the current value is text or empty.

### A2. Check, when the card is made (`roomapply.check(pid, p, shots)` -> (card or None, reason))

- Shot edit: the shot exists; field in EDIT_FIELDS; current value is a string or empty (never a list or map); text is a non-empty string up to 2000 characters; text (whitespace collapsed) differs from the current value, else "already says that".
- File edit: `file` resolves (realpath) inside `projects/<pid>/`; `.md` or `.txt`; no path part starting with `.` or `_`; first folder not `media`, `room`, `release`, `masters`, `clips`, `renders`; never `structure/stills-check*`; exists and under 1 MB; `find` occurs exactly once (else "the passage was not found" / "the passage is there N times"); `text` differs from `find`.
- Make: frames needs an existing shot (`n` 1 to 4, default 2 start, 1 end); clips needs existing shots (at most 12); beat needs a beat in groups.yaml; stillscheck none. Flags a seat can never set are dropped (`again`, `force`, `max_cost`, `allow_1080`, `token`, `model_ok`, `seed`).
- Failed: no card; faint line "Proposal from <Seat> could not be used: <reason>."
- Duplicate (same target and same text as a card already made this turn): no card; faint line "<Seat> proposed the same edit."

### A3. Room storage

In `run_one()`, right after `_post_result()` posts a bubble (status ok only; a PASS gets no card, its proposals stay in `meta.proposals` and in the faint line as "noted"), each card-kind proposal that passes the check becomes one line:

```json
{"id": "m_...", "kind": "proposal", "speaker": "cinematographer", "turn": "t_0031", "ref": "<bubble id>", "text": "S04 · motion prompt",
 "meta": {"pkind": "edit", "target": {"shot": "S04", "field": "motion_prompt"}, "text": "<new text>", "base": "<value when the card was made>",
          "why": "...", "label": "S04 · motion prompt"}}
```

A file edit has `target: {file, find}` and `base` = `find`. A make card has `pkind` frames, clips, beat or stillscheck, `target` = the cleaned args and `body` = the costFlow body (`{kind: "frames", shot, n, end}` and so on). State changes are new lines, never rewrites: `{"kind": "proposal_update", "ref": "<proposal id>", "speaker": "grace", "meta": {"state": "applied|dismissed|failed|started|undone", "reason", "msg", "backup", "before", "after"}}`. `_turn_body()` passes the not-carded proposals (passed replies, failed checks, other kinds) to `aside_text()`, plus the "could not be used" and "same edit" phrases. `_turn_recs()` includes proposal lines so later seats in the same turn read "Studio: card from Cinematographer, S04 · motion prompt: <new text>".

### A4. Live state

`room_state()` adds `proposals: {id: {state, at, reason, msg, stale, now, can_undo}}` folded from the update lines, computed by `roomapply.states(pid, lines)` over the whole room file (not only the lines after `after`), so a stale flag appears even when no new line came. shots.yaml is read once per call; the file text is cheap. New and failed edit cards compare `base` with the current value (whitespace collapsed); a difference gives `stale: true, now: <current>`. An applied card gets `can_undo` when the field still equals `after`.

### A5. Routes (ui.py, matched before `room.handle_post`, Origin and JSON content type checked like every Room POST)

| route | body | does |
|---|---|---|
| POST /api/room/apply | `{room, ids, force}` | applies edit cards in order -> `{ok, results: [{id, ok, state, msg, now}]}`; make cards refused ("opens in the page") |
| POST /api/room/undo | `{room, id}` | puts `before` back if the field still holds `after` |
| POST /api/room/dismiss | `{room, id, reason}` | state dismissed, reason cut to 120 characters |
| POST /api/room/started | `{room, id, msg}` | a make card's window spent: state started, Room line |

The page opens `costFlow(body, after)` or `checkDialog(after)` for make cards; those windows estimate first and spend only with their one-time token, as from the drawer. `costFlow` passes the spend answer to `after(s)`.

### A6. Apply (`roomapply.apply(pid, ids, force, writers)`)

`writers` = `{"motion": ui.set_motion_prompt, "field": ui.set_shot_field, "lock": ui.LOCK}` (ui.LOCK becomes an `RLock` so the writers can take it inside). For each id, under the lock:

1. The line exists, is an edit, state new or failed.
2. Current value (field from shots.yaml through `lgc.load`, or `find` occurs once in the file). Differs from `base` and not `force`: result stale, nothing written.
3. Backup: `shutil.copy` of shots.yaml (or the file) to `projects/<pid>/room/backups/<proposal id>/<name>`.
4. Write: `set_motion_prompt()` for motion_prompt, `set_shot_field(pid, sid, field, text, after=<previous field in the usual order>)` for the rest; a passage: read, replace the one occurrence, write.
5. Read back: `lgc.load(pid)` works and the field equals the new text (whitespace collapsed); a file holds the new text once.
6. Write or read-back failed: copy the backup back, `proposal_update` failed with the reason.
7. Else `proposal_update` applied (`backup`, `before`, `after`), a Studio line "Grace applied <Seat>'s edit: <label>." (event `applied`), and a row at the top of `projects/<pid>/room/changes.md` (When, What, Proposed by, Why, Backup).

Undo is the same with `before` and `after` swapped, line "Grace undid <Seat>'s edit: <label>.", state undone.

### A7. The page (ui.html)

- `renderRoom`: a `proposal` line draws `pCard(m, RM.props[m.id])` right after its bubble; `proposal_update` lines draw nothing. After `turn_end`, two or more New, not stale edit cards in the turn: the Apply all bar.
- No `proposals` in the poll answer (old ui.py): cards show New, Apply disabled, "Restart Studio from the Dock to apply."
- Word diff `wdiff(a, b)`: LCS over tokens (a Latin word with its trailing space, or one CJK character); capped at 400 tokens a side, else whole text shown as changed.
- Card open or closed and a half-typed dismiss reason live in `RM.ui`.
- After Apply or Undo: toast, `roomPoll(true)`, then `load()`; if the open drawer's video prompt box is dirty (value differs from its `data-orig`), the drawer is not redrawn and the toast says so.

### A8. Seats

House rules: the "You advise and read" bullet and the `proposals` line say: an edit is the whole new text of one field (or the exact passage and its replacement), a make is a request for Studio's window; Studio shows them as cards Grace applies with one click; never say you cannot write or that it is "a proposal"; at most 6. Pack: "Proposals in this room": open cards (label, seat), last 5 applied, undone or dismissed (with reason).

## B. Drawer (ui.html unless named)

- **B1**: the kept clip on the first screen gets `<button class="btn small ghost" data-a="unset" data-field="keeper_clip">undo</button>`; same `/api/review` unset as the Clips section.
- **B2**: `fig(f, cap, tag)` with a corner tag (`.ftag` START, END); `.farrow` between start and end; `clipFig(f)`: its own row `.cliprow` with heading "Kept clip", `.vframe` (dark 3 px border), `.vplay` overlay (pointer events off), CLIP tag, `.vdur` filled on `loadedmetadata`. The clip row is added after whichever frames branch ran (so chained shots show it), and for text-to-video shots.
- **B3** (`bin/lgc.py`, `bin/ui.py`, `bin/stillscheck.py`): one rule, `lgc.newer_than_check(v, f)`, replaces the four mtime comparisons (`ui.stills_check`, `lgc.check_covers`, `lgc.chain_end_state`, the newer-starts test in the NEXT builder):
  1. Manifest `structure/<check name>.stills.json` (written by `stillscheck.run()` from now on: name, size, sha1 of every still it was given): a listed still is newer only when its sha1 differs (cached by path, size, mtime_ns); an unlisted one is newer.
  2. No manifest: the versions the check's rows name for that shot (union of all its rows in that file), per kind: "start gpt2, end gpt1", "gpt1" (no kind: both), file names. A still `S04_start_gpt3.png` is kind start, tag gpt3. Named: not newer. Same family (letters) with a lower number than a named one: not newer (superseded). Otherwise newer.
  3. The rows name no version for that kind: newer only when takes.csv dates the still on a day after the check's day (from its file name). Same day counts as covered: takes.csv has days only, and a false alarm is what Grace reported; the manifest makes new checks exact.
  The file date is never used. `stills_verdicts()` orders the check files by name (day, then -2, -3 ...), not by file date, and each verdict carries `dir`, `shot`, `day`, `versions`, `manifest`.
  Known gap, not tonight: `bin/autofix.py` still compares file dates (lines 144, 240 to 304).
- **B4** (`bin/ui.py`, `bin/lgc.py`, `bin/ui.html`):
  - `review()` action `start` on the still that is now the end clears `end_frame_file` (and the other way round); answer `{ok, moved: "end"}` for the toast.
  - New action `start_only` `{shot, on}`. On: unset `end_frame_file` (takes.csv back to candidate), `set_shot_field(end_frame, "none: start only (set in Studio <date>)")` and keep the old text in `end_frame_was` (only if it was not "none: ..." already). Off: `end_frame` back from `end_frame_was`, `end_frame_was` removed. `lgc.end_needed()` already reads "none: ..." as no end.
  - Action `end` on a shot whose end frame text is "none: ...": puts `end_frame_was` back if there is one, else writes `end_frame: "<file>: set as the end in Studio <date>"`, so the plan wants that end.
  - `lgc.clip_frames(s)` -> `(start, end)` names: the one rule `_video_one()` uses (keeper_still or a still named in start_frame; end_frame_file, or end_frame naming an image file; none when text to video). `estimate()` adds `frames: {start, end}` to each clip item.
  - Page: Use as start and Use as end on every still not in use (natural one first); the morph hint and Start only under the frames; the dashed END slot with "Add an end frame"; "Sends: ..." in the Make clip window from `item.frames`, or from the page's own copy of the rule when an old ui.py sends none.

- **B5** (`bin/ui.html`): `drawerStep()` pickend and makeend return `clip: "plain"` (the step text stays). `clipsBody` ends with `#dclip2` "Make another take…" / "Make clip…" whenever a start frame is set, the project is text to video, or the shot is chained with its start in place, and the shot is not in a beat; same handler as `#dclip`. tests/test_drawer_steps.py's pickend expectation changes from `clip: ""` to `"plain"`; test_drawer_fix checks a shot with start, a clip, no end and a plan that names an end still gets `#dclip` and `#dclip2`.

## C. Clip length

`lgc.clip_seconds(x)` = `max(1, math.ceil(x - 1e-6))`: 10.0 -> 10, 9.2 -> 10, 4 -> 4, 10.0000001 -> 10. Used in `_video_one()` (line 1596, the shot's slot), the beat take (line 1428) and `ui.beats_state()` `billed_s` (line 1122). The Make clip window's length comes from the dry run of the same `_video_one()`, so the window and the clip agree. `videogen.py` gets an integer and does not round (Dreamina's CLI snaps to the nearest length the model allows, unchanged).

## Logging

Every Apply or Undo: the `proposal_update` line, the Room line, the `room/changes.md` row, the backup. Studio code changes: one docs/HISTORY.md row per area at the top and a CHANGELOG.md entry at the top; backups in `lolitagc/_to_delete/room-apply-2026-11-28/`.

## Tests

`tests/test_room_apply.py` (new) and `tests/test_drawer_fix.py` (new). Both build a synthetic project in TMPDIR with `lgc.py init`, tiny PNGs written by the test and `shutil.copy` only (never links, never a real project's media), fake claude in `replay` mode, no paid or real Claude call.

- room_apply: normalize aliases; check errors (no shot, list field, outside path, stills-check file, passage twice, already says that); maxItems 6; a replayed turn with 4 edits makes 4 proposal lines after the seat's bubble and no "noted" phrase for them; a passed seat's proposals stay noted; duplicate; apply one, apply several, stale, force, failed restores the file; backup equals the old file; changes.md row; Room line; undo and undo refused; dismiss with a reason; started; make cards refused by apply, jobs.jsonl and takes.csv unchanged; file passage edit; the HTTP routes on a test server.
- drawer_fix: B1 and B2 markup in ui.html; B3 on a temp folder (touched dates do not count, a new gpt version does, a lower one does not, a manifest with a changed picture does, takes.csv day fallback, check file order by name) plus jiuweihu4's yaml and check files copied (no media) with every still touched; B4 start_only on and off, end on a start-only shot, start on the current end moves it, clip_frames; C clip_seconds and the dry run of a 10 s shot says 10 s.
- `test_room.py`'s proposals check still holds (its `beat` proposal has no beat id, so it stays noted).

Safety for every run: sha1 of every file under `projects/*/media` and every `projects/*/*.yaml` before and after; nothing may change but the clips Dreamina is delivering.

## Migration and restart

Old rooms keep their proposals in bubble meta and the faint line. No line is rewritten. ui.py, room.py, lgc.py and stillscheck.py change, so Studio must be restarted from the Dock; ui.html is read fresh and works with the old server (Apply disabled with the restart line).

## Changes after review (v2, 02:45)

From review-of-tech-spec.md (Product designer, UX researcher): 1 Part C added; 2 B4 added; 3 labels "start frame text" and "end frame text" built server side; 4 `set` and `emotion` allowed when text; 5 seconding dropped, duplicates to the faint line; 6 cards only from posted bubbles, passed replies stay noted; 7 Undo route; 8 stills checks never touched; 9 no drawer redraw over unsaved typing; 10 the seat side tested with fake_claude replay; 11 old Studio state; 12 check files ordered by name and versions from every row of the shot; 13 versions per kind; 14 same-day rule said; 15 autofix gap named; 16 clip row for chained shots; 17 synthetic test project, copies only. From review-of-ux-spec.md: undo state, dismiss reason across redraws, Started shows the window's toast.

v2.1 (02:20): B5 added (coordinator, Grace 02:14). Designer and researcher read it against ux-spec B5 and usability-plan D7: agreed.
