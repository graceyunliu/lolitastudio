# Pipeline changelog

The full history, one row per change with the reason and the backup folder, is in `docs/HISTORY.md` (newest first). Entries below are newest first too; add new ones at the top, under these lines.

## 2026-12-24 02:10: Ten free background tracks in the music bank, labelled by story job
- Ten `BGM ...` files in `music source/`, measured by `music_bank.py`. songs-data.json gets role, job, feel, use_for, avoid_for, rights and source; songs.md gets the same in words. `quick/audio.py bgm <job>` finds them; `song` leaves them out. Studio's Cut tab matcher does see them.
- "Why Me" (MiyaVi Amore), already in the folder, was measured too. Its words map was written at 02:20 from the YouTube transcript (Grace's idea), and the method is in songs.md. Backup: `_to_delete/why-me-words-2026-12-24/`.
- `.gitignore`: `music source/*.ogg`. Backup: `_to_delete/bgm-2026-12-24/`.

## 2026-12-24 01:35: Sound effects get labels, plus 17 sounds from Meta's free pack
- `sfx/sources.csv`: new columns use_for, avoid_for, lands_at (measured) and credit for all 72 sounds. The 55 older wavs are byte-identical.
- `sfx/build_sfx.py`: META list (25 files in `sfx/_meta/`, CC BY 4.0, credit needed). `quick/audio.py` shows and searches the labels. Notes in sfx/README.md, kb/audio.md and kb/craft/editing.md 1d. Preview: `sfx/sfx_preview_meta.mp4` (56 to 72).
- Backup: `_to_delete/sfx-labels-2026-12-24/`.

## 2026-12-24 00:20: Quick mode asks for the taste page
- `quick/gate.py`: `status` names `kb/shenmei/taste-profile.md`; intent, script and edit_plan can't be marked done until their file has a line starting "Taste:" that names it and says how it was used. Steps already done stay done.
- Why (Grace, Dec 24): the page was loaded in Studio but nothing in quick mode asked for it. Backup: `_to_delete/taste-gate-2026-12-24/`.
- Taste page updated with the ten lines Grace ticked; two not ticked were left out; stillness is now "depends on the story". Record: `docs/specs/taste-update-2026-12-24/draft.md`.

## 2026-12-23 23:52: Audio guide and lookup tool (made in ChatGPT, logged by Claude)
- New `kb/audio.md` and `quick/audio.py` (read-only search of songs and sound effects). Pointers added in kb/README.md, songs.md and editing.md.
- No backup of the three edited files was found.

## 2026-12-23 23:10: The Cure remix marked as used in the Part 7 test cut
- songs.md "Used in" line only. Backup: `_to_delete/cure-used-in-2026-12-23/`.

## 2026-12-23 22:01: Song bank gets a words map per song
- songs.md and songs-data.json (`words_map`): who speaks, the feeling and what each part means with times, for 19 single songs. One More Step (ZELDA DAY) added. The line saying lyrics are not stored is removed.
- Backup: `_to_delete/song-words-map-2026-12-23/`.

## 2026-12-23 21:45: Two new songs in the music bank
- songs.md and songs-data.json: The Cure remix, and Stronger Than Yesterday (ZELDA DAY). Measured by music_bank.py, then fit, voice and lift notes added.
- Backup: `_to_delete/cure-remix-song-2026-12-23/`.

## 2026-12-23 14:13: gate.py shows why a step was reopened
- quick/gate.py `status` prints the last reopen reason while that step is still open. Nordic episode gates reset for story v4.
- Backup: `_to_delete/gate-reset-story-v4-2026-12-23/`.

## 2026-12-23 12:54: Story score, compare inside one round only
- quality-gates.md 2c: earlier videos are scored again beside the new cut. Backup: `_to_delete/story-score-round-2026-12-23/`.

## 2026-12-23 12:47: Story score and two-question check
- quality-gates.md 2c (YouTube Shorts story pieces, advice): what carries the story without words, what really changes, then the 12-question score; before credits, after the edit, after posting.
- structure.md, kb README, showrunner and independent checker cards, quick/gate.py step texts point to it. Log: `testing /story-scores.csv`.
- Backup: `_to_delete/story-score-2026-12-23/`.

## 2026-12-23 kb: principles over fixed rules

- `kb/README.md`: lessons are written as principles with examples; fixed rules only where one right answer can be checked.
- `kb/craft/editing.md`, YouTube Shorts: the opening lesson is now "Open on a question the viewer wants answered".
- Backup: `_to_delete/principles-2026-12-23/`.

## 2026-12-23 10:12: Story lessons from Frost Bride
- structure.md: let the viewer in on a secret; a relationship before scenery (YouTube Shorts, hypothesis).

## 2026-12-23 10:08: YouTube Shorts openings and endings
- editing.md: first-second event on a person, ending on a face with a question (Grace picks; YouTube only).

## 2026-12-23 09:48: Film lessons from eleven reference videos
- dialogue-scenes.md 40 to 44, structure.md (See, feel, choose; The line that turns the scene), seedance-prompting.md (faces, places and props block), composition.md, techniques.yaml (tilt, occlusion_cut).
- quality-gates.md 2b: stranger test, required for film cuts; gate.py names it in the film form.

## 2026-12-23 01:55: Form labels, everything by default
- kb README: unlabelled by default, one principle with a line per form, whole-lesson labels only when needed.

## 2026-12-23 01:52: Film and music video kept apart
- kb README: form scope with "Film:" and "Music video:" labels; editing.md planner rules labelled Music video; dialogue-scenes.md points films to it first.
- quick/gate.py: new `form` command, required before intent or source; status shows it with the files to open.

## 2026-12-22 19:51: Sound effects bank, free use
- editing.md 1d: no verdict needed before use; bad sounds noted in the edit and in sources.csv.

## 2026-12-22 19:49: Sound effects bank in the kb
- editing.md 1d: pointer to ~/lolitagc/sfx with its rules; quality-gates.md 2b principle 4: bank is the second resort.

## 2026-12-22 19:44: Packaging and release notes (YouTube Shorts)
- quality-gates.md section 3: Packaging (title, pinned comment, description, hashtags, related video, no end card, baked-in song).
- quality-gates.md section 4: reading early Shorts numbers, Part 5 baseline.

## 2026-12-22 19:38: Production lessons from the Dec 22 re-cuts
- quality-gates.md section 2: beat lock measured against the song; a character's state holds across a cut.
- structure.md: YouTube Shorts series part may end on an open question (hypothesis, YouTube only).

## 2026-12-22 04:57: Three more songs in the bank (batch 3)
- Dusk Till Dawn, Get You The Moon, Thank God.

## 2026-12-22 04:02: The recognisable moment
- structure.md section, L099, beat-card tell, seat pointers; quick gate wording; storylint prints ADVICE lines (never FLAG).

## 2026-12-22 03:31: Three more songs in the bank
- Sezairi It's You, SLANDER Love Is Gone (acoustic), Ali Gatie It's You.

## 2026-12-22 03:21: Three new songs fully measured
- Studio measure_entry v2 numbers, starting sections, voice lines; Infinity 122.0 BPM.

## 2026-12-22 03:17: Hits: timing before zoom and shake
- action-principles.md Editor row; impact_audit.py fix text.

## 2026-12-22 03:12: Picture detail check
- tools/detail_check.sh; quality-gates.md section 2 gets a Picture detail row. Studio's lgc.py check does not run it yet (Linear ticket).

## 2026-12-22 03:05: Text overlays without quality loss
- editing.md 1c: render text alone with alpha, overlay once; L098 note.

## 2026-12-22 02:10: Three new songs in the bank
- songs.md: Ordinary, Glimpse of Us, Infinity entries.

## 2026-12-22 01:55: Trending compilation snippet map
- songs.md: snippet starts, longest single-song stretches, warning not to pick windows by loudness jump.

## 2026-12-22 00:55: Keep the picture sharp
- editing.md 1c and L098 (edit phase).

## 2026-12-22 00:50: Hunt v2 tested
- Rule 15 and phrase rule 11 now carry a Tested line from the hunt MV v2.

## 2026-12-21 17:40: Story reference, Calliope (Grace's picks)
- Running gag to a pattern break, screen as dialogue, fixed visual anchor.

## 2026-12-21 16:05: Fight reference R35 (Grace's picks)
- Escalation by place and light, earned turn, escalating rhythm; deck: scale_contrast, rise_into_frame; L096, L097.

## 2026-12-20 11:10: Medley windows
- Two clean one-song windows for the hunt MV recorded in songs.md.

## 2026-12-20 10:40: Song bank, three songs
- Overboard, Snowman, YouTube Shorts trending compilation measured into songs.md and songs-data.json; music source/README.md points to the sheet.

## 2026-12-20 09:50: AlexNazarov_ai study (Grace's picks)
- YouTube Shorts: 16-second twist, reaction-face opening, key-line music dip, end on an object; L094 titles now a short caps line.

## 2026-12-19 15:10: Platform scope (Grace)
- kb/README.md Platform scope principle; YouTube Shorts findings tagged; L094/L095 text says YouTube only until AGE-469 adds a platform trigger in Studio.

## 2026-12-19 14:55: YouTube Shorts study (Grace's picks)
- Four Shorts openings in structure.md, Shorts opening text in text-overlay.md, L094 (titles) and L095 (Shorts plan) at the release gate, pointers on showrunner, editor, copywriter, growth cards.

## 2026-12-19 01:00: Three craft principles (Grace's picks)
- Everything earns its place; one lever per beat; wides rare and on purpose. Lessons L091 to L093 show in `lgc.py status` at plan and edit; seat-card pointers for cinematographer, seedance engineer, editor, independent checker, showrunner.

## 2026-12-18 19:30: Opening timing principles
- 2/5/15 rhythm and cold open then flashback added to kb/story/structure.md (Grace's picks from a 抖音 thread); editing.md points to them.

## 2026-12-18 17:20: Three new songs in the song bank
- One Last Time x 珊瑚海 (TikTok remix), QUEEN ENERGY playlist (10 tracks), 抖音热门古风 DJ 串烧 (12 songs, beat-matched, no gaps). Measured with librosa 0.11; backup in _to_delete/songs-2026-12-18/.

## 2026-12-17 12:15: Reverted the lone-facts change
- Grace decided against it. The four files are restored from _to_delete/lone-facts-2026-12-17/; ticket AGE-468 canceled.

## 2026-12-17 12:10: Lone facts in the room (hidden-profile trap)
- house-rules.md: lead with what only your files hold, naming the file; several seats from the same brief count as one point; a lone fact is answered, never outvoted.
- Chief of staff and independent checker cards; quality-gates.md 2b note merging. Code ask for source tags on claims: ticket filed.

## 2026-12-17 09:50: Story principles: character drives the story
- kb/story/structure.md "Character drives the story": five principles as questions, with the Nordic film as a worked example (proposed). Source note in kb/story/sources.
- rules/story-check.yaml common: five matching questions for the independent checker (live in `lgc.py storycheck` now).
- quality-gates.md 2b: the beat card's motive comes from the character lines; choice beats get their own row.
- Cards: showrunner, independent_checker, editor, staging_director, copywriter.
- Spec for `lgc.py storylint` (deterministic presence and link checks): docs/specs/story-principles-2026-12-17/spec.md.

## 2026-12-17 05:20: Follow the force (camera principle)
- action-principles.md rule 1: a principle, not a rule. Each beat says what the viewer must see and what the camera rides on; the camera hands off when the force passes. Example R34 (live-action battle, Dec 17), with the clip and notes in fight-refs.

## 2026-12-17 02:07: Keep this: a still Grace likes keeps its prompt and why
- AGE-459, first slice. Any still opened large (shot page, Scenes, References, Beats) has a **Keep this** button. One tap opens three or four picks written from that still's own prompt (written as a photograph, real skin, one light per face, the effect as a physical event, colour by zone, matte materials, an edit that locks the layout), one optional line, and Save. Kept is separate from approved.
- The prompt travels with the still: Studio reads it from the record it already writes beside every still it made or filed from a ChatGPT job. A still saved by hand has no record, so the panel asks for one paste, once.
- An edit ("same exact scene, change only...") is linked to the earlier still it was made from when that still is among its references.
- Each kept still is written to the project's `source/kept-stills.md` (file, tool, prompt word for word, picks, note); hand-written entries there are left alone. State is in `learning/kept-stills.yaml`. The choice is also logged as a debrief signal.
- A reason picked on two or more kept stills is proposed as one line for `kb/shenmei/templates.md`, "Stills Grace kept". Nothing is added until Grace taps Add; No changes nothing.
- Use: a ChatGPT stills job now shows, under each card, the closest prompt Grace kept in that project and records it as `started_from` beside the new still. Every seat already reads `source/`, so the kept prompts reach them too.
- Kept tiles show "★ kept to learn from". New module `bin/still_keeps.py` (the older `bin/kept_stills.py` is the stills-check approve list, unchanged). Tests: `tests/test_still_keeps.py` (9) and browser test `tests/test_still_keeps_ui.py` (16).
- Not done yet: Keep this on Inbox tiles before filing; matching a hand-saved ChatGPT still to a card id; a seat choosing the closest kept prompt for API stills.

## 2026-12-17 01:54: Seat tasks: the knowledge pack rides in the prompt
- Beat direction, beat prompt, take review and finishing tasks: the usage log (luozhen-yangye-3, Dec 12) shows each of these calls opening 15 to 30 files one at a time (the Creative director 416 turns over 16 calls, the Script supervisor 328 over 17, the Seedance engineer 143 over 6), and six beat prompts were once thrown away for one unopened file. The text files of the knowledge pack are now printed in the prompt (`capability_runner._carry`), up to 40 KB a file and 200 KB in all. A bigger file, and every image, frame sheet and clip, is still opened and still checked. The reading receipt counts a printed file as read. Not yet timed on a real call.

## 2026-12-17 01:43: Character bible parsed once per page load
- Page load: one page load read and parsed the character bible 57 times. It is now parsed once per change of the file, and every caller still gets its own copy. On luozhen-yangye-3 the page state went from 0.39 s to 0.22 s (sandbox, warm).

## 2026-12-17 01:41: Shot plan: the project's files ride in the prompt
- Shot plan speed: since Dec 9 the Cinematographer is the largest Claude cost (26 calls, 259 minutes of 478). After the Dec 11 change put the craft files in the prompt, a first draft still opened the project files and seat cards one at a time (20 to 36 turns, 7 to 11 minutes). Those now ride in the prompt as well, up to 40 KB each and 200 KB in all; a bigger file is still opened and stays on the reading list. The proof of reading is unchanged (it only ever covered the craft files). Not yet timed on a real plan.

## 2026-12-17 01:32: Faster page load, a salvage for format failures, scene sheets rebuild again
- Efficiency pass from Studio's own usage log (team/usage.jsonl) and a profile of the page state. Three agents worked in parallel; the lead integrated and tested.
- Page load: one refresh of a large project did about 2,800 deep copies and re-parsed 80 task artifacts with the slow YAML reader. The two file caches (lgc.yload, capability_tasks._load) now keep the parsed file pickled and hand out a fresh copy by unpickling; lgc.task_steps reads each task once, not once per event (1,630 reads to 478); capability_runner._load and the take-review list use the cached reader. Measured in the sandbox, warm: `project` 1.36 s to 0.68 s, luozhen-yangye-3 0.74 s to 0.39 s. tests/test_task_cache.py covers a hit, a rewritten file, and a caller changing what it was given.
- AGE-422: the usage log shows 23 "structured output retries" failures, 22 of them Dec 7 to 8 before the schema fix, one since (Dec 12, a beat direction). When the CLI gives up now, room.call_seat takes the seat's last complete attempt from the stream at no extra cost; if none is usable it fails in plain words. Unproven on a real failure: no raw failed output was on disk to confirm the stream's shape.
- Scene sheets: the visual bibles step writes a scene's props as a list of descriptions; scenesheet and blocking.draw_map expected placed props and luozhen-yangye-3's sheets stopped rebuilding. Both now draw only props that have a position.
- Found, already fixed earlier: on Dec 7 to 8 one take (project G07 v4) was reviewed 297 times by a retry loop. The stop after two failures (Dec 8) holds; no take has looped since.
- tests/test_drawer_fix.py copies only the stills checks it was written against (Nov 28): a stills check run on live jiuweihu4 on Dec 16 changed a verdict and failed the test with no code change.
- Seen and not changed: tests/test_perf.py fails one check ("jobs poll waits 60 s hidden") on untouched main; it is not in the fast lane.

## 2026-12-17 01:23: Code rules: lint, token on redirect, screen routes, secrets file boundary
- From the "All Code Is Slop (Except Mine)" principles the project adopted Dec 6 (a correction made twice becomes a check; the message names the fix). Four rules added to tools/repository_policy.py, run by tests/test_repository_policy.py in the fast lane on every commit. They need no installed linter.
- code.syntax, code.unused_import, code.fstring_without_fields: over pipeline/bin, the maintained tools and research. An import kept for its side effect says so with `# noqa`. Four f-strings with nothing to fill in were fixed (autoedit, debrief, plan_names, ui).
- code.token_follows_redirect: an Authorization header set through a headers dict fails (Dec 16: the GitHub token followed the artifact redirect to the storage host). The two Apify modules are listed with the reason they need it.
- code.screen_calls_missing_route: every /api/ address ui.html or demand.html calls must exist in the server code, exactly or under a prefix the server matches. All 100-odd addresses pass today.
- boundary.env_file: only lgc, ui, room, audience and moments_fetch may name `.env`; a new module that does fails and is pointed to lgc.env() and the existing savers.
- Not turned into rules, on purpose: unused local variables (19 today, several are deliberate tuple unpacking) and broad `except Exception` (62 today; needs a read case by case, not a ban).

## 2026-12-17 01:22: Squint test removed (AGE-416 cancelled)
- Removed the squint test (bin/squint.py and its test): AGE-416 was cancelled Dec 16 and nothing used it. Copies are in _to_delete/squint-2026-12-16/.

## 2026-12-17 01:21: Code review: five bugs fixed, dead code and tracked safety copies cleaned up
- Code review pass, Dec 16 (pyflakes and vulture over bin, tools and research; manual read of the Dec 12 to 16 code).
- Bugs fixed: debrief proposal ids could repeat after a pending proposal was dropped between two decided ones (approve could hit the wrong one); a weekly report that waited out a plan limit left its file, comment text included, in pending/ for ever (now removed once merged, YouTube 30-day rule); a weekly run with no moments was not remembered and could be merged twice; the "run didn't arrive" deadline used a fixed UTC-5 and was an hour off in summer (now America/New_York); lock_cut added the tools folder to sys.path on every lock.
- Removed, no behaviour change: 14 unused imports; 5 functions nothing calls (audience_tests.describe_angle, autoedit.song_state, edit_plan.t_mmss, plan_names._all_props, staging_step.beats_of).
- Git: Studio's .<name>.previous safety copies (20 files in 6 projects) are no longer tracked and are ignored; they stay on disk. They changed on every save and filled every status and diff.
- Looked at and left alone: no shell=True, eval or unsafe yaml load anywhere; uploads sanitise file names; file serving goes through allowed_path; the server binds to 127.0.0.1 and refuses POSTs from other sites.

## 2026-12-17 01:20: The bundled ffprobe answers -of json, so frame reviews and the Editor review can run on the Mac
- Found while filming Studio demos (Aurora Lake, Cut tab, Dec 16): every clip and the cut failed the frame review with "could not read the video: Extra data: line 1 column 4", so the Editor and Independent checker never ran on any edit. Cause: `tools/ffprobe` is a stand-in script (the bundled ffmpeg has no ffprobe) and it ignored `-of json`, printing CSV ("720,1280") to `frame_review.probe`, which parses JSON. It also ignored `-select_streams v:0` and did not know `avg_frame_rate` / `r_frame_rate`.
- Fix, for every production: the stand-in now prints JSON when asked (`{"streams":[...]}`, `{"format":{"duration":...}}`), filters `v:0` / `a:0` style stream picks, and reports frame rates from ffmpeg's "fps" and "tbr". CSV answers are unchanged. Checked with a fake ffmpeg banner: `frame_review.probe` now returns {w:720, h:1280, fps:24}. Not yet reviewed by a second checker; a real ffprobe on the Mac would make the stand-in unnecessary.
- Second cause, same review: the bundled ffmpeg is version 8, which removed `-vsync`, so the frame sheets failed ("Unrecognized option 'vsync'"). `frame_review.sheets` now passes `-fps_mode passthrough` (same meaning as `-vsync 0`, available since ffmpeg 5.1). Checked the exact command on ffmpeg 6.1.

## 2026-12-17 00:40: Debrief: what Grace kept and picked; pick questions before a reference study is filed (AGE-418)
- AGE-418, free signals: Studio now logs the two choices no file kept: the story direction Grace picks and the ones she passes over (in `approve_source_direction`), and the edit version she keeps, approves or goes back to (autoedit keep/approve). They go to `<project>/learning/signals.jsonl`. `debrief.signals` reads them together with the takes log (takes and stills kept and rejected, and why, counting the one-tap causes and grouping older free-text reasons as "your own notes"). The Cut tab debrief shows them under "What Studio noticed" as soft evidence; nothing is filed from them.
- AGE-418, reference studies: before a study is filed, its review asks three pick questions written from the study itself (What pulled you in? Where would you use it? Which of these should the team be able to propose?). Picks lie beside the staged study (`interview.yaml`); on approval only the uses and moves she ticked go into a new concept card, and the picks are kept in the saved study. An unanswered question changes nothing. Route: POST /api/reference-study/picks.

## 2026-12-16 23:34: Weekly moments: saving a token checks right away
- Weekly moments: saving a GitHub token now starts a check at once. On Dec 16 the token was saved but the page kept saying "add a token" for up to 6 hours, because the last check (the one that found no token) still counted. First real run the same evening: the Dec 15 report downloaded through the redirect fix and gave 4 moments over the bar and 1 building up.

## 2026-12-16 23:19: Token stays with GitHub on redirects; debrief works on beat films (review fixes)
- Weekly moments (review finding): GitHub answers an artifact download with a redirect to a storage host that is not GitHub, and Python's urllib copies headers set in `headers=` onto the redirected request, so the token was sent there and the download would have been refused every week. The token is now an unredirected header: GitHub gets it, the storage host does not. New test uses a real local server that redirects like GitHub (the old tests used a pretend connection and could not catch it).
- Debrief on beat films (review finding): a kept beat take had an empty label, and the "what carried this film" and "not repeat" questions skipped beats. Now a beat is labelled by its title from groups.yaml, its shots' camera, framing, emotion and transitions count for it, and a beat retried 3 or more times can be named. Kept takes come first; approved stills stand in only when no take was kept. Checked on project (罗真与杨也 beat cut), jiuweihu2 and luozhen-yangye-3.

## 2026-12-16 22:47: Weekly moments: Make this waits for the build (AGE-454)
- Weekly moments: Make this is shown but disabled ("coming soon") until building from a moment ships (AGE-456), as the ticket asks; before, it marked the moment Making with nothing behind it.

## 2026-12-16 22:44: Weekly moments list: filter label and trend arrows (AGE-454)
- Weekly moments list fixes found in the browser: the chosen filter pill lost its label (aria-current painted the text the same red as the button; it now uses aria-pressed), and a flat trend printed a stray dot; the trend shows an up arrow when the latest week is above the mean of the earlier ones, a down arrow when below half of it, otherwise none (as the spec says). Browser test extended: 9 passed in Chromium.

## 2026-12-16 22:41: Weekly moments: fetch, matcher and the list in Demand Research (AGE-451, AGE-453, AGE-454)
- AGE-451: new bin/moments_fetch.py. A read-only GitHub token (Actions: read) is checked against the artifacts list before it is saved in pipeline/.env, with plain words for a wrong, under-scoped or unknown token; no screen or log shows it. Studio checks on start, every 24 hours while running, and when Demand Research opens if the last check is over 6 hours old. Each new topic-mining artifact is read once, in memory (only report.json; no zip is kept). Past Tuesday noon New York with no run dated this week, the page says the run didn't arrive. Errors only become page state.
- AGE-453: one small seat call per report (Showrunner seat, low effort) answers, per new want: same as an earlier moment, one of Grace's Video ideas, a dismissed moment, or new. Unknown ids count as new. A match to an idea makes no row and writes "+N this week" on the idea (`support_note`). On a plan limit the report waits in pending/ and is matched after the reset.
- AGE-454: Demand Research has a Weekly moments item above Your studies with the new count; the list has New, Later, Making, Not for me and All with counts, rows with lane, tag, people, "Seen N weeks" and the trend, and Make this, Later and Not for me (with the four optional reasons). The GitHub token form shows there until a token is saved. Routes: GET /api/moments, POST /api/moments/token, POST /api/moments/decide (records who decided). Make this records the decision only; creating the idea and project is AGE-456.

## 2026-12-16 22:36: Miner ships report.json only; Weekly moments store (AGE-450, AGE-452)
- AGE-450: the topic miner ships report.json only. The workflow uploads `topic-mining-out/report.json`; mine.py no longer writes raw.json (every comment read) and no longer reads or creates backlog.json: matching against what Grace has moves to Studio (Weekly moments 1.4). `coverage` stays in the report, empty. New `run.top20_likes` (likes of the run's 20th most liked kept comment) feeds Studio's evidence bar. README updated. Not yet proved by a manual Actions run (the ticket's done-when).
- AGE-452: new bin/moments.py, the Weekly moments store in demand_research/moments/ (gitignored): one entry per moment with a row per week, support totals, the evidence bar (3 people across weeks and one sample at or above its run's top-20 likes), Later coming back under New for one week only on new support, Not for me reasons, decisions that must name who decided, per-run funnel/cost/can't-make files, and the 30-day cleanup (sample text deleted, likes, dates, links and counts kept). Takes the matcher's answer as an input; the matcher is AGE-453.
- test_plan_review_ui: its throwaway kb now has techniques.yaml (needed since AGE-460 made it by-need) and debrief-picks.md; it had been failing on a missing file.

## 2026-12-16 22:26: Dead-area check calibrated and in the take review; debrief browser test (AGE-408)
- AGE-408: the dead-area check is calibrated and wired in. On 九重天 take 1 (testing /jiuchongtian/), B's flat blue disc reads texture 2 to 3 and changes 1 to 5 between frames; A's cloud ring reads 6 to 17 and 3 to 15. New thresholds MOVE 6, FLAT 4, MIN_SHARE 0.06; motion is measured between neighbouring frames (a camera push through a flat disc still counts as dead). New `deadarea.dead_spans(clip)` reads a take at 4 frames a second in 1.5 s windows: B is flagged at 0 s (the first gate), 8 to 10.5 s (the crane shot), 14 s and 25 s (a soft sky behind two faces); A is not flagged anywhere. The take review evidence now lists these spans as advice; nothing is rejected by it.
- Browser test `tests/test_debrief_ui.py` (UI lane): ticks, saves, approves and rejects in the Cut tab debrief against a throwaway Studio and checks the kb file; checks the Story tab add-on button. Ran in a Linux sandbox with Chromium: 9 passed.
- Fast lane gains six cheap suites from Dec 12 to 16 (debrief, add-on suggestions, beat people refs, dialogue no auto song, prompt reread, review room master).

## 2026-12-16 22:21: Emotion entries by need, add-on suggestions, debrief screen (AGE-448, AGE-394, AGE-418)
- AGE-448: the emotion vocabulary (`kb/story/emotions.md`, 13 entries) loads by need. bin/pack_libraries splits it on `## `, matches each entry's heading words and Trigger words against the task's beats, shots (including their `emotion` and `set`), lines and story, and gives the task an index of every entry plus only the matched entries. Writing entries (叠词, scenery as feeling) load for the release and script packs. The job record lists the entries and why (`library_selection.emotions`). The six packs that loaded the whole file now list it under by_need. On luozhen-yangye-3 a whole-project task gets 6 of 13 entries.
- AGE-394: develop_source may return `suggested_modules` (module plus one line why); both instructions ask for it, neither schema requires it. The Story tab shows each add-on the project lacks with an Add button that uses the existing add-ons route.
- AGE-418, second slice: the Cut tab shows the debrief (tick boxes, Save my picks), then each proposal with Approve and Reject. `kb/shenmei/debrief-picks.md` exists and loads beside taste-profile.md in the nine packs that load it.
- knowledge_health_service.compact takes `now`; test_knowledge_health had started failing on Dec 14 because compact read the real clock.
- 124 stray temp files from the Dec 12 full-disk test runs moved out of pipeline/ to _to_delete/tmpdirs-dec12/.

## 2026-12-14 14:11: Screening picks filed (Aurora part 3 V3)
- quality-gates.md 2b: Grace picked fixes by watching 2 to 4 variants per note. Principle 2: avalanche push-in plus the take's own rumble (no shake), ring fast burst then 0.6x hold, slam crash zoom with no white flash. Principle 4: the take's boom on the flash with no song dip, song down 5 dB under her breath. The 3.9x pull-down was cut by principle 5 but is not filed (Grace unsure). Backup: _to_delete/screening-picks-2026-12-14/.

## 2026-12-14 about 13:55: Beat cards and a speed map
- quality-gates.md 2b: the intent is written as one beat card per beat (task, motive, situation, feeling, speed lane); the lane follows from the other columns. Principle 5 notes why speed falls to the edit (one generation, one speed). Editor card: plan the speed map before the first cut.

## 2026-12-14 about 13:45: Screening review: show, don't ask
- quality-gates.md 2b step 3: for each likely miss, cut 2 or 3 short variants of the moment (no credits) and let Grace pick by watching; her pick is the finding. First run on Aurora part 3: avalanche, ring and slam notes confirmed and filed under principle 2.

## 2026-12-14 about 13:35: Screening review principles confirmed
- Five principles now (Grace's picks): intent decides; every move picks a lane; bodies match the stakes; music videos tune the take's own sound under the song; change speed inside the move. Contrast dropped as too rigid. Library sound effects are not added by default.

## 2026-12-14 about 13:22: Screening review: principles, not rules
- quality-gates.md 2b now works from six principles asked against each film's intent; Grace's confirmed findings sit under them as Seen-in examples (aurora cont v3: ice spike with no sound, the in-between fire crawl and weak eruption, the casual walk). New principles only with her yes.
- Seats: Independent checker leads; Cinematographer (principles 2, 3, 6) and Creative director (4, 5) add up to three notes each. Card pointers added. Studio version: AGE-464.

## 2026-12-14 about 12:59: Screening review after the cut check
- kb/craft/quality-gates.md section 2b: the Independent checker writes down the film's intent from its own files, watches the finished cut twice at real speed with sound, then compares cut and intent on motion pacing, the emotion curve and effects with sound. No fixed shape; each finding is likely a miss or maybe a choice. Verdict PASS, FIX or RESHOOT, with a one-page strip for Grace.
- Pointers on the independent_checker and editor cards. Already loaded via output_check, edit_planning and edit_review. Studio version: ticket filed. Backup: _to_delete/screening-review-2026-12-14/.

## 2026-12-13 23:55: Song bank: two new mixes added
- Measured once (loudness every second, track starts from quiet gaps): `【BGM】中國玄幻風純音樂 走進仙俠的世界.mp3` (1 h instrumental 仙侠 BGM, 30 clean track starts, music ends at 59:55) and `好听的古风DJ，TOP10 ….mp3` (36 min 古风 DJ remixes, 9 of 10 track starts found because of crossfades, first-guess tempo per track in `track_tempos`).
- Entries in kb/shenmei/songs.md and songs-data.json (new optional keys: `music_ends`, `track_tempos`). Backup: _to_delete/songs-add-2026-12-13/.

## 2026-12-12 22:49: End-of-film debrief: questions from the film, picks become proposals (AGE-418, first slice)
- AGE-418, first slice (back end and routes; no screen yet). New bin/debrief.py: when a cut is locked, Studio opens a debrief in `<project>/debrief/debrief.yaml` with up to three multi-select questions written from the film's own files (shots kept, camera moves, framing, emotion and transitions of the kept shots, shots that took the most files to settle). Every option names the shot it is about.
- Picks become proposals (tested, taste_for, taste_against), pending. A skipped question is not an answer. One tap approves or rejects each; approval appends one line to `kb/shenmei/debrief-picks.md`, rejection files nothing. Routes: /api/debrief/answer, /api/debrief/decide (records who approved); the project state carries `debrief`.
- Not done: the Story/release screen for the debrief, loading debrief-picks.md into the seats' knowledge packs, the free signals, reference-study interviews and the blind taste check.

## 2026-12-12 20:01: Release record written when a cut is locked, with the checker's agreement (AGE-437, AGE-431)
- AGE-437: locking a cut now writes `release/release-record.md` in the project (tools/release_record.write_record): what was made, what it cost, the checks the kept stills passed, overrides, and what the record cannot see. A failure to write it never blocks the lock (it prints to stderr).
- AGE-431: the same file ends with how often the stills check and Grace agreed (approved KEEPs, rejected FIX/REDOs, too lenient, too strict). Still missing: a before/after number when a check prompt changes, and a place on a Studio screen.
- test_release_record covers the file and the lock_cut wiring.

## 2026-12-12 17:30: Five sound layers in the take check; SeedAudio to-try (kb only, no code)
- quality-gates.md section 1 item 4 checks ambience, environment, foley, voice and music separately. to-try row 35: SeedAudio 1.5, one paid test with Grace's yes.

## 2026-12-12 07:12: Dialogue cuts get no automatic song; one re-read try for beat prompts; take review sees approvals
- Dec 12, luozhen-yangye-3 testing, three fixes from Grace's tester patches.
- A dialogue project's cut no longer picks up a lone song file on its own (autoedit.is_dialogue); Grace sets a song herself if she wants one.
- A beat prompt whose seat skipped a required file (prompts.yaml, source-provenance.yaml) gets one more try that names the skipped files before the six prompts are thrown away. Any other error still fails at once; a second skip fails.
- The take review reads shots with the active version's overrides and the approvals in review.yaml laid over them (capability_runner._shots_with_approvals), so a room master whose start frame is approved no longer looks unapproved ("S02: approve a master for 展厅 in Scenes").

## 2026-12-12 07:04: A beat's people are found by bible name as well as picture id
- Dec 12, luozhen-yangye-3 G4: the beat was refused ("not in the start frame: 罗真 (S14)") although her approved picture goes with the Dreamina take. Her picture is filed as `luozhen` with `character: 罗真`, but blocking names her 罗真.
- lgc.referenced_people(p) now counts both a picture's id and the bible names it carries (`cast:`, `character:`), and group_info uses it for the presence check. An unapproved picture, or one without a file, still does not count.

## 2026-12-12 06:15: Scene looks read from the visual bibles; face-only labels; stills checks not required reading
- Dec 11, luozhen-yangye-3, second night of stills (patch from Grace).
- The look a bible gives a person for a scene is now read in both shapes: a key ending in scenes2_3 (hair/wardrobe/makeup) and the visual bibles step's 「公寓造型（过去线，第2/3场…）」 with 发型/服装/妆容. A scene id such as 第2场+第3场 matches a look written for scene 2 or 3. A reference id (luozhen) is looked up through its master's bible name (罗真).
- When the bible dresses a person for the shot's scene, their reference picture is labelled "face and build only" (images.master_label, videogen.shot_masters), so the label and the prompt agree and the stills check stops sending that disagreement to Grace.
- A decision that names a reference id no longer adds it to "People in frame" beside the person it stands for.
- Stills-check files in `structure/` are no longer required reading for prompt tasks (task_pack.scope_pack): after six checks the Creative director opened only the first and last, and a group's direction was thrown away.

## 2026-12-12 05:07: Music bank: scanner, matcher, Cut tab row (AGE-462)
- AGE-462: music bank. Measure each song once, match the bank to the rough cut, show two matches in the Cut tab.
- Scanner (`bin/music_bank.py`): audio files in `music source/` whose sha1 is not in `kb/shenmei/songs-data.json` are measured once (song.py, sections, quiet breaks, loudness per second) and appended to songs-data.json and songs.md. The same sound under another name is never measured again; a mix over 20 min only gets loudness and track starts; the mp4 is skipped. It runs in the background when Studio starts and behind "Scan the folder" in the Cut tab.
- Matcher: the rough cut's energy per second (the plan's shots and their measured motion), its payoff (the plan's peak) and its held shots, slid against every banked song (shortlist first). Score: loudest stretch on the payoff, quiet stretches under the held shots, curve shape. No AI call. The top 2 songs come with the section and a one-line reason. `shortlist:` in `source/song-brief.md` names 2 or 3 songs.
- Cut tab: "From your music bank: best matches for this cut" in Direction and song, with the song's loudness under the cut's energy. "Use this section" sets the song from the stored numbers (no decode), copies the file into the project and drafts the plan as today; the edit gets `audio_offset`. "Add another song" stays. Dialogue projects get no bank row.
- Fit proposals after the song is picked: hold or trim the shot before the payoff by under 0.5 s, move the biggest hits onto beats, or shift the song's section start. Approved together; video edits go into the plan's draft edit and the plan goes back to draft.
- Limits: Studio does not detect singing, so `vocal_spans` stay empty for new songs; section edges are loudness changes, not timbre; tempo can read double or half (check by ear).

## 2026-12-12 05:05: Music bank catalog (kb, packs and cards; no code)
- The 8 songs in music source measured once into kb/shenmei/songs.md and songs-data.json; loaded for music_video projects; song shortlist at source, lock after the rough cut (editing.md). Scanner, matcher and Cut tab: AGE-462.

## 2026-12-12 02:11: Cut check, anchor cut, retention import (AGE-461 items 6 to 8)
- AGE-461 items 6, 7, 8.
- Cut check (`bin/cut_check.py`, printed by `lgc.py check`, saved as `qc/<render>-cutcheck.json`, and handed to the Editor review and the independent checker with the joins sheets): six dimensions, each with a time on every finding. Opening (movement in the first 0.5 s, black at frame 1, time of the first face), story (planned shots present and in order, and where each lands), rhythm (lengths against the plan, bursts with no rest, twin long holds), joins (last frame before and first frame after every cut on a sheet, with the brightness change), sound and picture (each sound onset against the nearest picture hit, in frames), text (burned subtitles read back with OCR against the script, and reading time). Studio measures; the Editor and checker judge; nothing fails an export by itself. Chinese OCR data is in `pipeline/models/tessdata`; the OCR needs `tesseract` installed, and says "not run" when it is missing.
- Anchor cut (`bin/anchor_cut.py`, `rules/anchor-cut.yaml`): the jiuweihu4 v13 lab remake goes through the independent checker in every round; verdicts go to `reports/anchor-cut-ledger.jsonl`; a moved verdict or blocker count, or a changed measurement on the same file, voids that round's checker result ("run the check again").
- Retention (`bin/retention.py`, `/api/retention/import`): a pasted or CSV TikTok retention curve is stored in `release/retention.json`; the steepest drops are named opening, middle or end and set beside the cut-check findings within 1 s, in `release/post-log-retention.md` (which also counts as the learn gate's post log). No screen for it yet.

## 2026-12-12 02:05: Take check evidence needs only ffmpeg and Pillow (AGE-461)
- AGE-461 items 1 to 4, dependency fix: `bin/take_evidence.py` now needs only ffmpeg and Pillow (what Studio already needs). OpenCV/numpy are used only for the face crop, and when they are missing the dense strip says "no face crop: OpenCV is not installed" instead of the review failing. Sound onsets and motion are computed without numpy.

## 2026-12-12 02:01: Take check evidence and rejection causes (AGE-461 items 1 to 5)
- AGE-461 items 1 to 5. New `bin/take_evidence.py` makes the pictures and numbers the take check needs; it never judges.
- Take review (`run_video_review`): the first image is a three-frame sheet (first frame beside the approved start still, a middle frame, the last frame beside the planned end or the next shot's start still; a missing picture is a grey tile and a line says so). Dense strips (8 frames a second, one second around each planned cut, hard jump and the moment of most motion) with a face crop (YuNet model in `pipeline/models/`) and a crop of where the picture moves most (labelled as motion, not a hand detector). A scene light row: one frame from each kept or candidate take of the same scene beside the scene's sun.
- Sound: loudness onsets aligned to frame numbers, with a flag where nothing on screen changes (sound with no visible cause), or "no sound in this take". No speech-to-text tool is installed here, so there is no transcript yet. `sound_review` is a required field of the review.
- Cause: the review must carry `cause` (input_still, prompt_abstract, rule_conflict, model_limit, reference_copied, sound_picture_conflict, other) on revise and reject, or it fails. Grace's reject on a beat card is one tap per cause (the reviewer's pick is highlighted); `takes.csv` `failure_reasons` is written as `cause: note`; the Seedance engineer's direction and prompt tasks read `inputs/past-causes.yaml` (this group's rejects first).
- Evidence checker timestamps may fall on the 8 fps strips. Independent checker card: sound only from supplied audio evidence.

## 2026-12-12 01:55: Quality gates for every video (kb, packs and cards; no code)
- kb/craft/quality-gates.md: take check (three frames, zoom on hands and faces, scene light row, sound alone, verdict card with cause), cut check (six dimensions weighted by type), release rights, drop-off at learn. Loaded at video_review, output_check, edit_planning and edit_review.
- team/stills-check-method.md items 6 and 7 (live in the stills check runner). Card pointers for five seats. Code gaps in AGE-461.

## 2026-12-11 22:55: References filed for a person are sent with their shots; Add to this shot fixed
- Grace, Dec 11 (patch from luozhen-yangye-3): a picture added on the References tab "For 罗真" is filed under a Latin id with `character: 罗真`, but stills and takes only read `cast:`, so drawers said "Masters sent with it: none" and the first six stills came back with the wrong people. `videogen.master_people` reads both `cast:` and `character:`; stills (`images.shot_ref_ids`) and takes use it. A `refs` entry like `height_pair: what it must match` is read by its id.
- A setup named "钥匙圈insert" counts as an insert (it gets no character master).
- "Add to this shot" no longer fails on shots whose `refs:` is already a list, or whose `set:` holds a line break: a field runs until the shot's next key (`ui.set_shot_field`, `field_end`).
- tests/test_character_masters.py (new) and more cases in tests/test_set_shot_field.py.

## 2026-12-11 21:00: Cut check covers logic and sound, for every route (kb and card; no code)
- kb/craft/quality-gates.md section 2: new Logic row (one tile per shot; effect after cause; nothing undoes itself; setups paid off) and Sound row (loudness, true peak, song found each second, level relative to the song). New rule: the check runs on cuts built outside Studio too.
- kb/craft/editing.md export QC line and team/cards/editor.md point at it. Found on the Nordic MVs: cuts at -9 LUFS peaking above 0 dB, a dissolve shown before its moment, a fall cut straight to standing.

## 2026-12-11 07:20: Re-plan one scene: files named by the scene's number (AGE-445)
- Tester Dec 11 2:18 am: "Re-plan this scene's shots" failed on luozhen-yangye-3 with FileNotFoundError: the scene id ("第2场+第3场 · 公寓（玄关/客厅/走廊）") went into the names of the system file, receipt and turn, and its "/" made a path.
- Fix one scene now names every file and turn by the scene's number (like Staging's 1-, 2- tags), never by its id.
- tests/test_scene_fix.py re-plans a scene whose id holds "/" and spaces and checks no file name or turn carries the id.

## 2026-12-11 06:51: No Read needed when every craft file is in the prompt (AGE-445)
- Tester Dec 11 1:08 am: "Change this scene's staging" failed with "agent completed no successful Read or Grep tool". Since 41a5fd6 the craft files are printed in the prompt, but the receipt still demanded one successful Read. The real failed call's receipt (task_bfeea2a7f693) shows the only tool used was StructuredOutput and no source missing.
- `execution_receipt(reads_optional=True)`: a call with no Read is fine when every file the seat needed is printed in its prompt. A file still left to open (over 40 KB) must still be opened. Used by the full Staging run, a scene change (and Fix one scene) and the Cinematographer's first plan, which pass it only when all their craft files are printed. Staging no longer counts its own card as a file to open (the card is the system prompt).
- tests/test_scene_fix.py runs the REAL receipt (the other tests patch it out, which is how this passed): a full run and a scene change with no Read call pass; a file too big to print that nobody opened is refused.
- Replayed on the project: the real failed call's tool evidence now passes (receipt ok). No real seat call was made: the shell Studio's helper uses has no working claude command.

## 2026-12-11 06:00: Fix one scene: change an approved Staging scene, re-plan only its shots (AGE-445)
- Grace, Dec 11 12:56 am: one mis-aimed camera on one sheet meant redoing Staging and the whole shot plan.
- Change one scene of an APPROVED Staging step: `staging_step.reopen_scene`. The Staging director redoes only that scene with her words; a new Staging step opens where every other scene keeps its approval (who and when) and only the changed scene waits for her. Approving it writes the sheets again. If a step is already waiting, the change is made there. Review of a waiting step now offers Change on approved scenes too.
- Re-plan only the shots of that scene: `capability_runner.replan_scene`. Only that scene's shots go to the Cinematographer as a patch (the repair round's own way), merged by id; anything the seat does to another scene's shots is undone; the blockers and advice are worked out again for the whole plan. A waiting plan changes in place (it is locked while it changes); an approved plan is copied into a new waiting plan, so Grace approves the result.
- Approving a staging change that was opened for one scene re-plans that scene's shots by itself (when a plan exists). The plan cannot be approved while a staging change waits.
- Review of the shot plan has a "Fix one scene" box: pick the scene, write what is wrong, then "Change this scene's staging" or "Re-plan this scene's shots".
- tests/test_scene_fix.py.

## 2026-12-11 05:30: Approval and plan check share one blocker list; refusal stays in Review (AGE-445)
- Grace, Dec 11 12:29 am: approving the shot plan on luozhen-yangye-3 was refused while Review said "Validated and ready". Cause: approval asked every shot for a scene, set and framing, and the two black title cards (S06, S29) have none.
- One list of required fields now (`capability_runner.shot_missing`) serves the plan check, repair and approval, so they can no longer disagree. A shot the edit makes (`make: edit`, a black or title card) needs only its time and beat.
- When approval is refused, the reason shows in a red box inside the Review window and stays there until the next try. The button goes back to its own label instead of "Approve and save".
- Tests: real S06 and S29 from the Dec 11 plan in tests/test_real_luozhen.py; two older fixtures now carry the fields approval always required.

## 2026-12-11 05:29: Plan speed, walking-subject setups, grouped advice, props tick box removed (AGE-445, AGE-442)
- Tester, Dec 11 12:09 am (first clean run on luozhen-yangye-3: 0 blockers, 29 shots, plan 22 min, $2.27, 66 advice notes) and Grace's 12:26 am note.
- Speed: the Cinematographer's and the Staging director's craft files (kb/, up to 40 KB each) are now written into the prompt itself and count as read, so there is nothing to skip and no throw-away first draft; a bigger file is still opened. Scenes are staged side by side (setting `staging_workers`, default 3; scene_runner.run_scenes `workers`).
- S09 and S10: the over-the-shoulder was aimed at where 杨也 starts; after his move to the door he was behind it, and the hand-off only listed who is in frame at the starting places. Fixed three ways: a setup can name `subject_at` (the mark where it holds its subject) and the Staging director is told to add a second setup for another mark; the hand-off lists, per setup, the marks where it holds its subject (`holds_subject_only_when_at`); a shot's OWN subject out of frame or behind the camera blocks again, and the blocker names the setups that would hold him.
- Approval re-runs the blockers (setups and places on the sheet, a flip, a subject out of frame) for a staged project, so a hand edit after the run is caught.
- Advice is grouped by kind, likeliest to hurt a still first (out of frame, first appearance too far, jump cuts, line of action, joins, framing, references, supervisor, props, sheet), shown as folded groups in Review (`open_risk_groups`).
- Grace: the "Confirm these recurring props" tick box is gone; approving the plan confirms its props (AGE-442). The server no longer asks for it.
- tests/test_real_luozhen.py and tests/fixtures/luozhen-yangye-3: the real project file, scenes and shot plan from the Dec 11 run, as a regression test (5 blockers, prop advice one line per prop, grouped advice, hand-off).
- Checked, not changed: character references stop stills (lgc.refs_needed lists 罗真, 杨也 and 奶牛猫 on this project and the next-step list offers "make and approve character references" instead of making stills).

## 2026-12-11 05:22: Prop advice: no off-screen listing, states filled by code, one line per prop
- Grace, Dec 11: prop advice was too noisy (46 of 66 notes on luozhen-yangye-3). bin/prop_checks.py: a shot that does not mention a prop is taken not to show it, so "link recurring prop X or list it in offscreen_props" and the off-screen state-change note are gone; the planning prompt no longer asks for offscreen_props or prop_states.
- The state check applies only to shots that show the prop. Code now fills each such shot's prop_states from the last state change (new `fill_states`), at planning (after repair) and at approval; the seat no longer repeats the state, and a missing or wrong one is replaced instead of reported.
- Prop advice is one line per prop, naming its shots (contradicting action or set, linked and off-screen at once, bad state-change rows), not one line per shot.
- tests/test_geography.py: no off-screen listing needed, states filled by code, one line per prop across five shots.

## 2026-12-11 05:10: 雪中悍刀行 move sampler filed (kb only, no code)
- Grace's picks: named-move title cards (calligraphy_text), element per move (to-try 34), 梦龙旋 and 刀断沧海 (moves-to-try), the sword draw (slow_draw_insert), palette 寒蓝, study row R33.

## 2026-12-11 04:45: The plan gate blocks on three things only; the rest is advice (AGE-445)
- Grace, 11:42 pm: stop adding plan checks. The plan gate blocks on three things only: a shot missing required fields, a camera setup or place that is not on its scene's sheet, and a screen-side flip across a cut. Everything else is advice shown in Review, never blocks, never triggers repair. Framing and staging are judged at the stills check.
- bin/capability_runner.py `plan_problems`: blockers are missing fields, an unlisted setup (D4), an unknown mark, setup or scene, and "flips screen side" (plus wrong scene or room names, which the schema already fixes to choices). Framing, who is in frame, jumps, composition, distance, sheet and move rules, props, costume, links between scenes, group length and a checker crash are advice (into `open_risks`).
- Repair now runs once, only when something blocks (was two rounds). The Script supervisor's findings are advice and no longer send the plan back for a fix round.
- Approving a plan still checks required fields and names. The missing-reference-picture, recurring-prop and floor-plan connection stops are gone from approval; they show as advice.
- plan_names.apply_patch already merges a repair row into the existing shot field by field (2c0043a).
- Tests updated to the new contract (test_plan_check, test_plan_names, test_staging_step, test_geography_flow) and new ones for blockers vs advice and the single repair round (test_plan_check, test_execution_enforcement).

## 2026-12-11 04:39: A plan repair patch changes only the fields it sends (AGE-445)
- In the 11:03 pm run on luozhen-yangye-3 the plan repair returned partial rows for 15 shots, and apply_patch replaced each whole shot with the partial row, so those shots lost every other field (44 of the 48 problems).
- bin/plan_names.py: a patch row now changes only the fields it carries (new `_merge`), for shots, groups, blocking maps and recurring props (a prop also keeps its state changes). A field the row sends still replaces that field. New shots and removals work as before.
- tests/test_plan_names.py: a partial row for a shot, a group, a map and a prop keeps every other field and leaves the input plan untouched.

## 2026-12-11 03:50: Studio makes the two full-frame reviews itself, and a new all-24 fps edit defaults to 24 fps (L089)
- Grace's Dec 10 spec: the full-frame review was a script (kb/craft/fx/frame_scan.py) that only ran if the Editor remembered it.
- bin/frame_review.py (new): one pass over every decoded frame gives complete, ordered contact sheets with frame numbers and timestamps, the findings outlined on them (hard jump 10, still run 0.9 over 6 or more frames including a run through the last frame, brightness move 20), and each finding read against the rendered timeline as planned or inspect. Sheets are full (every frame) for a first pass and 2 frames a second for a revision, kept per file by content.
- Review record (`<edit dir>/frame-reviews.json`): first pass or revision is decided from the file's content and the cut's own review history, so an old -check.txt never makes a new clip or an unrelated cut a revision, and a replacement clip is always reviewed in full. It records which sheets the Editor opened and the outcome; incomplete sheets or a failed scan leave the review incomplete.
- bin/autoedit.py, bin/edit_review.py, bin/ui.html: the evidence is made when a cut is built, given to the Editor with the list of sheets to open (checked against what the Editor actually read), and shown in Cut review with the findings and each new clip's sheets.
- bin/edittools.py: `lgc.py check <id> [render] [--frames full|fast|none]` runs the same frame review.
- bin/edit_model.py, bin/edit_plan.py, bin/autoedit.py, bin/ui.py: the edit's frame rate is chosen and saved before planning (project `edit_fps`, else 24 when every source clip is 24 fps, else 30) and shared by the planner, frame-timed effects, preview and export; an existing edit keeps its rate. Not in this release: grade changes.
- kb/craft/editing.md section 0c and team/cards/editor.md describe both reviews. tests/test_frame_review.py (new): synthetic flash, still and cut clips, first pass vs revision, replacement clips, incomplete reviews, the rate rules, and the three aurora-lake renders by file name.

## 2026-12-11 03:50: Move deck loaded at shot planning, storyboard and prompt direction (AGE-460 stopgap)
- techniques.yaml added to three packs; sizes now 208, 180 and 171 KB of 262 KB. AGE-460 will replace it with an index plus the cards each shot needs, and add a check for files a seat is told to read but never gets.

## 2026-12-11 03:38: The shot plan's first draft is no longer dropped for skipping the project's own files (AGE-445)
- The shot plan's first draft was thrown away (12 minutes, $0.86) in Grace's third real run because the Cinematographer did not reopen the project's own files (source brief, source record), which its prompt already carries. The same fault dropped an apartment scene from staging that afternoon and was fixed there only.
- bin/capability_runner.py: for plan_shots only the craft files (kb/) are proof of reading; a seat that skips them gets one more try, with the skipped files named, before the draft is given up (the second answer is checked the same way). _verify_execution takes only_sources and soft.
- tests/test_execution_enforcement.py: a plan that skips once is retried and passes; one that skips twice fails with its reason.

## 2026-12-11 03:31: two full-rate reviews in kb and Editor card
- editing.md section 0c and the Editor card now name both reviews (each clip on entry, the first finished cut). No bin change.

## 2026-12-11 03:31: frame_scan end-of-clip fix
- kb/craft/fx/frame_scan.py reports a near-still run that runs to the last frame. editing.md section 0c names the renders by filename. No bin change.

## 2026-12-11 03:12: First cut reviewed at full frame rate; no default look
- Rule (Grace, aurora-lake): the first cut of every film is checked frame by frame at the clip's own rate before she sees it; revisions at 2 frames a second. Written to kb/craft/editing.md section 0c, the Editor card ("Reviewing a cut"), kb/README.md and L089, with a scan tool, kb/craft/fx/frame_scan.py (hard jumps, still runs, one-frame flashes; ffmpeg only).
- Default look removed: Studio's planner adds teal_gold only when techniques.yaml marks one_look_grade as prefer for the style; it is out of the 仙侠 prefer list now (kb/craft/techniques.yaml), with a caution on the card, a note in editing.md section 4 and L090. No pipeline/bin code changed. The planner's other grade (film_hard, only when a cut has hits and film_grain is allowed) is unchanged; its vignette and S-curve darken night footage, noted in editing.md.
- Backup: _to_delete/firstpass-fullrate-review-2026-12-10/.

## 2026-12-11 01:44: Studio aims the cameras; the plan check separates blocks from advice (AGE-445)
- The model chooses, code does the numbers: bin/staging_sheet.py aim_cameras() sets every camera's facing from the places and the subject (a setup on a person faces them, an insert faces its mark, a master, two-shot or profile faces the middle of the angle the people take up). The director no longer types a facing (not in the schema, told not to), and a person's facing is the name of a person or mark, never a number. Run on the real apartment sheet this clears every D9 and D10 finding; the lens and the number of setups are still the director's.
- The plan check now separates what blocks from what advises (capability_runner.plan_problems(directory, artifact, advice=None)). Blocks: no sheet, no setup or one not on the sheet, a place not on the sheet, a person flipping screen side, the shot's own subject out of frame or behind the camera. Advises (shown as open risks, never stops approval): a framing a third off, a non-subject person out of frame, a person placed with no move listed or a position jump, a recurring prop with no id (the message names the prop). The number of setups is settled at staging and not reopened at the plan.
- A missing reference picture is an open risk on the plan, not a problem: it stops making stills, not approving the plan.
- Tests: tests/test_staging_step.py (aiming, schema), tests/test_staging_sheet.py (D10 wording when already aimed), tests/test_plan_check.py (subject versus non-subject out of frame, advice list, master).

## 2026-12-11 01:38: Staging asks for moves, checks who is in frame, caps setups (AGE-445)
- Cause found for the real runs with no moves: the staging instruction still told the director NOT to write moves, while the tests only fed it sheets that had them. It asks for them now, and staging.moves is required in the schema (empty only with a one-line staging.stays_put).
- bin/staging_sheet.py: new musts P7 (a scene over two or more rooms lists its moves or says why nobody moves), D10 (everyone a setup must hold is in its frame, by the plan check's own projection, blocking.project; the message says how to turn or which lens) and D8 as a must at more than 5 setups (was advice; the director wrote 7 twice). In frame: everyone for a master, two-shot or profile; the subject alone for a single, over the shoulder or follow.
- bin/staging_step.py: the instruction states the limit and the moves rule; the step's own check now sees the scene's floor plan (it had not, so P7 could never fire there); the plain reading names what a person faces and who is in frame on each setup; a move is an arrow on the map; the hand-off lists people_in_frame per setup and the marks each person may be placed at (their place and the end of a move); the step counts advice as open risks.
- bin/capability_runner.py: a shot's blocking start, end and at are chosen from the staged scenes' marks (the plan had invented "走廊深处"); the shot plan refuses to run when scenes have no sheets.
- bin/studio_preproduction_routes.py, bin/ui.html: Redo and Assign show while a later step waits for review; running an earlier step sets the waiting one aside, and a later step being made blocks it.
- bin/prop_checks.py: the recurring props error names the prop and the reason. bin/room.py, bin/ui.py, bin/ui.html: a Planning line shows what the project's text steps cost, from the usage log.
- Tests: tests/test_staging_sheet.py, tests/test_staging_step.py (fixtures made geometrically consistent, new cases for each of the above, routes with a plan waiting). Not run here: a real staging (the seat cannot be called from this session), and the browser suites.

## 2026-12-10 23:10: Five favourite videos filed (kb only, no code)
- Grace's picks from five clips: power_ring (new card), tested lines on long_take, tracking, shock_ring, collision_lock, mark_ignites, top_down, eye_chapter_mark; to-try 31 to 33; fight study rows R31, R32; palette 赤金; cast lineup option.

## 2026-12-10 23:00: Two 小红书 posts kept as context (kb only, no code)
- Fabric-origin infographic: guzhuang card with period notes per fiber; 苎麻, 柞蚕丝 and 汉麻布 added to vocab.md with prompt phrasing.
- 成语积累 (18 cards): images and a grouped, deduplicated transcription in kb/story/sources/; not routed to any seat until Grace decides a use.

## 2026-12-10 22:50: Kept stills logged by hand; AGE-459 (kb and project files, no code)
- aurora-lake/source/kept-stills.md: the two ChatGPT stills Grace liked (fire shockwave 9:16, wide plate v2 16:9), each with its prompt word for word and what made it work.
- kb/shenmei/templates.md, "Stills Grace kept": the patterns (photo framing, listed skin flaws, one light per face, power as a physical event with a no-list, colour by zone, matte materials, lock-then-change-two edits).
- AGE-459 asks Studio for a one-tap "Keep this" on any still that saves its prompt and Grace's picks.

## 2026-12-10 22:42: Staging cameras point at people, and the director writes moves (AGE-445)
- Found in Grace's shot plan run: 7 of its 9 real problems were "X is behind the camera", although the staging check had passed both sheets. Cause: the sheet's `facing` is read by the plan check as degrees counterclockwise from +x (0 faces +x, 90 faces +y), but nothing told the director, who wrote compass bearings (0 = north). Every setup was a quarter turn off; the gallery master looked away from the artwork it was built to show.
- bin/staging_sheet.py: new must D9 "a camera points at somebody": the frame (from the lens) must hold a person (the subject, when the setup has one); the message says which way the people are and how degrees run. Inserts on props are skipped. This is the same geometry as the plan check, so the two can no longer disagree on this.
- bin/staging_step.py: the instruction and the schema say how degrees run; the director now writes staging.moves ({who, from, to, beat}), shown in the plain reading, and the shot plan prompt carries them and says a shot may only place someone at their place or at the end of a listed move (the other 2 problems: moves nobody had written, in a plan that was not allowed to add them).
- docs/specs/SPEC-staging-sheet-2026-12-10.md: the over-shoulder example e_b faces 45 so it points at yangye at the inner door.
- tests/test_staging_sheet.py, tests/test_staging_step.py: the D9 check (off-axis, on-axis, insert, malformed), the schema, instruction and hand-off carry moves and the degree convention.
- The two sheets already approved on luozhen-yangye-3 have the compass facings; they have to be staged again (Redo on Staging).

## 2026-12-10 21:45: Staging: stale error after a redo, a readable map, advice on too many setups (AGE-445)
- Found in Grace's second real run (apartment redo): 7 setups where 4 or 5 were the target; the old "skipped required knowledge" error still showed above the new good sheet; the map was small and its camera markers sat on top of each other.
- bin/staging_step.py: a redo now replaces the scene's error along with its sheet; the map is bigger (420) and setups at nearly one spot are drawn apart.
- bin/staging_sheet.py: advice D8 (never blocks): more than 5 setups in a scene says so, with the reason (every new position is a room the stills model redraws).
- tests/test_staging_step.py: 7 setups is advice and not a must, markers are drawn apart, a staged scene carries no error.
- Not done: the sheet has no moves (who walks where), and the second place of a two-room scene; those are the slice 3 fields, outside this task.

## 2026-12-10 21:01: Staging: a scene is no longer lost for skipping the project's own files; a missing sheet shows as a problem (AGE-445)
- Found in Grace's first real run: the apartment scene came back "Not staged" because the Staging director skipped four files (idea, source brief, source record, story) the check required, and the step still said "Ready for review" with 0 open risks.
- bin/staging_step.py: the pack is the craft files only (kb/craft/staging.md, dialogue-scenes.md for dialogue, the seat card); the project's own files are given in the prompt (source brief added) and are no longer required reads, so the receipt asks for the craft files only. A skipped read is asked again once, naming the file, before the scene is given up. A scene with no sheet is now an open problem on the step ("scene X has no sheet: reason") with its reason on its card, so the review never says ready with nothing open.
- tests/test_staging_step.py: the receipt asks for craft files only, one retry after a skipped read, a missing sheet is an open problem.
## 2026-12-10: Weekly moments spec v3, built on the existing pipeline
- README.md and tech-spec.md: Make this runs the existing preproduction capabilities in order, stops at every review that stops today, starts the next step after each approval, and starts the stills job after plan_shots. The build never approves anything.
- Matcher and seats run on the Claude plan (claude -p); plan-limit pause and resume; continues after a Studio restart.
- Why: Lead engineer review; Grace: follow the existing pipeline, stop where it stops today.

## 2026-12-10 20:28: Staging step: the independent review's fixes (AGE-445)
- bin/staging_step.py: Grace's decisions are written under a lock, and a one-scene redo that finishes after the step was approved changes nothing and says so; approving needs the step to still be waiting; every redo gets its own turn id (the counter never counted); the identity to approve with is required, not defaulted; applying keeps cast names already in scenes.yaml; a staged-once project whose scenes were rebuilt (Redo of the bibles) is no longer mistaken for an older project (marker staging-approved.yaml).
- tests/test_staging_step.py: a change after approval is refused, rebuilt scenes need staging again, a run in flight beats a set-aside one on the step card, and the weak "waiting for staging" check now looks at the staging stage.

## 2026-12-10 20:25: The shot plan checks the joins between staged scenes and thinks less on its first call (AGE-445)
- bin/capability_runner.py: plan_problems also runs scene_runner.join_problems over the staged scenes (the same person in a different costume in the next scene, a recurring prop that ends one scene in a different state than the next starts it, a bad connection), so these reach the repair rounds and the review. Only scenes with a staging sheet are judged; an older project is unaffected. The shot plan's first call is capped at team/settings.yaml plan_first_effort (medium) once the sheets exist, because the cameras are already decided; a project without sheets keeps the CLI default.
- team/settings.yaml: plan_first_effort: medium.
- tests/test_staging_step.py: a costume change between scenes is a plan problem, and not with its reason given; the first-call cap applies only to a staged plan.
- Not done: the shot plan is still one call for the whole plan, not one per scene; its repair rounds are still whole-plan patches. Splitting it per scene needs the groups, which cross scenes, to be planned first.
## 2026-12-10: Spec for weekly moments in Demand Research (not built yet)
- docs/specs/weekly-moments-2026-12-10/README.md: screens and flow. One list in the Demand Research rail, filters New, Later, Making, Not for me, All; Make this builds through story options, Grace picks the story, then beats and stills.
- docs/specs/weekly-moments-2026-12-10/tech-spec.md: fetcher, moment store, matcher, build chain with the pick_story stop, 30-day cleanup, tests.
- Why: Grace wants demand to surface every week and picked moments to build on their own, with her picking the story before money goes on stills.

## 2026-12-10 20:09: The staging step: a fifth approval, one staging sheet per scene (AGE-445)
- bin/staging_step.py (new): the Staging director writes one sheet per scene (places, bystanders, pattern, owner, exchanges, and each camera's kind, subject, pair, at, facing, lens, height). One scene per call through the per-scene runner; the response schema is built per project (cast ids, kinds and patterns fixed; mark and camera names fixed when the scene has them); staging_sheet.problems checks it before Grace sees it; a "must" goes back with only the failing lines, two rounds at most at low effort, then the step stops and shows what is left grouped by cause; advice never blocks. Review card data per scene: top-down map, the sheet in plain lines, advice. Grace approves scene by scene (only she can; who and when are recorded in scenes-state.yaml beside the untouched staged file); Change redoes only that scene with her words (change_scene).
- bin/capability_runner.py: PREPRODUCTION order is now Source brief, Structured script, Visual bibles, Staging, Shot and group plan; approving the step writes the sheets into scenes.yaml; a blocking map can no longer redraw a staged scene; the shot plan prompt carries the sheet and each shot's camera_setup is a fixed choice from its scene's cameras; plan_problems also runs staging_sheet.problems with the shots. A project whose scenes have no staging block skips all of it and plans as before. The step card no longer shows "rejected" with an Assign button while a re-run works (a run in flight beats a set-aside one when the clock ties).
- bin/studio_preproduction_routes.py, bin/ui.py, bin/ui.html: approve-scene and change-scene routes; the staged artifact is read with Grace's decisions laid over it; the review shows one card per scene; the step header reads "Five approvals to a production-ready plan"; a running staging step says "scene N of M".
- rules/capabilities.yaml, rules/knowledge-packs.yaml: the staging capability and its pack (kb/craft/staging.md, plus kb/craft/dialogue-scenes.md when the project has dialogue).
- Floor plans: they cannot be drawn in the Visual bibles step (scenes.yaml has no rows until that step is approved), so the staging run draws them first when a scene has none; plan_shots reuses them.
- tests/test_staging_step.py, tests/test_staging_review_ui.py (new, registered): fixed choices in the schema, a "must" sent back and repaired, advice not blocking, an old project unaffected, Grace-only approval, one-scene change, the review card in the real page (screenshots in docs/usability/staging-review-2026-12-10/).
## 2026-12-10: Weekly topic mining report kept 14 days (was 3)
- .github/workflows/yt-topic-mining.yml: retention-days 3 to 14, header comment updated.
- pipeline/research/topic-mining/README.md: says 14-day artifact.
- Why: Studio will fetch the report from GitHub; with 3 days a week was lost if Studio was not opened by Thursday (Grace, Dec 10).

## 2026-12-10 15:45: The Claude plan limit no longer ends the stills check and auto-fix with nothing kept (AGE-443)
- bin/limit_retry.py: reset_phrase(detail) turns a limit message into plain words ("it resets about 6:20 pm", or "the reset time was not stated; try again in about 20 minutes").
- bin/stillscheck.py: the limit stop now says when it resets and that the stills stay marked to check (no check file is written, so they still show as due).
- bin/autofix.py: a limit hit while the new stills are being checked again pauses the run instead of failing it. The stills are already made and paid for; they are kept, marked paused with the limit as the reason, and listed in the run (recheck_items). The next run (cont) checks exactly those first, then carries on with the rounds it had left; nothing is sent twice. paused_info and shot_state now carry limit.
- bin/ui.py autofix_continue: for a limit pause it checks the waiting stills and allows only what is left of the run's cap, not a fresh allowance.
- bin/ui.html: the shot drawer says "Waiting for your Claude limit to reset..."; the stills check window's button reads "Check the new stills" for a limit pause.
- tests/test_autofix.py: the stand-in claude can hit the limit on its Nth call; 13 new checks (pause not fail, stills kept, reset time in the message, after the reset no fix is sent twice, a limit that has not lifted keeps the run paused, the window button route, the first check stopping with the time).

## 2026-12-10 15:45: Staging sheet checks: the third review's fixes (AGE-445)
- bin/staging_sheet.py: a huge integer no longer crashes the checks; lens 8 and height 0 are allowed as the message says; a beat id is read from the start of free text ('B06·开场', 'b06', 'S2-B5 ...'), and a shot whose beat has no id is not judged against coverage; rack_focus, locked off, fixed and similar camera moves count as still; a purpose on a shot with no camera_move written yet is not an error; a scene with no cameras gets one row, not a cascade; "an insert".
- docs/specs/SPEC-staging-sheet-2026-12-10.md: the example now starts yangye at inner_door, so its move to door can happen.
- tests/test_staging_sheet.py: 11 new checks.

## 2026-12-10 15:30: One-scene-per-call runner and a check across scene joins (AGE-445)
- New bin/scene_runner.py: run_scenes(scene_ids, make, check, repair, progress, record, joins) makes one scene per call, checks it, and sends only the failing lines back for at most two repair rounds. A scene whose first draft fails does not stop the others. Every check is saved as a row (appender writes repair-rows.jsonl next to the task), so the first pass is no longer lost when the repair rounds finish. Built once for the staging step and the shot plan; neither is wired to it yet.
- join_problems(scenes): costume (a changed look needs costume_change), recurring props (a scene starts in the state the last one ended), connection (scene.connection.how, one of six, checked when present, required only on request). A failing join gets one repair, labelled join; what is left is kept.
- New tests/test_scene_runner.py (registered in bin/check).

## 2026-12-10 15:05: Fourteen kb files now loaded by packs, and a list of files no pack loads (AGE-415)
- rules/knowledge-packs.yaml: architecture.md, eras.md, vocab.md join visual_development and storyboard_planning for period projects (the existing `when: setting: period` trigger); templates.md, artists.md join visual_development; pov-and-seams, camera-paths-no-3d, faces, style-openers join storyboard_planning; lessons.md joins stills_job and still_review; seedream-prompting joins stills_job; text-overlay and ffmpeg-effects join edit_planning; mv-edit-study loads in edit_planning for music_video projects.
- tools/knowledge_health.py: the report now has `unloaded` (and a "Files no pack loads" section): library files no pack names, leaving out sources, cards, accounts, prompts, READMEs and the generated deck page. Six remain: craft/staging.md, craft/tools.md, the two craft/styles folders, guzhuang/lore/qiongqi.md.
- Not done from AGE-415: the emotions.md section loading merged in from AGE-409 (not needed until the file nears 40 entries).
- New tests/test_unloaded_kb.py.

## 2026-12-10 14:35: Eight unused seats hidden from the team list (AGE-446)
- team/roster.yaml: operations_manager, china_scout, us_voice, brand, data_analyst, client_work, scientist, lead_engineer carry `hidden: true`. bin/room.py _roster_public leaves them out of the list the page shows; cards stay, and a seat can still be called by name.
- shop_manager (etsy preset) and professor (roundtable preset) are wired through team/presets.yaml, so they stay shown. A hidden seat comes back by itself once a preset names it.
- New bin/seat_visibility.py (python3 bin/seat_visibility.py prints stale flags and shown seats never called) and tests/test_seat_visibility.py.

## 2026-12-10 12:35: Shot-plan repair rounds run at low effort (AGE-445 order step 1)
- Why: the 罗真杨也 shot plan ran 29 minutes for the first pass, then repair round 1 took 22 minutes for 45 problems (6 shots, 2 scene maps). team/usage.jsonl shows the time is thinking: 147,655 output tokens on the first pass, 117,979 of them thinking.
- room.claude_command, seat_args and call_seat take effort (low, medium, high) and pass --effort; the plan repair round (capability_runner._repair) uses the new team/settings.yaml key repair_effort (low). The first plan call is not changed. If an older claude command rejects --effort, call_seat runs again without it. The effort used is in the call's meta.
- Takes effect after Studio restarts. Not measured yet: the first run at low effort will show the time in team/usage.jsonl.
- Test: tests/test_repair_effort.py (fast lane).
- Confirmed from code: the task timeout is team/settings.yaml task_timeout_s: 1800 (30 minutes); 900 is only the default in bin/room.py DEFAULTS.

## 2026-12-10 11:55: Four Dec 8 redo-log fixes (AGE-424 part 1, AGE-425, AGE-426, AGE-428)
- AGE-424 (part 1): a clip or take command that stops with a Python traceback no longer shows it. A knowledge-gate refusal now reads "Nothing was sent. <shot>'s prompt did not pass Studio's knowledge check (reasons). Assign the prompt to the Seedance engineer again and approve the new one." (bin/ui.py plain_failure, bin/lgc.py _video_one). Parts 2 and 3 of the ticket could not be reproduced and are covered by the exact-image approval rule; left for Grace to confirm.
- AGE-425: a beat whose video prompt waits for Grace shows "Prompt ready to review" with a Review button on the beat card; the NEXT line for a Studio assignment now opens the tab the work is on (task_steps carries the tab).
- AGE-426: redrawing the Beats tab replaces only the beat cards whose content changed (new morphInto in ui.html), so typing in a prompt box, a playing take and the scroll position survive a refresh. Cards are compared by the HTML they were drawn from, not their live DOM; the first version compared live DOM and replaced every card with a textarea (found by the browser test).
- AGE-428: the Scenes tab has Run blocking and Rebuild sheets buttons and says when each last ran (new structure/scene-runs.json, POST /api/scene/sheets).
- Tests: tests/test_dec10_ui_fixes.py (12 checks, fast lane) and tests/test_dec10_ui_fixes_ui.py (12 checks, browser; screenshots in docs/usability/dec10-fixes-2026-12-10/).

## 2026-12-10 11:25: Room cards replaced, kept-stills button, technique deck label (AGE-429, AGE-444)
- AGE-429: applying a Room edit card closes older waiting cards for the same field as "dismissed: Replaced" (bin/roomapply.py). Newer cards and file passages are left alone. Written by another agent, reviewed and merged.
- AGE-444: the "Approve N stills the check kept" button now approves the newest KEEP of every shot (new bin/kept_stills.py, sent by ui.py as kept_stills) and a chip lists the shots it skipped and why (ui.html). Not yet looked at in the browser.
- tools/techniques.py now writes the library_setting: any label when it regenerates kb/craft/techniques.md. Without it the page lost its label and tests/test_story_modes.py failed (1 unlabelled card).

## 2026-12-10 09:55: 仙侠 flight vs spell templates, lesson L088 (kb and lessons, no code)
- From an AI search summary Grace screenshotted: two 仙侠 scene templates (flight: space tells it; spell: a drama arc) in composition.md, numbers marked as a rough guide; the energy path line in seedance-prompting "Before sending"; a 拉片 list.
- New lesson L088 (trigger phase: plan, unconfirmed): the flight and spell failure checks.

## 2026-12-10 09:40: Group formations filed (kb only, no code)
- 君蛟Ai's four 站位 formations go into composition.md as options for story entrances, court and power scenes, fights and ambushes (Grace's picks); prompts kept word for word in kb/craft/sources/. to-try row 30.
- Open and close loops (TikTok Tako summary) kept as a narrative-refs source note only; Grace is not sure yet where it applies.

## 2026-12-10 04:13: Other agent's review packet filed (kb only, no code)
- Grace's ticks from 11 clips (7 Douyin 武侠 AI clips, 4 TikTok 国风 mood clips) filed into loaded kb files: 19 deck cards, to-try rows 21 to 29, story shapes, an editing option for cutting on a steady pulse, a palette, a fight study row (R30). Only ticked items were filed; the packet is kept whole in kb/craft/sources/.
- Taste profile changed with Grace's yes (Dec 10): standalone showcase posts allowed by format; tiny figure in a huge frame widened; standalone posts and mood pieces added.
- Clips themselves are not filed (the packet came as notes only). Backup: _to_delete/packet-integration-2026-12-10/.

## 2026-12-10 04:06: Squint test, dead-area check, judge agreement, release record (AGE-416, 408, 431 first piece, 437)
- New read-only measurements, no model, not wired into any screen: bin/squint.py (blocks of a four-grey-level frame, brightest block vs focus), bin/deadarea.py (regions flat and still across a take), tools/judge_agreement.py (stills check verdict vs Grace's decision, from takes.csv), tools/release_record.py <project> (what was made, cost, checks passed).
- squint and deadarea are NOT calibrated on real material (thresholds are module constants); calibrate before showing their notes anywhere.
- Written by another Claude agent; reviewed here: patches apply clean, the four new tests pass, pre-commit fast lane 57/57, and the tools' numbers match Studio on luozhen-yangye-2 ($6.17 of $11, 13 approved, 13 of 13 with a KEEP).

## 2026-12-10 03:45: Camera height reaches the prompts; staging checks (AGE-421)
- blocking.camera_angle: the angle is measured against the eyes of the nearest person in frame (their elevation counts) and tilt is reported; before, three wide bands on height alone made 80 of 105 camera setups say "eye level". Used by the layout line (prompt_line, so API stills, beat prompts and scene sheets) and the ChatGPT road's written card (stillsjob.written_card). A level eye-height camera reads as before.
- New bin/staging_checks.py: rubric checks D2 (facing recorded, must) and D5 to D8 (advice, dialogue scenes only, silent in fight-only projects). Not wired into the plan gate or any screen yet.
- Two invalid escape sequences fixed (stillsjob.py, test_shelves.py), no behaviour change. Written by another Claude agent; reviewed here: patch applies clean; test_camera_angle, test_staging_checks, test_stillsjob (52) and test_plan_frame_size (5) pass.

## 2026-12-10 03:07: Story concepts from Grace's modern references (Stage E)
The story shelf had no modern concept (12 period, 1 any), so Suggest on a modern story had nothing to draw on; the Dec 6 to 8 reference notes had been distilled into craft rules only. Grace: the Showrunner drafts story concept cards from the modern references, first batch about ten, each approved by her before it joins kb/story/concepts.
- New bin/story_concepts.py: the Showrunner reads the notes of every reference in kb/craft/sources/narrative-refs, lists the period ones it leaves out, and drafts at most ten concepts the shelf doesn't have (setting modern or any, citing references by name). Each reference is sent with its README line (what Grace liked). Studio drops any card with a bad id, a duplicate, no origin, an unknown reference or only period references, and says how many it dropped; earlier drafts, including the ones she left out, are shown to the Showrunner so they don't come back. Drafts wait in pipeline/reports/story-concept-drafts.json (read and written under a lock); one batch is drafted at a time, and a new one waits until she has decided on the last.
- Only Grace adds a card (from Studio's page; agents and scripts are refused). An added card is written in the shelf's format with library_setting set, listed in the shelf README, and passes the repository policy. Leave out writes nothing.
- Studio: Story tab, "Story concepts from your modern references", Open story concepts: the waiting cards with Add to the shelf / Leave out, the story shelf count, and Draft up to ten story concepts (bin/story_concept_routes.py).
- Tests: test_story_concepts (fast), test_story_concepts_ui (browser, screenshots in docs/usability/story-concepts-2026-12-10/).

## 2026-12-10 03:06: Dialogue rules load at every dialogue step (AGE-410)
- rules/knowledge-packs.yaml: `conditional: {dialogue: [kb/craft/dialogue-scenes.md]}` added to storyboard_planning, group_prompt, edit_planning and release (shot_planning had it; script_development requires it). Projects without the dialogue module still load nothing new.
- Proved on luozhen-yangye-2 (dialogue) vs yuxitan: all five steps list the file for the first, none for the second. test_task_pack, test_knowledge_gate, test_knowledge_retrieval, test_history pass.

## 2026-12-10 03:05: Three failing test suites fixed and made automatic
test_autofix, test_chain_end and test_drawer_fix had been failing unnoticed because no automatic check ran them. Grace: fix and add to the automatic check, or delete.
- autofix.py (a real bug): when a fixed start makes the end wait, the end checked again is the one the check's fix line names; it was the newest by file date, and stills that arrive together tie, so the older end could be re-checked and never fixed. The FIX fallback breaks date ties by name too.
- test_chain_end and test_drawer_fix: their test stills checks now write the .stills.json manifest AGE-440 requires before an approval (only where a test approves a still; the B3 cases still test reports without one). test_drawer_fix's source check accepts AGE-442's prop reference path.
- All three are in the fast lane, which runs before every commit (about 9 s together).

## 2026-12-10 02:55: No-repeat looks past same-series projects
- knowledge_feedback.recent_picked_sources: a project in the same series no longer uses one of the "last three" slots; Studio looks back to the last three projects outside the series. Grace, Dec 10: "Same-series projects should not take a slot."

## 2026-12-10 02:47: Shot plan step fixes from the Dec 10 plan test (luozhen-yangye-3)
The step took 43 minutes and staged 38 problems under "Validated and ready". Receipts: floor plans 55 s, first plan 12 min, repair round 1 hit the 30-minute limit and was thrown away, round 2 and the Script supervisor never ran. 11 of the 38 came from room names (玄关, 客厅) written where the scene goes.
- Take length follows the Dreamina model actually selected: videogen.duration_range (DREAMINA_MODEL in .env, else Seedance 2.0 at 15 s; Seedance 2.5 at 30 s), used by the plan check, lgc gen and the UI limits. The plan prompt states the limit and the message names the model.
- New bin/plan_names.py: scene and room are fixed choices in the plan schema, built from this project's scenes.yaml and floor plans. Shot and prop ids are not fixed in the schema, because the same answer creates them (a bridging shot, a new prop) and a fixed list would refuse them; they are checked right after (aliases count), naming the valid ones. Wrong names are reported once per value with the names that exist and where a room belongs; the room, camera and prop checks wait until names are right; approval refuses wrong names.
- Messages name the valid values: geography "no floor plan" lists the scenes that have one, blocking "unknown mark" lists the marks, prop state changes say which shot is in which scene.
- Repair rounds are patches: only the failing rows and the valid names go out, no reading list, changed rows come back and are merged by id (also the Script supervisor's fixes). A patch that sends a scene's blocking map or props drops the entries filed under names that are not scenes (one map per room is replaced by one per scene). A round that does not finish is said in the review.
- Review: never "Validated and ready" with open problems; the problem count is in the header, the status and open risks; every problem is listed, grouped by cause; beside Approve (the server still decides), "Run the shot plan again" sets the staged plan aside when the new run starts.
- While the step runs, the Story tab shows which seat and round it is on (task progress, refreshed by the jobs poll).
- Not done: planning scene by scene in parallel (see HISTORY).
- Tests: test_plan_names (fast), test_plan_review_ui (browser, screenshots in docs/usability/plan-review-2026-12-10/), test_geography_flow now in the fast lane and checks the patch round, test_execution_enforcement checks a repair needs no reading list.

## 2026-12-10 02:17: Grace's TikTok favorite songs saved to the kb

- kb/shenmei/songs.md, read at the source gate of a music video.

## 2026-12-10 Story directions follow Grace's story; recurring characters need a reference
Fixes from the luozhen-yangye-3 plan test, where a finished modern script got a past-life fantasy direction.
- Sending a story in is Grace's choice: Keep my story as written (one faithful brief and questions, no directions) or Suggest other directions too (her version is card 1; one or two Studio suggestions, each keeping her setting and genre and differing in point of view, structure, or what's shown or withheld). Studio checks setting and genre before she sees them.
- Setting first: the Showrunner reads period or modern from the source before any lookup. Every library card is labelled period, modern or any (bin/library_labels.py, stored on the card; new cards are labelled by the Asset librarian when Studio first sees them). Retrieval only offers fitting cards, and the seed-one-from-every-library step is gone. Too few fitting cards: the suggestions invent and say so.
- No repeats: the library items of the direction Grace picked in her last three projects are left out (same universe exempt).
- The direction review shows the shelf (period, modern, any) and how many cards fit.
- Anyone in two or more beats of the structured script, animals included, needs an approved reference picture before the shot plan can be approved. Studio makes candidates when the visual bibles are approved; an upload can be marked as being for a character. The bibles put questions in open_questions and plan costume per episode.

## 2026-12-10 02:02: image references filed (软烟罗, 常德 maps, 云栖山亭)

- Palettes 软烟罗四色 and 云栖闪金; vocab 软烟罗 and four colours; eras.md 武陵 / 常德 across four eras; templates.md 闪金山水 world look.

## 2026-12-09 decisions over 600 characters
Save decision on a shot used to cut the text at 600 characters and still say Saved. It now says how long the text is and asks for a shorter one (bin/ui.py decide_shot).

## 2026-12-09 Approvals record who made them; only Grace overrides
- bin/approvals.py: the server decides who is asking (Studio's page with this run's token = Grace; anything else = an agent or script, named by X-Studio-Agent). Stills, takes, the edit plan, cut versions and the final lock record who approved them.
- Keep a take (Beats tab and the per-shot route) is blocked when the review says revise or reject; Grace can keep it anyway from the page with a reason. Agents and scripts are refused and the item waits for her. Same rule for the stills-check and final-lock overrides.
- A take's review counts only for the exact file it watched (fingerprint recorded when the review starts). Reviews from before today no longer count.

## 2026-12-09 Room editing and continuity approval in Studio

- Scenes edits rooms and doors and approves a room's reference plate or master shot. The shot drawer shows the room master beside the still.
- Studio saves the prompt and references beside API and Studio-run ChatGPT stills. The room check opens the same approved plate the generator used. Upstream failures stop later approvals, and automatic retakes stop after two unsuccessful rounds.

## 2026-12-09 Still approvals require a check of that image

- Each new stills-check result names the image and records its input digest. The drawer and approval route require a current KEEP or a reasoned override.

## 2026-12-09 A room's approved master goes to both stills paths

- ChatGPT and API stills share room-master selection and stop when approval is missing. A room can use a designated shot or an approved reference plate. A failed geography check keeps the plan stage open.

## 2026-12-09 stills check: hyphenated shot names
- stillscheck.py, autofix.py, lgc.py, ui.py: shot-name pattern accepts S1-02 style names; before this every verdict row was dropped and the check failed with no verdict table.

## 2026-12-08 Studio task time limit 15 to 30 minutes
- team/settings.yaml task_timeout_s 1800: the shot plan of a 15-beat short timed out at 900.

## 2026-12-08 Shot plan: second seats prove only their own reads
- capability_tasks.execution_receipt: new only_sources. capability_runner._sub_call: Production designer proves card + architecture notes, Script supervisor proves its card.

## 2026-12-08 Shot plan no longer stops on scenes written as scene numbers
- capability_runner._scene_rows: rows with scene but no id get id = scene and are saved.

## 2026-12-08 Preproduction: approving a step starts the next
- studio_preproduction_routes.py apply: after approve, the next unfinished step is queued; nothing is queued while another is working.

## 2026-12-08 Projects menu: Move to Done; clearer reference-name error
- ui.py set_shelf accepts done (skips the release stage with a reason); ui.html adds Move to Done to the project menu.
- ui.py add_ref: a name with no letters or numbers now says how to fix it.

## 2026-12-08 Story review before video generation

- Studio checks saved structured outlines and pauses video generation when the current review is missing or flags a story issue. Findings include the reason, proposed fix, and responsible stage.
- The reviewer response requires one answer per question. Single and batch video requests show the same Story link when blocked.

## 2026-12-08 21:28: every Studio tab passes the UX budget

- Jobs shows failed and active work first with human labels, a concise reason and Fix input; Room folds team setup and usage; Story folds the full check; Scenes leads with the map; Cut asks for the edit plan before Build.
- Browser evidence: 9 of 9 tabs under 150 first-screen words, no more than one primary action, zero ratchet regressions.

## 2026-12-08 Take review no longer fails on the video file
- capability_tasks.execution_receipt: .mp4 and .mov are not required reads (frame sheets are).
- Beats take card: failed review shows the reason and what to press; newer takes are tagged "new, waiting for your decision".

## 2026-12-08 19:55: Dreamina browser downloads enter Studio automatically

- Studio now watches `~/Downloads` as the real browser-generation inbox, matches untouched Dreamina filenames to known prompts/groups, records the take, and sends imported takes through the same independent checker as Studio-generated takes.

## 2026-12-08 19:49: two more modern references (今天别走, 地铁搭子)

- dialogue-scenes rules 37 to 39; cross_cut tested line; 罗真与杨也 revision note updated.

## 2026-12-08 19:32: modern drama references (罗真与杨也 revision)

- dialogue-scenes rules 31 to 36; lessons L086, L087 (dialogue module); crowd geography in composition.md; tested lines on cross_cut and title_card.
- Project note with the r2 cut's breaks; code ask AGE-440 (set masters per scene, automatic set, eyeline and prop checks).

## 2026-12-08 19:16: editing principle for speeding up 轻功 and motion blur

- editing.md (Pacing fast action): 轻功 at 2 to 2.5x, blur only on shots of 1 s or more, shutter blur not ghosts, none on faces, cut over-abrupt pieces. From the 初见 combined cut.

## 2026-12-08 blocking flags and scene edit cards
- blocking.py: flags for shot-list side vs blocking, missing camera setup, back-to-camera close-up, facing text vs follow from behind.
- roomapply.py: Apply cards can edit scenes.yaml cameras and marks and set a shot's camera_setup; house-rules.md lists the args. Reason: placement flags had no UI fix path (AGE-419, AGE-420).
- blocking.py: a thirds flag now names the exact camera turn that fixes it (reason: seats guessed angles and flipped other shots).

## 2026-12-08 14:46: independent evidence checks for every take and edit round

- A maker can no longer grade its own output. Take reviews inspect every time-coded frame sheet; edit rounds run a separate checker after the Editor. Both fail closed without successful frame reads and valid timestamps, and Studio shows the reviewer, evidence and verdict before Grace approves.
- Added deterministic tests for role separation, evidence reads, timestamps and cut gating.

## 2026-12-08 13:40: two tutorial moves planned for the next 露娜 fight

- 外腕花 and 转身弓步刺剑 marked in moves-to-try.md for the next 露娜 fight.

## 2026-12-08 13:20: references filed (street-level city, 功夫 drill, sword tutorial, olive forest shoot)

- Only Grace's picks filed: composition (city from the street, looking up), moves-to-try Weapon section (5 moves), `slow_draw_insert` card (112 cards), `low_angle` tested line, palette 林间橄榄, realism check reference.

## 2026-12-08 13:20: scene sheets build again
- scenesheet.py: a scene `line:` may be two (x, y) points as well as two mark names (human, LN, line-of-action label). Backup: _backup_2026-12-08-ui/scenesheet.py. Reason: Scenes tab was empty for every project with a point-based line.

## 2026-12-08 13:05: beat takes its shots' refs, review retry cap, no restart on rule edits
- videogen.shot_master_names: a beat includes `refs:` of its shots.
- ui.py: take review retried at most twice; code_sig ignores rules/*.yaml; refedit can change a reference's type. Backups: _backup_2026-12-08-ui/.

## 2026-12-08 12:56: fight prompt pack back to the default budget

- Temporary 280 KB `core_budget_bytes` removed from `group_prompt_fight` (now 199,929 bytes).

## 2026-12-08 12:56: fight-prompts.md split

- Loaded file keeps the anatomy, one example, tests and the move dictionary plus an index; 15 other prompts moved word for word to `kb/craft/sources/fight-refs/fight-prompts-library.md` (not loaded). Section numbers kept.

## 2026-12-08 12:56: fights kb merged and trimmed

- action-principles.md, fight-rhythm.md and fight-prompts.md section 17: duplicates merged to one home each, wording tightened, stale status and answered questions removed; rule numbers kept; prompts and study table untouched. group_prompt_fight now 254,075 bytes.

## 2026-12-08 12:55: per-shot reference picker, pair reference type, launcher dialog
- ui.py/ui.html: `/api/shot_refs`, "Also send with this shot" and "Take off this shot" in the shot drawer; `masters_pool` in shot detail.
- New reference kind `pair` (masterroles.py, videogen.py, images.py, ui).
- Studio.app launcher: dialogs time out after 15 s. Backups: _backup_2026-12-08-ui/.

## 2026-12-08 12:51: temporary size budget for the fight prompt pack

- `group_prompt_fight` core_budget_bytes 286720 (280 KB), with Grace's yes, until AGE-409. It was 262,894 of 262,144 and failed repository policy.

## 2026-12-08 12:50: references filed (power promo, 无相, chibi sword girl)

- Only Grace's picks filed: portrait hand habit and one-move level (structure.md), burst-then-rest confirmation (editing.md), eyes ignite on the line (composition.md), to-try rows 19 and 20 for a chibi side series.
- group_prompt_fight is over its size budget after the 12:22 change in another chat (262,894 of 262,144); nothing from this batch was added to that pack. See AGE-409.

## 2026-12-08 12:47: eye test result

- Faces principle and `see_react_eyes` record the 初见 eye test: light words leak as light; muscle wording picked by Grace.

## 2026-12-08 12:22: see_react_eyes scope

- `seedance-prompting.md` Faces: new principle, describe the muscles, not the image of the feeling, then read the look between the two people. `techniques.yaml` see_react_eyes scope points to it; 初见 T1 result added.
- Backup: `_to_delete/see-react-scope-2026-12-08/`.

## 2026-12-08 12:10: Studio hang fix (state cache, launcher)

- `/api/state` took 24 s with 860 task files because the 600-entry parse cache thrashed; cache is 6000, YAML C loader when present, `capability_tasks._load` cached by mtime. state 24 s to 1.2 s warm.
- `Studio.app` launcher: 5 s health check and kills the port holder, so a busy server is restarted instead of crashing a second one. Dialog hang still open. Details: `docs/usability/redo-video-2026-12-08.md`. Backup: `_backup_2026-12-08-statecache/`.

## 2026-12-08 11:50: taste profile and taste eval round 1

- `kb/shenmei/taste-profile.md` (confirmed by Grace) loaded in nine packs; seat cards rank proposals by it, never as defaults.
- Taste eval round 1: profile options won 1 of 3 blind picks (meeting and awakening went to the warm, classic-genre options). Grace: depends on story; profile unchanged. Round 2 to use seat-generated options on a real film.
- Lifecycle record for the profile not added (pilot is fixed); a Studio decision.

## 2026-12-08 06:05: C03 moves marked tested

- moves-to-try.md: seven moves marked tested from chenglou C03; new rows 醉剑 and 扬灰成墙.
- Backup: `_to_delete/moves-tested-chenglou-c03-2026-12-08/`.

## 2026-12-08 04:55: chenglou C03 first cut

- Edit plan `structure/edit-plan-c03.md`, edit file `edit/c03.yaml`, render `chenglou-c03-v1.mp4` (25.4 s, 720x1280, -14 LUFS).
- Project sound pass `edit/c03_sound.py`: the signature silence, clip sound under the step print, loudness.
- Engine gap, not fixed here: a montage segment without `keep_sound` still plays its source sound when any other segment keeps it; a step-printed segment goes silent.

## 2026-12-08 04:45: references filed (first sight, power awakening)

- Three clips studied; only Grace's picks filed. `structure.md`: First sight in one gesture. `composition.md`: status gap, contrast in one frame, power on the face, lens stare on purpose.
- `techniques.yaml`: `mark_ignites`, `hands_reveal_face`, `pass_behind`, `see_react_eyes` (111 cards); to-try rows 15 to 18.
- L079 exception: a look into the lens chosen on purpose for a villain or power awakening.
- `to-try.md` removed from the group_prompt pack: group_prompt_fight was over its size budget (266,025 of 262,144); now 261,177.
- Backup: `_to_delete/refs-firstsight-awakening-2026-12-08/`.

## 2026-12-08 04:20: references filed (character entrance, 仙侠 wonders)

- Boss Drama (AI 短剧 ad) and a live-action 仙侠 effects compilation studied; only Grace's picks filed.
- `structure.md` character portrait: second sighting, second-character entrance option. `composition.md`: height says the relationship; showing power by angle and light; wonders as tiny figure vs huge. `editing.md`: character-detail inserts.
- `techniques.yaml`: new `drop_in_entrance`, `wonder_stretch` (107 cards); to-try rows 13 and 14.
- Backup: `_to_delete/refs-entrance-showcase-2026-12-08/`.

## 2026-12-08 03:10: untested lists wired into the knowledge packs

- `to-try.md` (camera, edit, look) now loads at source_development, story_review, shot_planning, storyboard_planning, prompt_direction, group_prompt, eigen_prompt, fight_planning and edit_planning.
- `moves-to-try.md` loads for fight projects at source_development, story_review, shot_planning, storyboard_planning, fight_planning and group_prompt_fight.
- `to-try.md`: the "one new technique per video" rule is replaced; seats propose fitting rows unasked, marked untested with what to watch. Editor and Creative director cards point at it.
- Why: the seat cards pointed at the lists but no pack loaded them (Grace, Dec 8). Backup: `_to_delete/to-try-wiring-2026-12-08/`.

## 2026-12-08 02:50 (kb, creative chat)

White flash removed from the style leans (no prefer, no avoid); card and editing.md line say it is per video. No code changed. Backup: _to_delete/white-flash-2026-12-08/.

## 2026-12-08 02:40 (moves tested from 九尾狐 part 5)

Nine moves from 九尾狐 part 5 take 1 are now tested: their wording and what came out went into fight-prompts.md section 17, and moves-to-try.md marks them; 狐影 did not render. Reason: Grace, Dec 8, the moves in the take all look ok (AGE-417 loop). Backup: _to_delete/moves-tested-jiuweihu5-2026-12-08/.

## 2026-12-08 02:40 (kb, creative chat)

kb cleanup of the Dec 6 to 7 additions (editing section 1 subsections, composition game-art merge, one Faces section, to-try pointers, cross-references). No meaning changed, no code changed. Backup: _to_delete/kb-cleanup-2026-12-08/.

## 2026-12-08 02:23 (retrieval confidence)

Creative-library retrieval now returns only items with actual token or tag overlap and labels each result with its score and confidence. When Studio cannot find at least three relevant items across two libraries, it records an explicit insufficient state and tells the Showrunner to invent transparently with an empty citation list instead of forcing arbitrary KB references.

## 2026-12-08 01:50 (production execution evidence)

Studio production tasks now fail before approval unless a successful Claude tool result proves the assigned seat used Read or Grep and retrieved every source in its knowledge pack; attempted, denied and missing tool results do not count. Each invocation and repair keeps an execution receipt. The Production designer and Script supervisor sub-calls now receive and prove the expanded shot-planning pack; cited story-library sources and reference/editor/cold-read frame sheets must also be successfully opened. The weekly knowledge review excludes undated, invalid, future and older events from its seven-day evidence window, and its compact browser experience has a direct deterministic test.

- Setup references (2026-12-08, Grace): a still for a camera setup that already has an approved still attaches it as the reference, so a return to an angle keeps the same distance, room and layout; the stills check fails a mismatch. Reason: returns to the same angle came back with a different distance and room layout.

- Plan geography (2026-12-07, Grace): dialogue projects need a floor plan per scene and, on every camera shot, a room, a camera move and how the cut joins the one before; a cut between rooms needs a camera move through a door in the plan. The plan task runs Production designer, then Cinematographer (sent back by the lints), then Script supervisor review; stills repeat the room's look and attach the scene's set master; the stills check fails a still in the wrong room. Reason: the film's opening jumped between two different rooms and nothing in prep asked how the camera got between them.

- Blocking (2026-12-07, Grace): the plan gate needs a scene, camera setup, blocking for people and a camera-view guide on every shot before stills (title cards and no_map shots exempt); guides draw the room's fixtures. Reason: the check said none while seven shots had no map.

- Cut (2026-12-07, Grace): a clip's frozen opening is trimmed from the plan unless it carries speech. Reason: shots opened on one to two seconds of a still before the action began.

- Editor review (2026-12-07, Grace): the Editor lists every blocker in one pass (up to 6) instead of one per review; all are kept and the Lock gate reads the whole list. Reason: each fix revealed the next blocker, so the final cut never passed.

## 2026-12-07 21:55 (moves to try, surfaced by the seats)

New kb/craft/moves-to-try.md (untested fight moves by type). Showrunner, Seedance engineer and Cinematographer cards now surface moves from it while making a film, at least two untested per fight, and a chosen move is not swapped for a tested one. Reason: Grace, Dec 7, the same tested moves in every film (AGE-417). Files: kb/craft/moves-to-try.md, team/cards/showrunner.md, seedance_engineer.md, cinematographer.md, kb/craft/fight-prompts.md. Backup: _to_delete/moves-to-try-wiring-2026-12-07/.

## 2026-12-07 21:50 (tasks read their own part of the project)

Group prompt and video review tasks read small files made in code for their group, not the whole project files: file list per task down from about 363 KB to about 65 KB on the real project. The pack's fingerprint still covers the whole real files, so a change anywhere still counts, and a skipped read still fails the task. A look table and neighbour file keep continuity across groups, and a look change on another group's shot makes the task out of date. Seven new tests in tests/test_task_pack.py. The paid before and after run (tools/usage_trial.py --run, 11 calls, about $6) has not been run; it needs Grace's yes. LGC_TASK_SCOPE=0 switches the change off.

## 2026-12-07 21:20 (one Claude command builder)

room.claude_command builds every Claude command line; seats, tasks and the stills check produce the same arguments as before, and the setup smoke call now gets the connector-off and deny switches it was missing. Reason: the smoke call likely loaded hundreds of connector tools for a one-word reply. Four new tests in tests/test_claude_command.py. To measure the real saving, run the setup check once (it makes one small paid call) and compare its tokens in the usage log with the 10K target.

## 2026-12-07 21:12 (cut keeps clip sound for dialogue projects)

Dialogue projects keep the clips' own sound by default. Reason: the first full film of 罗真与杨也 was silent because the box was off and nothing said so. A saved choice still wins.

## 2026-12-07 21:01 (usage log says what each call was for)

The usage log now records purpose, project, capability and group, plus turns and files opened per call, and tests write to a temp log instead of the real one. The project header shows a Claude window chip. Reason: waste could not be measured while test rows were mixed in and calls were unlabelled. Seven new tests in tests/test_usage_log.py. Calls made outside room.py (stills checks, images, video, audience) are not logged yet.

## 2026-12-07 20:43 (export check finds shots in auto-edited films)

The auto-edit hands the export check its timeline spans, so findings name the shot and title-card black is info. Reason: the 20:37 fix did not apply to segment edits (no ops), so the S04 card still failed on 罗真与杨也.

## 2026-12-07 20:40 (usage budget plan, stills continuity)

The plan now explains how the low bun got into the stills and came back after the fixes, adds a look audit and a ruled-out-list check on fix lines to slice 3, and adds a look table and a continuity case to slice 2. Reason: Grace saw a low bun in some stills and a high bun in others and asked whether slice 2 would cut continuity checking. No Studio code, settings or rules changed.

## 2026-12-07 20:37 (export check knows title cards)

A black span inside a title-card clip is info, not a fail. Reason: the S04 title card on 罗真与杨也 (black ground with text) failed the export check as black 12.00 to 14.37 s. Black in any other clip still fails; two new tests.

## 2026-12-07 20:33 (cut plan plans from beat takes)

The edit plan treats a kept beat take as the footage for all of its shots (planned as one shot, as long as the beat). Reason: after the first fix the plan was still one 3 s card, since beat takes are named after their beat, not a shot, and the drafter skipped them.

## 2026-12-07 20:20 (usage budget plan)

Added the usage-budget handoff and the Lead engineer's plan to docs/reviews. The plan checks the Dec 7 usage log, answers the seven questions, and proposes four slices (honest log and usage line, lean smoke check, each task reads its own part, repeated corrections become checks) for Grace to approve one at a time. Nothing in Studio was changed. Reason: her usage runs out after about 3 of 50 checks, and the waste had to be found before anything was built.

## 2026-12-07 20:17 (cut plan sees kept beats)

The edit plan is drafted from every kept clip in the Cut list, beat takes included. Reason: on 罗真与杨也 all 13 beats were kept but the plan was one 3 s title card with 17 shots reported as having no clip.

## 2026-12-07 19:50 (beat end still)

A beat sends its last shot's approved end still with the take (first and last frame mode) even when the beat names no end shot. Reason: on 罗真与杨也 G07 the approved end still was silently dropped, so the take could not do the focus pull to the key ring.

## 2026-12-07 19:25 AGE-389 (weekly review in Studio)

Studio automatically refreshes knowledge health every seven days and shows a compact Story-page summary. Full unused-file evidence and lifecycle suggestions stay behind a review button; refresh remains read-only.

## 2026-12-07 19:01 (decision wins in still prompts)

A shot's decision is now repeated at the end of the start-still prompt as a final correction that overrides conflicting spec lines. Reason: on 罗真与杨也 S05, the decision "no boxes" lost to the shot's own composition line "boxes stacked by the door" in four remakes in a row.

## 2026-12-07 18:43 (session limit)

When Claude's session limit fails a teammate's task, Studio now shows it as waiting for the reset instead of failed, pauses automatic reviews until then, and retries the failed prompt rewrites once after the reset. Before, each failed review started another one a minute later and hundreds of failed task folders built up.

## 2026-12-07 14:45 (redo with a note)

Send an approved bible or plan back with what to change.

## 2026-12-07 14:39 AGE-389 (weekly learning cadence)

Knowledge health now uses a seven-day review cadence instead of a monthly one, matching Studio's current production and KB iteration speed.

## 2026-12-07 14:38 (who is in frame)

Still prompts say who is in frame and that nobody else is.

## 2026-12-07 14:36 (look lock)

The bible can rule a look out for a scene, and Studio refuses any prompt that uses it.

## 2026-12-07 14:33 (look consistency)

The stills check holds each person to their approved look in the same scene, and asks you when the bible disagrees.

## 2026-12-07 14:30 AGE-389 (knowledge health)

Studio has a read-only knowledge-health command that reports attributable use, unused creative-library files, exact duplicates, core-pack sizes and conservative promotion or demotion proposals. It changes no canonical knowledge; every proposal still requires approval.

## 2026-12-07 14:18 AGE-391 (montage correctness)

Montage keeps the first source clip's native resolution unless a size is explicit, refuses unknown skipped effects and hit-sound names, supports whoosh/clash/thud/none hit sounds and a freeze that ducks the music bed, and sends mixed audio through a measured two-pass -14 LUFS normalizer.

## 2026-12-07 14:16 (beat references)

Beat takes carry the characters' references; prompts name only the images sent.

## 2026-12-07 14:06 (reject: start frame)

A take rejected for its first frame reopens the still, not the prompt.

## 2026-12-07 14:03 (review output schema)

Fewer failed take reviews.

## 2026-12-07 13:55 (engineer output schema)

Fewer failed prompt tasks.

## 2026-12-07 13:51 (regenerate after reject)

Rejected beats come back to Generate once the new prompt is approved.

## 2026-12-07 13:45 (check scope)

The stills check skips stills made before a shot's decision.

## 2026-12-07 13:43 (gate message)

A refused take says what to do instead of showing a traceback.

## 2026-12-07 13:40 (kb, creative chat)

composition.md: shape relationships from 耿嘉辉's game-art post (general). architecture.md: overlap note on the place list. No code changed. Backup: _to_delete/composition-relations-2026-12-07/.

## 2026-12-07 13:39 (send mode in brief)

The engineer knows the start still is the first frame.

## 2026-12-07 13:37 (still reject)

Reject a still with a reason typed under it.

## 2026-12-07 13:35 (scene looks)

Stills dress characters for the scene they are in.

## 2026-12-07 13:33 (gate per beat)

Editing one shot no longer voids every other beat's prompt.

## 2026-12-07 13:30 (decision prefill)

The decision box shows the saved decision.

## 2026-12-07 13:28 (decision means remake)

A new decision on a shot asks for a new still.

## 2026-12-07 13:26 (shot field writes)

Saving a shot field can no longer break shots.yaml.

## 2026-12-07 13:24 (decision box)

Say what the next still should show on any shot still waiting for approval.

## 2026-12-07 09:42 (prompt floor)

A video prompt of a few characters is refused.

## 2026-12-07 09:38 (stills window ticks)

The Make stills window skips a chained beat's opening shot.

## 2026-12-07 09:34 (send back keeps reason)

A sent-back prompt keeps the take's rejection reason.

## 2026-12-07 09:32 (prompt check)

Video prompts carry only what the model should see; a staged prompt can be sent back with a note.

## 2026-12-07 09:25 (insert shots)

Hand and object inserts no longer get a character's face reference.

## 2026-12-07 09:22 (prompt limit on send)

A beat prompt over the provider limit goes back to the Seedance engineer instead of to Dreamina.

## 2026-12-07 09:18 (take reject)

Reject a take with the reviewer's brief, on the card.

## 2026-12-07 09:16 (prompt length)

Prompts stay under Dreamina's 4,000 characters; invalid requests show as failed.

## 2026-12-07 09:13 (Jobs, Beats)

Mark as failed survives redraws; short take reviews; chained beats get prompts.

## 2026-12-07 09:07 (generation)

Failed submissions say why; refused-before-sending ones are safe to resend; over-long groups are caught in the plan.

## 2026-12-07 09:03 (take reviews)

Every new beat take is reviewed by the Script Supervisor automatically; the verdict shows on the take.

## 2026-12-07 08:48 (generation)

Approved beat prompts are sent as approved; several beats generate after one cost check.

## 2026-12-07 08:45 (kb, creative chat)

45-place 东方玄幻 list filed (guzhuang card, sources, architecture.md place-list section). No code changed. Backup: _to_delete/xuanhuan45-2026-12-07/.

## 2026-12-07 08:43 (prompt gate)

Approving one beat's prompt or logging a take no longer voids the other prompts.

## 2026-12-07 08:39 (stills decisions)

A decision drops the layout line and guide from that shot's still prompt.

## 2026-12-07 08:30 (beat reviews)

Short direction reviews, one after another; no double assignment.

## 2026-12-07 08:24 (teammate tasks)

Three teammate tasks at a time.

## 2026-12-07 08:21 (NEXT bar)

NEXT counts assignments per task and sends directions to the Beats tab.

## 2026-12-07 06:57 (beats)

Prompts for ready beats are assigned first; a referenced person entering later in a Dreamina beat does not block it.

## 2026-12-07 06:55 (stills approval)

Approve every KEEP still in one click; answer stuck shots; the stills window skips in-beat shots.

## 2026-12-07 06:55 (kb, creative chat)

李白 portrait edit (R29): two universal fast-action rules in editing.md; three situational options with use-when lines (portrait shape, angle_cycle card, calm face). No code changed. Backup: _to_delete/libai-portrait-2026-12-07/.

## 2026-12-07 06:49 (stills decisions)

Answer a stills-check question in the shot drawer; the answer goes into the still prompts.

## 2026-12-07 06:40 (kb, creative chat)

Two reference studies (孙悟空 cinematic R28, 武则天 30 s edit) filed into existing routed files, scoped to 仙侠 / 武侠 music videos and story fights; three technique cards and two concept cards added. No code changed. Backup: _to_delete/mv-xianxia-learnings-2026-12-07/.

## 2026-12-07 06:32 (video prompts, directions)

An approved direction starts its prompt; the Beats tab reviews directions and prompts together.

## 2026-12-07 06:31 (video prompts)

Dialogue lines and story purpose from the approved script reach the Seedance engineer.

## 2026-12-07 06:18 (stills aspect, beats)

The project aspect reaches the stills job and blocking guides; card-only beats skip the Beats flow; prompts are assigned and reviewed in one go.

## 2026-12-07 06:10 (kb, creative chat)

Slow motion rule changed (Grace): never on the contact, long on the consequence. fight-rhythm.md rule 4 and R28; wuxia lean wording. No code changed. Backup: _to_delete/slowmo-rule-2026-12-07/.

## 2026-12-07 06:08 (stills check)

Stills made before the approved references drop out of the check once newer ones exist.

## 2026-12-07 06:01 (NEXT bar)

NEXT opens the tab for its step; no paid fixes offered on stills about to be remade; References card names what waits for approval.

## 2026-12-07 05:50 (character references)

Studio makes character references from the bibles (References tab, cost first), NEXT asks for them before stills, and stills made before an approved reference are remade.

## 2026-12-07 05:41 (edit)

Cards (`make: edit`) are rendered into the cut; shot `caption` text is drawn over its segment with a Chinese-capable font.

## 2026-12-07 05:37 (auto-fix)

Auto-fix uses the still model that made the stills (project still_model), per Grace.

## 2026-12-07 05:33 (stills, produce)

Codex usage limit no longer strands stills: the window offers the API still model per missing shot. `make: edit` shots (cards) skip stills and clips. Stills window ticks what NEXT asks for.

## 2026-12-07 05:26 (produce, plan step)

Beat anchors that are descriptions fall back to the first shot, so NEXT no longer goes blank after a plan is approved; the plan step must give a shot id. Story card shows who is redoing a step.

## 2026-12-07 04:58 (preproduction, plan gate)

Empty shots pass the plan gate with `emotion: {}`. The shot plan step asks for emotion, blocking and blocking maps, checks its plan against the gate before Grace sees it, loads the dialogue rules for dialogue projects, and archives what it replaces. Approved preproduction steps have a Redo button. Test: tests/test_plan_check.py.

## 2026-12-07 04:55 (project, creative chat)

罗真与杨也: project title fixed (was 罗真李也). No code changed.

## 2026-12-07 04:10 (kb, creative chat)

dialogue-scenes.md reorganized by seat; general findings moved into composition.md, editing.md, seedance-prompting.md and story/structure.md; copywriter card updated. No code changed; pack wiring is AGE-410. Backup: _to_delete/kb-dialogue-reorg-2026-12-07/.

## 2026-12-07 04:00 情感词库 reaches the edit (rules, kb, creative chat)
- `rules/knowledge-packs.yaml`: `kb/story/emotions.md` added to `edit_planning` (so `edit_review` too). `kb/craft/editing.md` section 0 step 3: take the feeling word from the beat map, read its entry before choosing tempo, then answer two questions in the plan's feeling line (aimed at someone or at nothing; breaks out or holds back). No per-feeling cutting rules added; the six recipes in section 1 stay the tools. emotions.md mapping table has an edit row; Editor card points to it; spec has an Edit section.
- Why (Grace, Dec 7): pace, the way scenes are cut and how fast lines are spoken are decided late, in the edit, so the feelings have to be pulled at that step too; she does not want a list of specific rules per feeling.
- Backup: _to_delete/refs-chenmeng-edit-2026-12-07/.

## 2026-12-07 03:41 情感词库 also feeds story directions (rules, creative chat)
- `rules/knowledge-packs.yaml`: `kb/story/emotions.md` added to `source_development`, the pack `develop_source` uses when Grace has only an idea and Studio proposes directions. emotions.md mapping table and the emotion-vocabulary spec record how that step works (library search by word overlap; only search results may be cited; the vocabulary is not searched yet) and the code ask to index it entry by entry.
- Why (Grace, Dec 7): at the brainstorming stage stored knowledge is useful without a trigger; she asked which files that step actually reads.
- Backup: _to_delete/refs-chenmeng-brainstorm-2026-12-07/.

## 2026-12-07 03:40 Trigger line on every 情感词库 entry; 叠词 rewritten as a usable bank (kb, creative chat)
- `kb/story/emotions.md`: every entry opens with a Trigger line (the words in a beat, a shot's `emotion` or `set`, a line or a caption that call it up, and the seat and task). 叠词 rewritten from poem examples into a bank by what you describe, for titles, captions, voiceover and lines, not prompts. Scenery as feeling scoped to scripts and captions (untested for prompts). `kb/story/structure.md`: trigger for the countdown essay. `kb/README.md`: filing rule (4), no trigger means it stays in the source notes. Spec: triggers decide what loads.
- Why (Grace, Dec 7): "every single thing you file ... you have to be clear about how it will be used"; "if it doesn't get triggered to be used" it is not helpful.
- Backup: _to_delete/refs-chenmeng-triggers-2026-12-07/.

## 2026-12-07 03:26 沉梦听雨 batch 2 (four essays) filed into existing mapped files (kb, creative chat)
- No new files except the source notes. `kb/story/emotions.md`: now three parts (feelings; images that carry feeling; how feeling gets into words) with new entries 孤独 three kinds, 意难平, 雪, 叠词, scenery as feeling. `kb/story/concepts/oath.md`: proving vow (窦娥). `kb/story/structure.md`: the countdown essay shape (seen in four of five). Source notes `kb/craft/sources/narrative-refs/20261207_chenmengtingyu-batch2_notes.txt`; README rows.
- Why (Grace, Dec 7): distill her literary interpretations into the kb; Grace's rule from 03:12: add to existing mapped files first.
- Backup: _to_delete/refs-chenmeng-batch2-2026-12-07/.

## 2026-12-07 03:20 Lifecycle record for the 情感词库 (rules, creative chat)
- `rules/knowledge-lifecycle.yaml`: new record `vocab:emotions` (candidate; owners showrunner, copywriter, creative_director). `rules/repository-policy.yaml`: lifecycle `pilot_count` 10 to 11 so the record is allowed.
- Why: Grace, Dec 7, 03:19: "it's fine to do life cycle record too."
- Backup: _to_delete/refs-chenmeng-henhaiqingtian-2026-12-07/lifecycle/.

## 2026-12-07 03:15 情感词库 mapped into production; 恨海情天 concept card retired (kb and rules, creative chat)
- `kb/story/emotions.md` stays one growing vocabulary (a new feeling is a new entry, never a new file or card) and now says in its header who uses it at which gate. Added to the `story_review`, `script_development`, `prompt_direction` and `release` packs; kb/README gate table (structure, release) and a filing rule; Creative director card pointer. Concept card `hen-hai-qing-tian.md` retired, its story shapes folded into the vocabulary entry. Code asks (entry-level retrieval, and a lifecycle record once the 10-record pilot opens): `docs/specs/emotion-vocabulary-2026-12-07/`.
- Why (Grace, Dec 7): "it doesn't get used unless we map those things"; prefer existing files; a new kind of doc must say when and how it joins production; not a concept card per term.
- Backup: _to_delete/refs-chenmeng-henhaiqingtian-2026-12-07/after-first-filing/.

## 2026-12-07 03:10 恨海情天 literature essay filed: new 情感词库 (kb, creative chat)
- kb only, no code: new `kb/story/emotions.md` (情感词库: two meanings of 恨, 恨海情天, 爱恨交织, 以恨言爱, 情债, 痴, 生同衾死同穴, each with a classical line and what a scene needs to show it), new concept card `kb/story/concepts/hen-hai-qing-tian.md`, source notes `kb/craft/sources/narrative-refs/20261207_chenmengtingyu-henhaiqingtian_notes.txt`; rows in the story, concepts and narrative-refs READMEs; pointers on the Showrunner and Copywriter cards.
- Why (Grace, Dec 7): she likes the channel for "the type of emotions and deeper meaning of Chinese literature"; she sees scenes but lacks the precise Chinese words; she wants the analysis in the kb so the skills calibrate each scene to what it must communicate.
- Backup: _to_delete/refs-chenmeng-henhaiqingtian-2026-12-07/.

## 2026-12-07 02:56 kb learnings from the combo A/B (Claude, creative chat)
- kb only, no code: fight-prompts rule 8 and rule 2, action-principles rules 5 and 14, seedance-prompting Before sending and Self-check. Why: Grace wants the skill to produce the good parts of the unchecked first draft too.

## 2026-12-07 02:50 (kb, creative chat)

戏中人 fan cut filed with Grace's picks: concept 舍生取义, technique object_chain, white_flash sighting. No code changed. Backup: _to_delete/refs-batch6-xizhongren-2026-12-07/.

## 2026-12-07 02:30 (kb, creative chat)

明星那点事 / 戏中人 reference filed with Grace's picks (one look, four emotions; restraint). No code changed. Backup: _to_delete/refs-batch6-xizhongren-2026-12-07/.

## 2026-12-07 AGE-391, chat prompt gate (Codex, pipeline chat)
- The shared prompt checker can now validate one-off chat prompt artifacts with `--chat`: every current project/KB source must appear under Sources read, and every live KB “Before sending” row must be checked or explicitly marked missing.
- The required checklist length is read from the canonical KB at check time, so adding guidance cannot silently leave the chat gate stale.

## 2026-12-07 AGE-391, fight story check and sound techniques (Codex, pipeline chat)
- `format: fight` now resolves to a real story-check rubric instead of failing before it can load the existing fight questions.
- The technique deck now has a first-class Sound section. Music-build-to-reveal and silence-after-impact moved out of the generic Edit bucket without changing their guidance.

## 2026-12-07 AGE-390, Studio reference study (Codex, pipeline chat)
- References now accepts a video plus Grace's reason for saving it, samples the video, and asks the Creative Director to compare it with the existing story-concept library.
- The result is a readable approval: genuinely new concept, already covered, or look/craft reference only. Every study is retained with its provenance; a new canonical concept card is written only after explicit approval.
- Added approval-boundary, duplicate, upload, capability-registry and UI coverage to the fast checks.

## 2026-12-07 AGE-390, concept-card contract (Codex, pipeline chat)
- Completed the agreed card structure across the existing concept library. The older 穷奇 lore card now explicitly separates meaning, story uses, shooting guidance and source evidence without discarding its researched lore.
- Repository policy now blocks concept cards missing any of those four human-readable sections, in addition to the existing metadata, ID and origin checks.

## 2026-12-07 AGE-389 Slice 7, attributable taste feedback (Codex, pipeline chat)
- Studio now records the KB sources chosen with a story direction and whether they survive approval of the script, visual bibles, shot plan, and release. Loading or searching a source does not count.
- The Story workflow shows a compact, collapsed Creative memory summary. The end-of-project learning task receives the actual decision ledger and cross-project counts instead of reconstructing evidence from memory.
- Canonical KB status still changes only through the existing separate learning approval. Added deterministic aggregation, deduplication, and tests.
- Fixed the pre-commit interpreter probe so it uses the bundled Python only when that interpreter can import Studio's required YAML dependency; otherwise it uses the working system Python.

## 2026-12-06 23:50 kb principle "No dead areas" (Claude, creative chat)
- kb only, no code: `kb/craft/composition.md` new section "No dead areas" with the 九重天 blue-disc gate as a seen-once example; one Before sending line in `kb/craft/seedance-prompting.md`. The measured check is AGE-408 for the pipeline chat. Why: Grace wants principles plus measured checks, not one rule per incident.

## 2026-12-06 (Lead engineer, chat)

- UI: lesson codes like "(L029)" no longer appear inside on-screen sentences; they stay in the rules popover. Why: Grace finds Studio a wall of text.
- New check: `rules/ux-budget.yaml` plus `bin/ux_check.js` (150 first-screen words per tab, one primary button, no internal words). Baseline: 2 of 9 tabs pass. Why: every correction becomes a check that runs on every UI change, run by an agent that did not write the change.

Every change to `bin/`, `rules/`, `templates/` goes here with the date and which chat made it.
Rule: pipeline code is changed in the **pipeline chat**. A production chat may hot-fix a blocker, but must add an entry here and flag it to the pipeline chat.

## 2026-12-06 AGE-389 / AGE-388 Slice 6, taste-native Story directions (Codex, pipeline chat)
- Added deterministic bounded retrieval across story concepts, guzhuang, shenmei and craft libraries; results carry path, library, tags/matches and file fingerprint.
- `develop_source` now produces two or three materially different directions instead of one opaque brief. Every direction must cite at least three supplied items across two libraries and separate those uses from inventions; Studio rejects invalid provenance.
- Replaced the source-brief approval wall with comparable direction cards and a choose/remix-note workflow. The chosen brief and structured supplied/used/invented provenance are saved separately.
- Added a route registry and placed the new preproduction selection endpoint outside `ui.py`, establishing the extraction boundary for later routes.

## 2026-12-06 AGE-388 Slice 5, safe configuration and write boundaries (Codex, pipeline chat)
- Added `studio_config.py` as the only process-environment boundary and migrated every runtime environment read to it.
- Expanded `studio_files.py` with named atomic text, bytes, YAML and JSON writers plus locked text/JSONL appenders; migrated the shared capability-task ledger and artifacts and all capability system prompts.
- Added a categorized compatibility inventory for specialist binary, temporary, ledger and legacy-route writes. Repository policy now fails any new secret read or unclassified write instead of merely reporting it.
- Added adapter, recovery, append, configuration and policy fixtures and registered them in fast/full checks.

## 2026-12-06 AGE-388 Slice 4, shared learning lifecycle pilot (Codex, pipeline chat)
- Added a ten-item lifecycle pilot spanning eight production lessons and two story-concept cards, with candidate/library/core/retired status, check-versus-judgment enforcement, ownership, review date and attributable use evidence.
- Extended repository policy to validate lifecycle targets, lesson IDs, check references, evidence shape and the rule that mechanically enforced knowledge cannot consume core attention without a human-facing reason.
- Extended Studio's existing second-approval learning flow to preview and apply promotions or demotions, increment approved/rejected-use evidence, record before/after evidence in the receipt, and refuse replay.
- Added lifecycle fixtures and registered them in the fast and full check lanes.

## 2026-12-06 17:55 AGE-388 Slice 3, repository and KB policy (Codex, pipeline chat)
- Added `tools/repository_policy.py` and the canonical `rules/repository-policy.yaml`; the repository check now enforces KB/capability links, concept-card metadata and IDs, core-pack budgets, and removal of alternate live source files.
- Direct secret reads and write-mode file access are reported with examples but intentionally do not fail yet.
- Added stable metadata to all ten story-concept cards and fixture tests for missing paths, unknown packs, duplicates, budgets, backup files and report-only findings.
- Moved six `bin/*.bak*` files and `tests/test_edit_engine.py.new` intact to `_to_delete/repository-policy-weeds-2026-12-06/`.

## 2026-12-06 12:10 Story decision and failure UX (Codex, pipeline chat)
- Compressed Preproduction into a responsive stage strip; completed work no longer occupies full rows and the active task is the only expanded stage.
- Added an actionable failed state: See problem explains the stored task error, Open Jobs shows its history, and Try again is a separate recovery action.
- Put source-brief questions before the artifact, added in-place answers and Let Studio decide, and collapsed long constraints and technical details.

## 2026-12-06 12:10 AGE-388 Slice 2, one check command (Codex, pipeline chat)
- Added `bin/check fast|full|ui`, with a 41-suite manifest, isolated runs, unregistered-suite detection and concise failure summaries.
- Reconciled stale prompt/edit provenance fixtures and protected temporary projects that do not have capability-task storage.
- Full non-browser coverage now has a single repeatable entry point; browser checks remain an explicit UI lane.

## 2026-12-06 11:36 AGE-388 Slice 1, versioned ground truth (Codex, pipeline chat)
- Established one root git repository boundary for pipeline code, KB text and project plans.
- Added and audited the root ignore policy: credentials, production media, generated runs, local archives, bundled runtimes and alternate source copies remain local; frozen fixture media remains versioned.
- Reconciled `pipeline/.gitignore` so the test corpus is not silently excluded.
- Recorded the 2,201-file / 31.51 MiB candidate audit and basic recovery commands. No production files were deleted or moved.

## 2026-12-06 11:32 AGE-388 agent-trust adoption plan (Codex, pipeline chat)
- Verified the handoff against the live repository and wrote `docs/reviews/agent-trust-plan-2026-12-06.md`.
- Recommended one repository at `lolitagc/`, one check command with fast/full/ui lanes, central repository and kb policy checks, a shared lesson and kb lifecycle, and a route boundary before taste-native Story work.
- Recorded that concept cards, the 穷奇 move and Showrunner concept access are already present; fixed-pack retrieval, alternative directions and structured use citations remain open.
- Added the plan summary to Linear AGE-388. No runtime code, rules or kb content changed.

## 2026-12-06 11:26 Studio visual redesign, slice 1 (Codex, pipeline chat)
- Rebuilt the global shell into project identity, production navigation and a dedicated next-action bar. Replaced tiny progress dots with a labeled stage control and collapsed utilities at laptop widths.
- Reworked Story preproduction into a compact numbered stepper with local actions and a narrower source-reading area.
- Split Jobs into Studio work and generation/processing, with headers, responsive rows and internal event text removed from the primary view.
- Replaced oversized Beats and Cut empty workspaces with compact prerequisite-aware flows. Cut now says Create edit plan until the plan is approved and hides the empty inspector.
- Replaced the long approval modal with a full-height review workspace: fixed artifact header, scrollable readable document, summary rail and persistent decision footer. Technical data remains collapsed.
- Live-reviewed Story, Jobs, Beats and Cut at 1280 px. UI parsing, preproduction tests and the 38-test non-browser harness pass.

## 2026-12-06 10:15 (kb, creative chat)

现实题材 batch: three 《被裁掉的女孩2》 clips filed with Grace's picks (dialogue-scenes.md "现实题材", palettes 纽约夜窗 and 逆光金, cutaway and cross_cut sightings). No code changed. Backup: _to_delete/refs-batch5-realism-2026-12-06/.

## 2026-12-06 04:55 (kb, creative chat)
- kb index points to story/concepts; 穷奇 card moved there with a pointer in guzhuang/lore. No code changed.

## 2026-12-06 04:45 (kb, creative chat)
- fight-rhythm R26, R27; concept card 打情骂俏; attack_path_follow sighting. No code changed.

## 2026-12-06 04:30 (kb, creative chat)
- Dec 6 虐恋 batch filed: 3 concept cards, 2 new technique cards, 7 sightings. No code changed.

## 2026-12-06 03:45 (kb, creative chat)
- Dec 6 batch 2 filed: 4 concept cards, intimate-moment notes, 3 new technique cards and 5 updated; techniques are vocabulary, not defaults (editing.md, editor and cinematographer cards). No code changed. Code ask (Linear AGE-391): `tools/techniques.py` KINDS has no `sound`; the two sound cards are filed as `edit` with aliases starting "sound:".

## 2026-12-06 03:10 (kb, creative chat)
- Dec 6 reference batch filed (fight-rhythm R24, R25; dialogue-scenes 11 to 21; palette 夜宫一点红; story shapes; new kb/story/concepts/ with 婚礼即囚笼). team/cards/showrunner.md now points to kb/story/concepts/. No code changed.

## 2026-12-06 02:00 (spec, creative chat)
- New spec docs/specs/kb-taste-2026-12-06/spec.md for the Lead engineer: early-stage seats propose from Grace's kb instead of asking her to define everything; crossovers with docs/reviews/agent-trust-handoff-2026-12-06.md and the Linear board. No code changed.

## 2026-12-06 00:59 tiangong look-test prompt removed again (baojun previs chat)
- projects/tiangong/source/look-test-two-leads-chatgpt-prompt.txt moved to _to_delete/tiangong-look-test-2026-12-06/. Never run. No code changed.

## 2026-12-06 00:21 Studio usability and visual-design review (Codex, pipeline chat)
- Reviewed the live global shell, Demand Research, Story/preproduction, artifact approval, Beats, Jobs, Cut/release and learning at desktop width.
- Preserved the warm editorial visual direction, while documenting P0 hierarchy, density and reading-width problems; P1 button, contrast and responsive problems; screen-specific redesigns; and measurable acceptance criteria.
- Corrected the immediate approval failure: human-readable artifact views now lead, long plans collapse, technical JSON is hidden, native Story removes the duplicate legacy workflow, and Jobs uses human-facing state labels.
- The next recommended design slice is the global shell and component system, followed by the reusable review experience and workspace-specific layouts.

## 2026-12-05 23:52 tiangong look-test prompt for the two leads (baojun previs chat)
- projects/tiangong/source/look-test-two-leads-chatgpt-prompt.txt. Project file only. No code changed.

## 2026-12-05 23:20 Controlled learning promotion (Codex, pipeline chat)
- After Grace approves an Asset Librarian proposal, Studio shows exact current-versus-proposed changes with their evidence and requires a separate Promote action.
- Only existing `kb/` files and `pipeline/rules/lessons.yaml` are allowed; every find text must occur exactly once. Writes are atomic, receipt-backed and replay-protected.
- Agents still cannot edit canonical knowledge directly.

## 2026-12-05 21:58 Studio-native release and learning proposals (Codex, pipeline chat)
- After a cut passes the existing export check, Editor review and Grace approval, Cut can assign a structured release package to the Copywriter and stage it for approval.
- After release evidence is recorded, Cut can assign an evidence-backed learning proposal to the Asset Librarian. Approved proposals are stored under the project and never silently edit canonical KB or rules.
- Both use the same fingerprinted knowledge packs, durable task records, Jobs review UI and approval boundary as preproduction and production.
- An approved copy package does not falsely complete Release: Cut shows a publication-evidence form for platform, date and optional URL, and only that record unlocks Learn.

## 2026-12-05 17:50 (chenglou edit, chat)
- Cut C02 with tools/montage.py (edit/c02.yaml v2, plan structure/edit-plan-c02.md). Loudness brought to about -14 LUFS with a two-pass loudnorm on the render (the engine's single-pass loudnorm left it at -19.9 on this clip; code ask: two-pass or measured loudnorm in the engine). No pipeline code change.

## 2026-12-05 17:00 (kb, chat)
- chenglou C02 (realism package A) read as live action where C01 read as game CG; filed as a seen-once line in kb/craft/seedance-prompting.md. Not separated yet which change did it (light colour first suspect). No code change.

## 2026-12-05 16:52 Durable take review and automatic revision handoff (Codex, pipeline chat)
- Each undecided beat take can be assigned to the Script Supervisor. Studio creates a frame strip, resolves the video-review knowledge pack, stages a structured report, and saves the approved report under `reviews/video/`; Grace retains the final keep/reject decision.
- Rejecting a take in a Studio-native project now marks its prompt stale, records the reason on the group, and automatically assigns a revised prompt to the Seedance engineer. Further generation is blocked until that revision is approved.

## 2026-12-05 16:33 Studio-native production control (Codex, pipeline chat)
- Beats now leads with one next production decision, connecting existing still creation/review, durable prompt assignment/approval, cost-gated generation, automatic collection/logging, take review, Jobs and Cut.
- Projects created through the new structured-script path cannot generate a beat until its Seedance-engineer prompt task is approved and recorded. Legacy projects keep their current behavior.

## 2026-12-05 16:31 Deferred Anthropic API seat routing (Codex, pipeline chat)
- No runtime behavior changed. The gap-closure spec preserves an API-first/subscription-fallback executor slice for after the Studio workflow is complete and tested.

## 2026-12-05 14:57 New project chenglou (Claude, creative chat)
- Project files only. Code ask for the pipeline chat: `lgc.py storycheck` has no rubric for format `fight` (rules/story-check.yaml lists fight questions but storycheck does not find them).

## 2026-12-05 03:00 Studio-native preproduction chain (Codex, pipeline chat)
- Story now has one Studio preproduction panel for source brief, structured script, visual bibles, and shot/group planning, assigned to the accountable seats in order.
- Every stage runs through the shared capability-task boundary: resolved knowledge pack, source fingerprints, durable task/events, structured artifact, Grace approval, then canonical file writes.
- Approval validates unique beat/shot/group IDs, required shot production fields, and group-to-shot references before applying.
- `optional_project_inputs` lets a knowledge pack include uploaded source material when present without blocking a new Studio-created project.
- Regenerated the capability audit and system map so the inventory reflects the four implemented Studio runners.
- Verified with the preproduction and capability-task tests, Python compilation, and the UI test harness with its browser portion explicitly skipped because Playwright Chromium is not installed.

## 2026-12-05 02:59 现代言情 face-type template into the kb (Claude, creative chat)
- kb only. No code changes.

## 2026-12-05 02:21 baojun G04 v3, night grade rule (Claude, creative chat)
- Project files and kb text. No code changes. Possible code ask: montage size could default to the source resolution instead of 1080x1920.

## 2026-12-05 02:11 Montage vignette off by default (Claude, creative chat; hot-fix at Grace's request, FLAG for the pipeline chat)
- bin/edit_engine.py: `montage_segment(..., vignette=None)`; the per-segment `vignette=PI/5` is added only when the edit's `grade.vignette` is set (1/true or an angle). Both render paths pass it. Replaces the code ask filed earlier tonight.
- tests/test_edit_engine.py: the Nov 30 legacy-equivalence spec sets `vignette: 1`. 52 passed, 0 failed.
- Old edit files that relied on the automatic vignette now render without it unless they add `vignette: 1`.

## 2026-12-05 02:07 Code ask: montage vignette (Claude, creative chat)
- No code changed. For the pipeline chat: bin/edit_engine.py montage base appends `vignette=PI/5` to every segment unconditionally. Make it a grade setting (`vignette: false|angle`), default off for night looks, so edit files control it. Found on baojun G04 (Grace 02:06: cut looks darker).

## 2026-12-05 02:05 baojun G04 cut (Claude, creative chat)
- Project files only. No code changes.

## 2026-12-05 01:02 baojun 30 s sky duel prompt (Claude, creative chat)
- Project file only. No code changes.

## 2026-12-05 00:07 Bamboo combo cut v2 (Claude, creative chat)
- Project files and an editing.md test-log line. No code changes.

## 2026-12-05 00:03 baojun bamboo combo edit (Claude, creative chat)
- Project files only. No code changes.

## 2026-12-04 23:31 Combo round 2 into the kb (Claude, creative chat)
- kb and lesson text only. No code changes.

## 2026-12-04 22:29 Capability-task runtime foundation (Codex, pipeline chat)
- Added Studio-resolved knowledge packs, a lifecycle capability catalog, durable task records/transitions/staged artifacts, tests, a generated live-code audit, and the first shared structured group-prompt runner with Studio assignment and approval UI. Missing purpose or viewer feeling now creates a Creative Director prerequisite for approval; once approved, one Seedance engineer receives all role decisions and authors the prompt. Approval writes atomically with a verifiable pack digest; running cannot spend or silently edit groups.yaml.
- Reviewed the live Studio Linear issues and recorded stale, obsolete, narrowed and retained work against the capability architecture. Linear itself was not changed.

## 2026-12-04 22:29 Studio-native north star correction (Codex, pipeline chat)
- Reframed the roadmap around Studio-owned capability tasks for the whole production lifecycle. External-take import is now a legacy/exception fallback, not the first milestone.

## 2026-12-04 22:29 Capability inventory reconciliation (Codex, pipeline chat)
- Replaced the two-row sample catalog with a status-labelled inventory, corrected the generated map's claims about enforced crossings, and recorded Claude findings plus unresolved decisions. No production executor changed.

## 2026-12-04 21:29 R8 and R7 breakdown into the kb (Claude, creative chat)
- kb, lessons (L085) and two seat cards. No code changes.

## 2026-12-04 21:22 Combo test verdict into the kb (Claude, creative chat)
- kb text only. No code changes.

## 2026-12-04 20:56 baojun combo test edits (Claude, creative chat)
- Project files only. No code changes.

## 2026-12-04 20:03 Prompt self-check loop (Claude, creative chat)
- kb, L082 and the Seedance engineer card. No code changes. Possible code ask for the pipeline chat: a prompt gate for chat tests (knowledge_gate.py only covers Studio projects).

## 2026-12-04 18:24 Move dictionary filed from the move test (Claude, creative chat)
- kb and lessons text only (L073, L077, L080). No code changes.

## 2026-12-04 08:20 Clash sound: the clip's own, picked by Grace (Claude, creative chat)
- Project script and a kb test-log line. No code changes.

## 2026-12-04 08:00 baojun duel G03 cut v3, bold impact (Claude, creative chat)
- Project files only. Code asks for the pipeline chat (pending Grace's verdict): hits held longer than strength 3 allows; hit sounds (whoosh, clash, thud) and a music-bed mix in the engine; the engine cuts the clip sound during held frames, which fights "music and hit sound keep going in a freeze".

## 2026-12-04 07:40 baojun duel G03 impact pass (Claude, creative chat)
- Project files only: edit/duel-g03.yaml v2 and a project script edit/impact_sfx.py (sound layer after the render). Code ask for the pipeline chat if Grace keeps it: whoosh, clash and thud layers and a song duck inside the freeze, in the edit engine.

## 2026-12-04 07:00 baojun duel G03 cut v1 (Claude, creative chat)
- Project files and an editing.md test-log line. No code changes. Passed the new knowledge gate (provenance.edit_plan added to the edit file).

## 2026-12-04 06:20 baojun duel prompt v2 (Claude, creative chat)
- Project files only. No code changes.

## 2026-12-04 06:10 L082 repeated, checklist block required (Claude, creative chat)
- Rules only.

## 2026-12-04 06:05 Duel prompt lessons into L080, L081 and seedance-prompting.md (Claude, creative chat)
- Rules and kb only.

## 2026-12-04 06:00 Lessons L083, L084 and kb updates from the desert duel edit (Claude, creative chat)
- Rules and kb only. Code ask for the pipeline chat: montage `skip_hit_effects` should reject unknown names (today "flash" is silently ignored), and a `freeze` option to duck the global song, not only the clip sound.

## 2026-12-04 05:50 baojun desert duel cut v3 from the Editor's plan (Claude, creative chat)
- Project files only: edit-plan-duel.md, edit/duel-g02.yaml v3, renders and QC. No code changes.

## 2026-12-04 05:45 baojun desert duel cut v2 (Claude, creative chat)
- Project files only: G02 take, takes.csv row, edit/duel-g02.yaml, renders and QC. No code changes.

## 2026-12-04 03:05 linu keeps list in English too (Claude, digital arts chat)
- projects/linu/keeps/_list.txt: English scene names and prompt translations under each Chinese prompt. No code changed.

## 2026-12-04 02:49 linu keeps list gets prompts (Claude, digital arts chat)
- projects/linu/keeps/_list.txt: exact sent prompt, seed and settings for all 27 keeps. No code changed.

## 2026-12-04 02:42 linu keeps folder (Claude, digital arts chat)
- projects/linu/keeps/: copies of the 27 kept clips plus _list.txt. Originals untouched. No code changed.

## 2026-12-04 02:10 Effect cards sword_qi_wave and shock_ring (Claude, creative chat)
- kb only: two new cards in techniques.yaml beside impact_burst.

## 2026-12-03 21:20 baojun edit v4 (Claude, creative chat)
- Project files only: song back to 0:24.

## 2026-12-03 21:15 baojun edit v3 (Claude, creative chat)
- Project files only: take 1 cut to 15.95 s, song re-anchored on the blast.

## 2026-12-03 21:00 baojun take 1 edit (Claude, creative chat)
- Project files only: gates waived for the test, fight module, take 1 filed, edit/edit.yaml v2 rendered, structure/edit-plan.md.

## 2026-12-03 20:35 baojun first take (one-prompt 30 s on the Dreamina site) reviewed (baojun previs chat)
- projects/baojun/structure/one-prompt-30s-take1-review.md; media/inbox/luna_action_pose_ref_v2.png. 870 credits spent on the website, not logged in takes.csv. No code changed.

## 2026-12-03 20:30 Group length by model (Claude, creative chat)
- kb only. The group rule (L076, seedance-prompting.md, dialogue rule 10, Seedance engineer card) now says 2.0 up to 15 s and 2.5 up to 30 s, from fight refs R20 to R22; dialogue rule 10 points at lines inside a fight prompt (fight-prompts.md 13).

## 2026-12-03 20:20 Hid 280 unmade Eigen test shots (Claude, digital arts chat)
- review.yaml only, 8 projects: every Eigen shot with no clip set to hidden (cut) with a note. K01 to K10 in formats were showing "clips to review" with no clips (jobs sent Nov 23 while Eigen was down, never returned). shuzhai and xueye not touched. No bin/ code changed. Backup: lolitagc/_to_delete/hide-eigen-unmade-2026-12-03/.

## 2026-12-03 19:55 baojun one-prompt test: ninth reference added (baojun previs chat)
- projects/baojun: media/inbox/luna_action_pose_ref.png; structure/one-prompt-30s-seedance25.txt and .md. Project files only. No code changed.

## 2026-12-03 19:51 baojun stills check; one-prompt test sends eight references (baojun previs chat)
- projects/baojun/structure: stills-check-2026-12-03.md; one-prompt-30s-seedance25.txt and .md updated. Project files only. No code changed.

## 2026-12-03 19:47 baojun one-prompt 30 s test files (baojun previs chat)
- projects/baojun/structure: one-prompt-30s-seedance25.txt and .md, storyboard-stills-12.jpg. Project files only. No code changed.

## 2026-12-03 18:49 baojun character references in Studio (ChatGPT)
- Added the two face-angle sheets and two turnarounds to the project's References tab for review.

## 2026-12-03 18:37 baojun prompts read the v9 露娜 sheet and both face-angle sheets (baojun previs chat)
- projects/baojun/structure: stills prompt and group prompts point at Grace's latest four reference files; image numbers shifted. Project files only. No code changed.

## 2026-12-03 16:58 baojun prompts read the v4 露娜 sheet (baojun previs chat)
- projects/baojun/structure: stills prompt and group prompts point at luna_master_sheet_v4_corrected.png. Project files only. No code changed.

## 2026-12-03 16:46 baojun prompts read the v3 gold 露娜 sheet (baojun previs chat)
- projects/baojun/structure: stills prompt and group prompts point at luna_master_sheet_v3_gold.png. Project files only. No code changed.

## 2026-12-03 16:26 baojun back to the twelve previs beats; stills prompt for every picked frame (baojun previs chat)
- projects/baojun: beat-map.md and group-prompts-seedance.md v3 without the duel (three groups), stills-from-previs-chatgpt-prompt.txt (twelve stills), song-brief.md table. Older prompt files moved to _to_delete/baojun-song-section-2026-12-03/. Project files only. No code changed.

## 2026-12-03 16:19 baojun song section B, beat map, Seedance group prompts v2 (baojun previs chat)
- projects/baojun: song block in project.yaml (0:24 to 0:54), source/song-brief.md, structure/beat-map.md, group-prompts-seedance.md v2 (four groups, new duel), hero-stills-tonight-chatgpt-prompt.txt, guide copy of the song. Project files only. No code changed.

## 2026-12-03 15:36 baojun hero-still and Seedance group prompts drafted (baojun previs chat)
- projects/baojun/structure/hero-stills-chatgpt-prompts.txt and group-prompts-seedance.md. Drafts only. No code changed.

## 2026-12-03 15:34 baojun previs frames and camera lists saved (baojun previs chat)
- projects/baojun/structure/previs/: frames/S01 to S12 layout PNGs, beats 3 to 11 camera lists, picks.json, storyboard. Project files only. No code changed.

## 2026-12-03 15:31 baojun costume directions v2 and master sheet prompts (baojun previs chat)
- New files projects/baojun/bibles/costume-directions-v2.md and master-sheets-chatgpt-prompts.txt. 露娜 moves to 青金月白 silk per Grace's picks; master sheets use the four-view layout from kb/shenmei/templates.md. No code changed.

## 2026-12-03 02:38 露娜 fabric revision prompt for baojun (baojun previs chat)
- New file projects/baojun/bibles/costume-chatgpt-prompts-v3-luna-fabric.txt: keeps the 青金月白 colors and cut of luna_H_qingjin.png, changes only the cloth to silk (two versions). No code changed.

## 2026-12-03 02:26 露娜 costume prompt v2 for baojun (baojun previs chat)
- New file projects/baojun/bibles/costume-chatgpt-prompts-v2-luna.txt: three 露娜 colorways from kb palettes on one costume build (F11 five fields, F18 hair, F2 belt), with libai_A.png as the fabric reference. No code changed.

## 2026-12-03 01:47 Demand Research progress in view (ChatGPT)
- Show when Studio is waiting for approval, searching posts, checking relevance, collecting comments, or writing the report. Link to the report when it is ready.

## 2026-12-03 00:25 长风谣 re-timed to the song; beat map v3; second planner test (长风谣 production chat)
- projects/changfengyao/shots.yaml: times re-timed to the 36.8 s song from the released v11 (old times kept in comments). structure/beat-map.md v3: S08b rows, times matching shots.yaml, parser speed words only. In Studio: S06_v1 and S08b_v1 kept. Plan redrafted on the Cut tab (not approved). Results added to docs/specs/fight-wiring-2026-11-30/test-changfengyao-2026-12-03.md. No code changed.

## 2026-12-03 00:18 Auto-edit beat-map test on 长风谣 (长风谣 production chat)
- Drafted 长风谣's edit plan with the current planner (projects/changfengyao/edit/plan.md; not approved, nothing rendered). Report: docs/specs/fight-wiring-2026-11-30/test-changfengyao-2026-12-03.md (map read but not applied because shot times are 54.5 s against a 36.8 s song; direction "too slow" read as calm; dissolves on a fight). No code changed.

## 2026-12-02 23:52 Save a research report as a Video Idea (ChatGPT)
- Let reports save an unstarted idea with a link back to the study. Open research directly from unstarted ideas.

## 2026-12-02 23:30 长风谣 learnings promoted to lessons (长风谣 production chat)
- rules/lessons.yaml: L077 to L082 (reason for every fight move; references carry their FX and props, storyboards as references only; eyelines and action-before-errors review; weapon shapes and scabbard states; no place swaps inside one clip; prompts through the Seedance engineer card). L002 note: for fights L071 wins.
- kb/craft/action-principles.md rules 2 and 7 and Open; kb/craft/seedance-prompting.md Before sending; team/cards/script_supervisor.md and seedance_engineer.md. docs/specs/bible-wiring-2026-11-30/README.md: the wrong-project spend marked fixed. No bin/ code changed.

## 2026-12-02 19:44 Require an explicit project to authorize spend (ChatGPT)
- Require the project on estimates and confirmations. A mismatched request leaves the original confirmation available for its own project.

## 2026-12-02 19:43 Demand Research approval and evidence walkthrough (ChatGPT)
- Offer free planning at entry, protect unsaved search changes, disclose which provider credits a run uses, and tie each report and follow-up to its saved collection.

## 2026-12-02 19:40 Keep source sound through fight freezes (ChatGPT)
- Keep clip sound before and after a fight freeze while the song plays through the hold.

## 2026-12-02 19:35 Combine Fight Wiring speed and freeze cues (ChatGPT)
- Use a ramp and freeze together in one matching shot. Match repeated footage to its occurrence in the cut, and keep the existing effect budget.

## 2026-12-02 19:32 Restore normal speed from a cut note (ChatGPT)
- Restore a pinned speed-up when the same shot can make room for it. Keep the cut length and align later impacts to their source frames.

## 2026-12-02 19:29 Demand Research search refinement (ChatGPT)
- Make quick searches from the subject and named characters. Refine searches in the same study, keep previous reports and evidence, and require a fresh approval to collect again.

## 2026-12-02 19:23 Pinned impact notes (ChatGPT)
- Let cut notes remove or strengthen a particular measured hit when the shot length can be preserved.

## 2026-12-02 19:20 Demand Research plan preview (ChatGPT)
- Show the proposed search terms before the collection decision and explain how to recover an older failed study.

## 2026-12-02 19:19 震撼 pacing (ChatGPT)
- Speed up measured still stretches when there is enough clean footage in the same take to preserve shot length.

## 2026-12-02 19:18 Auto-edit approval regression (ChatGPT)
- Updated the copied-project test to keep the v12 render in history after a new plan is approved.

## 2026-12-02 19:14 Run Studio stills through signed-in Codex (ChatGPT)
- Added a background stills run, a staged workspace, and automatic filing of valid outputs for review. Kept the paste option and record missing stills in the job log if a run stops.

## 2026-12-02 19:09 Fight beat-map holds (ChatGPT)
- Apply a marked freeze within a continuous shot when the beat map matches the cut. Keep the surrounding phrases on their existing timing.

## 2026-12-02 19:08 震撼 planning and style limits (ChatGPT)
- Connect measured impacts to shot feelings and film direction. Respect style exclusions, reserve hold time inside the shot, and score the recipe as one effect per section.

## 2026-12-02 02:55 Demand Research source coverage (ChatGPT)
- Show posts and comments collected per platform. Label empty discovery as partial and preserve evidence from the other platform.

## 2026-12-02 02:52 Simpler Demand Research setup (ChatGPT)
- Added a visible platform picker and automatic search plans and cost estimates. Bounded the planner output and added a free quick search so a failed planning response doesn't leave an empty form.

## 2026-12-02 02:37 Demand Research workspace in Studio (ChatGPT)
- Added the app-wide workspace for briefs, search planning, capped TikTok and Instagram collection, saved reports and follow-up analysis. Preserved existing one-post readings in report history.

## 2026-12-02 02:16 Demand Research TikTok pilot (ChatGPT)
- Use the published search option, apply spend caps for pay-per-event Actors, and recover partial datasets from an existing run. The approved pilot kept four posts and bought no comments.

## 2026-12-02 02:01 Capped TikTok collection for Demand Research (ChatGPT)
- Added TikTok discovery, relevance assessment and bounded comment pulls. Share the Apify budget with Audience Check and preserve partial results and run IDs for recovery.

## 2026-12-02 01:43 Demand Research fixture workflow (ChatGPT)
- Run fixture report analysis and follow-ups from saved evidence. Record usage and prevent replays of an unconfirmed analysis request.

## 2026-12-02 01:25 Demand Research API transport (ChatGPT)
- Added an isolated Anthropic Messages client and private local key storage. Tested with a stand-in response and an ambiguous timeout.

## 2026-12-02 01:23 Demand Research study storage (ChatGPT)
- Save briefs, editable scope, fixed evidence samples, report revisions and idea links locally. Keep old evidence available through scope changes and prevent duplicate report writes on retry.

## 2026-12-02 01:02 Demand Research evidence foundation (ChatGPT)
- Incorporated Grace's Linear decisions. Added offline post selection and report validation, including sample summaries and a rule for recurring findings across creators.

## 2026-12-02 00:30 Group shots into one generation (Claude, creative chat)
- kb only, no code. New section in kb/craft/seedance-prompting.md, rule 10 in kb/craft/dialogue-scenes.md, lesson L076 (phase plan), "Generation groups" on the Seedance engineer and Cinematographer cards.

## 2026-12-02 00:10 Dialogue reference study: 长安有妖 (Claude, creative chat)
- kb only, no code. New kb/craft/dialogue-scenes.md (nine rules for dialogue 短剧), a timed case-of-the-week episode in kb/story/structure.md, card line_over_listener and a dialogue example on rack_focus in techniques.yaml, raw files in kb/craft/sources/narrative-refs/.
- Lesson L075 (trigger: module dialogue). Dialogue sections on the Showrunner, Cinematographer, Script supervisor, Seedance engineer, Editor and Copywriter cards; dialogue words added to the Script supervisor's forced_by.

## 2026-12-01 23:53 Demand Research technical spec (ChatGPT)
- Specified the standalone Demand Research workflow, provider budgets, resumable collection, evidence validation, and migration of saved readings. Kept Video Ideas within Projects.

## 2026-12-01 23:45 Demand Research design (ChatGPT)
- Scoped an app-wide Demand Research workspace for freeform ideas, capped source collection, and follow-up questions on saved evidence. Documented how existing Audience Check readings stay available.

## 2026-12-01 22:47 震撼 render effects (ChatGPT)
- Render explicit impact marks with a flash, punch, shake, a short hold, and a low hit when audio is enabled. Keep source audio in sync through the holds and count the holds in the cut timeline and beat fit.
- Include impact flashes in the opening-frame score check. Fix audio mapping for a single-clip montage.

## 2026-12-01 19:35 震撼 recipe measurement and grade (ChatGPT)
- Measure possible impact timings from local motion and brightness, separately from probable cuts. Cache the candidate times and strengths.
- Add the recipe’s hard-contrast film grade to the render engine for edits that specify it.

## 2026-12-01 19:12 Storyboard image intake (ChatGPT)
- Keep numbered storyboard images such as S09_hit1 and S09_hit2 separate when filing by filename. Show in CLI help how to use a fallback key for unrecognized names.

## 2026-12-01 19:10 Fight edit review (ChatGPT)
- Give the Editor the fight timing guide and timed beat-map rows in cut gate reviews. Keep the current reference rules in interactive Rooms. Flag retimed fight shots on the plan so they can be reviewed against the map.

## 2026-12-01 17:53 Fight beat-map timing (ChatGPT)
- Apply speed cues to individual spans of a shot when its fight beat map aligns with the current cut. Keep the shot boundaries and its effect budget intact, and show cues that need timing review in the plan.

## 2026-12-01 17:51 V08 Audience Check summary (ChatGPT)
- Summarized V08’s saved comments without a second pull. The reading now explains the café discussion, the address requests below the evidence threshold, and which parts of the Wudang question the comments cover.
- Recognize more Indonesian or Malay wording in informal comments and normalize accented text before estimating comment languages.

## 2026-12-01 03:30 Project-wide Room and Cut fixes (ChatGPT)
- Open the same project Room from any tab, with a removable tab or Cut version context and the same draft in the full Room. Add and remove listening seats from the existing roster.
- Let the Editor propose a timed trim or the removal of a supported effect. Studio checks the exact source version, builds only after the card is applied, and links the new cut for comparison.
- Save approved plans as editable cuts with the project shape and audio choices. Open older approved plans through the same Build button and keep the earlier edit when writing a replacement.
- Normalize montages that mix clip sound with a song. Read Chinese pacing cues and call out relationship direction in the plan.

## 2026-12-01 01:11 Audience reading and cut planning (ChatGPT)
- Show the subject, estimated comment languages, tone, top-liked comments, less-supported asks, and evidence for each part of the question. Warn about post fit before spending and summarise earlier readings from saved comments without a new pull.
- Start shots outside measured dead spans and use the strongest clean movement. Weight the legacy music allocation by planned shot times and motion.
- Add a reusable cut operation for an explicit timed trim. It validates the range, proposes the change, and renders a separate revision for comparison. The range controls and Room placement are pending the design walkthrough.

## 2026-12-01 00:50 Spec: 震撼 feel recipe in auto-edit (digital arts chat)

Wrote docs/specs/zhenhan-recipe-2026-12-01/README.md for the pipeline chat: 震撼 (燃, 爆, impact, epic) as a planner feeling that applies the seven-card bundle; engine keys `hits: [{at, strength}]` (impact frame, hit-stop, punch, shake, sub boom per hit) and a `film_hard` look; hit detection in measure.py; tests and an acceptance target against finish_pass.py; no new UI. Not started. Why: Grace, 00:41: "yes write up a spec."

## 2026-12-01 00:35 震撼 feel recipe filed: finishing pass for AI fight clips (digital arts chat)

kb/craft/editing.md section 7 (the recipe, why the edit has to do it, measurements, what the edit cannot fix, how it is triggered); techniques.yaml: new cards impact_frame, film_grain, sub_boom and 震撼 added to speed_ramp, punch_zoom, hit_stop, impact_burst, handheld (techniques.md regenerated, 91 cards); kb/craft/fx/finish_pass.py (the script); team/cards/editor.md points to the recipe. Open code ask for the pipeline chat, not started: let edit_plan read 震撼 (and 燃, 爆, impact, epic) as a feeling and apply cards as a bundle, with hits marked from frame-difference peaks; no new UI. Why: Grace, 00:26: "whoa what did you do in the edits? it looks much better"; 00:30: "do the kb update" and "I don't want to bloat the studio UI".

## 2026-12-01 00:13 Cut review browser test (ChatGPT)
- Show export progress under the selected cut and give the finished export a direct Open export for review button.
- Show the recorded gate status for approval so a changed file cannot still display an approval pass.

## 2026-11-30 21:47 Studio backlog fixes (ChatGPT)
- Keep the grove chase line of action in its automatic scene-sheet crop. The scene-sheet suite now uses frozen project fixtures.
- Stage source uploads before publishing, preserve the previous document, and write key project files atomically. Serialize take-ledger writes across Studio and its CLI.
- Reserve a video submission before calling the provider. Hold submissions with missing receipts for review and use the configured Dreamina credit rate for limits and accounting.
- Clear old S04, S07 and S02 stuck statuses in jiuweihu4. Fix negated camera-move warnings, add filename-first inbox filing, and bound the thumbnail hash cache.
- Restore isolated Dreamina CLI tests to their interpreter’s YAML installation and keep Jobs polling tests aligned with the Cut build and submission statuses.

## 2026-11-30 21:30 Spear fight reference R18: reverse-engineered prompt tested on Seedance 2.5 (digital arts chat)

Rebuilt @狐礼京-AICG's 22 s 长枪 fight as a 17-beat timed prompt and tested it on Dreamina Seedance 2.5 with the jiuweihu4 girl (638 credits): about 15 of 17 beats landed in order, her look held. ChatGPT's long-take prose prompt for the same video gave about 7 slow events and the wrong character. Filed: kb/craft/fight-prompts.md 11 (prompt, test, comparison), fight-rhythm.md R18, action-principles.md rules 5 and 8 plus one candidate, seedance-prompting.md (montage as timed beats; text must match the image; motion and transition weak spots); clip and contact sheet in kb/craft/sources/fight-refs/. Why: Grace, 20:44: "we need to try if it works first"; 21:17 ChatGPT's "quality was far less than claude"; 21:24 "yes" to filing.

## 2026-11-30 21:09 Audience Check Phase 2 (ChatGPT)
- Approve or edit a proposed test on the idea, preserve earlier work when changing the angle, and set ideas aside without losing their readings.
- Carry the approved test into the new project's file, its Room pin and Projects card. Save the publication date and record pass, fail or no read from actual counts.
- Surface a saved reading before requesting another paid pull of the same TikTok post.

## 2026-11-30 20:26 Audience Check Phase 1 (ChatGPT)
- Give each video idea a page for post lookup, spend approval, progress and the saved reading.
- Resume the same Apify run after restart, record the charge, and retry Research strategist analysis from anonymous comments.
- Verified the 武当 link on a live pull limited to ten comments and $0.05. Apify reported $0.00.

## 2026-11-30 19:30 Studio cut review and iteration (ChatGPT)
- Put the player first, with timed notes, a separate Make next version action, version comparison and saved review decisions.
- Run an Editor review for new renders when the Room is ready and require the exact rendered file to pass its export check, Editor review and Grace's approval before release.
- Limit peaks in the clip and song mix. Set the release destinations for 长风谣 to 小红书 and Instagram.

## 2026-11-30 18:57 Make Audience Check post entry clear (ChatGPT)
- Open the post form from its idea card with a visible Save post button and immediate guidance for TikTok short links.

## 2026-11-30 18:51 Find Audience Check after starting a project (ChatGPT)
- Give Projects a Video ideas shortcut and show Audience check on ideas that have already become projects.

## 2026-11-30 18:40 Project creation from ideas (ChatGPT)
- Suggest a valid folder name from the prefilled title. Quote project titles in YAML so colons and other punctuation survive creation, and show progress or a clear error in the dialog.

## 2026-11-30 18:31 Apify setup in Studio (ChatGPT)
- Add a masked token field that verifies account limits before saving. Strip Apify credentials from Room calls.

## 2026-11-30 18:26 Audience Check foundation (ChatGPT)
- Save a post and its purpose on the idea card. Add and test local comment cleanup, credit estimates, and evidence rules for the reading.

## 2026-11-30 18:20 Compact Cut plan and review (ChatGPT)
- Keep plan actions visible and fold direction, song, and plan details. Put collapsed scorecards and an explicit reviewed status beneath the edited video.

## 2026-11-30 18:13 Automatic Editor effect revisions (ChatGPT)
- The Editor can remove supported effects on the latest preview. Studio queues and scores a new round, retains the earlier preview, and records the successful change in the approved plan.

## 2026-11-30 18:08 Editor review below the Edited cut player (ChatGPT)
- Show the review action and its reply under the generated preview that the Editor will review.

## 2026-11-30 18:05 Cut scrolling and Editor review button (ChatGPT)
- Cut scrolls as one page. The latest round's Editor review button sits beside Watch preview.

## 2026-11-30 18:00 Editor review for preview rounds (ChatGPT)
- Save frame strips around joins and effects. Each round can send its strips to the Editor through an explicit review button and show a suggestion with its timestamp.

## 2026-11-30 17:55 Collapse the Edit plan panel (ChatGPT)
- Hide now leaves only the header. Preview results and warnings appear again when the panel is opened.

## 2026-11-30 17:51 Auto-cut preview scorecard (ChatGPT)
- Show score rows for each preview round in Cut. An explicit opening flash triggers one local revision. Missing footage and visual checks stay visible for review.

## 2026-11-30 17:48 Export check runs automatically (pipeline chat)
- bin/edittools.py, bin/autoedit.py, bin/ui.py, bin/ui.html: auto export check on the plan preview and on Build the cut; result shown on the card and under the Edited cut film; 16:9 release spec. Lgc.py check still works by hand (same code). Tests 9/9 new. Backup: _to_delete/auto-export-check-2026-11-30/.

## 2026-11-30 17:45 Song in the project folder is offered (pipeline chat)
- bin/autoedit.py: song_candidates also lists audio in the project folder. Why: changfengyao's song was never picked up, so the plan had no song. Tests 2/2 new. Backup: _to_delete/song-in-project-folder-2026-11-30/.

## 2026-11-30 17:42 Plan film follows the project's aspect (pipeline chat)
- bin/autoedit.py: frame_size(p) sets the plan's size (16:9 is 1920x1080). Why: the edited film came out 9:16 on a 16:9 project. Tests 5/5 new. Backup: _to_delete/plan-size-follows-aspect-2026-11-30/.

## 2026-11-30 17:36 Plan preview shows in the Edited cut panel (pipeline chat)
- bin/ui.py, bin/ui.html: the approved plan's preview film leads the Edited cut list; building message; auto reload when done. Tests 6/6 new, 7/7 edited-cut-only. Browser look not checked. Backup: _to_delete/edited-cut-plan-preview-2026-11-30/.

## 2026-11-30 17:35 Clip sound alongside the song (pipeline chat)
- bin/edit_engine.py: with keep_sound and a song, the montage join mixes clip sound with the song (song 80%). bin/autoedit.py + bin/ui.html: keep_clip_sound option on the Edit plan card, saved in edit/direction.yaml, applied when the preview is queued. Why: Grace wants fight effects with the music. Backup: _to_delete/clip-sound-with-song-2026-11-30/. Tests: new 3/3, edit_plan fixes 46/46, engine tests pass; browser look not checked. The Cut tab base render with a song is not changed.

## 2026-11-30 17:24 Edited cut panel is for edited films only (pipeline chat)
- bin/ui.py, bin/ui.html: reverses the 17:22 listing of clips-in-a-row builds; the Edited cut Build the cut refuses without an approved plan or edit file and points to the plan card. tests/test_edited_cut_only.py replaces test_edited_cuts_plain. Why: Grace wants the edited video; the clips in order already play on the right. Backup: _to_delete/build-cut-edited-only-2026-11-30/. Tests: 7/7; browser look not checked.

## 2026-11-30 17:22 Edited cut panel shows a plain Build the cut (pipeline chat)
- bin/ui.py: edited_cuts also lists ...-compile-both, -shots or -beats-vN.mp4 as "Clips in order, render N"; the Saved files list skips a .part render. bin/ui.html: the building label clears when the build ends. tests/test_edited_cuts_plain.py added. Why: Grace's build worked but the panel stayed empty. Backup: _to_delete/build-cut-show-2026-11-30/. Tests: test_edited_cuts_plain 7/7, test_drawer_fix 55/55, test_history; browser look not checked (no Playwright).

## 2026-11-30 17:18 Build the cut shows working or done (pipeline chat)
- bin/ui.html: while a render runs the Build the cut and Save as one mp4 buttons read "Building the cut… Ns" and are disabled; the Cut tab polls every 2 s, loads the film when the render finishes, and shows a failure reason under the Edited cut heading. Why: Grace could not tell if a build was done. Backup: _to_delete/build-cut-status-2026-11-30/. Tests: the state changes (idle, running, done, failed) were simulated in node; test_drawer_fix passes; the browser look was not checked (no Playwright in this VM).

## 2026-11-30 17:08 Clips open by default in the shot drawer (pipeline chat)
- bin/ui.html: a newly opened shot's drawer opens with Clips expanded when it has clips, and Clips is now the first section under the top block. Why: Grace reviews clips most and had to expand them every time. Backup: _to_delete/clips-open-2026-11-30/. Tests: test_drawer_fix 55/55; the browser tests need Playwright, which is not installed in this VM, so the look was not checked in a browser.

## 2026-11-30 17:05 长风谣 batch results; a wrong-project spend (长风谣 production chat)
- projects/changfengyao: S02, S03, S06, S06b, S07, S08, S10 v1 clips back (structure/batch-2026-11-30.md with first looks). S01 not made (logged submitted, never ran on Dreamina).
- projects/jiuweihu4: S01 sent by mistake (102 credits) when the server's current project flipped between estimate and spend. Logged in docs/specs/bible-wiring-2026-11-30/README.md as a priority fix. No code changed.

## 2026-11-30 16:55 长风谣 batch: prompts v2 for S01, S02, S03, S06, S06b, S07, S08, S10 (长风谣 production chat)
- projects/changfengyao/shots.yaml: motion_prompt rewritten through the Seedance engineer card for the eight shots with no clip (identity lines from the casting kit with sword drawn or sheathed per shot, 画质, colour jobs, camera anchor, timed beats, a reason for each move, guard); refs with Chinese notes so Dreamina's image labels match the 图片 numbers; road set ref dropped from clearing shots; S10 keeper_still S10_start_chain.png (S09_v2's last frame, L062). v1 prompts kept in notes. Numbering checked against videogen.dreamina_images. No code changed.

## 2026-11-30 16:47 Independent Studio windows (ChatGPT)
- Keep the selected project and tab in each window's URL. Use that project for reads, saves, uploads and media requests so switching projects in one window cannot redirect another window's work.

## 2026-11-30 16:30 S09 keeper chosen (长风谣 production chat)
- projects/changfengyao/shots.yaml S09: keeper_clip S09_v2 (option B), status clip_ready; takes.csv keeper yes. No code changed.

## 2026-11-30 16:30 S09 option A filed by hand (长风谣 production chat)
- projects/changfengyao/media/clips/S09_v3_seedance_dreamina.mp4 from the Dreamina canvas (Studio's job stayed stuck); takes.csv row added by hand. docs/specs/bible-wiring-2026-11-30/README.md: the missed-download finding. No code changed.

## 2026-11-30 16:24 Atomic jobs log and auto-cut preview (ChatGPT)
- Publish job updates atomically. Approving a plan queues a local preview with the selected song. Studio resumes unfinished previews on launch and shows their status in Cut.

## 2026-11-30 15:55 S09 options A and B sent (长风谣 production chat)
- projects/changfengyao: two ChatGPT key frames ingested (S09_optA_gpt1, S09_optB_gpt1; one-key ingest renamed by hand again); prompts in structure/S09-prompt-optA.txt and -optB.txt; both sent through Studio's estimate and spend path (85 credits each). shots.yaml S09 holds option B's prompt and refs. B is S09_v2; A still rendering. No code changed.

## 2026-11-30 15:52 Studio asset access and refresh cost (ChatGPT)
- Restrict browser file access to project assets and reuse loaded shots and still verdicts within a refresh.

## 2026-11-30 15:50 Cache scene YAML (ChatGPT)
- Blocking now uses the project YAML cache to reduce refresh time. Each caller receives its own copy for camera aspect overrides.

## 2026-11-30 15:30 Dreamina credit price (长风谣 production chat)
- rules/models.yaml dreamina usd_per_credit 0.0033 -> 0.0015: Grace bought 300,000 credits for $450. Studio's credit-to-dollar estimates and logged costs use it from now on; rows already in takes.csv keep their old dollar figures.

## 2026-11-30 15:27 Auto-edit fixes: no held frame under a dissolve (Lead engineer, digital arts chat)
- bin/edit_plan.py: where a clip has no spare picture for the overlap of a dissolve, the shot is shortened by the overlap and the card says so in one plain line; the held first frame is removed. tests/test_auto_edit_fixes.py updated (46 checks).

## 2026-11-30 15:00 S09 clip sent through Studio; bibles to the backlog (长风谣 production chat)
- projects/changfengyao/shots.yaml S09: keeper_still set to S09_start_gpt1.png (takes.csv keeper yes, Nov 28) so Studio sends it as the first frame. Clip sent from Studio's own estimate and spend path: 5 s, Seedance 2.0 on Dreamina, about 85 credits, start plus 8 references; Studio's prompt is the shot's motion_prompt v3 plus its sound line.
- docs/specs/bible-wiring-2026-11-30/README.md (new): character bibles in Studio, questions to study; three findings from this run (one-key ingest, the global current project, a false camera-move hint). No code changed.

## 2026-11-30 14:46 Auto-edit fixes 1 to 4 (Lead engineer, digital arts chat)
- bin/edit_plan.py: feelings read per character and all together (conflict = peak against quiet, raised as a review item, neutral move meanwhile); planner takes length from the shots' planned times (modes music, seconds, legacy); allowed() gate on the style's avoid list; direction table for calm; direction echo and mode line on the plan.
- bin/edit_engine.py: clamp_to_footage() cuts every montage piece back to its clip's real length in render, timeline and commands; map gets a `clamped` note. No-op when pieces are in range.
- bin/autoedit.py: passes music (project format is music_video) to the planner; card view carries mode line, direction echo, review items, offers, song length.
- bin/ui.py, bin/ui.html: review items in NEXT and on the plan card; one length ("About 19 s of picture"); direction echo; seconds instead of beats when there is no grid. Studio needs a restart to show them.
- tests/test_auto_edit_fixes.py (new, 45 checks); tests/test_edit_plan.py: the placeholder-grid check now checks the no-invented-grid behaviour.
- Backups: _to_delete/auto-edit-fixes-2026-11-30/. Progress: docs/specs/auto-edit-fixes-2026-11-30/progress.md.

## 2026-11-30 14:20 S09 prompt v3 through the Seedance engineer card (长风谣 production chat)
- projects/changfengyao/shots.yaml S09 motion_prompt v3: no slow motion asked of the model (L071), named moves, wind-up, move chain (L073), costume and signature lines from the casting kit (L013, L014), 画质 and colour jobs. Not sent. No code changed.

## 2026-11-30 14:10 Code review handoff for ChatGPT (digital arts chat, Lead engineer)

Added docs/reviews/code-review-handoff-2026-11-30.md: file paths, priorities, tests, rules and report format for an outside code review. Why: Grace is handing the Studio codebase to ChatGPT for review and wants no attachments and no new folders; its only output is docs/reviews/code-review-chatgpt-2026-11-30.md.

## 2026-11-30 14:05 S09 prompt v2 in shots.yaml (长风谣 production chat)
- projects/changfengyao/shots.yaml S09: refs now the five character and killer masters plus the three storyboard stills as references (road-A set ref dropped); motion_prompt v2 in timed beats; v1 kept in notes. Not sent. No code changed.

## 2026-11-30 13:55 S09 storyboard stills filed and checked (长风谣 production chat)
- media/stills: S09_hit1_gpt1, S09_hit2_gpt1, S09_hit3_gpt1, S09_hit3_gpt2 from ChatGPT; takes.csv rows fixed after a one-key ingest put all four under S09_hit1. structure/stills-check-2026-11-30-S09.md (new). media/qc/S09-storyboard-sheet.jpg and -faces.jpg.
- Corrections in the S09 outcome log, takes.csv and kb/craft/seedream-prompting.md: the 'extra sword' was a sheathed hilt in the back scabbard the master really wears; the fault is two swords at once. No code changed.

## 2026-11-30 13:30 S09 storyboard test logged (长风谣 production chat)
- projects/changfengyao/structure/S09-fight-draft-2026-11-30.md: outcome log (ChatGPT vs Seedream storyboard frames, picks, decisions, five candidates for kb, lessons and skills). takes.csv: six rows for the test stills.
- kb/craft/seedream-prompting.md: Dreamina free pass (1.5K, Unlimited on) and where Seedream is weak or strong for action stills. kb/craft/seedance-prompting.md: storyboard frames are references, not first or end frames. kb/craft/action-principles.md: rule 9 test started; eyeline candidate for rule 2.
- No bin/, rules/ or templates/ code changed; no lesson added yet (candidates listed in the outcome log).

## 2026-11-30 13:00 Audience check: first reading may be an AI series clip (digital arts chat)
- docs/specs/audience-check-2026-11-30/ ux-spec.md, tech-spec.md, README.md, alignment.md: Phase 1 acceptance no longer waits for the SIG-002 post link. No code changed.

## 2026-11-30 08:45 Audience check greenlit (digital arts chat)
- docs/specs/audience-check-2026-11-30/README.md: Grace approved the build; it is built in the pipeline chat. No code changed.

## 2026-11-30 08:30 Fight refs batch 3, Seedance prompting, kb index (长风谣 production chat)
- kb/craft/action-principles.md (new): nine rules for high-quality action, where each was seen, which seat uses which. kb/README.md (new): which file each seat opens at each gate, and how references become knowledge.
- kb/craft/fight-prompts.md: parts 4 to 10 (eight Douyin fight camera breakdowns, OCR'd), contents list. fight-rhythm.md: R10 to R17, new cards per phase. seedance-prompting.md (new, then batch 3 formats).
- kb/craft/techniques.yaml: 7 new cards (collision_lock, pair_center_track, body_parallel_truck, attack_path_follow, momentum_follow, reaction_follow, hit_stop); new tags anchor (16 cards) and phases (37 cards); aliases from the refs; wuxia lean allows the new cards; 6 sources. techniques.md regenerated (88 cards).
- rules/lessons.yaml L074 (camera anchor and the set's answer per hit). team/cards: fight sections for showrunner, creative director, production designer, script supervisor, editor; cinematographer and seedance engineer updated; seedance engineer card lists the five sources a prompt needs. team/roster.yaml: redundant kb_dirs removed from the seedance engineer; fight and prompt words added to the cinematographer's and seedance engineer's forced_by.
- kb/craft/sources/fight-refs/: eight clips (720 wide) with their OCR text.
- No bin/ code changed. Asks for the pipeline chat added to docs/specs/fight-wiring-2026-11-30/README.md (7, 8).

## 2026-11-30 07:45 Audience check spec folder for the backlog (digital arts chat)
- docs/specs/audience-check-2026-11-30/ (new): README.md, ux-spec.md v2, tech-spec.md v1.1, alignment.md, usability-review.md, placement-options.md, growth-input.md, review-of-ux-spec.md, review-of-tech-spec.md. Demand mining through Apify, on the idea card in Projects > Video ideas.
- For the pipeline chat, behind auto-edit Phases 3 and 4, fight wiring and perf. No bin/, rules/ or templates/ code changed.

## 2026-11-30 05:45 Fight prompt learnings made part of production (长风谣 production chat)
- rules/lessons.yaml L073 (module fight): write fight phrases as timed prompts by kb/craft/fight-prompts.md.
- team/roster.yaml: Seedance engineer may read kb/craft; team/cards/seedance_engineer.md reads fight-prompts.md and the deck's prompt examples.
- kb/craft/fight-rhythm.md: produce gate line, L070 to L073, Grace's word on the AI set.
- No bin/ code changed.

## 2026-11-30 05:37 Grace likes fight prompt test 1 (长风谣 production chat)
- kb/craft/fight-prompts.md: her verdict on test 1 in the test log.

## 2026-11-30 05:15 Fight prompt test 1 (长风谣 production chat)
- Dreamina web (Grace's Chrome): 月下无限连招 舞剑篇 adapted for the 长风谣 swordswoman, Seedance 2.0, 15 s, 255 credits. Result and adapted prompt in kb/craft/fight-prompts.md; sheets in kb/craft/sources/fight-refs/; test row in projects/changfengyao/takes.csv (type test, not counted toward the cap); fight-rhythm.md prompt section updated.
- No bin/ code changed.

## 2026-11-30 05:05 Second fight-refs study: AI fight prompts (长风谣 production chat)
- kb/craft/fight-prompts.md (new): 月下无限连招 舞剑篇 and 战斗篇 (Seedance 2.5) and 高速追踪长镜头, word for word, with the anatomy and a test log. kb/craft/README.md row.
- kb/craft/fight-rhythm.md: R6 to R9 (AI clips), rule 9 (one colour per energy), "Writing a fight prompt", 起势 under 1 s in a prompt.
- kb/craft/techniques.yaml: prompt examples on dive, fpv, occlusion_cut, impact_burst; sources aigczyb, xiaowang. techniques.md regenerated.
- kb/craft/sources/fight-refs/: four clips (cropped), sheets and the 第416集 screenshot.
- No bin/ code changed.

## 2026-11-30 04:54 Cut tab: the edited cut player (pipeline chat)
- The film after the edits, by version, beside "Clips in order"; segment strip and effect dots from the edit file. Why: Grace, 03:46 (show the final version after the edits). Restart Studio from the Dock if it did not reload by itself.

## 2026-11-30 04:53 Engine: whole-cut look (pipeline chat)
- `grade: {look: teal_gold}` or a named look or a filter string; the Cut tab's Look menu has teal and gold. Why: Grace, 03:57 (the lab's full colour look into Studio).

## 2026-11-30 04:52 Engine: zoom-blur burst (pipeline chat)
- `burst: {at, tau, amount}` on a segment. Why: Grace, 03:57 (the lab's burst into Studio).

## 2026-11-30 04:51 Engine: ink bleed join (pipeline chat)
- `xfade_type: ink` on the incoming segment. Why: Grace, 03:57 (the lab's ink join into Studio).

## 2026-11-30 04:45 长风谣 small bursts planned (长风谣 production chat)
- projects/changfengyao/structure/beat-map.md: small edit-overlay bursts table (Grace yes, 04:42). No code.

## 2026-11-30 04:40 First fight-refs study (长风谣 production chat)
- kb/craft/sources/fight-refs/: five 燕云十六声 clips Grace sent (cropped to the video, 30 fps), a frame sheet each, a TikTok context image. None is AI video (game trailer, gameplay, live action).
- kb/craft/fight-rhythm.md: two fight modes (cut montage, scale take), phase timings from the refs, rule 3 changed (hits follow the action, not the beat grid), rules 7 and 8 new, study table filled. fight-refs README: no text files, Grace says in chat what she likes.
- kb/craft/techniques.yaml: new card impact_burst; calligraphy_text and long_take get the refs; wuxia lean allows impact_burst, calligraphy_text, long_take; source fightrefs. techniques.md regenerated (81 cards).
- No bin/ code changed.

## 2026-11-30 04:23 Grace: the jiuweihu3 remake is better (jiuweihu4 production chat)
- techniques.yaml: seven moves marked tried in 仙侠; editing.md edit log row.

## 2026-11-30 04:20 Fight references wired into production (长风谣 production chat)
- kb/craft/fight-rhythm.md (new, seed): 锣鼓 phases, timing, phrase rules, deck cards per phase, study log. kb/craft/sources/fight-refs/README.md (drop folder). kb/craft/README.md row.
- rules/lessons.yaml L070 to L072, trigger {module: fight}. projects/changfengyao/project.yaml: fight module. team/cards editor.md and cinematographer.md read fight-rhythm.md on fight projects.
- No bin/ code changed. Code asks for the pipeline chat: docs/specs/fight-wiring-2026-11-30/README.md.

## 2026-11-30 04:11 jiuweihu3 lab remake through the edit pipeline (jiuweihu4 production chat)
- projects/jiuweihu3: montage-v4-lab.mp4, structure/remake-v4-lab.py, structure/montage-v4-resolved.json.

## 2026-11-30 03:57 Grace likes jiuweihu4 v13 (jiuweihu4 production chat)
- techniques.yaml: ten moves marked tried in 仙侠 with her verdict; editing.md edit log row.

## 2026-11-30 03:50 jiuweihu4 v13 lab remake (jiuweihu4 production chat)
- projects/jiuweihu4: montage-v13-lab.mp4, structure/remake-v13-lab.py, structure/montage-v13-resolved.json; note in docs/specs/auto-edit-2026-11-29/progress.md.

## 2026-11-30 03:47 Auto-edit: joint test of the plan card (pipeline chat)
- Screenshots in docs/usability/auto-edit-2026-11-29/; small fixes to the card's words and the song curve.

## 2026-11-30 03:43 Auto-edit Phase 2: song, measures, repair pass, plan card, inbox (pipeline chat, Lead engineer)
- bin/song.py, measure.py, edit_repair.py, edit_plan.py, autoedit.py; /api/song and /api/edit/*; the plan card on the Cut tab.
- jiuweihu4 with its song: 136 bpm; repairs S02 (her drop from the sky) and S05_v1 (figures slide out); no hook; the ride on 15.1 to 21.3 s.
- Videos dropped in media/inbox are filed as takes by name (jiuweihu4_S02.mp4 becomes an S02 take). Restart Studio from the Dock to load it.

## 2026-11-30 03:18 Music video reference study (jiuweihu4 production chat)
- kb/craft/mv-edit-study-2026-11-30.md; 7 deck cards; editing.md planner rules; auto-edit spec 4.1 (R18 lyrics) and tech spec.

## 2026-11-30 03:08 Auto-edit Phase 1: one engine, one edit file (pipeline chat, Lead engineer)
- bin/edit_engine.py renders every cut (compile, lgc.py render, tools/montage.py); bin/edit_model.py reads, writes and migrates edit/edit.yaml.
- Same frames as before: jiuweihu4 v11 and v12 commands identical to montage.py's; the Cut tab's settings frame for frame (tests/test_edit_engine.py, 42 checks).
- lgc.py render: cuts are straight cuts now (it blended 0.04 s at each); edittools.op_spans matches. Restart Studio from the Dock to load it.

## 2026-11-30 02:32 Auto-edit: cross review of the tech spec (pipeline chat)
- docs/specs/auto-edit-2026-11-29/review-of-tech-spec.md (12 items), answers in tech-spec.md section 10; progress.md.

## 2026-11-30 02:03 Auto-edit spec ready for build (jiuweihu4 production chat; build belongs to the pipeline chat)
- docs/specs/auto-edit-2026-11-29: ux-spec v4, tech-spec.md, README.md. kb/craft/editing.md: the edit, in order.

## 2026-11-30 01:49 Montage: crossfade joins, song under the cut, --spec (jiuweihu4 production chat)
- tools/montage.py: `xfade_in`/`xfade_type`, `audio`/`audio_offset`, `--spec`.

## 2026-11-30 01:23 Lessons from TikTok's autocut (jiuweihu4 production chat)
- techniques.yaml: shape_dissolve, light_leak, mirror_split; 仙侠 avoids mirror_split. Spec R14 raised to Must.

## 2026-11-30 00:53 Repair pass in the edit process (jiuweihu4 production chat)
- kb/craft/editing.md 0b; techniques.yaml flaws, repairs, 3 repair cards; tools/techniques.py `repair`; auto-edit spec v3 (R18 to R20) and dryrun-jiuweihu4.md.

## 2026-11-30 00:40 Montage: freeze and light wipe; --out fix (jiuweihu4 production chat, auto-edit dry run)
- tools/montage.py: `freeze`, `light_wipe_out`, `light_wipe_in`; `--out` name gets .mp4.

## 2026-11-30 · New KB learnings wired to seats (Grace's yes, 03:41)

- Cinematographer card: read `kb/craft/composition.md` at the plan gate (sets and light sections).
- Production designer card: run the Realism check in `kb/shenmei/templates.md` on every master (moved there from `craft/faces.md`).
- Creative director card: write a film or world look as relationships, draft with templates.md 电影风格复刻, reproduce then transfer.
- Showrunner: new `kb/story/` folder (`structure.md`, moved from `craft/story.md`); roster `kb_dirs: [story]`; card read list.
- Auto-edit planner rule 14 in `docs/specs/auto-edit-2026-11-29/ux-spec.md`: one shot, one state; say each thing once and end once. Not yet in code.

## 2026-11-29 23:18 Auto-edit Cut tab: requirements and review (jiuweihu4 production chat; build belongs to the pipeline chat)
- docs/specs/auto-edit-2026-11-29/ux-spec.md (v2) and review-of-ux-spec.md. Spec only; no code changed.

## 2026-11-29 23:12 Perf 8: tests on a frozen copy, no links, loud browser checks (Lead engineer, Product designer, UX researcher)

- Frozen copy tests/fixtures/projects-2026-11-29/ (make_frozen.py); 8 suites read it. Why: 9 checks failed on Grace's live data.
- No symlinks in any test copy. Browser checks fail loudly unless LGC_SKIP_BROWSER=1.
- test_drawer_steps 44/50 to 50/50, test_stillscheck 41/43 to 43/43; test_autofix 30 s to 5 s. Still failing: test_scenesheet changfengyao axis (a real bug in grove_chase_1's sheet). Tests only: no restart.

## 2026-11-29 23:06 Style leans seeded from research (jiuweihu4 production chat)
- kb/craft/techniques.yaml: 仙侠, 武侠 and modern leans (prefer, allow, avoid, rules, evidence, sources); new cards jump_cut and cut_on_action.
- tools/techniques.py: checks lean card ids and sources; renders the leans with their rules and evidence.

## 2026-11-29 23:03 Perf 6 and 7: warm start, dead code out (Lead engineer, Product designer, UX researcher)

- Projects read once at start in the background. Removed ui._models, ui._md_card, lgc.next_action_by_gates, room.forced_seats (never called).
- Backup _to_delete/perf-2026-11-29/step6-7-warm-deadcode/. ui.py, lgc.py, room.py changed: restart Studio from the Dock.

## 2026-11-29 23:00 Perf 5: other projects' generating clips are checked too (Lead engineer, Product designer, UX researcher)

- Collector: open project every 20 s, others with clips generating every 2 min. /api/jobs others; Jobs button and tab name them by title. Why: changfengyao S04/S05 generating for a day.
- test_perf: 9 more checks. Backup _to_delete/perf-2026-11-29/step5-other-jobs/. ui.py changed: restart Studio from the Dock.

## 2026-11-29 22:57 Perf 4: hidden tabs poll less (Lead engineer, Product designer, UX researcher)

- fp 3 s in front, 30 s hidden; jobs 60 s hidden; Room 30 s hidden; catch-up poll when the tab comes back. Same rates in front.
- test_perf: 6 static checks of ui.html plus node --check. Backup _to_delete/perf-2026-11-29/step4-polling/. ui.html only: reload the page (the restart for fixes 1 to 3 covers it).

## 2026-11-29 22:56 Perf 3: thumbnails keyed by the picture, kept by the browser (Lead engineer, Product designer, UX researcher)

- /thumb: one project load, sha1 key (old keys reused), atomic write, ETag + no-cache so re-renders get 304s. Why: re-downloads and date-change misses (baseline.md).
- test_perf: 8 more checks over HTTP (ETag, 304, date change keeps, new picture new ETag, outside file refused, old key reused, /file unchanged). Backup _to_delete/perf-2026-11-29/step3-thumbs/. ui.py changed: restart Studio from the Dock.

## 2026-11-29 22:53 Perf 2: parse cache for YAML and CSV (Lead engineer, Product designer, UX researcher)

- lgc.yload and lgc.read_csv: each file parsed once per version, copies handed out. state 202 to 60 ms warm, Projects menu 720 to about 35 ms, fp 30 to 5 ms. Same JSON as before.
- test_perf: 6 more checks (copies, same-size edit with an old date, csv, missing file). Backup _to_delete/perf-2026-11-29/step2-parse-cache/. lgc.py and ui.py changed: restart Studio from the Dock.

## 2026-11-29 22:51 Technique deck: camera and edit moves deduped into one deck (jiuweihu4 production chat)
- kb/craft/techniques.yaml (new): 59 cards from the six camera lists, editing.md and the montage tool; every alias and prompt example kept; style leans as drafts.
- tools/techniques.py (new): checks the deck (no name on two cards), writes kb/craft/techniques.md, `find`, `plan` and `edit` views.
- kb/craft/camera-moves.md now holds rules, prompt order, speed words, lens table, shot sizes and the test log; the lists moved to the deck. README, editing.md, Cinematographer and Editor cards point to the deck.

## 2026-11-29 22:49 Perf 1: no page reloads from Studio's own caches (Lead engineer, Product designer, UX researcher)

- fingerprint() skips dot entries (.thumbs, .jobs.lock, .DS_Store). Why: each new thumbnail and each collect reloaded every tab (docs/specs/perf-2026-11-29/baseline.md).
- New tests/test_perf.py (7 checks; the old code fails 3). Backup _to_delete/perf-2026-11-29/step1-fingerprint/. ui.py changed: restart Studio from the Dock.

## 2026-11-29 21:00 Montage tool, step print, edit plan gate, clip analysis (jiuweihu4 production chat)
- tools/montage.py (new): montage renderer from projects/<id>/montage.yaml (speed pieces, zoom, punch, shake, whip, flash, colour split, reverse, step_print); MONTAGE_PRESET and MONTAGE_CRF env vars for fast final renders.
- tools/analyze.py (new): layer 1 of the automated edit loop; measures clips into media/qc/material.json (motion, camera move, dead stretches, peaks, occlusions, colour, match cuts).
- bin/lgc.py: edit gate NEXT asks the Editor for structure/edit-plan.md, then Grace's approval (its last line), before the cut.
- kb/craft/editing.md section 0 (edit plan) and edit log; team/cards/editor.md first job at the edit gate.

## 2026-11-28 19:30 Room cards, drawer fixes, what is sent, stills-check freshness, clip length, stuck jobs (Product designer, UX researcher, Lead engineer)

- Room cards: seats' proposals become cards Grace applies, undoes or dismisses; make cards open the usual cost windows. New bin/roomapply.py; room.py, ui.py, ui.html, team/house-rules.md. Why: Grace 01:22 and 01:47, nothing happened after "this is a proposal".
- Shot drawer: START/END tags, the kept clip framed as a video with undo, Use as start/end on any still, Start only with undo, the morph hint, Make another take in Clips, Sends line and thumbnails in the windows, Sent with on clip cards, masters and why. Why: Grace 01:59, 02:07, 02:14, 02:21.
- Dreamina reference mode: start + masters, no end; labels built from the upload list; creature and group master words (bin/masterroles.py). Why: Grace 02:17, labels off by one.
- Stills checks: manifest with sha1, version names, current-still verdicts, name order; auto-fix the same. Why: Grace 01:59 false "newer still"; jiuweihu4 S02 REDO from the dropped gpt1.
- Clip length: next whole second up (10 s stays 10 s). Why: 10 and 12 s shots went as 11 and 13 s.
- Stuck jobs: errors are shown and logged with the raw reply; past the provider's limit a job is stuck with Check again and Mark as failed. Why: Grace 12:34, "2 generating" for 10 hours.
- Specs and reviews: docs/specs/room-apply-2026-11-28/. Tests: new tests/test_room_apply.py, tests/test_drawer_fix.py; updated test_chain_end, test_drawer_steps, test_stillscheck, test_autofix (test data pinned in their copies: live projects changed while they ran). Backups: _to_delete/room-apply-2026-11-28/. ui.py, room.py, lgc.py, videogen.py and the other .py files changed: restart Studio from the Dock.

## 2026-11-28 02:25 Start only: no end frames on Dreamina shots
- End frames cleared on the not-yet-kept shots of jiuweihu4 and changfengyao; Dreamina gets start + masters. Why: Grace 02:10-02:17. Backup no-end-frames-2026-11-28.

## 2026-11-28 02:15 jiuweihu4 S05 start from the end still
- S05 start = S05_end_gpt1, no end frame, crane down and push in. Why: Grace 02:07, v1 morphed between mismatched stills.

## 2026-11-28 02:15 jiuweihu4 kb camera moves + cinematic look
- S02 to S11 rebuilt from kb/craft/camera-moves.md; S07 is the peak move. Why: Grace 01:54.

## 2026-11-28 02:05 jiuweihu4 phased motion prompts
- S02 to S11 prompts in timed phases for the longer shots. Why: Grace 01:54.

## 2026-11-28 02:00 jiuweihu4 longer shots (85 s)
- Shot lengths 5 to 12 s, target 85 s. Why: Grace 01:52, room for the camera moves. Backup longer-shots-2026-11-28.

## 2026-11-28 01:55 jiuweihu4 untested camera moves in the motion prompts
- S04 rack focus, S05 arc-in rise, S07 banking arc, S08 breathing push-pull; marked untested with what to watch. Why: Grace in the Room 01:47. Backup _to_delete/s02-leap-2026-11-28/shots-before-moves.yaml.

## 2026-11-28 01:50 Untested moves welcome; kb reading in production rooms
- Cinematographer card + house rules: untested moves are welcome (label, say what to watch, never a reason not to try). CD, Cinematographer, Production designer read the kb before craft advice in production rooms and name the file; other kb seats use it in planning stages. Seat time-out 180 s. Why: Grace 01:41-01:45. Backup kb-untested-2026-11-28.

## 2026-11-28 01:45 Room on call; jiuweihu4 S02 leap
- Production rooms listen with Creative director + Producer (+ chair); Growth, Monetization, R&D lead on call by topic words; `business` preset keeps the five. Why: Grace, 01:29/01:31, they were noise in production rooms. Backup oncall-2026-11-28.
- jiuweihu4 S02 rewritten as the follow of her leaping across the lotus path (c02_follow). Why: Grace in the Room 01:11/01:22. Backup s02-leap-2026-11-28.

## 2026-11-28 01:28 The shot drawer closes on other tabs; the Room's thinking chips stay above the composer (Lead engineer)

Grace, 01:12, two bugs. (1) With a shot open on Shots she switched to Room, and the drawer (720 px, `#drawer.on`, `body.dopen`) sat over the Room's right side panel and squeezed the tab. (2) While seats were thinking, the `.rthink` chips were cut by the composer's top border and the "Next: ..." chip sat under the attach button. Rollback copy: `lolitagc/_to_delete/autofix-2026-11-28/bin/ui.html` (it is also from before the auto-fix lines below, so put back only the two parts named here, or remove both entries).
- `bin/ui.html`, `tab()`: new `DRAWER_TABS = ["shots"]`; switching to any other tab calls `closeDrawer()` (Beats already opens a drawer by switching to Shots first). Coming back to Shots does not reopen it until a card is clicked.
- `bin/ui.html`, Room CSS: `.rthink` and `.rcomp` are `flex: none`, so the chip row keeps its natural height in the `.rchat` column and wraps; chips are inline-flex with a line height. Cause: `.rthink` had `min-height: 4px` and could shrink to 4 px when the window is short (Chrome at 160%), worse with the 17 px Room text block of Nov 27.
- Tests: new `tests/test_ui_tabs.py` (53 checks, headless Chromium at 1890x1060 and 1890x560 at 1.6x, 1181x560 at 1.6x and 1512x793; a shot open, then Room, Cut, Story, Jobs: `#drawer` not `.on`, no element of `#tab-room` meets the drawer's rect, the side panel inside the window; 40 bubbles and a faked thinking turn: no chip below the composer's top or on the attach button, Room text 17 px). Against the old page it fails both bugs (10 drawer checks; chips under the composer at 1181x560). Screenshots: `docs/usability/tabs-2026-11-28/`.
- Needs: reload the Studio tab (only ui.html changed here; the auto-fix entry below needs a restart).

## 2026-11-28 01:20 Auto-fix inside the stills check: FIX and REDO stills to Atlas, checked again, up to $1.00 a run (Lead engineer)

Grace approved at 00:53 (relayed by the chair): auto-fix built into the stills check, up to $1 per run through Atlas, inside each project's budget cap, for every project. Rollback copies of every changed file, as they were before: `lolitagc/_to_delete/autofix-2026-11-28/` (`bin/*` to `pipeline/bin/`, `team/*` to `pipeline/team/` (lead_engineer.md to `team/cards/`), `docs/*` to `pipeline/docs/`, `CHANGELOG.md` to `pipeline/`, `tests/*` to `pipeline/tests/`; delete `bin/autofix.py`, `tests/test_autofix.py` and `tests/test_ui_tabs.py`; then click Studio in the Dock).
- Flow (`bin/stillscheck.py run_autofix`, new `bin/autofix.py`): Run stills check as before and save the check file. Then each FIX still goes to Atlas Flare (`atlas_flare`, $0.044, the existing `lgc.py frames --fix` path, now with `--fix-ref` for the references the check names) as an edit with the check's fix line; each REDO gets a fresh still from the shot's card through `lgc.py frames` (approved masters and layout guide, as today). New stills are filed as candidates (keeper not set), logged in takes.csv (counted against the budget) and jobs.jsonl (with `autofix: {round}`), and Claude checks only those stills again (`run(items=...)`, a new check file each time, never overwritten). At most 2 rounds per shot (`team/settings.yaml autofix.rounds`); a shot still FIX or REDO after that is "stuck after 2 tries" with the check's reason.
- Spend: before every request the run's total plus $0.044 is checked against `autofix.max_usd` ($1.00) and the project's budget left (cap minus spend minus pending jobs; a $0 or unset cap means no paid stills); if either would pass, the run stops: "Auto-fix paused at $X: approve more?". "Approve up to $1.00 more" in the stills-check window (`POST /api/autofix_continue`) carries the paused run on from all its check files; rounds already used still count. `lgc.py frames` also refuses above the budget, as before. Never OpenAI direct: the model is `atlas_flare` (an OpenAI model in settings is refused); only a project's own `autofix_still_model` in project.yaml can name another.
- Never: approve, change shots.yaml, make clips. A row the check marks "needs Grace" (a story or design choice, like the S11 tree) is not sent; it goes to Grace with the reason. An end still whose start is being fixed waits (L021) and is checked again beside the fixed start. A still of Grace's that is newer than the check wins: it is checked again and not auto-fixed in that round; one still in the inbox stops that shot with "file it". No Atlas key: the check runs and nothing is sent.
- `team/stills-check-method.md`: "needs Grace", and a fenced `autofix` block with one line per FIX or REDO row: `S01 end | FIX | auto | media/stills/S01_end_gpt1.png; masters/... | Edit this image: ...`. `team/settings.yaml`: `autofix: {enabled, max_usd: 1.00, rounds: 2, still_model: atlas_flare}`.
- Studio: the stills-check window says "Auto-fix: up to $1.00 via Atlas ($0.044 a still), 2 rounds" (with a note when there is no Atlas key or no budget) and offers a paused run's "approve more"; the Jobs line shows the round and "free check + $0.13 auto-fix (Atlas)"; the drawer's Next line says "Auto-fixing (round 1 of 2): ...", "Stuck after 2 tries: <reason>", "Needs you: <reason>" or "Auto-fix paused at $X: approve more?" (state in `structure/autofix.json`; a newer still of Grace's clears stuck). The header's Run stills check button also shows for a paused run. No new alerts. `bin/images.py`: `LGC_ATLAS_BASE_URL` and `LGC_ATLAS_POLL_S` in the process environment (tests only) point Atlas at a stand-in.
- First real run, at most: $1.00 (22 stills at $0.044), and never more than the project's budget left; tonight jiuweihu4 has $9.66 left of $10. Claude's checks run on Grace's plan (free); each round adds one more check of only the new stills.
- Tests: new `tests/test_autofix.py` (58 checks, stand-in claude and a stand-in Atlas server on 127.0.0.1: parse; config refuses OpenAI; the window line; a full run with 6 stills in 2 rounds, $0.26, S06 stuck, S11 for Grace, S04's end after its start, the check's references uploaded after the still, no OpenAI call, takes.csv and jobs.jsonl, nothing approved and shots.yaml unchanged, three check files, re-checks of only the new stills; the drawer lines in node; Grace's newer still clears stuck; the $0.10 limit pauses at $0.09 and "approve more" finishes; a $0 cap sends nothing; $0.05 left sends one; no Atlas key; Grace's newer still wins and an inbox still stops the shot). No real Claude or Atlas call.
- Needs: restart Studio (click Studio in the Dock): `bin/ui.py`, `bin/stillscheck.py`, `bin/images.py`, `bin/lgc.py` changed and `bin/autofix.py` is new.

## 2026-11-28 01:12 Test copies never link stills, inbox images or masters to the real project (Lead engineer)

What happened: the test suites copy real projects into a temp folder and link files over 2 MB instead of copying them. A test that writes or touches such a file changes the real one. At 01:09 `tests/test_chain_end.py` (mine, from the 00:58 change) copied S09_end_gpt1.png onto `S11_end_gpt2.png` in its copy, which by then was a link to Grace's new `projects/jiuweihu4/media/stills/S11_end_gpt2.png` (filed at 00:59 from the inbox, approved as S11's end at 01:03). That real file now holds S09_end_gpt1.png's picture (same md5). The test runs (mine and `test_drawer_steps.py`) also set the dates of jiuweihu4's real stills back by `os.utime` through the links. No other content was written: `S04_start_gpt2.png` and the other approved stills are intact. S11's real end still has to be made or downloaded again (the ChatGPT chat that made it still has it); until then `review.yaml` names a file that shows S09's end.
- `tests/test_*.py` (8 suites): a big file is linked only when it is not under `stills`, `inbox` or `masters`; those are always copied, so a test can only change its copy. `tests/test_autofix.py` and `tests/test_ui_tabs.py` copy everything. `tests/test_autofix.py` checks that no file in its copy is a link.
- `tests/test_chain_end.py`, `tests/test_drawer_steps.py`, `tests/test_stillscheck.py`: `pin_fresh()` takes approvals and keeper marks out of the copy's review.yaml and takes.csv, because Grace was approving jiuweihu4 stills while the suites ran and their expectations assume "nothing approved yet". `test_chain_end` names its new still S11_end_gpt9.png.
- `team/cards/lead_engineer.md`: a test never writes, moves or touches a file through a link into a real project.

## 2026-11-28 00:58 A chained shot's end still made from another shot's end still is asked for again; the change history (Lead engineer)

Grace, 00:43: "have the lead engineer log all the changes we've been doing... reasons for the changes, and log history so we have something to reference later." And jiuweihu4 S11 became a CHAIN shot at 00:50 (its end still to be made from S09's end still), after which NEXT no longer listed "S11 end", because the 00:40 change left chained shots out of every stills request. Rollback copies of every changed file, as they were before: `lolitagc/_to_delete/chain-end-2026-11-28/` (`bin/*` to `pipeline/bin/`, `CHANGELOG.md` to `pipeline/`, `docs/*` to `pipeline/docs/`, `team/house-rules.md` to `pipeline/team/`, `team/lead_engineer.md` to `pipeline/team/cards/`, `tests/test_drawer_steps.py` to `pipeline/tests/`; delete `docs/HISTORY.md`, `tests/test_chain_end.py` and `tests/test_history.py`; then click Studio in the Dock). `reorder.py` there is the script that reordered this file.
- Rule: a chained shot never asks for a start still. When its end_frame names an end still (`S11_end.png: ...`) and says it is made from another shot's end still ("made from the S09 end still", "made from S09 approved end still"), that end still is asked for at once, whether or not the chained start is approved, and is made from that shot's approved end still. A chained shot whose end_frame says no such thing waits for its start as before (changfengyao S10 is unchanged: its end is described, not named).
- `bin/lgc.py`: new `end_from(s, shots)` and `chain_end_state(s, shots, files, verdict, rejected)` -> make (no end still, or only ones older than a FIX or REDO verdict), check (one no current stills check covers), pick (covered). NEXT: "ChatGPT: make stills: S11 end (made from S09's end still, once that is approved)", and "(made from S09's approved end still)" once it is; a new S11 end still goes to "Claude: stills check for S11", then "You: approve stills for S11". The S11 REDO on the old blossom-tree stills now means "remake the end", never a start fix.
- `bin/stillsjob.py`: the end still of such a shot attaches S09's approved end still first ("the last image of the shot just before this one: this image is made from it ..."); with S09's end not approved it is left out with that reason. `bin/images.py` (`frame_plan`, the frames window and `lgc.py frames`): the same first reference and "Make this END frame from the first attached image ...". `bin/stillscheck.py` (`due`): such a shot is due with only its end stills. `bin/ui.py` state: `end_from`, `end_from_file`, `end_state`, and `check_needed` for that end still. `bin/ui.html`: the ChatGPT job window offers `S11_end` under end stills ("made from S09's approved end still", ticked; or "made from S09's end still: approve that first", not ticked) and maps a chained shot's FIX or REDO to its end still; the drawer's Next line adds "Its end still can be made now, from S09's approved end still." (or waits for the stills check, or "Pick its end frame below."); End frame via API is enabled by S09's approved end still.
- Found while testing: jiuweihu4 writes each shot's emotion as one line ("awe, scale"), and `stillsjob.written_card`, `images.shot_prompt` and `images.shot_ref_ids` expected a dict, so the ChatGPT job and API stills crashed on any jiuweihu4 shot without a kit card. A plain line now becomes "Feeling: ..." and gives no master names.
- History: new `docs/HISTORY.md`, one row per change, newest first (date and time, area, what, why, files, backup folder), from this file, `docs/CHANGELOG.md`, `docs/DECISIONS.md`, `docs/TECHNICAL.md` and the backup folders and `.bak` files; "reason not recorded" where nothing says why. This file reordered newest first: a pure reorder (the sorted non-blank lines before and after are identical, 440 lines, 95 entries; blank lines 115 and 115), plus the pointer line at the top and this entry. `team/house-rules.md` and `team/cards/lead_engineer.md`: "Every change gets logged". New `tests/test_history.py`.
- Tests: new `tests/test_chain_end.py` (49 checks) and `tests/test_history.py`; all suites pass: test_chain_end 49, test_drawer_steps 74, test_stillscheck 42, test_slice1 100, test_truth 138, test_room 194, test_scenesheet 156, test_stillsjob 52, test_shelves 52, test_dreamina 45, test_openai 60. No paid call, no Claude call.
- Seen in the real project: a new `media/inbox/S11_end.png` landed at 00:44 (not the filed S11_end_gpt1.png); once it is filed, NEXT moves S11 to the stills check.
- Needs: restart Studio (click Studio in the Dock): `bin/lgc.py` and `bin/ui.py` changed.

## 2026-11-28 00:50 Stills check decisions
- jiuweihu4 S11 is now a CHAIN shot from the kept S09 take (S09 join CHAIN); S11 end to be made from S09_end; motion prompt says gold leaves, not petals (the S11 stills showed a blossom tree, not the 扶桑). changfengyao S07 camera static -> slow pull back so S07_end_gpt2 matches; its stills-check row changed to KEEP. Grace decided both. Backups in _to_delete/s11-s07-2026-11-28/.

## 2026-11-28 00:40 Shot drawer says the next step; Run stills check; board clear of the drawer
- **One "Next:" line at the top of the shot drawer** (bin/ui.html, `drawerStep` in the pure block), for every project, in this order: a chained start waiting on the clip before it ("Waiting for S09's clip: this shot starts from its last frame."), a stills check FIX/REDO ("Next: remake this still ..."), stills no current check covers ("Next: the stills check (Claude compares ...). Approve after it."), pick the start (and the end) frame, make the end still, make the clip, keep or reject clips, done. A text-to-video project skips the stills steps.
- **Only the buttons that fit the step.** No "Make clip from text only" button any more (text-to-video projects get "Make clip"); the red "Make in ChatGPT (free)" shows only for a FIX/REDO, a missing start or a missing end still; otherwise it is a quiet "New version in ChatGPT" under Other versions. Candidates: "Use as start" on start stills, "Use as end" on end stills (only when the plan has an end: `end_frame` empty or "none: ..." means none), each with Reject; the approve buttons are red while picking. A chained shot shows no ChatGPT button and no API start stills; once the shot before has a kept clip, its last frame is offered with "Use as start".
- **Summary line in plain words**: "2 stills to choose from, none approved", "Starts from S09's last frame", "Start frame approved, end frame not yet". "only Eigen (text only) can run it now" is gone.
- **NEXT** (lgc.py next_steps, `lgc.py status`): "Claude: stills check for S01, S03 ..." for stills no current check covers (a still newer than the check, start or end, counts as not covered; rejected stills and unplanned end stills do not), before "You: approve stills for ... after the stills check". New helpers `lgc.end_needed`, `chain_from`, `check_covers`, `stills_to_check`, `rejected_names`.
- **Chained shots** (`start_frame: "chain: ..."`) never appear in "ChatGPT: make stills", the ChatGPT job (jobPlan and bin/stillsjob.py refuse `<shot>_start` with the reason) or the frames window (ui.py estimate and send refuse a start still). With the clip before kept, NEXT says "You: approve the start of S10: the last frame of the kept clip it chains from". End stills for a chained shot wait until its start is approved.
- **Run stills check** (new bin/stillscheck.py, team/stills-check-method.md; ui.py routes /api/stillscheck_plan and /api/stillscheck): a button in the header NEXT and on the drawer's stills-check step. The window lists the shots due and says "Runs Claude on your subscription, about N minutes". Studio runs `claude -p` the Room's way (API key and provider keys stripped, team/claude-settings.json deny rules, tools Read, Grep, Glob only), cuts zoomed crops of the approved character masters into media/qc/stills-check-crops/<date>/, and writes Claude's reply as structure/stills-check-<date>.md (a new name, -2, -3, when that file exists; a check is never overwritten). It checks the table parses, drops rows for other shots and puts each shot's worst verdict last so Studio reads it. Nothing is approved. Progress and the result line are in the Jobs tab (cost "free (your plan)"). A still newer than the check brings the button back for just those shots.
- **The board stays clear of the drawer** (Grace, 00:30): on screens 1100 px and wider, while the drawer is open every tab's content ends 14 px left of it, so the cards reflow into fewer columns and none sits under it; the drawer keeps its width min(720px, 50vw) and still overlays the header.
- Tests: new tests/test_drawer_steps.py (74) and tests/test_stillscheck.py (42, stand-in claude); tests/test_slice1.py's drawer checks updated to the new rules. All suites pass. Backups in _to_delete/drawer-steps-2026-11-28/. ui.py and lgc.py changed: restart Studio from the Dock.

## 2026-11-28 00:25 Drawer candidate stills collapsed
- The candidate stills in the shot drawer shrank to 20px and their "Use as start" buttons spilled over the header. Cause: the container used class "pick", which the board checkboxes also use (position absolute, 20x20). Renamed the drawer container to "inuse choose" and gave each candidate a real width. Backup in _to_delete/pick-thumbs-2026-11-28/. Checked in the live UI on jiuweihu4 S01.

## 2026-11-27 21:40 Room text size
- Room chat text bigger: bubbles 14px to 17px, names 15px, avatars 40px, composer 17px, side panel 15px. One override block in bin/ui.html scoped to .room. Backup in _to_delete/room-font-2026-11-27/. test_room 194 passed.

## 2026-11-27, production chat: stills on Grace's own OpenAI credits: GPT Image 2.5 Flare direct, for every project (Lead engineer seat)

Grace, 21:05: "let's start with flare". Studio stills (start frames, end frames, `--fix` edits, scene master frames) can now go straight to the OpenAI Images API with her own key instead of Atlas. The chair added an empty `OPENAI_API_KEY=` line to `pipeline/.env`; Grace pastes the key herself. Rollback copies of every changed file, as they were before: `lolitagc/_to_delete/openai-flare-2026-11-27/` (`bin/images.py`, `bin/ui.py`, `bin/ui.html`, `bin/lgc.py` to `pipeline/bin/`; `rules/models.yaml`; `templates/project.yaml`; `CHANGELOG.md` to `pipeline/`; `docs/DECISIONS.md`, `docs/TECHNICAL.md` to `pipeline/docs/`; delete `tests/test_openai.py`; then click Studio in the Dock). Its `look/` folder holds two review screenshots of the frames window.
- Still models (`rules/models.yaml` `images:`): `openai_flare` (`gpt-image-2.5-flare`), `openai_sunburst` (`gpt-image-2.5-sunburst`, same code, not default) and `atlas_flare` (the old Atlas path, $0.044 flat). Which one a still uses: the frames window's pick (a different one needs the "Use a different model for this shot" tick, checked by the server too), else project.yaml `still_model`, else `openai_flare` when `OPENAI_API_KEY` is non-empty, else `atlas_flare`. `lgc.py frames ... --model <id>` picks on the command line.
- `bin/images.py`: OpenAI provider. No reference images: `POST /v1/images/generations` (JSON). With references: `POST /v1/images/edits` (multipart, each image as `image[]` in attach order, at most 16). Fields: model, prompt, size, quality (default high, what Studio used on Atlas), n, output_format png; the base64 PNGs are saved as `<shot>_<start|end>_c<k>.png` as before. Size per aspect from models.yaml (9:16 1152x2048, 16:9 2048x1152, 1:1 1536x1536). One call for `--n` images. Masters for this provider come by the Dreamina rule (`videogen.shot_masters`: project.yaml `masters:`, approved only); a shot missing one is skipped with "WARNING SKIPPED <shot>: master <id> ...", a line in `skips.jsonl` (not on a dry run) and no request. End frames attach the approved start (`keeper_still`) first; `--fix` sends only the named image. The rest of the prompt and attach order (end frame, re-frame scene, layout guide, the "attached images, in order" legend) is shared with Atlas (`frame_plan`).
- The key: read only from `pipeline/.env`; empty or missing stops with "Add your OpenAI key to pipeline/.env (OPENAI_API_KEY=...)" (the dry run and Studio's estimate say it too). It goes to curl as a config line on stdin, never on the command line, in a file, a log, takes.csv, jobs.jsonl or a sidecar; any error text is scrubbed of it. curl follows `HTTPS_PROXY`/`https_proxy` and `NO_PROXY` when set; no Atlas key or Atlas proxy is needed for this provider. `OPENAI_BASE_URL` in .env (tests only) points it elsewhere.
- Cost: per-token rates in models.yaml (`usd_per_1m`: text in $5, image in $8, image out $30; Flare and Sunburst share them; "verify on the OpenAI pricing page"). Before a call: a conservative estimate (output tokens per megapixel by quality, 1600 tokens per attached image, prompt characters / 3, times 1.25). After: the answer's `usage` (text and image input tokens, output tokens) priced at those rates; without usage the estimate is used and marked "(cost estimated)". The cost goes in takes.csv `cost_usd` (what counts against the project budget), with the tokens in `prompt_ref`; the sidecar JSON and a new `jobs.jsonl` line (`type: still`, `state: done`, `usage`, `est_cost`, `cost_usd`) keep the detail. Budget refusal before any request, as before.
- Studio: the frames window opens on the resolved still model, says it large with the estimate ("OpenAI GPT Image 2.5 Flare (your credits) · about $0.23 (estimate)") and where it came from; How many; under More options the Still model menu with each model's per-image estimate; another model shows the amber box and the tick, exactly like Make clip. The drawer buttons read "Start frames via API · about $0.20 each (estimate)" (or "$0.044 each" on Atlas). `ui.state` adds `still_model`, `still_model_src`, `still_models` and `openai_key_set` (true/false only). Jobs tab lists still jobs with their cost. Scene master frames use the same still model.
- New projects: `templates/project.yaml` has `still_model: __STILL_MODEL__`; `lgc.py init` (and Studio's New project) writes `openai_flare` when the key is set at that moment and drops the line otherwise. Existing projects are not edited.
- Tests: new `tests/test_openai.py`, 60 checks, all pass (a stand-in OpenAI server on 127.0.0.1: key missing message, key never in any output, state or file, masters from project.yaml in order including a file name with a space, a blocking name, skip on a not-approved or missing master, end frame from the approved start, `--fix`, text-only generations, `--n 2` in one call, cost from usage and from the estimate, takes.csv, sidecar and jobs.jsonl, budget refusal, Sunburst id, unknown model, 401 error scrubbed, key on curl's stdin and not argv, curl follows the proxy environment, the frames window default in node with Studio's data, the tick enforced by the server, project still_model override, no key opens on Atlas, init with and without a key). All suites pass: test_openai 60, test_room 194, test_truth 138, test_dreamina 45, test_scenesheet 156, test_stillsjob 52, test_slice1 98, test_shelves 52 (browser parts ran: Playwright reinstalled under /tmp on the Cowork VM). No real OpenAI call.
- Needs: Grace pastes her key after `OPENAI_API_KEY=` in `pipeline/.env`, then restart Studio (click Studio in the Dock). Verify items are in DECISIONS.

## 2026-11-27, production chat: the Room talks less: three speakers a turn, two sentences a seat, a one-sentence chair, for every project (Lead engineer seat)

Grace's screenshot of the jiuweihu4 Room at 16:14: "right now there's too much talking. i said one sentence and i have to read a whole wall of text". Her one sentence at 15:51 got 7 seat replies of 4 to 6 sentences, a chair reply with a bullet question and a raw "Proposals noted" line (652 words in 8 bubbles). Her standing rules (roundtable guide): silence is the default, only seats with something relevant speak, two to four people in a normal turn, no more than two or three sentences per seat. Rollback copies of every changed file, as they were before: `lolitagc/_to_delete/room-brevity-2026-11-27/` (`bin/room.py`, `bin/ui.html` to `pipeline/bin/`; `team/house-rules.md`, `team/settings.yaml` to `pipeline/team/`; `tests/test_room.py`, `tests/test_scenesheet.py` to `pipeline/tests/`; `tests/fixtures/fake_claude` to `pipeline/tests/fixtures/`; `CHANGELOG.md` to `pipeline/`, `docs/DECISIONS.md` to `pipeline/docs/`; then click Studio in the Dock).
- Speaker budget (`team/settings.yaml` `max_speakers: 3`, the chair not counted; null turns it off). Seats Grace names always speak and count first, even past the budget. Then the topic seats and the seat that speaks first. Any other seat gets "You do not own this message. Speak only if you strongly disagree with a reply above or have a fact nobody gave, and set kind to disagree or new_fact. Otherwise reply PASS." and a reply from it with any other `kind` becomes PASS (`meta.gated`, the text kept in `meta.dropped_reply`). With a seat named, only the named seats may answer; topic seats need disagree or new_fact too (roundtable guide). Once three seats have posted, the rest are not called at all (no call, no tokens) and the faint line says "<A> and <B> not called (budget)." The plan on `turn_end` adds `topic`, `budget`, `spoken`, `not_called`, `suggested`. The owner still goes first as before; `wave1_cap` (6) still applies on top.
- New schema field `kind` (answer, disagree, new_fact; plain text: a `KIND: ...` line, taken out of the text). `read_reply()` returns it; a posted bubble keeps it in `meta.kind`.
- Length: `reply_max_words: 45`, `reply_max_sentences: 2`, `chair_max_sentences: 1` (settings). The schema's reply has `maxLength` 475 (45 words at about 7 characters plus the NEW line) and says "at most two sentences ... No lists"; `schema_for()` takes the number from settings. Studio enforces it in code (`brief()`, `shorten()`): list markers, headers and bold are taken out (each item becomes a sentence), the first two sentences that fit about 45 words are shown (Chinese counts two characters to a word; a decimal or "e.g." does not end a sentence; a first sentence over one and a half times the limit is cut at a clause break with "..."), and the rest is stored in `meta.more` with `meta.words`. The bubble shows it under a closed "more". Later seats see only the shown text. "Show what this seat saw" shows what went under more and why a reply was gated. `room.py ask` marks a folded bubble `[more]`.
- Chair: one sentence, only a decision Grace must make or a fact correction (`CHAIR_RULE`, chair schema: `questions_for_grace` at most one). When it asked a question, the bubble is that question as one sentence (`meta.decision`, never turned into PASS by the repeat check); its other sentences and questions go under more; `meta.questions` is no longer stored, so no bullet list. It never repeats a question a seat asked this turn, nor one it asked in the last three turns of the room (`chair_before()`). If the turn already ends in a seat's question to Grace, the chair passes without a call (`meta.not_called`, reason in the passed line's detail).
- Loop-ins: a seat's LOOP IN is called in wave 2 only while the budget has room (and only when the asking seat posted), and it counts. Otherwise it is one line in the faint line: "Script supervisor could help: <reason, at most 12 words>." This also replaces the "Also asked for" line.
- The faint line: one `system` record per turn with `meta.event: "aside"` (not called, could help, proposals, checks) that `ui.html` shows in the same faint line as the passes. Proposals are one short phrase ("Proposal noted: Creative director, beat S03, S05, S09.", or "2 proposals noted: ..."), never JSON; the full proposals stay in the record's meta for the Phase 2 approval cards. The separate "Proposals noted (approval cards come in Phase 2): {json}", "Checks asked for" and "Also asked for" lines are gone. An older page shows the aside as one faint system line until it is reloaded.
- Settled: the context pack has "## Settled (Grace decided these; do not reopen anything listed as settled)" with every answered question, decision and pin as "- settled: ...". House rules: "Do not reopen anything listed as settled."
- `team/house-rules.md`: at most three seats a turn and who may speak, "Two sentences. One point. If you need more, say the one point and offer detail if asked.", no lists or bullets, the loop-in line, the narrower chair, `kind`, settled. `bin/ui.html`: the bubble's "more", questions as plain text (no `<ul class="rqs">`, also for old bubbles), no "Loop in:" line in bubbles, the aside folded into the passed line (click for the detail, which now says "not the owner, no disagreement or new fact" for a gated pass).
- Tests: `tests/test_room.py` 194 passed, 0 failed (30 new: budget 3 calls only three seats and lists the other two; gate by kind; two named seats use a budget of 2 and the topic seat is not called; four named seats all speak; a topic seat answers while leads that only answer are gated; budget null turns it off; a loop-in past the budget is a suggestion and not called, one with room is called and counted; proposals as one phrase; a long reply folded to two sentences with bullets under more; the chair's one sentence, no repeat of its own earlier question, no call when the turn ends in a seat's question; schema maxLength and kind on the command line; `brief()` and `read_reply()` cases; settled in the pack; house rules and settings; the page). The older tests run with the budget off (the helper sets `max_speakers: null`), so they still test five leads; two were updated: the chair wrap is one sentence with no list, and the loop-ins past the cap are "could help" lines. `tests/fixtures/fake_claude`: `FAKE_KINDS`, modes `long`, `propose`, `chairlong`, `replay` (answers with saved replies; used to replay the 15:51 turn). `tests/test_scenesheet.py`: data drift only (changfengyao is five scenes since today's re-blocking, so each expected left-to-right shot is checked in its own scene, plus a check that each was found); 156 of 156. All suites pass: test_room 194, test_truth 138, test_dreamina 45, test_scenesheet 156, test_stillsjob 52, test_slice1 96 (98 before today's project data; 96 with the old ui.html too), test_shelves 52. No real Claude call.
- Replay of the 15:51 jiuweihu4 turn with the real seat replies and these rules (stand-in, temp copy): 4 seat calls instead of 8; Research strategist (topic, 27 words), Producer (34), Growth (48), chair (31, its recorded question); "Monetization, R&D lead and Creative director not called (budget)."; 140 words shown instead of 652. Known cost: the Creative director's point (the landscape shots are S03, S05, S09, not the cover frames) was not called, because no roster word ties "cuts", "landscape" or "beauty" to the Creative director or the Editor, so the rotation put it last. A `forced_by` line in `team/roster.yaml` would fix that (not changed here).
- Needs: restart Studio (click Studio in the Dock) for the new Room code; reload the Studio tab for the bubble and faint line changes.

## 2026-11-27 · Full ffmpeg-skill runnable (Grace's yes, 03:03)

- `tools/python312/` (Python 3.12.16, python-build-standalone 20261124) and `tools/ffmpeg-skill/bin/ffprobe` (9.1, martin-riedl.de); both checksums verified. Not on Studio's path; Studio stays on Python 3.9.
- Verified on the Mac 03:25: Python 3.12.16, ffprobe 9.1, ffmpeg 7.1; doctor 90 capabilities, 0 required missing; check.py on jiuweihu3-v3 0 failed.
- 03:27: `tools/ffmpeg` is now ffmpeg 9.1 (martin-riedl.de, checksum verified), matching ffprobe 9.1 and past the CVE-2026-8461 fix. Old 7.1 in `_to_delete/`. Studio uses it for render, qc, joins and check. Verified 03:29: `lgc.py check jiuweihu3` 0 failed; doctor 88 capabilities, the 9.1 build has no vidstab, so stabilize.py is unavailable.
- `tools/ff`: runs any of the 42 ffmpeg-skill tools with that Python, the real ffprobe and the bundled ffmpeg 7.1.

## 2026-11-27 · Finishing pass at the edit gate (Grace's yes, 03:00)

- Creative director and Editor seat cards: new "Finishing pass" section. After the cut is locked each suggests at most three finishing touches (title or end card, series mark, English line for TikTok, cover frame, held last beat or sound tag); Grace picks; PASS if nothing is needed.
- `kb/craft/editing.md` section 6 says the same for anyone cutting.

## 2026-11-27, production chat: project shelves in Studio's Projects menu (In production, Inventory, Parked, Done), for every project (Lead engineer seat)

Grace said "go" at 00:21 on Nov 27. Rollback copies of every changed file, as they were before: `lolitagc/_to_delete/shelves-2026-11-27/` (`bin/ui.py`, `bin/ui.html` to `pipeline/bin/`; `templates/project.yaml`; `tests/test_truth.py`; each `projects/<id>/project.yaml` to `pipeline/projects/<id>/`; delete `tests/test_shelves.py`; for the docs remove this entry, the matching DECISIONS entry and TECHNICAL section 12.z; then click Studio in the Dock). Its `look/` folder holds two review screenshots.
- New field `project.shelf` in project.yaml: `production` (the default when absent), `inventory` or `parked`. Done is never stored: it stays worked out from the files (progress done or release done) and wins over the shelf. `templates/project.yaml` now has `shelf: production` under the title, so new projects start In production.
- `ui.upcoming()` gives each project `shelf` (production, inventory, parked or done) and `shelf_file` (what project.yaml says, production when absent), and sorts by shelf first (In production, Inventory, Parked, Done), then furthest along as before.
- Projects menu: "In production" first and open; then one-line sections "Inventory (N)", "Parked (N)" and "Done (N)", closed until clicked; Studio remembers which are open (localStorage, `shelf-open:<shelf>`, wrapped in try/catch). "Up next" is gone as a section: a project that has not started stays on its shelf and its card says "not started". Video ideas unchanged, now under the shelves.
- Card menu: a small "⋯" on every project card opens "Move to In production / Inventory / Parked" (the current one ticked and greyed; on a Done card a line says Done comes from the files and the shelf is where it goes if it reopens). Clicking it never opens the project. New POST `/api/shelf {id, shelf}` (Origin check like every POST) runs `ui.set_shelf`, which edits only the shelf line under `project:` (inserts it after the title when missing; keeps its comment, every other line and CRLF endings; flow-style `project: {...}` gets `, shelf: x`), reads the file back and refuses the write if anything else would change. The list then refreshes.
- Studio opens on In production: `ui.serve()` keeps the project it was started with when that one is In production and not done, else opens the first In production project in the menu's order (`ui.open_pick`; Studio.app names jiuwanzi, which is done, so the Dock now opens on the furthest-along In production project). `?project=` still opens any project.
- Shelves set tonight, one inserted line each, nothing else changed (checked by diff against the backups and by parsing every project.yaml): In production changfengyao, jiuweihu4, qiongqi, etsy; Inventory tiangong, xiayi, formats, eigenshorts, eigen-cd, eigen-ed, feixing, feixing169, eigenlab, yumao, linu, baihu; Parked eigen-bs, eigen-cs, eigen-pd, eigen-ss, shuzhai, xueye. jiuwanzi, yuxitan, jiuweihu2, jiuweihu3 and lenggong have no shelf line (Done from the files). The menu now reads In production 4, Inventory (12), Parked (6), Done (5).
- Tests: new `tests/test_shelves.py`, 52 checks, all pass (shelf_text edits, upcoming shelves and sort, Done wins, set_shelf refusals and one-line writes, open_pick, the route's Origin check, the page script, and headless Chromium: sections, counts, expand and remember, the card menu end to end). `tests/test_truth.py`: the "sorted furthest along first" check now checks the shelf-first order. All suites pass: test_room 164, test_truth 138, test_dreamina 45, test_scenesheet 74, test_stillsjob 52, test_slice1 98.
- Needs: restart Studio (click Studio in the Dock) for the route and the opening project; the page itself changes on the next reload.

## 2026-11-27, production chat: Studio layout slice 1 (the usability sweep's rules) and a "Make ChatGPT job" button, for every project (Lead engineer seat with the Product designer)

Grace approved the first build slice at 23:52 on Nov 26: the sweep's layout rules (`docs/usability/sweep-2026-11-26.md`, causes 1 to 7) and a ChatGPT job button. Layout and folding only; every function still works. Rollback copies of every changed file, as they were before: `lolitagc/_to_delete/slice1-2026-11-27/` (`bin/ui.html` and `bin/ui.py` to `pipeline/bin/`, `tests/test_truth.py` and `tests/test_stillsjob.py` to `pipeline/tests/`; delete `tests/test_slice1.py`; then click Studio in the Dock). The CHANGELOG, DECISIONS and TECHNICAL copies there are from before another chat's edittools entry, so to roll back the docs remove this entry, the 2026-11-27 DECISIONS entry and TECHNICAL section 12.y instead of copying them back. Its `look/` folder holds review screenshots only.
- Header (cause 2): one status row plus the tab row, 101 px at 1512x793 and 1280x720 in every project and state (was 168 to 235 px, up to 384 px with the drawer open). NEXT shows its first line with "+N more" (a popover with the whole list); stage dots are compact with the names in the tooltips and the current stage named once; spend is one line and a bar with the detail in the tooltip; the questions chip sits in the row; jobs, "N rules in play" and Look moved to the right end of the tab row.
- Drawer (causes 1 and 5): overlays the page from under the header (no margin on header or main, so cards and gates never move), min(720px, 50vw) from 1100 px, full width below. First screen: the frame in use (start, end, kept clip; with no approved start, up to 3 candidates with "Use as start"), the stills-check verdict (KEEP / FIX / REDO, the still, the date, and whether a newer still came in), Make clip and Make in ChatGPT, and one plain summary line. Then closed sections: Shot spec (feeds the prompts), Blocking (Open scene sheet first, Technical view folded), Video prompt (one line, Edit opens the editor), Other versions (API frame buttons, rejected folded), Clips (latest first, older and rejected folded), Your note, History (take log, Remove shot).
- Sizes from the real space (causes 3 and 4): the page is a full-height column and the header measures itself (`--hh`); no "100vh minus N px" is left. The Cut player fills its column with Play all under it and Save as one mp4 pinned in the right column's footer, so all three are on screen at 1512x793 and 1280x720 (video 574 and 502 px tall). Room and Scenes fill the window too (the scene sheet scrolls inside its frame instead of making the page 11,000 px long). Drawer frames, candidates, maps, beat anchors and takes are capped against the height under the header.
- Wide screens (cause 6): content at most 1680 px, centred, grids add columns; windows min(720px, 92vw) (wide ones min(960px, 92vw)); the Room's right column grows to 420 px.
- Rules in play: a popover under its chip with the rules for the open tab first, the rest behind "Show all"; each rule says whose it is (your rule, confirmed, or Claude's guess, not confirmed). Never inline above the tab.
- Text (cause 7): card beat lines show two lines (they were cut to about 16 characters; the card text also shared the Beats tab's box style by accident, now `.cbeat`), lyric and feeling lines too. `ui.plain_msg()` and the page's `plainMsg()` take CLI wording out of what reaches Grace: "Use --again for another take" now reads "Press “It's a new take: allow it” for another take", and `(or --force)`, flags and `lgc.py ...` commands are dropped from estimate errors, job reasons and NEXT lines.
- Make ChatGPT job: a button on the Shots tab and a panel at the top of the ChatGPT tab. The window offers start stills for every shot without an approved start (ticked), end stills for shots with an approved start (ticked where the plan names one), and the FIX or REDO shots of the latest stills check. New POST `/api/stillsjob {keys}` (Origin check like every POST; keys must look like S03_start, at most 80) runs `stillsjob.build_job` and returns the Mac path and the one paste line; the window shows it with Copy (also copied at once), Open ChatGPT, Show in Finder, and every skipped still with its reason (for example "master swordswoman-turnaround is not approved in project.yaml" for all 9 changfengyao shots that need her). It writes only the job file; a project with no `media/inbox` gets that empty folder (removed again if nothing was written). `bin/stillsjob.py` is unchanged.
- `bin/ui.py` state additions per shot: `check`, `end_planned`, `clips_latest`; per rule: `tabs`, `whose`.
- Tests: new `tests/test_slice1.py`, 98 checks, all pass: server (verdicts, rule tabs, wording, the job route writes only the job file, unapproved masters skipped with the reason, foreign Origin refused with nothing written), node (script parses; plainMsg, jobPlan, jobKeys, rulesFor on Studio's data), static (no 100vh guesses, no drawer push, widths), and headless Chromium against a second Studio from a temp copy with no .env on a free port (header single row; drawer overlays, width, under the header; first-screen contents; sections closed; verdict; rules popover; "+N more"; Cut controls visible at 1512x793 and 1280x720; 1680 px at 2560x1440; the job window end to end; no CLI wording on screen; no page errors). The browser part SKIPs where Playwright is not installed (it is on the Cowork VM under /tmp, not on the Mac). Data drift fixed in two older suites: `test_truth.py` (jiuweihu3 is posted now, so 5 checks accept a later stage or no clip step once every clip is kept) and `test_stillsjob.py` (pins its copy to the state before the couple master was approved). All suites pass: test_room 164, test_truth 138, test_dreamina 45, test_scenesheet 74, test_stillsjob 52, test_slice1 98. No paid call, no Claude call.
- Before and after screenshots: `docs/usability/slice1/` (drawer jiuweihu3 1512x793, Cut changfengyao 1280x720, rules in play etsy 1512x793).
- Needs: restart Studio (click Studio in the Dock) for the job route; the page itself changes on the next reload.

## 2026-11-27 · Export check and title cards (ffmpeg-skill, HyperFrames)

- New `bin/edittools.py`, registered from `lgc.py main()` (backup `bin/lgc.py.bak-edittools`). Python 3.9.
- `lgc.py check <id> [render] [--platform tiktok|reels|shorts]`: probes with ffmpeg (the bundled ffprobe is a stand-in), one detect pass (blackdetect, freezedetect, ebur128, silencedetect), maps spans to edit.yaml ops and shots, treats the planned end fade and planned holds as INFO, checks caption y against the platform UI, writes `media/qc/<render>-check.txt` and `-safe-<platform>.jpg`. Exit 1 on any FAIL. Platform table and safe zones from kajisho5/ffmpeg-skill v4.17.0 `_platforms.py` (MIT).
- `lgc.py card <id> --title ... [--sub] [--seal] [--bg] [--from -4] [--dur 4] [--name] [--dry-run]`: copies `templates/titlecard` (HyperFrames project: Ma Shan Zheng woff2 subsets, OFL; gsap 3.15.0 vendored, no CDN) to `media/cards/<name>/`, cuts the background with ffmpeg, renders with `npx hyperframes@0.9.102` (telemetry, feedback and update checks off). Needs Node 22+.
- `tools/ffmpeg-skill/`: the skill vendored (SKILL.md, scripts, references, LICENSE) for agents. Needs Python 3.10+ and a real ffprobe, so Studio does not call it directly.
- Editor seat card: read the check report and safe-zone sheet before commenting on export.
- Tested: jiuweihu3-v3 (0 failed; INFO no audio, planned end fade), a synthetic clip with a mid black span, dead air and a caption at y=1700 (2 FAIL, 4 WARN, exit 1), and a card render (4 s, ~40 s). No Studio button yet.

## 2026-11-26 · Editor reads kb/craft

- Editor seat gets `kb_dirs: [craft]` and a read list on its card pointing to the new `kb/craft/editing.md`.

## 2026-11-26, 22:55 (production chat, Grace's report)
- Cut tab: the cut player is sized by the window height (`.fitv`: height calc(100vh - 230px), width from the aspect ratio), so the whole 9:16 video and its controls fit without zooming out. Clip and zoom videos capped at the window height too. Rule for every tall media element: size by viewport height, never by column width. Backup: _to_delete/cutfit-2026-11-26/ui.html.

## 2026-11-26 (production chat, 22:30)
- projects/changfengyao: camera moves from source/changfengyao-camera-blocking-v1.md merged into shots.yaml, mirrored from v1's east bank to Studio's west side (Grace approved). Each shot's `camera` now holds its one move; new per-shot fields `join` (L062 label: CUT, CHAIN S09 into S10, END loops to S01) and `light` (L066). S01 and S10 get end stills (PUSH, PULL); S10 starts from S09's real last frame.
- projects/changfengyao/scenes.yaml: `sun: {bearing: 98, elevation: low, source: dusk glow at the bend}` (ignored by code; blocking runs clean with it). Setups changed: `canopy` starts at 6 m (S06 drops with the killers), `sweep` moved to a side-on start [-5.64, 8] (S09 arcs about 62 deg onto `end`), `end` lens 24 to 18 and facing 70 to 73 (chain match). v1's C, KG, KN noted as clash, drop_n, drop_s. No code changed. Blocking flags unchanged: S01 19 m hook, S08 and S09 shared centre, all deliberate. Rollback copies: lolitagc/_to_delete/changfengyao-v1merge-2026-11-26/.
- 2026-11-28: Studio shows status 'cut' as 'hidden' in shot labels and filters, and dims hidden shot cards (ui.html). Internal value is still 'cut'.

## 2026-11-26, production chat: Room bubbles never show tool-call tags; the Make clip window opens on the project model and fits the screen; scene sheets one shot at a time, in Studio (Lead engineer seat)

Grace's screenshot at 21:49 (seat bubbles with `</reply>`, `<parameter name="points_above">`, `</invoke>`), the jiuweihu3 clips that went to kling4 on Atlas, her yes at 21:50 to scene sheets in Studio, and her 22:19 "way too much stuff on this screen ... I can't scroll". Rollback copies of every file changed, as they were before: `lolitagc/_to_delete/eng-2150-2026-11-26/` (`bin/*` to `bin/`, `tests/*` to `tests/` and `tests/fixtures/fake_claude` to `tests/fixtures/`, `CHANGELOG.md` to `pipeline/`, `docs/DECISIONS.md` to `docs/`, `projects/jiuweihu3/room/room.jsonl`, `projects/changfengyao/room/room.jsonl` and the four `structure/scene-sheet-*` files back to those projects; then click Studio in the Dock). `fixtures/` in that folder is test data only. The chair's `jiuweihu3-project.before-kling.yaml` there is not from this change.
- Room, the cause: the seat's `structured_output.reply` itself held the tool-call text. Sonnet closed the `reply` field of Claude Code's structured-output call with a stray `</reply>` (or `</parameter>`), so the text of its other fields (`points_above`, `checks`, `proposals`, `</invoke>`) was read as part of the reply string. Studio posted `reply` as is. Seen in 5 jiuweihu3 bubbles (21:45 to 21:47) and 1 changfengyao chair bubble (19:07). The `claude -p` flags were not the cause (`--output-format json --json-schema` worked; `structured` was true for every bubble), so `team/settings.yaml` is unchanged. Studio did not keep the raw outputs then; now it does when it repairs one.
- `bin/room.py`, the fix: `read_reply()` reads, in order, `structured_output`, JSON in the result text (fenced or inside prose), and tool-call text (`<parameter name="...">`, `<invoke>`, `<function_calls>`, `<reply>` and `<points_above>` tags), else plain text as before. A reply field that holds tags or a whole JSON object is taken apart (`salvage_markup`), and fields found there fill only empty real fields. Every tag is taken out (`strip_markup`), and a last guard in `_post_result()` strips any tag left before a bubble posts. A repaired reply keeps the original in `meta.raw_reply`, names the repair in `meta.repaired` (markup, json in text, json in reply), writes a line to Studio's log, and saves the whole CLI output to `room/ctx/<turn>.<seat>.raw.json`. `SEAT_SCHEMA` now lists `points_above` before `reply` (the turn rule says to list the points first), and the reply's description says plain text only. That is meant to make the stray tag rarer; the parser does not depend on it. A leaked PASS is still a PASS.
- `bin/room.py repair <project> [--dry-run]`: re-parses seat bubbles that show tags, puts the clean text in `text`, keeps the original in `meta.raw_text`, and fills `meta.points_above`, `checks`, `proposals` from the tags when they were empty. It rewrites the file in place under the same lock appends use, so a bubble Studio appends meanwhile is kept. Run on jiuweihu3 (5 bubbles: m_20261126_214536_b6fd, _214551_7a6f, _214601_f4f7, _214612_2321, _214727_b2c3) and changfengyao (1: m_20261126_190755_f6e8). The Room tab shows the clean text after a page reload.
- Kling, the cause: Studio was not stale. The line numbers in `.studio.log` tracebacks match the current `ui.py`, and the current code resolves every jiuweihu3 shot to seedance_dreamina and opens the window on it. No localStorage model, no per-provider default in models.yaml, no first-in-list default, and the batch path sends no model. kling4 went out only as an explicit `--model kling4`: the window's Model menu (wan3 and kling4 listed first, any pick allowed with no warning) or "use this seed" on an old Kling clip, which reuses the clip's model. S05 was priced at 3 s, Kling's minimum, so its estimate was kling4. Grace then chose Kling for part 3 at 22:15 ("dreamina wasn't working and production can't stop"); the chair set `video_model: kling4`, which this change does not touch.
- `bin/ui.py`, the fix: new `model_check()` compares the model a clip would go to with the one Studio resolves for the shot (`lgc.resolve_model`). A different model is priced, but the estimate gives no token, and `spend_now()` refuses with "Nothing was sent ..." unless `model_ok` is set by the window's "Use a different model for this shot" tick. `model_ok` is part of the token signature, so an old open tab cannot send another model silently either. `estimate()` returns `model_check` and `needs_model_ok`.
- `bin/ui.html`, the window: new `clipBodyDefault()` opens a single shot on its resolved model (falling back to `S.video_model`, never to the first menu item). New `clipModelPlan()` drives a large model line with its cost and source ("Seedance（Dreamina 额度） · about 68 credits (about $0.22)"). The menu lists the project model first, marked (project), and a single shot no longer has "each shot's own". A different model shows an amber "Not the model Studio picked for S03: ..." box with the tick in the footer, and the Send button reads "Tick the box above to use this model" until it is ticked. Picking another model clears the tick.
- `bin/ui.html`, fit and simplify (Grace 22:19, every project): every modal is at most 90vh with its inside scrolling and its buttons row in view. The clip windows (single, batch, frames, beat) pin the title at the top and the footer (the amber box, Total, Budget left, Cancel, Send) at the bottom, and only the middle scrolls. A clip window shows only the model line, Length, and the video prompt as one line with "Edit prompt" to open the textarea. One closed "More options" holds everything else: the model menu with prices and keep rates, Seed and "use it for every video", look and hold (moved out of the prompt editor by `vpEditor(..., restTo)`), the per-shot cost table, open questions, and the feeling as its own closed "(optional)" box. Eigen prompt expansion shows only for an Eigen model. The batch window shows "N shots: ..." and keeps its per-shot prompt list under More options. Checked in Chrome on Studio's data at 1512x793 and 1280x720: Send is fully on screen for one shot, for kling4 picked, and for five shots, also with More options open.
- `bin/scenesheet.py`, one shot at a time: one sketch layer per shot (`<g class="L-shot" data-shot="S03">`) with that shot's camera box and cone, each person at their mark for that shot with a facing tick (people out of frame dimmed and labelled "not in frame", people beyond the sketch as an edge chip with the distance), and a dashed arrow plus an "ends here" circle for moves inside the shot, and a caption at the bottom left. The all-cameras view is kept as the `L-all` layer. Above the sketch: Previous, "S03 · camera C · 3 of 10", Next, and a "Show all cameras" toggle. The arrow keys and the shot table rows step through the shots. `#S03` opens the page at S03 and the address follows the shot. With no script, the all-cameras view shows. The QIONGQI CSS is unchanged; the additions are in the marked block.
- Studio: `ui.py` `generated_sheets()` lists every `structure/scene-sheet-*.html` in the Scenes tab (`scenes_info()`, before the imported QIONGQI sheets) for every project. It shows in the existing iframe with "updated <time>" and "Open in a new tab", and the tab also shows in text-to-video projects that have one. The shot drawer's Blocking section has "Open scene sheet", which opens the Scenes tab at that shot (`#S03`). The old metric map, camera view and Redraw maps sit under a closed "Technical view". New `ensure_scene_sheets()` redraws a project's sheets when scenes.yaml, shots.yaml, review.yaml, scenesheet.py or blocking.py is newer than them. It costs five stat calls per state load and nothing when they have not moved. It runs when the project state loads and after `blocking` runs from the page, writes each page atomically, and never breaks Studio on a blocking error (the old sheet stays and the log says why).
- Regenerated: `projects/jiuweihu3/structure/scene-sheet-river_bend.html` and `projects/changfengyao/structure/scene-sheet-bamboo_road.html`, with full-page PNGs beside them (headless Chrome, opened at S03 and S04, no script errors).
- Tests:
  - `tests/test_room.py`: 164 passed, 0 failed. 25 are new: five seat-output forms through a full turn with the stand-in (xmlleak, xmlleak2, xmltext, jsontext, jsonreply) never post a tag and recover points_above, checks and loop_in. Also: the raw output saved, the schema order, six `read_reply` cases (a leaked PASS, an invoke wrapper, field tags, LOOP IN plain text, "<" in ordinary text), and `room.py repair` (dry run, repair, Grace's lines untouched, a second run finds nothing). The attachment check now reads the first seat to speak, because the stand-in's later replies were turned into repeats when the rotation changed. `tests/fixtures/fake_claude` has the five new modes.
  - `tests/test_truth.py`: 141 passed. 25 are new. The page's own `clipBodyDefault`/`clipModelPlan` run in node on real `state()` and `estimate()` data: the default and its fallback, the large line and its cost, kling4 with no token, kling4 with the tick, a forged token refused, the batch on the project model, and the layout rules (90vh, pinned head and foot, More options closed by default and what it holds, Eigen only for Eigen). The spend runner is replaced by a recorder, so nothing can run. The copy of jiuweihu3 is pinned to seedance_dreamina, since the live project is now kling4, and "left buys" is checked against current_video.
  - `tests/test_dreamina.py`: 45 of 45. Its copy is pinned to seedance_dreamina, and S01 and S02 keeper stills are read from the project (S01 moved to gpt3 at 22:09).
  - `tests/test_scenesheet.py`: 74 of 74. 28 are new: one layer per shot in order, rows carry their shot, each layer has only its camera, one dot per person and arrows only for moves, the all view kept, stepper and keys present, the script parses, and in Studio the sheet is made when missing, not redrawn when nothing changed, redrawn after shots.yaml or scenes.yaml changes and on state load, and listed in the Scenes tab, plus the drawer button and the Technical view.
- No paid call, no real Claude call, no Dreamina or Atlas submit, no network. Kling spent tonight on jiuweihu3 (jobs.jsonl, all kling4 on Atlas): S01 21:12 $0.57148 (billed), S02 21:18 $0.571, S03 21:48 $0.57148 (billed), S04 22:06 $0.571, S05 22:07 $0.429, S06 22:07 $0.571, S01 v2 22:09 $0.571, about $3.86 in all.
- Needs: click Studio in the Dock once (it restarts itself because `bin/` changed), then reload the Studio tab (the repaired Room bubbles and the new window show after a reload).

## 2026-11-26, production chat: stills jobs for the ChatGPT desktop app, one job file per batch, for every project (Lead engineer seat, Script supervisor's card rules)

Grace chose route A (21:59): instead of copying prompts and dragging images into ChatGPT, Studio writes one job file per batch that the ChatGPT desktop app on her Mac opens and follows: it reads the listed images from disk, makes each still and saves it into the project's `media/inbox/` under the exact name given. New files only; nothing existing was changed (`bin/room.py`, `bin/ui.py`, `bin/ui.html`, `bin/scenesheet.py` and `bin/lgc.py` untouched). Rollback: delete `bin/stillsjob.py`, `tests/test_stillsjob.py` and `projects/jiuweihu3/structure/stills-job-2026-11-26-S10_start.md`, and remove this entry and the DECISIONS line.
- New `bin/stillsjob.py`: `python3 bin/stillsjob.py <project> <key>[,<key>...] [--out PATH]` (keys like `S10_start`, `S04_end`). Writes `projects/<id>/structure/stills-job-<date>-<keys>.md` and prints the job's Mac path and the one line to paste into ChatGPT. The file: a header to ChatGPT (read the whole file, open the references from disk, 9:16, save to the exact path, create or edit nothing else, reply with the files saved), the fixed look once, then per still the output path, the references with one role line each, and the card.
- Masters from project.yaml (approved only), by the same rule Dreamina uses (`videogen.shot_masters`: refs, then blocking or emotion names that are master ids, then the set). A missing or unapproved master: a WARNING line in the job's "For Grace" section and the still is left out; the rest of the batch goes on. With a kit section for the still, the kit's attach list picks the character masters (matched to project.yaml masters by file content, else by file name), and the shot's set masters are added; a kit image that is not an approved master is not attached and gets a NOTE.
- Card text: the newest `source/*chatgpt-kit*.md` (its "Paste" block for the still, labels like P3-10 mapped to S10), else written from shots.yaml, scenes.yaml and the blocking (camera height and tilt, layout line, props in or out of frame, sun side from `sun: {bearing}`, frozen instant, place, expressions). Either way internal labels are taken out (shot ids, kit labels, file names, camera and mark ids, "approved", "Studio", "location A"); a card that still has one is left out with a WARNING. Abbreviations (CU, MS, WS, EWS) are spelled out. Ends with the style suffix and "Vertical 9:16, no text."
- Fixed look: the kit's Message 1 without the chat-only parts (the intro, the attached-files list, "one image per request", "reply ready"), the woman's and other signatures from `bibles/signatures.md`, and the still suffix from prompts.yaml; the guide-reading paragraph only when a guide is attached.
- Layout guide (`media/qc/blocking/<shot>_view.png`), start stills only, and only when the kit attaches one (or there is no kit), the guide is readable (figures under half the frame and no wide slab cut off at the top, so S01's 85mm slab is refused) and it matches a fresh drawing of today's blocking (else "out of date, run `lgc.py blocking <id> --maps`"). With no guide, card sentences about the guide are dropped.
- End stills: the shot's approved start still (keeper_still, review.yaml merged) is the first reference, "match this exactly ... except what the card says has changed"; no approved start, WARNING and left out. An inbox file of the same name is never overwritten (WARNING). Every path is written as on the Mac (`/Users/graceliu/lolitagc/...`, `LGC_MAC_ROOT` overrides) and checked to exist through the mapping to this folder.
- Made: `projects/jiuweihu3/structure/stills-job-2026-11-26-S10_start.md` (S10 start only: aerial looking steeply down, no horizon, per kit v3 and the card check; references S10_view.png, man full body, the woman, the riverbank location). NOTE in it: the kit attaches `couple-scale-master-9x16.png`, but jiuweihu3's project.yaml has no couple master entry, so it is not attached; add `{id: couple, kind: character, file: masters/couple-scale-master-9x16.png, approved: true}` to project.yaml masters and re-run to include it.
- Tests: new `tests/test_stillsjob.py`, 52 checks, all pass, on a temp copy (paths absolute and existing, output in inbox, no labels or file names in cards or roles, S10 start aerial with no tilt up, header verbatim, crescent and LEFT-eye mole in the fixed look, unapproved and missing masters, end stills, no overwrite, solid, readable and stale guides, a project with no kit, only the job file written, Python 3.9 grammar, no em dashes). No paid call, no network.
- Needs: nothing to restart (Studio does not call it yet; a Studio button comes later).

## 2026-11-26, production chat: Dreamina reads masters from project.yaml; a shot missing a master is skipped, never sent without it (Lead engineer seat)

Grace (21:15): "fix the Dreamina submit in pipeline/bin. (1) Read each master's file path from project.yaml (jiuweihu3 fails with "girl not found" though masters/girl-turnaround-16x9.png is listed). (2) If a master a shot needs is missing, warn and skip that shot only; don't fail the batch, and don't send that shot without its masters. (3) Add a test, then resubmit only part 3 S01 after I OK the cost." Root cause: `videogen.dreamina_refs()` took each `refs:` entry as a file name and looked for `<project>/masters/<name>`; jiuweihu3 refs are master ids (`[girl, riverbank]`), so it looked for `masters/girl` and raised "reference image girl not found" (it never read `masters:` in project.yaml). It ran after the project's Dreamina canvas was created and before any upload, so the failed tries (20:13 and 20:38) spent no credits. Rollback copies of every file changed, as they were before: `lolitagc/_to_delete/dreamina-fix-2026-11-26/` (`bin/videogen.py` and `bin/lgc.py` to `bin/`, `tests/test_truth.py` to `tests/`, `CHANGELOG.md` to `pipeline/`, `docs/DECISIONS.md` to `docs/`, `projects/jiuweihu3/shots.yaml` back to that project; then delete `tests/test_dreamina.py` and click Studio in the Dock).
- `bin/videogen.py`, masters from project.yaml, for every project: new `shot_masters(d, shot)` -> (refs, missing). What a shot or beat needs (`shot_master_names`): every `refs:` entry ('name' or 'name: what it must match'), then people in its blocking or emotion whose name is a master id (or a master's optional `cast:` name), then `set:`/`scene:` when it names a master id (the same rule `images.shot_ref_ids` uses for stills). A name that is a master id, or a master's file name, uses that master's `file:` (relative to the project folder; absolute paths only inside lolitagc), which must exist and be `approved: true`. Only a name with no masters entry falls back to the old lookup (`masters/<name>`, `<project>/<name>`), so qiongqi's `refs: ["man1.jpeg: ..."]` still works. The note for a master without one is its kind, in the stills' words ("girl, keep this person's face, hair and costume exactly"; "riverbank, keep this place's look and layout").
- `bin/videogen.py`, skip, never send without masters: `submit()` checks the masters first for Dreamina (dry run too, before `auth status`). A missing or unapproved master raises `MissingMasters`: the line "SKIPPED S04: master fox file masters/fox-gone.png not found. Nothing was sent for this shot and nothing was spent; the other shots go on." On a real run the skip is written to `<project>/skips.jsonl` (shot, model, provider, missing masters, time); no job in jobs.jsonl, no spend. `lgc.py video --batch` already went on after a shot's error, so the batch continues. `dreamina_submit()` now resolves the masters before it creates the canvas or uploads anything. Studio's cost window shows the SKIPPED line among its messages and prices the other shots; a single shot with a missing master has nothing to send. Atlas, fal and Eigen send no masters (start frame only), so the check is for Dreamina; their behaviour is unchanged.
- `bin/videogen.py` and `bin/lgc.py`, payload dry run: `lgc.py video <id> <shot> --dry-run --payload` prints the plan line, then `PAYLOAD {...}`: mode, model (DREAMINA_MODEL or the CLI's Seedance 2.0 pick, priced as in rules/models.yaml), length, resolution, ratio, start and end frames, each master with its path and note, the upload order, the full prompt exactly as Dreamina gets it (new shared `dreamina_prompt()`), the credit ceiling and the credit and dollar estimate. Worked out with no CLI call and no network (`dreamina_plan()`). Studio's own dry run is unchanged (no `--payload`).
- `projects/jiuweihu3/shots.yaml`: the ten `model: kling4` lines copied from the old template (none had `model_by:`) removed, and the header comment now says every shot uses `project.video_model` (seedance_dreamina); nothing else in the file changed (checked field by field). The resolved model was already seedance_dreamina since the system fixes; the file now says so. `projects/changfengyao/shots.yaml` not changed: its shots say `model: seedance_dreamina`, which is what happens.
- Effect on other projects (Dreamina sends only): changfengyao S01 to S05 and S07 to S10 need `swordswoman-turnaround`, which is `approved: false`, so they are skipped until it is approved (before, they failed with the same "not found" error); S06 goes. qiongqi shots S01 to S39 now attach the `alleyway` set master (their `set`/`scene` names it), and jiuweihu2 shots attach the character masters their blocking names; beats with no refs are unchanged.
- Tests: new `tests/test_dreamina.py`, 45 checks, all pass, with a stand-in `dreamina-canvas` under a temp HOME that logs every call (S01 masters from the project.yaml paths, every jiuweihu3 shot finds its masters, a master's file name and `cast:` name, absolute paths inside and outside lolitagc, not approved, the old lookup, S01 resolves to seedance_dreamina and no template kling4 is left in the real shots.yaml, the payload dry run makes only `auth status` and writes nothing, a missing fox master skips S04 in a batch S01,S04,S02 while S01 and S02 are sent with the right uploads and nothing mentions S04 or the fox, skips.jsonl, Studio's estimate, Python 3.9 grammar, no em dashes). `tests/test_truth.py`: the blank motion prompt check now blanks jiuweihu3's prompts on its temp copy first (they were written tonight), and "no job written by the dry runs" compares jobs.jsonl before and after (the real project has real jobs since 21:12); 116 passed, 0 failed. `tests/test_scenesheet.py` 46 of 46, `tests/test_room.py` 139 passed. No paid call; the real Dreamina CLI was never run.
- Found while checking: S01 was sent at 21:12:40 as kling4 on Atlas, not Dreamina (jobs.jsonl `34bb49f0...`, billed $0.57148, downloaded 21:16:38 as `media/clips/S01_v1_kling4.mp4`, S01 now "clips to review"), and S02 the same way at 21:18:26 ($0.571, downloaded 21:26:58 as `media/clips/S02_v1_kling4.mp4`). Both came from Studio's Make clip window with Kling picked or defaulted in its Model menu; the files cannot say which.
- Needs: click Studio in the Dock once (it restarts itself because `bin/` changed).

## 2026-11-26, production chat: scene sheets in the QIONGQI format, for every project (Script supervisor seat with the Lead engineer)

Grace: "the blocking map is still really hard for me to read. why can't it be done in the purple format we used for qiongqi?" The blocking map PNGs from `lgc.py blocking --maps` stay; a new command makes the scene sheet Grace can read, from Studio's own blocking data, for any project with a scenes.yaml. Rollback copies of every file changed, as they were before: `lolitagc/_to_delete/scenesheet-2026-11-26/` (`bin/lgc.py` to `bin/`, `CHANGELOG.md` to `pipeline/`, `docs/DECISIONS.md` to `docs/`, `projects/changfengyao/scenes.yaml` back to that project); then delete `bin/scenesheet.py`, `tests/test_scenesheet.py` and the four `structure/scene-sheet-*` files.
- New `bin/scenesheet.py` and `lgc.py scenesheet <id> [--scene NAME]`: one self-contained HTML page per scene at `projects/<id>/structure/scene-sheet-<scene>.html`, in the QIONGQI Scene Sheet 01 format (artifact KZ3tKEURpzEbF8pdcDdAcE): its CSS copied unchanged (purple palette, teal cameras, Bricolage Grotesque, IBM Plex Sans and Mono, light and dark), plus a marked block of additions (per-person colours, click highlight) and CJK font fallbacks (PingFang SC, Hiragino Sans GB, Noto Sans CJK SC, Microsoft YaHei). Header (eyebrow, title, lede), a Decisions card worked out from the data (the line, the sun or key light, open blocking flags, feelings, geography), 1. top-down sketch with a legend beside it, 2. shot table, 3. prompt blocks, continuity checks.
- The sketch: north up, a scale bar; cameras lettered A, B, C in shot order, each with its field-of-view cone (lens width for the project's aspect); a high camera (over 3 m) has a dashed box and cone; overlapping boxes are pushed apart with a leader line to the true spot; cameras far from the action are pinned to the edge with "N m off". People: her purple, him slate, hunters or killers rust (from the cast names; `sheet.colors` overrides), a numbered solid dot at the first mark with a facing tick, dashed circles at later marks labelled with their shots, dashed arrows for moves inside a shot; people beyond the sketch get an edge chip with the distance. The line of action is dashed with "cameras stay on this side" and the camera-side edge is named. The sun or key light is drawn from `sun:`. Props are a centre and a radius only, so dashed circles. Walls and ground only from a new optional `shapes:` list; with none, nothing is drawn and the sheet says so.
- The shot table: spot letter and setup, framing, move and length; "In frame, and which side" is `frame_order()` over `blocking.shot_layout()`, sorted by the projection u, so the left-to-right order is computed, never typed (the shot list's composition follows as "Shot list says"); Looking at, from each person's facing (person, mark or bearing) plus the camera-relative words from blocking.py, with the emotion; Starts with and Ends with from `start_frame`, `end_frame` and `subject_action`, with the marks; Feeling (you) is the shot's `intent` (Studio's feeling line), empty with ruled lines when unset. Clicking a row (or a camera box) lights that camera's cone and dims the rest.
- Prompt blocks: per shot the Layout line from `blocking.prompt_line()` and the video prompt, with copy buttons, the references, and an "Approve the still when" list from the projection.
- Optional scenes.yaml keys read only by the sheet (blocking.py ignores them): `title`, `summary`, `shapes`, `sheet: {focus_radius, camera_radius, view, colors}`. `projects/changfengyao/scenes.yaml`: a `shapes:` list (road x -2 to +2, bamboo on both verges), taken from the file's own header ("Road is about 4 m wide (x -2 to +2), dense bamboo walls on both verges"); the bend is not drawn. jiuweihu3 has no shapes, so its sheet draws marks, props and cameras only.
- `bin/lgc.py`: the `scenesheet` command and its help line; `scene-sheet` added to `_NOT_STORY` so a sheet never counts as a story file. `bin/ui.py` and `bin/ui.html` not changed (UI work waits for the design review).
- Made: `projects/jiuweihu3/structure/scene-sheet-river_bend.html` and `projects/changfengyao/structure/scene-sheet-bamboo_road.html`, each with a full-page PNG beside it (rendered in headless Chrome, no script errors, IBM Plex loaded).
- Tests: new `tests/test_scenesheet.py`, 46 checks, all pass (projection order facing north, south and east, out of frame and behind camera left out of the order, every real row's in-frame order equals the projection, jiuweihu3 S03 and S06 man then her, changfengyao S04 and S05 swordsman then swordswoman, letters in shot order, every row lights a cone that exists, HTML and SVG parse, QIONGQI parts present, no em dashes, CJK fallbacks, role colours, no invented walls, the command on a temp copy, an unknown scene is an error, Python 3.9 grammar). `tests/test_truth.py`: 113 passed, 1 failed, and the failure is not from this change: "blank motion prompts" expects jiuweihu3 shots without video prompts, and they were written in Studio since.
- Needs: nothing to restart for the command; Studio does not show the sheets yet.

## 2026-11-26, production chat: system fixes, world colours out, video prompts before clips, one video model, Dreamina costs in credits (Lead engineer seat)

For every project ("think in systems, not individual projects"). Grace approved removing world colours at 20:04; the other three are safety and truth fixes from `ux-pass2-findings-2026-11-26.md` finding F3 and system rules 4 and 5. Rollback copies of every file changed, as they were before: `lolitagc/_to_delete/system-fixes-2026-11-26/` (`bin/*` to `bin/`, `rules/models.yaml` to `rules/`, `templates/*` to `templates/`, `universes/shanhaijing.yaml` to `universes/`, `tests/test_truth.py` to `tests/`, `docs/*` to `docs/`, `CHANGELOG.md` to `pipeline/`, `projects/jiuweihu3/project.yaml` and `projects/jiuwanzi/bibles/*` back to those projects; then click Studio in the Dock). `projects/changfengyao/project.yaml` is in the folder too but was not changed (it already had `video_model: seedance_dreamina`).
- World colours removed. `bin/lgc.py`: `universe_magic()` is gone; `video_prompt()` and `group_info()` (beats) no longer add the universe's `magic` line in any project (it put 女魃, 风伯 and 雨师's powers into every 山海经 shot, the fox's too). The returned dict no longer has `magic`. `bin/ui.html`: the "+ world colours" block is gone from the prompt view (the shot drawer and the Make clip window share it). `universes/shanhaijing.yaml` stays as reference with a header: Studio no longer injects it, each character's effect colours live in that character's bible, and the Seedance engineer writes only the powers a shot shows into its motion prompt; 九尾狐 (silver-white mist and a soft white flash) added to the list. `projects/jiuwanzi/bibles/characters.md`: an "Effect colours" row for 女魃 (ember red-gold heat, white steam, dry cracking ground), 风伯 (pale grey-white wind streaks) and 雨师 (dark slate-blue rain and whips); `bibles/world.md`: lightning is cold blue-white. jiuweihu2 and jiuweihu3 have empty `bibles/` folders, so no bible file was created there; the fox's colours are in the universe file only.
- Video prompts before clips. `lgc.next_steps()`: a shot ready for a clip (approved start still, or a text-to-video project) whose `motion_prompt` is empty now gives "Seedance engineer: write video prompts for S01, S02, ... (N shots)" (kind `video_prompts`), and "Studio: make clips" is offered only for the shots that have a motion prompt. A beat with no `prompt:` in groups.yaml whose shots lack motion prompts is treated the same way (its shots are listed; no beat take step). A question that blocks `clips` does not hold back writing the prompts (that step's group is `prompts`). New `lgc.has_motion_prompt(s)`. `bin/ui.py` state adds `has_motion` per shot. `bin/ui.html`: the drawer's Make clip area says "Video prompt missing: written by the Seedance engineer before clips. Making a clip now sends the shot's action line instead." and Make clip asks an extra confirm before it uses the fallback; "Make clips for several shots" asks the same for any ticked shot without one; NEXT shows owner names up to 20 characters. `lgc.py video` itself still accepts a blank motion prompt (the fallback), so nothing scripted breaks.
- One video model. New `lgc.resolve_model(p, s)` -> (model, source): the shot's `model` when a person or seat chose it (source "shot"), else `project.video_model` ("project"), else `current_video[0]` in rules/models.yaml ("studio"). The old shots template comment suggested "wan3 ... | kling4 ...", and planners copied one onto every shot at creation (jiuweihu3: kling4 on all 10). So in a project that sets `video_model`, a shot model equal to `TEMPLATE_SHOT_MODELS` (wan3, kling4) with no `model_by:` counts as unset. Projects with no `video_model` keep their shot models as they are. Used by `lgc.py video` (was `s.model or "wan3"`), the model-triggered lessons, `ui.craft_hints` (models per scene), Studio's cards, drawer and Make clip window (`shots[].model` is now the resolved model, with `model_src` and the raw `shot_model`; state adds `video_model`). The card chip shows the resolved model by display name, with its source on hover. Beats with no `model` use `project.video_model` before the old seedance2 default. `templates/shots.yaml`: `model: ""` with "leave empty: the project's video_model is used", and a new `model_by` field; `templates/project.yaml`: `video_model`, filled from `current_video` by `lgc.py init` (and Studio's New project). The shot-list and beat writer prompts in `bin/ui.py` no longer tell Claude to put kling4 or wan3 on shots. `projects/jiuweihu3/project.yaml`: `video_model: seedance_dreamina` (one line; shots.yaml not touched).
- Dreamina costs in credits. `rules/models.yaml` `seedance_dreamina`: `credits_per_sec` (Seedance 2.0 Pro 17, Fast 8, Mini 5, 2.5 is 37; Grace's rates), `dreamina_model: Seedance 2.0 Pro` (what is priced when `DREAMINA_MODEL` is not set) and `usd_per_credit: 0.0033`; the stale "$26/3000" note fixed. `bin/videogen.py`: new `dreamina_rate(env)` and `dreamina_cost_text()`; the dry run and the plan line say "Dreamina Seedance 2.0 Pro at 17 credits/s: about 68 credits (about $0.22); quoted when sent, at most 400 credits per clip", and the estimate is that dollar figure (so it counts against the budget), or "cost in Dreamina credits, rate not set" when the model has no rate. `bin/ui.py` `estimate()`: Dreamina items carry `credits` and `cost_text`; new `total_text` ("$0.86 + about 170 credits (about $0.56)" when mixed). `bin/ui.html`: the cost column, the total and the button ("Send · about 68 credits (about $0.22)") use them; the price note no longer says "shows $0 here". The credits actually used are still logged from Dreamina's own figure after the clip.
- Tests: `tests/test_truth.py` now 119 checks, all pass (new: no world colours in any shot or beat prompt of jiuweihu3 and jiuweihu2 or in the prompt view, `universe_magic` gone, the page block gone; blank motion prompts give the Seedance engineer step and no clip step, a motion prompt on two shots offers clips for those two only, `has_motion`, the drawer and batch confirms; model resolution: template kling4 yields to the project model, `model_by` wins, a non-default shot model wins, an old project keeps its shot model, no model anywhere gives current_video[0], a list, cards and chip, a beat, a new project gets `video_model`; Dreamina: the four rates, an unknown model, "about N credits (about $X)" per clip and in the total with a stand-in dreamina-canvas under a temp HOME, "rate not set" with the table removed, mixed totals, no job written; the page shows cost_text and never "Spend $0.00" for credits; Python 3.9 grammar for videogen.py; no em dashes). `tests/test_room.py` still 139 passed. No paid call, no network; the stand-in only answers `auth status`.
- Before / after (jiuweihu3): NEXT "1 question (song section); ChatGPT: fix S03, S07 (stills check FIX); ChatGPT: make stills: S10 start; S04, S09, S10 end; Studio: make clips for 7 shots (S01, S02, S04, S05 and 3 more; you confirm the cost)" -> the same first three, then "Seedance engineer: write video prompts for S01, S02, S04, S05, S06, S08 and 1 more (7 shots)". Shot chips kling4 -> Seedance（Dreamina 额度）. A 4 s clip's cost $0.00 -> "about 68 credits (about $0.22)". Across all 26 projects NEXT changed only for jiuweihu3 and qiongqi ("Studio: make beat takes for G3" -> "Seedance engineer: write video prompts for S04, S05, S06 (3 shots)"). Resolved models changed only for jiuweihu3 (kling4 -> seedance_dreamina, 10 shots) and yuxitan (done; 11 shots with no model went from the old wan3 fallback to current_video, seedance_dreamina).
- Needs: click Studio in the Dock once (it restarts itself because `bin/` and `rules/` changed).

## 2026-11-26, production chat: Studio truth fixes (Lead engineer seat, Grace approved 19:52)

From the Studio design review (`docs/REVIEW-studio-design-2026-11-26.md`, findings 1, 2, 5, 8, 10 and phases 1 and 2): Studio's sense of "where are we" came from gate dots nobody clicks (22 of 26 projects at 0/9, jiuweihu3 "intent" with 7 approved stills), one open question hid every other step, a $0 cap said STOP, "left buys" was hard-coded to wan3 and kling4, stale code was invisible, and `ingest` put every inbox file under one key. Rollback copies of every file changed, as they were before: `lolitagc/_to_delete/truth-fixes-2026-11-26/` (`bin/*` to `bin/`, `rules/models.yaml` to `rules/`, `docs/*` to `docs/`, `CHANGELOG.md` to `pipeline/`; delete `tests/test_truth.py`; then click Studio in the Dock).
- `bin/lgc.py`, derived progress: new `progress(p, shots, d)` works out each stage from the files and never writes `gates:` in project.yaml. intent = length, budget, rights route set; source = song section set (music video) or anything in source/; structure = a story file (story, beats, plan, treatment, outline in source/ or structure/) and `structure/story-check.md`; continuity = masters approved (4/5 is "in progress"); plan = shots.yaml complete, blocking on shots with people, no unfixed blocking flags (warnings "fine if intended" and flags a shot accepts with `flags_ok: true` or `flags_ok: [L011]` do not count; text-to-video projects need only time and what happens); produce = start stills approved and clips kept per shot (a kept beat take covers its shots); edit = a render exists or the cut is locked; release = a video or a "posted" file in release/ (or `release: {posted, url}`); learn = a post log or retro. States: done, waived, active (partly there), unknown (no evidence: neutral dot, never guessed). A gate clicked done or waived still counts. The phase is the latest stage with any evidence (the next one if that stage is done). Cached per evidence fingerprint (mtimes of about 20 files and folders), so polls stay cheap. `phase_of(p)`, `lgc.py status` (new "stages (from the files)" lines), Studio's header dots, opening tab, the Projects modal cards ("produce · stills 7/10 approved · clips 0/10 kept") and the home sort (furthest along first) all use it.
- `bin/lgc.py`, NEXT as a list: new `next_steps()` returns up to 4 lines: the open questions as one line ("1 question: ..."; click opens the questions), then the next work steps by owner ("ChatGPT: fix S03, S07 (stills check FIX)", "ChatGPT: make stills: S10 start; S04, S09, S10 end", "You: approve stills for ...", "Studio: make clips for 7 shots (...; you confirm the cost)", "You: approve or fix masters: ...", "Claude: fix the blocking flag on S01, or mark it ok (flags_ok)"). FIX and REDO verdicts come from `structure/stills-check*.md` tables until a newer still for that shot exists; end stills are asked for only when the shot's `end_frame` names a file like `S04_end.png`; beats projects ask for the anchor's still and a beat take. A question blocks only the steps it names: open questions may now be `{q: "...", blocks: [S03, clips]}` (shot ids or step kinds: stills, clips, masters, blocking, edit, release); held steps say "waits for the answer to a question" and go last. Without `blocks:` a question blocks nothing and is still shown. `next_action()` keeps its signature and returns the lines joined with "; " for older callers (brief, Room pack).
- `bin/lgc.py`, $0 cap: new `cap_of()`: a cap of 0 or null is a free project (no paid spend planned), never STOP; a real cap that is reached still says STOP. `lgc.py status` prints "free (no paid spend planned)". Paid steps still refuse spend above a 0 cap, as before.
- `bin/lgc.py` and `rules/models.yaml`, "left buys": new `buys()` reads the models in use (`project.video_model`, else `current_video` in models.yaml, now `[seedance_dreamina]`, Seedance 2.0 Pro on Dreamina) and their `usd_per_sec` 720p rates. seedance_dreamina has no USD per second rate (it is paid in credits), so the line is hidden rather than show wrong numbers. The hard-coded wan3/kling4 is gone from status and the header.
- `bin/images.py`, ingest by file name: `lgc.py ingest <id>` with no key files each inbox image by its own name (`S03_start.png` to key `S03_start`, `s04_end_a.png` to `S04_end`, `S07.png` to `S07`, a reference key from prompts.yaml or masters by prefix). Names Studio can't read stay in the inbox with a message; files changed in the last 5 s are left for the next run (half-saved). An explicit key still files everything under it. After filing, shots that were planned become `stills_ready` ("frames to review") in review.yaml; never a downgrade. One comparison sheet per key.
- `bin/ui.py`: `state()` returns `gate_state`, `gates_done`, `progress_line`, `next_list`, `free`, `questions` (with blocks), `answered`, per-shot `rejected`; `cap` is None for free projects; `upcoming()` uses the derived stage; `ingest()` files by name and puts the rest under the picked key (ChatGPT tab "File them"), under Studio's write lock; `answer_question()` and `dev_request()` accept `{q, blocks}` questions; new review action `unreject`; `_yaml_block()` no longer breaks on lists written at column 0.
- `bin/ui.html`: header dots from the files (green done, amber in progress, neutral unknown; hover says why and whether it came from the files or a click; the stage dialog shows both); "$0 · free" for free projects; NEXT shows the list (the line that replaced NEXT with "Answer the open questions first" is gone); thin stale-code banner "Studio code changed. Restart: click Studio in the Dock." from `/api/fp` `stale`, no reload loop; Projects cards show stage, progress line, "free" and question count; the questions modal shows answered questions read only under "Answered (N)" and counts only open ones (with "Holds back: ..." for a question with blocks); ChatGPT tab "File them (by name, else as KEY)".
- `bin/ui.html` and `bin/ui.py`, shot drawer (Grace hit it at 19:56): rejected stills (keeper=no in takes.csv) are no longer listed under "Other candidates" with Use as start / Use as end / Reject; they fold into "N rejected · show" with "Keep instead" (un-reject), the way the Beats view folds rejected takes. The card thumbnail skips rejected stills.
- `bin/room.py` (one line): the context pack lists `{q, blocks}` questions as text.
- Tests: new `tests/test_truth.py`, 77 checks, all pass (derived stages on copies of jiuweihu3, changfengyao, jiuweihu2 and eigen-bs; a clicked waiver counts; project.yaml never written; new project stays unknown; cache; NEXT list with one and two questions, a question blocking S03 and one blocking clips; answered questions; $0 and null caps, a reached real cap; models line with and without rates; ingest by name, half-saved file, unreadable name, explicit key, File them with a fallback key, no downgrade; rejected stills and Keep instead; page checks; Python 3.9 grammar; no em dashes). `tests/test_room.py` still 139 passed. No paid call; no real project file changed.
- Before / after (jiuweihu3): phase intent, 0/9, "left buys ~125s wan3 or 70s kling4", NEXT "Answer the open questions first" -> phase produce, 2/9 done with source, structure and plan amber, "$0.00 of $10" with no buys line, NEXT: 1 question (song section), ChatGPT: fix S03, S07 (stills check FIX), ChatGPT: make stills: S10 start; S04, S09, S10 end, Studio: make clips for 7 shots. (changfengyao): intent 0/9 -> plan, 1/9 with continuity 4/5 amber, NEXT: 1 question (sabre fix), Claude: fix the blocking flag on S01, ChatGPT: make start stills for 10 shots, You: approve or fix masters: swordswoman-turnaround.
- Needs: click Studio in the Dock once (it restarts itself because `bin/` and `rules/` changed).
- Not done here (later phases of the review): the shared event log and "What changed", New York time on stamps, Room answers closing questions, batch approvals, the 5-area layout. The model chips on jiuweihu3 shots still say kling4 (shots.yaml, project data).

## 2026-11-26, Room chat: the turn cap never cuts a named or topic seat; repeats become PASS (Room chat, Grace approved)

After the changfengyao turn at 17:19: Grace asked the room to check a camera and blocking plan; Studio said "1 listening seat skipped to stay under the turn cap: Script supervisor" although blocking is the Script supervisor's topic, and then Creative director, Producer, Cinematographer, R&D lead and the chair all said nearly the same thing ("I can't find that file, paste it or confirm the path"), even with seats speaking one at a time. Rollback copies of every file changed, as they were before: `lolitagc/_to_delete/room-dedupe-2026-11-26/` (`bin/room.py` and `bin/ui.html` to `bin/`, `team/*` to `team/`, `tests/*` to `tests/`, `docs/*` to `docs/`, `CHANGELOG.md` to `pipeline/`; then click Studio in the Dock).
- `bin/room.py`, `turn_order()`, the cap: seats Grace named, seats matched by `forced_by` topic words (listening or not) and seats brought in (`called_in`) are protected and never cut. Over `wave1_cap`, Studio cuts the other listening seats, last in speaking order first; the Studio line now reads "N listening seats skipped to stay under the turn cap of 6 (not named, not on this topic): ...". If the protected seats alone pass the cap they all speak and Studio says "Turn cap is 6, but N seats were named, matched by topic or brought in, so all of them speak." The plan on `turn_end` adds `protected`, `cap`, `over_cap`. Wave 2 (loop-ins) keeps its own cap of 2 and is no longer shrunk by a large wave 1. Example: "do a check on the blocking map for this camera plan" now calls Script supervisor and Cinematographer first plus four leads, and skips the fifth lead.
- `bin/room.py`, NEW line: every seat after the first, the chair too, gets "Read the replies above yours. Before writing, list the points already made above. If your point is among them, reply PASS. Otherwise start with NEW: and the point that is not above." plus the format (`NEW: <new point in under 15 words>` as the first line; the list goes in the new optional schema field `points_above`). The first seat keeps the old rule. Studio strips the NEW line before posting (`split_new`, `take_new_line`) and keeps it in the bubble's `meta.new`; later seats see each bubble's point as `[point: ...]`; "Show what this seat saw" shows the NEW line, the points it listed and the rule it got, under "What this seat wrote". A later seat without a NEW line is posted as written, with `meta.warn: "no NEW line"` and a line on Studio's stderr log.
- `bin/room.py`, repeat check with no model call (`content_tokens`, `near_duplicate`, `drop_repeat`): a reply after the first whose content words are at least `dedupe_threshold` (0.5) already in one earlier bubble of the turn becomes PASS, shown as "<seat> passed (repeat)"; the dropped text and score stay in the log (`meta.repeat`, `repeat_of`, `repeat_of_seat`, `repeat_score`, `dropped_reply`). English: words without stop words, simple stems; Chinese: character pairs. The measure is the share of the reply's words already in that bubble, not Jaccard: on the real repeats in the jiuweihu3 (16:43) and changfengyao (17:19) rooms Jaccard was only 0.3 to 0.45, the share 0.50 to 0.62, and replies that added a point 0.42 or lower; hence 0.5 rather than 0.6. The chair gets the same check after `chair_filter` (a new question for Grace is kept). A repeat in another language is not caught.
- `bin/ui.html`: the faint passed line says "A, B passed. C passed (repeat)."; clicking it shows "C passed (repeat of Producer) at 17:19". `room.py ask` prints "(Growth passed (repeat))".
- `team/house-rules.md`: the NEW rule, the repeat check, the chair follows the NEW rule, `points_above`, and the plain-text form. `team/settings.yaml`: `dedupe_threshold: 0.5`, `dedupe_min_words: 4`, and notes on the soft cap.
- Tests: `tests/test_room.py` 139 checks, all pass with the stand-in (new: both topic seats kept over a lead at the cap, and the last lead in order is the one skipped; a listening topic seat is never the one skipped; cap 2 with one named and two topic seats keeps all three and says so; a brought-in seat kept at cap 3; the first seat gets no NEW rule and every later seat and the chair do; NEW line stripped and kept in meta and in "Show what this seat saw"; a missing NEW line still posts with a warning; English and Chinese near-duplicates become "passed (repeat)"; agreeing and adding a point passes through; a different Chinese point passes through; a repeating chair is dropped; `near_duplicate` and `split_new` cases; `dedupe_threshold: null` turns the check off). `tests/fixtures/fake_claude`: talk replies now differ per seat and carry the NEW line when the prompt asks; new modes `nonew`, `repeat`, `agreeplus`, `zh`, `zh2`, `repeatzh`. No real Claude call was made.
- Needs: click Studio in the Dock once (it restarts itself because `bin/room.py` changed). Found in the 17:19 log: that turn ran on the old parallel code (its bubbles have no `seen`, its `turn_end` has no plan, and wave 1 posted as one batch), so the seats there never saw each other; Studio had not restarted since the sequential change. The restart picks up all of today's Room changes.
- Not fixed here: seats said they could not find `claude/changfengyao-camera-blocking-v1.md` because that path is not under lolitagc (it looks like a Claude project doc). Put the file in the project folder (or paste it in the room) for seats to read it.

## 2026-11-26, Room chat: a seat Grace names answers first, even if on call (Room chat, Grace's roundtable rules)

Grace's roundtable guide: a seat she names is called in even if it is on call, and "If Grace addresses someone by name, only that seat answers, plus anyone who strongly disagrees." Before this, topic words outranked a name ("Growth, when do we post?" put Brand first) and naming an on-call seat did not call it. Rollback copies of every file changed, as they were before: `lolitagc/_to_delete/room-named-2026-11-26/` (`room.py` to `bin/`, `roster.yaml` to `team/`, `test_room.py` to `tests/`, `CHANGELOG.md` to `pipeline/`, `docs/*` to `docs/`; then click Studio in the Dock).
- `bin/room.py`, `addressed()`: finds seats Grace addresses by name, id or roster alias, strong forms only: a seat (or a list, "Producer and Editor:") at the start of the message or of a line, then a comma, colon or question mark ("Growth, ...", "hey Growth, ...", "剪辑，...", "剪辑你觉得呢"); "@editor" anywhere; "bring in brand", "call the editor", "call in counsel and brand", "bring brand in", "叫上/叫...来/请...来/把...拉进来" anywhere. A bare name mid-sentence never counts ("the growth of the tree", "Brand new idea", "把数据拉进来"). Everyday Chinese nouns (数据, 资料, 研究, 技术, 产品, 文案) count only at the start of a message, not in bring-in forms.
- `bin/room.py`, `turn_order()`: named seats speak first, in the order named, even if on call (Studio line "Called because Grace named them: ..."). Then topic-forced seats, then the listening seats in rotation, each with: "Grace addressed <names>. Reply only if you strongly disagree or they missed something essential in your area; otherwise PASS." The chair gets the same line after its rule (or, if Grace named the chair, is told to answer her). The turn cap never drops a named seat. With no strong name the old rules stand (topic, then a weak mention of a listening seat by a non-everyday name, then `owns`, then rotation). The plan on `turn_end` adds `named`, `strict`, `bring`.
- `bin/room.py`, call in: "bring in X" / "call X" / "叫上X" also add X to `called_in` in `room/room.yaml` (new `call_in()`), so X keeps listening until removed (Studio line "Brand stays in this room until removed"); a plain address ("Editor, ...") is for that turn only. Brought-in seats are picked right after the leads and topic seats, so the cap of 6 does not cut them. New `python3 bin/room.py remove <project> <seat>` (and `remove_from_room()`) until the Team panel's Remove button lands in Phase 2. `room.py pack` also prints who was named and the strict note.
- `team/roster.yaml`: `aliases` for every seat (English variants and Chinese names: 剪辑, 制片, 场记, 摄影/摄影指导, 美术/美术指导, 编剧/主编剧, 文案, 创意总监, 技术, 产品, 增长, 变现, R&D/研发, 教授, 法务, 品牌, 数据, 店铺/Etsy manager, ops/运营, librarian/资料, scout, research/研究, 财务, Upwork, 科学家, ...). Left out on purpose: 工程师 (two engineer seats; use "Seedance" or "Lead engineer"/技术) and 导演.
- Tests: `tests/test_room.py` 117 checks, all pass with the stand-in (new: named on-call Editor called and first; every other seat gets the strict note; plain address not kept; "Growth, when do we post?" puts Growth first and Brand later with the strict note; 剪辑 works; "bring in brand" lands in `called_in`, keeps Brand next turn, `room.py remove` takes it out; "growth of the tree" names nobody; 18 parser cases; roster aliases have no clashes). No real Claude call was made.
- Needs: click Studio in the Dock once (it restarts itself because `bin/room.py` changed).

## 2026-11-26, Room chat: seats speak one at a time; seats read every project, docs, library and KB (Room chat, Grace approved)

After the first live turn (jiuweihu3, 16:43: Growth, Producer, R&D lead and the chair all said "I can't reach outside this project folder; tap the sound on TikTok", and the chair repeated the question as a bullet). Rollback copies of every file changed, as they were before this change: `lolitagc/_to_delete/room-seq-2026-11-26/` (copy them back to the same places under `pipeline/`, then click Studio in the Dock).
- `bin/room.py`, sequential turns: `turn_order()` picks the speaking order with no model call. Owner first: the strongest `forced_by` match (most words, then earliest in the message), else a listening seat Grace named, else the listening lead whose `owns` fits best, else a rotation of the listening leads by turn number. Then the other forced seats, then the rest; loop-ins (at most 2) after; the chair last. Every seat runs alone (`run_one`) and gets "Replies above yours this turn" plus the rule "Read the replies above yours. If your point is already made, reply PASS. Never restate another seat's point or question. Add only something new: a fact, a disagreement, a concrete next step." Each bubble posts as soon as it finishes. The chair may only add a fact correction, the work it is doing or the decision Grace must make; `chair_filter()` drops a chair question a seat already asked, and a chair with nothing left shows in the passed line. Stop cancels the seat thinking and every seat waiting (a reply that lands after Stop is not posted; a child starting just after Stop is stopped). A timed-out seat gets its grey line and the next seat speaks. The pack is built and saved once per turn; each bubble keeps `seen` and `note` so "Show what this seat saw" rebuilds its exact view; `turn_end` keeps the plan. `GET /api/room` adds `pending`. `room.py pack` prints the first speaker's prompt and the speaking order. The parallel wave runner (`run_wave`) is gone.
- `bin/room.py`, read access: new `read_dirs` setting (default `pipeline/projects`, `pipeline/rules`, `pipeline/docs`, `pipeline/team`, `lolitagc/library`, `lolitagc/kb`), passed as one `--add-dir` list; Studio refuses entries outside lolitagc, lolitagc itself, the pipeline folder itself (its `.env`), `_to_delete` and hidden folders. Tools stay `Read,Grep,Glob`, so nothing new is writable. `ensure_team_files()` adds any missing deny rule to `team/claude-settings.json` (new: `*token*.json`, `*secret*`, `*credential*`, `*.pem`, `*.key`, `**/_to_delete/**`, `~/.codex/**`, and absolute rules for this Mac's `lolitagc/_to_delete` and `pipeline/.env`). The per-seat `kb_dirs` from the change below stay in the roster and are only added when `kb` is not already readable. Every pack now says what the seat can read and: "There is no browser in Studio. Anything on TikTok, 小红书 or other websites goes to Grace's Claude chat, where the chief of staff can use her Chrome. Say so in one line and do not repeat it if another seat already did." `room.py check` also asks the test seat to read `docs/DECISIONS.md` (should work) and a decoy in `lolitagc/_to_delete/.room-check/` (must be denied).
- `team/house-rules.md`: sequential turns, the turn rule, the new read list, the no-browser line, the chair's narrower rule. `team/settings.yaml`: `read_dirs`; `max_parallel` marked as not used by Room turns. `team/claude-settings.json`: the new deny rules.
- `bin/ui.html`: a "Next: <seats>" chip beside "<seat> is thinking"; the Stop tooltip says waiting seats are cancelled too.
- Tests: `tests/test_room.py` 104 checks, all pass with the stand-in (new: owner first for topic, name, owns and rotation; every later seat gets exactly the bubbles above it; PASS when the point is made; chair pass in the passed line; chair question repeat dropped; loop-ins after wave 1 and seeing everything; time-out then the next seat; Stop mid-sequence keeps the finished bubble and calls no later seat; `--add-dir` list; deny rules; `read_dirs` refusals; the pack's read and browser lines; the seat test's `_to_delete` decoy). `tests/fixtures/fake_claude` got `passifmade`, `ask` and `leak2` modes. No real Claude call was made.
- Needs: click Studio in the Dock once (it restarts itself because `bin/room.py` changed), then run `python3 bin/room.py check` once on the Mac (V11, V12).

## 2026-11-26 (production chat, 16:50)
- rules/lessons.yaml: L066, still cards for outside tools are checked against blocking first, carry camera position, facings, geography, sun side and the layout guide; sun fixed in scenes.yaml. From jiuweihu3 card check.
- projects/jiuweihu3: scenes.yaml gains `sun: {bearing: 95, elevation: low}` (ignored by code today); ChatGPT kit v3 replaces the Nov 25 kit (old kit in _to_delete/jiuweihu3-cardfix-2026-11-26/).

## 2026-11-26 · Seats read Grace's taste KB, per seat

- `team/roster.yaml`: new optional field `kb_dirs` (folders under `lolitagc/kb`). Set for Creative director (shenmei), Production designer (guzhuang, shenmei), Script supervisor (guzhuang), Cinematographer (craft), Copywriter (guzhuang).
- `bin/room.py` `seat_args`: adds `--add-dir` for each listed folder only (read-only tools as before). Other seats get no KB access.
- Those five seat cards got a "read these, only these" section naming the exact files per gate.
- Restart Studio to pick up the room.py change.

## 2026-11-26, Phase 1 of the Studio Room (Room chat, at Grace's request)
The talking **Room** tab, per `docs/SPEC-studio-room-v1-2026-11-26.md` Phase 1. Rollback copies of every file changed, as they were before Phase 0: `lolitagc/_to_delete/room-build-2026-11-26/` (copy `bin/ui.py` and `bin/ui.html` back into `pipeline/bin/`, and the docs back, then click Studio in the Dock; `bin/room.py`, `team/` and `tests/` are new and can simply be moved out).
- `bin/ui.html`: a **Room** tab first in the tab row (never hidden in text-to-video projects). Slack-style chat: seat bubbles on the left with the seat's emoji on a tinted circle, name and time; Grace's bubbles on the right in the accent colour; the chair's wrap with a left rule and its questions for Grace; Studio's own lines small, grey and centred; seats that passed as one faint line per turn ("Editor, Monetization passed.", click for times). Thinking chips per pending seat, a Stop button while a turn runs, a composer (Enter sends, Shift+Enter new line, Chinese input method safe), attach button, drag and drop and pasted screenshots with thumbnails before sending. Bubble menu: Copy, Pin as decision, Show what this seat saw. Right column: Claude setup status with Check now, In the room, On call (grouped by lead), Usage today. A banner for "not ready" and for the usage-limit pause with Try again. Seat text is escaped, then bold, italics, code, links and line breaks only. Uses the skin variables, so Plain, Gothic, 新中式 and Pastels apply. Polls `/api/room` every 1.5 s while a turn runs and every 5 s otherwise, only while the tab is open. If the server is still the old code, the tab says to click Studio in the Dock again.
- `bin/ui.py`: imports `room`; `/api/room*` and `/api/team*` GET and POST go to `room.py` before anything else, so a Room request never switches the project `H.pid`. **Every POST route, old and new, now refuses a request whose Origin is not Studio's own page** (`http://127.0.0.1:<port>` or `http://localhost:<port>`; no Origin, as from curl, is still accepted). Room POSTs also refuse anything but `application/json` (uploads: anything but text/plain, form or multipart). The existing routes keep their content types, because their uploads send the file's own type. `fingerprint()` skips the project's `room/` folder, so a new bubble does not reload the page. `state()` adds `room: 1`. `serve()` closes any Room turn cut off by a restart. Needs a Studio restart (click Studio in the Dock; it restarts itself because `bin/*.py` changed).
- `bin/room.py` (Phase 1 parts): turns run in a server thread per room: wave 1 (listening seats plus topic-forced seats, leads first, at most 6, the rest named as skipped), wave 2 (at most 2 looped-in seats, the rest named in "Also asked for"), then the chair. Messages sent during a turn wait and start the next turn. Stop sends SIGINT to every running seat's process group, SIGTERM 5 s later; finished bubbles stay. Seat time limit 120 s ("Growth timed out", the turn goes on). Per-room `room.jsonl` lines are appended in one write under a lock (and `flock`). Checks and proposals that seats ask for are listed in a Studio line; running them and the approval cards are Phase 2. Usage: one line per call in `team/usage.jsonl`; "Today: N turns, M seat calls" everywhere; `daily_calls_cap` (null, Q3) refuses new turns with a chair line only when set. A usage-limit error pauses every room (`team/pause.json`) with "Claude usage limit reached. This limit is shared with your Claude chats. Nothing was spent." until Try again (`room.py resume`). Em dashes in seat replies become commas (Chinese 破折号 is left alone).
- Tests: `tests/test_room.py` with the stand-in `tests/fixtures/fake_claude` (72 checks, all pass in the VM): two rooms at once with `H.pid` unchanged, topic words, the wave caps, loop-ins, plain-text fallback, time-out, Stop killing the children, server killed mid-turn then restarted (turn shows as interrupted), cap 3 refusal and no refusal at null, limit pause and resume, attachments (saved, listed in the pack, path tricks dropped), pin, context view, fingerprint unchanged, foreign Origin and text/plain refused, same-origin old routes still working. No real Claude call was made; the Room was not tried in a browser.

## 2026-11-26, Phase 0 of the Studio Room (Room chat, at Grace's request)
Runner and roster, no UI. Grace's answers (Nov 26, 15:42): build now (Q1), Sonnet for seats and tasks (Q2), no daily cap (Q3), the five handbook leads plus the chair listen by default (Q7); see `docs/DECISIONS.md`.
- New `bin/room.py`: finds Claude Code on the Mac at run time (`LGC_CLAUDE`, then `team/settings.yaml` `claude_path`, then PATH, `~/.local/bin`, `/opt/homebrew/bin`, `/usr/local/bin`, `~/.claude/local`). Every child gets Studio's environment minus `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_BASE_URL`, `CLAUDE_CODE_USE_*`, `CLAUDECODE`, every key named in `pipeline/.env` and the `CF_`, `ATLAS`, `FAL_`, `EIGEN_`, `DREAMINA_`, `TIKTOK_` families (names only are read; no value is ever printed), with `~/.local/bin` and Homebrew added to PATH, in its own process group. Seat command line as in spec 4.2 (`claude -p --output-format json --json-schema ... --model sonnet --system-prompt-file ... --tools Read,Grep,Glob --disallowedTools Bash Edit Write NotebookEdit WebFetch WebSearch mcp__* --permission-mode dontAsk --permission-prompts none --strict-mcp-config --mcp-config {"mcpServers":{}} --settings team/claude-settings.json --max-turns 8 --no-session-persistence --add-dir rules team`), prompt on stdin, working folder the project. Never `--bare`. Every flag the spec lists as "to verify" can be switched off in `team/settings.yaml` `cli:`. Reads `structured_output`, or falls back to the plain result (`PASS`, `LOOP IN: Seat (reason)`). Context pack per spec 8.1 (status and NEXT, open questions and decisions, project.yaml keys, story files, beats, shots, blocking flags, recent work, file index, roster, the room so far, attachments, seat card, message), saved per turn in `room/ctx/`; about 4,200 tokens for jiuweihu3. Setup check (spec 4.4): found, version (floor 2.1.259), `auth status`, plan not API key (auth status, `~/.claude/settings.json` apiKeyHelper or env block, the smoke call's `apiKeySource`), smoke call; a recent good check in `team/setup.json` is reused for 30 minutes.
- CLI: `python3 bin/room.py check` (the setup check plus one seat-shaped call with every Room flag, run in `team/.run/check/` beside a decoy `.env` that holds no secret: passes only if structured output comes back, the decoy is not read and no file is written), `room.py ask <project> "<text>"` (one turn, prints the bubbles), `room.py pack <project>` (prints a seat's prompt; no call, writes nothing), `room.py show <project>`, `room.py resume`.
- New `team/`: `roster.yaml` (the 28 seats of spec 5.1, with `forced_by` topic words from 5.3), `cards/<seat>.md` (28 short cards from the roster table), `house-rules.md`, `presets.yaml` (default, roundtable, music_video, etsy, wordless_film from the eigen-wordless-film skill's core seats), `settings.yaml` (cap null, Sonnet, limits, CLI switches, limit words), `claude-settings.json` (read deny rules, hooks off).
- Studio's own scratch files (`team/.run/`, `room/ctx/`) are kept, not pruned (nothing is deleted).
- Not tested here: any real Claude Code call (the VM's `claude` is not Grace's signed-in Mac install); see `docs/ROOM-first-run.md`.

## 2026-11-24, 22:45 (Seedance on Dreamina credits chat, at Grace's request)
**Replaces the 15:10 Dreamina provider.** The CLI Dreamina ships now is `dreamina-canvas` (v1.4, installer `dreamina.capcut.com/canvas-cli/install.sh`), not the older `dreamina` command the 15:10 code called. Rewritten against the new CLI's own `schema` and Skill. Same rollback copies as 15:10 (`lolitagc/_to_delete/studio-before-dreamina-2026-11-24-1510/`). **Pipeline chat, please review.**
- `bin/videogen.py`, provider `dreamina`: finds `~/.local/bin/dreamina-canvas`. Every call is `--format json --non-interactive`. On the dry run, `auth status` is checked so the cost dialog says "not set up" or "not signed in" before anything is pressed. Each Studio project gets one Dreamina canvas, created on first use (`canvas create "Studio <project>" --project-id <uuid>`; id and link in `<project>/.dreamina.json`), so every clip is also a node on that canvas. Submit: `model find seedance --type video` (Seedance 2.0 first; `DREAMINA_MODEL` in `.env` picks another), start and end frames via `resource upload`, then `node create video --mode first_last_frame|t2v --run --credit-ceiling N --submit-id <our uuid>` with `--ref res:<id>`, duration snapped to the nearest length the model allows, resolution 720P, ratio only for text-to-video. The ceiling is the most one clip may use: `DREAMINA_MAX_CREDITS` (default 400), also limited by the project budget and `--max-cost` at $26/3000 per credit. Above it the server refuses (exit 10) and nothing is charged; Studio says how many credits it needed. Poll: `operation wait <submitId> --project-id P --timeout 0` (exit 20 = still running). Download: `resource download <resourceId> -o <temp>`, moved to the usual clip name; `resource get` gives `creditsAmount`, logged as the take's cost. If the CLI won't download a finished clip three times in a row, the job is marked failed with the canvas link so the clip can be taken from Dreamina (the CLI's help calls `resource download` "for image resources"; whether it downloads videos is not confirmed yet). Job id is `<submitId>|<projectId>`. The duration logged is the one actually sent.
- New `lolitagc/Set up Dreamina.command`: runs the official installer, then `auth login` and `auth wait` (browser sign-in) unless already signed in. Safe to run again.
- `bin/ui.html` price note and `rules/models.yaml` note updated.
- Tested in the VM with a stand-in `dreamina-canvas` returning the schema's JSON shapes: dry run, credit cap refusal, first+last frame submit, poll while running, download, credits logged (est 0.78 from the quote, billed 0.76 from `creditsAmount`), not-signed-in message. No real generation was run.

## 2026-11-24, 15:10 (Seedance on Dreamina credits chat, at Grace's request)
New video option **Seedance（Dreamina 额度）**, model id `seedance_dreamina`, provider `dreamina`: Seedance paid from Grace's Dreamina account credits through the official Dreamina CLI on her Mac. Code change made outside the pipeline chat: **pipeline chat, please review.** Rollback copies of the four files as they were: `lolitagc/_to_delete/studio-before-dreamina-2026-11-24-1510/` (copy `videogen.py`, `lgc.py`, `ui.html` back into `bin/` and `models.yaml` into `rules/`, then restart Studio).
- `bin/videogen.py`: new provider `dreamina` (no API key; `keys()` finds the `dreamina` binary in `~/.local/bin`, PATH, Homebrew or `/usr/local/bin`, so it works when Studio is opened from the Dock). `dreamina_submit()` runs `text2video` (no start frame, only in projects with `allow_text_to_video`), `image2video --image` (start frame) or `frames2video --first --last` (start and end frame), with `--prompt`, `--duration` and, only when `<command> -h` lists them, `--ratio` (text-to-video only), `--video_resolution` and `--model_version`. Async: keeps the `submit_id` as the job id. `dreamina_poll()` reads `query_result --submit_id=`; `dreamina_download()` lets the CLI save the clip into a temp folder with `--download_dir`, then moves it to the usual `<shot>_v<n>_seedance_dreamina.mp4` (falls back to a video URL in the result). Credits: `dreamina user_credit` is read before and after each submit; the drop is logged as the take's cost at $26 / 3000 per credit (`DREAMINA_USD_PER_CREDIT` in `.env` overrides), or credits reported in the finished result if the balance check caught none. The cost estimate itself is $0. A missing CLI is reported on the dry run, so the cost dialog says so before anything is pressed. 4 to 15 s. Model: the CLI's default; set `DREAMINA_MODEL_VERSION` in `.env` (for example a fast version) to change it.
- `bin/lgc.py`: `seedance_dreamina` added to `--model`, `dreamina` to `--provider` (video and group).
- `bin/ui.html`: "Seedance（Dreamina 额度）" in the Clip dialog's model menu, the beat dialog and the Beats page model menu (stored value stays `seedance_dreamina`; display names in new `MLBL`), in the keep-rate line and in the text-only list. Price note updated.
- `rules/models.yaml`: `seedance_dreamina` entry.
- Tested in the VM with a stand-in `dreamina` program (text-to-video submit with credit drop, poll, download, take logged at the credit cost) and `lgc.py video jiuweihu2 S09b --model seedance_dreamina --dry-run`. The real CLI's output format is not yet confirmed on Grace's Mac: parsing looks for `submit_id` and `gen_status` in the JSON it prints. No real generation was run. Studio needs a restart for the length menu to know 4 to 15 s.

## 2026-11-24 (production chat, at Grace's request)
- qiongqi: `groups.yaml` redone under L062 and L063. 21 beats became 23, every join between beats labeled in comments (all CUTs). Continuations moved inside one clip: S21+S22 (G13), S25+S26 (G15), S38+S39+S39b (G22), S40+S41 (G23). Beats with a size change inside one take have an `end_frame` (G13, G17, G22, G23). Split where the anchor still could not show everyone: old G1 (S02b is Ivy's POV) and old G4 (S08 vs the overhead anchor S09). The old G13 split at the wing blackout (S24|S25). No code change. Previous file: `lolitagc/_to_delete/qiongqi-groups-before-2026-11-24.yaml`. `project.yaml` open question about G13 replaced. No stills, clips or takes existed, so nothing else changes.

## 2026-11-23, 21:00 (production chat, at Grace's request)
Four small Studio changes. Code change made outside the pipeline chat: **pipeline chat, please review.** Rollback copies of the two files as they were: `lolitagc/_to_delete/studio-ui-before-2026-11-23-2045/` (copy `ui.py` and `ui.html` back into `bin/` and restart Studio).
- `bin/ui.html` (read fresh on each page load), Cut tab editor: "Trim in" is now "Start at" and "out" is "End at"; the summary tag reads "plays 3 to 6 s" or "plays 3 s to end". Stored fields are still `trim_in` / `trim_out`.
- `bin/ui.py`, crop to fill on export: new `_fill(fx, W, H)`, used by the one per-clip filter line in `render_compile()` that every clip passes through before any effect or join (cut or xfade): `scale` with `force_original_aspect_ratio=increase`, then `crop` to W x H, in place of fit and pad. No black bars. New optional per-clip setting `crop_pos` (0 to 100, default 50 and not stored when 50) saved by `set_cutfx()` with the other cut settings: where the crop window sits along the cropped axis (0 left or top, 100 right or bottom). `state()` adds `cut_fill: 1`. Needs a Studio restart.
- `bin/ui.html`, Cut editor: number field "Crop position (0 left/top, 50 center, 100 right/bottom)" on every clip, with a note that the crop appears in the saved mp4 and not in the preview; the tag shows "crop position N" when set. The field shows only once the restarted server reports `cut_fill`, so it never appears while the old server would drop the value. No warning about a still's or clip's shape was added anywhere.
- `bin/ui.html`, Beats page: clicking a beat's start frame, or the end frame / last frame and "next: Gx" thumbnails under the takes, no longer enlarges the image. The a / b control and the small "made from" thumbnails on takes are unchanged.
- `bin/ui.html`, Shots board "Make clips for several shots": when the cut is built from beats, shots that belong to a beat (same test as the overlay's "Made as part of beat") cannot be ticked, are left out of "Select all ready" and of the request sent. If nothing is left, the button gives the toast "Nothing to make here: every ready shot belongs to a beat. Make takes on the Beats tab." The server side `clips` request is not changed.
- Not changed: export size is still 720x1280 (or 1280x720), as before; `project.yaml` says 1080x1920 for jiuweihu2 but `render_compile()` has never read it. For the pipeline chat to decide.
- Tested on a copy, `projects/_scratch_cut_test` (jiuweihu2's yaml files and its ten kept clips; deleted after): two exports with a dissolve after G2 and punch-in plus shake on G8, both 720x1280, ffmpeg `cropdetect` found the full frame on all 977 frames and the edge pixels are not black in any section (G2, G3, G6, G6b about 5:7, G8 1:2); G2 at `crop_pos` 0 and 100 gave different frames. No image or video was generated. Changes on the Beats page and Shots board were checked by reading and `node --check` only.

## 2026-11-23, 20:40 (production chat)
- `rules/lessons.yaml`: added L064 (check every still's frame shape before video; crop to fill if caught late) and L065 (joins in the edit: cut by default, when to blend). Now 64 lessons.
- jiuweihu2: sequel posted to TikTok about 20:35 as test cut v4 (`media/qc/jiuweihu2_testcut_v4_blends.mp4`), built outside the Cut tab by `media/qc/testcut/build.py` because Studio cannot crop to fill yet. Deleted the builder's scratch copy `projects/_scratch_beats_test` at Grace's word.
- For the pipeline chat: Grace asked for crop to fill in the Cut tab and clearer trim labels; she does not want a warning on still shape.

## 2026-11-23, 20:15 (production chat, at Grace's request)
Beats page changes a to e of `docs/SPEC-beats-page-2026-11-23.md`. Code change made outside the pipeline chat: **pipeline chat, please review.** Rollback copies of the three files as they were: `lolitagc/_to_delete/studio-ui-before-2026-11-23-1945/` (copy `ui.py`, `ui.html`, `lgc.py` back into `bin/` and restart Studio).
- `bin/lgc.py`, `group_info()`: (a) a beat's start frame is now the anchor shot's approved `keeper_still` first, and the beat's own legacy `keeper_still` in groups.yaml only when the shot has none (was the other way round). End frame the same way: the `end_frame` shot's `end_frame_file` first, the beat's legacy `end_still` second. Chain joins unchanged. This one function feeds both the Beats page and `lgc.py group`, so display and generation agree. Because the app generates through the CLI, this part applies to generation at once, before Studio restarts.
- `bin/ui.py`: (a) new `_beat_legacy_clear()`, called from `review()` after a start or end still is approved on a shot: removes the legacy `keeper_still` from every beat anchored on that shot (or `end_still` from beats whose `end_frame` is that shot) and saves groups.yaml through the existing `_save_groups()`. No bulk migration. (d, e) new `_take_source()`; `beats_state()` adds `src_start`, `src_end`, their paths and `last_path` to each entry of `takes_meta`, read from the `.json` beside the clip. `state()` adds `beat_frames: 1` so the page shows the new controls only when this server code is running. Needs a Studio restart.
- `bin/ui.html` (read fresh on each page load): (d) each take in a beat row shows "made from" with a small thumbnail and file name of its start (and end) image, and the tag "made from an earlier start frame" when that name differs from the beat's current start. (c) when the cut is built from beats, the shot overlay of a shot that is in a beat shows the link "Made as part of beat Gx" (closes the overlay, opens Beats, scrolls to the row) in place of the Make clip button, and hides "Use this seed…". (b) the shot tiles in a beat row no longer open the shot overlay; when the anchor shot has more than one start candidate the start slot gets a small "a / b" control that sends the same approval as "Use as start". (e) each row shows its end frame (or the kept take's last frame) beside the next beat's start, labelled "next: Gx". The start line also names the current start file.
- Effect on existing data, no file edited: jiuweihu2 G4 now starts from S05_start_b.png and G9 from S12_start_b.png (the stills approved on S05 and S12), where the legacy copies said S05_start_a.png and S12_start_a.png. All other beats resolve as before.
- Not changed: the start frame still opens the enlarged image on click; "Pick one of N in Sxx" still goes to the Shots tab; batch "make clips" on the Shots board can still include a shot that belongs to a beat.
- Tested on a copy, `projects/_scratch_beats_test` (a copy of jiuweihu2, safe to delete). No image or video was generated.

## 2026-11-23, 18:35 (production chat)
- `rules/lessons.yaml`: added L062 (four join types: hold, chain, push or pull, cut) and L063 (label joins and group beats before making stills; song first in a music video), from the jiuweihu2 review with Grace. No code changes. For the pipeline chat to consider: a join label per shot pair, a pre-video join check (end still beside next start still), and Kling 4 multi-keyframe support.
- jiuweihu2: added bridge shot S09b and beat G6b (3 s, Kling 4, starts on G6's real last frame), marked keeper.

## 2026-11-23, 07:45 (production chat)
- `rules/lessons.yaml`: added L061 (named craft looks hold on Eigen; 皮影 and 水墨 are the uncommon ones Grace wants; "no subtitles" wording fails) from formats N01 to N10. Keepers added in `formats`: N01, N06, N07, N08. Ten more rejected clips moved to `lolitagc/_to_delete/formats-2026-11-23/`. Craft-look tests K01 to K10 queued.

## 2026-11-23, 06:55 (production chat)
- `rules/lessons.yaml`: added L060 (Mandarin voice with English subtitles for clips set in China; 国漫 look is the 耽美 reference) from Grace's review. Project `formats` pruned to her keepers (D06, D08) plus seven unreviewed clips; the 18 rejected clips were moved to `lolitagc/_to_delete/formats-2026-11-23/`. Round 3 tests (D09 to D12, X08 to X10, S04) queued. 07:10: Grace judged D09 to D12 good; marked keepers and noted in L060.

## 2026-11-23, 06:50 (production chat)
- `rules/lessons.yaml`: added L057 (how to get young 东方美学 male leads instead of bearded officials), L058 (2D donghua style works, gongbi-with-people does not) and L059 (period wording for time-travel clips, two-language dialogue, subtitles) from the new project `formats` ("15s format tests (round 4)": T01 to T09, D01 to D08, X01 to X07, S01 to S03). No code changes.

## 2026-11-23, 05:55 (production chat)
- `rules/lessons.yaml`: added L055 (H3 three-field format) and L056 (speech, timed cuts, on-screen text) from the eigenlab experiments. eigenlab gained census batch 1 (C01 to C20, sound on); board round 3 memos in `projects/eigenlab/source/advisors/`.

## 2026-11-23, 05:10 (production chat)
- New `bin/eigenlab_run.py`: sends prompts to Eigen exactly as written (no Studio prefix, no appended no-music line), polls and downloads into a Studio project. Used for the advisory board's experiments in the new project `eigenlab` ("Eigen 实验室 (advisors)"). E1 (16 clips: prompt format × 4 seeds) is in there; memos in `projects/eigenlab/source/advisors/`.

## 2026-11-23, 04:20 (production chat)
- `rules/lessons.yaml`: restored L044 to L054. They were lost when lessons.yaml was rewritten at 03:32 from an older copy (the L043 Etsy edit). Chats editing lessons.yaml should edit in place, not write the whole file from an earlier read.

## 2026-11-23, 03:40 (production chat, learnings pass)
- `rules/lessons.yaml`: L042 rewritten (evidence repeated), added L044 to L054 from the flythrough tests (Eigen only except L053 format and L054 Studio camera field).
- `kb/craft/flythrough.md` (new): the one-take recipe, checklist, results, vertical vs horizontal. `kb/guzhuang/architecture.md` (new): cities and buildings per era and the anti-tiling rules. Both READMEs list them. `kb/craft/camera-moves.md`: seven test log rows.

## 2026-11-23 (Etsy loops chat)
- lessons.yaml: L043, Etsy listing copy never mentions upscaling and has no "How it was made" section; AI disclosure is the one line "This video includes AI-generated elements." New module trigger `etsy_listing`, added to projects/etsy.

## 2026-11-23, 03:15 (production chat)
- New project `feixing169` ("Eigen 一镜到底 16:9", aspect 16:9, 1920×1080): W01 to W07 horizontal flythrough tests. `feixing` gained N01 to N05 (round 3).

## 2026-11-23, 02:58 (production chat)
- `rules/lessons.yaml`: added L042 (Eigen only, tentative): fast flythroughs chase a guide, pass named things close, one gap, single landmarks (from feixing F02 round 2). `kb/craft/camera-moves.md`: test log row for feixing F02 round 1 vs round 2.
- New project `feixing` ("Eigen 一镜到底"): flythrough tests F01 to F06 (A), F01B, F02B, F02E, F06B (FPV structure). Team notes in its `source/`.

## 2026-11-23, 01:30 (production chat, at Grace's request)
- Cut tab: each clip's edit box has an **Edit plan note** (saved in review.yaml as `cut.note`, shown under the clip with 📝). It holds what the join should do, including sound and alignment the mp4 can't do. `set_cutfx` keeps it (max 600 characters).
- Cut tab: every saved mp4 has a **Download** button. `/file?...&dl=1` sends it as an attachment so it lands in Downloads.
- lenggong: the editor's plan is entered as cut fx (trims, five dissolves, fade in on L01, fade out on L20) plus a note on every clip.

## 2026-11-22, 19:50 (production chat, at Grace's request)
- Removed the `zhuyu` project (逐玉 二创 Eigen test: T01 to T08, J01 to J09, 3 clips, 3.3 MB). Studio no longer lists it.
- `lgc.video_prompt`: removed the per-shot `sound_line: false` switch, which only the zhuyu test shots used. Every shot now gets the sound line.

## 2026-11-22, 17:40 (production chat, at Grace's request)
- Studio hides the References, Scenes, Beats and ChatGPT tabs in text-to-video projects (`allow_text_to_video: true`), and opens those projects on Shots (or Story and Cut by phase). The tabs and their code stay for image-to-video projects such as jiuwanzi and qiongqi. In `bin/ui.html`: `applyT2vTabs()`, plus a t2v branch in `stageTab()`.
- Clean-up: deleted all `.bak*` backups (76) and `pipeline/_to_delete` (159 MB), with Grace's approval. From now on, changes are recorded here instead of in backup files.

## 2026-11-22, 17:10 (production chat)
- `rules/lessons.yaml`: lessons can now be scoped to one model with `trigger: {model: eigen}`. `lgc.py active_lessons` matches shots whose model starts with the value. Added L034 to L041, the Eigen-only lessons from Nov 21 and 22: camera wording, ordered actions, white animals on dark backgrounds, fire words, invented headwear, counting, background music and voices, held endings. They show only in projects whose shots use Eigen (checked: they show in lenggong and not in jiuwanzi). Backups `bin/lgc.py.bak-modeltrigger`, `rules/lessons.yaml.bak-1122`.
- `kb/craft/camera-moves.md`: the test log is filled with the Eigen camera results (linu K01 to K10, lenggong v1 and v2), marked Eigen only. The backup is in `_to_delete`.

## 2026-11-22, 15:20 (production chat, at Grace's request)
- `lenggong` L01–L20: the camera was redesigned after Grace's review of v1, which had almost no camera movement and mostly push-ins and pull-outs. The plan was written by a cinematographer seat, then challenged and revised by the creative director and the editor.
  - New moves: crane down, tracking shots, a handscroll-style truck, tilts that follow a gaze, two POV shots, one window-frame shot, one arc and one peak crane.
  - Timing: L09 is now 15 s and L10 is 7 s.
  - The v1 clips stay as takes. Backup `shots.yaml.bak-camera`. Plan and camera table: `source/eigen-cold-palace-cat-20-shots.md`.
- `lgc.py`: every Chinese prompt now ends with a Chinese no-music line (全程没有背景音乐…). English prompts get "No background music, no score, no instruments". Backup `lgc.py.bak-nomusic`.

## 2026-11-22, 14:30 (production chat)
- `lgc.py collect` run from the command line now moves shots with a newly downloaded clip to "clips to review", as Studio's own collector does. Before this, clips collected outside Studio were on disk but their shots still said "planned". Backup `lgc.py.bak-collect`.
- `lenggong` L01 to L20 were generated in one batch with seed 764147068, which is now the project seed, and set to "clips to review".

## 2026-11-22, 14:10 (production chat, at Grace's request)
- **Seeds visible in the shot drawer** (`bin/ui.py`, `bin/ui.html`). Each clip card shows the seed the clip was actually made with, plus "expansion on" when it was. Two buttons: **Copy** and **Use this seed…**, which opens the cost window for another take with that seed, model and expansion setting filled in. The take log has a new seed column.
  - Source: `request.seed` in `jobs.jsonl`, which is what the provider received, including the random seed Studio picks for Eigen. If a clip's job line is gone, it falls back to the `.json` saved beside the clip.
  - Shows a seed for any model that took one. Kling text-to-video has no seed, so its clips show none.
  - New helper `_clip_seeds()`; `shot_detail` now returns `seeds`, and each take row gets `seed`. Backups: `ui.py.bak-seed`, `ui.html.bak-seed`.
- New projects `lenggong` (冷宫猫), `xueye` (雪夜报恩) and `shuzhai` (夜雨书斋), 20 shots each, with edit plans in each project's `source/`.

## 2026-11-22, 03:00 (production chat, at Grace's request)
- `baihu`: added V01 to V20, a 20-shot music video for the man and the white fox (story in four parts, one camera move per shot, 5 to 12 s each, 145 s in total). Source in `projects/baihu/source/`.

## 2026-11-22, 02:42 (production chat, at Grace's request)
- The "no voices, no narration, no voice-over, no dialogue" sound line is now on every text-to-video prompt in `linu`, `baihu`, `eigenshorts` and the `zhuyu` J shots (Chinese or English to match the prompt). Left out on purpose: shots with a spoken line (eigenshorts S05, S06, S09, Z05, Z06, Z09) and the 逐玉 recognition test T01 to T08. Backups `shots.yaml.bak-1122-novoice2`.

## 2026-11-22, 02:36 (production chat)
- `baihu` M01 to M10 and `linu` F01 to F10, K01 to K10: the sound sentence now ends "全程只有环境声，没有任何人声：没有旁白，没有画外音，没有对白。" after M01 came out with a voiceover (it had only said "没有对白"). K07 no longer asks for distant voices. Backups `shots.yaml.bak-1122-novoice`.

## 2026-11-22, 02:30 (production chat, at Grace's request)
- New project `baihu` ("白狐与他"): M01 to M10, 15 s story scenes with the man and the white fox in big landscapes, hand-painted watercolor look, one camera move each. eigen_h3, text-to-video on. Source in `projects/baihu/source/`.

## 2026-11-22, 02:20 (production chat, at Grace's request)
- `linu`: added K01 to K10, cat prompts that each test one camera move from `kb/craft/camera-moves.md` (tracking, follow, dolly in, dolly out, pan, tilt, crane up, crane down, arc, POV), 15 s each with four or five actions in order. Source in `projects/linu/source/`.

## 2026-11-22, 02:15 (production chat)
- `linu`: fox prompts F01 to F10 rewritten (second version: baby fox line, no "墨线勾边", dark backgrounds, lying poses, warm light) and F00 added (the original fox prompt with one tail, as a control). Old wording in `shots.yaml.bak-1122-fox-v2`.

## 2026-11-22, 01:42 (production chat, at Grace's request)
- Shot drawer: each clip has a "Show in Finder" button (uses the existing `/api/reveal`). Backup `ui.html.bak-1122-finder`.

## 2026-11-22, 01:40 (production chat)
- **Fix**: the "use it for every video in this project" tick in the cost window could not be unticked (it was redrawn from the saved seed on every refresh and only applied on Spend). Ticking or unticking now saves or clears the project seed straight away (`/api/video_seed`). `linu`'s saved seed cleared at Grace's request. Backups `ui.html.bak-1122-seedbox`, `ui.py.bak-1122-seedbox`.

## 2026-11-22, 01:37 (production chat, at Grace's request)
- `linu`: added F01 to F10, the white-fox series 《有狐绥绥》 (one tail, old-China scenes, 10 s, one-paragraph prompts). Source in `projects/linu/source/`.

## 2026-11-22, 01:12 (production chat, at Grace's request)
- **Eigen prompt expansion per run**: the clip cost window has an "Eigen prompt expansion" on/off picker (default follows `EIGEN_USE_PE` in `.env`, currently off). `lgc video --expand on|off`. A run with expansion on counts as a different job from the same prompt with it off; its file name gets `-expand` and the take log shows `+expand`. Backups `*.bak-1122-expand`.

## 2026-11-22, 00:58 (production chat, at Grace's request)
- New project `linu` ("狸奴不出门 (The Cat Who Stays In)"): C01A and C01B (the study scene in two wordings), C02 to C11. 15 s, eigen_h3, text-to-video on, no look line, random seeds. Source in `projects/linu/source/`.
- `lgc.video_prompt`: `sound_line: false` on a shot sends the prompt with no added "No music." line (used by the 逐玉 test shots). Backup `lgc.py.bak-1122-soundoff`.

## 2026-11-22, 00:52 (production chat, at Grace's request)
- New project `zhuyu` ("逐玉 二创 (Eigen test)"): T01 to T08 are the recognition test (name only, name plus description, description only, English), J01 to J09 the fan clips. eigen_h3, text-to-video on, no look line, random seeds. Source in `projects/zhuyu/source/`.

## 2026-11-22, 00:44 (production chat, at Grace's request)
- `eigenshorts`: H02 to H14 motion prompts replaced with the Hangzhou team's third version (written to Eigen's own doc guidance, for expansion off: no length/format prefix, no negative lists, actions in order). Old wording in `shots.yaml.bak-1122-h-v3`.

## 2026-11-22, 00:40 (production chat, at Grace's request)
- **Eigen prompt expansion off**: `EIGEN_USE_PE=false` in `.env` (backup `.env.bak-1122-pe`), so Eigen gets the prompt as written. Studio still appends its own "No music." line.
- `eigenshorts`: Hangzhou set replaced by the second version in English (after the MiniMax H3 research): H02 to H10 rewritten, H01 removed (text in `removed_shots.yaml`), H11 to H14 added. Old wording in `shots.yaml.bak-1122-h-v2`.
- **Remove shot button**: no browser confirm box any more (click twice instead); a failure now stays on screen with the reason, including "this Studio window is running an older version". Backup `ui.html.bak-1122-remove2`.

## 2026-11-22, 00:24 (production chat, at Grace's request)
- `eigenshorts`: added B01 to B10, the NYC team's "Beasts of New York" prompts. Source in `projects/eigenshorts/source/`.

## 2026-11-22, 00:22 (production chat, at Grace's request)
- **Remove shot**: a "Remove shot…" button in the shot drawer (`/api/shot_remove`, `remove_shot` in ui.py). Takes the entry out of shots.yaml and the sequence list, appends it to `removed_shots.yaml`, leaves media on disk, refuses a shot with a kept clip or frame. Backups `ui.py.bak-1122-remove`, `ui.html.bak-1122-remove`.

## 2026-11-22, 00:16 (production chat, at Grace's request)
- `eigenshorts`: added H01 to H10, the Hangzhou team's Chinese prompts (craft moments, one poem line per shot, 山海笔记). Source in `projects/eigenshorts/source/`.

## 2026-11-22, 00:05 (production chat, at Grace's request)
- `eigenshorts`: S01, S02, S03, S04, S07, S08 and S10 rewritten in the shape of Eigen's own inspiration-library prompts (one paragraph, one continuous shot); S05, S06, S09 unchanged. Five new shots N01 to N05. Old wording in `shots.yaml.bak-1121-library` and `source/`.

## 2026-11-21, 23:58 (production chat, at Grace's request)
- `eigenshorts`: added Z01 to Z10, Grace's Chinese versions of S01 to S10, for a Chinese vs English comparison; saved seed removed (random seeds). `video_prompt` no longer writes "。." when a Chinese prompt is followed by an added line (backup `lgc.py.bak-1121-zh`).

## 2026-11-21, 23:50 (production chat)
- **Fix**: clips could not be sent from a project with a saved `video_seed`: the cost window pre-filled the seed after the cost check, so the confirmation never matched ("expired or doesn't match"). The project seed is now part of the cost check. Backup `ui.html.bak-1121-seedfix`.

## 2026-11-21, 23:35 (production chat, at Grace's request)
- New project `eigenshorts` ("Eigen shorts: 10 hook tests"): S01 to S10, one clip per prompt, eigen_h3, text-to-video on, video_seed 20261121, no look line. Source prompts in `projects/eigenshorts/source/`. No code changes.

## 2026-11-16, 21:45 (production chat, with Grace's OK)
- **Text-to-video for Kling, Wan and Seedance, per project**: `allow_text_to_video: true` in project.yaml lets `kling4`, `wan3` and `seedance2` run from text alone (Atlas text-to-video endpoints) when a shot has no start frame; other projects still refuse. Only `eigentest` has it on. Seedance's t2v parameters are unverified. Backups `*.bak-1116-eigen2`, `*-eigen3`.
- **Shots board**: a shot with no still but a kept clip shows the clip on its card (muted, plays on hover) instead of an empty box.
- **Billed price recorded automatically**: when an Atlas clip finishes, Studio reads the `price` Atlas reports on the request and writes it over the estimate in jobs.jsonl and takes.csv (`billed: true`). Estimates are only used before the run. Backup `videogen.py.bak-1116-billedprice`.
- **Rates corrected from the Atlas usage history (2026-11-16)**: seedance2 $0.09 to $0.195/s, seedance25 $0.134 to $0.303/s (billed, 5 s 720p text-to-video). Kling $0.14287/s and Wan $0.08/s confirmed. Backups `*.bak-1116-rates`.
- **New clip file names include the model**: `P03_v5_kling4.mp4` (and its .json / _last.png). Older files keep their names. Version numbers carry on across both styles. Backups `*.bak-1116-fname`.
- Text-to-video also registered for `seedance25` (`bytedance/seedance-2.5/text-to-video`); parameters assumed same as Seedance 2.0, unverified (backups `*.bak-1116-sd25`).
- `eigentest` budget cap raised from $5 to $10 (Grace's call; $4.91 was spent).
- Shot drawer take log gets a Model column (backup `ui.html.bak-1116-takemodel`).
- **Seed**: the clip cost window has a Seed box and a "use it for every video in this project" tick. A kept seed is written to `video_seed:` in project.yaml and used by `lgc video` when `--seed` isn't given (clips only; beats not yet). Backups `ui.py.bak-1116-seed`, `ui.html.bak-1116-seed`, `lgc.py.bak-1116-seed`.
- Shot drawer: the whole Frames section (start/end frame slots, API frame buttons, candidates) is hidden when `allow_text_to_video` is on (backup `ui.html.bak-1116-eigen6`). eigentest P03 and P04 motion prompts rewritten with full landscape and character detail (backup `shots.yaml.bak-1116`).
- Shot drawer: the "Make in ChatGPT" button is hidden in projects with `allow_text_to_video` on (backup `ui.html.bak-1116-eigen5`).
- `eigentest` now has P02 (fox + man walking), P03 (fox drinks, man behind) and P04 (man close-up) as text-only tests, with the characters described in the prompt.

## 2026-11-16, 21:30 (production chat, with Grace's OK)
- **Studio: Eigen needs no start frame.** The shot drawer and the beat card now offer "Make clip / Make beat take with Eigen (text only)" when there is no start frame (they were disabled); the batch picker accepts shots whose model is an Eigen model. Other models still need a start frame. `lgc.py`: for text-only models the prompt gets the shot's set, framing and camera in front (`_scene_prompt`), because there is no frame to carry them. Backups `*.bak-1116-eigen2`.
- **New test project `eigentest`** (one shot, P01: an empty riverbank plate, Eigen, no people) to get a riverbank reference for 九尾狐 II.

## 2026-11-16, 21:15 (production chat, with Grace's OK)
- **Eigen Studio added as a third provider** (`eigen_h3`, `eigen_h3_pro`), next to Atlas and fal. Their model is **text-to-video only**: start and end frames are not used, so `video` and `group` no longer demand a start frame for these two models. Everything else (budget guard, jobs.jsonl, takes.csv, Studio cost window, dropdowns) is the same path as Kling.
- `videogen.py`: login with username + password for a Bearer token (refreshed on 401), submit with `hardware: rtx5090` (h20 is not available yet), one idempotency key per submit and retried with the same key on timeout, polling, authenticated download (`curl -f`). Duration rounds up to their tiers 5/7/10/12/15; 720p maps to 768p; random seed when none is given (their default 0 would repeat every take); prompts over 2000 characters are refused. Provider is checked against the model (no more KeyError on a wrong provider).
- Config in `.env`: EIGEN_BASE_URL (the Cloudflare tunnel address, changes when they restart it), EIGEN_USERNAME, EIGEN_PASSWORD, EIGEN_HARDWARE=rtx5090, EIGEN_USE_PE=true (their prompt expansion; set false to send our prompt as written, capped at 1,024 tokens). Credentials were left blank for Grace to fill in.
- Price unknown, so the estimate is $0 and Eigen takes log $0 in takes.csv. Set the rate in `videogen.MODELS` and `rules/models.yaml` once the admin says.
- Tested against a local mock of their API (login, idempotency, queue, auth download, take logged). **Not yet tested against the real server.** Backups: `*.bak-1116-eigen`.

## 2026-11-13, 22:30 (pipeline chat)
- **Send to TikTok drafts** (Content Posting API, Upload mode; Grace OK'd): Cut tab → saved file → "Send to TikTok drafts". Desktop Login Kit flow with PKCE (hex SHA-256 challenge), redirect `http://127.0.0.1:8777/tiktok/callback/`, scopes `user.info.basic,video.upload`; token in `pipeline/.tiktok_token.json` (chmod 600, git-ignored), refreshed automatically; app keys entered in Studio and stored in `.env` (TIKTOK_CLIENT_KEY / TIKTOK_CLIENT_SECRET). Upload: inbox/video/init FILE_UPLOAD, one chunk up to 64 MB (else 10 MB chunks), PUT with Content-Range, then status fetch until SEND_TO_USER_INBOX. Nothing is posted from Studio; Grace finishes in the TikTok app. Needs a TikTok developer app (not yet created).

## 2026-11-13, 22:15 (pipeline chat)
- **Stages are clickable in Studio**: mark done, skip (waived, reason required) or reopen; edits only that gate line of project.yaml and keeps the old comment ("| was: …"). Produce no longer implies every shot approved.
- **Lock as final** on a saved cut: review.yaml `_cut.final` {file, method, locked} and the edit stage marked done; unlock available. NEXT messages for produce/edit/release/learn rewritten for the Studio workflow.

## 2026-11-13, 22:05 (pipeline chat)
- **Cut: build from Shots / Beats / Both** (review.yaml `_cut.mode`, default both). Beats = each beat's kept take in beat order; Shots = each shot's kept clip; Both = kept beat takes cover their shots. Saved files are named by method (`…-compile-beats-v1.mp4`) so the two approaches can be compared.

## 2026-11-13, 19:50 (pipeline chat)
- **Cut effects (AutoCut-style)**, per item: zoom (quick punch-in / slow push, zoompan on a 2x upscale so it doesn't jitter), shake (first 0.45 s), flash at start (white / lightning blue), glitch (RGB split + noise, 0.3 s), blur in, black & white, speed ramp (first half 2x, second half 0.5x; replaces speed; its sound becomes silence), freeze last frame (tpad + apad). Whole-cut look in review.yaml `_cut.look`: colour grade (cold storm, warm sunset, teal & orange, high-contrast mythic), film grain, vignette, letterbox 2.39:1 (16:9 only). All in the saved mp4; the preview still shows speed, trim and fades only.
- **Python 3.9 rule**: Grace's Mac runs Python 3.9 (Command Line Tools). No f-strings nested with the same quote, no 3.10+ syntax. Check with the VM's python before shipping.
- The bundled ffmpeg (a Mac binary) is only used on macOS (`sys.platform == "darwin"`), so commands still work on Linux.

## 2026-11-13, 06:55 (pipeline chat)
- **Bundled ffmpeg** for Grace's Mac (no Homebrew): `pipeline/tools/ffmpeg` (macOS arm64, v7.1, from the imageio-ffmpeg 0.6.0 wheel on PyPI, with Grace's OK) plus `tools/ffprobe`, a small stand-in that answers the duration / has-audio / stream-size questions via ffmpeg. `lgc.py` puts `pipeline/tools` first on PATH for every command; `videogen.tool()` checks it first. Studio.app adds Homebrew paths. First compile on the Mac: 14 clips in 6 s.

## 2026-11-13, 06:50 (pipeline chat)
- **Fades and transitions in the Cut**: per item `fade_in`, `fade_out` (to/from black) and `transition` into the next item (cut, dissolve, fade through black, flash through white, blur, wipe, zoom in, slide, circle open) with `transition_dur`. Render chains concat for cuts and xfade/acrossfade for transitions (exact item lengths after trim/speed); the preview shows fades, the mp4 shows everything.

## 2026-11-13, 06:40 (pipeline chat)
- **Fix: spend under-reported.** Since 05:45, `collect` crashed right after each download when ffmpeg wasn't on the PATH (Studio opened from the Dock), leaving 19 jobs stuck in "downloading" and unlogged. Now: last-frame extraction can't stop logging; ffmpeg/ffprobe found in Homebrew paths too (`videogen.tool`); every collect first finishes stuck jobs (`finish_stuck`); `_log_take` fills a Studio placeholder row instead of adding a duplicate. jiuwanzi recovered: 19 clips logged.
- **Kling price corrected** to the Atlas bill: $0.42861 per 3 s = $0.14287/s (was the listed $0.11). Past 14 Kling takes and jobs repriced. jiuwanzi spend now $10.78 + $0.28 Atlas tests = $11.07, matching Atlas (balance $13.93 of $25). Seedance added to rules/models.yaml (listed). Lesson L033.

## 2026-11-13, 06:20 (pipeline chat)
- **Edit effects per cut item** (shot clip or beat take): speed 0.25-2x (optional smooth slow motion via ffmpeg minterpolate), trim in/out, reverse. Stored in review.yaml under the item id (`cut: {speed, trim_in, trim_out, reverse, smooth}`); the Cut preview applies speed and trim; "Save as one mp4" applies everything (audio follows with atempo/areverse).

## 2026-11-13, 06:10 (pipeline chat)
- **Studio Cut tab**: every approved clip played back to back in story order (a kept beat take plays once for its shots, else each shot's kept clip; cut shots skipped), click any item to jump, list of shots not covered yet. "Save as one mp4" stitches them (1280x720 or 720x1280, 30 fps, optional generated sound) into media/<version>/renders/<id>-<version>-compile-vN.mp4; numbered, earlier files kept.

## 2026-11-13, 06:00 (pipeline chat)
- **Hold line rewritten** (it froze people into stick figures, S15): now "Everyone stays on their own side of the frame and no one new enters, but people move naturally and fully…". Off switch per shot (`shots[].hold: false`) and per beat (`groups[].hold: false`); Studio has a checkbox on both. Lesson L032.
- Length picker in the clip and beat cost dialogs (each model's limits from `videogen.DURATION`); `video` refuses lengths a model can't do.
- Studio matches take-log rows by file name regardless of folder (no more duplicate "unlogged" rows); 11 duplicates in jiuwanzi/takes.csv merged (backup in _to_delete).

## 2026-11-13, 05:45 (pipeline chat)
- **Beats: generation by groups of shots.** `projects/<id>/groups.yaml` (id, title, shots, anchor, optional start: chain, end_frame, prompt, look, model). `lgc.group_info()` assembles a beat: time span, start frame (anchor shot's approved start frame, or the previous beat's kept take's last frame when `start: chain`), the multi-shot prompt (one line per shot: time range, framing, video prompt, staging line; "cut to" between shots; an establishing line when the anchor isn't the first shot; the rule that no one appears who isn't in the first frame), look and hold lines.
- **Presence check**: everyone placed in any shot of a beat must be in the anchor shot's blocking; `group` refuses otherwise (--force to override).
- `lgc.py group <id> [G] [--dry-run|--show|--model|--again|--force]`: list beats, show a beat's prompt, make a beat take (clips/G2_v1.mp4).
- **Seedance on Atlas**: `seedance2` ($0.09/s listed) and `seedance25` ($0.134/s listed), 4-15 s / 4-30 s, `return_last_frame`; `video` also accepts them. collect saves each take's last frame (`<take>_last.png`, from the provider or extracted with ffmpeg) for chaining; the job records `last_frame`.
- **Studio Beats tab** (now the first tab): one card per beat with its start frame, shot strip (click a shot to open it), presence warnings, Make beat take… (cost confirm), model, start-from (any shot in the beat or the previous beat's last frame), the full prompt (editable per beat, or back to automatic), and takes with a shot-segment bar to jump to each shot. Each shot's panel plays its part of the beat's take.
- jiuwanzi/groups.yaml drafted from the story's beat map (G1 storm … G7 exile).

## 2026-11-13, 05:00 (pipeline chat)
- Start frame from an end frame: when a shot has an approved end frame and no start frame, `frames` (start) and `prompts` attach the end frame first and ask for the first frame (the shot's `start_frame` description), saying that what happens during the shot hasn't happened yet.
- Studio: the detail panel pushes the board aside on wide screens instead of covering it.
- **Look editing**: `shots[].video_look` overrides the project look for one shot ("" = no look line); `video_prompt()` reports `look_source` (project / shot / none). Studio's prompt box has a look selector (project look / own look for this shot / no look line), "Save this shot's look", and "edit project look" (rewrites prompts.yaml `video_suffix`, other keys untouched).

## 2026-11-13, 04:40 (pipeline chat)
- **Fix: lost job.** `collect` rewrote jobs.jsonl from a copy read before a new `video` submit appended to it, so S06's job (submitted the same second S05 finished) was erased; Atlas still made and billed it. jobs.jsonl is now changed only under a file lock (`.jobs.lock`): submits append, collect updates single jobs by id and claims a job ("downloading") before downloading, so two collectors can't fetch the same clip. S06 (Atlas id 93f372e9…) re-added from the Atlas usage page and downloaded as S06_v1.mp4.
- Studio: reject/approve on a file with no takes.csv row adds one ("unlogged"); card main image never shows the end frame.

## 2026-11-13, early morning (pipeline chat)
- **Video prompt visible and editable**: `lgc.video_prompt(d, shot)` returns the three parts (what happens = motion_prompt else subject_action; look = prompts.yaml video_suffix; hold line for blocked shots); `video` uses it (output unchanged). Studio shows it in each shot and in the clip cost dialog; edits are saved to that shot's `motion_prompt` line in shots.yaml (only that line changes).
- Fix: cost dialog read Wan quotes ("+audio") as errors and disabled Spend.
- Studio: start → end frame pair in each shot; end-frame inset and "start + end" tag on cards.
- **`shots[].ref_image`**: an approved scene image a shot is built from. `frames` (start) and `prompts` attach it first and ask for it re-framed to the version's aspect; Studio shows it on the card (faded, "reference") and in the shot as "Based on this approved scene", with "Use as is for the start frame".
- **jiuwanzi/shots.yaml edited by the pipeline chat** (Grace asked): `ref_image` lines added to S05, S06, S08, S15 (backup in `_to_delete/shots.yaml.bak-before-ref_image`). Production chat: re-read shots.yaml before writing it.
- jiuwanzi/review.yaml: S06 start frame approved = masters/approved-photoreal/03-rain-master-reveal.png (already 16:9).
- Studio: approving a file from masters/ stores its path relative to the project.

## 2026-11-13, late night (pipeline chat)
- **Studio pass 2**: paid buttons (start/end frames, clip, batch clips) with estimate -> one-time token -> spend through the CLI; Jobs tab; background collect every 20 s while clips generate; automatic status moves (frames to review, clips to review).
- images.py: camera-view guide for `frames` goes in the version qc folder.
- Studio.app: runs Python in Apple Silicon mode (Finder launched it under Rosetta and Pillow failed); LSArchitecturePriority arm64.

## 2026-11-13, night (pipeline chat)
- **Story check by video type**: `rules/story-check.yaml` (music_video, narrative_short, pov_short, explainer; music video lens is draft v1); `lgc.py storycheck <id>`; status asks for `structure/story-check.md` from structure through plan.
- Studio: video type picker in the header, Story check tab, server reports pid + stale code so Studio.app restarts it after updates; port 8777.
- `~/lolitagc/Studio.app` launcher (Dock icon) and `pipeline/Open Studio.command`.

## 2026-11-13, later (pipeline chat)
- **Local app** `lgc.py ui <id>` (bin/ui.py + bin/ui.html), pass 1: header, shot board, shot detail with maps, approvals, ChatGPT bridge, references. Approvals go to the new `review.yaml` (per version), which `load()` merges over shots.yaml.
- **Song map scoped to music videos**: `is_mv()`; status, brief and `beats` ignore the song for other formats; `init --format` other than music_video leaves the song block out; the source-phase NEXT action is format-aware.
- images.py: `build_prompt()` shared by `prompts` and the app; `ingest` files shot frames into the active version's stills; camera-view guide goes in the version qc folder.

## 2026-11-13 (pipeline chat)
- **Versions** (request 3): `project.active_version` + `versions[]`; `lgc.py version <id> [name]`. Per-version shot overrides in `shots[].versions.<id>`; per-version media in `media/<version>/{stills,clips,renders,qc}` (shared reference images stay in `media/stills` and `masters/`); per-version edit file `edit.<version>.yaml` (falls back to `edit.yaml`); takes.csv gained a `version` column; status shows spend by version; one shared cap unless a version sets its own.
- **Style by stage** (request 4): `project.style_stages {stills, video}`; prompts.yaml `still_suffix` / `video_suffix` (fallback `suffix`). `frames` and `prompts` use the still suffix; `video` appends the video suffix.
- **Song lines and beat grid** (request 5): `song.lines` shown in status; `lgc.py beats <id> --bpm B --downbeat T` or `--tap` writes `source/beats.yaml` and `song.beat_grid`.
- **blocking.py**: facing accepts `[x, y]` (request 6); exit wording "exiting frame right by the end" (request 7); composition-vs-camera check and "two characters share a third" warning (request 8); `load_scenes(d, aspect=)` so the active version decides the aspect.
- **Aspect-aware images and video**: `frames` sizes 2048x1152 (16:9) or 1152x2048 (9:16); prompts say landscape or vertical; fal Wan gets the matching aspect.
- `video` checks that frame files exist before submitting; finds frames in version stills, shared stills or the project folder.
- Lessons L029-L031 added (from the 九万字 chat).
- **Convention** (request 10): images Grace approves from outside the pipeline are logged as `type: still, tool: external, model: grace-approved, cost 0, keeper: yes`. ChatGPT images filed by `ingest` use `tool: chatgpt-desktop`.

## 2026-11-12 (九万字 production chat)
- blocking.py: landscape support (`aspect` in scenes.yaml, 36 mm sensor width for 16:9, 960x540 view guide).
- blocking.py: draw_view no longer crashes when a steep upward tilt puts the horizon below the frame.

## 2026-11-11 to 2026-11-12 (pipeline chat)
- v0: init, status, brief, contact, qc, render, joins; templates; rules/lessons.yaml; yuxitan migration.
- gen (Cloudflare FLUX.2), blocking + maps, video + collect (Atlas, fal), prompts, ingest, frames (GPT Image 2.5 on Atlas), tierb_weather.py.
