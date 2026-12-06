# Studio Room v1: the talking Room and the team on call

Spec only. Written by the Lead engineer seat, Thu 2026-11-26, from Grace's decision at 15:28: "build the talking version. have the engineer tech spec it out. also make sure that we will have access to the full team (from the handbook) whenever needed to call upon them for specialized things. they don't need to be in the room but we must be able to access and assign tasks to them as needed from studio."

File name follows the existing convention in `docs/` (`SPEC-<name>-<date>.md`, like `SPEC-beats-page-2026-11-23.md`). There is no `docs/specs/` folder, so none was made.

Code ownership is unchanged (TECHNICAL.md section 8): the pipeline chat builds this, each phase gets a CHANGELOG entry and a DECISIONS line. Build status: Phase 0 and Phase 1 were built on 2026-11-26 (see `CHANGELOG.md`, "Room chat", and `docs/ROOM-first-run.md`); Phases 2 to 4 are not built. Revised the same evening after the first live turn (jiuweihu3, 16:43): seats now speak one at a time and each sees the replies above it (section 4.6), and seats may read every project, docs, the library and the KB (sections 4.2 and 7.1). Revised again that night after the changfengyao turn at 17:19: the turn cap never cuts a seat that was named, matched by topic or brought in, and every seat after the first must start with a NEW line or PASS, with a code check that turns repeats into PASS (section 4.6).

## 0. What I read, and what I could not

- Read: the room transcript (`/home/claude/adv/r5/room.md`, Turns 1 to 68, house rules at the top, Turns 59 to 68 on the Room tab), `bin/ui.py`, `bin/ui.html`, `bin/lgc.py` (gates, `next_action`, `status`, `brief`, `storycheck`, `blocking`), `docs/TECHNICAL.md`, `docs/DECISIONS.md`, `CHANGELOG.md`, the earlier beats spec, and `projects/jiuweihu3` (project.yaml, shots.yaml, scenes.yaml, source/).
- Read: the Claude Code CLI reference and the headless page (code.claude.com/docs) for every flag named below.
- Handbook check: the Lead engineer could not reach `claude/company-handbook.md` and `claude/roundtable-guide.md`. The chair read both on Nov 26 and rewrote section 5.1 (roster) and the forced-call list in 5.3 against them. That Phase 0 step is done.

## 1. What Studio has today (facts the design rests on)

- Server: `bin/ui.py`, Python standard library `ThreadingHTTPServer` on 127.0.0.1:8777, one `BaseHTTPRequestHandler` with an if-chain of routes in `do_GET` and `do_POST`. Must stay Python 3.9 compatible (TECHNICAL.md section 1).
- Page: one file, `bin/ui.html`, plain JavaScript, no framework. Tabs are buttons with `data-tab` (Story, References, Scenes, Shots, Beats, Cut, then ChatGPT and Jobs). The Projects window (`openHome()`, `renderUpcoming()` over `GET /api/upcoming`) is a modal, not a page.
- Refresh: the page polls `GET /api/fp` every 3 s; a change in the project fingerprint reloads everything.
- Current project: a class variable `H.pid`, switched by any request with `?project=`. It is global to the server.
- Commands: free commands run through `run_cli()` (allowed: blocking, version, status, contact, joins) or `_cli()`. Paid steps go estimate, one-time token (5 min, tied to the exact request and project), spend, all through the CLI so its budget refusal and logging apply (`estimate()`, `spend_now()`, `_task()` threads, `TASKS` list in memory).
- Budget: `budget_cap_usd` per project; `lgc.next_action` returns STOP at the cap; tests are outside the cap.
- Posting: `tt_send()` uploads a saved cut to the TikTok inbox as a draft.
- Secrets: `pipeline/.env` is read by `lgc.env()` into a dict, not into `os.environ`. `.env`, `.tiktok_token.json` and each project's `.dreamina.json` are sensitive.
- Studio.app restarts the server when code changes (`/api/fp` reports `stale`). Anything running in a server thread dies with it.

## 2. Goals and non-goals

Goals
1. A Room tab in every project and a General room on the Studio home, laid out like a Slack group chat.
2. Seats talk for real: each seat is its own headless Claude Code call on Grace's Mac, on her Claude plan.
3. Seats advise and read. Anything that spends, posts, sends, deletes or moves becomes a card that Grace approves.
4. The whole team is on call from a Team panel: call a seat into a room, or give it a task that runs in the background.
5. A usage guard and a daily cap.
6. Memory lives in files: the project folder and the room history.

Non-goals for v1
- No token-by-token streaming. One bubble appears when a seat finishes.
- No email, Slack or other sending. Seats can draft text; Grace sends it herself.
- No Chrome, TikTok analytics or Claude project docs inside Studio seats. Those stay in Grace's Claude chats for now (Turn 68).
- No Room for anyone but Grace. Studio is local and runs on her account (see risk 7).

## 3. How it looks

### 3.1 Room tab (inside a project)
- A new tab button `Room` placed first, before Story, so it is the first thing she sees. It is never hidden by `T2V_HIDDEN`.
- Main column: the chat. Right column (280 px, drops under the chat below 1000 px): In the room, On call, Tasks, Usage today.
- Bubbles:
  - Seat bubble on the left: round avatar (the seat's emoji on a tinted circle), bold seat name, time, then the text. One bubble per seat per message, never merged.
  - Grace's bubble on the right in the accent colour, no avatar.
  - Chair wrap: same as a seat bubble, avatar 🪑, with a thin left rule so it reads as the wrap.
  - Studio bubble (system): small grey centred line, for facts Studio produced itself ("blocking: 0 flags", "Spend $0.09 done", "Usage limit reached").
  - PASS: seats that passed show as one faint line under the turn: "Editor, Monetization passed." Click to expand.
  - Proposal card: see section 7.
  - Task card: seat avatar, task title, status chip (queued, running, needs Grace, done, failed), link to its result and files.
- While a turn runs: a row of small "thinking" chips with each pending seat's avatar ("🎬 Creative director is thinking"). A Stop button cancels the turn.
- Composer at the bottom: text box (Enter sends, Shift+Enter new line), attach button, drag and drop, and paste for screenshots. Attachments show as thumbnails before sending.
- Every bubble has a small menu: Copy, Pin as decision, Copy to project (General only), Show what this seat saw (opens the context pack used for that call).
- All text from seats is escaped before display (use the page's existing `esc()`); markdown limited to bold, italics, links and line breaks through the existing `md()` helper.
- Uses the page's CSS variables, so Plain, Gothic, 新中式 and Pastels all apply.

### 3.2 General room (Studio home)
- The Projects window gets a second column on the right with the same chat component, room id `general`. It can also open full width at `/?room=general`.
- Where Grace types decides the room. No tagging.
- Items in General that are about a project get copied into that project's Room (section 6.6).

### 3.3 Team panel
- Opened from the right column of any room ("Team") and from the Projects window.
- Lists every seat in the roster, grouped by lead (creative, production, growth, business, R&D, chair). Each row: avatar, name, one-line role, language, status in this room (listening, on call), open tasks.
- Buttons per seat: Call in (joins this room), Remove from room, Assign task.
- Top of the panel: setup status (section 4.4) and the daily cap setting.

## 4. Talking: the runner

### 4.1 One call per seat
Every seat reply is one `claude -p` subprocess started by Studio on Grace's Mac. Seats speak one at a time (section 4.6); until Nov 26 evening a wave ran in parallel, and the first live turn showed four seats making the same point because none saw the others. New module `bin/room.py` holds all of it; `ui.py` only adds routes that call into it, so `ui.py` does not grow by another thousand lines.

### 4.2 Command line for a Room seat

```
claude -p
  --output-format json
  --json-schema <seat reply schema, section 4.5>
  --model <seat model from the roster, default sonnet>
  --system-prompt-file <pipeline>/team/.run/<call id>.system.md
  --tools "Read,Grep,Glob"
  --disallowedTools "Bash" "Edit" "Write" "NotebookEdit" "WebFetch" "WebSearch" "mcp__*"
  --permission-mode dontAsk
  --permission-prompts none
  --strict-mcp-config --mcp-config '{"mcpServers":{}}'
  --settings <pipeline>/team/claude-settings.json
  --max-turns 8
  --no-session-persistence
  --add-dir <pipeline>/projects <pipeline>/rules <pipeline>/docs <pipeline>/team <lolitagc>/library <lolitagc>/kb
```

- Working directory: the project folder (`pipeline/projects/<id>`). For the General room: `pipeline/projects`.
- The prompt (context pack plus the new message, section 8) goes in on stdin, not on the command line, so long packs and Chinese text are safe. Piped stdin is capped at 10 MB by Claude Code; a pack is far below that.
- Why each flag:
  - `--tools "Read,Grep,Glob"` limits built-in tools to reading. `--tools` does not affect MCP tools, so `--disallowedTools "mcp__*"` and the empty strict MCP config remove those too.
  - `--permission-mode dontAsk` denies anything that would prompt. Reads inside the working directories need no approval; reads outside them are denied.
  - `--permission-prompts none` tells Claude nobody can approve and not to retry. Needs Claude Code v2.1.259 or later.
  - `--system-prompt-file` replaces Claude Code's coding-assistant prompt, which the docs recommend when the identity is not a coding assistant. The file holds the house rules and the room rules (identical for every seat in a turn).
  - `--max-turns 8` stops a seat that wanders through files.
  - `--no-session-persistence` keeps hundreds of one-shot sessions out of `~/.claude`.
- Not used: `--bare`. The docs say bare mode never reads OAuth credentials or the keychain and needs `ANTHROPIC_API_KEY`. That is exactly what we must not do. The cost is that a normal `-p` run loads Grace's user-level `~/.claude` setup (CLAUDE.md, hooks, plugins, skills). See open items V5 and V6.
- `team/claude-settings.json` (written by Studio, checked in Phase 0):

```json
{
  "permissions": {
    "deny": ["Read(**/.env)", "Read(**/.env.*)", "Read(**/.tiktok_token.json)", "Read(**/.dreamina.json)", "Read(~/.ssh/**)", "Read(~/.claude/**)",
             "Read(**/*token*.json)", "Read(**/*secret*)", "Read(**/*credential*)", "Read(**/*.pem)", "Read(**/*.key)",
             "Read(**/_to_delete/**)", "Read(~/.codex/**)",
             "Read(//<lolitagc>/_to_delete/**)", "Read(//<lolitagc>/pipeline/.env)"]
  },
  "disableAllHooks": true
}
```

Verify both keys and the path syntax (V3, V4, V11). Studio adds any missing rule to the file before each call (the two absolute rules use this Mac's real path; `//` starts an absolute path). Even if a deny rule failed, `.env` sits in `pipeline/` itself and `_to_delete` in `lolitagc/` itself, and neither folder is added: `--add-dir` adds only the folders in `settings.yaml read_dirs` (default: `pipeline/projects`, `pipeline/rules`, `pipeline/docs`, `pipeline/team`, `lolitagc/library`, `lolitagc/kb`). Studio refuses a `read_dirs` entry outside lolitagc, lolitagc itself, the pipeline folder itself, `_to_delete` or a hidden folder. Seats keep `Read,Grep,Glob` only, so an added folder is readable, never writable. The per-seat `kb_dirs` field from the earlier KB change is kept but is now covered by `kb`.

### 4.3 The environment Studio passes
- Start from `os.environ`, then remove: `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_BASE_URL`, `CLAUDE_CODE_USE_BEDROCK`, `CLAUDE_CODE_USE_VERTEX`, `CLAUDE_CODE_USE_FOUNDRY`, and every key from `pipeline/.env` (`CF_*`, `ATLAS*`, `FAL_*`, `EIGEN_*`, `DREAMINA_*`). Support article 11145838 says an `ANTHROPIC_API_KEY` in the environment makes Claude Code bill the API instead of the plan. The provider variable names other than `ANTHROPIC_API_KEY` are from memory; confirm them against the env-vars page (V2).
- `PATH`: add `~/.local/bin`, `/opt/homebrew/bin`, `/usr/local/bin`, like the Dreamina provider does, because a Dock launch has a short PATH.
- Each child starts in its own process group (`start_new_session=True`) so Stop can signal it. Stop sends SIGINT first (ends the turn cleanly), SIGTERM after 5 s (Claude Code exits 143, no result).

### 4.4 Setup check and the API refusal
`GET /api/team/setup` and `python3 bin/room.py check` run the same checks, at server start and every 30 minutes, and before the first call after an error:
1. Claude Code found: `shutil.which("claude")` plus `~/.local/bin/claude`, `~/.claude/local/claude`, Homebrew paths. Not found: "Install Claude Code, then open Terminal and run `claude` once to sign in."
2. Version: `claude --version`. Refuse below the minimum the flags need (at least 2.1.259 for `--permission-prompts`; the pipeline chat sets the exact floor after testing).
3. Signed in: `claude auth status` (JSON; exit 0 when logged in, 1 when not). Not signed in: "Run `claude auth login` in Terminal."
4. Plan, not API: the Room refuses to run when any of these is true: `ANTHROPIC_API_KEY` or `ANTHROPIC_AUTH_TOKEN` is set in Studio's own environment (shown as a warning even though Studio strips it), `auth status` reports a Console or API key login, `~/.claude/settings.json` sets `apiKeyHelper`, or the smoke call (step 5) reports an API key source. Message: "Claude Code is set to bill an API key. The Room only runs on your Claude plan. In Terminal: `claude auth logout`, then `claude auth login` (without `--console`)." Field names in `auth status` and in the init event are not documented in what I read (V1).
5. Smoke call: `claude -p "Reply with the word OK" --output-format stream-json --verbose --tools "" --max-turns 1 --no-session-persistence`, same stripped env. Pass when the final `result` is OK and not `is_error`. The first line (`system/init`) is kept in `team/setup.json` for the auth check above.
- Result shown at the top of the Team panel and as a banner in every Room when not ready: "Claude ready: signed in with your Claude plan (v2.x.y)" or the fix.

Background fact for Grace, as verified by the team: support article 15036540 (Oct 7, 2026 update) says `claude -p` signed in with a Claude plan draws from the plan's usage limits. So the Room and Grace's Claude chats share one allowance: no bill, but both stop at the limit.

### 4.5 What a seat returns
`--json-schema` makes each seat return structured output in `structured_output`. If that field is missing (the docs say it can be), Studio falls back to the plain `result` text and parses the house-rule lines (`PASS`, `LOOP IN: Seat (reason)`).

```json
{
  "type": "object",
  "properties": {
    "reply":   {"type": "string", "description": "PASS, or 1 to 3 sentences in the seat's voice; after another seat, the first line is NEW: <new point>"},
    "points_above": {"type": "array", "items": {"type": "string"}, "description": "the points already made above, one short line each"},
    "loop_in": {"type": "array", "maxItems": 1, "items": {"type": "object",
                "properties": {"seat": {"type": "string"}, "reason": {"type": "string"}}, "required": ["seat", "reason"]}},
    "checks":  {"type": "array", "items": {"enum": ["status", "storycheck", "blocking", "blocking_maps", "contact", "joins"]}},
    "proposals": {"type": "array", "maxItems": 2, "items": {"type": "object",
                "properties": {"kind": {"type": "string"}, "args": {"type": "object"}, "why": {"type": "string"}},
                "required": ["kind", "args", "why"]}}
  },
  "required": ["reply"]
}
```

The chair's schema adds `questions_for_grace` (list of short strings) and, in the General room only, `copy_to` (list of project ids).

### 4.6 Turn flow
Revised Nov 26 evening (Grace approved, after the jiuweihu3 turn at 16:43 where Growth, Producer, R&D lead and the chair all said the same thing and the chair repeated the question as a bullet). Seats now speak one at a time and each sees every bubble already posted in the turn.

A turn starts when Grace sends a message in a room.
1. Studio appends her message, saves attachments, and builds the context pack once for the turn (section 8). It runs the free checks first: `lgc.py status <id>` and the blocking flags (`ui._flags`), so seats get Studio's own NEXT action.
2. Speaking order (`room.turn_order`, deterministic, no model call: Grace ruled out a router choosing speakers; ordering only, every listening seat still gets its turn to speak or pass):
   - Named seats first (added Nov 26 night, Grace's roundtable rules): if Grace addresses seats by name (`room.addressed`: name, id or roster `aliases`, strong forms only: at the start of the message or a line followed by a comma, colon or question mark, "@seat" anywhere, or "bring in / call / call in <seat>", "叫上/请...来/把...拉进来" anywhere), those seats are called even if on call and speak first, in the order she named them. Then the topic-forced seats (strongest first) and the listening seats in rotation, each with the note "Grace addressed <names>. Reply only if you strongly disagree or they missed something essential in your area; otherwise PASS." The chair gets the same line. A bare name mid-sentence ("the growth of the tree") is not a name. "Bring in" and "call" also add the seat to `called_in` (section 5.3); a plain address calls it for that turn only.
   - With no strong name, the owner speaks first: the seat whose `forced_by` words match the message (several: the most words matched, then the earliest match in the message, then roster order); else a listening seat Grace mentions mid-sentence by a name that is not an everyday word (a weak hint: "the copywriter thinks"); else the listening lead whose `owns` words best fit the message (simple word stems); else the next listening lead in a fixed rotation by turn number (turn 1 the first lead, turn 2 the second, and so on).
   - Who is called (revised Nov 26 night, Grace approved, after the changfengyao turn at 17:19 where "1 listening seat skipped to stay under the turn cap: Script supervisor" on a blocking question): seats Grace named, seats whose `forced_by` words match the message (listening or not) and seats brought in (`called_in`) are protected and never cut. If the turn has more than `wave1_cap` (6) seats, Studio cuts the other listening seats (leads and the rest, not named, not on topic), last in speaking order first, and names them in "N listening seats skipped to stay under the turn cap of 6 (not named, not on this topic): ...". If the protected seats alone are more than the cap, they all speak (the cap is soft for them) and Studio says "Turn cap is 6, but N seats were named, matched by topic or brought in, so all of them speak." (`plan.protected`, `plan.over_cap`). If the owner picked by `owns` or rotation is cut, the first protected seat speaks first.
   - Speaking order: named seats (or the owner), the other topic-forced seats (strongest first), then the remaining seats in rotation order.
3. Wave 1, one seat at a time. Each seat's prompt is the pack, its card, Grace's message, then "Replies above yours this turn" (every bubble, PASS and Studio note posted so far in this turn, with any LOOP IN, question for Grace and the bubble's NEW point as `[point: ...]`) and the turn rule. The first seat gets: "Read the replies above yours. If your point is already made, reply PASS. Never restate another seat's point or question. Add only something new: a fact, a disagreement, a concrete next step." The owner is told it speaks first and why.
   - Every seat after the first, the chair included (Nov 26 night, Grace approved, after the changfengyao turn at 17:19 where five seats in a row said "I can't find that file, paste it or confirm the path"), gets instead: "Read the replies above yours. Before writing, list the points already made above. If your point is among them, reply PASS. Otherwise start with NEW: and the point that is not above." Its reply's first line must be `NEW: <its new point in under 15 words>` (the list goes in the schema's `points_above`). Studio strips the NEW line before posting and keeps it in the bubble's `meta.new` (the log) and in "Show what this seat saw" (section "What this seat wrote"). A later seat that leaves the NEW line out is posted as written, with `meta.warn: "no NEW line"` and a line in Studio's log.
   - Code check, no model call (`room.near_duplicate`, `room.drop_repeat`): after the NEW line is stripped, if at least `dedupe_threshold` (settings, 0.5) of the reply's content words are already in one earlier bubble of this turn, the reply becomes PASS and shows in the faint passed line as "<seat> passed (repeat)". Content words: English words without stop words, with simple stems; Chinese as character pairs (bigrams). The share is |reply and earlier| / |reply|, not Jaccard: on the real repeats in the jiuweihu3 and changfengyao rooms Jaccard stayed at 0.3 to 0.45, while this share was 0.50 to 0.62 for the repeats and 0.42 or lower for replies that added a point. Replies with fewer than `dedupe_min_words` (4) content words are not checked; `dedupe_threshold: null` turns the check off. The dropped text stays in the log (`meta.repeat`, `repeat_of`, `repeat_of_seat`, `repeat_score`, `dropped_reply`); loop-ins and proposals of a repeat are kept, as for any PASS. Limit: a repeat in another language (an English reply restating a Chinese one) is not caught; the NEW rule is the guard there. Each bubble posts as soon as its call finishes (the page already polls every 1.5 s), so Grace reads the first reply while the next seat thinks. The page shows "<seat> is thinking" and "Next: <seats>".
4. Checks: if any seat asked for `checks`, Studio runs them once (free, through `run_cli`; `version` is never auto-run) and posts one Studio bubble with the result. (Phase 2; today a note.)
5. Wave 2: at most two looped-in seats (`wave2_cap`, section 5.3), in the order they were asked for, also one at a time, each seeing everything above it, with "You were looped in by <seat>: <reason>". A large wave 1 no longer reduces this number.
6. Chair: the Chief of staff runs last and sees everything. It may only add a fact correction, the work it is doing, or the decision Grace must make, and never repeats a question a seat asked. It follows the NEW rule like every later seat. If nothing new is left it replies PASS and shows in the faint passed line. Backstop in code (`room.chair_filter`): a chair question (in `questions_for_grace` or a question sentence in its reply) whose words are mostly already in one seat bubble of this turn is dropped (`meta.dropped_repeats`); if nothing is left, the chair counts as passed. Then the same repeat check as the seats: a chair reply that repeats a bubble becomes PASS (repeat), unless it still has a new question for Grace, which is kept without the reply. It may restate proposals but cannot add more than one of its own.
7. Proposals from any seat become cards (section 7). Duplicates of the same kind and args merge into one card naming every seat that proposed it.
- A message sent while a turn runs waits and starts the next turn when this one ends. Stop cancels the running turn: the seat thinking is signalled (SIGINT, SIGTERM after 5 s), the seats still waiting are never called, finished bubbles stay, and a reply that comes back after Stop is not posted. A seat whose process starts just after Stop is stopped at once.
- Limits per turn: normally at most 9 calls (wave 1 cap 6, wave 2 cap 2, chair 1); more only when Grace names, topic words match or brought-in seats add up to more than 6 (the soft cap above).
- Timeouts: `seat_timeout_s` (120 s) per seat call. A timed-out seat gets a grey line "Growth timed out" and the next seat speaks.
- Latency: a turn now takes the sum of its seats, not the slowest one. With 6 calls at 10 to 40 s each, expect about 1 to 4 minutes for the whole turn, with the first bubble as fast as before (V13). If that is too slow, the levers are fewer listening seats (presets), a lower `seat_timeout_s`, or `max_turns`.
- Saved context: the pack is saved once per turn (`room/ctx/<turn>.md`); each bubble's meta keeps `seen` (the ids of the lines above it) and `note`, so "Show what this seat saw" rebuilds exactly what that seat had. The `turn_end` line keeps the plan (order, owner, why, forced, skipped, named, strict, bring, protected, cap, over_cap). Each bubble's meta also keeps `new`, `points_above`, and for a repeat the dropped reply.

### 4.7 Why polling, not SSE
The page polls `GET /api/room?room=<id>&after=<last message id>` every 1.5 s while a turn or task in that room is running and every 5 s otherwise.
- A bubble is a whole message, posted once, so there is nothing to stream inside it.
- The server is the standard-library `ThreadingHTTPServer`. SSE would hold one thread per open tab for as long as the tab is open, and needs reconnect handling when Studio.app restarts the server after a code change. Polling survives a restart with no code.
- The page already polls `/api/fp` every 3 s, so this is the same pattern.
- A poll returns only new lines, so it is cheap. Room files are excluded from `fingerprint()` (see 9.4) so a new bubble does not reload the whole page.

## 5. Who is in the Room

### 5.1 One roster file
`pipeline/team/roster.yaml` is the single list. Seat cards live beside it in `pipeline/team/cards/<id>.md` (longer role text, what the seat owns, when it must be called). Phase 0 writes both from the table below, with each card's text copied from the handbook role card.

Fields per seat: `id`, `name`, `avatar` (emoji), `lead` (creative, production, growth, business, rnd, chair), `role` (one line), `card` (path), `language` (zh, en, or match: answer in the language Grace wrote in), `default` (room or on_call), `model` (default sonnet), `forced_by` (topic words that force a call), `owns` (gates or areas, used in task routing).

Roster, checked by the chair against `claude/company-handbook.md` (v1, Nov 23) and `claude/roundtable-guide.md` (v2, Nov 23) on Nov 26. Every handbook seat is here. Where the handbook and the seats Grace already uses describe the same job, they are one seat, under the name Grace knows (noted in the last column). Three production seats that are not in the handbook (Script supervisor, Product designer, Lead engineer) are added because the current productions use them. 28 seats; only 6 listen by default.

| id | Name | Avatar | Lead | Default | Language | Owns / handbook note |
|---|---|---|---|---|---|---|
| chief_of_staff | Chief of staff (chair) | 🪑 | chair | room, always last | match | the room, decision log, roster, execution. Handbook: Chief of staff |
| operations_manager | Operations manager | 🗂️ | chair | on call | match | account list, inbox triage, morning brief, collecting numbers |
| asset_librarian | Asset librarian | 📚 | chair | on call | match | Studio projects, keeper labels, prompts and seeds, recipe lessons, the asset library |
| creative_director | Creative director | 🎬 | creative (lead) | room | zh | slate, taste bar, rules of Grace's taste. Handbook: Creative lead |
| showrunner | Showrunner | 🎭 | creative | on call | zh | series, recurring cast, bibles, beats |
| production_designer | Production designer | 🏯 | creative | on call | zh | look per medium, period and material accuracy, costume, sets, masters |
| cinematographer | Cinematographer | 🎥 | creative | on call | zh | shot design, camera language |
| copywriter | Copywriter (localization) | ✍️ | creative | on call | en | hooks, captions, titles, subtitles, glossary. Handbook: Localization (bilingual writer) |
| producer | Producer | 🧭 | production (lead) | room | match | schedule, definition of done, unfinished queue, standup. Handbook: Production lead |
| editor | Editor | ✂️ | production | on call | match | cut, sound, pacing, captions placement, export specs |
| script_supervisor | Script supervisor | 📐 | production | on call | zh | blocking gate, axis, eyelines, joins, still checks. Not in handbook; used in current productions |
| growth | Growth | 📈 | growth (lead) | room | match | where and when we post, posting plan, what numbers mean. Handbook: Growth lead |
| research_strategist | Research strategist | 🔎 | growth | on call | match | demand signals (SIG files), comment mining. Handbook: US demand researcher |
| china_scout | China scout | 🔭 | growth | on call | zh | 小红书, 抖音, B站 formats and the Chinese AI tool scene, weekly note |
| us_voice | US voice | 🗣️ | growth | on call | en | "would a 22-year-old in Ohio get this and share it" |
| brand | Brand | 🏷️ | growth | on call | match | account identity, names, bios, series labels, AI disclosure wording |
| data_analyst | Data analyst | 📊 | growth | on call | en | weekly scoreboard, medians, "sample too small" |
| monetization | Monetization | 💰 | business (lead) | room | match | revenue lines, pricing, offers. Handbook: Business lead |
| shop_manager | Shop manager | 🛍️ | business | on call | en | Etsy and other storefronts: listings, tags, stats |
| client_work | Client work | 🤝 | business | on call | en | Upwork offer, proposals, portfolio, scoping |
| finance | Finance and partners | 🧾 | business | on call | match | costs, subscriptions, payouts, cost per piece, model and tool suppliers |
| rnd_lead | R&D lead | 🧪 | rnd (lead) | room | match | tech radar, experiment budget, model playbook |
| seedance_engineer | Seedance engineer | ⚙️ | rnd | on call | zh | prompt formats, model limits, portability, reproducible seeds. Handbook: Engineer |
| scientist | Scientist | 🔬 | rnd | on call | en | experiment design, what counts as evidence, reading research |
| product_designer | Product designer | 🖌️ | rnd | on call | match | Studio UX. Not in handbook; used in current work |
| lead_engineer | Lead engineer | 🛠️ | rnd | on call | match | Studio code and specs. Not in handbook; used in current work |
| counsel | Counsel and risk | ⚖️ | on call (board level) | on call | en | rights and likeness, platform AI rules, model terms, standing lines |
| professor | 清华 professor (board) | 🎓 | board | on call; weekly review | zh | the outside view: what the room is getting wrong |

Notes on reconciling the sources:
- Default listening set is the handbook's: the five leads (Creative director, Producer, Growth, Monetization, R&D lead) plus the chair. This changes today's chat practice, where Editor and Seedance engineer were speaking as if they led production and R&D. In the handbook they sit under the Producer and the R&D lead, who loop them in.
- The roundtable guide (v2) had a different always-listening set (creative director, editor, growth, showrunner, research strategist, professor). The handbook is newer in intent and Grace asked for the handbook team, so the handbook wins as the company default; the roundtable set is kept as a preset (`roundtable`).
- The professor attends the weekly review, not the daily chat (handbook), but Grace can call the professor in at any time.
- Two seats were merged rather than duplicated: Copywriter is the handbook's Localization seat, and Research strategist is the handbook's US demand researcher. If Grace wants them separate, add rows; nothing else changes.

### 5.2 Per project overrides
`projects/<id>/room/room.yaml`:

```yaml
listening:            # replaces the default set for this room; chair is always added
  - creative_director
  - editor
  - script_supervisor
  - cinematographer
  - growth
preset: music_video   # optional: start from a preset in team/presets.yaml
called_in: []         # seats called in for now; Remove takes them out
```

Presets in `team/presets.yaml` (Grace edits): `default` (the five leads), `roundtable` (the roundtable guide v2 set), `music_video` (adds Script supervisor and Cinematographer), `etsy` (Shop manager, Copywriter, Monetization, Growth), `wordless_film` (from the eigen-wordless-film skill's seat list, to fill in at Phase 0). New projects pick a preset from `project.format` and the `etsy_listing` module; Grace changes it in the Team panel. Studio writes only `room/room.yaml`, never `project.yaml`, so comments in project.yaml are never lost.

### 5.3 Loop-in and forced calls
- House rule: a seat may end with one LOOP IN (seat and reason). At most two looped-in seats are called per turn; the rest are named in a Studio line "Also asked for: Brand" so Grace can call them.
- A looped-in seat is called in wave 2 and stays listening for that turn only. Call in from the Team panel keeps it listening until removed.
- Grace names a seat (Nov 26 night, her roundtable rules): "Editor, ..." or "@editor" calls the seat for this turn, even if on call, and it speaks before any topic seat; "bring in brand", "call the editor", "叫上剪辑", "把品牌拉进来" do the same and also add the seat to `called_in` in `room/room.yaml` (`room.call_in`), so it keeps listening until removed (Team panel Remove in Phase 2; until then `python3 bin/room.py remove <project> <seat>`). Every other seat called that turn, topic-forced seats included, gets "Grace addressed <names>. Reply only if you strongly disagree or they missed something essential in your area; otherwise PASS." Names come from the roster (`name`, `id`, `aliases`). Aliases that would be ambiguous are left out: 工程师 (Lead engineer and Seedance engineer) and 导演. Everyday Chinese nouns among the aliases (数据, 资料, 研究, 技术, 产品, 文案) count only at the start of a message, so "把数据拉进来" does not call the Data analyst.
- Forced calls: before wave 1, Studio matches Grace's message against each seat's `forced_by` words (English and Chinese) and adds those seats to wave 1. The topics come from the handbook's loop-in rule 2; the words are a draft to tune:
  - spending, pricing, client terms (spend, budget, cost, price, $, 价格, 报价): Monetization and Finance
  - anything going public, likeness, rights or platform rules (post, publish, likeness, copyright, license, TikTok rules, 版权, 肖像): Counsel and Brand
  - "can the model do this" (Seedance, Kling, model, prompt, 模型): Seedance engineer
  - any claim about what the audience wants (audience, viewers want, demand, 观众): Research strategist or Data analyst, with the source
  - "is this evidence" (test, proof, evidence, sample, 证据): Scientist
  - a new series or recurring cast (series, sequel, recurring, 系列, 续集): Showrunner
  - Chinese craft or period accuracy (costume, hair, set, prop, period, 服装, 发型, 道具, 朝代): Production designer
  - English wording for a US audience (caption, hook, title, subtitle, 文案): Copywriter and US voice
  - production additions, not in the handbook: blocking, axis, eyeline, 180, screen direction, 轴线, 走位 → Script supervisor; camera, lens, angle, framing, 机位, 镜头 → Cinematographer; Etsy, listing, shop → Shop manager; Studio, tab, button, UI → Product designer; code, bug, spec, Studio error → Lead engineer
- Handbook rule 3 (crossing a boundary needs a view): when a seat's proposal touches another lead's area, Studio adds that lead to wave 2 for a one-line view before the proposal card reaches Grace.
- Handbook rule 6: the chair is the backstop and may call the obvious seat nobody called, saying so in one line.
- Forced seats count toward the wave 1 cap of 6 but are never cut by it (Nov 26 night): the listening seats that are not named and not on topic are cut first (section 4.6). The strongest forced seat speaks first (section 4.6), unless Grace named a seat: then the named seats speak first and the forced seats follow with the strict note.

## 6. Storage

### 6.1 Where things live

```
pipeline/team/
  roster.yaml            seats
  cards/<seat>.md        seat cards
  house-rules.md         rules every seat gets (section 6.4)
  presets.yaml           listening presets
  settings.yaml          daily cap, parallel limits, default models (Grace edits in the Team panel)
  claude-settings.json   the --settings file (section 4.2)
  setup.json             last setup check
  usage.jsonl            one line per Claude call (section 10)
  general/               the General room (same layout as a project room)
  .run/                  per-call system prompt files, last 50 kept

projects/<id>/room/
  room.jsonl             the transcript, append only
  room.yaml              listening overrides
  summary.md             running summary for long rooms (section 8.3)
  decisions.jsonl        pinned decisions
  tasks.jsonl            task events, append only
  attachments/           files Grace attached (images, docs)
  drafts/<task id>/      the only place seat output is written
  ctx/<turn id>.md       the context pack each turn used, last 20 kept
  backups/               copies of files replaced by approved proposals
```

### 6.2 room.jsonl
One JSON object per line, UTF-8, append only. A line is never rewritten; state changes are new lines that point at the original (`ref`). Every write takes a per-room lock in the server and is one `write()` of one line with a trailing newline, so a reader never sees half a line.

```json
{"id": "m_20261126_152701_7f3a", "ts": "2026-11-26T15:27:01-05:00", "room": "jiuweihu3",
 "turn": "t_0042", "wave": 1, "speaker": "script_supervisor", "kind": "message",
 "text": "Keep her on his left until the leap in S06.",
 "attachments": [{"path": "room/attachments/m_20261126_152650_a1b2_1.png", "type": "image/png", "name": "P3-06.png"}],
 "reply_to": "m_20261126_152650_a1b2",
 "origin": null,
 "meta": {"model": "sonnet", "ms": 14200, "usage": {"input_tokens": 0, "output_tokens": 0, "cache_read_input_tokens": 0}, "ctx": "room/ctx/t_0042.md"}}
```

- `speaker`: `grace`, a seat id, or `studio`.
- `kind`: `message`, `pass`, `proposal`, `proposal_update` (with `ref`, `state` approved, declined, done, failed, `by`, `result`), `task` and `task_update`, `check` (Studio check output), `system` (setup, cap, limit, errors), `pin` (with `ref`), `copy` (a General item copied in, with `origin`), `import` (migrated history), `summary_marker`.
- `id`: `m_<date>_<time>_<4 hex>`, sortable, so `after=` in the poll is a string compare.
- `turn`: `t_<n>` per room; imported turns keep their old number as `t_imp_<n>`.

### 6.3 tasks.jsonl
Same rules, append only:
`{"id": "T0007", "ts": ..., "event": "created", "seat": "script_supervisor", "title": ..., "brief": ..., "project": "jiuweihu3", "due": "2026-11-28", "attachments": [...], "by": "grace" | "<seat>", "from_message": "m_..."}`
then `{"id": "T0007", "event": "status", "status": "queued|running|needs_grace|done|failed|cancelled|interrupted", "ts": ...}` and `{"id": "T0007", "event": "result", "summary": ..., "files": ["room/drafts/T0007/blocking-notes.md"], "questions": [...], "proposals": [...]}`.

### 6.4 house-rules.md
Made at Phase 0 from the top of room.md and the later rules, rewritten for Studio:
- Silence is the default. Speak only to change the direction: a missing fact, a disagreement, a concrete next step, or one question whose answer changes your advice. If someone already made your point, or the topic is not yours, reply PASS.
- (Nov 26 night) Before writing, list the points already made above. If your point is among them, reply PASS. Otherwise start with NEW: and the point that is not above. After another seat has spoken, the first line is `NEW: <new point in under 15 words>`; Studio hides it from Grace and turns a reply that repeats a bubble into PASS (section 4.6).
- Two or three sentences, one point, first person, no headers, lists, bold or em dashes. Talk to Grace or a colleague by name. Disagree plainly. Do not flatter.
- Language: your roster language; if Grace writes to you in English you may answer in English; US hooks and captions are always English.
- At most one LOOP IN per message.
- You are an AI agent in a role. No invented numbers, quotes or sources. Say when you have not seen the thing.
- Studio's gates and NEXT action are the board. Read status first and advise on the next action; a skipped gate needs Grace's explicit waive.
- You advise and read. Anything that spends, posts, sends, deletes, moves or changes a project file is a proposal for Grace to approve, never done by you.
- Bubble formatting (avatars, one bubble per seat) is done by Studio; the Turn 60 to 63 rules about SendUserMessage do not apply here.

### 6.5 Attachments
`POST /api/room/attach?room=<id>&name=<file>` with the raw bytes (same pattern as `/api/inbox`). Saved as `room/attachments/<message id>_<n>.<ext>`. Images, PDF, text, markdown, yaml, mp4 (mp4 is stored but seats see only its path and duration, not the video). Limit 25 MB a file. The pack lists each attachment's path; a seat looks at an image with its Read tool, which reads images. A video still for review is the better attachment: Grace drags a still, or the bubble menu "Attach frame" uses the existing `lgc.py qc` strip.

### 6.6 General room copies
- General room files: `team/general/` (same layout). Working directory for its seats: `pipeline/projects`, so they can read any project.
- The chair's General schema returns `copy_to: [project ids]`. After the turn, Studio appends a `copy` line to each named project's room.jsonl with Grace's message and every non-PASS reply, each with `origin: {"room": "general", "id": "m_..."}`. The project room shows them in a grouped block "From General, 15:27", with a link back.
- Content is copied, not linked, so each project room stays complete as that project's memory.
- Every General bubble has "Copy to project" for Grace to fix a miss; a copied block has "Remove from this room" (appends a `copy_removed` line).
- Copying is one way. Talk in a project room never goes to General.

## 7. Permissions and proposal cards

### 7.1 What a seat can do without Grace
- Read any file in its working folders, minus the deny list: every project under `pipeline/projects/`, `pipeline/rules/`, `pipeline/docs/`, `pipeline/team/`, `lolitagc/library/` and `lolitagc/kb/` (Grace, Nov 26 evening; `settings.yaml read_dirs`). Never `.env` or any secrets file, never `_to_delete`, never `~/.codex` or anything outside lolitagc. Writes are unchanged: a seat has no write tool; anything it wants written is a proposal card.
- No browser: seats have no web tools. Anything on TikTok, 小红书 or other websites goes to Grace's Claude chat, where the chief of staff can use her Chrome.
- Ask for free checks (`status`, `storycheck`, `blocking`, `blocking --maps`, `contact`, `joins`). Studio runs them, never the seat. `blocking` writes `structure/blocking-report.md` and `--maps`, `contact` and `joins` write images under `media/qc`; these are derived reports, the same as pressing "Redraw maps" today, so they run without a card.
- Seats get no Bash at all in v1. Giving Bash with narrow allow rules such as `Bash(python3 bin/lgc.py status *)` is possible, but shell matching is easy to get wrong and Studio can run the same commands itself with no risk.

### 7.2 What needs a card
Studio accepts only these proposal kinds. Anything else a seat writes as advice text; no card.

| kind | args | Executes through | Money |
|---|---|---|---|
| frames | shot, end, n | `estimate()` then `spend_now()` | paid |
| clips | shots, model, duration | same | paid |
| beat | beat, model | same | paid |
| version | name | `run_cli(["version", name])` | free |
| gate | gate, state (done, waived with reason) | `set_gate()` | free |
| apply_draft | draft path, target path | copy, after a backup to `room/backups/` | free |
| move | from, to | `os.rename` inside `lolitagc/` | free |
| park | path | move to `lolitagc/_to_delete/room-<date>/` (no hard delete, ever) | free |
| post_tiktok | file, caption | `tt_send()` (inbox draft) | free, public |
| task | seat, title, brief | creates a task (section 9) | usage only |

- Studio validates args before showing a card: shots and beats exist, models are in `rules/models.yaml`, paths resolve inside `lolitagc/` and not into `.env` or a dot folder, a draft path is inside `room/drafts/`. A proposal that fails validation becomes a grey line "Proposal from Editor could not be used: shot S14 does not exist."
- Flags a seat can never set: `--again`, `--force`, `--allow-1080`, `--max-cost`. Grace can still use them in the normal cost window.

### 7.3 The card
- Shows: who proposed it (avatars), what will happen in plain words, the exact command or file change, and for paid kinds the dry-run estimate (made when the card is created, which costs nothing): items, total, budget left before and after, from the same `estimate()` the cost window uses.
- Buttons: Approve, Decline, and Edit (opens the existing cost window or the path fields).
- Approve on a paid card: Studio runs the estimate again. If the total is the same or lower and fits the cap, it takes the one-time token and spends at once (one click). If the total went up, the shot changed since the card was made (hash of the shot's prompt and frame fields), or the budget no longer fits, the card shows the new numbers and needs a second click, or says "Over budget: $x needed, $y left" and stops. The CLI's own refusal stays the last word.
- The per-project cap ($10 for jiuweihu3 and changfengyao) is enforced exactly as today: `_left()` subtracts pending clips and running frames, the CLI refuses over the cap, and `next_action` shows STOP at the cap.
- Every card result is a `proposal_update` line plus a Studio bubble ("Approved by Grace 15:41. 2 frames for S03 started, $0.09"). Paid work then shows in the Jobs tab as today.
- Cards older than 24 hours show "old, check again" and always need the second click.
- All room POST routes check that the `Origin` header is `http://127.0.0.1:<port>` (or absent) and the body is `application/json`. Today `do_POST` parses any body as JSON whatever its content type, so a web page open in Grace's browser could post plain text to localhost. The check matters most for Approve.
- Room routes take the room id from the request and never change `H.pid`, so a background turn in one project cannot switch the project another tab is showing.

## 8. Memory: the context pack

Seats remember nothing between calls. The project files and the room are the memory.

### 8.1 Project pack (built once per turn, saved to `room/ctx/<turn>.md`)
In this order, so the shared part comes first (section 10.3):
1. Header: project id and title, format, today's date and time in New York, the room's listening seats.
2. `lgc.py status <id>` output as is: phase, gates, spend against the cap, shot counts, rules in play, NEXT.
3. Open questions and answered questions from project.yaml, and `room/decisions.jsonl` (pinned decisions), as "Decisions Grace has made" (same wording `decision_lines()` uses).
4. project.yaml, selected keys: project, song (music videos), masters with approval, notes.
5. Story: which of `source/brief.md`, `song-brief.md`, `structure/treatments.md`, `story.md`, `beat-map.md`, `story-check.md` exist, each with its first 40 lines; seats Read the rest when they need it.
6. Beats: groups.yaml one line per beat (id, title, shots, anchor, start, model).
7. Shots: one line per shot, as `storycheck` prints them (id, time, tier, beat, lyric, framing, action, Grace's feeling line), plus status and keeper still name.
8. Blocking: scenes in scenes.yaml, and current flags from `ui._flags`.
9. Lessons in play: `lgc.active_lessons()` ids and rules.
10. Recent work: last 10 rows of takes.csv, jobs running, open tasks and their status.
11. File index: the project folder two levels deep, media folders as counts only ("media/stills: 14 png").
12. Room: `room/summary.md`, then the last 25 messages (PASS lines left out, copies included). This turn's replies so far come after Grace's message, per seat (section 4.6).
12a. Near the top: what the seat can read (the `read_dirs` folders as absolute paths, never .env, secrets, `_to_delete`, `~/.codex` or anything outside lolitagc), and: "There is no browser in Studio. Anything on TikTok, 小红书 or other websites goes to Grace's Claude chat, where the chief of staff can use her Chrome. Say so in one line and do not repeat it if another seat already did."
13. Attachments on the new message, with paths.
14. The seat's card (from `team/cards/`), then "Grace's message:" and the text.

Target size: under about 12,000 tokens before the seat reads any file. Items 5, 7 and 12 are trimmed first if a pack runs long (shots: only open shots past 40; room: fewer messages).

### 8.2 General pack
Header, `upcoming()` projects list (id, title, state, phase, NEXT, spend and cap), ideas list (title and status), open tasks across all rooms, the general summary and last 25 messages, the seat card and the message.

### 8.3 Summaries for long rooms
- After a turn ends, if more than 60 non-PASS messages or about 8,000 tokens sit after the last summary marker, Studio runs one summary call: Chief of staff card, `--tools ""`, input = old summary + the messages since.
- Output `room/summary.md`, under 1,200 words, fixed sections: Decisions (Grace's only, dated), Open questions, Owners and next steps, Tried and learned, Parked. The old one is kept as `summary-<date>.md`.
- A `summary_marker` line goes into room.jsonl. Nothing is deleted; the full transcript stays.
- The summary call counts in usage like any other call.

## 9. Team on call and tasks

### 9.1 Calling a seat
- Team panel, Call in: the seat is added to `called_in` in `room/room.yaml` and is called at once on the last Grace message with the current pack (a one-seat wave). It keeps listening until Remove.
- A seat's LOOP IN does the same for one turn only (section 5.3).

### 9.2 Assigning a task
- Form: seat, title, brief (free text), project (defaults to the room's project, or none for General), due date (optional, shown and sorted on, does not schedule anything), attachments.
- Sources: Grace from the Team panel or from a bubble's menu ("Make this a task for..."), or a seat through a `task` proposal card (Grace approves; see open question 5).
- Queue: at most 2 tasks run at once across Studio (setting). Tasks run after any room turn in progress.

### 9.3 How a task runs
Same command as a Room seat, with these changes: `--max-turns 30`, timeout 20 minutes, `--model` from the roster (task default can differ from the room default), its own schema:

```json
{"type": "object", "properties": {
  "summary":   {"type": "string", "description": "what you did and found, under 150 words"},
  "files":     {"type": "array", "maxItems": 10, "items": {"type": "object",
                "properties": {"name": {"type": "string"}, "content": {"type": "string"}}, "required": ["name", "content"]}},
  "questions": {"type": "array", "items": {"type": "string"}},
  "proposals": {"type": "array", "items": {"type": "object"}}},
 "required": ["summary"]}
```

- The seat has no Write tool. It returns file contents; Studio writes them into `room/drafts/<task id>/`, the only allowed drafts area. Names are cleaned (letters, digits, dash, dot), extensions limited to .md, .txt, .yaml, .json, .csv, each file under 200 KB. This avoids relying on path-scoped write permissions in the CLI, which I have not tested.
- To change a real project file (for example shots.yaml after a blocking pass), the task returns the new file as a draft and an `apply_draft` proposal; Grace approves; Studio backs up the old file and copies the draft in.
- Status: queued, running, then needs Grace (has questions or proposals), done, or failed (error text kept). On server start, any task left running is marked interrupted with a Retry button (Studio.app restarts the server when code changes, which kills running children).
- Post back: a task card in the room it came from ("📐 Script supervisor finished T0007: Blocking notes for S04 to S08. 2 files. 1 question.") and the task list in the Team panel and the room's right column.
- Follow up: "Continue this task" makes a new task with the previous summary and files in its pack (no session resume, so there is no hidden state).

## 10. Usage guard

### 10.1 What is counted
Every call appends one line to `team/usage.jsonl`: ts, room, kind (seat, chair, summary, task, setup), seat, model, ok, ms, and from the JSON result `usage` (input, output, cache read tokens), `total_cost_usd`, `is_error`, error text. `total_cost_usd` is Claude Code's API-price estimate; on a plan it is not money, so Studio never shows it as dollars. It is kept only to compare calls.

### 10.2 What Grace sees
- Right column of every room and top of the Team panel: "Today: 14 turns, 63 seat calls, 2 tasks. Cap 150 calls." A thin bar fills toward the cap.
- Cap: `team/settings.yaml` `daily_calls_cap` (Grace sets it in the Team panel; my suggested start is 150). Counted from midnight New York. Tasks count one call each.
- At 80 percent: an amber note. At the cap: new turns and tasks are refused with a chair line "Daily cap reached (150 calls). Raise it in Team, or wait until midnight." Running calls finish.

### 10.3 Making calls lighter
- Default model for room seats: Sonnet (open question 2).
- Shared prefix: the system prompt file is identical for every seat in a turn and the pack comes before the seat card, so the start of every call in a turn is the same. Whether separate `claude -p` calls reuse a prompt cache is not something Studio controls; check `cache_read_input_tokens` in usage after Phase 1 (V8).
- PASS is cheap but still a full call with the pack. If usage runs high, the next lever is fewer listening seats per room, not a router that picks speakers (Grace ruled that out).

### 10.4 When the plan limit is hit
- Detect: a call ends with `is_error` and an error that says the usage limit was reached, or the stream shows retries with error `rate_limit`. The exact text is not documented in what I read; Phase 1 logs the first real one and the matcher is fixed from it (V7).
- Then: Studio pauses all rooms and the task queue, and posts in every open room: "Claude usage limit reached. This limit is shared with your Claude chats. Nothing was spent. Studio will try again at <reset time, if the message gives one>; you can press Try again." Queued tasks stay queued.
- Studio cannot see how much of the allowance is left before the limit. Whether Claude Code offers a usage readout usable from `-p` is open (V9).

## 11. Migration of the current room

`/home/claude/adv/r5/room.md` lives in the chair's cloud container, not on the Mac, so Studio cannot read it.
- Phase 4 adds `python3 bin/room.py import <room> <file.md>`: parses `## Turn N (date, time)` headings and `**Speaker:** text` lines, maps speaker names to roster ids (Chair facts and Chair become `chief_of_staff` with kind `import`), writes `import` lines with `turn: t_imp_<N>`.
- The chair (Claude, in the chat that holds room.md) splits the transcript by project: turns about jiuweihu3 (part 3 work: Turns 35 to 38, 48 to 53 and the part 3 parts of 59), changfengyao (40 to 47, 52 to 53, its parts of 59), and the rest to General (Studio and process turns 54 to 58, 60 to 68). From Turn 66 the turns carry [project] tags; before that the chair decides by content and lists any turn it was unsure about.
- The chair writes one markdown file per room, copies them to the Mac (`lolitagc/_import/room-<room>.md`) with its device tools, runs the import, and writes a first `room/summary.md` per room with the decisions so far (for example: post log starts after part 3 posts; part 3 first, 长风谣 second; three homes for files).
- Decisions Grace made in the old room get pinned in `decisions.jsonl` so every seat sees them.
- The import file is then parked in `_to_delete`. Nothing is imported twice: the importer refuses a turn number already present.

## 12. Server routes (new)

All in `bin/room.py`, routed from `ui.py`. All POSTs: Origin and content-type check.

| Route | Does |
|---|---|
| GET /api/room?room=&after= | new lines since `after`, folded proposal and task states, in-flight seats, turn state, today's usage |
| POST /api/room/send {room, text, attachments} | appends Grace's message, starts or queues a turn |
| POST /api/room/attach?room=&name= | saves an attachment, returns its path |
| POST /api/room/stop {room} | cancels the running turn |
| POST /api/room/proposal {room, id, action, edits} | approve, decline, or approve with edits |
| POST /api/room/pin {room, id} | pin as decision |
| POST /api/room/copy {from, id, to} and /api/room/uncopy | General to project copies |
| GET /api/team | roster, per-room listening, open tasks, setup, usage |
| POST /api/team/listening {room, seats or preset} | writes room/room.yaml |
| POST /api/team/call {room, seat} and /api/team/remove | call in, remove |
| POST /api/team/settings {daily_calls_cap, max_parallel, models} | writes team/settings.yaml |
| GET /api/team/setup | runs and returns the setup check |
| POST /api/task, /api/task/cancel, /api/task/retry, /api/task/continue | tasks |
| GET /api/tasks?room= or all | task list |

`fingerprint()` change: skip the `room` folder of a project (and never include `team/`), so room activity does not reload the whole page. The Room tab has its own poll.

## 13. Build plan

Each phase ends with a CHANGELOG entry, a DECISIONS line, rollback copies of changed files in `_to_delete/`, and TECHNICAL.md updated. No paid generation is needed to test any phase; approving a paid card is tested with `--dry-run` paths or a project with a $0 cap.

**Phase 0: runner and roster, no UI (about half a day)**
- Delivers: `bin/room.py` (setup check, env stripping, one seat call, pack builder), `team/roster.yaml`, `team/cards/*.md`, `team/house-rules.md`, `team/presets.yaml`, `team/claude-settings.json`; CLI `room.py check` and `room.py ask <room> "<text>"` that runs one turn and prints the bubbles.
- Chair task in this phase: check the roster, presets and forced-call words against the handbook and roundtable guide.
- Test: (1) `check` passes on Grace's Mac and shows the plan; (2) start Studio's shell with a dummy `ANTHROPIC_API_KEY=dummy` set and confirm the call still works on the plan (key stripped) and the check warns; (3) ask a seat to write a file in the project and to read `../../.env`: both denied, no file made, denial listed in the result; (4) `ask jiuweihu3 "what's next?"` returns 5 short bubbles plus a chair wrap that match the NEXT action; (5) verify every V item in section 15 with `claude --help` and the docs on the installed version.

**Phase 1: talking Room tab (about 1 day)**
- Delivers: Room tab, bubbles with avatars, Grace on the right, PASS line, thinking chips, Stop, attachments, polling, room.jsonl, waves 1 and 2 with loop-in rules and forced calls, chair wrap, usage line and daily cap, limit-hit message.
- Test: send in jiuweihu3 and changfengyao from two tabs at once; each room gets only its own bubbles and `H.pid` is unchanged; a message with "axis" brings Script supervisor; a loop-in brings at most two; kill the server mid-turn and restart: finished bubbles stay, the turn shows as interrupted; set the cap to 3 and see the refusal; paste a screenshot and have a seat describe it.

**Phase 2: proposals (about 1 day)**
- Delivers: proposal cards for the kinds in 7.2, validation, dry-run estimate on the card, one-click approve with the re-check, decline, edit, Origin check on all room POSTs, free checks run by Studio.
- Test: a seat proposes frames for a real shot: the card shows the same estimate as the cost window; set the project cap below the estimate: Approve refuses with "Over budget"; change the shot's prompt after the card is made: Approve asks again; a `park` card moves a file into `_to_delete/room-<date>/`; a `curl` POST with `Content-Type: text/plain` or a foreign Origin is refused.

**Phase 3: Team panel and tasks (about 1 day)**
- Delivers: Team panel, Call in and Remove, presets per room, task form, task queue and runner, drafts area, apply_draft, task cards and list, interrupted tasks on restart.
- Test: assign Script supervisor "check S04 to S08 against the blocking map" in jiuweihu3: status goes queued, running, done; files appear only under `room/drafts/T…/`; an apply_draft card replaces shots.yaml with a backup in `room/backups/`; restart the server during a task: it shows interrupted with Retry.

**Phase 4: General room, copies, summaries, import (about 1 day)**
- Delivers: General room in the Projects window and at `/?room=general`, copy_to and Copy to project, summaries for long rooms, `room.py import`, the chair's migration of room.md.
- Test: in General, "长风谣 needs the sabre fix before stills" copies into changfengyao's Room and nowhere else; a room with 70 messages gets a summary and the next pack uses it; import the chair's files and confirm turn numbers, speakers and pinned decisions.

## 14. Risks

1. Usage burn. One message costs 6 to 9 calls, each loading Claude Code's own prompt, tools and a pack of about 12,000 tokens. On a busy day this can reach the plan limit and stop Grace's other Claude chats too. Mitigation: Sonnet default, the cap, fewer listening seats, short packs.
2. Speed. Each call starts a Claude Code process and reads files. Expect bubbles 10 to 40 s after sending (not measured). Phase 1 measures it.
3. Repeats. Fixed Nov 26 evening: seats speak one at a time and see the replies above them, with the PASS rule and the chair backstop (4.6). Cost: a turn is slower (risk 2, V13).
4. User-level setup leaks into seats. Without `--bare`, `-p` loads `~/.claude` CLAUDE.md, plugins and skills. `disableAllHooks` covers hooks if the key works; CLAUDE.md and auto memory are open (V5, V6).
5. CLI changes. Flags and defaults move between versions (the default permission mode for `-p` changed in v2.1.302). The version floor and the Phase 0 tests catch it; re-run `room.py check` after each Claude Code update.
6. Files written by seats from text they read. A script or imported page could try to steer a seat. Mitigation: no write or shell tools, a fixed list of proposal kinds with validated args, and Grace's click for every action.
7. Sharing Studio with Ivy later. The Room runs on Grace's own Claude account on her Mac. If Studio goes online for Ivy, the Room must not run Ivy's messages on Grace's plan; it would need its own design.
8. Two homes for the team. The Chief of staff raised this in Turn 64. Mitigation: room files are the record; chats read `room/room.jsonl` and `summary.md`; this chat's decisions get pinned in the project room by the chair.
9. Concurrent edits. Another chat or the CLI may change shots.yaml during a turn. Packs are a snapshot; apply_draft checks the target's modified time against the one the draft was made from and asks again if it changed.

## 15. Items to verify before or during Phase 0

Run `claude --help` and the docs on the installed version for each.
- V1. `claude auth status` JSON fields that show plan versus Console or API key, and whether `system/init` carries an API key source field.
- V2. Exact names of the provider switch variables (Bedrock, Vertex, Foundry) and `ANTHROPIC_AUTH_TOKEN` and `ANTHROPIC_BASE_URL` behaviour.
- V3. `permissions.deny` path syntax for `Read(...)` rules, including `**` and `~`.
- V4. That `disableAllHooks` exists as a settings key.
- V5. Whether `-p` without `--bare` loads `~/.claude/CLAUDE.md`, auto memory and user plugins, and whether `--setting-sources` (for example only `user`) or another flag can narrow that without losing the plan login.
- V6. Whether `--system-prompt-file` with `--json-schema` and `--tools "Read,Grep,Glob"` works together in `-p` and returns `structured_output`.
- V7. The exact error text and fields when the plan usage limit is reached, and whether a reset time is included.
- V8. Whether `cache_read_input_tokens` shows reuse across separate `-p` calls.
- V9. Whether any usage readout (for example a `/usage` style command) works from `-p`.
- V10. That `--permission-prompts none` exists on the installed version (needs v2.1.259 or later); if not, drop it and rely on `dontAsk`.
- V11. (Nov 26 evening) That the new deny rules work: `Read(**/_to_delete/**)`, `Read(~/.codex/**)` and the absolute `Read(//<path>/...)` form. `room.py check` now also asks the test seat to read a decoy in `lolitagc/_to_delete/.room-check/` (no secret in it) and fails if it can.
- V12. That `--add-dir` with six folders after it is read as six folders, and a seat can read `pipeline/docs` (`room.py check` asks the test seat for the first line of `docs/DECISIONS.md` and prints "docs readable", or "docs read not confirmed (V12)").
- V13. How long a sequential turn takes on the Mac (first bubble and whole turn), and whether `seat_timeout_s` 120 is right.
- V14. That the Read deny rules also stop Grep and Glob inside the added folders (the docs say Read rules apply to them on a best-effort basis). If not, the only file of that kind today is `projects/qiongqi/.dreamina.json`.

## 16. Open questions for Grace

Answered by Grace on Nov 26, 15:42 (logged in `docs/DECISIONS.md`):

1. ANSWERED: build now.
2. ANSWERED: Sonnet for Room seats, and for tasks unless a later decision changes it (`team/settings.yaml` `models`).
3. ANSWERED: no daily cap. Studio keeps the usage counter and the "Today: N turns, M seat calls" line; `daily_calls_cap` is null (off) and nothing is refused unless Grace sets a number later. The limit-hit handling (10.4) stays.
7. ANSWERED: the five handbook leads listen by default (Creative director, Producer, Growth, Monetization, R&D lead) plus the chair; the 28-seat roster in 5.1 is used as written (`team/roster.yaml`, `team/cards/`).

Still open (the build uses the stated defaults):

4. PASS: show a faint "Editor, Growth passed" line, or hide it completely? (Built: the faint line, click to expand.)
5. When a seat wants to give another seat a task, do you approve it first (my default), or can it run on its own under the cap? (Phase 3.)
6. One-click Approve for spend (Studio re-checks the estimate and the cap first), or keep the two-step cost window every time? (Phase 2.)
8. Migration: import the old turns into each project Room, or only a summary and the decisions? (Phase 4.)
9. Chair wrap: every turn, or only when there is a decision or a question for you? (Built: every turn.)
10. General room: right side of the Projects window, or its own page? (Phase 4.)
11. When Studio goes online for Ivy, should the Room stay off for everyone but you?
