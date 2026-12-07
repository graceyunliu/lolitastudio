"""Cold read and meaning gap (AGE-401). The viewer never sees the intent; the gap checker tags each gap with a stage;
a story-stage gap means back to the outline. Calls are faked here: no Claude call, no spend."""
import json, os, shutil, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bin"))
import cold_read as cr

INTENT = "Part 1: two mortals trespassing into heaven.\nPart 2: she hides the mark from the gate."
COLD = {"what_happens": ["0:01 two fighters pose"], "who_wants_what": "unclear", "who_stands_in_the_way": "no opponent",
        "what_is_at_stake": "unclear", "one_sentence_story": "Two fighters perform before a ring.", "confusing_moments": [],
        "files_opened": ["frames-01.jpg"]}
GAP = {"gaps": [{"part": "Part 1", "meant": "trespassing", "read_as": "a routine", "stage": "story", "why_this_stage": "no enforcer",
                 "fix": "rewrite the outline"}], "landed": ["a pair"], "verdict": "back_to_story"}


class Fake:
    def __init__(self, cold=COLD, gap=GAP):
        self.calls, self.cold, self.gap = [], cold, gap

    def __call__(self, seat_id, system, prompt, schema, cwd):
        self.calls.append({"seat": seat_id, "system": system, "prompt": prompt})
        return {"status": "ok", "artifact": self.cold if seat_id == "cold_viewer" else self.gap}


class ColdRead(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.sheets = [{"file": os.path.join(self.tmp, "frames-01.jpg"), "start": 0, "end": 12}]

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_viewer_never_sees_the_intent_and_checker_does(self):
        f = Fake()
        res = cr.run("t", INTENT, sheets=self.sheets, out_dir=self.tmp, call=f)
        viewer, checker = f.calls
        self.assertEqual((viewer["seat"], checker["seat"]), ("cold_viewer", "meaning_checker"))
        for word in ("trespass", "mark", "Part 1"):
            self.assertNotIn(word, viewer["prompt"] + viewer["system"])
        self.assertIn("trespassing", checker["prompt"])
        self.assertIn("Two fighters perform", checker["prompt"])
        self.assertTrue(res["back_to_story"])
        for f_ in ("cold-read.json", "meaning-gap.json", "report.md"):
            self.assertTrue(os.path.isfile(os.path.join(self.tmp, f_)))
        self.assertIn("Back to the story", open(os.path.join(self.tmp, "report.md")).read())

    def test_opening_other_files_is_flagged_not_trusted(self):
        cold = dict(COLD, files_opened=["frames-01.jpg", "shots.yaml"])
        res = cr.run("t", INTENT, sheets=self.sheets, out_dir=self.tmp, call=Fake(cold=cold))
        self.assertEqual(res["not_cold"], ["shots.yaml"])
        self.assertIn("Not a cold read", open(os.path.join(self.tmp, "report.md")).read())

    def test_unknown_stage_fails(self):
        gap = dict(GAP, gaps=[dict(GAP["gaps"][0], stage="vibes")])
        self.assertEqual(cr.run("t", INTENT, sheets=self.sheets, out_dir=self.tmp, call=Fake(gap=gap))["status"], "failed")

    def test_viewer_failure_stops_before_the_checker(self):
        calls = []
        def bad(seat_id, *a):
            calls.append(seat_id)
            return {"status": "timeout"}
        res = cr.run("t", INTENT, sheets=self.sheets, out_dir=self.tmp, call=bad)
        self.assertEqual((res["status"], res["step"], calls), ("failed", "cold_read", ["cold_viewer"]))

    def test_plan_text_drops_intent_lines(self):
        os.makedirs(os.path.join(self.tmp, "p"))
        with open(os.path.join(self.tmp, "p", "shots.yaml"), "w") as fh:
            fh.write("shots:\n- {id: S01, time: '0-3', framing: wide, subject_action: two climb a stone stair, intent: they are trespassing, prompt: secret}\n")
        text = cr.plan_text(os.path.join(self.tmp, "p"))
        self.assertIn("two climb a stone stair", text)
        self.assertNotIn("trespassing", text)
        self.assertNotIn("secret", text)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg not installed")
    def test_frame_sheets_one_per_second(self):
        clip = os.path.join(self.tmp, "c.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=duration=14:size=160x120:rate=10", clip], check=True)
        sheets, dur = cr.frame_sheets(clip, os.path.join(self.tmp, "f"))
        self.assertAlmostEqual(dur, 14, delta=0.2)
        self.assertEqual([(s["start"], round(s["end"])) for s in sheets], [(0, 12), (12, 14)])

    def test_intent_for_uses_story_and_feeling_lines(self):
        d = os.path.join(self.tmp, "proj")
        os.makedirs(os.path.join(d, "structure"))
        open(os.path.join(d, "structure", "story.md"), "w").write("Part 1: they trespass.")
        open(os.path.join(d, "groups.yaml"), "w").write("groups:\n- {id: G01, title: Climb, shots: [S01, S02]}\n")
        open(os.path.join(d, "shots.yaml"), "w").write("shots:\n- {id: S01, intent: fear of being caught}\n- {id: S02}\n")
        text = cr.intent_for(d, "G01")
        self.assertIn("they trespass", text)
        self.assertIn("G01: Climb", text)
        self.assertIn("S01: fear of being caught", text)


if __name__ == "__main__":
    unittest.main()
