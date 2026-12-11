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


# The apartment entry of 罗真与杨也, read out of the spec itself, so the spec's example can never drift from the checks.
# (Review, Dec 10: the first test used a copy of the example with the cat removed, and the real example failed.)
import re  # noqa: E402

import yaml  # noqa: E402

SPEC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "specs", "SPEC-staging-sheet-2026-12-10.md")
with open(SPEC, encoding="utf-8") as fh:
    GOOD = yaml.safe_load(re.search(r"```yaml\n(.*?)```", fh.read(), re.S).group(1))["scenes"][0]
check("the spec example has the cat as a bystander", (sorted(GOOD["cast"]), GOOD["staging"]["bystanders"]), (["cat", "luozhen", "yangye"], ["cat"]))
SHOTS = [{"id": "S06", "scene": "apartment", "camera_setup": "e_a"}, {"id": "S07", "scene": "apartment", "camera_setup": "e_b"}]


def run(scene, shots=SHOTS, props=None, aim=False):
    """The findings; D9 (where the camera points) is left out unless asked for, so the other rules' tests move the people freely."""
    return [f for f in SS.problems({scene["id"]: scene}, shots, props) if aim or f[1] not in ("D9", "D10")]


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
check("the text names the valid choices", "wall, door, table, inner_door, luozhen, cat" in found[0][3], True)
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
three = changed(cast={"luozhen": "罗真", "yangye": "杨也", "mother": "母亲", "cat": "奶牛猫"},
                staging__places__mother={"at": "table", "facing": "luozhen"}, staging__pattern="A")
check("three people, no pairs", ids(run(three)), [("scene apartment", "D3", "must")])
three["staging"]["exchanges"] = [{"pair": ["luozhen", "yangye"], "beats": ["B08"]}, {"pair": ["luozhen", "mother"], "beats": ["B09"]}]
check("three people with pairs", run(three), [])
three["staging"]["exchanges"] = [{"pair": ["luozhen", "ghost"]}, {"pair": ["mother", "mother"]}, {"pair": ["luozhen"]}]
check("bad pairs", [f[1] for f in run(three)], ["D3", "D3", "D3"])
check("I with three people needs the pairs too", ids(run(changed(cast={"a": "A", "b": "B", "c": "C"}, recurring_props=None,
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
check("a single with no subject", ids(run(changed(cameras__e_b__subject=None))), [("scene apartment, setup e_b", "D4", "must")])
check("a single on a prop is refused", ids(run(changed(cameras__e_b__subject="key_ring"))), [("scene apartment, setup e_b", "D4", "must")])
check("an insert on a prop, a mark or a person", [run(changed(cameras__e_d__subject=x)) for x in ("key_ring", "table", "luozhen")], [[], [], []])
check("an insert on nothing known", ids(run(changed(cameras__e_d__subject="vase"))), [("scene apartment, setup e_d", "D4", "must")])
check("props can be passed in", run(changed(cameras__e_d__subject="vase"), props={"vase"}), [])
check("a master needs no subject", run(changed(cameras__e_a__subject=None)), [])

# D5: pairs
check("pair that does not exist", ids(run(changed(cameras__e_b__pair="e_z", cameras__e_c__pair=None))), [("scene apartment, setup e_b", "D5", "must")])
check("pair not returned", ids(run(changed(cameras__e_c__pair=None))), [("scene apartment, setup e_b", "D5", "must")])
check("pair of two kinds", [f[1] for f in run(changed(cameras__e_c__kind="pov_single"))], ["D5", "D5"])
check("pair on the same person", [f[1] for f in run(changed(cameras__e_c__subject="yangye"))], ["D5", "D5"])
check("pair with itself", ids(run(changed(cameras__e_b__pair="e_b", cameras__e_c__pair=None))), [("scene apartment, setup e_b", "D5", "must")])

# D4: a shot cannot invent a setup
found = run(GOOD, SHOTS + [{"id": "S08", "scene": "apartment", "camera_setup": "cam_new"}, {"id": "S09", "scene": "gallery", "camera_setup": "x"},
                           {"id": "S10", "scene": "apartment", "camera_setup": "cam_cut", "status": "cut"}])
check("a shot with an invented setup", ids(found), [("S08", "D4", "must")])
check("it lists the scene's setups", "e_a, e_b, e_c, e_d" in found[0][3], True)

# D6 and C2: advice
check("no master", ids(run(changed(cameras__e_a__kind="profile"))), [("scene apartment", "D6", "advice"), ("scene apartment", "S10", "advice")])
tight = changed(cameras__e_b__lens=200)                      # the setup on him is much tighter than the one on her
found = run(tight)
check("the owner is not the closest", ids(found), [("scene apartment", "C2", "advice")])
check("it names both setups", "e_b" in found[0][3] and "e_c" in found[0][3] and "罗真" in found[0][3], True)
check("the owner closer is fine", run(changed(cameras__e_c__lens=135)), [])
check("neutral has no owner to compare", run(changed(cameras__e_b__lens=200, staging__owner="neutral")), [])

# who counts: a bystander is in the scene and out of the pattern
no_list = changed(staging__bystanders=None)
check("the cat not listed as a bystander makes three people", ids(run(no_list)), [("scene apartment", "D3", "must")])
check("that message says where a watcher goes", "bystanders" in run(no_list)[0][3], True)
check("a bystander cannot own the scene", ids(run(changed(staging__owner="cat"))), [("scene apartment", "C1", "must")])
check("a bystander still needs a place", ids(run(changed(staging__places__cat=None))), [("scene apartment, cat", "D2", "must")])
check("a bystander can be the subject of a single", run(changed(cameras__e_d__kind="angled_single", cameras__e_d__subject="cat")), [])
check("a bystander who is not in the cast", ids(run(changed(staging__bystanders=["cat", "dog"]))), [("scene apartment", "D1", "must")])
check("bystanders in the wrong shape", ids(run(changed(staging__bystanders="cat")))[0], ("scene apartment", "D1", "must"))
check("people()", sorted(SS.people(GOOD)), ["luozhen", "yangye"])

# a name that is both a mark and a person cannot be faced
both = changed(marks__luozhen=[1.0, 1.0])
check("mark and person share a name", ("scene apartment", "D2", "must") in ids(run(both)), True)

# over the shoulder: the message says whose face
check("over the shoulder says whose face", "whose face the camera sees" in run(changed(cameras__e_b__subject=None))[0][3], True)

# malformed values become problems and never raise (a model writes this sheet)
check("lens as '85mm' is read", run(changed(cameras__e_b__lens="85mm", cameras__e_c__lens="85")), [])
check("lens as words", ids(run(changed(cameras__e_b__lens="long"))), [("scene apartment, setup e_b", "D4", "must")])
check("height as a list", ids(run(changed(cameras__e_b__height=[1.5]))), [("scene apartment, setup e_b", "D4", "must")])
check("at as a mark name", ids(run(changed(cameras__e_a__at="wall"))), [("scene apartment, setup e_a", "D4", "must")])
check("facing as [x, y]", ids(run(changed(staging__places__yangye={"at": "door", "facing": [3.2, 1.0]}))), [("scene apartment, yangye", "D2", "must")])
check("a list where a name belongs", [f[1] for f in run(changed(cameras__e_d__subject=["key_ring"]))], ["D4"])
check("a setup that is not a mapping", ids(run(changed(cameras__e_d="insert on the key ring"))), [("scene apartment, setup e_d", "D4", "must")])
check("places in the wrong shape", ("scene apartment", "D2", "must") in ids(run(changed(staging__places=["luozhen", "yangye"]))), True)
check("exchanges in the wrong shape", ("scene apartment", "D3", "must") in ids(run(changed(staging__exchanges="luozhen and yangye"))), True)

JUNK = [None, "", "x", 0, 3.5, True, [], [1, 2], ["a", ["b"]], {}, {"a": 1}, {"pair": None}, [{"pair": [[], {}]}], "85mm", [None, None]]
paths = ["cast", "marks", "cameras", "recurring_props", "line", "staging__places", "staging__places__yangye", "staging__places__yangye__at",
         "staging__places__yangye__facing", "staging__bystanders", "staging__pattern", "staging__owner", "staging__exchanges",
         "cameras__e_b", "cameras__e_b__kind", "cameras__e_b__subject", "cameras__e_b__pair", "cameras__e_b__at", "cameras__e_b__lens",
         "cameras__e_b__height", "marks__wall", "staging__whole_space", "staging__whole_space__setup", "staging__whole_space__when",
         "staging__moves", "staging__crossing", "staging__coverage", "staging__coverage__B06"]
crashes = []
for path in paths:
    for junk in JUNK:
        try:
            found = SS.problems({"apartment": changed(**{path: junk})}, SHOTS + [
                {"id": "S9", "scene": "apartment", "camera_setup": junk, "beat": junk, "camera_move": junk, "move_purpose": junk,
                 "blocking": {"luozhen": junk, "yangye": {"at": junk, "end": junk}}},
                {"id": junk, "scene": junk, "blocking": junk}, junk], slice3=True)
            bad = [f for f in found if not (isinstance(f, tuple) and len(f) == 4 and all(isinstance(x, str) for x in f))]
            if bad:
                crashes.append((path, junk, "bad row"))
        except Exception as e:      # noqa: BLE001 - the point of the test
            crashes.append((path, junk, repr(e)[:80]))
check(f"no malformed value crashes the checks ({len(paths) * len(JUNK)} cases)", crashes[:5], [])
check("junk at the top", [SS.problems(x) for x in ({}, {"a": None}, {"a": "scene"}, {"a": {"staging": "yes"}})], [[], [], [], []])

# ---- the five small gaps from the second review -------------------------------------------------------------------
check("a negative lens", ids(run(changed(cameras__e_b__lens=-85))), [("scene apartment, setup e_b", "D4", "must")])
check("a lens no camera has", ids(run(changed(cameras__e_c__lens=5000))), [("scene apartment, setup e_c", "D4", "must")])
check("a camera under the floor", ids(run(changed(cameras__e_b__height=-1))), [("scene apartment, setup e_b", "D4", "must")])
check("staging with no cameras", ("scene apartment", "D4", "must") in ids(run(changed(cameras=None, staging__whole_space=None,
      staging__coverage=None), shots=[])), True)
check("a shot whose scene is written '2' matches scene id 2",
      ids(SS.problems({2: dict(GOOD, id=2)}, [{"id": "S1", "scene": "2", "camera_setup": "nope"}])), [("S1", "D4", "must")])
check("a mark and a prop share a name", ("scene apartment", "D4", "must") in ids(run(changed(marks__key_ring=[1.0, 1.0]))), True)

# ---- slice 3: the whole space, crossing, moves, coverage, why the camera moves --------------------------------------
check("slice 3 fields of the spec example pass when required", SS.problems({"apartment": GOOD}, SHOTS, slice3=True), [])
bare = changed(staging__whole_space=None, staging__crossing=None, staging__coverage=None, staging__moves=None)
check("slice 3 fields may be absent by default", run(bare), [])
check("and are required when asked", sorted(f[1] for f in SS.problems({"apartment": bare}, [], slice3=True)), ["D7", "S10", "S2"])

check("whole space names no setup", ids(run(changed(staging__whole_space={"setup": "e_z", "when": "early"}))), [("scene apartment", "S10", "must")])
check("whole space with a bad when", ids(run(changed(staging__whole_space={"setup": "e_a", "when": "later"}))), [("scene apartment", "S10", "must")])
found = run(changed(staging__whole_space={"setup": "e_a", "when": "held_back"}))
check("a held-back master is something for Grace to confirm", ids(found), [("scene apartment", "S10", "advice")])
check("it cites Studio's rule", "master first" in found[0][3], True)
check("whole space on a close-up", ids(run(changed(staging__whole_space={"setup": "e_b", "when": "early"}))), [("scene apartment", "S10", "advice")])

check("crossing none", run(changed(staging__crossing="none")), [])
check("crossing with a bad method", ids(run(changed(staging__crossing=[{"method": "jump", "beat": "B10"}]))), [("scene apartment", "S2", "must")])
check("crossing with no beat", ids(run(changed(staging__crossing=[{"method": "cutaway"}]))), [("scene apartment", "S2", "must")])
found = run(changed(staging__crossing=[{"method": "person_moves", "beat": "B12"}]))
check("a proper crossing is still something for Grace to confirm", ids(found), [("scene apartment", "S2", "advice")])
check("crossing in the wrong shape", ids(run(changed(staging__crossing="yes, once"))), [("scene apartment", "S2", "must")])

check("a move by a stranger", ids(run(changed(staging__moves=[{"who": "ghost", "from": "door", "to": "wall", "beat": "B07"}]))), [("scene apartment", "P6", "must")])
check("a move to nowhere", ids(run(changed(staging__moves=[{"who": "yangye", "from": "door", "to": "sofa", "beat": "B07"}]))), [("scene apartment", "P6", "must")])
check("a move that goes nowhere", ids(run(changed(staging__moves=[{"who": "yangye", "from": "door", "to": "door", "beat": "B07"}]))), [("scene apartment", "P6", "must")])
check("a move with no beat", ids(run(changed(staging__moves=[{"who": "yangye", "from": "door", "to": "wall"}]))), [("scene apartment", "P6", "must")])
# she is at the wall on the sheet; a shot puts her at the table with no move listed (the Dec 9 fault)
jump = SHOTS + [{"id": "S25", "scene": "apartment", "camera_setup": "e_a", "blocking": {"luozhen": {"at": "table", "facing": "table"}}}]
found = run(GOOD, jump)
check("a person who is somewhere new with no move", ids(found), [("S25", "P6", "must")])
check("it says the move to add", "from: wall, to: table" in found[0][3], True)
walk = changed(staging__moves=GOOD["staging"]["moves"] + [{"who": "luozhen", "from": "wall", "to": "table", "beat": "B25"}])
check("with the move listed it passes", run(walk, jump), [])
check("a move inside one shot is seen too", ids(run(GOOD, SHOTS + [{"id": "S25", "scene": "apartment", "camera_setup": "e_a",
      "blocking": {"luozhen": {"start": "wall", "end": "table"}}}])), [("S25", "P6", "must")])
check("staying put needs no move", run(GOOD, SHOTS + [{"id": "S20", "scene": "apartment", "camera_setup": "e_a",
      "blocking": {"luozhen": {"at": "wall", "facing": "yangye"}}}]), [])

check("coverage by a setup that does not exist", ids(run(changed(staging__coverage={"B06": ["e_a"], "B08": ["e_z"]}), shots=[])), [("scene apartment", "D7", "must")])
check("a beat with no setups", ids(run(changed(staging__coverage={"B06": []}), shots=[])), [("scene apartment", "D7", "must")])
beats = [{"id": "S06", "scene": "apartment", "camera_setup": "e_a", "beat": "B06 搬家现场"}, {"id": "S08", "scene": "apartment", "camera_setup": "e_b", "beat": "B08 对白"}]
check("shots inside the coverage", run(GOOD, beats), [])
found = run(GOOD, beats + [{"id": "S09", "scene": "apartment", "camera_setup": "e_d", "beat": "B08 对白"}])
check("a shot outside its beat's coverage", ids(found), [("S09", "D7", "must")])
check("it lists the beat's setups", "e_b, e_c" in found[0][3], True)
check("a shot in a beat the sheet does not cover", ids(run(GOOD, beats + [{"id": "S30", "scene": "apartment", "camera_setup": "e_a", "beat": "B30"}])), [("S30", "D7", "must")])
check("coverage keys may carry the beat's title", run(changed(staging__coverage={"B06 搬家现场": ["e_a"], "B08 对白": "e_b"}), beats), [])

moving = [{"id": "S07", "scene": "apartment", "camera_setup": "e_a", "camera_move": "push_in"}]
check("a moving shot needs no reason until slice 3", run(GOOD, moving), [])
check("and needs one in slice 3", ids(SS.problems({"apartment": GOOD}, moving, slice3=True)), [("S07", "C5", "must")])
check("a reason from the list", SS.problems({"apartment": GOOD}, [dict(moving[0], move_purpose="reveal")], slice3=True), [])
check("a reason not on the list", ids(run(GOOD, [dict(moving[0], move_purpose="looks cool")])), [("S07", "C5", "must")])
check("a reason on a still shot", ids(run(GOOD, [{"id": "S07", "scene": "apartment", "camera_setup": "e_a", "camera_move": "static", "move_purpose": "follow"}])), [("S07", "C5", "must")])
check("beat_id", [SS.beat_id(x) for x in ("B08 对白", "B08", 8, "", None, ["B08"])], ["B08", "B08", "8", None, None, None])

# ---- the third review's fixes (Dec 10) ---------------------------------------------------------------------------------
check("beat ids as real beat fields write them", [SS.beat_id(x) for x in ("B06·开场", "b06", "B06：x", "S2-B5 she turns", "B06, B07", "she lays a path of light", "Benchmark: x")],
      ["B06", "B06", "B06", "S2-B5", "B06", None, None])
check("a shot whose beat is free text is not judged against coverage", run(GOOD, [{"id": "S40", "scene": "apartment", "camera_setup": "e_a", "beat": "she lays a path of light"}]), [])
check("a huge integer does not crash", ids(run(changed(cameras__e_a__lens=10 ** 400))), [("scene apartment, setup e_a", "D4", "must")])
check("lens 8 and height 0 are allowed", run(changed(cameras__e_b__lens=8, cameras__e_b__height=0)), [])
check("lens 7 is not", ids(run(changed(cameras__e_b__lens=7))), [("scene apartment, setup e_b", "D4", "must")])
check("a floor-level camera is not refused", [f for f in run(changed(cameras__e_d__height=0)) if f[2] == "must"], [])
still = [{"id": "S07", "scene": "apartment", "camera_setup": "e_a", "camera_move": m} for m in ("rack_focus", "locked off", "Fixed", "static shot")]
check("still camera moves are not asked for a reason", SS.problems({"apartment": GOOD}, still, slice3=True), [])
check("a purpose with no camera_move written yet is not an error", run(GOOD, [{"id": "S07", "scene": "apartment", "camera_setup": "e_a", "move_purpose": "follow"}]), [])
nocams = changed(cameras=None)
check("no cameras: one row, not a cascade", sorted({f[1] for f in run(nocams, shots=[]) if f[2] == "must"}), ["D4"])
check("whole_space as a bare name", "{setup, when}" in run(changed(staging__whole_space="e_a"))[0][3], True)
check("an insert reads 'an insert'", "an insert" in run(changed(staging__whole_space={"setup": "e_d", "when": "early"}))[0][3], True)

# worked out, never asked
check("inside or outside", [SS.inside(k) for k in ("over_shoulder", "pov_single", "master", "profile", "angled_single", "insert", "follow")],
      ["inside", "inside", "outside", "outside", "outside", None, None])
check("lines", SS.lines([("scene a", "D1", "must", "x"), ("scene a", "C2", "advice", "y")], "advice"), ["scene a: y (rubric C2)"])

# D9: a camera has to point at somebody (0 faces +x, counterclockwise), the way the plan check reads it
check("the spec example's cameras all point at people", [f for f in run(GOOD, aim=True) if f[1] == "D9"], [])
compass = changed(**{"cameras__e_a__facing": -60})
d9 = [f for f in run(compass, aim=True) if f[1] == "D9"]
check("a setup aimed a quarter turn off is a must, with the way to turn", (len(d9), d9 and "try about" in d9[0][3]), (1, True))
check("an insert on a prop is not aimed at people", [f for f in run(changed(**{"cameras__e_d__facing": 200}), aim=True) if f[1] == "D9" and "e_d" in f[0]], [])
check("a malformed facing does not crash it", [f[1] for f in run(changed(**{"cameras__e_a__facing": "north"}), aim=True) if f[1] == "D9"], [])

# D10: every person a setup must hold is in its frame, by the plan check's own projection
check("the spec example's setups hold their people", [f for f in run(GOOD, aim=True) if f[1] == "D10"], [])
d10 = [f for f in run(changed(**{"cameras__e_a__facing": 0}), aim=True) if f[1] == "D10"]
check("a master that cuts someone off is a must that says how to fix it", (len(d10), d10 and "Turn it to about" in d10[0][3]), (1, True))
check("a single on one person is not asked to hold the other", [f for f in run(changed(**{"cameras__e_b__facing": 45}), aim=True) if f[1] == "D10"], [])
import blocking as _B
wide = changed(**{"cameras__e_a__facing": 0})
fixed = dict(wide)
fixed["cameras"] = dict(wide["cameras"]); fixed["cameras"]["e_a"] = dict(wide["cameras"]["e_a"], facing=92)
check("the same test as the plan check", SS.in_frame(fixed, fixed["cameras"]["e_a"])[0], ["luozhen", "yangye"])
check("and it agrees with blocking.project", _B.project({"at": [4.5, -3.5], "facing": 92, "lens": 35}, [3.2, 1.0])[0] is not None, True)

# D8: more than 5 setups is refused
many = changed()
many["cameras"] = dict(many["cameras"], **{f"x{i}": dict(many["cameras"]["e_a"]) for i in range(3)})
check("more than 5 setups is a must", [f[:3] for f in run(many) if f[1] == "D8"], [("scene apartment", "D8", "must")])
check("and 5 is allowed", [f for f in run(changed()) if f[1] == "D8"], [])

# P7: a scene over several rooms lists its moves, or says why nobody leaves a mark
rooms = changed(floor_plan={"look-a": "hall", "look-b": "lounge", "look-c": "corridor"})
nomoves = changed(floor_plan=rooms["floor_plan"]); nomoves["staging"] = {k: v for k, v in GOOD["staging"].items() if k != "moves"}
check("three rooms and no moves is a must", [f[:3] for f in run(nomoves) if f[1] == "P7"], [("scene apartment", "P7", "must")])
nomoves["staging"]["stays_put"] = "they talk across the hall and never leave their marks"
check("a stated reason clears it", [f for f in run(nomoves) if f[1] == "P7"], [])
check("one room needs no moves", [f for f in run(changed(staging=dict(GOOD["staging"], moves=None)))if f[1] == "P7"], [])
check("rooms counted from a stated count", SS._rooms({"floor_plan": {"房间数: 3": None}}), 3)

# Dec 11 (tester): an over-the-shoulder aimed at where he STARTS does not hold him after he walks (S09, S10 on luozhen-yangye-3)
walk = {"id": "flat", "cast": {"a": "A", "b": "B"}, "marks": {"far": [6.5, 1.6], "door": [0.5, 0.3], "wall": [1.6, 1.6]},
        "cameras": {"ots": {"at": [1.6, 2], "lens": 50, "height": 1.5, "kind": "over_shoulder", "subject": "b"}},
        "staging": {"places": {"a": {"at": "wall", "facing": "b"}, "b": {"at": "far", "facing": "a"}}}}
aimed = SS.aim_cameras(walk)
check("aimed at his starting place, the setup holds him there", SS.holds_at(aimed, aimed["cameras"]["ots"], "far"), True)
check("and does not hold him at the door", SS.holds_at(aimed, aimed["cameras"]["ots"], "door"), False)
walk["cameras"]["ots"]["subject_at"] = "door"
aimed = SS.aim_cameras(walk)
check("with subject_at the setup is aimed at the door", SS.holds_at(aimed, aimed["cameras"]["ots"], "door"), True)
check("and the staging check holds it to that mark", [f for f in SS.problems({"flat": aimed}) if f[1] in ("D9", "D10")], [])

if FAILS:
    print("\n".join(FAILS))
    sys.exit(1)
print("staging sheet: all checks pass")
