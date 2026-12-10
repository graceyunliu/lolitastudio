#!/usr/bin/env python3
"""Scene geography: the floor plan and the cut-by-cut connections (Grace, Dec 7, 23:41 to 23:52).

A real production decides in prep which room each shot is in and how the camera gets from one room to the next. Studio
had a position map (blocking.py) but never asked "which room, and how does this cut join the last one", so the opening of
罗真与杨也 jumped from an empty gallery to her at a painting to a different hall with him in it. This module is the
deterministic half of the fix: the plan is checked for completeness and consistency. Choosing the solution (a follow, a
reveal, one room) stays with the Cinematographer, and a Script supervisor reviews it (capability_runner.plan_shots).

Floor plan, per scene row in scenes.yaml (written by the Production designer):
    floor_plan:
      rooms: [{id: gallery, name: 展厅, look: "one sentence that every still of this room repeats", master: S01}]
      doors: [{a: gallery, b: hall, via: 拱门}]          # the ways between rooms; a scene with one room has none
    # A reference-only plate can also be a room's master: {file: masters/gallery.png, approved: true}

Per shot in shots.yaml (written by the Cinematographer):
    room: gallery                    which room the camera is in
    camera_move: push_in             one of MOVES
    connection: follow               how this shot joins the one before it (CONNECTIONS)

Nothing here calls a model or writes a file.
"""
import os
import re

CONNECTIONS = ("same_room", "same_shot", "follow", "pan_reveal", "through_door", "match_action", "title_card", "insert",
               "scene_change")
TRAVEL = ("follow", "pan_reveal", "through_door", "match_action")       # a camera move or action that carries us across a door
MOVES = ("static", "push_in", "pull_out", "pan", "tilt", "follow", "track", "orbit", "crane", "handheld", "rack_focus",
         "reveal", "through_door", "whip_pan")
# a declared connection must show in the clip's prompt: the words that say it
MOTION_WORDS = {
    "follow": r"跟|follow|track|trail",
    "pan_reveal": r"摇|转向|转过|pan|turn|reveal|揭示|露出",
    "through_door": r"穿过|穿门|推入|走进|进入|through|doorway|enter|step into|门",
}
WIDE = re.compile(r"WS|EWS|LS|全景|远景|大全景|establish|空镜|wide", re.I)
CLOSE = re.compile(r"ECU|\bCU\b|特写|细节|insert|detail|macro", re.I)


def people(s):
    out = []
    for k in ("blocking", "emotion"):
        if isinstance(s.get(k), dict):
            out += [w for w in s[k] if w not in out]
    return out


def plan(scene):
    """(rooms {id: row}, edges set of frozenset({a, b})) from a scene row; ({}, set()) when it has no floor plan."""
    fp = (scene or {}).get("floor_plan") or {}
    rooms = {str(r.get("id")): r for r in fp.get("rooms") or [] if isinstance(r, dict) and r.get("id") is not None}
    edges = {frozenset((str(d.get("a")), str(d.get("b")))) for d in fp.get("doors") or [] if isinstance(d, dict)}
    return rooms, edges


def required(project):
    """Which projects the gate applies to: stories with people talking, or any project that says `geography: required`.
    `geography: off` opts out. Music videos and fight pieces keep their own rules."""
    pr = (project or {}).get("project") or {}
    g = str(pr.get("geography") or "").lower()
    if g == "off":
        return False
    return g == "required" or "dialogue" in (pr.get("modules") or [])


class RoomMasterError(ValueError):
    """This still cannot be generated until its room has an approved master."""


def room_master_reference(project, scene, shot, shots, which, resolve, *, editing=False):
    """Return the approved reference and its role, or raise for a missing room master."""
    rooms, _ = plan(scene)
    if shot.get("make") or (not rooms and not required(project) and not shot.get("room")):
        return None
    room_id = shot.get("room")
    if not room_id and shot.get("connection") == "insert":
        return None
    shot_id = str(shot["id"])
    room = rooms.get(str(room_id))
    if room is None:
        raise RoomMasterError(f"{shot_id}: choose a room from this scene's floor plan before making a still.")
    name = room.get("name") or room_id
    master = room.get("master")
    file = None
    if isinstance(master, dict):
        if master.get("approved") is True:
            file = master.get("file")
    elif master:
        master_shot = next((row for row in shots if str(row["id"]) == str(master)
                            and str(row.get("scene")) == str(shot.get("scene"))
                            and str(row.get("room")) == str(room_id)
                            and row.get("status") != "cut" and not row.get("make")), None)
        if master_shot:
            if str(master) == shot_id and which == "start" and not editing and not master_shot.get("keeper_still"):
                return None  # The designated first start still establishes its own room.
            file = master_shot.get("keeper_still")
    path = resolve(file) if isinstance(file, str) and file.strip() else None
    if not path or not os.path.isfile(path):
        raise RoomMasterError(f"{shot_id}: approve a master for {name} in Scenes before making this still.")
    return path, (f"approved room master for {name}: keep the room layout, walls, windows, furniture and light. "
                  "Follow the shot's framing.")


def setup_reference(shot, shots):
    """The shot whose approved still is the reference for this shot's camera setup: the first other live shot of the same
    scene and camera_setup that has an approved start still. Dec 8 (Grace): a return to the two-shot came back a foot apart
    when it had been three steps, because every shot was pictured from scratch. One reference per setup, reused, makes a
    return the same camera by construction. -> shot dict or None"""
    if not shot.get("camera_setup") or shot.get("scene") is None:
        return None
    for x in shots:
        if x is shot or x.get("id") == shot.get("id") or x.get("status") == "cut":
            continue
        if (x.get("scene") == shot.get("scene") and x.get("room") == shot.get("room")
                and x.get("camera_setup") == shot.get("camera_setup") and x.get("keeper_still")):
            return x
    return None


def room_line(scene, room):
    """The sentence every still of this room repeats, from the floor plan; '' when the plan has none."""
    rooms, _ = plan(scene)
    r = rooms.get(str(room))
    if not r:
        return ""
    return f"Room: {r.get('name') or r.get('id')}. {str(r.get('look') or '').strip()}".strip()


def floor_problems(scene):
    """What is wrong with one scene's floor plan itself. -> [message]"""
    rooms, edges = plan(scene)
    if not rooms:
        return ["no floor plan: list the rooms of this set and the doors between them (scenes.yaml floor_plan)"]
    out = []
    for rid, r in rooms.items():
        if not str(r.get("look") or "").strip():
            out.append(f"room {rid} has no look sentence, so its stills cannot repeat it")
    for e in edges:
        for rid in e:
            if rid not in rooms:
                out.append(f"a door names room {rid}, which is not in the floor plan")
    return out


def lint(scenes_by_id, shots):
    """Everything the floor plan and the shot list must satisfy. -> [(shot id or 'scene <id>', message)]. Each message says
    what to change, because the Cinematographer is sent back with it."""
    out = []
    live = [s for s in shots if s.get("status") != "cut"]
    cam = [s for s in live if not s.get("make")]
    # 1. every scene with two or more camera shots has a floor plan with a room look
    counts = {}
    for s in cam:
        if s.get("scene") is not None:
            counts[s["scene"]] = counts.get(s["scene"], 0) + 1
    for sc, n in counts.items():
        scene = scenes_by_id.get(sc) or {}
        rooms, _ = plan(scene)
        if n < 2 and not rooms:
            continue
        for msg in floor_problems(scene):
            if not rooms:                  # Dec 10: say which scenes do have a plan, and whether this name is one of their rooms
                planned = {k: list(plan(v)[0]) for k, v in scenes_by_id.items() if plan(v)[0]}
                home = [k for k, rs in planned.items() if str(sc) in rs]
                msg += (". Scenes with a floor plan: " + "; ".join(f"{k!r} (rooms {', '.join(rs)})" for k, rs in planned.items())
                        if planned else ". No scene has a floor plan yet")
                if home:
                    msg += f". {sc!r} is a room of scene {home[0]!r}: use scene {home[0]!r}, room {sc!r}"
            out.append((f"scene {sc}", msg))
    # 2. every camera shot says where and how
    for s in cam:
        sid = str(s["id"])
        scene = scenes_by_id.get(s.get("scene")) or {}
        rooms, _ = plan(scene)
        if not rooms:
            continue                       # already reported as a missing plan
        room = s.get("room")
        if not room and str(s.get("connection") or "") == "insert":
            room = None
        elif not room:
            out.append((sid, "no room: say which room of the floor plan the camera is in"))
        elif str(room) not in rooms:
            out.append((sid, f"room {room!r} is not in scene {s.get('scene')}'s floor plan ({', '.join(rooms)})"))
        mv = str(s.get("camera_move") or "").strip()
        if not mv:
            out.append((sid, f"no camera_move: pick one of {', '.join(MOVES)}"))
        elif mv not in MOVES:
            out.append((sid, f"camera_move {mv!r} is not one of {', '.join(MOVES)}"))
    # 3. every cut after the first says how it joins, and the join is possible
    prev, card = None, False
    for s in live:
        if s.get("make"):
            card = True
            continue
        sid = str(s["id"])
        if prev is None:
            prev, card = s, False
            continue
        conn = str(s.get("connection") or "").strip()
        same_scene = s.get("scene") == prev.get("scene")
        insert = conn == "insert"
        if not conn:
            out.append((sid, f"does not say how it joins {prev['id']}: set connection to one of {', '.join(CONNECTIONS)}"))
        elif conn not in CONNECTIONS:
            out.append((sid, f"connection {conn!r} is not one of {', '.join(CONNECTIONS)}"))
        elif insert:
            if not CLOSE.search(str(s.get("framing") or "")):
                out.append((sid, "connection insert needs a close-up or detail framing with no room visible, or pick another connection"))
            prev, card = prev, False       # an insert is transparent: the next shot joins the last real one
            continue
        elif not same_scene:
            if not card and conn != "scene_change":
                out.append((sid, f"changes scene from {prev.get('scene')} to {s.get('scene')} without a title card or connection scene_change"))
            if not card and not WIDE.search(str(s.get("framing") or "")):
                out.append((sid, "opens a new scene with no card and no wide shot to show where we are: open on a wide, or put a card first"))
        elif not card:
            rooms, edges = plan(scenes_by_id.get(s.get("scene")) or {})
            a, b = str(prev.get("room") or ""), str(s.get("room") or "")
            if a and b and rooms:
                if a == b:
                    if conn == "title_card":
                        out.append((sid, f"connection title_card but no card sits between {prev['id']} and {sid}"))
                else:
                    if conn not in TRAVEL:
                        out.append((sid, f"cuts from room {a} ({prev['id']}) to room {b} with connection {conn}: that reads as a jump. "
                                    f"Join them with a camera move ({', '.join(TRAVEL)}) through a door, keep both shots in one room, or put a card between"))
                    elif frozenset((a, b)) not in edges:
                        out.append((sid, f"{prev['id']} is in {a} and {sid} is in {b} but the floor plan has no door between them: add the door or change the room"))
                    elif conn == "pan_reveal" and set(people(prev)) & set(people(s)):
                        out.append((sid, f"pan_reveal moves to a new room but {', '.join(sorted(set(people(prev)) & set(people(s))))} appear in both shots: use follow or through_door so they travel with the camera"))
        if conn in MOTION_WORDS and same_scene and not card:
            text = f"{s.get('motion_prompt') or ''} {s.get('camera') or ''}"
            if not re.search(MOTION_WORDS[conn], text, re.I):
                out.append((sid, f"connection {conn} must show in the clip prompt: put the camera move in motion_prompt"))
        prev, card = s, False
    return out
