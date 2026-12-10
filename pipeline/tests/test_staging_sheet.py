#!/usr/bin/env python3
"""AGE-445 slice 1: checks on the staging sheet (docs/specs/SPEC-staging-sheet-2026-12-10.md)."""
import copy
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bin"))
import staging_sheet as SS  # noqa: E402

FAILS = []


def check(name, got, want):
    if got != want:
        FAILS.append(f"{name}: got {got!r}, want {want!r}")


def ids(found):
    return sorted((where, rid, level) for where, rid, level, _t in found)


# The apartment entry of 罗真与杨也, as the spec writes it.
GOOD = {
    "id": "apartment",
    "cast": {"luozhen": "罗真", "yangye": "杨也"},
    "marks": {"wall": [3.2, 1.0], "door": [0.5, 4.0], "table": [5.0, -2.0]},
    "line": ["door", "wall"],
    "recurring_props": [{"id": "key_ring", "name": "钥匙圈"}],
    "cameras": {
        "e_a": {"at": [4.5, -1.5], "facing": 120, "lens": 35, "height": 1.5, "kind": "master"},
        "e_b": {"at": [3.4, 0.4], "facing": 115, "lens": 85, "height": 1.5, "kind": "over_shoulder", "on": "yangye", "pair": "e_c"},
        "e_c": {"at": [0.9, 3.4], "facing": -60, "lens": 85, "height": 1.5, "kind": "over_shoulder", "on": "luozhen", "pair": "e_b"},
        "e_d": {"at": [3.0, 0.5], "facing": -50, "lens": 85, "height": 1.2, "kind": "insert", "on": "key_ring"},
    },
    "staging": {"places": {"luozhen": {"at": "wall", "facing": "yangye"}, "yangye": {"at": "door", "facing": "luozhen"}},
                "pattern": "I", "owner": "luozhen"},
}
SHOTS = [{"id": "S06", "scene": "apartment", "camera_setup": "e_a"}, {"id": "S07", "scene": "apartment", "camera_setup": "e_b"}]


def run(scene, shots=SHOTS, props=None):
    return SS.problems({scene["id"]: scene}, shots, props)


def changed(**paths):
    """GOOD with some values replaced; a key 'a.b.c' walks into the dict; value None deletes the key."""
    s = copy.deepcopy(GOOD)
    for path, value in paths.items():
        node = s
        *head, last = path.split("__")
        for k in head:
            node = node[k]
        if value is None:
            node.pop(last, None)
        else:
            node[last] = value
    return s


check("the spec's example passes", run(GOOD), [])
check("an older scene with no staging block is silent", run(changed(staging=None), [{"id": "S1", "scene": "apartment", "camera_setup": "nope"}]), [])

# D2: places
check("no place", ids(run(changed(staging__places__yangye=None))), [("scene apartment, yangye", "D2", "must")])
check("place on a mark that does not exist", ids(run(changed(staging__places__yangye={"at": "sofa", "facing": "luozhen"}))),
      [("scene apartment, yangye", "D2", "must")])
found = run(changed(staging__places__yangye={"at": "door"}))
check("no facing", ids(found), [("scene apartment, yangye", "D2", "must")])
check("the text names the valid choices", "wall, door, table, luozhen" in found[0][3], True)
check("facing oneself is not a facing", ids(run(changed(staging__places__yangye={"at": "door", "facing": "yangye"}))),
      [("scene apartment, yangye", "D2", "must")])
check("degrees are a facing", run(changed(staging__places__yangye={"at": "door", "facing": 270})), [])
check("a place for a stranger", ids(run(changed(staging__places__ghost={"at": "door", "facing": "wall"}))), [("scene apartment", "D2", "must")])

# D1: pattern
found = run(changed(staging__pattern=None))
check("pattern missing", ids(found), [("scene apartment", "D1", "must")])
check("pattern choices are listed", "I, A, L, single, none" in found[0][3], True)
check("pattern not on the list", ids(run(changed(staging__pattern="circle"))), [("scene apartment", "D1", "must")])
check("A with two people", ids(run(changed(staging__pattern="A"))), [("scene apartment", "D1", "must"), ("scene apartment", "D3", "must")])
check("single with two people", ids(run(changed(staging__pattern="single"))), [("scene apartment", "D1", "must")])
check("none is allowed", run(changed(staging__pattern="none")), [])

# D3: three people
three = changed(cast={"luozhen": "罗真", "yangye": "杨也", "mother": "母亲"},
                staging__places__mother={"at": "table", "facing": "luozhen"}, staging__pattern="A")
check("three people, no pairs", ids(run(three)), [("scene apartment", "D3", "must")])
three["staging"]["exchanges"] = [{"pair": ["luozhen", "yangye"], "beats": ["B08"]}, {"pair": ["luozhen", "mother"], "beats": ["B09"]}]
check("three people with pairs", run(three), [])
three["staging"]["exchanges"] = [{"pair": ["luozhen", "ghost"]}, {"pair": ["mother", "mother"]}, {"pair": ["luozhen"]}]
check("bad pairs", [f[1] for f in run(three)], ["D3", "D3", "D3"])
check("I with three people needs the pairs too", ids(run(changed(cast={"a": "A", "b": "B", "c": "C"},
      staging={"places": {k: {"at": "wall", "facing": "door"} for k in "abc"}, "pattern": "I", "owner": "neutral"},
      cameras={"m": {"at": [0, 0], "kind": "master"}}), shots=[])), [("scene apartment", "D3", "must")])

# C1: owner
found = run(changed(staging__owner=None))
check("owner missing", ids(found), [("scene apartment", "C1", "must")])
check("owner choices are listed", "luozhen, yangye, neutral" in found[0][3], True)
check("owner not in the scene", ids(run(changed(staging__owner="mother"))), [("scene apartment", "C1", "must")])
check("neutral is a choice", [f for f in run(changed(staging__owner="neutral")) if f[2] == "must"], [])

# D4: kinds and subjects
check("kind missing", ids(run(changed(cameras__e_a__kind=None))), [("scene apartment", "D6", "advice"), ("scene apartment, setup e_a", "D4", "must")])
check("kind not on the list", [f[1] for f in run(changed(cameras__e_d__kind="closeup"))], ["D4"])
check("a single with no subject", ids(run(changed(cameras__e_b__on=None))), [("scene apartment, setup e_b", "D4", "must")])
check("a single on a prop is refused", ids(run(changed(cameras__e_b__on="key_ring"))), [("scene apartment, setup e_b", "D4", "must")])
check("an insert on a prop, a mark or a person", [run(changed(cameras__e_d__on=x)) for x in ("key_ring", "table", "luozhen")], [[], [], []])
check("an insert on nothing known", ids(run(changed(cameras__e_d__on="vase"))), [("scene apartment, setup e_d", "D4", "must")])
check("props can be passed in", run(changed(cameras__e_d__on="vase"), props={"vase"}), [])
check("a master needs no subject", run(changed(cameras__e_a__on=None)), [])

# D5: pairs
check("pair that does not exist", ids(run(changed(cameras__e_b__pair="e_z", cameras__e_c__pair=None))), [("scene apartment, setup e_b", "D5", "must")])
check("pair not returned", ids(run(changed(cameras__e_c__pair=None))), [("scene apartment, setup e_b", "D5", "must")])
check("pair of two kinds", [f[1] for f in run(changed(cameras__e_c__kind="pov_single"))], ["D5", "D5"])
check("pair on the same person", [f[1] for f in run(changed(cameras__e_c__on="yangye"))], ["D5", "D5"])
check("pair with itself", ids(run(changed(cameras__e_b__pair="e_b", cameras__e_c__pair=None))), [("scene apartment, setup e_b", "D5", "must")])

# D4: a shot cannot invent a setup
found = run(GOOD, SHOTS + [{"id": "S08", "scene": "apartment", "camera_setup": "cam_new"}, {"id": "S09", "scene": "gallery", "camera_setup": "x"},
                           {"id": "S10", "scene": "apartment", "camera_setup": "cam_cut", "status": "cut"}])
check("a shot with an invented setup", ids(found), [("S08", "D4", "must")])
check("it lists the scene's setups", "e_a, e_b, e_c, e_d" in found[0][3], True)

# D6 and C2: advice
check("no master", ids(run(changed(cameras__e_a__kind="profile"))), [("scene apartment", "D6", "advice")])
tight = changed(cameras__e_b__lens=200)                      # the setup on him is much tighter than the one on her
found = run(tight)
check("the owner is not the closest", ids(found), [("scene apartment", "C2", "advice")])
check("it names both setups", "e_b" in found[0][3] and "e_c" in found[0][3] and "罗真" in found[0][3], True)
check("the owner closer is fine", run(changed(cameras__e_c__lens=135)), [])
check("neutral has no owner to compare", run(changed(cameras__e_b__lens=200, staging__owner="neutral")), [])

# worked out, never asked
check("inside or outside", [SS.inside(k) for k in ("over_shoulder", "pov_single", "master", "profile", "angled_single", "insert", "follow")],
      ["inside", "inside", "outside", "outside", "outside", None, None])
check("lines", SS.lines([("scene a", "D1", "must", "x"), ("scene a", "C2", "advice", "y")], "advice"), ["scene a: y (rubric C2)"])

if FAILS:
    print("\n".join(FAILS))
    sys.exit(1)
print("staging sheet: all checks pass")
