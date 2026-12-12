#!/usr/bin/env python3
"""Dec 12 (tester): the take review must see start frames approved in review.yaml, or every room master looks unapproved."""
import os, sys, tempfile, unittest
import yaml
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin"))
import capability_runner as runner


def write(path, data):
    with open(path, "w", encoding="utf-8") as fh:
        yaml.safe_dump(data, fh, allow_unicode=True)


class ReviewApprovalsTest(unittest.TestCase):
    def test_review_yaml_approvals_are_read(self):
        with tempfile.TemporaryDirectory() as d:
            write(os.path.join(d, "shots.yaml"), {"shots": [{"id": "S01", "room": "展厅"}, {"id": "S02", "room": "展厅"}]})
            write(os.path.join(d, "review.yaml"), {"_": {"S01": {"keeper_still": "S01_start_c9.png", "status": "stills_approved"}}})
            rows = runner._shots_with_approvals(d, {"project": {}})
            by = {r["id"]: r for r in rows}
            self.assertEqual(by["S01"]["keeper_still"], "S01_start_c9.png")
            self.assertNotIn("keeper_still", by["S02"])

    def test_active_version(self):
        with tempfile.TemporaryDirectory() as d:
            write(os.path.join(d, "shots.yaml"), {"shots": [{"id": "S01", "framing": "wide", "versions": {"v2": {"framing": "close"}}}]})
            write(os.path.join(d, "review.yaml"), {"_": {"S01": {"keeper_still": "old.png"}}, "v2": {"S01": {"keeper_still": "new.png"}}})
            rows = runner._shots_with_approvals(d, {"project": {"active_version": "v2"}})
            self.assertEqual(rows[0]["keeper_still"], "new.png")
            self.assertEqual(rows[0]["framing"], "close")

    def test_no_review_file(self):
        with tempfile.TemporaryDirectory() as d:
            write(os.path.join(d, "shots.yaml"), {"shots": [{"id": "S01"}]})
            self.assertEqual(runner._shots_with_approvals(d, {}), [{"id": "S01"}])

    def test_reference_lookup_uses_it(self):
        import inspect
        self.assertIn("_shots_with_approvals(directory, project)", inspect.getsource(runner.video_review_references))


if __name__ == "__main__":
    unittest.main()
