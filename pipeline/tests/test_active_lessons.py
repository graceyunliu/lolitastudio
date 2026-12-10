"""Rules in play follow the project and the shots still in production."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bin"))
import lgc


def ids(project=None, shots=(), phase="plan"):
    return {lesson["id"] for lesson, _ in lgc.active_lessons({"project": project or {}}, shots, phase)}


class LessonTriggers(unittest.TestCase):
    def test_vertical_rules_keep_their_phases(self):
        for phase, expected in (
            ("plan", {"L004", "L023", "L053"}),
            ("release", {"L004", "L006"}),
            ("stills", {"L004", "L064"}),
        ):
            vertical_rules = {"L004", "L006", "L023", "L053", "L064"}
            self.assertEqual(ids({"aspect_ratio": "9:16"}, phase=phase) & vertical_rules, expected)
            self.assertFalse(ids({"aspect_ratio": "16:9"}, phase=phase) & vertical_rules)

    def test_people_in_blocking_or_emotion(self):
        for field in ("blocking", "emotion"):
            shot = {"id": "S01", field: {"Grace": {}}}
            self.assertIn("L020", ids(shots=[shot]))
            self.assertTrue({"L032", "L079"} <= ids(shots=[shot], phase="produce"))
            self.assertNotIn("L020", ids(shots=[shot], phase="produce"))
            for status in ("cut", "keeper"):
                self.assertNotIn("L020", ids(shots=[dict(shot, status=status)]))
        self.assertNotIn("L020", ids(shots=[{"id": "S01", "emotion": "Quiet"}]))

    def test_project_video_model_works_before_shot_planning(self):
        seedance = {"video_model": "seedance_dreamina"}
        self.assertIn("L076", ids(seedance))
        self.assertIn("L082", ids(seedance, phase="produce"))
        self.assertNotIn("L076", ids(seedance, phase="produce"))
        shot = {"id": "S01", "model": "seedance25"}
        self.assertNotIn("L076", ids({"video_model": "wan3"}, [shot]))

    def test_routing_uses_effective_shot_model(self):
        shot = {"id": "S01", "tier": "C", "model": "wan3"}
        seedance = {"video_model": "seedance_dreamina"}
        self.assertNotIn("L025", ids(seedance, [shot]))
        self.assertIn("L025", ids(seedance, [dict(shot, model_by="Grace")]))
        self.assertIn("L025", ids({"video_model": "kling4"}, [{"id": "S01", "tier": "C"}]))
        self.assertNotIn("L025", ids({"video_model": "wan3"}, [{"id": "S01", "tier": "A"}]))

    def test_period_ornaments_use_historical_module(self):
        self.assertNotIn("L013", ids({"modules": ["character_continuity"]}))
        self.assertIn("L013", ids({"modules": ["historical", "character_continuity"]}))

    def test_reference_route_and_stills_model(self):
        self.assertIn("L018", ids({"reference_route": "chatgpt"}, phase="continuity"))
        self.assertNotIn("L018", ids({"reference_route": "chatgpt"}))
        self.assertNotIn("L018", ids(phase="continuity"))
        self.assertIn("L019", ids({"still_model": "cloudflare_flux2dev"}))
        self.assertNotIn("L019", ids({"still_model": "atlas_flare"}))

    def test_universe_membership_and_new_universe_are_distinct(self):
        existing = {"universe": "world"}
        self.assertIn("L027", ids(existing))
        self.assertNotIn("L024", ids(existing, phase="continuity"))
        self.assertNotIn("L027", ids({"universe": None}))
        new = dict(existing, new_universe=True)
        self.assertIn("L024", ids(new, phase="continuity"))
        self.assertNotIn("L024", ids(new))

    def test_end_frame_advice_only_when_an_end_is_planned(self):
        shot = {"id": "S01", "tier": "C", "camera_move": "push_in"}
        self.assertNotIn("L008", ids(shots=[shot]))
        self.assertNotIn("L008", ids(shots=[dict(shot, end_frame="none: CUT")]))
        self.assertIn("L008", ids(shots=[dict(shot, end_frame="A hand on the door")]))

    def test_held_people_trigger_uses_blocking_independently_of_camera(self):
        shot = {"id": "S01", "camera_move": "push_in"}
        self.assertNotIn("L026", ids(shots=[shot]))
        self.assertNotIn("L026", ids(shots=[dict(shot, emotion={"Grace": "quiet"})]))
        self.assertNotIn("L026", ids(shots=[dict(shot, blocking={"Grace": {}})]))
        self.assertIn("L026", ids(shots=[dict(shot, blocking={"Grace": {"at": "a"}})]))
        held = {"Grace": {"start": "a", "end": "a"}}
        self.assertIn("L026", ids(shots=[dict(shot, blocking=held)]))
        self.assertNotIn("L026", ids(shots=[dict(shot, blocking=held, emotion={"Other": "quiet"})]))
        moving = dict(held, Other={"start": "b", "end": "c"})
        self.assertNotIn("L026", ids(shots=[dict(shot, blocking=moving, camera_move="static")]))
        self.assertEqual(lgc.shot_people_motion(dict(shot, blocking=moving)), "moving")

    def test_camera_motion_uses_known_declared_moves(self):
        lessons = [{"id": kind, "trigger": {"phase": "plan", "camera_motion": kind}}
                   for kind in ("static", "moving")]
        with patch.object(lgc, "yload", return_value={"lessons": lessons}):
            for camera, expected in (("static", {"static"}), ("push_in", {"moving"}),
                                     ("whip_pan", {"moving"}), (None, set()), ("typo", set())):
                shot = {"id": "S01", "camera_move": camera}
                self.assertEqual(ids(shots=[shot]), expected)
                self.assertEqual(ids(shots=[shot], phase="produce"), set())

    def test_always_requires_a_nonblank_reason(self):
        lesson = {"id": "TEST", "trigger": {"always": True}, "why": "Existing evidence."}
        with patch.object(lgc, "yload", return_value={"lessons": [lesson]}):
            for reason in (None, "", "  "):
                lesson["reason"] = reason
                with self.assertRaisesRegex(ValueError, "TEST.*reason"):
                    ids({"video_model": "seedance_dreamina"})
            lesson["reason"] = "Applies to every project."
            self.assertIn("TEST", ids({"video_model": "seedance_dreamina"}))


if __name__ == "__main__":
    unittest.main()
