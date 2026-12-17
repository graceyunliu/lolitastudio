#!/usr/bin/env python3
"""AGE-452: the Weekly moments store. Fixtures only, no GitHub, no Claude."""
import datetime, os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin"))
import moments as M

UTC = datetime.timezone.utc


def report(date, *rows, top=10):
    return {"run": {"date": date, "top20_likes": top}, "summary": "s", "cant_make": [{"want": "x", "reason": "超过3分钟", "support": 1}],
            "videos": [{"title": "v", "url": "u", "views": 9, "new_comments": 40}],
            "moments": [{"title": t, "want": f"want {t}", "angle": "a", "lane": "古风/仙侠", "tag": "gap", "support": n,
                         "samples": [{"text": f"comment {t}", "likes": likes, "date": date, "video": "v", "url": "u"}]} for t, n, likes in rows]}


class Store(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp(prefix="moments-")

    def test_two_weeks_of_two_people(self):
        M.add_report(report("2026-12-07", ("师父的背影", 2, 30)), home=self.home, now=datetime.datetime(2026, 12, 7, tzinfo=UTC))
        self.assertEqual(M.rows("new", self.home), [])
        self.assertEqual(M.load(self.home)["moments"][0]["state"], "building_up")
        M.add_report(report("2026-12-14", ("师父的背影", 2, 3)), home=self.home)
        row = next(r for r in M.rows("new", self.home) if r["title"] == "师父的背影")
        self.assertEqual((row["people"], row["label"]), (4, "Seen 2 weeks"))

    def test_bar_needs_a_well_liked_sample(self):
        M.add_report(report("2026-12-07", ("quiet", 5, 2)), home=self.home)
        self.assertEqual(M.rows("new", self.home), [])

    def test_same_run_read_once(self):
        M.add_report(report("2026-12-07", ("a", 3, 30)), home=self.home)
        self.assertIn("skipped", M.add_report(report("2026-12-07", ("a", 3, 30)), home=self.home))
        self.assertEqual(M.load(self.home)["moments"][0]["support_total"], 3)

    def test_a_run_with_no_moments_is_still_read_once(self):
        empty = {"run": {"date": "2026-12-07"}, "moments": []}
        self.assertNotIn("skipped", M.add_report(empty, home=self.home))
        self.assertIn("skipped", M.add_report(empty, home=self.home))

    def test_matcher_answers(self):
        M.add_report(report("2026-12-07", ("a", 3, 30)), home=self.home)
        out = M.add_report(report("2026-12-14", ("a reworded", 2, 30), ("on idea", 4, 30)), matches={0: "same_as:M001", 1: "idea:V07"}, home=self.home)
        self.assertEqual(out["updated"], ["M001"])
        self.assertEqual(out["ideas"], {"V07": 4})
        self.assertEqual(M.load(self.home)["moments"][0]["support_total"], 5)
        self.assertNotIn("on idea", [r["title"] for r in M.rows("new", self.home)])

    def test_later_comes_back_for_one_week_only_with_new_support(self):
        M.add_report(report("2026-12-07", ("a", 3, 30), ("b", 3, 30)), home=self.home)
        M.decide("M001", "later", "Grace", home=self.home)
        M.add_report(report("2026-12-14", ("a", 2, 30)), matches={0: "same_as:M001"}, home=self.home)
        self.assertIn("M001", [r["id"] for r in M.rows("new", self.home)])
        M.add_report(report("2026-12-21", ("b", 1, 30)), matches={0: "same_as:M002"}, home=self.home)
        self.assertNotIn("M001", [r["id"] for r in M.rows("new", self.home)])
        self.assertIn("M001", [r["id"] for r in M.rows("later", self.home)])

    def test_dismissed_stays_hidden_and_keeps_its_reason(self):
        M.add_report(report("2026-12-07", ("a", 3, 30)), home=self.home)
        self.assertTrue(M.decide("M001", "dismiss", "Grace", reason="Seen it everywhere", home=self.home)["ok"])
        M.add_report(report("2026-12-14", ("a", 9, 30)), matches={0: "dismissed:M001"}, home=self.home)
        self.assertEqual(M.rows("new", self.home), [])
        self.assertEqual(M.rows("dismissed", self.home)[0]["dismiss_reason"], "Seen it everywhere")

    def test_every_decision_records_who(self):
        M.add_report(report("2026-12-07", ("a", 3, 30)), home=self.home)
        self.assertFalse(M.decide("M001", "make", "", home=self.home)["ok"])
        M.decide("M001", "make", "Grace", home=self.home)
        m = M.load(self.home)["moments"][0]
        self.assertEqual((m["state"], m["decided_by"]), ("picked", "Grace"))
        self.assertTrue(m["decided_at"])

    def test_quotes_older_than_30_days_go_counts_stay(self):
        M.add_report(report("2026-11-01", ("a", 3, 30)), home=self.home, now=datetime.datetime(2026, 11, 1, tzinfo=UTC))
        gone = M.cleanup(home=self.home, now=datetime.datetime(2026, 12, 16, tzinfo=UTC))
        self.assertEqual(gone, 1)
        s = M.load(self.home)["moments"][0]["weeks"][0]["samples"][0]
        self.assertIsNone(s["text"])
        self.assertEqual((s["likes"], s["url"]), (30, "u"))
        with open(os.path.join(self.home, "runs", "2026-11-01.yaml"), encoding="utf-8") as fh:
            run = M.yaml.safe_load(fh)
        self.assertNotIn("new_comments", run["videos"][0])
        self.assertEqual(run["cant_make"][0]["support"], 1)


if __name__ == "__main__":
    unittest.main()
