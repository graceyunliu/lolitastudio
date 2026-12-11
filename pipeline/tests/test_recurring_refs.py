#!/usr/bin/env python3
"""Recurring characters need an approved reference picture (Grace, Dec 10 2026, luozhen-yangye-3: the designer
skipped the cat's reference "for cost"). Anyone in two or more beats of the structured script, animals included,
without an approved picture fails the plan check, and the plan cannot be approved. The bibles put questions in
open_questions and plan costume per episode."""
import os
import shutil
import sys
import tempfile
from unittest.mock import patch

import yaml

BIN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin")
sys.path.insert(0, BIN)

import capability_runner as runner  # noqa: E402
import capability_tasks as tasks  # noqa: E402
import lgc  # noqa: E402


def write(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(value if isinstance(value, str) else yaml.safe_dump(value, allow_unicode=True, sort_keys=False))


def main():
    root = tempfile.mkdtemp(prefix="studio-recurring-refs-")
    try:
        cfg = {"project": {"title": "Fixture", "modules": [], "setting": "modern"},
               "masters": [{"id": "luozhen", "kind": "character", "file": "masters/luozhen.png", "approved": True, "character": "罗真"},
                           {"id": "奶牛猫", "kind": "creature", "file": "masters/cat.png", "approved": False}]}
        write(os.path.join(root, "project.yaml"), cfg)
        for name, value in (("structure/story.md", "# Story\n"), ("scenes.yaml", {"scenes": []}), ("shots.yaml", {"shots": []}),
                            ("groups.yaml", {"groups": []}), ("prompts.yaml", {"prompts": {}})):
            write(os.path.join(root, name), value)
        write(os.path.join(root, "source", "script-spec.yaml"), {"beats": [
            {"id": "B1", "characters": ["罗真 \u2014 lead, ~34", "杨也"]},
            {"id": "B2", "characters": ["罗真 (background, unaware)", "奶牛猫"]},
            {"id": "B3", "characters": ["杨也 (off-frame, sound only)", "奶牛猫"]},
            {"id": "B4", "characters": ["路人"]},
            {"id": "B5", "characters": "路人、外卖员"}]})
        write(os.path.join(root, "bibles", "characters.yaml"), {"characters": {
            "罗真": {"face": "x"}, "杨也": {"face": "y", "aliases": ["Yang Ye"], "master": "yy"}, "奶牛猫": {"look": "cow cat"}}})
        for raw in ("罗真 \u2014 lead, ~34", "罗真\u2014lead", "罗真, lead", "罗真：主角", "罗真 (bg)", "罗真（背景）", "罗真"):
            assert lgc.cast_name(raw) == "罗真", raw
        assert lgc.cast_name("Mary-Jane") == "Mary-Jane"
        assert lgc.recurring_cast(root) == {"罗真": 2, "杨也": 2, "奶牛猫": 2, "路人": 2}   # a string cast is split too
        p = lgc.yload(os.path.join(root, "project.yaml"))
        assert lgc.reference_for("罗真", p, root)["id"] == "luozhen"                      # an upload added "for 罗真"
        missing = lgc.recurring_without_reference(root, p)
        assert [name for name, _ in missing] == ["奶牛猫", "杨也", "路人"], missing       # an unapproved candidate doesn't count
        assert lgc.refs_needed(p, [], root) == ["杨也", "奶牛猫"]                         # 路人 has no bible entry to draw from
        problems = runner.missing_reference_problems(root, p)
        assert len(problems) == 3 and "奶牛猫 appears in 2 beats" in problems[0]
        assert "not in the character bible" in problems[2] and "upload a picture for 路人" in problems[2]

        # the bibles can't be approved while they leave out a recurring character (the cat, Dec 10)
        bib = tasks.prepare(root, "build_bibles", scope={"project": root}, runner="test")
        tasks.transition(root, bib["id"], "running")
        tasks.save_artifact(root, bib["id"], {"project_look": {}, "scenes": [{"id": 1}], "open_questions": [],
                                              "characters": {"罗真": {}, "杨也": {}, "Cat": {"aliases": ["奶牛猫"]}}})
        tasks.transition(root, bib["id"], "needs_approval")
        try:
            runner.approve(root, bib["id"])
            raise AssertionError("bibles approved without 路人")
        except tasks.CapabilityTaskError as exc:
            assert "路人 (2 beats)" in str(exc) and "奶牛猫" not in str(exc), exc
        write(os.path.join(root, "source", "script-spec.yaml"), {"beats": [
            {"id": "B1", "characters": ["罗真 \u2014 lead, ~34", "杨也"]},
            {"id": "B2", "characters": ["罗真 (background, unaware)", "奶牛猫"]},
            {"id": "B3", "characters": ["杨也 (off-frame, sound only)", "奶牛猫"]}]})

        # Dec 10, 11:42 pm (Grace): a missing reference picture is advice in Review, not a plan blocker; it stops making stills
        shot = {"id": "S01", "time": [0, 3], "beat": "B1", "framing": "MS", "composition": "c", "camera": "static",
                "subject_action": "a", "set": "flat", "scene": 1, "emotion": {}, "tier": "B", "transition_out": "hard_cut"}
        listed = runner.missing_reference_problems(root, lgc.yload(os.path.join(root, "project.yaml")))
        assert any("奶牛猫" in x for x in listed) and any("杨也" in x for x in listed), listed
        task = tasks.prepare(root, "plan_shots", scope={"project": root}, runner="test")
        tasks.transition(root, task["id"], "running")
        tasks.save_artifact(root, task["id"], {"shots": [shot], "groups": [{"id": "G01", "shots": ["S01"], "anchor": "S01"}],
                                               "blocking_maps": [], "recurring_props": []})
        tasks.transition(root, task["id"], "needs_approval")
        runner.approve(root, task["id"])

        # approving the cat's candidate and linking 杨也's upload through the bible clears it
        cfg["masters"][1]["approved"] = True
        cfg["masters"].append({"id": "yy", "kind": "character", "file": "masters/yy.png", "approved": True})
        write(os.path.join(root, "project.yaml"), cfg)
        p = lgc.yload(os.path.join(root, "project.yaml"))
        assert lgc.recurring_without_reference(root, p) == [] and runner.missing_reference_problems(root, p) == []

        # the bibles step: questions are a counted field, and the instruction forbids cost waivers and series locks
        spec = runner.PREPRODUCTION["build_bibles"]
        assert "open_questions" in spec["schema"]["required"]
        assert "never skip or postpone a reference to save cost" in spec["instruction"]
        assert "do not ask Grace to lock a look for a whole series" in spec["instruction"].replace("\n", " ")
        print("PASS: recurring characters need an approved reference; bibles questions are counted")
    finally:
        shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    main()
