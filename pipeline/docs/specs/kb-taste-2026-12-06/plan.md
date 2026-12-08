# AGE-389 implementation plan

Reconciled against the live repository on 2026-12-07.

## Outcome

Studio should turn a small idea into grounded creative options, remember which knowledge survived production, and propose maintenance without silently changing Grace's taste.

## What was already true

- Knowledge packs provide a bounded core and are checked for missing paths and size.
- Concept cards live in `kb/story/concepts/` with stable metadata and shape checks.
- The learning lifecycle distinguishes candidate, library, core and retired knowledge; every transition requires approval.
- Git covers both `pipeline/` and `kb/`.

## Delivered slices

1. **Taste-native directions** (`70af433`). The Showrunner receives a small core plus retrieved library candidates and returns two or three cited directions. Grace chooses or remixes one; Studio saves the brief and structured provenance.
2. **Attributable feedback** (`b7e0ac3`). Selection, downstream survival and release append durable evidence. Loading a file is not counted as use.
3. **Reusable concept cards** (`e4b715e`, AGE-390). Story concepts use one flat, validated card format.

## Remaining slice

4. **Weekly knowledge health.** A read-only report must show used and unused library files, duplicate content, each core pack's byte budget, and conservative promotion/demotion proposals. It must never edit canonical knowledge. Proof: a fixture with two projects produces stable counts, flags an unused file and duplicate, reports pack size, and proposes changes only from attributable evidence.

## Deliberate limits

- Retrieval stays deterministic and local; no embeddings service.
- Approval is evidence, not proof of causality.
- Tags are enforced for concept cards first. Other libraries can adopt shared tags incrementally rather than requiring a risky bulk rewrite.
- Studio refreshes the report automatically when its seven-day cache expires. The Story page shows only a compact summary; evidence stays behind the review action.
