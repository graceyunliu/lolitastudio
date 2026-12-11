#!/usr/bin/env python3
"""Setting one shot field never breaks shots.yaml (Dec 7, 罗真与杨也 S09: a saved decision landed inside a two-line note
and Studio could not open the project)."""
import os, sys, tempfile
import yaml
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin"))
import ui, lgc
R = []
def check(name, ok, detail=""):
    R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{detail}]"))
root = tempfile.mkdtemp(prefix="setfield-"); lgc.PROJ = root; os.makedirs(os.path.join(root, "fx"))
f = os.path.join(root, "fx", "shots.yaml")
open(f, "w").write("""shots:
- id: S09
  locks:
  - prop
  notes: a long note that wraps onto
    a second line
- id: S10
  notes: short
""")
check("decision after a two-line note", ui.set_shot_field("fx", "S09", "decision", "her face visible", after="notes"))
s = yaml.safe_load(open(f))["shots"]
check("the file still reads and keeps both fields", s[0]["decision"] == "her face visible" and s[0]["notes"].endswith("second line"), s[0])
check("after a list field", ui.set_shot_field("fx", "S10", "decision", "x", after="locks") and yaml.safe_load(open(f))["shots"][1]["decision"] == "x")
old = os.path.join(root, "old.png"); open(old, "w").write("x"); os.utime(old, (1e9, 1e9))
check("stills older than a saved decision are remade", lgc._before_decision({"decision_at": "2026-12-07T13:40:00"}, [old]))
check("no decision time, no remake", not lgc._before_decision({"decision": "x"}, [old]))
new = os.path.join(root, "new.png"); open(new, "w").write("x")
check("the stills check covers only stills made after the decision", lgc.stills_to_check({"id": "S09", "decision_at": "2026-12-07T13:40:00"}, [old, new]) == [new])
# Dec 11, luozhen-yangye-3: "Add to this shot" answered "Studio could not save this change to the shot" on every shot.
# The plan's shots.yaml is written by safe_dump: a list field is "  refs:" then "  - x" lines, and a text with a line
# break is a quoted text with a blank line in it.
plan = {"shots": [{"id": "S01", "subject_action": "罗真静立", "blocking": {"罗真": {"start": "ARTWORK_FRONT"}},
                   "set": "画廊展厅：白墙\n远墙挂画", "refs": ["artwork", "bench"], "caption": "五年后"},
                  {"id": "S02", "set": "同展厅", "locks": ["罗真：长发放下"]}], "provenance": {"task": "t"}}
open(f, "w", encoding="utf-8").write(yaml.safe_dump(plan, allow_unicode=True, sort_keys=False))
check("a list field that is already a list can be replaced", ui.set_shot_field("fx", "S01", "refs", ["artwork", "bench", "luozhen: face only"], after="set"))
s = yaml.safe_load(open(f, encoding="utf-8"))["shots"]
check("the new list is saved and nothing else in the shot changed",
      s[0]["refs"] == ["artwork", "bench", "luozhen: face only"] and all(s[0][k] == plan["shots"][0][k] for k in plan["shots"][0] if k != "refs"), s[0])
check("a new field after a text with a line break", ui.set_shot_field("fx", "S01", "decision", "two people only", after="set"))
s = yaml.safe_load(open(f, encoding="utf-8"))["shots"]
check("the text with the line break is whole and the new field is its own field",
      s[0]["set"] == plan["shots"][0]["set"] and s[0]["decision"] == "two people only", s[0])
check("a list field can be removed whole", ui.set_shot_field("fx", "S01", "refs", None) and "refs" not in yaml.safe_load(open(f, encoding="utf-8"))["shots"][0])
check("the next shot and the file's other keys are untouched",
      yaml.safe_load(open(f, encoding="utf-8"))["shots"][1] == plan["shots"][1] and yaml.safe_load(open(f, encoding="utf-8"))["provenance"] == {"task": "t"})
check("a new field after a list field lands after its items",
      ui.set_shot_field("fx", "S02", "refs", ["luozhen"], after="locks") and yaml.safe_load(open(f, encoding="utf-8"))["shots"][1] == {**plan["shots"][1], "refs": ["luozhen"]})
print(f"{sum(R)} passed, {len(R) - sum(R)} failed"); sys.exit(0 if all(R) else 1)
