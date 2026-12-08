# More verification for the same usage: plan

From: Lead engineer (Studio). For: Grace. Date: 2026-12-07, New York. Answers `usage-budget-handoff-2026-12-07.md`.
Nothing in Studio was changed to write this. No model call was made. Every number comes from `team/usage.jsonl` (read at 20:07), the task folders under `projects/project/tasks`, and the code as it stands tonight.

## The answer first

A check is expensive today for one reason: every task reads the whole project, not its own part of it. The prompt-writing task for one group reads all 14 groups. That single file is 244 KB of the 363 KB each task must read, which is about 85,000 tokens written fresh per task and two to five times that re-read. The knowledge gate is fine and stays. What is wrong is the size of what the gate is pointed at.

Second, the smoke check loads 695 tools from your Claude chat connectors when it runs without the seats' protective flags. Four of nine smoke calls did that on Dec 7 and cost about $10.8 to say OK.

Third, a handful of corrections were made twice by hand (the low bun came back after it was fixed). Those are checks waiting to be written.

I propose four slices, small to larger. If you approve only the first three, the same usage buys roughly two to three times as many task checks, with nothing verified less.

## 1. What the evidence got right, wrong, or already fixed

| Claim in the brief | Verdict |
|---|---|
| Dec 7 totals: 636 calls, 14.0M written, 37.4M read, 1.94M out, 1.20M thinking, about $84, 420 minutes | Right at 19:59. At 20:07: 638 calls, 14.18M written, 38.3M read, 1.97M out, 1.22M thinking, $85.3, 426 minutes. Thinking is 62% of output (63% inside successful tasks). |
| Seat table (calls, successes, cost) | Right for four seats. Wrong for Production designer: 109 calls and 3 successes, not 254. Its 106 failures are not model calls at all (see below). |
| Room chat is not the problem | Right. Only 7 real seat and chair calls ran today, $0.72 (the other 106 "seat" rows are the same test noise). Across all days a Room seat call is about 35K tokens, so the base cost of a call is small. |
| Thinking is about 60% of output | Right. Not touched here (see limits). |
| Every task rebuilds a large context | Right, and the cause is found: the pack (section 2, question 3). |
| About 500 calls failed, 270 hit the session limit | Right in count (282 session limit, all with zero tokens and zero cost). The "250 failures with an empty error" are not the same storm. They are 212 rows with a 1 millisecond "timeout", 106 task rows and 106 seat rows, all Production designer, all written by a test suite (`tests/test_task_timeout.py` runs a fake process and logs into the real log). A third of today's rows (212 of 638) are test noise, and the suite ran 106 times today. |
| The 18:43 session limit change addresses the storm | Right. The storm was 266 Script supervisor review retries between 15:25 and 18:20 (7.3 minutes of waiting, no tokens). No limit error is logged after 18:20. Already fixed. |
| Four smoke calls wrote 630K to 810K | Right. Costs $2.5, $3.2, $2.5, $2.5, $10.8 together. Cause found (question 4). |
| Reviews fire automatically | Right, every new beat take gets one. There were no repeat reviews of the same take today (32 takes, 32 reviews). The cost is the size of each review, not their number. |
| Every seat runs on Sonnet | Right. 28 of 28 seats have no model set, and the task model is sonnet. |
| Ten files call a model, only `room.py` logs usage | Right on logging. Only `room.py` writes to the log. I did not check whether the nine others spend Claude usage or a separate paid provider. |
| 121 successful tasks | 124 at 20:07. |

## 2. The seven questions

**1. How many of Dec 7's successful tasks tested Studio and how many were production?**
The log has no purpose field, so I cannot answer by intent. By outcome, all 124 ran in the real project (罗真与杨也) except 2 in the qa sandbox, so explicit testing is 2 of 124. What I can sort is what the work was for: 44 prompt writes and 13 creative directions were applied by you, 30 video reviews are waiting for you, 3 were plans or bibles. The rest were sent back or failed: 24 prompt writes sent back, and 29 tasks failed (limit, restart, output errors). Of the 24 sent back, 9 were Studio's own prompt check refusing prompts written before the check existed (09:35 to 09:36, a batch), 7 were the same bun correction, 1 was a placeholder prompt, 3 were a stale input (a still or shot changed while the task ran), and 4 were story continuity notes or image numbering from you. Studio-caused rework, then, is about 13 sent-back tasks plus 8 tasks lost when Studio restarted mid-task. I propose a purpose field so this question is a count next time, not an estimate.

**2. Where does a model call do work code could do?**
Model is truly needed: judging identity, costume and continuity in a take; writing the prompt; creative direction. Code could do, or could prevent:
- Smoke check: the version and sign-in checks already run without a model. The model call only proves a real call works. It can be done with seven thousand tokens, not six hundred thousand.
- Ruled-out looks (the bun): a list the bible owns, checked in code against every spelling and negation, before a draft reaches you. Today the check is a phrase match that missed 「丸子头（低位）」 and "remove every mention of low bun" style wording.
- Image numbering: Studio decides what 图片1, 图片2, 图片3 are. Code can print that legend into the prompt task and reject a prompt that names an image that is not attached.
- Credits and routing text in a prompt came from the model copying `models.yaml`. Do not hand it the credits and prices at all.
- Stale results: if shots changed while a task ran, drop the result in code and rerun, instead of staging it for you to send back (2 cases).
- A take that fails basic file checks (cannot decode, wrong length, black frames) does not need a model review first.

**3. What makes each task about 85K written, then several times that re-read?**
The pack. For a prompt write the gate requires 12 sources, 363 KB, and the file list is the same for every group: the whole `groups.yaml` (244 KB, all 14 groups, each carrying 5 to 10 KB of "how this direction was derived" text), the whole `shots.yaml` (33 KB), the whole `takes.csv` (30 KB), then the knowledge files (about 36 KB). For a video review the pack lists the whole project's clips and stills too (57 sources), though the model can only usefully read the text ones and the frame strip. Roughly 0.22 tokens a byte matches the 85K figure. The task prompt itself is about 40 KB of YAML. The system prompt and cards are about 3 to 9 KB and are not the problem. One group needs about 11 KB of `groups.yaml`, of which 5 to 10 KB is provenance it does not use.

**4. What differs between the four large smoke checks and the five small ones?**
The smoke call is started in the `team` folder with `--tools ""` but without the strict connector flags that every seat call carries. `team/setup.json` from the 14:25 call lists 695 tools from your Claude chat connectors (Vercel 302, Linear 76, Upwork 53, Microsoft 365 50, HubSpot 48, and others), 183 slash commands and two plugins. At roughly 900 tokens a tool that is the 630K. The small calls at 7K are the same command when the connectors had not finished connecting; they write the same 6K to 7K every time since Nov 26. So the variable is a race, the cause is one missing set of flags. I have not run a new smoke call to prove it, because that is a paid call. The change in slice 1 is safe either way and is its own test.

**5. How many Seedance engineer tasks rewrote a prompt already written that day?**
78 prompt-write tasks for 14 groups: 5.6 per group, so 64 beyond the first. G04, G07 and G08 had 11 each, G09 had 9. Outcomes: 44 applied, 24 sent back, 10 failed (limit, restart, output error). Of the 24, 20 were detectable in code or by a rule the bible owns: 9 prompt check, 7 bun, 3 stale input, 1 placeholder. The bun came back after it was fixed (14:50 and again 19:53), which is the "correction made twice" case. What would have caught it earlier: a bible-owned ruled-out list checked in code at draft time. The remaining 4 are real story notes or image numbering from you and the model is the right place for them.

**6. On the coding side, which steps make an agent read the large files in full?**
I have no log of the pipeline chat, so this is from the code and the house rules, not measured. `bin/ui.py` is 254 KB, `bin/ui.html` 402 KB, `docs/HISTORY.md` 272 KB, `CHANGELOG.md` 255 KB; together about 1.2 MB (very roughly 300K tokens if read whole). There are about 40 changes on Dec 7. The house rule makes every change add a row to the top of HISTORY and CHANGELOG, and there is no helper, so an agent has to open them to find the top. There is no `AGENTS.md` or `CLAUDE.md`, so nothing tells an agent to read by range. 67 test suites run as one unit; I saw the suite run 106 times today in the log noise. I could not read the pipeline chat's transcripts (they live in a protected folder), so the coding-side saving below is a target, not a finding.

**7. How will you see usage while you work?**
Today the Room shows only a count line, "Today: N turns, M teammate replies". It does not show tokens, cost, or what spent them. Slice 0 adds one line to the Studio header: this window's tokens and logged cost, the top three spenders, and calls waiting on a limit. The window is inferred from the reset times in the limit messages (8:20, 1:20, 6:20 mean five-hour windows). One caveat I cannot remove: the limit is shared with your chats and coding sessions, which the log cannot see. On Dec 7 the first limit hit at 06:58 with only 4 Studio tasks and $6.3 logged since 3:20, so something outside Studio was spending.

## 2a. The low bun in the stills (added 20:40)

You asked whether the stills had a low bun in some shots and a high bun in others because continuity between cuts was not checked right. Short answer: yes, and the cause was not the size of the context. Three things were true at once on Dec 7.

1. The bible said low bun while the approved stills S07, S08 and S11 had it on top of her head. The stills check at 10:48 judged each still against the bible's wording and its neighbours only. It never compared a still with the other approved stills of the same scene, so it called the low bun right and the high ones wrong.
2. That was fixed in code between 14:32 and 14:56: the check now lists each person's approved stills from the same scene, a disagreement with the bible becomes a REDO marked for you to decide, the bible's ruled-out list is enforced on every still prompt and video prompt, and the look lock catches reordered and bracketed wording.
3. It still got through afterwards. The stills checks at 14:44, 18:49 and 19:08 called a low bun right in places, and the 19:08 fix line tells the picture editor to keep "罗真's low bun" in the S10 foreground. The 19:58 check caught the same thing ("low bun at the nape, ruled out by the bible"). So the same question got opposite answers on different runs. I could not see whether the 18:49 and 19:08 runs read the bible, because a check file does not record what it read.

Two gaps in code explain why this keeps happening:
- The same-scene list in the stills check only counts people in a shot's blocking and emotion. 罗真 is in the S10 foreground by its decision only, so her approved stills are not listed for S10 and nothing makes the check compare that bun with them. The prompt side was fixed for this at 14:42. The stills check side was not.
- A model cannot be made to read a blurred foreground bun the same way every time. What code can do is compare the declared look, which is text: the shot fields, the decision, the still prompts and the fix lines, against the bible's look and ruled-out list for that scene. I did not verify whether the look lock already runs on the check's own fix lines before Studio applies them. If it does not, slice 3 below closes it.

Does slice 2 weaken this? No check that works today is removed. The stills check does not go through the knowledge pack that slice 2 narrows, and the cold read is blind to the plan by design. What slice 2 could weaken is a prompt write or a video review losing sight of a person's look in another group, so slice 2 now carries a look table built by code (below). Nobody should rely on the review pack's 57 sources for continuity either: the model cannot usefully read most of them.

## 3. Options I considered

1. Verify less (skip reviews, review only some takes). Rejected. The brief rules it out, and reviews today had no repeats.
2. Switch seats to a smaller model or lower thinking. Not proposed. The limits say no change without a before and after on the same cases. Thinking is 62% of output, so it stays on the list for a later slice with that test.
3. Prose: tell the seats to read less. Rejected. Nothing may depend on a seat remembering.
4. Cache the pack between tasks. Partial help only. The cache already works inside one task (reads are 2 to 5 times writes) but each new task rewrites it, and the group's change invalidates it.
5. Narrow the pack in code to the part the task is about (chosen). It removes most of the reading, keeps the gate, and holds for any model that writes the code or any model Studio calls.

## 4. The slices

Each is separate. I will not start any until you approve it.

**Slice 0. Make the log honest and show usage (about half a day, free).**
Changes: tests write to a temporary log, never the real one (removes about 212 fake rows a day); every logged call gets a purpose (production, studio test, setup), the project, the group, the capability, the number of turns and files opened; one usage line in the header (question 7). Saves nothing by itself. It lets every later slice be measured by a count. Done when a day's log has no test rows and the line shows the window.

**Slice 1. Lean smoke check (about 1 hour, about $0 to test).**
Changes: one function builds the Claude command line for every launch, and the smoke check uses the same protective flags the seats use (no connectors, no skills, clean working folder, no outside settings). A test fails if any file builds a raw Claude command another way. Saves: up to about 2.7M written tokens and $10.8 logged on Dec 7 (19% of the day's written tokens). Quality: none lost; it still proves a real signed-in call works. Done when the next smoke call writes 10K or less. If it still writes 600K, I stop and tell you, since the cause would be something else.

**Slice 2. Each task reads its own part (about 1 to 2 days, one paid before and after run).**
Changes: Studio writes, in code, a small file per task from the real project files: the group's own block without its provenance text, only that group's shots, takes and scenes, the previous and next group's boundary lines, the bibles, a small look table built by code from the whole project (for each person in the group, in each scene they appear in: the bible look, the ruled-out list, and the hair and costume each shot declares, including people named only in the decision of a shot), and the models file without prices and credits. The knowledge pack lists those files, each carrying the full file's fingerprint. The gate still fails closed on a missing read. The review pack drops other groups' clips. This touches how the gate defines a source, so it needs your yes on that point.
Expected: written tokens per prompt task from about 85K to about 20K, total processed from about 308K to about 100K. Reviews similar. Quality: also removes the credits text the model was copying, and the old provenance text it was imitating. Risk: a slice leaves out something a group needs. The neighbor lines guard continuity; the before and after test is the proof.
Before and after, same cases: re-run 6 groups already written today (G04, G07, G08, G09, G12, G13) once on the old pack and once on the new, about 12 calls, about $6 logged, needs your yes. Pass means the same or fewer prompt check problems, no missing source failure, and nothing you would send back that you did not before.
Continuity case, added 20:40: the three groups where the low bun wording came up today (G05, G08, G10) are in that set of six or are added to it. Free part first, no model call: a test builds the new pack for each and fails if any person in the group, including a person named only in a decision, lacks the bible look and ruled-out list, or if the table disagrees with the bible. Paid part: the new pack's drafts for these groups must raise no look problem that the old pack's did not, and the video review of a take from one of them must still flag a hair or costume state that differs from the bible. Pass means both hold. If either fails, the narrower pack is not used for that task.

**Slice 3. Corrections become checks (about 1 day).**
Changes: a ruled-out list the bible owns, matched against all spellings, orders and negations; an image-number legend printed by code and checked; a result is dropped and rerun when shots changed during the task; take files pass a cheap file check before a model review; Studio warns before a restart while tasks are running (8 tasks were lost to restarts today). Added 20:40, a look audit that runs free before any stills check or video prompt: it reads every shot's declared hair and costume (fields, decision, still prompts, saved sidecar prompts), compares each with the bible's look and ruled-out list for that scene and with the other shots of the same scene, and lists the mismatches with the shot and the words, no model call. The same ruled-out list is also run on the stills check's own fix lines and on the finished check file before an autofix is applied, so a fix line cannot tell the picture editor to keep a look the bible rules out. The stills check's same-scene list also counts people named in a shot's decision. The model is then asked only about what code cannot read, which is the pixels. Each failed check names the cause and the fix in plain words. Saves: about 20 sent-back or lost tasks a day (13 sent back for Studio reasons, 8 lost to restarts, minus overlap), about $10 logged, and your time. Done when the bun and the image numbering cannot come back: a fix line that says to keep her low bun is refused with the reason, and the audit lists the S10 and S11 foreground people.

**Slice 4. Coding side (about 1 day; target, not measured).**
Changes: a small helper that adds the HISTORY row and CHANGELOG entry without opening either file; a helper that prints a function's line range in `ui.py` and `ui.html`; run only the test suites a change can affect, the full suite once before commit; a short `AGENTS.md` that says read by range and never launch Claude except through the one launcher. Saves: unknown until we have a pipeline chat transcript to measure; please export one day's. I would not start this slice before then.

## 5. Measures and targets

Today (Dec 7, production calls only, test rows and smoke excluded):

| Measure | Today | Target after slices 1 to 3 |
|---|---|---|
| Written tokens per successful prompt task (median) | 87K | 25K or less |
| Total tokens processed per successful task (written plus read) | about 308K prompt, 397K review, 551K creative direction | 120K or less each |
| Logged cost per successful task | $0.55 average | $0.20 or less |
| Smoke check tokens | 630K to 810K, 4 of 9 calls | 10K or less every time |
| Successful tasks per five-hour window before a limit (the two heavy windows) | 43 to 49, about $28 to $31 logged | 100 or more at the same load, same checks |
| Model calls started while a limit is known | 266 (fixed at 18:43) | 0 |
| Sent back or lost for a code-checkable reason | about 20 a day | under 5 |
| Test rows in the real usage log | 212 of 638 today | 0 |

How many checks fit in one session: about 45 task checks per window today; the target is 100 or more, and the way to know is the number of successful tasks per window in the new log, not an estimate. Your "3 of 50" is more than Studio's share: Studio logged 43 to 49 tasks in each window where you hit the limit, so the other draw is coding and chat usage, which is why slice 4 needs a transcript.

## 6. How this follows the principles

1. Design, then deterministic checks, then running, then prose last: slices 2 and 3 take the work out of the prompt and put it in the structure.
2. A correction made twice becomes a check: the bun (slice 3, including the look audit and the ruled-out list on fix lines).
3. The codebase is the prompt: smaller packs and an `AGENTS.md` that fits on a page.
4. Ban what needs nuance: one launcher for Claude; the raw command line is forbidden by a test.
5. Boundaries in structure: the model gets its group's file, not the project's.
6. Error messages name the cause and the fix.
7. Evidence, not diffs: the usage line and the before and after counts.
8. Fix the inner loop first: slice 0 and 1 before anything is automated further.

## 7. What I did not see

- The pipeline chat's transcripts, and any Codex usage. The coding side is inference.
- Whether the other nine files that call a model spend Claude usage. They are not logged.
- Task execution receipts: they are not stored in the task folders, so how many files each task actually opened is inferred from token sizes, not counted. Slice 0 logs it.
- Whether the smoke difference is a connector race. I inferred it from `setup.json` and the token sizes and did not run a call.
- The share of the limit that belongs to Studio.
- Which of Dec 7's tasks you personally ran to test a change versus for the film; the log has no purpose field.

Approval needed from you: which slices to start (I recommend 0 and 1 first, then 2 with the six-group before and after run), and your yes on the gate point in slice 2.
- Added 20:40: whether the stills checks at 18:49 and 19:08 read the bible, whether autofix already runs the look lock on its fix lines, and what the 19:35 edit to the bible changed. I did not look at the pictures, so I cannot say which stills show which bun, only what the check files say about them.
