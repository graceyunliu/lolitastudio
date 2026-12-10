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


def _number(value):
    """A number from 85, 85.0, "85" or "85mm"; None for anything else."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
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
    for name, c in cams.items():
        where = f"scene {sid}, setup {name}"
        if not isinstance(c, dict):
            out.append((where, "D4", "must", f"the setup is {_show(c)}; it is {{at: [x, y], facing, lens, height, kind, subject, pair}}"))
            continue
        if _point(c.get("at")) is None:
            out.append((where, "D4", "must", f"where the camera stands ('at') is {_show(c.get('at'))}; give [x, y] in metres"))
        for field, unit in (("lens", "millimetres, as a number: 35, 50, 85"), ("height", "metres, as a number: 1.5")):
            if field in c and _number(c[field]) is None:
                out.append((where, "D4", "must", f"{field} is {_show(c[field])}; give {unit}"))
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
            out.append((where, "D5", "must", f"it is a {kind} paired with {pair}, a {_show(other.get('kind'))}; a matching reverse is the same kind of setup"))
        elif isinstance(on, str) and other.get("subject") == on:
            out.append((where, "D5", "must", f"it and its pair {pair} are both on {on}; a matching reverse is on the other person"))
    return out


def shot_setup_problems(scene, shots):
    """D4: a shot may only use a setup of its scene's sheet."""
    cams = _dict(scene.get("cameras"))
    out = []
    for s in shots:
        if not isinstance(s, dict) or s.get("scene") != scene["id"] or s.get("status") == "cut" or s.get("make"):
            continue
        setup = s.get("camera_setup")
        if setup and _name(setup, cams) is None:
            out.append((str(s.get("id")), "D4", "must", f"camera_setup {_show(setup)} is not a setup of scene {scene['id']}; choose one of: {_choices(cams)}"))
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


def problems(scene_by_id, shots=(), props=None):
    """-> [(where, rubric id, 'must' | 'advice', text)] for every scene that has a staging sheet."""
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
        out += shot_setup_problems(scene, list(shots or ()))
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
