"""The plan task runs the whole geography flow (Dec 7, 23:52): the Production designer draws floor plans first, the
Cinematographer plans on them, Studio's lints send a jump back, and the Script supervisor reviews what passes. Seats are faked;
the order, the repair rounds and the blockers that stay are what is proved."""
import os
import sys
import tempfile
from unittest.mock import patch

import yaml

BIN = os.path.join(os.path.dirname(os.path.dirname(__file__)), "bin")
sys.path.insert(0, BIN)

import capability_runner as runner
import capability_tasks as tasks
import room


def write(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(value) if isinstance(value, str) else yaml.safe_dump(value, fh, allow_unicode=True, sort_keys=False)


PLANS = [{"id": 1, "rooms": [{"id": "gallery", "name": "gallery", "look": "white walls, glass wall"},
                             {"id": "hall", "name": "hall", "look": "arched hall, skylight"}],
          "doors": [{"a": "gallery", "b": "hall", "via": "archway"}]}]
BASE = {"time": [0, 4], "beat": "B1", "tier": "B", "composition": "centre", "subject_action": "x", "set": "gallery",
        "scene": 1, "camera_setup": "wide", "transition_out": "hard_cut", "emotion": {}}


def s(i, room_id, conn=None, **kw):
    out = dict(BASE, id=i, room=room_id, framing="WS", camera="static", camera_move="static", **kw)
    if conn:
        out["connection"] = conn
    return out


JUMP = [s("S01", "gallery"), s("S02", "hall", "same_room")]                       # first draft: a hard cut across rooms
FIXED = [s("S01", "gallery"), s("S02", "hall", "follow", motion_prompt="镜头跟随她穿过拱门走进大厅")]
GROUPS = [{"id": "G1", "title": "x", "shots": ["S01", "S02"], "anchor": "S01"}]


def main():
    root = tempfile.mkdtemp(prefix="studio-geoflow-")
    write(os.path.join(root, "project.yaml"), {"project": {"title": "Fixture", "aspect_ratio": "16:9", "modules": ["dialogue"]}})
    write(os.path.join(root, "scenes.yaml"), {"scenes": [{"id": 1, "name": "gallery", "geometry": ["entrance"],
          "cameras": {"wide": {"at": [0, 0], "facing": 0, "height": 1.6, "lens": 35}}}]})
    write(os.path.join(root, "shots.yaml"), {"shots": []})
    for sub in ("source", "structure", "bibles"):
        write(os.path.join(root, sub, "x.yaml"), {"x": 1})
    calls = []
    patches = []
    cin = {"n": 0}
    review = {"blockers": True}

    def fake(seat, kind, prompt, sysfile, cwd, holder=None, room=None, turn=None, response_schema=None, effort=None):
        calls.append((seat["id"], str(turn)))
        if seat["id"] == "production_designer":
            return {"status": "ok", "artifact": {"floor_plans": PLANS}, "meta": {}}
        if seat["id"] == "cinematographer":
            cin["n"] += 1
            if cin["n"] == 1:
                assert "Floor plans from the Production designer" in prompt and "gallery" in prompt, "plan prompt lacks the floor plans"
                shot_schema = response_schema["properties"]["shots"]["items"]["properties"]
                assert shot_schema["scene"]["enum"] == [1, None] and shot_schema["room"]["enum"] == ["gallery", "hall", None], shot_schema
                shots = JUMP
            else:
                shots = FIXED
                # Dec 10: a repair is a patch: no reading list, the valid names, only the rows the problems are about
                assert "Reopen every source" not in prompt and "Return a patch" in prompt, prompt[:300]
                assert "scene 1: rooms gallery, hall" in prompt.replace("'", ""), prompt
                patches.append(response_schema)
                if "Script supervisor, S02" in prompt:
                    review["blockers"] = False
                return {"status": "ok", "artifact": {"shots": [shots[1]]}, "meta": {}}
            return {"status": "ok", "artifact": {"shots": shots, "groups": GROUPS, "blocking_maps": []}, "meta": {}}
        if seat["id"] == "script_supervisor":
            if review["blockers"]:
                return {"status": "ok", "artifact": {"verdict": "revise", "findings": [
                    {"shot": "S02", "problem": "we do not see her cross", "fix": "show the archway", "blocker": True}]}, "meta": {}}
            return {"status": "ok", "artifact": {"verdict": "pass", "findings": []}, "meta": {}}
        raise AssertionError(seat["id"])

    # Fake seats do not read files. Receipt enforcement is covered by its own tests.
    with patch.object(room, "call_seat", side_effect=fake), patch.object(runner, "_verify_execution", return_value=None), \
         patch.object(tasks, "execution_receipt"):
        task = runner.run_preproduction(root, "plan_shots")
    order = [c[0] for c in calls]
    assert order[0] == "production_designer", order                         # the set before the shots
    assert task.get("status") == "needs_approval", (order, task.get("detail"))
    art = runner._artifact(root, tasks.load_task(root, task["id"]))
    assert "script_supervisor" in order and order.index("cinematographer") < order.index("script_supervisor"), (order, art.get("studio_check"))
    assert order.count("cinematographer") >= 2, order                       # the jump was sent back by Studio's lints
    assert art["floor_plans"] == PLANS, art.get("floor_plans")
    assert [x.get("connection") for x in art["shots"]][1] == "follow", art["shots"]
    assert not art.get("studio_check"), art.get("studio_check")             # the supervisor's blocker was fixed in its round
    assert art["supervisor_review"]["verdict"] == "pass", art["supervisor_review"]
    assert len(art["shots"]) == 2 and art["shots"][0] == JUMP[0], art["shots"]          # the patch replaced S02 only
    assert patches and not patches[0].get("required"), patches                         # a patch need not carry the whole plan

    # a plan whose problems remain cannot be approved
    task2 = tasks.prepare(root, "plan_shots", scope={"project": root}, runner="test")
    tasks.transition(root, task2["id"], "running")
    tasks.save_artifact(root, task2["id"], {"shots": JUMP, "groups": GROUPS, "blocking_maps": [], "floor_plans": PLANS})
    tasks.transition(root, task2["id"], "needs_approval")
    try:
        runner.approve(root, task2["id"], pipe=root)
        raise AssertionError("approved a plan with a jump cut")
    except tasks.CapabilityTaskError as exc:
        assert "reads as a jump" in str(exc), exc

    # the sound plan is approved and the floor plan is written onto the scene
    task3 = tasks.prepare(root, "plan_shots", scope={"project": root}, runner="test")
    tasks.transition(root, task3["id"], "running")
    tasks.save_artifact(root, task3["id"], {"shots": FIXED, "groups": GROUPS, "blocking_maps": [], "floor_plans": PLANS})
    tasks.transition(root, task3["id"], "needs_approval")
    runner.approve(root, task3["id"], pipe=root)
    sc = yaml.safe_load(open(os.path.join(root, "scenes.yaml"), encoding="utf-8"))["scenes"][0]
    assert sc["name"] == "gallery" and [r["id"] for r in sc["floor_plan"]["rooms"]] == ["gallery", "hall"], sc
    print("geography flow: ok")


if __name__ == "__main__":
    main()
