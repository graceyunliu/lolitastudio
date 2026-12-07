#!/usr/bin/env python3
import os
import shutil
import sys
import tempfile

import yaml

BIN = os.path.join(os.path.dirname(os.path.dirname(__file__)), "bin")
sys.path.insert(0, BIN)

import capability_runner as runner
import capability_tasks as tasks


def write(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        yaml.safe_dump(value, handle, allow_unicode=True, sort_keys=False)


def main():
    root = tempfile.mkdtemp(prefix="studio-learning-lifecycle-")
    try:
        pipe = os.path.join(root, "pipeline")
        project = os.path.join(pipe, "projects", "fixture")
        write(os.path.join(project, "project.yaml"), {"project": {"title": "Fixture", "modules": []}})
        write(os.path.join(pipe, "rules", "capabilities.yaml"), {"capabilities": {"promote_learning": {"knowledge_pack": "learning"}}})
        write(os.path.join(pipe, "rules", "knowledge-packs.yaml"), {"packs": {"learning": {"required": []}}})
        write(os.path.join(pipe, "rules", "knowledge-lifecycle.yaml"), {"version": 1, "records": [{
            "id": "lesson:L001", "target": "pipeline/rules/lessons.yaml", "item": "L001", "status": "core",
            "enforced_by": {"kind": "judgment"}, "owners": ["editor"],
            "evidence": {"projects": ["old"], "approved_uses": 2, "rejected_uses": 0}, "reviewed_at": "2026-12-06"}]})
        task = tasks.prepare(project, "promote_learning", scope={"project": "fixture"}, runner="test", pipe=pipe)
        tasks.transition(project, task["id"], "running", pipe=pipe)
        artifact = {"observations": ["Rule failed twice"], "proposed_lessons": [], "kb_updates": [], "do_not_promote": [],
                    "lifecycle_transitions": [{"id": "lesson:L001", "from": "core", "to": "library", "evidence": "Grace rejected two edits that followed it.",
                                               "project": "fixture", "approved_use_delta": 0, "rejected_use_delta": 2}]}
        tasks.save_artifact(project, task["id"], artifact, pipe=pipe)
        tasks.transition(project, task["id"], "needs_approval", pipe=pipe)
        runner.approve(project, task["id"], pipe=pipe)

        preview = runner.learning_promotion(project, task["id"], apply=False, pipe=pipe)
        assert preview["ok"] and not preview["applied"]
        assert preview["lifecycle_transitions"][0]["from"] == "core"
        unchanged = yaml.safe_load(open(os.path.join(pipe, "rules", "knowledge-lifecycle.yaml"), encoding="utf-8"))
        assert unchanged["records"][0]["status"] == "core", "preview changed canonical knowledge"

        applied = runner.learning_promotion(project, task["id"], apply=True, pipe=pipe)
        assert applied["applied"]
        changed = yaml.safe_load(open(os.path.join(pipe, "rules", "knowledge-lifecycle.yaml"), encoding="utf-8"))
        assert changed["records"][0]["status"] == "library"
        assert changed["records"][0]["evidence"] == {"projects": ["old", "fixture"], "approved_uses": 2, "rejected_uses": 2}
        receipt = yaml.safe_load(open(os.path.join(project, "learning", "promotions", f"{task['id']}.yaml"), encoding="utf-8"))
        assert receipt["lifecycle_transitions"][0]["before_evidence"]["rejected_uses"] == 0
        try:
            runner.learning_promotion(project, task["id"], apply=True, pipe=pipe)
            raise AssertionError("replayed lifecycle change was accepted")
        except tasks.CapabilityTaskError:
            pass
        print("PASS: approved learning promotion and demotion lifecycle")
    finally:
        shutil.rmtree(root)


if __name__ == "__main__":
    main()
