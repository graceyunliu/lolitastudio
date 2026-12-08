#!/usr/bin/env python3
"""Deterministic checks for the tool trace Studio uses as production evidence."""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "bin"))
import room


class TaskEvidenceTest(unittest.TestCase):
    def test_extracts_nested_tool_calls_and_paths(self):
        events = [
            {"type": "assistant", "message": {"content": [
                {"type": "text", "text": "I read it"},
                {"type": "tool_use", "id": "one", "name": "Read", "input": {"file_path": "/repo/kb/craft/editing.md"}},
            ]}},
            {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "one", "content": "ok"}]}},
            {"type": "assistant", "message": {"content": [
                {"type": "tool_use", "id": "two", "name": "Grep", "input": {"path": "/repo/library", "pattern": "rhythm"}},
            ]}},
            {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "two", "content": "match"}]}},
            {"type": "result", "result": {"ok": True}},
        ]
        trace = room.tool_evidence("\n".join(json.dumps(row) for row in events))
        self.assertEqual(trace, [
            {"tool": "Read", "path": "/repo/kb/craft/editing.md", "ok": True},
            {"tool": "Grep", "path": "/repo/library", "ok": True},
        ])

    def test_prose_claims_are_not_counted_as_evidence(self):
        event = {"type": "result", "result": "I used Read on every file"}
        self.assertEqual(room.tool_evidence(json.dumps(event)), [])

    def test_failed_and_missing_tool_results_do_not_count(self):
        events = [
            {"type": "assistant", "message": {"content": [
                {"type": "tool_use", "id": "denied", "name": "Read", "input": {"file_path": "/repo/kb/denied.md"}},
                {"type": "tool_use", "id": "missing", "name": "Read", "input": {"file_path": "/repo/kb/missing.md"}},
            ]}},
            {"type": "user", "message": {"content": [
                {"type": "tool_result", "tool_use_id": "denied", "is_error": True, "content": "permission denied"},
            ]}},
        ]
        self.assertEqual(room.tool_evidence("\n".join(json.dumps(row) for row in events)), [
            {"tool": "Read", "path": "/repo/kb/denied.md", "ok": False},
            {"tool": "Read", "path": "/repo/kb/missing.md", "ok": False},
        ])

    def test_frame_evidence_requires_successful_results(self):
        meta = {"tool_evidence": [
            {"tool": "Read", "path": "/tmp/opened.jpg", "ok": True},
            {"tool": "Read", "path": "/tmp/denied.jpg", "ok": False},
        ]}
        self.assertEqual(room.missing_successful_reads(meta, ["/tmp/opened.jpg", "/tmp/denied.jpg"], "/tmp"),
                         ["/tmp/denied.jpg"])


if __name__ == "__main__":
    unittest.main()
