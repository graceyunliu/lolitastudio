#!/usr/bin/env python3
"""Dec 10: a shot-plan repair round runs at low effort, so the model does not spend 20 minutes thinking about 12 rows.

    python3 tests/test_repair_effort.py            (from the pipeline folder)

Builds argument lists and reads the settings; never starts Claude.
"""
import inspect
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bin"))
import capability_runner  # noqa: E402
import room  # noqa: E402

FAILS = []


def check(name, got, want):
    if got != want:
        FAILS.append(f"{name}: got {got!r}, want {want!r}")


a = room.claude_command("sonnet", effort="low")
check("effort low reaches the command", a[a.index("--effort") + 1] if "--effort" in a else None, "low")
check("no effort leaves the CLI default", "--effort" in room.claude_command("sonnet"), False)
check("an unknown level is not passed", "--effort" in room.claude_command("sonnet", effort="turbo"), False)
seat = {"id": "cinematographer", "model": None}
check("a seat call carries the effort", "--effort" in room.seat_args(seat, "task", "/tmp/x.md", {}, effort="low"), True)
check("a seat call without one does not", "--effort" in room.seat_args(seat, "task", "/tmp/x.md", {}), False)
check("settings: repair rounds are low", room.settings().get("repair_effort"), "low")
check("the repair round passes it on", "effort=room.settings().get(\"repair_effort\")" in inspect.getsource(capability_runner._repair), True)
check("the first plan call is not capped here", "effort=" in inspect.getsource(capability_runner).split("def _repair")[0], False)

if FAILS:
    print("\n".join(FAILS))
    sys.exit(1)
print("repair effort: all checks pass")
