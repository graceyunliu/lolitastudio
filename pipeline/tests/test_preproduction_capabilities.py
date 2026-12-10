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
import knowledge_feedback
import studio_routes
import studio_preproduction_routes  # noqa: F401


def write(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        if isinstance(value, str):
            fh.write(value)
        else:
            yaml.safe_dump(value, fh, allow_unicode=True, sort_keys=False)


def stage(project, capability, artifact):
    task = tasks.prepare(project, capability, scope={"project": project}, runner="test")
    tasks.transition(project, task["id"], "running")
    tasks.save_artifact(project, task["id"], artifact)
    tasks.transition(project, task["id"], "needs_approval")
    return task["id"]


def main():
    assert "/api/knowledge-health" in studio_routes.registered()["POST"]
    root = tempfile.mkdtemp(prefix="studio-preproduction-")
    try:
        write(os.path.join(root, "project.yaml"), {"project": {"title": "Fixture", "format": "short", "modules": []}})
        for directory in ("source", "structure", "bibles"):
            os.makedirs(os.path.join(root, directory), exist_ok=True)
        write(os.path.join(root, "source", "seed.md"), "A woman must cross a flooded city.")
        write(os.path.join(root, "prompts.yaml"), {"prompts": {}})
        write(os.path.join(root, "shots.yaml"), {"shots": []})
        write(os.path.join(root, "scenes.yaml"), {"scenes": []})

        source = stage(root, "develop_source", {"title": "Flood", "premise": "Cross before dawn", "source_brief": "A physical journey about trust.", "creative_constraints": ["No exposition"], "open_questions": []})
        runner.approve(root, source)
        assert os.path.isfile(os.path.join(root, "source", "source-brief.md"))

        options = stage(root, "develop_source", {"title": "Flood", "directions": [{"id": "A", "title": "The crossing", "hook": "Trust under water", "premise": "Cross before dawn", "source_brief": "A physical journey about trust.",
            "used": [{"path": "kb/story/concepts/oath.md", "library": "story", "why": "A binding promise"}, {"path": "kb/craft/composition.md", "library": "craft", "why": "Isolation"}, {"path": "kb/shenmei/palettes.md", "library": "shenmei", "why": "Storm palette"}], "invented": ["The flooded city"]}],
            "creative_constraints": ["No exposition"], "open_questions": []})
        status, response = studio_routes.dispatch_post("/api/preproduction/direction", {"project": root, "body": {"task": options, "direction": "A", "remix_note": "Keep the ending unresolved."}})
        assert status == 200 and response["ok"]
        selected = open(os.path.join(root, "source", "source-brief.md"), encoding="utf-8").read()
        assert "Grace's remix" in selected and "Keep the ending unresolved" in selected
        provenance = yaml.safe_load(open(os.path.join(root, "source", "source-provenance.yaml"), encoding="utf-8"))
        assert provenance["selected_direction"] == "A" and len(provenance["used"]) == 3
        assert knowledge_feedback.project_health(root, tasks.PIPE)["source_count"] == 3

        script = stage(root, "design_structure", {"logline": "She crosses.", "beats": [{"id": "B01", "time": "0-5", "story_purpose": "Commit", "visible_action": "She steps into water", "characters": ["hero"], "location": "street"}], "characters": ["hero"], "sets": ["street"], "dialogue_notes": []})
        runner.approve(root, script)
        assert yaml.safe_load(open(os.path.join(root, "source", "script-spec.yaml"), encoding="utf-8"))["beats"][0]["id"] == "B01"

        bible = stage(root, "build_bibles", {"project_look": {"palette": "storm blue"}, "characters": {"hero": {"prompt": {"en": "woman in red coat"}}}, "scenes": [{"id": "SC01", "name": "Flooded street", "geography": "east-west"}]})
        runner.approve(root, bible)
        assert "hero" in yaml.safe_load(open(os.path.join(root, "bibles", "characters.yaml"), encoding="utf-8"))["characters"]

        plan = stage(root, "plan_shots", {"shots": [{"id": "S01", "time": "0-5", "beat": "B01", "framing": "wide", "composition": "hero left", "camera": "track right", "subject_action": "steps into water", "set": "street", "scene": "SC01"}], "groups": [{"id": "G01", "title": "Crossing", "shots": ["S01"], "anchor": "S01"}]})
        runner.approve(root, plan)
        state = runner.preproduction_state(root)
        assert state["complete"] and state["next"] is None
        assert knowledge_feedback.project_health(root, tasks.PIPE)["survived"] == ["design_structure", "build_bibles", "plan_shots"]
        assert yaml.safe_load(open(os.path.join(root, "groups.yaml"), encoding="utf-8"))["groups"][0]["shots"] == ["S01"]

        prop_plan = tasks._load(os.path.join(root, "shots.yaml"))
        prop_plan["shots"][0]["refs"] = ["key_ring"]
        prop_plan["groups"] = [{"id": "G01", "shots": ["S01"], "anchor": "S01"}]
        prop_plan["recurring_props"] = [{"scene": "SC01", "props": [
            {"id": "key_ring", "description": "Plain brass ring", "mark": "table", "size": "About 3 cm across", "fixed": False},
        ]}]
        staged = stage(root, "plan_shots", prop_plan)
        try:
            runner.approve(root, staged)
        except tasks.CapabilityTaskError as exc:
            assert "Confirm the proposed recurring props" in str(exc)
        else:
            raise AssertionError("Studio registered a prop without confirmation")
        assert "recurring_props" not in open(os.path.join(root, "scenes.yaml"), encoding="utf-8").read()
        runner.approve(root, staged, confirm_props=True)
        assert "key_ring" in open(os.path.join(root, "scenes.yaml"), encoding="utf-8").read()
        assert tasks._load(os.path.join(root, "shots.yaml"))["shots"][0]["prop_links"] == ["key_ring"]

        revise = stage(root, "develop_source", {"title": "Flood", "premise": "Cross before dawn", "source_brief": "Draft.", "creative_constraints": [], "open_questions": ["Red or blue coat?"]})
        original_run = runner.run_preproduction
        try:
            runner.run_preproduction = lambda project, capability, pipe=tasks.PIPE, revision=None: {"status": "needs_approval", "revision": revision}
            revised = runner.revise_preproduction(root, revise, [{"q": "Red or blue coat?", "a": "Red"}])
            assert revised["revision"]["answers"] == [{"q": "Red or blue coat?", "a": "Red"}]
            assert tasks.load_task(root, revise)["status"] == "rejected"
        finally:
            runner.run_preproduction = original_run

        invalid = stage(root, "plan_shots", {"shots": [{"id": "S02", "time": "5-8"}], "groups": [{"id": "G02", "shots": ["missing"]}]})
        try:
            runner.approve(root, invalid)
            raise AssertionError("invalid shot plan was accepted")
        except tasks.CapabilityTaskError as exc:
            assert "unknown shots" in str(exc)

        # UX contract: native preproduction presents one workflow and reviews
        # human artifacts before exposing their transport representation.
        ui = open(os.path.join(BIN, "ui.html"), encoding="utf-8").read()
        assert 'function artifactReview(cap,a)' in ui
        assert 'Technical details' in ui
        assert 'Nothing changes until you approve.' in ui
        assert 'review-summary' in ui and 'review-foot' in ui
        assert 'Send answers for revision' in ui and 'Let Studio decide' in ui
        assert '/api/capability/revise' in ui
        assert 'data-capproblem' in ui and 'showCapabilityProblem' in ui
        assert 'Open Jobs' in ui and 'Try again' in ui
        assert '.prepro-step.done .meta{display:none}' in ui
        assert '$("#devsteps").hidden=native' in ui
        assert 'Keep my story as written' in ui and 'data-devmode' in ui and 'prodStarted' in ui   # Dec 10: the idea panel asks Keep or Suggest
        assert '/api/preproduction/direction' in ui and 'data-choose-direction' in ui
        assert 'Review and apply</button>' not in ui
        print("PASS: Studio preproduction capability chain")
    finally:
        shutil.rmtree(root)


if __name__ == "__main__":
    main()
