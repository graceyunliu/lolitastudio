#!/usr/bin/env python3
"""AGE-461: the evidence the take check needs (three frames, dense strips, scene light row, sound) and the cause on every reject."""
import csv
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave

import numpy as np
import yaml

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bin"))
import capability_runner as runner
import take_evidence as te
import task_pack

if not shutil.which("ffmpeg"):
    print("take evidence: ffmpeg not installed, skipped")
    sys.exit(0)
import cv2


def make_clip(path, jump_at=24, with_sound=True, frames=72, color=60):
    """3 s at 24 fps: a white square drifts, then jumps at `jump_at`; sound clicks at 1.0 s (the jump) and 2.0 s (nothing happens)."""
    raw = path + ".raw.mp4"
    w = cv2.VideoWriter(raw, cv2.VideoWriter_fourcc(*"mp4v"), 24, (320, 180))
    for i in range(frames):
        f = np.full((180, 320, 3), color, np.uint8)
        x = 10 + (i * 3 if i < jump_at else 200)
        cv2.rectangle(f, (x, 60), (x + 40, 100), (255, 255, 255), -1)
        w.write(f)
    w.release()
    if not with_sound:
        os.replace(raw, path)
        return
    sr = 16000
    a = np.zeros(sr * 3, np.float32)
    for t in (1.0, 2.0):
        a[int(t * sr):int(t * sr) + 400] = 0.8 * np.sin(np.arange(400) * 0.5)
    wav = path + ".wav"
    wf = wave.open(wav, "wb")
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes((a * 32767).astype(np.int16).tobytes()); wf.close()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-shortest", path], check=True)


class TakeEvidence(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.clip = os.path.join(self.tmp, "G01_v1.mp4")
        make_clip(self.clip)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_three_frame_sheet_names_missing_references(self):
        out = te.three_frame_sheet(self.clip, os.path.join(self.tmp, "three.jpg"), None, None)
        self.assertTrue(os.path.isfile(out["file"]))
        self.assertEqual(out["missing_references"], ["approved start still", "planned end"])
        self.assertAlmostEqual(out["times"]["middle"], 1.5, 2)
        still = os.path.join(self.tmp, "start.png")
        cv2.imwrite(still, np.full((180, 320, 3), 90, np.uint8))
        out = te.three_frame_sheet(self.clip, os.path.join(self.tmp, "three2.jpg"), still, still, "next shot start still")
        self.assertEqual(out["missing_references"], [])

    def test_moments_merge_and_stay_in_the_take(self):
        self.assertEqual(te.moments(3.0, [0, 1.0, 1.2, 2.0, 9.0], [1.0]), [0.0, 1.0, 2.0])
        self.assertEqual(len(te.moments(30.0, list(range(30)), [], cap=4)), 4)

    def test_dense_strip_is_on_the_8fps_grid_with_a_motion_crop(self):
        out = te.dense_strip(self.clip, 1.0, os.path.join(self.tmp, "dense.jpg"))
        self.assertTrue(os.path.isfile(out["file"]))
        self.assertAlmostEqual(out["from"] * 8, round(out["from"] * 8), 6)      # a cited time is a time on the strip
        self.assertIsNotNone(out["contact"])
        self.assertIsNone(out["face"])                                           # a white square is not a face

    def test_light_row_needs_two_takes_and_shows_the_sun(self):
        other = os.path.join(self.tmp, "S02_v1.mp4")
        make_clip(other, with_sound=False, color=140)
        self.assertIsNone(te.light_row([("a", self.clip)], os.path.join(self.tmp, "l1.jpg")))
        out = te.light_row([("a", self.clip), ("b", other)], os.path.join(self.tmp, "l2.jpg"), te.sun_text({"sun": {"azimuth": 120, "elevation": "low"}}))
        self.assertEqual(out["takes"], 2)
        self.assertEqual(te.sun_text({"sun": {"azimuth": 120, "elevation": "low"}}), "azimuth 120, elevation low")
        self.assertEqual(te.sun_text({}), "")

    def test_sound_onsets_align_to_frames_and_flag_sound_with_no_visible_cause(self):
        ev = te.audio_evidence(self.clip)
        self.assertTrue(ev["sound"])
        self.assertEqual([o["frame"] for o in ev["onsets"]], [24, 48])
        self.assertEqual(ev["unexplained"], [1.98])                              # the click at 2.0 s: nothing on screen moves
        self.assertIn("NO VISIBLE CAUSE", "\n".join(te.audio_lines(ev)))

    def test_a_take_without_sound_says_so(self):
        silent = os.path.join(self.tmp, "G02_v1.mp4")
        make_clip(silent, with_sound=False)
        ev = te.audio_evidence(silent)
        self.assertFalse(ev["sound"])
        self.assertEqual(te.audio_lines(ev), ["no sound in this take"])

    def test_the_evidence_pack_for_a_real_project_folder(self):
        d = os.path.join(self.tmp, "proj")
        clips = os.path.join(d, "media", "clips")
        os.makedirs(clips)
        shutil.copy(self.clip, clips)
        make_clip(os.path.join(clips, "S02_v1.mp4"), with_sound=False, color=120)
        with open(os.path.join(d, "shots.yaml"), "w") as fh:
            yaml.safe_dump({"shots": [{"id": "S01", "scene": "A", "time": [0, 2]}, {"id": "S02", "scene": "A", "time": [2, 3]}]}, fh)
        with open(os.path.join(d, "scenes.yaml"), "w") as fh:
            yaml.safe_dump({"scenes": [{"id": "A", "sun": {"azimuth": 90}}]}, fh)
        group = {"id": "G01", "shots": ["S01"]}
        task_dir = os.path.join(self.tmp, "task")
        os.makedirs(task_dir)
        pack = runner.take_evidence_pack(d, group, os.path.join(clips, "G01_v1.mp4"), task_dir)
        kinds = [what.split(":")[0].split(" around")[0] for _p, what in pack["images"]]
        self.assertTrue(kinds[0].startswith("three-frame sheet"), kinds)         # the first image the reviewer opens
        self.assertTrue(any(k.startswith("dense strip") for k in kinds), kinds)
        self.assertTrue(pack["audio"]["sound"])
        self.assertTrue(any("NO VISIBLE CAUSE" in l for l in pack["lines"]))
        self.assertTrue(any("approved start still" in l for l in pack["lines"]))   # a missing reference is said, not hidden


class RejectCause(unittest.TestCase):
    def test_a_beat_reject_with_a_cause_lands_in_takes_csv_and_unknown_causes_are_refused(self):
        from unittest.mock import patch
        import ui
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "takes.csv"), "w", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh)
                w.writerow(["date", "shot", "type", "keeper", "failure_reasons", "file", "version"])
                w.writerow(["x", "G01", "video", "candidate", "", "G01_v1.mp4", ""])
            load = ("fixture", {"_version": "v1"}, [], {}, [], {})
            with patch.object(ui.lgc, "load", return_value=(d,) + load[1:]), patch.object(ui, "_review_write"), \
                 patch.object(ui.lgc, "_review", return_value={}):
                bad = ui.beat_review("fixture", {"beat": "G01", "action": "reject", "file": "G01_v1.mp4", "reason": "x", "cause_kind": "nope"})
                self.assertFalse(bad["ok"])
                ui.beat_review("fixture", {"beat": "G01", "action": "reject", "file": "G01_v1.mp4", "reason": "she said fights, not steps", "cause_kind": "prompt_abstract"})
            row = next(csv.DictReader(open(os.path.join(d, "takes.csv"), encoding="utf-8")))
            self.assertEqual(row["keeper"], "no")
            self.assertEqual(row["failure_reasons"], "prompt_abstract: she said fights, not steps")
            self.assertEqual(task_pack.past_causes(d, {"id": "G01", "shots": []})[0]["cause"], "prompt_abstract")


class Causes(unittest.TestCase):
    def test_revise_and_reject_need_a_cause(self):
        for rec in ("revise", "reject"):
            self.assertIn("without a cause", runner.take_cause_problem({"recommendation": rec, "cause": "none"}))
            self.assertIn("without a cause", runner.take_cause_problem({"recommendation": rec}))
            self.assertEqual(runner.take_cause_problem({"recommendation": rec, "cause": "model_limit"}), "")
        self.assertEqual(runner.take_cause_problem({"recommendation": "keep", "cause": "none"}), "")
        self.assertEqual(set(runner.TAKE_CAUSES), set(task_pack.CAUSES))
        schema = runner.VIDEO_REVIEW_SCHEMA["properties"]["cause"]["enum"]
        self.assertEqual(set(schema), set(runner.TAKE_CAUSES) | {"none"})

    def test_past_causes_come_from_takes_csv_and_this_group_first(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "takes.csv"), "w", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh)
                w.writerow(["date", "shot", "type", "keeper", "failure_reasons", "file"])
                w.writerow(["x", "G01", "video", "no", "prompt_abstract: said 'fights' not steps", "G01_v1.mp4"])
                w.writerow(["x", "G02", "video", "no", "model_limit: 5 people", "G02_v1.mp4"])
                w.writerow(["x", "G02", "video", "no", "just a plain old note", "G02_v2.mp4"])
                w.writerow(["x", "G02", "video", "yes", "", "G02_v3.mp4"])
            rows = task_pack.past_causes(d, {"id": "G02", "shots": ["S05"]})
            self.assertEqual([r["cause"] for r in rows], ["model_limit", "prompt_abstract"])
            self.assertTrue(rows[0]["this_group"] and not rows[1]["this_group"])
            self.assertIn("model limit", rows[0]["meaning"])


if __name__ == "__main__":
    result = unittest.main(exit=False, verbosity=0).result
    if result.wasSuccessful():
        print("take evidence: all checks pass")
    sys.exit(0 if result.wasSuccessful() else 1)
