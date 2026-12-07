# Slice 6 implementation: taste-native source development

Studio now treats the core pack and creative libraries differently. The Showrunner always receives the small `source_development` core, while `knowledge_retrieval.py` deterministically searches the existing story, guzhuang, shenmei and craft libraries from the project seed. It supplies at most nine fingerprinted candidates and deliberately includes multiple libraries before filling by relevance.

`develop_source` must return two or three materially different directions. Every direction must cite at least three supplied files across at least two libraries and explain their use. Anything not grounded in those citations is listed under `invented`. Studio validates that contract before showing the result.

The review workspace presents directions as comparable cards rather than raw JSON. Grace can inspect what each option borrowed and invented, read the full direction, choose it, and optionally add a remix note. Selection writes:

- `source/source-brief.md`: the chosen canonical direction;
- `source/source-provenance.yaml`: supplied candidates, actually used citations, inventions, selection and remix note.

The new selection endpoint is registered in `studio_preproduction_routes.py` through `studio_routes.py`; it is not another branch in the legacy `ui.py` route monolith. Further preproduction endpoints can migrate through the same registry.

Current deliberate limits: retrieval is local token/tag scoring, not embeddings; it does not rewrite existing KB cards; a remix note modifies the selected direction rather than commissioning another model turn. Usage aggregation belongs to Slice 7.
