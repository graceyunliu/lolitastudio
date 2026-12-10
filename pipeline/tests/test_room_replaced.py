#!/usr/bin/env python3
"""AGE-429: applying a Room card for a field closes the older cards still waiting on the same field as replaced.

    python3 pipeline/tests/test_room_replaced.py

Runs in a throwaway copy of the pipeline code under the temp folder with one hand-made project. No Claude call,
no server, no network; nothing in pipeline/projects or pipeline/team is changed. The cards are made by Studio's own
check (roomapply.check) and applied through roomapply.apply with the drawer's real writers (ui.WRITERS).
"""
import json, os, shutil, subprocess, sys, tempfile

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix="roomreplaced-")
PIPE = os.path.join(TMP, "pipeline")
HOME = os.path.join(TMP, "home")
PID = "replacedtest"
PD = os.path.join(PIPE, "projects", PID)
RESULTS = []

SHOTS = """shots:
- id: S11
  time: [0, 4]
  beat: he waits
  camera: 'locked off'
  subject_action: he waits by the door
  motion_prompt: He waits by the door.
  status: planned
- id: S12
  time: [4, 8]
  beat: she turns
  framing: MS, 50mm
  camera: 'slow push in'
  subject_action: she turns to him
  motion_prompt: She turns to him as the camera pushes in.
  status: planned
"""

PRELUDE = """import roomapply as A, room as R, ui
P = "replacedtest"
def card(seat, shot, field, text):
    c, why = A.check(P, {"kind": "edit", "args": {"shot": shot, "field": field, "text": text}, "why": "test"}, seat=seat)
    assert c, why
    return R.append(P, seat, "proposal", c["label"], meta=c)["id"]
def state(i):
    return A.states(P).get(i, {})
"""


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"\n      {str(detail)[:1500]}"))


def setup():
    os.makedirs(os.path.join(PIPE, "projects"))
    os.makedirs(HOME)
    for d in ("bin", "rules", "templates"):
        shutil.copytree(os.path.join(SRC, d), os.path.join(PIPE, d), ignore=shutil.ignore_patterns("__pycache__"), symlinks=False)
    os.makedirs(os.path.join(PIPE, "docs"))
    shutil.copy(os.path.join(SRC, "docs", "DECISIONS.md"), os.path.join(PIPE, "docs", "DECISIONS.md"))
    for d in ("library", "kb/craft", "kb/shenmei"):
        os.makedirs(os.path.join(TMP, d))
    os.makedirs(os.path.join(PIPE, "team"))
    for f in ("roster.yaml", "house-rules.md", "presets.yaml", "settings.yaml", "claude-settings.json"):
        if os.path.exists(os.path.join(SRC, "team", f)):
            shutil.copy(os.path.join(SRC, "team", f), os.path.join(PIPE, "team", f))
    shutil.copytree(os.path.join(SRC, "team", "cards"), os.path.join(PIPE, "team", "cards"))
    open(os.path.join(PIPE, ".env"), "w").write("CF_API_TOKEN=fake-not-a-secret\n")
    subprocess.run([sys.executable, "bin/lgc.py", "init", PID, "--title", "Replaced test", "--format", "music_video"],
                   cwd=PIPE, env=env(), check=True, capture_output=True)
    open(os.path.join(PD, "shots.yaml"), "w", encoding="utf-8").write(SHOTS)
    os.makedirs(os.path.join(PD, "room"), exist_ok=True)
    open(os.path.join(PD, "room", "room.yaml"), "w").write("listening: [cinematographer, script_supervisor]\n")


def env():
    e = dict(os.environ)
    e.update({"HOME": HOME, "PYTHONDONTWRITEBYTECODE": "1"})
    e.pop("ANTHROPIC_API_KEY", None)
    return e


def py(code):
    r = subprocess.run([sys.executable, "-c", "import sys, json; sys.path.insert(0, 'bin')\n" + PRELUDE + code], cwd=PIPE, env=env(),
                       capture_output=True, text=True, timeout=120)
    if r.returncode:
        raise RuntimeError(r.stderr[-2000:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def shot(sid):
    import yaml
    return next(x for x in yaml.safe_load(open(os.path.join(PD, "shots.yaml"), encoding="utf-8"))["shots"] if x["id"] == sid)


def t_replaced():
    """The ticket's case: Cinematographer's S12 camera card is older; Grace applies the Script supervisor's."""
    r = py("""
old = card("cinematographer", "S12", "camera", "handheld drift left")
other_field = card("cinematographer", "S12", "framing", "CU, 85mm")
other_shot = card("cinematographer", "S11", "camera", "slow pan right")
new = card("script_supervisor", "S12", "camera", "locked off, eye level")
res = A.apply(P, [new], False, ui.WRITERS)
again = A.apply(P, [old], True, ui.WRITERS)          # even "Apply anyway" is refused
print(json.dumps({"res": res, "old": state(old), "new": state(new), "other_field": state(other_field), "other_shot": state(other_shot),
                  "again": again, "ids": {"old": old, "new": new}, "pack": A.pack_lines(P, R.read_lines(P))}))
""")
    ids = r["ids"]
    check("the newer card applies", r["res"]["ok"] and r["new"]["state"] == "applied", r["res"])
    check("shots.yaml has the applied camera", shot("S12")["camera"] == "locked off, eye level", shot("S12"))
    check("the older card for the same field is closed", r["old"]["state"] == "dismissed", r["old"])
    check("its reason says Replaced and names the seat",
          (r["old"].get("reason") or "").startswith("Replaced:") and "Script supervisor" in r["old"]["reason"], r["old"])
    check("it records which card replaced it", r["old"].get("replaced_by") == ids["new"], r["old"])
    check("the apply result lists what it replaced", r["res"]["results"][0].get("replaced") == [ids["old"]], r["res"])
    check("applying the replaced card is refused, forced or not",
          not r["again"]["ok"] and r["again"]["results"][0]["msg"] == "This card was already handled.", r["again"])
    check("the fix is still in shots.yaml after the refused apply", shot("S12")["camera"] == "locked off, eye level")
    check("another field of the same shot stays open", r["other_field"]["state"] == "new", r["other_field"])
    check("the same field of another shot stays open", r["other_shot"]["state"] == "new", r["other_shot"])
    check("the seats' pack shows the reason", any("Replaced:" in x for x in r["pack"]), r["pack"])
    return ids


def t_newer_left():
    """A card made after the applied one is not older: it keeps today's "Changed since" warning."""
    r = py("""
first = card("cinematographer", "S11", "subject_action", "he waits, hand on the frame")
later = card("script_supervisor", "S11", "subject_action", "he waits, back to the door")
A.apply(P, [first], False, ui.WRITERS)
print(json.dumps({"first": state(first), "later": state(later)}))
""")
    check("the applied card is applied", r["first"]["state"] == "applied", r["first"])
    check("a newer card for the same field is left open and marked changed",
          r["later"]["state"] == "new" and r["later"].get("stale") is True, r["later"])


def t_handled_left():
    """Only waiting cards are replaced: one Grace already dismissed keeps her reason; a failed apply replaces nothing."""
    r = py("""
gone = card("cinematographer", "S11", "motion_prompt", "He waits by the door, rain behind him.")
A.dismiss(P, gone, "too wet")
waiting = card("cinematographer", "S12", "motion_prompt", "She turns slowly to him.")
blocked = card("script_supervisor", "S12", "motion_prompt", "She turns to him, the camera holds.")
ui.WRITERS = dict(ui.WRITERS, motion=lambda *a: {"ok": False, "msg": "refused for the test"})
bad = A.apply(P, [blocked], False, ui.WRITERS)
win = card("script_supervisor", "S11", "motion_prompt", "He waits by the door, still.")
import importlib; importlib.reload(ui)
A.apply(P, [win], False, ui.WRITERS)
print(json.dumps({"gone": state(gone), "waiting": state(waiting), "bad": bad, "win": state(win)}))
""")
    check("a failed apply replaces nothing", not r["bad"]["ok"] and r["waiting"]["state"] == "new", r)
    check("the later apply worked", r["win"]["state"] == "applied", r["win"])
    check("a card Grace dismissed keeps her reason", r["gone"]["state"] == "dismissed" and r["gone"].get("reason") == "too wet"
          and not r["gone"].get("replaced_by"), r["gone"])


def t_batch():
    """Two cards for one field applied in one request: the newer wins the field once, the older is refused, not applied."""
    r = py("""
a = card("cinematographer", "S11", "camera", "slow tilt up")
b = card("script_supervisor", "S11", "camera", "locked off, low")
res = A.apply(P, [b, a], True, ui.WRITERS)
print(json.dumps({"res": res, "a": state(a), "b": state(b)}))
""")
    check("in one request the older card is refused after the newer applies",
          r["b"]["state"] == "applied" and r["a"]["state"] == "dismissed" and r["res"]["results"][1]["ok"] is False, r)
    check("shots.yaml keeps the newer camera", shot("S11")["camera"] == "locked off, low", shot("S11"))


def main():
    try:
        setup()
        for t in (t_replaced, t_newer_left, t_handled_left, t_batch):
            try:
                t()
            except Exception as e:
                check(f"{t.__name__} ran", False, f"{type(e).__name__}: {e}")
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    bad = RESULTS.count(False)
    print(f"\n{len(RESULTS) - bad} passed, {bad} failed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
