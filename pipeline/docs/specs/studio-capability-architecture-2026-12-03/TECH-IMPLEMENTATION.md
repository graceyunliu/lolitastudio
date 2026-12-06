# Studio capability architecture — technical implementation plan

Status: proposed  
Date: 2026-12-03  
Companion: `CLAUDE-REVIEW.md`

> **Scope note (2026-12-04):** This document is the earlier, broader orchestration plan. The current product roadmap for closing Grace's observed gaps is `GAP-CLOSURE-TECH-SPEC.md`. In that roadmap, Git, project scoping, and shared prompt validation are Phase 0 prerequisites—not the main architecture outcome. Where the two plans differ, use the gap-closure specification.

## 1. Objective

Add an enforceable orchestration and provenance layer without replacing Studio's file-based state or deterministic tools. Capabilities must be discoverable, route the right knowledge and permissions, validate typed outputs, preserve approvals, and expose why a prompt or recommendation was produced.

## 2. Non-goals

- Do not rewrite Studio or `lgc.py`.
- Do not replace YAML/CSV/JSONL project state with a database.
- Do not merge all skills into a monolithic prompt.
- Do not grant unrestricted web, shell, or write access to every seat.
- Do not autonomously publish, approve media, lock canon, or spend money.
- Do not refactor every script before one vertical slice proves the interfaces.
- Do not alter completed results when KB, recipe, or compiler versions change.

## 3. Target components

```text
pipeline/
  capabilities/
    registry.yaml
    knowledge-packs.yaml
    schemas/
      capability.schema.json
      capability-run.schema.json
      video-prompt-spec.schema.json
      recipe-invocation.schema.json
  bin/
    capabilities.py
    capability_runs.py
    knowledge_router.py
    prompt_spec.py
  projects/<id>/
    capability-runs/
    drafts/
kb/craft/effects/
  README.md
  <recipe-id>.yaml
```

Names may change in review; responsibilities should not.

## 4. Data contracts

### 4.1 Capability entry

Required fields:

```yaml
id: design_video_prompt
version: 1
title: Design a video prompt
phase: plan
gate: prompt_ready
owner: seedance_engineer
contributors: []
inputs:
  required: []
  optional: []
knowledge_pack: video_prompt_design_v1
permissions: []
checks: []
output:
  type: video_prompt_spec
  schema: capabilities/schemas/video-prompt-spec.schema.json
validator: prompt_spec.validate
approval: human_before_paid_execution
executor: lgc.video_prompt
```

Validation:

- IDs/versions are unique.
- Seats exist in `team/roster.yaml`.
- Knowledge pack and output schema exist.
- Permissions use a closed enum.
- Checks, validators, and executors resolve through allowlisted registries—never arbitrary imports.
- Paid executors require explicit approval.

### 4.2 Capability run

Store one JSON record per run under `projects/<id>/capability-runs/` with:

- capability ID/version and scoped project/shot/sequence;
- timestamps and status;
- inputs with paths and content digests;
- knowledge files, sections, pack version, and digests;
- active rules/checks;
- contributor decisions;
- typed output path/digest;
- validation, approval, executor, job/take IDs, and cost;
- parent/superseding run IDs.

Digests make later file changes detectable. A historical run never implies that today's KB text was used.

### 4.3 Video prompt specification

The first typed creative artifact contains:

```yaml
schema_version: 1
project_id: qiongqi
shot_id: S08
purpose:
  story_beat: "..."
  viewer_effect: "..."
performance:
  subject_action: "..."
  emotional_change: "..."
  timing: []
camera:
  shot_size: "..."
  composition: "..."
  lens: "..."
  movement: "..."
world:
  set: "..."
  light: "..."
  palette: "..."
  materials: []
continuity:
  characters: []
  invariants: []
  screen_direction: "..."
effects:
  - recipe: radial_energy_burst
    version: 1
    parameters: {}
audio:
  dialogue: []
  sfx: []
  music_policy: none
execution:
  model: seedance_2
  reference_mode: refs
  simplifications: []
  fallback: "..."
contributors: []
```

The compiled provider prompt is an output view, not canonical creative state.

### 4.4 Effect recipe

Recipe files require:

- ID, name, category, version;
- provider-neutral intent;
- typed parameters/defaults;
- ordered phases;
- invariants/constraints;
- risk tags;
- compatibility notes;
- evidence/test status;
- deprecation/successor fields.

Projects pin recipe/version. Sidecars record recipe digest, resolved parameters, compiler version, and provider prompt.

## 5. Runtime flow

1. Studio requests a capability by ID/scope.
2. Resolver loads the registry entry.
3. Input resolver finds required project artifacts.
4. Checks return pass, fail, warn, or human-decision-required.
5. Knowledge router resolves exact sources and records digests.
6. Permission planner creates a least-privilege policy.
7. Owner produces the typed draft; contributors modify only owned fields or review.
8. Validator checks schema, prerequisites, contradictions, budget, and approval.
9. Studio displays proposed artifact and provenance.
10. Human approval applies typed changes where required.
11. Existing executor performs the deterministic action.
12. Run record stores results, costs, jobs, takes, and failure diagnosis.

## 6. Agent contribution model

Avoid five fresh model calls per shot:

- **Inherited:** reuse approved project/sequence decisions.
- **Required:** call a seat only when its field is missing, changed, risky, or requested.
- **Reviewer:** call when a gate/risk trigger requires review.

For video prompts:

- Creative direction is inherited unless missing or conflicting.
- Cinematographer is required for missing camera fields or risky movement.
- Production Designer is required for new world/material/effect decisions.
- Script Supervisor reviews continuity risks.
- Seedance Engineer owns execution strategy and completeness.
- Copywriter participates only for dialogue, titles, captions, text, or localization.

## 7. Permission implementation

Do not broaden global Room permissions initially. Add a capability-run sandbox:

- read allowlist from input and knowledge manifests;
- browser/search only for `web_research`;
- writes only to `projects/<id>/drafts/<run-id>/`;
- no canonical writes;
- no secrets, `_to_delete`, unrelated projects, or user configuration;
- free checks exposed as allowlisted functions, not shell;
- paid actions stop at a cost proposal;
- every write enumerated and checked before Apply.

## 8. Knowledge packs

`knowledge-packs.yaml` maps tasks to exact references:

```yaml
video_prompt_design_v1:
  required:
    - path: kb/craft/seedance-prompting.md
      sections: [Before sending, Group shots into one generation]
    - path: kb/guzhuang/formulas.md
      sections: [F11, F14]
    - path: rules/models.yaml
  conditional:
    - when: module:fight
      add:
        - kb/craft/action-principles.md
        - kb/craft/fight-prompts.md
        - kb/craft/fight-rhythm.md
    - when: module:dialogue
      add:
        - kb/craft/dialogue-scenes.md
```

Reject missing required sources and flag stale/conflicting ones. Whole files plus named headings are sufficient initially; semantic retrieval is not required.

## 9. UI changes

### Foundation

Do not add primary navigation yet. Extend proposal/job views with:

- capability/version;
- status/blocking checks;
- owner/contributors;
- inputs and knowledge;
- typed artifact;
- compiled payload preview;
- cost/approval boundary;
- history/supersession;
- “Why this?” disclosure.

### Later

After preproduction contracts stabilize, reorganize into Develop, Plan, Make, Finish, Learn. Preserve links and in-flight work.

## 10. Migration

### Existing projects

- Continue reading `motion_prompt`.
- When no spec exists, create a compatibility view from current fields.
- Approved specs may compile back into `motion_prompt` during transition.
- Pin versions only for new/recompiled work; do not fabricate historical provenance.
- Historical sidecars may have a null capability-run ID.

### Formal skills

Wrap sequentially:

1. Map input/output to Studio artifact types.
2. Reuse validator.
3. Register executor.
4. Save run record.
5. Add import/Apply behavior.
6. Remove duplicate seat-card procedure only after acceptance tests.

## 11. Delivery plan

### Milestone 0 — independent safety correction

- Split AGE-370.
- Fix wrong-project spend routing and add regression coverage.
- Defer Bible wiring to typed-artifact/prompt work.

Exit: a job cannot charge or attach to a project different from its confirmed scope.

### Milestone 1 — registry and provenance

- Add registry, schemas, allowlisted resolver, run store, and CLI inspection.
- Register a read-only capability as smoke test.
- Generate a draft `SYSTEM-MAP.md` capability table from registry data.
- Test invalid seats, missing packs/schemas, unapproved paid executors, path escapes, and digest changes.

Exit: Studio lists capabilities and explains one run from immutable inputs.

### Milestone 2 — video-prompt vertical slice

- Define `video_prompt_spec`.
- Extract compatibility spec from current fields.
- Register `design_video_prompt` and `compile_video_prompt`.
- Wrap `lgc.video_prompt()` and reference labeling.
- Add provenance/“Why this?”.
- Preserve byte-equivalent payloads for identical compatibility inputs.

Exit: one current shot produces the same payload plus a traceable specification.

### Milestone 3 — recipe pilot

- Create effect README/schema.
- Convert one existing recipe: AGE-369's 震撼 recipe if its executor is stable, otherwise a generation effect.
- Add invocation and sidecar provenance.
- Add model adapter boundary, validation, pinning, deprecation tests.

Exit: recipe v1 remains reproducible after v2 is added.

### Milestone 4 — controlled capability agents

- Add run draft directories and permission manifests.
- Verify required-source reads.
- Let one research capability browse/cite and save only a draft.
- Apply typed proposals through existing approval cards.
- Preserve current Room discussion behavior.

Exit: an agent researches and drafts durably without canonical writes or unrestricted access.

### Milestone 5 — preproduction

- Register AGE-382 Demand Research contracts.
- Integrate evidence and idea link without creating a production project.
- Wrap idea slate, script, and storyboard skills sequentially.
- Import into project state with validation and impact reporting.
- Revisit navigation after artifact stability.

Exit: a cited demand study flows through validated storyboard into Studio without manual copying.

### Milestone 6 — service boundaries

Inventory routes/commands under six domains:

1. Development
2. Project State
3. Creative Intelligence
4. Generation
5. Review
6. Postproduction

Identify one canonical action per operation. Split large modules only behind tested contracts. File count is not a success metric.

### Milestone 7 — simplified navigation

Test and implement Develop, Plan, Make, Finish, Learn. Move advanced/debug surfaces behind details.

Exit: users find state, blocker, next decision, cost, provenance, and undo without knowing scripts.

## 12. Linear actions recommended

Do not bulk-close automatically.

1. Split AGE-370 into urgent spend-scope bug and Bible wiring.
2. Update AGE-369 as the first versioned recipe pilot.
3. Update AGE-371 to depend on recipe/prompt-spec foundations while retaining fight acceptance tests.
4. Keep AGE-382 active but define outputs as registered artifacts.
5. Revise AGE-387 navigation after five-phase IA.
6. Keep AGE-380 with a generic capability/job-runner boundary.
7. Keep AGE-381 behind foundations unless production-blocking.
8. Narrow AGE-377 to auto-edit; its Audience Check portion is obsolete.
9. Re-evaluate AGE-378 against the new Demand Research acceptance suite.
10. Leave completed tickets completed and use them as regressions.

## 13. Tests

### Contract

- Registry/reference validation.
- Knowledge-pack path/heading resolution.
- Output schema validation.
- Recipe parameter/version validation.
- Permission manifest generation.

### Golden

- Existing prompt payload remains byte-equivalent in compatibility mode.
- Reference order/labels remain identical.
- Project phase/NEXT do not change merely from registration.

### Security

- No secrets, `_to_delete`, unrelated projects, or user configs.
- No writes outside run draft.
- No arbitrary code from registry strings.
- No paid action without confirmation.
- No canonical state change without Apply.

### Migration

- Historical project loads without run records.
- Existing `motion_prompt` compiles in compatibility mode.
- Recipe v1 remains reproducible after v2.
- In-flight jobs and saved Demand Research/Audience records survive navigation changes.

## 14. Observability

A run inspector shows:

- capability/version and resolver reason;
- input/knowledge digests;
- agent calls and owned decisions;
- lessons/checks;
- validation/waivers;
- approval;
- executor/provider/cost;
- output/take/job IDs;
- superseding run.

Do not store secrets or hidden reasoning. Store decisions, sources, typed artifacts, tool results, and concise rationales.

## 15. Architecture acceptance

- Registry drives at least one production capability.
- Invalid entries fail before execution.
- Runs have reproducible input/knowledge digests.
- Seats can draft without canonical write access.
- Approval controls canonical changes and paid execution.
- Video prompt exposes ownership and deterministic compilation.
- One KB recipe is versioned and project-pinned.
- Demand Research emits a typed downstream artifact.
- `SYSTEM-MAP.md` derives its capability table from registry data.
- Existing projects, jobs, prompts, and edits remain compatible.

## 16. First review decisions

Before coding, Claude should determine:

1. Which existing loader/cache/write helpers should own registry and run files.
2. Which prompt path is safest for byte-equivalent migration.
3. Whether run records live per project or in a shared append-only index plus pointers.
4. Which 震撼/fight effect has the most stable executor and fixture.
5. Which exact AGE-370 code ships first as the spend-safety patch.

Then implement Milestone 0 and a narrow Milestone 1. Do not begin with navigation or broad script refactoring.

