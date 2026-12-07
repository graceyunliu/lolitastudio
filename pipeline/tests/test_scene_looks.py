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
# deterministic look lock: the bible's never list refuses prompts that contradict it
import yaml, images
os.makedirs(os.path.join(d, "bibles"))
yaml.safe_dump({"characters": {"罗真": {"age_28_scenes2_3": {"hair": "高丸子头，盘在头顶", "never": ["低位丸子头", "low bun"]}}}},
               open(os.path.join(d, "bibles", "characters.yaml"), "w"), allow_unicode=True)
check("a ruled-out look is found in a scene it applies to", images.look_violations(d, [("罗真", 2)], "罗真，低位丸子头，针织衫") == [("罗真", 2, "低位丸子头")])
check("matching is case-insensitive for English", images.look_violations(d, [("罗真", 3)], "a Low Bun") != [])
check("other scenes are not affected", images.look_violations(d, [("罗真", 1)], "低位丸子头") == [])
p = {"_dir": d, "masters": []}
try:
    images.shot_prompt(p, {}, {"id": "S09", "scene": 2, "blocking": {"罗真": {}}, "decision": "her low bun soft"}, aspect="16:9"); refused = False
except SystemExit:
    refused = True
check("a still prompt with a ruled-out look is refused", refused)
import capability_runner
yaml.safe_dump({"shots": [{"id": "S09", "scene": 2, "blocking": {"罗真": {}}}]}, open(os.path.join(d, "shots.yaml"), "w"), allow_unicode=True)
gp = capability_runner.group_look_problems(d, {"shots": ["S09"]}, "罗真低位丸子头")
check("a beat prompt with a ruled-out look is flagged by the prompt check", len(gp) == 1 and "低位丸子头" in gp[0], gp)
check("a clean beat prompt is not", capability_runner.group_look_problems(d, {"shots": ["S09"]}, "罗真高丸子头") == [])
src = open(os.path.join(os.path.dirname(sc.__file__), "lgc.py"), encoding="utf-8").read()
check("sending a beat checks the look lock", "look_violations(d, _pairs, prompt)" in src)
pr = images.shot_prompt({"_dir": d, "masters": [{"id": "杨也", "kind": "character"}, {"id": "罗真", "kind": "character"}]}, {},
                        {"id": "S11", "scene": 1, "blocking": {"罗真": {}}, "framing": "CU"}, aspect="16:9")
check("a still prompt names who is in frame and rules out anyone else", "People in frame: 罗真 and nobody else" in pr, pr[:200])
pr = images.shot_prompt({"_dir": d, "masters": [{"id": "杨也", "kind": "character"}, {"id": "罗真", "kind": "character"}]}, {},
                        {"id": "S10", "scene": 1, "blocking": {"杨也": {}}, "decision": "罗真's shoulder soft in the foreground"}, aspect="16:9")
check("someone named in the decision counts as in frame", "People in frame: 杨也, 罗真" in pr, pr[:200])
yaml.safe_dump({"masters": [{"id": "罗真", "kind": "character"}, {"id": "杨也", "kind": "character"}]}, open(os.path.join(d, "project.yaml"), "w"), allow_unicode=True)
yaml.safe_dump({"shots": [{"id": "S10", "scene": 2, "blocking": {"杨也": {}}, "decision": "罗真's shoulder soft in the foreground"}]}, open(os.path.join(d, "shots.yaml"), "w"), allow_unicode=True)
gp = capability_runner.group_look_problems(d, {"shots": ["S10"]}, "前景是虚化的肩与低位丸子头")
check("the lock covers someone in frame by decision only", len(gp) == 1, gp)
check("the stills check brief names the character bible", "bibles/characters.yaml" in src)
check("Redo on an approved step takes a note and sends the approved version along",
      "revision = {\"answers\"" in open(os.path.join(os.path.dirname(sc.__file__), "studio_preproduction_routes.py"), encoding="utf-8").read())
nw = capability_runner._never_words(d, {"shots": ["S10"]})
check("the engineer brief lists the ruled-out words for people in frame", "低位丸子头" in nw and "not even to rule them out" in nw, nw)
check("the brief includes the line", "{_never_words(directory, group)}" in open(capability_runner.__file__, encoding="utf-8").read())
check("the lock catches the reordered form 「丸子头（低位）」", images.look_violations(d, [("罗真", 2)], "核对她的丸子头（低位，碎发）") != [])
check("the lock does not flag a low camera with a high bun", images.look_violations(d, [("罗真", 2)], "低位机位仰拍，高丸子头盘在头顶") == [])
print(f"{sum(R)} passed, {len(R) - sum(R)} failed"); sys.exit(0 if all(R) else 1)
