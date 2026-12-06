# Codex reconciliation of Claude capability inventory

Date: 2026-12-04. Source reviewed: `CLAUDE-CAPABILITY-INVENTORY-INPUT.md`.

## Accepted as current facts

- Studio is the primary harness, not the only execution surface. Dreamina browser work, ChatGPT image work, Claude project chats and external editors can bypass it.
- The prompt gate validates an author's attestation. It does not prove a fresh read or inject the required knowledge.
- The current required-source set is Seedance-oriented and is not a valid universal model pack.
- The four formal upstream skills exist outside `lolitagc`; the earlier “not found” blocker is obsolete.
- Four Claude-side production skills also affect the system and must be included in instruction reconciliation.
- External finishing and direct learning promotion are real un-gated paths.

## Registry decision

`rules/capabilities.yaml` is now the canonical inventory. It includes implemented, partial, external and proposed rows. `docs/SYSTEM-MAP.md` is generated from it and is only the human-readable view.

The inventory records known bypasses. A proposed row is not a claim that code exists.

## Recommended delivery order

1. Finish the capability and artifact inventory across the complete Studio lifecycle.
2. Build task-specific knowledge packs and resolve the card/skill/KB conflicts.
3. Build one shared Studio capability-task runtime: assign, equip, execute, validate, apply, log, report and advance NEXT.
4. Pilot that runtime with group-prompt production, including cross-role inputs and one coherent final author.
5. Bring demand, idea, script and storyboard capabilities into the same runtime so projects originate in Studio.
6. Add reusable review and human-approved learning promotion.
7. Simplify the UI around Develop, Plan, Make, Finish and Learn after the workflow works.

`import_browser_take` is a compatibility fallback for legacy or exceptional outside work. It is not a primary architecture milestone.

## Decisions still owned by Grace

- External work may remain importable for legacy projects and exceptions; it is not the default production path.
- Should all canonical learning changes require an approval proposal? Recommended: yes; raw evidence may be filed without approval.
- Which idea store is canonical? Recommended: extend `pipeline/ideas.yaml` and retire the second live slate.
- Should Room remain a discussion/proposal surface? Recommended: yes; do not expand it into the production harness.
- Waiver authority. Recommended: Grace only, recorded in project state with reason and scope.

## Not merged as settled truth

- Exact ownership labels for capabilities that do not yet exist.
- Mandatory review policy for every format.
- Packaging details for external formal skills.
- Any claim based on files Claude explicitly listed as unread.

Those remain product decisions or implementation discovery, not architecture facts.

## Corrected product diagnosis

The main failure is not that Studio cannot discover externally generated files. Studio cannot yet reliably perform the whole production process, so Grace defaults to Claude and provider websites.

The target is for demand, scripting, Room decisions, prompt generation, stills, video, editing, review and learning to run as Studio-owned capability tasks. Models and scripts remain interchangeable executors behind that boundary.
