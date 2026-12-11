#!/usr/bin/env python3
"""The staging step (AGE-445, Dec 10): the Staging director writes one staging sheet per scene, Grace approves them
one at a time, and the shot plan then chooses its cameras only from the sheets.

Sits between the visual bibles and the shot plan. One scene per call (scene_runner.run_scenes), each checked with
staging_sheet.problems before Grace sees it: a "must" goes back with only the failing lines, two rounds at most at the
repair effort; "advice" never blocks. Slice 3 fields (whole_space, moves, crossing, coverage) are not written yet.

An older project (a scene with no `staging` block, or a plan already made) skips all of this and plans as before.
"""
import copy
import datetime
import math
import os
import re
from xml.sax.saxutils import escape

import yaml

import threading
import time

import scene_runner
import staging_sheet
import studio_files

CAPABILITY = "staging"
SEAT = "staging_director"
FIELDS = ("cast", "marks", "line", "cameras", "staging")          # what an approved sheet writes into scenes.yaml
LABELS = {
    "NS": "A scene has no sheet","D1": "Who is in the scene", "D2": "Places and what people face", "D3": "Pattern and exchanges",
          "D4": "Camera setups", "D5": "Paired setups", "D6": "Showing everyone", "C1": "Whose scene it is",
          "C2": "Who is closest", "C3": "Inside or outside", "D8": "Too many setups", "D9": "Where the camera points", "D10": "Everyone in frame",
          "P6": "Moves", "P7": "Moves are listed"}

INSTRUCTION = """Stage ONE scene: write its staging sheet. You choose and Studio computes: do NOT write a camera's facing, Studio aims every camera at its
subject (a master, two-shot or profile at the middle of the people, an insert at its mark). A person's facing is the NAME of the person or mark they
face, never a number. You choose where each camera stands (`at`, [x, y] on the mark grid, metres) and its lens, so the people it must hold fit its frame.
List every change of place under staging.moves as {who, from, to, beat}: whoever starts a beat on one mark and ends it on another needs a move, and the shot plan may only put a person at their place or at the end of a move you list. People who stay put need none. Use only the people, rooms, doors and props you are given; a name that is not
on the lists is refused. Stage the people first, then place the cameras. Choose few setups and return to them: AT MOST 5 setups for the scene (more is refused), inserts included. Pair your
close setups (same lens, height and distance). State one answer, never "A or B".
A setup on one person (over the shoulder, single, point of view, follow) holds him where he stands: if that person walks and is shot at more than one mark,
give the setup `subject_at` (the mark where it holds him; his place if you leave it out) and add a second setup for the other mark, within the 5.

The sheet: cast (who is in this scene); marks (named places on the floor plan, [x, y] in metres, so the plan reads from
above); line (the line of action, two marks); cameras (each with where it stands `at`, `lens` in
millimetres, `height` in metres, its `kind`, its `subject` where the kind needs one, and its `pair`, the matching reverse);
staging with places (each person's starting mark and what or whom they face), bystanders (a cat, an extra, a crowd:
present but not part of the exchange), pattern, owner (a person of this scene or neutral) and exchanges (only with three or
more people in pattern A or L). For an over-the-shoulder setup the subject is the person whose face the camera sees. Write
moves: list every change of place under staging.moves (the scene may cover several rooms, so people usually walk); if truly nobody leaves their
mark, say why in one line under staging.stays_put. A master, two-shot or profile must hold everyone in its frame and a single or over-the-shoulder
must hold its subject, judged from where Studio aims the camera, its place and its lens, at each person's mark. Do not write whole_space, crossing or coverage: they come in a later step. Studio refuses anything it cannot read."""


# ---- the project's own names ---------------------------------------------------------------------------------------------

def _load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return yaml.safe_load(fh) or {}
    except (OSError, yaml.YAMLError):
        return {}


def cast_ids(directory):
    chars = _load(os.path.join(directory, "bibles", "characters.yaml")).get("characters")
    return [str(k) for k in chars] if isinstance(chars, dict) else []


def beats_of(directory):
    return [b for b in (_load(os.path.join(directory, "source", "script-spec.yaml")).get("beats") or []) if isinstance(b, dict)]


def sheet_schema(cast, scene=None):
    """The schema one scene's sheet must fit. Cast ids come from the project's characters. A scene that already has marks or
    cameras (an older plan) limits `at` and the camera names to them; a new scene names its own."""
    scene = scene or {}
    marks = [str(m) for m in (scene.get("marks") or {})] if isinstance(scene.get("marks"), dict) else []
    at = {"type": "string", "enum": marks} if marks else {"type": "string"}
    person = {"type": "string", "enum": cast} if cast else {"type": "string"}
    xy = {"type": "array", "items": {"type": "number"}, "minItems": 2, "maxItems": 2}
    camera = {"type": "object", "properties": {
        "at": xy, "lens": {"type": "number"}, "height": {"type": "number"},
        "kind": {"type": "string", "enum": list(staging_sheet.KINDS)}, "subject": {"type": "string"}, "subject_at": {"type": "string"}, "pair": {"type": "string"}},
        "required": ["at", "lens", "height", "kind"]}
    place = {"type": "object", "properties": {"at": at, "facing": {"type": "string", "description": "the name of the person or mark they face"}}, "required": ["at", "facing"]}
    return {"type": "object", "properties": {
        "cast": {"type": "array", "items": person, "minItems": 1},
        "marks": {"type": "object", "additionalProperties": xy},
        "line": {"type": "array", "items": {"type": "string"}, "minItems": 2, "maxItems": 2},
        "cameras": {"type": "object", "additionalProperties": camera},
        "staging": {"type": "object", "properties": {
            "places": {"type": "object", "properties": {c: place for c in cast}} if cast else {"type": "object"},
            "bystanders": {"type": "array", "items": person},
            "pattern": {"type": "string", "enum": list(staging_sheet.PATTERNS)},
            "owner": {"type": "string"},
            "moves": {"type": "array", "description": "every change of place in the scene; empty only when nobody leaves their mark (then give stays_put)", "items": {"type": "object", "properties": {
                "who": person, "from": at, "to": at, "beat": {"type": "string"}},
                "required": ["who", "from", "to", "beat"]}},
            "stays_put": {"type": "string", "description": "one line saying why nobody changes place, when moves is empty"},
            "exchanges": {"type": "array", "items": {"type": "object", "properties": {
                "pair": {"type": "array", "items": person, "minItems": 2, "maxItems": 2},
                "beats": {"type": "array", "items": {"type": "string"}}}, "required": ["pair", "beats"]}}},
            "required": ["places", "pattern", "owner", "moves"]},
    }, "required": ["cast", "marks", "line", "cameras", "staging"]}


# ---- checking ------------------------------------------------------------------------------------------------------------

def scene_for_check(sid, sheet, row=None):
    """The scene as staging_sheet reads it: the sheet plus what scenes.yaml already holds (recurring props)."""
    sheet = sheet if isinstance(sheet, dict) else {}
    cast = sheet.get("cast")
    scene = {"id": sid, "cast": {str(c): str(c) for c in cast if isinstance(c, str)} if isinstance(cast, list) else cast,
             "marks": sheet.get("marks"), "line": sheet.get("line"), "cameras": sheet.get("cameras"),
             "staging": sheet.get("staging")}
    if isinstance(row, dict) and row.get("recurring_props"):
        scene["recurring_props"] = row["recurring_props"]
    if isinstance(row, dict) and row.get("floor_plan"):        # how many rooms the scene covers decides whether moves are required
        scene["floor_plan"] = row["floor_plan"]
    if isinstance(row, dict) and row.get("aspect"):
        scene["aspect"] = row["aspect"]
    return scene


def rows_for(sid, sheet, row=None, shots=()):
    return staging_sheet.problems({sid: scene_for_check(sid, sheet, row)}, list(shots or ()))


def musts(rows):
    return [r for r in rows if r[2] == "must"]


def advice_of(rows):
    return [scene_runner.text_of(r) for r in rows if r[2] != "must"]


def grouped(rows):
    """[{cause, scenes: {scene: [text]}}] for the problems still open, one group per rubric id."""
    out = {}
    for where, rid, _level, text in rows:
        out.setdefault(rid, []).append(f"{where}: {text}")
    return [{"cause": LABELS.get(rid, "Other"), "id": rid, "problems": texts} for rid, texts in sorted(out.items())]


# ---- what Grace reads ----------------------------------------------------------------------------------------------------

def plain_lines(sheet):
    """The sheet in plain sentences, no field names."""
    sheet = sheet if isinstance(sheet, dict) else {}
    st = sheet.get("staging") if isinstance(sheet.get("staging"), dict) else {}
    cams = sheet.get("cameras") if isinstance(sheet.get("cameras"), dict) else {}
    out = []
    by = [b for b in st.get("bystanders") or [] if isinstance(b, str)]
    places = st.get("places") if isinstance(st.get("places"), dict) else {}
    for who, p in places.items():
        if isinstance(p, dict):
            face = face_words(sheet, who, p)
            out.append(f"{who} {'(just there, not part of it) ' if who in by else ''}starts at the {p.get('at')}{', ' + face if face else ''}.")
    pat = {"I": "two people face to face", "A": "three or more, two share the line at a time", "L": "three or more, two share the line at a time",
           "single": "one person alone", "none": "no fixed arrangement"}.get(st.get("pattern"), st.get("pattern"))
    owner = st.get("owner")
    out.append(f"Shape of the scene: {pat}. " + ("Nobody's scene in particular." if owner == "neutral" else f"It is {owner}'s scene.") if pat else "")
    for m in st.get("moves") or []:
        if isinstance(m, dict) and m.get("who"):
            out.append(f"{m.get('who')} moves from the {m.get('from')} to the {m.get('to')} ({m.get('beat')}).")
    line = sheet.get("line")
    if isinstance(line, list) and len(line) == 2:
        out.append(f"The line of action runs from the {line[0]} to the {line[1]}; the camera stays on one side.")
    for i, (name, c) in enumerate(cams.items(), 1):
        if isinstance(c, dict):
            kind = str(c.get("kind", "")).replace("_", " ")
            who = f" on {c['subject']}" if c.get("subject") else ""
            pair = f", matched with camera {name_no(cams, c.get('pair'))}" if c.get("pair") in cams else ""
            line_ = (f"Camera {i}: {kind}{who}, {c.get('lens'):g} mm at {c.get('height'):g} m{pair}." if isinstance(c.get("lens"), (int, float)) and isinstance(c.get("height"), (int, float)) else f"Camera {i}: {kind}{who}.")
            try:
                shown = staging_sheet.in_frame({"id": "x", "cast": {w: w for w in places}, "marks": sheet.get("marks"), "staging": st}, c)[0]
            except Exception:
                shown = []
            out.append(line_ + (f" In frame: {', '.join(shown)}." if shown else ""))
    return [x for x in out if x]


def face_words(sheet, who, p):
    """What a person faces, in words: the person or mark that lies within 20 degrees of their facing, else the bare degrees."""
    face = p.get("facing")
    if isinstance(face, str):
        return f"facing {face}"
    if not isinstance(face, (int, float)) or isinstance(face, bool):
        return ""
    marks = {k: staging_sheet._point(v) for k, v in (sheet.get("marks") or {}).items()} if isinstance(sheet.get("marks"), dict) else {}
    places = (sheet.get("staging") or {}).get("places") if isinstance(sheet.get("staging"), dict) else {}
    here = marks.get(p.get("at"))
    if here:
        best = None
        spots = [(w, marks.get(q.get("at")), "") for w, q in (places or {}).items() if w != who and isinstance(q, dict)]
        spots += [(m, v, "the ") for m, v in marks.items() if m != p.get("at")]
        for name, at, art in spots:
            if at and math.dist(here, at) > 0.01:
                off = abs((math.degrees(math.atan2(at[1] - here[1], at[0] - here[0])) - face + 180) % 360 - 180)
                if off <= 20 and (best is None or off < best[0]):
                    best = (off, f"{art}{name}")
        if best:
            return f"facing {best[1]}"
    return f"turned about {face:g} degrees (toward nothing marked)"


def name_no(cams, name):
    return str(list(cams).index(name) + 1) if name in cams else "?"


def map_svg(sheet, size=420):
    """A top-down map: marks, people, the line, numbered cameras. Plain SVG, text escaped, nothing read from outside."""
    sheet = sheet if isinstance(sheet, dict) else {}
    marks = {k: staging_sheet._point(v) for k, v in (sheet.get("marks") or {}).items()} if isinstance(sheet.get("marks"), dict) else {}
    marks = {k: v for k, v in marks.items() if v}
    cams = {k: v for k, v in (sheet.get("cameras") or {}).items() if isinstance(v, dict) and staging_sheet._point(v.get("at"))} if isinstance(sheet.get("cameras"), dict) else {}
    pts = list(marks.values()) + [staging_sheet._point(c["at"]) for c in cams.values()]
    if not pts:
        return ""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs) - 1, max(xs) + 2.5, min(ys) - 1, max(ys) + 1
    s = size / max(x1 - x0, y1 - y0, 1)
    px = lambda p: (round((p[0] - x0) * s, 1), round((y1 - p[1]) * s, 1))
    w, h = round((x1 - x0) * s), round((y1 - y0) * s)
    g = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="top-down map of the scene">',
         '<defs><marker id="mv" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#2d6a8f"/></marker></defs>',
         f'<rect width="{w}" height="{h}" fill="#faf7f2" stroke="#d9d2c7"/>']
    line = sheet.get("line")
    if isinstance(line, list) and len(line) == 2 and all(marks.get(m) for m in line if isinstance(m, str)) and all(isinstance(m, str) for m in line):
        (ax, ay), (bx, by) = px(marks[line[0]]), px(marks[line[1]])
        g.append(f'<line x1="{ax}" y1="{ay}" x2="{bx}" y2="{by}" stroke="#c0392b" stroke-width="2" stroke-dasharray="6 4"/>')
    st = sheet.get("staging") if isinstance(sheet.get("staging"), dict) else {}
    places = st.get("places") if isinstance(st.get("places"), dict) else {}
    for k, p in marks.items():
        x, y = px(p)
        g.append(f'<circle cx="{x}" cy="{y}" r="3" fill="#b8b0a4"/><text x="{x + 5}" y="{y - 4}" font-size="10" fill="#6b645a">{escape(str(k))}</text>')
    for who, pl in places.items():
        at = pl.get("at") if isinstance(pl, dict) else None
        if isinstance(at, str) and marks.get(at):
            x, y = px(marks[at])
            g.append(f'<circle cx="{x}" cy="{y}" r="9" fill="#2d6a8f"/><text x="{x}" y="{y + 4}" font-size="11" text-anchor="middle" fill="#fff">{escape(str(who)[:1])}</text>')
    for m in st.get("moves") or []:
        if isinstance(m, dict) and marks.get(m.get("from")) and marks.get(m.get("to")) and m.get("from") != m.get("to"):
            (ax, ay), (bx, by) = px(marks[m["from"]]), px(marks[m["to"]])
            g.append(f'<line x1="{ax}" y1="{ay}" x2="{bx}" y2="{by}" stroke="#2d6a8f" stroke-width="2" marker-end="url(#mv)"/>'
                     f'<text x="{(ax + bx) / 2}" y="{(ay + by) / 2 - 3}" font-size="9" fill="#2d6a8f">{escape(str(m.get("who", ""))[:1])}</text>')
    taken = []
    for i, (name, c) in enumerate(cams.items(), 1):
        x, y = px(staging_sheet._point(c["at"]))
        for _ in range(8):                     # two setups at nearly one spot would sit on top of each other: nudge the later one clear
            if all(abs(x - a) > 19 or abs(y - b) > 19 for a, b in taken):
                break
            x, y = x + 14, y + 14
        taken.append((x, y))
        g.append(f'<rect x="{x - 8}" y="{y - 8}" width="16" height="16" rx="3" fill="#333"/><text x="{x}" y="{y + 4}" font-size="11" text-anchor="middle" fill="#fff">{i}</text>')
    g.append("</svg>")
    return "".join(g)


# ---- the prompts ---------------------------------------------------------------------------------------------------------

def _yaml(x):
    return yaml.safe_dump(x, allow_unicode=True, sort_keys=False)


def scene_prompt(row, directory, cast, source_lines, note="", previous=None):
    bible = {k: v for k, v in row.items() if k not in ("cameras", "staging")}
    spec = os.path.join(directory, "source", "script-spec.yaml")
    script = open(spec, encoding="utf-8").read()[:9000] if os.path.isfile(spec) else ""
    brief_path = os.path.join(directory, "source", "source-brief.md")
    brief = open(brief_path, encoding="utf-8").read()[:3000] if os.path.isfile(brief_path) else ""
    text = f"""{INSTRUCTION}

Studio selected and fingerprinted the craft knowledge below. The craft text printed here is already open; any file listed by path only is opened with Read now. The project's own files (brief, script, bibles) are given to you in this message; do not open them:
{source_lines}

You are staging this scene only (the others are staged in separate calls). Its id is {row['id']}.
People you may use (cast ids): {', '.join(cast)}.

The scene's bible and floor plan (use exactly these rooms and doors):
{_yaml(bible)[:7000]}

The approved source brief (for the story, in brief):
{brief}

The approved script (use the beats that happen in this scene; keep their ids):
{script}
"""
    if previous:
        text += f"\nThe previous sheet for this scene:\n{_yaml(previous)}"
    if note:
        text += f"\nGrace asked for this change. Make it, and keep the rest as it is:\n{note}\n"
    return text


def repair_prompt(sid, sheet, rows, n):
    lines = "\n".join(f"- {scene_runner.text_of(r)}" for r in rows)
    return f"""Studio checked your staging sheet for scene {sid} (repair round {n}) and found only these problems:
{lines}

Return the complete corrected sheet for this scene in the same shape. Change what these lines ask and nothing else. Do not open files.

Your current sheet:
{_yaml(sheet)}"""


def _seat_calls(cr, project, task, pipe, directory, by_id, cast):
    """-> (call, source_lines). call(sid, prompt, tag, effort_=None, verify=False) -> (sheet, error): one Staging director call
    for one scene, its schema built from this project's own names. The same function serves the first run and a redo of
    one scene."""
    tasks, room = cr.tasks, cr.room
    seat = cr._seat(SEAT)
    card = os.path.join(pipe, "team", seat["card"])
    task_dir = os.path.join(directory, task["artifact_dir"])
    # The pack is the craft files only (kb/craft/staging.md, plus dialogue-scenes.md for a dialogue project). The project's own files
    # (brief, story, bibles, script) are inputs: they are in the prompt, so the director is not held to reopening them (a scene went
    # unstaged on Dec 10 because it skipped four of them).
    kp = task["knowledge_pack"]
    root = os.path.dirname(pipe)
    craft = [p for p in (kp.get("read_sources") or [r["path"] for r in kp["sources"]]) if str(p).startswith("kb/") or str(p).endswith("staging_director.md")]
    # Dec 11 (tester): the craft files are in the prompt itself, so there is nothing to skip; only a file over 40 KB is still opened.
    inlined, text = [], ""
    for p in craft:
        full = os.path.join(root, p)
        if str(p).startswith("kb/") and os.path.isfile(full) and os.path.getsize(full) <= 40000:
            with open(full, encoding="utf-8") as fh:
                text += f"\n\n=== {p} ===\n{fh.read()}"
            inlined.append(full)
    to_open = [p for p in craft if os.path.join(root, p) not in inlined and os.path.normpath(os.path.join(root, p)) != os.path.normpath(card)]     # the card is the system prompt: it is read
    source_lines = "\n".join(f"- {os.path.join(root, p)}" for p in to_open)
    if text:
        source_lines += ("\n\nCraft knowledge, already open in this message (do not Read these files again):" + text)
    craft = [os.path.join(root, p) for p in to_open]

    def call(sid, prompt, tag, effort_=None, verify=False):
        got, err = _once(sid, prompt, tag, effort_, verify)
        if verify and err and "skipped required knowledge" in str(err):       # one more try that names what was skipped
            got, err = _once(sid, prompt + f"\n\nYour last answer was refused: {err}. Open those files with Read first, then answer.", tag + "b", effort_, verify)
        return got, err

    def _once(sid, prompt, tag, effort_=None, verify=False):
        system = os.path.join(task_dir, f"system-{tag}.md")
        cr._write_system(system, card, "This is a Studio production task. Return the complete staging sheet the response schema asks for. Do not edit project files; Grace approves the staged result first.")
        result = room.call_seat(seat, "task", prompt, system, directory, room=str(project), turn=f"{task['id']}-{tag}",
                                response_schema=sheet_schema(cast, by_id[sid]), **({"effort": effort_} if effort_ else {}))
        if result.get("status") != "ok":
            return None, result.get("error") or result.get("status")
        if verify:      # the seat must have reopened its pack; a scene that skipped it is an error for that scene, not for the run
            try:
                tasks.execution_receipt(project, task["id"], (result.get("meta") or {}).get("tool_evidence") or [],
                                        injected_sources=[card, *inlined], only_sources=craft, receipt_file=f"execution-{tag}.yaml",
                                        reads_optional=bool(inlined) and not craft, pipe=pipe)
            except tasks.CapabilityTaskError as exc:
                return None, str(exc)
        return staging_sheet.aim_cameras(result.get("artifact") or {}), None      # Studio aims the cameras; the director never types a facing
    return call, source_lines


# ---- the run -------------------------------------------------------------------------------------------------------------

def run_staging(project, pipe=None, revision=None):
    """Stage every scene. -> the task, at needs_approval (or failed)."""
    import capability_runner as cr
    tasks, room = cr.tasks, cr.room
    pipe = pipe or tasks.PIPE
    directory = tasks.project_dir(project, pipe)
    note = ""
    if revision:
        note = " ".join(str(a.get("a")) for a in revision.get("answers") or [] if isinstance(a, dict))
    task = tasks.prepare(project, CAPABILITY, scope={"project": str(project)}, inputs={"project": str(project)}, runner="studio_seat_task", pipe=pipe)
    tasks.transition(project, task["id"], "running", pipe=pipe)
    rows = cr._scene_rows(directory)
    if not rows:
        return tasks.transition(project, task["id"], "failed", detail="scenes.yaml has no scenes: build the visual bibles first", pipe=pipe)
    cast = cast_ids(directory)
    if not cast:
        return tasks.transition(project, task["id"], "failed", detail="the visual bibles list no characters: build them first", pipe=pipe)
    floor_plans, err = None, None
    if not all(r.get("floor_plan") for r in rows):          # an older project: the rooms are drawn here, once
        floor_plans, err = cr._design_sets(project, task, directory, pipe)
        if err:
            return tasks.transition(project, task["id"], "failed", detail=err, pipe=pipe)
        rows = cr._merge_floor_plans({"scenes": rows}, floor_plans)["scenes"]
    by_id = {str(r["id"]): r for r in rows}
    call, source_lines = _seat_calls(cr, project, task, pipe, directory, by_id, cast)
    effort = room.settings().get("repair_effort") or None

    def tag_for(sid, kind):
        return f"{list(by_id).index(sid) + 1}-{kind}"

    def make(sid):
        return call(sid, scene_prompt(by_id[sid], directory, cast, source_lines, note), tag_for(sid, "draft"), verify=True)

    def check(sid, sheet):
        return musts(rows_for(sid, sheet, by_id[sid]))

    def repair(sid, sheet, found, n):
        return call(sid, repair_prompt(sid, sheet, found, n), tag_for(sid, f"fix{n}"), effort_=effort)

    def progress(i, total, sid, stage):
        tasks.set_progress(project, task["id"], f"Staging director · scene {i} of {total} · {stage}", pipe=pipe)

    result = scene_runner.run_scenes(list(by_id), make, check, repair, progress=progress,
                                     record=scene_runner.appender(os.path.join(directory, task["artifact_dir"])),
                                     workers=int(room.settings().get("staging_workers") or 3))
    artifact = build_artifact(by_id, result, floor_plans)
    if not result["pieces"]:
        return tasks.transition(project, task["id"], "failed", detail="no scene could be staged: " + "; ".join(f"{k}: {v}" for k, v in list(result["errors"].items())[:3]), pipe=pipe)
    tasks.save_artifact(project, task["id"], artifact, pipe=pipe)
    return tasks.transition(project, task["id"], "needs_approval", detail="staging staged for review; no canonical production files changed.", pipe=pipe)


def scene_entry(sid, row, sheet, error=None, left=None):
    rows = rows_for(sid, sheet, row) if sheet else []
    return {"id": sid, "name": str(row.get("name") or row.get("scene") or sid), "status": "failed" if sheet is None else "staged",
            "sheet": sheet, "plain": plain_lines(sheet), "map": map_svg(sheet), "advice": advice_of(rows),
            "left": [scene_runner.text_of(r) for r in musts(rows)] if sheet else [f"no sheet: {error or 'not staged'}"], "error": error, "approved_by": None, "approved_at": None}


def build_artifact(by_id, result, floor_plans=None):
    entries, open_rows = [], []
    for sid, row in by_id.items():
        sheet = result["pieces"].get(sid)
        entries.append(scene_entry(sid, row, sheet, result["errors"].get(sid)))
        if sheet:
            open_rows += musts(rows_for(sid, sheet, row))
    art = {"scenes": entries, "open_questions": []}
    failed = [(e["id"], e.get("error")) for e in entries if e["status"] == "failed"]
    if failed:      # a scene with no sheet is a problem to show, never "ready for review" with nothing open
        open_rows += [(sid, "NS", "must", f"scene {sid} has no sheet: {err or 'it was not staged'}. Press Change on it to try again.") for sid, err in failed]
    if floor_plans:
        art["floor_plans"] = floor_plans
    if open_rows:
        art["studio_check"] = [f"{w}: {t}" for w, _r, _l, t in open_rows]
        art["studio_check_groups"] = grouped(open_rows)
    return art


# ---- Grace's decisions, one scene at a time -------------------------------------------------------------------------------

def _state_path(directory, task):
    return os.path.join(directory, task["artifact_dir"], "scenes-state.yaml")


def overlay(directory, task, artifact):
    """The staged artifact is never edited. What Grace decided about each scene (approved, changed) lives beside it and is
    laid over it whenever the step is read."""
    state = _load(_state_path(directory, task))
    art = copy.deepcopy(artifact or {})
    for e in art.get("scenes") or []:
        e.update(state.get(str(e.get("id"))) or {})
    open_rows = [x for e in art.get("scenes") or [] for x in e.get("left") or []]
    if not open_rows:
        art.pop("studio_check", None)
        art.pop("studio_check_groups", None)
    risks = [f"{e.get('name') or e.get('id')}: {a}" for e in art.get("scenes") or [] for a in e.get("advice") or []]
    if risks:        # Dec 10: the step said "0 open risks" while its cards listed advice
        art["open_risks"] = risks
    else:
        art.pop("open_risks", None)
    return art


_LOCK = threading.RLock()       # Grace's clicks and a one-scene redo can land together; each read-change-write of the decisions is one step


def _decide(directory, task, sid, fields):
    path = _state_path(directory, task)
    with _LOCK:
        state = _load(path)
        state[str(sid)] = {**(state.get(str(sid)) or {}), **fields}
        studio_files.write_yaml(path, state)


def approve_scene(project, task_id, scene_id, who, pipe=None):
    import capability_runner as cr
    tasks = cr.tasks
    pipe = pipe or tasks.PIPE
    directory = tasks.project_dir(project, pipe)
    if who != "grace":
        raise tasks.CapabilityTaskError("only Grace can approve a staging sheet")
    task = tasks.load_task(project, task_id, pipe)
    if task.get("capability") != CAPABILITY or task.get("status") != "needs_approval":
        raise tasks.CapabilityTaskError("only a staged staging step can be approved scene by scene")
    art = overlay(directory, task, cr._artifact(directory, task))
    entry = next((e for e in art.get("scenes") or [] if str(e.get("id")) == str(scene_id)), None)
    if not entry or not entry.get("sheet"):
        raise tasks.CapabilityTaskError("that scene has no sheet to approve")
    if entry.get("left"):
        raise tasks.CapabilityTaskError("this sheet still has problems Studio's check refuses: " + "; ".join(entry["left"][:2]))
    when = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    with _LOCK:
        if tasks.load_task(project, task_id, pipe).get("status") != "needs_approval":
            raise tasks.CapabilityTaskError("this staging step is no longer waiting for approval")
        _decide(directory, task, scene_id, {"status": "approved", "approved_by": "grace", "approved_at": when})
    return dict(entry, status="approved", approved_by="grace", approved_at=when)


def all_approved(artifact):
    return bool(artifact.get("scenes")) and all(e.get("status") == "approved" for e in artifact["scenes"])


def apply(project, task, artifact, directory, pipe):
    """Write the approved sheets into scenes.yaml. Called by capability_runner.approve once every scene is approved."""
    import capability_runner as cr
    tasks = cr.tasks
    artifact = overlay(directory, task, artifact)
    if not all_approved(artifact):
        left = [str(e.get("id")) for e in artifact.get("scenes") or [] if e.get("status") != "approved"]
        raise tasks.CapabilityTaskError("approve every scene's sheet first (left: " + ", ".join(left[:4]) + ")")
    current = cr._load(os.path.join(directory, "scenes.yaml"))
    if artifact.get("floor_plans"):
        current = cr._merge_floor_plans(current, artifact["floor_plans"])
    maps = []
    have = {str(r.get("id")): r for r in current.get("scenes") or [] if isinstance(r, dict)}
    for e in artifact["scenes"]:
        m = {"id": e["id"], **{k: e["sheet"].get(k) for k in FIELDS}}
        if isinstance(m.get("cast"), list):          # scenes.yaml and the blocking check read cast as {id: name}; names already there stay
            named = (have.get(str(e["id"])) or {}).get("cast")
            named = named if isinstance(named, dict) else {}
            m["cast"] = {str(c): str(named.get(c) or c) for c in m["cast"]}
        maps.append(m)
    current = cr._merge_blocking_maps(current, maps)
    cr._archive(directory, "scenes.yaml", task["id"], pipe)
    cr._write_yaml(directory, "scenes.yaml", current)
    studio_files.write_yaml(os.path.join(directory, "staging-approved.yaml"), {"task": task["id"], "scenes": len(maps)})


# ---- state ----------------------------------------------------------------------------------------------------------------

def is_done(directory):
    """True when every scene has a sheet, or the project was planned before this step existed (it skips the step)."""
    path = os.path.join(directory, "scenes.yaml")
    rows = [r for r in (_load(path).get("scenes") or []) if isinstance(r, dict)] if os.path.isfile(path) else []
    if rows and all(isinstance(r.get("staging"), dict) for r in rows):
        return True
    if os.path.isfile(os.path.join(directory, "staging-approved.yaml")):
        return False              # it was staged once; scenes rebuilt since (Redo of the bibles) must be staged again, not mistaken for an older project
    shots = _load(os.path.join(directory, "shots.yaml")).get("shots")
    return bool(shots) and not any(isinstance(r.get("staging"), dict) for r in rows)


def plan_blocked(project, pipe=None):
    """The reason the shot plan may not run yet, or None. A project that has begun staging (a staging task, an approval marker, or a scene with a
    sheet) needs a sheet for every scene before it is planned; a project that never began (older ones, and a plain fixture) plans as before."""
    import capability_runner as cr
    pipe = pipe or cr.tasks.PIPE
    directory = cr.tasks.project_dir(project, pipe)
    if is_done(directory):
        return None
    rows = [r for r in (_load(os.path.join(directory, "scenes.yaml")).get("scenes") or []) if isinstance(r, dict)]
    began = (os.path.isfile(os.path.join(directory, "staging-approved.yaml")) or any(isinstance(r.get("staging"), dict) for r in rows)
             or any(t.get("capability") == CAPABILITY for t in cr.tasks.list_tasks(project, pipe)))
    return "The shot plan needs a staging sheet for every scene, and some scenes have none. Run the Staging step first." if began else None


# ---- the hand-off to the shot plan ---------------------------------------------------------------------------------------

def staged_scenes(directory):
    """{scene id: its scenes.yaml row} for every scene that has an approved staging sheet."""
    doc = _load(os.path.join(directory, "scenes.yaml"))
    return {str(r["id"]): r for r in (doc.get("scenes") or []) if isinstance(r, dict) and r.get("id") is not None and isinstance(r.get("staging"), dict)}


def mark_choices(staged):
    """Every mark of the staged scenes: a shot's blocking start and end are chosen from these, never invented ("走廊深处", Dec 10)."""
    return sorted({str(m) for r in staged.values() for m in (r.get("marks") or {})})


def camera_choices(staged):
    return sorted({str(n) for r in staged.values() for n in (r.get("cameras") or {})})


def handoff_note(staged):
    """The prompt lines for a plan whose scenes are already staged: setups are chosen, never made."""
    rows = []
    for sid, r in staged.items():
        cams = r.get("cameras") or {}
        st = r.get("staging") or {}
        scene = dict(r, id=sid)
        allowed = {w: [p.get("at")] for w, p in (st.get("places") or {}).items() if isinstance(p, dict)}
        for m in st.get("moves") or []:
            if isinstance(m, dict) and m.get("who") in allowed and m.get("to") not in allowed[m["who"]]:
                allowed[m["who"]].append(m.get("to"))
        def frame_of(c):
            try:
                return staging_sheet.in_frame(scene, c)[0]
            except Exception:
                return []
        def holds(c):
            """The marks where this setup's own subject is in frame: a subject who walks is only held while he is at one of these."""
            who = c.get("subject")
            if who not in allowed:
                return None
            try:
                return [m for m in allowed[who] if staging_sheet.holds_at(scene, c, m)]
            except Exception:
                return None
        rows.append({"scene": sid, "cast": list(r.get("cast") or {}), "marks": list((r.get("marks") or {})), "line": r.get("line"),
                     "cameras": {n: dict({"kind": c.get("kind"), "subject": c.get("subject"), "pair": c.get("pair"), "people_in_frame": frame_of(c)},
                                         **({"holds_subject_only_when_at": holds(c)} if holds(c) is not None else {}))
                                 for n, c in cams.items() if isinstance(c, dict)},
                     "places": st.get("places"), "moves": st.get("moves") or [], "each_person_may_be_placed_at": allowed})
    return ("\n\nStaging (approved by Grace, one sheet per scene). These scenes are already staged: choose each shot's camera_setup ONLY "
            "from its scene's cameras below; never invent a camera and never change a camera's lens or height (a different lens is a "
            "different setup, and that is the Staging director's to add). Do NOT return a blocking map for these scenes. Blocking uses only "
            "the marks and people listed here, and a person is only ever placed at their place or at the end of one of the listed moves (a shot may not put "
            "someone on another mark; the sheet decides who walks where; each_person_may_be_placed_at lists the marks you may use for them). "
            "In a shot's blocking list ONLY the people in people_in_frame for the shot's camera_setup: anyone else is outside that frame and the "
            "plan check reports them as out of frame or behind the camera. A setup whose subject walks holds him only while he stands at one of the marks in "
            "holds_subject_only_when_at: when a shot puts its subject anywhere else, choose another setup of that scene.\n" + yaml.safe_dump(rows, allow_unicode=True, sort_keys=False))


def _redo_scene(project, task, pipe, directory, entry, sid, words):
    """The Staging director redoes one scene with Grace's words: the same checks and at most two repair rounds as a first run.
    -> the new scene entry (not yet stored anywhere)."""
    import capability_runner as cr
    tasks, room = cr.tasks, cr.room
    rows = cr._scene_rows(directory)
    art_fp = (entry or {}).get("_floor_plans")
    if art_fp:
        rows = cr._merge_floor_plans({"scenes": rows}, art_fp)["scenes"]
    by_id = {str(r["id"]): r for r in rows}
    if sid not in by_id:
        raise tasks.CapabilityTaskError("that scene is not in this project")
    cast = cast_ids(directory)
    call, source_lines = _seat_calls(cr, project, task, pipe, directory, by_id, cast)
    effort = room.settings().get("repair_effort") or None
    n = int(time.time())            # every redo gets its own turn, system file and receipt
    idx = list(by_id).index(sid) + 1

    def make(_):
        return call(sid, scene_prompt(by_id[sid], directory, cast, source_lines, words, previous=(entry or {}).get("sheet")), f"{idx}-change{n}", verify=True)

    result = scene_runner.run_scenes([sid], make, lambda i, sheet: musts(rows_for(i, sheet, by_id[sid])),
                                     lambda i, sheet, found, k: call(i, repair_prompt(i, sheet, found, k), f"{idx}-change{n}-fix{k}", effort_=effort),
                                     record=scene_runner.appender(os.path.join(directory, task["artifact_dir"]), "repair-rows.jsonl"))
    if sid not in result["pieces"]:
        raise tasks.CapabilityTaskError("the Staging director could not redo this scene: " + str(result["errors"].get(sid)))
    new = scene_entry(sid, by_id[sid], result["pieces"][sid])
    new["asked"] = words
    return new


def change_scene(project, task_id, scene_id, words, pipe=None):
    """Grace asked for a change to one scene: the Staging director redoes only that scene with her words, the same checks and
    at most two repair rounds run, and the result replaces that scene's staged sheet. Other scenes keep their decisions."""
    import capability_runner as cr
    tasks = cr.tasks
    pipe = pipe or tasks.PIPE
    directory = tasks.project_dir(project, pipe)
    task = tasks.load_task(project, task_id, pipe)
    if task.get("capability") != CAPABILITY or task.get("status") != "needs_approval":
        raise tasks.CapabilityTaskError("only a staged staging step can be changed scene by scene")
    words = " ".join(str(words or "").split())
    if not words:
        raise tasks.CapabilityTaskError("write what to change")
    art = overlay(directory, task, cr._artifact(directory, task))
    entry = next((e for e in art.get("scenes") or [] if str(e.get("id")) == str(scene_id)), None)
    if not entry:
        raise tasks.CapabilityTaskError("that scene is not in this step")
    sid = str(scene_id)
    new = _redo_scene(project, task, pipe, directory, dict(entry, _floor_plans=art.get("floor_plans")), sid, words)
    with _LOCK:      # the redo took minutes; Grace may have approved the step meanwhile, and then nothing is changed
        if tasks.load_task(project, task_id, pipe).get("status") != "needs_approval":
            raise tasks.CapabilityTaskError("the step was approved while this scene was being redone; nothing was changed. Redo staging to change it.")
        _decide(directory, task, sid, {k: new[k] for k in ("sheet", "plain", "map", "advice", "left", "status", "error", "approved_by", "approved_at", "asked")})
    return new


def reopen_scene(project, scene_id, words, pipe=None):
    """Dec 11 (Grace): one mis-aimed camera on an approved sheet must not mean redoing Staging. The Staging director redoes only that scene
    and a NEW staging step opens for Grace: every other scene keeps its approval (who and when), this one waits for her. Approving the
    step writes all sheets again (the same ones for the other scenes), and the shot plan is then re-planned for this scene only."""
    import capability_runner as cr
    tasks = cr.tasks
    pipe = pipe or tasks.PIPE
    directory = tasks.project_dir(project, pipe)
    words = " ".join(str(words or "").split())
    if not words:
        raise tasks.CapabilityTaskError("write what to change")
    mine = [t for t in tasks.list_tasks(project, pipe) if t.get("capability") == CAPABILITY]
    if any(t.get("status") in ("prepared", "running") for t in mine):
        raise tasks.CapabilityTaskError("a staging step is still running; wait for it")
    waiting = next((t for t in mine if t.get("status") == "needs_approval"), None)
    if waiting:
        return change_scene(project, waiting["id"], scene_id, words, pipe)          # a step is already open: change it there
    done = next((t for t in mine if t.get("status") == "completed"), None)
    if not done:
        raise tasks.CapabilityTaskError("there is no approved staging step to change")
    sid = str(scene_id)
    art = overlay(directory, done, cr._artifact(directory, done))
    entry = next((e for e in art.get("scenes") or [] if str(e.get("id")) == sid), None)
    if not entry:
        raise tasks.CapabilityTaskError("that scene is not in the approved staging step")
    task = tasks.prepare(project, CAPABILITY, scope={"project": str(project)}, inputs={"project": str(project), "reopened_scene": sid, "reopened_from": done["id"]},
                         runner="studio_seat_task", pipe=pipe)
    tasks.transition(project, task["id"], "running", pipe=pipe)
    try:
        tasks.set_progress(project, task["id"], f"Staging director · redoing scene {sid}", pipe=pipe)
        new = _redo_scene(project, task, pipe, directory, dict(entry, _floor_plans=art.get("floor_plans")), sid, words)
    except Exception as exc:
        return tasks.transition(project, task["id"], "failed", detail=str(exc), pipe=pipe)
    art = copy.deepcopy(art)
    for k in ("studio_check", "studio_check_groups", "open_risks"):
        art.pop(k, None)
    art["scenes"] = [new if str(e.get("id")) == sid else e for e in art.get("scenes") or []]
    left = [x for e in art["scenes"] for x in e.get("left") or []]
    if left:
        art["studio_check"] = left
    tasks.save_artifact(project, task["id"], art, pipe=pipe)
    return tasks.transition(project, task["id"], "needs_approval", detail=f"staging reopened for scene {sid}; the other scenes keep their approval.", pipe=pipe)
