# Studio capability architecture — review brief for Claude

Status: proposal for architecture review  
Date: 2026-12-03  
Scope: `~/lolitagc`, especially Studio, Room seats, skills, knowledge, rules, prompt assembly, and preproduction

## Review request

Review this proposal against the current code and project history. Identify incorrect assumptions, hidden dependencies, migration risks, and the smallest coherent first implementation. Do not propose a second parallel framework. Prefer adapting current project files, Room proposals, provider adapters, gates, and approval behavior.

Questions:

1. Can a capability registry become the orchestration source of truth without replacing `lgc.py` project state or existing command implementations?
2. Which current seat-card, KB, lesson, and prompt-compiler responsibilities conflict with it?
3. What must exist before formal preproduction skills can safely create or update Studio artifacts?
4. Is the proposed prompt specification granular enough to preserve creative ownership without requiring a committee call for every shot?
5. Which Linear tickets should be revised, merged, or closed?

## Executive summary

Studio is already a strong local production harness: durable project state, deterministic generation and editing tools, manual approval at expensive boundaries, cost tracking, provider adapters, specialist Room seats, and a large production knowledge base. The central weakness is not missing production machinery. Studio's intelligence is distributed across seat cards, KB pages, `rules/lessons.yaml`, Python code, project files, and separate formal skills without one operational map.

Consequences:

- users cannot see which capability is running, why it was selected, or what it read;
- seats can advise but usually cannot complete research or draft durable artifacts;
- KB access exists, but task-specific retrieval and proof of use are inconsistent;
- preproduction skills exist outside Studio and hand off manually;
- prompt authorship is collapsed into prose fields although several roles own different decisions;
- reusable effects and production recipes do not share one versioned representation;
- many scripts expose implementation history rather than a simple product architecture.

Recommendation: keep the existing file-based production kernel and add a thin machine-readable capability layer above it. The registry selects owners, contributors, inputs, knowledge packs, permissions, checks, outputs, approval policy, and an existing executor. A human-readable `SYSTEM-MAP.md` should be generated partly from the registry. It is documentation, not the registry.

## User observations incorporated

1. Seats need enough access to research, browse, and produce draft files rather than only advise.
2. Skills are scattered and there is no clear workflow for when each is called.
3. Seats do not reliably receive all knowledge required for the task.
4. Preproduction is not fully represented inside Studio.
5. The script/module landscape is hard to understand and may contain overlapping boundaries.
6. Director intent, Creative Director, cinematography, production design, continuity, copy, and engineering should contribute their owned parts of video-prompt assembly.
7. The formal demand, slate, script, and storyboard skills should be consumed by Studio.
8. Studio's user-facing complexity should be reduced.
9. Reusable effect recipes belong in the KB; projects invoke pinned recipe versions; lessons enforce warnings; take records preserve execution evidence; model adapters remain separate.

## Current system assessment

### Keep

- Plain project files as canonical production state.
- `lgc.py` and specialized scripts as deterministic executors.
- Room seats as role-based reasoning, with concise proposals and human Apply.
- Explicit budget confirmation and no autonomous publishing.
- Approved masters, take logs, job sidecars, and versioned review state.
- KB separation between craft knowledge, project state, rules, provider configuration, and evidence.
- Provider-neutral creative intent followed by provider-specific adaptation.

### Change

- Replace implicit orchestration by convention with registered capabilities.
- Replace broad, agent-directed KB discovery with capability-specific knowledge packs.
- Permit controlled research and draft artifact creation without unrestricted canonical writes.
- Import formal preproduction outputs into canonical Studio schemas.
- Replace monolithic `motion_prompt` authorship with a structured prompt specification and deterministic compilation.
- Expose provenance: contributors, files consulted, rules triggered, recipe versions, compiler version, attachments, and provider adaptation.
- Present five product phases—Develop, Plan, Make, Finish, Learn—while retaining detailed gates internally.

## Proposed architecture

```text
User intent
  -> capability resolver
  -> prerequisite and gate checks
  -> task knowledge pack
  -> owner/contributor agents
  -> proposed typed artifact
  -> validation
  -> human approval where required
  -> existing deterministic executor
  -> result, provenance, cost and learning
```

The registry is operational configuration. `SYSTEM-MAP.md` is its human-readable projection plus storage, security, UI, provider, and runtime architecture.

### Capability definition

Each capability declares:

- stable ID and version;
- product phase and internal gate;
- human purpose;
- owner and optional contributors;
- required and optional input artifact types;
- required knowledge pack;
- permissions;
- prerequisite checks;
- typed output artifact;
- validator;
- approval policy;
- existing executor entry point;
- provenance fields;
- failure and retry behavior.

Example:

```yaml
id: design_video_prompt
version: 1
phase: plan
gate: prompt_ready
owner: seedance_engineer
contributors:
  - creative_director
  - cinematographer
  - production_designer
  - script_supervisor
inputs:
  required: [shot_spec, character_bible, visual_bible]
  optional: [beat_map, prior_take_failures, effect_invocations]
knowledge_pack: video_prompt_design
permissions: [project_read, draft_write, propose_canonical_change]
checks: [blocking_clean, masters_approved, model_selected]
output: video_prompt_spec
validator: validate_video_prompt_spec
approval: human_before_paid_execution
executor: lgc.video_prompt
```

Capabilities call current functions or commands. They must not duplicate them.

## Controlled seat permissions

The current read-only Room behavior is safe but leaves seats functioning as consultants. Introduce permission levels by capability, not by seat globally:

| Permission | Behavior |
|---|---|
| `project_read` | Read approved project and KB inputs |
| `web_research` | Read-only browsing with citations and saved evidence |
| `draft_write` | Write only to a capability-run staging directory |
| `propose_canonical_change` | Produce an Apply card with a typed patch |
| `execute_free_tool` | Run allowlisted deterministic checks or transforms |
| `execute_paid_tool` | Never runs without explicit cost confirmation |
| `publish` | Always requires final human approval; not granted to seats |

Canonical state remains protected. Research and drafts can be autonomous; spending, destructive changes, canon locks, and publishing remain controlled.

## Knowledge routing

Access and retrieval are different. A seat should not need to know the entire KB layout. A capability selects a versioned knowledge pack containing exact files or sections, project artifacts, prior failures, and active lessons.

Every run records:

- knowledge-pack version;
- exact project and KB inputs;
- triggered lessons and checks;
- missing or stale inputs;
- whether required sources were opened;
- citations from output claims to sources.

The UI should answer “Why this?” with contributors, knowledge, rules, recipes, compiler steps, references, and provider adaptation.

## Preproduction integration

Formal skills become registered capabilities with typed handoffs:

```text
demand study
  -> evidence cluster
  -> idea slate item
  -> greenlight decision
  -> source brief
  -> script specification
  -> storyboard/shot specification
  -> Studio project import
  -> continuity, generation, edit and learning
```

Do not paste their instructions into seat cards. Package contracts, validators, and templates as callable capability implementations. Studio retains the output artifact, skill version, model/agent, evidence, validation result, approval, and dependencies.

## Prompt architecture

Prompt design separates creative specification from provider compilation.

A `video_prompt_spec` contains:

- story purpose and viewer effect — Grace/director and Creative Director;
- performance beat and timing — Grace/director and Showrunner;
- shot size, composition, lens, camera path — Cinematographer;
- set, costume, material, palette, physical response — Production Designer;
- identity, screen direction, adjacent continuity — Script Supervisor;
- effect recipe invocations — project plan;
- model execution strategy, reference mode, simplification — Seedance Engineer;
- dialogue/copy when applicable — Showrunner/Copywriter;
- exclusions and approved fallback;
- contributor decisions and approval state.

The compiler resolves this with character bibles, style suffixes, audio policy, hold rules, effect recipes, reference labels, model profiles, and provider syntax. Initially wrap and progressively refactor `lgc.video_prompt()`; do not replace it in one change.

The Creative Director seat preserves Grace's direction; it does not replace her as director. Copywriter participation is conditional: dialogue, titles, captions, text, and localization—not camera mechanics.

## Reusable recipe architecture

Canonical recipes live under:

```text
~/lolitagc/kb/craft/effects/
```

| Location | Responsibility |
|---|---|
| `kb/craft/effects/` | Versioned provider-neutral effect logic, parameters, constraints, risks, prompting guidance |
| `pipeline/projects/<id>/` | Selected recipe/version, owner, and shot parameters |
| `pipeline/rules/lessons.yaml` | Triggered warnings/checks learned from failures |
| `takes.csv` and sidecars | Recipe/version, values, compiler version, actual result |
| `rules/models.yaml` | Provider/model capabilities, limits, costs, adapters |

Completed projects pin recipe versions. Model-specific adaptations remain outside the core recipe. The pattern may later support transition, camera, dialogue-coverage, sound, and edit recipes only where reuse is proven.

## Product simplification

Top-level navigation should eventually become:

1. Develop — demand, ideas, research, script.
2. Plan — bibles, storyboard, blocking, prompt plan, budget.
3. Make — stills, video, jobs, review, repair.
4. Finish — edit, sound, captions, export, release.
5. Learn — performance, retro, assets, recipes, lessons.

The normal screen emphasizes current state, blocker, next decision, expected action, cost, provenance, and undo. Internal modules remain available under details and advanced views.

## Linear board assessment as of 2026-12-03

No Linear items were edited during this review.

| Issue | Recommendation | Reason |
|---|---|---|
| AGE-382 Demand Research workspace | **Keep; reposition as Develop capability UI** | It is the first real preproduction module. Emit typed demand-study/evidence artifacts. Avoid a second orchestration framework. |
| AGE-385 TikTok discovery/comments | **Keep under AGE-382** | A collector executor used by `research_demand`; preserve evidence and cost controls. |
| AGE-386 Instagram discovery/comments | **Keep under AGE-382** | Same collector interface/evidence schema; a source adapter rather than separate product logic. |
| AGE-387 migration/navigation | **Revise after five-phase IA decision** | Migration is needed, but final navigation should align with Develop rather than an unrelated permanent destination. |
| AGE-370 Bible wiring + wrong-project spend | **Split immediately** | The spend-routing bug is urgent and independent. Bible wiring belongs to typed artifacts, prerequisites, and prompt provenance. |
| AGE-371 Fight wiring | **Revise; merge reusable logic into recipes/capabilities** | Keep fight workflow and acceptance tests. Avoid hard-wiring another parallel prompt path. |
| AGE-369 震撼 feel recipe | **Revise, not obsolete** | Make it a versioned edit/effect recipe invoked by auto-edit, with deterministic executor and evidence. |
| AGE-380 no-paste stills via Codex | **Keep; generalize runner boundary** | It is a `generate_stills` executor. Isolate Codex behind a job-runner interface rather than UI-specific orchestration. |
| AGE-381 project previs | **Keep for Plan; lower sequencing priority** | Emit a typed plan artifact and feed still/prompt inputs. Follow foundations unless production-blocking. |
| AGE-367 auto-edit review loop | **Keep; align with Finish review/approval** | Valuable interaction; use as a common artifact review/version pattern where possible. |
| AGE-377 prototype walkthrough | **Revise** | Audience-check portion is superseded by AGE-382/383. Keep only the auto-edit walkthrough or replace it narrowly. |
| AGE-378 SIG-002 link | **Conditional** | Keep only if required by AGE-382 acceptance; otherwise close. |
| AGE-379 cleanup | **Keep as unrelated maintenance** | Not affected by architecture; destructive cleanup remains explicit. |
| AGE-368 old Audience Check placement | **Already canceled; remains superseded** | AGE-382 replaces it. |
| Completed AGE-365, 366, 372–376, 383–384 | **Leave completed** | Use behavior/tests as implementation evidence; do not reopen for terminology. |

## Principal risks

1. Building a large declarative engine before proving one end-to-end capability.
2. Duplicating current state machines or prompt builders.
3. Letting registry YAML become documentation code does not enforce.
4. Combining several agent opinions into incoherent prompts.
5. Granting broad permissions by seat instead of per run.
6. Migrating navigation before artifact contracts stabilize.
7. Silently changing completed outputs when recipes, KB, or compilers evolve.
8. Treating every reusable idea as a recipe before evidence of reuse.

## Recommended decision

Approve a narrow foundation slice:

1. Define registry and run-record schemas.
2. Register one existing capability, `design_video_prompt`, without changing generation behavior.
3. Produce a trace showing inputs, knowledge, contributors, checks, compiled prompt, references, and provider adapter.
4. Pilot versioned recipes with one existing effect.
5. Register Demand Research as the first upstream capability after the foundation proves stable.

Success means Studio can explain and reproduce one creative decision path end to end. It does not mean all scripts or skills have migrated.

