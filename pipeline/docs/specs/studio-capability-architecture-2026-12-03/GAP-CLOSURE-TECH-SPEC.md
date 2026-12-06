# Studio gap-closure architecture — implementation specification

Status: proposed for product/architecture review
Date: 2026-12-04
Purpose: close the product gaps identified in Grace's notes and the architecture review

North star: the complete production lifecycle runs in Studio. Claude, ChatGPT, Dreamina, Seedance and deterministic scripts are providers or executors behind Studio, not parallel production workspaces Grace must coordinate.

## 1. What this specification is for

This is not a code-hygiene plan. Git, explicit project scoping, and prompt validation are prerequisite safety work, but they do not solve the original product gaps.

The target outcome is a coherent AI production operating system in which Studio:

- knows what creative and production capabilities exist;
- knows when each capability should run and what artifact it produces;
- supplies the right project context and knowledge automatically;
- lets agents research and create durable drafts with controlled authority;
- supports demand, development, preproduction, production, postproduction, and learning in one traceable flow;
- lets multiple roles influence a generation plan without assembling prompts by committee;
- reuses versioned creative recipes and production lessons;
- presents a simpler mental model despite retaining powerful internals.

The current pattern of finishing work in Claude or a provider website is evidence of missing Studio capability, not the intended operating model. Manual external import remains a legacy/exception path and must not drive the main architecture.

Claude's immediate safety recommendations remain valid, but they are treated as Phase 0 prerequisites rather than the product roadmap.

## 2. Product principles

1. Keep existing project files and deterministic tools; do not replace the kernel.
2. Register capabilities around existing next-step kinds and executors rather than creating a parallel orchestration system.
3. Treat groups/sequences as the primary production unit while preserving shot-level planning and validation.
4. One qualified author writes each coherent generation prompt; other roles contribute approved upstream decisions and targeted reviews.
5. Put reusable rules at boundaries every author and execution path crosses.
6. Agents may research and draft; canonical changes, spending, destructive actions, and publishing remain controlled.
7. Retrieve the smallest complete knowledge pack for the task; do not expect seats to search the whole KB.
8. Add user-facing structure only after artifact and workflow contracts are stable.
9. A seat is operational only when Studio can assign it a durable task, provide its tools and knowledge, accept its artifact, validate it, log the result, and advance project state.

## 3. Target operating model

```text
Develop
  demand study -> evidence -> idea slate -> greenlight -> source brief -> script
        |
        v
Plan
  visual bible -> story beats -> storyboard -> groups -> prompt plan -> budget
        |
        v
Make
  stills -> motion jobs -> QC -> repair -> keepers
        |
        v
Finish
  edit plan -> review passes -> sound/captions -> export -> release
        |
        v
Learn
  performance -> retrospective -> assets -> recipes -> lessons -> next slate
```

Each arrow represents a typed artifact and an explicit approval or validation boundary, not a manually copied chat response.

Every stage uses the same task lifecycle:

```text
Studio assigns capability task
  -> runtime resolves seat + tools + knowledge pack + project inputs
  -> seat performs bounded work
  -> complete artifact returned to Studio
  -> validators and approval boundary run
  -> artifact, evidence, cost and result are logged
  -> project state exposes the next task
```

## 4. Architecture components

### 4.1 Capability catalog

Add a small machine-readable catalog beside the existing rules, keyed by existing workflow kinds where possible.

Suggested location: pipeline/rules/capabilities.yaml

Each entry defines only what the current code does not already express:

- capability/kind name;
- production phase and unit: global, study, idea, project, sequence/group, shot, cut;
- owner and conditional reviewers;
- required input artifacts;
- knowledge pack;
- runner: Claude plan, ChatGPT/Codex plan, API, deterministic code, or human;
- output artifact and storage location;
- validators/checks;
- approval and spend boundary.

Executors remain Python functions and commands. The catalog must not contain arbitrary import strings or duplicate next_steps logic.

Initial catalog entries should cover existing behavior:

- stills_check;
- edit_review;
- audience_reading;
- video_prompts / write_group_prompt;
- demand_study;
- script_import;
- storyboard_import.

### 4.2 Artifact contracts

Define a small set of stable handoff artifacts. Do not model every internal field at once.

| Artifact | Scope | Purpose |
|---|---|---|
| demand_study | no project required | cited evidence, counter-evidence, gaps, proposed test |
| idea_record | portfolio | promise, audience, evidence, feasibility, decision state |
| source_brief | project/episode | canon, inference, creative changes, unresolved questions |
| script_spec | episode | beats, lines, intent, cast, geography, timing, approval |
| storyboard_plan | episode/sequence | visual beats, shots, groups, continuity, cost/risk |
| group_plan | generation group | ordered shots, timing, anchor, continuity, references, model strategy |
| authored_prompt | group or shot | one coherent prompt written by one owner |
| resolved_payload | generation job | authored prompt plus bibles, look, rules, references, provider adaptation |
| review_pass | cut | timestamped notes, dispositions, new version, approval |
| learning_record | project/capability | observed failure/success and proposed reusable update |

Use existing formats where they are already adequate. New import adapters should translate formal skill outputs into current Studio project files instead of forcing every subsystem to adopt a new universal schema.

### 4.3 Knowledge packs

Create task-specific knowledge packs in capabilities.yaml or a neighboring knowledge-packs.yaml.

A pack names exact required files/sections, conditional additions, active lessons, project bibles, and prior failure evidence.

Examples:

- demand_research: collection contract, evidence/provenance rules, source limitations;
- script_development: source brief, story structure, dialogue rules, cultural/localization rules;
- group_prompt_fight: group plan, character bibles, project look, Seedance guidance, action principles, fight prompt/rhythm guidance, relevant failed takes;
- edit_review: edit principles, active feeling/recipe bundle, current cut notes, export rules.

The runtime injects required knowledge into a task or verifies it was supplied. Broad KB access remains available for exploration but is not the primary retrieval mechanism.

Every durable output records which pack/version and project inputs were used. A Git commit plus explicit source paths is sufficient initially; a separate digest platform is deferred.

### 4.4 Controlled agent capabilities

Keep ordinary Room discussion read-only. Add capability-specific task runners with explicit authority:

| Authority | Allowed behavior |
|---|---|
| research | open-web search or approved collectors; save cited draft evidence |
| draft | create a typed artifact in a staging location |
| propose | produce an Apply card against canonical state |
| check | run allowlisted deterministic validation |
| execute free | run explicitly free/local operations |
| execute paid | stop at cost confirmation; human approves |
| publish | always human-controlled |

Do not grant blanket write or web permission by seat. Authority belongs to a specific capability run.

Room conversation and task execution are separate modes. A Room seat may discuss, question and propose. When Grace assigns work, Studio creates a durable capability task with a full response schema, working context, tools, output destination and completion report. The two-sentence Room response contract must never be reused for production work.

Authenticated TikTok, Instagram, Xiaohongshu, and Douyin research continues through approved collectors or Grace's interactive browser route, not an assumed open-web seat tool.

### 4.7 Capability task runtime

Add one shared runtime rather than one ad hoc script per seat. It must:

1. accept a capability ID, scope and project/artifact identifiers;
2. resolve the owning seat and conditional reviewers;
3. assemble the task-specific knowledge pack and current project inputs;
4. grant only the tools declared by that capability;
5. run the selected model/provider or deterministic executor;
6. validate the returned artifact against its schema and gates;
7. write through a canonical Studio apply service;
8. log task status, sources, runner, cost, output, errors and approval;
9. notify the Room/project timeline and recalculate NEXT.

Existing scripts become executors behind this runtime. Skills supply procedures and validators; they do not independently own workflow state. Seat cards supply role judgment and review responsibilities; they do not act as tool manifests. The KB supplies reusable domain knowledge; it does not decide when work runs.

### 4.8 Canonical ownership

| Concern | Canonical owner |
|---|---|
| Workflow state and NEXT | Studio project/task state |
| Who performs/reviews work | Capability registry |
| How a task is performed | Skill or deterministic executor |
| What the task must know | Versioned knowledge pack |
| Reusable creative knowledge | KB |
| Provider limits and settings | models/rules configuration |
| Evidence and actual result | job, take, review and learning records |

This separation replaces the present condition where skills, cards, scripts and KB files each contain fragments of orchestration.

### 4.5 Prompt collaboration model

Do not split a Seedance prompt into fragments that code concatenates.

The group plan stores approved decisions:

- director/Creative Director: story purpose, viewer feeling, non-negotiables;
- Showrunner: beat and performance intent;
- Cinematographer: coverage, camera anchor, movement constraints;
- Production Designer: world, costume, materials, light, effects logic;
- Script Supervisor: identity and continuity invariants;
- Copywriter: dialogue, titles, captions, localization when relevant;
- Seedance Engineer: one coherent final generation prompt and model strategy.

Most decisions are inherited from approved project/sequence artifacts. A specialist is called only when its owned decision is missing, changed, risky, or fails validation.

All prompt authors—Claude chats, ChatGPT, Room tasks, and Grace—must pass through the same save, cost, and submission validation boundary.

### 4.6 Reusable recipes

Do not create a fourth knowledge hierarchy prematurely.

Use the existing technique system as the base:

- atomic moves remain in kb/craft/techniques.yaml;
- named versioned bundles represent reusable compositions such as zhenhan;
- project/group plans select bundle ID/version and parameters;
- deterministic editors or prompt authors resolve the bundle;
- edit.yaml or job sidecars preserve the resolved operations/prompt;
- lessons.yaml holds failure-triggered warnings;
- models.yaml holds provider capabilities and limits.

If generation-effect recipes outgrow techniques.yaml, move them into a dedicated effects directory later through a deliberate migration.

## 5. Implementation phases

### Phase 0 — prerequisites, not the product roadmap

- establish Git;
- require explicit project scope for project mutations;
- add shared shot/group prompt validation and group Bible wiring;
- update stale Linear tickets.

These protect current production and create safe change/revert boundaries.

### Phase 1 — capability and artifact inventory

Goal: make the current system legible without changing behavior.

Tasks:

1. Inventory all existing next_steps kinds, Room task flows, UI actions, CLI commands, formal external skills, and artifact locations.
2. Map each to phase, unit, owner, runner, inputs, knowledge, output, checks, approval, and executor.
3. Identify duplicates and unsupported gaps.
4. Create the initial capabilities.yaml using existing names.
5. Produce SYSTEM-MAP.md from the inventory, with a generated capability table plus manually maintained runtime/storage/security diagrams.

Acceptance:

- every user-visible Studio action maps to one capability or is explicitly classified as navigation/administration;
- no executor is duplicated;
- formal skill paths and output contracts are documented;
- Claude, ChatGPT, and Studio can read the same catalog.

Status: foundation started. The registry is broader than the original two sample rows, but it is not complete until every visible Studio action and existing executor has been classified.

### Phase 2 — task-specific knowledge routing

Goal: every important task receives the knowledge required to do it well.

Tasks:

1. Define knowledge packs for group prompting, still review, edit review, demand analysis, script development, and storyboard planning.
2. Resolve conditional sources from modules, model, phase, risk tags, and artifact state.
3. Inject exact required text/sections into task prompts where practical.
4. Record pack name/version and source paths in outputs/job records.
5. Reconcile contradictory KB-access instructions across house rules, roster, and seat cards.

Acceptance:

- a task can state exactly what knowledge it received;
- required knowledge is true by construction, not assumed from filesystem access;
- missing/stale sources produce a visible blocker;
- seats are not expected to browse the whole KB before acting.

### Phase 3 — durable capability tasks

Goal: move seats from consultants to controlled workers for bounded tasks.

Tasks:

1. Add per-task response schemas and timeouts instead of the Room's two-sentence schema.
2. Allow research tasks to create cited draft artifacts.
3. Allow artifact tasks to return complete drafts and typed Apply proposals.
4. Keep canonical writes inside Studio's validated Apply path.
5. Record runner and billing mode: Claude plan, ChatGPT/Codex plan, paid API, deterministic local, or human.
6. Pilot write_group_prompt on a real group.
7. Add task assignment, progress, completion and failure messages to the project timeline/Room.
8. Recalculate NEXT only from validated task output, never from a chat claiming completion.

Acceptance:

- a capability task can produce a complete artifact, not squeeze it into a chat bubble;
- it cannot directly mutate canonical state;
- costs and runner limits are clear;
- one real group prompt is created, checked, applied, and submitted through Studio.
- Grace can assign the task conversationally, leave it running, and see its result and evidence in Studio.

### Phase 4 — preproduction integration

Goal: connect demand through storyboard to production without manual copying.

External formal skills currently live under:

- /Users/graceliu/Claude/Projects/Autonomous Blog Content/ai短剧制作工作流/.agents/skills/tiktok-demand-collector/
- /Users/graceliu/Claude/Projects/Autonomous Blog Content/ai短剧制作工作流/.agents/skills/idea-slate-manager/
- /Users/graceliu/Claude/Projects/Autonomous Blog Content/ai短剧制作工作流/.agents/skills/historical-short-drama-script/
- /Users/graceliu/Claude/Projects/Autonomous Blog Content/ai短剧制作工作流/.agents/skills/historical-short-drama-storyboard/

Tasks:

1. Bring the formal skill contracts under Studio control. They may remain shared packages initially, but Studio owns invocation, state, artifacts and approvals.
2. Register Demand Research as the demand_study capability and preserve no-project operation.
3. Map demand reports into idea records without automatically starting projects.
4. Import a greenlit idea into a project source brief.
5. Adapt script-spec.json into Studio script/story artifacts with validation and review.
6. Adapt storyboard.json into shots/groups/scenes with a previewed diff and impact report.
7. Reject imports that overwrite approved production state without explicit migration approval.

Acceptance:

- a cited demand study can support an idea;
- a greenlit idea can create a source/script package;
- a validated storyboard can populate a new Studio project;
- no stage requires copying prose manually between chats;
- provenance and human approvals remain visible.

### Phase 5 — shared review and learning loop

Goal: make review/version/compare/learn a reusable system rather than separate bespoke UIs.

Tasks:

1. Complete the auto-edit review loop: timestamped notes, disposition, new version, A/B comparison, approve/undo.
2. Reuse the review-pass pattern for scripts, storyboards, prompt groups, stills, and cuts where it materially helps.
3. Connect take failures and review decisions to proposed lessons, technique evidence, Bible updates, and asset-library updates.
4. Require human promotion of reusable knowledge.

Acceptance:

- every important artifact can show current version, open review notes, decision, and superseding version;
- learning suggestions point to concrete evidence;
- KB/rule updates never happen silently.

### Phase 6 — simplify the product surface

Goal: reduce cognitive complexity after the underlying contracts work.

Tasks:

1. Test Develop, Plan, Make, Finish, Learn against real current productions.
2. Map existing screens to those phases without removing direct links or project state.
3. Put current state, blocker, next decision, action, cost, provenance, and undo in the primary view.
4. Move provider/debug/internal-script details behind advanced disclosure.
5. Preserve in-flight jobs, saved reports, project URLs, and review history.

Acceptance:

- Grace can find the next decision without knowing internal scripts;
- preproduction and production feel like one flow;
- navigation does not duplicate workflow state;
- no production is slowed for an information-architecture rewrite.

## 6. Sequencing recommendation

```text
Phase 1 complete inventory/catalog
    -> Phase 2 knowledge routing
    -> Phase 3 shared task runtime + group-prompt pilot
    -> Phase 4 demand/script/storyboard native flows
    -> Phase 5 shared review/learning
    -> Phase 6 navigation simplification
```

Phases 1–3 form the execution foundation, but they are not the end product. Phase 4 is required for the stated goal that projects begin and remain in Studio. Manual external-take import is a low-priority compatibility path after the primary Studio-native flow works.

### Deferred slice — interchangeable seat execution

After the complete Studio workflow is built and tested through the current Claude-subscription runner, add an Anthropic API executor behind the same seat-task boundary. The first policy to test is API-first with fallback to the subscription only for confirmed spending-limit, monthly-ceiling, billing-credit, or authentication failures. Anthropic remains the spending-limit authority; Studio records attempts and usage but does not recreate its billing ledger. Temporary rate limits and ambiguous timeouts must not trigger duplicate execution. The seat card, knowledge pack, schema, task, approval, validation, and output stay identical across executors. Start with Claude Code subscription and Anthropic Messages API only. Remote access while the Mac is unavailable is a separate hosting problem.

## 7. Linear restructuring

Keep the existing feature tickets, but add one architecture initiative or parent project with these work packages:

1. Capability and artifact inventory plus SYSTEM-MAP.
2. Task-specific KB knowledge packs.
3. Per-task schemas and controlled draft/proposal runners.
4. Group-prompt capability pilot.
5. Formal preproduction skill adapters.
6. Shared artifact review/version model.
7. Studio information-architecture simplification.

Existing ticket alignment:

- AGE-382/385/386/387 belong to Phase 4 Demand capability and migration.
- AGE-370 remaining Bible/group work belongs to Phase 0 and prompt knowledge routing.
- AGE-371 belongs to group-prompt knowledge/checks and recipe evidence, without waiting for all phases.
- AGE-369 is the first versioned bundle pilot.
- AGE-380 is an existing capability runner example.
- AGE-381 is a Plan artifact/provider and should expose reusable previs outputs.
- AGE-367 is the first shared review-pass implementation.
- AGE-377 is narrowed to the remaining auto-edit review walkthrough.
- AGE-378 remains an independent Demand Research benchmark.

## 8. Definition of success

The gap-closure program is successful when:

- Studio has one inspectable catalog of capabilities rather than scattered implicit procedures;
- the same catalog is usable by Studio, Claude chats, and ChatGPT;
- each capability names its artifact, knowledge, runner, checks, and approval;
- group-level production is a first-class unit;
- agents can research and draft durable work with bounded authority;
- formal skills feed Studio through validated adapters;
- generation prompts preserve one authorial voice while incorporating approved cross-role decisions;
- reusable techniques/bundles and lessons are versioned and evidence-backed;
- users can see why an output exists and what informed it;
- Studio presents a simpler end-to-end workflow without discarding its production power.

