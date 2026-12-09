"""The current outline must pass a complete review before a video can be sent."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bin"))
import lgc
import story_review
import ui


class StoryReviewTest(unittest.TestCase):
    def test_flag_revision_and_pass_through_video_entry_points(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "source" / "script-spec.yaml"
            source.parent.mkdir()
            source.write_text("story: Two travelers reach a gate.", encoding="utf-8")
            project = {"project": {"format": "narrative_short"}}
            loaded = (directory, project, [], None, [], directory)

            def review(stage):
                snapshot = story_review.inputs(directory, project)
                rows = [{"id": key, "status": "pass"} for key in snapshot[2]]
                if stage:
                    next(row for row in rows if row["id"] == "opposition_stakes").update(
                        status="flag", stage=stage, reason="Nothing is at stake.",
                        fix="Show what the travelers lose if they fail.", quote="reach a gate")
                response = {"status": "ok", "artifact": {"results": {
                    row["id"]: {key: value for key, value in row.items() if key != "id"} for row in rows}}}
                with patch("cold_read._call", return_value=response) as call:
                    self.assertTrue(story_review.run(directory, project, snapshot)[0])
                    schema = call.call_args.args[3]["properties"]["results"]
                    self.assertEqual(set(schema["required"]), set(snapshot[2]))

            with patch.object(lgc, "load", return_value=loaded):
                self.assertTrue(ui.estimate("fixture", {"kind": "beat"})["story_blocked"])
                review("story")
                self.assertIn("Nothing is at stake", ui.estimate("fixture", {"kind": "clips"})["msg"])
                with self.assertRaisesRegex(SystemExit, "Nothing is at stake"):
                    lgc.cmd_video(type("Args", (), {"id": "fixture", "dry_run": False})())
                source.write_text("story: They reach a gate. If refused, they lose their home.", encoding="utf-8")
                self.assertEqual(story_review.state(directory, project)["status"], "pending")
                request = {"kind": "beat", "beat": "G01", "token": "test"}
                token = (time.time() + 60, ui._sig(request), "fixture")
                with patch.dict(ui.TOKENS, {"test": token}):
                    self.assertIn("needs a story check", ui.spend_now("fixture", request)["msg"])
                review("plan")
                self.assertFalse(story_review.blocker(directory, project))
                review(None)
                self.assertFalse(story_review.blocker(directory, project))

    def test_incomplete_and_unsupported_evidence(self):
        questions = {"opposition_stakes": "What stands in their way?"}
        with self.assertRaisesRegex(ValueError, "every question"):
            story_review.validate([], questions, "")
        flag = {"id": "opposition_stakes", "status": "flag", "stage": "story", "reason": "Unclear"}
        with self.assertRaisesRegex(ValueError, "missing"):
            story_review.validate([flag], questions, "")
        flag.update(fix="Add the consequence.", quote="invented passage")
        with self.assertRaisesRegex(ValueError, "does not appear"):
            story_review.validate([flag], questions, "The actual outline")


if __name__ == "__main__":
    unittest.main()
