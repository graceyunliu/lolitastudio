#!/usr/bin/env python3
"""AGE-445 (Dec 10): the staging step. One scene per call, a "must" sent back with only the failing lines and repaired,
advice never blocking, Grace's approval scene by scene, an older project left alone. Seats are faked; nothing is called.

    python3 tests/test_staging_step.py            (from the pipeline folder)
"""
import copy
import re
import os
import sys
import tempfile
from unittest.mock import patch

import yaml

BIN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin")
sys.path.insert(0, BIN)

import capability_runner as runner  # noqa: E402
import capability_tasks as tasks  # noqa: E402
import room  # noqa: E402
import staging_step as SG  # noqa: E402

FAILS = []


def check(name, got, want):
    if got != want:
        FAILS.append(f"{name}: got {got!r}, want {want!r}")


def write(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(value) if isinstance(value, str) else yaml.safe_dump(value, fh, allow_unicode=True, sort_keys=False)


GOOD = {
    "cast": ["luozhen", "yangye", "cat"],
    "marks": {"wall": [3.2, 1.0], "door": [0.5, 4.0], "table": [5.0, -2.0], "inner_door": [6.0, 3.0]},
    "line": ["door", "wall"],
    "cameras": {
        "e_a": {"at": [4.5, -1.5], "facing": 120, "lens": 35, "height": 1.5, "kind": "master"},
        "e_b": {"at": [3.4, 0.4], "facing": 129, "lens": 85, "height": 1.5, "kind": "over_shoulder", "subject": "yangye", "pair": "e_c"},
        "e_c": {"at": [0.9, 3.4], "facing": -46, "lens": 85, "height": 1.5, "kind": "over_shoulder", "subject": "luozhen", "pair": "e_b"},
    },
    "staging": {"places": {"luozhen": {"at": "wall", "facing": "yangye"}, "yangye": {"at": "door", "facing": "luozhen"},
                           "cat": {"at": "door", "facing": "table"}},
                "bystanders": ["cat"], "pattern": "I", "owner": "luozhen", "exchanges": []},
}
NO_BYSTANDER = copy.deepcopy(GOOD)
NO_BYSTANDER["staging"]["bystanders"] = []                      # three people, pattern I: a "must"
NO_MASTER = copy.deepcopy(GOOD)
NO_MASTER["cameras"]["e_a"]["kind"] = "profile"                  # advice only (D6), never blocks

SCENES = [{"id": "s1", "name": "Gallery", "floor_plan": {"rooms": [{"id": "hall", "name": "hall"}]}},
          {"id": "s2", "name": "Apartment", "floor_plan": {"rooms": [{"id": "flat", "name": "flat"}]}},
          {"id": "s3", "name": "Roof", "floor_plan": {"rooms": [{"id": "roof", "name": "roof"}]}}]


def project(root, shots=False):
    write(os.path.join(root, "project.yaml"), {"project": {"title": "Fixture", "aspect_ratio": "16:9", "modules": ["dialogue"], "setting": "modern"}})
    write(os.path.join(root, "scenes.yaml"), {"scenes": copy.deepcopy(SCENES)})
    write(os.path.join(root, "source", "script-spec.yaml"), {"beats": [{"id": "B06", "location": "Gallery"}, {"id": "B08", "location": "Apartment"}]})
    write(os.path.join(root, "structure", "story.md"), "story")
    write(os.path.join(root, "source", "source-brief.md"), "brief")
    write(os.path.join(root, "bibles", "characters.yaml"), {"characters": {"luozhen": {}, "yangye": {}, "cat": {}}})
    write(os.path.join(root, "bibles", "project-look.yaml"), {"project_look": {}})
    if shots:
        write(os.path.join(root, "shots.yaml"), {"shots": [{"id": "S01"}]})
        write(os.path.join(root, "groups.yaml"), {"groups": [{"id": "G1"}]})


def run_task(root, drafts, fixes):
    calls = []

    def fake(seat, kind, prompt, sysfile, cwd, holder=None, room=None, turn=None, response_schema=None, effort=None):
        calls.append({"seat": seat["id"], "turn": str(turn), "prompt": prompt, "schema": response_schema, "effort": effort})
        sid = next(x["id"] for x in SCENES if f"Its id is {x['id']}." in prompt or f"scene {x['id']} (repair" in prompt)
        if "(repair round" in prompt:
            return {"status": "ok", "artifact": copy.deepcopy(fixes[sid].pop(0)), "meta": {}}
        return {"status": "ok", "artifact": copy.deepcopy(drafts[sid]), "meta": {}}

    with patch.object(room, "call_seat", side_effect=fake), patch.object(tasks, "execution_receipt"):
        task = runner.run_preproduction(root, "staging")
    return task, calls


def main():
    check("the step sits between the bibles and the shot plan", list(runner.PREPRODUCTION)[2:5], ["build_bibles", "staging", "plan_shots"])
    check("its seat", runner.PREPRODUCTION["staging"]["seat"], "staging_director")
    root = tempfile.mkdtemp(prefix="studio-staging-")
    project(root)

    state = runner.preproduction_state(root)
    check("a project with bibles and no plan is waiting for staging", (state["stages"][2]["done"], state["next"]), (True, "staging"))

    # s1 clean; s2 has a must (three people, pattern I, no bystanders) that one repair fixes; s3 is advice only
    task, calls = run_task(root, {"s1": GOOD, "s2": NO_BYSTANDER, "s3": NO_MASTER}, {"s2": [GOOD]})
    check("staged for Grace", task["status"], "needs_approval")
    drafts = [c for c in calls if "(repair round" not in c["prompt"]]
    fixes = [c for c in calls if "(repair round" in c["prompt"]]
    check("one scene per call", sorted(c["turn"].rsplit("-", 2)[-2:] for c in drafts), [["1", "draft"], ["2", "draft"], ["3", "draft"]])   # scenes run side by side, so order varies
    check("every call is the Staging director", {c["seat"] for c in calls}, {"staging_director"})
    check("a draft carries its craft files and not the project's own", all("kb/craft/staging.md" in c["prompt"] and "source-brief.md" not in c["prompt"].split("The craft text printed here")[1].split("You are staging")[0] for c in drafts), True)
    check("the pack is the card, staging.md and, for dialogue, dialogue-scenes.md", sorted(
        os.path.basename(r["path"]) for r in tasks.load_task(root, task["id"])["knowledge_pack"]["sources"] if "/kb/" in "/" + r["path"] or "cards/" in r["path"]),
        ["dialogue-scenes.md", "staging.md", "staging_director.md"])
    check("only the scene that failed went back", len(fixes), 1)
    check("with only the failing line", ("exchanges" in fixes[0]["prompt"] or "bystander" in fixes[0]["prompt"]) and "Reopen" not in fixes[0]["prompt"], True)
    check("at low effort", fixes[0]["effort"], "low")
    sc = drafts[0]["schema"]["properties"]
    check("cast ids are fixed choices", sc["cast"]["items"]["enum"], ["luozhen", "yangye", "cat"])
    check("so are the kinds", sc["cameras"]["additionalProperties"]["properties"]["kind"]["enum"][:2], ["master", "two_shot"])
    check("and the patterns", sc["staging"]["properties"]["pattern"]["enum"], ["I", "A", "L", "single", "none"])

    art = yaml.safe_load(open(os.path.join(root, task["artifact_dir"], "artifact.yaml"), encoding="utf-8"))
    by = {e["id"]: e for e in art["scenes"]}
    check("nothing left open", (art.get("studio_check"), [e["left"] for e in art["scenes"]]), (None, [[], [], []]))
    check("advice shows beside the sheet and does not block", (by["s3"]["advice"] != [], by["s3"]["status"]), (True, "staged"))
    check("a plain-lines reading, no field names", any(l.startswith("luozhen") for l in by["s1"]["plain"]) and not any("staging" in l or "pattern:" in l for l in by["s1"]["plain"]), True)
    check("a top-down map", by["s1"]["map"].startswith("<svg") and "e_a" not in by["s1"]["map"], True)
    rows = open(os.path.join(root, task["artifact_dir"], "repair-rows.jsonl"), encoding="utf-8").read().splitlines()
    check("every check is saved (three first drafts and one repair)", len(rows), 4)

    # Grace asks for a change to one scene: only that scene is redone, with her words and the previous sheet
    seen = []

    def fake_change(seat, kind, prompt, sysfile, cwd, holder=None, room=None, turn=None, response_schema=None, effort=None):
        seen.append(prompt)
        return {"status": "ok", "artifact": copy.deepcopy(GOOD), "meta": {}}

    SG.approve_scene(root, task["id"], "s1", who="grace")
    with patch.object(room, "call_seat", side_effect=fake_change), patch.object(tasks, "execution_receipt"):
        new = SG.change_scene(root, task["id"], "s3", "put the master back in the room")
    check("one call for one scene", len(seen), 1)
    check("with her words and the previous sheet", "put the master back in the room" in seen[0] and "profile" in seen[0], True)
    view = {e["id"]: e for e in SG.overlay(root, tasks.load_task(root, task["id"]), art_of(root, task))["scenes"]}
    check("the changed scene is staged again, advice gone", (view["s3"]["status"], view["s3"]["advice"], view["s3"]["asked"]), ("staged", [], "put the master back in the room"))
    check("other scenes keep their decisions", (view["s1"]["status"], view["s2"]["status"]), ("approved", "staged"))
    try:
        SG.change_scene(root, task["id"], "s3", "  ")
        check("an empty change is refused", "no error", "an error")
    except tasks.CapabilityTaskError:
        pass

    # Grace approves one scene at a time; nobody else can
    try:
        SG.approve_scene(root, task["id"], "s1", who="codex")
        check("only Grace approves", "no error", "an error")
    except tasks.CapabilityTaskError:
        pass
    check("the whole step cannot be approved yet", _refused(root, task["id"]), True)
    for sid in ("s1", "s2", "s3"):
        SG.approve_scene(root, task["id"], sid, who="grace")
    art = SG.overlay(root, tasks.load_task(root, task["id"]), yaml.safe_load(open(os.path.join(root, task["artifact_dir"], "artifact.yaml"), encoding="utf-8")))
    check("who and when are recorded", [(e["approved_by"], bool(e["approved_at"])) for e in art["scenes"]], [("grace", True)] * 3)
    runner.approve(root, task["id"])
    doc = yaml.safe_load(open(os.path.join(root, "scenes.yaml"), encoding="utf-8"))
    row = {r["id"]: r for r in doc["scenes"]}
    check("the sheets are written into scenes.yaml", [sorted(row[s]["staging"]) for s in ("s1", "s2")][0], ["bystanders", "exchanges", "owner", "pattern", "places"])
    check("with the cat as a bystander", row["s2"]["staging"]["bystanders"], ["cat"])
    check("and the cameras", sorted(row["s1"]["cameras"]), ["e_a", "e_b", "e_c"])
    check("the floor plan is kept", row["s1"]["floor_plan"]["rooms"][0]["id"], "hall")
    check("staging is done", SG.is_done(root), True)
    try:
        SG.change_scene(root, task["id"], "s3", "too late")
        check("a change after the step was approved is refused", "no error", "an error")
    except tasks.CapabilityTaskError:
        pass
    import shutil
    rebuilt = tempfile.mkdtemp(prefix="studio-staging-rebuilt-")
    shutil.copytree(root, rebuilt, dirs_exist_ok=True)
    write(os.path.join(rebuilt, "shots.yaml"), {"shots": [{"id": "S01"}]})
    write(os.path.join(rebuilt, "scenes.yaml"), {"scenes": copy.deepcopy(SCENES)})      # Redo of the bibles wrote the scenes again, with no sheets
    check("scenes rebuilt after staging are not mistaken for an older project", SG.is_done(rebuilt), False)

    # the hand-off: the shot plan chooses setups, never makes them
    staged = SG.staged_scenes(root)
    check("every staged scene is found", sorted(staged), ["s1", "s2", "s3"])
    check("the choices are the sheet's camera names", SG.camera_choices(staged), ["e_a", "e_b", "e_c"])
    note = SG.handoff_note(staged)
    check("the plan prompt says choose, never invent", ("ONLY" in note and "never change a camera's lens" in note and "Do NOT return a blocking map" in note), True)
    keep = runner._merge_blocking_maps(yaml.safe_load(open(os.path.join(root, "scenes.yaml"), encoding="utf-8")), [{"id": "s1", "cameras": {"zz": {"at": [0, 0]}}}])
    check("a blocking map cannot redraw a staged scene", sorted(next(r for r in keep["scenes"] if r["id"] == "s1")["cameras"]), ["e_a", "e_b", "e_c"])
    bad = {"shots": [{"id": "S01", "scene": "s1", "camera_setup": "e_z", "emotion": {"luozhen": "x"}, "blocking": {"luozhen": {"start": "wall"}}}], "groups": []}
    check("a shot on a setup that is not on its sheet is a plan problem", any("e_z" in p and "not a setup of scene s1" in p for p in runner.plan_problems(root, bad)), True)
    ok = {"shots": [{"id": "S01", "scene": "s1", "camera_setup": "e_a", "emotion": {"luozhen": "x"}, "blocking": {"luozhen": {"start": "wall"}}}], "groups": []}
    check("a shot on one of its sheet's setups is not", any("not a setup of scene" in p for p in runner.plan_problems(root, ok)), False)

    # costume across a join: the same person in a different costume in the next scene is a plan problem unless the change is said
    doc = yaml.safe_load(open(os.path.join(root, "scenes.yaml"), encoding="utf-8"))
    doc["scenes"][0]["costume"] = {"luozhen": "red coat"}
    doc["scenes"][1]["costume"] = {"luozhen": "blue dress"}
    write(os.path.join(root, "scenes.yaml"), doc)
    joined = []
    check("a costume change with no reason blocks nothing", [p for p in runner.plan_problems(root, ok, joined) if "wears" in p], [])
    check("a costume that changes between scenes with no reason is advice", any("luozhen wears 'blue dress' here and wore 'red coat' in scene s1" in p for p in joined), True)
    doc["scenes"][1]["costume_change"] = {"luozhen": "changed after the gallery"}
    write(os.path.join(root, "scenes.yaml"), doc)
    check("and one with its reason is not", any("wears 'blue dress'" in p for p in runner.plan_problems(root, ok)), False)
    import inspect
    src = inspect.getsource(runner.run_preproduction)
    check("the shot plan's first call is capped once the sheets exist, and only then",
          "plan_first_effort" in src and "capability == \"plan_shots\" and staged else None" in src and room.settings().get("plan_first_effort") == "medium", True)

    # a run in flight beats a set-aside one, even when the set-aside one was touched last (the card showed "rejected" and Assign)
    root4 = tempfile.mkdtemp(prefix="studio-staging4-")
    project(root4)
    live = tasks.prepare(root4, "staging", scope={"project": root4}, inputs={"project": root4}, runner="test")
    tasks.transition(root4, live["id"], "running")
    old = tasks.prepare(root4, "staging", scope={"project": root4}, inputs={"project": root4}, runner="test")
    tasks.transition(root4, old["id"], "running")
    tasks.transition(root4, old["id"], "needs_approval", detail="x")
    tasks.transition(root4, old["id"], "rejected", detail="set aside by Grace: run again")
    shown = runner.preproduction_state(root4)["stages"][3]["task"]
    check("the card shows the run in flight, not the set-aside one", (shown["id"], shown["status"]), (live["id"], "running"))

    # a scene whose director skipped the craft files: asked once more; the receipt asks for the craft files only, not the project's own
    root5 = tempfile.mkdtemp(prefix="studio-staging5-")
    project(root5)
    receipts = []

    def receipt(project_, task_id, evidence, **kw):
        receipts.append(kw)
        if len(receipts) == 1:
            raise tasks.CapabilityTaskError("agent skipped required knowledge: kb/craft/staging.md")

    def fake5(seat, kind, prompt, sysfile, cwd, holder=None, room=None, turn=None, response_schema=None, effort=None):
        return {"status": "ok", "artifact": copy.deepcopy(GOOD), "meta": {}}

    with patch.object(room, "call_seat", side_effect=fake5), patch.object(tasks, "execution_receipt", side_effect=receipt):
        task5 = runner.run_preproduction(root5, "staging")
    only = receipts[0]["only_sources"]
    injected5 = receipts[0]["injected_sources"]
    check("the receipt asks only for craft files, and the ones in the prompt count as read", (all("/kb/" in p_ or p_.endswith("staging_director.md") for p_ in only), any(p_.endswith("staging.md") for p_ in [*only, *injected5])), (True, True))
    check("a skipped read is asked again once, then the scene is staged", [e["status"] for e in art_of(root5, task5)["scenes"]][0], "staged")

    # a scene that could not be staged is a problem on the step, never "ready for review" with nothing open
    failed_art = SG.build_artifact({"s1": SCENES[0], "s2": SCENES[1]}, {"pieces": {"s1": copy.deepcopy(GOOD)}, "errors": {"s2": "agent skipped required knowledge: x"}})
    check("a scene with no sheet is an open problem on the step", ("scene s2 has no sheet" in " ".join(failed_art.get("studio_check") or []), [e["status"] for e in failed_art["scenes"]]), (True, ["staged", "failed"]))
    check("and its card says what is left", failed_art["scenes"][1]["left"][0].startswith("no sheet"), True)

    # seven setups is a must (it was advice and the director wrote 7 twice); two setups on one spot are drawn apart on the map; a redo clears the old error
    import staging_sheet
    many = copy.deepcopy(GOOD)
    for i in range(4):
        many["cameras"][f"x{i}"] = {"at": [4.5, -1.5], "facing": 120, "lens": 35, "height": 1.5, "kind": "master"}
    row = dict(SCENES[0], id="s1", **dict(many, cast={"luozhen": "luozhen", "yangye": "yangye", "cat": "cat"}))
    found = staging_sheet.problems({"s1": row})
    check("seven setups is a must", [(f[1], f[2]) for f in found if f[1] == "D8"], [("D8", "must")])
    check("and says the limit", "at most 5" in " ".join(f[3] for f in found if f[1] == "D8"), True)
    svg = SG.map_svg(many)
    centres = re.findall(r'<rect x="([-\d.]+)" y="([-\d.]+)" width="16"', svg)
    check("setups at one spot are drawn apart", len(set(centres)), len(centres))
    stale = SG.scene_entry("s1", SCENES[0], copy.deepcopy(GOOD))
    check("a staged scene carries no error for a redo to keep", stale["error"], None)

    # a camera has to point at somebody, and the direction is the one the plan check reads (0 faces +x, counterclockwise)
    compass = copy.deepcopy(GOOD)
    compass["cameras"]["e_a"]["facing"] = -60          # points away from the people
    scene_c = dict(SCENES[0], id="s1", **dict(compass, cast={"luozhen": "luozhen", "yangye": "yangye", "cat": "cat"}))
    aim = [f for f in staging_sheet.problems({"s1": scene_c}) if f[1] == "D9"]
    check("a setup that points at nobody is a must that says which way to turn", (len(aim), aim and "try about" in aim[0][3] and "counterclockwise" in aim[0][3]), (1, True))
    scene_ok = dict(SCENES[0], id="s1", **dict(GOOD, cast={"luozhen": "luozhen", "yangye": "yangye", "cat": "cat"}))
    check("a setup that points at the people is not", [f for f in staging_sheet.problems({"s1": scene_ok}) if f[1] == "D9"], [])
    schema = SG.sheet_schema(["luozhen", "yangye"], {})
    check("the schema has no camera facing for the director to type, and a person faces a name", ("facing" in schema["properties"]["cameras"]["additionalProperties"]["properties"], schema["properties"]["staging"]["properties"]["places"]["properties"]["luozhen"]["properties"]["facing"]["type"], "moves" in schema["properties"]["staging"]["properties"]), (False, "string", True))
    check("the director is told Studio aims the cameras, and to list moves", "do NOT write a camera's facing" in SG.INSTRUCTION and "staging.moves" in SG.INSTRUCTION, True)
    walk = {"w": {"id": "w", "cast": {"a": "A", "b": "B"}, "marks": {"far": [6.5, 1.6], "door": [0.5, 0.3], "wall": [1.6, 1.6]},
                  "cameras": {"ots": {"at": [1.6, 2], "lens": 50, "facing": -4.7, "kind": "over_shoulder", "subject": "b"}},
                  "staging": {"places": {"a": {"at": "wall"}, "b": {"at": "far"}}, "moves": [{"who": "b", "from": "far", "to": "door", "beat": "B01"}]}}}
    check("the hand-off says where a walking subject is held (Dec 11, S09)", "holds_subject_only_when_at:\n      - far\n" in SG.handoff_note(walk), True)
    check("the hand-off carries the moves", "moves" in SG.handoff_note({"s1": {"cameras": {}, "staging": {"moves": [{"who": "luozhen", "from": "a", "to": "b", "beat": "B01"}]}}}), True)

    # a sheet that stays broken after two rounds is kept, shown, and cannot be approved
    root2 = tempfile.mkdtemp(prefix="studio-staging2-")
    project(root2)
    task2, calls2 = run_task(root2, {"s1": NO_BYSTANDER, "s2": GOOD, "s3": GOOD}, {"s1": [NO_BYSTANDER, NO_BYSTANDER]})
    check("two repair rounds at most", len([c for c in calls2 if "(repair round" in c["prompt"]]), 2)
    art2 = yaml.safe_load(open(os.path.join(root2, task2["artifact_dir"], "artifact.yaml"), encoding="utf-8"))
    check("what is left is shown, grouped by cause", [g["cause"] for g in art2["studio_check_groups"]], ["Pattern and exchanges"])
    try:
        SG.approve_scene(root2, task2["id"], "s1", who="grace")
        check("a sheet with a must cannot be approved", "no error", "an error")
    except tasks.CapabilityTaskError:
        pass

    # an older project skips the step
    root3 = tempfile.mkdtemp(prefix="studio-staging3-")
    project(root3, shots=True)
    check("an older project counts as staged", SG.is_done(root3), True)
    st3 = runner.preproduction_state(root3)
    check("and is not sent back to it", st3["next"] if st3["stages"][3]["done"] else "staging", None)


    # Dec 10 real run: the instruction told the director NOT to write moves, so the real sheets had none while the tests passed
    check("the instruction asks for moves", "staging.moves" in SG.INSTRUCTION and "Do not write whole_space, crossing or coverage" in SG.INSTRUCTION, True)
    check("and no longer forbids them", "Do not\nwrite whole_space, moves" in SG.INSTRUCTION or "whole_space, moves" in SG.INSTRUCTION, False)
    check("and states the limit of 5 setups", "AT MOST 5" in SG.INSTRUCTION, True)
    sch = SG.sheet_schema(["luozhen", "yangye", "cat"], {"marks": GOOD["marks"]})
    check("moves are required in the schema", "moves" in sch["properties"]["staging"]["required"], True)
    check("and a move goes between marks", sch["properties"]["staging"]["properties"]["moves"]["items"]["properties"]["to"].get("enum"), list(GOOD["marks"]))
    three = copy.deepcopy(GOOD)
    three["staging"].pop("moves", None)
    row3 = {"floor_plan": {"rooms": [{"id": "a"}, {"id": "b"}, {"id": "c"}]}}
    found3 = SG.rows_for("s1", three, row3)
    check("a three-room scene with no moves is sent back by the step's own call", [(f[1], f[2]) for f in found3 if f[1] == "P7"], [("P7", "must")])
    check("a one-room scene is not", [f for f in SG.rows_for("s1", three, {"floor_plan": {"rooms": [{"id": "a"}]}}) if f[1] == "P7"], [])
    words = SG.plain_lines(GOOD)
    check("a person's facing is named, not given in degrees", [w for w in words if "degrees" in w and "starts at" in w], [])
    check("the camera lines say who is in frame", any("In frame:" in w for w in words), True)
    mv = copy.deepcopy(GOOD)
    mv["staging"]["moves"] = [{"who": "yangye", "from": "door", "to": "wall", "beat": "B1"}]
    check("a move is drawn on the map", "marker-end" in SG.map_svg(mv), True)

    st_rows = {"s1": dict(SCENES[0], id="s1", **dict(copy.deepcopy(GOOD), cast={"luozhen": "luozhen", "yangye": "yangye", "cat": "cat"}))}
    st_rows["s1"]["staging"]["moves"] = [{"who": "yangye", "from": "door", "to": "wall", "beat": "B1"}]
    note = SG.handoff_note(st_rows)
    check("the hand-off lists who is in frame on each setup", "people_in_frame" in note and "luozhen" in note, True)
    check("and where each person may be placed (their place and the end of a move)", "each_person_may_be_placed_at" in note and "- wall" in note, True)
    check("and tells the plan to list only people in frame", "ONLY the people in people_in_frame" in note, True)
    check("a shot's places are chosen from the staged marks", SG.mark_choices(st_rows), sorted(GOOD["marks"]))

    # Dec 10: Staging could not be started or redone while a shot plan waited for review
    import studio_routes
    import studio_preproduction_routes  # noqa: F401
    r2 = tempfile.mkdtemp(prefix="studio-staging-routes-")
    project(r2, shots=True)
    queued = []
    ctx = lambda body: {"project": r2, "body": body, "enqueue": lambda scope, name, fn: (queued.append(fn), {"id": "q"})[1]}
    plan = tasks.prepare(r2, "plan_shots", scope={"project": r2}, inputs={}, runner="studio_seat_task")
    tasks.transition(r2, plan["id"], "running")
    os.remove(os.path.join(r2, "shots.yaml")); os.remove(os.path.join(r2, "groups.yaml"))     # the plan is not made yet; its task is
    code, out = studio_routes.dispatch_post("/api/capability/run", ctx({"capability": "staging"}))
    check("Staging is refused while the shot plan is being made", (code, "later step" in out["msg"]), (400, True))
    tasks.transition(r2, plan["id"], "needs_approval")
    state2 = runner.preproduction_state(r2)
    check("a plan waiting for review is the active step, so the page used to hide Redo and Assign", state2["stages"][4]["task"]["status"], "needs_approval")
    code, out = studio_routes.dispatch_post("/api/capability/run", ctx({"capability": "staging"}))
    check("Staging can be run with a plan waiting", (code, out["ok"]), (200, True))
    with patch.object(runner, "run_preproduction", return_value={"status": "needs_approval"}):
        queued[-1]()
    check("and the waiting plan is set aside when it starts", tasks.load_task(r2, plan["id"])["status"], "rejected")
    check("a project that never began staging plans as before", SG.plan_blocked(r2), None)
    write(os.path.join(r2, "staging-approved.yaml"), {"approved": True})          # staging was begun on this project
    code, out = studio_routes.dispatch_post("/api/capability/run", ctx({"capability": "plan_shots"}))
    check("the shot plan will not run with no sheets", (code, "staging sheet" in out["msg"]), (400, True))
    try:
        runner.run_preproduction(r2, "plan_shots")
        check("and the runner refuses too", "ran", "refused")
    except tasks.CapabilityTaskError as exc:
        check("and the runner refuses too", "staging sheet" in str(exc), True)

    adv = SG.overlay(r2, {"artifact_dir": "tasks/none"}, {"scenes": [{"id": "s1", "name": "Gallery", "advice": ["a wide setup would help"], "left": []}]})
    check("advice counts as an open risk on the step", adv.get("open_risks"), ["Gallery: a wide setup would help"])
    check("no advice, no risks", "open_risks" in SG.overlay(r2, {"artifact_dir": "tasks/none"}, {"scenes": [{"id": "s1", "advice": [], "left": []}]}), False)

    with patch.object(room, "_usage_rows", return_value=[{"project": "p1", "total_cost_usd": "1.25"}, {"room": "p1", "total_cost_usd": 0.5},
                                                          {"project": "p2", "total_cost_usd": 9}, {"project": "p1", "total_cost_usd": 3, "purpose": "studio_test"}]):
        check("planning spend is summed per project from the usage log, tests left out", room.project_spend("p1"), 1.75)
    import prop_checks
    try:
        prop_checks.merge_proposals({"scenes": [{"id": "s1"}]}, [{"scene": "s1", "props": [{"id": "key", "description": ""}]}])
    except ValueError as exc:
        check("a prop problem names the prop and the reason", ("key" in str(exc), "no description" in str(exc), "s1" in str(exc)), (True, True, True))

    # Studio aims the cameras: whatever facing the director typed, a setup points at its subject and a master at the middle of the people
    crooked = copy.deepcopy(GOOD)
    for c in crooked["cameras"].values():
        c["facing"] = 0
    aimed = staging_sheet.aim_cameras(crooked)
    check("aim_cameras does not touch its input", crooked["cameras"]["e_b"]["facing"], 0)
    scene_a = SG.scene_for_check("s1", aimed)
    check("an aimed sheet has no camera that points at nobody or cuts a person off", [f[:3] for f in staging_sheet.problems({"s1": scene_a}) if f[1] in ("D9", "D10")], [])
    check("a camera on a person faces that person", abs(aimed["cameras"]["e_b"]["facing"] - 129.0) < 1, True)
    check("a master faces the middle of the people", 115 < aimed["cameras"]["e_a"]["facing"] < 125, True)
    check("a sheet that cannot be aimed is returned as it is", staging_sheet.aim_cameras({"cameras": "x"}), {"cameras": "x"})
    if FAILS:
        print("\n".join("FAIL " + f for f in FAILS))
        sys.exit(1)
    print("staging step: all checks pass")


def art_of(root, task):
    return yaml.safe_load(open(os.path.join(root, task["artifact_dir"], "artifact.yaml"), encoding="utf-8"))


def _refused(root, task_id):
    try:
        runner.approve(root, task_id)
    except tasks.CapabilityTaskError:
        return True
    return False


if __name__ == "__main__":
    main()
