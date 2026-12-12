#!/usr/bin/env python3
"""Dec 11, luozhen-yangye-3, the second night of stills. Three things kept good stills from passing and one stopped
every video prompt:
- the bible written by the visual bibles step keys a look as 「公寓造型（过去线，第2/3场…）」 with 发型/服装/妆容, which
  scene_look did not read, and it was asked by reference id ("luozhen"), which the bible does not know;
- a decision that named a reference id added that id to "People in frame" beside the person it stands for;
- every stills check file in structure/ became required reading for each prompt task.
Free: temp folders, no model call.

    python3 tests/test_dec11_looks_and_reading.py        (from the pipeline folder)
"""
import os, sys, tempfile
import yaml
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin"))
import images, task_pack
R = []
def check(name, ok, detail=""):
    R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{detail}]"))
def dump(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    yaml.safe_dump(value, open(path, "w", encoding="utf-8"), allow_unicode=True, sort_keys=False)

d = tempfile.mkdtemp(prefix="dec11-looks-"); os.makedirs(os.path.join(d, "masters"))
for name in ("luozhen.png", "yangye.png"):
    open(os.path.join(d, "masters", name), "wb").write(b"x")
masters = [{"id": "luozhen", "kind": "character", "file": "masters/luozhen.png", "approved": True, "character": "罗真"},
           {"id": "yangye", "kind": "character", "file": "masters/yangye.png", "approved": True, "character": "杨也"}]
project = {"project": {"id": "t"}, "masters": masters, "_dir": d}
dump(os.path.join(d, "project.yaml"), {"project": {"id": "t"}, "masters": masters})
dump(os.path.join(d, "bibles", "characters.yaml"), {"characters": {
    "罗真": {"基础脸部": "椭圆脸",
            "画廊造型（现在线，第1场）": {"发型": "长发完全放下", "服装": "驼陶色羊毛大衣"},
            "公寓造型（过去线，第2/3场，固定不变）": {"发型": "高丸子头", "妆容": "精致完整妆", "服装": "深莓红色上衣，高腰黑色长裤，赤脚",
                                              "never": ["低丸子"]}},
    "杨也": {"画廊造型（现在线，第1场，首次设定）": {"发型": "短发往后梳", "服装": "炭灰色羊毛大衣"},
            "公寓造型（过去线，第2场，剧本已指定）": {"发型": "略长垂在额前", "服装": "雾藕灰色高领针织衫，深蓝牛仔裤"}},
    "旧": {"age_28_scenes2_3": {"hair": "high bun", "wardrobe": "berry top"}}}})
GALLERY, FLAT = "第1场 · 画廊展厅（现在线，西雅图，日/内）", "第2场+第3场 · 公寓（玄关/客厅/走廊，过去线，傍晚/内，连续空间）"

check("the bible name a reference id stands for", images.bible_name(d, "luozhen") == "罗真" and images.bible_name(d, "罗真") == "罗真")
look = images.scene_look(d, "罗真", FLAT)
check("the visual bibles shape is read for a scene id like 第2场+第3场", look == "高丸子头; 深莓红色上衣，高腰黑色长裤，赤脚; 精致完整妆", look)
check("asked by reference id, the same look comes back", images.scene_look(d, "luozhen", FLAT) == look, images.scene_look(d, "luozhen", FLAT))
check("the gallery look for scene 1", images.scene_look(d, "luozhen", GALLERY) == "长发完全放下; 驼陶色羊毛大衣", images.scene_look(d, "luozhen", GALLERY))
check("a look written for scene 2 alone still covers the joined scene", "雾藕灰" in str(images.scene_look(d, "yangye", FLAT)), images.scene_look(d, "yangye", FLAT))
check("the older key shape still works", images.scene_look(d, "旧", "2") == "high bun; berry top" and images.scene_look(d, "旧", "1") is None)
check("ruled-out words are found by reference id too", images.scene_never(d, "luozhen", FLAT) == ["低丸子"] and images.scene_never(d, "luozhen", GALLERY) == [])

shot = {"id": "S07", "scene": FLAT, "framing": "大广角全景", "blocking": {"罗真": {"start": "玄关灰墙"}, "杨也": {"start": "客厅内门"}},
        "emotion": {"罗真": "平静"}, "decision": "The luozhen picture is for her face only.", "set": "玄关"}
line = images.people_line(project, shot)
check("a reference id in the decision is not a third person", line and "luozhen" not in line and line.startswith("People in frame: 罗真, 杨也 and nobody else"), line)
check("frame_people names each person once", images.frame_people(d, shot) == ["罗真", "杨也"], images.frame_people(d, shot))
solo = {"id": "S26", "scene": FLAT, "framing": "中景", "blocking": {"杨也": {"start": "前门"}}, "decision": "luozhen's soft shoulder is in frame"}
check("a person the decision adds by reference id is added by name", images.frame_people(d, solo) == ["杨也", "罗真"], images.frame_people(d, solo))
prompt = images.shot_prompt(project, {}, shot, aspect="16:9")
check("the prompt asks for the face only and gives the scene's own hair and costume",
      "face and proportions only" in prompt and "罗真: 高丸子头" in prompt and "杨也: 略长垂在额前" in prompt and "keep them identical" not in prompt, prompt[:400])

import videogen
dump(os.path.join(d, "shots.yaml"), {"shots": [shot, {"id": "S01", "scene": "第9场 · 别处", "blocking": {"罗真": {"start": "A"}}}]})
dump(os.path.join(d, "groups.yaml"), {"groups": [{"id": "G2", "shots": ["S07"]}]})
refs, missing = videogen.shot_masters(d, "S07", shot)
check("each picture is labelled face only when the bible dresses that person for the scene",
      [n for _, n, _ in refs] == ["luozhen, " + images.FACE_ONLY_ROLE, "yangye, " + images.FACE_ONLY_ROLE] and not missing, (refs, missing))
refs, _ = videogen.shot_masters(d, "S01", {"id": "S01", "scene": "第9场 · 别处", "blocking": {"罗真": {"start": "A"}}})
check("a scene the bible has no look for keeps the whole-look label", refs and refs[0][1] == "luozhen, " + images.ROLE["character"], refs)
refs, _ = videogen.shot_masters(d, "G2", {"id": "G2", "shots": ["S07"], "refs": ["luozhen", "yangye"]})
check("a beat is labelled by its first shot's scene", refs and all(n.endswith(images.FACE_ONLY_ROLE) for _, n, _ in refs), refs)

root = tempfile.mkdtemp(prefix="dec11-pack-")
pd = os.path.join(root, "pipeline", "projects", "p1")
dump(os.path.join(pd, "groups.yaml"), {"groups": [{"id": "G8", "title": "走向餐桌", "shots": ["S26"]}]})
dump(os.path.join(pd, "shots.yaml"), {"shots": [{"id": "S26", "scene": FLAT}]})
names = ["story.md", "stills-check-2026-12-11.md", "stills-check-2026-12-11.stills.json", "stills-check-2026-12-11-2.md", "stills-check-2026-12-11-2.stills.json"]
for n in names:
    os.makedirs(os.path.join(pd, "structure"), exist_ok=True); open(os.path.join(pd, "structure", n), "w").write("x")
rel = lambda *parts: os.path.join("pipeline", "projects", "p1", *parts)
pack = {"name": "prompt_direction", "digest": "x", "missing": [],
        "sources": [{"source": "structure/", "path": rel("structure", n), "sha256": "0"} for n in names]}
task_dir = os.path.join(pd, "tasks", "t1"); os.makedirs(task_dir)
out = task_pack.scope_pack(pack, pd, root, "G8", task_dir)
read = [os.path.basename(p) for p in out.get("read_sources") or []]
check("a prompt task still reads the story", "story.md" in read, read)
check("old stills check files are not required reading for a prompt task", not [n for n in read if n.startswith("stills-check-")], read)
check("the gate's own list and fingerprint are untouched", out["sources"] == pack["sources"] and out["digest"] == "x")
print(f"{sum(R)} passed, {len(R) - sum(R)} failed"); sys.exit(0 if all(R) else 1)
