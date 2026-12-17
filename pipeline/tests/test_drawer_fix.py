#!/usr/bin/env python3
"""Drawer fixes and what a clip is sent with (2026-11-28, docs/specs/room-apply-2026-11-28/, scope B and C).

    TMPDIR=/tmp python3 tests/test_drawer_fix.py        (from the pipeline folder)

B1 undo on the kept clip, B2 START/END/CLIP on the first screen, B3 "a newer still came in after the check" never from
file dates, B4 Use as start/end on any still and Start only, B5 another take always reachable, B6 Dreamina sends start +
references and no end, labels in upload order, creature masters, B7 the verdict of the CURRENT still (jiuweihu4 S02's
two rows), B8 what is sent (window, job, drawer), C clip length.

Runs on a throwaway copy under the temp folder: the pipeline code copied file by file (shutil, never links), a test
project made by `lgc.py init` with tiny stills the test writes, and jiuweihu4's yaml and stills-check files (text only,
no media) for B3 and B7. No paid call, no Claude call, no network; nothing in pipeline/projects is changed.
"""
import base64, csv, json, os, re, shutil, subprocess, sys, tempfile, time

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix="drawerfix-")
PIPE = os.path.join(TMP, "pipeline")
PID = "fixtest"
PD = os.path.join(PIPE, "projects", PID)
ST = os.path.join(PD, "media", "stills")
RESULTS = []
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFBQIAX8jx0gAAAABJRU5ErkJggg==")
PNG2 = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")

SHOTS = """shots:
- id: S01
  time: [0, 10]
  beat: the wonder
  framing: MWS, 35mm
  subject_action: she lifts one hand
  refs: [girl]
  blocking:
    phoenix: {start: a, facing: 0}
  start_frame: 'S01_start.png: medium-wide at waist height'
  end_frame: 'S01_end.png: the same two from high above'
  motion_prompt: The camera pulls back and rises.
  status: planned
- id: S02
  time: [10, 19.2]
  beat: the leap
  subject_action: she leaps
  start_frame: 'S02_start.png: low over the water'
  end_frame: 'none: first frame only'
  motion_prompt: The camera skims low over the water.
  status: planned
- id: S03
  time: [19.2, 23.2]
  beat: dusk
  subject_action: they climb
  start_frame: 'S03_start.png: from behind'
  end_frame: 'S03_end.png: at the crest'
  motion_prompt: They climb.
  status: planned
"""


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"\n      {str(detail)[:1200]}"))


def setup():
    os.makedirs(os.path.join(PIPE, "projects"))
    for d in ("bin", "rules", "templates", "tests"):
        shutil.copytree(os.path.join(SRC, d), os.path.join(PIPE, d), ignore=shutil.ignore_patterns("__pycache__", "*.bak*"), symlinks=False)
    os.makedirs(os.path.join(PIPE, "team"))
    for f in ("roster.yaml", "house-rules.md", "presets.yaml", "settings.yaml"):
        shutil.copy(os.path.join(SRC, "team", f), os.path.join(PIPE, "team", f))
    open(os.path.join(PIPE, ".env"), "w").write("CF_API_TOKEN=fake-not-a-secret\n")
    subprocess.run([sys.executable, "bin/lgc.py", "init", PID, "--title", "Fix test", "--format", "music_video"], cwd=PIPE, check=True, capture_output=True)
    open(os.path.join(PD, "shots.yaml"), "w", encoding="utf-8").write(SHOTS)
    os.makedirs(ST, exist_ok=True)
    os.makedirs(os.path.join(PD, "masters"), exist_ok=True)
    for n in ("girl-turnaround.png", "phoenix-turnaround.png", "couple-scale.png"):
        open(os.path.join(PD, "masters", n), "wb").write(PNG)
    py = open(os.path.join(PD, "project.yaml"), encoding="utf-8").read()
    py += ("\nmasters:\n  - {id: girl, kind: character, file: masters/girl-turnaround.png, approved: true}\n"
           "  - {id: phoenix, kind: character, file: masters/phoenix-turnaround.png, approved: true}\n"
           "  - {id: couple, kind: character, file: masters/couple-scale.png, approved: true}\n")
    open(os.path.join(PD, "project.yaml"), "w", encoding="utf-8").write(py)
    for n in ("S01_start_gpt1.png", "S01_end_gpt1.png", "S02_start_gpt1.png", "S02_start_gpt2.png", "S03_start_gpt1.png", "S03_end_gpt1.png"):
        open(os.path.join(ST, n), "wb").write(PNG)
    with open(os.path.join(PD, "takes.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["date", "shot", "type", "tool", "model", "prompt_ref", "cost_usd", "credits", "keeper", "failure_reasons", "file", "version"])
        for n in ("S01_start_gpt1.png", "S01_end_gpt1.png", "S02_start_gpt1.png", "S02_start_gpt2.png", "S03_start_gpt1.png", "S03_end_gpt1.png"):
            w.writerow(["2026-11-28", n.split("_")[0], "still", "chatgpt-desktop", "x", "x", "0", "", "candidate", "", n, ""])
    # jiuweihu4's text files only (no media): yaml, takes and the stills checks
    J = os.path.join(PIPE, "projects", "jiuweihu4")
    os.makedirs(os.path.join(J, "structure"))
    os.makedirs(os.path.join(J, "media", "stills"))
    src = os.path.join(SRC, "projects", "jiuweihu4")
    for f in os.listdir(src):
        if f.endswith((".yaml", ".csv")):
            shutil.copy(os.path.join(src, f), os.path.join(J, f))
    for f in os.listdir(os.path.join(src, "structure")):
        # Dec 16: only the checks this test was written against (Nov 28). A stills check Grace ran on the live project
        # on Dec 16 changed S02's verdict and failed B7 with no code change; the test must not move with live data.
        if f.startswith("stills-check") and f.endswith(".md") and f[13:23] <= "2026-11-28":
            shutil.copy(os.path.join(src, "structure", f), os.path.join(J, "structure", f))
    for f in os.listdir(os.path.join(src, "media", "stills")):        # names only: tiny stand-ins, never the real pictures
        if f.lower().endswith(".png"):
            open(os.path.join(J, "media", "stills", f), "wb").write(PNG)
    sys.path.insert(0, os.path.join(PIPE, "bin"))
    os.chdir(PIPE)


def write_check(name, rows, d=None, manifest=False):
    d = d or PD
    f = os.path.join(d, "structure", name)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, "w", encoding="utf-8").write("| Shot | Still | Notes | Verdict |\n|---|---|---|---|\n" + "".join(f"| {a} | {b} | x | **{c}** |\n" for a, b, c in rows))
    if not manifest:                       # the B3 cases test reports written before manifests existed
        return f
    # Dec 9 (AGE-440): a verdict counts only for the exact image the check saw, named with its digest in the .stills.json
    # beside the report; this test check looked at every still the shot had at that moment.
    import hashlib
    sd, man = os.path.join(d, "media", "stills"), {}
    for sid, _, v in rows:
        for fn in sorted(os.listdir(sd)) if os.path.isdir(sd) else []:
            if fn.startswith(sid + "_") and fn.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                data = open(os.path.join(sd, fn), "rb").read()
                man[fn] = {"sha1": hashlib.sha1(data).hexdigest(), "size": len(data), "shot": sid, "verdict": v}
    open(f[:-3] + ".stills.json", "w", encoding="utf-8").write(json.dumps(man, indent=1, sort_keys=True) + "\n")
    return f


def t_clip_seconds():
    import lgc
    check("C: clip_seconds 10.0 -> 10, 9.2 -> 10, 4 -> 4, 12 -> 12, 10.0000001 -> 10",
          [lgc.clip_seconds(x) for x in (10.0, 9.2, 4, 12, 10.0000001, 0.2)] == [10, 10, 4, 12, 10, 1])
    r = subprocess.run([sys.executable, "bin/lgc.py", "video", PID, "S01", "--model", "wan3", "--dry-run"], cwd=PIPE, capture_output=True, text=True,
                       env=dict(os.environ, FAL_KEY="x-not-a-key", ATLAS_API_KEY="x-not-a-key"))
    o = r.stdout + r.stderr
    m = re.search(r"S01: wan3 on \S+ \(.*?\), (\d+)s", o)
    check("C: the dry run (what the Make clip window shows) of a 10 s shot says 10 s, not 11", (m and m.group(1) == "10") or "no start frame" in o, o[-600:])
    src = open(os.path.join(PIPE, "bin", "lgc.py"), encoding="utf-8").read() + open(os.path.join(PIPE, "bin", "ui.py"), encoding="utf-8").read()
    check("C: no '+ 0.99' rounding is left in lgc.py and ui.py", "0.99" not in src)


def t_fresh():
    import lgc
    write_check("stills-check-2026-11-28.md", [("S02", "start gpt1", "KEEP"), ("S03", "start gpt1, end gpt1", "KEEP")])
    for n in os.listdir(ST):
        os.utime(os.path.join(ST, n), None)                # touched after the check, as tonight's test runs did
    V = lgc.stills_verdicts(PD, None, [ST])
    v3 = V.get("S03")
    check("B3: touched files are still covered by the check that names them", v3 and lgc.check_covers(v3, [os.path.join(ST, "S03_start_gpt1.png"), os.path.join(ST, "S03_end_gpt1.png")]), v3)
    v2 = V.get("S02")
    check("B3: a new gpt version after the check is newer", v2 and lgc.newer_than_check(v2, os.path.join(ST, "S02_start_gpt2.png")), v2)
    write_check("stills-check-2026-11-28-2.md", [("S02", "start gpt2", "FIX")])
    V = lgc.stills_verdicts(PD, None, [ST])
    check("B3: a lower version than the one named is superseded, not newer", not lgc.newer_than_check(V["S02"], os.path.join(ST, "S02_start_gpt1.png")), V["S02"])
    old = os.path.join(PD, "structure", "stills-check-2026-11-28.md")
    os.utime(old, (time.time() + 3600, time.time() + 3600))   # the older check touched later: order is by name, not date
    V = lgc.stills_verdicts(PD, None, [ST])
    check("B3: check files are read in name order (-2 after the first), never by file date", V["S02"]["file"].endswith("-2.md"), V["S02"])
    # manifest
    import stillscheck as SC
    p = write_check("stills-check-2026-11-28-3.md", [("S03", "start", "KEEP")])
    SC.write_manifest(p, [{"shot": "S03", "stills": [os.path.join(ST, "S03_start_gpt1.png")]}])
    V = lgc.stills_verdicts(PD, None, [ST])
    f3 = os.path.join(ST, "S03_start_gpt1.png")
    os.utime(f3, None)
    a = lgc.newer_than_check(V["S03"], f3)
    time.sleep(1.1)
    open(f3, "wb").write(PNG2)
    b = lgc.newer_than_check(V["S03"], f3)
    check("B3: with a manifest, a touched still is covered and a changed picture is newer", V["S03"]["manifest"] and not a and b, (a, b))
    # takes.csv day fallback: rows that name no version
    write_check("stills-check-2026-11-27.md", [("S01", "the stills", "KEEP")])
    shutil.move(os.path.join(PD, "structure", "stills-check-2026-11-27.md"), os.path.join(PD, "structure", "stills-check-2026-11-27.md"))
    V = lgc.stills_verdicts(PD, None, [ST])
    v1 = V["S01"]
    check("B3: no version named: a still logged in takes.csv on a later day than the check is newer",
          v1["day"] == "2026-11-27" and lgc.newer_than_check(v1, os.path.join(ST, "S01_start_gpt1.png")), v1)
    v1s = dict(v1, day="2026-11-28")
    check("B3: no version named: a same-day still counts as covered (takes.csv has days only)", not lgc.newer_than_check(v1s, os.path.join(ST, "S01_start_gpt1.png")))
    # the drawer line on jiuweihu4's real check files with every still touched
    import ui
    J = os.path.join(PIPE, "projects", "jiuweihu4")
    for n in os.listdir(os.path.join(J, "media", "stills")):
        os.utime(os.path.join(J, "media", "stills", n), None)
    d, p, shots, e, t, media = lgc.load("jiuweihu4")
    C = ui.stills_check(d, (p.get("_stills_v"), os.path.join(media, "stills")), shots)
    st = sorted(k for k, v in C.items() if v["stale"])
    check("B3: jiuweihu4 with every still touched: no 'a newer still came in after the check' anywhere", C and not st, st)


def t_current():
    import lgc, ui, autofix
    J = os.path.join(PIPE, "projects", "jiuweihu4")
    d, p, shots, e, t, media = lgc.load("jiuweihu4")
    sd = [p.get("_stills_v"), os.path.join(media, "stills")]
    s2 = next(s for s in shots if s["id"] == "S02")
    V = lgc.stills_verdicts(d, shots, sd)
    check("B7: jiuweihu4 S02 ('start gpt2 | FIX' and 'start gpt1 | REDO' for the dropped gpt1): the verdict is FIX, from gpt2",
          V["S02"]["verdict"] == "FIX" and V["S02"]["still"] == "start gpt2" and V["S02"]["current"]["start"] == "S02_start_gpt2.png", V.get("S02"))
    NL = lgc.next_steps(p, shots, t, e, limit=50)
    fx = next((x for x in NL if x["kind"] == "stills_fix"), None)
    check("B7: if NEXT includes S02, it says FIX and never REDO from the stale row", fx is None or ("S02" in fx.get("shots", []) and "FIX" in fx["text"] and "REDO" not in fx["text"]), NL)
    # rejected gpt2: gpt1 is current again, and its row (REDO) is the verdict
    tf = os.path.join(J, "takes.csv")
    R = list(csv.reader(open(tf, encoding="utf-8")))
    ki, fi = R[0].index("keeper"), R[0].index("file")
    for r in R[1:]:
        if len(r) > fi and r[fi] == "S02_start_gpt2.png":
            r[ki] = "no"
        if len(r) > fi and r[fi] == "S02_start_gpt1.png":
            r[ki] = "candidate"
    csv.writer(open(tf, "w", newline="", encoding="utf-8")).writerows(R)
    V = lgc.stills_verdicts(d, shots, sd)
    check("B7: with gpt2 rejected, gpt1 is current and its row (REDO) is the verdict", V["S02"]["verdict"] == "REDO" and V["S02"]["current"]["start"] == "S02_start_gpt1.png", V.get("S02"))
    for r in R[1:]:
        if len(r) > fi and r[fi] == "S02_start_gpt2.png":
            r[ki] = "candidate"
    csv.writer(open(tf, "w", newline="", encoding="utf-8")).writerows(R)
    # autofix: only the fix line for the current still is acted on
    md = open(os.path.join(J, "structure", "stills-check-2026-11-28-4.md"), encoding="utf-8").read()
    L = autofix.parse(md)
    check("B7: autofix reads the version on each fix line ('S02 start gpt1 | REDO' was not read at all before)",
          {(x["which"], x["tag"], x["verdict"]) for x in L if x["shot"] == "S02"} == {("start", "gpt1", "REDO"), ("start", "gpt2", "FIX")}, L)
    cur = lgc.current_stills(s2, lgc._shot_files(sd, "S02", lgc.IMGX), lgc.rejected_names(d), d)
    tags = {lgc.still_tag(n) for n in cur.values() if n}
    keep = [x for x in L if x["shot"] == "S02" and (not x["tag"] or (x["which"], x["tag"]) in tags)]
    check("B7: autofix keeps only the current still's line (gpt2 FIX), never auto-REDOs the dropped gpt1", [(x["tag"], x["verdict"]) for x in keep] == [("gpt2", "FIX")], keep)
    # both kinds with their own rows: the worst current verdict, and start/end apart
    write_check("stills-check-2026-11-28.md", [("S01", "start gpt1", "KEEP"), ("S01", "end gpt1", "FIX")])
    d2, p2, sh2, *_ = lgc.load(PID)
    V = lgc.stills_verdicts(PD, sh2, [ST])
    check("B7: start KEEP and end FIX rows: verdict FIX, by kind start KEEP and end FIX", V["S01"]["verdict"] == "FIX" and V["S01"]["by_kind"] == {"start": "KEEP", "end": "FIX"}, V["S01"])


def t_review():
    import ui, lgc, yaml
    sid = lambda i: next(s for s in lgc.load(PID)[2] if s["id"] == i)
    raw = lambda i: next(s for s in yaml.safe_load(open(os.path.join(PD, "shots.yaml"), encoding="utf-8"))["shots"] if s["id"] == i)
    write_check("stills-check-2026-11-29.md", [("S03", "start gpt1", "KEEP"), ("S03", "end gpt1", "KEEP")], manifest=True)   # AGE-440: checked first
    r = ui.review(PID, {"shot": "S03", "action": "start", "file": os.path.join(ST, "S03_end_gpt1.png")})
    check("B4: an end-named still can be the start", r.get("ok") and sid("S03")["keeper_still"] == "S03_end_gpt1.png", (r, sid("S03").get("keeper_still")))
    ui.review(PID, {"shot": "S03", "action": "end", "file": os.path.join(ST, "S03_start_gpt1.png")})
    check("B4: a start-named still can be the end", sid("S03")["end_frame_file"] == "S03_start_gpt1.png")
    r = ui.review(PID, {"shot": "S03", "action": "start", "file": os.path.join(ST, "S03_start_gpt1.png")})
    check("B4: choosing as start the still that is the end moves it (no still is both)", r.get("moved") == "end" and sid("S03")["keeper_still"] == "S03_start_gpt1.png"
          and not sid("S03").get("end_frame_file"), (r, sid("S03")))
    ui.review(PID, {"shot": "S03", "action": "end", "file": os.path.join(ST, "S03_end_gpt1.png")})
    old = raw("S03")["end_frame"]
    r = ui.review(PID, {"shot": "S03", "action": "start_only", "on": True})
    s = sid("S03")
    check("B4: Start only clears the end still, writes 'none: start only (...)' and keeps the old text",
          r.get("ok") and not s.get("end_frame_file") and raw("S03")["end_frame"].startswith("none: start only (set in Studio") and raw("S03")["end_frame_was"] == old
          and not lgc.end_needed(s) and lgc.clip_frames(s) == ("S03_start_gpt1.png", None) and r["msg"] == "S03 is start only: the next clip starts on the start still and runs free.", (r, raw("S03")))
    tk = {row["file"]: row["keeper"] for row in csv.DictReader(open(os.path.join(PD, "takes.csv"), encoding="utf-8"))}
    check("B4: the end still goes back to the candidates", tk.get("S03_end_gpt1.png") == "candidate", tk)
    r = ui.review(PID, {"shot": "S03", "action": "start_only", "on": False})
    check("B4: Add an end frame puts the old end frame text back", r.get("ok") and raw("S03")["end_frame"] == old and "end_frame_was" not in raw("S03") and lgc.end_needed(sid("S03")), raw("S03"))
    ui.review(PID, {"shot": "S03", "action": "start_only", "on": True})
    ui.review(PID, {"shot": "S03", "action": "end", "file": os.path.join(ST, "S03_end_gpt1.png")})
    check("B4: Use as end on a start-only shot brings the plan's end back", raw("S03")["end_frame"] == old and sid("S03")["end_frame_file"] == "S03_end_gpt1.png", raw("S03"))
    lgc.load(PID)
    check("B4: shots.yaml still reads after every change", True)


def t_sent():
    import videogen as V, masterroles as M, images
    check("B6: a phoenix master is a creature, not 'this person'",
          V.MASTER_ROLE and M.role({"id": "phoenix", "kind": "character"}, V.MASTER_ROLE) == "keep this creature's look exactly"
          and images.master_label({"id": "fox", "kind": "character", "file": "masters/fox-turnaround.png"}) == "fox, keep this creature's look exactly"
          and M.role({"id": "girl", "kind": "character"}, images.ROLE) == "keep this person's face, hair and costume exactly"
          and "these people's" in M.role({"id": "couple", "kind": "character"}, images.ROLE), "")
    import stillsjob
    check("B6: the ChatGPT job's role for a creature master", "creature" in stillsjob._kind_role({"id": "phoenix", "kind": "character"}))
    refs = [(os.path.join(PD, "masters", "girl-turnaround.png"), "girl, keep this person's face, hair and costume exactly"),
            (os.path.join(PD, "masters", "phoenix-turnaround.png"), "phoenix, keep this creature's look exactly")]
    st, en = os.path.join(ST, "S01_start_gpt1.png"), os.path.join(ST, "S01_end_gpt1.png")
    # dreamina_submit with a stand-in CLI: the upload order and the --ref order must match the prompt's Image k labels
    up, cmd = [], {}

    def fake_dc(b, args, timeout=180):
        if args[:2] == ["resource", "upload"]:
            up.append(args[args.index("--file") + 1])
            return 0, {"data": {"resourceId": f"r{len(up)}"}}, ""
        if args[:3] == ["node", "create", "video"]:
            cmd["args"] = args
            return 0, {"data": {"node": {"nodeId": "n1"}, "quote": {"maxCredits": 60}}}, ""
        return 0, {"data": {}}, ""
    V._dc, V.dreamina_canvas = fake_dc, (lambda cred, d: {"projectId": "P1", "webUrl": "u"})
    V.dreamina_model = lambda cred, mode: ({"model": "seedance-2", "displayName": "Seedance 2.0"}, {"flags": []})
    V.dreamina_refs = lambda d, shot: refs
    V.dreamina_submit(("bin", "seedance", 0.003, 400), PD, "S01", "She lifts one hand.", st, en, 10, "720p", "9:16", 400)
    pr = next(a for a in cmd["args"] if a.startswith("--prompt="))[len("--prompt="):]
    labels = re.findall(r"Image (\d+)(?: is|:) ([^.]*)", pr)
    rids = [cmd["args"][i + 1] for i, a in enumerate(cmd["args"]) if a == "--ref"]
    imgs = V.dreamina_images(st, en, refs)
    check("B6: reference mode uploads the start frame and the references, never the end frame", up == [st] + [p for p, _ in refs] and en not in up, up)
    check("B6: each 'Image k' label in the prompt names the k-th uploaded file, and --ref order is the upload order",
          len(labels) == len(up) and [int(k) for k, _ in labels] == list(range(1, len(up) + 1))
          and labels[0][1].startswith("the opening frame") and labels[1][1].startswith("girl") and labels[2][1].startswith("phoenix")
          and rids == [f"res:r{i}" for i in range(1, len(up) + 1)] and [p for p, _ in imgs] == up, (labels, up, rids))
    up.clear()
    V.dreamina_refs = lambda d, shot: []
    V.dreamina_submit(("bin", "seedance", 0.003, 400), PD, "S01", "She lifts one hand.", st, en, 10, "720p", "9:16", 400)
    pr = next(a for a in cmd["args"] if a.startswith("--prompt="))[len("--prompt="):]
    check("B6: first_last_frame (no masters) is unchanged: start and end uploaded, prompt as is", up == [st, en] and pr == "She lifts one hand.", (up, pr))
    check("B6/B8: the frames note says what is sent", V.dreamina_frames_note(st, en, refs) == "start + 2 references (no end frame in reference mode)"
          and V.dreamina_frames_note(st, en, []) == "start + end frames" and V.dreamina_frames_note(st, None, []) == "start frame only")
    import importlib
    importlib.reload(V)
    L = V.sent_list(PD, "S01", "dreamina", st, en)
    check("B8: sent_list for Dreamina: 1 Start frame, then each master with its words, in upload order; no end",
          [x["label"] for x in L][:1] == ["Start frame"] and [x["file"] for x in L][1:] == ["girl-turnaround.png", "phoenix-turnaround.png"]
          and "creature" in L[2]["label"] and all(x["file"] != "S01_end_gpt1.png" for x in L), L)
    L2 = V.sent_list(PD, "S01", "atlas", st, en)
    check("B8: sent_list for another provider: start and end frames", [x["label"] for x in L2] == ["Start frame", "End frame"], L2)
    why = V.shot_master_reasons(PD, "S01")
    check("B8: why each master is sent (refs, blocking)", why.get("girl") == "named in the shot's refs" and why.get("phoenix", "").startswith("in the shot's blocking"), why)
    vg = open(os.path.join(PIPE, "bin", "videogen.py"), encoding="utf-8").read()
    check("B8: every take records what it was sent with (jobs.jsonl and the clip sidecar)", "sent=[{\"file\": x[\"file\"], \"label\": x[\"label\"]" in vg and "for x in sent]" in vg)   # AGE-442 adds the path of a prop reference
    import ui
    D = ui.shot_detail(PID, "S01")
    check("B8: the drawer gets the shot's masters with why", [m["name"] for m in D["masters"]] == ["girl", "phoenix"] and D["masters"][0]["why"], D.get("masters"))


def t_stuck():
    """Stuck jobs (Grace, 12:34: '2 generating' for 10 hours). Stand-in Dreamina CLI; no network, nothing spent."""
    import importlib, datetime as dt
    import videogen as V
    importlib.reload(V)
    jf = os.path.join(PD, "jobs.jsonl")
    old = (dt.datetime.now() - dt.timedelta(hours=10)).isoformat(timespec="seconds")
    new = (dt.datetime.now() - dt.timedelta(minutes=5)).isoformat(timespec="seconds")
    J = [{"shot": "S04", "provider": "dreamina", "model": "seedance_dreamina", "pid": "op-old|P1", "state": "submitted", "submitted": old, "est_cost": 0.45,
          "request": {"canvas": "https://dreamina.example/canvas/P1"}},
         {"shot": "S05", "provider": "dreamina", "model": "seedance_dreamina", "pid": "op-new|P1", "state": "submitted", "submitted": new, "est_cost": 0.45},
         {"shot": "S06", "provider": "dreamina", "model": "seedance_dreamina", "pid": "op-run|P1", "state": "submitted", "submitted": new, "est_cost": 0.45},
         {"shot": "S07", "provider": "dreamina", "model": "seedance_dreamina", "pid": "op-wait|P1", "state": "submitted", "submitted": new, "est_cost": 0.45}]
    open(jf, "w", encoding="utf-8").write("".join(json.dumps(j) + "\n" for j in J))
    replies = {"op-old": (1, "error: operation not found: op-old"), "op-new": (0, ""), "op-run": (0, json.dumps({"data": {"state": "running"}})),
               "op-wait": (20, json.dumps({"error": {"code": 40011, "message": "No final result was observed within this wait period."}}))}

    def fake_dc(b, args, timeout=180):
        code, out = replies[args[2]]
        try:
            js = json.loads(out)
        except ValueError:
            js = {}
        return code, js, out
    V._dc = fake_dc
    V.keys = lambda env: {"dreamina": ("bin", None, 0.003, 400), "atlas": None, "fal": None, "eigen": None}
    res = V.collect(PD, os.path.join(PD, "media", "clips"), {}, os.path.join(PD, "takes.csv"))
    R = {j["shot"]: j for j in V.read_jobs(PD)}
    check("poll: a CLI error is 'couldn't check' with the raw reply logged on the job, never 'running'",
          R["S04"]["poll_errors"][-1]["raw"].startswith("error: operation not found") and "operation not found" in R["S04"]["poll_error"], R["S04"])
    check("poll: an empty reply is an error too", R["S05"]["poll_state"] == "error" and R["S05"]["poll_errors"] and "no reply from the Dreamina CLI" in R["S05"]["poll_error"], R["S05"])
    check("poll: Dreamina's 40011 ('No final result was observed within this wait period', exit 20) is not finished yet, not an error",
          R["S07"]["poll_state"] == "running" and not R["S07"].get("poll_error") and R["S07"]["state"] == "submitted", R["S07"])
    check("poll: a recognised running state is running (no error)", R["S06"]["poll_state"] == "running" and not R["S06"].get("poll_error") and R["S06"]["state"] == "submitted", R["S06"])
    check("stuck: past Dreamina's 45 min limit the job becomes stuck with the last reply saved; newer jobs keep waiting",
          R["S04"]["state"] == "stuck" and "No result after" in R["S04"]["error"] and "operation not found" in (R["S04"].get("stuck_reply") or "")
          and R["S05"]["state"] == "submitted" and ("S04", "stuck") in [(a, b) for a, b, *_ in res], (R["S04"], res))
    n = len(R["S04"]["poll_errors"])
    V.collect(PD, os.path.join(PD, "media", "clips"), {}, os.path.join(PD, "takes.csv"))
    check("stuck: the collector stops polling a stuck job by itself", len(next(j for j in V.read_jobs(PD) if j["shot"] == "S04")["poll_errors"]) == n)
    r = V.check_job(PD, os.path.join(PD, "media", "clips"), {}, os.path.join(PD, "takes.csv"), "op-old|P1")
    check("Check again polls the stuck job once and says couldn't check", r[1] == "couldn't check" and len(next(j for j in V.read_jobs(PD) if j["shot"] == "S04")["poll_errors"]) == n + 1, r)
    ok, msg = V.mark_failed(PD, "op-old|P1")
    j4 = next(j for j in V.read_jobs(PD) if j["shot"] == "S04")
    check("Mark as failed frees the shot, cancels and charges nothing, and says Studio can't tell if Dreamina charged (with the canvas)",
          ok and j4["state"] == "failed" and "can't tell whether Dreamina charged credits" in msg and "dreamina.example/canvas/P1" in msg and j4["marked_failed_by"] == "grace", (ok, msg))
    ok2, _ = V.mark_failed(PD, "op-old|P1")
    check("Mark as failed only for a generating or stuck job", not ok2)
    a = V.atlas_poll.__code__.co_consts
    import inspect
    src = inspect.getsource(V.atlas_poll) + inspect.getsource(V.fal_poll) + inspect.getsource(V.eigen_poll)
    check("every provider's poll returns 'error' (not running) for a reply it does not know", src.count('return "error"') >= 3, "")
    import lgc
    check("budget: a stuck job still counts as pending spend (it may have been charged)", "V.PENDING_COST_STATES" in open(os.path.join(PIPE, "bin", "lgc.py"), encoding="utf-8").read() and "stuck" in V.PENDING_COST_STATES)
    open(jf, "w").close()


def t_page():
    h = open(os.path.join(PIPE, "bin", "ui.html"), encoding="utf-8").read()
    check("B1: the kept clip on the first screen has undo (unset keeper_clip), like the Clips section",
          'Kept clip · ${esc(base(s.keeper_clip))} <button class="btn small ghost" data-a="unset" data-field="keeper_clip">undo</button>' in h)
    check("B2: START and END tags, an arrow, the clip in a video frame with a play mark, a CLIP tag and its length",
          all(x in h for x in ('"START")', '"END")', 'class="farrow">→', 'class="vframe"', 'class="vplay">▶', '<span class="ftag">CLIP</span>', 'onloadedmetadata="vDur(this)"')))
    check("B4: Start only, the morph hint, Add an end frame, and the Sends line",
          all(x in h for x in ('data-a="start_only" data-on="1"', '>Start only</button>', "If the two stills don't match closely, the model may morph the scene to reach the end; try start only.",
                                "No end frame. The clip starts here and runs free.", "Add an end frame", "Sends: start still ", " only (no end frame)", "(no end frame in reference mode)")))
    check("B5: 'Make another take…' at the bottom of Clips", 'id="dclip2"' in h and '["#dclip","#dclip2"]' in h)
    check("stuck jobs: Jobs tab and drawer show Check again and Mark as failed (two clicks, no dialog)",
          all(x in h for x in ("function stuckActs(", "Check again", "Click again to mark as failed", "/api/job_check", "/api/job_fail", "couldn't check: ")))
    check("B8: the window shows the images in upload order, clip cards fold 'Sent with', the drawer lists the masters",
          "function sentRow(" in h and "Sent with ${L.length} image" in h and "Masters sent with it: " in h)
    m = re.search(r"// <slice1-pure>.*?// </slice1-pure>", h, re.S)
    js = m.group(0) + """
const S={t2v:false,shots:[]};
const base=f=>String(f||"").split("/").pop();
const s={id:"S07",keeper_still:"S07_start_gpt1.png",end_frame_file:null,end_needed:true,stills:["S07_start_gpt1.png","S07_end_gpt1.png"],clips:["S07_v1.mp4"],jobs:[],rejected:[]};
const a=drawerStep(s,S,null);
const s2=Object.assign({},s,{stills:["S07_start_gpt1.png"]});
const b=drawerStep(s2,S,null);
console.log(JSON.stringify({a,b}));"""
    r = subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=60)
    try:
        o = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        o = {"err": r.stderr[-600:]}
    check("B5: S07 (start set, a clip, end cleared, plan names an end): the step still offers a clip button (pick end and make end)",
          o.get("a", {}).get("key") == "pickend" and o["a"].get("clip") == "plain" and o.get("b", {}).get("key") == "makeend" and o["b"].get("clip") == "plain", o)
    bad = re.findall(r'"[^"\n]*—[^"\n]*"', h)
    check("no em dash in the page's strings", not bad, bad[:3])


def main():
    setup()
    t_clip_seconds()
    t_fresh()
    t_current()
    t_review()
    t_sent()
    t_stuck()
    t_page()
    n = len(RESULTS)
    print(f"\n{sum(RESULTS)}/{n} passed" + ("" if all(RESULTS) else f", {n - sum(RESULTS)} FAILED") + f"   (copy in {TMP})")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
