"""Offline regressions for the 震撼 editing recipe."""
import array
import json
import statistics
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bin"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import edit_engine
import edit_plan
import edit_score
import measure


class ImpactMeasurement(unittest.TestCase):
    def test_keeps_strongest_nearby_hit_and_ignores_cuts_and_dark_spikes(self):
        rows = [{"t": i / 10, "change": 3, "luma": 90} for i in range(40)]
        for i, change, luma in ((9, 17, 105), (11, 30, 118), (19, 19, 108),
                                (24, 40, 125), (27, 13, 96), (34, 35, 60)):
            rows[i].update(change=change, luma=luma)
        self.assertEqual(measure.impact_candidates(rows, jumps=[2.4]), [
            {"t": 1.1, "strength": 3},
            {"t": 1.9, "strength": 2},
            {"t": 2.7, "strength": 1},
        ])
        self.assertEqual(measure.impact_candidates(rows[:4], []), [])

    def test_cache_refreshes_an_older_measurement_once(self):
        with tempfile.TemporaryDirectory() as folder:
            edit = Path(folder)
            clip = edit / "fixture.mp4"
            clip.write_bytes(b"fixture")
            stat = clip.stat()
            Path(measure.cache_file(edit)).write_text(json.dumps({
                "measure_version": measure.VERSION - 1,
                "clips": {clip.name: {"size_bytes": stat.st_size, "mtime": int(stat.st_mtime)}},
            }), encoding="utf-8")
            fresh = {"hits": [{"t": 1.1, "strength": 3}], "first": [], "last": []}
            with patch.object(measure, "measure_clip", return_value=fresh) as scan:
                updated, count = measure.measure_clips(edit, [clip])
                self.assertEqual(count, 1)
                self.assertEqual(updated["clips"][clip.name]["hits"], fresh["hits"])
                self.assertEqual(measure.measure_clips(edit, [clip])[1], 0)
                scan.assert_called_once()


class ImpactLook(unittest.TestCase):
    def test_montage_defaults_to_source_size_and_rejects_unknown_hit_effects(self):
        edit = {"base": "montage", "segments": [{"clip": "source.mp4"}]}
        self.assertEqual(edit_engine.output_size(edit, [{"w": 720, "h": 1280}], False), (720, 1280))
        self.assertEqual(edit_engine.output_size(edit, [{"w": 720, "h": 1280}], True), (360, 640))
        self.assertEqual(edit_engine.output_size({**edit, "size": [540, 960]}, [{"w": 720, "h": 1280}], False), (540, 960))
        edit["segments"][0]["skip_hit_effects"] = ["flash"]
        with self.assertRaisesRegex(edit_engine.RenderError, "unknown skip_hit_effects: flash"):
            edit_engine.resolve(edit)

    def test_shared_two_pass_loudness_hits_streaming_target(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "quiet.mp4"
            output = Path(folder) / "normalized.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=size=160x90:duration=3",
                            "-f", "lavfi", "-i", "sine=frequency=440:duration=3", "-filter:a", "volume=0.03",
                            "-c:v", "libx264", "-c:a", "aac", "-shortest", str(source)], check=True)
            edit_engine._normalize_loudness(str(source), str(output))
            measured = subprocess.run(["ffmpeg", "-v", "info", "-i", str(output), "-af",
                                       "loudnorm=I=-14:TP=-2:LRA=11:print_format=json", "-f", "null", "-"],
                                      capture_output=True, text=True, check=True).stderr
            value = float(measured.rsplit('"input_i" : "', 1)[1].split('"', 1)[0])
            self.assertAlmostEqual(value, -14, delta=0.6)

    def test_hit_sound_names_and_freeze_song_duck_are_explicit(self):
        for sound in ("whoosh", "clash", "thud", "none"):
            edit_engine.resolve({"segments": [{"hit_sound": sound}]})
        with self.assertRaisesRegex(edit_engine.RenderError, "unknown hit_sound boom"):
            edit_engine.resolve({"segments": [{"hit_sound": "boom"}]})
        edit = {"audio": "music.wav", "segments": [
            {"freeze": {"at": 0.5, "dur": 0.75, "duck_song": True}},
            {"xfade_in": 0.2},
        ]}
        command, _ = edit_engine.montage_join(edit, ["a.mp4", "b.mp4"], [2, 2], "out.mp4", 30, False,
                                               base_dir=".", sound=True, W=160, H=90)
        graph = command[command.index("-filter_complex") + 1]
        self.assertIn("between(t\\,0.5000\\,1.2500)", graph)

    def test_impact_replaces_still_time_only_when_clean_source_can_fill_it(self):
        original = [[0.0, 3.0, 1.0]]
        dead = [[1.0, 2.5]]
        pieces = edit_plan._impact_speed(original, [(0.0, 4.0)], dead)
        self.assertEqual(pieces[0], [0, 1, 1])
        self.assertEqual(pieces[1], [1, 2.5, 1.45])
        self.assertGreater(pieces[-1][1], 3)
        self.assertAlmostEqual(sum((end - start) / speed for start, end, speed in pieces), 3, places=5)
        self.assertIs(edit_plan._impact_speed(original, [(0, 3)], dead), original)

    def test_plan_uses_measured_hits_and_respects_style_avoid(self):
        shots = [{"id": "S01", "seconds": 3, "emotion": "震撼", "beat": "The reveal"}]
        material = [{"clip": "source.mp4", "shot": "S01", "duration": 3}]
        measures = {"clips": {"source.mp4": {"hits": [{"t": 1, "strength": 3}]}}}

        def plan(deck):
            return edit_plan.draft("fixture", "Fixture", "", shots, material, measures, [], None, "",
                                   deck, "wuxia")

        full = plan({})
        self.assertEqual(full["draft_edit"]["grade"]["look"], "film_hard")
        rendered = edit_engine.timeline(full["draft_edit"], ".")
        self.assertEqual(rendered["length"], 3)
        self.assertIn({"key": "impact_frame", "t": 1.0}, rendered["segments"][0]["effects"])
        scores = edit_score.score(full["draft_edit"], rendered, full, 3, {"rows": [["PASS"]]})
        self.assertEqual(next(row["state"] for row in scores if row["name"] == "Effect budget"), "pass")
        limited = plan({"style_leans": {"wuxia": {"avoid": ["impact_frame", "hit_stop", "film_grain"]}}})
        segment = limited["draft_edit"]["segments"][0]
        self.assertEqual(segment["skip_hit_effects"], ["impact_frame", "hit_stop"])
        timeline = edit_engine.timeline(limited["draft_edit"], ".")
        self.assertEqual(timeline["length"], 3)
        self.assertNotIn("impact_frame", [event["key"] for event in timeline["segments"][0]["effects"]])
        self.assertNotIn("look", limited["draft_edit"]["grade"])
        self.assertTrue(edit_plan.read_feeling({"a": "quiet", "b": "震撼"})["conflict"])

    def test_hit_stops_fit_inside_the_next_planned_cut(self):
        cut = {"base": "montage", "fps": 24, "end_t": 4,
               "segments": [{"clip": "source.mp4", "out": 4, "land_t": 0, "fit": "last_piece",
                             "hits": [{"at": 1, "strength": 3}, {"at": 2, "strength": 2}]}]}
        segment = edit_engine.resolve(cut)["segments"][0]
        self.assertEqual(segment["pieces"], [[0.0, 3.875, 1.0]])
        self.assertEqual(edit_engine.montage_duration(segment, segment["pieces"], 24), 4)

    def test_film_hard_increases_picture_contrast_without_changing_duration(self):
        def ffmpeg(*args):
            return subprocess.check_output(["ffmpeg", "-v", "error", *args])

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "source.mp4"
            ffmpeg("-f", "lavfi", "-i", "nullsrc=size=160x90:rate=30:duration=1",
                   "-vf", "geq=lum='45+160*X/W':cb=128:cr=128", "-c:v", "libx264", str(source))
            contrasts = []
            for look in ("original", "film_hard"):
                cut = {"base": "montage", "size": [160, 90], "fps": 30, "fade_out_s": .1,
                       "grade": {"contrast": 1.0}, "segments": [{"clip": source.name, "out": 1}]}
                if look == "film_hard":
                    cut["grade"].update(look=look, grain=9)
                out = root / f"{look}.mp4"
                result = edit_engine.render(cut, folder, str(out), str(root / "work"))
                raw = ffmpeg("-i", str(out), "-f", "rawvideo", "-pix_fmt", "gray", "-")
                frame_size = 160 * 90
                self.assertEqual(result["length"], 1)
                self.assertEqual(len(raw), 30 * frame_size)
                contrasts.append(statistics.pstdev(raw[:frame_size]))
            self.assertGreater(contrasts[1], contrasts[0] + 5)

    def test_impact_frames_and_holds_keep_the_render_and_timeline_in_sync(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "source.mp4"
            out = root / "hits.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                            "color=c=black:size=160x90:rate=24:duration=4",
                            "-f", "lavfi", "-i",
                            "aevalsrc='0.2*sin(2*PI*700*t)*between(t,3,3.1)':s=44100:d=4",
                            "-c:v", "libx264", str(source)], check=True)
            cut = {"base": "montage", "size": [160, 90], "fps": 24, "fade_out_s": .1, "keep_sound": True,
                   "segments": [{"clip": source.name, "out": 4,
                                 "hits": [{"at": 1, "strength": 3}, {"at": 2, "strength": 2}]}]}
            result = edit_engine.render(cut, folder, str(out), str(root / "work"))
            timeline = edit_engine.timeline(cut, folder)
            self.assertEqual(result["segments"], timeline["segments"])
            self.assertEqual(timeline["length"], 4.125)
            self.assertEqual(timeline["segments"][0]["effects"], [
                {"key": "impact_frame", "t": 1.0}, {"key": "impact_frame", "t": 2.083},
            ])
            raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(out),
                                           "-f", "rawvideo", "-pix_fmt", "gray", "-"])
            frame_size = 160 * 90
            self.assertEqual(len(raw), 99 * frame_size)
            luma = [statistics.mean(raw[i:i + frame_size]) for i in range(0, len(raw), frame_size)]
            for at in (24, 50):
                self.assertGreater(luma[at], max(luma[at - 1], luma[at + 1]) + 60)
                self.assertGreater(luma[at + 1], luma[at + 2] + 15)
            self.assertLess(luma[48], 10)
            audio = array.array("f", subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(out), "-vn",
                                                              "-ac", "1", "-ar", "44100", "-f", "f32le", "-"]))
            for hit in (1, 50 / 24):
                center, frame = round(hit * 44100), 44100 // 24
                nearby = range(center - frame, center + 3 * frame)
                peak = max(nearby, key=lambda i: abs(audio[i]))
                self.assertLess(abs(peak - center), frame)
                self.assertGreater(abs(audio[peak]), .1)
                self.assertLess(max(map(abs, audio[center - 3 * frame:center - frame])), .03)
            self.assertLess(max(map(abs, audio[round(3 * 44100):round(3.1 * 44100)])), .03)
            self.assertGreater(max(map(abs, audio[round(3.15 * 44100):round(3.2 * 44100)])), .1)
            cut["segments"][0]["hits"][0]["at"] = 0
            opening = edit_engine.timeline(cut, folder)
            rows = edit_score.score(cut, opening, {}, opening["length"], {"rows": [["PASS"]]})
            self.assertEqual(next(row["state"] for row in rows if row["name"] == "Opening flash"), "fail")


if __name__ == "__main__":
    unittest.main()
