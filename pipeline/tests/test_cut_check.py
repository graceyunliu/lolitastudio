#!/usr/bin/env python3
"""AGE-461 item 6: the six-dimension cut check measures what it claims, with a time on every finding."""
import glob
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bin"))
import cut_check as cc

if not shutil.which("ffmpeg"):
    print("cut check: ffmpeg not installed, skipped")
    sys.exit(0)
FONT = next(iter(glob.glob("/usr/share/fonts/**/DejaVuSans.ttf", recursive=True) + glob.glob("/System/Library/Fonts/Helvetica.ttc")
                 + glob.glob("/usr/share/fonts/**/*.ttf", recursive=True)), None)


def make_cut(path, caption=True):
    """4 s, 24 fps: black until 0.3 s is NOT used; dark grey 0 to 1 s, bright grey 1 to 2 s (a light jump at the join), then dark.
    A white square moves from 2.0 s (the hit at frame 48); a click sounds at 2.25 s, 6 frames late."""
    vf = ("color=c=0x303030:s=540x960:r=24:d=1[a];color=c=0xd0d0d0:s=540x960:r=24:d=1[b];color=c=0x303030:s=540x960:r=24:d=2[c];"
          "[a][b][c]concat=n=3:v=1:a=0[bg];color=c=white:s=40x40:r=24:d=4[sq];"
          "[bg][sq]overlay=x='if(lt(t,2),10,10+(t-2)*90)':y=400[m]")
    last = "[m]"
    if caption and FONT:
        vf += f";[m]drawtext=fontfile={FONT}:text='HELLO WORLD':fontsize=30:fontcolor=white:borderw=2:bordercolor=black:x=(w-text_w)/2:y=190:enable='between(t,0,3)'[v]"
        last = "[v]"
    cmd = ["ffmpeg", "-v", "error", "-y", "-filter_complex", vf, "-f", "lavfi", "-i",
           "aevalsrc='if(between(t,2.25,2.275),0.8*sin(2*PI*440*t),0)':s=16000:d=4", "-map", last, "-map", "0:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", path]
    subprocess.run(cmd, check=True)


class CutCheck(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.f = os.path.join(self.tmp, "cut.mp4")
        make_cut(self.f)
        self.timeline = {"size": [540, 960], "segments": [
            {"clip": "S01_v1.mp4", "land": 0.0, "end": 1.0}, {"clip": "S02_v1.mp4", "land": 1.0, "end": 2.0}, {"clip": "S04_v1.mp4", "land": 2.0, "end": 4.0}]}
        self.shots = [{"id": "S01", "time": [0, 1]}, {"id": "S02", "time": [1, 2]}, {"id": "S03", "time": [2, 3]}, {"id": "S04", "time": [3, 5]}]

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_every_dimension_reports_and_findings_carry_a_time(self):
        edit = {"captions": [{"text": "HELLO WORLD", "start": 0.0, "end": 3.0, "y": 380, "size": 60}]}
        rep = cc.report(self.f, self.timeline, edit, self.shots, os.path.join(self.tmp, "out"))
        self.assertEqual(set(rep["dimensions"]), set(cc.DIMENSIONS))
        for d in rep["dimensions"].values():
            for f in d["findings"]:
                self.assertIsInstance(f["time"], float)
                self.assertTrue(f["change"])
        dims = rep["dimensions"]
        self.assertEqual([f["finding"].split()[0] for f in dims["story"]["findings"]], ["S03"])     # the missing shot, with where it falls
        self.assertEqual(dims["story"]["findings"][0]["time"], 2.0)
        self.assertEqual(dims["joins"]["state"], "flag")                                            # grey 48 to 208 at join 1
        self.assertAlmostEqual(dims["joins"]["findings"][0]["time"], 1.0, 1)
        self.assertTrue(rep["joins_sheets"] and os.path.isfile(rep["joins_sheets"][0]))
        sound = dims["sound_picture"]["findings"]
        self.assertEqual(len(sound), 1)
        self.assertIn("frames", sound[0]["finding"])
        self.assertIn("nothing moves", dims["opening"]["findings"][0]["finding"])                 # the square sits still for 2 s

    def test_text_read_back_and_reading_time(self):
        if not FONT or not shutil.which("tesseract"):
            self.skipTest("no font or tesseract here")
        ok = cc.text(self.f, {"captions": [{"text": "HELLO WORLD", "start": 0.0, "end": 3.0, "y": 380, "size": 60}]}, 960)
        self.assertEqual(ok["state"], "ok", ok)
        bad = cc.text(self.f, {"captions": [{"text": "GOODBYE MOON", "start": 0.0, "end": 3.0, "y": 380, "size": 60}]}, 960)
        self.assertEqual(bad["state"], "flag")
        short = cc.text(self.f, {"captions": [{"text": "这是一句很长的中文字幕要读很久才行", "start": 0.0, "end": 0.5, "y": 380, "size": 60}]}, 960)
        self.assertTrue(any("reading it takes" in f["finding"] for f in short["findings"]))

    def test_no_captions_and_no_sound_say_so(self):
        silent = os.path.join(self.tmp, "silent.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=gray:s=160x90:r=24:d=1", "-pix_fmt", "yuv420p", silent], check=True)
        rep = cc.report(silent, None, None, None, os.path.join(self.tmp, "o2"))
        self.assertEqual(rep["dimensions"]["text"]["state"], "not_run")
        self.assertEqual(rep["dimensions"]["sound_picture"]["facts"], ["no sound in this cut"])
        self.assertEqual(rep["dimensions"]["joins"]["state"], "not_run")

    def test_rhythm_flags_bursts_and_twin_holds(self):
        segs = [{"clip": f"S0{i}_v1.mp4", "land": t, "end": t + l} for i, (t, l) in enumerate([(0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (5, 3.2), (8.2, 3.3)], 1)]
        d = cc.rhythm({"segments": segs}, None)
        text = " ".join(f["finding"] for f in d["findings"])
        self.assertIn("burst", text)
        self.assertIn("two long holds", text)


if __name__ == "__main__":
    result = unittest.main(exit=False, verbosity=0).result
    if result.wasSuccessful():
        print("cut check: all checks pass")
    sys.exit(0 if result.wasSuccessful() else 1)
