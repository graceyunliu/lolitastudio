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
            {"type": "assistant", "message": {"content": [
                {"type": "tool_use", "id": "two", "name": "Grep", "input": {"path": "/repo/library", "pattern": "rhythm"}},
            ]}},
            {"type": "result", "result": {"ok": True}},
        ]
        trace = room.tool_evidence("\n".join(json.dumps(row) for row in events))
        self.assertEqual(trace, [
            {"tool": "Read", "path": "/repo/kb/craft/editing.md"},
            {"tool": "Grep", "path": "/repo/library"},
        ])

    def test_prose_claims_are_not_counted_as_evidence(self):
        event = {"type": "result", "result": "I used Read on every file"}
        self.assertEqual(room.tool_evidence(json.dumps(event)), [])


if __name__ == "__main__":
    unittest.main()
