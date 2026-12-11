#!/usr/bin/env python3
"""Dec 11 (Grace): fix ONE scene without redoing Staging and the whole shot plan. An approved Staging step reopens for one scene
(the others keep their approval), and only that scene's shots are planned again. Seats are faked; nothing is called.

    python3 tests/test_scene_fix.py            (from the pipeline folder)
"""
import copy
import os
import sys
import tempfile
from unittest.mock import patch

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "bin"))
sys.path.insert(0, HERE)

import capability_runner as runner  # noqa: E402
import capability_tasks as tasks  # noqa: E402
import room  # noqa: E402
import staging_step as SG  # noqa: E402
import test_staging_step as T  # noqa: E402

FAILS = []


def check(name, got, want):
    if got != want:
        FAILS.append(f"{name}: got {got!r}, want {want!r}")


def shot(i, scene, setup, t):
    return {"id": i, "scene": scene, "room": {"s1": "hall", "s3": "roof"}.get(scene, "flat"), "camera_setup": setup, "time": [t, t + 4], "beat": "B01", "tier": "B",
            "framing": "wide", "composition": "centre", "camera": "static", "subject_action": "waits", "emotion": {"luozhen": "calm"},
            "set": "room", "transition_out": "hard_cut", "blocking": {"luozhen": {"start": "wall"}}}


def real_receipt():
    """Dec 11: the receipt itself is NOT faked here. Every craft file is in the prompt, so a seat that made no Read call is fine;
    a craft file too big to print (still to be opened) must still be opened. (The faked seats of the other tests patch the receipt out,
    which is how "completed no successful Read" got past them.)"""
    root = tempfile.mkdtemp(prefix="studio-receipt-")
    T.project(root)
    calls = []

    def seat(s, kind, prompt, sysfile, cwd, holder=None, room=None, turn=None, response_schema=None, effort=None):
        calls.append(prompt)
        return {"status": "ok", "artifact": copy.deepcopy(T.GOOD), "meta": {"tool_evidence": []}}

    with patch.object(room, "call_seat", side_effect=seat):
        task = runner.run_preproduction(root, "staging")
    check("a full staging run with no Read call, every craft file printed", (task["status"], [e["status"] for e in T.art_of(root, task)["scenes"]]), ("needs_approval", ["staged"] * 3))
    with patch.object(room, "call_seat", side_effect=seat):
        new = SG.change_scene(root, task["id"], "s2", "move the camera")
    check("a scene change with no Read call", new["status"], "staged")
    check("the receipt says why", yaml.safe_load(open(os.path.join(root, task["artifact_dir"], sorted(f for f in os.listdir(os.path.join(root, task["artifact_dir"])) if f.startswith("execution-2-change"))[0]), encoding="utf-8"))["ok"], True)
    # a craft file over the print limit is still to be opened, and a seat that does not open it is refused
    big = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "kb", "craft", "staging.md")
    with patch("os.path.getsize", side_effect=lambda p, _g=os.path.getsize: 50000 if p == big else _g(p)):
        task2 = runner.run_preproduction(root, "staging")
    check("a file too big to print that nobody opened is refused", (task2["status"], "no scene could be staged" in (task2.get("detail") or "")), ("failed", True))


def main():
    real_receipt()
    root = tempfile.mkdtemp(prefix="studio-scenefix-")
    T.project(root)
    task, _ = T.run_task(root, {"s1": T.GOOD, "s2": T.GOOD, "s3": T.GOOD}, {})
    for sid in ("s1", "s2", "s3"):
        SG.approve_scene(root, task["id"], sid, who="grace")
    runner.approve(root, task["id"])
    check("staging is approved", tasks.load_task(root, task["id"])["status"], "completed")
    T.write(os.path.join(root, "shots.yaml"), {"shots": [shot("S01", "s1", "e_a", 0), shot("S02", "s2", "e_a", 4), shot("S03", "s3", "e_a", 8), shot("S04", "s3", "e_a", 12)]})
    T.write(os.path.join(root, "groups.yaml"), {"groups": [{"id": "G1", "title": "one", "shots": ["S01", "S02"], "anchor": "S01"},
                                                         {"id": "G2", "title": "two", "shots": ["S03", "S04"], "anchor": "S03"}]})

    # 1. Change one scene of the approved step
    seen = []
    moved = copy.deepcopy(T.GOOD)
    moved["cameras"]["e_a"]["at"] = [4.0, -1.0]

    def staging_seat(seat, kind, prompt, sysfile, cwd, holder=None, room=None, turn=None, response_schema=None, effort=None):
        seen.append(prompt)
        return {"status": "ok", "artifact": copy.deepcopy(moved), "meta": {}}

    with patch.object(room, "call_seat", side_effect=staging_seat), patch.object(tasks, "execution_receipt"):
        SG.reopen_scene(root, "s3", "put the master camera nearer the wall")
    check("one call, for one scene, with her words", (len(seen), "nearer the wall" in seen[0]), (1, True))
    new = next(t for t in tasks.list_tasks(root) if t["capability"] == "staging" and t["status"] == "needs_approval")
    check("a new staging step waits for Grace", new["id"] != task["id"], True)
    art = SG.overlay(root, new, T.art_of(root, new))
    by = {e["id"]: e for e in art["scenes"]}
    check("the other scenes keep their approval", [(by[s]["status"], by[s]["approved_by"], bool(by[s]["approved_at"])) for s in ("s1", "s2")], [("approved", "grace", True)] * 2)
    check("the changed scene waits", (by["s3"]["status"], by["s3"]["asked"]), ("staged", "put the master camera nearer the wall"))
    doc = yaml.safe_load(open(os.path.join(root, "scenes.yaml"), encoding="utf-8"))
    check("nothing is written until she approves", next(r for r in doc["scenes"] if r["id"] == "s3")["cameras"]["e_a"]["at"], [4.5, -1.5])
    check("the shot plan cannot run over a waiting change", _refused(lambda: runner.replan_scene(root, "s3"), "waiting for your approval"), True)
    check("the step cannot be approved while its scene waits", _refused(lambda: runner.approve(root, new["id"]), "approve every scene"), True)
    SG.approve_scene(root, new["id"], "s3", who="grace")
    runner.approve(root, new["id"])
    doc = yaml.safe_load(open(os.path.join(root, "scenes.yaml"), encoding="utf-8"))
    check("approved: the new sheet is in scenes.yaml", next(r for r in doc["scenes"] if r["id"] == "s3")["cameras"]["e_a"]["at"], [4.0, -1.0])
    check("the others are as they were", next(r for r in doc["scenes"] if r["id"] == "s1")["cameras"]["e_a"]["at"], [4.5, -1.5])

    # 2. Re-plan only that scene's shots
    prompts = []

    def plan_seat(seat, kind, prompt, sysfile, cwd, holder=None, room=None, turn=None, response_schema=None, effort=None):
        prompts.append(prompt)
        hit = dict(shot("S03", "s3", "e_a", 8), framing="medium")
        meddle = dict(shot("S01", "s1", "e_a", 0), framing="close")              # the seat changes a shot of another scene: undone
        return {"status": "ok", "artifact": {"shots": [hit, meddle], "notes": "aimed again"}, "meta": {}}

    with patch.object(room, "call_seat", side_effect=plan_seat), patch.object(tasks, "execution_receipt"):
        plan = runner.replan_scene(root, "s3", "")
    check("one call", len(prompts), 1)
    sent = prompts[0].split("The rows these problems are about:")[1]
    check("only the shots of that scene went out", ("S03" in sent and "S04" in sent and "S01" not in sent and "S02" not in sent), True)
    check("with the new sheet", "e_a" in prompts[0] and "holds_subject_only_when_at" in prompts[0] or "cameras" in prompts[0], True)
    check("the plan waits for Grace again", plan["status"], "needs_approval")
    out = T.art_of(root, plan)
    shots = {s["id"]: s for s in out["shots"]}
    check("the scene's shot was changed", shots["S03"]["framing"], "medium")
    check("its other shot is as it was", shots["S04"]["framing"], "wide")
    check("other scenes are untouched, even when the seat touched them", (shots["S01"]["framing"], shots["S02"]["framing"]), ("wide", "wide"))
    check("groups are as they were", [g["shots"] for g in out["groups"]], [["S01", "S02"], ["S03", "S04"]])
    check("the scene is recorded", out["replanned_scenes"], ["s3"])
    # a waiting plan is changed in place
    with patch.object(room, "call_seat", side_effect=plan_seat), patch.object(tasks, "execution_receipt"):
        again = runner.replan_scene(root, "s3", "closer")
    check("a waiting plan is changed in place", again["id"], plan["id"])
    # Dec 11 (luozhen-yangye-3): a scene id such as "第2场+第3场 · 公寓（玄关/客厅）" went into file names and "/" broke the write
    odd = "第2场+第3场 · 公寓（玄关/客厅/走廊）"
    doc = yaml.safe_load(open(os.path.join(root, "scenes.yaml"), encoding="utf-8"))
    for r in doc["scenes"]:
        if r["id"] == "s2":
            r["id"] = odd
    T.write(os.path.join(root, "scenes.yaml"), doc)
    sh = yaml.safe_load(open(os.path.join(root, "shots.yaml"), encoding="utf-8"))
    for x in sh["shots"]:
        if x["scene"] == "s2":
            x["scene"] = odd
    T.write(os.path.join(root, "shots.yaml"), sh)
    ap = os.path.join(root, plan["artifact_dir"], "artifact.yaml")
    waiting = yaml.safe_load(open(ap, encoding="utf-8"))
    for x in waiting["shots"]:
        if x["scene"] == "s2":
            x["scene"] = odd
    T.write(ap, waiting)
    def odd_seat(seat, kind, prompt, sysfile, cwd, holder=None, room=None, turn=None, response_schema=None, effort=None):
        names.append((os.path.basename(sysfile), str(turn)))
        return {"status": "ok", "artifact": {"shots": [dict(shot("S02", odd, "e_a", 4), framing="medium")], "notes": "x"}, "meta": {}}
    names = []
    with patch.object(runner, "plan_problems", return_value=[]), patch.object(room, "call_seat", side_effect=odd_seat), patch.object(tasks, "execution_receipt"):
        try:
            done = runner.replan_scene(root, odd, "")
            check("a scene id with '/' and spaces is re-planned", done["status"], "needs_approval")
        except Exception as exc:
            check("a scene id with '/' and spaces is re-planned", repr(exc), "no error")
    check("no file name or turn holds the scene id", [n for n in names if "/" in n[1] or "第" in n[0] or "第" in n[1]], [])
    check("a scene with no sheet is refused", _refused(lambda: runner.replan_scene(root, "zz"), "no approved staging sheet"), True)
    if FAILS:
        print("\n".join("FAIL " + f for f in FAILS))
        sys.exit(1)
    print("scene fix: all checks pass")


def _refused(fn, words):
    try:
        fn()
    except tasks.CapabilityTaskError as exc:
        return words in str(exc)
    return False


if __name__ == "__main__":
    main()
