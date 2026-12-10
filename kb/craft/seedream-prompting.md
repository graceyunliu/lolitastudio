---
library_setting: any
---

# Seedream prompting

Sources: fal's Seedream 5 prompting guide, an aireiter Seedream 5 Pro guide, a Reddit thread on camera angles, Dreamina's camera-angle page (makeathon chat, 2026-11-10), plus lessons from the 魏娆 and EXP-003 productions. Seedream is prompted differently from Claude or Midjourney.

## Structure

- Natural sentences in a fixed order: subject → setting → style → lighting → technical details.
- Under about 200 words. Skip quality boosters ("8K, masterpiece").
- No negative prompt. Write negatives positively ("overcast, no sunlight"; "a bamboo-shaft oil-paper umbrella with split-bamboo ribs" instead of "no modern umbrella").
- Chinese prompts work well, often better for Chinese subjects (即梦 especially).
- Text in images: put the exact words in quotes (`logo patch reading "QQ"`) or the model invents symbols. For Chinese characters, generate without text and add it afterward (edit pass or HTML overlay).

## Editing and references

- Say what changes and what stays; describe the end result, not the steps ("Keep the same car model and angle").
- Number each reference and give it one job: "Reference image 1 controls identity and costume; Reference image 2 controls set and light." Upload in the same order the prompt names them (Figure 1, Figure 2…).
- "Change only…" phrasing. One fix per pass; repeated edits degrade the image.
- Masters first: generate a hard subject (a creature, a face) alone as a master, then pass it in as a reference for the full composition.

## New angles of an existing scene

- Spell out camera geometry, not just "reverse angle": camera position, height, which way it faces, the lens. Add a continuity block that forbids new props. "Rotate camera 180 degrees" sometimes helps.
- In Dreamina, upload with the + button and describe the shot and angle; Image 5.0 Lite returns four options.
- **Honest limit:** no guide shows a reliable true viewpoint rotation from one photo; one user said Seedream "won't even get close." Treat each angle as a new picture that borrows the place's look. Generate four, pick the best match, fix one thing at a time. For real geometry, use a 3D blockout or a phone reference (see `camera-paths-no-3d.md`).

## Full-body and character tips (即梦)

- Text alone gives a similar person, not the same one. Upload the original portrait as 参考图 and run the new prompt with it.
- Full-body shots lose face detail; upscale or run a face pass after.
- If feet get cropped: "shoes fully visible, empty space below her feet" (鞋子完整可见，脚下留白). Use 3:4 or 9:16, not square.
- 国漫 renders often age a teenager up; add "youthful face, slightly round cheeks" for that style only.

## Light consistency

Fix the main light's position at the image stage (e.g. left of frame, mid height) across every shot in a scene. Image-to-video won't move it.

## Dreamina free pass and action stills (长风谣 S09 test, Nov 30)

- Grace's Seedream 5.0 Flash pass (Nov 11 to Dec 11) is free only at **1.5K with the Unlimited switch on**; the cost line must read 0/image before you click. At 2K the same model costs 6 credits.
- Two people in one fighting pose is a weak spot: back to back came out as one in front of the other, legs tangled (an extra boot twice), a head cropped by the top edge, and a hilt still in his back scabbard while the jian is in his hand (two swords). It also turns people toward the camera, so action reads as a poster.
- Strong spot: the environment answering the hit (bamboo bending, snow pouring off the tops) and a clean render.
- For two-person action frames, or to match stills made in ChatGPT, ChatGPT did better on the same prompt. Use Seedream for environment variants and quick looks. Full comparison: `pipeline/projects/changfengyao/structure/S09-fight-draft-2026-11-30.md`.
