"""Valid names for a shot plan, built per project, and patch repairs (Grace, Dec 10 2026).

The luozhen-yangye-3 plan test: the Production designer drew the apartment as one scene with three rooms, and the
Cinematographer wrote the room names (玄关, 客厅) where the scene goes. Eleven of 38 problems came from that one mix-up.
Then the repair round resent the whole 45 KB plan with the full reading list, asked for the complete plan back, and ran
out its 30 minutes. So:
- the scene, room, prop and shot names are fixed choices in the response schema, built from this project's own files;
- a wrong name is reported with the names that exist;
- a repair round sends only the failing rows and merges the rows that come back;
- every problem is shown to Grace, grouped by cause.
"""
import copy
import re

import prop_refs


def _s(x):
    return str(x) if x is not None else ""


def names(scene_rows, floor_plans=None, artifact=None, shots_doc=None):
    """{scenes: [scene id], rooms: {scene id: [room id]}, props: {scene id: [prop id]}, shots: [shot id]} for this project.
    Scene ids keep their type (a scene can be 1 or "第1场")."""
    scenes, rooms, props, aliases = [], {}, {}, {}
    for row in scene_rows or []:
        sid = row.get("id")
        if sid is None or sid in scenes:
            continue
        scenes.append(sid)
        fp = row.get("floor_plan") if isinstance(row.get("floor_plan"), dict) else {}
        rooms[_s(sid)] = [_s(r.get("id")) for r in fp.get("rooms") or [] if isinstance(r, dict) and r.get("id") is not None]
        try:
            reg = prop_refs.registered(row)
            props[_s(sid)] = [_s(p.get("id")) for p in reg]
            aliases[_s(sid)] = [_s(a) for p in reg for a in p.get("aliases") or []]
        except Exception:
            props[_s(sid)] = []
    for fp in floor_plans or []:
        key = _s(fp.get("id", fp.get("scene")))
        got = [_s(r.get("id")) for r in fp.get("rooms") or [] if isinstance(r, dict) and r.get("id") is not None]
        if got:
            rooms[key] = got
    for entry in (artifact or {}).get("recurring_props") or []:
        key = _s(entry.get("scene"))
        if key in rooms:
            props.setdefault(key, [])
            for p in entry.get("props") or []:
                if p.get("id") and _s(p["id"]) not in props[key]:
                    props[key].append(_s(p["id"]))
    shots = []
    for row in list((shots_doc or {}).get("shots") or []) + list((artifact or {}).get("shots") or []):
        if isinstance(row, dict) and row.get("id") is not None and _s(row["id"]) not in shots:
            shots.append(_s(row["id"]))
    return {"scenes": scenes, "rooms": rooms, "props": props, "aliases": aliases, "shots": shots}


def describe(n):
    """One line per scene: the names the plan must use."""
    lines = []
    for sid in n["scenes"]:
        rooms = n["rooms"].get(_s(sid)) or []
        props = n["props"].get(_s(sid)) or []
        lines.append(f"- scene {sid!r}: rooms {', '.join(rooms) or '(none)'}" + (f"; recurring props {', '.join(props)}" if props else ""))
    return "\n".join(lines)


def _all_rooms(n):
    out = []
    for rs in n["rooms"].values():
        out += [r for r in rs if r not in out]
    return out


def _all_props(n):
    out = []
    for ps in n["props"].values():
        out += [p for p in ps if p not in out]
    return out


def schema(base, n, *, known_shots=False, known_props=False):
    """The plan schema with scene and room as fixed choices from this project's files. Shot and prop ids are not fixed
    here: the same answer creates them (a bridging shot S03b, a newly proposed prop), so a fixed list would refuse what
    the instructions ask for. name_problems checks them right after, naming the valid ones. known_shots and known_props
    are kept for callers and ignored (review, Dec 10)."""
    s = copy.deepcopy(base)
    if not n["scenes"]:
        return s                           # no scenes in scenes.yaml yet: nothing to choose from
    props = s["properties"]
    scene_enum = {"enum": list(n["scenes"]) + [None]}
    rooms = _all_rooms(n)
    shot_props = {"scene": scene_enum}
    if rooms:
        shot_props["room"] = {"enum": rooms + [None]}
    props["shots"] = {"type": "array", "items": {"type": "object", "properties": shot_props, "required": ["id"]}}
    props["blocking_maps"] = {"type": "array", "items": {"type": "object", "properties": {"id": {"enum": list(n["scenes"])}},
                                                          "required": ["id"]}}
    change = {"type": "object", "properties": {"shot": {"type": "string"}, "new_state": {"type": "string"}}, "required": ["shot", "new_state"]}
    prop_row = {"type": "object", "properties": {"state_changes": {"type": "array", "items": change}}}
    if rooms:
        prop_row["properties"]["room"] = {"enum": rooms + [None]}
    props["recurring_props"] = {"type": "array", "items": {"type": "object", "properties": {
        "scene": {"enum": list(n["scenes"])}, "props": {"type": "array", "items": prop_row}}, "required": ["scene", "props"]}}
    return s


def _room_of(n, value):
    return [sid for sid in n["scenes"] if _s(value) in (n["rooms"].get(_s(sid)) or [])]


def name_problems(artifact, n):
    """Wrong names in a staged plan, each with the names that exist. -> [message]"""
    out = []
    if not n["scenes"]:
        return out                         # no scenes in scenes.yaml yet (older projects): nothing to hold names to
    scenes = [_s(x) for x in n["scenes"]]
    listing = "; ".join(f"{sid!r} (rooms {', '.join(n['rooms'].get(_s(sid)) or []) or 'none'})" for sid in n["scenes"])

    def bad_scene(where, value):
        hint = _room_of(n, value)
        tip = f" {value!r} is a room of scene {hint[0]!r}: set scene to {hint[0]!r} and room to {value!r}." if hint else ""
        return f"{where}: scene {value!r} is not a scene of this project. Scenes: {listing}.{tip}"

    shots = [s for s in artifact.get("shots") or [] if isinstance(s, dict)]
    shot_scene = {_s(s.get("id")): _s(s.get("scene")) for s in shots}
    wrong = {}                              # one line per wrong value, naming every shot that uses it
    for s in shots:
        sid, sc = _s(s.get("id")), s.get("scene")
        if sc is None or s.get("make"):
            continue
        if _s(sc) not in scenes:
            wrong.setdefault(sc, []).append(sid)
            continue
        room = s.get("room")
        rooms = n["rooms"].get(_s(sc)) or []
        if room is not None and rooms and _s(room) not in rooms:
            out.append(f"{sid}: room {room!r} is not in scene {sc!r}. Its rooms: {', '.join(rooms)}.")
    out[:0] = [bad_scene(", ".join(ids), value) for value, ids in wrong.items()]
    for m in artifact.get("blocking_maps") or []:
        if _s(m.get("id")) not in scenes:
            out.append(bad_scene(f"blocking map {m.get('id')!r}", m.get("id")).replace(
                "is not a scene of this project.", "is not a scene of this project; there is one blocking map per scene, covering all its rooms."))
    for entry in artifact.get("recurring_props") or []:
        sc = entry.get("scene")
        if _s(sc) not in scenes:
            out.append(bad_scene(f"recurring props", sc))
            continue
        in_scene = [i for i, x in shot_scene.items() if x == _s(sc)]
        for p in entry.get("props") or []:
            for ch in p.get("state_changes") or []:
                shot = _s(ch.get("shot"))
                if shot not in shot_scene:
                    out.append(f"Recurring prop {p.get('id')}: state change at {shot!r}, which is not a shot in the plan. "
                               f"Shots in scene {sc!r}: {', '.join(in_scene) or 'none'}.")
                elif shot_scene[shot] != _s(sc):
                    out.append(f"Recurring prop {p.get('id')}: state change at {shot}, but {shot} is in scene {shot_scene[shot]!r}, "
                               f"not {sc!r}. Shots in scene {sc!r}: {', '.join(in_scene) or 'none'}.")
    known, shown = {}, {}                  # names a shot may use for a prop: its id or any alias, any case (as prop_refs reads them)
    for entry in artifact.get("recurring_props") or []:
        for p in entry.get("props") or []:
            shown.setdefault(_s(entry.get("scene")), set()).add(_s(p.get("id")))
            known.setdefault(_s(entry.get("scene")), set()).update(x.lower() for x in [_s(p.get("id"))] + [_s(a) for a in p.get("aliases") or []])
    for sc, ids in n["props"].items():
        shown.setdefault(sc, set()).update(ids)
        known.setdefault(sc, set()).update(i.lower() for i in ids)
    for sc, aliases in n.get("aliases", {}).items():
        known.setdefault(sc, set()).update(a.lower() for a in aliases)
    for s in shots:
        sc = _s(s.get("scene"))
        if sc not in scenes:
            continue
        for pid in list((s.get("prop_states") or {}).keys()) + list(s.get("offscreen_props") or []):
            if _s(pid).lower() not in known.get(sc, set()):
                out.append(f"{s.get('id')}: prop {pid!r} is not a recurring prop of scene {sc!r}. "
                           f"Its props: {', '.join(sorted(shown.get(sc, set()))) or 'none'}.")
    return out


# Every problem Studio finds is shown to Grace, grouped by what causes it. Order = the order she should read them.
CAUSES = (
    ("names", "Scene and room names", r"is not a scene of this project|is not in scene|is not a recurring prop|not a shot in the plan|no floor plan|checks wait until|, but \S+ is in scene"),
    ("length", "Take length", r"longer than the video model allows|longer than .* allows"),
    ("refs", "Reference pictures", r"reference picture|on References"),
    ("props", "Recurring props", r"^Recurring prop|recurring prop"),
    ("cuts", "How shots join", r"changes scene|opens a new scene|does not say how it joins|connection|cuts from room|reads as a jump|no door between|pan_reveal"),
    ("camera", "Camera and blocking", r"out of frame|behind the camera|shot list wants|composition says|back to camera|camera setup|camera_setup|unknown mark|first appearance|180|camera_move|blocking"),
    ("supervisor", "Script supervisor", r"^Script supervisor"),
    ("fields", "Missing details", r"\blacks\b|has people but no|no room:|anchor must"),
)


# Advice, in the order of what is likeliest to hurt a still (Dec 11, tester: 66 notes were too long to read).
ADVICE_KINDS = (
    ("subject", "Someone is out of frame or behind the camera", r"out of frame|behind the camera"),
    ("far", "First appearance too far away", r"first appearance"),
    ("jump", "Jump cuts", r"jumps [\d.]+ m from where|reads as a jump|no door between|cuts from room|opens a new scene|does not say how it joins"),
    ("line", "Camera crosses the line of action", r"crosses the line|180"),
    ("join", "How shots join", r"connection .* must show|connection"),
    ("framing", "Framing and composition", r"composition says|shot list wants|back to camera|faces the camera|symmetric|share the"),
    ("refs", "Reference pictures", r"reference picture|on References"),
    ("supervisor", "Script supervisor", r"^Script supervisor"),
    ("props", "Recurring props", r"^Recurring prop|recurring prop|prop "),
    ("sheet", "Staging sheet and moves", r"\(rubric |lists no move|sheet lists no move|is at .* here and was last at"),
)


def group_advice(lines):
    """-> [{kind, label, count, items}], the likeliest to hurt a still first; every line lands in exactly one group."""
    groups = {}
    for line in lines:
        key, label = "other", "Other"
        for k, lab, pat in ADVICE_KINDS:
            if re.search(pat, str(line), re.I):
                key, label = k, lab
                break
        groups.setdefault(key, {"kind": key, "label": label, "items": []})["items"].append(line)
    order = [k for k, _l, _p in ADVICE_KINDS] + ["other"]
    out = [groups[k] for k in order if k in groups]
    for g in out:
        g["count"] = len(g["items"])
    return out


def group_problems(problems):
    """-> [{cause, label, problems}] in reading order; every problem lands in exactly one group."""
    groups = {}
    for p in problems:
        key, label = "other", "Other"
        for k, lab, pat in CAUSES:
            if re.search(pat, str(p), re.I):
                key, label = k, lab
                break
        groups.setdefault(key, {"cause": key, "label": label, "problems": []})["problems"].append(p)
    order = [k for k, _l, _p in CAUSES] + ["other"]
    return [groups[k] for k in order if k in groups]


def targets(problems, artifact):
    """What a repair round must send back: the shot, group, scene (blocking map) and prop ids the problems name, plus the
    blocking map of every scene a named shot is in (a camera fix needs the map)."""
    shots = {_s(s.get("id")): s for s in artifact.get("shots") or [] if isinstance(s, dict)}
    groups = {_s(g.get("id")) for g in artifact.get("groups") or []}
    maps = {_s(m.get("id")) for m in artifact.get("blocking_maps") or []}
    props = {_s(p.get("id")): _s(e.get("scene")) for e in artifact.get("recurring_props") or [] for p in e.get("props") or []}
    want = {"shots": [], "groups": [], "maps": [], "props": []}

    def add(kind, value):
        if value and value not in want[kind]:
            want[kind].append(value)

    for p in problems:
        text = str(p)
        for sid in shots:
            if re.search(rf"(?<![\w]){re.escape(sid)}(?![\w])", text):
                add("shots", sid)
        m = re.match(r"group (\S+?):", text)
        if m and m.group(1) in groups:
            add("groups", m.group(1))
        m = re.match(r"Recurring prop (\S+?):", text)
        if m and m.group(1) in props:
            add("props", m.group(1))
        for mid in maps:
            if mid and (f"'{mid}'" in text or f"scene {mid}:" in text or f"scene {mid} " in text or text.startswith(f"scene {mid}")):
                add("maps", mid)
    for gid in want["groups"]:
        g = next(x for x in artifact.get("groups") or [] if _s(x.get("id")) == gid)
        for sid in g.get("shots") or []:
            add("shots", _s(sid)) if _s(sid) in shots else None
    for pid in want["props"]:
        for ch in next((p for e in artifact.get("recurring_props") or [] for p in e.get("props") or [] if _s(p.get("id")) == pid), {}).get("state_changes") or []:
            add("shots", _s(ch.get("shot"))) if _s(ch.get("shot")) in shots else None
    for sid in want["shots"]:
        sc = _s(shots[sid].get("scene"))
        if sc in maps:
            add("maps", sc)
    return want


PATCH_INSTRUCTION = """Studio checked your shot plan and found the problems below. Fix only these problems.

Return a patch, not the whole plan:
- shots: only the shots you change or add, each complete with every field. Keep each shot's id. A new shot gets a new
  id (for example S03b).
- remove_shots: ids of shots to delete, if any.
- groups, blocking_maps, recurring_props: only the ones you change, each complete (a blocking map is the whole map of
  its scene; a recurring_props entry is its scene with the props you change).
Everything you leave out stays as it is, except: when you send blocking maps or recurring props, any map or props entry
filed under a name that is not a scene is dropped, so send the complete map of each scene (all its rooms, one
coordinate system). Do not open any files: everything you need is below."""


def patch_schema(plan_schema):
    s = copy.deepcopy(plan_schema)
    s["properties"]["remove_shots"] = {"type": "array", "items": {"type": "string"}}
    s["required"] = []
    return s


def patch_prompt(problems, artifact, n, floor_plans, want, yaml_dump, limit_line=""):
    """The repair prompt: the problems, the valid names, the rows that need fixing, and a one-line view of every shot."""
    shots = [s for s in artifact.get("shots") or [] if isinstance(s, dict)]
    many = len(want["shots"]) > 0.8 * max(1, len(shots))     # nearly every shot is sent anyway: no separate outline
    outline = "(every shot is below)" if many else "\n".join(f"- {s.get('id')}: time {s.get('time')}, scene {s.get('scene')!r}, room {s.get('room')!r}, "
                        f"{s.get('framing') or ''} {('(card)' if s.get('make') else '')}".rstrip() for s in shots)
    rows = {
        "shots": [s for s in shots if _s(s.get("id")) in want["shots"]],
        "groups": [g for g in artifact.get("groups") or [] if _s(g.get("id")) in want["groups"]],
        "blocking_maps": [m for m in artifact.get("blocking_maps") or [] if _s(m.get("id")) in want["maps"]],
        "recurring_props": [{"scene": e.get("scene"), "props": [p for p in e.get("props") or [] if _s(p.get("id")) in want["props"]]}
                            for e in artifact.get("recurring_props") or [] if any(_s(p.get("id")) in want["props"] for p in e.get("props") or [])],
    }
    return f"""{PATCH_INSTRUCTION}

Names you must use (scene is the scene id; room is one of that scene's rooms):
{describe(n)}
{limit_line}
Problems ({len(problems)}):
- """ + "\n- ".join(problems) + f"""

Floor plans:
{yaml_dump(floor_plans or [])}
Every shot in order (for context; send back only what you change):
{outline}

The rows these problems are about:
{yaml_dump(rows)}"""


def _merge(old, row):
    """A patch row changes only the fields it carries (Dec 10, luozhen-yangye-3: partial repair rows for 15 shots replaced
    whole shots and wiped every other field). A field the row sends replaces that field."""
    merged = dict(old)
    merged.update(row)
    return merged


def apply_patch(artifact, patch, scenes=None):
    """Merge a repair patch into the plan by id. New shots go in time order; removed shots leave their groups and the
    props' state changes too. When the patch sends blocking maps or recurring props and `scenes` (the project's scene ids)
    is given, entries filed under a name that is not a scene are dropped: they are what the patch replaces (luozhen-yangye-3
    had one map per room; the fix is one map per scene, and the room-named maps could never be removed otherwise)."""
    out = copy.deepcopy(artifact)
    patch = patch or {}
    gone = {_s(x) for x in patch.get("remove_shots") or []}
    shots = [s for s in out.get("shots") or [] if _s(s.get("id")) not in gone]
    index = {_s(s.get("id")): i for i, s in enumerate(shots)}
    new = []
    for row in patch.get("shots") or []:
        if not isinstance(row, dict) or row.get("id") is None:
            continue
        if _s(row["id"]) in index:
            shots[index[_s(row["id"])]] = _merge(shots[index[_s(row["id"])]], row)
        else:
            new.append(row)

    def start(s):
        t = s.get("time")
        return t[0] if isinstance(t, list) and t and isinstance(t[0], (int, float)) else None

    for row in new:
        t = start(row)
        pos = len(shots)
        if t is not None:
            pos = next((i for i, s in enumerate(shots) if start(s) is not None and start(s) > t), len(shots))
        shots.insert(pos, row)
    out["shots"] = shots
    for key in ("groups", "blocking_maps"):
        rows = list(out.get(key) or [])
        at = {_s(r.get("id")): i for i, r in enumerate(rows)}
        for row in patch.get(key) or []:
            if not isinstance(row, dict) or row.get("id") is None:
                continue
            if _s(row["id"]) in at:
                rows[at[_s(row["id"])]] = _merge(rows[at[_s(row["id"])]], row)
            else:
                rows.append(row)
        out[key] = rows
    if gone:
        for g in out.get("groups") or []:
            g["shots"] = [x for x in g.get("shots") or [] if _s(x) not in gone]
        out["groups"] = [g for g in out.get("groups") or [] if g.get("shots")]
    entries = list(out.get("recurring_props") or [])
    for e in patch.get("recurring_props") or []:
        cur = next((x for x in entries if _s(x.get("scene")) == _s(e.get("scene"))), None)
        if cur is None:
            entries.append(e)
            continue
        props = list(cur.get("props") or [])
        at = {_s(p.get("id")): i for i, p in enumerate(props)}
        for p in e.get("props") or []:
            if _s(p.get("id")) in at:
                props[at[_s(p.get("id"))]] = _merge(props[at[_s(p.get("id"))]], p)
            else:
                props.append(p)
        cur["props"] = props
        for k, v in e.items():
            if k != "props":
                cur[k] = v
    out["recurring_props"] = entries
    if gone:
        for e in out["recurring_props"]:
            for p in e.get("props") or []:
                if p.get("state_changes"):
                    p["state_changes"] = [c for c in p["state_changes"] if _s(c.get("shot")) not in gone]
    if scenes:
        valid = {_s(x) for x in scenes}
        if patch.get("blocking_maps"):
            out["blocking_maps"] = [m for m in out["blocking_maps"] if _s(m.get("id")) in valid]
        if patch.get("recurring_props"):
            out["recurring_props"] = [e for e in out["recurring_props"] if _s(e.get("scene")) in valid]
    return out
