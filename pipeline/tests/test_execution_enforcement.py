#!/usr/bin/env python3
"""Regressions for production invocations that formerly escaped execution proof."""
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "bin"))
import capability_runner as runner
import capability_tasks as tasks


class ExecutionEnforcementTest(unittest.TestCase):
    def task(self, root):
        return {"id": "task_proof", "artifact_dir": "tasks/task_proof", "knowledge_pack": {"sources": []}}

    def transitions(self):
        def transition(_project, _task, status, **kwargs):
            return {"status": status, "detail": kwargs.get("detail")}
        return transition

    def base_patches(self, root, task, calls):
        return (
            mock.patch.object(runner.tasks, "project_dir", return_value=root),
            mock.patch.object(runner.tasks, "prepare", return_value=task),
            mock.patch.object(runner.tasks, "transition", side_effect=self.transitions()),
            mock.patch.object(runner, "_seat", return_value={"id": "cinematographer", "card": "cards/cinematographer.md"}),
            mock.patch.object(runner, "_source_lines", return_value="/required.md"),
            mock.patch.object(runner, "_write_system"),
            mock.patch.object(runner.room, "call_seat", side_effect=calls),
        )

    def test_first_plan_needs_reads_but_a_repair_does_not(self):
        # Grace, Dec 10: a repair round sends only the failing rows and never makes the seat reopen its reading list
        # (the luozhen-yangye-3 repair reopened everything, resent the whole plan, and ran out its 30 minutes).
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "tasks", "task_proof"))
            task = self.task(root)
            prompts = []

            def calls(seat, kind, prompt, *a, **k):
                prompts.append(prompt)
                if len(prompts) == 1:
                    return {"status": "ok", "artifact": {"shots": [{"id": "S01", "time": [0, 3]}], "groups": []}, "meta": {}}
                return {"status": "ok", "artifact": {"shots": [{"id": "S01", "time": [0, 4]}]}, "meta": {}}
            patches = self.base_patches(root, task, calls)
            with patches[0], patches[1], patches[2], patches[3], patches[4], patches[5], patches[6], \
                    mock.patch.object(runner, "plan_problems", side_effect=[["S01: repair me"], [], []]), \
                    mock.patch.object(runner, "_verify_execution", return_value=None) as verify, \
                    mock.patch.object(runner.tasks, "save_artifact") as save:
                result = runner.run_preproduction(root, "plan_shots", pipe=os.path.join(root, "pipeline"))
            self.assertEqual(result["status"], "needs_approval")
            self.assertEqual(verify.call_count, 1)                       # the first plan proved its reads; the repair did not have to
            self.assertIn("Reopen every source", prompts[0])
            self.assertNotIn("Reopen every source", prompts[1])
            self.assertIn("S01: repair me", prompts[1])
            self.assertEqual(save.call_args[0][2]["shots"], [{"id": "S01", "time": [0, 4]}])

    def test_project_files_ride_in_the_plan_prompt(self):
        # Dec 16: the first draft spent 20 to 36 turns opening project files and seat cards one by one.
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "tasks", "task_proof"))
            pipe = os.path.join(root, "pipeline")
            for rel, text in (("kb/craft/a.md", "CRAFT-A"), ("pipeline/projects/p/scenes.yaml", "SCENES-B"), ("pipeline/team/cards/c.md", "CARD-C"),
                              ("pipeline/projects/p/big.yaml", "x" * 50000)):
                os.makedirs(os.path.dirname(os.path.join(root, rel)), exist_ok=True)
                with open(os.path.join(root, rel), "w", encoding="utf-8") as fh:
                    fh.write(text)
            task = {"id": "task_proof", "artifact_dir": "tasks/task_proof", "knowledge_pack": {"sources": [
                {"path": rel} for rel in ("kb/craft/a.md", "pipeline/projects/p/scenes.yaml", "pipeline/team/cards/c.md", "pipeline/projects/p/big.yaml")]}}
            prompts = []

            def calls(seat, kind, prompt, *a, **k):
                prompts.append(prompt)
                return {"status": "ok", "artifact": {"shots": [{"id": "S01", "time": [0, 3]}], "groups": []}, "meta": {}}
            lines = "\n".join(os.path.join(root, r["path"]) for r in task["knowledge_pack"]["sources"])
            patches = self.base_patches(root, task, calls)
            with patches[0], patches[1], patches[2], patches[3], mock.patch.object(runner, "_source_lines", return_value=lines), patches[5], patches[6], \
                    mock.patch.object(runner, "plan_problems", return_value=[]), \
                    mock.patch.object(runner, "_verify_execution", return_value=None), mock.patch.object(runner.tasks, "save_artifact"):
                runner.run_preproduction(root, "plan_shots", pipe=pipe)
            head = prompts[0].split("Craft knowledge, already open")[0]
            for word in ("CRAFT-A", "SCENES-B", "CARD-C"):
                self.assertIn(word, prompts[0])
            self.assertNotIn("x" * 200, prompts[0])                      # a file over 40 KB is still opened, not carried
            self.assertIn("big.yaml", head)                              # and stays on the reading list
            self.assertNotIn("scenes.yaml", head)

    def plan_run(self, verify_results):
        queue = iter(verify_results)
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "tasks", "task_proof"))
            task = self.task(root)
            prompts = []

            def calls(seat, kind, prompt, *a, **k):
                prompts.append(prompt)
                return {"status": "ok", "artifact": {"shots": [{"id": "S01", "time": [0, 3]}], "groups": []}, "meta": {}}
            patches = self.base_patches(root, task, calls)
            with patches[0], patches[1], patches[2], patches[3], patches[4], patches[5], patches[6], \
                    mock.patch.object(runner, "plan_problems", return_value=[]), \
                    mock.patch.object(runner, "_verify_execution", side_effect=lambda *a, **k: next(queue)) as verify, \
                    mock.patch.object(runner.tasks, "save_artifact"):
                result = runner.run_preproduction(root, "plan_shots", pipe=os.path.join(root, "pipeline"))
            return result, prompts, verify

    def test_plan_skipping_craft_reads_gets_one_more_try(self):
        # Dec 10 (tester): a 12-minute first draft was thrown away for skipping files; one retry names them, and only craft files are proof
        skipped = tasks.CapabilityTaskError("agent skipped required knowledge: kb/craft/staging.md")
        result, prompts, verify = self.plan_run([skipped, None])
        self.assertEqual(result["status"], "needs_approval")
        self.assertEqual(len(prompts), 2)
        self.assertIn("Your last answer was refused", prompts[1])
        self.assertTrue(verify.call_args_list[0].kwargs["soft"] and verify.call_args_list[0].kwargs["only_sources"] is not None)

    def test_plan_that_skips_twice_fails(self):
        skipped = tasks.CapabilityTaskError("agent skipped required knowledge: kb/craft/staging.md")
        result, prompts, _ = self.plan_run([skipped, {"status": "failed", "detail": "agent skipped required knowledge: kb/craft/staging.md"}])
        self.assertEqual(result["status"], "failed")
        self.assertEqual(len(prompts), 2)

    def test_repair_runs_one_round_for_blockers_only(self):
        # Dec 10, 11:42 pm (Grace): one repair round, only for blockers; what still blocks afterwards is shown, not repaired again
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "tasks", "task_proof"))
            task = self.task(root)
            prompts = []

            def calls(seat, kind, prompt, *a, **k):
                prompts.append(prompt)
                return {"status": "ok", "artifact": {"shots": [{"id": "S01", "time": [0, 3]}], "groups": []}, "meta": {}}
            patches = self.base_patches(root, task, calls)
            with patches[0], patches[1], patches[2], patches[3], patches[4], patches[5], patches[6], \
                    mock.patch.object(runner, "plan_problems", side_effect=[["S01: still blocked"], ["S01: still blocked"], ["S01: still blocked"]]), \
                    mock.patch.object(runner, "_verify_execution", return_value=None), \
                    mock.patch.object(runner.tasks, "save_artifact") as save:
                runner.run_preproduction(root, "plan_shots", pipe=os.path.join(root, "pipeline"))
            self.assertEqual(len(prompts), 2)                                   # the first draft and one repair round
            self.assertEqual(save.call_args[0][2]["studio_check"], ["S01: still blocked"])

    def test_craft_files_are_in_the_first_plan_prompt(self):
        # Dec 11 (tester): the Cinematographer skipped its craft files and the first draft was written twice; now they are in the prompt
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "tasks", "task_proof")); os.makedirs(os.path.join(root, "kb", "craft")); os.makedirs(os.path.join(root, "pipeline"))
            with open(os.path.join(root, "kb", "craft", "moves.md"), "w", encoding="utf-8") as fh:
                fh.write("DOLLY RULE: push in slowly")
            with open(os.path.join(root, "kb", "craft", "huge.md"), "w", encoding="utf-8") as fh:
                fh.write("x" * 50000)
            task = dict(self.task(root), knowledge_pack={"sources": [{"path": "kb/craft/moves.md"}, {"path": "kb/craft/huge.md"}]})
            prompts = []

            def calls(seat, kind, prompt, *a, **k):
                prompts.append(prompt)
                return {"status": "ok", "artifact": {"shots": [{"id": "S01", "time": [0, 3]}], "groups": []}, "meta": {}}
            patches = self.base_patches(root, task, calls)
            with patches[0], patches[1], patches[2], patches[3], mock.patch.object(runner, "_source_lines", return_value=f"- {root}/kb/craft/moves.md\n- {root}/kb/craft/huge.md"), \
                    patches[5], patches[6], mock.patch.object(runner, "plan_problems", return_value=[]), \
                    mock.patch.object(runner, "_verify_execution", return_value=None) as verify, mock.patch.object(runner.tasks, "save_artifact"):
                runner.run_preproduction(root, "plan_shots", pipe=os.path.join(root, "pipeline"))
            self.assertIn("DOLLY RULE: push in slowly", prompts[0])
            self.assertNotIn("xxxxxxxxxx", prompts[0])                       # too big to carry: still a file to open
            self.assertIn("huge.md", prompts[0])
            self.assertEqual(verify.call_args_list[0].kwargs["injected"], [os.path.join(root, "kb/craft/moves.md")])

    def test_sub_call_missing_reads_returns_error(self):
        with tempfile.TemporaryDirectory() as root:
            pipe = os.path.join(root, "pipeline")
            card = os.path.join(pipe, "team", "cards", "production_designer.md")
            os.makedirs(os.path.dirname(card)); os.makedirs(os.path.join(root, "tasks", "task_proof"))
            with open(card, "w", encoding="utf-8") as source:
                source.write("card")
            task = self.task(root)
            with mock.patch.object(runner, "_seat", return_value={"card": "cards/production_designer.md"}), \
                    mock.patch.object(runner, "_source_lines", return_value="/required.md"), \
                    mock.patch.object(runner.room, "call_seat", return_value={"status": "ok", "artifact": {}, "meta": {"tool_evidence": []}}), \
                    mock.patch.object(runner.tasks, "execution_receipt", side_effect=tasks.CapabilityTaskError("skipped required knowledge")):
                result = runner._sub_call(root, task, "production_designer", "floor0", "draw", {}, root, pipe)
            self.assertEqual(result["status"], "error")
            self.assertIn("skipped required knowledge", result["error"])

    def test_supervisor_execution_error_fails_parent_task(self):
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "tasks", "task_proof"))
            task = self.task(root)
            calls = [{"status": "ok", "artifact": {"shots": [], "groups": []}, "meta": {}}]
            patches = self.base_patches(root, task, calls)
            with patches[0], patches[1], patches[2], patches[3], patches[4], patches[5], patches[6], \
                    mock.patch.object(runner, "_design_sets", return_value=([{"id": "SC1", "rooms": [], "doors": []}], None)), \
                    mock.patch.object(runner, "plan_problems", return_value=[]), \
                    mock.patch.object(runner, "_verify_execution", return_value=None), \
                    mock.patch.object(runner, "_supervisor_review", return_value={"_error": "supervisor skipped knowledge"}), \
                    mock.patch("geography.required", return_value=True), \
                    mock.patch.object(runner.tasks, "save_artifact") as save:
                result = runner.run_preproduction(root, "plan_shots", pipe=os.path.join(root, "pipeline"))
            self.assertEqual(result, {"status": "failed", "detail": "supervisor skipped knowledge"})
            save.assert_not_called()


if __name__ == "__main__":
    unittest.main()
