#!/usr/bin/env python3
"""Quick-mode production gate (no Studio project).
Process state lives on disk in <folder>/gate.json, not in Claude's memory.
Run `gate.py status <folder>` FIRST in every reply about a production.

  status  <folder>                 print done steps and the NEXT required step
  done    <folder> <step> <file>   mark a step done (the file must exist and be non-empty)
  require <folder> <step>          exit 1 unless every step before <step> is done (builders call this)
  reopen  <folder> <step>          feedback came in: reopen this step and every step after it
  form    <folder> music_video|film say what kind of piece this is (needed before intent or source is marked done)
  init    <folder> script          start a script-stage gate (source, script, storylint, story_check, send)
  send    <folder> <cut>           exit 1 unless the screening file for this exact cut exists
Taste (Grace, Dec 24 2026): the file for intent, script and edit_plan must hold one line starting "Taste:" that names
taste-profile.md and says which of its lines were used and how (or which was set aside, and why).
Steps follow lolitagc-production-process (edit gate, quick mode)."""
import json, os, re, sys, datetime
STEPS = [
 ("intent",     "intent, platform, length, budget, song, picks; story piece: the recognisable moment (kb/story/structure.md); mood piece: its one feeling; YouTube Shorts story piece: two or three story versions through the two-question check and story score (kb/craft/quality-gates.md 2c, advice) (plan file or log.md section)"),
 ("takes",      "every take used has a verdict in takes.csv"),
 ("edit_plan",  "Editor: edit-plan with a beat card per beat (task, motive, situation, feeling + its visible tell, speed lane) + speed map + song map"),
 ("build",      "the cut is rendered from a spec that follows the edit plan"),
 ("cut_check",  "technical check + full-rate frame scan + dialogue/sound check, saved as files"),
 ("screening",  "screening review: Independent checker, Cinematographer, Creative director watch at real speed; review/screening-<cut>-<date>.md with verdict; YouTube Shorts story piece: the two-question check and story score again, logged in story-scores.csv (quality-gates.md 2c, advice)"),
 ("send",       "only now the cut goes to Grace"),
]
SCRIPT_STEPS = [
 ("source",      "character lines (want, need, fear, won't give up), the episode's question, the recognisable moment (want, block, tell, viewer, beat: kb/story/structure.md), because-chain: characters.yaml + beats.yaml"),
 ("script",      "Showrunner: the script file with line marks, choice beat, quiet stretch, ending hook, kb files read"),
 ("storylint",   "the presence and link checks (story-lint/storylint.py) run, output saved"),
 ("story_check", "independent story check by a reviewer who did not write it: story-check-<ep>-<date>.md with a verdict; for YouTube Shorts add the two-question check and story score (kb/craft/quality-gates.md 2c, advice)"),
 ("send",        "only now the script goes to Grace"),
]
import os as _os, sys as _sys, json as _json
def _track(d):
    p = _os.path.join(d, "gate.json")
    return (_json.load(open(p)).get("track") if _os.path.exists(p) else None)
if len(_sys.argv) > 2 and (_track(_sys.argv[2]) == "script" or (_sys.argv[1] == "init" and _sys.argv[3:4] == ["script"])):
    STEPS = SCRIPT_STEPS
NAMES = [s for s, _ in STEPS]
# Form scope (kb/README.md): what holds the piece together decides which rules apply.
FORMS = {
 "music_video": "the SONG holds it together; it may jump. Open: kb/craft/editing.md, kb/craft/mv-edit-study-2026-11-30.md, kb/shenmei/songs.md. Skip lines labelled 'Film:'.",
 "film": "the SCENE holds it together: place, light, positions, clothes and cause and effect must match; cuts follow lines, looks and decisions, not the beat. Open: kb/craft/dialogue-scenes.md, kb/story/structure.md (See, feel, choose), kb/craft/seedance-prompting.md, kb/craft/staging.md, kb/craft/composition.md, kb/craft/editing.md. Skip lines labelled 'Music video:'. At screening also run the stranger test (kb/craft/quality-gates.md 2b).",
}
# Grace's taste page chooses between good options; the rest of the kb says how to do things well.
TASTE = "kb/shenmei/taste-profile.md"
TASTE_STEPS = ("intent", "script", "edit_plan")
def taste_line(fp):
    with open(fp, encoding="utf-8", errors="ignore") as fh:
        return re.search(r"(?im)^\W*taste\W.*taste-profile\.md.*\w", fh.read())
def load(d):
    p = os.path.join(d, "gate.json")
    return json.load(open(p)) if os.path.exists(p) else {"steps": {}}
def save(d, g): json.dump(g, open(os.path.join(d, "gate.json"), "w"), indent=1)
def nxt(g): return next((s for s in NAMES if s not in g["steps"]), None)
def main():
    cmd, d = sys.argv[1], sys.argv[2]
    g = load(d)
    if cmd == "init":
        g["track"] = sys.argv[3]; save(d, g); print("track", g["track"]); return
    if cmd == "form":
        if sys.argv[3:4] == [] or sys.argv[3] not in FORMS: sys.exit(f"GATE: form is one of {list(FORMS)}")
        g["form"] = sys.argv[3]; save(d, g); print("form", g["form"]); return
    if cmd == "status":
        fm = g.get("form"); print("FORM:", f"{fm}: {FORMS[fm]}" if fm else "NOT SET. Run: gate.py form <folder> music_video|film", "\n")
        print(f"TASTE: read {TASTE} before proposing options. The {', '.join(s for s in TASTE_STEPS if s in NAMES)} file needs a line: 'Taste: taste-profile.md, <lines used and how>'\n")
        r = (g.get("reopened") or [{}])[-1]
        if r.get("why") and r["step"] not in g["steps"]: print(f"REOPENED at {r['step']} ({r['at']}): {r['why']}\n")
        for s, why in STEPS:
            v = g["steps"].get(s)
            print(f"[{'x' if v else ' '}] {s:10s} {v['file'] if v else why}")
        n = nxt(g); print("\nNEXT:", n or "all done", "-", dict(STEPS).get(n, ""))
    elif cmd == "done":
        s, f = sys.argv[3], sys.argv[4]
        fp = f if os.path.isabs(f) else os.path.join(d, f)
        if not os.path.exists(fp) or os.path.getsize(fp) == 0: sys.exit(f"GATE: {f} missing or empty, {s} not done")
        if s in ("intent", "source") and not g.get("form"): sys.exit("GATE: form not set. Run: gate.py form <folder> music_video|film")
        miss = [x for x in NAMES[:NAMES.index(s)] if x not in g["steps"]]
        if miss: sys.exit(f"GATE: cannot mark {s}; earlier steps not done: {miss}")
        if s in TASTE_STEPS and not taste_line(fp): sys.exit(f"GATE: {f} does not say how Grace's taste was used. Read {TASTE}, then add one line: 'Taste: taste-profile.md, <lines used and how>'")
        g["steps"][s] = {"file": f, "at": datetime.datetime.now().isoformat(timespec="minutes")}; save(d, g); print("ok", s)
    elif cmd == "require":
        s = sys.argv[3]; miss = [x for x in NAMES[:NAMES.index(s)] if x not in g["steps"]]
        if miss: sys.exit(f"GATE: {s} blocked. Do these first: {miss}")
    elif cmd == "reopen":
        s = sys.argv[3]
        for x in NAMES[NAMES.index(s):]: g["steps"].pop(x, None)
        g.setdefault("reopened", []).append({"step": s, "at": datetime.datetime.now().isoformat(timespec="minutes"), "why": " ".join(sys.argv[4:])})
        save(d, g); print("reopened from", s)
    elif cmd == "send" and g.get("track") == "script":
        sc = g["steps"].get("story_check")
        if not sc: sys.exit("GATE: no story check file; do not send")
        print("ok to send", sys.argv[3])
    elif cmd == "send":
        cut = os.path.splitext(os.path.basename(sys.argv[3]))[0].replace("-1080", "")
        sc = g["steps"].get("screening")
        if not sc or cut not in sc["file"]: sys.exit(f"GATE: no screening file for {cut}; do not send")
        print("ok to send", cut)
main()
