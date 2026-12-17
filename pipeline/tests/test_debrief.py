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

    def test_beat_film_labels_and_craft_come_from_the_beats(self):
        d = project()
        yaml.safe_dump({"_": {"G01": {"keeper_clip": "G01_v2.mp4"}, "G02": {"keeper_clip": "G02_v1.mp4"}, "S05": {"keeper_still": "S05.png"}}},
                       open(os.path.join(d, "review.yaml"), "w", encoding="utf-8"))
        yaml.safe_dump({"groups": [{"id": "G01", "title": "她走进展厅", "shots": ["S01", "S02"]}, {"id": "G02", "title": "他在门口", "shots": ["S03"]}]},
                       open(os.path.join(d, "groups.yaml"), "w", encoding="utf-8"), allow_unicode=True)
        with open(os.path.join(d, "takes.csv"), "a", encoding="utf-8") as fh:
            for n in range(3):
                fh.write(f"2026-12-12,G01,video,G01_v{n}.mp4\n")
        qs = {q["id"]: q for q in debrief.questions(d)}
        self.assertEqual([o["label"] for o in qs["reuse"]["options"]], ["G01: 她走进展厅", "G02: 他在门口"])
        self.assertIn("(G01, G02)", " ".join(o["label"] for o in qs["worked"]["options"]))
        self.assertIn("G01: 她走进展厅 (3 files made before it was settled)", [o["label"] for o in qs["avoid"]["options"]])
        self.assertTrue(all(o["label"].split(": ", 1)[1] for q in qs.values() for o in q["options"]))

    def test_free_signals_from_takes_and_choices(self):
        d = project()
        with open(os.path.join(d, "takes.csv"), "w", encoding="utf-8") as fh:
            fh.write("date,shot,type,file,keeper,failure_reasons\n")
            fh.write("d,G01,video,G01_v1.mp4,no,model_limit: hands melt\n")
            fh.write("d,G01,video,G01_v2.mp4,yes,\n")
            fh.write("d,G02,video,G02_v1.mp4,no,input_still: wrong room\n")
            fh.write("d,S01,still,S01_c1.png,candidate,\n")
        debrief.log_signal(d, "direction", picked="她走了", passed=["他留下"], remix=True)
        debrief.log_signal(d, "edit_version", action="keep", round=0, previous=2)
        lines = debrief.signals(d)
        self.assertIn("You kept 1 takes and rejected 2 of 3 made.", lines)
        self.assertTrue(any(l.startswith("Why takes were rejected:") and "what the model can't do 1" in l and "the start still 1" in l for l in lines))
        self.assertIn('Story: you picked "她走了" over "他留下" and added a remix note.', lines)
        self.assertIn("Edit: you went back from version 3 to version 1.", lines)
        debrief.open_debrief(d)
        self.assertEqual(debrief.state(d)["signals"], lines)
        self.assertFalse(os.path.exists(self.kb), "signals are never filed by themselves")

    def test_hooks_are_wired(self):
        import autoedit, capability_runner
        self.assertIn('debrief.log_signal(directory, "direction"', inspect.getsource(capability_runner.approve_source_direction))
        self.assertIn('debrief.log_signal(d, "edit_version"', inspect.getsource(autoedit))


    def test_proposal_ids_never_repeat(self):
        debrief.open_debrief(self.d)
        debrief.answer(self.d, {"reuse": ["keep:S01", "keep:S02", "keep:S03"]})
        debrief.decide(self.d, "p1", True)
        debrief.decide(self.d, "p3", False)
        debrief.answer(self.d, {"reuse": ["keep:S01", "keep:S03", "keep:S04"]})
        ids = [p["id"] for p in debrief.state(self.d)["proposals"]]
        self.assertEqual(len(ids), len(set(ids)), ids)

    def test_wired(self):
        import ui
        self.assertIn("debrief.open_debrief(d)", inspect.getsource(ui.lock_cut))
        self.assertIn("/api/debrief/decide", ui.APPROVAL_ROUTES)


class ReferenceInterview(unittest.TestCase):
    ART = {"action": "new_concept", "concept_id": "x-card", "concept_title": "X", "means": "m", "seen_in": "s", "origin": ["o"],
           "look_findings": ["mist in layers"], "craft_findings": ["slow push", "hold on hands"],
           "story_uses": ["a farewell", "a reunion", "a vow"], "how_to_shoot": ["low angle", "rack focus"]}

    def setUp(self):
        import reference_study as R
        self.R = R
        self.root = tempfile.mkdtemp(prefix="refint-")
        self.pipe = os.path.join(self.root, "pipeline")
        self.d = os.path.join(self.pipe, "projects", "p")
        os.makedirs(os.path.join(self.d, "tasks", "t1"))
        os.makedirs(os.path.join(self.root, "kb", "story", "concepts"))
        yaml.safe_dump(self.ART, open(os.path.join(self.d, "tasks", "t1", "artifact.yaml"), "w", encoding="utf-8"), allow_unicode=True)
        self.task = {"id": "t1", "capability": "study_craft_reference", "status": "needs_approval", "artifact_dir": "tasks/t1",
                     "artifact": {"path": "tasks/t1/artifact.yaml"}}
        from unittest import mock
        for target, value in (("load_task", lambda *a, **k: self.task), ("project_dir", lambda *a, **k: self.d),
                              ("transition", lambda _p, _t, st, **k: {"status": st, "detail": k.get("detail")})):
            patcher = mock.patch.object(R.tasks, target, side_effect=value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_questions_come_from_the_study(self):
        qs = {q["id"]: q["options"] for q in self.R.interview_questions(self.ART)}
        self.assertEqual(qs["pulled"], ["mist in layers", "slow push", "hold on hands"])
        self.assertEqual(qs["use"], ["a farewell", "a reunion", "a vow"])

    def test_only_picked_uses_and_moves_are_filed(self):
        self.assertTrue(self.R.save_picks("p", "t1", {"use": ["a farewell", "not offered"], "moves": ["rack focus"]}, pipe=self.pipe)["ok"])
        self.assertEqual(self.R.overlay(self.d, self.task, self.ART)["interview"]["picks"], {"use": ["a farewell"], "moves": ["rack focus"]})
        self.R.approve("p", "t1", pipe=self.pipe)
        card = open(os.path.join(self.root, "kb", "story", "concepts", "x-card.md"), encoding="utf-8").read()
        self.assertIn("- a farewell", card)
        self.assertNotIn("a reunion", card)
        self.assertNotIn("low angle", card)
        saved = yaml.safe_load(open(os.path.join(self.d, "learning", "reference-studies", "t1.yaml"), encoding="utf-8"))
        self.assertEqual(saved["study"]["grace_picks"]["use"], ["a farewell"])

    def test_no_picks_files_as_before(self):
        self.R.approve("p", "t1", pipe=self.pipe)
        card = open(os.path.join(self.root, "kb", "story", "concepts", "x-card.md"), encoding="utf-8").read()
        self.assertIn("a reunion", card)

if __name__ == "__main__":
    unittest.main()
