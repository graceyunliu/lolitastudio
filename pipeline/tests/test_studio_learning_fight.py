"""Exercise Studio learning, screen-fight cues and approved character prompts on copies."""
import array
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "bin"), str(ROOT / "tools")]
import character_bibles
import edit_engine
import edit_learning
import edit_plan
import edit_score
import fight_wiring
import lgc
import techniques
import yaml


CARDS = {"style_leans": {"wuxia": {"prefer": ["speed_ramp"]}, "xianxia": {}}, "cards": [
    {"id": "speed_ramp", "zh": "变速", "en": "Speed ramp", "kind": "edit", "where": "edit",
     "phases": ["击中"], "anchor": "hero", "use": "Pacing"},
    {"id": "time_freeze", "zh": "定格", "en": "Freeze", "kind": "edit", "where": "edit", "use": "Hold"}]}


class StudioLearning(unittest.TestCase):
    def test_verdicts_are_idempotent_and_contribute_to_the_next_plan(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "pipeline"
            docs = root / "docs"
            docs.mkdir(parents=True)
            (docs / "HISTORY.md").write_text("|---|---|---|---|---|---|\n")
            kb = Path(tmp) / "craft"
            kb.mkdir()
            path, page = kb / "techniques.yaml", kb / "techniques.md"
            path.write_text(yaml.safe_dump(CARDS, allow_unicode=True))
            edir = root / "projects" / "film" / "edit"
            with patch.multiple(techniques, KB=str(kb), DECK=str(path), PAGE=str(page)):
                for i in range(3):
                    vote = edit_learning.record(root, edir, "film", "wuxia", {"speed_ramp": "disliked"},
                                                used={"speed_ramp"}, render="cut.mp4", note="Too busy")
                    self.assertEqual(len(vote), 1)
                saved = [json.loads(row) for row in (kb / "technique-feedback.jsonl").read_text().splitlines()]
                self.assertEqual(len(saved), 1)
                self.assertEqual(edit_learning.learned("wuxia")["cards"][0]["label"], "unsure")
                self.assertIn("Film verdicts", page.read_text())
                self.assertEqual((docs / "HISTORY.md").read_text().count("Recorded 1 editing"), 1)
                for _ in range(3):
                    edit_learning.record(root, edir, "film", "wuxia", {"speed_ramp": "disliked"}, note="Too busy")
                self.assertFalse(edit_plan.allowed(techniques.load(), "wuxia", "speed_ramp"))
                self.assertTrue(edit_plan.allowed(techniques.load(), "xianxia", "speed_ramp"))
                with self.assertRaises(ValueError):
                    edit_learning.record(root, edir, "film", "wuxia", {"missing": "liked"})
                self.assertEqual(len((edir / "feedback.jsonl").read_text().splitlines()), 4)

    def test_beat_map_cue_keeps_source_and_output_duration(self):
        with tempfile.TemporaryDirectory() as tmp:
            sdir = Path(tmp) / "structure"
            sdir.mkdir()
            beatmap = sdir / "beat-map.md"
            beatmap.write_text("| # | Shot | In | Dur | Phase | Speed (edit) | Note |\n"
                               "|---|---|---|---|---|---|---|\n"
                               "| 1 | S01 (cold open) | 0 | 1 | 击中 | freeze | |\n"
                               "| 2 | S01 | 0 | 2 | 击中 | ramp up | main peak |\n")
            cues = fight_wiring.beat_map(tmp)
            self.assertEqual(len(cues), 1)
            self.assertTrue(cues[0]["main"])
            shot = {"shot": "S01", "land": 0, "end": 2, "moves": []}
            segment = {"shot": "S01", "clip": "demo.mp4", "pieces": [[1, 3, 1]], "moves": []}
            plan = {"draft_edit": {"segments": [segment]}, "sections": [{"shots": [shot]}], "notes": []}
            fight_wiring.apply_cues(plan, cues, CARDS, "wuxia")
            self.assertEqual(segment["moves"], ["speed_ramp"])
            self.assertEqual(segment["pieces"][0][0], 1)
            self.assertEqual(segment["pieces"][-1][1], 3)
            self.assertAlmostEqual(edit_engine.montage_duration(segment, segment["pieces"]), 2, places=3)
            self.assertEqual(shot["moves"][0]["card"], "speed_ramp")
            self.assertEqual(techniques.check(CARDS)[0], [])

    def test_bibles_only_auto_insert_approved_lines_with_shot_override(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "bibles"
            folder.mkdir()
            data = {"use_in_video_prompt": True, "characters": {
                "first": {"approved": True, "master": "wardrobe", "prompt": {"en": "Blue coat"}, "state": {"en": "hood down"}},
                "second": {"approved": False, "aliases": ["extra"], "prompt": {"en": "Red coat"}}}}
            (folder / "characters.yaml").write_text(yaml.safe_dump(data))
            (Path(tmp) / "project.yaml").write_text("masters: [{id: wardrobe, approved: true}]\n")
            shot = {"motion_prompt": "The figure stops", "blocking": {"first": {}, "extra": {}},
                    "character_states": {"first": {"en": "hood up"}}}
            result = lgc.video_prompt(tmp, shot)
            self.assertIn("Blue coat. hood up", result["full"])
            self.assertNotIn("hood down", result["full"])
            self.assertNotIn("Red coat", result["full"])
            self.assertEqual(len(result["character_bible"]["lines"]), 2)
            self.assertEqual(character_bibles.absent(tmp, [shot]), [])
            plain = lgc.story_rubric({"project": {"format": "music_video"}})[1]
            fight = lgc.story_rubric({"project": {"format": "music_video", "modules": ["fight"]}})[1]
            fight_only = lgc.story_rubric({"project": {"format": "fight", "modules": ["fight"]}})[1]
            self.assertNotIn("fight_music", [q["id"] for q in plain["questions"]])
            self.assertIn("fight_music", [q["id"] for q in fight["questions"]])
            self.assertEqual({q["id"] for q in fight_only["questions"]},
                             {"fight_readability", "fight_phrasing", "fight_music", "fight_hold"})

    def test_multi_part_beat_map_respects_shot_timing_and_effect_budget(self):
        def draft():
            shot = {"shot": "S04", "land": 9, "end": 12, "moves": []}
            segment = {"shot": "S04", "clip": "demo.mp4", "pieces": [[1, 4, 1]], "moves": []}
            plan = {"draft_edit": {"fps": 30, "segments": [segment]},
                    "sections": [{"shots": [shot]}], "notes": []}
            return plan, shot, segment

        cues = [{"shot": "S04", "start": start, "duration": duration, "phase": phase, "speed": speed}
                for start, duration, phase, speed in (
                    (9, .5, "攻", "ramp up"), (9.5, 1, "击中", "slow-mo"), (10.5, 1.5, "亮相", "normal"),
                )]
        plan, shot, segment = draft()
        fight_wiring.apply_cues(plan, cues, CARDS, "wuxia")
        self.assertEqual(segment["moves"], ["speed_ramp"])
        self.assertEqual(segment["pieces"][-1], [2.5, 4, 1])
        for count, output_time in [(2, .5), (4, 1.5), (5, 3)]:
            self.assertAlmostEqual(edit_engine.montage_duration(segment, segment["pieces"][:count]), output_time)
        self.assertEqual(shot["moves"][0]["card"], "speed_ramp")

        plan, shot, segment = draft()
        freeze_cues = [dict(cues[0], speed="normal"), dict(cues[1], speed="freeze"), cues[2]]
        fight_wiring.apply_cues(plan, freeze_cues, CARDS, "wuxia")
        self.assertEqual(segment["moves"], ["time_freeze"])
        self.assertEqual(segment["pieces"][0], [1, 1.5, 1])
        self.assertEqual(segment["pieces"][-1], [2.5, 4, 1])
        self.assertGreater(segment["freeze"]["at"], .5)
        self.assertLess(segment["freeze"]["at"] + segment["freeze"]["dur"], 1.5)
        self.assertAlmostEqual(edit_engine.montage_duration(segment, segment["pieces"]), 3)

        plan, shot, segment = draft()
        cold_open = dict(cues[1], start=0, duration=1)
        combined = [cold_open, cues[0], *freeze_cues[1:]]
        fight_wiring.apply_cues(plan, combined, CARDS, "wuxia")
        self.assertEqual(segment["moves"], ["speed_ramp", "time_freeze"])
        self.assertAlmostEqual(sum((b-a)/speed for a, b, speed in segment["pieces"][:2]), .5)
        self.assertAlmostEqual(edit_engine.montage_duration(segment, segment["pieces"], 30), 3)
        score = edit_score.score(plan["draft_edit"], {"fps": 30, "segments": []}, plan, 3, {})
        self.assertEqual(next(row for row in score if row["name"] == "Effect budget")["state"], "pass")

        plan, shot, segment = draft()
        plan["draft_edit"]["keep_sound"] = True
        fight_wiring.apply_cues(plan, freeze_cues, CARDS, "wuxia")
        self.assertTrue(segment["freeze"]["keep_sound"])

        for reason in ("retimed", "overlapping rows", "transition", "budget spent", "avoid list"):
            with self.subTest(reason=reason):
                plan, shot, segment = draft()
                test_cues = [dict(cue) for cue in cues]
                deck = CARDS
                if reason == "retimed":
                    shot.update(land=8, end=11)
                if reason == "overlapping rows":
                    test_cues[1]["start"] = 9.4
                if reason == "transition":
                    segment["xfade_in"] = .1
                if reason == "budget spent":
                    shot["moves"] = [{"card": "time_freeze", "by": "rule"}]
                if reason == "avoid list":
                    deck = {**CARDS, "style_leans": {"wuxia": {"avoid": ["speed_ramp"]}}}
                fight_wiring.apply_cues(plan, test_cues, deck, "wuxia")
                self.assertEqual(segment["pieces"], [[1, 4, 1]])
                self.assertIn("Fight beat: 攻, 击中, 亮相", segment["note"])
                self.assertEqual(any("differs from this cut on S04" in note for note in plan["notes"]),
                                 reason == "retimed")

    def test_fight_freeze_keeps_the_song_and_resumes_source_sound(self):
        with tempfile.TemporaryDirectory() as folder:
            source, song, output = (str(Path(folder) / name) for name in ("clip.mp4", "song.wav", "mix.mp4"))
            ff = ["ffmpeg", "-v", "error", "-y"]
            subprocess.run(ff + ["-f", "lavfi", "-i", "testsrc2=size=96x64:rate=30:duration=3",
                                 "-f", "lavfi", "-i", "sine=frequency=880:duration=3", "-pix_fmt", "yuv420p", source],
                           check=True)
            subprocess.run(ff + ["-f", "lavfi", "-i", "sine=frequency=220:duration=3", song], check=True)
            shot = {"shot": "S09", "land": 0, "end": 3, "moves": []}
            segment = {"shot": "S09", "clip": "clip.mp4", "pieces": [[0, 3, 1]], "moves": []}
            edit = {"base": "montage", "size": [96, 64], "fps": 30, "keep_sound": True, "audio": song,
                    "segments": [segment]}
            plan = {"draft_edit": edit, "sections": [{"shots": [shot]}], "notes": []}
            cues = [{"shot": "S09", "start": 0, "duration": 1.4, "phase": "攻", "speed": "ramp down"},
                    {"shot": "S09", "start": 1.4, "duration": 1.6, "phase": "击中", "speed": "freeze"}]
            fight_wiring.apply_cues(plan, cues, CARDS, "wuxia")
            hold = segment["freeze"]
            mapping = edit_engine.render(edit, folder, output, str(Path(folder) / "work"))
            self.assertEqual(mapping["length"], 3)
            video = subprocess.check_output(ff + ["-i", output, "-map", "0:v", "-f", "framehash", "-"])
            self.assertEqual(sum(not line.startswith(b"#") for line in video.splitlines()), 90)
            samples = array.array("f", subprocess.check_output(ff + [
                "-i", output, "-vn", "-ac", "1", "-ar", "48000", "-f", "f32le", "-"
            ]))

            def level(freq, start):
                offset = round(start * 48000)
                values = samples[offset:offset + 4800]
                angle = 2 * math.pi * freq / 48000
                return math.hypot(sum(v * math.cos(i * angle) for i, v in enumerate(values)),
                                  sum(v * math.sin(i * angle) for i, v in enumerate(values))) / len(values)

            silent = level(880, hold["at"] + .07)
            self.assertGreater(level(880, hold["at"] - .18), max(silent * 4, .005))
            self.assertGreater(level(880, hold["at"] + hold["dur"] + .07), max(silent * 4, .005))
            self.assertGreater(level(220, hold["at"] + .07), .005)


if __name__ == "__main__":
    unittest.main()
