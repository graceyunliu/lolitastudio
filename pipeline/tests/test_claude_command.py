"""Usage budget plan, slice 1 (2026-12-07): one Claude command builder, room.claude_command.
The setup smoke call used to skip the connector-off switch and load hundreds of connector tools into its prompt. Now the
smoke call, every seat or task call and the stills check are built by the same function, and no bin file builds a raw
`claude -p` list by hand. Free: builds argument lists only, never starts Claude.

    python3 tests/test_claude_command.py        (from the pipeline folder)
"""
import glob, os, re, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bin"))
import room, stillscheck

BIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bin")


def switches(args):
    cli = room.settings()["cli"]
    need = [("--tools", True), ("--disallowedTools", True), ("--permission-mode", True), ("--max-turns", True),
            ("--strict-mcp-config", bool(cli.get("strict_mcp"))), ("--settings", bool(cli.get("settings_file"))),
            ("--no-session-persistence", bool(cli.get("no_session_persistence")))]
    return [f for f, wanted in need if wanted and f not in args]


class OneBuilder(unittest.TestCase):
    def test_no_raw_claude_command_outside_the_builder(self):
        raw = re.compile(r"""["']--output-format["']|["']--strict-mcp-config["']|\[[^\]\n]*["']-p["']""")
        bad = []
        for f in sorted(glob.glob(os.path.join(BIN, "*.py"))):
            src = open(f, encoding="utf-8").read()
            if os.path.basename(f) == "room.py":
                a = src.index("def claude_command("); b = src.index("def smoke_args(")
                src = src[:a] + src[b:]
            for m in raw.finditer(src):
                bad.append(f"{os.path.basename(f)}: {src[max(0, m.start() - 30):m.end() + 20]!r}")
        self.assertEqual(bad, [], "a bin file builds its own Claude command; use room.claude_command")

    def test_smoke_call_has_every_switch_and_no_tools(self):
        a = room.smoke_args("claude")
        self.assertEqual(switches(a), [])
        self.assertEqual(a[a.index("--tools") + 1], "")
        self.assertEqual(a[a.index("--max-turns") + 1], "1")
        self.assertEqual(a[2], "Reply with the word OK")

    def test_seat_and_task_calls_keep_their_switches(self):
        for kind in ("seat", "task"):
            a = room.seat_args({"id": "producer", "model": None}, kind, None, {"type": "object"})
            self.assertEqual(switches(a), [], kind)
            self.assertEqual(a[a.index("--tools") + 1], "Read,Grep,Glob")
            self.assertEqual("--verbose" in a, kind == "task")
            self.assertEqual(a[a.index("--output-format") + 1], "stream-json" if kind == "task" else "json")
            self.assertIn("--add-dir", a)

    def test_stills_check_uses_the_builder(self):
        a = stillscheck.claude_args(77)
        self.assertEqual(switches(a), [])
        self.assertEqual(a[a.index("--max-turns") + 1], "77")
        self.assertNotIn("--json-schema", a)


if __name__ == "__main__":
    unittest.main(verbosity=1)
