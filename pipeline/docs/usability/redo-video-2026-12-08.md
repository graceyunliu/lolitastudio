# Redo the hallway video as a user (2026-12-08)

Task: add the approved height pair as a reference in Studio, fix the box count, redo the C1 clip. Stopped at the first blocker.

## Bugs hit

| # | What happened | Cause | Status |
|---|---|---|---|
| 1 | Page blank after reload, "Studio code changed. Restart" bar, /api/state hangs for 20 s+ | `state()` re-parsed about 860 capability task files plus project YAML on every call. The parse cache holds 600 files, so a scan over more files than that evicts everything and never hits. `capability_tasks._load` also skipped the cache. With two or three tabs polling, requests pile up under the GIL and even /api/fp stops answering. | FIXED in code: cache 600 to 6000, C YAML loader when present, mtime cache in `capability_tasks._load`. VM timing: state 24 s to 3.4 s cold, 1.2 s warm; jobs 0.14 s warm. Backups in `_backup_2026-12-08-statecache/`. Not live until Studio restarts. |
| 2 | Dock launcher "restart" did nothing and left a second server crashing with "Address already in use" | Launcher checks /api/fp with a 1 s timeout. A busy server looks dead, so it starts a second server and never kills the stuck one. | FIXED in `Studio.app/Contents/MacOS/Studio`: 5 s timeout, kills whatever holds port 8777 before starting. |
| 3 | After that, relaunching the app does nothing; app stays "running" with no window | The launcher ends with a blocking `osascript display dialog "Studio didn't start"` when the server is slow. The dialog waits for a click, the app never exits, and later launches are ignored. | OPEN: make the dialog non-blocking (`giving up after 10`) or drop it. Needs a manual quit of the stuck launcher once. |
| 4 | Adding a reference toasts "1 added" but the card does not appear until reload | List not refreshed after add (or the slow state call). Unconfirmed. | OPEN, recheck after restart. |
| 5 | New reference is saved as approved immediately | No stills check ran on it. Violates "only KEEP is approved". | OPEN. |
| 6 | Reference types are character / set / prop / look. No type for a height or build chart | Height pair had to be filed as "character". | OPEN (feature). |
| 7 | `scene sheet for project not regenerated: TypeError` on every state call | Swallowed in `ensure_scene_sheets` (scenesheet.build_scene, `labels.get(...)` with a list key). Pre-existing. | OPEN. |

## State left behind
- Height pair is saved as reference `s_height_pair` in project.yaml (masters/s_height_pair.jpg).
- Dreamina C1 re-run (hallway, height pair, two faces) was submitted before this task and is generating.
- Studio server is still the old code and slow until restarted.
- `Restart Studio.command` in ~/lolitagc: double-click once to stop the stuck server and launcher and start Studio fresh.

## Update 12:27
- Restart done by running `Restart Studio.command` from Finder (Terminal). New server pid, not stale, Shots tab loads in seconds. Bug 1 and 2 verified fixed on the Mac.
- Bug 3 (blocking dialog) still open; `Restart Studio.command` is the workaround.
- Side effect: Finder `Go > Enclosing Folder` while scripted opened a pile of Finder windows titled T. Harmless, close by hand.

## Update 12:35 (in the Shots tab as a user)
| # | What happened | Status |
|---|---|---|
| 8 | S07 "Masters sent with it" listed only 杨也 and 罗真. There is no control in the Shots panel to attach a reference (the height pair) to a shot; Shot spec is read-only text. | WORKAROUND: added `refs: [s_height_pair: ...]` to S07, S08, S09, S10, S12 in shots.yaml (backup in `_backup_2026-12-08-statecache/shots.yaml.bak`). Studio now shows "Masters sent with it: s_height_pair, ..." and "3 masters" on S07. OPEN: add a "References for this shot" picker. |
| 9 | Make clip dialog shows a raw Python traceback (`knowledge_gate.GateError`) as bullet lines. A user cannot tell what to do. | OPEN: show the gate's reasons only, plain words, with a button that opens the prompt provenance form. |
| 10 | Gate blocks the clip: S07 prompt_provenance has no author, authored_at, sources_read (seedance engineer, shots, scenes, bibles, project, prompts, seedance prompting, models, takes, fight prompts, camera moves), before_sending not true, no resolved_prompt_sha256. The gate is right: the C1 prompt was written outside Studio and no Before-sending list was run for it. | OPEN, needs the real run: read `kb/craft/seedance-prompting.md` Before-sending list and the seedance engineer card, then record provenance. Not faked. |
| 11 | Stills check on S07 start says REDO ("a newer still came after the check") while the card says frame approved. Make clip is still offered. | OPEN: check why an approved frame with a REDO verdict is offered a clip. |
| 12 | Dialog says "Length 4 s from the shot's slot" but S07 slot is 25-33 s (8 s). | OPEN, unverified. |

## Update 12:55: fixes made in the UI while redoing (revision mode)
| # | Found as a user | Fix | Proved |
|---|---|---|---|
| 13 | No way to attach a reference to a shot in the UI (only by editing shots.yaml) | Shot drawer, "Masters sent with it": "Also send with this shot" picker (approved references only) with a "what it must match" note, and "Take off this shot" on each attached row. New POST /api/shot_refs (ui.py `shot_refs_set`), detail now returns `masters_pool` and `removable` | S07, S08, S09, S10, S12 each show s_height_pair in "Masters sent with it" after using the picker in the browser |
| 14 | No reference type for a height/build chart (only character, set, prop, look) | New type `pair` (ui.py REF_KINDS, ui.html, masterroles.py PAIR_ROLE, videogen.py and images.py role tables): "height, build and clothes only, not faces, pose or background" | pending: set s_height_pair to type pair on References tab and check the sent role words |
| 3 | Launcher ended in a blocking dialog and hung later launches | osascript dialogs now `giving up after 15` | Studio launched from the app on new code, not stale |
| 15 | A reference's type could only be chosen at upload, not changed | Type select on each card of the References tab (`/api/refedit` takes `kind`) | s_height_pair changed to `pair` in the browser; project.yaml shows kind pair; sent masters for S07 list it first with the note |
| 16 | Prompt staged for G05 but the NEXT banner ("review and approve a video prompt on the Beats tab") is not clickable, and the Beats card shows nothing to review. The Review button is only on the Jobs tab | Found it by hand on Jobs. Fix still open: link the banner to the Jobs row and show "Prompt ready to review" on the beat card | open |
| 17 | The staged G05 prompt ignored the height pair that is on the shot (0 mentions) | Sent it back from the Review window with a note naming the chart (works as designed) | rewrite in progress |
| 18 | A failed take review (G07, "agent skipped required knowledge") was re-queued without limit: 8 failures in an hour, each spending Claude time | `reviewed` now counts a take with 2 failures as done (ui.py) | after restart |
| 19 | "Studio code changed. Restart" fired because another chat edited rules/knowledge-packs.yaml, and the Dock then restarts Studio in the middle of tasks ("interrupted: Studio restarted while it was working", 3 times today) | code_sig only looks at bin/*.py now | after restart |
| 20 | A reference attached to a shot never reached its beat: G05 "sends start + 2 references" with s_height_pair on S07 (videogen.shot_master_names read only blocking and emotion of a beat's shots) | beat now takes its shots' own `refs:` too | after restart: G05 should say start + 3 references |

## Update 13:05
Restarted from the Dock app (new pid, no hang). Made the G05 take from the Beats tab: Make another take, "start + 3 references", about 136 credits (about $0.20), approved prompt carries the height rule. Fixes 18 to 20 are live.

## Update 13:20 (blocking review, problem list from Grace)
| # | What got in the way | Fix | State |
|---|---|---|---|
| 21 | Scenes tab said "No scene sheets yet": building a sheet crashed with TypeError (unhashable list) because scenes.yaml `line:` holds two points, but the code expected two mark names (scenesheet.py `build_scene`, `human`, `LN`) | a line end may now be a mark name or an (x, y) point | built 3 sheets; live after restart |
| 22 | Room proposals can only change .md or .txt files, so the Cinematographer's S12 fix ("same depth, symmetric") could not be applied from the Room | open: scenes.yaml marks and cameras have no UI editor | open |
| 23 | blocking-report puts 罗真 in the far background of S12 and gives every camera height 1.4 to 1.5 m, so the 183 vs 168 cm gap cannot read | open: fix scene 2 geometry and camera heights, rerun blocking | open |
| 21b | Second cause of the empty Scenes tab: scene ids are numbers (1, 2, 3) and the sheet file name code only accepted text | `out_path` turns the id into text | fixed, sheets written |

## Update 13:35 (scene 2 re-blocked after the Room's blocking review)
| # | What got in the way | Fix | State |
|---|---|---|---|
| 21c | `ensure_scene_sheets` showed nothing: sheets only rebuild after a blocking run, and Studio had no button to build them | ran the same function once (sheets 1, 2, 3 now in the Scenes tab); open: add a "Build sheets" button | open |
| 24 | Scene 2 geometry: 罗真's wall mark 4.5 m from the door, cameras 1.4 to 1.5 m high for everyone, S12 camera 8 m away (罗真 read as far background), all cameras on the wrong side or too far | hallway tightened (wall mark 2.5 m from door), line door to wall, camera heights set by who is looked at (1.45 to 1.7 m), S08/S11 moved to the camera side of the line, S12 at equal depth; blocking reports no flags and S12 now says both mid-ground | done, backup `_backup_2026-12-08-ui/scenes.before-blocking-review.yaml`. No UI editor for marks and cameras, edited the file (bug 22) |
| 25 | Layout lines say "Camera eye level" for every shot, so height never reaches a prompt | height sentences added to the decision box of S07, S08, S10, S11, S12 (the decision goes into every prompt) | done; general fix still open: layout line should carry camera height |

## Update 13:25
Stills S07 and S12 checked against the new blocking and kept (his height already reads in S12; the loss happened in the video takes, so stills are not redone). Beats G05 to G10 sent back to the Seedance engineer from the Beats tab (the prompts were approved against the old project version, so they are stale anyway). Shot drawer note: setting a shot to "planned" then back to "frame approved" works from the status select, but the first click on each card must be a real click (logged as bug 16 earlier).

## Update 13:33
Reviewed the six new prompts in the Jobs Review window. Approved G06, G07, G08, G09 (single face, height does not show). Sent G05 and G10 back with a note: write the 15 cm gap as visible pictures (top of his head a palm above her bun, her bun at his eyebrow line, shoulders a third wider), because "about half a head" gave only a third of a head in G10 v3. Working as designed: the "Send back with this note" window and the auto-open of the next review worked well; no new UI bug.

## Update 13:45
Approved the rewritten G05 and G10 prompts (both now write the 15 cm gap as pictures: his head a palm above her bun, her bun at his eyebrow line). Sent take G05 v6 and G10 v4 from the Beats tab (about 136 and 153 credits, about $0.43 together). Bug 26: after sending a take the whole Beats page redraws and every element reference goes stale; clicking by reference fails, a script click by position in the list worked. Open.

## Update 13:55
G10 v4 arrived. Frame sheet (0.5, 2, 4, 6, 8 s): same room as the G09 master (wood door, boxes, lamp), his hair and her high bun stable, camera stays put. Height gap: his head top sits about half a head above her bun (about 15 px against a 28 px head). Better than v3, still short of the 2/3 head Grace asked for. Not marked kept. G05 v6 still rendering.

## Update 14:16 (blocking redone from the Room, as a user)
Re-asked the full blocking review in the Room (the 13:14 one died when Studio restarted). Replies: Script supervisor (S08 to S12 camera text had no tilt or eyeline language, so nothing sold 183 vs 168), Cinematographer (S14 and S18 have no camera entry in scenes.yaml, so no 180-degree check), Editor (hidden jumps or drift unconfirmed on G01, G04, G05, G10, G11, G11b, G12; loudness -23.6 LUFS vs -14 target; 9.3 s dead air at 73 to 82 s), Production designer (scene 2 door, lamp, box count hold; floor never named; S03 was a windowless gallery while S01 has the glass wall onto the skyline, a one-room break).
Applied from the Room with Apply: S10 camera, S11 camera, S12 camera (Script supervisor: camera above her eyeline for him, lower for her, 2/3 head gap), S03 set (matches S01 gallery). 
Bug 27 (open): Room proposals cannot add or change a scene camera, so S14 and S18 cannot get one from the UI. Cinematographer passed. Fixing next.
Bug 28 (open): the Cinematographer's older S12 proposal (13:15) is still pending and conflicts with the applied one; no "replaced by" marker.

## Update 14:30 (looking for blocking issues in the UI, as a user)
Where the UI shows blocking issues today: Scenes tab sheet, "Blocking flags" line (only the 180-degree line check; says none open), the shot table (blocking placement next to "Shot list says", but no flag when they disagree), and the "Approve the still when" checklist per shot. Nothing compares the blocking with the shot text, camera height, or the approved still.
Bug 29 (open): no mismatch flags. Read by eye from the sheets: S02, S08, S10, S11, S15 are at center in the blocking but the shot list says offset third; S03 has 罗真 at center, 15 m away, and both people back to camera (shot list: 罗真 right third, 杨也 reveal); S09 罗真 back to camera in a face close-up; S12 罗真 about 8 m from camera while 杨也 is mid-ground (should be the same depth, symmetric); S13 "facing camera" while the shot is a follow from behind, and exits frame left where S06 exits frame right; S14 and S18 have no camera.
Bug 30 (open): layout line says "Camera eye level" for every shot even though cameras carry heights; reference note s_height_pair says "about half a head plus" not 2/3 of a head.

## Update 15:30 (UI flow: fix blocking flags from the Room)
Flow as a user: Scenes tab lists open blocking flags, ask the Cinematographer in the Room, press Apply, reload Scenes, read the flag list again.
Fixed as I went:
- Room Apply could not change cameras or marks, so every placement flag was a dead end (AGE-420). roomapply.py now has scene edit cards (camera at/facing/height/lens, new camera, mark) and a shot camera_setup card; house-rules.md teaches the seats the args. Backups in _backup_2026-12-08-ui/.
- The blocking check now also flags Chinese-composition mismatches, missing cameras and back-to-camera close-ups, and the Scenes tab shows them (AGE-419).
Proved from the UI: scene 1 flags went 12 shots flagged to 1 (S03 thirds). S01 and S18 cameras applied; artwork_push moved so S02 shows her face; first move crossed the 180-degree line and the Scenes tab caught it, second move [15,-3.5] facing 146 stays on the camera side.
Open: a seat asked for many shots in one message times out (ask 1 to 2 shots per message); scene 2 flags (S07, S08, S10, S11, S13, S09) not yet worked.

## Update 15:50 (flags tell the user the fix)
- Seats were guessing camera angles, and one wrong guess flipped S12 (7 flags). blocking.py flags now include the exact camera turn that fixes a thirds mismatch (or say a mark/position move is needed). Backup blocking.py.before-turn. Proved in UI: copied the three numbers into Apply cards, scene 2 flags 7 -> 3.
- Scene 1 settled (0 flags). Scene 2 open: S07 (needs mark or position move), S09 (back to camera), S13 (faces camera vs follow from behind).

## Update 16:35 (scene 2 flags, new takes)
- Scene 2 flags 3 -> 1 (S13 camera now crosses the 180-degree line after the follow-from-behind fix; open, needs Grace's call or one more Cinematographer card). S09 kept on the line by Grace's choice (profile). S07 fixed by moving ots_from_luozhen.
- Take gate worked as designed: G06 refused to send because its prompt predates the new scenes ("Press Assign prompt to Seedance engineer"). Prompts reassigned for G05, G06, G07, G08, G09, G11 from the Beats tab.
- BUG (open): the "Assign prompt to Seedance engineer" button the gate points to sits inside a collapsed "Prompt sent for this beat" section, so a user cannot find it from the dialog. Fix: the dialog should have the button itself, or open that section.

## Update 21:40 Take review failures (found as a user on the Beats tab)
What Grace would see: new takes G06_v2 and G09_v4 waiting, "Script Supervisor review: did not finish", Keep greyed out, no reason, no way forward.
Cause: the review proof required the .mp4 itself to be "read" with Read or Grep. A video cannot be read that way, so every video review failed with "agent skipped required knowledge: ...mp4", and after two failures Studio stopped retrying.
Fixed:
1. bin/capability_tasks.py: video files are no longer a required read (the frame sheets cut from the clip still are). Backup capability_tasks.py.before-videoreads.
2. bin/ui.py and ui.html: a failed review now says Keep stays off until it finishes, to press Ask Script Supervisor, and shows the reason. Backups ui.py.before-reviewreason, ui.html.before-newtake.
3. ui.html: a take newer than the kept one is tagged "new, waiting for your decision".
Open: the automatic retry still stops after two failures per take (the button works by hand); G08 shows no new take, to check.
