# Claude capability inventory input (Claude-side operational review)

Date: 2026-12-04, New York. Author: Claude (Claude-side review). Owner of reconciliation and implementation: Codex (Lead Engineer).
Scope: Workstreams A to G of the collaboration brief. Nothing outside this file was changed: no code, `capabilities.yaml`, `SYSTEM-MAP.md`, project state, KB, skills or Linear. Studio's own rule that every change gets a HISTORY row (`pipeline/team/house-rules.md` lines 40 to 44) is left to Codex at merge time, because the brief limits my writes to this file.

Labels: `FACT` (seen in a file I opened this session, with path and line), `INFERENCE` (reasoned from facts), `RECOMMENDATION`, `DECISION REQUIRED` (owner named in section 7). Current behaviour, documented intent and recommended architecture are kept apart and marked "now", "intent" and "recommend".

Files opened this session are listed in section 10. Anything not listed there was not read.

---

## 1. Executive findings

1. `FACT` The live production bypasses every enforced prompt crossing in the map. All five 暴君 video takes on Dec 3 and 4 were submitted in the Dreamina website (`tool = dreamina-web`), from prompt text files, with spend recorded by hand: `pipeline/projects/baojun/takes.csv` last five rows (G01 $1.31 / 870 credits, G02 $0.90, G03 $0.87, two tests $0.12 each). There is no `projects/baojun/jobs.jsonl`, and `projects/baojun/groups.yaml` contains `prompt_source` pointers (lines 11, 20, 29) but zero `prompt_provenance` entries. The SYSTEM-MAP's "Group or shot prompt" crossing (`SYSTEM-MAP.md` lines 38 to 48) never ran for the production it was built for.
2. `FACT` The prompt knowledge gate checks a list the author writes about itself. `knowledge_gate.validate_prompt` (`pipeline/bin/knowledge_gate.py` lines 151 to 178) passes when `sources_read` mentions each required path and `before_sending` is `true`; the module says so itself ("It does not claim that a file was read", lines 7 to 8). `INFERENCE` A Claude chat that writes the list from memory passes the gate. This is exactly the L082 failure mode (`pipeline/rules/lessons.yaml` lines 633 to 640, evidence `repeated`).
3. `FACT` The gate's required source list is Seedance-only (`knowledge_gate.py` lines 49 to 66: Seedance card, `seedance-prompting.md`, `fight-prompts.md`, `camera-moves.md`). Eigen projects follow a different pack (`eigen-wordless-film` skill lines 10 to 13: lessons with `trigger: {model: eigen}`, `camera-moves.md`, `flythrough.md`, `kb/guzhuang/`). `INFERENCE` Wiring the gate into the Eigen path as written would block valid Eigen prompts or force false attestations.
4. `FACT` Claude works through at least 11 distinct execution surfaces (section 2). Only four of them enter Studio through code that validates the output: the Room, the stills check, the edit review and the audience reading. The rest reach Studio by writing files directly over the device bridge, or not at all.
5. `FACT` The four formal skills exist and are readable at `/Users/graceliu/Claude/Projects/Autonomous Blog Content/ai短剧制作工作流/.agents/skills/`. They are written for Codex (`agents/openai.yaml` in three of them), keep their state in a workflow tree (`data/`, `config/`, `schemas/`) outside the granted folder, and overlap Studio at four points: demand evidence, the idea list, the source brief and script, and the storyboard. My earlier statement that they could not be found (`CLAUDE-REVIEW-RESPONSE.md` lines 108 to 109) is obsolete.
6. `FACT` Four Claude-side skills act as standing instructions for production chats and are not in the catalog: `lolitagc-production-process`, `craft-reference-study`, `guzhuang-aesthetics`, `eigen-wordless-film`. Two of them authorize Claude to write canonical knowledge directly (kb files, seat cards, `rules/lessons.yaml`, roster trigger words) with no approval step (`craft-reference-study` SKILL.md lines 25 to 39; `eigen-wordless-film` SKILL.md line 47).
7. `FACT` Seat cards, Claude skills and house rules give conflicting instructions on who reads the kb, where backups go and who may change code (section 4 flags). `INFERENCE` Because chats load a skill but not always the seat card it names, the conflict resolves to whichever file the chat opened last.
8. `RECOMMENDATION` Put enforcement at three crossings every author already passes, in this order: (a) a browser-take import that a Dreamina-web take cannot skip (job row, prompt file, cost, provenance), (b) prompt save into `groups.yaml` or `shots.yaml` with the knowledge pack injected or hashed, not self-reported, (c) learning promotion as a proposal Grace approves. Section 9 orders the capability rows by this risk.

---

## 2. Claude execution surfaces

Now = current behaviour. Paths and lines are in the Evidence column and section 10.

| # | Surface | Trigger | Project required | Current-turn instructions (must be reopened) | Tools | Read authority | Write authority | Paid authority | Input artifact | Output artifact | Storage | Approval | Studio crossing | Bypass | Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 | Ordinary Claude chat (no Project) | Grace starts a chat | No | None enforced | Web search, file tools in workspace | Web, uploads | Workspace only | None directly | Grace's message | Answer, file | Chat; workspace | None | None | Everything; nothing reaches Studio | `INFERENCE` from tool set; no file governs it |
| A2 | Claude Project chat "digital arts" (production and pipeline chats) | Grace starts a chat in the Project | No, but `lolitagc-production-process` says create one first | `lolitagc-production-process` SKILL.md (whole); the seat card for the gate (SKILL.md line 24, L082); `lgc.py status <id>` output (line 12) | Device bridge bash on Grace's Mac (connected folders), Projects docs, memory, Linear, Claude in Chrome, web | All connected folders, Project docs, memory | Any file in connected folders, Project docs, Linear | Indirect: through Chrome (Dreamina web) or by running `lgc.py video` over the bridge | Project files, Grace's message | `structure/*.md`, prompt `.txt`, `groups.yaml` edits, kb edits, Project docs | Canonical project folder (direct write) and staging Project docs | Grace in chat; recorded only if the chat writes it down | Direct file write; or a `prompt_source` pointer (baojun `groups.yaml` lines 1 to 29) | Writes canonical files without Apply; submits takes in Dreamina web | `lolitagc-production-process` lines 8 to 15, 50 to 58; baojun `takes.csv` |
| A3 | Claude in Chrome on Dreamina web (generation) | Chat decides to submit; Grace approves in chat | Not enforced | Seedance card five sources (L082) and `seedance-prompting.md` "Before sending" (line 79) | Chrome extension (Grace's signed-in browser) | Web pages | Dreamina canvas | Yes: Grace's Dreamina credits | Prompt text file, reference images | Clip downloaded by hand | `media/clips` after manual copy; `takes.csv` row by hand | Grace's yes in chat | Manual `takes.csv` row | Cost window, knowledge gate, reference approval, job record | baojun `takes.csv` 5 rows `dreamina-web`; no `jobs.jsonl` |
| A4 | Claude in Chrome on TikTok, 小红书, Douyin (research and reference study) | Grace shares a link | No | `craft-reference-study` SKILL.md; house rules line 16 routes these here | Chrome extension | Logged-in sites | Workspace, then kb over bridge | No | Post URL | Frames, OCR, kb entries | kb (canonical) | None required | Direct kb write | Learning promotion without review | `craft-reference-study` lines 15, 25 to 39; `house-rules.md` line 16 |
| A5 | Claude Code session on Studio code (pipeline chat, this surface) | Grace asks for a code change | No | `pipeline/team/house-rules.md` lines 38 to 46 (logging); spec for the change | Bash on Mac, file edit, tests | Whole `lolitagc` | Code, rules, team files, docs | Can run paid commands over the bridge | Spec, ticket | Code change, HISTORY row | Canonical repo (no git: `CLAUDE-REVIEW-RESPONSE.md` line 87) | Grace in chat | None (edits live code) | Concurrent writers (ChatGPT, Codex) on the same files | `house-rules.md` 40 to 44 |
| A6 | Room seat (discussion) | Grace's message in a project Room | Yes | Seat card + `house-rules.md`, injected as system prompt | `Read, Grep, Glob` only; Bash, Edit, Write, web and MCP disallowed | `read_dirs`: projects, rules, docs, team, library, kb | None (proposals only) | None | Context pack + room transcript | Two-sentence reply, up to six proposals | `projects/<id>/room/` | Grace clicks Apply on a card | `roomapply.py` typed edits (`EDIT_FIELDS` line 21) | Low; but idle since Nov 28 | `room.py` 1121 to 1140; `team/settings.yaml` 40 to 46; `house-rules.md` 9, 15, 28 to 34 |
| A7 | Studio task: stills check | Studio button or NEXT `stills_check` | Yes | Script supervisor card; `team/stills-check-method.md` (exists, not opened by me) | `claude -p` on Grace's plan (`stillscheck.claude_args`, line 230) | Project, kb | Reply only; Studio writes the check file | Auto-fix can spend up to `autofix.max_usd` (per earlier review; not re-opened) | Stills + crops + brief | `structure/stills-check-<date>.md` | Canonical, written by Studio | Grace approves stills | Studio validates and saves | Stills approved in ChatGPT chat without the check | `stillscheck.py` 136, 230, 280; `lgc.py` 1098 |
| A8 | Studio task: edit review | Auto-edit round | Yes | Editor card; `fight-rhythm.md` injected for fight projects | `room.call_seat(..., "task")` | Project | Reply only | No | Frame strips, scorecard, timeline, notes | Review JSON in job round | `jobs.jsonl` round | Grace in review loop | Studio parses | Edits finished in CapCut (eigen skill step 9) or by `finish_pass.py` in a chat | `edit_review.py` 91 to 147 |
| A9 | Studio task: audience reading (legacy) | Audience Check approval | No (idea level) | Research strategist card (`team/cards/research_strategist.md`) | `room.call_seat` task with `--json-schema` | Saved comments | Reply only | Apify spend approved separately | Anonymised comments | Reading YAML | `audience/readings/<id>/` | Grace approves spend | Studio validates citations (`audience.evidence_themes`) | None significant | `audience_jobs.py` (research, build_reading) |
| A10 | Demand Research analysis (Claude model on the Anthropic API) | Demand Research study | No | Code-built system prompt; no seat card | HTTPS to Messages API with structured output | Saved sample only | None | Yes: API credits per token | Brief, sample | Plan and report JSON | `pipeline/demand_research/` | Grace approves collection | Studio validates | Not a Claude-plan surface; must not share keys with A6 to A9 | `demand_anthropic.py` 14 to 56; `demand_workspace.py` 203, 252 |
| A11 | Claude skills as procedures inside A2 (`lolitagc-production-process`, `craft-reference-study`, `guzhuang-aesthetics`, `eigen-wordless-film`) | Skill description matches the request | Varies | The SKILL.md itself; most then name seat cards and kb files | Those of A2 | Those of A2 | Those of A2, including kb, cards, lessons | Those of A2 | Varies | Kb entries, prompts, lessons | Canonical kb and rules | None in the skills for kb writes | None | Learning promotion; conflicting rules (section 4) | SKILL.md files listed in section 10 |

Count: 11 surfaces.

Notes on intent vs now:
- `FACT` Intent (lolitagc skill line 8): "Studio is the single source of truth. Every chat follows its gates. Nothing is planned in loose files." Now: 暴君's prompts live in seven loose files under `projects/baojun/structure/` (`duel-prompt-v1.txt`, `duel-prompt-v2*.txt`, `one-prompt-30s-seedance25.txt` and others).
- `FACT` Intent (same skill line 54): "A plan written in a Claude chat (a `claude/...` project doc) is not visible to Studio. Copy it into the project's `source/` or `structure/` folder." Now: the previs camera plans exist as Project docs (`claude/previs-beats-2-3-cameras-2026-12-01.md`, `claude/previs-beats-5-11-cameras-2026-12-03.md`, listed in the Project). `INFERENCE` I did not check whether copies exist in the project folder.

---

## 3. Formal skill contracts

All four skills were read in full this session, with their `references/*.md` and validator scripts. Root: `/Users/graceliu/Claude/Projects/Autonomous Blog Content/ai短剧制作工作流/.agents/skills/`.

### 3.1 tiktok-demand-collector

- Path: `tiktok-demand-collector/SKILL.md` (31 lines). No `references/`, `scripts/` or `agents/` folder inside the skill.
- Triggers: "collection stage of ai短剧制作工作流" (line 3). Excludes liking, following, commenting, posting.
- Phase and unit: Develop / per post (one snapshot per post, line 8).
- Required inputs: `data/candidate_queue.jsonl` (oldest `queued`), `config/pipeline.json` per-run limit (line 12).
- Tools and permissions: Grace's authenticated local Chrome; read only; no credentials stored (lines 13 to 14). Writes queue status, snapshot and run events.
- Knowledge dependencies: `schemas/post-snapshot.schema.json` (line 8), `scripts/validate_data.py` (line 30). `FACT` Both live outside the skill folder and outside the granted path; not read.
- Output schema: one JSON per post at `data/post_snapshots/<post_id>.json` (line 8): caption, creator, date, visible metrics, comment text, likes, dates, reply counts; `null` plus `limitations` for missing fields (line 20); dedupe by comment ID or stable hash (line 19). Run events appended to `data/run_events.jsonl` (line 28).
- Output location: the workflow tree's `data/`, not Studio.
- Project requirement: none.
- Approval boundary: none stated; read-only collection. Status `blocked` on login gates or CAPTCHAs, never bypass (line 27).
- Overlapping Studio behaviour: Demand Research collects through Apify (`demand_tiktok.py`, AGE-382) with anonymisation (`audience.prepare_comments` drops names before storage). The skill keeps `creator` and comment authors in the hash key (line 19), so author identity is stored.
- Proposed adapter boundary: `RECOMMENDATION` A read-only importer that turns `post_snapshots/*.json` into a Demand Research sample with Studio's anonymisation applied on import, marked `source: browser_collector`. Studio never drives the browser.
- Packaging: `RECOMMENDATION` Keep external. It needs Grace's live browser, which Studio has no access to (`house-rules.md` line 16).
- Migration risks: author identity in snapshots versus Studio's no-handles rule; two different comment-order assumptions (scroll order here, most-liked check in `audience.prepare_comments`); TikTok terms (Studio's spec records Grace's Nov 30 decision for Apify only).

### 3.2 idea-slate-manager

- Path: `idea-slate-manager/SKILL.md` (39 lines), `references/slate-contract.md` (51 lines), `scripts/idea_slate.py` (128 lines), `agents/openai.yaml`.
- Triggers: "after demand mining to add, merge, score, review, greenlight, or select the next video idea" (line 3).
- Phase and unit: Develop / idea (portfolio).
- Required inputs: demand clusters with evidence IDs (line 12); `data/idea_slate.json`.
- Tools: the Python script (`validate`, `rank`, `next`, `recompute`, `transition`, lines 29 to 37). Atomic save via temp file and replace (`idea_slate.py` lines 22 to 26).
- Knowledge dependencies: `references/slate-contract.md` before changing scores or status (line 8).
- Output schema: idea record with required keys `idea_id, title, promise, status, demand_evidence_ids, evidence_confidence, scores, risk_score, manual_boost, blockers, dependencies, estimated_cost_usd, estimated_hours, last_reviewed_at` (`idea_slate.py` line 15); 13 statuses (line 17); scoring rubric with ten weighted criteria, confidence multiplier, risk penalty and a bounded manual boost (contract lines 11 to 32); `decision_log` on every transition (SKILL.md line 37).
- Output location: `data/idea_slate.json` in the workflow tree.
- Project requirement: none.
- Approval boundary: "Human greenlight remains required" (line 39); greenlight requirements in contract lines 40 to 47.
- Overlapping Studio behaviour: Studio keeps ideas in `pipeline/ideas.yaml` (V01 to V08 seen on Nov 30) with a free-text status and no scores. Demand Research links reports to ideas (AGE-382 spec).
- Proposed adapter boundary: `DECISION REQUIRED` (D12) which file is canonical. `RECOMMENDATION` One canonical slate. If it is the skill's JSON, Studio reads it and writes only through `idea_slate.py transition`; if it is `ideas.yaml`, the skill's scores become fields there and the script is ported.
- Packaging: `RECOMMENDATION` Shared external skill plus a Studio adapter (matches `GAP-CLOSURE-TECH-SPEC.md` line 262).
- Migration risks: two idea lists drifting; ID collision (V-numbers versus `idea_id`); Studio's `started` status versus the skill's eight-step lifecycle.

### 3.3 historical-short-drama-script

- Path: `historical-short-drama-script/SKILL.md` (33 lines), `references/script-contract.md` (59 lines), `scripts/validate_script_spec.py` (77 lines).
- Triggers: 剧本, episode script revisions, canon-grounded fan scenes, dialogue and localization, preparing a script for storyboard (line 3). Excludes shot prompting and editing.
- Phase and unit: Develop to Plan / episode or scene.
- Required inputs: sources for the source brief (line 12), creator answers to batched questions (line 13), platform, runtime, budget, IP rules (line 14).
- Tools: validator script; research tools unspecified (`INFERENCE` web and Grace's sources).
- Knowledge dependencies: `references/script-contract.md` before producing (line 8).
- Output schema: `script-spec.json` with top-level keys `schema_version, script_spec_version, episode_id, status, series_profile_version, source_brief_version, character_bible_version, set_bible_version, source_brief, premise, constraints, characters, set_bible, beats, sound_plan, text_plan, open_questions, approval` (`validate_script_spec.py` line 6); character, voice, beat and line field sets in lines 8 to 11. Four layers kept apart: evidence, inferences, creative_changes, production_decisions (contract lines 9 to 14). `script.md` is a view.
- Output location: not stated in the skill (`INFERENCE` episode folder in the workflow tree).
- Project requirement: implied episode; not a Studio project.
- Approval boundary: G3 lock rules (contract lines 46 to 59); creator waivers recorded (line 19).
- Overlapping Studio behaviour: Studio's `source` and `structure` gates (`lgc.py next_steps` lines 952 to 962: song or source, story check, `structure/beat-map.md`), character bibles (`bibles/`, `character_bibles.py`), `scenes.yaml` set geography, dialogue marking face/over/vo (L075, `dialogue-scenes.md`). The script spec is richer than any single Studio file.
- Proposed adapter boundary: `RECOMMENDATION` Import a locked `script-spec.json` into a new project as: `source/source-brief.md` (view), `bibles/characters.yaml` (character cards), `scenes.yaml` seed (set bible), `structure/beat-map.md` (beats), lines into a dialogue table. Preview diff before write; refuse to overwrite approved bibles.
- Packaging: shared external skill plus importer.
- Migration risks: voice plan fields (two TTS auditions, line 15) have no Studio home; `emotion_track` per character per beat has no Studio field; script is 9:16-assumed nowhere but storyboard says vertical (storyboard line 3) while some Studio projects are 16:9 (changfengyao).

### 3.4 historical-short-drama-storyboard

- Path: `historical-short-drama-storyboard/SKILL.md` (43 lines), `references/storyboard-contract.md` (36 lines), `scripts/validate_storyboard.py` (41 lines).
- Triggers: 分镜, shot design, shot prompts, continuity planning, validating a storyboard before generation (line 3). Excludes editing and media generation.
- Phase and unit: Plan / episode, beats and shots.
- Required inputs: approved `script-spec.json` plus locked series and asset bible (script SKILL.md line 31; storyboard lines 10 to 12), provider capability profile, budget.
- Tools: validator script.
- Knowledge dependencies: `references/storyboard-contract.md` quality gates (line 25).
- Output schema: `storyboard.json` top-level keys (contract line 5 to 7) and 47 required shot fields (contract line 11, `validate_storyboard.py` line 7), including `provider_overrides`, `attempt_budget`, `cost_estimate`, `lip_sync_required`, `voice_asset_id`, `transition_in/out`, `must_match_previous`. Also `storyboard.md` and `captions.yaml` (lines 31 to 33).
- Output location: not stated.
- Project requirement: an episode with a locked script.
- Approval boundary: automatic gates 1 to 9 and human gates (contract lines 13 to 32).
- Overlapping Studio behaviour: `shots.yaml` (template fields listed in `CLAUDE-REVIEW-RESPONSE.md` line 57), `scenes.yaml` and blocking maps, groups (`groups.yaml`, L076), previs (AGE-381). `FACT` The skill's unit is the shot ("Limit each generated clip to one principal subject action plus one camera action", line 22); Studio's production unit for Seedance is the group of 2 to 5 shots written as timed beats (L076, Seedance card "Generation groups", lines 34 to 36).
- Proposed adapter boundary: `RECOMMENDATION` Importer to `shots.yaml` plus a proposed `groups.yaml` grouping step, with a previewed diff and impact report (matches `GAP-CLOSURE-TECH-SPEC.md` line 267). `provider_overrides` become the group prompt's input, not the prompt itself.
- Packaging: shared external skill plus importer.
- Migration risks: one-action-per-clip rule (line 22) conflicts with group prompting for Seedance 2.x; `DECISION REQUIRED` D2 and D3. Storyboard says "vertical" in its description; Studio supports both aspects.

### 3.5 Claude-side skills (not in the brief's list, found in use)

`FACT` Read in full: `lolitagc-production-process` (63 lines), `craft-reference-study` (41 lines), `eigen-wordless-film` (64 lines). `guzhuang-aesthetics` was loaded earlier in this long session; I did not reopen it this turn, so I do not cite its lines. They are synced Claude skills (path `/root/.claude/skills/synced/.../`), not in the `ai短剧制作工作流` tree. `RECOMMENDATION` Register them as procedures in the catalog (owner Grace, runner Claude chat) so their conflicts with seat cards become visible.

---

## 4. Seat dependency matrix

Cards read this session: `pipeline/team/cards/<seat>.md`. "Current-turn reads" = what the card says to open for the artifact. "Enforcement" = what code checks.

| Seat | Called when | Owns | Current-turn reads | Conditional KB | Input | Output | Review/approval | Current enforcement | Bypass |
|---|---|---|---|---|---|---|---|---|---|
| Chief of staff | Every turn, last (card line 12) | Chair, decision log, roster | `house-rules.md` | None | Room turn | One line or PASS | Grace | Room order in `room.py` | Chats act as chief of staff without the card (handbook role) |
| Producer | Listening in every room | Schedule, definition of done, unfinished queue (line 10) | `house-rules.md` | None | Room turn | Advice | Grace | None | NEXT in `lgc.py next_steps` does this job |
| Creative director | Listening; source gate; finishing pass | Slate, taste bar (line 10) | `kb/shenmei/palettes.md`, `artists.md` at source gate (line 20); `templates.md` for posters (21) | Fights: `action-principles.md` rules 3, 6, 8 (line 38) | Project look | `look:` note; finishing suggestions | Grace picks (line 34) | None in code | Look chosen in a chat without the card |
| Showrunner | Topic words series, sequel, 系列, 续集 (line 16) | Series, cast, bibles, beats (line 10) | `kb/story/structure.md` (line 20) | Fights: `action-principles.md` 5 to 7, `fight-rhythm.md` (24); dialogue: `dialogue-scenes.md` 5, 8, 9 (28) | Story, source | Beats, hook, reversal | Grace | Story check file (`lgc.py storycheck`) | Script skill writes beats outside Studio |
| Seedance engineer | Topic words seedance, kling, model, prompt (line 16); NEXT `video_prompts` (`lgc.py` 1119) | Prompt formats, model limits (line 10) | Five source groups (lines 22 to 26) | Fights: `action-principles.md`, `fight-prompts.md` (28); dialogue: `dialogue-scenes.md` rule 1 (32); groups L076 (36); "Before sending" (38) | Shot or group row, bibles, look, model, prior takes | One prompt per group | Cost window | `knowledge_gate.require_prompt` on `lgc.py` group and shot video paths only (`lgc.py` 1730, 1901) | Dreamina web; self-attested `sources_read` |
| Editor | Edit gate; Studio edit review task | Cut, sound, pacing, captions, export (line 10) | `editing.md` (20), edit plan per take (24 to 28), check file before export comments (32) | Fights: `fight-rhythm.md`, beat map (21), `action-principles.md` 2, 6, 14 (48); dialogue rules 2, 5 (52); 震撼 recipe (58 to 60) | Takes, beat map | `structure/edit-plan.md`, review | Grace approves plan | `knowledge_gate.require_edit` at render (`lgc.py` 1385, `ui.py` 1512, `autoedit.py` 458) | CapCut finish (eigen skill step 9); `finish_pass.py` run from a chat |
| Script supervisor | Topic words blocking, axis, 180, 轴线 (line 16); stills check | Blocking gate, axis, joins, still checks (line 10) | `guzhuang/formulas.md` F11, F14; `lessons.md` (22 to 25) | Fights: `action-principles.md` 1, 4; L079, L080 (29 to 31); dialogue rules 1, 2 (35) | Stills, prompts, blocking | Verdicts KEEP/FIX/REDO | Grace approves stills | Stills check task (A7) | Stills approved from a ChatGPT chat without the check |
| Cinematographer | Topic words camera, lens, 机位 (line 16) | Shot design, camera language (line 10) | `composition.md` at plan gate (24); `techniques.yaml`, `camera-moves.md` (26) | Fights: `action-principles.md` 1, 4, 5, `fight-rhythm.md` (25); dialogue 3, 4, 6, 7 (31); groups (35) | Shots | Camera per shot, groups | Grace | Blocking maps check sides | Previs camera plans in Project docs |
| Production designer | Topic words costume, set, 服装 (line 16); NEXT `bibles` (`lgc.py` 1183 to 1186) | Look per medium, period, costume, sets, masters (line 10) | `guzhuang/vocab.md`, `formulas.md`, `eras.md`, `lessons.md` (24); `shenmei/templates.md` Realism check (25); `architecture.md` (26) | Fights: `action-principles.md` rule 3 (32) | Characters, sets | Bibles, master approval | Grace | `character_bibles.py` review | Masters made and approved in chat |
| Copywriter | Topic words caption, hook, 文案 (line 18) | Hooks, captions, titles, glossary (line 10) | `guzhuang/formulas.md` F6, F16; `vocab.md` (24 to 27) | Dialogue release note (31) | Cut | Captions | Grace | None | Captions written in chat |
| Research strategist | Topic words audience, demand, 观众 (line 18); audience reading task | Demand signals, comment mining (line 10) | None named | None | Comments | Themes, test | Grace | Citation check in `audience.evidence_themes` | Demand Research uses the API, not this card |
| Growth | Listening (lead) | Posting plan, numbers (line 10) | None named | None | Numbers | Advice | Grace | None | Post-release numbers handled in chats |

Count: 12 seats.

Flags:
- `FACT` Conflicting instructions on kb access. Seedance card line 20: "Every seat can read all of `lolitagc/kb`". House rules line 46 and Editor card line 16, Script supervisor line 20, Copywriter line 22: in production rooms only the Creative director, Cinematographer and Production designer read the kb. Roster `kb_dirs` (`team/roster.yaml` lines 10, 68, 83, 98, 113) says per-seat folders, but `team/settings.yaml` `read_dirs` grants all of `kb` (lines 40 to 46), so `kb_dirs` has no effect (also `CLAUDE-REVIEW-RESPONSE.md` line 65).
- `FACT` Backups. House rules lines 40 to 44 require a HISTORY row and a backup; `craft-reference-study` line 43 agrees; `eigen-wordless-film` line 47 says "No backup files".
- `FACT` Code ownership. `craft-reference-study` line 39: "Do not change `pipeline/bin/` (pipeline chat only)". `INFERENCE` Obsolete: ChatGPT and Codex now write code (36 of 53 December changelog entries from ChatGPT per `CLAUDE-REVIEW-RESPONSE.md` line 87).
- `FACT` Ownership ambiguity: `eigen-wordless-film` lines 17 to 30 name seats that are not in the roster or handbook role cards used by Studio ("Stylist", "Brand and copy", "Growth PM", "Research strategist (with lead gen)") and says "The NYC team is retired" (line 32). The Production designer card already calls itself "the team's stylist" (line 20).
- `FACT` Duplication: the finishing pass appears word for word in the Creative director card (lines 24 to 34), the Editor card (lines 34 to 44) and `lolitagc-production-process` step 7b (line 26).
- `FACT` Requirements split between skill and card: the Seedance five sources are in the card (lines 18 to 26), restated in the skill (line 24) and resolved again in code (`knowledge_gate.py` 49 to 66). Three copies of one pack.
- `FACT` Assumed tools the seat lacks: Editor card line 32 says "Grace or Claude runs `lgc.py check`" and Room seats have no Bash (`room.py` 1131 to 1132); `techniques.py find` (Seedance card line 28) and `techniques.py plan` (Cinematographer line 26) are commands a Room seat cannot run.
- `FACT` Work too large for the Room schema: reply `maxLength` is about 475 characters (`room.py` 1075 to 1117); house rules cap two sentences (line 9). A group prompt, an edit plan, a still verdict sheet or a storyboard cannot fit. Tasks reuse the same schema (`call_seat` line 1542 uses `schema_for(kind)`).
- `FACT` Seats not used in the actual workflow: 194 seat calls in `team/usage.jsonl`, the last three on Nov 30 and Dec 1 (an editor task, a setup call and a research_strategist task). `INFERENCE` Producer, Chief of staff, Growth and Copywriter have no current production use beyond Room discussion that has been idle since Nov 28.

---

## 5. Knowledge-pack recommendations

Paths relative to `~/lolitagc` unless they start with `projects/`. "Verbatim" means injected whole; "summarizable" means a pack may carry a digest with a pointer. Every pack records `{pack, version or file hash, sources}` in the output (RECOMMENDATION, matches `GAP-CLOSURE-TECH-SPEC.md` line 126).

### 5.1 demand_research
- Always: `pipeline/docs/specs/demand-research-2026-12-01/tech-spec.md` (evidence and sampling rules §3, §4); `pipeline/docs/specs/audience-check-2026-11-30/backlog-reading-summary.md` (summary section rules); evidence rule as code in `pipeline/bin/audience.py` `evidence_themes`.
- Conditional: TikTok only versus Instagram adapter notes (tech-spec §3 table); the brief's language list.
- Project artifacts: none (no project). Linked idea record if any.
- Prior failure evidence: V08 reading (`pipeline/audience/readings/da47ec24630b255686823158/`): off-topic post, mostly Vietnamese and Chinese joke comments.
- Provider: Apify actors named in tech-spec §3; Anthropic API model in `demand_workspace.py` (`MODEL`).
- Verbatim: the brief; every cited comment row.
- Summarizable: tech-spec background.
- Blocking omissions: no sample ID; citations outside the sample; question parts not marked.
- Provenance: sample ID, quote ID, run IDs, model, token counts.

### 5.2 idea_evaluation
- Always: `skills/idea-slate-manager/references/slate-contract.md` (rubric, lifecycle, greenlight requirements).
- Conditional: the linked demand reports; production cost history from `projects/*/takes.csv` when estimating cost.
- Project artifacts: the canonical idea list (D12).
- Prior failure evidence: V08 (a contest idea judged by a jury, not viewers: Grace's question, Nov 30).
- Provider: none.
- Verbatim: evidence IDs and the unmet desire statement.
- Summarizable: demand report prose.
- Blocking omissions: no evidence IDs on a non-speculative idea; manual boost without author or expiry.
- Provenance: `decision_log` entry.

### 5.3 source_canon_brief
- Always: `skills/historical-short-drama-script/references/script-contract.md` §Source brief (lines 18 to 20) and the four layers (lines 9 to 14).
- Conditional: `kb/guzhuang/eras.md` (period rules); `kb/guzhuang/lore/` (myth and history cards) for myth projects; music video: song brief rules (`lolitagc-production-process` line 20).
- Project artifacts: `projects/<id>/source/`.
- Prior failure: none filed that I found.
- Verbatim: quoted source passages and their citations.
- Summarizable: background reading.
- Blocking omissions: a material fact without `fact_type` and `confidence`.
- Provenance: source records with URLs or file paths.

### 5.4 script_development
- Always: script SKILL.md and `script-contract.md`; `kb/story/structure.md` (hook with 落差 or 猎奇, reversal; Showrunner card line 20).
- Conditional: dialogue projects: `kb/craft/dialogue-scenes.md` rules 1, 2, 5, 8, 9 and L075; series: 情节细纲 section of `structure.md`; localization: Copywriter card and `kb/guzhuang/vocab.md`.
- Project artifacts: source brief, `bibles/`, `scenes.yaml` if any.
- Prior failure: L075 (face lines on wides), L082 pattern.
- Verbatim: every line (zh and en).
- Summarizable: structure examples.
- Blocking omissions: G3 rules (contract lines 46 to 59).
- Provenance: `script_spec_version`, bible versions.

### 5.5 storyboard_planning
- Always: storyboard SKILL.md and contract; `kb/craft/seedance-prompting.md` "Group shots into one generation" (line 35) and L076; `kb/craft/composition.md`; `kb/craft/techniques.yaml` plan-gate cards.
- Conditional: fights: `kb/craft/action-principles.md` rules 1, 4, 5 and `fight-rhythm.md`; dialogue: `dialogue-scenes.md` rules 3, 4, 6, 7; Eigen: `kb/craft/camera-moves.md` and `flythrough.md` with the Eigen shot tiers (eigen skill line 39).
- Project artifacts: locked script spec, `scenes.yaml`, blocking maps (`media/qc/blocking/`), previs frames (`structure/previs/`, AGE-381).
- Prior failure: L062 to L064 joins and stills, L078 references, L081 swaps.
- Verbatim: the beat list and dialogue lines.
- Summarizable: technique card prose.
- Blocking omissions: storyboard automatic gates 1 to 9.
- Provenance: script version, previs pick file.

### 5.6 group_prompt (Seedance, non-fight)
- Always (the card's five groups, resolved): `pipeline/team/cards/seedance_engineer.md`; the group row in `projects/<id>/groups.yaml` and its shots in `shots.yaml`; `scenes.yaml` layout; `projects/<id>/bibles/` and `project.yaml` `masters:`; `kb/guzhuang/formulas.md` F11, F14; `projects/<id>/prompts.yaml` style block and `kb/craft/styles/<style>/`; `kb/shenmei/palettes.md` (the project's palette entry only); `kb/craft/seedance-prompting.md` sections "Structure that works", "Group shots", "What it won't do", "Before sending", "Self-check"; `pipeline/rules/models.yaml` model entry; active lessons from `lgc.py status <id>` (phase produce, model).
- Conditional: dialogue: `dialogue-scenes.md` rule 1; `structure/beat-map.md` if present.
- Project artifacts: `takes.csv` failure notes for the group and neighbours.
- Prior failure: L082 (repeated), L078, L080, L081.
- Provider: `models.yaml` seconds limits per model (2.0 up to 15 s, 2.5 up to 30 s per L076).
- Verbatim: bible costume, hair and signature lines; the palette hex; the "Before sending" checklist.
- Summarizable: test logs.
- Blocking omissions: any character in the group without bible lines; beat times not summing to take length; image numbering not matching upload order.
- Provenance: pack hash plus the resolved prompt hash already in `knowledge_gate.prompt_sha256`.

### 5.7 group_prompt_fight
- Everything in 5.6, plus: `kb/craft/action-principles.md` (rules, "How each seat uses this"), `kb/craft/fight-rhythm.md` (phases), `kb/craft/fight-prompts.md` §17 move dictionary (line 352) and the format sections the beat needs, `kb/craft/seedance-prompting.md` "What broke in the last duel" (line 71) and "Faces in fights" (line 67), `projects/<id>/structure/beat-map.md`.
- Prior failure: L071 (no slow-motion words), L073, L077, L079, L080, baojun G02 and G03 failure notes in `takes.csv`.
- Verbatim: move names and tested lengths from §17.
- Blocking omissions: a move without its dictionary entry; a beat without a phase; slow-motion words.

### 5.8 still_review
- Always: `pipeline/team/cards/script_supervisor.md`; `pipeline/team/stills-check-method.md` (exists; not opened by me); `kb/guzhuang/formulas.md` F11, F14; `kb/guzhuang/lessons.md`; L067, L079, L080.
- Conditional: fights: `action-principles.md` rules 1, 4; dialogue: rules 1, 2.
- Project artifacts: the stills, the layout guides, `scenes.yaml`, the bible.
- Verbatim: bible lines for each character in the still.
- Blocking omissions: a verdict without action-before-errors order (L079).

### 5.9 edit_planning
- Always: `pipeline/team/cards/editor.md`; `kb/craft/editing.md` §0, §1, §1b, §2, §3, §4 and "Edit log"; `kb/craft/techniques.yaml` edit-gate cards; L083, L084.
- Conditional: fights: `fight-rhythm.md`, `structure/beat-map.md`, `action-principles.md` 2, 6, 14; 震撼 or 燃 in brief: `editing.md` §7 and `kb/craft/fx/finish_pass.py`; dialogue: rules 2, 5.
- Project artifacts: the new take's frames, `takes.csv` row, song analysis.
- Prior failure: baojun duel v1 and v2 (L083, L084).
- Verbatim: Grace's notes on this take.
- Blocking omissions: plan reuses another film's edit file (L083).
- Provenance: already enforced at render by `knowledge_gate.require_edit` (`knowledge_gate.py` 42 to 46).

### 5.10 edit_review
- Always: `editing.md` §5 export QC; `media/qc/<render>-check.txt` and safe-zone sheet (Editor card line 32); the review pass notes.
- Conditional: fights: hit list; release platform specs (小红书 and Instagram for current projects per `studio-edit-iteration-requirements-2026-11-30.md`, Project doc).
- Blocking omissions: no check file for the newest render.

### 5.11 learning_proposal
- Always: the target file's own format: `pipeline/rules/lessons.yaml` entry fields `id, rule, why, trigger, source, confirmed, evidence, checked` (lines 633 to 656 show the shape); `kb/README.md` (where each kind of rule goes, named by `craft-reference-study` line 25); house rules lines 40 to 44 (logging).
- Conditional: craft references: `craft-reference-study` §3; costume: `kb/guzhuang/lessons.md`.
- Project artifacts: the take, note or review that caused it.
- Verbatim: Grace's words in `why`.
- Blocking omissions: a rule seen once filed as confirmed; no trigger; no source.
- Provenance: the evidence path and date.

Count: 11 packs.

---

## 6. Claude reliability and bypasses

| Failure | Evidence | Where enforcement belongs | Label |
|---|---|---|---|
| Context compaction drops the pack; the chat writes from its summary | L082 `evidence: repeated` (changfengyao S09 v2, then baojun); lolitagc skill line 15 "from the files, not from memory of the chat" | Prompt save and submission: inject or hash the pack, do not accept a self-written `sources_read` | FACT / RECOMMENDATION |
| Earlier reading treated as current | Same as above; long Project chats run for days | Prompt resolution: record the file hash at resolution time; refuse if a source changed after the hash | RECOMMENDATION |
| Skill opened, seat card not | lolitagc skill line 24 names the Seedance card's five sources but a chat can follow the skill's summary instead | Prompt save: the pack (not the chat) carries the card text verbatim | INFERENCE / RECOMMENDATION |
| Remembered summary replaces the source | Three copies of the Seedance pack (card, skill, `knowledge_gate.py`) | Single pack file read by all three; code resolves it | RECOMMENDATION |
| Browser generation bypasses Studio | baojun `takes.csv` five `dreamina-web` rows; no `jobs.jsonl` | Submission: a browser-take import that creates the job row, attaches the prompt file and its gate result, and records credits; Studio's NEXT blocks review of an un-imported take | FACT / RECOMMENDATION |
| Markdown or chat artifacts Studio cannot see | Previs camera plans as Project docs; prompts as `.txt` files; lolitagc skill line 54 | Artifact save: the importer is the only way a chat plan becomes a project file; Project docs are drafts | FACT / RECOMMENDATION |
| Rules that depend on memory | "Grace, Nov 28" rules live in cards and house rules prose, not in `lessons.yaml` triggers | Learning promotion: rules with a trigger go to `lessons.yaml` so `lgc.py status` shows them | INFERENCE |
| Conflicting instructions | Section 4 flags | Learning promotion and a lint that compares cards, skills and house rules | RECOMMENDATION |
| Canonical knowledge written without review | `craft-reference-study` lines 25 to 39; eigen skill line 47 | Learning promotion: kb, cards, lessons and roster changes become proposals Grace approves | FACT / RECOMMENDATION |
| Stills approved outside the check | NEXT owner "ChatGPT" for stills (`lgc.py` 1079, 1096) and "You" for approval (1107) | Reference review: approval requires a KEEP verdict for that still (L067) | FACT / RECOMMENDATION |
| Edit finished outside Studio | eigen skill step 9 (CapCut); `finish_pass.py` run from chats | Release: the release step records the final file and its source (Studio render or external), with the edit plan approval | FACT / RECOMMENDATION |
| Cost estimated in chat | baojun spend logged by hand | Cost estimate: a browser take still gets a cost record at import; budget cap counts it | RECOMMENDATION |

---

## 7. Human and specialist decisions

| # | Question | Why code cannot answer | Owner | Recommended default | Architectural consequence |
|---|---|---|---|---|---|
| D1 | Formal-skill packaging: external with adapters, or copied into Studio? | It is a maintenance and ownership choice | Grace with Lead Engineer (Codex) | External skills, Studio importers, validators vendored with a version pin | Adapters per skill; catalog rows point at skill paths |
| D2 | Primary production unit by format | Depends on model behaviour and taste | Seedance Engineer with Producer | Seedance 2.x: group; Eigen: shot (7 to 15 s tiers); face lines: solo shot | Storyboard importer must propose groups; gate must branch by model |
| D3 | Final prompt author by provider | Authority, not code | Seedance Engineer and Grace | Seedance: Seedance engineer pack via Claude chat or task; ChatGPT stills: Studio card (AGE-380); Eigen: chat following the eigen skill | `write_group_prompt` gets a `runner` and per-model pack |
| D4 | Mandatory versus conditional reviews | Taste and risk tolerance | Producer with Grace | Mandatory: stills check before approval (L067), edit plan before cut (L083), Before-sending list before spend (L082). Conditional: Script supervisor on prompt edits | Which gates block versus warn |
| D5 | Reference-set approval owner | Taste | Production Designer with Grace | Production designer proposes, Grace approves; masters need the Realism check | Approval field and owner in group state |
| D6 | Browser-work import rules | Policy on spend outside Studio | Grace with Producer | Allowed, but every browser take is imported within the session with prompt file, refs, credits and gate result; NEXT blocks clip review until imported | New capability `import_browser_take` |
| D7 | Waiver authority | Policy | Grace | Grace only, recorded in `project.yaml` `gates.<name>: waived` with reason (lolitagc skill line 14) | Waiver field on gate checks |
| D8 | Learning-promotion authority | Policy | Grace | Chats and skills propose; Grace approves each lesson, kb rule, card pointer and roster trigger | Learning becomes an Apply proposal path |
| D9 | Obsolete workflows | Product judgement | Grace with Product Designer | Retire: "pipeline chat only" code rule, eigen skill's extra seats, legacy Audience Check as primary path (already decided Dec 2), Room as a required step | Catalog marks retired procedures |
| D10 | Future of the Room | It is idle; value is a product call | Grace | Keep for discussion; move bounded work to tasks with per-task schemas | Per-task schema in `call_seat` |
| D11 | Aspect and format defaults for imported storyboards | Per project | Script Supervisor with Producer | Take aspect from `project.yaml`, never from the skill's "vertical" | Importer reads project aspect |
| D12 | Canonical idea list: `pipeline/ideas.yaml` or the skill's `data/idea_slate.json` | Ownership | Research/Growth with Product Designer | One file; recommend Studio's `ideas.yaml` extended with the slate's fields | Adapter direction |
| D13 | Home for no-project artifacts (demand studies, slate, source briefs before greenlight) | Product structure | Product Designer | `pipeline/demand_research/` for studies, idea list beside it; project only at greenlight | Storage paths in catalog |
| D14 | Kb read policy for seats (all, per-gate three seats, or per-seat dirs) | Three conflicting rules | Grace with Creative Director | Packs injected per task; Room seats keep read access but packs decide what is required | Remove `kb_dirs` or enforce it |

Count: 14 decisions.

---

## 8. Corrections to the current foundation

| # | Target | Statement | Mark | Correction | Evidence | Label | Consequence |
|---|---|---|---|---|---|---|---|
| C1 | `SYSTEM-MAP.md` lines 9 to 13 | "Claude / ChatGPT / Room task authors or proposes a typed artifact" into Studio | Incomplete | Add the browser path: Claude in Chrome submits on Dreamina web and the take reaches Studio only as a hand-written `takes.csv` row | baojun `takes.csv` last five rows; no `jobs.jsonl` | FACT | Map shows a crossing that the live production does not use |
| C2 | `SYSTEM-MAP.md` lines 36 to 48 "Enforced crossings implemented: Group or shot prompt" | Presented as enforced | Correction required | Enforced only on `lgc.py` group and shot video paths (`lgc.py` 1730, 1901). Not on Dreamina web, not on `prompt_source` saves (baojun `groups.yaml` has `prompt_source` and no `prompt_provenance`) | `knowledge_gate.py` 181 to 185; baojun `groups.yaml` 1 to 29 | FACT | Label it "enforced at Studio submission only" |
| C3 | `SYSTEM-MAP.md` line 44 "prompt_provenance source list" | Implies reading is checked | Correction required | The list is self-reported; the gate checks mentions, not reads | `knowledge_gate.py` 7 to 8, 165 to 171 | FACT | Pack injection or hashing is needed for the guarantee the map implies |
| C4 | `capabilities.yaml` `write_group_prompt` (lines 5 to 13) | `owner: seedance_engineer`, `executor: human_or_agent_task` | Incomplete | Split role from runner: owner is the Seedance engineer card; runners are Claude Project chat (all current prompts), Room task (none yet), ChatGPT. Add `model` branch: the knowledge gate list is Seedance-only | `CLAUDE-REVIEW-RESPONSE.md` 38 to 42; `knowledge_gate.py` 49 to 66; eigen skill 10 to 13 | FACT | Eigen prompts would fail or be falsely attested |
| C5 | `capabilities.yaml` `render_edit` executors (lines 23 to 26) | Three Studio executors | Incomplete | Add external finishing (CapCut, eigen skill step 9) and chat-run `kb/craft/fx/finish_pass.py` (Editor card line 60) as un-gated executors | eigen SKILL.md 46; editor card 60 | FACT | Release must record which executor produced the final file |
| C6 | `SYSTEM-MAP.md` line 67 | "Formal demand, slate, script and storyboard skills are not yet registered" | Incomplete | Also unregistered: four Claude skills that direct production chats and write canonical kb (section 3.5) | SKILL.md files in section 10 | FACT | Catalog misses the procedures chats actually follow |
| C7 | `GAP-CLOSURE-TECH-SPEC.md` line 220 "Reconcile contradictory KB-access instructions across house rules, roster, and seat cards" | Scope | Incomplete | Add Claude skills (backup rule, code ownership rule, extra seats) | section 4 flags | FACT | Reconciliation must include skills |
| C8 | `GAP-CLOSURE-TECH-SPEC.md` lines 285 to 287 Phase 5 learning | "Require human promotion" | Accurate, under-scoped | Today chats promote directly via `craft-reference-study` and eigen skill; Phase 5 must change those skills too, not only Studio | `craft-reference-study` 25 to 39 | FACT | Learning gate needs skill edits (Grace's approval) |
| C9 | `GAP-CLOSURE-TECH-SPEC.md` lines 255 to 258 skill paths | Paths | Accurate | Verified; note the skills reference `data/`, `config/`, `schemas/` outside `.agents/skills/` | SKILL.md files | FACT | Adapter needs the workflow root, not only skill folders |
| C10 | `GAP-CLOSURE-TECH-SPEC.md` line 160 "A specialist is called only when its owned decision is missing, changed, risky, or fails validation" | Model | Accurate | Add: in practice specialists are seat cards read by a chat, not calls; the "call" is opening the card | `usage.jsonl` last calls Nov 30 to Dec 1 | INFERENCE | Validation must check the card's pack, not a seat call log |
| C11 | `GAP-CLOSURE-TECH-SPEC.md` line 267 storyboard importer | Previewed diff | Accurate | Add the unit conflict: skill is one action per clip (SKILL.md line 22), Studio is group-first for Seedance | storyboard SKILL.md 22; L076 | FACT | Importer needs a grouping step |
| C12 | `CLAUDE-REVIEW-RESPONSE.md` lines 108 to 109 and 169 | Skills "not found" | Obsolete | Found and read at the brief's path | section 3 | FACT | Withdraw that blocker |
| C13 | `capabilities.yaml` `write_group_prompt` `approval: cost_window` | Approval | Incomplete | Browser takes have no cost window; approval is Grace's yes in chat, not recorded | baojun `takes.csv` | FACT | Approval evidence must be captured at import |

Count: 13 corrections.

---

## 9. Recommended capability rows (ordered by production risk)

| Proposed ID | Phase | Unit | Owner | Input | Knowledge pack | Output | Approval | Runner | Current path | Main bypass |
|---|---|---|---|---|---|---|---|---|---|---|
| import_browser_take | make | group or shot | Producer | Downloaded clip, prompt file, refs, credits used | group_prompt or group_prompt_fight (hash check) | `jobs.jsonl` row, `takes.csv` row, clip sidecar with prompt and gate result | Grace's spend yes recorded | Claude chat (A3) + Studio importer | Hand-written `takes.csv` row | Not importing at all |
| write_group_prompt (revise) | make | group | Seedance engineer | Group plan, bibles, look, model, prior takes | group_prompt / group_prompt_fight per model | `groups.yaml` prompt with provenance and pack hash | Cost window or import | Claude chat, Room task, ChatGPT | `prompt_source` pointer + manual `.txt` | Self-attested `sources_read` |
| still_review | make | still | Script supervisor | Stills, layout guide, bible | still_review | Verdict file | KEEP required before approval | Studio task (A7) | `stillscheck.py` | Approval in a ChatGPT chat |
| make_stills_chatgpt | make | still batch | Production designer (refs) | Stills job file | Studio card (stillsjob) | Inbox stills | Grace's count confirmation | Codex on ChatGPT plan (AGE-380) or paste route | `stills_codex.py`, `stillsjob.py` | Free-form ChatGPT edits |
| write_edit_plan | finish | take | Editor | New take frames, beat map | edit_planning | `structure/edit-plan.md` | Grace approves plan | Claude chat | Manual, gated at render | Reusing another film's edit (L083) |
| edit_review | finish | cut | Editor | Render, strips, score | edit_review | Review round | Grace keeps or undoes | Studio task (A8) | `edit_review.py` | CapCut finish |
| finish_and_release | release | cut | Editor + Copywriter | Final file | edit_review + caption pack | Release record | Grace | Human | None | External export not recorded |
| promote_learning | learn | rule | Asset librarian (drafts) | Evidence (take, note, reference) | learning_proposal | Proposal for `lessons.yaml`, kb, card pointer | Grace (D8) | Claude chat, Room task | Direct edits by skills | Unreviewed kb and card edits |
| study_craft_reference | learn | reference batch | Grace's chat | Post, recording | learning_proposal + craft-reference-study | Sources, study rows, proposals | Grace for rules | Claude chat in Chrome (A4) | `craft-reference-study` skill | Direct kb writes |
| demand_study | develop | study | Research strategist | Brief | demand_research | Report with sample ID | Grace approves collection | Anthropic API (A10) | Demand Research | Off-topic sample (V08) |
| import_collector_snapshots | develop | post | Research strategist | `post_snapshots/*.json` | demand_research | Demand sample (anonymised) | None (free) | Studio importer | None | Author identity retained |
| update_idea_slate | develop | idea | Creative director | Demand reports | idea_evaluation | Idea record + decision_log | Grace greenlight | Skill script or Studio | Two idea lists | Drift between lists |
| import_script_spec | plan | episode | Showrunner | Locked `script-spec.json` | script_development | Project source, bibles, beat map | Grace (G3) | Studio importer | None | Prose copied between chats |
| import_storyboard | plan | episode | Cinematographer + Script supervisor | Validated `storyboard.json` | storyboard_planning | `shots.yaml`, proposed `groups.yaml` | Grace previews diff | Studio importer | None | One-action rule overriding groups |

Count: 14 rows (one is a revision of an existing row).

---

## 10. Evidence appendix

Opened this session (line references above come from these reads):
- `pipeline/docs/SYSTEM-MAP.md` (1 to 67)
- `pipeline/rules/capabilities.yaml` (1 to 26)
- `pipeline/docs/specs/studio-capability-architecture-2026-12-03/GAP-CLOSURE-TECH-SPEC.md` (1 to 366)
- `pipeline/docs/specs/studio-capability-architecture-2026-12-03/CLAUDE-REVIEW-RESPONSE.md` (1 to 172)
- Skills root `/Users/graceliu/Claude/Projects/Autonomous Blog Content/ai短剧制作工作流/.agents/skills/`: all four `SKILL.md`, `idea-slate-manager/references/slate-contract.md`, `historical-short-drama-script/references/script-contract.md`, `historical-short-drama-storyboard/references/storyboard-contract.md`, three `agents/openai.yaml`, key lines of `idea_slate.py` (15 to 27), `validate_script_spec.py` (6 to 11, 45 to 47), `validate_storyboard.py` (6 to 31)
- `pipeline/team/cards/`: chief_of_staff, producer, creative_director, showrunner, seedance_engineer, editor, script_supervisor, cinematographer, production_designer, copywriter, research_strategist, growth
- `pipeline/team/house-rules.md` (1 to 46); `pipeline/team/settings.yaml` (lines 35, 40 to 52 by search); `pipeline/team/roster.yaml` (lines 10, 68, 83, 98, 113 by search); `pipeline/team/usage.jsonl` (last three rows, line count)
- `pipeline/bin/knowledge_gate.py` (1 to 68, 151 to 186 and call sites); `pipeline/bin/room.py` (1075 to 1140, 1539 to 1552 by search); `pipeline/bin/lgc.py` (next_steps `add(` lines 946 to 1186 by search; 1602, 1677, 1730, 1868, 1901); `pipeline/bin/demand_anthropic.py` and `demand_workspace.py` (by search); `pipeline/bin/edit_review.py`, `stillscheck.py`, `stills_codex.py` (function list by search); `pipeline/bin/roomapply.py` line 21; `pipeline/bin/videogen.py` (264 to 323, 592 to 666, 1118 to 1164 by search)
- `pipeline/rules/lessons.yaml` (633 to 656; id list 537 to 657)
- `kb/craft/seedance-prompting.md`, `editing.md`, `action-principles.md`, `fight-prompts.md`, `dialogue-scenes.md`, `kb/story/structure.md` (section headings only)
- `pipeline/projects/baojun/takes.csv` (header and last five rows), `groups.yaml` (prompt_source lines), `structure/` listing
- Claude skills (synced): `lolitagc-production-process/SKILL.md` (1 to 66), `craft-reference-study/SKILL.md` (1 to 46), `eigen-wordless-film/SKILL.md` (1 to 64)

---

## 11. Unknown or unreadable items

- `FACT` Outside the granted folder, not read: the collector's `schemas/post-snapshot.schema.json`, `scripts/validate_data.py`, `config/pipeline.json`, `data/` (they sit in the workflow tree above `.agents/skills/`).
- Not opened: `pipeline/team/stills-check-method.md`, `kb/README.md`, `pipeline/rules/models.yaml` beyond its top-level keys, `pipeline/team/roster.yaml` beyond searched lines, `guzhuang-aesthetics` SKILL.md in this turn.
- Not checked: whether copies of the previs camera plans exist inside `projects/baojun/structure/previs`; whether git now exists at `~/lolitagc`; whether any Eigen project currently carries `prompt_provenance`.
- `TECH-IMPLEMENTATION.md` and `CLAUDE-REVIEW.md` in the spec folder were not reread for this input.
- No tests were run. Studio was not opened.

---

## 12. Handoff to Codex

### Corrections requested

- target file or capability: `SYSTEM-MAP.md` lines 9 to 13
- current statement: all authors pass through Studio as typed artifacts
- proposed correction: add the Claude-in-Chrome Dreamina web path that reaches Studio only as a manual `takes.csv` row
- evidence: `projects/baojun/takes.csv` last five rows; no `projects/baojun/jobs.jsonl`
- consequence: browser import capability needed

- target file or capability: `SYSTEM-MAP.md` lines 36 to 48
- current statement: group or shot prompt crossing is enforced
- proposed correction: enforced at `lgc.py` submission only (lgc.py 1730, 1901); not at `prompt_source` save or browser submission
- evidence: `knowledge_gate.py` 181 to 185; `projects/baojun/groups.yaml` 1 to 29 (no provenance)
- consequence: add save-time and import-time checks

- target file or capability: `SYSTEM-MAP.md` line 44; `knowledge_gate.validate_prompt`
- current statement: provenance source list
- proposed correction: label as self-attestation; recommend injected or hashed packs
- evidence: `knowledge_gate.py` 7 to 8, 165 to 171
- consequence: L082 remains possible while the gate is green

- target file or capability: `capabilities.yaml` `write_group_prompt`
- current statement: owner seedance_engineer, executor human_or_agent_task, gate seedance_prompt_sources
- proposed correction: add `runner` (claude_chat, room_task, chatgpt), per-model pack (Seedance versus Eigen), approval evidence for browser takes
- evidence: `knowledge_gate.py` 49 to 66; eigen skill 10 to 13; baojun `takes.csv`
- consequence: gate branches by model

- target file or capability: `capabilities.yaml` `render_edit`
- current statement: three Studio executors
- proposed correction: list CapCut finishing and chat-run `finish_pass.py` as un-gated executors
- evidence: eigen SKILL.md 46; editor card 60
- consequence: release must record executor

- target file or capability: `SYSTEM-MAP.md` line 67; `GAP-CLOSURE-TECH-SPEC.md` line 220
- current statement: formal skills unregistered; reconcile house rules, roster and cards
- proposed correction: include the four Claude skills and their conflicts (backups, code ownership, extra seats, direct kb writes)
- evidence: section 3.5 and section 4 flags
- consequence: catalog and reconciliation scope grow by four procedures

- target file or capability: `CLAUDE-REVIEW-RESPONSE.md` 108 to 109, 169
- current statement: preproduction skills not found
- proposed correction: obsolete; skills read at the brief's path
- evidence: section 3
- consequence: Phase 4 unblocked on locations

### Capability rows proposed

- ID: import_browser_take
- phase/unit: make / group or shot
- owner: Producer
- input/output: clip, prompt file, refs, credits / job row, take row, sidecar with gate result
- required knowledge: group_prompt or group_prompt_fight (hash check)
- approval: Grace's spend yes, recorded
- current implementation or skill: manual `takes.csv`
- bypass: not importing

- ID: write_group_prompt (revision)
- phase/unit: make / group
- owner: Seedance engineer
- input/output: group plan, bibles, look, model, prior takes / `groups.yaml` prompt with provenance and pack hash
- required knowledge: group_prompt; group_prompt_fight for fight projects; Eigen pack for Eigen
- approval: cost window or import
- current implementation or skill: `prompt_source` pointers and `.txt` files; `knowledge_gate.require_prompt` at `lgc.py` submission
- bypass: self-attested sources; browser submission

- ID: still_review
- phase/unit: make / still
- owner: Script supervisor
- input/output: stills, layout guides, bibles / verdict file
- required knowledge: still_review
- approval: KEEP required before approval
- current implementation or skill: `stillscheck.py`
- bypass: approval in a ChatGPT chat

- ID: make_stills_chatgpt
- phase/unit: make / still batch
- owner: Production designer
- input/output: stills job / inbox stills
- required knowledge: Studio card
- approval: Grace confirms count
- current implementation or skill: `stills_codex.py`, `stillsjob.py`
- bypass: free-form ChatGPT edits

- ID: write_edit_plan
- phase/unit: finish / take
- owner: Editor
- input/output: take frames, beat map / `structure/edit-plan.md`
- required knowledge: edit_planning
- approval: Grace approves plan
- current implementation or skill: Claude chat; gated at render
- bypass: reuse of another film's edit (L083)

- ID: edit_review
- phase/unit: finish / cut
- owner: Editor
- input/output: render, strips / review round
- required knowledge: edit_review
- approval: Grace keeps or undoes
- current implementation or skill: `edit_review.py`
- bypass: CapCut finishing

- ID: finish_and_release
- phase/unit: release / cut
- owner: Editor with Copywriter
- input/output: final file / release record
- required knowledge: edit_review, captions
- approval: Grace
- current implementation or skill: none
- bypass: external export unrecorded

- ID: promote_learning
- phase/unit: learn / rule
- owner: Asset librarian drafts
- input/output: evidence / proposal for lessons, kb, card pointer, roster trigger
- required knowledge: learning_proposal
- approval: Grace (D8)
- current implementation or skill: direct writes by `craft-reference-study` and eigen skill
- bypass: unreviewed canonical edits

- ID: study_craft_reference
- phase/unit: learn / reference batch
- owner: Grace's chat
- input/output: post / sources, study rows, proposals
- required knowledge: learning_proposal, craft-reference-study
- approval: Grace for rules
- current implementation or skill: `craft-reference-study`
- bypass: direct kb writes

- ID: demand_study
- phase/unit: develop / study
- owner: Research strategist
- input/output: brief / report with sample ID
- required knowledge: demand_research
- approval: Grace approves collection
- current implementation or skill: Demand Research (Anthropic API)
- bypass: off-topic sample

- ID: import_collector_snapshots
- phase/unit: develop / post
- owner: Research strategist
- input/output: `post_snapshots/*.json` / anonymised sample
- required knowledge: demand_research
- approval: none (free)
- current implementation or skill: none
- bypass: author identity retained

- ID: update_idea_slate
- phase/unit: develop / idea
- owner: Creative director
- input/output: demand reports / idea record and decision log
- required knowledge: idea_evaluation
- approval: Grace greenlight
- current implementation or skill: `idea_slate.py` and `pipeline/ideas.yaml`
- bypass: two lists drift

- ID: import_script_spec
- phase/unit: plan / episode
- owner: Showrunner
- input/output: locked `script-spec.json` / source brief, bibles, beat map
- required knowledge: script_development
- approval: Grace (G3)
- current implementation or skill: none
- bypass: prose copied between chats

- ID: import_storyboard
- phase/unit: plan / episode
- owner: Cinematographer with Script supervisor
- input/output: validated `storyboard.json` / `shots.yaml`, proposed `groups.yaml`
- required knowledge: storyboard_planning
- approval: Grace previews diff
- current implementation or skill: none
- bypass: one-action-per-clip rule overriding groups

### Decisions required

- question: formal-skill packaging (D1) / owner: Grace with Codex / recommended default: external plus importers, validators vendored with version pin / affected capabilities: import_collector_snapshots, update_idea_slate, import_script_spec, import_storyboard
- question: primary unit by format (D2) / owner: Seedance engineer with Producer / default: Seedance group, Eigen shot, face line solo / affected: write_group_prompt, import_storyboard
- question: final prompt author by provider (D3) / owner: Seedance engineer and Grace / default: per section 7 / affected: write_group_prompt, make_stills_chatgpt
- question: mandatory versus conditional reviews (D4) / owner: Producer with Grace / default: stills check, edit plan, Before-sending mandatory / affected: still_review, write_edit_plan, write_group_prompt
- question: reference-set approval (D5) / owner: Production designer with Grace / default: designer proposes, Grace approves, Realism check / affected: write_group_prompt, import_browser_take
- question: browser-work import rules (D6) / owner: Grace with Producer / default: allowed, imported same session, NEXT blocks review until imported / affected: import_browser_take
- question: waiver authority (D7) / owner: Grace / default: Grace only, in `project.yaml` / affected: all gated rows
- question: learning-promotion authority (D8) / owner: Grace / default: propose then approve / affected: promote_learning, study_craft_reference
- question: obsolete workflows (D9) / owner: Grace with Product designer / default: retire listed items / affected: catalog procedures
- question: future of the Room (D10) / owner: Grace / default: discussion only, tasks for work / affected: all Room-runner rows
- question: aspect defaults for imports (D11) / owner: Script supervisor with Producer / default: from `project.yaml` / affected: import_storyboard
- question: canonical idea list (D12) / owner: Research/Growth with Product designer / default: `pipeline/ideas.yaml` extended / affected: update_idea_slate, demand_study
- question: home for no-project artifacts (D13) / owner: Product designer / default: `pipeline/demand_research/` and idea list beside it / affected: demand_study, update_idea_slate
- question: kb read policy for seats (D14) / owner: Grace with Creative director / default: packs injected per task / affected: all seat-task rows

### Highest-risk bypasses

1. Dreamina web submission from a Claude chat: spend with no cost window, no knowledge gate and no job record (baojun G01 to G03 and two tests, Dec 3 to 4).
2. Self-attested `sources_read`: the prompt gate passes on a list the author writes, so a compacted chat can pass it from memory (L082, `knowledge_gate.py` 165 to 171).
3. Canonical knowledge written directly by chats and skills: kb, seat cards, `lessons.yaml`, roster triggers, with no approval (`craft-reference-study` 25 to 39; eigen skill 47).
4. Plans and prompts kept in Claude Project docs and loose `structure/*.txt` files that Studio cannot validate (previs camera docs; seven prompt files in `projects/baojun/structure/`).
5. Stills and final edits approved or finished outside Studio's checks (ChatGPT chat approvals versus L067; CapCut finishing; chat-run `finish_pass.py`).
