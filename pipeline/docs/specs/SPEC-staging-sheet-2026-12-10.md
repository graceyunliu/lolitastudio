# The staging sheet: fields and checks (AGE-445)

Dec 10, 2026. Written by Claude for the director pass. Design: https://claude.ai/artifact/C9k6YaDCoatcRrAk9XuGb9

This is the contract between the staging step (Codex builds it) and the checks (`bin/staging_sheet.py`, already
written against this file). If a field name here changes, change it in both places.

## Where it lives

The staging sheet is not a new file. It extends each scene in `scenes.yaml`, which already holds the blocking map.

```yaml
scenes:
- id: apartment
  cast: {luozhen: 罗真, yangye: 杨也, cat: 奶牛猫}      # as today
  marks: {wall: [3.2, 1.0], door: [0.5, 4.0], table: [5.0, -2.0]}   # as today
  line: [door, wall]                                  # as today: two marks
  cameras:                                            # as today, plus kind / on / pair
    e_a: {at: [4.5, -1.5], facing: 120, lens: 35, height: 1.5, kind: master}
    e_b: {at: [3.4, 0.4],  facing: 115, lens: 85, height: 1.5, kind: over_shoulder, on: yangye, pair: e_c}
    e_c: {at: [0.9, 3.4],  facing: -60, lens: 85, height: 1.5, kind: over_shoulder, on: luozhen, pair: e_b}
    e_d: {at: [3.0, 0.5],  facing: -50, lens: 85, height: 1.2, kind: insert, on: key_ring}
  staging:                                            # NEW
    places:                                           # where each person starts the scene, and what they face
      luozhen: {at: wall, facing: yangye}
      yangye: {at: door, facing: luozhen}
      cat: {at: door, facing: door}
    pattern: I
    owner: luozhen
    exchanges: []                                     # only needed with three or more people
    whole_space: {setup: e_a, when: early}            # slice 3
    moves: [{who: yangye, from: inner_door, to: door, beat: B07}]     # slice 3
    crossing: none                                    # slice 3
    coverage: {B06: [e_a], B08: [e_b, e_c]}           # slice 3
```

A scene with no `staging` key is an older project: every check in this file stays silent for it.

## Fields and their fixed choices

Slice 1 (the staging step's first version must write these):

| Field | Choices | Notes |
|---|---|---|
| `staging.places` | `{cast id: {at: <mark>, facing: <mark, another cast id, or degrees>}}` | One entry per person in the scene's cast. A shot's own `blocking` still says where people are in that shot; a shot with no blocking uses these |
| `staging.pattern` | `I`, `A`, `L`, `single`, `none` | I: two people. A, L: three or more. single: one person. none: no fixed arrangement (a crowd, a chase) |
| `staging.owner` | a cast id of this scene, or `neutral` | Whose scene it is |
| `staging.exchanges` | list of `{pair: [cast id, cast id], beats: [beat id, ...]}` | Required when the scene has three or more people and the pattern is A or L: which two share the line, when |
| `cameras.<name>.kind` | `master`, `two_shot`, `over_shoulder`, `angled_single`, `pov_single`, `profile`, `insert`, `follow` | The five kinds of the triangle (master and two_shot are the same point; both are accepted), plus insert and follow |
| `cameras.<name>.on` | a cast id, or for an insert a recurring prop id or a mark name | Required for `over_shoulder`, `angled_single`, `pov_single`, `insert`, `follow`. Optional for `profile`. Not used for `master` and `two_shot` |
| `cameras.<name>.pair` | another camera name in this scene | The matching reverse. If A names B, B names A, and both have the same kind |

Slice 3:

| Field | Choices | Notes |
|---|---|---|
| `staging.whole_space` | `{setup: <camera name>, when: early or held_back}` | The setup that shows the room and everyone in it |
| `staging.moves` | list of `{who: cast id, from: mark, to: mark, beat: beat id}` | One per change of place |
| `staging.crossing` | `none`, or list of `{method, beat}` with method one of `new_sight_line`, `person_moves`, `camera_moves`, `cutaway` | How the camera gets to the other side of the line |
| `staging.coverage` | `{beat id: [camera name, ...]}` | Which setups cover which beats |
| shot field `move_purpose` | `follow`, `reveal`, `connect`, `into_action`, `out_of_action` | On the shot, written by the Cinematographer, required when `camera_move` is not `static` |

On the shot side nothing else changes: `camera_setup` already names a camera of the shot's scene. The staging step
makes it a fixed choice from the sheet.

## Worked out, never asked

- **Inside or outside the action** (rubric C3) follows from `kind`: `over_shoulder` and `pov_single` are inside;
  `master`, `two_shot`, `profile` and `angled_single` are outside; `insert` and `follow` are neither.
  `staging_sheet.inside(kind)` returns it.

## Checks (`bin/staging_sheet.py`)

`problems(scene_by_id, shots, props=None)` returns `[(where, rubric id, "must" or "advice", text)]`, the same shape as
`bin/staging_checks.py`. Every "must" text names the valid choices.

Slice 1, built:

| Id | Level | Fails when |
|---|---|---|
| D2 | must | A person in the cast has no place, a place on a mark that does not exist, or no valid facing; or a place is given for someone not in the cast |
| D1 | must | `pattern` is missing or not one of the five; or it does not fit the number of people (I with one person or with three and no exchanges; A or L with fewer than three; single with two or more) |
| C1 | must | `owner` is missing, or is neither a cast id of the scene nor `neutral` |
| D3 | must | Pattern A or L and `exchanges` is empty; or a pair names someone not in the cast, or the same person twice |
| D4 | must | A camera has no `kind`, or one outside the list |
| D4 | must | A camera of a kind that needs a subject has no `on`, or `on` is not a cast id (or, for an insert, a prop id or a mark) |
| D5 | must | `pair` names a camera that does not exist, is itself, is not returned by the other camera, or pairs two different kinds, or the two are on the same person |
| D4 | must | A shot's `camera_setup` is not a camera of its scene |
| C2 | advice | The owner's closest single is farther (smaller on screen) than someone else's closest single |
| D6 | advice | A scene with two or more people has no camera of kind `master` or `two_shot` |

Slice 3, not built yet: S10 (`whole_space` names a real setup), every beat in `coverage` and every covering setup
real, a move for anyone who changes mark, `crossing` methods, `move_purpose` on moving shots.

"Size on screen" in C2 is lens divided by the distance from the camera to the person: a longer lens or a shorter
distance makes the face bigger. The same measure is used for every single in the scene, so only the comparison matters.

## What the staging step must do with a "must"

Send the sheet back to the Staging director with only the failing lines and the valid choices, the way the shot plan
repair works since Dec 10. Two rounds at most, then show Grace what is left, grouped by cause. Advice is shown beside
the sheet and never blocks.
