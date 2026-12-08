# Emotion vocabulary: load only the entries a task needs (code ask, 2026-12-07)

For the Studio (pipeline) chat. Nothing here is built. Written from a creative chat after Grace's rule (Dec 7): knowledge only counts once it is mapped to the seats and gates that use it.

## Where it stands
- `kb/story/emotions.md` (情感词库) is one growing vocabulary: one `##` entry per feeling, same fields in every entry. Grace may add a hundred terms over time.
- Mapped today without code: in the packs `source_development`, `story_review`, `script_development`, `prompt_direction`, `edit_planning` (and `edit_review`, which extends it) and `release` (`rules/knowledge-packs.yaml`) the kb/README gate table, and the Showrunner, Copywriter and Creative director cards.
- Gap: packs load the whole file. Fine while it is small (8 entries, about 6 KB); at a hundred entries every story and release task carries all of it.

## Asks
1. **Entry-level retrieval.** `bin/knowledge_retrieval.py` indexes `kb/story/emotions.md` entry by entry (split on `## `), as library `story_vocab`, so a query returns single entries.
2. **Triggers decide what loads.** Every entry now opens with a `Trigger:` line. Match it against a beat's feeling, a shot's `emotion` and `set` (images such as 雪 are triggered by the set), the script's lines and the caption draft. Then: 2. **Shot emotion field draws from it.** When a shot's `emotion` in `shots.yaml` (or a beat's feeling in `structure/beat-map.md`) names a word that has an entry, the task gets that entry. Unknown words are allowed and listed as candidates for the vocabulary, not rejected.
3. **Packs switch from the whole file to the named entries** once 1 and 2 exist (Lead engineer, Dec 7: before about 40 entries).
4. Lifecycle: the `vocab:emotions` record exists (added Dec 7 with Grace's yes; pilot raised to 11). Count a use when an approved artifact cites an entry.

## Done when
A story review for a project whose beats name 遗恨 and 爱恨交织 loads those two entries and not the rest, and the job record says which entries were used.

## Story directions (Dec 7, Grace's use case)
When Grace has only an idea, `develop_source` (Showrunner, `bin/capability_runner.py` `run_preproduction`) proposes two or three directions. It gets the `source_development` pack (now: showrunner card, `story/structure.md`, `story/emotions.md`) plus up to nine `library_candidates` from `knowledge_retrieval.retrieve()`, matched by word overlap with `project.yaml` and `source/idea.md` / `story.md`. Each direction must cite at least three candidates across two libraries, and only candidates may be cited.
- Today the searched libraries are `kb/story/concepts`, `kb/guzhuang/cards`, `kb/shenmei/cards` and `kb/craft` (minus `sources/`). The story vocabulary is not searched, so it can shape a direction but cannot be cited, and reference source notes never reach this step.
- Ask: index `kb/story/emotions.md` entry by entry as part of the `story` library (each `##` entry its own row, its Trigger line as tags), so an idea that mentions 孤独 or 雪 pulls that entry as a citable candidate. Then the whole file can leave the `source_development` pack.

## Edit (added Dec 7, 04:00)

The Editor sets pace, cuts, holds and line speed late, so the feeling must reach the edit (Grace). `edit_planning` now loads the whole vocabulary; `kb/craft/editing.md` section 0 step 3 says to read the beat map's feeling entry before choosing tempo. With entry-level retrieval (ask 1 and 2), the edit should load only the entries named in `structure/beat-map.md` and the shots' `emotion` fields.
