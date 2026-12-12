#!/usr/bin/env python3
"""AGE-461 item 8: a TikTok retention curve is stored and its drops are set beside the cut-check findings."""
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bin"))
import retention


class Retention(unittest.TestCase):
    def test_parse_accepts_csv_pairs_percent_fractions_and_clock_times(self):
        csv_text = "Time (seconds),Viewers retained\n0,100%\n1,90%\n2,80\n3,48\n4,45\n"
        self.assertEqual(retention.parse(csv_text)[3], (3.0, 48.0))
        self.assertEqual(retention.parse("0s 100%\n1s 90%\n2s 70%\n")[2], (2.0, 70.0))
        self.assertEqual(retention.parse("0,1.0\n1,0.9\n2,0.5\n")[2], (2.0, 50.0))
        self.assertEqual(retention.parse("0:00,100\n0:05,80\n0:10,60\n")[2], (10.0, 60.0))
        with self.assertRaises(ValueError):
            retention.parse("nothing useful here\n")

    def test_drops_are_named_by_part_of_the_cut(self):
        pts = [(0, 100), (2, 96), (4, 70), (6, 66), (10, 50), (12, 49), (14, 40), (15, 39)]
        found = retention.drops(pts)
        self.assertEqual([(d["time"], d["part"]) for d in found][:3], [(4, "opening"), (10, "middle"), (14, "end")])

    def test_import_writes_json_and_a_log_lined_up_with_the_cut_check(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "media", "qc"))
            with open(os.path.join(d, "media", "qc", "cut-cutcheck.json"), "w") as fh:
                json.dump({"render": "cut.mp4", "dimensions": {"opening": {"findings": [{"time": 3.6, "finding": "the first face appears at 3.6 s"}]},
                                                               "rhythm": {"findings": []}}}, fh)
            rec = retention.import_curve(d, "0,100\n2,95\n4,60\n6,58\n8,57\n")
            self.assertEqual(rec["drops"][0]["cut_check_near"][0]["dimension"], "opening")
            log = open(os.path.join(d, "release", "post-log-retention.md"), encoding="utf-8").read()
            self.assertIn("this points to the opening", log)
            self.assertIn("the first face appears at 3.6 s", log)
            self.assertTrue(os.path.isfile(os.path.join(d, "release", "retention.json")))

    def test_without_a_cut_check_it_says_so(self):
        with tempfile.TemporaryDirectory() as d:
            retention.import_curve(d, "0,100\n2,95\n4,60\n6,58\n")
            self.assertIn("No cut-check report", open(os.path.join(d, "release", "post-log-retention.md"), encoding="utf-8").read())


if __name__ == "__main__":
    result = unittest.main(exit=False, verbosity=0).result
    if result.wasSuccessful():
        print("retention: all checks pass")
    sys.exit(0 if result.wasSuccessful() else 1)
