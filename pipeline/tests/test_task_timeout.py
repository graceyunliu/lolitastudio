"""Studio tasks get their own time and turn limits (Dec 6): the visual bibles task timed out three times at the
Room's 3-minute reply limit. Room replies keep the short limits."""
import os, sys, unittest
from unittest.mock import patch
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bin"))
import room


class TaskLimits(unittest.TestCase):
    def setUp(self):
        self.st = dict(room.settings())
        self.st.update(seat_timeout_s=180, task_timeout_s=900, max_turns=8, task_max_turns=40)
        self.seat = {"id": "production_designer", "model": None}

    def turns(self, kind):
        with patch.object(room, "settings", return_value=self.st), patch.object(room, "ensure_team_files", return_value="x.json"):
            a = room.seat_args(self.seat, kind, None, {"type": "object"})
        return int(a[a.index("--max-turns") + 1])

    def test_turns(self):
        self.assertEqual(self.turns("task"), 40)
        self.assertEqual(self.turns("seat"), 8)

    def test_timeout(self):
        seen = {}
        class FakeProc:
            def __init__(self, args, prompt, cwd, timeout, holder=None):
                seen["timeout"] = timeout
            def run(self):
                return {"out": "", "err": "", "rc": 0, "ms": 1, "cancelled": False, "timed_out": True}
        with patch.object(room, "settings", return_value=self.st), patch.object(room, "Proc", FakeProc), \
             patch.object(room, "seat_args", return_value=["claude", "--model", "sonnet"]):
            room.call_seat(self.seat, "task", "p", os.devnull, ".")
            self.assertEqual(seen["timeout"], 900)
            room.call_seat(self.seat, "seat", "p", os.devnull, ".")
            self.assertEqual(seen["timeout"], 180)


if __name__ == "__main__":
    unittest.main()
