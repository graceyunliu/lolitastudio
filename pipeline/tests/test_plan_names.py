#!/usr/bin/env python3
"""Shot plan step fixes from the Dec 10 plan test (luozhen-yangye-3): names are fixed choices built per project, wrong
names are reported with the names that exist, repairs are patches, every problem is grouped by cause, and the take
length follows the Dreamina model actually selected."""
import os
import sys
import tempfile

import yaml

BIN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin")
sys.path.insert(0, BIN)

import capability_runner as runner
import capability_tasks as tasks
import plan_names as pn
import videogen

APT = "第2场 · 公寓"
GAL = "第1场 · 展厅"
ROWS = [{"id": GAL, "floor_plan": {"rooms": [{"id": "展厅", "look": "white"}], "doors": []}},
        {"id": APT, "floor_plan": {"rooms": [{"id": "玄关", "look": "a"}, {"id": "客厅", "look": "b"}, {"id": "走廊", "look": "c"}],
                                    "doors": [{"a": "玄关", "b": "客厅"}, {"a": "玄关", "b": "走廊"}]}}]


def shot(i, scene, room, t, **kw):
    return dict({"id": i, "scene": scene, "room": room, "time": t}, **kw)


def main():
    checks = 0
    n = pn.names(ROWS, shots_doc={"shots": [{"id": "S01"}, {"id": "S02"}]})
    assert n["scenes"] == [GAL, APT] and n["rooms"][APT] == ["玄关", "客厅", "走廊"], n
    checks += 1

    # 1. the schema makes scene and room fixed choices from this project's own files
    base = runner.PREPRODUCTION["plan_shots"]["schema"]
    sch = pn.schema(base, n, known_shots=True, known_props=False)
    sp = sch["properties"]["shots"]["items"]["properties"]
    assert sp["scene"]["enum"] == [GAL, APT, None] and "客厅" in sp["room"]["enum"], sp
    assert sch["properties"]["blocking_maps"]["items"]["properties"]["id"]["enum"] == [GAL, APT]
    change = sch["properties"]["recurring_props"]["items"]["properties"]["props"]["items"]["properties"]["state_changes"]["items"]
    assert change["properties"]["shot"] == {"type": "string"}, change      # a state change may sit on a new bridging shot
    assert base["properties"]["shots"] == {"type": "array", "items": {"type": "object"}}, "the shared schema was changed"
    assert pn.schema(base, pn.names([]))["properties"]["shots"] == base["properties"]["shots"]   # no scenes yet: nothing fixed
    checks += 1

    # 2. a room written as the scene is reported once per value, with the scenes that exist and where the room belongs
    art = {"shots": [shot("S01", "玄关", "玄关", [0, 3]), shot("S02", "玄关", "玄关", [3, 6]), shot("S03", APT, "厨房", [6, 9])],
           "blocking_maps": [{"id": "玄关"}],
           "recurring_props": [{"scene": APT, "props": [{"id": "boxes", "state_changes": [{"shot": "S02", "new_state": "lifted"}]}]}]}
    probs = pn.name_problems(art, n)
    assert probs[0].startswith("S01, S02: scene '玄关' is not a scene of this project. Scenes: ") and GAL in probs[0], probs
    assert f"'玄关' is a room of scene '{APT}': set scene to '{APT}' and room to '玄关'" in probs[0], probs[0]
    assert any("S03: room '厨房' is not in scene" in p and "Its rooms: 玄关, 客厅, 走廊" in p for p in probs), probs
    assert any(p.startswith("blocking map '玄关'") and "one blocking map per scene" in p for p in probs), probs
    assert any("Recurring prop boxes: state change at S02, but S02 is in scene '玄关'" in p and "Shots in scene" in p for p in probs), probs
    ok = {"shots": [shot("S01", APT, "玄关", [0, 3], prop_states={"钥匙": "on the table"}, offscreen_props=["DOOR"])],
          "recurring_props": [{"scene": APT, "props": [{"id": "key_ring", "aliases": ["钥匙"]}, {"id": "door"}]}]}
    assert pn.name_problems(ok, n) == [], pn.name_problems(ok, n)          # an alias or another case names the prop too
    bad_prop = {"shots": [shot("S01", APT, "玄关", [0, 3], offscreen_props=["花瓶"])], "recurring_props": ok["recurring_props"]}
    assert pn.name_problems(bad_prop, n) == [f"S01: prop '花瓶' is not a recurring prop of scene '{APT}'. Its props: door, key_ring."], pn.name_problems(bad_prop, n)
    checks += 1

    # 3. every problem lands in exactly one cause group, names first
    mixed = probs + ["group G3: 20 s is longer than the video model allows (Seedance 2.0: 15 s); split it",
                     "S11: 罗真 is out of frame left at the start", "S22: changes scene from A to B without a title card or connection scene_change",
                     "Script supervisor, S05: x Fix: y", "something new"]
    groups = pn.group_problems(mixed)
    assert sum(len(g["problems"]) for g in groups) == len(mixed), groups
    assert [g["cause"] for g in groups] == ["names", "length", "cuts", "camera", "supervisor", "other"], [g["cause"] for g in groups]
    checks += 1

    # 4. a repair sends only the rows the problems name, and the patch is merged by id
    plan = {"shots": [shot("S01", APT, "玄关", [0, 3]), shot("S02", APT, "玄关", [3, 6]), shot("S03", APT, "客厅", [6, 9])],
            "groups": [{"id": "G1", "shots": ["S01", "S02", "S03"], "anchor": "S01"}],
            "blocking_maps": [{"id": APT, "marks": {"a": [0, 0]}}, {"id": GAL, "marks": {}}],
            "recurring_props": [{"scene": APT, "props": [{"id": "door", "state_changes": []}, {"id": "keys", "state_changes": []}]}]}
    want = pn.targets(["S02: 罗真 is out of frame left at the start"], plan)
    assert want == {"shots": ["S02"], "groups": [], "maps": [APT], "props": []}, want
    prompt = pn.patch_prompt(["S02: 罗真 is out of frame left at the start"], plan, n, [], want,
                             lambda x: yaml.safe_dump(x, allow_unicode=True, sort_keys=False))
    assert "Return a patch" in prompt and "Reopen" not in prompt and "id: S03" not in prompt and "- S03: time" in prompt, prompt
    merged = pn.apply_patch(plan, {"shots": [shot("S02", APT, "玄关", [3, 5]), shot("S02b", APT, "玄关", [5, 6])],
                                   "remove_shots": ["S03"],
                                   "recurring_props": [{"scene": APT, "props": [{"id": "door", "state_changes": [{"shot": "S02", "new_state": "open"}]}]}]})
    assert [s["id"] for s in merged["shots"]] == ["S01", "S02", "S02b"] and merged["shots"][1]["time"] == [3, 5], merged["shots"]
    assert merged["groups"][0]["shots"] == ["S01", "S02"], merged["groups"]
    props = merged["recurring_props"][0]["props"]
    assert [p["id"] for p in props] == ["door", "keys"] and props[0]["state_changes"], props
    assert plan["shots"][1]["time"] == [3, 6], "apply_patch changed its input"
    # the review's case: a plan with one blocking map per room is fixed by one map per scene; the room maps go
    rooms_plan = {"shots": [shot("S01", "玄关", "玄关", [0, 3]), shot("S02", "客厅", "客厅", [3, 6])], "groups": [],
                  "blocking_maps": [{"id": "玄关"}, {"id": "客厅"}], "recurring_props": [{"scene": "玄关", "props": [{"id": "door"}]}]}
    fixed = pn.apply_patch(rooms_plan, {"shots": [shot("S01", APT, "玄关", [0, 3]), shot("S02", APT, "客厅", [3, 6])],
                                        "blocking_maps": [{"id": APT, "marks": {}}],
                                        "recurring_props": [{"scene": APT, "props": [{"id": "door"}]}]}, scenes=n["scenes"])
    assert [m["id"] for m in fixed["blocking_maps"]] == [APT] and [e["scene"] for e in fixed["recurring_props"]] == [APT], fixed
    assert pn.name_problems(fixed, n) == [], pn.name_problems(fixed, n)
    kept = pn.apply_patch(rooms_plan, {"shots": [shot("S01", APT, "玄关", [0, 4])]}, scenes=n["scenes"])
    assert [m["id"] for m in kept["blocking_maps"]] == ["玄关", "客厅"], "a patch without maps must not drop maps"
    assert pn.targets(["scene 1: no floor plan", "S10: x"], {"shots": [{"id": "S10"}], "blocking_maps": [{"id": 1}, {"id": 2}]})["maps"] == ["1"]
    checks += 1

    # 5. the longest take follows the Dreamina model actually selected
    assert videogen.duration_range("seedance_dreamina", {}) == (4, 15)
    assert videogen.duration_range("seedance_dreamina", {"DREAMINA_MODEL": "Seedance 2.5"}) == (4, 30)
    assert videogen.duration_range("seedance_dreamina", {"DREAMINA_MODEL": "seedance2.0 fast"})[1] == 15
    assert videogen.duration_range("wan3") == videogen.DURATION["wan3"]
    checks += 1

    # 6. plan_problems: names come first and the checks that would only repeat them wait; the take length names the model
    root = tempfile.mkdtemp(prefix="studio-plannames-")
    with open(os.path.join(root, "project.yaml"), "w", encoding="utf-8") as fh:
        yaml.safe_dump({"project": {"title": "x", "video_model": "seedance_dreamina", "modules": ["dialogue"]}}, fh, allow_unicode=True)
    with open(os.path.join(root, "scenes.yaml"), "w", encoding="utf-8") as fh:
        yaml.safe_dump({"scenes": ROWS}, fh, allow_unicode=True)
    os.environ.pop("DREAMINA_MODEL", None)
    bad = {"shots": [shot("S01", "玄关", "玄关", [0, 10], emotion={}), shot("S02", "玄关", "玄关", [10, 20], emotion={})],
           "groups": [{"id": "G1", "shots": ["S01", "S02"], "anchor": "S01"}], "blocking_maps": [], "recurring_props": []}
    adv = []
    out = runner.plan_problems(root, bad, adv)
    assert any("S01, S02: scene '玄关' is not a scene" in p for p in out), out
    assert any("group G1: 20 s is longer than the video model allows (Seedance 2.0: 15 s)" in p for p in adv) and not any("group G1: 20 s" in p for p in out), (out, adv)   # advice, not a block
    assert not any("out of frame" in p or "Recurring prop" in p for p in out), out   # the checks that would repeat it wait
    assert not any("no floor plan" in p for p in out), out
    checks += 1

    # 7. progress is written on a running task and never stops a task that is missing
    for sub in ("source", "structure", "bibles"):
        os.makedirs(os.path.join(root, sub), exist_ok=True)
        open(os.path.join(root, sub, "x.yaml"), "w").write("x: 1\n")
    open(os.path.join(root, "shots.yaml"), "w").write("shots: []\n")
    task = tasks.prepare(root, "plan_shots", scope={"project": root}, runner="test")
    tasks.transition(root, task["id"], "running")
    tasks.set_progress(root, task["id"], "Cinematographer · repair round 1 of 2 · 3 problems")
    assert tasks.load_task(root, task["id"])["progress"]["text"].startswith("Cinematographer · repair round 1"), tasks.load_task(root, task["id"])
    assert tasks.set_progress(root, "task_missing", "x") is None
    checks += 1
    # 8. "Run the shot plan again" sets the staged plan aside and starts the step; nothing else can be replaced that way
    import studio_preproduction_routes as routes
    tasks.save_artifact(root, task["id"], {"shots": []})
    tasks.transition(root, task["id"], "needs_approval")
    with open(os.path.join(root, "project.yaml"), "w", encoding="utf-8") as fh:
        yaml.safe_dump({"project": {"title": "x", "setting": "modern"}}, fh)
    queued = []
    ctx = {"project": root, "body": {"capability": "plan_shots", "replace_task": task["id"]},
           "enqueue": lambda kind, label, work: queued.append(work) or {"id": "q1"}}
    code, body = routes.run_preproduction(ctx)
    assert code == 200 and len(queued) == 1, (code, body, queued)
    assert tasks.load_task(root, task["id"])["status"] == "needs_approval"   # set aside only when the new run starts
    from unittest.mock import patch as mpatch
    with mpatch.object(runner, "run_preproduction", return_value={"status": "needs_approval"}) as ran:
        assert queued[0]()[0] is True and ran.called
    assert tasks.load_task(root, task["id"])["status"] == "rejected"
    code, body = routes.run_preproduction(dict(ctx, body={"capability": "plan_shots", "replace_task": task["id"]}))
    assert code == 400 and len(queued) == 1, (code, body)
    code, body = routes.run_preproduction(dict(ctx, body={"capability": "plan_shots", "replace_task": "task_nope"}))
    assert code == 400, (code, body)
    checks += 1
    # Dec 10, luozhen-yangye-3: a repair row that carries only some fields changes only those fields
    full = {"shots": [shot("S01", APT, "玄关", [0, 3], beat="enter", camera_setup="e_a", blocking={"m": {"at": "door"}}),
                      shot("S02", APT, "客厅", [3, 6], beat="sit")],
            "groups": [{"id": "G1", "shots": ["S01", "S02"], "label": "arrival"}],
            "blocking_maps": [{"id": APT, "marks": ["door"], "note": "keep"}],
            "recurring_props": [{"scene": APT, "props": [{"id": "cup", "name": "cup", "state_changes": [{"shot": "S01"}]}]}]}
    part = pn.apply_patch(full, {"shots": [{"id": "S01", "time": [0, 4]}], "groups": [{"id": "G1", "label": "new"}],
                                 "blocking_maps": [{"id": APT, "note": "changed"}],
                                 "recurring_props": [{"scene": APT, "props": [{"id": "cup", "name": "mug"}]}]})
    assert part["shots"][0] == dict(full["shots"][0], time=[0, 4]), part["shots"][0]
    assert part["groups"][0] == {"id": "G1", "shots": ["S01", "S02"], "label": "new"}, part["groups"]
    assert part["blocking_maps"][0] == {"id": APT, "marks": ["door"], "note": "changed"}, part["blocking_maps"]
    cup = part["recurring_props"][0]["props"][0]
    assert cup["name"] == "mug" and cup["state_changes"] == [{"shot": "S01"}], cup
    assert full["shots"][0]["time"] == [0, 3], "apply_patch changed its input"
    checks += 1
    # Dec 11: advice is grouped by kind, the likeliest to hurt a still first, every line in exactly one group
    lines = ["Recurring prop boxes: x", "S05: 杨也 is behind the camera", "S07: first appearance of 杨也 is 9 m away", "S09: 杨也 jumps 4.0 m from where S08 left him",
             "S12: camera crosses the line a-b from x to y; set cross_line: true if intended", "S02: composition says left but the camera puts her right", "something else"]
    groups = pn.group_advice(lines)
    assert [g["kind"] for g in groups] == ["subject", "far", "jump", "line", "framing", "props", "other"], [g["kind"] for g in groups]
    assert sum(g["count"] for g in groups) == len(lines) and groups[0]["items"] == ["S05: 杨也 is behind the camera"]
    checks += 1
    print(f"plan names: {checks} checks passed")


if __name__ == "__main__":
    main()
