# Linear reconciliation against Studio capability architecture

Reviewed 2026-12-04 from the live Linear issue descriptions and the current code/history. This document records recommended board changes; it does not change Linear.

## Stale or obsolete as written

| Issue | Current board wording/status | Reconciliation |
|---|---|---|
| AGE-369 | In Progress; description says “not started” | Stale. The recipe, planner/engine behavior and tests were substantially built. Narrow to remaining acceptance against current cuts, then close or split only demonstrated defects. |
| AGE-370 | Backlog; “Bible wiring … not started,” including wrong-project spend | Stale and mixed. The spend binding shipped and has tests. Close that portion. Move remaining Bible/group-context work under knowledge packs and the group-prompt capability; do not preserve the old combined ticket. |
| AGE-371 | In Progress; description says “not started” | Stale. Fight maps, wiring, edit behavior and tests exist. Replace with a remaining acceptance list based on current failures, not the original implementation spec. |
| AGE-377 | Todo walkthrough of two prototypes | Partly obsolete. AGE-368 is canceled and Demand Research replaced that flow. Keep only a current auto-edit review walkthrough if still useful; remove the audience-prototype half. |
| AGE-378 | Todo SIG-002 link for old Audience Check trust test | Obsolete as a standalone workflow ticket. If the benchmark still matters, move it under Demand Research acceptance with the preserved fixture/evidence contract. |
| AGE-380 | In Progress; build no-paste ChatGPT stills runner | Mostly implemented in `stills_codex.py`, `stillsjob.py`, Studio routes and job recovery. Rewrite as current acceptance/defect verification, not a greenfield feature. |
| AGE-382 | In Progress; build standalone Demand Research workspace | Mostly implemented. The workspace, durable studies, capped collection, saved reports, follow-ups and idea handoff exist. Retain only unmet acceptance and live verification. |
| AGE-385 | In Progress; enable TikTok | Substantially implemented with reservations, recovery and tests. Narrow to approved live acceptance and any observed defect. |
| AGE-386 | In Progress; add Instagram | Do not claim complete from code history alone. Keep as provider-specific acceptance, but subordinate it to `demand_study`; it is not a separate product architecture. |
| AGE-387 | In Progress; migration/navigation | Finish the saved-report migration and compatibility contract as written. Do not make it wait for a broad navigation redesign. |

AGE-368 is already canceled and should stay canceled. AGE-379 is housekeeping rather than architecture; keep or close based on whether the named files/jobs still exist. AGE-381 remains a valid Plan-stage executor, but it should register as a capability runner/output rather than create a parallel workflow.

## Keep, but place under the new architecture

- AGE-367 is the first reusable `review_pass` implementation. Reconcile existing code with the current design and use the pattern for prompts, scripts, storyboards, stills and cuts.
- AGE-381 produces previs artifacts for `plan_shots` and still generation; it does not own planning state.
- Demand provider tickets AGE-385 and AGE-386 are executors behind `demand_study`.

## New parent initiative/work packages

1. **Studio capability-task runtime**: assignment, scoped authority, knowledge resolution, structured artifact, validation, approval, logging and NEXT advancement.
2. **Knowledge-pack routing**: exact task context, conditional model/module sources, version/digest evidence and conflict removal across cards/skills/KB.
3. **Studio-native Develop and Plan**: demand, idea, source, script, storyboard, bibles, groups and shots as connected capabilities.
4. **Studio-native Make and Finish**: prompt, stills, video, review, edit and release through the same task boundary.
5. **Learning promotion**: evidence-backed retrospective proposals with Grace approval before canonical KB/rule/card changes.
6. **Product simplification**: Develop, Plan, Make, Finish and Learn after the underlying capabilities work.

## Board rule going forward

A provider, script or UI should not be tracked as if it were the workflow. Tickets should name the capability and artifact they complete, then list the executor underneath. This prevents separate “Claude,” “ChatGPT,” “Dreamina,” and script tickets from recreating the fragmentation this architecture is removing.
