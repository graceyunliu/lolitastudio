#!/usr/bin/env python3
"""The maker never grades its own cut or take, and every verdict cites visible evidence."""
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bin"))
import capability_runner
import edit_review
import room
import ui


class IndependentCheckerTest(unittest.TestCase):
    def test_cut_checker_opens_frames_and_cites_them(self):
        with tempfile.TemporaryDirectory() as tmp:
            frames = []
            for number, time in ((1, 1.0), (2, 2.0)):
                path = os.path.join(tmp, f"strip-{number}.jpg")
                open(path, "wb").close()
                frames.append({"strip": number, "time": time, "file": path, "label": "join"})
            reply = {"status": "ok", "artifact": {"verdict": "pass", "summary": "Readable", "blockers": [],
                     "evidence": [{"strip": 1, "time": 1.0, "observation": "Join remains readable."}]},
                     "meta": {"tool_evidence": [{"tool": "Read", "path": row["file"], "ok": True} for row in frames]}}
            with patch.object(room, "call_seat", return_value=reply):
                result = edit_review.independent_cut_check(tmp, frames, {"length": 3, "segments": []}, "studio_edit_engine")
            self.assertEqual(result["verdict"], "pass")
            self.assertTrue(result["independent"])
            self.assertNotEqual(result["maker"], result["reviewer"])

    def test_cut_checker_fails_closed_without_reads(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "strip.jpg")
            open(path, "wb").close()
            reply = {"status": "ok", "artifact": {"verdict": "pass", "summary": "Fine", "blockers": [],
                     "evidence": [{"strip": 1, "time": 1.0, "observation": "Fine"}]}, "meta": {"tool_evidence": []}}
            with patch.object(room, "call_seat", return_value=reply):
                result = edit_review.independent_cut_check(tmp, [{"strip": 1, "time": 1.0, "file": path}], {}, "editor")
            self.assertEqual(result["status"], "error")

    def test_cut_gate_requires_checker_when_declared(self):
        base = {"approved": True, "check": {"fails": 0, "rows": [{"name": "duration"}]}, "review": {"status": "done", "checks": {
            "pacing": "pass", "story_order": "pass", "music_fit": "pass", "continuity": "pass"}},
            "checker_required": True}
        self.assertFalse(edit_review.cut_gates(base)["passed"])
        base["checker"] = {"status": "done", "verdict": "pass", "independent": True,
                           "maker": "studio_edit_engine", "reviewer": "independent_checker"}
        self.assertTrue(edit_review.cut_gates(base)["passed"])
        base["checker"].update(maker="independent_checker")
        self.assertFalse(edit_review.cut_gates(base)["passed"])

    def test_take_checker_requires_other_agent_and_timestamp(self):
        record = capability_runner.take_checker_record(
            {"evidence": [{"time": 2.5, "observation": "Identity stays stable."}]}, 5.0, 2, "generator:dreamina-web")
        self.assertTrue(record["independent"])
        with self.assertRaises(Exception):
            capability_runner.take_checker_record({"evidence": []}, 5.0, 2, "generator:api")
        with self.assertRaises(Exception):
            capability_runner.take_checker_record(
                {"evidence": [{"time": 1, "observation": "x"}]}, 5.0, 2, maker="same", reviewer="same")
        with self.assertRaises(Exception):
            capability_runner.take_checker_record(
                {"evidence": [{"time": .123, "observation": "off grid"}]}, 5.0, 2, "generator:api")
        with self.assertRaises(Exception):
            capability_runner.take_checker_record(
                {"evidence": [{"time": 5.0, "observation": "nonexistent EOF frame"}]}, 5.0, 2, "generator:api")

    def test_frame_sheets_must_cover_the_whole_take(self):
        full = [{"start": 0, "end": 6}, {"start": 6, "end": 10}]
        self.assertTrue(capability_runner.complete_frame_sheets(full, 10, 2))
        self.assertFalse(capability_runner.complete_frame_sheets(full[:1], 10, 2))
        self.assertFalse(capability_runner.complete_frame_sheets([full[1], full[0]], 10, 2))

    def test_take_cannot_be_kept_before_valid_review(self):
        with patch.object(ui.lgc, "load", return_value=("/tmp/project", {"_version": "v1"}, [], {}, [], {})), \
             patch.object(ui, "_take_reviews", return_value={}), patch.object(ui, "_review_write") as write:
            result = ui.beat_review("fixture", {"beat": "G01", "action": "keep", "file": "G01_v1.mp4"})
        self.assertFalse(result["ok"])
        write.assert_not_called()

    def test_take_checker_requires_recorded_maker(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(Exception):
                capability_runner.take_maker(tmp, "G01_v1.mp4")
            with open(os.path.join(tmp, "takes.csv"), "w", encoding="utf-8") as source:
                source.write("file,tool\nother.mp4,dreamina-web\n")
            with self.assertRaises(Exception):
                capability_runner.take_maker(tmp, "G01_v1.mp4")


if __name__ == "__main__":
    unittest.main()
