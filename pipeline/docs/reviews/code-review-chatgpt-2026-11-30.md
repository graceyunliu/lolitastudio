# Studio code review (ChatGPT, 2026-11-30)

## Summary

The highest risks are in the local web server and paid job submission. The file route can serve `pipeline/.env`, two browser tabs can send writes to the wrong project, and concurrent identical video submissions can both charge. System Python 3.9 also cannot start the main commands because PyYAML is unavailable. The project checksum stayed unchanged during the review.

## Test run

| Suite | Pass/fail | Notes |
|---|---|---|
| `checksum_projects.py` before | pass | `dea1b32f75231584` for 146 YAML/edit files and 3848 media files |
| `test_truth.py` | fail | 131 passed, 7 failed. Child `lgc.py` processes fail at line 43 with `ModuleNotFoundError: No module named 'yaml'`. |
| `test_room.py` | fail | 11 passed, 42 failed. The copied `room.py` and `lgc.py` stop at their `import yaml` lines. Later failures cascade from no Room process or server. |
| `test_room_apply.py` | fail | Stops in unit setup when `roomapply.py` imports `lgc.py`, which cannot import `yaml`. |
| `test_edit_engine.py` | pass | 52 passed, 0 failed. |
| `test_edit_plan.py` | fail | Core plan checks passed. Endpoint checks fail with `ConnectionRefusedError` because the server cannot start under system Python. |
| `test_autofix.py` | pass | 58 passed, 0 failed. |
| `test_stillsjob.py` | pass | 52 passed, 0 failed. |
| `test_stillscheck.py` | pass | 43 passed, 0 failed. |
| `test_scenesheet.py` | fail | 155 of 156 passed. One generated changfengyao sheet lacks the axis line and `cameras stay on this side`. |
| `test_ui_tabs.py` | fail | Browser checks did not run because Playwright Chromium is not installed. No install was attempted. |
| `test_perf.py` | pass | 40 passed, 0 failed. |
| `test_history.py` | pass | 15 passed, 0 failed. |
| `test_oncall.py` | pass | 8 passed, 0 failed. |
| `test_shelves.py` | fail | 29 checks passed, then the route test got `ConnectionRefusedError` because the server did not start. |
| `test_slice1.py` | fail | 38 passed, 1 failed. Browser checks did not run because Playwright Chromium is not installed. |
| `test_drawer_fix.py` | pass | 55 passed, 0 failed. |
| `test_drawer_steps.py` | fail | 50 passed, 1 failed. Browser checks did not run because Playwright Chromium is not installed. |
| `test_chain_end.py` | pass | 49 passed, 0 failed. |
| `test_dreamina.py` | fail | Direct helper checks passed. Child `lgc.py` calls fail at line 43 with missing `yaml`; the suite later stops with `IndexError` because no fake jobs were submitted. |
| `test_openai.py` | pass | 60 passed, 0 failed. |
| `checksum_projects.py` after | pass | Same digest and counts as before: `dea1b32f75231584`, 146 YAML/edit files, 3848 media files. |

## Findings

### F1. The file route can return the secrets file
- Severity: critical
- Area: safety
- Where: `bin/ui.py:3240`
- What happens: `allowed_path()` treats the whole pipeline root as a public file root. A request such as `/file?path=/Users/graceliu/lolitagc/pipeline/.env` passes the check and `_file()` returns the file to the browser. The same route can return `.tiktok_token.json`, team setup data, and any other regular file below the pipeline root. This was verified by following the route and allowlist logic. I did not request a secret file.
- Proposed fix: Remove `lgc.ROOT` from the generic roots. Use explicit allowlisted asset roots and extensions. Reject hidden path components and the known secret names before opening a file.
- Test to add: Start the server with decoy `.env` and `.tiktok_token.json` files and assert that `/file` and `/thumb` return 404 for both while project media still returns 200.

### F2. One tab can redirect another tab's writes to a different project
- Severity: high
- Area: data loss
- Where: `bin/ui.py:3324`
- What happens: the current project is stored in the shared class variable `H.pid`. Any GET with `?project=B` changes it for every request handler. If tab A is showing project A, then tab B loads project B, tab A's next POST to `/api/review`, `/api/motion`, `/api/shot_remove`, or another project route uses project B. Matching shot ids make this a silent wrong-project write. Threading makes the race possible even during overlapping requests.
- Proposed fix: Make the project id explicit on every project-scoped GET and POST. Validate it with the same strict project-id rule, resolve it to a local request variable, and never mutate server-global project state from a request.
- Test to add: Open two HTTP clients on projects A and B, interleave their state GETs and review POSTs, and assert each project receives only its own update.

### F3. Identical paid submissions are not reserved atomically
- Severity: high
- Area: money
- Where: `bin/videogen.py:1089`
- What happens: duplicate detection reads `jobs.jsonl` before the provider call, but the job is appended only after the paid call returns at line 1143. Two concurrent `video` commands for the same signature can both see no open job and both submit. A crash or timeout after provider acceptance but before `append_job()` also leaves no local record, so a retry can charge again. The jobs lock protects individual reads and appends, not this check-submit-record transaction. This was verified from the control flow, not with a paid call.
- Proposed fix: Under `jobs_lock`, create a durable `submitting` reservation for the signature before the provider call. Give the provider a stable idempotency key derived from that reservation where supported. On success, update the reservation to `submitted`; on a known pre-submit failure, mark it failed. Treat `submitting` as a duplicate until reconciled.
- Test to add: Run two fake-provider submissions for one signature at the same barrier and assert the fake provider receives exactly one call; also simulate a crash after acceptance and verify retry reconciliation does not resubmit.

### F4. Replacing a script or shot list deletes the old source first
- Severity: high
- Area: data loss
- Where: `bin/ui.py:1587`
- What happens: `save_script()` deletes every existing `source/script.*` file before writing the new upload. A failed write, full disk, process stop, or malformed/partial request after deletion leaves the project with no old script and no usable replacement. `save_shotlist()` repeats the same pattern at lines 1642 to 1647. There is no backup or atomic swap.
- Proposed fix: Write the upload and metadata to sibling temporary files, flush them, validate the new document as far as possible, then use `os.replace()`. Move the prior source files to the existing project backup convention only after the new file is ready, or keep one recoverable previous copy.
- Test to add: Inject a write failure after the temporary upload is created and assert the original script or shot list and its metadata are unchanged.

### F5. The documented system Python cannot launch Studio commands
- Severity: high
- Area: compatibility
- Where: `bin/lgc.py:43`
- What happens: `/usr/bin/python3` is Python 3.9 as required, but `import yaml` raises `ModuleNotFoundError` on this Mac. The same direct import appears in `room.py`. The prescribed test run therefore cannot start the CLI, Room, or UI child processes, causing failures in truth, Room, Room apply, edit-plan endpoints, shelves, and Dreamina. This is a runtime dependency failure, not Python syntax. Every `bin/*.py` file did parse with the Python 3.9 grammar.
- Proposed fix: Make the launchers choose the bundled Python runtime that includes PyYAML, or bundle a Python 3.9-compatible YAML dependency on the import path. Update the source-of-truth docs and tests to use that exact interpreter. Do not tell users to fall back to an interpreter that cannot import required packages.
- Test to add: From a clean environment, run the documented Studio launcher and `python3 bin/lgc.py status <fixture>` and assert the selected interpreter can import every required runtime module.

### F6. Core project YAML writes can be truncated on interruption
- Severity: medium
- Area: data loss
- Where: `bin/ui.py:2393`
- What happens: `set_video_seed()` opens `project.yaml` with mode `w` and writes in place. A process stop or disk error after truncation leaves the main project file empty or partial. The same in-place pattern is used for shelf changes, ideas, review data, shots fields, motion prompts, and take logs. The process lock prevents concurrent threads but does not make the filesystem update atomic or provide recovery.
- Proposed fix: Add one small atomic text-write helper that writes a sibling temporary file, flushes and closes it, then calls `os.replace()`. Use it for YAML, CSV, JSON, and Markdown state files. For core project files, retain a recoverable previous copy before replacement.
- Test to add: Interrupt the atomic-write helper before `os.replace()` and assert the original `project.yaml` remains byte-for-byte intact and parseable.

### F7. The scene-sheet test exposes an axis omission
- Severity: medium
- Area: correctness
- Where: `bin/scenesheet.py:493`
- What happens: one changfengyao generated scene sheet has no axis line and no `cameras stay on this side` instruction. The prescribed suite reports `FAIL changfengyao: the axis line and 'cameras stay on this side'` for that case. This means a scene with the tested data shape can lose the continuity cue even though other scenes include it.
- Proposed fix: Derive and render the axis for every scene that has usable character or camera positions, rather than only the currently handled shape. If an axis truly cannot be derived, render a clear `axis not set` warning instead of silently omitting it.
- Test to add: Keep the failing changfengyao scene as a focused fixture and assert its SVG and instruction text both contain the derived axis.

## Performance and efficiency follow-up

The first change worth making is at `bin/blocking.py:35`. Each state refresh reparses scenes.yaml. In a paired experiment, using Studio's existing cached YAML reader reduced median state time from 41.0 to 27.0 ms for jiuweihu4 and from 43.7 to 19.7 ms for changfengyao. These are 34% and 55% reductions. Each fixture had 20 timed calls per version, with alternating order. The returned state matched the baseline on every call. The substitution was in memory. Preserve the cached reader's copy-on-read behavior because load_scenes modifies camera aspect fields. Add an invalidation check for editing scenes.yaml and switching aspect ratios.

Measured backend function times on this Mac with system Python 3.9 and frozen fixtures:

| Operation | Warm median | Warm p95 |
|---|---:|---:|
| State, jiuweihu4 | 46.0 ms | 52.3 ms |
| State, changfengyao | 42.8 ms | 46.2 ms |
| Project menu, seven projects | 7.26 ms | 9.64 ms |
| Model statistics, seven projects | 4.89 ms | 6.08 ms |
| Change poll, jiuweihu4 | 1.33 ms | 2.14 ms |
| Jobs poll, jiuweihu4 | 0.78 ms | 1.42 ms |

The state timings use 21 warm calls per fixture. Other rows use 31. The state probe used empty provider settings and skipped scene-sheet regeneration. Browser rendering, HTTP transfer, media encoding and provider latency are outside these measurements. The Nov 29 baseline used a different environment and real projects, so direct speedup estimates from that baseline would be misleading.

Two smaller opportunities:

1. A warm state call loads the project three times and computes still verdicts three times on each fixture. Pass the loaded data and verdicts through the request. Compare full responses before and after, including version changes. The end-to-end saving from this change is unmeasured.
2. The estimate at `bin/ui.py:2630` can scan all project take logs twice for overall and framing-specific rates. Aggregate both in one pass. The overall scan alone measured 4.89 ms median. The seven-project menu took 863 ms on its first measured invocation and 7.26 ms warm. Measure actual launch and first menu interaction before adding another cache.

## Not reviewed

I reviewed the high-priority server, Room permission construction, Room apply writes, paid video submission bookkeeping, CLI compatibility, edit engine paths exercised by the tests, and the listed configuration at a targeted level. I did not fully line-review every branch of `ui.html`, every provider response parser in `videogen.py`, all still-generation modules, `eigenlab_run.py`, or `tierb_weather.py`. Browser behavior was not verified because Playwright Chromium is not installed and installs were forbidden. No real provider, Claude, TikTok, or paid API call was made. Secret files, `_to_delete`, and real project media were not opened.
