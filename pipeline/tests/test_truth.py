#!/usr/bin/env python3
"""Truth-fix tests (2026-11-26): stages derived from the files, NEXT as a list with questions beside the work,
$0 cap reads free, ingest by file name, "left buys" from rules/models.yaml, answered questions, rejected stills.
System fixes (2026-11-26, later): no world colours in any prompt, the Seedance engineer writes video prompts before
clips, the model resolution order (shot with model_by, project.video_model, models.yaml current_video), and Dreamina
costs shown in credits, never $0.

    python3 tests/test_truth.py            (from the pipeline folder)

Runs on a throwaway copy under the system temp folder: the pipeline code, and copies of four real projects
(jiuweihu3, changfengyao, jiuweihu2, eigen-bs; big media files are linked, never written). No paid call, no network,
nothing in the real pipeline/projects is changed. Expectations on real projects are loose (at least, one of) so the
tests still hold as Grace keeps working.
"""
import ast, csv, os, shutil, subprocess, sys, tempfile, time

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix="truthtest-")
PIPE = os.path.join(TMP, "pipeline")
REAL = ("jiuweihu3", "changfengyao", "jiuweihu2", "eigen-bs")
RESULTS = []
# a real 1x1 PNG, so thumbnails and contact sheets have something valid to read
PNG = __import__("base64").b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFBQIAX8jx0gAAAABJRU5ErkJggg==")


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{detail}]"))


def copy_project(pid):
    """Small files copied (so tests may write them); files over 2 MB linked (read only, never written)."""
    # frozen copy (2026-11-29): tests read tests/fixtures/projects-2026-11-29/ (tests/fixtures/make_frozen.py), not Grace's
    # live projects, which move on while she works; LGC_TESTS_LIVE=1 reads the live ones
    src = os.path.join(SRC, "projects", pid) if os.environ.get("LGC_TESTS_LIVE") == "1" else os.path.join(SRC, "tests", "fixtures", "projects-2026-11-29", pid)
    dst = os.path.join(PIPE, "projects", pid)
    for root, dirs, files in os.walk(src):
        dirs[:] = [x for x in dirs if x not in ("room", "__pycache__")]
        out = os.path.join(dst, os.path.relpath(root, src))
        os.makedirs(out, exist_ok=True)
        for f in files:
            a, b = os.path.join(root, f), os.path.join(out, f)
            shutil.copy2(a, b)                 # always a real copy, never a link (2026-11-29)
        shutil.copystat(root, out)


def setup():
    os.makedirs(os.path.join(PIPE, "projects"))
    for d in ("bin", "rules", "templates"):
        shutil.copytree(os.path.join(SRC, d), os.path.join(PIPE, d), ignore=shutil.ignore_patterns("__pycache__", "*.bak*"))
    for pid in REAL:
        if os.path.isdir(os.path.join(SRC, "projects", pid)):
            copy_project(pid)
    sys.path.insert(0, os.path.join(PIPE, "bin"))


def lgc_cli(*args):
    r = subprocess.run([sys.executable, "bin/lgc.py"] + list(args), cwd=PIPE, capture_output=True, text=True, timeout=120,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    return r.returncode, r.stdout + r.stderr


def set_yaml(pid, fn):
    import yaml
    f = os.path.join(PIPE, "projects", pid, "project.yaml")
    y = yaml.safe_load(open(f, encoding="utf-8"))
    fn(y)
    open(f, "w", encoding="utf-8").write(yaml.safe_dump(y, allow_unicode=True, sort_keys=False))


def satisfy_prompt_gate(lgc, pid):
    """Give this pricing fixture current prompt provenance; the gate itself has its own tests."""
    import knowledge_gate, videogen, yaml
    d, p, shots, edit, takes, media = lgc.load(pid)
    required = knowledge_gate.prompt_required_sources(d)
    for source in required:
        path = os.path.join(TMP, source) if source.startswith(("kb/", "pipeline/")) else os.path.join(d, source)
        if source.endswith("/"):
            os.makedirs(path, exist_ok=True)
        elif not os.path.exists(path):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, "w", encoding="utf-8").write("test fixture\n")
    provenances = {}
    for shot in shots:
        prompt = lgc.video_prompt(d, shot)["full"]
        model = lgc.resolve_model(p, shot)[0]
        start = shot.get("keeper_still") or shot.get("start_frame")
        has_image = bool(start) and str(start).lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
        text_only = model in videogen.TEXT_ONLY or ((p.get("project") or {}).get("allow_text_to_video") and model in videogen.T2V and not has_image)
        if text_only:
            prompt = lgc._scene_prompt(shot, prompt)
        provenance = {
            "author": "test_fixture", "authored_at": "2026-12-06T00:00:00-05:00",
            "sources_read": required, "before_sending": True,
            "resolved_prompt_sha256": knowledge_gate.prompt_sha256(prompt),
        }
        shot["prompt_provenance"] = provenance
        provenances[shot["id"]] = provenance
        active_version = p.get("_version")
        if active_version:
            shot.setdefault("versions", {}).setdefault(active_version, {})["prompt_provenance"] = provenance
    open(os.path.join(d, "shots.yaml"), "w", encoding="utf-8").write(yaml.safe_dump({"shots": shots}, allow_unicode=True, sort_keys=False))
    review_path = os.path.join(d, "review.yaml")
    if os.path.isfile(review_path):
        review = yaml.safe_load(open(review_path, encoding="utf-8")) or {}
        for version_rows in review.values():
            if isinstance(version_rows, dict):
                for shot_id, row in version_rows.items():
                    if isinstance(row, dict) and shot_id in provenances:
                        row["prompt_provenance"] = provenances[shot_id]
        open(review_path, "w", encoding="utf-8").write(yaml.safe_dump(review, allow_unicode=True, sort_keys=False))


def main():
    setup()
    import lgc, ui, images
    P = os.path.join(PIPE, "projects")
    gates_before = {pid: open(os.path.join(P, pid, "project.yaml"), encoding="utf-8").read() for pid in REAL if os.path.isdir(os.path.join(P, pid))}

    # ---- Python 3.9: the changed files parse with 3.9 grammar
    for f in ("bin/lgc.py", "bin/ui.py", "bin/images.py", "bin/room.py", "bin/videogen.py", "tests/test_truth.py"):
        try:
            ast.parse(open(os.path.join(SRC, f), encoding="utf-8").read(), feature_version=(3, 9))
            check(f"{f} parses as Python 3.9", True)
        except SyntaxError as e:
            check(f"{f} parses as Python 3.9", False, e)

    # ---- 1. derived stages
    d, p, shots, edit, takes, media = lgc.load("jiuweihu3")
    G = lgc.progress(p, shots, d)
    # jiuweihu3 was posted late on Nov 26, so its derived phase moved on; the check is that it is past intent (slice 1 fix)
    check("jiuweihu3: phase from the files is past intent (plan, produce or later)", G["phase"] in ("plan", "produce", "edit", "release", "learn", "done"), G["phase"])
    check("jiuweihu3: at least 7 stills approved counted as produce evidence", len(G["approved"]) >= 7 and G["gates"]["produce"]["state"] in ("active", "done"), G["gates"]["produce"])
    check("jiuweihu3: continuity done from 5/5 approved masters", G["gates"]["continuity"]["state"] == "done", G["gates"]["continuity"])
    check("jiuweihu3: edit/release are unknown unless a render, a post or a click shows them (each with its reason)",
          all(G["gates"][g]["state"] == "unknown" or G["gates"][g].get("why") for g in ("edit", "release")), (G["gates"]["edit"], G["gates"]["release"]))
    check("phase_of(p) uses the derived stage", lgc.phase_of(p) == G["phase"])
    S = ui.state("jiuweihu3")
    check("Studio state: phase, stage dots and count are derived", S["phase"] == G["phase"] and S["gate_state"]["continuity"]["state"] == "done" and S["gates_done"] == G["done"])
    check("Studio state: gates as clicked are still passed through", S["gates"]["intent"] in ("open", "done", "waived"))

    d, p, shots, edit, takes, media = lgc.load("changfengyao")
    G = lgc.progress(p, shots, d)
    check("changfengyao: phase is continuity, plan or produce", G["phase"] in ("continuity", "plan", "produce"), G["phase"])
    ms = p.get("masters") or []
    exp = "done" if all(m.get("approved") for m in ms) else "active"
    check("changfengyao: continuity matches the masters' approvals", G["gates"]["continuity"]["state"] == exp and "masters" in G["gates"]["continuity"]["why"], G["gates"]["continuity"])
    check("changfengyao: no stills yet means produce is not done", G["gates"]["produce"]["state"] in ("unknown", "active"))

    d, p, shots, edit, takes, media = lgc.load("jiuweihu2")
    G = lgc.progress(p, shots, d)
    check("jiuweihu2: release done from the posted mp4 in release/", G["gates"]["release"]["state"] == "done" and "posted" in G["gates"]["release"]["why"], G["gates"]["release"])
    check("jiuweihu2: phase is learn or done (not intent)", G["phase"] in ("learn", "done"), G["phase"])
    U = ui.upcoming()
    card = next((x for x in U["projects"] if x["id"] == "jiuweihu2"), {})
    check("Projects modal: jiuweihu2 is on the done shelf with its derived phase", card.get("state") == "done" and card.get("phase") in ("learn", "done"), card)
    j3 = next((x for x in U["projects"] if x["id"] == "jiuweihu3"), {})
    check("Projects modal: jiuweihu3 card no longer reads intent 0/9", j3.get("phase") != "intent" and j3.get("gates_done", 0) > 0
          and ("approved" in (j3.get("progress") or "") or j3.get("state") == "done"), j3)
    order = [x["id"] for x in U["projects"]]
    # since the shelves (2026-11-27): In production first, then Inventory, Parked, Done; furthest along first inside each
    rank = {"production": 0, "inventory": 1, "parked": 2, "done": 3}
    keys = [(rank.get(x.get("shelf"), 0), -(x.get("phase_i") or 0), -(x.get("gates_done") or 0)) for x in U["projects"]]
    check("Projects modal: sorted by shelf, then furthest along first", keys == sorted(keys) and order.index("changfengyao") < order.index("jiuweihu2"), order)

    d, p, shots, edit, takes, media = lgc.load("eigen-bs")
    G = lgc.progress(p, shots, d)
    check("eigen-bs (old Eigen test): phase is not intent", G["phase"] != "intent", G["phase"])
    check("eigen-bs: text-to-video shots need no framing or blocking to count as planned", G["gates"]["plan"]["state"] == "done", G["gates"]["plan"])

    # clicked gates still count; gates in project.yaml never written by the derivation
    set_yaml("changfengyao", lambda y: y["gates"].update({"continuity": "waived"}))
    d, p, shots, edit, takes, media = lgc.load("changfengyao")
    G = lgc.progress(p, shots, d)
    check("a gate clicked waived still counts", G["gates"]["continuity"]["state"] in ("waived", "done") and G["gates"]["continuity"]["src"] in ("clicked", "files"))
    shutil.copy2(os.path.join(SRC, "projects", "changfengyao", "project.yaml"), os.path.join(P, "changfengyao", "project.yaml"))
    for pid, txt in gates_before.items():
        if pid != "changfengyao":
            check(f"{pid}: project.yaml not written by deriving stages", open(os.path.join(P, pid, "project.yaml"), encoding="utf-8").read() == txt)

    # a new project: nothing guessed
    rc, out = lgc_cli("init", "fresh", "--title", "Fresh test", "--format", "music_video")
    d, p, shots, edit, takes, media = lgc.load("fresh")
    G = lgc.progress(p, shots, d)
    check("new project: later stages unknown, never guessed", all(G["gates"][g]["state"] == "unknown" for g in ("structure", "continuity", "plan", "produce", "edit", "release", "learn")), G["gates"])
    check("new project: phase is an early stage", G["phase"] in ("intent", "source"), G["phase"])

    # cache: second call returns the cached result; a file change refreshes it
    d, p, shots, edit, takes, media = lgc.load("jiuweihu3")
    a = lgc.progress(p, shots, d)
    b = lgc.progress(p, shots, d)
    check("progress is cached per fingerprint", a is b)

    # ---- 2. NEXT list with questions beside the work
    d, p, shots, edit, takes, media = lgc.load("jiuweihu3")
    NL = lgc.next_steps(p, shots, takes, edit)
    texts = [x["text"] for x in NL]
    check("NEXT: at most 4 lines", 1 <= len(NL) <= 4, texts)
    if p.get("open_questions"):
        check("NEXT: questions are one line first", NL[0]["kind"] == "question" and NL[0]["text"].startswith(("1 question:", f"{len(p['open_questions'])} questions")), texts)
        check("NEXT: work steps shown beside the question", len(NL) >= 2 and all(x["kind"] != "question" for x in NL[1:]), texts)
    check("NEXT: steps name an owner", all(x["kind"] == "question" or x["text"].split(":")[0] in ("You", "ChatGPT", "Claude", "Studio", "Seedance engineer") for x in NL), texts)
    one = lgc.next_action(p, shots, takes, edit, lgc.phase_of(p))
    check("old next_action still returns one line", isinstance(one, str) and "\n" not in one and one.startswith(NL[0]["text"][:20]))

    # a question that names what it blocks. One shot gets a video prompt first, so a clip step exists to hold back.
    vp0 = next((x for x in lgc.next_steps(p, shots, takes, edit, limit=8) if x["kind"] == "video_prompts"), None)
    if vp0:
        ui.set_shot_field("jiuweihu3", vp0["shots"][0], "motion_prompt", "She turns her head toward the river; the camera holds.")
    def add_q(y):
        y["open_questions"] = [{"q": "Which arrow colour?", "blocks": ["S03"]}, {"q": "Which model for the clips?", "blocks": ["clips"]}]
        y.setdefault("project", {})
    set_yaml("jiuweihu3", add_q)
    d, p, shots, edit, takes, media = lgc.load("jiuweihu3")
    NL = lgc.next_steps(p, shots, takes, edit, limit=8)
    texts = [x["text"] for x in NL]
    qlines = [t for t in texts if "question" in t and t.startswith(("1 question", "2 questions"))]
    check("NEXT: two questions as one line", qlines == [next((t for t in texts if t.startswith("2 questions, first: Which arrow colour?")), None)], texts)
    # AGE-400: a question leads only when it holds a step back; otherwise the step that moves the project leads
    check("NEXT: a question leads only when it holds a step", NL[0]["kind"] != "question" or any(x["blocked"] for x in NL) or len(NL) == 1, texts)
    fixl = next((x for x in NL if x["kind"] == "stills_fix"), None)
    if fixl:
        check("NEXT: a question blocking S03 takes only S03 out of the fix step", "S03" not in fixl["shots"] and "S03 waits for a question" in fixl["text"] and not fixl["blocked"], fixl)
    clip = next((x for x in NL if x["kind"] == "clips_make"), None)
    every_kept = all(s_.get("keeper_clip") for s_ in shots)     # once every shot has its kept clip there is no clip step to hold back
    check("NEXT: a question blocking clips holds the clips step back and says so",
          (clip is not None and clip["blocked"] and "waits for the answer" in clip["text"] and NL[-1] is clip) or (clip is None and every_kept), texts)
    vpl = next((x for x in NL if x["kind"] == "video_prompts"), None)
    check("NEXT: a question blocking clips does not hold back writing the video prompts", vpl is None or not vpl["blocked"], texts)
    q_noblock = lgc.questions({"open_questions": ["plain question"]})
    check("a question without blocks: blocks nothing", q_noblock == [{"q": "plain question", "blocks": []}])
    S = ui.state("jiuweihu3")
    check("Studio state: open_questions stay strings for older code", S["open_questions"] == ["Which arrow colour?", "Which model for the clips?"] and S["questions"][0]["blocks"] == ["S03"])
    r = ui.answer_question("jiuweihu3", {"q": "Which arrow colour?", "a": "bronze"})
    d, p, shots, edit, takes, media = lgc.load("jiuweihu3")
    check("answering a {q, blocks} question moves it to answered", r.get("ok") and [q["q"] for q in lgc.questions(p)] == ["Which model for the clips?"]
          and any(a["q"] == "Which arrow colour?" and a["a"] == "bronze" for a in lgc.answered_questions(p)), r)

    # ---- 7. answered questions shown, only open ones counted
    S = ui.state("changfengyao")
    import yaml
    y = yaml.safe_load(open(os.path.join(P, "changfengyao", "project.yaml"), encoding="utf-8"))
    check("changfengyao: answered questions passed to Studio, read only", len(S["answered"]) == len(y.get("answered_questions") or []) and len(S["answered"]) >= 1)
    check("changfengyao: only open questions counted", len(S["open_questions"]) == len(y.get("open_questions") or []))
    nq = [x for x in S["next_list"] if x["kind"] == "question"]
    check("changfengyao: question line counts open ones only", (not y.get("open_questions") and not nq) or (nq and nq[0]["text"].startswith(f"{len(y['open_questions'])} question")))

    # ---- 3. $0 cap
    d, p, shots, edit, takes, media = lgc.load("eigen-bs")
    check("cap 0 reads as free (cap_of None)", lgc.cap_of(p) is None)
    NL = lgc.next_steps(p, shots, takes, edit)
    check("cap 0: no STOP line", not any("STOP" in x["text"] for x in NL), [x["text"] for x in NL])
    S = ui.state("eigen-bs")
    check("cap 0: Studio state says free, no buys", S["free"] is True and S["cap"] is None and S["buys"] == [])
    check("cap null also free", lgc.cap_of({"project": {"budget_cap_usd": None}}) is None and lgc.cap_of({"project": {}}) is None)
    rc, out = lgc_cli("status", "eigen-bs")
    check("lgc status: free project, no STOP", "free" in out and "STOP" not in out, out[-400:])
    set_yaml("eigen-bs", lambda y: y["project"].update({"budget_cap_usd": 0.5}))
    with open(os.path.join(P, "eigen-bs", "takes.csv"), "a", encoding="utf-8", newline="") as fh:
        csv.writer(fh).writerow(["2026-11-26", "BS01", "video", "atlas", "wan3", "", "0.6", "", "", "", "BS01_v1.mp4", ""])
    d, p, shots, edit, takes, media = lgc.load("eigen-bs")
    NL = lgc.next_steps(p, shots, takes, edit)
    check("a real cap that is reached still says STOP", any("STOP" in x["text"] for x in NL), [x["text"] for x in NL])

    # ---- 6. "left buys" from rules/models.yaml
    d, p, shots, edit, takes, media = lgc.load("jiuweihu3")
    M = yaml.safe_load(open(os.path.join(PIPE, "rules", "models.yaml"), encoding="utf-8"))
    cur = M.get("current_video") or []
    has_rate = any(((M["video"].get(k) or {}).get("usd_per_sec") or {}).get("720p") for k in cur)
    pp = dict(p, project={k: v for k, v in (p.get("project") or {}).items() if k != "video_model"})   # about current_video, whatever the live project uses
    check("models line: current model without a USD rate hides the line", has_rate or lgc.buys(pp, takes) == [], lgc.buys(pp, takes))
    check("models line: no hard-coded wan3/kling4 in Studio's header", ui.state("jiuweihu3")["buys"] == lgc.buys(p, takes))
    p["project"]["video_model"] = "kling4"
    B = lgc.buys(p, takes)
    r = M["video"]["kling4"]["usd_per_sec"]["720p"]
    check("models line: project.video_model with a known rate shows seconds from models.yaml", B and B[0]["model"] == "kling4" and B[0]["seconds"] == int(round((lgc.cap_of(p) - lgc.spend(takes)) / r)), B)
    p["project"]["video_model"] = "no_such_model"
    check("models line: unknown model shows nothing", lgc.buys(p, takes) == [])
    shutil.copy2(os.path.join(PIPE, "rules", "models.yaml"), os.path.join(TMP, "models.yaml.keep"))
    M2 = dict(M)
    M2["video"] = {k: {kk: vv for kk, vv in (v or {}).items() if kk != "usd_per_sec"} for k, v in M["video"].items()}
    open(os.path.join(PIPE, "rules", "models.yaml"), "w").write(yaml.safe_dump(M2))
    p["project"]["video_model"] = "kling4"
    check("models line: rates missing from models.yaml hide the line", lgc.buys(p, takes) == [])
    shutil.copy2(os.path.join(TMP, "models.yaml.keep"), os.path.join(PIPE, "rules", "models.yaml"))

    # ---- 5. ingest by file name, with a temp project
    rc, out = lgc_cli("init", "ingtest", "--title", "Ingest test", "--format", "narrative_short")
    pd = os.path.join(P, "ingtest")
    open(os.path.join(pd, "shots.yaml"), "w").write(
        "shots:\n- {id: S03, time: [0, 3], status: planned}\n- {id: S04, time: [3, 6], status: planned}\n"
        "- {id: S05, time: [6, 9], status: stills_approved}\n- {id: S06, time: [9, 12], status: planned}\n")
    inbox = os.path.join(pd, "media", "inbox")
    os.makedirs(inbox, exist_ok=True)
    old = time.time() - 60
    for n in ("S03_start.png", "s04_end_a.png", "S05_start.png", "notes-screenshot.png"):
        open(os.path.join(inbox, n), "wb").write(PNG)
        os.utime(os.path.join(inbox, n), (old, old))
    open(os.path.join(inbox, "S06_start.png"), "wb").write(PNG)     # just saved: must wait
    rc, out = lgc_cli("ingest", "ingtest")
    st = os.path.join(pd, "media", "stills")
    have = sorted(os.listdir(st)) if os.path.isdir(st) else []
    check("ingest by name: S03_start.png filed as S03_start_gpt1", "S03_start_gpt1.png" in have, (have, out))
    check("ingest by name: s04_end_a.png filed as S04_end_gpt1", "S04_end_gpt1.png" in have, have)
    check("ingest by name: a file naming no shot stays in the inbox", os.path.exists(os.path.join(inbox, "notes-screenshot.png")) and "no shot or key" in out, out)
    check("ingest by name: a file changed in the last 5 s is left for next time", os.path.exists(os.path.join(inbox, "S06_start.png")) and "still saving" in out, out)
    rv = yaml.safe_load(open(os.path.join(pd, "review.yaml"), encoding="utf-8")) or {}
    check("ingest: planned shots become stills_ready", (rv.get("_") or {}).get("S03", {}).get("status") == "stills_ready" and (rv.get("_") or {}).get("S04", {}).get("status") == "stills_ready", rv)
    check("ingest: never downgrades (S05 stays stills_approved)", "S05" not in (rv.get("_") or {}) and lgc.load("ingtest")[2][2]["status"] == "stills_approved", rv)
    rows = list(csv.DictReader(open(os.path.join(pd, "takes.csv"), encoding="utf-8")))
    check("ingest: $0 takes logged with the key from the name", any(r["shot"] == "S03_start" and r["cost_usd"] == "0" for r in rows) and any(r["shot"] == "S04_end" for r in rows))
    rc, out = lgc_cli("ingest", "ingtest", "S06")          # explicit key still files everything (the settled ones) under it
    have = sorted(os.listdir(st))
    check("ingest with a key: the old one-key use still works", "S06_gpt1.png" in have and not os.path.exists(os.path.join(inbox, "notes-screenshot.png")), (have, out))
    os.utime(os.path.join(inbox, "S06_start.png"), (old, old))
    open(os.path.join(inbox, "whatever.png"), "wb").write(PNG)
    os.utime(os.path.join(inbox, "whatever.png"), (old, old))
    r = ui.ingest("ingtest", "S04", by_name=True)          # the ChatGPT tab's File them: by name, the rest under the picked key
    have = sorted(os.listdir(st))
    check("File them: by name first (S06_start), the rest under the picked key (S04)", r["ok"] and "S06_start_gpt1.png" in have and "S04_gpt1.png" in have, (r, have))
    for n in ("S04_hit1.png", "S04_hit2.png", "S04_hit2 (1).png", "S04_hit3.png", "new-screenshot.png"):
        with open(os.path.join(inbox, n), "wb") as file:
            file.write(PNG)
        os.utime(os.path.join(inbox, n), (old, old))
    rc, out = lgc_cli("ingest", "ingtest", "S06", "--by-name")
    expected = {"S04_hit1_gpt1.png", "S04_hit2_gpt1.png", "S04_hit2_gpt2.png", "S04_hit3_gpt1.png", "S06_gpt2.png"}
    check("ingest by name: storyboard hits stay separate and unrecognized names use the fallback",
          rc == 0 and expected.issubset(os.listdir(st)), out)
    check("name_key cases", images.name_key("S03_start (1).png", ["S03"]) == "S03_start" and images.name_key("S07.png", ["S07"]) == "S07"
          and images.name_key("girl-v2.png", ["S01"], ["girl"]) == "girl" and images.name_key("S99_start.png", ["S01"]) is None
          and images.name_key("S04_ending.png", ["S04"]) == "S04")

    # ---- rejected stills fold away in the shot drawer
    S = ui.state("jiuweihu3")
    rej = {x["id"]: [os.path.basename(f) for f in x["rejected"]] for x in S["shots"]}
    rows = list(csv.DictReader(open(os.path.join(P, "jiuweihu3", "takes.csv"), encoding="utf-8")))
    no = {os.path.basename(r["file"]) for r in rows if (r.get("keeper") or "").lower() == "no" and r.get("file", "").startswith("S01")}
    check("drawer: rejected S01 stills are passed as rejected", no and set(rej.get("S01", [])) == no - {os.path.basename(str(S["shots"][0].get("keeper_still") or ""))}, (rej.get("S01"), no))
    if rej.get("S01"):
        f = next(x for x in S["shots"] if x["id"] == "S01")["rejected"][0]
        r = ui.review("jiuweihu3", {"shot": "S01", "action": "unreject", "file": f})
        S = ui.state("jiuweihu3")
        check("drawer: Keep instead un-rejects (back with the candidates)", r.get("ok") and f not in next(x for x in S["shots"] if x["id"] == "S01")["rejected"], r)
    html = open(os.path.join(PIPE, "bin", "ui.html"), encoding="utf-8").read()
    check("ui.html: Other candidates excludes rejected, with N rejected · show and Keep instead",
          "&&!rejS.has(f));" in html and "rejected · show</summary>" in html and 'data-a="unreject"' in html)

    # ---- 2 and 4 in the page: NEXT list, stale banner
    check("ui.html: NEXT is no longer overwritten by 'Answer the open questions first'", "Answer the open questions first" not in html and "S.next_list" in html)
    check("ui.html: stale-code banner shown from /api/fp, no reload loop", 'id="stalebar"' in html and "Studio code changed. Restart: click Studio in the Dock." in html
          and '$("#stalebar").hidden=!r.stale' in html and "location.reload" not in html)
    check("ui.html: free projects read $0 · free", "· free</span>" in html)
    js = "\n;\n".join(__import__("re").findall(r"<script[^>]*>(.*?)</script>", html, __import__("re").S))
    jf = os.path.join(TMP, "ui.js")
    open(jf, "w").write(js)
    if shutil.which("node"):
        r = subprocess.run(["node", "--check", jf], capture_output=True, text=True)
        check("ui.html script parses (node --check)", r.returncode == 0, r.stderr[:300])
    satisfy_prompt_gate(lgc, "jiuweihu3")
    system_fixes(lgc, ui, P, html)
    model_dialog(lgc, ui, P, html)
    for f in ("bin/lgc.py", "bin/images.py", "bin/ui.py", "bin/ui.html", "bin/videogen.py", "rules/models.yaml", "templates/shots.yaml",
              "templates/project.yaml", "universes/shanhaijing.yaml", "tests/test_truth.py"):
        check(f"no em dash in {f}", chr(0x2014) not in open(os.path.join(SRC, f), encoding="utf-8").read())

    print(f"\n{sum(RESULTS)} passed, {len(RESULTS) - sum(RESULTS)} failed")
    return 0 if all(RESULTS) else 1


def system_fixes(lgc, ui, P, html):
    import yaml
    import videogen as V
    # ---- 8. world colours: never added to a prompt, in any project
    shutil.copy2(os.path.join(SRC, "projects", "jiuweihu3", "project.yaml"), os.path.join(P, "jiuweihu3", "project.yaml"))
    shutil.copy2(os.path.join(SRC, "projects", "jiuweihu3", "shots.yaml"), os.path.join(P, "jiuweihu3", "shots.yaml"))
    U = yaml.safe_load(open(os.path.join(PIPE, "universes", "shanhaijing.yaml"), encoding="utf-8")) if os.path.exists(os.path.join(PIPE, "universes", "shanhaijing.yaml")) else None
    if U is None:                         # the universe file as Studio had it, so the check is real
        os.makedirs(os.path.join(PIPE, "universes"), exist_ok=True)
        shutil.copy2(os.path.join(SRC, "universes", "shanhaijing.yaml"), os.path.join(PIPE, "universes", "shanhaijing.yaml"))
        U = yaml.safe_load(open(os.path.join(PIPE, "universes", "shanhaijing.yaml"), encoding="utf-8"))
    magic = (U.get("magic") or "").strip()
    bad = []
    for pid in ("jiuweihu3", "jiuweihu2"):
        d, p, shots, edit, takes, media = lgc.load(pid)
        check(f"{pid} is a shanhaijing project (the case that used to get world colours)", (p.get("project") or {}).get("universe") == "shanhaijing")
        for s in shots:
            vp = lgc.video_prompt(d, s)
            if "magic" in vp or "Effect colours in this world" in vp["full"] or (magic and magic[:40] in vp["full"]):
                bad.append(f"{pid} {s['id']}")
        for g in lgc.load_groups(d):
            gi = lgc.group_info(d, p, shots, g, lgc.load_groups(d))
            if "magic" in gi or "Effect colours in this world" in gi["full"]:
                bad.append(f"{pid} beat {g['id']}")
    check("world colours absent from every shot and beat prompt", not bad, bad[:5])
    v = ui.vprompt("jiuweihu3", "S01")
    check("Studio's prompt view has no world colours", "magic" not in v and "Effect colours" not in v["full"], list(v))
    check("lgc.universe_magic is gone", not hasattr(lgc, "universe_magic"))
    check("ui.html: no '+ world colours' block in the drawer or the cost window", "world colours" not in html and "v.magic" not in html)
    check("universe file kept as reference, says Studio no longer injects it",
          "no longer adds" in open(os.path.join(SRC, "universes", "shanhaijing.yaml"), encoding="utf-8").read())

    # ---- 9. video prompts before clips. jiuweihu3's motion prompts were written in Studio on 2026-11-26, so the
    # temp copy has them blanked first (the check is about blank prompts, not about the real project's state).
    for s_ in lgc.load("jiuweihu3")[2]:
        ui.set_shot_field("jiuweihu3", s_["id"], "motion_prompt", None)
    d, p, shots, edit, takes, media = lgc.load("jiuweihu3")
    NL = lgc.next_steps(p, shots, takes, edit, limit=8)
    vpl = next((x for x in NL if x["kind"] == "video_prompts"), None)
    cl = next((x for x in NL if x["kind"] == "clips_make"), None)
    blank = [s["id"] for s in shots if not (s.get("motion_prompt") or "").strip()]
    check("blank motion prompts: 'Seedance engineer: write video prompts for ...' is offered (none needed once every shot has its kept clip)",
          (vpl is not None and vpl["text"].startswith("Seedance engineer: write video prompts for ") and vpl["text"].endswith(f"({len(vpl['shots'])} shots)") and set(vpl["shots"]) <= set(blank))
          or (vpl is None and all(s_.get("keeper_clip") for s_ in shots)), [x["text"] for x in NL])
    check("blank motion prompts: no 'Studio: make clips' step for those shots", cl is None or not set(cl["shots"]) & set(vpl["shots"] if vpl else []), [x["text"] for x in NL])
    if vpl:
        two = vpl["shots"][:2]
        for sid in two:
            ui.set_shot_field("jiuweihu3", sid, "motion_prompt", "The man draws the bow slowly; the camera holds on his hands.")
        d, p, shots, edit, takes, media = lgc.load("jiuweihu3")
        NL = lgc.next_steps(p, shots, takes, edit, limit=8)
        vpl2 = next((x for x in NL if x["kind"] == "video_prompts"), None)
        cl = next((x for x in NL if x["kind"] == "clips_make"), None)
        check("with a motion prompt the clip step is offered for those shots only", cl is not None and cl["shots"] == two, [x["text"] for x in NL])
        check("the video prompt step keeps only the shots still without one", (vpl2 is None and len(vpl["shots"]) == 2) or (vpl2 and not set(vpl2["shots"]) & set(two)), [x["text"] for x in NL])
        S = ui.state("jiuweihu3")
        hm = {x["id"]: x["has_motion"] for x in S["shots"]}
        check("Studio state: has_motion per shot", hm[two[0]] is True and any(v_ is False for v_ in hm.values()), hm)
    check("ui.html: drawer says the video prompt is missing and asks for an extra confirm (drawer and batch)",
          "Video prompt missing: written by the Seedance engineer before clips" in html and "s.has_motion===false&&!confirm(NOPROMPT_ASK(" in html
          and "if(np.length&&!confirm(NOPROMPT_ASK(" in html)
    check("ui.html: NEXT shows owner names up to 20 characters", "/^([^:]{1,20}):" in html)

    # ---- 10. model resolution: shot with model_by, else project.video_model, else models.yaml current_video[0]
    M = yaml.safe_load(open(os.path.join(PIPE, "rules", "models.yaml"), encoding="utf-8"))
    cur0 = (M.get("current_video") or [None])[0]
    # Grace moved the live jiuweihu3 to kling4 at 22:15; these checks are about the rule, so the copy is pinned.
    set_yaml("jiuweihu3", lambda y: y["project"].update(video_model="seedance_dreamina"))
    d, p, shots, edit, takes, media = lgc.load("jiuweihu3")
    check("jiuweihu3 (copy pinned to seedance_dreamina): project.video_model is seedance_dreamina", (p.get("project") or {}).get("video_model") == "seedance_dreamina")
    R = {s["id"]: lgc.resolve_model(p, s) for s in shots}
    check("jiuweihu3: template-default kling4 on the shots yields to the project model", all(r == ("seedance_dreamina", "project") for r in R.values()), R)
    s0 = dict(shots[0], model="kling4", model_by="grace")
    check("a shot model chosen after creation (model_by) wins", lgc.resolve_model(p, s0) == ("kling4", "shot"))
    check("a shot model that is not a template default wins", lgc.resolve_model(p, dict(shots[0], model="seedance2")) == ("seedance2", "shot"))
    old = {"project": {"id": "old"}}
    check("old project, no video_model: its shot model is kept as is", lgc.resolve_model(old, {"model": "kling4"}) == ("kling4", "shot"))
    check("no shot model, no project model: models.yaml current_video[0]", lgc.resolve_model(old, {}) == (cur0, "studio"), lgc.resolve_model(old, {}))
    check("project video_model as a list: the first", lgc.resolve_model({"project": {"video_model": ["seedance_dreamina", "kling4"]}}, {"model": "wan3"}) == ("seedance_dreamina", "project"))
    S = ui.state("jiuweihu3")
    check("Studio cards show the resolved model and its source", all(x["model"] == "seedance_dreamina" and x["model_src"] == "project" for x in S["shots"]) and S["video_model"] == "seedance_dreamina")
    check("ui.html: card chip shows the resolved model with its source", 'title="Video model: ${esc(MSRC[s.model_src]||"")}"' in html and "esc(s.model||\"wan3\")" not in html)
    g = {"id": "GX", "shots": [shots[0]["id"]]}
    check("a beat with no model uses the project's video model", lgc.group_info(d, p, shots, g, [g])["model"] == "seedance_dreamina")
    rc, out = lgc_cli("init", "fresh2", "--title", "Fresh 2", "--format", "narrative_short")
    y = yaml.safe_load(open(os.path.join(P, "fresh2", "project.yaml"), encoding="utf-8"))
    check("a new project gets video_model from current_video at creation", (y.get("project") or {}).get("video_model") == cur0, (y.get("project") or {}).get("video_model"))
    tpl = open(os.path.join(SRC, "templates", "shots.yaml"), encoding="utf-8").read()
    ml = next((l for l in tpl.splitlines() if l.strip().startswith("model:")), "")
    check("shots template names no model (empty, no wan3/kling4 suggestion)", ml.split("#")[0].strip() == 'model: ""' and "wan3" not in ml and "kling4" not in ml, ml)

    # ---- 11. Dreamina cost: credits, never $0. A stand-in dreamina-canvas (signed in, nothing else) under a temp HOME.
    satisfy_prompt_gate(lgc, "jiuweihu3")
    home = os.path.join(TMP, "home")
    os.makedirs(os.path.join(home, ".local", "bin"), exist_ok=True)
    fake = os.path.join(home, ".local", "bin", "dreamina-canvas")
    open(fake, "w").write("#!/bin/sh\necho '{\"ok\":true,\"data\":{\"loggedIn\":true}}'\n")
    os.chmod(fake, 0o755)
    keep = dict(os.environ)
    os.environ.update(HOME=home, PATH=os.path.join(home, ".local", "bin") + os.pathsep + os.environ.get("PATH", ""))
    for k in ("DREAMINA_MODEL", "DREAMINA_USD_PER_CREDIT"):
        os.environ.pop(k, None)
    jf = os.path.join(P, "jiuweihu3", "jobs.jsonl")
    jobs_before = open(jf, encoding="utf-8").read() if os.path.exists(jf) else ""   # the real project has real jobs since 21:12
    try:
        check("Dreamina rate from models.yaml: Seedance 2.0 Pro 17 credits/s at $0.0015", V.dreamina_rate({}) == ("Seedance 2.0 Pro", 17.0, 0.0015), V.dreamina_rate({}))
        check("Dreamina rates: Fast 8, Mini 5, 2.5 is 37", [V.dreamina_rate({"DREAMINA_MODEL": m})[1] for m in ("Seedance 2.0 Fast", "seedance-2.0-mini", "Seedance 2.5")] == [8, 5, 37])
        check("Dreamina rate unknown for a model not in the table", V.dreamina_rate({"DREAMINA_MODEL": "Veo 3"})[1] is None)
        sid = shots[0]["id"]
        r = ui.estimate("jiuweihu3", {"kind": "clips", "shot": sid})
        it = (r.get("items") or [{}])[0]
        dur = int(__import__("re").search(r"(\d+) s", it.get("what", "0 s")).group(1)) if it else 0
        exp = f"about {17 * dur} credits (about ${17 * dur * 0.0015:.2f})"
        check("Make clip window, Dreamina: 'about N credits (about $X)' per clip and in the total", it.get("cost_text") == exp and r.get("total_text") == exp and it.get("est", 0) > 0, (r.get("items"), r.get("total_text"), r.get("errors")))
        check("Make clip window, Dreamina: no '$0' anywhere in the cost text", "$0 " not in (it.get("cost_text") or "") + " " and "$0.00" not in (r.get("total_text") or ""))
        keepm = open(os.path.join(PIPE, "rules", "models.yaml"), encoding="utf-8").read()
        M2 = yaml.safe_load(keepm)
        M2["video"]["seedance_dreamina"].pop("credits_per_sec", None)
        open(os.path.join(PIPE, "rules", "models.yaml"), "w", encoding="utf-8").write(yaml.safe_dump(M2, allow_unicode=True))
        r = ui.estimate("jiuweihu3", {"kind": "clips", "shot": sid})
        it = (r.get("items") or [{}])[0]
        check("no rate set: 'cost in Dreamina credits, rate not set', not $0", it.get("cost_text") == "cost in Dreamina credits, rate not set"
              and r.get("total_text") == "cost in Dreamina credits, rate not set", (r.get("items"), r.get("total_text"), r.get("errors")))
        open(os.path.join(PIPE, "rules", "models.yaml"), "w", encoding="utf-8").write(keepm)
        check("mixed total: dollars plus credits", ui._total_text([{"est": 0.86}, {"est": 0.56, "credits": 170, "cost_text": "x"}]) == "$0.86 + about 170 credits (about $0.56)")
        check("no Dreamina item: total_text None (dollar total as before)", ui._total_text([{"est": 0.43}]) is None)
        check("no job written by the dry runs", (open(jf, encoding="utf-8").read() if os.path.exists(jf) else "") == jobs_before)
    finally:
        os.environ.clear()
        os.environ.update(keep)
    check("ui.html: cost window shows cost_text and total_text, button never 'Spend $0.00' for credits",
          "i.cost_text?esc(i.cost_text)" in html and "r.total_text?esc(r.total_text)" in html and "SPENDLBL(r)" in html and "shows $0 here" not in html)


def model_dialog(lgc, ui, P, html):
    """Nov 26, 21:50: jiuweihu3 S01 to S06 went to kling4 on Atlas while project.video_model is seedance_dreamina.
    The Make clip window must open on the resolved project model, show it large with its cost, and a different model
    needs an explicit tick, enforced by the server too. The page's own functions run in node on the data Studio sends."""
    import json, re
    home = os.path.join(TMP, "home")
    keep = dict(os.environ)
    os.environ.update(HOME=home, PATH=os.path.join(home, ".local", "bin") + os.pathsep + os.environ.get("PATH", ""))
    jf = os.path.join(P, "jiuweihu3", "jobs.jsonl")
    jobs_before = open(jf, encoding="utf-8").read() if os.path.exists(jf) else ""
    # The live project may change model (Grace set kling4 at 22:15); this test pins its own copy to seedance_dreamina.
    set_yaml("jiuweihu3", lambda y: y["project"].update(video_model="seedance_dreamina"))
    satisfy_prompt_gate(lgc, "jiuweihu3")
    # spend_now must never run anything here: the CLI call and the task runner are replaced by recorders.
    ran = []
    real_cli, real_task = ui._cli, ui._task
    ui._cli = lambda args, timeout=600: (ran.append(list(args)) or (0, "")) if "--dry-run" not in args else real_cli(args, timeout)
    ui._task = lambda *a, **k: (ran.append(["task"] + [str(x) for x in a[:4]]) or {"id": 0})
    try:
        S = ui.state("jiuweihu3")
        sid = "S03"
        sh = next(x for x in S["shots"] if x["id"] == sid)
        check("state: jiuweihu3 S03 resolves to the project model seedance_dreamina", sh["model"] == "seedance_dreamina" and sh["model_src"] == "project"
              and S["video_model"] == "seedance_dreamina", (sh.get("model"), sh.get("model_src"), S.get("video_model")))
        # what the drawer's Make clip button sends (no model at all, as an old page or a batch might) and what the window opens on
        m = re.search(r"// <clipModelPlan>.*?// </clipModelPlan>", html, re.S)
        check("ui.html: clipBodyDefault and clipModelPlan are marked for this test", bool(m))
        mlbl = re.search(r"const MLBL=\{[^\n]*?\};", html)
        js_lib = (mlbl.group(0) if mlbl else "const MLBL={};") + "\n" + (m.group(0) if m else "")

        def page(state, body, r):
            src = js_lib + "\nconst [S,body,r]=JSON.parse(process.argv[1]);const b=clipBodyDefault(S,body);" \
                  "console.log(JSON.stringify({body:b,plan:clipModelPlan(S,b,r)}));"
            out = subprocess.run(["node", "-e", src, json.dumps([state, body, r])], capture_output=True, text=True, timeout=30)
            try:
                return json.loads(out.stdout)
            except ValueError:
                return {"error": out.stderr[-400:]}
        if not shutil.which("node"):
            check("node is installed for the dialog test", False)
            return
        b0 = page(S, {"kind": "clips", "shot": sid}, None)["body"]
        check("dialog default: a single shot with no model opens on the resolved project model", b0.get("model") == "seedance_dreamina", b0)
        r = ui.estimate("jiuweihu3", b0)
        out = page(S, b0, r)
        pl = out.get("plan") or {}
        check("dialog: large model line says Seedance（Dreamina 额度） with its credit cost", pl.get("label") == "Seedance（Dreamina 额度）"
              and pl.get("cost") == r.get("total_text") and "credits" in (pl.get("cost") or ""), (pl, r.get("errors")))
        check("dialog: project model, no tick needed, Send allowed", r.get("ok") and r.get("token") and not pl.get("need_tick") and not pl.get("differs")
              and pl.get("project") == "seedance_dreamina" and pl.get("src") == "project", (r.get("ok"), pl, r.get("errors")))
        # a stale shot object in the page (e.g. the old raw model) or the old template value must not decide
        S2 = json.loads(json.dumps(S))
        for x in S2["shots"]:
            if x["id"] == sid:
                x["model"] = None
        b1 = page(S2, {"kind": "clips", "shot": sid}, None)["body"]
        check("dialog default: with no shot model in the page data it falls back to the project model, not the first menu item",
              b1.get("model") == "seedance_dreamina", b1)
        # the menu: project model first and selected; no "each shot's own" for one shot
        check("ui.html: Model menu puts the project model first, marks it (project), and has no first-in-list default for one shot",
              "O=pm&&L.includes(pm)?[pm,...L.filter(m=>m!==pm)]:L" in html and '" (project)"' in html and "beat||body.shot?\"\":" in html)
        # picking kling4 in the menu
        bk = dict(b0, model="kling4")
        rk = ui.estimate("jiuweihu3", bk)
        pk = page(S, bk, rk).get("plan") or {}
        check("dialog: picking kling4 is priced but not sendable without the tick (no token)", not rk.get("ok") and not rk.get("token") and rk.get("needs_model_ok")
              and any("Use a different model for this shot" in e for e in rk.get("errors") or []), (rk.get("ok"), rk.get("errors")))
        check("dialog: kling4 shows 'not the model Studio picked' and the tick", pk.get("need_tick") and pk.get("differs") == [sid] and pk.get("label") == "kling4"
              and pk.get("resolved") == "seedance_dreamina", pk)
        check("ui.html: the tick reads 'Use a different model for this shot' and re-prices with model_ok; a new pick clears it",
              'id="mok"' in html and "Use a different model for this shot" in html and "model_ok:mok.checked||null" in html and "duration:null,model_ok:null" in html)
        rk2 = ui.estimate("jiuweihu3", dict(bk, model_ok=True))
        check("dialog: with the tick, kling4 gets a token (Grace's explicit choice)", rk2.get("ok") and rk2.get("token"), (rk2.get("ok"), rk2.get("errors")))
        # server guard: an old page that sends kling4 without the tick is refused before anything is sent
        tok = rk2.get("token")
        sp = ui.spend_now("jiuweihu3", dict(bk, token=tok))
        check("server: spend without model_ok is refused, nothing sent", not sp.get("ok") and ("expired" in sp.get("msg", "") or "not the model Studio picked" in sp.get("msg", "")), sp)
        mc = ui.model_check("jiuweihu3", bk)
        check("server: model_check flags kling4 against the resolved seedance_dreamina", [x["shot"] for x in mc["differs"]] == [sid] and mc["project"] == "seedance_dreamina", mc)
        rt = ui.estimate("jiuweihu3", dict(b0, token="x"))
        ui.TOKENS[rt["token"]] = (time.time() + 300, ui._sig(bk), "jiuweihu3")      # a token forged for kling4 without the tick
        sp2 = ui.spend_now("jiuweihu3", dict(bk, token=rt["token"]))
        check("server: even a matching token cannot send a different model without model_ok", not sp2.get("ok") and "Nothing was sent" in sp2.get("msg", ""), sp2)
        # the batch path ("Make clips for several shots"): no model, each shot's own = the resolved project model
        bb = {"kind": "clips", "shots": ["S04", "S05", "S06"]}
        bb2 = page(S, bb, None)["body"]
        rb = ui.estimate("jiuweihu3", bb2)
        pb = page(S, bb2, rb).get("plan") or {}
        check("batch: no model sent, every shot priced on seedance_dreamina, no tick", bb2.get("model") is None and rb.get("ok")
              and all(i["what"].startswith("seedance_dreamina") for i in rb.get("items") or [])
              and pb.get("label") == "Seedance（Dreamina 额度）" and not pb.get("need_tick"), (rb.get("items"), pb, rb.get("errors")))
        check("batch with kling4 picked needs the tick too", ui.estimate("jiuweihu3", dict(bb, model="kling4")).get("needs_model_ok") is True)
        # "another take with this seed" on an old Kling clip carries kling4: it needs the tick as well
        check("ui.html: 'use this seed' still opens the window through costFlow (so the tick applies)", "costFlow(x)" in html)
        # Grace 22:19: the window must fit the screen, Send always visible, extras under a closed "More options"
        css_ok = all(x in html for x in (".mbox{max-height:90vh;overflow:auto}", ".mbox.costwin{display:flex;flex-direction:column;overflow:hidden;padding:0}",
                                         ".mbox.costwin .mbody{padding:12px 22px;overflow:auto;flex:1 1 auto;min-height:0}", ".mbox.costwin .mfoot{"))
        check("layout: every window at most 90vh; the clip window pins head and foot and scrolls only the middle", css_ok)
        check("layout: the Send button and Total are in the pinned footer, the different-model tick too",
              re.search(r'<div class="mfoot">.*?id="mok".*?class="tot".*?id="mgo"', html, re.S) is not None)
        check("layout: 'More options' is closed by default and closes again when the window closes",
              '<details id="mmore" style="margin-top:12px" ${costMore?"open":""}>' in html and "let costMore=false;" in html and "costMore=false}" in html)
        mo = html[html.index('<details id="mmore"'):html.index("</details>`;", html.index('<details id="mmore"'))]
        check("layout: model menu, prices and keep rates, seed, look and hold, the cost table and the feeling are inside More options",
              all(x in mo for x in ("${mMenu}", "${mSeed}", 'id="mrest"', "${mTable}", "${mFeel}", "${mQs}")))
        check("layout: Eigen prompt expansion only for an Eigen model", '${/^eigen/.test(curModel)?mExp:""}' in mo)
        check("layout: the prompt shows as one line with Edit prompt; the feeling box is its own closed details",
              'id="psum"' in html and 'id="pedit">Edit prompt</button>' in html and '<div class="vp" id="mvp" hidden' in html and '<details class="feel" id="mfeel">' in html)
        check("nothing was run by the spend checks (no CLI call, no task)", ran == [], ran)
        check("no job written by the dialog tests", (open(jf, encoding="utf-8").read() if os.path.exists(jf) else "") == jobs_before)
    finally:
        ui._cli, ui._task = real_cli, real_task
        os.environ.clear()
        os.environ.update(keep)


if __name__ == "__main__":
    try:
        rc = main()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(rc)
