# Studio capability architecture: Claude's review

Date: 2026-12-03 (evening, New York)
Reviews: `CLAUDE-REVIEW.md` and `TECH-IMPLEMENTATION.md` in this folder
Checked against: the code in `~/lolitagc/pipeline/bin`, `rules/`, `team/`, `kb/`, the specs in `docs/specs/`, `CHANGELOG.md`, the live projects, and the Linear project "Studio (lolitagc)". Nothing was changed in code, project files or Linear.

## Verdict

Approve the direction, not the plan as written. A thin layer over the existing kernel is right, and so is leaving navigation for last. But the plan is aimed at the wrong target in four places, and its first milestone is already done. The slice worth building now is about a third of what is proposed.

1. Milestone 0 is already shipped and tested.
2. The prompt spec is designed around the shot. Production has moved to the group.
3. The layer governs Room seats. Prompts are written in Claude chats and ChatGPT, and the Room has been idle since Nov 28.
4. Most of the proposed registry, spec and recipe store already exists under other names. Adding them as new files creates the second framework the brief says to avoid.

## What the plan gets wrong, with evidence

### 1. The wrong-project spend fix is done

- `CHANGELOG.md`, 2026-12-02 19:44 (ChatGPT): "Require an explicit project to authorize spend".
- `bin/ui.py` around line 3933 refuses `/api/estimate` and `/api/spend` without `?project=`. `spend_now()` (line 3217) rejects a token whose project does not match.
- `tests/test_backlog_integrity.py` lines 122 to 132 cover it.
- `docs/specs/bible-wiring-2026-11-30/README.md` marks it done, and describes a first bible implementation that also exists: `bin/character_bibles.py`, the identity lines in `lgc.video_prompt()` (lines 1767 to 1779), and `/api/bible/review`.

AGE-370 still says "Spec written, not started". The ticket is stale, not the code.

What is left of the same bug, in a smaller size: `_select_project()` returns True when a request has no project, and the handler then uses the server's startup project (`H.pid`). `/api/stillscheck` and `/api/autofix_continue` run that way, and auto-fix can spend up to $1.00 on Atlas per run (`team/settings.yaml`, `autofix.max_usd`). Every other write route has the same fallback. The real Milestone 0 is about ten lines: require `project` on every POST.

### 2. The unit of a prompt is the group, not the shot

- Lesson L076 (confirmed, checked Dec 2): on Seedance the unit of generation is a group of 2 to 5 shots, 10 to 15 s, written as timed beats.
- 暴君 (`projects/baojun`), the live production: `shots.yaml` is `shots: []`, there is no `jobs.jsonl`, and the prompts are three hand-written Chinese group prompts in `structure/group-prompts-seedance.md`.
- `video_prompt_spec` is keyed by `shot_id`, and Milestone 2 wraps `lgc.video_prompt()`, the per-shot path.
- The group path is a separate assembler, `group_info()` (lgc.py 1565 to 1632). It uses each shot's `base` and mood line and never adds the bible lines. So bible wiring covers the path production is leaving.

### 3. Authorship does not happen in Studio seats

- `team/usage.jsonl`: 194 seat calls in total. 190 of them on Nov 26 to 28. Four since.
- Grace's last message in any project Room is Nov 28 (35 messages in total across four rooms).
- `lgc.next_steps()` names "Claude" (a chat) as the owner of most writing steps and "ChatGPT" for stills.
- Every 暴君 prompt change in the Dec 3 changelog was made by a Claude chat.
- The failure L082 records (a prompt written from two kb files, no costume lines, slow motion asked of the model) happened in a production chat.

A registry that only Studio's Python enforces would not have been in the loop for any prompt written this week. Rules have to hold at the points every author passes: saving a prompt into `shots.yaml` or `groups.yaml`, and the cost window before a spend. And the list of what to read has to be a plain file that a Studio task, a Claude chat and ChatGPT all open.

### 4. The registry already exists in code

- `lgc.next_steps()` has 32 `add(who, kind, ids, text, gate)` entries: owner, step id, gate, artifact, and prerequisites worked out from files.
- `rules/lessons.yaml`: 78 lessons with triggers (phase 25, model 26, module 17, tier 5, always 3, field_empty 3, risk_tag 2), evaluated by `active_lessons()`. `project.modules` already routes `fight`, `dialogue`, `character_continuity`.
- Three seat tasks already follow "inject the knowledge, call the seat, validate the reply, Studio writes the file": the stills check (`stillscheck.py`), the edit gate review (`edit_review.py` 100 to 170, which injects `fight-rhythm.md`), and the audience reading (`audience_jobs.py`).
- `roomapply.py` already has typed proposals with apply, undo, backup and a change log.

New ids such as `design_video_prompt` beside the existing kind `video_prompts` would be a second map.

### 5. Most of `video_prompt_spec` is already in the shot ledger

`templates/shots.yaml` has framing, composition, camera, subject_action, emotion, set, sfx, blocking, refs, locks, risk_tags, intent, and already `intent_by` and `model_by` for who decided. Real productions fill them: 长风谣 12 of 12 shots, 九尾狐4 11 of 11.

The gap is different. `motion_prompt` is separate prose that restates those fields, and nothing checks that the two agree. A deterministic compiler cannot write what Seedance responds to (identity lock, one look paragraph, timed beats, the action chain). A model writes that. So "byte-equivalent" only holds for the trivial wrapper, and a spec that compiles to prose would produce worse prompts than the ones in 暴君 today.

One number worth knowing: `intent`, the one field that is Grace's own, is filled on 10 of 684 shots.

### 6. The permission design does not match how seats run

Seats are `claude -p` on Grace's plan with Read, Grep and Glob only (`room.py` `seat_args()`). Folders are granted whole with `--add-dir`. `read_dirs` in `team/settings.yaml` includes all of `kb`, so the roster's per-seat `kb_dirs` has no effect. The CLI cannot hold a per-file read allowlist cheaply, and its JSON result does not list which files were opened.

The codebase already has the better pattern (`docs/DECISIONS.md`, stills check): the seat's reply is the file, Studio validates and saves it, and no write permission is ever given. Keep that. Put the required knowledge text into the prompt itself, so "was it read" is true by construction and the record is exact.

Two small real gaps:
- `call_seat()` gives tasks the Room's two-sentence schema (`schema_for()`, reply capped near 475 characters). Artifacts are squeezed into `proposals[].args`. Let a task pass its own schema.
- Tasks inherit the Room's 180 s timeout and 8 turns.

On web research: WebSearch and WebFetch can be switched on per task, but TikTok, 小红书 and 抖音 sit behind logins, so a seat gets nothing from Grace's main sources. Those already go through Apify (Demand Research) or her Chrome in a Claude chat. Scope `web_research` to the open web and say so on screen.

### 7. Three runners, three ways to pay

Claude CLI on Grace's plan (Room, stills check, audience reading), Codex on her ChatGPT plan (`stills_codex.py`), and an Anthropic API key billed per token (`demand_anthropic.py`, Demand Research). A capability entry needs a `runner`, and "cost" means something different for each.

### 8. `kb/craft/effects/` would be the fourth home for effects

Effects already live in `kb/craft/techniques.yaml` (93 cards with feeling, phases, risk, tested, where), `kb/craft/editing.md` section 7, `kb/craft/ffmpeg-effects.md` and `kb/craft/fx/`, with the 震撼 bundle logic in `bin/edit_plan.py`. The 震撼 spec's rule, in Grace's words: the feeling is the trigger, the cards are the vocabulary, no new UI.

A recipe is a named bundle of deck cards with settings. Add a `bundles:` section with a `version` to `techniques.yaml` and have `edit_plan.py` read it. Finished films are already reproducible: `edit.yaml` stores the resolved keys and `render` rebuilds it exactly, and each clip's sidecar stores the prompt that was sent. Pinning then means writing the bundle id and version on the plan card.

### 9. There is no version control

`~/lolitagc` is not a git repository (`pipeline/.gitignore` exists, `.git` does not). History is `CHANGELOG.md` (246 entries, 53 in December, 36 of those from ChatGPT), `docs/HISTORY.md`, about 240 backup folders in `_to_delete/`, and `.bak` files in `bin/`. Three writers change code and project files in parallel.

The plan asks for content digests of every input, pinned recipe versions, byte-equivalent golden tests, and finished work that never changes when the kb does. One commit id gives all four. Start the repository first and store the commit id in each record. Not checked: whether git is installed on the Mac.

### 10. Per-project run folders do not fit preproduction

`projects/<id>/capability-runs/` has nowhere to put work that has no project yet: Demand Research (`pipeline/demand_research/`), `ideas.yaml`, audience readings.

## Answers to the five review questions

**1. Can a registry be the orchestration source of truth without replacing `lgc.py`?**
Only if `next_steps()` reads it. Key the registry by the 32 existing `kind` values and store only what the code lacks: the knowledge to read, the checks, the output file, the runner. Put it in `rules/capabilities.yaml`, beside `lessons.yaml` and `models.yaml`, where seats and chats can already read it. Keep executors in code. No string-to-function resolver, no JSON Schema folder.

**2. What conflicts with it?**
- The Seedance engineer card's "read these five sources" list is a knowledge pack written as prose.
- Three different answers to who reads the kb: that card ("every seat can read all of kb"), `house-rules.md` line 46 (only three seats read it in production rooms), and the roster's `kb_dirs` (no effect).
- Lesson triggers already route by phase, module and model. Reuse that vocabulary for packs.
- Two prompt assemblers (`video_prompt`, `group_info`) plus `_scene_prompt` and `videogen.dreamina_prompt`.
- `roomapply.EDIT_FIELDS` is the current typed-patch surface.
- The changelog rule "pipeline code is changed in the pipeline chat" no longer describes who writes the code.

**3. What must exist before preproduction skills can write Studio artifacts?**
- The skills themselves. I could not find the demand, slate, script or storyboard skills anywhere in `~/lolitagc` (the only `SKILL.md` is `tools/ffmpeg-skill`). The brief gives no paths. No contract can be written until their locations and output formats are known.
- A home for artifacts that have no project.
- A validator on the import routes that already exist (`/api/shotlist`, `/api/script`, `new_project`).
- Version control, so an import can be undone.
- A per-task schema in `call_seat()`.
- A runner and billing choice for each skill.

**4. Is the prompt spec granular enough without a committee per shot?**
It is too granular in the wrong place. Ownership belongs on the shot row's existing fields, decided once per scene or group at plan time. One author (the Seedance engineer card) writes one prompt per group from those fields. Then a deterministic check runs. No extra seat calls by default. A seat is called only when the check fails in its field. The plan's inherited, required, reviewer model is right and should stay.

**5. Linear:** see the table below.

## The five first-review decisions

1. **Helpers.** Read with `lgc.yload` (cached by mtime). Write with `studio_files.atomic_write` and `take_lock`. Append with `room._append_jsonl`. There are already six separate copies of an atomic write in `bin/`. Do not add a seventh.
2. **Safest prompt path.** Do not refactor inside `video_prompt()`. Observe at `videogen.submit()`, where the shot and group paths meet. For Dreamina, `dreamina_plan()` builds the payload offline (`lgc.py video <id> <shot> --dry-run --payload`). Golden-test against the frozen copies in `tests/fixtures/projects-2026-11-29`. Do the group path first.
3. **Run records.** A shared append-only log plus pointers. For generation, `jobs.jsonl` rows and clip sidecars already hold the prompt, the images sent with labels, model, seed, cost and request. Add three fields: where the prompt came from, the check results, the commit id. For seat tasks, extend `team/usage.jsonl` rows with the capability id, inputs and output path.
4. **Most stable effect.** The 震撼 edit bundle. It is ffmpeg only, has `tests/test_zhenhan.py`, and old edits render the same. The pilot is moving the bundle's definition into `techniques.yaml` with no change in output. A generation effect is the wrong pilot: it is not deterministic and costs credits to test.
5. **Spend patch.** Shipped. Remaining: require `project` on every POST.

## Smallest coherent first build

0. `git init` at `~/lolitagc` (media and `_to_delete` ignored). Require `project` on every POST. Bring Linear in line with the code.
1. `rules/capabilities.yaml` with four entries: the three seat tasks that already exist, plus `video_prompts`. One helper, with a per-task schema, replaces the three hand-written copies. Behaviour stays the same and the existing tests guard it.
2. A prompt check at the two save points and in the cost window, for shots and groups: bible costume lines present word for word, no slow-motion words on fight projects (L071), no music, beat times add up to the take length, image numbers match the upload order, sources named. Bring bible lines to the group path. The Make clip window becomes the "Why this?" view.
3. `write_group_prompt` as the first new capability: the Seedance engineer as a seat task, the card's five sources injected, the result landing as an Apply card on `groups.yaml`. The same pack file is named in the production skill, so chats read the same list.
4. Move the 震撼 bundle into `techniques.yaml`.
5. Preproduction, once the skill paths are known.
6. Navigation last.

Leave out for now: the JSON Schema files, the permission planner, per-run draft folders, the digest store, `kb/craft/effects/`, and the six-domain service inventory.

**Success test:** the next 暴君 group take goes out through Studio with the check green, and its job row says which files the prompt was written from. Today none of 暴君's prompt work is in Studio state.

## Is this the right thing to build now?

Steps 0 to 2 are days of work and remove a failure that has already cost credits. Everything after that is platform building for an app with one user, in a week with a festival deadline on Dec 5 and the 武当 entry due Dec 10, and after Grace said on Nov 30 that she wants her effort moved to choosing subjects and reading the market. Her standing rules are no bloat and production never slows for Studio. Build 3 to 6 when a production hits the need, not on a roadmap.

## Linear

| Ticket | ChatGPT's call | My call | Why |
|---|---|---|---|
| AGE-370 Bible wiring + spend fix | Split now, spend bug urgent | Do not split. Update it | Spend fix and its test shipped Dec 2. A first bible build exists. Rescope to: bible lines in group prompts, backfill (only 长风谣 has `bibles/characters.yaml`, all entries unapproved and insertion off), and `project` on every POST |
| AGE-369 震撼 recipe | Revise as the recipe pilot | Agree, narrower | Description says "not started" but the spec says built except matching the hand finish. Pilot is moving the bundle into `techniques.yaml`. Close after the acceptance test |
| AGE-371 Fight wiring | Revise, depend on the new foundations | Disagree | Mostly built. Finish it against the Dec 3 test (map read but not applied, "too slow" read as calm, dissolves on a fight). No new dependency |
| AGE-382, 385, 386 Demand Research | Keep | Agree | Note on AGE-382 that analysis bills an API key |
| AGE-387 Migration and navigation | Revise after the five-phase decision | Disagree | Finish as written. Renaming a destination later is cheap. Do not hold a near-done migration for the last milestone |
| AGE-380 Stills through Codex | Keep, generalize the runner | Keep as is | Add a `runner` value in the registry. No refactor of `stills_codex.py` |
| AGE-381 Previs | Keep, lower | Agree | First slice should import what the chat already makes (`projects/baojun/structure/previs`: frames, `picks.json`) |
| AGE-367 Review loop | Keep | Agree | Still waits on Grace's walkthrough |
| AGE-377 Walk two prototypes | Narrow to auto-edit | Agree | AGE-368 is canceled and AGE-383 is done |
| AGE-378 SIG-002 link | Conditional | Keep, retitle | A hand-coded benchmark is the only independent check on Demand Research's analysis. Close only if the link is lost |
| AGE-379 Tidy | Keep | Half done | S04, S07 and S02 in 九尾狐4 were marked failed on Nov 30. Only `_review-scratch/` (1.1 GB) is left |
| AGE-368, completed tickets | Leave | Agree | |

New tickets worth opening: start the git repository; `project` on every POST; the prompt check for shots and groups (with bible lines in groups); `rules/capabilities.yaml` with the shared seat-task helper.

## Not verified

- No tests were run and Studio was not opened in a browser.
- The four preproduction skills were not found, so nothing about them is checked.
- Linear comments were not read, only titles, statuses and descriptions.
- `team/usage.jsonl` counts Room and task calls. The stills check does not log there.
- Whether git is installed on the Mac.
