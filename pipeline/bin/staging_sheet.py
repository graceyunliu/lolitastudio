#!/usr/bin/env python3
"""Checks on the staging sheet (AGE-445, slice 1). The contract is docs/specs/SPEC-staging-sheet-2026-12-10.md.

The staging sheet is the `staging` block of a scene in scenes.yaml plus three fields on each camera (`kind`, `on`,
`pair`). The Staging director writes it; these checks read it. No picture is looked at and no model is asked.

A scene with no `staging` block is an older project and every check here stays silent for it.

`problems()` returns [(where, rubric id, "must" | "advice", text)], the same shape as staging_checks.problems.
"must" means the sheet goes back to the Staging director; each "must" text names the valid choices so the seat knows
what right looks like. "advice" is shown to Grace and never blocks.

Not wired into any step. The staging step (Codex) calls problems() on the sheet before Grace sees it.
"""
import math

PATTERNS = ("I", "A", "L", "single", "none")
KINDS = ("master", "two_shot", "over_shoulder", "angled_single", "pov_single", "profile", "insert", "follow")
NEEDS_SUBJECT = ("over_shoulder", "angled_single", "pov_single", "insert", "follow")
SINGLES = ("angled_single", "pov_single", "over_shoulder")
WIDE = ("master", "two_shot")
_INSIDE = {"over_shoulder": "inside", "pov_single": "inside", "master": "outside", "two_shot": "outside",
           "profile": "outside", "angled_single": "outside"}


def inside(kind):
    """Rubric C3, worked out and never asked: 'inside', 'outside', or None for an insert or a follow."""
    return _INSIDE.get(kind)


def _choices(values):
    return ", ".join(str(v) for v in values)


def _prop_ids(scene, props):
    own = {p.get("id") for p in (scene.get("recurring_props") or []) if isinstance(p, dict) and p.get("id")}
    return own | set(props or ())


def _people_count(scene):
    return len(scene.get("cast") or {})


def pattern_problems(scene):
    """D1 and D3: the pattern is named, fits the number of people, and a group names its pairs."""
    sid, st = scene["id"], scene.get("staging") or {}
    cast = scene.get("cast") or {}
    n = len(cast)
    where = f"scene {sid}"
    pattern = st.get("pattern")
    if pattern not in PATTERNS:
        return [(where, "D1", "must", f"the staging pattern is {'missing' if pattern is None else repr(pattern)}; choose one of: {_choices(PATTERNS)}")]
    out = []
    if pattern == "single" and n >= 2:
        out.append((where, "D1", "must", f"the pattern is 'single' but the scene has {n} people; use I for two, A or L for three or more, or none"))
    if pattern in ("A", "L") and n < 3:
        out.append((where, "D1", "must", f"pattern {pattern} needs three or more people and the scene has {n}; two people are always pattern I"))
    if pattern == "I" and n < 2:
        out.append((where, "D1", "must", "pattern I needs two people and the scene has fewer; use 'single'"))
    exchanges = st.get("exchanges") or []
    if (pattern in ("A", "L") or (pattern == "I" and n >= 3)) and not exchanges:
        out.append((where, "D3", "must",
                    f"with {n} people the line belongs to one pair at a time; list the pairs under exchanges, each as "
                    f"{{pair: [id, id], beats: [...]}}, from: {_choices(cast)}"))
    for i, ex in enumerate(exchanges, 1):
        pair = (ex or {}).get("pair") if isinstance(ex, dict) else None
        if not (isinstance(pair, (list, tuple)) and len(pair) == 2):
            out.append((where, "D3", "must", f"exchange {i} needs a pair of two people from: {_choices(cast)}"))
            continue
        unknown = [p for p in pair if p not in cast]
        if unknown:
            out.append((where, "D3", "must", f"exchange {i} names {_choices(unknown)}, not in this scene; the people are: {_choices(cast)}"))
        elif pair[0] == pair[1]:
            out.append((where, "D3", "must", f"exchange {i} pairs {pair[0]} with themselves; a pair is two different people"))
    return out


def place_problems(scene):
    """D2 on the sheet: everyone in the scene starts on a real mark and faces something."""
    sid, st = scene["id"], scene.get("staging") or {}
    cast = scene.get("cast") or {}
    marks = scene.get("marks") or {}
    places = st.get("places") or {}
    out = []
    for who in cast:
        place = places.get(who)
        where = f"scene {sid}, {who}"
        if not isinstance(place, dict) or place.get("at") not in marks:
            got = place.get("at") if isinstance(place, dict) else None
            out.append((where, "D2", "must", f"where they start is {'missing' if got is None else repr(got)}; choose a mark: {_choices(marks)}"))
            continue
        facing = place.get("facing")
        ok = isinstance(facing, (int, float)) or facing in marks or (facing in cast and facing != who)
        if not ok:
            out.append((where, "D2", "must",
                        f"what they face is {'missing' if facing is None else repr(facing)}; choose a mark, another person, or degrees: "
                        f"{_choices(list(marks) + [c for c in cast if c != who])}"))
    for who in places:
        if who not in cast:
            out.append((f"scene {sid}", "D2", "must", f"a place is given for {who!r}, who is not in this scene; the people are: {_choices(cast)}"))
    return out


def owner_problems(scene):
    """C1: whose scene it is."""
    st = scene.get("staging") or {}
    cast = scene.get("cast") or {}
    owner = st.get("owner")
    if owner == "neutral" or owner in cast:
        return []
    return [(f"scene {scene['id']}", "C1", "must",
             f"whose scene it is is {'missing' if owner is None else repr(owner)}; choose one of: {_choices(list(cast) + ['neutral'])}")]


def camera_problems(scene, props=None):
    """D4 and D5: every setup has a kind, a subject where the kind needs one, and a pair that is returned."""
    sid = scene["id"]
    cast = scene.get("cast") or {}
    cams = scene.get("cameras") or {}
    marks = scene.get("marks") or {}
    prop_ids = _prop_ids(scene, props)
    out = []
    for name, c in cams.items():
        c = c if isinstance(c, dict) else {}
        where = f"scene {sid}, setup {name}"
        kind = c.get("kind")
        if kind not in KINDS:
            out.append((where, "D4", "must", f"the setup's kind is {'missing' if kind is None else repr(kind)}; choose one of: {_choices(KINDS)}"))
            continue
        on = c.get("on")
        if kind in NEEDS_SUBJECT or (kind == "profile" and on is not None):
            allowed = list(cast) + (sorted(prop_ids) + sorted(marks) if kind == "insert" else [])
            if on not in allowed:
                what = "a person, a recurring prop or a mark" if kind == "insert" else "a person"
                out.append((where, "D4", "must",
                            f"a {kind} is on {what}, and 'on' is {'missing' if on is None else repr(on)}; choose one of: {_choices(allowed)}"))
        pair = c.get("pair")
        if pair is None:
            continue
        other = cams.get(pair)
        if pair == name or not isinstance(other, dict):
            out.append((where, "D5", "must", f"its pair {pair!r} is not another setup of this scene; the setups are: {_choices(n for n in cams if n != name)}"))
        elif other.get("pair") != name:
            out.append((where, "D5", "must", f"it names {pair} as its pair, but {pair} does not name it back; a pair is two setups that name each other"))
        elif other.get("kind") != kind:
            out.append((where, "D5", "must", f"it is a {kind} paired with {pair}, a {other.get('kind')}; a matching reverse is the same kind of setup"))
        elif on is not None and other.get("on") == on:
            out.append((where, "D5", "must", f"it and its pair {pair} are both on {on}; a matching reverse is on the other person"))
    return out


def shot_setup_problems(scene, shots):
    """D4: a shot may only use a setup of its scene's sheet."""
    cams = scene.get("cameras") or {}
    out = []
    for s in shots:
        if s.get("scene") != scene["id"] or s.get("status") == "cut" or s.get("make"):
            continue
        setup = s.get("camera_setup")
        if setup and setup not in cams:
            out.append((s["id"], "D4", "must", f"camera_setup {setup!r} is not a setup of scene {scene['id']}; choose one of: {_choices(cams)}"))
    return out


def _size(scene, c):
    """How big the subject is on screen from this setup: lens over distance. None when it cannot be measured."""
    on = c.get("on")
    marks = scene.get("marks") or {}
    at = c.get("at")
    place = ((scene.get("staging") or {}).get("places") or {}).get(on)
    spot = marks.get(place.get("at")) if isinstance(place, dict) else marks.get(on)
    if not (isinstance(at, (list, tuple)) and isinstance(spot, (list, tuple)) and len(at) == 2 and len(spot) == 2):
        return None
    d = math.dist(at, spot)
    return float(c.get("lens", 35)) / d if d > 0 else None


def advice(scene):
    """C2 and D6, on the sheet alone."""
    sid, st = scene["id"], scene.get("staging") or {}
    cast = scene.get("cast") or {}
    cams = {n: c for n, c in (scene.get("cameras") or {}).items() if isinstance(c, dict)}
    out = []
    if len(cast) >= 2 and st.get("pattern") in ("I", "A", "L") and not any(c.get("kind") in WIDE for c in cams.values()):
        out.append((f"scene {sid}", "D6", "advice",
                    "no setup is a master or a two-shot; one setup that holds everyone lets the viewer place them"))
    owner = st.get("owner")
    if owner in cast:
        best = {}
        for name, c in cams.items():
            if c.get("kind") in SINGLES and c.get("on") in cast:
                size = _size(scene, c)
                if size is not None and size > best.get(c["on"], (0, None))[0]:
                    best[c["on"]] = (size, name)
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
        if not isinstance(scene.get("staging"), dict):
            continue
        scene = dict(scene, id=scene.get("id", sid))
        out += place_problems(scene)
        out += pattern_problems(scene)
        out += owner_problems(scene)
        out += camera_problems(scene, props)
        out += shot_setup_problems(scene, list(shots))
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
