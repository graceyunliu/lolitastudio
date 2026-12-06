# 古装审美 knowledge base (lolitagc)

A growing reference for ancient-Chinese costume and styling, built from posts Grace saves (小红书, Douyin, Pinterest, dramas, museums) and from lessons in her own productions. It feeds character bibles, costume prompts and QC.

## Layout

| Path | What goes there |
|---|---|
| `sources/` | Raw screenshots, named `YYYYMMDD_account_topic_NN.png`. Never edited. |
| `cards/` | One card per source post: who, where, engagement, format, and every item extracted in structured form. |
| `vocab.md` | The term bank: garments, accessories, hairstyles, colors, fabrics, crafts. Chinese, English, period, what it signals, how to say it in an English prompt. |
| `formulas.md` | Reusable patterns: how a look is built, how a format is laid out, how to prompt it. |
| `eras.md` | Hard rules per period (Chu-Han, Tang so far): feel, colors, costume, what never appears, casting, references. |
| `architecture.md` | Cities and buildings per era, and how to keep a city from tiling (tiling words, single named landmarks) |
| `lore/` | Moved Dec 6 2026: myth and story concept cards now live in `../story/concepts/` (穷奇 included). |
| `accounts/` | One page per creator Grace follows closely: what's been captured, engagement, what they do well, what's still missing. |
| `lessons.md` | What actually happened in Grace's productions (costume, hair, color, props). The feedback loop. |

Camera, lighting, prompting, styles, POV and text overlays live next door in `../craft/`. Palettes, artists and poster templates (taste that isn't costume) live in `../shenmei/`.

## Rules

1. A new source gets a card first. Then any new term goes into `vocab.md`, and any new pattern into `formulas.md`.
2. Tag every look with `historicity`: `period` (matches a real dynasty), `stylized` (古风, mixes eras; most 小红书 content) or `fantasy` (仙侠, invented).
3. Record engagement (likes / saves / comments) and the date seen. A high save-to-like ratio means people treat it as reference material.
4. Lessons come from real productions only, with the project name and what changed.
5. For historical projects, `stylized` items are inspiration, not evidence. Check against period sources before using them.

## Filing bar (2026-11-27)

File only what is new. Each post is triaged before writing:
- **New:** adds terms, a pattern, a palette, a technique or a format we lack. Full card and file updates.
- **Confirms:** mostly repeats what is filed. Keep the images and add the card name to the matching `From:` line; no new card or section.
- **Skip:** off-topic, low quality, or nothing to learn. Not filed.

Never repeat a term or list item that already exists, and file new items under their topic, not in dated sections at the end. Duplicates found later go to `kb/_to_delete/`.
