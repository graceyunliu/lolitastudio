#!/usr/bin/env python3
"""The shot plan step hands over a plan that passes Studio's own plan gate (Dec 7, 罗真与杨也: an approved plan still
stopped at NEXT because the step never asked for emotion or blocking, and empty shots were asked for an emotion)."""
import os
import sys
import tempfile

import yaml

BIN = os.path.join(os.path.dirname(os.path.dirname(__file__)), "bin")
sys.path.insert(0, BIN)

import capability_runner as runner
import capability_tasks as tasks
import lgc


def write(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        yaml.safe_dump(value, fh, allow_unicode=True, sort_keys=False)


BASE = {"time": [0, 4], "beat": "B1", "tier": "B", "framing": "MS", "composition": "she on the left third",
        "camera": "static", "subject_action": "she looks up", "set": "hall", "transition_out": "hard_cut",
        "room": "hall", "camera_move": "static"}
FP = [{"id": 1, "rooms": [{"id": "hall", "name": "hall", "look": "a stone hall with one arched door"}], "doors": []}]   # Dec 7: dialogue projects need a floor plan
EMPTY = dict(BASE, id="S01", emotion={}, subject_action="empty hall", scene=1)
PEOPLE = dict(BASE, id="S02", emotion={"luo": "held back"}, scene=1, connection="same_room")
MAP = {"id": 1, "cast": {"luo": "Luo Zhen", "yang": "Yang Ye"}, "line": ["luo_mark", "yang_mark"],
       "marks": {"luo_mark": [-1, 4], "yang_mark": [1, 4]},
       "cameras": {"two": {"at": [0, 0], "facing": 90, "lens": 35, "height": 1.6}}}


def main():
    root = tempfile.mkdtemp(prefix="studio-plancheck-")
    write(os.path.join(root, "project.yaml"), {"project": {"title": "Fixture", "aspect_ratio": "16:9", "modules": ["dialogue"]}})
    write(os.path.join(root, "scenes.yaml"), {"scenes": [{"scene": 1, "name": "hall", "geometry": ["entrance"]}]})
    write(os.path.join(root, "shots.yaml"), {"shots": [{"id": "OLD"}]})
    for sub in ("source", "structure", "bibles"):
        write(os.path.join(root, sub, "x.yaml"), {"x": 1})

    # an empty shot with emotion: {} is complete; a missing emotion key is not
    assert lgc._missing({}, EMPTY) == []
    assert "emotion" in lgc._missing({}, {k: v for k, v in EMPTY.items() if k != "emotion"})

    # a shot with people and no blocking is sent back
    problems = runner.plan_problems(root, {"shots": [EMPTY, PEOPLE], "blocking_maps": [], "floor_plans": FP})
    assert any("S02 has people" in p for p in problems), problems
    # Dec 8 (blocking.check): every shot with a scene needs a camera setup, empty shots too; nothing else is asked of S01
    assert not any(p.startswith("S01") and "no camera setup" not in p for p in problems), problems

    # with a blocking map and blocking, the plan passes
    good = dict(PEOPLE, camera_setup="two", blocking={"luo": {"start": "luo_mark", "facing": "yang_mark"}})
    problems = runner.plan_problems(root, {"shots": [dict(EMPTY, camera_setup="two"), good], "blocking_maps": [MAP], "floor_plans": FP})
    assert problems == [], problems

    # Dec 10, 11:42 pm: framing and who is in frame are advice, never a block (the stills check judges them)
    single = {"at": [0, 0], "facing": 104, "lens": 85, "height": 1.6, "kind": "angled_single", "subject": "luo"}
    both = dict(PEOPLE, id="S05", camera_setup="one", blocking={"luo": {"start": "luo_mark", "facing": "yang_mark"}, "yang": {"start": "yang_mark", "facing": "luo_mark"}})
    smap = dict(MAP, cameras={"one": single})
    advice = []
    problems = runner.plan_problems(root, {"shots": [dict(EMPTY, camera_setup="one"), both], "blocking_maps": [smap], "floor_plans": FP}, advice)
    assert not any("Yang Ye" in p for p in problems), problems
    assert any("Yang Ye is out of frame" in a for a in advice), advice
    problems = runner.plan_problems(root, {"shots": [dict(EMPTY, camera_setup="one"), both], "blocking_maps": [smap], "floor_plans": FP})
    assert not any("Yang Ye" in p for p in problems), problems          # no list passed: advice is dropped, never a problem
    wide = dict(MAP, cameras={"one": dict(single, kind="master", subject=None)})
    advice = []
    problems = runner.plan_problems(root, {"shots": [dict(EMPTY, camera_setup="one"), both], "blocking_maps": [wide], "floor_plans": FP}, advice)
    assert not any("Yang Ye" in p for p in problems) and any("Yang Ye is out of frame" in a for a in advice), (problems, advice)
    on_yang = dict(single, subject="yang")
    advice = []
    problems = runner.plan_problems(root, {"shots": [dict(EMPTY, camera_setup="one"), both], "blocking_maps": [dict(MAP, cameras={"one": on_yang})], "floor_plans": FP}, advice)
    # Dec 11 (tester, S09/S10): the shot's OWN subject out of frame or behind the camera blocks, and says which setups would hold him
    assert any("Yang Ye is out of frame" in p and "Setups of this scene that hold Yang Ye there" in p for p in problems), (problems, advice)

    # a camera that puts her behind the lens is caught
    bad = dict(good, id="S03", camera_setup="back")
    bmap = dict(MAP, cameras=dict(MAP["cameras"], back={"at": [0, 8], "facing": 90, "lens": 35, "height": 1.6}))
    advice = []
    problems = runner.plan_problems(root, {"shots": [EMPTY, bad], "blocking_maps": [bmap], "floor_plans": FP}, advice)
    assert not any("behind" in p for p in problems) and any("behind the camera" in a for a in advice), (problems, advice)

    # approval merges the map into the set (keeping the bible's fields) and archives what it replaces
    task = tasks.prepare(root, "plan_shots", scope={"project": root}, runner="test")
    tasks.transition(root, task["id"], "running")
    tasks.save_artifact(root, task["id"], {"shots": [dict(EMPTY, camera_setup="two"), good], "groups": [{"id": "G1", "title": "x", "shots": ["S01", "S02"], "anchor": "S02"}], "blocking_maps": [MAP], "floor_plans": FP})
    tasks.transition(root, task["id"], "needs_approval")
    runner.approve(root, task["id"], pipe=root)
    scene = yaml.safe_load(open(os.path.join(root, "scenes.yaml"), encoding="utf-8"))["scenes"][0]
    assert scene["name"] == "hall" and scene["id"] == 1 and "two" in scene["cameras"], scene
    archived = [os.path.join(dp, f) for dp, _, fs in os.walk(os.path.join(root, "_to_delete")) for f in fs]
    assert any(p.endswith("shots.yaml") for p in archived) and any(p.endswith("scenes.yaml") for p in archived), archived

    # the step loads the dialogue rules when Dialogue is on
    pack = tasks.resolve_pack("shot_planning", root)
    assert any(r["path"].endswith("kb/craft/dialogue-scenes.md") for r in pack["sources"])

    # the instruction asks for what the gate checks
    for word in ("emotion", "camera_setup", "blocking", "blocking_maps"):
        assert word in runner.PLAN_INSTRUCTION

    # a description in `anchor` falls back to the group's first shot, and the plan check sends it back
    assert lgc.anchor_id({"shots": ["S05", "S06"], "anchor": "the front door"}) == "S05"
    assert lgc.anchor_id({"shots": ["S05", "S06"], "anchor": "S06"}) == "S06"
    problems = runner.plan_problems(root, {"shots": [EMPTY], "groups": [{"id": "G1", "shots": ["S01"], "anchor": "the hall"}], "blocking_maps": [MAP], "floor_plans": FP})
    assert any("anchor must be one of its shot ids" in p for p in problems), problems

    # a card the edit makes needs no still or clip, and the stills job does not offer it
    assert lgc.edit_made({"make": "edit"}) and not lgc.edit_made({"make": None})
    assert "make: edit" in runner.PLAN_INSTRUCTION

    # on-screen text: a shot's caption rides on its segment, cards carry theirs, and the renderer accepts the key
    import autoedit
    import edit_engine
    plan = {"draft_edit": {"segments": [{"clip": "S01_take1.mp4"}, {"clip": "S04_card.mp4"}, {"clip": "S02_take1.mp4"}]}}
    autoedit.add_captions(plan, [{"id": "S01", "caption": "五年后"}, {"id": "S04", "make": "edit", "caption": "五年前"}, {"id": "S02"}])
    segs = plan["draft_edit"]["segments"]
    assert segs[0].get("caption") == "五年后" and "caption" not in segs[1] and "caption" not in segs[2], segs
    assert "caption" in edit_engine.MONTAGE_KEYS and "caption" in edit_engine.CUT_KEYS
    assert "drawtext" in edit_engine.caption_filter("五年后", 1920, 1080, 0.3, 2.5)
    assert "caption" in runner.PLAN_INSTRUCTION

    # character references: who needs one, and stills made before an approved reference are remade
    import time
    write(os.path.join(root, "bibles", "characters.yaml"), {"characters": {"luo": {"face": "almond eyes"}, "cat": {"coat": "black and white"}}})
    pp = {"masters": []}
    assert lgc.refs_needed(pp, [good, EMPTY], root) == ["luo"]
    old = os.path.join(root, "S02_start_c1.png"); open(old, "wb").write(b"x")
    time.sleep(0.05)
    os.makedirs(os.path.join(root, "masters"), exist_ok=True)
    open(os.path.join(root, "masters", "luo_ref_c1.png"), "wb").write(b"x")
    pp = {"masters": [{"id": "luo", "file": "masters/luo_ref_c1.png", "approved": True}]}
    assert lgc.refs_needed(pp, [good], root) == [] and lgc._before_refs(pp, root, good, [old])
    time.sleep(0.05)
    new = os.path.join(root, "S02_start_c2.png"); open(new, "wb").write(b"x")
    assert lgc.after_refs(pp, root, good, [old, new]) == [new] and lgc.after_refs(pp, root, good, [old]) == [old]
    import images
    assert "almond eyes" in images.charref_prompt("luo", {"face": "almond eyes"}) and "animal" in images.charref_prompt("奶牛猫", {})
    ui = open(os.path.join(BIN, "ui.html"), encoding="utf-8").read()
    assert "/api/charrefs" in ui

    # a 16:9 project whose scenes.yaml names no aspect is drawn and checked wide
    import blocking
    assert all(c["aspect"] == "16:9" for sc in blocking.load_scenes(root).values() for c in sc["cameras"].values())

    # the Seedance engineer gets the script's spoken lines and purpose for the group's beats; 待写 lines are left out
    import prompt_context
    write(os.path.join(root, "source", "script-spec.yaml"), {"beats": [{"id": "B1", "purpose": "the goodbye", "dialogue": ["luo: bye.", "【VO：待写】"]}]})
    ctx = prompt_context.group_context(root, {"id": "G1", "shots": ["S02"]})
    assert ctx["decisions"]["copywriter"]["dialogue"] == [{"shot": "S02", "line": "luo: bye."}], ctx["decisions"]["copywriter"]
    assert ctx["decisions"]["creative_director"]["story_purpose"] == "the goodbye"

    # Grace's answer to a stills-check question goes into the still prompt
    assert "Decided: an insert of her hand" in images.shot_prompt({"masters": []}, {}, {"id": "S17", "decision": "an insert of her hand"})
    _sp = images.shot_prompt({"masters": []}, {}, {"id": "S17", "decision": "no boxes", "composition": "boxes by the door"})
    assert _sp.rstrip().count("no boxes") >= 2 and "Final correction" in _sp   # decision is also said after the spec lines that may disagree
    assert "/api/decide" in ui
    assert images.layout_for(root, dict(good, decision="an insert of her hand")) == (None, None)

    # approving one group's prompt (groups.yaml) or logging a take (takes.csv) does not void the other groups' prompts
    import knowledge_gate
    pk = {"sources": [{"path": "p/groups.yaml", "sha256": "a"}, {"path": "p/takes.csv", "sha256": "a"}, {"path": "kb/x.md", "sha256": "a"}]}
    cur = {"sources": [{"path": "p/groups.yaml", "sha256": "b"}, {"path": "p/takes.csv", "sha256": "b"}, {"path": "kb/x.md", "sha256": "a"}]}
    assert knowledge_gate._changed_sources(pk, cur) == []
    cur["sources"][2]["sha256"] = "c"
    assert knowledge_gate._changed_sources(pk, cur) == ["kb/x.md"]

    # a change to another group's shot (S09's decision) does not void G12's prompt; a change to G12's own shot does
    sd = tempfile.mkdtemp(prefix="scopeshots-")
    write(os.path.join(sd, "groups.yaml"), {"groups": [{"id": "G12", "shots": ["S15"]}, {"id": "G07", "shots": ["S09"]}]})
    write(os.path.join(sd, "shots.yaml"), {"shots": [{"id": "S09", "framing": "CU"}, {"id": "S15", "framing": "WS"}]})
    dig = tasks.scope_shots_digest(sd, "G12")
    pk2 = {"sources": [{"path": "p/shots.yaml", "sha256": "a"}], "scope": {"group": "G12", "shots_sha256": dig}}
    cur2 = {"sources": [{"path": "p/shots.yaml", "sha256": "b"}]}
    write(os.path.join(sd, "shots.yaml"), {"shots": [{"id": "S09", "framing": "CU", "decision": "face"}, {"id": "S15", "framing": "WS"}]})
    assert knowledge_gate._changed_sources(pk2, cur2, sd) == []
    write(os.path.join(sd, "shots.yaml"), {"shots": [{"id": "S09", "framing": "CU"}, {"id": "S15", "framing": "MS"}]})
    assert knowledge_gate._changed_sources(pk2, cur2, sd) == ["p/shots.yaml"]

    # a prompt the Seedance engineer wrote and Grace approved is what gets sent, word for word
    src = open(os.path.join(BIN, "lgc.py"), encoding="utf-8").read()
    assert 'full = str(g["prompt"]).strip()' in src

    # every beat take gets a Script Supervisor review on its own, shown on the take
    uisrc = open(os.path.join(BIN, "ui.py"), encoding="utf-8").read()
    assert "def auto_review_takes" in uisrc and "target=auto_review_takes" in uisrc and "takeReview(f)" in ui

    # Dreamina takes at most 4,000 characters of prompt: the engineer is told, a longer draft is rewritten, approval refuses it
    assert runner.PROMPT_LIMITS["seedance_dreamina"] == 4000 and "PROMPT_LIMITS.get" in open(os.path.join(BIN, "capability_runner.py"), encoding="utf-8").read()

    # approved steps can be redone from the Story tab
    ui = open(os.path.join(BIN, "ui.html"), encoding="utf-8").read()
    assert "data-capredo" in ui and 's.make!=="edit"' in ui and "Studio's plan check" in ui
    # Dec 10, 11:42 pm: the gate blocks on three things only. Everything else is advice and never a block.
    from unittest import mock
    import blocking as _blocking
    shots2 = [dict(EMPTY, camera_setup="two"), good]
    mixed = [("S02", "Luo Zhen flips screen side (left -> right); check the 180-degree line"),
             ("S02", "unknown mark 'door' in scene 1; its marks: luo_mark, yang_mark"),
             ("S02", "Luo Zhen is behind the camera"), ("S02", "Luo Zhen jumps 4.0 m from where S01 left them; add a movement shot"),
             ("S02", "composition says left but the camera puts Luo Zhen right; move the camera setup"),
             ("S02", "first appearance of Luo Zhen is 9 m away; make it a readable medium or close shot (L011)")]
    advice = []
    with mock.patch.object(_blocking, "check", return_value=mixed):
        problems = runner.plan_problems(root, {"shots": shots2, "blocking_maps": [MAP], "floor_plans": FP}, advice)
    assert sorted(problems) == sorted(["S02: " + m for _s, m in mixed[:2]]), problems          # a flip and a place not on the sheet
    assert len(advice) == 4 and all("S02" in a for a in advice), advice                       # framing, who is in frame, jumps, distance
    problems = runner.plan_problems(root, {"shots": [dict(EMPTY, camera_setup="two"), dict(good, camera_setup="nowhere")], "blocking_maps": [MAP], "floor_plans": FP})
    assert problems and all("S02" in p for p in problems), problems                            # a setup not on the scene's map
    problems = runner.plan_problems(root, {"shots": [dict(EMPTY, camera_setup="two"), {k: v for k, v in good.items() if k != "tier"}], "blocking_maps": [MAP], "floor_plans": FP})
    assert any("S02 lacks tier" in p for p in problems), problems                              # a missing required field
    # a plan whose only findings are advice is approved without repair (the repair loop never runs for advice)
    with mock.patch.object(_blocking, "check", return_value=mixed[2:]):
        assert runner.plan_problems(root, {"shots": shots2, "blocking_maps": [MAP], "floor_plans": FP}) == []
    # Dec 11: approval re-runs the blockers for a staged project (a shot edited by hand after the run), and only then
    import staging_step as _ss
    t4 = tasks.prepare(root, "plan_shots", scope={"project": root}, runner="test")
    tasks.transition(root, t4["id"], "running")
    tasks.save_artifact(root, t4["id"], {"shots": [dict(EMPTY, camera_setup="two"), good], "groups": [{"id": "G1", "title": "x", "shots": ["S01", "S02"], "anchor": "S02"}], "blocking_maps": [MAP], "floor_plans": FP})
    tasks.transition(root, t4["id"], "needs_approval")
    with mock.patch.object(_ss, "staged_scenes", return_value={"1": {}}), \
            mock.patch.object(runner, "plan_problems", return_value=["S02: camera_setup 'x' is not a setup of scene 1"]):
        try:
            runner.approve(root, t4["id"], pipe=root)
            raise AssertionError("approved a staged plan with a blocker")
        except tasks.CapabilityTaskError as exc:
            assert "not a setup of scene 1" in str(exc), exc
    runner.approve(root, t4["id"], pipe=root)               # not staged: approved as before
    print("plan check: 11 checks passed")


if __name__ == "__main__":
    main()
