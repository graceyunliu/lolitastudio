# Studio design review (Nov 26, 2026)

Seats: 🗺️ UX researcher and 🖌️ Product designer, writing together for Grace.
Read only. No Studio file was changed.
Sources: the chair's screen walk tonight (ux-screen-inventory-2026-11-26.md), our first pass (ux-research, ux-concepts), ux-evidence, room.md Turns 58 to 94, and on your Mac: bin/ui.html, ui.py, lgc.py, images.py, room.py; docs/TECHNICAL.md, DECISIONS.md, SPEC-STATUS.md; templates/project.yaml; and the project files of all 26 projects (counted by script, read only). Where we guess, we say "guess".

---

## 1. Summary

1. Verdict: Studio has the right parts and a broken spine. The parts that touch real work (References, the Shots grid, Keep / Reject in the shot drawer, Make clip with a cost check, auto collect, the Cut tab) work and are used: review.yaml holds about 215 approvals across 17 projects.
2. The spine does not work. Studio's sense of "where are we" comes from 9 gate dots that only move when someone clicks them. 22 of 26 projects have 0 of 9 gates done, including jiuweihu3 with 7 approved stills. So NEXT, the opening tab and the home page sort are all wrong.
3. Most of what fills Studio is written by Claude by hand (shots.yaml, scenes.yaml, maps, open questions, ingest, approvals). Studio sees the files but not who did what or why, and it never asks for the next step itself. That is why it feels like one-offs: you trigger the "automation" by telling Claude.
4. A lot is unused: the feeling line (10 of 671 shots), API stills ($0.044 button: 1 take ever), the Scenes tab (1 project), Story steps (2 projects), Look skins, "rules in play". It all stays on screen anyway.
5. Direction: make Studio a review-and-decide app. One project Home that shows only "Needs you" and "In motion", built from the files, not from clicked dots. Mechanical steps run on events (files land in the inbox, so they get filed and a check sheet is made). Judgement steps become seat tasks with a result card. Claude may keep acting directly, but every write leaves one line in a shared log, so Studio shows it.
6. Simplify to 5 areas (Home, Plan, Shots, Cut and post, Room), hide everything that does not need a decision, and test with a clickable HTML mock before any code. Production never waits on Studio work.

---

## 2. Feature audit

Marks: **USED** = used by Grace. **CLAUDE** = filled by Claude (chat, agents) or written at init. **UNUSED**. **STALE/BROKEN**. Some rows get two marks. "Studio fills this itself" means code fills it with no person.

### 2.1 Global header (every project page)

Our count: about 17 header elements plus 9 tabs (Room, Story, References, Scenes, Shots, Beats, Cut, ChatGPT, Jobs).

| Element | Mark | Evidence |
|---|---|---|
| Title with caret, opens Projects | USED | Grace screenshotted Projects (Turn 59) |
| Bible / Script links | CLAUDE | Only where `project.bible` is set (jiuweihu2) |
| Format select (Music video / Narrative short) | CLAUDE, UNUSED | Set at `init`; no sign Grace changed it on any current project |
| target 30s, aspect, version select | CLAUDE | Written by `init` |
| 9 gate dots | STALE/BROKEN | 22 of 26 projects 0/9 done. Only jiuwanzi (9/9), yuxitan (6), lenggong (2) and jiuweihu2 (release only) have any. Gates move only by click (`set_gate`, `/api/gate`). jiuweihu2 is posted yet sits in phase "intent" |
| "N questions" red chip and modal | USED, CLAUDE | You answered 5 in Studio on jiuweihu2 (Nov 17) and 1 on qiongqi. Questions are written by builder agents. changfengyao still lists 4 open questions, although you answered hair and song in the Room at 19:05 and 19:07; project.yaml was last written 17:30 New York |
| $ spent of cap and bar | USED (guess) | Studio fills this itself from takes.csv |
| "left buys ~125s wan3 or 70s kling4" | STALE | Hard-coded to wan3 and kling4 (ui.py near line 185). The team now uses Seedance on Dreamina |
| STOP line on $0-cap projects | BROKEN | 9 projects have `budget_cap_usd: 0.0` (eigen-bs, -cd, -cs, -ed, -pd, -ss, eigenlab, formats, yumao). `next_action` says "STOP: spend $0.00 has reached the $0.0 cap" because 0 >= 0 |
| NEXT line | BROKEN | `lgc.next_action` returns the first open question before anything else, and ui.html replaces NEXT with "Answer the open questions first" whenever a question is open. With phase stuck at intent, produce steps ("Approve stills for…") can never show |
| "14 rules in play" | UNUSED | 65 lessons in rules/lessons.yaml; the list opens on click; no evidence Grace opens it |
| Look select (Plain, Gothic, 新中式, Pastels) | UNUSED | studio.yaml: `skin: plain` |
| "⟳ N generating" jobs chip | Studio fills this itself | Shows only while a clip runs |

### 2.2 Projects modal ("All projects and ideas")

| Element | Mark | Evidence |
|---|---|---|
| "In production 24" cards | STALE | Rule: any project with shots is "active" (ui.py `upcoming`). Every card reads "intent 0/9" except 4. Grace: "look how many active projects I have" (Turn 59) |
| "Up next 0" | STALE | Only counts projects with no shots, no spend and an early phase |
| Video ideas (add, Ask Claude for a pitch, Start a project, Remove) | USED (guess) | ideas.yaml holds 7 ideas; who added them is not recorded |
| + New project | UNUSED today | jiuweihu3 and changfengyao were made by Claude with `lgc.py init`, which wrote titles that broke YAML (Turn 59) |

### 2.3 Tabs

| Tab / element | Mark | Evidence |
|---|---|---|
| **Room** (chat, seats, Claude panel, usage) | USED, CLAUDE | You wrote 4 messages in changfengyao, 3 in jiuweihu3, 2 in jiuwanzi today. Seat replies average about 350 characters. Answers given here do not reach project.yaml (see questions row). Only 3 projects have any Room lines |
| **Story**: 4 step cards (Brief, Options, Locked story, Check), "Copy request for Claude", Mark done, script drop | UNUSED on current projects, STALE | Step marks exist in 2 projects (jiuweihu2, qiongqi). story-check.md exists in 2 (jiuwanzi, qiongqi). It reads only source/brief.md, structure/treatments.md, story.md, story-check.md, so jiuweihu3 (plan in source/jiuweihu3-arrow-plan.md) shows Step 1 Brief as NOW |
| **References**: drop zone, approve, remove | USED | Clear and working. jiuweihu3 5 of 5 masters approved, changfengyao 4 of 5 |
| **Scenes** (scene sheet upload, master frame at $0.09) | UNUSED | 1 of 26 projects has a scenes/ folder (qiongqi). It does not show the blocking in scenes.yaml, which every current project has, so its name misleads |
| **Shots** grid: filters, cards, status chips, model chip, flag count | USED, CLAUDE | You review here. Content written by builder agents. Status is STALE for ChatGPT stills: `ingest` never sets "frames to review" (only API frames do, ui.py line 2016), so S03 and S07 read "planned" although stills exist. jiuweihu3 shows kling4 on all 10 shots |
| "Make clips for several shots" | USED in older projects (guess) | 289 video jobs logged across projects; we cannot tell which were clicked in Studio and which were run by Claude |
| **Shot drawer** | mixed, see 2.4 | |
| **Beats** tab (groups of shots made as one take) | CLAUDE, empty on current projects | groups.yaml exists in 3 projects (jiuwanzi 7, jiuweihu2 12, qiongqi 22). Empty state asks you to copy a request to Claude |
| **Cut**: preview, build from Shots / Beats / Both, look, Save as mp4, Lock as final | USED on finished work | jiuwanzi has every gate done, lenggong has edit done |
| TikTok box | UNUSED | "not set up yet"; jiuweihu2 was posted outside Studio and Claude copied the mp4 into release/ |
| **ChatGPT** tab: shot select, Copy prompt, attachments, inbox drop zone, "File them as S01" | UNUSED today | The whole stills round trip was done in chat instead (kit v1, kit v3, inbox path, one `ingest` per still). The tab builds each prompt from shots.yaml, so it would have carried the blocking fixes. It has no batch, no fixed "Message 1", no sun or geography line |
| **Jobs** tab | Studio fills this itself | "Nothing yet" on current projects; auto collect every 20 s works |

### 2.4 Shot drawer (our count on jiuweihu3 S01)

About 40 fields and controls before any extra candidates, in 7 sections: header (3 controls), Brief (9 fields shown of 26 keys in shots.yaml), Blocking (layout line, flags, craft hints, map, view, Redraw), Frames (2 slots, 3 make buttons, each candidate with 3 buttons), Clips (feeling line, Make clip, video prompt editor with about 7 parts), Your note, Take log (8 columns).

| Element | Mark | Evidence |
|---|---|---|
| Status select, Remove shot | USED (guess) | No log of who set statuses |
| Brief (beat, framing, composition, camera, action, start/end frame text, set, notes) | CLAUDE | All written by builder agents; long prose |
| Blocking: layout line, flags, map, view guide | CLAUDE, USED | Maps redrawn by agents. S01 view guide renders as a solid red block (inventory) |
| Craft hints | Studio fills this itself, UNUSED (guess) | No sign anyone acts on them |
| Use as start / Use as end / Reject | USED, but bypassed | About 215 approvals in review.yaml over 17 projects. Tonight's 7 were done by `ui.review()` from Python after you said yes in chat, stamped `2026-11-27T00:11` (UTC), not 19:11 your time |
| Make in ChatGPT (free) | UNUSED today | Jumps to the ChatGPT tab |
| Start frames via API $0.044, End frame via API | UNUSED | 1 Atlas still in all takes.csv files, ever |
| The feeling (stored as `intent`) | UNUSED | 10 of 671 shots across all projects (qiongqi 9, jiuweihu2 1) |
| Video prompt editor (+ mood, + look, + world colours, + hold, project look) | CLAUDE | Written once per project; edited by Claude, not by you (guess) |
| Your note | USED rarely | review_note set on 7 shots (etsy 6, jiuweihu2 1) |
| Take log table | Studio fills this itself | Dates read Nov 27 for tonight's ingests (UTC date) |
| Stills check verdict (KEEP / FIX / REDO, fix line) | missing | Lives in structure/stills-check-2026-11-26.md and media/qc/stills-check-2026-11-26.jpg. No screen shows it |

### 2.5 Commands Studio exposes, and what it cannot do

Exposed in the UI: Copy request for Claude (Story, empty Shots, Beats, pitch), Mark done (dev steps, gates), Redraw maps (`blocking --maps`), File them (`ingest` one key), Make frames / Make clip / beat takes (cost check, then spend), Collect, Save as mp4, Lock as final, Remove shot, version switch, format switch.
Not in the UI, done by Claude tonight: `init`, moving files between projects, park to _to_delete, stills check, card check, batch approve, hand edits of shots.yaml, adding lessons, restarting Studio.

---

## 3. The five jobs, walked against today's Studio

### Job 1. Start a production
- **Studio helps:** idea cards with "Start a project" and "+ New project".
- **Silent:** moving work in from another project (part 3 lived in jiuweihu2), copying masters, writing the first open questions.
- **Grace had to ask Claude:** create both projects, move files, fix the YAML error Claude's `init` caused, delete empty folders (Turns 58, 59).

### Job 2. Plan story, beats and blocking
- **Studio helps:** the drawer shows each shot's map, view guide and layout line; the flag count is on the card.
- **Silent:** the Story tab cannot see a plan in source/, so it says Step 1. "Beats" means three things: the song's beat grid (`lgc.py beats`), story beats (changfengyao-beats.md) and the Beats tab (shots made as one Seedance take). No screen shows the blocking of a whole scene; the Scenes tab is about uploaded scene sheets. A camera plan written as a Claude project doc was invisible and mirrored (Turn 81).
- **Grace had to ask Claude:** write shots.yaml and scenes.yaml, run blocking, merge the mirrored plan, re-check after changes.

### Job 3. Get stills made in ChatGPT and approved
- **Studio helps:** the ChatGPT tab has prompt, attachments, inbox drop and filing, for one shot at a time.
- **Silent:** no batch packet; it does not say where ChatGPT should save; `ingest` puts every inbox file under one key; ChatGPT stills never move a shot to "frames to review"; no stills check; FIX verdicts appear nowhere; approve is one shot at a time inside the drawer.
- **Grace had to ask Claude:** "ChatGPT done with stills, where should it move them?" (Turn 85), then nine ingests, the check, the approvals and the leftover fixes.

### Job 4. Make, pick and edit video
- **Studio helps most here:** Make clip with a cost check, Dreamina provider (5 jobs logged), auto collect, Keep / Reject, beat takes, Cut built from approvals, Save as mp4. 221 Eigen and 57 Atlas video takes are logged across older projects.
- **Silent:** which model the team agreed on (jiuweihu3 chips say kling4), whether to test one take first (Seedance engineer, Turn 83), song timing that the edit depends on.
- **Grace had to ask Claude:** model choice, test plan, motion prompts. Not exercised today on jiuweihu3 or changfengyao.

### Job 5. Post and learn
- **Studio helps:** a TikTok box exists, never set up.
- **Silent:** posting, caption, views after 24 h and 7 d, retro. Release and learn gates are clicks with no evidence behind them.
- **Grace had to ask Claude:** copy the posted cut into release/ (Turn 58), add lessons (L066, Turn 76).

**Pattern:** Studio is strong where a button directly runs code (spend, collect, keep, render). It is weak wherever a step needs judgement or an outside tool (ChatGPT, TikTok, a seat), because those steps have no card, no owner and no result screen.

---

## 4. Heuristic findings, ranked by impact

| # | Screen | Heuristic | Finding | Evidence |
|---|---|---|---|---|
| 1 | Header, home | Visibility of status | Studio's state is frozen at day zero. Phase, NEXT, opening tab and home sort all come from gates nobody clicks | 22 of 26 at 0/9; jiuweihu3 "intent" with 7 approved stills |
| 2 | Header, questions | Who acts next; errors | One NEXT line, and any open question hides all other work. The song question cannot be answered inside Studio (it needs TikTok), and answers typed in the Room do not close it | ui.html renderHeader; changfengyao 4 questions still open after your 19:05 answers |
| 3 | All tabs | Who acts next | No step names an owner. "Copy request for Claude" is the only handoff, and nothing waits for or shows the result | Story, empty Shots, Beats tabs |
| 4 | Shots, drawer | Visibility of results | Results Claude makes are invisible: stills check, card check, blocking report, plans in source/ | structure/*.md in jiuweihu3 not read by any tab |
| 5 | Shots | Status match | ChatGPT stills leave shots at "planned"; FIX shots look untouched | images.py `cmd_ingest` sets no status |
| 6 | Drawer, header | Too much shown | About 40 drawer items, 17 header items, 9 tabs. Rarely used items (feeling line, API buttons, craft hints, look editor, take log) sit at full size | counts in 2.1 and 2.4 |
| 7 | Tabs | Match to her mental model | Words collide: "beats" (3 meanings), "Scenes" vs blocking, "intent" is both the first gate and the stored name of the feeling line. Question wording: you answered "长风谣 is the song" to a question about which 30 s (our reading; it may have been a reply to a seat) | Room 19:07 |
| 8 | Several | Empty or stale states | Story Step 1 NOW on planned projects; Beats and Jobs empty; TikTok not set up; kling4 chips; "left buys" for wan3 and kling4 only; STOP on 9 projects with a $0 cap | see 2.1, 2.3 |
| 9 | Projects modal | Too much shown | 24 "In production", nearly all "intent 0/9", "Up next 0". No parked or done shelf | Turn 59 |
| 10 | Errors | Error visibility | Raw YAML ScannerError on home (Turn 59). Studio knows when its code is stale (`/api/fp` returns `stale`) but the page ignores it; the 17:19 Room turn ran old code unseen. Time stamps in UTC (review.yaml 00:11 on Nov 27, takes dated Nov 27) | ui.py line 2492, ui.html line 916 |
| 11 | Drawer | Efficiency | Approve only one shot at a time, away from the check that justified it; tonight's batch went around the UI | Turn 89 |
| 12 | Room | Too much shown | Better since sequential turns and dedupe, but dense, and seats re-ask settled questions | Turn 77, inventory |

---

## 5. The automation question

You said: automations are not real automations if they only run because you tell Claude to load something. Here is every Claude-driven action from today, sorted.

### (a) Should be a real Studio automation that runs on an event
| Event | What runs by itself (all free) | Today |
|---|---|---|
| Files land in media/inbox named like S03_start.png | file each by its name, log $0 takes, make compare sheets, set shot to "stills to review", draw the stills check contact sheet (thirds, start/end pairs, layout inset) | Claude ran 9 ingests by hand, an agent made the sheet |
| A file lands in a different project's folder, or a project file changes with no logged cause | one "changed outside Studio" line on Home | Codex saved 6 candidates into jiuweihu2 and edited its README (Turn 75) |
| shots.yaml or scenes.yaml changes | re-run `blocking --maps`, rebuild the ChatGPT cards from the new layout lines, mark cards already made from the old version as "made before the change" | 13 cards disagreed with blocking (Turn 76) |
| All start stills of a beat approved | mark the beat "ready for Seedance" on Home | Producer told you in chat (Turn 87) |
| Evidence for a stage exists (all masters approved, blocking clean, stills approved, a render saved) | progress line updates; offer "close stage" | gates stayed open all day |
| Pipeline code changed since Studio started | banner: "Studio has new code. Restart." | 17:19 Room test ran old code |
| A clip finishes | already automatic (collect every 20 s) | keep |

### (b) One-click actions Grace triggers
- Approve the KEEPs from a check, as one group, with each thumbnail and verdict in view.
- Copy the ChatGPT batch packet (fixed Message 1 plus one card per frame, with save name and folder).
- Name a file the inbox could not match.
- Anything that spends (frames via API, clips, beat takes), posts or deletes: your standing rule.
- Answer a question (from Home, or from a Room message with "This answers: hair").
- Close a stage when the evidence is there.
- Restart Studio.

### (c) Needs judgement: a seat does it as a task with a result card
- Stills check verdicts (KEEP / FIX / REDO with a fix line). Studio makes the sheet; the Script supervisor writes the verdict; the card shows it next to the Approve button.
- Card check against blocking, when a kit came from outside Studio.
- Drafting story, beats, shot list, blocking choices; merging an outside camera plan.
- Lesson drafts after FIX or REDO.
- Story check.
Until Room tasks exist (spec Phase 3), the card's button can still be "Ask Claude" and the result shows up through the log. That keeps today's speed.

### (d) Should stop
- Writing ChatGPT kits by hand in chat, separate from Studio's prompt builder (two sources that drift).
- Writing project plans as Claude project docs (claude/) that Studio and seats cannot read.
- Approving by calling `ui.review()` from Python with no "approved by Grace in chat" record.
- One `ingest` per still by hand.
- Clicking gate dots to keep Studio's state true.
- Seats re-asking an open question every Room turn.
- (guess) Making a Studio project for each test batch; at least 8 of the 24 "in production" are Eigen test batches (eigen-bs to eigen-ss, eigenlab, eigenshorts).

### How Claude chat and Studio split work, without slowing you down
You said no to a strict commands-only rule for now. So:
1. **Claude may keep acting directly.** Chat stays the fastest way to say "do xyz".
2. **Every write leaves one line in a shared log** (`projects/<id>/events.jsonl`): time in New York, who (Grace in Studio, Grace via chat, Claude chat, a seat, ChatGPT, Studio, unknown), what, which files, one-line result, link. `lgc.py` commands and Studio's own buttons write it automatically. For a hand edit, Claude adds one line (`lgc.py note`). Cost to Claude: one line per batch.
3. **A watcher is the safety net.** Studio already checks a fingerprint every 3 s. A change with no log line becomes "changed outside Studio", with "that was me" to dismiss.
4. **Chat approvals are recorded as yours**, "approved by Grace in chat, 19:11", with undo.
5. **Over time,** anything Claude does twice by hand becomes a type (a) automation or a type (b) button. The log shows which ones; that is the backlog, from evidence rather than opinion.

---

## 6. Simplification

### Hide, merge or remove
| Item | Do | Why |
|---|---|---|
| 9 gate dots | Hide. Replace with one progress line from evidence ("Stills 7 of 10 approved"). Gates stay in the file | never move |
| NEXT line | Replace with "Needs you" (up to 3) and "In motion" | hides work |
| "left buys" line | Show only in the spend dialog, for the models in use | stale and noisy |
| "rules in play" | Show a rule only on the card or shot it applies to | unused |
| Look select, format select, version select | Move to project settings | set once |
| Scenes tab | Merge into Plan > Blocking (scene maps); scene sheets become an attachment | 1 project |
| Beats tab | Becomes a "by beat" view inside Shots, shown only if the project uses beats | 3 projects |
| Jobs tab | Into Home > In motion | empty most of the time |
| ChatGPT tab | Becomes a panel opened from a step card or a shot | used as a flow, not a place |
| Story 4 steps | Show only on a new project; otherwise show the story file that exists, wherever it is | stale on planned projects |
| Feeling line, API frame buttons, craft hints, look editor, take log, Remove shot | Behind "More" in the drawer; feeling line shown only when filled | rarely or never used |
| Model chip | Show only when a shot differs from the project's model | kling4 on every jiuweihu3 shot |
| Projects modal | Three shelves: Making now, Library, Parked (status field, no folder moves; Chief of staff, Turn 59) | 24 "in production" |

### Proposed information architecture (5 areas)
1. **Home** (per project): Needs you, In motion, What changed (log), questions with what they block.
2. **Plan**: story file, references, blocking maps per scene, questions answered.
3. **Shots**: grid (by shot or by beat) and the simplified drawer; approvals happen here and on Home.
4. **Cut and post**: cut, render, post, results, lessons.
5. **Room**: the team chat, with result cards.

### Progressive disclosure rule
The default view shows only what needs a decision from you, or what changed since you last looked. Everything else is one click away and never deleted. A field shows only if it has a value and differs from the project default.

---

## 7. Recommended direction, with wireframes

The wireframes use tonight's jiuweihu3 facts. Lines marked "example" are made up to show the layout.

### 7.1 Project home
```
+--------------------------------------------------------------------------+
| 九尾狐 III part 3  v            Stills 7/10 approved     $0.00 of $10    |
| Home | Plan | Shots | Cut and post | Room                                |
+--------------------------------------------------------------------------+
| NEEDS YOU                                                                |
|  [Fix 2 stills in ChatGPT: S03, S07]        [Copy packet]                |
|  [Make 4 new stills: S10 start, S04/S09/S10 end]   [Copy packet]         |
|  [Song section]  blocks: shot times, edit.  Not stills.  [Answer]        |
|                                                                          |
| IN MOTION                                                                |
|  ChatGPT      waiting for S03_start.png, S07_start.png in inbox          |
|  Studio       blocking clean, cards up to date                           |
|                                                                          |
| WHAT CHANGED (since you last looked)                    [see all]        |
|  19:11  Grace (in chat) approved 7 stills                [undo]          |
|  19:05  Script supervisor: stills check 7 KEEP 2 FIX     [open]          |
|  19:01  Studio filed 9 stills from inbox                                 |
|  16:30  ! jiuweihu2 changed outside Studio (example) [look] [that was me]|
+--------------------------------------------------------------------------+
```

### 7.2 One step card
```
+------------------------------------------------------------+
| Fix S03 in ChatGPT                         owner: ChatGPT  |
| Why: stills check 19:05 says FIX: her too far back,        |
|      about 13 to 15 m, Studio has her at 5.1 m             |
| [thumb S03_gpt1]   [layout guide]                          |
| Save as: jiuweihu3/media/inbox/S03_start.png               |
| [Copy packet]  [Open ChatGPT]       blocks: S03 approval   |
| Done when: S03_start.png lands and is filed                |
+------------------------------------------------------------+
```
Every card has: title in plain words, owner, why (with a link to its source), one main button, what it blocks, and a "done when" that Studio checks from files.

### 7.3 Shot drawer, simplified
```
+--------------------------------------------+
| S03  He is unaware; she rises behind  [x] |
| Stills to review                 [More v]  |
+--------------------------------------------+
| CHECK  FIX  "her too far back, 13 to 15 m" |
| [ gpt1 ]                [ layout guide ]   |
| [Approve anyway] [Fix in ChatGPT] [Redo]   |
+--------------------------------------------+
| FRAME  MS, knees up, 50mm. Him left third, |
|        her at 5.1 m just right of centre   |
| [map] [view]                 2 flags  (v)  |
+--------------------------------------------+
| CLIP   none yet         [Make clip...]     |
+--------------------------------------------+
| > Brief (9)  > Prompt  > Notes  > Take log |
+--------------------------------------------+
```
From about 40 items to about 12 at first sight. Nothing removed; the rest folds under the bottom row and "More".

### 7.4 The ChatGPT round trip
```
 STUDIO                         CHATGPT                       STUDIO
 [Copy packet]  ---------->  paste Message 1 (look)
  Message 1 + 6 cards        + one card per frame
  + attachments              renders, you save as
  + save names               S03_start.png etc
                             into media/inbox  -------->  sees files (3 s)
                                                          files each by name
                                                          sets "stills to review"
                                                          draws check sheet
                                                          asks seat for verdicts
                                                          card: "Check 6 new stills"
                                                                -> Approvals
 Unmatched file? Home shows "1 file needs a name  [S04 end] [S09 end] [other]"
```

### 7.5 Approvals
```
+--------------------------------------------------------------------------+
| APPROVE STILLS   from stills check 19:05 (Script supervisor)             |
| [S01] KEEP  [S02] KEEP  [S04] KEEP  [S05] KEEP  [S06] KEEP  [S08] KEEP   |
| [S09] KEEP     each: tick to approve, click to zoom, verdict line below  |
|                                                                          |
| [Approve 7 KEEPs]   [Approve selected]   [Open contact sheet]            |
| FIX (not here): S03, S07  -> step cards on Home                          |
+--------------------------------------------------------------------------+
```
An approval given in chat shows up here as done: "approved by Grace in chat, 19:11 [undo]".

---

## 8. Research still needed

You said scope (strip and lanes vs full board) needs more research. We agree; the evidence so far is one long day.

**Observe in your next working session** (chair watches; with your OK, screenshots of Studio tabs only):
- Where you look first when you open Studio, and how long until you know what to do next.
- Every switch between Claude chat and Studio, and why ("checking a result", "looking for a file").
- Every "where", "what next" or "did it run" question you ask Claude. Each is a Studio gap.
- Which tabs you open and which you never open.
- When you approve, where the evidence was at that moment.

**Questions for you (5):**
1. When you open Studio, do you want "what needs me" for one project, or across all projects first?
2. Is a short list of up to 3 "Needs you" items enough, or do you want to see every open step?
3. Which steps would you be happy to see run by themselves with no click (inbox filing, check sheet, maps), and which must always ask?
4. Do you want to answer questions in the Room in your own words, with Studio offering "this answers X", or only through the question card?
5. Which of today's tabs would you miss if they were hidden behind "More" for a week?

**Cheap test:** a clickable HTML mock with a snapshot of tonight's real jiuweihu3 data (no code in Studio, no live files). Three tasks, timed and watched:
1. "Tell me what you need to do next on part 3." Pass: under 10 seconds, no chat.
2. "Why is S03 not approved, and what do you do about it?" Pass: finds the FIX line and the Copy packet button.
3. "Approve the stills the check liked." Pass: one click, no help.
Then run the same three tasks on today's Studio for a baseline. If the mock wins clearly, build the slices below; if not, we learned it in an evening.

---

## 9. Phased plan (production never waits on Studio)

Rules for every phase: production chats keep working as today; Studio code changes only in the pipeline chat (code ownership rule, TECHNICAL.md section 8); each slice ships behind a switch with the old tabs still under "More" until you say remove; each slice is tested on a copy first. Sizes are our guesses.

| Phase | What | Size (guess) | Done when |
|---|---|---|---|
| **0. Research and mock** | Watch one session; ask the 5 questions; build the HTML mock from a jiuweihu3 snapshot; run the 3 tasks on mock and on today's Studio | 1 evening, no Studio code | you pick strip-and-lanes or full board, with numbers |
| **1. Make Studio truthful** | Shared logger plus a "What changed" list; stale-code banner (`/api/fp` already reports it); local New York time on stamps; $0 cap reads as "free project", not STOP; "left buys" from models in use | about 1 day | Home shows tonight's work with who did it |
| **2. Questions and next steps** | Questions get "blocks:" (default: shot times and edit); NEXT becomes "Needs you" and "In motion" from shot status and files, not gates; Room messages can close a question with one click | about 1 day | the song question no longer hides stills work |
| **3. Inbox and stills** | Inbox files by name on arrival; status moves to "stills to review"; check sheet drawn by itself; verdict as a seat task or Ask Claude; batch Approvals; FIX becomes a ChatGPT step card; batch packet with Message 1 | 1 to 2 days | next ChatGPT batch needs no chat message to file, check or approve |
| **4. Simplify** | 5-area layout, simplified drawer, hidden items behind More, project shelves | 1 to 2 days | the mock's tasks pass on the real app |
| **5. Later** | blocking change rebuilds cards; "ready for Seedance" per beat; Room result cards (spec Phases 2 and 3); post and learn (views, lessons) | per slice | from the log: whatever Claude still does twice by hand |

---

## Appendix: numbers used above
- Projects: 26 (excluding _archive, _demo). With any gate done: 4.
- Shots in all projects: 671. With a feeling line: 10.
- Approvals in review.yaml: about 215 (count of `reviewed` stamps) across 17 projects.
- Video takes logged: Eigen 221, Atlas 57, Dreamina 5. Still takes: ChatGPT 32, Cloudflare 14, external 14, unlogged 19, Atlas 1.
- Projects with groups.yaml (beats): 3. With story-check.md: 2. With a scenes/ folder: 1. With Room lines: 3.
- Projects with a $0 cap: 9.
- jiuweihu3 shots.yaml: 26 keys per shot, all filled by agents; drawer shows 9 under Brief.
