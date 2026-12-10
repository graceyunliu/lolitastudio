#!/usr/bin/env python3
"""Drawer steps tests (2026-11-28): one "Next:" line per shot in the Shots drawer, only the buttons that fit that step,
the right approve button per still (start or end), the stills check as Claude's step before Grace approves, and chained
shots (start_frame "chain: ...") kept out of every stills request.

    python3 tests/test_drawer_steps.py            (from the pipeline folder)

Runs on a throwaway copy under the system temp folder: the pipeline code, and copies of jiuweihu4 and changfengyao
(files over 2 MB linked, never written). Any stills-check file in the copies is moved aside first, so the tests start
from "no check yet" whatever the real projects hold. No paid call, no Claude call, no network; nothing in the real
pipeline/projects is changed.

Parts:
1. server: lgc.chain_from, end_needed, check_covers; NEXT (Claude's stills check before Grace's approvals, FIX, chained
   shots never in "make stills"); the ChatGPT job and the frames window refuse a chained start; Studio's shot fields.
2. node: drawerStep, endNeeded, chainOf, stillKind and jobPlan on Studio's data and on made-up shots for every step.
3. static: the old jargon and the text-only clip button are gone.
4. browser (headless Chromium through Playwright, when installed; else SKIP): jiuweihu4 S01 and changfengyao S10 drawers.
"""
import json, os, re, shutil, socket, subprocess, sys, tempfile, time, urllib.request

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix="drawersteps-")
PIPE = os.path.join(TMP, "pipeline")
REAL = ("jiuweihu4", "changfengyao")
RESULTS = []
PNG = __import__("base64").b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFBQIAX8jx0gAAAABJRU5ErkJggg==")


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{str(detail)[:600]}]"))


def skip(name, why):
    print(f"SKIP {name}  ({why})")


def copy_project(pid):
    # frozen copy (2026-11-29): Grace's live projects move on while she works (a render made jiuweihu4 "release"), so
    # these tests read tests/fixtures/projects-2026-11-29/ (made by tests/fixtures/make_frozen.py); LGC_TESTS_LIVE=1 reads the live ones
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



def _set_end(f, sid, text):
    import re as _re
    y = open(f, encoding="utf-8").read()
    if f"- id: {sid}" not in y:
        return
    i = y.index(f"- id: {sid}")
    j = y.find("\n- id:", i + 5)
    blk = y[i:j if j > 0 else len(y)]
    new = _re.sub(r"^  end_frame:.*$", "  end_frame: " + json.dumps(text), blk, flags=_re.M)
    new = _re.sub(r"^  end_frame_was:.*\n", "", new, flags=_re.M)
    open(f, "w", encoding="utf-8").write(y[:i] + new + (y[j:] if j > 0 else ""))


def pin_live(pid):
    """Test data (2026-11-28 02:30): Grace's real projects change while these tests run. In the copy only: clips that are
    generating now are taken out of jobs.jsonl (NEXT skips a shot with a running job), and two shots keep the plan these
    tests were written for (the real ones became start only at 02:20): jiuweihu4 S11's end still is made from S09's, and
    changfengyao S04 has a described end frame."""
    d = os.path.join(PIPE, "projects", pid)
    jf = os.path.join(d, "jobs.jsonl")
    if os.path.exists(jf):
        L = [l for l in open(jf, encoding="utf-8") if '"state": "submitted"' not in l]
        open(jf, "w", encoding="utf-8").writelines(L)
    f = os.path.join(d, "shots.yaml")
    if pid == "jiuweihu4":
        _set_end(f, "S11", "S11_end.png: made from the S09 end still: high and wide, the pair tiny under the same tree")
    if pid == "changfengyao":
        _set_end(f, "S04", "the same two a step closer as the blades lock (L062 PUSH)")


def pin_fresh(pid):
    """Test data (2026-11-28): the copy as it was before any still was approved, because Grace approves real stills while
    these tests may run. Only the copy changes: approvals and keeper marks are taken out of its review.yaml and takes.csv."""
    import csv, yaml
    d = os.path.join(PIPE, "projects", pid)
    rf = os.path.join(d, "review.yaml")
    if os.path.exists(rf):
        rv = yaml.safe_load(open(rf, encoding="utf-8")) or {}
        for ver, rows in rv.items():
            for sid, e in (rows or {}).items():
                if isinstance(e, dict):
                    for k in ("keeper_still", "end_frame_file", "keeper_clip"):
                        e.pop(k, None)
                    if e.get("status") != "cut":
                        e["status"] = "stills_ready"
        yaml.safe_dump(rv, open(rf, "w", encoding="utf-8"), allow_unicode=True, sort_keys=False)
    tf = os.path.join(d, "takes.csv")
    if os.path.exists(tf):
        R = list(csv.reader(open(tf, encoding="utf-8")))
        if R:
            h = R[0]
            ki, ti = h.index("keeper"), h.index("type")
            out = [h] + [r for r in R[1:] if len(r) > ti and r[ti] != "video"]
            for r in out[1:]:
                if len(r) > ki and r[ti] == "still":
                    r[ki] = "candidate"
            with open(tf, "w", encoding="utf-8", newline="") as fh:
                csv.writer(fh).writerows(out)


def setup():
    os.makedirs(os.path.join(PIPE, "projects"))
    for d in ("bin", "rules", "templates", "team", "universes"):
        if os.path.isdir(os.path.join(SRC, d)):
            shutil.copytree(os.path.join(SRC, d), os.path.join(PIPE, d), ignore=shutil.ignore_patterns("__pycache__", "*.bak*"))
    for f in ("studio.yaml", "ideas.yaml"):
        if os.path.exists(os.path.join(SRC, f)):
            shutil.copy2(os.path.join(SRC, f), os.path.join(PIPE, f))
    for pid in REAL:
        copy_project(pid)
        pin_fresh(pid)
        pin_live(pid)
        sd = os.path.join(PIPE, "projects", pid, "structure")
        aside = os.path.join(TMP, "aside", pid)
        os.makedirs(aside, exist_ok=True)
        for f in os.listdir(sd) if os.path.isdir(sd) else []:
            if f.startswith("stills-check"):
                shutil.move(os.path.join(sd, f), os.path.join(aside, f))
    sys.path.insert(0, os.path.join(PIPE, "bin"))


def stills_dir(pid):
    return os.path.join(PIPE, "projects", pid, "media", "stills")


def write_check(pid, rows, day="2026-11-28", when=None):
    """A stills-check file in the format ui.stills_check parses; mtime `when` (default now)."""
    f = os.path.join(PIPE, "projects", pid, "structure", f"stills-check-{day}.md")
    L = ["# Stills check (test)", "", "| Shot | Still | Notes | Verdict |", "|---|---|---|---|"]
    L += [f"| {sid} | {still} | test row | **{v}** |" for sid, still, v in rows]
    open(f, "w", encoding="utf-8").write("\n".join(L) + "\n")
    # Dec 9 (AGE-440): a verdict counts only for the exact image the check saw, named with its digest in the
    # .stills.json beside the report. The test check looked at every still the shot had at that moment.
    import hashlib
    man, sd = {}, stills_dir(pid)
    for sid, _, v in rows:
        for fn in sorted(os.listdir(sd)) if os.path.isdir(sd) else []:
            if fn.startswith(sid + "_") and fn.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                data = open(os.path.join(sd, fn), "rb").read()
                man[fn] = {"sha1": hashlib.sha1(data).hexdigest(), "size": len(data), "shot": sid, "verdict": v}
    open(f[:-3] + ".stills.json", "w", encoding="utf-8").write(json.dumps(man, indent=1, sort_keys=True) + "\n")
    if when:
        os.utime(f, (when, when))
    return f


def node(src, data):
    jf = os.path.join(TMP, "state.json")
    json.dump(data, open(jf, "w"), default=str)
    r = subprocess.run(["node", "-e", src, jf], capture_output=True, text=True, timeout=60)
    if r.returncode:
        raise RuntimeError(r.stderr[:800])
    return json.loads(r.stdout.strip().splitlines()[-1])


def pure_lib(html):
    m = re.search(r"// <slice1-pure>.*?// </slice1-pure>", html, re.S)
    return m.group(0) if m else ""


STEP_JS = """
const S=JSON.parse(require('fs').readFileSync(process.argv[1],'utf8'));
const out={};for(const s of S.shots){const x=drawerStep(s,S,s._beat||null);out[s.id]={...x,endNeeded:endNeeded(s),chain:chainOf(s,S)}}
out._job=jobPlan(S).starts.map(i=>i.key);
out._kinds=["S01_end_gpt1.png","S01_start_gpt1.png","S01_gpt1.png","/a/b/S04b_end_gpt2.png"].map(stillKind);
console.log(JSON.stringify(out));"""


# ---------------------------------------------------------------- 1. server
def server_parts(lgc, ui):
    # helpers
    sh = [{"id": "S08"}, {"id": "S09"}, {"id": "S10", "start_frame": "chain: the real last frame of the kept S09 take (L062 CHAIN)"},
          {"id": "S11", "start_frame": "Chain: from the shot before"}, {"id": "S12", "start_frame": "S12_start.png: wide"}]
    check("chain_from: names the shot in the text, never a lesson id", lgc.chain_from(sh[2], sh) == "S09", lgc.chain_from(sh[2], sh))
    check("chain_from: no shot named means the shot before", lgc.chain_from(sh[3], sh) == "S10", lgc.chain_from(sh[3], sh))
    check("chain_from: an ordinary start still is not chained", lgc.chain_from(sh[4], sh) is None and lgc.chain_from(sh[0], sh) is None)
    E = lambda t: lgc.end_needed({"id": "S01", "end_frame": t})
    check("end_needed: 'none: first frame only' and empty need no end still", not E("none: first frame only") and not E("") and not E(None))
    check("end_needed: a named end still or a described end frame needs one", E("S01_end.png: same two, from high above") and E("the same view a step closer (L062 PUSH)"))
    f = os.path.join(stills_dir("jiuweihu4"), "S01_start_gpt1.png")
    check("check_covers: no verdict covers nothing", not lgc.check_covers(None, [f]))
    # 2026-11-28: a check covers a still by the versions it names (or its manifest), never by file dates
    vv = lambda *tags: {"verdict": "KEEP", "versions": {"start": set(tags), "end": set(), "any": set()}}
    check("check_covers: a check that names the still covers it, whatever the file dates", lgc.check_covers(vv("gpt1"), [f]))
    os.utime(f, None)
    check("check_covers: touching the file does not uncover it", lgc.check_covers(vv("gpt1"), [f]))
    check("check_covers: a still newer than the versions the check names is not covered", not lgc.check_covers(vv("gpt0"), [f]))

    # NEXT with no stills check: Claude's check comes before Grace's approvals
    d, p, shots, edit, takes, media = lgc.load("jiuweihu4")
    NL = lgc.next_steps(p, shots, takes, edit, limit=12)
    kinds = [x["kind"] for x in NL]
    ck = next((x for x in NL if x["kind"] == "stills_check"), None)
    rv = next((x for x in NL if x["kind"] == "stills_review"), None)
    check("jiuweihu4 NEXT: a Claude step 'stills check for S01 ...' when no check covers the stills",
          ck and ck["who"] == "Claude" and ck["text"].startswith("Claude: stills check for S01") and "S01" in ck["shots"], NL)
    # Dec 9 (AGE-440): approval needs a current check of that image, so with no check there is no approve step yet
    check("jiuweihu4 NEXT: no approve step before any still is checked", rv is None, NL)
    check("jiuweihu4 NEXT: no ChatGPT 'make stills' for shots that have stills", not any(x["kind"] == "stills_make" and "S01" in x["shots"] for x in NL), NL)
    check("jiuweihu4 NEXT: the hidden shot (S10) is in no step", not any("S10" in x["shots"] for x in NL), NL)   # S02 is back (Nov 28 01:40)

    # a check covering S01 (KEEP) and S03 (FIX); S04 left out
    t0 = time.time()
    for fn in os.listdir(stills_dir("jiuweihu4")):
        os.utime(os.path.join(stills_dir("jiuweihu4"), fn), (t0 - 600, t0 - 600))
    write_check("jiuweihu4", [("S01", "gpt1", "KEEP"), ("S03", "gpt1", "FIX")], when=t0 - 60)
    d, p, shots, edit, takes, media = lgc.load("jiuweihu4")
    NL = lgc.next_steps(p, shots, takes, edit, limit=12)
    ck = next((x for x in NL if x["kind"] == "stills_check"), {"shots": []})
    rv = next((x for x in NL if x["kind"] == "stills_review"), {"text": ""})
    fx = next((x for x in NL if x["kind"] == "stills_fix"), {"shots": [], "text": ""})
    check("after a check: S01 (KEEP) and S03 (FIX) leave Claude's step, S04 stays in it",
          "S01" not in ck["shots"] and "S03" not in ck["shots"] and "S04" in ck["shots"], ck)
    check("after a check: Grace approves S01 now; unchecked shots are not offered for approval (AGE-440)",
          rv["text"] == "You: approve stills for S01" and rv["shots"] == ["S01"], rv)
    check("after a check: S03 FIX is a ChatGPT fix step", fx.get("who") == "ChatGPT" and fx["shots"] == ["S03"] and "FIX" in fx["text"], fx)
    S = ui.state("jiuweihu4")
    by = {s["id"]: s for s in S["shots"]}
    check("Studio sends check_needed: S01 False (covered), S04 True", by["S01"]["check_needed"] is False and by["S04"]["check_needed"] is True,
          (by["S01"]["check_needed"], by["S04"]["check_needed"]))
    check("Studio sends end_needed: S01 yes, S03 no ('none: first frame only')", by["S01"]["end_needed"] and not by["S03"]["end_needed"])
    # a newer still (start or end) makes the shot need the check again
    nf = os.path.join(stills_dir("jiuweihu4"), "S01_end_gpt2.png")
    open(nf, "wb").write(PNG)
    d, p, shots, edit, takes, media = lgc.load("jiuweihu4")
    ck = next((x for x in lgc.next_steps(p, shots, takes, edit, limit=12) if x["kind"] == "stills_check"), {"shots": []})
    check("a new end still after the check brings S01 back to Claude's step", "S01" in ck["shots"], ck)
    states = {"jiuweihu4": S}

    # changfengyao: S10 is chained to S09
    d, p, shots, edit, takes, media = lgc.load("changfengyao")
    NL = lgc.next_steps(p, shots, takes, edit, limit=12)
    check("changfengyao NEXT: S10 (chained) is in no 'make stills' step", not any("S10" in x["shots"] and x["kind"] == "stills_make" for x in NL)
          and not any("S10 start" in x["text"] for x in NL), NL)
    check("changfengyao NEXT: S10 is in no stills step at all while S09 has no kept clip", not any("S10" in x["shots"] for x in NL), NL)
    S = ui.state("changfengyao")
    s10 = next(s for s in S["shots"] if s["id"] == "S10")
    check("Studio sends chain_from S09 for S10, no check needed", s10["chain_from"] == "S09" and s10["check_needed"] is False, s10.get("chain_from"))
    import stillsjob as SJ
    path, text, warns, notes, _ = SJ.build_job("changfengyao", ["S10_start"])
    check("ChatGPT job: S10_start is left out with the reason", path is None and any("S10_start" in w and "no start still" in w for w in warns), warns)
    e = ui.estimate("changfengyao", {"kind": "frames", "shot": "S10", "n": 2})
    check("frames window: S10 start is refused before any dry run", not e.get("items") and any("no start still" in x for x in e.get("errors") or []), e.get("errors"))
    try:
        ui.still_check("changfengyao", {"kind": "frames", "shot": "S10", "n": 1, "end": True})
        ok_end = True
    except SystemExit:
        ok_end = False
    check("frames window: an end still for a chained shot is still allowed", ok_end)
    try:
        ui.still_check("changfengyao", {"kind": "frames", "shot": "S10", "n": 1})
        refused = False
    except SystemExit as ex:
        refused = "S09" in str(ex)
    check("frames window: sending S10 start is refused too (spend path)", refused)
    states["changfengyao"] = S

    # S09's clip kept: S10's start is the last frame of that clip
    cd = p.get("_clips") or os.path.join(media, "clips")
    os.makedirs(cd, exist_ok=True)
    open(os.path.join(cd, "S09_testtake.mp4"), "wb").write(b"\0" * 64)
    open(os.path.join(cd, "S09_testtake_last.png"), "wb").write(PNG)
    # Dec 9: keeping a clip needs a finished independent review of that exact file that says keep (ui._take_keep_check)
    ready = {"S09_testtake.mp4": {"ready": True, "stale": False, "recommendation": "keep", "task": "test"}}
    with __import__("unittest.mock").mock.patch.object(ui, "_take_reviews", return_value=ready):
        r = ui.review("changfengyao", {"shot": "S09", "action": "clip", "file": os.path.join(cd, "S09_testtake.mp4")})
    check("test setup: S09's test clip kept", r.get("ok"), r)
    d, p, shots, edit, takes, media = lgc.load("changfengyao")
    NL = lgc.next_steps(p, shots, takes, edit, limit=12)
    cr = next((x for x in NL if x["kind"] == "stills_review" and "S10" in x["shots"]), None)
    check("changfengyao NEXT: with S09 kept, Grace approves S10's start from that clip's last frame",
          cr and "last frame" in cr["text"] and not any("S10" in x["shots"] and x["kind"] in ("stills_make", "stills_check") for x in NL), NL)
    S2 = ui.state("changfengyao")
    s10 = next(s for s in S2["shots"] if s["id"] == "S10")
    check("Studio sends chain_last: the last frame beside S09's kept clip", str(s10.get("chain_last") or "").endswith("S09_testtake_last.png"), s10.get("chain_last"))
    states["changfengyao_kept"] = S2
    return states


# ---------------------------------------------------------------- 2. node
def node_parts(html, states):
    lib = pure_lib(html)
    check("the drawer step helpers sit in the pure block", all(k in lib for k in ("function drawerStep", "function endNeeded", "function chainOf", "const stillKind")))
    S = states["jiuweihu4"]
    o = node(lib + STEP_JS, S)
    check("stillKind: _end is end, _start is start, neither is any", o["_kinds"] == ["end", "start", "any", "end"], o["_kinds"])
    check("jiuweihu4 S01 (covered, KEEP): 'Next: pick the start frame and the end frame.'", o["S01"]["key"] == "pick" and o["S01"]["text"] == "Next: pick the start frame and the end frame.", o["S01"])
    check("jiuweihu4 S03 (FIX): remake the still, ChatGPT is the main button", o["S03"]["key"] == "fix" and o["S03"]["gpt"] == "main" and "FIX" in o["S03"]["text"], o["S03"])
    check("jiuweihu4 S04 (no check): 'Next: the stills check (Claude ...). Approve after it.', no clip, ChatGPT quiet",
          o["S04"]["key"] == "check" and o["S04"]["text"].startswith("Next: the stills check (Claude compares each still") and o["S04"]["clip"] == "" and o["S04"]["gpt"] == "quiet", o["S04"])
    check("jiuweihu4 S08 (no end in the plan): pick says only the start frame", o["S08"]["key"] in ("check", "pick") and "end frame" not in o["S08"]["text"], o["S08"])
    check("every step is one line with no em dash", all("\n" not in v["text"] and "—" not in v["text"] for k, v in o.items() if not k.startswith("_")))
    o = node(lib + STEP_JS, states["changfengyao"])
    check("changfengyao S10: 'Waiting for S09's clip: this shot starts from its last frame.', no ChatGPT, no clip",
          o["S10"]["key"] == "chain" and o["S10"]["text"] == "Waiting for S09's clip: this shot starts from its last frame." and not o["S10"]["gpt"] and not o["S10"]["clip"], o["S10"])
    check("changfengyao ChatGPT job: S10_start is not offered", "S10_start" not in o["_job"] and "S09_start" in o["_job"], o["_job"])
    check("changfengyao S04: the described end frame counts as planned", o["S04"]["endNeeded"] and not o["S02"]["endNeeded"], (o["S04"], o["S02"]))
    o = node(lib + STEP_JS, states["changfengyao_kept"])
    check("changfengyao S10 with S09 kept: use that clip's last frame as the start", o["S10"]["key"] == "chainpick" and "last frame of S09" in o["S10"]["text"], o["S10"])
    # made-up shots for the other steps (no server fields: the page's fallbacks are used)
    A = "/x/S01_start_gpt1.png"
    mk = lambda **k: dict({"id": "S01", "stills": [], "clips": [], "jobs": [], "rejected": [], "end_frame": "none: first frame only"}, **k)
    F = {"shots": [
        mk(id="N1", end_frame="N1_end.png: high"),
        mk(id="N2", stills=["/x/N2_start_gpt1.png"], keeper_still="/x/N2_start_gpt1.png", end_frame="N2_end.png: high"),
        mk(id="N3", stills=["/x/N3_start_gpt1.png", "/x/N3_end_gpt1.png"], keeper_still="/x/N3_start_gpt1.png", end_frame="N3_end.png: high"),
        mk(id="N4", stills=[A], keeper_still=A),
        mk(id="N5", stills=[A], keeper_still=A, clips=["/c/N5_a.mp4"]),
        mk(id="N6", stills=[A], keeper_still=A, clips=["/c/N6_a.mp4"], keeper_clip="/c/N6_a.mp4"),
        mk(id="N7", stills=[A], keeper_still=A, jobs=[{"state": "submitted"}]),
        mk(id="N8", stills=["/x/N8_start_gpt1.png"], check={"verdict": "REDO", "stale": False}),
        mk(id="N9", stills=["/x/N9_start_gpt1.png"], check={"verdict": "FIX", "stale": True}),
        mk(id="N10", stills=["/x/N10_start_gpt1.png"], check={"verdict": "KEEP", "stale": False}),
        mk(id="N11", stills=[A], keeper_still=A, _beat="B2"),
    ]}
    o = node(lib + STEP_JS, F)
    want = {"N1": "make", "N2": "makeend", "N3": "pickend", "N4": "clip", "N5": "review", "N6": "done", "N7": "running",
            "N8": "fix", "N9": "check", "N10": "pick", "N11": "beat"}
    got = {k: o[k]["key"] for k in want}
    check("every state gets its step (make, end still, pick end, clip, review, done, running, REDO, stale check, KEEP, beat)", got == want, got)
    check("no stills: 'Next: make the start still in ChatGPT.' with ChatGPT as the main button", o["N1"]["text"] == "Next: make the start still in ChatGPT." and o["N1"]["gpt"] == "main", o["N1"])
    check("approved start (and end if needed), no clip: 'Next: make the clip.' with the clip as the main button", o["N4"]["text"] == "Next: make the clip." and o["N4"]["clip"] == "main", o["N4"])
    check("REDO: 'Next: remake this still (the stills check marked it REDO).'", o["N8"]["text"] == "Next: remake this still (the stills check marked it REDO).", o["N8"])
    T = {"t2v": True, "shots": [mk(id="T1"), mk(id="T2", clips=["/c/T2.mp4"])]}
    o = node(lib + STEP_JS, T)
    check("text-to-video project: 'Next: make the clip.' with no stills at all", o["T1"]["key"] == "clip" and o["T1"]["clip"] == "main" and o["T2"]["key"] == "review", o)


# ---------------------------------------------------------------- 3. static
def static_parts(html):
    check("the summary no longer says 'only Eigen (text only) can run it now'", "only Eigen (text only) can run it now" not in html)
    check("no 'Make clip from text only' button anywhere", "Make clip from text only" not in html)
    check("the quiet ChatGPT button reads 'New version in ChatGPT'", "New version in ChatGPT" in html)
    check("the drawer's first screen starts with the step line", re.search(r'<div class="dnow" id="dnow">\$\{stepLine\}', html))
    check("no em dash in the step texts", "—" not in pure_lib(html))


# ---------------------------------------------------------------- 4. browser

def no_browser(why):
    """Browser checks that cannot run fail loudly (2026-11-29), unless LGC_SKIP_BROWSER=1 says to skip them on purpose."""
    if os.environ.get("LGC_SKIP_BROWSER") == "1":
        skip("browser checks", why + "; skipped on purpose (LGC_SKIP_BROWSER=1)")
    else:
        check("browser checks ran (" + why + "). Install it (python3 -m pip install --user playwright, then python3 -m playwright install chromium), or set LGC_SKIP_BROWSER=1 to skip them on purpose", False)

def get_playwright():
    try:
        from playwright.sync_api import sync_playwright
        return sync_playwright
    except ImportError:
        pass
    if os.path.isdir("/tmp/pylib/playwright"):
        sys.path.insert(0, "/tmp/pylib")
        os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/tmp/pwb")
        if os.path.isdir("/tmp/libs/usr/lib/aarch64-linux-gnu"):
            os.environ["LD_LIBRARY_PATH"] = "/tmp/libs/usr/lib/aarch64-linux-gnu"
        try:
            from playwright.sync_api import sync_playwright
            return sync_playwright
        except ImportError:
            return None
    return None


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    n = s.getsockname()[1]
    s.close()
    return n


def start_studio(port):
    home = os.path.join(TMP, "home")
    os.makedirs(home, exist_ok=True)
    env = {"HOME": home, "PATH": os.path.dirname(sys.executable) + os.pathsep + "/usr/bin:/bin", "TMPDIR": TMP, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": os.environ.get("PYTHONPATH", "")}
    log = open(os.path.join(TMP, "studio.log"), "w")
    pr = subprocess.Popen([sys.executable, "bin/lgc.py", "ui", "jiuweihu4", "--port", str(port), "--no-open"], cwd=PIPE, env=env,
                          stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    for _ in range(80):
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/api/fp", timeout=2)
            return pr
        except Exception:
            time.sleep(0.25)
    return pr


DRAWER = """() => { const q = s => document.querySelector(s), vis = e => !!e && e.getBoundingClientRect().width > 0;
  const nm = i => i ? String(new URL(i.getAttribute('data-z') || '', location.href).searchParams.get('path') || '').split('/').pop() : '';
  const btns = [...document.querySelectorAll('#dinuse figure')].map(f => ({img: nm(f.querySelector('img')),
     b: [...f.querySelectorAll('button')].map(b => b.innerText.trim())}));
  return {step: (q('#dstep') || {}).innerText || '', key: (q('#dstep') || {dataset: {}}).dataset.step, clip: vis(q('#dclip')), clipText: (q('#dclip') || {}).innerText || '',
    gptMain: vis(q('.dacts #dgpt')), gptAny: !!q('#dgpt'), gptText: (q('#dgpt') || {}).innerText || '', dfr: !!q('#dfr'), sum: (q('#dsum') || {}).innerText || '', figs: btns,
    text: q('#drawer').innerText}; }"""


def browser_parts(port):
    sp = get_playwright()
    if not sp:
        no_browser("Playwright with Chromium is not installed here")
        return
    os.environ["TMPDIR"] = TMP          # Chromium's own temp files go with the test copy
    B = f"http://127.0.0.1:{port}"
    with sp() as p:
        try:
            br = p.chromium.launch()
        except Exception as e:
            no_browser(f"Chromium would not start: {str(e)[:120]}")
            return
        pg = br.new_page(viewport={"width": 1512, "height": 793})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        pg.on("dialog", lambda d: d.dismiss())

        def drawer(pid, sid):
            pg.goto(f"{B}/?project={pid}", wait_until="domcontentloaded")
            pg.wait_for_function("document.querySelector('#title').innerText.trim()!=='…'", timeout=30000)
            pg.wait_for_timeout(700)
            pg.click(f'.card[data-id="{sid}"]')
            pg.wait_for_function("document.querySelector('#dstep')!==null", timeout=15000)
            pg.wait_for_timeout(500)
            return pg.evaluate(DRAWER)

        g = drawer("jiuweihu4", "S01")       # S01 has a new end still after the test check: stills check is next
        check("browser jiuweihu4 S01: the step line is the stills check", g["key"] == "check" and g["step"].startswith("Next: the stills check"), g["step"])
        check("browser jiuweihu4 S01: no clip button and no red ChatGPT button", not g["clip"] and not g["gptMain"], g)
        lab = {f["img"]: f["b"] for f in g["figs"]}
        # B4 (2026-11-28): any still can be the start; an end still says Use as end first, then Use as start
        # Dec 9 (AGE-440): a still made after the check (S01_end_gpt2) says "Check needed" until it is checked
        ok = all((b[:2] == ["Check needed · end", "Check needed · start"]) if k == "S01_end_gpt2.png" else
                 (b[:2] == ["Use as end", "Use as start"]) if "_end" in k else ("Use as start" in b and "Use as end" not in b) for k, b in lab.items() if k)
        check("browser jiuweihu4 S01: end stills say 'Use as end' then 'Use as start', start stills 'Use as start', each with Reject",
              lab and ok and all("Reject" in b for b in lab.values()), lab)
        check("browser jiuweihu4 S01: the summary has no jargon", "only Eigen" not in g["sum"] and "to choose from" in g["sum"], g["sum"])
        g = drawer("jiuweihu4", "S03")
        check("browser jiuweihu4 S03 (FIX): red 'Make in ChatGPT (free)' is the action", g["key"] == "fix" and g["gptMain"] and "Make in ChatGPT" in g["gptText"], g)
        g = drawer("changfengyao", "S10")
        check("browser changfengyao S10: kept S09 clip, so the last frame is offered as the start", g["key"] == "chainpick" and any("Use as start" in f["b"] for f in g["figs"]), g)
        check("browser changfengyao S10: no ChatGPT button and no API start stills", not g["gptAny"] and not g["dfr"], g)
        g = drawer("changfengyao", "S02")
        check("browser changfengyao S02 (no end in the plan): no 'Use as end' anywhere", "Use as end" not in g["text"], g["figs"])
        # the board leaves the drawer clear (Grace, Nov 28 00:30): no card under the open drawer, at a laptop and a wide screen
        CLEAR = """sid => { const dr = document.querySelector('#drawer').getBoundingClientRect(), H = innerHeight;
          const hit = [...document.querySelectorAll('#grid .card')].map(c => [c.dataset.id, c.getBoundingClientRect()])
            .filter(([id, r]) => r.width > 0 && r.right > dr.left + 0.5 && r.left < dr.right && r.bottom > dr.top && r.top < dr.bottom).map(([id]) => id);
          const me = document.querySelector(`.card[data-id="${sid}"]`).getBoundingClientRect();
          return {hit, dw: dr.width, W: innerWidth, cols: getComputedStyle(document.querySelector('#grid')).gridTemplateColumns.split(' ').length,
                  inview: me.right <= dr.left && me.left >= 0 && me.top >= 0 && me.bottom <= H}; }"""
        for (w, h) in ((1512, 793), (2560, 1300)):
            pg.set_viewport_size({"width": w, "height": h})
            pg.goto(f"{B}/?project=jiuweihu4", wait_until="domcontentloaded")
            pg.wait_for_function("document.querySelector('#title').innerText.trim()!=='…'", timeout=30000)
            pg.wait_for_timeout(700)
            cols0 = pg.evaluate("getComputedStyle(document.querySelector('#grid')).gridTemplateColumns.split(' ').length")
            for sid in ("S01", "S11"):
                pg.click(f'.card[data-id="{sid}"]')
                pg.wait_for_function("document.querySelector('#dstep')!==null", timeout=15000)
                pg.wait_for_timeout(900)
                c = pg.evaluate(CLEAR, sid)
                check(f"browser {w}px, {sid} open: no card's rect meets the drawer's rect", not c["hit"], c)
                check(f"browser {w}px, {sid} open: its card is in view left of the drawer", c["inview"], c)
                check(f"browser {w}px: the drawer keeps its width min(720px, 50vw)", abs(c["dw"] - min(720, w * 0.5)) < 2, c)
            check(f"browser {w}px: the cards reflow into fewer columns while the drawer is open ({cols0} to {c['cols']})", c["cols"] < cols0, (cols0, c))
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(400)
            cols1 = pg.evaluate("getComputedStyle(document.querySelector('#grid')).gridTemplateColumns.split(' ').length")
            check(f"browser {w}px: closing the drawer gives the board its width back", cols1 == cols0, (cols0, cols1))
        check("browser: no page errors", not errs, errs)
        br.close()


def main():
    setup()
    import lgc, ui
    html = open(os.path.join(PIPE, "bin", "ui.html"), encoding="utf-8").read()
    states = server_parts(lgc, ui)
    if shutil.which("node"):
        node_parts(html, states)
    else:
        skip("node checks", "node is not installed")
    static_parts(html)
    port = free_port()
    pr = start_studio(port)
    try:
        browser_parts(port)
    finally:
        pr.terminate()
    print(f"\n{sum(RESULTS)} passed, {len(RESULTS) - sum(RESULTS)} failed")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    try:
        rc = main()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(rc)
