#!/usr/bin/env python3
"""Auto-edit Phase 2 tests (2026-11-30): song measure (R3), clip measures (R4), direction (R5), repair pass (R6),
plan card (R7), inbox (R16), and the endpoints the Cut tab calls.

    python3 tests/test_edit_plan.py            (from the pipeline folder; about two minutes)

Runs on a throwaway tree in a temp folder: the pipeline code, the deck and editing.md, the frozen jiuweihu4
(tests/fixtures/projects-2026-11-29) with its montage v11 and v12 recipes and the song from tests/fixtures/montage/,
and real copies of jiuweihu4's clips (read from projects/jiuweihu4/media/clips; SKIPs the plan checks without them).
Writes only in the temp folder. No paid call, no Claude call.
"""
import json, os, re, shutil, socket, subprocess, sys, tempfile, time, urllib.request

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIX = os.path.join(SRC, "tests", "fixtures")
TMP = tempfile.mkdtemp(prefix="editplan-")
PIPE = os.path.join(TMP, "pipeline")
RESULTS = []
SONG = os.path.join(FIX, "montage", "jiuweihu4-song-ref-tiktok-24s.wav")
REF = json.load(open(os.path.join(FIX, "montage", "jiuweihu4-tiktok-autocut-analysis.json"), encoding="utf-8"))


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{str(detail)[:700]}]"), flush=True)


def skip(name, why):
    print(f"SKIP {name}  ({why})", flush=True)


def setup():
    os.makedirs(os.path.join(PIPE, "projects"))
    for d in ("bin", "rules", "templates", "team", "universes"):
        if os.path.isdir(os.path.join(SRC, d)):
            shutil.copytree(os.path.join(SRC, d), os.path.join(PIPE, d), ignore=shutil.ignore_patterns("__pycache__", "*.bak*", "usage.jsonl", "setup.json"))
    os.makedirs(os.path.join(PIPE, "tools"))
    shutil.copy2(os.path.join(SRC, "tools", "techniques.py"), os.path.join(PIPE, "tools", "techniques.py"))
    for f in ("studio.yaml", "ideas.yaml"):
        if os.path.exists(os.path.join(SRC, f)):
            shutil.copy2(os.path.join(SRC, f), os.path.join(PIPE, f))
    kb = os.path.join(TMP, "kb", "craft")
    os.makedirs(kb)
    real_kb = os.path.join(os.path.dirname(SRC), "kb", "craft")
    for f in ("techniques.yaml", "editing.md"):
        shutil.copy2(os.path.join(real_kb, f), os.path.join(kb, f))
    shutil.copytree(os.path.join(real_kb, "styles"), os.path.join(kb, "styles"))
    pd = os.path.join(PIPE, "projects", "jiuweihu4")
    shutil.copytree(os.path.join(FIX, "projects-2026-11-29", "jiuweihu4"), pd)
    shutil.copy2(os.path.join(FIX, "montage", "jiuweihu4-montage-v11.yaml"), os.path.join(pd, "montage.yaml"))
    shutil.copy2(os.path.join(FIX, "montage", "jiuweihu4-montage-v12.yaml"), os.path.join(pd, "montage-v12.yaml"))
    os.makedirs(os.path.join(pd, "source"), exist_ok=True)
    shutil.copy2(SONG, os.path.join(pd, "source", "song-ref-tiktok-24s.wav"))
    real = os.path.join(SRC, "projects", "jiuweihu4", "media", "clips")
    have = 0
    if os.path.isdir(real):
        for f in os.listdir(real):
            if f.endswith(".mp4"):
                shutil.copy2(os.path.join(real, f), os.path.join(pd, "media", "clips", f))      # real copies, never links
                have += 1
    sys.path.insert(0, os.path.join(PIPE, "bin"))
    sys.path.insert(0, os.path.join(PIPE, "tools"))
    return pd, have >= 8


def test_song():
    import song
    t = time.time()
    m = song.measure(SONG)
    dt = time.time() - t
    check(f"R3: the jiuweihu4 song is 136 bpm (got {m['tempo']:g})", abs(m["tempo"] - 136.0) < 0.5, m["tempo"])
    ref = REF["beats"]
    d = [min(abs(r - x) for x in m["beats"]) for r in ref]
    within = sum(x <= 0.020 for x in d)
    check(f"R3: the same {len(ref)} beats as the TikTok analysis (got {len(m['beats'])})", len(m["beats"]) == len(ref), len(m["beats"]))
    check(f"R3: beats within 20 ms of the analysis: {within} of {len(ref)} (at least 95%)", within >= 0.95 * len(ref), d)
    check(f"R3: every beat within one analysis frame, 23 ms (worst {max(d) * 1000:.0f} ms)", max(d) <= 0.0235, max(d))
    check(f"R3: the loudest stretch is 15 to 21 s (got {m['loudest']})", 14.5 <= m["loudest"][0] <= 15.6 and 20.5 <= m["loudest"][1] <= 21.6, m["loudest"])
    check("R3: half-beats sit between the beats", all(a < h < b for a, h, b in zip(m["beats"], m["half_beats"], m["beats"][1:])))
    check(f"R3: loudness curve at 10 Hz for the whole song ({len(m['loudness_db'])} points)", abs(len(m["loudness_db"]) - 240) <= 2)
    print(f"     (song measured in {dt:.1f} s)")
    # a click track at 120 bpm: 120 bpm, beats on the clicks
    ck = os.path.join(TMP, "click.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=1000:duration=0.03", "-af", "apad=whole_dur=0.5",
                    "-ar", "22050", os.path.join(TMP, "one.wav")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "19", "-i", os.path.join(TMP, "one.wav"), "-ar", "22050", ck], check=True)
    c = song.measure(ck)
    off = [min(abs(b - k * 0.5) for k in range(21)) for b in c["beats"]]
    # librosa's tempo is a whole number of 23 ms frames per beat, so 120 bpm reads as 117.5 or 123.0 (lag 22 or 21); the beats
    # themselves are times on the clicks
    check(f"R3: a 120 bpm click track reads within one tempo step of 120 (got {c['tempo']:g}) with every beat on a click, within 2 frames (worst {max(off or [9]) * 1000:.0f} ms)",
          117 <= c["tempo"] <= 123.1 and off and max(off) <= 0.047 and len(c["beats"]) >= 17, c["beats"])


def test_measures():
    import measure
    d = os.path.join(TMP, "mclips")
    os.makedirs(d)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=180x320:rate=30:duration=2", "-f", "lavfi", "-i",
                    "color=c=gray:size=180x320:rate=30:duration=2", "-f", "lavfi", "-i", "testsrc=size=180x320:rate=30:duration=2",
                    "-filter_complex", "[0:v][1:v][2:v]concat=n=3:v=1[v]", "-map", "[v]", "-c:v", "libx264", "-preset", "ultrafast",
                    os.path.join(d, "S01_v1_t.mp4")], check=True)
    ed = os.path.join(TMP, "medit")
    t = time.time()
    m, ran = measure.measure_clips(ed, [os.path.join(d, "S01_v1_t.mp4")])
    c = m["clips"]["S01_v1_t.mp4"]
    check("R4: a still stretch reads as dead (2 to 4 s)", any(a <= 2.3 and b >= 3.6 for a, b in c["dead"]), c["dead"])
    check("R4: the hard cuts inside the clip read as possible jumps (at 2 s and 4 s)", any(abs(j - 2) < 0.3 for j in c["jumps"]) and any(abs(j - 4) < 0.3 for j in c["jumps"]), c["jumps"])
    m2, ran2 = measure.measure_clips(ed, [os.path.join(d, "S01_v1_t.mp4")])
    check("R4: measures are cached in edit/material.json and reused, not rerun", ran == 1 and ran2 == 0 and os.path.exists(os.path.join(ed, "material.json")), (ran, ran2))
    os.utime(os.path.join(d, "S01_v1_t.mp4"), None)
    time.sleep(1.1)
    os.utime(os.path.join(d, "S01_v1_t.mp4"), None)
    m3, ran3 = measure.measure_clips(ed, [os.path.join(d, "S01_v1_t.mp4")])
    check("R4: a clip that changed is measured again", ran3 == 1, ran3)


def test_repair(pd):
    import edit_repair as R
    fl = R.recorded(pd, os.path.join(pd, "edit"), {"S05_v1_seedance_dreamina.mp4": 11.0, "S02_v1_seedance_dreamina.mp4": 8.0})
    s02 = [f for f in fl if f["shot"] == "S02"]
    s05 = [f for f in fl if f["clip"] == "S05_v1_seedance_dreamina.mp4"]
    check("R6: the repair pass names her drop from the sky in S02 (odd physics, 0.9 to 2.4 s left out)",
          s02 and s02[0]["flaw"] == "physics_oddity" and s02[0]["window"] == [0.9, 2.4] and "sky" in s02[0]["words"], s02)
    check("R6: the repair pass names the cliff figures sliding out of frame in S05_v1 (drift, cut at 4.4 s)",
          s05 and s05[0]["flaw"] == "drift" and s05[0]["window"][0] == 4.4 and "slide out" in s05[0]["words"], s05)
    check("R6: the windows left are the clean parts: S02 0 to 0.9 and 2.4 to the end", R.clean_windows(8.0, s02) == [[0.0, 0.9], [2.4, 8.0]], R.clean_windows(8.0, s02))
    check("R6: a flaw reads in plain words, Chinese and English, no id", R.plain("physics_oddity: x") == "物理异常 odd physics: x")


def test_inbox(pd):
    import autoedit
    ids = ["S01", "S02", "S03", "S10"]
    cases = {"jiuweihu4_S02.mp4": "S02", "S02 take 2.mov": "S02", "s02.mp4": "S02", "S2.mp4": "S02", "dreamina-S10-final.mp4": "S10",
             "final.mp4": None, "S01_S02.mp4": None, "S99.mp4": None, "S020.mp4": None}
    got = {k: autoedit.match_shot(k, ids) for k in cases}
    check("R16: inbox names match a shot by its id as a word, or not at all when unclear", got == cases, {k: (got[k], v) for k, v in cases.items() if got[k] != v})
    ib = os.path.join(pd, "media", "inbox")
    os.makedirs(ib, exist_ok=True)
    shutil.copy2(os.path.join(TMP, "mclips", "S01_v1_t.mp4"), os.path.join(ib, "jiuweihu4_S02.mp4"))
    shutil.copy2(os.path.join(TMP, "mclips", "S01_v1_t.mp4"), os.path.join(ib, "take.mp4"))
    before = open(os.path.join(pd, "takes.csv"), encoding="utf-8").read()
    r = autoedit.inbox_file("jiuweihu4", {})
    files = sorted(os.listdir(os.path.join(pd, "media", "clips")))
    new = [f for f in files if "inbox" in f]
    check("R16: a Dreamina download named jiuweihu4_S02.mp4 becomes S02's take without renaming", new == ["S02_v2_inbox.mp4"], (new, r))
    tk = open(os.path.join(pd, "takes.csv"), encoding="utf-8").read()[len(before):]
    check("R16: the take is logged in takes.csv (video, from the inbox, cost 0)", "S02,video,inbox" in tk and "S02_v2_inbox.mp4" in tk, tk)
    check("R16: a name with no shot stays in the inbox, listed for one question", r["left"] == ["take.mp4"], r)
    r2 = autoedit.inbox_file("jiuweihu4", {"file": "take.mp4", "shot": "S03"})
    check("R16: answered once (S03), it is filed", "S03" in r2["msg"] and not r2["left"], r2)


def plain_ok(obj):
    bad = []

    def walk(x, path):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in ("file", "sheets", "window", "by"):
                    continue
                walk(v, path + [k])
        elif isinstance(x, list):
            for v in x:
                walk(v, path)
        elif isinstance(x, str):
            if re.search(r"\b[a-z]+_[a-z_]+\b", x) or "/" in x and ".mp4" in x or "{" in x or "\u2014" in x:
                bad.append((".".join(path), x[:80]))
    walk(obj, [])
    return bad


def test_plan(pd):
    import autoedit, edit_engine, edit_plan, ui
    r = autoedit.set_direction("jiuweihu4", {"direction": "the Douyin feel", "deck_style": "xianxia"})
    check("R5: the direction and style are saved once (edit/direction.yaml)", r["ok"] and os.path.exists(os.path.join(pd, "edit", "direction.yaml")), r)
    st = ui.state("jiuweihu4")
    t = time.time()
    r = autoedit.make_plan("jiuweihu4", ui._kept_clips(st))
    dt = time.time() - t
    check(f"the plan is drafted ({dt:.0f} s: measures, repair pass, plan, sheets)", r["ok"], r.get("msg"))
    if not r["ok"]:
        return
    P = r["plan"]
    flat = [s for sec in P["sections"] for s in sec["shots"]]
    check(f"R7: with the song (136 bpm, {P['song']['beats']} beats), not the placeholder", not P["placeholder"] and abs(P["song"]["tempo"] - 136) < 0.5, P["song"])
    check(f"R7: opens with no hook, on the story's first shot ({flat[0]['shot']})", not P["hook"] and flat[0]["shot"] == "S01" and "no hook" in P["opening"], P["opening"])
    pk = P["peak"]
    check(f"R7: the ride (S07) is on 15 to 21 s (plan: {pk['start']:.2f} to {pk['end']:.2f} s)",
          pk["shot"] == "S07" and 14.9 <= pk["start"] <= 15.6 and 20.4 <= pk["end"] <= 21.6, pk)
    beats = json.load(open(os.path.join(pd, "edit", "song.json")))["beats"]
    off = [min(abs(s["land"] - b) for b in beats) for s in flat[1:]]
    check(f"rule 2: every shot after the first lands on a beat (worst {max(off) * 1000:.0f} ms)", max(off) <= 1 / 30, off)
    check("rule 2: shot lengths are whole beats from 2 to 12", all(2 <= s["beats"] <= 12 for s in flat), [s["beats"] for s in flat])
    reps = {(x["shot"], x["flaw"]) for x in P["repairs"]}
    check("R6 on the plan card: both v11 repairs are named (S02 odd physics, S05 drift)", ("S02", "physics_oddity") in reps and ("S05", "drift") in reps, reps)
    s02 = next(s for s in flat if s["shot"] == "S02")
    s05 = next(s for s in flat if s["clip"].startswith("S05_v1"))
    check("rule 7: the plan never plays S02's 0.9 to 2.4 s", all(b <= 0.9 + 1e-6 or a >= 2.4 - 1e-6 for a, b, _ in s02["pieces"]), s02["pieces"])
    check("rule 7: the plan never plays S05_v1 after 4.4 s", all(b <= 4.4 + 1e-6 for a, b, _ in s05["pieces"]), s05["pieces"])
    check("rule 8: every piece at normal speed", all(abs(sp - 1) < 1e-9 for s in flat for _, _, sp in s["pieces"]))
    sig = [m for s in flat for m in s["moves"] if m["by"] == "signature"]
    check(f"rule 6: one signature move ({P['signature']['zh'] if P.get('signature') else 'none'})", len(sig) == 1, sig)
    check("rule 6: at most one more effect per section beside the signature",
          all(sum(1 for s in sec["shots"] for m in s["moves"] if m["by"] != "signature") <= 1 for sec in P["sections"]),
          [[m["card"] for s in sec["shots"] for m in s["moves"]] for sec in P["sections"]])
    check("one exploration move, named as trying something new", P.get("exploration") and any(s["transition_in"] and s["transition_in"]["by"] == "exploration" for s in flat), P.get("exploration"))
    dirm = [m for s in flat for m in ([s["transition_in"]] if s["transition_in"] else []) + s["moves"] if m["by"] == "direction"]
    check("R5: moves the style is unsure about come in labelled 'your direction'", dirm and all(m["label"] == "unsure" for m in dirm), dirm)
    check("rule 9: the direction does not let in a move the style avoids (colour split, mirror split)",
          not any(m["card"] in ("colour_split", "mirror_split") for s in flat for m in s["moves"] + ([s["transition_in"]] if s["transition_in"] else [])))
    check("rule 5: white flash only to enter a section", all(s["transition_in"]["card"] != "white_flash" or s is sec["shots"][0]
                                                             for sec in P["sections"] for s in sec["shots"] if s["transition_in"]))
    check("gaps name the shots with no clip (S04, S08, S11)", all(any(g.startswith(x) for g in P["gaps"]) for x in ("S04", "S08", "S11")), P["gaps"])
    try:
        e = edit_engine.resolve(P["draft_edit"])
        L = sum(sum((b - a) / sp for a, b, sp in s["pieces"]) + float((s.get("freeze") or {}).get("dur", 0)) for s in e["segments"]) - \
            sum(float(s.get("xfade_in") or 0) for s in e["segments"][1:])
        check(f"the draft edit resolves on the song's beats and runs the song's length ({L:.2f} s of {P['length']} s)", abs(L - P["length"]) < 0.05, L)
    except edit_engine.RenderError as x:
        check("the draft edit resolves on the song's beats", False, x)
    trs = [s["transition_in"]["card"] for s in flat if s["transition_in"]]
    check("the ink bleed (preferred in 仙侠) joins a change of place, at most twice", 1 <= trs.count("ink_bleed") <= 2 and
          all(s["xfade_type"] == "ink" for s in P["draft_edit"]["segments"] if "ink_bleed" in s.get("moves", [])), trs)
    pkm = [m["card"] for s in flat if s["peak"] for m in s["moves"]]
    check("the peak comes in with the zoom-blur burst (with a punch), your direction", pkm == ["zoom_blur_burst"] and
          any(s.get("burst") and s.get("punch") for s in P["draft_edit"]["segments"]), pkm)
    # The look follows the deck: 仙侠 gets the one teal and gold look only while the deck prefers it. Grace, Dec 10 2026 (L090): no
    # look by default, so a deck that no longer prefers it gives the draft no look at all (grade changes are not part of the frame review work).
    prefers = edit_plan.lean(autoedit.deck(), "xianxia", "one_look_grade") == "prefer"
    check("one look for the film only where the deck prefers it (teal shadows, gold highlights), none otherwise", ((P.get("look") or {}).get("name") == "teal_gold"
          and P["draft_edit"]["grade"].get("look") == "teal_gold") if prefers else (not P.get("look") and not P["draft_edit"]["grade"].get("look")), (prefers, P.get("look")))
    sheets = P.get("sheets") or []
    check(f"R6: frame sheets at the joins inside a place ({sum(1 for s in sheets if s['kind'] == 'join')}) and at the ends of long pieces",
          any(s["kind"] == "join" and s["between"] == ["S05", "S05"] for s in sheets) and all(os.path.exists(os.path.join(pd, "edit", s["file"])) for s in sheets), sheets)
    md = open(os.path.join(pd, "edit", "plan.md"), encoding="utf-8").read()
    check("plan.md is written in the edit-plan format, last line 'Approved by Grace: not yet'", md.rstrip().endswith("Approved by Grace: not yet") and "## 5. Repairs" in md)
    v = autoedit.card_view("jiuweihu4")
    bad = plain_ok(v["plan"])
    check("R17: the plan card has no ids, paths or JSON", not bad, bad[:5])
    check("R5: the plan card quotes the direction word for word", v["plan"]["direction"] == "the Douyin feel")
    # buttons
    r = autoedit.approve("jiuweihu4", {"action": "change", "text": "give the ride more time"})
    v = autoedit.card_view("jiuweihu4")
    check("Change keeps her words on the plan, which stays a draft", r["ok"] and v["plan"]["status"] == "change_asked" and v["plan"]["changes"][-1]["text"] == "give the ride more time", v["plan"]["status"])
    r = autoedit.approve("jiuweihu4", {"action": "notyet"})
    check("Not yet leaves it a draft", autoedit.card_view("jiuweihu4")["plan"]["status"] == "not_yet")
    r = autoedit.approve("jiuweihu4", {"action": "approve"})
    md = open(os.path.join(pd, "edit", "plan.md"), encoding="utf-8").read()
    check("Approve records it, and plan.md ends 'Approved by Grace: <date>'", r["ok"] and re.search(r"Approved by Grace: 20\d\d-\d\d-\d\d \d\d:\d\d\s*$", md), md[-80:])
    # direction rules
    P2 = edit_plan.draft("x", "t", "s", *_args(pd, "quiet and slow"))
    check("R5: 'quiet and slow' lets in no punch zoom and no burst", not any(m["card"] in ("punch_zoom", "zoom_blur_burst") for sec in P2["sections"] for s in sec["shots"] for m in s["moves"]))
    P3 = edit_plan.draft("x", "t", "s", *_args(pd, "the Douyin feel with a hook"))
    check("rule 4: a direction that asks for a hook is answered on the card", any("hook" in n for n in P3["notes"]))
    P4 = edit_plan.draft("x", "t", "s", *_args(pd, "", song=False))
    check("rule 1 (changed Nov 30, auto-edit fixes): no song means no invented grid; the plan runs on the shots' own planned times",
          not P4["placeholder"] and P4["mode"] == "seconds" and not any("placeholder" in g for g in P4["gaps"]), (P4["mode"], P4["gaps"][:1]))


def _args(pd, direction, song=True):
    import autoedit, edit_repair, measure
    items, order = autoedit.material("jiuweihu4", [])
    mat = measure.load(os.path.join(pd, "edit"))
    for i in items:
        i["duration"] = mat["clips"][i["clip"]]["duration"]
    fl = edit_repair.load(os.path.join(pd, "edit"))
    s = json.load(open(os.path.join(pd, "edit", "song.json"))) if song else None
    return order, items, mat, fl, s, direction, autoedit.deck(), "xianxia", autoedit.edit_log(), 85


def test_endpoints():
    """The Cut tab's calls on a second Studio started from the throwaway tree."""
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    home = os.path.join(TMP, "home"); os.makedirs(home, exist_ok=True)
    env = {"HOME": home, "PATH": os.path.dirname(sys.executable) + os.pathsep + "/usr/bin:/bin", "TMPDIR": TMP, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": os.environ.get("PYTHONPATH", "")}
    pr = subprocess.Popen([sys.executable, "bin/lgc.py", "ui", "jiuweihu4", "--port", str(port), "--no-open"], cwd=PIPE, env=env,
                          stdout=open(os.path.join(TMP, "studio.log"), "w"), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    base = f"http://127.0.0.1:{port}"

    def get(p):
        return json.loads(urllib.request.urlopen(base + p, timeout=30).read())

    def post(p, body):
        rq = urllib.request.Request(base + p, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "Origin": base})
        return json.loads(urllib.request.urlopen(rq, timeout=30).read())
    try:
        for _ in range(80):
            try:
                get("/api/fp"); break
            except Exception:
                time.sleep(0.25)
        v = get("/api/edit/state")
        check("GET /api/edit/state: the approved plan, the song and the direction", v["plan"]["status"] == "approved" and v["song"]["tempo"] == 136.0 and v["direction"] == "the Douyin feel", {k: v.get(k) for k in ("direction", "deck_style")})
        r = post("/api/edit/direction", {"direction": "the Douyin feel", "deck_style": "xianxia"})
        check("POST /api/edit/direction", r["ok"], r)
        r = post("/api/edit/plan", {})
        check("POST /api/edit/plan starts the draft as a background task", r["ok"], r)
        for _ in range(120):
            v = get("/api/edit/state")
            if v["task"] and v["task"]["state"] != "running":
                break
            time.sleep(1)
        check("the task finishes and the new plan is a draft again", v["task"]["state"] == "done" and v["plan"]["status"] == "draft", v["task"])
        r = post("/api/edit/approve", {"action": "approve"})
        check("POST /api/edit/approve", r["ok"] and get("/api/edit/state")["plan"]["status"] == "approved", r)
        st = get("/api/state")
        check("the Cut list shows the approved plan as the fixed edit", st["cut"].get("fixed", {}).get("segments") == 8, st["cut"].get("fixed"))
        check("Edited cut: no historical render exists until one is filed", not any(e["key"].startswith("v") for e in st["edited"]), st["edited"])
        rd = os.path.join(PIPE, "projects", "jiuweihu4", "media", "renders")
        os.makedirs(rd, exist_ok=True)
        for n in ("montage-v12.mp4", "montage-v12-preview.mp4", "montage-v11-preview.mp4", "montage-v13-lab.mp4"):
            shutil.copy2(os.path.join(TMP, "mclips", "S01_v1_t.mp4"), os.path.join(rd, n))
        ed = [e for e in get("/api/state")["edited"] if e["key"].startswith("v")]
        check("Edited cut: versions newest first, the full render before the preview", [e["key"] for e in ed] == ["v13-lab", "v12", "v11"]
              and ed[1]["file"].endswith("montage-v12.mp4"), [(e["key"], os.path.basename(e["file"])) for e in ed])
        check("Edited cut: the historical v12 is labelled without marking it current after a new plan", not ed[1]["current"] and ed[1]["label"].startswith("Edited cut v12 · ")
              and "beat-locked to the song, 136 bpm" in ed[1]["label"], ed[1]["label"])
        check("Edited cut: v12's strip has its 8 segments, the repairs and effects in words",
              len(ed[1]["timeline"]["segments"]) == 8 and any("step print" in x["name"] for s in ed[1]["timeline"]["segments"] for x in s["effects"]),
              (ed[1]["timeline"] or {}).get("length"))
        pg = urllib.request.urlopen(base + "/", timeout=30).read().decode()
        check("the page has the edited-cut player and keeps the clip row below it as 'Clips in order'", 'id="edv"' in pg and "Clips in order" in pg and "Build the cut" in pg)
        check("the page has the plan card (Approve, Change, Not yet) and no em dash", "renderAE" in pg and "Not yet" in pg and "\u2014" not in pg)
    finally:
        pr.terminate()
        pr.wait(timeout=10)


def main():
    pd, have_clips = setup()
    import edit_model
    print(edit_model.migrate(pd, None, [], {}, "9:16", "both", os.path.join(pd, "media", "clips"))[-1])
    test_song()
    test_measures()
    test_repair(pd)
    if have_clips:
        test_plan(pd)
        test_endpoints()
    else:
        skip("plan and endpoint checks", "jiuweihu4's clips are not on this machine")
    test_inbox(pd)
    print(f"\n{sum(RESULTS)} passed, {len(RESULTS) - sum(RESULTS)} failed")
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(0 if all(RESULTS) else 1)


if __name__ == "__main__":
    main()
