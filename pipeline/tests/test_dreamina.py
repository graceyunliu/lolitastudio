#!/usr/bin/env python3
"""Dreamina submit tests (2026-11-26, production chat): masters come from project.yaml `masters:` (id -> file, approved),
a shot missing a master is skipped (warning, skips.jsonl, no job, nothing sent) while the batch goes on, the offline
payload dry run, and the model jiuweihu3 S01 resolves to.

    python3 tests/test_dreamina.py            (from the pipeline folder)

Runs on a throwaway copy under the system temp folder: bin, rules, templates and a copy of jiuweihu3 (files over 2 MB
are linked, never written). Dreamina is a stand-in `dreamina-canvas` under a temp HOME that logs every call and answers
like the real CLI's JSON; the real CLI is never run. No paid call, no network, nothing in pipeline/projects changes.
"""
import ast, json, os, shutil, subprocess, sys, tempfile

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# frozen copy of the projects these tests read (2026-11-29, tests/fixtures/make_frozen.py); LGC_TESTS_LIVE=1 reads the live ones
PROJ_SRC = os.path.join(SRC, "projects") if os.environ.get("LGC_TESTS_LIVE") == "1" else os.path.join(SRC, "tests", "fixtures", "projects-2026-11-29")
TMP = tempfile.mkdtemp(prefix="dreaminatest-")
LGC = os.path.join(TMP, "lolitagc")            # stands in for the lolitagc folder (LGC_ROOT of the copy)
PIPE = os.path.join(LGC, "pipeline")
P = os.path.join(PIPE, "projects")
HOME = os.path.join(TMP, "home")
LOG = os.path.join(TMP, "dreamina-calls.jsonl")
RESULTS = []

FAKE = r'''#!/usr/bin/env python3
import json, os, sys
a = sys.argv[1:]
open(os.environ["FAKE_DREAMINA_LOG"], "a").write(json.dumps(a) + "\n")
s = " ".join(a)
def out(x, code=0):
    print(json.dumps(x)); sys.exit(code)
fl = [{"flag": "--duration", "values": [4, 5, 8, 10]}, {"flag": "--resolution", "values": ["720P", "1080P"]}, {"flag": "--ratio", "values": ["9:16", "16:9"]}]
if "auth status" in s:
    out({"ok": True, "data": {"loggedIn": True}})
if "canvas create" in s:
    pid = a[a.index("--project-id") + 1]
    out({"ok": True, "data": {"project": {"projectId": pid, "webUrl": "https://example.invalid/" + pid}}})
if "model find" in s:
    out({"ok": True, "data": {"items": [{"model": "seedance-2.0", "displayName": "Seedance 2.0",
        "modes": [{"name": m, "flags": fl} for m in ("m2v", "first_last_frame", "t2v")]}]}})
if "resource upload" in s:
    out({"ok": True, "data": {"resourceId": "res-" + os.path.basename(a[a.index("--file") + 1])}})
if "node create video" in s:
    out({"ok": True, "data": {"node": {"nodeId": "node-1"}, "quote": {"maxCredits": 68}}})
out({"ok": False, "error": {"message": "stand-in: not handled"}}, 3)
'''


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{detail}]"))


def copy_project(pid, dst_id=None):
    src, dst = os.path.join(PROJ_SRC, pid), os.path.join(P, dst_id or pid)
    for root, dirs, files in os.walk(src):
        dirs[:] = [x for x in dirs if x not in ("room", "__pycache__", "release")]
        out = os.path.join(dst, os.path.relpath(root, src))
        os.makedirs(out, exist_ok=True)
        for f in files:
            a, b = os.path.join(root, f), os.path.join(out, f)
            shutil.copy2(a, b)                 # always a real copy, never a link (2026-11-29)


def calls():
    return [json.loads(l) for l in open(LOG)] if os.path.exists(LOG) else []


def lgc_cli(*args):
    import yaml

    env =dict(os.environ, HOME=HOME, FAKE_DREAMINA_LOG=LOG, PYTHONDONTWRITEBYTECODE="1",
               PATH=os.path.join(HOME, ".local", "bin") + os.pathsep + os.environ.get("PATH", ""))
    # The mock HOME hides macOS user-site packages. Reuse the interpreter's YAML
    # installation without giving the child access to the real Dreamina home.
    packages = os.path.dirname(os.path.dirname(os.path.realpath(yaml.__file__)))
    env["PYTHONPATH"] = packages
    for k in ("DREAMINA_MODEL", "DREAMINA_USD_PER_CREDIT", "DREAMINA_MAX_CREDITS"):
        env.pop(k, None)
    r = subprocess.run([sys.executable, "bin/lgc.py"] + list(args), cwd=PIPE, capture_output=True, text=True, timeout=120, env=env)
    return r.returncode, r.stdout + r.stderr


def edit_masters(pid, fn):
    import yaml
    f = os.path.join(P, pid, "project.yaml")
    y = yaml.safe_load(open(f, encoding="utf-8"))
    fn(y["masters"])
    open(f, "w", encoding="utf-8").write(yaml.safe_dump(y, allow_unicode=True, sort_keys=False))


def jobs(pid):
    f = os.path.join(P, pid, "jobs.jsonl")
    return [json.loads(l) for l in open(f)] if os.path.exists(f) else []


def main():
    os.makedirs(P)
    for d in ("bin", "rules", "templates"):
        shutil.copytree(os.path.join(SRC, d), os.path.join(PIPE, d), ignore=shutil.ignore_patterns("__pycache__", "*.bak*"))
    if os.path.exists(os.path.join(SRC, ".env")):    # the CLI reads it; Dreamina needs nothing from it
        open(os.path.join(PIPE, ".env"), "w").write("")
    copy_project("jiuweihu3")
    # The live project may move off Dreamina (Grace set kling4 at 22:15, Nov 26); this test is about the Dreamina path,
    # so its own copy is pinned to seedance_dreamina.
    import yaml as _y
    _f = os.path.join(P, "jiuweihu3", "project.yaml")
    _pj = _y.safe_load(open(_f, encoding="utf-8"))
    _pj["project"]["video_model"] = "seedance_dreamina"
    open(_f, "w", encoding="utf-8").write(_y.safe_dump(_pj, allow_unicode=True, sort_keys=False))
    os.makedirs(os.path.join(HOME, ".local", "bin"))
    fake = os.path.join(HOME, ".local", "bin", "dreamina-canvas")
    open(fake, "w").write(FAKE)
    os.chmod(fake, 0o755)
    sys.path.insert(0, os.path.join(PIPE, "bin"))
    os.environ.update(HOME=HOME, FAKE_DREAMINA_LOG=LOG,
                      PYTHONPATH=os.path.dirname(os.path.dirname(os.path.realpath(_y.__file__))), PATH=os.path.join(HOME, ".local", "bin") + os.pathsep + os.environ.get("PATH", ""))
    import videogen as V
    import lgc
    import knowledge_gate
    d3 = os.path.join(P, "jiuweihu3")
    global K01, K02          # the start stills Grace approved (S01 moved from gpt2 to gpt3 at 22:09); read, never typed
    _sh = {s["id"]: s for s in lgc.load("jiuweihu3")[2]}
    K01, K02 = (os.path.basename(str(_sh[i].get("keeper_still") or "")) for i in ("S01", "S02"))
    required = knowledge_gate.prompt_required_sources(d3)
    for source in required:
        path = os.path.join(LGC, source) if source.startswith(("kb/", "pipeline/")) else os.path.join(d3, source)
        if source.endswith("/"):
            os.makedirs(path, exist_ok=True)
        elif not os.path.exists(path):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, "w", encoding="utf-8").write("test fixture\n")
    shots_path = os.path.join(d3, "shots.yaml")
    shot_doc = _y.safe_load(open(shots_path, encoding="utf-8"))
    for shot in shot_doc["shots"]:
        prompt = lgc.video_prompt(d3, shot)["full"]
        provenance = {"author": "test_fixture", "authored_at": "2026-12-06T00:00:00-05:00", "sources_read": required,
                      "before_sending": True, "resolved_prompt_sha256": knowledge_gate.prompt_sha256(prompt)}
        shot["prompt_provenance"] = provenance
        for override in (shot.get("versions") or {}).values():
            override["prompt_provenance"] = provenance
    open(shots_path, "w", encoding="utf-8").write(_y.safe_dump(shot_doc, allow_unicode=True, sort_keys=False))
    review_path = os.path.join(d3, "review.yaml")
    if os.path.isfile(review_path):
        review = _y.safe_load(open(review_path, encoding="utf-8")) or {}
        by_id = {shot["id"]: shot["prompt_provenance"] for shot in shot_doc["shots"]}
        for rows in review.values():
            if isinstance(rows, dict):
                for shot_id, row in rows.items():
                    if isinstance(row, dict) and shot_id in by_id:
                        row["prompt_provenance"] = by_id[shot_id]
        open(review_path, "w", encoding="utf-8").write(_y.safe_dump(review, allow_unicode=True, sort_keys=False))

    # ---- 1. masters from project.yaml file: paths (the bug: refs [girl, riverbank] were looked up as masters/girl)
    check("LGC_ROOT of the copy is the stand-in lolitagc folder", os.path.realpath(V.LGC_ROOT) == os.path.realpath(LGC), V.LGC_ROOT)
    refs, miss = V.shot_masters(d3, "S01")
    rel = [os.path.relpath(p_, d3) for p_, _, _ in refs]
    check("S01 masters come from project.yaml paths: girl-turnaround-16x9.png and location-riverbank-ref.png",
          rel == ["masters/girl-turnaround-16x9.png", "masters/location-riverbank-ref.png"] and not miss, (rel, miss))
    check("the old convention file masters/girl does not exist (why it failed)", not os.path.exists(os.path.join(d3, "masters", "girl")))
    check("each master gets a note from its kind", [n for _, n, _ in refs] == ["girl, keep this person's face, hair and costume exactly", "riverbank, keep this place's look and layout"], refs)
    check("dreamina_refs no longer raises 'girl not found' for S01", len(V.dreamina_refs(d3, "S01")) == 2)
    allm = {s: V.shot_masters(d3, s) for s in ("S01", "S02", "S03", "S04", "S05", "S06", "S07", "S08", "S09", "S10")}
    check("every jiuweihu3 shot finds all its masters", all(not m for _, m in allm.values()), {k: v[1] for k, v in allm.items() if v[1]})
    check("S06 needs fox, man_full, riverbank (refs) and man (blocking name man is a master id)",
          [n for _, _, n in allm["S06"][0]] == ["fox", "man_full", "riverbank", "man"], [n for _, _, n in allm["S06"][0]])
    check("blocking names that are not masters (her, hunters) add nothing", [n for _, _, n in allm["S02"][0]] == ["riverbank"], allm["S02"][0])

    # ---- 2. resolution rules: file name in refs, cast alias, absolute inside / outside lolitagc, not approved, no entry
    row = {"id": "X", "refs": ["girl-turnaround-16x9.png: her face"]}
    r_, m_ = V.shot_masters(d3, "X", row)
    check("a refs entry naming a master's file uses that master (note kept)", len(r_) == 1 and r_[0][1] == "her face" and not m_, (r_, m_))
    edit_masters("jiuweihu3", lambda ms: ms[0].update(cast="her"))
    r_, m_ = V.shot_masters(d3, "X", {"id": "X", "blocking": {"her": {}}})
    check("a master's cast: name in the blocking adds that master", [n for _, _, n in r_] == ["girl"] and not m_, (r_, m_))
    absf = os.path.join(d3, "masters", "girl-turnaround-16x9.png")
    edit_masters("jiuweihu3", lambda ms: ms[0].update(file=absf))
    r_, m_ = V.shot_masters(d3, "S01")
    check("an absolute master path inside lolitagc is accepted", r_ and r_[0][0] == absf and not m_, (r_, m_))
    outside = os.path.join(TMP, "outside.png")
    open(outside, "wb").write(b"x")
    edit_masters("jiuweihu3", lambda ms: ms[0].update(file=outside))
    r_, m_ = V.shot_masters(d3, "S01")
    check("an absolute master path outside lolitagc is refused (missing)", m_ and m_[0][0] == "girl" and "outside the lolitagc folder" in m_[0][1], m_)
    edit_masters("jiuweihu3", lambda ms: ms[0].update(file="masters/girl-turnaround-16x9.png", approved=False))
    r_, m_ = V.shot_masters(d3, "S01")
    check("a master that is not approved counts as missing", m_ == [("girl", "is not approved in project.yaml")], m_)
    edit_masters("jiuweihu3", lambda ms: ms[0].update(approved=True))
    fb = os.path.join(P, "fallback")
    os.makedirs(os.path.join(fb, "masters"))
    open(os.path.join(fb, "masters", "man1.jpeg"), "wb").write(b"x")
    open(os.path.join(fb, "project.yaml"), "w").write("project: {id: fallback}\n")
    r_, m_ = V.shot_masters(fb, "G5", {"id": "G5", "refs": ["man1.jpeg: the bald man", "nobody.png"]})
    check("no masters entry: the old masters/<name> lookup still works (qiongqi style refs)", len(r_) == 1 and r_[0][1] == "the bald man", r_)
    check("no masters entry and no file: missing, with the path it looked for", m_ and m_[0][0] == "nobody.png" and "masters/nobody.png" in m_[0][1], m_)

    # ---- 3. model resolution for S01
    d, p, shots, *_ = lgc.load("jiuweihu3")
    s1 = next(s for s in shots if s["id"] == "S01")
    check("S01 resolves to seedance_dreamina from the project", lgc.resolve_model(p, s1) == ("seedance_dreamina", "project"), lgc.resolve_model(p, s1))
    check("a template kling4 with no model_by still yields to the project", lgc.resolve_model(p, dict(s1, model="kling4")) == ("seedance_dreamina", "project"))
    real = __import__("yaml").safe_load(open(os.path.join(PROJ_SRC, "jiuweihu3", "shots.yaml"), encoding="utf-8"))["shots"]
    check("real jiuweihu3 shots.yaml: no template kling4 or wan3 left on a shot without model_by",
          not [s["id"] for s in real if s.get("model") in ("kling4", "wan3") and not s.get("model_by")], [(s["id"], s.get("model")) for s in real])

    # ---- 4. dry run with --payload: offline, nothing written, exact payload
    before = open(os.path.join(d3, "jobs.jsonl")).read() if os.path.exists(os.path.join(d3, "jobs.jsonl")) else ""
    rc, out = lgc_cli("video", "jiuweihu3", "S01", "--dry-run", "--payload")
    check("S01 dry run (no --model) goes to seedance_dreamina on dreamina", out.startswith("S01: seedance_dreamina on dreamina"), out[:300])
    configured = _y.safe_load(open(os.path.join(PIPE, "rules", "models.yaml"), encoding="utf-8"))
    rate = configured["video"]["seedance_dreamina"]["usd_per_credit"]
    cost = round(68 * rate, 3)
    check("S01 dry run: 68 credits at the configured price", f"about 68 credits (about ${cost:.2f})" in out and ", 4s 720p" in out, out[:300])
    pl = json.loads(out.split("PAYLOAD ", 1)[1]) if "PAYLOAD " in out else {}
    check("payload: the start frame, then the two masters, in upload order",
          [os.path.basename(x) for x in pl.get("uploads_in_order", [])] == [K01, "girl-turnaround-16x9.png", "location-riverbank-ref.png"], pl.get("uploads_in_order"))
    check("payload prompt starts with the image legend and ends with the no-music line",
          pl.get("prompt", "").startswith("Image 1 is the opening frame: the shot begins exactly on it. Image 2: girl, ") and pl["prompt"].endswith("only the sounds of what is on screen."), pl.get("prompt", "")[:200])
    check("payload: 68 credits, configured dollar price, ceiling 400", pl.get("est_credits") == 68 and pl.get("est_usd") == cost and pl.get("credit_ceiling") == 400, {k: pl.get(k) for k in ("est_credits", "est_usd", "credit_ceiling")})
    check("dry run: the stand-in got only 'auth status'", [c for c in calls() if "auth" not in c] == [], calls())
    after = open(os.path.join(d3, "jobs.jsonl")).read() if os.path.exists(os.path.join(d3, "jobs.jsonl")) else ""
    check("dry run: no job written, no skip written", after == before and not os.path.exists(os.path.join(d3, "skips.jsonl")))
    rc, out = lgc_cli("video", "jiuweihu3", "S01", "--dry-run")
    check("plain dry run keeps Studio's one-line plan (no PAYLOAD)", "PAYLOAD" not in out and out.strip().endswith("[dry run, nothing submitted]"), out)

    # ---- 5. a missing master: that shot is skipped, the batch goes on, nothing is sent for it
    edit_masters("jiuweihu3", lambda ms: next(m for m in ms if m["id"] == "fox").update(file="masters/fox-gone.png"))
    open(LOG, "w").close()
    rc, out = lgc_cli("video", "jiuweihu3", "S04", "--dry-run")
    check("dry run of a shot missing a master: SKIPPED line naming the shot and the master", "SKIPPED S04: master fox file masters/fox-gone.png not found" in out, out)
    check("that dry run made no Dreamina call at all", calls() == [], calls())
    check("a dry run records no skip", not os.path.exists(os.path.join(d3, "skips.jsonl")))
    n0 = len(jobs("jiuweihu3"))
    rc, out = lgc_cli("video", "jiuweihu3", "--batch", "S01,S04,S02", "--force", "--model", "seedance_dreamina", "--provider", "dreamina")
    lines = out.strip().splitlines()
    check("batch: S01 submitted", any(l.startswith("S01: seedance_dreamina on dreamina") and l.rstrip().endswith("submitted") for l in lines), out)
    check("batch: S04 skipped with a clear warning", any(l.startswith("SKIPPED S04: master fox file masters/fox-gone.png not found") and "Nothing was sent" in l for l in lines), out)
    check("batch: S02 after the skip is still submitted", any(l.startswith("S02: seedance_dreamina on dreamina") and l.rstrip().endswith("submitted") for l in lines), out)
    new = jobs("jiuweihu3")[n0:]
    check("jobs.jsonl: new Dreamina jobs for S01 and S02 only, none for S04", [(j["shot"], j["provider"]) for j in new] == [("S01", "dreamina"), ("S02", "dreamina")], [(j["shot"], j["provider"]) for j in new])
    C = calls()
    nodes = [c for c in C if c[3:6] == ["node", "create", "video"]]
    titles = [next(x for x in c if x.startswith("--title=")) for c in nodes]
    check("the stand-in got two clip requests, S01 and S02", titles == ["--title=jiuweihu3 S01", "--title=jiuweihu3 S02"], titles)
    ups = [os.path.basename(c[c.index("--file") + 1]) for c in C if "upload" in c]
    check("uploads: S01 start + girl + riverbank, S02 start + riverbank; nothing for S04, no fox",
          ups == [K01, "girl-turnaround-16x9.png", "location-riverbank-ref.png", K02, "location-riverbank-ref.png"], ups)
    check("nothing sent mentions S04 or the fox master", not any("S04" in x or "fox" in x for c in C for x in c), [c for c in C if any("S04" in x or "fox" in x for x in c)])
    s1n = nodes[0]
    check("S01 is sent in a reference mode with its prompt legend", s1n[s1n.index("--mode") + 1] == "m2v" and any(x.startswith("--prompt=Image 1 is the opening frame") for x in s1n), s1n[:8])
    sk = [json.loads(l) for l in open(os.path.join(d3, "skips.jsonl"))] if os.path.exists(os.path.join(d3, "skips.jsonl")) else []
    check("skips.jsonl records the skip: S04, fox, missing masters", len(sk) == 1 and sk[0]["shot"] == "S04" and sk[0]["missing"][0]["master"] == "fox" and sk[0]["reason"] == "missing masters", sk)

    # ---- 6. Studio's cost window: the skip shows as a line, the other shot is still priced
    import ui
    r = ui.estimate("jiuweihu3", {"kind": "clips", "shots": ["S01", "S04"], "again": True})
    check("Studio estimate: S01 priced, S04 shown as SKIPPED in the errors", [i["shot"] for i in r["items"]] == ["S01"] and any(e.startswith("SKIPPED S04") for e in r["errors"]), (r["items"], r["errors"]))
    r = ui.estimate("jiuweihu3", {"kind": "clips", "shot": "S04"})
    check("Studio estimate for S04 alone: nothing to send (button stays 'Can't spend')", not r["ok"] and not r["items"], r)

    # ---- 7. code checks
    for f in ("bin/videogen.py", "bin/lgc.py", "tests/test_dreamina.py"):
        try:
            ast.parse(open(os.path.join(SRC, f), encoding="utf-8").read(), feature_version=(3, 9))
            check(f"Python 3.9 grammar: {f}", True)
        except SyntaxError as e:
            check(f"Python 3.9 grammar: {f}", False, e)
    for f in ("bin/videogen.py", "tests/test_dreamina.py"):
        check(f"no em dash in {f}", chr(0x2014) not in open(os.path.join(SRC, f), encoding="utf-8").read())
    print(f"\n{sum(RESULTS)} passed, {len(RESULTS) - sum(RESULTS)} failed")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    try:
        rc = main()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(rc)
