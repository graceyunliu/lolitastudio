"""Cut tab: the Edited cut panel shows only edited films, and its Build the cut refuses to render clips in a row (2026-11-30, Grace 17:23)."""
import os, sys, tempfile, shutil
from unittest.mock import patch
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "bin"))
import ui

R = []
def check(name, ok):
    R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name)

tmp = tempfile.mkdtemp(prefix="edcuts-")
try:
    rdir = os.path.join(tmp, "renders"); os.makedirs(rdir)
    for f in ("x-main-compile-both-v1.mp4", "x-main-compile-shots-v3.mp4", "x-main-compile-edit-v1.mp4", "x-main-compile-edit-v2.part.mp4", "other.mp4"):
        open(os.path.join(rdir, f), "wb").close()
    ui._render_len = lambda f: 51.0
    out = ui.edited_cuts(tmp, {"_vroot": tmp, "_clips": tmp, "_version": None})
    names = [os.path.basename(x["file"]) for x in out]
    check("clips-in-a-row builds are not listed as the edited cut", not any("compile-both" in n or "compile-shots" in n for n in names))
    check("an edited render is listed", "x-main-compile-edit-v1.mp4" in names)
    check("a render still being written is not listed", not any(".part" in n for n in names))
    check("no em dash in labels", not any("—" in x["label"] for x in out))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

# The Edited cut button must refuse a fresh project with neither an edit nor an approved plan.
import lgc
pid = "cut-fixture"
with tempfile.TemporaryDirectory() as projects, patch.object(lgc, "PROJ", projects):
    d = os.path.join(projects, pid)
    os.makedirs(d)
    with open(os.path.join(d, "project.yaml"), "w", encoding="utf-8") as file:
        file.write("project: {id: cut-fixture, media_root: media}\n")
    before = len([t for t in ui.TASKS if t.get("pid") == pid])
    r = ui.render_compile(pid, {"edited": True})
    check("no edit file: the Edited cut button refuses and says what to do", r.get("ok") is False and r.get("no_edit") and "approve" in r["msg"])
    check("no edit file: no render task was started", len([t for t in ui.TASKS if t.get("pid") == pid]) == before)
    check("no em dash in the refusal", "—" not in r["msg"])
print(f"\n{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
