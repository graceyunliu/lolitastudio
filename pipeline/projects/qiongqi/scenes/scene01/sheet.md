# QIONGQI scene sheet 01: the alley confrontation (shots 01 to 08)

Drafted 2026-11-16 from claude/scene-sheet-method.md, Ivy's script and Shot List.docx. Extended the same day from shots 03 to 08 to start at shot 01, so the whole opening shares one layout. Same day fix: Man 3 now starts on the north side and steps in on Ivy's north side in shot 08 (the first version had him on the south side, which put him screen-right of Ivy from camera C). Status: layout decisions settled by Grace on 2026-11-16; the master frame has not been generated yet; feelings per shot still to be filled in by Grace. Visual version: https://claude.ai/artifact/KZ3tKEURpzEbF8pdcDdAcE

## Decisions
1. Man 1 speaks first (follows the script and Ivy's file names, not the draft). Settled.
2. Characters are photoreal; the master frame prompt asks for a photoreal live-action look. Settled.
3. Feelings per shot: still open, Grace fills in later (empty column in the page).
4. Man 1 throws the first punch, shown only as a taped fist. Settled.
5. Shard: left hand holds it, she slices her right palm, left hand stays clean to stroke Qiongqi. Settled. It fits shot 08, where Man 3 holds her hair from the north and her free hand is her left (near camera C).

## Top-down layout (north = street end with neon bar, south = camera side)
- Ivy ends up seated against the EAST wall (right side looking north, lantern wall), facing west. Eyepatch is over her right eye. In shot 01 she stands about 1 m from that wall and the punch drives her into it.
- Man 1 (bald, leather) stands over her, about 1 m away, after stepping forward from about 1.5 m west of her in shot 01. Man 3 (heavy-set, beanie, vest) is north of him, toward the street, and steps in on Ivy's north side to grab her hair in shot 08. Man 2 (blond, flannel) is south of Man 1 and never moves.
- Dumpster on the west wall, caged lantern and steam grate on the east wall.
- Camera spots, all south of the Ivy to Man 1 line: A overhead above the south end (03, 09); B low south-east looking at the men (04, 05, 06); C low south-west looking at Ivy (01, 02, 07, 08); D low south end looking north (master frame); P Ivy's own view from the wall, low, looking up the alley (02-2).
- Screen direction in every shot: Ivy right, men left. There is more than one line of action in the scene (Ivy and Man 1; Man 2 and Man 3 in 06; Ivy and Man 3 in 08; Ivy to the girl in 02-2). Keeping all cameras on the south side holds the rule because the men all stand on one side of Ivy.

## Shot table
| Shot | Spot | In frame | Looking at | Starts with | Ends with |
|---|---|---|---|---|---|
| 01 | C | Ivy's face right of center; a taped fist enters from the left edge, nothing else | Ivy looks left at the fist | Ivy standing about 1 m from the east wall, hands at sides | Fist lands, head snaps right toward the wall |
| 02 | C | Ivy right of center, brick wall right behind her | Right and down, then left and up at the men | Mid-fall, shoulders meeting the wall | Sliding down the wall, head lifting, blood at mouth, visible (left) eye on the men |
| 02-2 | P | Man 1 at left edge and Man 3 at center as dark out-of-focus silhouettes; girl small and far, right of Man 3 | Ivy's view up the alley; men face camera, backlit | Girl partway up the alley, running | Girl reaches the lit street and vanishes into the crowd; men have not moved |
| 03 | A | All four; Ivy right edge, Man 1 nearest her, Man 3 upper left, Man 2 lower left | Men look right at Ivy; Ivy looks left at Man 1 | Ivy half seated against wall, bloody mouth; men standing, fists clenched | Same positions; Man 1 line off screen |
| 04 | B | Man 1 alone, center left | Right and down at Ivy | Standing over her, fists clenched | Head tips down on "play hero" |
| 05 | B | Man 2 alone, center | Right and down at Ivy | Hands loose, grin on | Grin held after line |
| 06 | B | Man 3 right, Man 2 left | Each other, then right at Ivy | Both facing Ivy | Both laughing |
| 07 | C | Ivy alone, right of center | Left and up at Man 1 | Right thumb wiping blood at mouth | Hand drops, eye on Man 1, "hobby" line. Visible eye is her left; eyepatch on far side |
| 08 | C | Ivy right; Man 3 enters from the left, behind her, arm reaching down to her hair | Ivy at Man 1, then up | Facing left, hands low | Head yanked up and back, Man 3 fist in hair; her left hand (near side) slides toward the pavement, low in frame |

Shot 09 reuses spot A and the approved shot 03 frame. After shot 08: Man 3 on Ivy's north side holding her hair, Man 1 steps toward her, Man 2 stays at the south.

## Continuity and generation notes
- The master frame shows the scene at shot 03. Shots 01 and 02 start with Ivy standing and Man 1 farther back, so they need their own start frame, made from the master by image edit moving only those two figures.
- Every start frame comes from the approved master by image edit, never a fresh text-only still.
- Generate in three groups, one setup each: 01, 02, 02-2; then 03 to 06; then 07, 08. Use multi-shot mode per group if the model has one.
- Risks: Man 3 is behind Ivy from camera C in 08 and must reach over her head, so the model may drop the hair grip (fix with a performance reference); Man 1 and Man 3 are silhouettes in 02-2 and can lose faces and clothes unless the start frame carries them; keep Man 2 and Man 3 distinct in 06.
- Before approving a sheet, every left/right and in-frame claim in the table was checked against the sketch coordinates with a small script (all nine rows pass). Re-run it whenever a position or camera changes, not just the rows that changed.

## Master frame prompt (spot D, attach alleyway.jpeg, Ivy.png, man1 to man3.jpeg)
Photoreal live-action cinematic wide shot, 16:9. Camera at the south end of a narrow New Orleans back alley, about 1.2 m above the ground, looking north along the alley toward a neon-lit bar entrance and carnival street at the far end. Night, light rain, wet cobblestones with purple, magenta and blue neon reflections. Brick walls on both sides with wrought-iron balconies overhead. A dumpster against the left wall. A caged lantern on the right wall casts a small pool of warm light. Steam rises from a grate near the right wall. Match the alley in the alleyway reference.

Four people stand in the middle of the alley, lit by the neon and the lantern. Nobody else is in the alley.

IVY (Ivy reference): a petite Chinese woman, 27, visibly smaller than all three men. Shoulder-length purple hair, black eyepatch over her right eye, dark eyeliner, small piercings, black varsity jacket with cream stripes and pink floral embroidery, taupe cargo pants, black lace-up boots. She is half collapsed on the wet ground against the RIGHT brick wall, legs out in front, facing left, face in three-quarter view so the eyepatch and her other eye can be read. Blood at the corner of her mouth. Her head is lifted and she looks left at the men.

THREE MEN stand to her left, all facing right toward Ivy, in profile or three-quarter view, fists loosely clenched, none of them looking at the camera.

MAN 1 (man1 reference), closest to Ivy, about 1 m from her, standing over her: bald, short beard, small scar over one eyebrow, brown distressed leather jacket over a black hoodie, silver chain, taped knuckles, dark jeans, work boots.

MAN 2 (man2 reference), left of Man 1 and nearer the camera: thin, messy blond hair, stubble, red flannel shirt over a stained white tank top, ripped grey jeans, dirty white sneakers, crooked grin.

MAN 3 (man3 reference), slightly left of Man 1 and further from the camera, toward the far end of the alley: heavy-set, black beard, black beanie with a short ponytail, black puffer vest over a grey sweater, black cargo pants, black boots, laughing.

Keep the mood grounded. No glow, no creature, no symbols, no smoke except the steam grate. No text, no watermark.

## Approve the frame when
Ivy right, against wall, facing left, smallest person; eyepatch over right eye; exactly three men on her left facing her; bald man closest; heavy-set man in the beanie further away than the blond man; dumpster left, lantern right, neon bar at far end.
