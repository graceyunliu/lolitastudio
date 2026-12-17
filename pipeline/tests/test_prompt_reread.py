#!/usr/bin/env python3
"""Dec 12 (tester): a beat prompt whose seat skipped a required file gets one re-read try before it is thrown away."""
import os, sys, tempfile, unittest
from unittest import mock
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin"))
import capability_runner as runner
import capability_tasks as tasks


class PromptRereadTest(unittest.TestCase):
    def run_once(self, verify_side, replies):
        with tempfile.TemporaryDirectory() as root:
            task = {"id": "t1", "artifact_dir": "tasks/t1", "knowledge_pack": {"sources": []}}
            prompts = []
            seq = list(verify_side)

            def verify_fn(*a, **k):
                return seq.pop(0)

            def seat(_s, _k, prompt, *a, **k):
                prompts.append((prompt, k.get("turn")))
                return replies[len(prompts) - 1]
            with mock.patch.object(runner.tasks, "project_dir", return_value=root), \
                    mock.patch.object(runner.tasks, "prepare", return_value=task), \
                    mock.patch.object(runner.tasks, "transition", side_effect=lambda _p, _t, st, **kw: {"status": st, "detail": kw.get("detail")}), \
                    mock.patch.object(runner.tasks, "set_progress"), \
                    mock.patch.object(runner, "_seat", return_value={"id": "creative_director", "card": "cards/cd.md"}), \
                    mock.patch.object(runner, "_source_lines", return_value="- /p/prompts.yaml"), \
                    mock.patch.object(runner, "_write_system"), \
                    mock.patch.object(runner.room, "call_seat", side_effect=seat), \
                    mock.patch.object(runner, "_verify_execution", side_effect=verify_fn) as verify, \
                    mock.patch.object(runner.tasks, "save_artifact") as save:
                out = runner._run_seat_artifact("proj", "direct_group_prompt", "creative_director", {"id": "G1", "shots": []},
                                                "m", {}, "write it", os.path.join(root, "pipeline"))
            return out, prompts, verify, save

    def test_skipped_read_gets_one_more_try(self):
        skipped = tasks.CapabilityTaskError("agent skipped required knowledge: /p/prompts.yaml")
        ok = {"status": "ok", "artifact": {"a": 1}, "meta": {}}
        out, prompts, verify, save = self.run_once([skipped, None], [ok, {"status": "ok", "artifact": {"a": 2}, "meta": {}}])
        self.assertEqual(out["status"], "needs_approval")
        self.assertEqual(len(prompts), 2)
        self.assertIn("/p/prompts.yaml", prompts[1][0])
        self.assertEqual(prompts[1][1], "t1-reread")
        self.assertTrue(verify.call_args_list[0].kwargs.get("soft"))
        self.assertEqual(verify.call_args_list[1].kwargs.get("receipt_file"), "execution-reread.yaml")
        self.assertEqual(save.call_args[0][2], {"a": 2})

    def test_skipped_twice_fails(self):
        skipped = tasks.CapabilityTaskError("agent skipped required knowledge: /p/prompts.yaml")
        ok = {"status": "ok", "artifact": {}, "meta": {}}
        out, prompts, _v, save = self.run_once([skipped, {"status": "failed", "detail": "agent skipped required knowledge: x"}], [ok, ok])
        self.assertEqual(out["status"], "failed")
        self.assertEqual(len(prompts), 2)
        save.assert_not_called()

    def test_other_errors_do_not_retry(self):
        other = tasks.CapabilityTaskError("Move card catalog changed during the task.")
        ok = {"status": "ok", "artifact": {}, "meta": {}}
        out, prompts, _v, save = self.run_once([other], [ok])
        self.assertEqual(out["status"], "failed")
        self.assertEqual(len(prompts), 1)
        save.assert_not_called()

    def test_clean_read_runs_once(self):
        ok = {"status": "ok", "artifact": {"a": 1}, "meta": {}}
        out, prompts, _v, save = self.run_once([None], [ok])
        self.assertEqual(out["status"], "needs_approval")
        self.assertEqual(len(prompts), 1)


class CarriedPackTest(unittest.TestCase):
    """Dec 16: the pack's text files ride in the prompt; big files, images and clips stay on the reading list."""

    def pack(self, root):
        files = {"kb/a.md": "CRAFT-A", "pipeline/projects/p/scenes.yaml": "SCENES-B", "pipeline/projects/p/big.yaml": "x" * 50000,
                 "pipeline/projects/p/frame.png": "not text"}
        for rel, text in files.items():
            os.makedirs(os.path.dirname(os.path.join(root, rel)), exist_ok=True)
            with open(os.path.join(root, rel), "w", encoding="utf-8") as fh:
                fh.write(text)
        return {"id": "t1", "artifact_dir": "tasks/t1", "knowledge_pack": {"sources": [{"path": rel} for rel in files]}}

    def test_small_text_files_are_carried_and_the_rest_stay_listed(self):
        with tempfile.TemporaryDirectory() as root:
            task, pipe = self.pack(root), os.path.join(root, "pipeline")
            block, carried, rest = runner._carry(task, pipe, runner._source_lines(task, pipe))
        self.assertIn("CRAFT-A", block)
        self.assertIn("SCENES-B", block)
        self.assertNotIn("x" * 100, block)
        self.assertEqual(len(carried), 2)
        self.assertIn("big.yaml", rest)
        self.assertIn("frame.png", rest)
        self.assertNotIn("scenes.yaml", rest)

    def test_direction_prompt_carries_the_pack_and_tells_the_receipt(self):
        with tempfile.TemporaryDirectory() as root:
            task, pipe = self.pack(root), os.path.join(root, "pipeline")
            task["knowledge_pack"]["sources"] = task["knowledge_pack"]["sources"][:2]
            prompts = []

            def seat(_s, _k, prompt, *a, **k):
                prompts.append(prompt)
                return {"status": "ok", "artifact": {"a": 1}, "meta": {}}
            with mock.patch.object(runner.tasks, "project_dir", return_value=root), \
                    mock.patch.object(runner.tasks, "prepare", return_value=task), \
                    mock.patch.object(runner.tasks, "transition", side_effect=lambda _p, _t, st, **kw: {"status": st}), \
                    mock.patch.object(runner, "_seat", return_value={"id": "creative_director", "card": "cards/cd.md"}), \
                    mock.patch.object(runner, "_write_system"), \
                    mock.patch.object(runner.room, "call_seat", side_effect=seat), \
                    mock.patch.object(runner, "_verify_execution", return_value=None) as verify, \
                    mock.patch.object(runner.tasks, "save_artifact"):
                out = runner._run_seat_artifact("proj", "direct_group_prompt", "creative_director", {"id": "G1", "shots": []}, "m", {}, "write it", pipe)
            self.assertEqual(out["status"], "needs_approval")
            self.assertIn("CRAFT-A", prompts[0])
            self.assertIn("nothing left to open", prompts[0])
            kw = verify.call_args.kwargs
            self.assertEqual(len(kw["injected"]), 2)
            self.assertTrue(kw["reads_optional"])

    def test_receipt_accepts_a_carried_pack_with_no_reads_and_still_wants_the_big_file(self):
        with tempfile.TemporaryDirectory() as root:
            task, pipe = self.pack(root), os.path.join(root, "pipeline")
            project = os.path.join(pipe, "projects", "p")
            os.makedirs(os.path.join(project, "tasks", "t1"))
            _block, carried, _rest = runner._carry(task, pipe, runner._source_lines(task, pipe))
            small = dict(task, knowledge_pack={"sources": task["knowledge_pack"]["sources"][:2]})
            with mock.patch.object(tasks, "project_dir", return_value=project), mock.patch.object(tasks, "load_task", return_value=small):
                receipt = tasks.execution_receipt("p", "t1", [], injected_sources=carried, reads_optional=True, pipe=pipe)
            self.assertTrue(receipt["ok"])
            with mock.patch.object(tasks, "project_dir", return_value=project), mock.patch.object(tasks, "load_task", return_value=task):
                with self.assertRaises(tasks.CapabilityTaskError) as caught:
                    tasks.execution_receipt("p", "t1", [], injected_sources=carried, reads_optional=False, pipe=pipe)
            self.assertIn("big.yaml", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
