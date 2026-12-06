# Desert duel prompt v2: Seedance engineer review (baojun, Dec 4 2026)

Grace, 05:51: "use /lolitagc-production-process to create a next version of this duel prompt". v1 (`structure/duel-prompt-v1.txt`, take G02) was written without the engineer card (L082). This is the card's five sources and the 'Before sending' list, run on v1, and what changed in v2 (`structure/duel-prompt-v2.txt`).

## The five sources

| Source | Read | Found | Change in v2 |
|---|---|---|---|
| 1. The shot | shots.yaml, scenes.yaml, beat-map.md | **Missing for the duel.** The duel has no rows, no blocking and no beat map; the baojun plan gate was waived for the dragon test only. | Sides, eyelines and anchors written per beat in the prompt instead. Gap stays open (see below). |
| 2. Characters | bibles/costume-directions-v2.md, masters/ (4 sheets) | Official masters win over the bible: her belt is brown leather on the sheet (bible says crescent plaques), moon phases sit on the shoulders, hem has a 卷云 band; his half bun with a jade pin, grey sash, red-brown gourd, green jade pendant. Her master draws the sabre almost straight and small. Both face sheets exist and show a hard, frowning expression; v1 sent neither. | Costume lines matched to the sheets. Face sheets back in as 图片2 and 图片4. Sabre cropped off her sheet (`luna_master_sheet_v9_nosabre.png`), a curved sabre sheet as 图片5. |
| 3. Look | project.yaml style (null), palette from costume v2 (青金蓝 #2C4F8E, 月白, 云灰), his 灰绿 | No style block for baojun; colours held. | Added a light line: cold moonlight from deep in frame as a back light, rim on both. |
| 4. Model | seedance-prompting.md, models.yaml, lgc.py status lessons | **L071: slow motion, freezes and ramps are done in the edit, never asked of the model.** v1 asked for two "时间几乎静止" beats and "一帧闪白" (a micro-timing the model ignores). The take froze both faces in place, which is why the time-stops held flat faces. Also: the G01 review found beats with words only keep the action but not the picked angle. | Both time-stops rewritten as normal-speed close-ups with the face change inside them (eyes snap wide, jaw sets); the freeze and white frame are made in the edit (v3 cut proved it). "不要慢动作" added; the TimeRamp slow half dropped from the rhythm line. |
| 5. What broke before | takes.csv G01 and G02, take1 review, fight-prompts test logs | G01: 李白 briefly on her side (26.0 s). G02: sabre straight in close-ups, she flew over him at 9.9 s, the ring whited out the frame, faces flat. | "谁都不越过对方"; the dodge beat keeps her on the left and stops him in front of her; her leap in beat 4 stays on his left; rings written as translucent and not filling the frame; faces written as physical action in every face beat. |

## Before sending (seedance-prompting.md)

- [x] 9:16, sides and facing in every beat (L064, L066)
- [x] One camera move per beat, camera first, with its anchor (L074)
- [ ] Cost against the cap: 20 s at about 29 credits a second now (580 last time). The project's $15 cap has $2.21 spent; fine. Not run until Grace says go.
- [x] Five sources (this file) (L082)
- [x] Every eyeline written, nobody to camera (L079)
- [x] Weapon shapes every time; no scabbards (L080)
- [x] References: only images to copy whole. Her sheet without the straight sabre; the sabre sheet must be checked before it goes in (L078)
- [x] No swaps inside a clip; the dodge stops in front of her (L081)
- [x] Every move has a reason (L077): she attacks, he is pushed back, he reads her foot, uses the push to drag and lift, goes under her slash, she blocks at the chest, his combo lifts her, she uses the lift to leap

## Still open

- The duel is not in shots.yaml or scenes.yaml (source 1). Either Grace waives plan for the duel test as she did for the dragon test, or it gets rows and blocking first.
- 图片5 does not exist yet: run the ChatGPT card `bibles/luna-sabre-ref-chatgpt-card.txt`, then the stills check on it. Without it, send only 图片1 to 图片4 and delete the 图片5 sentence and "图片5那把" from the prompt.
- Untested in v2: faces written as action, the translucent ring line, the shorter rhythm line.
