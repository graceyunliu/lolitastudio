#!/usr/bin/env python3
"""Chained-shot end still tests (2026-11-28): a shot whose start_frame begins "chain:" never asks for a START still, but
when its end_frame names an end still made from another shot's end still (jiuweihu4 S11: "S11_end.png: made from the S09
end still ..."), that end still is still asked for: NEXT's ChatGPT "make stills" step, the ChatGPT job's "end stills"
group and the frames window, each saying it is made from that shot's approved end still. Run stills check and the shot
drawer follow it.

    python3 tests/test_chain_end.py            (from the pipeline folder)

Runs on a throwaway copy under the system temp folder (lolitagc/pipeline with bin, rules, templates, team and a copy of
jiuweihu4 and changfengyao; files over 2 MB linked, never written). Any stills-check file in the copies is moved aside,
and the copy's inbox S11_end.png too, so the tests start from known data. No paid call, no Claude call, no network;
nothing in the real pipeline/projects is changed.
"""
import json, os, re, shutil, subprocess, sys, tempfile, time

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix="chainend-")
LGC = os.path.join(TMP, "lolitagc")
PIPE = os.path.join(LGC, "pipeline")
REAL = ("jiuweihu4", "changfengyao")
RESULTS = []
PNG = __import__("base64").b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFBQIAX8jx0gAAAABJRU5ErkJggg==")


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{str(detail)[:700]}]"))


def copy_project(pid):
    # frozen copy (2026-11-29): tests read tests/fixtures/projects-2026-11-29/ (tests/fixtures/make_frozen.py), not Grace's
    # live projects, which move on while she works; LGC_TESTS_LIVE=1 reads the live ones
    src = os.path.join(SRC, "projects", pid) if os.environ.get("LGC_TESTS_LIVE") == "1" else os.path.join(SRC, "tests", "fixtures", "projects-2026-11-29", pid)
    dst = os.path.join(PIPE, "projects", pid)
    for root, dirs, files in os.walk(src):
        dirs[:] = [x for x in dirs if x not in ("room", "__pycache__", "clips", "renders", "release")]
        out = os.path.join(dst, os.path.relpath(root, src))
        os.makedirs(out, exist_ok=True)
        for f in files:
            a, b = os.path.join(root, f), os.path.join(out, f)
            shutil.copy2(a, b)                 # always a real copy, never a link (2026-11-29)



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


def pin_s11_plan():
    """Test data (2026-11-28 02:20): the real jiuweihu4 S11 became start only (Grace: Dreamina gets the start frame and
    the masters, no end frame). These tests are about a chained shot whose end still is made from another shot's end
    still, so the copy's S11 keeps that plan. Only the copy changes."""
    import re as _re
    f = os.path.join(PIPE, "projects", "jiuweihu4", "shots.yaml")
    y = open(f, encoding="utf-8").read()
    i = y.index("- id: S11")
    j = y.find("\n- id:", i + 5)
    blk = y[i:j if j > 0 else len(y)]
    new = _re.sub(r"^  end_frame:.*$", "  end_frame: 'S11_end.png: made from the S09 end still: high and wide, the pair tiny under the same tree'", blk, flags=_re.M)
    new = _re.sub(r"^  end_frame_was:.*\n", "", new, flags=_re.M)
    open(f, "w", encoding="utf-8").write(y[:i] + new + (y[j:] if j > 0 else ""))


def setup():
    os.makedirs(os.path.join(PIPE, "projects"))
    for d in ("bin", "rules", "templates", "team", "universes"):
        if os.path.isdir(os.path.join(SRC, d)):
            shutil.copytree(os.path.join(SRC, d), os.path.join(PIPE, d), ignore=shutil.ignore_patterns("__pycache__", "*.bak*"))
    for pid in REAL:
        copy_project(pid)
        pin_fresh(pid)
        aside = os.path.join(TMP, "aside", pid)
        os.makedirs(aside, exist_ok=True)
        sd = os.path.join(PIPE, "projects", pid, "structure")
        for f in os.listdir(sd) if os.path.isdir(sd) else []:
            if f.startswith("stills-check") or f.startswith("stills-job"):
                shutil.move(os.path.join(sd, f), os.path.join(aside, f))
        ib = os.path.join(PIPE, "projects", pid, "media", "inbox")
        for f in os.listdir(ib) if os.path.isdir(ib) else []:
            shutil.move(os.path.join(ib, f), os.path.join(aside, f))
    pin_s11_plan()
    os.environ.pop("LGC_MAC_ROOT", None)
    os.environ.pop("OPENAI_API_KEY", None)
    sys.path.insert(0, os.path.join(PIPE, "bin"))


def stills(pid="jiuweihu4"):
    return os.path.join(PIPE, "projects", pid, "media", "stills")


def write_check(rows, when, pid="jiuweihu4", day="2026-11-28"):
    f = os.path.join(PIPE, "projects", pid, "structure", f"stills-check-{day}.md")
    L = ["# Stills check (test)", "", "| Shot | Still | Notes | Verdict |", "|---|---|---|---|"]
    L += [f"| {sid} | {still} | test row | **{v}** |" for sid, still, v in rows]
    open(f, "w", encoding="utf-8").write("\n".join(L) + "\n")
    # Dec 9 (AGE-440): a verdict counts only for the exact image the check saw, named with its digest in the
    # .stills.json beside the report. The test check looked at every still the shot had at that moment.
    import hashlib, json
    man, sd = {}, stills(pid)
    for sid, _, v in rows:
        for fn in sorted(os.listdir(sd)) if os.path.isdir(sd) else []:
            if fn.startswith(sid + "_") and fn.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                data = open(os.path.join(sd, fn), "rb").read()
                man[fn] = {"sha1": hashlib.sha1(data).hexdigest(), "size": len(data), "shot": sid, "verdict": v}
    open(f[:-3] + ".stills.json", "w", encoding="utf-8").write(json.dumps(man, indent=1, sort_keys=True) + "\n")
    os.utime(f, (when, when))


def touch(f, when):
    os.utime(f, (when, when))


def nxt(lgc, pid="jiuweihu4"):
    d, p, shots, edit, takes, media = lgc.load(pid)
    return lgc.next_steps(p, shots, takes, edit, limit=12)


NODE = """
const S=JSON.parse(require('fs').readFileSync(process.argv[1],'utf8'));
const J=jobPlan(S);const s=S.shots.find(x=>x.id==="S11");
console.log(JSON.stringify({ends:J.ends.filter(i=>i.shot==="S11"),starts:J.starts.map(i=>i.key),fixes:J.fixes.filter(i=>i.shot==="S11"),
  step:drawerStep(s,S,null)}));"""


def node(lib, data):
    jf = os.path.join(TMP, "state.json")
    json.dump(data, open(jf, "w"), default=str)
    r = subprocess.run(["node", "-e", lib + NODE, jf], capture_output=True, text=True, timeout=60)
    if r.returncode:
        raise RuntimeError(r.stderr[:800])
    return json.loads(r.stdout.strip().splitlines()[-1])


def main():
    setup()
    import lgc, ui, images, stillscheck
    import stillsjob as SJ
    html = open(os.path.join(PIPE, "bin", "ui.html"), encoding="utf-8").read()
    m = re.search(r"// <slice1-pure>.*?// </slice1-pure>", html, re.S)
    lib = m.group(0) if m else ""
    have_node = bool(shutil.which("node"))

    # ---- helpers
    sh = [{"id": "S09"}, {"id": "S10"},
          {"id": "S11", "start_frame": "chain: the real last frame of the kept S09 take", "end_frame": "S11_end.png: made from the S09 end still: higher"},
          {"id": "S12", "start_frame": "S12_start.png: wide", "end_frame": "S12_end.png: made from the S09 end still"},
          {"id": "S13", "start_frame": "chain: from the shot before", "end_frame": "S13_end.png: the two closer"},
          {"id": "S14", "start_frame": "chain: S12", "end_frame": "wider and higher, made from S12 approved end still once the S12 take is kept"},
          {"id": "S15", "start_frame": "chain: S12", "end_frame": "S15_end.png: from the S15 end still"}]
    check("end_from: S11 (chained, 'made from the S09 end still') -> S09", lgc.end_from(sh[2], sh) == "S09", lgc.end_from(sh[2], sh))
    check("end_from: a shot that is not chained -> None, whatever its end_frame says", lgc.end_from(sh[3], sh) is None)
    check("end_from: chained with no 'from <shot> end still' words -> None", lgc.end_from(sh[4], sh) is None)
    check("end_from: changfengyao's wording 'made from S12 approved end still' -> S12", lgc.end_from(sh[5], sh) == "S12", lgc.end_from(sh[5], sh))
    check("end_from: its own id never counts", lgc.end_from(sh[6], sh) is None)

    t0 = time.time()
    a, b = os.path.join(TMP, "S11_end_gpt1.png"), os.path.join(TMP, "S11_end_gpt2.png")
    for f in (a, b):
        open(f, "wb").write(PNG)
    touch(a, t0 - 600)
    touch(b, t0 - 60)
    s11 = sh[2]
    st = lambda files, v=None, rej=(): lgc.chain_end_state(s11, sh, files, v, rej)[0]
    check("chain_end_state: no end still yet -> make", st([]) == "make")
    check("chain_end_state: only a start still -> make", st([os.path.join(TMP, "S11_start_gpt1.png")]) == "make")
    check("chain_end_state: an end still no check covers -> check", st([a]) == "check")
    check("chain_end_state: a KEEP newer than the end still -> pick", st([a], {"verdict": "KEEP", "versions": {"start": set(), "end": {"gpt1"}, "any": set()}}) == "pick")
    check("chain_end_state: a REDO newer than the only end still -> make", st([a], {"verdict": "REDO", "versions": {"start": set(), "end": {"gpt1"}, "any": set()}}) == "make")
    check("chain_end_state: an end still newer than the REDO -> check", st([a, b], {"verdict": "REDO", "versions": {"start": set(), "end": {"gpt1"}, "any": set()}}) == "check")
    check("chain_end_state: a rejected end still does not count -> make", st([a], None, {"S11_end_gpt1.png"}) == "make")
    check("chain_end_state: an approved end still -> None", lgc.chain_end_state(dict(s11, end_frame_file="S11_end_gpt1.png"), sh, [a])[0] is None)
    check("chain_end_state: a chained shot without 'made from' -> None (waits for its start, as before)", lgc.chain_end_state(sh[4], sh, [])[0] is None)

    # ---- jiuweihu4 on the copy: the real S11 end still is older than a REDO verdict (as tonight)
    sd = stills()
    for fn in os.listdir(sd):
        touch(os.path.join(sd, fn), t0 - 900)
    write_check([("S01", "gpt1", "KEEP"), ("S09", "gpt1", "KEEP"), ("S11", "end gpt1, end gpt2", "REDO")], t0 - 300)   # the check saw both end stills (versions, not file dates, say what it covered)
    d, p, shots, edit, takes, media = lgc.load("jiuweihu4")
    s11r = next(s for s in shots if s["id"] == "S11")
    check("test data: jiuweihu4 S11 is chained to S09, its end still is made from S09's",
          lgc.chain_from(s11r, shots) == "S09" and lgc.end_from(s11r, shots) == "S09", (s11r.get("start_frame"), s11r.get("end_frame")))
    NL = nxt(lgc)
    mk = next((x for x in NL if x["kind"] == "stills_make"), {"shots": [], "text": ""})
    check("NEXT: 'ChatGPT: make stills: S11 end (made from S09's end still, once that is approved)'",
          "S11" in mk["shots"] and mk["who"] == "ChatGPT" and "S11 end (made from S09's end still, once that is approved)" in mk["text"], NL)
    check("NEXT: no step asks for an S11 start still, and the S11 REDO is no start fix", not any("S11 start" in x["text"] for x in NL)
          and not any(x["kind"] == "stills_fix" and "S11" in x["shots"] for x in NL), NL)
    S = ui.state("jiuweihu4")
    u11 = next(s for s in S["shots"] if s["id"] == "S11")
    check("Studio sends end_from S09, end_state make, no end_from_file yet", u11["end_from"] == "S09" and u11["end_state"] == "make"
          and u11["end_from_file"] is None, {k: u11.get(k) for k in ("end_from", "end_state", "end_from_file")})
    path, text, warns, notes, _ = SJ.build_job("jiuweihu4", ["S11_end"])
    check("ChatGPT job: S11_end waits for S09's end still, with the reason", path is None
          and any("S11_end" in w and "made from S09's end still, which is not approved yet" in w for w in warns), warns)
    e = ui.estimate("jiuweihu4", {"kind": "frames", "shot": "S11", "n": 1, "end": True})
    check("frames window: S11 end says S09's end still must be approved first", not e.get("items")
          and any("made from S09's end still, which is not approved yet" in x for x in e.get("errors") or []), e.get("errors"))
    if have_node:
        o = node(lib, S)
        check("job window: S11_end offered under end stills, not ticked, 'made from S09's end still: approve that first'",
              o["ends"] and o["ends"][0]["key"] == "S11_end" and not o["ends"][0]["on"] and o["ends"][0]["note"] == "made from S09's end still: approve that first", o)
        check("job window: no S11_start anywhere; the S11 REDO maps to S11_end", "S11_start" not in o["starts"]
              and all(i["key"] == "S11_end" for i in o["fixes"]) and o["fixes"], o)
        check("drawer: S11 waits for S09's clip and says how its end still is made",
              o["step"]["key"] == "chain" and o["step"]["text"] == "Waiting for S09's clip: this shot starts from its last frame. Its end still is made from S09's end still, once that is approved."
              and not o["step"]["gpt"], o["step"])

    # ---- S09's end still approved: S11's end still can be made now, from it
    r = ui.review("jiuweihu4", {"shot": "S09", "action": "end", "file": os.path.join(sd, "S09_end_gpt1.png")})
    check("test setup: S09_end_gpt1.png approved as S09's end", r.get("ok"), r)
    NL = nxt(lgc)
    mk = next((x for x in NL if x["kind"] == "stills_make"), {"shots": [], "text": ""})
    check("NEXT: 'S11 end (made from S09's approved end still)'", "S11 end (made from S09's approved end still)" in mk["text"], mk)
    path, text, warns, notes, _ = SJ.build_job("jiuweihu4", ["S11_end", "S11_start"])
    refs = re.findall(r"^\d+\. (/Users/graceliu/lolitagc/\S.*?) : ", text or "", re.M)
    check("ChatGPT job: S11_end written, S11_start left out with the reason", path and "media/inbox/S11_end.png" in (text or "")
          and any("S11_start" in w and "no start still" in w for w in warns), (path, warns))
    first = next((x for x in refs if not x.endswith("/media/inbox/S11_end.png")), "")
    check("ChatGPT job: the first reference for S11_end is S09's approved end still", first.endswith("/media/stills/S09_end_gpt1.png"), refs[:4])
    check("ChatGPT job: its role says S11's end is made from it", "the last image of the shot just before this one: this image is made from it" in (text or ""))
    check("ChatGPT job: every reference path exists through the Mac mapping", refs and all(os.path.exists(SJ.to_local(x)) for x in refs if "/media/inbox/" not in x), refs)
    check("ChatGPT job: a plain-text emotion line ('peace, ending') becomes 'Feeling: ...' (it crashed the card before)", "Feeling: peace, ending" in (text or ""))
    check("ChatGPT job: no em dash in the job", "\u2014" not in (text or ""))
    e = ui.estimate("jiuweihu4", {"kind": "frames", "shot": "S11", "n": 1, "end": True})
    check("frames window: S11 end is priced (dry run) once S09's end still is approved", e.get("items") and not e.get("errors"), e.get("errors"))
    d, p, shots, edit, takes, media = lgc.load("jiuweihu4")
    s11r = next(s for s in shots if s["id"] == "S11")
    try:
        rf, prompt, base = images.frame_plan(d, p, {}, shots, media, s11r, "S11", "end", None, "atlas", True)
        ok = os.path.basename(rf[0]) == "S09_end_gpt1.png" and "Make this END frame from the first attached image" in prompt and base == "S11_end"
    except SystemExit as ex:
        ok, rf, prompt = False, [], str(ex)
    check("frames window: the API end frame attaches S09's approved end still first", ok, (rf[:2], prompt[:300]))
    S = ui.state("jiuweihu4")
    u11 = next(s for s in S["shots"] if s["id"] == "S11")
    check("Studio sends end_from_file: S09's approved end still", str(u11.get("end_from_file") or "").endswith("S09_end_gpt1.png"), u11.get("end_from_file"))
    if have_node:
        o = node(lib, S)
        check("job window: S11_end ticked, 'made from S09's approved end still'", o["ends"] and o["ends"][0]["on"]
              and o["ends"][0]["note"] == "made from S09's approved end still", o["ends"])
        check("drawer: '... Its end still can be made now, from S09's approved end still.'",
              o["step"]["text"].endswith("Its end still can be made now, from S09's approved end still."), o["step"])

    # ---- a new S11 end still comes in: stills check first, then Grace picks it
    nf = os.path.join(sd, "S11_end_gpt9.png")
    shutil.copy2(os.path.join(sd, "S09_end_gpt1.png") if not os.path.islink(os.path.join(sd, "S09_end_gpt1.png")) else os.path.realpath(os.path.join(sd, "S09_end_gpt1.png")), nf)
    touch(nf, t0 - 100)
    NL = nxt(lgc)
    ck = next((x for x in NL if x["kind"] == "stills_check"), {"shots": []})
    check("NEXT: a new S11 end still goes to Claude's stills check, and S11 leaves 'make stills'", "S11" in ck["shots"]
          and not any(x["kind"] == "stills_make" and "S11" in x["shots"] for x in NL), NL)
    _, items = stillscheck.due("jiuweihu4")
    it = next((i for i in items if i["shot"] == "S11"), None)
    check("Run stills check: S11 is due with only its new end still", it and [os.path.basename(f) for f in it["stills"]] == ["S11_end_gpt9.png"] and it["end"], items)
    S = ui.state("jiuweihu4")
    u11 = next(s for s in S["shots"] if s["id"] == "S11")
    check("Studio sends check_needed True for S11 (its end still)", u11["check_needed"] is True and u11["end_state"] == "check", u11.get("end_state"))
    write_check([("S01", "gpt1", "KEEP"), ("S09", "gpt1", "KEEP"), ("S11", "gpt9", "KEEP")], t0 - 30, day="2026-11-28-2")
    NL = nxt(lgc)
    rv = [x for x in NL if x["kind"] == "stills_review" and "S11" in x["shots"]]
    check("NEXT: after a KEEP, Grace approves S11's end still", rv and not any(x["kind"] in ("stills_make", "stills_check") and "S11" in x["shots"] for x in NL), NL)
    if have_node:
        o = node(lib, ui.state("jiuweihu4"))
        check("drawer: '... Pick its end frame below.'", o["step"]["text"].endswith("Pick its end frame below."), o["step"])

    # ---- changfengyao S10 (chained, end described but no named end still): unchanged, waits for its start
    NL = nxt(lgc, "changfengyao")
    check("changfengyao NEXT: S10 is still in no stills step (no named end still)", not any("S10" in x["shots"] for x in NL), NL)

    # ---- static
    check("drawer: End frame via API is enabled by S09's approved end still too", "s.keeper_still||s.end_from_file" in html)
    check("no em dash added to the page's pure block", "\u2014" not in lib)
    for f in ("lgc.py", "ui.py", "images.py", "stillsjob.py", "stillscheck.py"):
        src = open(os.path.join(PIPE, "bin", f), encoding="utf-8").read()
        try:
            compile(src, f, "exec", flags=0, dont_inherit=True)
            ok = True
        except SyntaxError as ex:
            ok = ex
        check(f"{f} compiles", ok is True, ok)
    print(f"\n{sum(RESULTS)} passed, {len(RESULTS) - sum(RESULTS)} failed")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    try:
        rc = main()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(rc)
