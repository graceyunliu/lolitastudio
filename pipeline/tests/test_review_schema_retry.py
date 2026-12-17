#!/usr/bin/env python3
"""AGE-422: a seat call that ends in error_max_structured_output_retries is rescued from its own last attempt, or fails
in plain words. No Claude call."""
import json, os, sys, unittest
from unittest import mock
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin"))
import room

SCHEMA = {"type": "object", "properties": {"recommendation": {"type": "string", "enum": ["keep", "revise", "reject"]},
                                           "summary": {"type": "string"}, "evidence": {"type": "array"}},
          "required": ["recommendation", "summary", "evidence"]}


def stream(*attempts):
    lines = [json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "id": f"t{i}", "name": "StructuredOutput", "input": a}]}})
             for i, a in enumerate(attempts)]
    lines.append(json.dumps({"type": "result", "subtype": "error_max_structured_output_retries", "is_error": True, "num_turns": 19}))
    return "\n".join(lines)


class Salvage(unittest.TestCase):
    def test_last_complete_attempt_is_used(self):
        good = {"recommendation": "revise", "summary": "s", "evidence": [{"time": 1, "observation": "o"}]}
        out = stream({"recommendation": "revise"}, good, {"recommendation": "maybe", "summary": "s", "evidence": []})
        self.assertEqual(room.salvage_structured(out, SCHEMA), good)

    def test_nothing_usable(self):
        self.assertIsNone(room.salvage_structured(stream({"summary": 3}), SCHEMA))
        self.assertIsNone(room.salvage_structured("", SCHEMA))

    def run_seat(self, out):
        class P:
            def __init__(self, *a, **k): pass
            def run(self): return {"out": out, "err": "", "rc": 1, "ms": 5, "cancelled": False, "timed_out": False}
        with mock.patch.object(room, "Proc", P), mock.patch.object(room, "log_usage"), \
                mock.patch.object(room, "seat_args", return_value=["claude", "--model", "sonnet"]), \
                mock.patch.object(room, "settings", return_value={"cli": {"system_prompt_file": True}}):
            return room.call_seat({"id": "script_supervisor"}, "task", "p", "sys.md", ".", response_schema=SCHEMA)

    def test_call_seat_rescues(self):
        good = {"recommendation": "keep", "summary": "s", "evidence": []}
        r = self.run_seat(stream(good))
        self.assertEqual((r["status"], r["artifact"]), ("ok", good))
        self.assertIn("last complete attempt", r["meta"]["salvaged"])

    def test_call_seat_fails_in_plain_words(self):
        r = self.run_seat(stream({"summary": "only this"}))
        self.assertEqual(r["status"], "error")
        self.assertEqual(r["error"], room.FORMAT_GAVE_UP)
        self.assertNotIn("error_max", r["error"])


if __name__ == "__main__":
    unittest.main()
