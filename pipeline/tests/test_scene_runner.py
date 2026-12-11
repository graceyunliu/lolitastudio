#!/usr/bin/env python3
"""Dec 10 (AGE-445): the per-scene runner and the check across scene joins. No model is called.

    python3 tests/test_scene_runner.py            (from the pipeline folder)
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bin"))
import scene_runner as SR  # noqa: E402

FAILS = []


def check(name, got, want):
    if got != want:
        FAILS.append(f"{name}: got {got!r}, want {want!r}")


# ---- the loop --------------------------------------------------------------------------------------------------------
calls, seen = [], []


def make(sid):
    calls.append(("make", sid))
    return ({"id": sid, "bad": 2 if sid == "a" else 0}, None) if sid != "c" else (None, "model said no")


def chk(sid, piece):
    return [("where", "D1", "must", f"{sid} has {piece['bad']} bad")] * piece["bad"]


def fix(sid, piece, rows, n):
    calls.append(("repair", sid, n, len(rows)))
    return (dict(piece, bad=piece["bad"] - 1), None)


res = SR.run_scenes(["a", "b", "c"], make, chk, fix, progress=lambda i, t, s, st: seen.append((i, t, s, st)))
check("each scene is its own call", [c for c in calls if c[0] == "make"], [("make", "a"), ("make", "b"), ("make", "c")])
check("a failed first draft does not stop the others", sorted(res["pieces"]), ["a", "b"])
check("and is listed", res["errors"], {"c": "model said no"})
check("only the failing lines go back, at most two rounds", [c for c in calls if c[0] == "repair"], [("repair", "a", 1, 2), ("repair", "a", 2, 1)])
check("a scene that is fixed leaves nothing", res["left"], {})
check("the first pass is saved, not lost", [(r["scene"], r["stage"], r["count"]) for r in res["rows"]],
      [("a", "first draft", 2), ("a", "after repair 1", 1), ("a", "after repair 2", 0), ("b", "first draft", 0)])
check("progress says scene N of M", [s for s in seen if s[2] == "b"], [(2, 3, "b", "first draft")])

res = SR.run_scenes(["a"], lambda s: ({"id": s, "bad": 5}, None), chk, fix)
check("what is still wrong after two rounds is kept, never dropped", len(res["left"]["a"]), 3)
check("it is text", res["left"]["a"][0], "a has 3 bad")

res = SR.run_scenes(["a"], lambda s: ({"id": s, "bad": 1}, None), chk, lambda *a: (None, "timed out"))
check("a repair that fails is said, the draft is kept", (sorted(res["pieces"]), "timed out" in res["errors"]["a"], len(res["left"]["a"])), (["a"], True, 1))

# rows are saved as they are found
with tempfile.TemporaryDirectory() as d:
    rec = SR.appender(os.path.join(d, "task"))
    SR.run_scenes(["a"], make, chk, fix, record=rec)
    lines = open(os.path.join(d, "task", "repair-rows.jsonl"), encoding="utf-8").read().splitlines()
    check("rows reach disk as they are found", [json.loads(x)["stage"] for x in lines], ["first draft", "after repair 1", "after repair 2"])
    path = SR.save_rows(os.path.join(d, "t2"), [{"scene": "x", "stage": "s", "count": 0, "problems": []}])
    check("save_rows writes one line a row", len(open(path, encoding="utf-8").read().splitlines()), 1)

# ---- the check across joins ------------------------------------------------------------------------------------------
S1 = {"id": "s1", "cast": {"luozhen": "L", "yangye": "Y"}, "costume": {"luozhen": "camel coat"},
      "recurring_props": [{"id": "key", "initial_state": "in her hand", "state_changes": [{"shot": "S3", "new_state": "on the table"}]}]}
S2 = {"id": "s2", "cast": {"luozhen": "L"}, "costume": {"luozhen": "camel coat"},
      "recurring_props": [{"id": "key", "initial_state": "on the table"}]}
check("a clean join", SR.join_problems([S1, S2]), [])
check("fields that are absent are not checked", SR.join_problems([{"id": "a", "cast": {"x": 1}}, {"id": "b", "cast": {"x": 1}}]), [])
check("junk does not crash", SR.join_problems([None, 5, {"id": 1, "cast": 3}, {"costume": [1]}, {"recurring_props": "x"}]), [])
check("one scene or none", (SR.join_problems([S1]), SR.join_problems(None)), ([], []))

dress = dict(S2, costume={"luozhen": "white dress"})
found = SR.join_problems([S1, dress])
check("a new look with no reason", [(f[0], f[1]) for f in found], [("s2", "J1")])
check("it names both looks and the way out", all(x in found[0][3] for x in ("white dress", "camel coat", "costume_change")), True)
check("a reason lets it through", SR.join_problems([S1, dict(dress, costume_change={"luozhen": "she changed after the funeral"})]), [])
check("someone not in both scenes is not compared", SR.join_problems([S1, dict(dress, cast={"yangye": "Y"})]), [])

held = dict(S2, recurring_props=[{"id": "key", "initial_state": "in her hand"}])
found = SR.join_problems([S1, held])
check("a prop that moved with no change listed", [(f[0], f[1]) for f in found], [("s2", "J2")])
check("it says both states", "on the table" in found[0][3] and "in her hand" in found[0][3], True)
check("a prop with no state is not compared", SR.join_problems([S1, dict(S2, recurring_props=[{"id": "key"}])]), [])

check("connection is not required by default", SR.join_problems([S1, S2]), [])
check("but can be required", [(f[0], f[1]) for f in SR.join_problems([S1, S2], require_connection=True)], [("s2", "J3")])
check("a bad how", [f[1] for f in SR.join_problems([S1, dict(S2, connection={"how": "teleport"})])], ["J3"])
check("a good how", SR.join_problems([S1, dict(S2, connection={"how": "time_jump", "note": "a week later"})], require_connection=True), [])
check("continuous with nobody in common", [f[1] for f in SR.join_problems([S1, dict(S2, cast={"cat": "c"}, costume={}, connection={"how": "continuous"})])], ["J3"])

# ---- joins inside the loop: one repair, then what is left is kept ----------------------------------------------------
pieces = {"s1": S1, "s2": dress}
log = []


def jmake(sid):
    return dict(pieces[sid]), None


def jfix(sid, piece, rows, n):
    log.append((sid, n, [r[1] for r in rows]))
    return dict(piece, costume={"luozhen": "camel coat"}), None


res = SR.run_scenes(["s1", "s2"], jmake, lambda s, p: [], jfix, joins=SR.join_problems)
check("a failed join gets one repair, labelled join", log, [("s2", "join", ["J1"])])
check("and is clean afterwards", (res["left"], res["pieces"]["s2"]["costume"]), ({}, {"luozhen": "camel coat"}))
res = SR.run_scenes(["s1", "s2"], jmake, lambda s, p: [], lambda sid, p, r, n: (p, None), joins=SR.join_problems)
check("a join that stays broken is kept, never dropped", [x[:20] for x in res["left"]["s2"]], ["luozhen wears 'white"])
check("and is a saved row", [r["stage"] for r in res["rows"] if "join" in r["stage"]], ["joins", "after join repair"])

# Dec 11: scenes can run side by side; the result is the same and they really overlap
import threading
gate = threading.Barrier(3, timeout=5)
seen = []


def slow_make(sid):
    seen.append(sid)
    gate.wait()                      # all three must be inside make at once, or this times out
    return ({"id": sid}, None)


par = SR.run_scenes(["a", "b", "c"], slow_make, lambda sid, p: [], lambda sid, p, f, n: (p, None), workers=3)
check("three scenes ran at the same time", sorted(seen), ["a", "b", "c"])
check("and the pieces are in the scenes' own order", list(par["pieces"]), ["a", "b", "c"])
check("with no errors", par["errors"], {})

if FAILS:
    print("\n".join("FAIL " + f for f in FAILS))
    sys.exit(1)
print("scene runner: all checks pass")
