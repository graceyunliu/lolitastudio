# Demand Research in Studio

Design proposal, Dec 1, 2026. Grace asked to replace idea-card Audience Check as the primary demand workflow and give research its own place. See the [technical specification](tech-spec.md).

## Entry

Demand Research sits in Studio's app-wide navigation beside Projects. Video Ideas is a section within Projects. Demand Research opens with no project selected. The main view has a brief field, a research button, and recent reports. An existing idea can prefill the brief. Research outcomes can be linked to an idea or saved as a new idea. Starting a production project stays a separate decision.

## One study

1. Write the idea in natural language. Studio proposes questions and search terms in English and Mandarin based on the brief. TikTok keyword search and Instagram hashtags or selected accounts use separate platform-specific inputs.
2. Review the proposed searches, date window, sample cap, and provider cost limit on one screen. The primary action approves collection at the stated limit. Keep the query editable. For the initial trial, cap discovery at 15 posts per platform and sample comments from a smaller set across distinct creators. Size limits are ceilings.
3. Show progress in the same workspace. Save each successful source, its collection date, and its sampling limits. A partial result can still be read and must say which platform or query failed. Analysis retries use the saved sample, with collection requiring its own approval.
4. Show evidence for the idea, evidence against it or gaps, and one test. Show supporting post and creator counts computed in Studio, with links to source posts and specific anonymized comment excerpts. Treat a high-like edit as evidence about what the post shows. Require explicit requests or reactions to infer interest in the premise. Use a comparable earlier collection before describing a pattern as growing.
5. Ask follow-up questions of the same saved sample without another Apify pull. Record the scope and estimated Anthropic usage on each reading. Changes to evidence and their impact on the recommendation belong in the report.

## Migration

Route new research through Demand Research when the end-to-end workflow is available. Existing one-post Audience Check results, evidence, spending records, and tests already attached to projects remain readable through report history and existing links. A one-post reading may be useful as a focused mode inside the workspace. Avoid two competing primary actions on idea cards.

## Implementation boundaries

Studio manages collection, normalization, deduplication, sample tracking, and cost approvals. It sends only numbered evidence and the research brief to the Anthropic Messages API. Studio recomputes counts and checks cited rows. Apify collection and Anthropic analysis have separate spending limits. Use the existing capped-job and saved-reading patterns where they fit. Provider keys are entered locally.

## Acceptance

From Studio with no project selected, a user can open Demand Research, paste a freeform idea, approve one bounded collection, leave and return to a saved brief, inspect what backs a claim, and ask a follow-up with no additional collection. Tests use fixture datasets and a stand-in analysis result. Existing Audience Check links and saved data remain accessible. Cross-review the workspace with UX and Product Design before changing live navigation.
