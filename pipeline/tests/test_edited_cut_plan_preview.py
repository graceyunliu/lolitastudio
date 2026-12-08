"""The film built from the approved plan (its preview render) leads the Edited cut list (2026-11-30, Grace 17:35)."""
import os, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "bin"))
import ui, autoedit, lgc
R = []
def check(n, ok): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n)
pid = "jiuweihu4"
d, p, *_ = lgc.load(pid)
mp4 = sorted(glob.glob(os.path.join(d, "media", "clips", "*.mp4")))[0]
real = autoedit.preview_state
try:
    autoedit.preview_state = lambda _pid: {"state": "edit_done", "file": mp4, "error": None}
    out = ui.edited_cuts(d, p)
    check("the plan's film is first in the list", out and out[0]["key"] == "plan")
    check("it is marked as the current cut and has a file", out[0]["current"] and out[0]["file"] == mp4)
    check("it carries a timeline from the plan", out[0]["timeline"] is None or out[0]["timeline"].get("segments"))
    check("no em dash in its label", "—" not in out[0]["label"])
    autoedit.preview_state = lambda _pid: {"state": "edit_running", "file": None, "error": None}
    out2 = ui.edited_cuts(d, p)
    check("while it is still building it is not listed", not any(x["key"] == "plan" for x in out2))
    autoedit.preview_state = lambda _pid: None
    check("no preview job: nothing added", not any(x["key"] == "plan" for x in ui.edited_cuts(d, p)))
finally:
    autoedit.preview_state = real
# 2026-12-07 (Grace's end-to-end run): the plan drafter ignored every kept beat take, so a film of 13 kept beats drafted as one 3 s card.
st = {"cut": {"items": [{"id": "G01", "file": "/c/G01_v2.mp4", "kind": "beat"}, {"id": "G09", "file": "/c/G09_v3.mp4", "kind": "beat", "fixed": True},
                        {"id": "S04", "file": "/c/S04.mp4", "kind": "clip"}]},
      "shots": [{"id": "S04", "keeper_clip": "/c/S04.mp4"}, {"id": "S05"}, {"id": "S06", "keeper_clip": "/c/S06.mp4"}]}
check("the plan drafter takes kept beat takes as well as shot clips", ui._kept_clips(st) == ["/c/G01_v2.mp4", "/c/S04.mp4", "/c/S06.mp4"])
order = [{"id": "S01", "time": [0, 2]}, {"id": "S02", "time": [2, 8]}, {"id": "S03", "time": [8, 12]}]
sc = autoedit.beat_script(order, [{"shot": "S01", "covers": ["S01", "S02"]}, {"shot": "S03", "covers": ["S03"]}])
check("a beat take covering two shots plans as one shot as long as both", [(x["id"], x["time"]) for x in sc] == [("S01", [0, 8]), ("S03", [8, 12])])
check("shots covered by a beat take are not reported as footage gaps", "S02" not in [x["id"] for x in sc])
check("with no multi-shot beat the shot list is untouched", autoedit.beat_script(order, [{"shot": "S01", "covers": ["S01"]}]) is order)
print(f"\n{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
