"""Usage budget plan, slice 0 (2026-12-07): the usage log is honest and the header can show this window.
Tests never write to the real team/usage.jsonl (that was 212 fake rows a day); every row says what it was for;
the header numbers leave test rows out.

    python3 tests/test_usage_log.py        (from the pipeline folder)
"""
import datetime, json, os, sys, tempfile, unittest
from unittest.mock import patch
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bin"))
import room


def real_log_state():
    f = os.path.join(room.TEAM, "usage.jsonl")
    return (os.path.getsize(f), os.stat(f).st_mtime_ns) if os.path.exists(f) else None


def rows(path):
    return [json.loads(l) for l in open(path, encoding="utf-8")] if os.path.exists(path) else []


class TestsNeverTouchTheRealLog(unittest.TestCase):
    def test_log_goes_to_a_throwaway_file(self):
        before = real_log_state()
        self.assertTrue(room._under_test())
        self.assertNotEqual(os.path.realpath(room.usage_file()), os.path.realpath(os.path.join(room.TEAM, "usage.jsonl")))
        room.log_usage(room="project", turn=None, kind="seat", seat="production_designer", ok=False, ms=1, status="timeout")
        self.assertEqual(real_log_state(), before, "a test wrote into the real team/usage.jsonl")
        self.assertEqual(rows(room.usage_file())[-1]["purpose"], "studio_test")

    def test_named_file_wins(self):
        with tempfile.TemporaryDirectory() as d:
            name = os.path.join(d, "u.jsonl")
            with patch.dict(os.environ, {"LGC_USAGE_LOG": name}):
                room.log_usage(room=None, turn=None, kind="setup", seat=None, ok=True)
            self.assertEqual(rows(name)[0]["purpose"], "setup")

    def test_a_test_copy_in_a_temp_folder_keeps_its_own_log(self):
        with tempfile.TemporaryDirectory() as d, patch.object(room, "TEAM", os.path.join(d, "team")):
            self.assertEqual(room.usage_file(), os.path.join(d, "team", "usage.jsonl"))


class RowsSayWhatTheyWereFor(unittest.TestCase):
    def test_task_rows_carry_capability_group_project(self):
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, {"LGC_USAGE_LOG": os.path.join(d, "u.jsonl")}), \
                patch.object(room, "PROJ", d), patch.object(room, "_under_test", return_value=False):
            td = os.path.join(d, "demo", "tasks", "task_abc123")
            os.makedirs(td)
            open(os.path.join(td, "task.yaml"), "w").write("capability: write_group_prompt\nscope: {group: G07}\n")
            room.log_usage(room="demo", turn="task_abc123-fix", kind="task", seat="seedance_engineer", ok=True)
            r = rows(os.path.join(d, "u.jsonl"))[0]
            self.assertEqual((r["purpose"], r["project"], r["capability"], r["group"]), ("production", "demo", "write_group_prompt", "G07"))

    def test_call_seat_logs_turns_and_files_opened(self):
        out = "\n".join([json.dumps({"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Read", "input": {"file_path": "/x/a.md"}},
            {"type": "tool_use", "name": "Read", "input": {"file_path": "/x/b.md"}}]}}),
            json.dumps({"type": "result", "subtype": "success", "is_error": False, "num_turns": 7, "result": "{}",
                        "usage": {"input_tokens": 3, "cache_creation_input_tokens": 100}, "total_cost_usd": 0.5})])

        class FakeProc:
            def __init__(self, *a, **k): pass
            def run(self): return {"out": out, "err": "", "rc": 0, "ms": 5, "cancelled": False, "timed_out": False}
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, {"LGC_USAGE_LOG": os.path.join(d, "u.jsonl")}), \
                patch.object(room, "Proc", FakeProc), patch.object(room, "seat_args", return_value=["claude", "--model", "sonnet"]):
            room.call_seat({"id": "script_supervisor"}, "task", "p", os.devnull, ".")
            r = rows(os.path.join(d, "u.jsonl"))[0]
            self.assertEqual((r["turns"], r["files_opened"], r["purpose"]), (7, 2, "studio_test"))


class HeaderLine(unittest.TestCase):
    def test_window_follows_the_newest_reset_time(self):
        tz = room.NY
        at = datetime.datetime(2026, 12, 7, 20, 0, tzinfo=tz)
        limit = {"ts": at.isoformat(), "status": "limit", "error": "limit reached, resets 8:20 PM"}
        self.assertEqual(room.usage_window([limit], at).strftime("%H:%M"), "15:20")
        self.assertEqual(room.usage_window([], at).strftime("%H:%M"), "18:20")

    def test_window_counts_real_rows_only(self):
        tz = room.NY
        at = datetime.datetime(2026, 12, 7, 20, 0, tzinfo=tz)
        def row(h, m, **kw):
            base = {"ts": datetime.datetime(2026, 12, 7, h, m, tzinfo=tz).isoformat(), "kind": "task", "seat": "seedance_engineer", "ok": True,
                    "status": "ok", "usage": {"cache_creation_input_tokens": 1000, "input_tokens": 10}, "total_cost_usd": 1.0, "ms": 60000}
            base.update(kw)
            return base
        data = [row(16, 0),                                    # before the 6:20 window
                row(19, 0), row(19, 30),                       # in the window
                row(19, 40, purpose="studio_test"),            # test row, left out
                row(19, 41, kind="seat", ok=False, ms=1, status="timeout", total_cost_usd=None, usage=None),   # old test noise, left out
                row(19, 50, status="limit", ok=False, usage=None, total_cost_usd=None, error="usage limit reached")]
        with tempfile.TemporaryDirectory() as d:
            name = os.path.join(d, "u.jsonl")
            open(name, "w").write("\n".join(json.dumps(x) for x in data) + "\n")
            with patch.dict(os.environ, {"LGC_USAGE_LOG": name}):
                room._USAGE_CACHE.clear()
                h = room.usage_header(at)
                room._USAGE_CACHE.clear()
        self.assertEqual((h["tasks"], h["limit_hits"], h["cost_usd"]), (2, 1, 2.0))
        self.assertTrue(h["since"].startswith("2026-12-07T18:20"))
        self.assertIn("1 call hit your limit", h["detail"])
        self.assertNotIn("—", h["detail"])


if __name__ == "__main__":
    unittest.main()
