#!/usr/bin/env python3
"""AGE-461 item 7: the anchor cut's verdicts are recorded across rounds and a moved standard is flagged."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bin"))
import anchor_cut

if not shutil.which("ffmpeg"):
    print("anchor cut: ffmpeg not installed, skipped")
    sys.exit(0)


class Anchor(unittest.TestCase):
    def setUp(self):
        self.pipe = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.pipe, "rules"))
        self.render = os.path.join(self.pipe, "anchor.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=160x90:r=24:d=5", "-pix_fmt", "yuv420p", self.render], check=True)
        with open(os.path.join(self.pipe, "rules", "anchor-cut.yaml"), "w") as fh:
            yaml.safe_dump({"anchor": {"file": "anchor.mp4", "label": "test anchor", "blocker_tolerance": 1}}, fh)

    def tearDown(self):
        shutil.rmtree(self.pipe, ignore_errors=True)

    def verdict(self, verdict, blockers):
        return lambda d, strips, timeline, maker: {"status": "done", "verdict": verdict, "blockers": ["b"] * blockers, "summary": "x", "evidence": [],
                                                     "maker": maker, "reviewer": "independent_checker", "independent": True}

    def test_first_round_is_the_baseline_and_a_moved_verdict_is_drift(self):
        a = anchor_cut.check_round(self.pipe, "studio_edit_engine", self.pipe, self.verdict("pass", 0))
        self.assertEqual((a["rounds_recorded"], a["drifted"]), (1, False))
        b = anchor_cut.check_round(self.pipe, "studio_edit_engine", self.pipe, self.verdict("pass", 1))
        self.assertFalse(b["drifted"])                                   # within the tolerance of one blocker
        c = anchor_cut.check_round(self.pipe, "studio_edit_engine", self.pipe, self.verdict("fail", 3))
        self.assertTrue(c["drifted"])
        self.assertTrue(any("verdict moved" in r for r in c["reasons"]))
        self.assertTrue(any("blockers moved" in r for r in c["reasons"]))
        self.assertEqual(len(anchor_cut.read_ledger(self.pipe)), 3)

    def test_an_unfinished_scoring_records_nothing_and_no_anchor_is_a_no_op(self):
        broken = lambda d, s, t, m: {"status": "error", "verdict": "not_run"}
        self.assertIsNone(anchor_cut.check_round(self.pipe, "m", self.pipe, broken))
        self.assertEqual(anchor_cut.read_ledger(self.pipe), [])
        os.remove(self.render)
        self.assertIsNone(anchor_cut.check_round(self.pipe, "m", self.pipe, self.verdict("pass", 0)))

    def test_a_change_in_the_measured_flags_of_the_same_file_is_drift(self):
        rows = [{"verdict": "pass", "blockers": 0, "flags": {"joins": 0, "text": 0}}, {"verdict": "pass", "blockers": 0, "flags": {"joins": 2, "text": 0}}]
        d = anchor_cut.drift(rows)
        self.assertTrue(d["drifted"] and "joins" in d["reasons"][0])

    def test_strips_are_in_the_shape_the_checker_validates(self):
        strips = anchor_cut.interval_strips(self.render, os.path.join(self.pipe, "s"))
        self.assertEqual([s["strip"] for s in strips], [1, 2, 3])
        self.assertTrue(all(os.path.isfile(s["file"]) and "time" in s and "label" in s for s in strips))


if __name__ == "__main__":
    result = unittest.main(exit=False, verbosity=0).result
    if result.wasSuccessful():
        print("anchor cut: all checks pass")
    sys.exit(0 if result.wasSuccessful() else 1)
