#!/usr/bin/env python3
"""AGE-446: seats marked hidden stay out of the team list, come back when a preset names them, and a check lists stale flags.

    python3 pipeline/tests/test_seat_visibility.py

Reads only team/roster.yaml and team/presets.yaml for the real-file checks; the rest uses small made-up rosters. No model call."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "bin"))
import seat_visibility as V
import room

R = []
def check(name, ok, detail=""):
    R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"\n      {detail}"))

ros = [{"id": "chief_of_staff", "chair": True, "hidden": True}, {"id": "a"}, {"id": "b", "hidden": True}, {"id": "c", "hidden": True}, {"id": "d"}]
pre = {"x": ["a", "c"]}
check("a hidden seat is left out", [s["id"] for s in V.visible(ros, pre)] == ["chief_of_staff", "a", "c", "d"], V.visible(ros, pre))
check("a hidden seat comes back once a preset names it", "c" in [s["id"] for s in V.visible(ros, pre)])
check("the chair is never hidden", "chief_of_staff" in [s["id"] for s in V.visible(ros, pre)])
r = V.check(ros, pre, {"a"})
check("check lists a hidden flag that is stale", r["hidden_but_wired"] == ["c"], r)
check("check lists a shown seat never called and in no preset", r["shown_never_called"] == ["d"], r)

TEN = "operations_manager china_scout us_voice brand data_analyst shop_manager client_work scientist lead_engineer professor".split()
roster = room.roster()
presets = V._yaml(os.path.join(V.TEAM, "presets.yaml"), {}).get("presets") or {}
shown = {s["id"] for s in V.visible(roster, presets)}
wired = V.wired(presets)
check("every one of the ten is hidden unless a preset names it", all((i in shown) == (i in wired) for i in TEN), [i for i in TEN if (i in shown) != (i in wired)])
check("no seat is hidden and wired at the same time", not V.check(roster, presets, set())["hidden_but_wired"], V.check(roster, presets, set()))
check("the seats in use still show", {"creative_director", "script_supervisor", "editor", "producer", "seedance_engineer"} <= shown)
check("the Team list sent to the page leaves hidden seats out", not (set(TEN) - wired) & {s["id"] for s in room._roster_public()})
check("hidden seats keep their cards", all(os.path.exists(os.path.join(os.path.dirname(HERE), "team", s["card"])) for s in roster if s.get("card")))
bad = R.count(False); print(f"\n{len(R)-bad} passed, {bad} failed"); sys.exit(1 if bad else 0)
