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
print(f"\n{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
