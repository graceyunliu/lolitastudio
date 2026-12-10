#!/usr/bin/env python3
"""Four small fixes from the Dec 8 redo log, checked without a browser (Grace, Dec 10 2026).

    AGE-424  a clip or take command that dies with a Python traceback never puts the traceback on a screen: a refusal from
             the knowledge gate becomes its reasons in plain words, and lgc's per-shot clip says it in plain words itself.
    AGE-425  a Studio assignment waiting on Grace (NEXT line) names the tab it lives on, so the line can open that tab.
    AGE-428  the Scenes tab's Run blocking / Rebuild sheets: Studio records when each last ran and can redraw every sheet.

    python3 tests/test_dec10_ui_fixes.py            (from the pipeline folder)

Works on throwaway copies only. No Claude call, no paid call, no server, no network.
"""
import json
import os
import shutil
import sys
import tempfile
import types

import yaml

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(SRC, "bin"))
import knowledge_gate  # noqa: E402
import lgc  # noqa: E402
import ui  # noqa: E402

RESULTS = []
TMP = tempfile.mkdtemp(prefix="dec10fixes-")


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{str(detail)[:500]}]"))


# ---------------------------------------------------------------- AGE-424: no traceback on screen
GATE_TB = """Traceback (most recent call last):
  File "lgc.py", line 5, in <module>
    main()
knowledge_gate.GateError: Submission blocked by the prompt knowledge gate:
- S07 prompt changed after its check (recorded abc, current def)
- S07 has no provenance"""
said = ui.plain_failure(GATE_TB)
check("a gate refusal becomes its reasons in plain words", "Traceback" not in said and "GateError" not in said
      and "S07 prompt changed after its check" in said and "S07 has no provenance" in said and said.startswith("Nothing was sent."), said)
check("any other traceback becomes its last line", ui.plain_failure("Traceback (most recent call last):\n  File x\nValueError: the song is missing") == "the song is missing",
      ui.plain_failure("Traceback (most recent call last):\n  File x\nValueError: the song is missing"))
check("a traceback with no error line says so without the traceback", "Traceback" not in ui.plain_failure("Traceback (most recent call last):\n  File x\n    boom"),
      ui.plain_failure("Traceback (most recent call last):\n  File x\n    boom"))
kept = ui.plain_failure("Made 2 of 3 clips\nTraceback (most recent call last):\n  File x\nKeyError: 'shot'")
check("output from before the traceback is kept, and a bare KeyError keeps its class", kept == "Made 2 of 3 clips\nKeyError: 'shot'", kept)
_run = ui.subprocess.run
ui.subprocess.run = lambda *a, **k: types.SimpleNamespace(returncode=0, stdout="ok\n", stderr="Traceback (most recent call last):\n  File x\nValueError: warned\n")
try:
    code, out = ui._cli(["x"])
finally:
    ui.subprocess.run = _run
check("a command that succeeded is never rewritten", code == 0 and "ok" in out and "Traceback" in out, out)
check("ordinary output is left alone", ui.plain_failure("S1: eigen_h3 on atlas (x), 5s h, est $0.5") == "S1: eigen_h3 on atlas (x), 5s h, est $0.5")

# the per-shot clip command catches the gate itself, so the CLI says it in plain words too
orig = knowledge_gate.require_prompt
knowledge_gate.require_prompt = lambda *a, **k: (_ for _ in ()).throw(knowledge_gate.GateError("Submission blocked by the prompt knowledge gate:\n- S07 prompt changed after its check"))
try:
    import videogen as V
    args = types.SimpleNamespace(model="eigen_h3", expand=None, start=None, end=None, prompt="She turns to him.", duration=None, res="720p", allow_1080=False,
                                 seed=None, max_cost=None, test=False, dry_run=True, again=False, audio=False, payload=False, provider=None)
    msg = ""
    try:
        lgc._video_one(args, TMP, {"project": {}}, [{"id": "S07"}], [], TMP, V, {}, "S07", None)
    except SystemExit as e:
        msg = str(e)
    check("lgc's per-shot clip refuses a gate failure in plain words, not as a traceback",
          msg.startswith("Nothing was sent. S07's prompt did not pass Studio's knowledge check") and "S07 prompt changed after its check" in msg and "Traceback" not in msg, msg)
finally:
    knowledge_gate.require_prompt = orig

# ---------------------------------------------------------------- AGE-425: assignments say which tab they are on
d = os.path.join(TMP, "taskproj")
os.makedirs(os.path.join(d, "tasks", "task_1"))
yaml.safe_dump({"scope": {"group": "G1"}}, open(os.path.join(d, "tasks", "task_1", "task.yaml"), "w"))
yaml.safe_dump({"scope": {}}, open(os.path.join(d, "tasks", "task_2.yaml"), "w"))
with open(os.path.join(d, "tasks.jsonl"), "w") as fh:
    fh.write(json.dumps({"capability": "write_group_prompt", "status": "needs_approval", "task": "task_1"}) + "\n")
    fh.write(json.dumps({"capability": "plan_shots", "status": "needs_approval", "task": "task_2"}) + "\n")
steps = lgc.task_steps(d)
by_kind = {s["text"].split(" on the ")[0][-30:]: s for s in steps}
tabs = sorted((s["kind"], s.get("tab")) for s in steps)
check("a video prompt waiting on Grace names the Beats tab", ("task_approval", "beats") in tabs, tabs)
check("the shot plan waiting on Grace names the Story tab", ("task_approval", "story") in tabs, tabs)

# ---------------------------------------------------------------- AGE-428: Scenes tab tools
FIX = os.path.join(SRC, "tests", "fixtures", "projects-2026-11-29", "jiuweihu3")
proj = os.path.join(TMP, "projects")
os.makedirs(proj)
shutil.copytree(FIX, os.path.join(proj, "jiuweihu3"), ignore=shutil.ignore_patterns("media", "clips", "renders", "__pycache__"))
saved = lgc.PROJ
lgc.PROJ = proj
try:
    t0 = ui.scene_tools("jiuweihu3")
    check("before any run the tools say so and have no times", t0["has_scenes"] and t0["blocking_at"] is None and t0["sheets_at"] is None, t0)
    sd = os.path.join(proj, "jiuweihu3", "structure")
    for f in os.listdir(sd) if os.path.isdir(sd) else []:
        if f.startswith("scene-sheet-"):
            os.remove(os.path.join(sd, f))
    r = ui.rebuild_scene_sheets("jiuweihu3")
    made = [f for f in os.listdir(sd) if f.startswith("scene-sheet-")] if os.path.isdir(sd) else []
    check("Rebuild sheets redraws every scene sheet even when none is stale", r["ok"] and made and f"Rebuilt {len(made)} scene sheet" in r["msg"], (r, made))
    t1 = ui.scene_tools("jiuweihu3")
    check("Rebuild sheets records when it ran", bool(t1["sheets_at"]), t1)
    ui.note_scene_run("jiuweihu3", "blocking", ok=False)
    t2 = ui.scene_tools("jiuweihu3")
    check("a blocking run is recorded with whether it reported problems", t2["blocking_at"] and t2["blocking_ok"] is False and t2["sheets_at"] == t1["sheets_at"], t2)
    nodir = ui.rebuild_scene_sheets("not-a-project")
    check("Rebuild sheets on a project with no scenes.yaml says so instead of failing", nodir["ok"] is False and "no scenes.yaml" in nodir["msg"], nodir)
finally:
    lgc.PROJ = saved

shutil.rmtree(TMP, ignore_errors=True)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} checks passed")
sys.exit(0 if all(RESULTS) else 1)
