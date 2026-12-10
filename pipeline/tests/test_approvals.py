#!/usr/bin/env python3
"""Who approved what, and only Grace overrides (Dec 9 2026, gaps 1, 2 and 4 of the approvals review).

- Keep a take: a review that says revise or reject blocks Keep, on the Beats tab and on the per-shot route.
  Grace, from Studio's page and with a reason, can keep it anyway; an agent or script is refused and the take waits.
- A take's review counts only for the exact file it watched (fingerprint), like a stills check.
- Every approval records its actor; the server sets the actor, never the request body.
"""
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

BIN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin")
sys.path.insert(0, BIN)

import yaml  # noqa: E402

import approvals  # noqa: E402
import ui  # noqa: E402

GRACE = dict(approvals.GRACE)
AGENT = {"by": "agent: codex", "via": "direct call"}
READY = {"ready": True, "stale": False, "task": "task_x"}


class Actor(unittest.TestCase):
    def test_only_the_page_with_this_runs_token_is_grace(self):
        page = {"Origin": "http://127.0.0.1:8777", "X-Studio-UI": approvals.UI_TOKEN}
        self.assertEqual(approvals.actor(page, 8777), GRACE)
        self.assertNotEqual(approvals.actor({**page, "X-Studio-UI": "guess"}, 8777)["by"], "grace")
        self.assertNotEqual(approvals.actor({"X-Studio-UI": approvals.UI_TOKEN}, 8777)["by"], "grace")   # no Origin: curl with a copied token
        self.assertEqual(approvals.actor({"X-Studio-Agent": "codex"}, 8777), {"by": "agent: codex", "via": "direct call"})
        self.assertFalse(approvals.is_grace(approvals.actor({"X-Studio-Agent": "grace"}, 8777)))

    def test_a_body_without_the_servers_actor_is_a_script(self):
        self.assertEqual(approvals.of({}), approvals.SCRIPT)
        self.assertFalse(approvals.is_grace(approvals.of({"_actor": "grace"})))

    def test_the_page_carries_the_token(self):
        self.assertIn(approvals.UI_TOKEN, ui.page())


class KeepTake(unittest.TestCase):
    def keep(self, review, body, route="beat"):
        with patch.object(ui.lgc, "load", return_value=("/tmp/project", {"_version": "v1"}, [{"id": "S01"}], {}, [], {})), \
             patch.object(ui.lgc, "production_prerequisite", return_value=None), \
             patch.object(ui, "_take_reviews", return_value={"G01_v1.mp4": review}), \
             patch.object(ui, "_takes_mark"), patch.object(ui, "_measure_soon", create=True), \
             patch.object(ui, "_review_write") as write:
            if route == "beat":
                result = ui.beat_review("fixture", {"beat": "G01", "action": "keep", "file": "G01_v1.mp4", **body})
            else:
                result = ui.review("fixture", {"shot": "S01", "action": "clip", "file": "G01_v1.mp4", **body})
        return result, write

    def test_keep_verdict_keeps_and_records_who(self):
        for route in ("beat", "shot"):
            result, write = self.keep({**READY, "recommendation": "keep"}, {"_actor": AGENT}, route)
            self.assertTrue(result["ok"], (route, result))
            fields = write.call_args[0][3]
            self.assertEqual(fields["keeper_clip_by"]["by"], "agent: codex")
            self.assertIsNone(fields["keeper_clip_override"])

    def test_revise_or_reject_blocks_agents_and_scripts(self):
        for verdict in ("revise", "reject"):
            for route in ("beat", "shot"):
                for body in ({"_actor": AGENT, "override_reason": "looks fine"}, {"override_reason": "looks fine"}):
                    result, write = self.keep({**READY, "recommendation": verdict}, body, route)
                    self.assertFalse(result["ok"])
                    self.assertTrue(result.get("waits_for_grace"), result)
                    write.assert_not_called()

    def test_grace_keeps_past_revise_only_with_a_reason(self):
        for route in ("beat", "shot"):
            result, write = self.keep({**READY, "recommendation": "revise"}, {"_actor": GRACE}, route)
            self.assertFalse(result["ok"])
            self.assertTrue(result.get("review_blocked"))
            write.assert_not_called()
            result, write = self.keep({**READY, "recommendation": "revise"}, {"_actor": GRACE, "override_reason": "The mole is there at 2s."}, route)
            self.assertTrue(result["ok"], result)
            override = write.call_args[0][3]["keeper_clip_override"]
            self.assertEqual((override["by"], override["reason"], override["review"]), ("grace", "The mole is there at 2s.", "revise"))

    def test_missing_failed_or_stale_review_blocks_everyone(self):
        for review in ({}, {"ready": False, "status": "failed"}, {"ready": False, "stale": True, "recommendation": "keep"}):
            for route in ("beat", "shot"):
                result, write = self.keep(review, {"_actor": GRACE, "override_reason": "please"}, route)
                self.assertFalse(result["ok"], (review, route))
                write.assert_not_called()


class TakeFingerprint(unittest.TestCase):
    def test_a_review_counts_only_for_the_file_it_watched(self):
        with tempfile.TemporaryDirectory() as d:
            clips, task_dir = os.path.join(d, "media", "clips"), os.path.join(d, "tasks", "t1")
            os.makedirs(clips)
            os.makedirs(task_dir)
            clip = os.path.join(clips, "G01_v1.mp4")
            with open(clip, "wb") as fh:
                fh.write(b"take one")
            with open(os.path.join(task_dir, "artifact.yaml"), "w", encoding="utf-8") as fh:
                yaml.safe_dump({"recommendation": "keep", "summary": "ok", "evidence": [{"time": 1.0, "observation": "x"}],
                                "checker": {"independent": True, "maker": "generator", "reviewer": "checker"}}, fh)
            task = {"id": "t1", "capability": "review_video", "status": "needs_approval", "updated_at": "1",
                    "scope": {"take": "G01_v1.mp4", "take_sha1": ui.lgc._sha1(clip)}, "artifact": {"path": "tasks/t1/artifact.yaml"}}
            with patch.object(ui.capability_tasks, "list_tasks", return_value=[task]):
                self.assertTrue(ui._take_reviews(d)["G01_v1.mp4"]["ready"])
                with open(clip, "ab") as fh:
                    fh.write(b" replaced")
                row = ui._take_reviews(d)["G01_v1.mp4"]
                self.assertFalse(row["ready"])
                self.assertTrue(row["stale"])
                task["scope"].pop("take_sha1")          # a review from before Dec 9 has no fingerprint: it no longer counts
                self.assertFalse(ui._take_reviews(d)["G01_v1.mp4"]["ready"])


if __name__ == "__main__":
    unittest.main()
