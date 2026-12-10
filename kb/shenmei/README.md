# 审美 knowledge base (lolitagc)

Grace's taste that is not costume: color palettes, artists and illustration styles, object and poster aesthetics. Built from posts she saves. It feeds grading, palette choices in prompts, style references for films, and thumbnail and carousel design.

Costume, eras, sets and lore live in `../guzhuang/`. How to make shots (camera, prompting, style libraries) lives in `../craft/`.

| Path | What goes there |
|---|---|
| `sources/` | Raw screenshots, named `YYYYMMDD_account_topic_NN.png`. Never edited. |
| `cards/` | One card per source post, same format as guzhuang cards. |
| `palettes.md` | Named palettes with hex codes, what mood each gives, and where it fits (grade, costume, thumbnail). |
| `artists.md` | Artists and illustration styles: what to borrow, prompt phrasing, which project it fits. |
| `templates.md` | Reusable image-prompt templates (poster, four-view character sheet, 动物系脸型 casting sheet for modern characters). |
| `prompts/` | Full prompt libraries captured from accounts, verbatim. |
| `accounts/` | One page per creator Grace follows closely. |

## Rules

1. A new source gets a card first, then palettes, artists or templates get updated with a `From:` card name.
2. Copy hex codes exactly as posted. Mark any read off a small image as `(read from image)`.
3. Name an artist only as a reference for mood, light, color and texture. Prompts describe those qualities; they never ask a model to copy a living artist's work.
4. When a palette or style is actually used in a production, add one line under it: date, project, result.

## Filing bar (2026-11-27)

File only what is new. Each post is triaged before writing:
- **New:** adds terms, a pattern, a palette, a technique or a format we lack. Full card and file updates.
- **Confirms:** mostly repeats what is filed. Keep the images and add the card name to the matching `From:` line; no new card or section.
- **Skip:** off-topic, low quality, or nothing to learn. Not filed.

Never repeat a term or list item that already exists, and file new items under their topic, not in dated sections at the end. Duplicates found later go to `kb/_to_delete/`.
- `songs.md`: Grace's favorite TikTok songs, for proposing a music video's song at the source gate.
