#!/usr/bin/env python3
"""Checks on the staging sheet (AGE-445, slice 1). The contract is docs/specs/SPEC-staging-sheet-2026-12-10.md.

The staging sheet is the `staging` block of a scene in scenes.yaml plus three fields on each camera (`kind`,
`subject`, `pair`). (The subject field was first called `on`; YAML reads a bare `on` as the boolean true, so a sheet
written by a model lost every subject. Found Dec 10 when the test began reading the example out of the spec.) The Staging director writes it; these checks read it. No picture is looked at and no model is asked.

A scene with no `staging` block is an older project and every check here stays silent for it.

`problems()` returns [(where, rubric id, "must" | "advice", text)], the same shape as staging_checks.problems.
"must" means the sheet goes back to the Staging director; each "must" text names the valid choices so the seat knows
what right looks like. "advice" is shown to Grace and never blocks.

Not wired into any step. The staging step (Codex) calls problems() on the sheet before Grace sees it.
"""
import math
import re

MAX_SETUPS = 5          # a scene is covered from at most this many setups; every new position is a room the stills model redraws
STANDARD_LENSES = (21, 24, 28, 35, 50, 85)
PATTERNS = ("I", "A", "L", "single", "none")
KINDS = ("master", "two_shot", "over_shoulder", "angled_single", "pov_single", "profile", "insert", "follow")
NEEDS_SUBJECT = ("over_shoulder", "angled_single", "pov_single", "insert", "follow")
SINGLES = ("angled_single", "pov_single", "over_shoulder")
WIDE = ("master", "two_shot")
_INSIDE = {"over_shoulder": "inside", "pov_single": "inside", "master": "outside", "two_shot": "outside",
           "profile": "outside", "angled_single": "outside"}

# A model writes this sheet, so any value can arrive in any shape: a list where a name belongs, "85mm" for a lens,
# [x, y] for a facing. Nothing here may raise on a malformed value; it becomes a "must" that says what was expected.
# (Independent review, Dec 10: the first version crashed on all three.)


def inside(kind):
    """Rubric C3, worked out and never asked: 'inside', 'outside', or None for an insert or a follow."""
    return _INSIDE.get(kind) if isinstance(kind, str) else None


def _choices(values):
    return ", ".join(str(v) for v in values) or "(none defined)"


def _show(value):
    return "missing" if value is None else repr(value) if isinstance(value, (str, int, float)) else f"a {type(value).__name__} ({str(value)[:40]})"


def _name(value, known):
    """value if it is a plain name found in `known`, else None. Never raises (a list or dict is simply not a name)."""
    return value if isinstance(value, str) and value in known else None


def _dict(value):
    return value if isinstance(value, dict) else {}


def _a(word):
    return "an" if str(word)[:1].lower() in "aeiou" else "a"


def _number(value):
    """A number from 85, 85.0, "85" or "85mm"; None for anything else."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        try:
            return float(value)
        except OverflowError:            # an integer too large to be a float is not a camera setting
            return None
    if isinstance(value, str):
        m = re.fullmatch(r"\s*(-?\d+(?:\.\d+)?)\s*(?:mm|m|°)?\s*", value)
        return float(m.group(1)) if m else None
    return None


def _point(value):
    if isinstance(value, (list, tuple)) and len(value) == 2:
        x, y = _number(value[0]), _number(value[1])
        if x is not None and y is not None:
            return (x, y)
    return None


def _prop_ids(scene, props):
    rows = scene.get("recurring_props")
    own = {p.get("id") for p in (rows if isinstance(rows, list) else []) if isinstance(p, dict) and isinstance(p.get("id"), str)}
    return own | {p for p in (props or ()) if isinstance(p, str)}


def people(scene):
    """The cast members the staging is about: everyone in `cast` except those listed under staging.bystanders (a cat,
    an extra, a crowd). The pattern, the pairs and the owner are judged against these. A bystander still has a place
    and can be the subject of an insert or a single."""
    cast = _dict(scene.get("cast"))
    away = _dict(scene.get("staging")).get("bystanders")
    away = {b for b in (away if isinstance(away, list) else []) if isinstance(b, str)}
    return {k: v for k, v in cast.items() if k not in away}


def bystander_problems(scene):
    cast = _dict(scene.get("cast"))
    away = _dict(scene.get("staging")).get("bystanders")
    if away is None:
        return []
    where = f"scene {scene['id']}"
    if not isinstance(away, list):
        return [(where, "D1", "must", f"bystanders is {_show(away)}; it is a list of cast ids from: {_choices(cast)}")]
    return [(where, "D1", "must", f"bystander {_show(b)} is not in this scene; the cast is: {_choices(cast)}")
            for b in away if _name(b, cast) is None]


def pattern_problems(scene):
    """D1 and D3: the pattern is named, fits the number of people, and a group names its pairs."""
    sid, st = scene["id"], _dict(scene.get("staging"))
    cast = people(scene)
    n = len(cast)
    where = f"scene {sid}"
    pattern = st.get("pattern")
    if not (isinstance(pattern, str) and pattern in PATTERNS):
        return [(where, "D1", "must", f"the staging pattern is {_show(pattern)}; choose one of: {_choices(PATTERNS)}")]
    out = []
    if pattern == "single" and n >= 2:
        out.append((where, "D1", "must", f"the pattern is 'single' but the scene has {n} people ({_choices(cast)}); use I for two, "
                    f"A or L for three or more, or none. Someone who only watches (a cat, an extra) goes under bystanders"))
    if pattern in ("A", "L") and n < 3:
        out.append((where, "D1", "must", f"pattern {pattern} needs three or more people and the scene has {n}; two people are always pattern I"))
    if pattern == "I" and n < 2:
        out.append((where, "D1", "must", "pattern I needs two people and the scene has fewer; use 'single'"))
    exchanges = st.get("exchanges")
    if exchanges is not None and not isinstance(exchanges, list):
        return out + [(where, "D3", "must", f"exchanges is {_show(exchanges)}; it is a list of {{pair: [id, id], beats: [...]}}")]
    exchanges = exchanges or []
    if (pattern in ("A", "L") or (pattern == "I" and n >= 3)) and not exchanges:
        out.append((where, "D3", "must",
                    f"with {n} people the line belongs to one pair at a time; list the pairs under exchanges, each as "
                    f"{{pair: [id, id], beats: [...]}}, from: {_choices(cast)}. Someone who only watches goes under bystanders"))
    for i, ex in enumerate(exchanges, 1):
        pair = ex.get("pair") if isinstance(ex, dict) else None
        if not (isinstance(pair, (list, tuple)) and len(pair) == 2):
            out.append((where, "D3", "must", f"exchange {i} needs a pair of two people from: {_choices(cast)}"))
            continue
        unknown = [p for p in pair if _name(p, cast) is None]
        if unknown:
            out.append((where, "D3", "must", f"exchange {i} names {_choices(_show(p) for p in unknown)}, not among the people of this scene: {_choices(cast)}"))
        elif pair[0] == pair[1]:
            out.append((where, "D3", "must", f"exchange {i} pairs {pair[0]} with themselves; a pair is two different people"))
    return out


def place_problems(scene):
    """D2 on the sheet: everyone in the scene starts on a real mark and faces something."""
    sid, st = scene["id"], _dict(scene.get("staging"))
    cast = _dict(scene.get("cast"))
    marks = _dict(scene.get("marks"))
    places = st.get("places")
    out = []
    both = sorted(set(cast) & set(marks))
    if both:
        out.append((f"scene {sid}", "D2", "must",
                    f"{_choices(both)} is both a mark and a person, so 'facing: {both[0]}' cannot be read; rename the mark"))
    if places is not None and not isinstance(places, dict):
        return out + [(f"scene {sid}", "D2", "must", f"places is {_show(places)}; it is {{cast id: {{at: mark, facing: mark, person or degrees}}}}")]
    places = places or {}
    for who in cast:
        place = places.get(who)
        where = f"scene {sid}, {who}"
        at = place.get("at") if isinstance(place, dict) else None
        if _name(at, marks) is None:
            out.append((where, "D2", "must", f"where they start is {_show(at)}; choose a mark: {_choices(marks)}"))
            continue
        facing = place.get("facing")
        ok = _number(facing) is not None and not isinstance(facing, str) or _name(facing, marks) or (_name(facing, cast) and facing != who)
        if not ok:
            out.append((where, "D2", "must",
                        f"what they face is {_show(facing)}; choose a mark, another person, or a number of degrees: "
                        f"{_choices(list(marks) + [c for c in cast if c != who])}"))
    for who in places:
        if _name(who, cast) is None:
            out.append((f"scene {sid}", "D2", "must", f"a place is given for {_show(who)}, who is not in this scene; the cast is: {_choices(cast)}"))
    return out


def owner_problems(scene):
    """C1: whose scene it is."""
    st = _dict(scene.get("staging"))
    cast = people(scene)
    owner = st.get("owner")
    if owner == "neutral" or _name(owner, cast):
        return []
    return [(f"scene {scene['id']}", "C1", "must",
             f"whose scene it is is {_show(owner)}; choose one of: {_choices(list(cast) + ['neutral'])}")]


def camera_problems(scene, props=None):
    """D4 and D5: every setup has a place, a lens and a height that can be read, a kind, a subject where the kind
    needs one, and a pair that is returned."""
    sid = scene["id"]
    cast = _dict(scene.get("cast"))
    cams = _dict(scene.get("cameras"))
    marks = _dict(scene.get("marks"))
    prop_ids = _prop_ids(scene, props)
    out = []
    if not cams:
        out.append((f"scene {sid}", "D4", "must",
                    "the scene has a staging block and no camera setups; add the setups under cameras, each with at, lens, height and kind"))
    shared = sorted(prop_ids & set(marks))
    if shared:
        out.append((f"scene {sid}", "D4", "must",
                    f"{_choices(shared)} is both a mark and a recurring prop, so an insert's subject cannot be read; rename the mark"))
    for name, c in cams.items():
        where = f"scene {sid}, setup {name}"
        if not isinstance(c, dict):
            out.append((where, "D4", "must", f"the setup is {_show(c)}; it is {{at: [x, y], facing, lens, height, kind, subject, pair}}"))
            continue
        if _point(c.get("at")) is None:
            out.append((where, "D4", "must", f"where the camera stands ('at') is {_show(c.get('at'))}; give [x, y] in metres"))
        for field, unit, lo, hi in (("lens", "millimetres, as a number: 35, 50, 85", 8, 600),
                                    ("height", "metres above the floor, as a number: 1.5", 0, 60)):
            if field not in c:
                continue
            value = _number(c[field])
            if value is None:
                out.append((where, "D4", "must", f"{field} is {_show(c[field])}; give {unit}"))
            elif not lo <= value <= hi:
                out.append((where, "D4", "must", f"{field} is {value:g}, outside what a camera can be ({lo} to {hi}); give {unit}"))
        kind = c.get("kind")
        if not (isinstance(kind, str) and kind in KINDS):
            out.append((where, "D4", "must", f"the setup's kind is {_show(kind)}; choose one of: {_choices(KINDS)}"))
            continue
        on = c.get("subject")
        if kind in NEEDS_SUBJECT or (kind == "profile" and on is not None):
            allowed = list(cast) + (sorted(prop_ids) + sorted(marks) if kind == "insert" else [])
            if _name(on, allowed) is None:
                what = ("a person, a recurring prop or a mark" if kind == "insert"
                        else "the person whose face the camera sees, not the shoulder it looks past" if kind == "over_shoulder" else "a person")
                out.append((where, "D4", "must", f"a {kind} is on {what}, and 'subject' is {_show(on)}; choose one of: {_choices(allowed)}"))
        pair = c.get("pair")
        if pair is None:
            continue
        other = cams.get(pair) if isinstance(pair, str) else None
        if pair == name or not isinstance(other, dict):
            out.append((where, "D5", "must", f"its pair {_show(pair)} is not another setup of this scene; the setups are: {_choices(n for n in cams if n != name)}"))
        elif other.get("pair") != name:
            out.append((where, "D5", "must", f"it names {pair} as its pair, but {pair} does not name it back; a pair is two setups that name each other"))
        elif other.get("kind") != kind:
            out.append((where, "D5", "must", f"it is {_a(kind)} {kind} paired with {pair}, a {_show(other.get('kind'))}; a matching reverse is the same kind of setup"))
        elif isinstance(on, str) and other.get("subject") == on:
            out.append((where, "D5", "must", f"it and its pair {pair} are both on {on}; a matching reverse is on the other person"))
    return out


def _same_scene(shot, scene):
    """A shot belongs to a scene when the two ids read the same: scene '2' on a shot matches id 2 on the scene."""
    a, b = shot.get("scene"), scene["id"]
    return isinstance(a, (str, int)) and not isinstance(a, bool) and str(a) == str(b)


def _scene_shots(scene, shots):
    return [s for s in shots if isinstance(s, dict) and _same_scene(s, scene) and s.get("status") != "cut" and not s.get("make")]


def shot_setup_problems(scene, shots):
    """D4: a shot may only use a setup of its scene's sheet."""
    cams = _dict(scene.get("cameras"))
    out = []
    for s in _scene_shots(scene, shots):
        setup = s.get("camera_setup")
        if setup and _name(setup, cams) is None:
            out.append((str(s.get("id")), "D4", "must", f"camera_setup {_show(setup)} is not a setup of scene {scene['id']}; choose one of: {_choices(cams)}"))
    return out


def aim_cameras(sheet):
    """Code, not the model, does the aiming: every camera's `facing` is set from the places and the subject, so a setup points at what
    it is on by construction (Dec 10: 7 of 9 real plan problems were cameras aimed a quarter turn off by the model's own numbers).
    A subject's setup faces the subject; a master, two-shot or profile faces the middle of the angle the people take up from the camera; an insert faces its mark.
    Returns a copy; a camera that cannot be aimed (no place, subject not on the plan) keeps what it had."""
    import copy
    sheet = copy.deepcopy(sheet) if isinstance(sheet, dict) else sheet
    if not isinstance(sheet, dict) or not isinstance(sheet.get("cameras"), dict):
        return sheet
    scene = {"id": "x", "marks": sheet.get("marks"), "cast": {w: w for w in _dict(_dict(sheet.get("staging")).get("places"))}, "staging": sheet.get("staging")}
    spots, marks = _spots(scene), _dict(sheet.get("marks"))
    wide = [w for w in people(scene) if w in spots]
    for c in sheet["cameras"].values():
        at = _point(c.get("at")) if isinstance(c, dict) else None
        if at is None:
            continue
        subject = c.get("subject")
        if isinstance(subject, str) and subject in spots:
            target = _spots_for(scene, c).get(subject, spots[subject])
        elif isinstance(subject, str) and _point(marks.get(subject)):
            target = _point(marks.get(subject))
        elif c.get("kind") in WIDE or c.get("kind") == "profile" or not subject:
            bearings = [math.degrees(math.atan2(spots[w][1] - at[1], spots[w][0] - at[0])) for w in wide if math.dist(at, spots[w]) > 0.01]
            if bearings:                    # the middle of the angle the people take up from here, so a lens that is wide enough holds them all
                ref = bearings[0]
                rel = [(b - ref + 180) % 360 - 180 for b in bearings]
                c["facing"] = round((ref + (min(rel) + max(rel)) / 2) % 360, 1)
            continue
        else:
            target = None
        if target is not None and math.dist(at, target) > 0.01:
            c["facing"] = round(math.degrees(math.atan2(target[1] - at[1], target[0] - at[0])), 1)
    return sheet


def aim_problems(scene):
    """D9: a camera must point at somebody. facing is in degrees the way Studio's blocking check reads it: 0 is toward +x,
    90 toward +y, counterclockwise (the same as atan2(dy, dx)). A director who reads 0 as 'north' aims every setup a quarter
    turn off, the staging check passes, and the plan check then reports half the cast "behind the camera" (Dec 10, run 2)."""
    sid, st = scene["id"], _dict(scene.get("staging"))
    marks, places = _dict(scene.get("marks")), _dict(st.get("places"))
    spots = {}
    for who, pl in places.items():
        at = _point(marks.get(pl.get("at"))) if isinstance(pl, dict) and isinstance(pl.get("at"), str) else None
        if at:
            spots[who] = at
    out = []
    if not spots:
        return out
    for name, c in _dict(scene.get("cameras")).items():
        if not isinstance(c, dict) or c.get("kind") == "insert":
            continue
        at, facing, lens = _point(c.get("at")), _number(c.get("facing")), _number(c.get("lens", 35))
        if at is None or facing is None or isinstance(c.get("facing"), str) or not lens or lens <= 0:
            continue
        subject = c.get("subject")
        if isinstance(subject, str) and subject not in spots:
            continue                       # aimed at a prop, not a person
        spots = _spots_for(scene, c) if isinstance(subject, str) else spots
        half = math.degrees(math.atan(18.0 / lens)) + 8
        seen_spots = {subject: spots[subject]} if isinstance(subject, str) else spots      # a setup on someone has to hold that person
        bearings = {w: math.degrees(math.atan2(p[1] - at[1], p[0] - at[0])) for w, p in seen_spots.items() if math.dist(at, p) > 0.01}
        if not bearings:
            continue
        if not any(abs((b - facing + 180) % 360 - 180) <= half for b in bearings.values()):
            want = round(min(bearings.values(), key=lambda b: abs((b - facing + 180) % 360 - 180)))
            out.append((f"scene {sid}, setup {name}", "D9", "must",
                        f"facing {facing:g} points at nobody: with this lens the frame covers {facing - half:g} to {facing + half:g} degrees and the people are at "
                        + ", ".join(f"{w} {round(b)}" for w, b in sorted(bearings.items()))
                        + f". Degrees run counterclockwise from +x (0 is toward +x, 90 toward +y, 180 toward -x, 270 toward -y); try about {want}"))
    return out


def setup_count_problems(scene):
    """D8: more than MAX_SETUPS setups is refused (it was advice, and the director wrote 7 twice, the second time with the advice in its prompt, Dec 10)."""
    cams = _dict(scene.get("cameras"))
    if len(cams) <= MAX_SETUPS:
        return []
    return [(f"scene {scene['id']}", "D8", "must",
             f"{len(cams)} camera setups; at most {MAX_SETUPS} are allowed. Cover the scene from a few positions used many times: merge setups that differ little "
             f"in place or lens, and let a shot reuse a setup. Setups now: {_choices(cams)}")]


def _rooms(scene):
    """How many rooms the scene's floor plan covers (0 when it cannot tell): a rooms list, or the per-room looks, or the stated count."""
    fp = scene.get("floor_plan")
    n = 0
    if isinstance(fp, dict):
        rooms = fp.get("rooms")
        if isinstance(rooms, list):
            n = len(rooms)
        looks = [k for k in fp if isinstance(k, str) and k.startswith("look-")]
        n = max(n, len(looks))
        for k, v in fp.items():
            if isinstance(k, str) and "房间数" in k:
                m = re.search(r"\d+", f"{k} {v}")
                n = max(n, int(m.group()) if m else 0)
    return n


def moves_required_problems(scene):
    """P7: a scene over several rooms has people who change place; an empty moves list needs a stated reason (staging.stays_put).
    The Dec 10 real run wrote no moves for an apartment of entry, living room and corridor, and the shot plan then moved people five times with none listed."""
    st = _dict(scene.get("staging"))
    if st.get("moves") or _rooms(scene) < 2:
        return []
    why = st.get("stays_put")
    if isinstance(why, str) and len(why.split()) >= 3:
        return []
    return [(f"scene {scene['id']}", "P7", "must",
             f"the floor plan covers {_rooms(scene)} rooms, so someone has to go from one to another, and the sheet lists no moves. List every change of place under "
             f"staging.moves as {{who, from, to, beat}} (marks: {_choices(_dict(scene.get('marks')))}); or, if nobody leaves their mark, say why in one line under staging.stays_put")]


def frame_people(scene, c):
    """The people a setup has to hold in frame, by its kind: everyone for a master, two-shot or profile; the subject alone for an
    over the shoulder, a single or a follow (the shoulder in an over the shoulder is the camera's own side, partly seen at the edge, and
    is not asked to be inside the frame). The plan check expects exactly these to be in frame when a shot lists them."""
    cast = list(people(scene))
    kind, subject = c.get("kind"), c.get("subject")
    if kind in WIDE or kind == "profile":
        return cast
    if kind in ("over_shoulder", "angled_single", "pov_single", "follow") and isinstance(subject, str):
        return [subject]
    return []


def _spots_for(scene, c):
    """Where everyone stands for setup c: at their places, except the camera's own subject, who stands at `subject_at` when the setup
    names one (a subject who walks needs one setup per mark where he is shot: the over the shoulder behind her only holds him by the door
    while it is aimed at the door; Dec 11, S09, S10, S15, S18, S20 on luozhen-yangye-3)."""
    out = dict(_spots(scene))
    mark, subject = c.get("subject_at"), c.get("subject")
    p = _point(_dict(scene.get("marks")).get(mark)) if isinstance(mark, str) else None
    if p and isinstance(subject, str):
        out[subject] = p
    return out


def _spots(scene):
    marks, places = _dict(scene.get("marks")), _dict(_dict(scene.get("staging")).get("places"))
    out = {}
    for who, pl in places.items():
        at = _point(marks.get(pl.get("at"))) if isinstance(pl, dict) and isinstance(pl.get("at"), str) else None
        if at:
            out[who] = at
    return out


def in_frame(scene, c):
    """([people in frame], [(person, why not)]) for setup c, by the plan check's own projection (blocking.project), at each person's place."""
    import blocking
    spots, shown, hidden = _spots_for(scene, c), [], []
    at, facing, lens = _point(c.get("at")), _number(c.get("facing")), _number(c.get("lens", 35))
    if at is None or facing is None or isinstance(c.get("facing"), str) or not lens or lens <= 0:
        return shown, hidden
    cam = {"at": at, "facing": facing, "lens": lens, "aspect": c.get("aspect", "9:16")}
    for who, spot in sorted(spots.items()):
        u, _depth, _ = blocking.project(cam, spot)
        if u is None:
            hidden.append((who, "behind the camera"))
        elif abs(u) > 1:
            hidden.append((who, "out of frame " + ("left" if u < 0 else "right")))
        else:
            shown.append(who)
    return shown, hidden


def holds_at(scene, c, mark):
    """True when setup c has a person standing at `mark` inside its frame (the plan check's own projection)."""
    import blocking
    p = _point(_dict(scene.get("marks")).get(mark))
    at, facing, lens = _point(c.get("at")), _number(c.get("facing")), _number(c.get("lens", 35))
    if p is None or at is None or facing is None or isinstance(c.get("facing"), str) or not lens or lens <= 0:
        return False
    u, _d, _b = blocking.project({"at": at, "facing": facing, "lens": lens, "aspect": c.get("aspect", "9:16")}, p)
    return u is not None and abs(u) <= 1


def frame_problems(scene):
    """D10: every person a setup has to hold is in its frame, judged by the plan check's own test. The staging check once passed
    sheets whose setups the plan check then failed for people standing at their own marks (Dec 10: 8 out of frame, 2 behind the camera)."""
    import blocking
    sid, out = scene["id"], []
    for name, c in _dict(scene.get("cameras")).items():
        if not isinstance(c, dict) or c.get("kind") == "insert":
            continue
        spots = _spots_for(scene, c)
        need = [w for w in frame_people(scene, c) if w in spots]
        if not need:
            continue
        shown, hidden = in_frame(scene, c)
        miss = [(w, why) for w, why in hidden if w in need]
        if not miss:
            continue
        at, lens = _point(c.get("at")), _number(c.get("lens", 35))
        bearings = [math.degrees(math.atan2(spots[w][1] - at[1], spots[w][0] - at[0])) for w in need if math.dist(at, spots[w]) > 0.01]
        fix = ""
        if bearings:
            ref = bearings[0]
            rel = [(b - ref + 180) % 360 - 180 for b in bearings]
            centre = (ref + (min(rel) + max(rel)) / 2) % 360
            half = 0.0
            for w in need:
                dx, dy = spots[w][0] - at[0], spots[w][1] - at[1]
                fwd = dx * math.cos(math.radians(centre)) + dy * math.sin(math.radians(centre))
                right = dx * math.sin(math.radians(centre)) - dy * math.cos(math.radians(centre))
                half = max(half, abs(right) / fwd if fwd > 0.05 else 99)
            if half < 99:
                widest = blocking.SENSOR_W / (2 * half * 1.05) if half else 999
                lenses = [x for x in STANDARD_LENSES if x <= widest]
                turned = abs((centre - (_number(c.get("facing")) or 0) + 180) % 360 - 180) > 3      # Studio already aims it; then only the lens or the distance is wrong
                lens_part = (f"use {max(lenses)} mm or wider" if lenses and lens and max(lenses) < lens else
                             "step the camera back; no lens this wide holds them" if not lenses else "")
                fix = (f" Turn it to about {round(centre)} degrees" + (f" and {lens_part}" if lens_part else "") + "." if turned
                       else f" It is aimed at them already, so {lens_part or 'move the camera back'}.")
            else:
                fix = " Move the camera back so everyone is in front of it."
        out.append((f"scene {sid}, setup {name}", "D10", "must",
                    f"a {c.get('kind')} has to hold {', '.join(need)}, and from here " + "; ".join(f"{w} is {why}" for w, why in miss)
                    + "." + fix + " (the plan check uses the same test and would fail any shot that lists them)"))
    return out


def _size(scene, c):
    """How big the subject is on screen from this setup: lens over distance. None when it cannot be measured."""
    on = c.get("subject")
    marks = _dict(scene.get("marks"))
    place = _dict(_dict(scene.get("staging")).get("places")).get(on) if isinstance(on, str) else None
    spot = _point(marks.get(place.get("at"))) if isinstance(place, dict) and isinstance(place.get("at"), str) else None
    at, lens = _point(c.get("at")), _number(c.get("lens", 35))
    if at is None or spot is None or lens is None:
        return None
    d = math.dist(at, spot)
    return lens / d if d > 0 else None


def advice(scene):
    """C2 and D6, on the sheet alone."""
    sid, st = scene["id"], _dict(scene.get("staging"))
    cast = people(scene)
    cams = {n: c for n, c in _dict(scene.get("cameras")).items() if isinstance(c, dict)}
    out = []
    kinds = [c.get("kind") for c in cams.values() if isinstance(c.get("kind"), str)]
    if len(cast) >= 2 and st.get("pattern") in ("I", "A", "L") and not any(k in WIDE for k in kinds):
        out.append((f"scene {sid}", "D6", "advice",
                    "no setup is a master or a two-shot; one setup that holds everyone lets the viewer place them"))
    owner = _name(st.get("owner"), cast)
    if owner:
        best = {}
        for name, c in cams.items():
            if isinstance(c.get("kind"), str) and c.get("kind") in SINGLES and _name(c.get("subject"), cast):
                size = _size(scene, c)
                if size is not None and size > best.get(c["subject"], (0, None))[0]:
                    best[c["subject"]] = (size, name)
        mine = best.get(owner)
        for who, (size, name) in sorted(best.items()):
            if mine and who != owner and size > mine[0] * 1.15:
                out.append((f"scene {sid}", "C2", "advice",
                            f"this is {cast[owner]}'s scene, but the closest setup on {cast[who]} ({name}) is tighter than the "
                            f"closest on {cast[owner]} ({mine[1]}); the scene's owner is usually at least as close"))
    return out


# ---- slice 3: the whole space, moves, crossing, coverage, and why the camera moves --------------------------------
# Each field is checked whenever it is present. It is REQUIRED only when the caller passes slice3=True, so the first
# version of the staging step (which does not write these yet) is not failed for leaving them out.

CROSSINGS = ("new_sight_line", "person_moves", "camera_moves", "cutaway")
PURPOSES = ("follow", "reveal", "connect", "into_action", "out_of_action")
STILL_MOVES = ("", "static", "none", "locked", "locked_off", "fixed", "still", "hold", "no_move", "static_shot", "tripod",
               "rack_focus", "focus_pull")      # the camera itself does not travel


def beat_id(text):
    """'B08 事务对白·钥匙' -> 'B08'; 'b06：开场' -> 'B06'; 'S2-B5 ...' -> 'S2-B5'. The beat id at the start of a shot's beat
    field, or of a coverage key. Free text that does not start with an id ('she lays a path of light') has none: None."""
    if not isinstance(text, (str, int)) or isinstance(text, bool):
        return None
    m = re.match(r"\s*([A-Za-z]*\d+(?:-[A-Za-z]*\d+)?)(?![A-Za-z0-9])", str(text))
    return m.group(1).upper() if m else None


def whole_space_problems(scene, required=False):
    """S10: one setup is named as showing the whole room. Studio's rule: it comes first."""
    sid = scene["id"]
    st = _dict(scene.get("staging"))
    cams = _dict(scene.get("cameras"))
    where = f"scene {sid}"
    ws = st.get("whole_space")
    if ws is None:
        return [(where, "S10", "must", f"no setup is named as showing the whole space; give whole_space as {{setup, when}} with "
                 f"a setup from: {_choices(cams)}")] if required else []
    if not cams:
        return []                         # D4 already says there are no setups
    if not isinstance(ws, dict):
        return [(where, "S10", "must", f"whole_space is {_show(ws)}; it is {{setup, when}} with a setup from: {_choices(cams)}")]
    if _name(ws.get("setup"), cams) is None:
        got = ws.get("setup")
        return [(where, "S10", "must", f"whole_space names {_show(got)}, not a setup of this scene; choose one of: {_choices(cams)}")]
    out = []
    when = ws.get("when")
    if when not in ("early", "held_back"):
        out.append((where, "S10", "must", f"whole_space.when is {_show(when)}; choose one of: early, held_back"))
    elif when == "held_back":
        out.append((where, "S10", "advice", "the shot of the whole space is held back as a reveal; Studio's rule is master first, "
                    "so keep this only if Grace asked for a reveal in this scene"))
    kind = _dict(cams.get(ws["setup"])).get("kind")
    if isinstance(kind, str) and kind in KINDS and kind not in WIDE:
        out.append((where, "S10", "advice", f"the setup named for the whole space ({ws['setup']}) is {_a(kind)} {kind}; a master or a two-shot shows a room best"))
    return out


def crossing_problems(scene, required=False):
    """S2: the camera does not cross the line; if Grace asked for a crossing, the sheet says how."""
    st = _dict(scene.get("staging"))
    where = f"scene {scene['id']}"
    crossing = st.get("crossing")
    if crossing is None:
        return [(where, "S2", "must", "say whether the camera crosses the line: crossing is none, or a list of "
                 f"{{method, beat}} with method one of: {_choices(CROSSINGS)}")] if required else []
    if crossing == "none" or crossing == []:
        return []
    if not isinstance(crossing, list):
        return [(where, "S2", "must", f"crossing is {_show(crossing)}; it is none, or a list of {{method, beat}} with method one of: {_choices(CROSSINGS)}")]
    out = []
    for i, c in enumerate(crossing, 1):
        method = c.get("method") if isinstance(c, dict) else None
        if not (isinstance(method, str) and method in CROSSINGS):
            out.append((where, "S2", "must", f"crossing {i} has method {_show(method)}; choose one of: {_choices(CROSSINGS)}"))
        elif beat_id(c.get("beat")) is None:
            out.append((where, "S2", "must", f"crossing {i} ({method}) does not say in which beat it happens"))
    if not out:
        out.append((where, "S2", "advice", f"the camera crosses the line {len(crossing)} time{'s' if len(crossing) != 1 else ''}; Studio's rule is no "
                    "crossing in a third-person scene, so keep this only if Grace asked for it in this scene"))
    return out


def move_problems(scene, shots=()):
    """P6: a listed move is real, and anyone a shot puts somewhere new has a move that took them there."""
    sid = scene["id"]
    st = _dict(scene.get("staging"))
    cast = _dict(scene.get("cast"))
    marks = _dict(scene.get("marks"))
    where = f"scene {sid}"
    moves = st.get("moves")
    if moves is not None and not isinstance(moves, list):
        return [(where, "P6", "must", f"moves is {_show(moves)}; it is a list of {{who, from, to, beat}}")]
    out, good = [], []
    for i, m in enumerate(moves or [], 1):
        if not isinstance(m, dict):
            out.append((where, "P6", "must", f"move {i} is {_show(m)}; it is {{who, from, to, beat}}"))
            continue
        who, a, b = m.get("who"), m.get("from"), m.get("to")
        if _name(who, cast) is None:
            out.append((where, "P6", "must", f"move {i} is for {_show(who)}, not in this scene; the cast is: {_choices(cast)}"))
        elif _name(a, marks) is None or _name(b, marks) is None:
            out.append((where, "P6", "must", f"move {i} ({who}) goes from {_show(a)} to {_show(b)}; both must be marks: {_choices(marks)}"))
        elif a == b:
            out.append((where, "P6", "must", f"move {i} ({who}) starts and ends on {a}; a move goes somewhere"))
        elif beat_id(m.get("beat")) is None:
            out.append((where, "P6", "must", f"move {i} ({who}, {a} to {b}) does not say in which beat it happens"))
        else:
            good.append((who, a, b))
    # where each person is, shot by shot, against the moves that are listed
    places = _dict(st.get("places"))
    here = {who: p.get("at") for who, p in places.items() if isinstance(p, dict) and _name(p.get("at"), marks)}
    for s in _scene_shots(scene, shots):
        for who, b in _dict(s.get("blocking")).items():
            if not isinstance(b, dict) or _name(who, cast) is None:
                continue
            start = b.get("start", b.get("at"))
            end = b.get("end", start)
            for spot in (start, end):
                if _name(spot, marks) is None or who not in here or spot == here[who]:
                    continue
                if (who, here[who], spot) not in good:
                    out.append((str(s.get("id")), "P6", "must",
                                f"{who} is at {spot} here and was last at {here[who]}, and the sheet lists no move from {here[who]} to {spot}; "
                                f"add it under moves as {{who: {who}, from: {here[who]}, to: {spot}, beat: ...}}, or keep them at {here[who]}"))
                here[who] = spot
    return out


def coverage_problems(scene, shots=(), required=False):
    """D7 on the sheet: every beat names its setups, and a shot uses one of the setups its beat was given."""
    sid = scene["id"]
    st = _dict(scene.get("staging"))
    cams = _dict(scene.get("cameras"))
    where = f"scene {sid}"
    coverage = st.get("coverage")
    mine = _scene_shots(scene, shots)
    if not cams:
        return []                         # D4 already says there are no setups
    if coverage is None:
        return [(where, "D7", "must", "no coverage: say which setups cover which beats, as {beat id: [setup, ...]}")] if required else []
    if not isinstance(coverage, dict):
        return [(where, "D7", "must", f"coverage is {_show(coverage)}; it is {{beat id: [setup, ...]}}")]
    out, by_beat = [], {}
    for key, setups in coverage.items():
        b = beat_id(key)
        if b is None:
            out.append((where, "D7", "must", f"coverage has the key {_show(key)}; a key is a beat id such as B08"))
            continue
        setups = [setups] if isinstance(setups, str) else setups
        if not isinstance(setups, list) or not setups:
            out.append((where, "D7", "must", f"beat {b} lists no setups; choose from: {_choices(cams)}"))
            continue
        unknown = [x for x in setups if _name(x, cams) is None]
        if unknown:
            out.append((where, "D7", "must", f"beat {b} is covered by {_choices(_show(x) for x in unknown)}, not a setup of this scene; choose from: {_choices(cams)}"))
        by_beat[b] = [x for x in setups if _name(x, cams)]
    for s in mine:
        b = beat_id(s.get("beat"))
        setup = s.get("camera_setup")
        if b is None or not isinstance(setup, str):
            continue
        if b not in by_beat:
            out.append((str(s.get("id")), "D7", "must", f"its beat {b} has no coverage on the staging sheet; the sheet covers: {_choices(by_beat)}"))
        elif setup in cams and setup not in by_beat[b]:
            out.append((str(s.get("id")), "D7", "must", f"it uses {setup}, but the sheet covers beat {b} with: {_choices(by_beat[b])}"))
    return out


def move_purpose_problems(scene, shots=(), required=False):
    """C5: a camera move has one reason. On the shot, written by the Cinematographer."""
    out = []
    for s in _scene_shots(scene, shots):
        move = s.get("camera_move")
        moving = isinstance(move, str) and "_".join(move.lower().replace("-", " ").split()) not in STILL_MOVES
        purpose = s.get("move_purpose")
        if purpose is None and not (moving and required):
            continue
        if purpose is not None and "camera_move" not in s:
            continue                      # the move is not written yet, so there is nothing to compare with
        if not moving:
            out.append((str(s.get("id")), "C5", "must", f"move_purpose is {_show(purpose)} on a shot whose camera does not move; remove it"))
        elif not (isinstance(purpose, str) and purpose in PURPOSES):
            out.append((str(s.get("id")), "C5", "must", f"the camera does a {move} and its reason (move_purpose) is {_show(purpose)}; choose one of: {_choices(PURPOSES)}"))
    return out


def problems(scene_by_id, shots=(), props=None, slice3=False):
    """-> [(where, rubric id, 'must' | 'advice', text)] for every scene that has a staging sheet.
    slice3: also REQUIRE whole_space, crossing, coverage and move_purpose (they are always checked when present)."""
    out = []
    for sid, scene in scene_by_id.items():
        if not isinstance(scene, dict) or not isinstance(scene.get("staging"), dict):
            continue
        scene = dict(scene, id=scene.get("id", sid))
        out += bystander_problems(scene)
        out += place_problems(scene)
        out += pattern_problems(scene)
        out += owner_problems(scene)
        out += camera_problems(scene, props)
        out += aim_problems(scene)
        out += frame_problems(scene)
        out += setup_count_problems(scene)
        out += moves_required_problems(scene)
        rows = list(shots or ())
        out += shot_setup_problems(scene, rows)
        out += whole_space_problems(scene, slice3)
        out += crossing_problems(scene, slice3)
        out += move_problems(scene, rows)
        out += coverage_problems(scene, rows, slice3)
        out += move_purpose_problems(scene, rows, slice3)
        out += advice(scene)
    return out


def lines(findings, level=None):
    return [f"{where}: {text} (rubric {rid})" for where, rid, lv, text in findings if level in (None, lv)]


if __name__ == "__main__":
    import os
    import sys

    import blocking as B
    from lgc import yload

    d = sys.argv[1]
    shots_doc = yload(os.path.join(d, "shots.yaml")) or {}
    found = problems(B.load_scenes(d), shots_doc.get("shots") or [])
    for row in lines(found):
        print(row)
    print(f"{sum(1 for f in found if f[2] == 'must')} must, {sum(1 for f in found if f[2] == 'advice')} advice")
