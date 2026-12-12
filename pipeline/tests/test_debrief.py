#!/usr/bin/env python3
"""AGE-418: the debrief asks pick-based questions from the film's own decisions, turns picks into proposals, and files
nothing until Grace approves each one."""
import inspect, os, sys, tempfile, unittest
import yaml
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin"))
import debrief


def project():
    d = tempfile.mkdtemp(prefix="debrief-")
    shots = [{"id": f"S{i:02d}", "subject_action": f"action {i}", "camera_move": "push in" if i < 4 else "static", "framing": "close", "emotion": "grief"} for i in range(1, 7)]
    yaml.safe_dump({"shots": shots}, open(os.path.join(d, "shots.yaml"), "w", encoding="utf-8"), allow_unicode=True)
    yaml.safe_dump({"_": {f"S0{i}": {"keeper_clip": f"S0{i}.mp4"} for i in range(1, 5)}}, open(os.path.join(d, "review.yaml"), "w", encoding="utf-8"))
    with open(os.path.join(d, "takes.csv"), "w", encoding="utf-8") as fh:
        fh.write("date,shot,type,file\n")
        for n in range(4):
            fh.write(f"2026-12-12,S02,still,S02_c{n}.png\n")
        for n in range(3):
            fh.write(f"2026-12-12,S03,still,S03_c{n}.png\n")
    return d


class DebriefTest(unittest.TestCase):
    def setUp(self):
        self.d = project()
        self.kb = tempfile.mkdtemp(prefix="debrief-kb-") + "/picks.md"
        debrief.PICKS_FILE = self.kb

    def test_questions_come_from_the_film(self):
        qs = {q["id"]: q for q in debrief.questions(self.d)}
        self.assertEqual(set(qs), {"reuse", "worked", "avoid"})
        self.assertTrue(all(q["multi"] and 2 <= len(q["options"]) <= 4 for q in qs.values()))
        self.assertTrue(all(o["shot"] for q in qs.values() for o in q["options"]))
        self.assertIn("push in", " ".join(o["label"] for o in qs["worked"]["options"]))

    def test_no_questions_without_decisions(self):
        e = tempfile.mkdtemp()
        self.assertEqual(debrief.questions(e), [])
        self.assertEqual(debrief.open_debrief(e), {})

    def test_skipped_is_not_an_answer_and_nothing_is_filed_before_a_tap(self):
        doc = debrief.open_debrief(self.d)
        self.assertEqual(doc["answers"], {})
        r = debrief.answer(self.d, {"reuse": ["keep:S01"], "worked": []})
        self.assertEqual([p["kind"] for p in r["proposals"]], ["tested"])
        self.assertFalse(os.path.exists(self.kb))

    def test_approve_files_one_line_reject_files_none(self):
        debrief.open_debrief(self.d)
        debrief.answer(self.d, {"reuse": ["keep:S01", "keep:S02"]})
        self.assertTrue(debrief.decide(self.d, "p1", True, "Grace")["ok"])
        self.assertTrue(debrief.decide(self.d, "p2", False)["ok"])
        self.assertFalse(debrief.decide(self.d, "p1", True)["ok"])
        lines = [l for l in open(self.kb, encoding="utf-8") if l.startswith("- ")]
        self.assertEqual(len(lines), 1)
        self.assertIn("S01", lines[0])

    def test_answering_again_keeps_decided_proposals(self):
        debrief.open_debrief(self.d)
        debrief.answer(self.d, {"reuse": ["keep:S01"]})
        debrief.decide(self.d, "p1", True)
        r = debrief.answer(self.d, {"reuse": ["keep:S01", "keep:S02"]})
        self.assertEqual(len(r["proposals"]), 1)
        self.assertEqual(len(debrief.state(self.d)["proposals"]), 2)

    def test_wired(self):
        import ui
        self.assertIn("debrief.open_debrief(d)", inspect.getsource(ui.lock_cut))
        self.assertIn("/api/debrief/decide", ui.APPROVAL_ROUTES)


if __name__ == "__main__":
    unittest.main()
