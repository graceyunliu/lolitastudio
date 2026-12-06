# Card check: 九尾狐 III ChatGPT cards vs Studio's blocked plan (2026-11-26)

Script supervisor, with the cinematographer's view on light and lenses. Grace's complaint: the ChatGPT stills "come out from all sorts of angles, I can't make sense of the action". This checks every card in the old kit (`source/jiuweihu3-chatgpt-kit.md`, written before Studio's blocking, now in `_to_delete/jiuweihu3-cardfix-2026-11-26/source/`) against Studio's plan: `shots.yaml` (framing, camera, composition, subject_action), `scenes.yaml` (scene `river_bend`, line him to hunters, every camera on the south side), the Layout lines in `structure/blocking-report.md` and the guides in `media/qc/blocking/`. Numbers below come from `bin/blocking.py` itself (`shot_layout`, `project`): u is the left-right position across the frame (-1 left edge, 0 center, +1 right edge; beyond 1 is out of frame). The rebuilt kit is `source/jiuweihu3-chatgpt-kit-v3.md`.

## Why the angles wander (the four known issues)

1. **Cards predate blocking: confirmed, with two corrections.** The old cards carry the beat sheet's screen direction (him left, hunters right, arrow right to left) but never say where the camera stands or which way anyone faces, so ChatGPT picks a new camera every time. Checked claims: S01 left third, confirmed (u -0.59; the old card never says left third, and S01_start_gpt1 came out centered). Hunters "facing camera" in S02 and S05, confirmed as three-quarter toward camera, aiming toward frame left (the old cards say only "aimed toward frame left"). S04 "running toward lens", partly: she runs mainly toward frame right and about 23 degrees toward the camera, so three-quarter toward us, not head-on. S07 "him side-on", rejected: Studio has him back to camera (his facing 60 degrees against a camera facing 42 degrees), which is what the old card and the plan already say ("his shoulder and the back of his head").
2. **ChatGPT gets no layout guide: confirmed.** The old kit attaches five images once (four turnarounds and the riverbank still) and nothing per shot except the start image for end shots. Studio's own `lgc.py prompts <shot>` attaches `S0N_view.png` for every shot; the kit never did.
3. **No sun in scenes.yaml: confirmed, and the location still makes it worse.** The cards placed the sun four different ways: "behind her at frame left" (P3-01), "just off frame left" (the grove), "low beyond the bend in the background" (the shelf, P3-03, P3-04, P3-08, P3-09 in shots.yaml) and "low above the ridges at the top" (P3-10). The attached riverbank still (`riverbank-eye-level-sunrise-v2.png`) has the sun in frame, center right, and is mirrored against our set (pine right, river left). "Beyond the bend" plus that picture gives ChatGPT the sun upper right, which is exactly Grace's P3-04. Fixed: one sun, see below.
4. **Geography repeated generically: confirmed.** Every shelf card says "the far bank / grove at frame right" and "the old pine at frame left / at the left edge". From Studio's cameras the hunters' grove is out of frame right in every shelf shot (u 2.9 to 13), and the old pine is out of frame left in every shot except the aerial (u -2.5 to -16; S10 -0.6). The river's near edge runs up the right half of the frame toward the bend in every shelf shot. v3 states each landmark per frame.

## The sun (one world position)

Added to `scenes.yaml` (scene `river_bend`) as `sun: {bearing: 95, elevation: low}` with a comment; backed up first. `blocking.py`, `images.py`, `ui.py` and `room.py` ignore unknown scene keys: `lgc.py blocking jiuweihu3` runs, the report comes out identical, and `lgc.py status` and `prompts` still run. Bearing uses the cameras' convention (0 east, 90 north): 95 degrees is up-river, over the bend, a little to the pine side. Elevation low, about 5 to 8 degrees above the ridge line. ("North" is the plan's drawing convention, not a real compass, so a dusk sun there is fine.)

Why 95: every camera faces between 42 and 90 degrees, so a sun up-river sits ahead of the camera on the LEFT in every shot, never right, never behind. At 95 it lands inside the 85mm frame at the left edge in S01 (sun behind her at frame left, as the plan wants) and off frame left in S02 (treetops rim-lit from the left). A bearing of about 75 would put S02 "just" off frame left but swing S01's sun to frame right, so S01 wins. Light that follows: warm rim on left-hand edges, fronts in soft shade lit by the sky and the river, shadows toward the lower right and toward camera.

| Shot | Camera facing, lens (half-width of frame) | Sun relative to the lens axis | Sun in that frame |
|---|---|---|---|
| S01 | 89, 85mm (6.8) | 6 left | in frame at the left edge, just behind her head |
| S02 | 49, 35mm (16.1) | 46 left | off frame left by 30: raking side light from the left |
| S03 | 71, 50mm (11.4) | 24 left | off frame left by 13 |
| S04 | 77, 50mm (11.4) | 18 left | just off frame left (7) |
| S05 | 73, 135mm (4.3) | 22 left | off frame left by 18 |
| S06 | 70, 28mm (19.9) | 25 left | just off frame left (5) |
| S07 | 42, 50mm (11.4) | 53 left | well off frame left (42): side light from the left |
| S08 | 71, 50mm (11.4) | 24 left | off frame left by 13 |
| S09 | 81, 50mm (11.4) | 14 left | just off frame left (3) |
| S10 start | 90, 35mm, tilted down 55 | 5 left | beyond the top edge (no horizon in frame), shadows toward the bottom |
| S10 end | same, tilted up as it rises | 5 left | in frame at the top, touching the ridge, a little left of center |

## Shot by shot

Columns: what the old card says, what Studio planned, verdict. "Studio" means shots.yaml plus the Layout line plus the camera setup geometry.

### P3-01 start (S01, c01_close)

| | Old card | Studio plan |
|---|---|---|
| Framing | close, eye level, 85mm, shallow DOF | CU mid-chest up, 85mm (frame is about 45 cm wide at her: a true close-up) |
| Camera | not stated | on the shelf about 2 m downstream of her, at kneeling height (1.0 m), looking straight up-river (89) |
| Who, where | "kneels, body angled toward frame right"; lower two thirds | her alone, LEFT third (u -0.59), lead room right; top third empty for the caption |
| Facing | head turning toward frame right | three-quarter, close to profile (83 degrees), looking toward frame right; her right side to camera |
| Screen direction | looks right | looks right toward the off-screen grove (eyeline match to S02) |
| Sun | "behind her at frame left" | in frame at the left edge behind her (bearing 95) |
| Geography | none | river running away up the right half; pine out of frame left; grove out of frame right |
| Verdict | **wrong** (no left third, no camera, body angle loose) | |

Rendered `media/stills/S01_start_gpt1.png`: she is centered, framed from the thighs up with both hands in the water, body square to camera and head turned right; old pine at left, river and waterfall cliffs at right, glow at left. Screen direction and sun side are right, so it cuts acceptably to S02, but it is not Studio's shot (center not left third, waist-up not mid-chest close-up, body square not side-on). **Redo under v3; keep gpt1 as a fallback.**

### P3-02 start (S02, c02_grove)

| | Old card | Studio plan |
|---|---|---|
| Framing | wide, eye level, 35mm, deep focus | WS, 35mm, deep focus |
| Camera | "from the near bank" (ambiguous: ChatGPT can shoot straight across from the shelf) | standing in the shoal far downstream (7, -13), eye level, looking up-river and across (49); hunters about 20 m away |
| Who, where | grove right half, hunters at the grove edge | hunters on the RIGHT third (u 0.49), on a low rise (raised 1 m) |
| Facing | "at full draw aimed toward frame left" | three-quarter toward camera, aiming toward frame left |
| Screen direction | arrow toward frame left | same; shelf and him far out of frame left (u -9) |
| Sun | via Message 1: "treetops rim-lit by the sun just off frame left" | off frame left by 30, raking from the left |
| Geography | river lower third, sky over cliffs left | river fills the lower third and the left; the far bank runs from the right edge back toward the left |
| Verdict | **partly wrong** (camera position and hunters' facing undefined) | |

Open Studio flag (unchanged): first appearance of the hunters at about 20 m (L011), wide by design.

### P3-03 start (S03, c03_medium)

| | Old card | Studio plan |
|---|---|---|
| Framing | medium, eye level, 50mm | MS knees up, 50mm (matches the camera distance) |
| Camera | not stated | on the shelf about 3.5 m downstream of him (-0.8, -3.4), eye level, looking up-river and a little across (71) |
| Who, where | him foreground left; her just right of center behind | him LEFT third (u -0.50, 3.5 m); her CENTER (u 0.13, 5.1 m) |
| Facing | him three-quarter toward camera and frame left; her head toward frame right | him three-quarter, looking toward frame left (facing 205, downstream); her profile, looking toward frame right |
| Screen direction | OK | OK |
| Sun | "sun low beyond the bend" (in shots.yaml; the card says nothing) | off frame left by 13 |
| Geography | "grove at frame right, old pine at the left edge" | grove out of frame right (u 8.5); pine out of frame left (u -5.0); river up the right half toward the bend |
| Scale | none | couple-scale master: her head at about his chin |
| Verdict | **OK on blocking, wrong on sun, landmarks and scale** | |

### P3-04 start (S04, c04_track)

| | Old card | Studio plan |
|---|---|---|
| Framing | medium, eye level, 50mm, tracking | written "MS", but at 4.4 m on a 50mm in 9:16 the camera gives her full figure; composition puts her head in the upper third. v3 uses medium wide, full figure (the run and the fox's stride need legs). |
| Camera | tracking with her | on the shelf about 3 m downstream (0, -2.9), height 1.4 m, looking up-river and a little across (77), tracking left to right |
| Who, where | centered | CENTER (u 0.01), heading to the right third (u 0.87 if the camera did not track) |
| Facing | runs toward frame right | three-quarter toward camera, running toward frame right and slightly toward the lens |
| Him | not mentioned | just out of frame LEFT (u -1.14). Note: the S04 note in shots.yaml says "just off frame right"; that is wrong, the scenes.yaml comment (left) is right. |
| Sun | "sun low beyond the bend" | just off frame left (7) |
| Geography | river and far-bank pines at frame right | same, river running away up the right half; pine out of frame left |
| Verdict | **direction OK; sun undefined; facing loose** | |

Grace's P3-04 render (in ChatGPT only; judged from her description: she runs toward frame right, sun upper right, pine left, river right): direction, pine and river agree with Studio; the sun upper right does not. It flips the rim light and shadow side against S03 and S06 on either side of it. **Redo under v3.**

### P3-04 end (S04)

Old card: same framing as the start, fox at full stride toward frame right, tails back to frame left. Studio: end_frame says the same, same framing. **OK in itself, but must be made from a v3 start.** v3 adds: camera has tracked a little further right, fox near center slightly right, him still off frame left, sun still off frame left.

### P3-05 start (S05, c05_insert)

| | Old card | Studio plan |
|---|---|---|
| Framing | close insert, long telephoto | insert CU, 135mm, very shallow DOF |
| Camera | not stated | on the far bank south-west of the archer (19, -8), height 1.8 m, looking up-river (73) |
| Who, where | hand and bow limb at the right edge | right third at the right edge (u 0.83) |
| Facing | arrow pointing frame left | archer three-quarter toward camera; arrow points frame left and a little toward the lens |
| Sun | none | off frame left by 18 |
| Geography | river light blurred at frame left | river out of frame left (u -4.5 to -7), its light at the left edge |
| Verdict | **OK on direction; camera side missing** | |

Studio flag: c05 is 8.5 m from the archer. At 135mm in 9:16 that frame is about 1.3 m wide and 2.3 m tall at him, which shows his whole body, not a hand insert, and the S05 guide draws the whole figure. v3 does not attach that guide and frames the insert in words. Fix in Studio when convenient: move c05 to about 1.6 m from the hand on the same bearing, for example `at: [21.4, -1.5], facing: 70, lens: 85, height: 2.4`, then re-run `lgc.py blocking jiuweihu3 --maps`.

### P3-06 start (S06, c06_side)

| | Old card | Studio plan |
|---|---|---|
| Framing | wide side view, eye level, 28mm, deep focus | WS full figure, 28mm (matches the distance) |
| Camera | not stated | on the shelf about 5 m downstream (-0.6, -5.0), eye level, looking up-river and across (70) |
| Who, where | him full figure left; fox airborne beside him at head height | him LEFT third (u -0.65); fox CENTER (u 0.15), raised 1.5 m, to the right third by the end (hit at u 0.62) |
| Facing | him facing frame left; fox stretched toward frame right | him three-quarter toward camera, looking frame left; fox three-quarter, heading frame right and slightly toward camera |
| Screen direction | arrow enters from the right edge, impact to his right | same; grove out of frame right (u 4.0) |
| Sun | none | just off frame left (5) |
| Geography | far-bank pines at frame right | river up the right half, far-bank pines behind it; pine out of frame left (u -2.5) |
| Verdict | **OK** (needs camera, facing detail, sun) | |

### P3-07 start (S07, c07_impact)

| | Old card | Studio plan |
|---|---|---|
| Framing | medium, eye level, 50mm | MS, 50mm |
| Camera | not stated | on the shelf behind him on the pine side (-3.1, -4.0), eye level, looking across the river more than up it (42) |
| Who, where | fox center right midair; his shoulder and back of head at the lower left edge | fox RIGHT third (u 0.60), raised 1.6 m; him at the LEFT edge (u -0.89) |
| Facing | him "just starting to turn" | him back to camera, turned slightly toward frame left, starting to turn right |
| Sun | none | well off frame left (42): side light from the left |
| Geography | none | river across the whole background, far-bank pines across the top; grove out right, pine out left |
| Verdict | **OK on blocking** (missing camera and light). "Him side-on" is not Studio's plan. | |

Size note: at 5 m Studio's camera shows him as a full figure at the left edge; the plan wants an over-the-shoulder foreground. v3 follows the written framing (shoulder and back of head at the lower left edge) and tells ChatGPT the guide is exact on position, approximate on size.

### P3-08 start (S08, c08_lunge)

| | Old card | Studio plan |
|---|---|---|
| Framing | medium, thighs up, 50mm | MS thighs up, 50mm (camera at 5.5 m gives a full figure; v3 follows the written size) |
| Camera | not stated | on the shelf about 5.5 m downstream (-0.9, -5.5), eye level, looking up-river and across (71) |
| Who, where | him frame left lunging right; fur blur top right | him LEFT third (u -0.84) moving to center; fox RIGHT third, high (2.2 m) |
| Facing | eyes up toward frame right | near profile toward frame right, chest slightly to camera |
| Sun | "sun low beyond the bend" (shots.yaml) | off frame left by 13 |
| Verdict | **OK** (needs camera and sun) | |

### P3-09 start (S09, c09_catch)

| | Old card | Studio plan |
|---|---|---|
| Framing | MCU, slightly high, 50mm, shallow DOF | MCU slightly high, 50mm; camera at 2.2 m tilted down 15 degrees (the Layout line says "eye level" because `prompt_line` ignores tilt; v3 says slightly high) |
| Camera | not stated | on the shelf about 3 m downstream (0.8, -3.3), raised, looking down, facing up-river (81) |
| Who, where | him left of center; fox head at his chest toward frame left; tails toward frame right | him LEFT third (u -0.45); fox CENTER (u 0.10) |
| Facing | him three-quarter toward frame right | him three-quarter toward camera and frame right; fox profile toward frame left (toward him) |
| Sun | "sun low beyond the bend" | just off frame left (3) |
| Verdict | **OK** (needs camera and sun) | |

### P3-09 end (S09)

Old card: same frame, keep his pose, the woman in his arms, eyes open. **OK; add the couple-scale master** (both humans share the frame) and the sun line. Make it from a v3 start.

### P3-10 start (S10, c10_aerial)

| | Old card | Studio plan |
|---|---|---|
| Framing | aerial looking steeply down, 35mm | aerial EWS, 35mm, camera 20 m up, tilted down 55 |
| Camera | "moderate height" | above the water 15 m downstream (1.2, -16), facing up-river (90), tilted down 55 |
| Who, where | two small figures on the shelf in the lower middle | pair at the CENTER, slightly above middle (tilt-corrected) |
| Geography | grove at frame right, sun above the ridges at the top | with this tilt there is no horizon: the frame runs from about 3 m to 38 m ahead. Pine on the left third (u -0.6), river edge up the right third, arrow on the lower right third (u 0.47); the far bank and grove are out of frame right (u 2.2 to 3.0); sun beyond the top edge |
| Verdict | **wrong against the camera** (but it matches shots.yaml's composition text, which the camera cannot deliver) | |

### P3-10 end (S10)

Old card: much higher, cliffs and ridges at the top, sun touching the ridge. Studio has one camera setup and no end camera. v3 makes the end frame a pull up that also tilts up, which brings the far-bank pines (empty) along the right side and the ridges and the sun into the top, so the story beat "the pines stand empty" survives. **Grace to confirm** the tilt up; if yes, add an end camera for S10 in scenes.yaml (Studio's job).

## Other findings for Studio (not fixed here)

- Camera distance against written shot size, in 9:16: S04 (4.4 m), S07 (5 m), S08 (5.5 m) and S09 (3 m) all frame wider than their written sizes, and S05 is a full figure instead of an insert. Their guides therefore draw people smaller than the cards ask. v3 handles it by telling ChatGPT the guide is exact on position and approximate on size. A real fix is moving those cameras closer on the same bearings and re-running `lgc.py blocking jiuweihu3 --maps`.
- S01's guide (85mm at 1.9 m) is a single slab that cuts her head off; not attached in v3.
- The couple-scale master shows her on the left of him; v3 tells ChatGPT not to copy their sides.
- The riverbank still is mirrored against the set and has its own sun; v3 tells ChatGPT both.
- `S01_view.png` was redrawn at 21:37 by Studio's UI and again at 21:40 by `lgc.py prompts`; same layout, only the label font differs (the 21:37 copy is in the backup folder).

## Layout lines in v3

Each v3 card ends with Studio's Layout line, verbatim, except: S01 (camera height named as her kneeling eye level), S05 (rewritten for a hand insert), S07 (the no-op "moving to the right third by the end" dropped), S09 (camera height and tilt instead of "eye level"), S10 (shortened). End stills take their layout from the start still.

## What has to be redone under v3

| Still | Where it lives | Verdict |
|---|---|---|
| Couple-scale master (9:16) | jiuweihu2 official references, approved | **Keep.** It is a character reference, not a shot; v3 attaches it. |
| P3-01 start | media/stills/S01_start_gpt1.png | **Redo.** Centered and waist-up instead of left third close-up. Keep gpt1 as a fallback. |
| P3-02 start | ChatGPT only, if made | **Redo.** Made without a camera position or the hunters' facing. |
| P3-03 start | ChatGPT only, if made | **Redo.** No sun rule, no scale master, generic landmarks. |
| P3-04 start | ChatGPT only | **Redo.** Sun upper right is on the wrong side. |
| P3-04 end onward | not made | Make with v3 only, from v3 starts. |

All of these are $0 (ChatGPT Plus). Start a new ChatGPT chat for v3 so the old images stop pulling it back.

## Backups and changes

- Backup folder: `_to_delete/jiuweihu3-cardfix-2026-11-26/` (scenes.yaml, project.yaml, blocking-report.md, qc/blocking images, and the superseded kit in `source/`).
- Changed: `scenes.yaml` (sun key and comment), `project.yaml` (notes now point to the v3 kit and this check). New: this file and `source/jiuweihu3-chatgpt-kit-v3.md`.
