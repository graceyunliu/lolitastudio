#!/usr/bin/env python3
"""The stills check compares each person with their approved stills in the same scene, and a bible that disagrees with
those stills goes to Grace (Dec 7, 罗真与杨也: S09 passed with a low bun while S07, S08 and S11 had it on top). No network."""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin"))
import stillscheck as sc
R = []
def check(name, ok, detail=""):
    R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{detail}]"))
d = tempfile.mkdtemp(prefix="scenelooks-"); sd = os.path.join(d, "media", "stills"); os.makedirs(sd)
for f in ("S07.png", "S08.png", "S03.png"):
    open(os.path.join(sd, f), "w").write("x")
shots = [{"id": "S03", "scene": 1, "keeper_still": "S03.png", "blocking": {"罗真": {}}},
         {"id": "S07", "scene": 2, "keeper_still": "S07.png", "blocking": {"杨也": {}, "罗真": {}}},
         {"id": "S08", "scene": 2, "keeper_still": "S08.png", "emotion": {"罗真": "calm"}},
         {"id": "S09", "scene": 2, "blocking": {"罗真": {}}},
         {"id": "S10", "scene": 2, "keeper_still": None, "blocking": {"杨也": {}}}]
r = sc.scene_looks(d, {"_stills_v": sd}, shots, shots[3])
check("same-scene approved stills of the same person are listed", {k: [a for a, _ in v] for k, v in r.items()} == {"罗真": ["S07", "S08"]}, r)
check("other scenes and other people are not", "S03" not in str(r) and "杨也" not in r)
src = open(sc.__file__, encoding="utf-8").read()
check("the brief tells the checker to send a bible contradiction to Grace", "needs Grace" in src and "Look consistency within a scene" in src)
print(f"{sum(R)} passed, {len(R) - sum(R)} failed"); sys.exit(0 if all(R) else 1)
