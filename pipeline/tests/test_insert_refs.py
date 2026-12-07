#!/usr/bin/env python3
"""An insert shot (hands, an object) gets no character master, on the stills path and the Dreamina path
(Dec 7, 罗真与杨也 S17: the hand insert came back five times as 罗真's face in her master's scene 1 coat). No network."""
import os, sys, tempfile
import yaml
BIN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin")
sys.path.insert(0, BIN)
import images, videogen

R = []
def check(name, ok, detail=""):
    R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{detail}]"))

d = tempfile.mkdtemp(prefix="insertrefs-")
os.makedirs(os.path.join(d, "masters"))
open(os.path.join(d, "masters", "luo.png"), "wb").write(b"x")
p = {"masters": [{"id": "罗真", "file": "masters/luo.png", "approved": True, "kind": "character"}]}
yaml.safe_dump(p, open(os.path.join(d, "project.yaml"), "w"), allow_unicode=True)
insert = {"id": "S17", "framing": "特写/大特写 insert, 85mm", "blocking": {"罗真": {"start": "table"}}, "emotion": {"罗真": "held"}}
by_setup = {"id": "S17b", "framing": "ECU", "camera_setup": "insert_hand", "blocking": {"罗真": {"start": "table"}}}
person = {"id": "S16", "framing": "CU, 85mm", "blocking": {"罗真": {"start": "table"}}}
asked = dict(insert, refs=["罗真"])
check("insert by framing: no character master on the stills path", images.shot_ref_ids(p, insert) == [], images.shot_ref_ids(p, insert))
check("insert by camera setup: no character master", images.shot_ref_ids(p, by_setup) == [], images.shot_ref_ids(p, by_setup))
check("a close-up of a person still gets the master", images.shot_ref_ids(p, person) == ["罗真"], images.shot_ref_ids(p, person))
check("an insert that lists refs: explicitly keeps them", images.shot_ref_ids(p, asked) == ["罗真"], images.shot_ref_ids(p, asked))
check("insert: no character master on the Dreamina path", videogen.shot_master_names(d, "S17", insert) == [], videogen.shot_master_names(d, "S17", insert))
check("person shot on the Dreamina path keeps the master", [n for n, _ in videogen.shot_master_names(d, "S16", person)] == ["罗真"], videogen.shot_master_names(d, "S16", person))
check("the insert's prompt says the face is out of frame", "no face" in images.shot_prompt(p, {}, insert, aspect="16:9"))
print(f"{sum(R)} passed, {len(R) - sum(R)} failed"); sys.exit(0 if all(R) else 1)
