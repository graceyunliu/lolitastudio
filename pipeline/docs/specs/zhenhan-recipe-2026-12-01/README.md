# Spec: the 震撼 feel recipe in auto-edit (no new UI)

Status: measurement, film grade, rendering, planner trigger and style filtering are implemented. Studio can remove or strengthen a pinned impact and restore normal speed within a measured stretch when the edit can retain its shot length. Matching the hand finish is still open. Written Dec 1, 2026 from the digital arts chat.
Why: Grace, Dec 1 00:26, on the finishing pass of the step 1 fight remake: "whoa what did you do in the edits? it looks much better". 00:30: "I don't want to bloat the studio UI even more than it is now ... tags on cards? or feelings like 震撼 triggering use of them?" 00:41: "yes write up a spec."

## 1. What exists and what this adds

The recipe is proven by hand: `kb/craft/fx/finish_pass.py` on `pipeline/projects/learning material/dreamina-2026-11-30-7830-*.mp4` gave `20261201_step1-fight-finishing-pass-v1.mp4`. The recipe, its settings and its measurements are in `kb/craft/editing.md` section 7. The moves are deck cards with 震撼 in `feeling`: `speed_ramp`, `hit_stop`, `impact_frame` (new), `punch_zoom`, `handheld` (edit shake), `film_grain` (new), `sub_boom` (new).

Studio already has most of the plumbing:
- `edit_plan.py` reads each shot's `emotion` (and Grace's direction text) into buckets (`PEAK`, `AWE`, `LIFT`, `QUIET`) and picks deck moves by feeling and style lean (`allowed()`).
- `measure.py` already finds `peaks` and dead stretches per clip at 10 Hz (edit/material.json).
- `edit_engine.py` montage base already has `pieces` with speed, `punch {at, amount, tau}`, `shake {amp, start, end}`, `freeze {at, dur}`, `flash_in/out`, `rgb_hit`, global `grade {contrast, saturation, grain, look}`.

What is missing: 震撼 is not a feeling the planner knows; moves are picked one by one, not as a bundle; the engine takes one punch, one shake and one freeze per segment, has no in-shot impact frame and no hit sound; hit times are not marked.

## 2. Rules (decisions in Grace's words where she gave them)

1. **The feeling is the trigger, the cards are the vocabulary.** No new button, tab, toggle or panel. Grace writes the feeling where she already writes it (shots.yaml `emotion`, the direction box, a note, or chat to the Editor).
2. **震撼 is a bundle.** When it fires, all seven moves apply together to that stretch; one flash alone does not read as 震撼.
3. **Style still wins.** A card the style marks `avoid` is left out and the plan card says so in one plain line (same as today's `allowed()`).
4. **Measures point, they never decide alone** (editing.md 0b): detected hits and dead stretches are listed on the plan card so Grace can correct them in words.

## 3. Changes

### 3.1 Planner (`bin/edit_plan.py`)
- New word list `IMPACT = ("震撼", "燃", "爆", "impact", "epic", "hype fight", "炸")` and bucket `impact`. Precedence: `peak` > `impact` > `awe` > `lift` > `quiet` > `steady`. `impact` against `quiet` is a conflict (add to `OPPOSED`).
- A shot in the `impact` bucket (or every shot when the direction text has an IMPACT word) gets the bundle in its segment (3.2 keys), filtered by `allowed()`.
- Plan card line per shot, plain: "S05 震撼: 4 hits at 0.6, 1.1, 1.5, 2.3 s (the last one big); 1.2 s of slow picture sped up 1.5x; flash, hold, punch, shake and boom on each hit."
- Grace corrects in words through the existing notes path (`edit_notes.py`): "no hit at 1.1", "make 2.3 the big one", "don't speed up the stand". Small parser additions only.

### 3.2 Engine (`bin/edit_engine.py`, montage base)

Explicit hit times are in segment time before the new hit-stops. The render and timeline map report each effect at its actual output frame. Strengths 2 and 3 add one and two held frames respectively. Beat-fitted segments reserve that time within the shot. A copied reference preview with four explicit strength-3 hits rendered 440 frames at 24 fps. Picture, sound, and map all reported 18.333 s.

New segment keys; old edits render byte-identical because none of them carry these keys:
- `hits: [{at, strength}]` (segment time, strength 1 to 3). Per hit:
  - impact frame: on the hit frame `eq=brightness/contrast` blow-out (gain 1 + 2.5a, plus 0.6a white, a = 0.55, 0.8, 1.0 by strength), next frame at 0.3a; `enable='between(t,at,at+1/fps)'`.
  - hit-stop: strength 2 holds 1 extra frame, strength 3 holds 2 (generalise `freeze` to a list; times after a hold shift as today).
  - punch: add one decaying term per hit to `zexpr` (amount 0.03, 0.06, 0.10; tau about 0.12 s).
  - shake: add one decaying envelope per hit (amp 6, 12, 20 px over 8 frames) to `xs`/`ys`.
- `ramp_dead: [[in, out, speed]]` is not needed: dead stretches are expressed with the existing `pieces` speeds (planner writes them).
- Global `grade.look: film_hard` added to `LOOKS`: `curves=all='0/0.02 0.08/0.04 0.5/0.48 0.85/0.93 1/1',eq=saturation=0.88,unsharp=5:5:0.6` with `grain: 9`.
- Sound (only when the segment keeps sound or the cut has a sound bed): `sub_boom` per hit (a 55 Hz to 35 Hz tone plus a noise burst, 0.45 s, gain 0.35, 0.6, 0.9 by strength) mixed under; the clip's own sound is silent during each hit-stop. Generate the boom with ffmpeg `aevalsrc` (no new files, Python 3.9, no numpy).

### 3.3 Hit and dead-stretch detection (`bin/measure.py`)
- Add `hits`: frames where change jumps well above its neighbours (a z-score over a 1 s window) and brightness rises, at least 0.3 s apart; strength from the size of the jump (top third = 3). Keep `possible jumps` (model cuts) separate: a hit is a peak inside continuous motion, a jump is a change of picture.
- Dead stretches already exist; the planner speeds them to 1.4 to 1.7x (longer stretch, faster), never faster than 2x, never on a shot whose feeling is `quiet`.
- Bump `VERSION` so cached material.json is re-measured.

The first detector uses a two-standard-deviation motion rise, a brightness rise of at least two luma levels, and a 0.3 s minimum gap. It ranked all four strength-3 reference cues and found six of the eleven hand-marked cues within 0.2 s on a copy of the source clip. It also proposed four other moments. Treat candidates as places to check against the footage before applying the recipe.

## 4. Tests (`tests/test_zhenhan.py`, plus existing suites)
- Planner: a temp tree with `emotion: 震撼` gets all seven moves; with style 武侠 and `white_flash`/`impact_frame` marked avoid, those are left out with the plain line; `quiet` + 震撼 is a conflict.
- Engine: a 4 s synthetic clip with `hits: [{at: 1.0, strength: 3}]` renders with the frame at 1.0 s brighter than both neighbours by at least 60 luma, length = clip + 2 held frames, and a sound peak within one frame of 1.0 s.
- Regression: jiuweihu4 v12 renders frame-identical (720 of 720) as in auto-edit-fixes; `test_edit_engine`, `test_edit_plan`, `test_auto_edit_fixes`, `test_history` pass; `checksum_projects.py` before and after shows no project changed.
- Acceptance on the real clip: auto-edit of the step 1 remake with direction "震撼" should land within 20% of `finish_pass.py` on: flash frames (12), seconds of near-stillness (2.8), p90 motion (31), contrast (46.6). Measure with the same method as editing.md section 7.

## 5. Out of scope
- Any new UI element. Card text and notes only.
- Prompt-side changes (framing, density, realism): those live in `kb/craft/seedance-prompting.md` and the stills step.
- Curved ramps, motion smear, whooshes, red or inverted impact frames, chromatic split: listed in editing.md section 7 as untried; add after Grace has seen them by hand.

## 6. Files
- Reference implementation: `kb/craft/fx/finish_pass.py` (numpy and OpenCV; the engine version must be ffmpeg-only, Python 3.9).
- Recipe and numbers: `kb/craft/editing.md` section 7. Cards: `kb/craft/techniques.yaml`.
- Rules: `team/house-rules.md` (log every change in docs/HISTORY.md and CHANGELOG.md; backups in `lolitagc/_to_delete/<name-date>/`).
