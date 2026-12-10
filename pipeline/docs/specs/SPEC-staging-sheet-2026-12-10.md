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
  marks: {wall: [3.2, 1.0], door: [0.5, 4.0], table: [5.0, -2.0], inner_door: [6.0, 3.0]}   # as today
  recurring_props: [{id: key_ring, name: 钥匙圈}]      # as today
  line: [door, wall]                                  # as today: two marks
  cameras:                                            # as today, plus kind / subject / pair
    e_a: {at: [4.5, -1.5], facing: 120, lens: 35, height: 1.5, kind: master}
    e_b: {at: [3.4, 0.4],  facing: 115, lens: 85, height: 1.5, kind: over_shoulder, subject: yangye, pair: e_c}
    e_c: {at: [0.9, 3.4],  facing: -60, lens: 85, height: 1.5, kind: over_shoulder, subject: luozhen, pair: e_b}
    e_d: {at: [3.0, 0.5],  facing: -50, lens: 85, height: 1.2, kind: insert, subject: key_ring}
  staging:                                            # NEW
    places:                                           # where each person starts the scene, and what they face
      luozhen: {at: wall, facing: yangye}
      yangye: {at: inner_door, facing: luozhen}   # he starts at the inner door; the move below brings him to the door
      cat: {at: door, facing: table}
    bystanders: [cat]                                 # in the scene, not part of the exchange
    pattern: I
    owner: luozhen
    exchanges: []                                     # only needed with three or more people
    whole_space: {setup: e_a, when: early}            # slice 3
    moves: [{who: yangye, from: inner_door, to: door, beat: B07}]     # slice 3
    crossing: none                                    # slice 3
    coverage: {B06: [e_a], B08: [e_b, e_c]}           # slice 3
```

A scene with no `staging` key is an older project: every check in this file stays silent for it.

`tests/test_staging_sheet.py` reads the example above out of this file and runs the checks on it, so the example can
never drift from the checks. (The first version of the example failed its own check: review, Dec 10.)

## Fields and their fixed choices

Slice 1 (the staging step's first version must write these):

| Field | Choices | Notes |
|---|---|---|
| `staging.places` | `{cast id: {at: <mark>, facing: <mark, another cast id, or degrees>}}` | One entry per person in the scene's cast. A shot's own `blocking` still says where people are in that shot; a shot with no blocking uses these |
| `staging.bystanders` | list of cast ids, optional | Who is in the scene but not part of the staging: a cat, an extra, a crowd. They have a place and can be the subject of an insert or a single. The pattern, the pairs and the owner are judged on the cast WITHOUT them |
| `staging.pattern` | `I`, `A`, `L`, `single`, `none` | I: two people. A, L: three or more. single: one person. none: no fixed arrangement (a crowd, a chase) |
| `staging.owner` | a cast id of this scene, or `neutral` | Whose scene it is |
| `staging.exchanges` | list of `{pair: [cast id, cast id], beats: [beat id, ...]}` | Required when the scene has three or more people and the pattern is A or L: which two share the line, when |
| `cameras.<name>.kind` | `master`, `two_shot`, `over_shoulder`, `angled_single`, `pov_single`, `profile`, `insert`, `follow` | The five kinds of the triangle (master and two_shot are the same point; both are accepted), plus insert and follow |
| `cameras.<name>.subject` | a cast id, or for an insert a recurring prop id or a mark name | Required for `over_shoulder`, `angled_single`, `pov_single`, `insert`, `follow`. Optional for `profile`. Not used for `master` and `two_shot`. **For an `over_shoulder`, `subject` is the person whose face the camera sees, not the person whose shoulder it looks past** |
| `cameras.<name>.at`, `lens`, `height` | `[x, y]` in metres; lens in millimetres and height in metres, as plain numbers | As today. **The Staging director sets them**, because a pair must match in lens, height and distance. The Cinematographer does not change them per shot; a different lens is a different setup, asked for on the sheet |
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

## Names

No field is called `on`, `off`, `yes` or `no`. YAML reads those bare words as true or false, so a camera written with
the key `on` arrives with the key `True` and its subject is lost. The subject field was called `on` in the first
draft of this spec; the test that reads the example out of this file caught it.

A mark and a person must not share a name. `facing: door` has to mean one thing. The check refuses a scene where a
name is both.

## Studio's rules come before the book's

Two of Grace's tested rules in `kb/craft/camera-moves.md` are stricter than the book, and they win:
- **Do not cross the line in a third-person scene.** `crossing` is `none` unless Grace asked for a crossing in this
  scene. The four methods exist so that a crossing she asked for is done properly, not as an invitation.
- **The master comes first.** `whole_space.when` is `early` unless Grace asked for a reveal.
The slice 3 checks will show a crossing or a held-back master to Grace as something to confirm.

## Malformed values

A model writes this sheet. Any value in the wrong shape (a list where a name belongs, `85mm` in quotes, `[x, y]` for a
facing) comes back as a "must" that says what shape was expected. The checks never raise.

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
| D2 | must | A person in the cast has no place, a place on a mark that does not exist, or no valid facing; or a place is given for someone not in the cast; or a name is both a mark and a person |
| D1 | must | `bystanders` is not a list, or names someone not in the cast |
| D4 | must | A camera's `at` is not `[x, y]`, or its `lens` or `height` is not a number |
| D1 | must | `pattern` is missing or not one of the five; or it does not fit the number of people, bystanders not counted (I with one person or with three and no exchanges; A or L with fewer than three; single with two or more) |
| C1 | must | `owner` is missing, or is neither a cast id of the scene nor `neutral` |
| D3 | must | Pattern A or L and `exchanges` is empty; or a pair names someone not in the cast, or the same person twice |
| D4 | must | A camera has no `kind`, or one outside the list |
| D4 | must | A camera of a kind that needs a subject has no `subject`, or `subject` is not a cast id (or, for an insert, a prop id or a mark) |
| D5 | must | `pair` names a camera that does not exist, is itself, is not returned by the other camera, or pairs two different kinds, or the two are on the same person |
| D4 | must | A shot's `camera_setup` is not a camera of its scene |
| C2 | advice | The owner's closest single is farther (smaller on screen) than someone else's closest single |
| D6 | advice | A scene with two or more people has no camera of kind `master` or `two_shot` |

Slice 3, built Dec 10. Each field is checked whenever it is present. It is REQUIRED only when the caller passes
`slice3=True`, so the first version of the staging step is not failed for leaving these out.

| Id | Level | Fails when |
|---|---|---|
| S10 | must | `whole_space` names something that is not a setup of the scene, or `when` is not `early` or `held_back` (or, when required, it is missing) |
| S10 | advice | `when` is `held_back` (Studio's rule is master first: for Grace to confirm), or the named setup is not a master or a two-shot |
| S2 | must | `crossing` is neither `none` nor a list; a crossing has a method outside the four, or no beat (or, when required, it is missing) |
| S2 | advice | Any crossing at all (Studio's rule is none in a third-person scene: for Grace to confirm) |
| P6 | must | A move names someone not in the cast, a mark that does not exist, the same mark twice, or no beat |
| P6 | must | A shot's `blocking` puts a person on a mark other than where they last were, and the sheet lists no move between the two |
| D7 | must | `coverage` is not a mapping; a beat lists no setups, or one that is not a setup of the scene (or, when required, it is missing) |
| D7 | must | A shot's beat has no coverage on the sheet, or the shot uses a setup its beat was not given |
| C5 | must | A shot whose camera moves has a `move_purpose` outside the five (or, when required, none); or a still shot has one |

A shot's beat is the first word of its `beat` field (`B08 事务对白` is beat `B08`); coverage keys are read the same way.

Also built from the second review's minor gaps: a lens outside 8 to 600 mm or a height outside 0 to 60 m is refused; a
scene with a staging block and no cameras is sent back; a shot whose scene is written `'2'` matches a scene with
`id: 2`; a name that is both a mark and a recurring prop is refused. The fifth gap needs no code: the bare word
"staging" no longer summons the seat in the Room, so **the staging step must address the seat by its id,
`staging_director`.**

"Size on screen" in C2 is lens divided by the distance from the camera to the person: a longer lens or a shorter
distance makes the face bigger. The same measure is used for every single in the scene, so only the comparison matters.

## What the staging step must do with a "must"

Send the sheet back to the Staging director with only the failing lines and the valid choices, the way the shot plan
repair works since Dec 10. Two rounds at most, then show Grace what is left, grouped by cause. Advice is shown beside
the sheet and never blocks.
