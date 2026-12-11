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


def plan_problems(scenes, shots):
    by_scene = {str(sc.get("id", sc.get("scene"))): sc for sc in scenes.get("scenes") or []}
    problems = []
    for sc in by_scene.values():
        for room in (sc.get("floor_plan") or {}).get("rooms") or []:
            if ALTERNATIVE.search(str(room.get("look") or "")):
                problems.append(f"Room {room.get('name') or room.get('id')}: choose one description.")
        for prop in prop_refs.registered(sc):
            if ALTERNATIVE.search(str(prop.get("description") or "")):
                problems.append(f"Recurring prop {prop['id']}: choose one description.")
    def timeline_start(shot):
        time = shot.get("time")
        if isinstance(time, list) and time and isinstance(time[0], (int, float)):
            return time[0]
        return float("inf")

    timeline = sorted((s for s in shots if isinstance(s, dict) and not s.get("make") and s.get("status") != "cut"),
                      key=timeline_start)
    states, initial_states, transitions = {}, {}, {}
    for sid, scene in by_scene.items():
        shot_ids = {str(s.get("id")) for s in timeline if str(s.get("scene")) == sid}
        for prop in prop_refs.registered(scene):
            pid = str(prop["id"])
            changes = {}
            for row in prop.get("state_changes") or []:
                change_shot = str(row.get("shot") or "")
                value = str(row.get("new_state") or "").strip()
                if change_shot not in shot_ids or not value or change_shot in changes:
                    why = (f"shot {change_shot or '(none)'} is not in scene {sid}" if change_shot not in shot_ids else
                           f"shot {change_shot} has no new state" if not value else f"shot {change_shot} changes it twice")
                    problems.append(f"Recurring prop {pid}: each state change needs a distinct shot in its scene and a new state; "
                                    f"{why}. Shots in scene {sid}: {', '.join(sorted(shot_ids)) or 'none'}.")
                    continue
                changes[change_shot] = value
            if changes:
                transitions[sid, pid] = changes
                initial_states[sid, pid] = states[sid, pid] = str(prop.get("initial_state") or "").strip()
    for shot in timeline:
        sid, shot_id = str(shot.get("scene")), str(shot.get("id"))
        scene = by_scene.get(sid)
        visible = set(prop_refs.links_for(scene, shot))
        explicit = {str(ref).partition(":")[0].strip().casefold() for ref in shot.get("refs") or []}
        offscreen = {str(name).strip().casefold() for name in shot.get("offscreen_props") or []}
        for field in ("set", "costume", "wardrobe"):
            if ALTERNATIVE.search(str(shot.get(field) or "")):
                problems.append(f"{shot_id}: choose one {field} description.")
        for prop in prop_refs.registered(scene):
            pid = str(prop["id"])
            names = prop_refs.names_for(prop)
            omitted = bool(names & offscreen)
            if omitted and names & explicit:
                problems.append(f"{shot_id}: {pid} is both linked and marked off-screen.")
            room = room_for_prop(scene, prop)
            if room and str(room) == str(shot.get("room")) and pid not in visible and not omitted:
                problems.append(f"{shot_id}: link recurring prop {pid} or list it in offscreen_props.")
            key = (sid, pid)
            if key not in transitions:
                continue
            change = transitions[key].get(shot_id)
            if change:
                if pid not in visible and not omitted:
                    problems.append(f"{shot_id}: show or explicitly mark off-screen the state change for {pid}.")
                states[key] = change
            if pid in visible:
                declared = (shot.get("prop_states") or {}).get(pid) if isinstance(shot.get("prop_states"), dict) else None
                if str(declared or "").strip().casefold() != states[key].casefold():
                    problems.append(f"{shot_id}: {pid} must be in state “{states[key]}”.")
                else:
                    prose = " ".join(str(shot.get(field) or "") for field in ("subject_action", "set")).casefold()
                    wrong = {state.casefold() for state in [initial_states[key], *transitions[key].values()]
                             if state and state.casefold() != states[key].casefold()}
                    if any(re.search(r"(?<!\w)" + re.escape(state) + r"(?!\w)", prose) for state in wrong):
                        problems.append(f"{shot_id}: the action or set contradicts the planned state for {pid}.")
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
