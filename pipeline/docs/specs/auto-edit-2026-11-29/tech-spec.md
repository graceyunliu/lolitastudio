# Auto-edit in Studio: tech spec

Author: 🛠️ Lead engineer, 2026-11-30 (New York), for the pipeline chat. Pairs with `ux-spec.md` v4 (requirements R1 to R17). Written against tonight's code: `bin/ui.py` (Cut tab: `cut_list`, `set_cutfx`, `set_cutlook`, `render_compile`, `lock_cut`), `bin/ui.html` (`renderCut`), `bin/lgc.py` (`render`, `check`, gates and NEXT), `bin/room.py` (seat calls), and the tools built in the jiuweihu4 chat on Nov 29 and 30.

## 1. What exists today (built outside Studio, command line)

| File | What it does | Status |
|---|---|---|
| `tools/montage.py` | Renders a cut from a segment list (`projects/<id>/montage*.yaml`): per-segment render, then one ffmpeg filter graph joins them (concat or xfade), grades, adds grain, fades, optionally lays the song under it. `--preview` (half size), `--out`, `--spec`. `MONTAGE_PRESET`, `MONTAGE_CRF`. | Works; used for jiuweihu4 v4 to v12. |
| `tools/analyze.py` | Measures clips into `media/qc/material.json` (optical flow motion, pan, tilt, zoom, change, detail, uniformity, warmth, brightness; dead stretches, peaks, camera move per second, last-to-first frame matches). Needs numpy and OpenCV. | Works in the VM; not on Studio's Python. |
| `tools/techniques.py`, `kb/craft/techniques.yaml` | The technique deck (67 cards; aliases, kind, where, feeling, needs, prompts, edit settings, formats, style status, repairs, tests, sources), style leans, flaw list. The tool refuses a name on two cards and writes `techniques.md`; `find`, `plan`, `edit`, `repair <flaw>` views. | Works. Scores not yet stored (section 7). |
| `structure/edit-plan.md` | The plan format (story, material, feeling per section, style and signature, moves from the deck, gaps, length and sound, "Approved by Grace:"). `lgc.py` NEXT asks for it at the edit gate. | Hand-written by the Editor. |
| Song analysis | librosa in the cloud chat: tempo, beats, onsets, RMS loudness; result in `structure/tiktok-autocut-analysis.json`. | Prototype only. |

Planner inputs also include `kb/craft/mv-edit-study-2026-11-30.md` (seven reference edits: cutting rate follows loudness, lyrics on screen, one look per film, 空镜 sections, ink and light transitions).

Gotchas found on the way: xfade needs both inputs on the same timebase (normalise every input and every join output with `settb=AVTB`); a final render of 46 s at preset medium passed the 3-minute tool limit and left a broken file (use a job, section 5); `--out` without `.mp4` failed before Nov 30.

## 2. Data model

One folder per project version: `projects/<id>/edit/` (or `edit.<version>/` with versions).

| File | Content |
|---|---|
| `edit.yaml` | The cut: global (size, fps, grade, fade_out_s, song ref, bpm) and `segments` (section 3). The only edit source; the Cut tab reads and writes it. |
| `song.json` | Song measures: file, offset, tempo, beats, half-beats, loudness curve (10 Hz), loudest stretch. |
| `material.json` | Clip measures (analyze.py output). |
| `plan.md` | The plan card (edit-plan format), with "Approved by Grace:". |
| `versions/<n>/` | `edit.yaml` snapshot, `preview.mp4`, `map.json` (section 3), `score.json`, `review.md` (seat verdicts), strips (`strip-*.png`). Full render only for the last three and the final. |
| `feedback.jsonl` | One line per marker tap, note, manual adjust and verdict: time, version, segment, card id, verdict or text, scope. Never rewritten. |

Migration (R1): today's per-clip settings in review.yaml (`set_cutfx`: speed, smooth, trims, reverse, crop_pos, fades, zoom, flash, shake, glitch, blur_in, bw, ramp, freeze, transition, note) become one segment per kept clip, in Cut order. `_cut.look` becomes the global grade. Keep the old keys readable for one release.

## 3. The engine (R2)

Make `tools/montage.py` a module (`bin/edit_engine.py`) that ui.py, lgc.py and the job all call; `lgc.py render` and `render_compile` become thin wrappers.

Segment keys today: `clip`, `pieces` ([in, out, speed] list), `zoom` [from, to], `punch` {at, amount, tau}, `shake` {amp, start, end}, `whip_in`, `whip_out`, `flash_in`, `flash_out`, `rgb_hit`, `step_print` {at, dur, fps, smear}, `freeze` {at, dur}, `light_wipe_in`, `light_wipe_out`, `reverse`, `eq`, `xfade_in`, `xfade_type`, `repair`, `note`. Times inside a segment are segment time; effects after a freeze count the hold.

Add, to replace compile: smooth slow motion (minterpolate) on pieces below 1x; `crop_pos`; letterbox and 16:9; `keep_sound` per segment; `glitch`, `blur_in`, `bw`; `mirror` (hflip and hstack, for completeness; 仙侠 avoids it).

Add for beat locking: `land` (beat index where the segment becomes fully visible) and `fit: last_piece` (the engine moves the last piece's out point so the segment fills exactly to the next segment's landing, as the v12 planner did by hand); `xfade_in` given in beats (`xfade_beats`) and converted with the song's beat times, not a constant bpm.

`map.json` per render: for each segment the output start, landing and end, source clip and in and out per piece, and the output time of every timed effect and repair. Markers (R11) and notes (R12) resolve through it.

## 4. Measures (R3, R4)

- Clips (changed Nov 30, review item 7): `bin/measure.py` measures with ffmpeg and plain Python on Studio's own Python (frame difference, brightness, warmth, detail per tenth of a second; dead stretches, peaks, possible jumps, last-to-first frame matches). It reads `media/qc/material.json` from analyze.py too when that is fresher. Cached in `edit/material.json` by file size, date and measure version. analyze.py with numpy and OpenCV in `tools/python312` stays the fuller option (one-time install with Grace's yes); nothing needs it.
- Song (changed Nov 30, review item 7): `bin/song.py`, ffmpeg and plain Python, no install. Stores beats and half-beats as times, not a bpm grid; the song's tempo drifts. Loudest stretch: the highest 6 s mean of the smoothed loudness.

## 5. The auto-edit job (R8 to R10)

A job like video jobs: one line per step in `jobs.jsonl` (`kind: edit`), resumable from the last finished step after a restart (the server restarts itself when pipeline code changes). Steps: measure, repair pass, plan, wait for approval, then per round: build edit.yaml, render preview, score, strips, seat review, revise. Stop after three rounds, or when the score passes and no seat raises a new problem.

- Planner, repair pass and revisions are seat calls through `room.py` (Editor), returning a segment list as a proposal; Studio validates and applies it (seats never write).
- Review: Editor, Cinematographer, Creative director, one call each per round, each pack naming the strip PNGs (seat `--add-dir` must cover `media/qc`; verify in the first build). Each call is logged in `usage.jsonl`.
- Scorecard (R9) in code: cuts on a beat or half-beat within 1 frame; shot lengths 2 to 12 beats; effects per section within the plan's budget; no flash on frame 1; length within the target; `lgc.py check` passes. "No visible flaw at same-scene joins" is the seats' call on the join strips.

## 6. Endpoints and UI (R5, R7, R11 to R13)

New: `POST /api/song` (upload or pick a file), `POST /api/edit/direction`, `POST /api/edit/plan` (start or redo), `POST /api/edit/approve` (approve, change with text, not yet), `GET /api/edit/state` (plan, job progress, versions, score, map), `POST /api/edit/note`, `POST /api/edit/verdict` (marker taps and the lock card), `POST /api/edit/restore` (undo to a version). Existing `cutfx`, `cutlook`, `compile`, `lockcut` keep working on the new edit file.

Cut tab: plan card on top when there is no cut; player with the song; section strip over the loudness curve with beat ticks; markers; version cards with score lines and seat verdicts; note box with "at 0:12" from the playhead; adjust box under each segment.

## 7. Learning writes (R12, R14, R15)

Studio writes, never a seat. Per card in techniques.yaml, an `evidence` list: {style, by: research | kb | grace | team | retention, value: +1 | 0 | −1 or a seed, film, date, note}. `techniques.py` computes the score and label (weights and bands in ux-spec) and refuses unknown styles or values. Seeds from today's leans: prefer +0.6, allow +0.2, avoid −0.6, by research or kb. Writes go under a lock, with a backup and a HISTORY line; `feedback.jsonl` is written first so nothing is lost if the deck write fails. Style and always notes become rule lines read by the planner (a `rules:` list per style in the deck).

## 8. Phases and acceptance

| Phase | Builds | Done when |
|---|---|---|
| 1 | Data model, migration, one engine (R1, R2) | jiuweihu4's Cut settings and montage v11 and v12 render unchanged from `edit/edit.yaml`; compile and lgc render call the engine. |
| 2 | Measures, song, direction, repair pass, plan card, inbox (R3 to R7, R16) | On jiuweihu4 with the song: 136 bpm; the repair pass names the two v11 repairs; the plan opens with no hook and puts the ride on 15 to 21 s; Grace approves it in Studio. |
| 3 | Auto-cut job, scorecard, seat review, review screen, notes, adjust (R8 to R13) | From the approved plan Studio makes a cut in three rounds or fewer that passes the scorecard and that Grace rates at least as good as v12; a note at a time changes that segment. |
| 4 | Lock, learning, learned page (R14, R15) | After lock the moves used have new evidence and labels; the next plan for a 仙侠 film reads them. |

Each phase: tests (`tests/test_edit_*.py`: engine joins and timebases, fit to beats, score bands, deck check, migration), a CHANGELOG entry and a HISTORY row with the reason, per house rules.

## 9. Risks

Render time on Grace's Mac (measure in phase 1; previews at half size); ffmpeg 9.1 on the Mac versus 4.4 in the VM (check zoompan, gblur, rgbashift, tmix, geq, tpad, xfade once); dependencies in `tools/python312` (one-time install with Grace's yes); seat reviews add calls per round (three rounds × three seats at most).

## 10. Answers to the cross review (2026-11-30, before the Phase 1 and 2 build)

`review-of-tech-spec.md` raised 12 items; all are accepted. What changed in this spec:

| # | Item | Answer (what changed) |
|---|---|---|
| 1 | Where the direction lives | `edit/edit.yaml` gets `direction` (her line, word for word) and `deck_style`. The plan card quotes `direction`; moves it lets in are labelled "your direction". |
| 2 | Style names don't meet | `deck_style` (xianxia, wuxia, modern) is guessed once from the project's style folder (仙侠 or 山海经 words read as xianxia, 武侠 as wuxia) and shown on the card with a picker; if nothing fits, Studio asks. |
| 3 | Plan as data | `edit/plan.json` (sections, shots with beats and times, moves with reasons, repairs, gaps, status) is the source; `edit/plan.md` is written from it in the edit-plan format. Phase 3 builds from plan.json. |
| 4 | Buttons in Phase 2 | Approve: status approved, date, "Approved by Grace: <date>" in plan.md. Change: her words are saved on the plan and quoted; the plan stays a draft and the Editor redrafts with them (a seat call, built with the Phase 3 job). Not yet: stays a draft, and the Cut tab says so. |
| 5 | Inbox | New section 11. |
| 6 | Plain words | `GET /api/edit/state` returns the words the card shows (deck names in Chinese and English, the shot's beat words, times as 0:15); ids and file names only under details. |
| 7 | Song measure | Section 4 changed: `bin/song.py` measures with ffmpeg and plain Python on Studio's own Python 3.9 (band energy flux, tempo by autocorrelation, beats by dynamic programming, loudness at 10 Hz). librosa is no longer needed. |
| 8 | Repair pass, code and eye | Section 4b (new): three sources, kept per clip in `edit/flaws.yaml`: repairs already written on earlier cuts (read from every `repair:` line and the pieces around it), measure flags ("look here", never applied on their own), and the Editor's eye on the join sheets (`edit/sheets/`, a seat call in the Phase 3 job). Confirmed flaws stay on the clip, so every later plan starts from them. |
| 9 | Regeneration cards | A flaw with `fix: regenerate` in `edit/flaws.yaml`; Phase 2 shows it in the plan card's gaps. The Shots tab card comes with Phase 3. |
| 10 | R2's comparison | Phase 1 acceptance compares the engine with the old renderer on the same machine: the same ffmpeg commands (paths aside) and the same decoded frames at the joins and at sample points. The stored v11 and v12 files are compared by PSNR only, as a closeness measure. |
| 11 | Renders in the project | The engine takes a work folder. Studio keeps its cache in `media/renders/_work/` (segments named by a hash of their recipe, so a changed segment is the only one rendered again, and a killed render never leaves a half file that looks finished). Checks and tests render outside `projects/`. |
| 12 | Plan card length | The card: story line; song bar with sections over the loudness curve; one line per section (feeling, shots, moves and why); repairs; gaps; details folded. Buttons at the bottom. |

### 4b. Repair pass (R6)

`bin/edit_repair.py`. Input: the clips in the plan, their measures, `edit/flaws.yaml`, the shots' scenes. Output: per clip the usable windows after confirmed flaws, the repairs in order (trim, then hide, then bridge), and regeneration cards. Join sheets: at every join between two shots of the same scene, the last four frames before and the first four after; at the end of every clip longer than 6 s, its last 2 s. Each repair names the flaw (from the deck's flaw list) in plain words and what was done.

## 11. Inbox (R16)

Files dropped in `media/inbox` (images, as today, and now videos). A video is matched to a shot by its name: the shot id as a word (`jiuweihu4_S02.mp4`, `S02 take 2.mov`, `s02.mp4`); a name with no shot id, or with two, is listed once with a shot picker. Filing moves it to `media/clips/<shot>_v<n>_inbox.<ext>`, logs a take in takes.csv (type video, tool inbox, cost 0) and the Shots tab shows it as a take to review. `GET /api/edit/inbox` lists, `POST /api/edit/inbox` files (`{file, shot}` or all by name).
