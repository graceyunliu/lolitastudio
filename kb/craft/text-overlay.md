---
library_setting: any
---

# Text on screen

## Video captions (魏娆 / 替嫁第一日 spec, EXP-002, 2026-11-06)

- Chinese: 思源宋体 SemiBold 60 px. English: Source Serif 4 Regular 38 px (the Latin companion of 思源宋体; 霞鹜文楷 reads too cute for tension).
- White text, 2 px black outline at 55%, plus drop shadow.
- Chinese ≤ 16 characters per line; English ≤ 44 characters; never three lines.
- TikTok: bottom of caption block at y = 1450 (1080×1920), keep 140 px clear on the right for the UI. 小红书: y = 1600.
- Burn in with ASS via a script; overlay a TikTok UI mask PNG in QC so no caption touches the interface.
- A hook line on the first frame needs about 2.5 s for 9 English words.
- English in present tense; give each line its own timing and land it on the action it describes.

## Carousel text (from an OpenClaw TikTok case study, shared 2026-11-10)

- Font size = 6.5% of image height.
- Text block about 30% down from the top.
- Break lines by hand every 4 to 6 words.
- Images 1024×1536. One detailed scene description shared by all six images, changing only what must change, so the set reads as one place.
- Narrative order: hook → problem → discovery → change 1 → change 2 → call to action.
- The study reported carousels getting 2.9× the comments, 1.9× likes and 2.6× shares of videos on TikTok (their claim, not verified).

## Costume sheet labels

For costume design sheets (see `../guzhuang/formulas.md`, F1): generate the garment with no text, then render the calligraphy title, swatches and leader-line labels from an HTML template so Chinese text is always exact.

## YouTube Shorts: opening text (fantasy romance study, Grace's picks Dec 19)

YouTube only until another platform tests it (Platform scope, `../README.md`). Who uses it: Editor and Copywriter at the edit and release gates, with the openings in `../story/structure.md` (Voiceover openings, Shorts openings). Inferences from one search until our own posts test them.

- **Text that contradicts the picture.** Three or four words, in caps, that say the opposite of what the face shows ("I HATE HER" over his adoring look). The gap is the hook. Short loops (8 s) carry it.
- **A question pinned for the whole Short.** One question in a box at the top, on screen from frame 1 to the end; dialogue lines appear under it. Keep the faces below it.
- **A word-by-word reveal on a reaction close-up.** Large serif, upper third, one dialogue line at a time ("HE'S A KING?"). Count reading time from the moment the line is complete.
- **Her first-person situation line.** One captioned sentence of her voice that states the premise, then cut to the past.
- **Not ours:** the big white text in a black box, bottom left, is the look of the male/male channels that fill #fantasyromance; the man-and-woman hits barely use it.
- Our hook text already follows these: the ink-column style and the rules above about faces, hands and reading time still apply.
Source: `sources/20261219_yt-fantasy-romance-shorts.md`.
