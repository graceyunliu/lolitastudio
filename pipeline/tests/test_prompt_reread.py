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


if __name__ == "__main__":
    unittest.main()
