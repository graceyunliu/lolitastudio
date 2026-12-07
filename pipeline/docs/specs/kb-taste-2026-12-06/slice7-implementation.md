# Slice 7 implementation: supervised taste feedback

Studio now records taste evidence at the decision boundary rather than asking an agent to reconstruct it later.

`learning/knowledge-feedback.jsonl` contains append-only events for the selected story sources, their survival through approved downstream preproduction artifacts, and release. Retrieval, loading, and unselected alternatives do not count as evidence. Duplicate retries do not create duplicate events.

The Story page exposes only a compact, collapsed Creative memory summary: how many sources were chosen and how many production stages carried them forward. The canonical paths remain available inside the disclosure for audit without becoming another text wall.

When a released project asks the Asset Librarian for a learning proposal, Studio supplies the project ledger plus relevant cross-project counts. The model may propose a change, but cannot edit the KB. Canonical changes still require the existing second approval and produce a promotion receipt.

Deliberate limit: Slice 7 measures selection and survival, not aesthetic causality. An approved result is evidence that a source was useful in that production, not proof that the source alone caused success. Rejection evidence remains conservative until Studio has an explicit, attributable “this source caused the problem” action.
