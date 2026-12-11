#!/usr/bin/env python3
"""A reference added "For 罗真" is sent with her shots (Dec 11, luozhen-yangye-3: the References tab files an uploaded
picture under a Latin id with `character: 罗真`; stills and takes only read `cast:`, so every drawer said "Masters sent
with it: none", the first six stills came back with the wrong people, and the stills check refused all of them)."""
import os, sys, tempfile
import yaml
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin"))
import videogen, images
R = []
def check(name, ok, detail=""):
    R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{detail}]"))
d = tempfile.mkdtemp(prefix="charmasters-"); os.makedirs(os.path.join(d, "masters"))
for name in ("luozhen.png", "yangye.png", "cat.png", "pair.png", "old.png"):
    open(os.path.join(d, "masters", name), "wb").write(b"x")
masters = [{"id": "luozhen", "kind": "character", "file": "masters/luozhen.png", "approved": True, "character": "罗真"},
           {"id": "yangye", "kind": "character", "file": "masters/yangye.png", "approved": True, "character": "杨也"},
           {"id": "height_pair", "kind": "pair", "file": "masters/pair.png", "approved": True},
           {"id": "奶牛猫", "kind": "creature", "file": "masters/cat.png", "approved": True},
           {"id": "hunter", "kind": "character", "file": "masters/old.png", "approved": True, "cast": ["猎人"]}]
project = {"project": {"id": "t"}, "masters": masters}
yaml.safe_dump(project, open(os.path.join(d, "project.yaml"), "w", encoding="utf-8"), allow_unicode=True, sort_keys=False)
shots = [{"id": "S01", "blocking": {"罗真": {"start": "A"}, "杨也": {"start": "B"}}, "emotion": {"罗真": "平静"}},
         {"id": "S02", "blocking": {"罗真": {"start": "A"}}, "refs": ["height_pair: their relative height only"]},
         {"id": "S03", "blocking": {"奶牛猫": {"start": "C"}, "猎人": {"start": "D"}}},
         {"id": "S04", "framing": "特写", "camera_setup": "钥匙圈insert", "blocking": {"罗真": {"start": "A"}}},
         {"id": "S05", "framing": "insert, 100mm", "camera_setup": "C5", "blocking": {"罗真": {"start": "A"}}}]
yaml.safe_dump({"shots": shots}, open(os.path.join(d, "shots.yaml"), "w", encoding="utf-8"), allow_unicode=True, sort_keys=False)

check("master_people reads character: and cast:", videogen.master_people(masters[0]) == ["罗真"] and videogen.master_people(masters[4]) == ["猎人"]
      and videogen.master_people(masters[2]) == [])
names = [n for n, _ in videogen.shot_master_names(d, "S01", shots[0])]
check("people in the blocking bring the pictures filed for them", names == ["luozhen", "yangye"], names)
refs, missing = videogen.shot_masters(d, "S01", shots[0])
check("both files are sent and nothing is missing", [os.path.basename(p) for p, _, _ in refs] == ["luozhen.png", "yangye.png"] and not missing, (refs, missing))
names = [n for n, _ in videogen.shot_master_names(d, "S02", shots[1])]
check("a refs entry comes first and the person still follows", names == ["height_pair", "luozhen"], names)
names = [n for n, _ in videogen.shot_master_names(d, "S03", shots[2])]
check("an id that is the name itself and an old cast: name both still work", names == ["奶牛猫", "hunter"], names)
why = videogen.shot_master_reasons(d, "S01", shots[0])
check("the drawer can say why each picture is sent", set(why) == {"luozhen", "yangye"}, why)
check("stills pick the same pictures", images.shot_ref_ids(project, shots[0]) == ["luozhen", "yangye"], images.shot_ref_ids(project, shots[0]))
check("a refs entry with a note is read by its id", images.shot_ref_ids(project, shots[1]) == ["luozhen", "height_pair"], images.shot_ref_ids(project, shots[1]))
check("an insert still gets no character picture", images.shot_ref_ids(project, shots[4]) == [], images.shot_ref_ids(project, shots[4]))
check("a setup named '钥匙圈insert' is an insert too", videogen.is_insert(shots[3]) and images.shot_ref_ids(project, shots[3]) == []
      and videogen.shot_master_names(d, "S04", shots[3]) == [], images.shot_ref_ids(project, shots[3]))
print(f"{sum(R)} passed, {len(R) - sum(R)} failed"); sys.exit(0 if all(R) else 1)
