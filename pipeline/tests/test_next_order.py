"""NEXT list order (AGE-400): the real next step leads; questions lead only when they hold a step back.
Case from the independent check, Dec 6: on 暴君 a posting-only TikTok sound question sat in front of production work."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bin"))
import lgc

def step(t, blocked=False):
    return {"who": "You", "text": t, "kind": "x", "shots": [], "blocked": blocked}

Q = {"who": "You", "kind": "question", "shots": [], "blocked": False, "text": "1 question: confirm the TikTok sound"}


class NextOrder(unittest.TestCase):
    def test_free_step_leads_a_question_that_blocks_nothing(self):
        out = lgc.order_next([step("make S01's start frame"), step("b"), step("c"), step("d")], [], Q, 4)
        self.assertEqual(out[0]["text"], "make S01's start frame")
        self.assertIn(Q, out)
        self.assertEqual(len(out), 4)

    def test_question_leads_when_it_holds_a_step(self):
        out = lgc.order_next([step("a")], [step("held", True)], Q, 4)
        self.assertIs(out[0], Q)

    def test_question_leads_when_nothing_else_moves(self):
        self.assertIs(lgc.order_next([], [], Q, 4)[0], Q)

    def test_no_question(self):
        self.assertEqual([x["text"] for x in lgc.order_next([step("a")], [step("h", True)], None, 4)], ["a", "h"])

    def test_limit_one_keeps_the_free_step(self):
        out = lgc.order_next([step("a")], [], Q, 1)
        self.assertEqual(out[0]["text"], "a")


class StageAgreement(unittest.TestCase):
    """AGE-399: NEXT says what the tabs say."""
    def test_task_steps(self):
        import json, tempfile
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "tasks.jsonl"), "w") as f:
                for e in [{"capability": "build_bibles", "status": "running"}, {"capability": "build_bibles", "status": "failed", "detail": "timeout"},
                          {"capability": "design_structure", "status": "needs_approval"}, {"capability": "plan_shots", "status": "running"}]:
                    f.write(json.dumps(e) + "\n")
            out = [x["text"] for x in lgc.task_steps(d)]
        self.assertEqual(out[0], "You: review and approve the structured script on the Story tab")
        self.assertIn("You: the visual bibles did not finish (it ran out of time); start it again on the Story tab", out)
        self.assertTrue(any(t.startswith("Studio: working on the shot and group plan") for t in out))
        self.assertFalse(any("working on the visual bibles" in t for t in out))   # only the latest state counts

    def test_no_tasks_file(self):
        self.assertEqual(lgc.task_steps("/nonexistent"), [])

    def test_has_edited_render(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "renders"))
            self.assertFalse(lgc.has_edited_render({"_vroot": d}, d))
            open(os.path.join(d, "renders", "x-compile-both-v1.mp4"), "w").close()
            self.assertFalse(lgc.has_edited_render({"_vroot": d}, d))
            open(os.path.join(d, "renders", "montage-v2-share.mp4"), "w").close()
            self.assertTrue(lgc.has_edited_render({"_vroot": d}, d))


if __name__ == "__main__":
    unittest.main()
