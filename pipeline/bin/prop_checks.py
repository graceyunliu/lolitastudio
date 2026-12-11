"""Deterministic planning and still-review checks for recurring props."""
import os
import re

import prop_refs


ALTERNATIVE = re.compile(r"\bor\b|或(?:者|是)?(?!许)|二选一", re.I)


def room_for_prop(scene, prop):
    room = prop.get("room")
    if room or not prop.get("mark"):
        return room
    return next((r["id"] for r in ((scene or {}).get("floor_plan") or {}).get("rooms") or []
                 if prop["mark"] in (r.get("marks") or [])), None)


def merge_proposals(scenes, proposals):
    """Merge creative fields only. The model never supplies an approved master."""
    by_id = {str(scene.get("id", scene.get("scene"))): scene for scene in scenes.get("scenes") or []}
    if not isinstance(proposals, list):
        raise ValueError("Recurring prop proposals must be a list.")
    seen = set()
    for entry in proposals:
        scene = by_id.get(str(entry.get("scene"))) if isinstance(entry, dict) else None
        if scene is None:
            raise ValueError("A recurring prop proposal names an unknown scene.")
        if not isinstance(entry.get("props"), list):
            raise ValueError("A recurring prop proposal must list its props.")
        current = {str(p["id"]): p for p in prop_refs.registered(scene)}
        for row in entry["props"]:
            pid = str(row.get("id") or "").strip() if isinstance(row, dict) else ""
            key = (str(entry["scene"]), pid)
            if not pid or key in seen or not str(row.get("description") or "").strip():
                where = f"scene {entry.get('scene')}"
                shown = (str(row.get("description") or row.get("name") or "").strip()[:40] if isinstance(row, dict) else str(row)[:40])
                why = ("has no id" if not pid else "repeats an id already used in this scene" if key in seen else "has no description")
                raise ValueError(f"Recurring props need unique IDs and a description: a prop in {where} " + (f"({pid}) " if pid else (f"('{shown}') " if shown else "")) + f"{why}.")
            seen.add(key)
            old = current.get(pid, {})
            fields = {name: row[name] for name in ("description", "aliases", "room", "mark", "initial_state", "state_changes", "size", "fixed")
                      if name in row}
            size = fields.get("size", old.get("size"))
            fixed = fields.get("fixed", old.get("fixed"))
            if not isinstance(size, str) or not size.strip() or not isinstance(fixed, bool):
                raise ValueError(f"Recurring prop {pid} needs an approximate size and whether it is fixed in its room.")
            fields.update(size=size.strip(), fixed=fixed)
            if not (fields.get("room") or fields.get("mark")):
                raise ValueError(f"Recurring prop {pid} needs a room or mark.")
            found_rooms = {str(room.get("id")) for room in (scene.get("floor_plan") or {}).get("rooms") or []}
            if found_rooms and str(room_for_prop(scene, fields)) not in found_rooms:
                raise ValueError(f"Recurring prop {pid} names an unknown room.")
            aliases, changes = fields.get("aliases", []), fields.get("state_changes", [])
            if (not isinstance(aliases, list) or any(not isinstance(a, str) for a in aliases)
                    or not isinstance(changes, list) or any(not isinstance(c, dict) for c in changes)):
                raise ValueError(f"Recurring prop {pid} has invalid aliases or state changes.")
            if changes and not str(fields.get("initial_state") or "").strip():
                raise ValueError(f"Recurring prop {pid} needs an initial state.")
            current[pid] = {"id": pid, **fields, **({"master": old["master"]} if "master" in old else {})}
        if current:
            scene["recurring_props"] = list(current.values())
    return scenes


def _timeline(shots):
    def start(shot):
        time = shot.get("time")
        return time[0] if isinstance(time, list) and time and isinstance(time[0], (int, float)) else float("inf")
    return sorted((s for s in shots if isinstance(s, dict) and not s.get("make") and s.get("status") != "cut"), key=start)


def _walk(scenes, shots):
    """Yield (scene id, shot, prop, visible, state, problems) in time order. The state of a prop is its initial state, then each state change's
    new state from the shot that changes it onward (a change in a shot that does not show the prop still counts: the state is what it is by then)."""
    by_scene = {str(sc.get("id", sc.get("scene"))): sc for sc in scenes.get("scenes") or []}
    timeline = _timeline(shots)
    state, changes, bad = {}, {}, {}
    for sid, scene in by_scene.items():
        shot_ids = {str(s.get("id")) for s in timeline if str(s.get("scene")) == sid}
        for prop in prop_refs.registered(scene):
            pid, rows = str(prop["id"]), {}
            for row in prop.get("state_changes") or []:
                shot_id, value = str(row.get("shot") or ""), str(row.get("new_state") or "").strip()
                if shot_id not in shot_ids or not value or shot_id in rows:
                    why = (f"shot {shot_id or '(none)'} is not in scene {sid}" if shot_id not in shot_ids else
                           f"shot {shot_id} has no new state" if not value else f"shot {shot_id} changes it twice")
                    bad.setdefault((sid, pid), []).append(why)
                    continue
                rows[shot_id] = value
            if rows:
                changes[sid, pid] = rows
                state[sid, pid] = str(prop.get("initial_state") or "").strip()
    out = []
    for shot in timeline:
        sid, shot_id = str(shot.get("scene")), str(shot.get("id"))
        scene = by_scene.get(sid)
        visible = set(prop_refs.links_for(scene, shot))
        for prop in prop_refs.registered(scene):
            pid = str(prop["id"])
            key = (sid, pid)
            if key in changes and shot_id in changes[key]:
                state[key] = changes[key][shot_id]
            out.append((sid, shot, prop, pid in visible, state.get(key), key in changes))
    return out, changes, bad


def fill_states(scenes, shots):
    """Code, not the Cinematographer, writes `prop_states`: for every shot that shows a prop whose state changes, the state from the last
    change (or its initial state). A state the seat wrote that disagrees is replaced. Returns how many shots were filled."""
    n = 0
    walked, _changes, _bad = _walk(scenes, shots)
    for sid, shot, prop, visible, state, tracked in walked:
        if not (visible and tracked and state):
            continue
        states = shot.get("prop_states") if isinstance(shot.get("prop_states"), dict) else {}
        if states.get(str(prop["id"])) != state:
            shot["prop_states"] = dict(states, **{str(prop["id"]): state})
            n += 1
    return n


def plan_problems(scenes, shots):
    """Prop advice, one line per prop (Dec 11, Grace: 46 of 66 notes on luozhen-yangye-3 were prop notes). A shot that does not mention a prop
    is taken not to show it: nothing asks a shot to list a prop as off-screen. Only shots that show a prop are checked, and the state they
    carry is filled in by code (fill_states), so the Cinematographer never repeats it."""
    by_scene = {str(sc.get("id", sc.get("scene"))): sc for sc in scenes.get("scenes") or []}
    problems = []
    for sc in by_scene.values():
        for room in (sc.get("floor_plan") or {}).get("rooms") or []:
            if ALTERNATIVE.search(str(room.get("look") or "")):
                problems.append(f"Room {room.get('name') or room.get('id')}: choose one description.")
        for prop in prop_refs.registered(sc):
            if ALTERNATIVE.search(str(prop.get("description") or "")):
                problems.append(f"Recurring prop {prop['id']}: choose one description.")
    walked, changes, bad = _walk(scenes, shots)
    for (sid, pid), whys in bad.items():
        problems.append(f"Recurring prop {pid}: each state change needs a distinct shot in its scene and a new state; {'; '.join(whys)}.")
    for shot in _timeline(shots):
        for field in ("set", "costume", "wardrobe"):
            if ALTERNATIVE.search(str(shot.get(field) or "")):
                problems.append(f"{shot.get('id')}: choose one {field} description.")
    both, contradicts = {}, {}
    for sid, shot, prop, visible, state, tracked in walked:
        pid, shot_id = str(prop["id"]), str(shot.get("id"))
        offscreen = {str(name).strip().casefold() for name in shot.get("offscreen_props") or []}
        explicit = {str(ref).partition(":")[0].strip().casefold() for ref in shot.get("refs") or []}
        names = prop_refs.names_for(prop)
        if names & offscreen and names & explicit:
            both.setdefault(pid, []).append(shot_id)
        if visible and tracked and state:
            prose = " ".join(str(shot.get(field) or "") for field in ("subject_action", "set")).casefold()
            other = {s.casefold() for s in [str(prop.get("initial_state") or "").strip(), *changes[sid, pid].values()] if s and s.casefold() != state.casefold()}
            if any(re.search(r"(?<!\w)" + re.escape(s) + r"(?!\w)", prose) for s in other):
                contradicts.setdefault(pid, []).append(shot_id)
    for pid, ids in both.items():
        problems.append(f"Recurring prop {pid}: linked and marked off-screen in {', '.join(ids)}.")
    for pid, ids in contradicts.items():
        problems.append(f"Recurring prop {pid}: the action or set contradicts its planned state in {', '.join(ids)}.")
    return problems


PROP_ROW = re.compile(r"^\|\s*PROP\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*(SAME|DIFFERENT|NOT VISIBLE)\s*\|\s*([^|]*?)\s*\|\s*$", re.I)


def still_findings(report, expected, manifest):
    """Require one finding per exact still and prop, without treating a bad match as KEEP."""
    if not expected:
        return
    observed = {}
    for line in report.splitlines():
        match = PROP_ROW.match(line.strip())
        if match:
            file, prop, verdict, detail = match.groups()
            key = (file.strip("` "), prop.strip("` "))
            if key not in expected or key in observed:
                raise ValueError(f"Unexpected or duplicate prop finding for {key[0]} / {key[1]}.")
            observed[key] = {"verdict": verdict.upper(), "detail": detail}
    for (file, prop), reference in expected.items():
        row = observed.get((file, prop))
        if row is None:
            raise ValueError(f"No prop finding for {file} / {prop}.")
        if row["verdict"] == "DIFFERENT" and not row["detail"].strip(" -"):
            raise ValueError(f"Say what differs for {file} / {prop}.")
        entry = manifest.get(file, {})
        if row["verdict"] != "SAME" and entry.get("verdict") not in ("FIX", "REDO"):
            raise ValueError(f"{file} cannot pass with {prop} marked {row['verdict'].lower()}.")
        entry.setdefault("props", {})[prop] = {**row, "reference": os.fspath(reference)}
