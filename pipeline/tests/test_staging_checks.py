#!/usr/bin/env python3
"""Staging checks from the checker rubric (D2, D5, D6, D7, D8): plan data only, no pictures, no model."""
import copy
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bin"))
import staging_checks as SC  # noqa: E402

FAILS = []


def check(name, got, want):
    if got != want:
        FAILS.append(f"{name}: got {got!r}, want {want!r}")


def ids(found):
    return sorted((where, rid, level) for where, rid, level, _text in found)


# Two people two metres apart on an east-west line, facing each other. Cameras sit south of the line.
SCENE = {"id": "hall", "cast": {"a": "Ann", "b": "Ben"},
         "marks": {"ma": [0, 0], "mb": [2, 0], "door": [1, 5]},
         "cameras": {
             "wide": {"at": [1, -4], "facing": 90, "lens": 35, "height": 1.5},
             "on_a": {"at": [1.6, -1], "facing": 148, "lens": 85, "height": 1.5},   # looks at Ann from Ben's side
             "on_b": {"at": [0.4, -1], "facing": 32, "lens": 85, "height": 1.5},    # the matching reverse
         }}
BOTH = {"a": {"at": "ma", "facing": "mb"}, "b": {"at": "mb", "facing": "ma"}}
ONLY_A = {"a": {"at": "ma", "facing": "mb"}}
ONLY_B = {"b": {"at": "mb", "facing": "ma"}}


def shot(i, setup, blocking, framing):
    return {"id": f"S{i:02d}", "scene": "hall", "camera_setup": setup, "blocking": copy.deepcopy(blocking), "framing": framing}


GOOD = [shot(1, "wide", BOTH, "WS, 35mm"), shot(2, "on_a", ONLY_A, "CU Ann, 85mm"), shot(3, "on_b", ONLY_B, "CU Ben, 85mm"),
        shot(4, "on_a", ONLY_A, "CU Ann, 85mm"), shot(5, "wide", BOTH, "WS, 35mm")]


def run(shots, scene=SCENE, project=None):
    return SC.problems({scene["id"]: scene}, shots, project=project)


check("a well staged scene is silent", run(GOOD), [])

# D2: a mark with no facing is the one thing that must be fixed
no_face = copy.deepcopy(GOOD)
del no_face[1]["blocking"]["a"]["facing"]
check("D2 missing facing", ids(run(no_face)), [("S02", "D2", "must")])

# D5: the reverse close-up on a longer lens, lower, and twice as far
far = copy.deepcopy(SCENE)
far["cameras"]["on_b"] = {"at": [-1.2, -2], "facing": 32, "lens": 50, "height": 1.0}
found = run(GOOD, far)
check("D5 mismatched pair", ids(found), [("S03", "D5", "advice")])
check("D5 names what differs", all(w in found[0][3] for w in ("lens 85mm against 50mm", "height 1.5 m against 1 m", "distance")), True)
# D5 is silent when the two close-ups are different sizes: that is a choice, not a mismatch
sizes = copy.deepcopy(GOOD)
sizes[2]["framing"] = "MS Ben, 85mm"
check("D5 different sizes are not a pair", ids(run(sizes, far)), [])

# D6: the "master" is on a lens so long that only Ann fits, so no shot holds the pair
tight = copy.deepcopy(SCENE)
tight["cameras"]["wide"] = {"at": [0, -1], "facing": 90, "lens": 135, "height": 1.5}
found = run(GOOD, tight)
check("D6 no shot holds both", ids(found), [("scene hall", "D6", "advice")])
check("D6 names the pair", "Ann and Ben" in found[0][3], True)
# with fewer than three shots there is nothing to cut between, so no master is asked for
check("D6 two shots is too few", ids(run(GOOD[:2], tight)), [])

# D7: every shot from a new position
spread = copy.deepcopy(SCENE)
for n in range(4):
    spread["cameras"][f"c{n}"] = {"at": [1 + 0.3 * n, -4], "facing": 90, "lens": 35, "height": 1.5}
check("D7 no setup reused", ids(run([shot(n + 1, f"c{n}", BOTH, "WS, 35mm") for n in range(4)], spread)), [("scene hall", "D7", "advice")])
check("D7 three shots is too few to judge", ids(run([shot(n + 1, f"c{n}", BOTH, "WS, 35mm") for n in range(3)], spread)), [])

# D8: Ben is in the scene but every camera is behind him
behind = copy.deepcopy(SCENE)
behind["cameras"] = {"over_b": {"at": [4, 0], "facing": 180, "lens": 35, "height": 1.5}}
found = run([shot(1, "over_b", BOTH, "WS"), shot(2, "over_b", BOTH, "WS"), shot(3, "over_b", BOTH, "WS")], behind)
check("D8 only seen from behind", ids(found), [("scene hall", "D8", "advice")])
check("D8 names the person", "Ben" in found[0][3], True)

# not a dialogue scene: one person looks at the other, who looks away (the gallery in 罗真与杨也)
gallery = [shot(n + 1, f"c{n}", {"a": {"at": "ma", "facing": "mb"}, "b": {"at": "mb", "facing": "door"}}, "WS") for n in range(4)]
check("no exchange, no dialogue-staging advice", ids(run(gallery, spread)), [])

# a fight project: two people squared up are not a conversation
fight = {"project": {"modules": ["music_video", "fight"]}}
check("fight project is silent", ids(run([shot(n + 1, f"c{n}", BOTH, "WS, 35mm") for n in range(4)], spread, fight)), [])
check("fight plus dialogue still checks", ids(run([shot(n + 1, f"c{n}", BOTH, "WS, 35mm") for n in range(4)], spread,
                                                {"project": {"modules": ["fight", "dialogue"]}})), [("scene hall", "D7", "advice")])

# cut shots, edit-made shots and shots with no camera are left out; a bad mark name does not crash the check
extra = copy.deepcopy(GOOD) + [dict(shot(7, "c9", BOTH, "WS"), status="cut"), dict(shot(8, "wide", None, "card"), make="edit"),
                               shot(9, "wide", {"a": {"at": "nowhere", "facing": "mb"}}, "WS")]
check("skipped and broken rows", ids(run(extra)), [])

# the report lines
check("lines", SC.lines([("S02", "D2", "must", "x"), ("scene 1", "D7", "advice", "y")], "must"), ["S02: x (rubric D2)"])
check("size_of", [SC.size_of({"framing": f}) for f in ("CU 罗真, 85mm", "过肩二人, 50mm", "MCU, 85mm", "WS 深景深", "ECU 钥匙圈", "Insert 门")],
      ["CU", "OTS", "MCU", "WS", "ECU", None])

if FAILS:
    print("\n".join(FAILS))
    sys.exit(1)
print("staging checks: all checks pass")
