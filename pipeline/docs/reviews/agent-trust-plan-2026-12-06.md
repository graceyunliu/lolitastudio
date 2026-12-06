# Agent-trust adoption plan

Date: 2026-12-06  
Owner: Lead engineer  
Linear: AGE-388  
Inputs: `agent-trust-handoff-2026-12-06.md`, `kb-taste-2026-12-06/spec.md`, and a read-only check of the live tree on Dec 6.

## Decision in one minute

Make `/Users/graceliu/lolitagc/` one git repository, give it one trustworthy check command, and then turn repeated mechanical corrections into checks. Treat code, seat cards, rules, and the knowledge base as one versioned production system because a Studio capability usually changes several of them together.

Do not begin by refactoring the largest files or labeling all 81 lessons. First make every subsequent change reviewable and reversible. Then establish the test and policy harness. Only after those foundations exist should Studio add searchable taste retrieval or split `ui.py`.

No implementation is authorized by this plan. Grace approves one slice at a time.

## What the live check found

### Handoff findings

| Finding | Verdict | Live evidence and consequence |
|---|---|---|
| No version control | Confirmed | No `.git` exists in `lolitagc/` or `pipeline/`. Pipeline and KB both use `_to_delete`, backup files and hand-written logs. |
| No single test command or lint/type configuration | Confirmed | There are 40 top-level `tests/test_*.py` files but no repository test runner, `pyproject.toml`, ruff or mypy configuration. Tests mix script-style checks and `unittest`, so bare `pytest` is not yet a reliable contract. |
| Safe writes are optional | Confirmed, count needs a defined scanner | Direct write-mode `open()` calls remain across the codebase, including `ui.py`, `room.py`, `lgc.py`, `capability_tasks.py` and generation/edit modules. Some are legitimate binary output, locks or temporary files; the first policy must classify them rather than blindly banning every call. |
| Secrets are read in many places | Confirmed | Thirteen Python files in `bin/` match environment or `.env` access. One module does not yet own configuration and secrets. |
| Backup and alternate files remain in live folders | Confirmed | Six `.bak*` files remain under `bin/`, plus `tests/test_edit_engine.py.new`. These are searchable as if they were live examples. |
| Large, coupled files | Confirmed | `ui.py` is 4,242 lines, `ui.html` 3,732, `room.py` 2,990 and `lgc.py` 2,200. `ui.py` still owns routing, task orchestration, file delivery and project mutation. |
| Lessons are mostly prose | Confirmed | `lessons.yaml` has 81 lesson rows. Only L011 and L021 are cited by executable Python, though more behavior may be enforced without the IDs. |
| Five UI suites | Partly stale | Four suites visibly contain Playwright browser sections: `test_ui_tabs.py`, `test_shelves.py`, `test_slice1.py` and `test_drawer_steps.py`. They fail if Playwright/Chromium is missing unless `LGC_SKIP_BROWSER=1` is explicitly set. They are not gathered by one normal command today. |

### KB/taste findings that changed before this plan

| Spec finding | Current state |
|---|---|
| Story concepts do not have a home | Already fixed by AGE-390 work. `kb/story/concepts/` now contains a README and ten concept cards. |
| 穷奇 is stranded in guzhuang lore | Already fixed. The canonical card moved to `kb/story/concepts/qiongqi.md`; the old path is a pointer. |
| The Showrunner cannot see concepts | Partly fixed. Its card now tells it to read `kb/story/concepts/`. |
| The Showrunner can retrieve relevant knowledge for a task | Not fixed. `source_development` still resolves the same fixed files for every project: the Showrunner card and `kb/story/structure.md`. No tag search adds relevant concept, look or craft cards. |
| Source development proposes directions with citations | Not fixed. `develop_source` still returns one `source_brief` with constraints and questions. It has no alternatives, used-item citations or invented-item record. |
| Knowledge use can be measured | Foundation exists, outcome does not. Every task stores a resolved pack with file hashes, and some artifacts retain that pack. This proves what Studio supplied, not which items the seat actually used. |
| Learning has promotion and demotion | Promotion is built and approval-gated. Demotion, core budgets and usage health reporting do not exist. |
| Code assumes `kb/story/` contains exactly two files | No. The live references point to named files or the concepts directory. No code found that depends on an exact two-file directory shape. |

## Architecture decisions

### 1. One repository at `lolitagc/`

Use one repository, not `pipeline/` plus a separate `kb/` repository.

Why:

- A production capability often changes `pipeline/bin`, `pipeline/rules`, `pipeline/team` and `kb` together.
- A knowledge-pack path and the file it names must change in one commit.
- Lesson lifecycle metadata and the KB rule it promotes or demotes should be reviewable together.
- Two repositories would create partial commits and ambiguous rollback order for a one-person local application.

Track:

- pipeline source, tests, rules, team cards, docs and small fixtures;
- KB canonical text, indexes and schemas;
- project configuration and small human-authored planning artifacts, after a deliberate inventory.

Ignore from the first commit:

- `.env`, credentials, tokens and local settings containing secrets;
- media, renders, generated thumbnails, caches, locks and provider downloads;
- Python/Node build products;
- `_to_delete/`, `.bak*`, `.new` and `.orig` during migration;
- generated task transcripts and model payloads unless a small fixture is explicitly promoted into tests.

Before the first commit, produce an ignore audit showing representative included and excluded files. Do not run `git add .` until that audit passes. Git does not replace project-level receipts or production provenance; it replaces backup copies and supplies code/KB diffs and reverts.

### 2. One check command with named lanes

The public contract should be one command, proposed as:

```text
pipeline/bin/check [fast|full|ui]
```

The exact implementation can be Python so it works on the current machine without adding a task-runner dependency.

- `fast`: static repository policy plus non-browser deterministic suites. This is the default inner loop.
- `full`: every deterministic suite, including slower media fixtures.
- `ui`: the Playwright suites, with an explicit dependency diagnosis. It may be intentionally skipped only by naming the skip; a missing browser must never look like a pass.

The runner should discover the expected test manifest, execute each suite in an isolated process, print one summary and return nonzero if any required suite was omitted or failed. Add ruff only after a baseline run identifies a small, non-disruptive initial ruleset. Do not combine a codewide style rewrite with this slice.

### 3. Mechanical policy has one executable home

Create a small repository-policy checker instead of scattering grep assertions through unrelated tests. Its diagnostics must say what failed, why it matters and the allowed replacement.

Initial policies:

1. No alternate source files (`.bak*`, `.new`, `.orig`) under live code/test folders.
2. Every required path in `knowledge-packs.yaml` exists; every capability names a valid pack.
3. Canonical concept cards have the agreed metadata shape and unique IDs.
4. Core packs stay within an explicit per-pack size budget.
5. Direct secrets access is limited to the configuration boundary.
6. Direct durable writes are limited to approved write adapters; temporary, binary and lock writes use narrow named helpers or explicit policy exemptions.

Policies 5 and 6 should begin in report-only mode. Promote them to failing checks only after the legitimate cases have wrappers or recorded exemptions. A blanket grep ban would break valid generation and locking work and teach agents to hide the call instead of use the right abstraction.

### 4. Lessons and KB use one lifecycle model

Do not add only `enforced_by`. The record needs to answer both whether a rule is mechanical and how broadly it should influence work.

Proposed common metadata:

```yaml
status: candidate | library | core | retired
enforced_by:
  kind: check | judgment
  ref: repository_policy.knowledge_paths   # required when kind is check
owners: [script_supervisor]
evidence:
  projects: [changfengyao]
  approved_uses: 2
  rejected_uses: 0
reviewed_at: 2026-12-06
```

- `candidate`: observed, not yet reusable.
- `library`: searchable supporting knowledge, loaded only when relevant.
- `core`: small, always supplied to the owning seat or task.
- `retired`: kept for provenance, not retrieved.
- `check`: Studio can determine compliance mechanically and `ref` names the executable rule.
- `judgment`: a person or creative seat must interpret it.

Promotion and demotion are explicit approved transitions with evidence. “Corrected twice” creates a promotion proposal, not an automatic canonical change. A judgment rule can be core; a checked rule usually should not spend prompt budget repeating itself once the gate fully enforces it.

Do not manually relabel all 81 lessons in one pass. Start with a representative ten: repeated mechanical failures, standing rules and clearly creative judgments. Use that batch to validate the schema and review UX, then migrate the remainder in small groups.

### 5. Retrieval stays simple

For AGE-389, use validated metadata plus a deterministic local index, following `tools/techniques.py`. Do not introduce embeddings or a database yet.

Each library card gets a small shared metadata block such as `id`, `feeling`, `use`, `origin`, `medium` and `links`. A generated index maps normalized tags to paths. The task resolver takes project/story terms, modules and format, returns a bounded ranked set, and records both candidates and selected files in the task.

Artifact provenance should be structured alongside the artifact, not parsed from prose:

```yaml
provenance:
  supplied:
    - kb/story/concepts/oath.md
  used:
    - path: kb/story/concepts/oath.md
      contribution: broken vow as story engine
  invented:
    - the reunion occurs at an overseas exhibition
```

That structure supports the later monthly health report without interpreting creative prose.

### 6. Split `ui.py` only behind a route boundary

Do not split by line count. First give routes a registry and dependency boundary, then move one cohesive family at a time without changing URLs or response shapes.

Recommended first extraction, after the policy harness:

- `studio_http/preproduction.py`: task assignment, artifact review and direction selection routes;
- `studio_http/learning.py`: learning proposal, promotion preview and apply routes;
- shared request parsing and response helpers remain in a minimal server module;
- file writes continue through domain services, not route modules.

AGE-389’s “pick a direction” view belongs in the preproduction module from its first implementation. This prevents a new feature from deepening the existing route monolith.

## Ranked approval slices

### Slice 1: Versioned ground truth

Change:

- inventory secrets, large/generated artifacts and project-state classes;
- add root `.gitignore` and a tracked-path audit;
- initialize one repository at `lolitagc/` and create the baseline commit;
- document diff and revert for Grace;
- stop creating new source backups after the baseline, while retaining `_to_delete` until a later archive decision.

Problem removed: changes by Claude, Codex and Studio cannot currently be reviewed or safely reversed as one unit.

Effort: half a day, mostly inventory and validation.

Proof:

- `git status` is clean after baseline;
- a dry-run secret scan finds no tracked credentials;
- KB and pipeline changes appear in one diff;
- a throwaway file change can be reverted without touching production media.

### Slice 2: One trustworthy check command

Change:

- add the `fast`, `full` and `ui` lanes;
- register all 40 current suites and report omissions;
- establish explicit browser dependency/skip behavior;
- add a minimal ruff baseline only if it can land without a broad rewrite.

Problem removed: agents cannot prove the repository is healthy with one repeatable command.

Effort: one day.

Proof:

- the runner reports every registered suite as pass, fail or explicit skip;
- deleting a suite from the manifest or adding an unregistered suite fails the manifest check;
- one intentionally failing test makes the command nonzero;
- UI lane fails clearly when Chromium is absent unless the caller explicitly requests a skip.

### Slice 3: Repository policy and KB shape

Change:

- add the central policy checker;
- fail on alternate source files and broken capability/pack paths;
- define the first card schema and core-size budget;
- report direct write and secret-access violations without failing them yet;
- remove or archive the seven live-folder weed files after git protects their history.

Problem removed: stale patterns and broken knowledge links remain valid examples to the next agent.

Effort: one to two days.

Proof:

- fixtures demonstrate each diagnostic and its suggested fix;
- a missing KB path, duplicate card ID or over-budget core fails `check fast`;
- live folders contain no `.bak*`, `.new` or `.orig` files.

### Slice 4: Shared learning lifecycle pilot

Change:

- add lifecycle and enforcement metadata;
- classify a ten-item pilot across lessons and KB;
- extend the existing learning-promotion receipt to record lifecycle transitions;
- add an approved demotion path;
- define which evidence increments approved/rejected use.

Problem removed: nobody can distinguish always-loaded knowledge, searchable reference, mechanical enforcement and stale advice.

Effort: two days plus Grace’s review of the pilot labels.

Proof:

- the checker validates the pilot records and referenced checks;
- promotion and demotion previews show evidence and never apply without separate approval;
- core budget excludes rules fully enforced by gates unless a stated human-facing reason keeps them.

### Slice 5: Safe write and secret boundaries

Change:

- create one configuration/secrets module;
- inventory and migrate callers;
- expand named write adapters for YAML/text, binary media, append-only logs, locks and temporary files;
- turn policy reports into failures after migration.

Problem removed: sensitive reads and durable writes bypass the narrow boundaries that should make agent changes predictable.

Effort: three to five days in small module batches.

Proof:

- policy fixtures reject new out-of-bound access;
- all existing generation, edit, Room and task suites pass;
- tests verify atomic durable writes and allowed temporary/lock behavior.

### Slice 6: Route boundary and first taste-native workflow

Change:

- introduce the route registry and extract preproduction routes;
- implement tagged local retrieval and bounded citations;
- make `develop_source` return two or three directions with `used` and `invented` provenance;
- add the human “pick or remix a direction” workspace in its own preproduction module.

Problem removed: Studio still supplies the same tiny story pack and one opaque answer, so Grace must provide taste and options manually or leave Studio.

Effort: four to six days after AGE-389’s tag schema is approved.

Proof:

- a one-line seed yields two or three materially different directions;
- each direction cites at least three relevant items across more than one library and marks inventions;
- Grace can compare, pick or remix without reading JSON;
- the chosen direction and provenance are saved durably;
- no new preproduction route is added to the `ui.py` monolith.

### Slice 7: Usage health and measured simplification

Change:

- aggregate structured `used` citations and Grace’s verdicts;
- produce the monthly unused/contradictory/duplicate/core-budget report;
- propose, never auto-apply, promotions, merges and demotions;
- reassess whether HISTORY and CHANGELOG both remain necessary once git and receipts are established.

Problem removed: a growing KB can become invisible prompt weight or dead reference material with no feedback loop.

Effort: two to three days after enough cited tasks exist to make the report meaningful.

Proof:

- a fixture month reports used, rejected and unused items correctly;
- at least one evidence-backed lifecycle proposal reaches approval;
- the report never treats “supplied in a pack” as “used in the artifact”.

## Answers to the handoff’s open questions

1. **Is version control elsewhere, and what breaks tomorrow?** None was found. Initializing git itself should not change runtime behavior. The risk is accidentally tracking secrets, media, provider payloads or a huge generated history. That is why Slice 1 begins with a tracked-path audit and root ignore policy, not `git add .`.
2. **Which corrections repeated?** The strongest recent classes are missing current-source reads/provenance, workflows that escape Studio into chat, project-scoping before writes/spend, and human-unreadable approval artifacts. Existing Dec 5-6 work addressed parts of each. The first new mechanical checks should therefore cover pack/path integrity, project-required mutations and artifact provenance; visual readability remains a design review, not a lint rule.
3. **Which lessons are already enforced without IDs?** A complete answer requires a lesson-by-lesson matrix and is intentionally part of Slice 4. The live scan proves that ID citation is not a reliable proxy: only L011/L021 are named, while gates already enforce several other behaviors such as approvals, project boundaries and export checks.
4. **Do UI suites run normally?** No common loop exists. Four visible suites contain Playwright sections and require Chromium; their deliberate skip behavior is individually implemented. Slice 2 makes their execution status explicit in one command.
5. **Do write/secrets counts hold?** The architectural finding holds, but the raw number should not become policy. The broad scan finds many calls, including legitimate binary, temporary and lock writes. The migration needs categories and named adapters before enforcement.

## Answers to the KB spec’s open questions

1. **What reaches the Showrunner now?** Its card can name all of `kb/story/`, including concepts, but the Studio task pack still supplies only the card and `structure.md`. Room-level filesystem permissions are not a reliable retrieval strategy; the assigned task must select and record the relevant files.
2. **What retrieval system?** Validated tags plus a generated local index and deterministic scoring. No embeddings or database until real usage proves tag retrieval insufficient.
3. **Where do citations live?** In a structured `provenance` object beside every task artifact, with separate `supplied`, `used` and `invented` fields. Keep prose citations for humans, but do not make reports parse them.
4. **Does code depend on an exactly two-file story folder?** No such dependency was found. Current references use named paths or directory traversal; concepts already coexist there.

## Dependencies and board consequences

- AGE-389 begins with Slice 3’s card schema and Slice 4’s lifecycle design, then ships its first user-visible result in Slice 6.
- AGE-390 has already supplied the first concept-card corpus. Do not recreate it; validate and index it.
- AGE-391’s prompt-source gate is evidence for the policy/lifecycle work. Its montage and audio fixes remain independent product corrections and should not block these slices.
- AGE-370/371 should be audited against current knowledge packs before implementation; the board text is older than the shipped pack/task boundary.

## Recommended approval now

Approve **Slice 1 only**. It reduces the risk of every later change, including KB retagging and route extraction, without changing Studio’s runtime behavior or creative workflow.
