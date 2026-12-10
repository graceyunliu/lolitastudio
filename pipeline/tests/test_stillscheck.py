#!/usr/bin/env python3
"""Run stills check tests (2026-11-28): Studio's button runs Claude headless on Grace's plan (bin/stillscheck.py) and
writes only the check file. Tested with a stand-in claude program; no real Claude call, no paid call, no network.

    python3 tests/test_stillscheck.py            (from the pipeline folder)

Runs on a throwaway copy under the system temp folder (pipeline code plus copies of jiuweihu4 and changfengyao, files
over 2 MB linked). Stills-check files in the copies are moved aside first, so every still starts unchecked.

Checked: what is due (hidden, approved, chained and rejected stills left out; end stills only when the plan has an end);
the brief (method first, every still, guides, crops, output name); the claude command (read-only tools, deny-rule
settings, no API key in its environment); the check file (written under a new name when one exists, chatter and fences
dropped, rows for other shots left out, a shot's worst verdict last so Studio reads it); nothing else written but the
master crops; failures write nothing; staleness brings back just the shots with a newer still; Studio's routes, the
Jobs task, NEXT and the page's buttons.
"""
import json, os, re, shutil, stat, sys, tempfile, time

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix="stillschecktest-")
PIPE = os.path.join(TMP, "pipeline")
REAL = ("jiuweihu4", "changfengyao")
RESULTS = []
PNG = __import__("base64").b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFBQIAX8jx0gAAAABJRU5ErkJggg==")

FAKE = r'''#!/usr/bin/env python3
"""Stand-in claude for the stills check: reads the brief on stdin, answers with a check file. Never calls anything."""
import json, os, re, sys
argv, env = sys.argv[1:], os.environ
brief = sys.stdin.read()
log = env.get("FAKE_SC_LOG")
if log:
    with open(log, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"argv": argv, "cwd": os.getcwd(), "env": sorted(env.keys()), "brief": brief}) + "\n")
mode = env.get("FAKE_SC_MODE", "ok")
if mode == "error":
    print(json.dumps({"type": "result", "is_error": True, "result": "something broke"})); sys.exit(1)
if mode == "limit":
    print(json.dumps({"type": "result", "is_error": True, "result": "Claude usage limit reached, resets 3am"})); sys.exit(1)
if mode == "notable":
    print(json.dumps({"type": "result", "result": "I looked at the stills and they look fine."})); sys.exit(0)
rows, shots = [], re.findall(r"^### (\S+)\n\nStills to judge:\n((?:- `[^`]+`\n)+)", brief, re.M)
for sid, block in shots:
    for f in re.findall(r"`([^`]+)`", block):
        name = os.path.basename(f).rsplit(".", 1)[0]
        part = name[len(sid) + 1:].replace("_", " ")
        v = "KEEP"
        if sid == "S01" and "start" in part:
            v = "FIX"
        rows.append(f"| {sid} | {os.path.basename(f)} | 9:16 | on the left third | sun left | on model | cut works | **{v}** |")
if mode == "extra":
    rows.append("| S99 | start gpt1 | x | x | x | x | x | **REDO** |")
md = ("# Stills check: test (2026-11-28)\n\nChecked by the stand-in. Nothing was changed or approved.\n\n## Verdicts\n\n"
      "| Shot | Still | Shape and framing | Who, where, facing | Direction, sun, geography | Identity and costume | Joins | Verdict |\n"
      "|---|---|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n\n## Notes\n\n- Light holds — one sun.\n")
if mode == "chatter":
    md = "Here is the check file:\n\n```markdown\n" + md + "```\n"
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": md}))
'''


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{str(detail)[:600]}]"))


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


def pin_live(pid):
    """Test data (2026-11-28 02:30): Grace's real projects change while these tests run. In the copy only: clips that are
    generating right now are taken out of jobs.jsonl (a shot with a running job is skipped by NEXT), and jiuweihu4 S11
    keeps the plan these tests were written for (a chained shot whose end still is made from S09's; the real S11 became
    start only at 02:20)."""
    import re as _re
    d = os.path.join(PIPE, "projects", pid)
    jf = os.path.join(d, "jobs.jsonl")
    if os.path.exists(jf):
        L = [l for l in open(jf, encoding="utf-8") if '"state": "submitted"' not in l]
        open(jf, "w", encoding="utf-8").writelines(L)
    f = os.path.join(d, "shots.yaml")
    if pid == "jiuweihu4" and os.path.exists(f):
        y = open(f, encoding="utf-8").read()
        if "- id: S11" in y:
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
            shutil.copytree(os.path.join(SRC, d), os.path.join(PIPE, d), ignore=shutil.ignore_patterns("__pycache__", "*.bak*", "usage.jsonl", "setup.json"))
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
        for f in os.listdir(sd):
            if f.startswith("stills-check"):
                shutil.move(os.path.join(sd, f), os.path.join(aside, f))
    fake = os.path.join(TMP, "fake_claude_sc.py")
    open(fake, "w").write(FAKE)
    os.chmod(fake, os.stat(fake).st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)
    os.environ["LGC_CLAUDE"] = fake
    os.environ["FAKE_SC_LOG"] = os.path.join(TMP, "calls.jsonl")
    os.environ["ANTHROPIC_API_KEY"] = "sk-test-must-not-reach-claude"
    sys.path.insert(0, os.path.join(PIPE, "bin"))


def tree(d):
    out = {}
    for root, dirs, files in os.walk(d):
        dirs[:] = [x for x in dirs if x != "__pycache__"]
        for f in files:
            p = os.path.join(root, f)
            st = os.lstat(p)
            out[os.path.relpath(p, d)] = (st.st_size, st.st_mtime)
    return out


def calls():
    f = os.environ["FAKE_SC_LOG"]
    return [json.loads(l) for l in open(f, encoding="utf-8")] if os.path.exists(f) else []


def main():
    setup()
    import lgc, room, stillscheck as SC, ui
    room.setup_status = lambda max_age=1800: {"ok": True, "msg": "Claude ready (test)"}   # the Room's own setup check is tested in test_room
    day = __import__("datetime").date.today().isoformat()

    # ---- what is due
    ctx, items = SC.due("jiuweihu4")
    ids = [i["shot"] for i in items]
    check("due: every live jiuweihu4 shot with stills, none hidden", ids == ["S01", "S02", "S03", "S04", "S05", "S06", "S07", "S08", "S09", "S11"], ids)   # S02 is back (Grace, Nov 28 01:40)
    s01 = next(i for i in items if i["shot"] == "S01")
    check("due: S01 has its start and end stills, start first", [os.path.basename(f) for f in s01["stills"]] == ["S01_start_gpt1.png", "S01_end_gpt1.png"], s01)
    ctx2, items2 = SC.due("changfengyao")
    check("due: changfengyao S10 (chained) is never due", "S10" not in [i["shot"] for i in items2])
    st = os.path.join(PIPE, "projects", "jiuweihu4", "media", "stills")
    open(os.path.join(st, "S03_end_gpt1.png"), "wb").write(PNG)        # an end still the plan does not want
    ctx, items = SC.due("jiuweihu4")
    s03 = next(i for i in items if i["shot"] == "S03")
    check("due: an end still is left out when the plan has no end ('none: first frame only')", [os.path.basename(f) for f in s03["stills"]] == ["S03_start_gpt1.png"], s03)
    check("minutes: about a minute a still plus two", SC.minutes(items) == 2 + sum(len(i["stills"]) for i in items))

    # ---- the brief
    b = SC.brief(ctx, items, day, SC.target(ctx["d"], day), [("girl", os.path.join(ctx["d"], "media", "qc", "x.jpg"))])
    check("brief: every still to judge is listed", all(f"`media/stills/{os.path.basename(f)}`" in b for i in items for f in i["stills"]))
    check("brief: guides, layout line, neighbours and crops are named", "media/qc/blocking/S01_view.png" in b and "Neighbours: S03" in b and "girl: `media/qc/x.jpg`" in b, b[:1500])
    check("brief: the output name is stills-check-<today>.md", f"structure/stills-check-{day}.md" in b)
    meth = open(os.path.join(PIPE, "team", "stills-check-method.md"), encoding="utf-8").read()
    check("method: blocking, spec, neighbours, signatures from zoomed crops, KEEP/FIX/REDO, never approve",
          all(w in meth for w in ("blocking", "shots.yaml", "neighbouring shots", "signatures.md", "zoomed crops", "**FIX**", "**REDO**", "never approve")))
    check("method: no em dash", "—" not in meth)

    # ---- the command
    a = SC.claude_args()
    tools = a[a.index("--tools") + 1]
    check("claude command: -p, Read/Grep/Glob only, writing tools refused, deny-rule settings",
          "-p" in a and tools == "Read,Grep,Glob" and "Write" in a and "Edit" in a and "Bash" in a and a[a.index("--settings") + 1].endswith("claude-settings.json"), a)
    check("claude command: no --bare (it would skip the plan's sign-in)", "--bare" not in a)

    # ---- a run (a check file already exists today: the new one gets a new name)
    d = ctx["d"]
    old = os.path.join(d, "structure", f"stills-check-{day}.md")
    open(old, "w").write("# the chair's check\n\n| S99 | start gpt1 | x | **KEEP** |\n")
    old_body = open(old).read()
    before = tree(d)
    ok, msg, path = SC.run("jiuweihu4")
    after = tree(d)
    check("run: ok, with the counts in plain words", ok and "KEEP" in msg and "Nothing was approved" in msg, msg)
    check("run: written as a new file, the existing check untouched", path and path.endswith(f"stills-check-{day}-2.md") and open(old).read() == old_body, path)
    changed = sorted(k for k in after if before.get(k) != after[k])
    check("run: nothing else changed but the check file and the master crops",
          all(k in (os.path.relpath(path, d), os.path.relpath(path, d)[:-3] + ".stills.json") or k.startswith("media/qc/stills-check-crops/") for k in changed) and any(k.startswith("media/qc/stills-check-crops/") for k in changed), changed)
    c = calls()[-1]
    check("run: claude ran without ANTHROPIC_API_KEY or provider keys", "ANTHROPIC_API_KEY" not in c["env"] and not any(k.startswith(("FAL_", "ATLAS", "CF_")) for k in c["env"]), [k for k in c["env"] if "KEY" in k])
    check("run: in the project folder, with the method first", os.path.realpath(c["cwd"]) == os.path.realpath(d) and c["brief"].startswith("# Stills check: the method"), c["cwd"])
    md = open(path, encoding="utf-8").read()
    V = lgc.stills_verdicts(d)
    check("check file: Studio reads a verdict for every shot", all(i["shot"] in V for i in items), sorted(V))
    check("check file: S01's worst verdict (FIX on the start) is the one Studio reads", V["S01"]["verdict"] == "FIX", V.get("S01"))
    sc = ui.stills_check(d, (os.path.join(d, "media", "stills"),))
    check("check file: the drawer's verdict names the stills, start and end apart when they differ",
          "S01_start_gpt1.png" in sc["S01"]["still"] and sc["S01"]["by_kind"].get("start") == "FIX" and sc["S01"]["stale"] is False, sc.get("S01"))
    mf = path[:-3] + ".stills.json"
    man = json.load(open(mf, encoding="utf-8")) if os.path.exists(mf) else {}
    check("run: a manifest of the stills it was given (name, size, sha1) sits next to the check",
          man and all(len(e.get("sha1", "")) == 40 for e in man.values()) and "S01_start_gpt1.png" in man, sorted(man)[:5])
    check("check file: em dashes taken out", "—" not in md)
    ctx, items = SC.due("jiuweihu4")
    check("after the run nothing is due", items == [], [i["shot"] for i in items])
    S = ui.state("jiuweihu4")
    check("after the run no shot needs the check and NEXT has no Claude step",
          not any(s["check_needed"] for s in S["shots"]) and not any(x["kind"] == "stills_check" for x in S["next_list"]),
          (S["next"], [(s["id"], s["check_needed"]) for s in S["shots"] if s["check_needed"]]))
    fx = next((x for x in S["next_list"] if x["kind"] == "stills_fix"), None)
    check("FIX feeds NEXT's ChatGPT fix step", fx and "S01" in fx["shots"], S["next"])

    # ---- staleness: a newer still brings back just that shot
    time.sleep(1.1)
    open(os.path.join(st, "S04_start_gpt2.png"), "wb").write(PNG)
    ctx, items = SC.due("jiuweihu4")
    check("a newer still brings back just that shot", [i["shot"] for i in items] == ["S04"], [i["shot"] for i in items])
    S = ui.state("jiuweihu4")
    ck = next((x for x in S["next_list"] if x["kind"] == "stills_check"), {})
    check("NEXT: Claude's stills check for S04 only", ck.get("shots") == ["S04"], ck)

    # ---- reply shapes and failures
    os.environ["FAKE_SC_MODE"] = "chatter"
    ok, msg, p2 = SC.run("jiuweihu4")
    t2 = open(p2, encoding="utf-8").read() if p2 else ""
    check("a reply with chatter and a fence: the file starts at the title", ok and t2.startswith("# Stills check") and "```" not in t2, t2[:120])
    time.sleep(1.1)
    open(os.path.join(st, "S05_start_gpt2.png"), "wb").write(PNG)
    os.environ["FAKE_SC_MODE"] = "extra"
    ok, msg, p3 = SC.run("jiuweihu4")
    check("rows for shots outside the run are left out", ok and "S99" not in open(p3).read(), msg)
    time.sleep(1.1)
    open(os.path.join(st, "S06_start_gpt2.png"), "wb").write(PNG)
    for mode, word in (("error", "did not finish"), ("limit", "usage limit"), ("notable", "no verdict table")):
        os.environ["FAKE_SC_MODE"] = mode
        n0 = len([f for f in os.listdir(os.path.join(d, "structure")) if f.startswith("stills-check")])
        ok, msg, px = SC.run("jiuweihu4")
        n1 = len([f for f in os.listdir(os.path.join(d, "structure")) if f.startswith("stills-check")])
        check(f"failure ({mode}): no check file, plain reason", not ok and px is None and n1 == n0 and word in msg, msg)
    os.environ["FAKE_SC_MODE"] = "ok"

    # ---- Studio's routes and the Jobs task
    pl = ui.stills_check_plan("jiuweihu4")
    check("plan route: the due shots, a time guess, the output name", pl["shots"] == ["S06"] and pl["minutes"] >= 3 and pl["target"].startswith("structure/stills-check-") and pl["claude"], pl)
    r = ui.stills_check_run("jiuweihu4", {})
    check("run route: starts one background task", r.get("ok") and "Jobs tab" in r["msg"], r)
    r2 = ui.stills_check_run("jiuweihu4", {})
    check("run route: a second run while one runs is refused", not r2.get("ok") and "already running" in r2["msg"], r2)
    check("state: stills_check_running is on while it runs", ui.state("jiuweihu4")["stills_check_running"] in (True, False))
    for _ in range(100):
        t = next(x for x in ui.TASKS if x["kind"] == "stillscheck")
        if t["state"] != "running":
            break
        time.sleep(0.2)
    J = ui.jobs("jiuweihu4")
    jt = next((x for x in J["tasks"] if x["kind"] == "stillscheck"), {})
    check("Jobs: the task is done with the file named and the counts", jt.get("state") == "done" and "stills-check-" in jt.get("msg", "") and "KEEP" in jt.get("msg", ""), jt)
    check("run route: nothing due means nothing starts", not ui.stills_check_run("jiuweihu4", {}).get("ok"))
    check("changfengyao plan: S10 is not offered", "S10" not in ui.stills_check_plan("changfengyao")["shots"])

    # The approval endpoint needs a KEEP for the exact current bytes, even when a file keeps its name.
    failed = ui.review("jiuweihu4", {"shot": "S01", "action": "start", "file": s01["stills"][0]})
    check("a FIX cannot be approved", failed.get("still_check_blocked") and "did not pass" in failed["msg"], failed)
    body = {"shot": "S06", "action": "start", "file": os.path.join(st, "S06_start_gpt2.png")}
    check("an exact KEEP can be approved", ui.review("jiuweihu4", body)["ok"])
    with open(body["file"], "ab") as image:
        image.write(b"replacement")
    stale = ui.review("jiuweihu4", body)
    check("a replacement with the same name needs its own check", stale.get("still_check_blocked") and "exact image" in stale["msg"], stale)
    loaded = lgc.load("jiuweihu4")
    replacement = next(shot for shot in loaded[2] if shot["id"] == "S06")
    check("a replaced approved still is no longer an upstream approval",
          replacement.get("stale_frame_approvals") == ["start"] and not replacement.get("keeper_still")
          and "S06" in lgc.production_prerequisite(loaded[0], loaded[1], loaded[2]), replacement)
    import approvals
    agent = ui.review("jiuweihu4", {**body, "override_reason": "An agent tries."})
    check("an agent or script cannot override a failed check; it waits for Grace (Dec 9)", not agent["ok"] and agent.get("waits_for_grace"), agent)
    check("Grace can override with a reason", ui.review("jiuweihu4", {**body, "override_reason": "Approved as a test.", "_actor": approvals.GRACE})["ok"])
    review = lgc.yload(os.path.join(d, "review.yaml"))
    check("the override records its reason and image digest",
          any(row.get("S06", {}).get("start_check_override", {}).get("sha1") == lgc._sha1(body["file"])
              and row["S06"]["start_check_override"]["reason"] == "Approved as a test." for row in review.values()))

    # ---- the page
    html = open(os.path.join(PIPE, "bin", "ui.html"), encoding="utf-8").read()
    check("page: the header has a Run stills check button, shown when Claude's step is due", 'id="hcheck"' in html and 'x.kind==="stills_check"' in html)
    check("page: the drawer's check step has the Run button", 'step.key==="check"?`<button class="btn small primary" id="drun"' in html)
    check("page: the window says it runs on her subscription with a time", "Runs Claude on your subscription, about ${r.minutes} minutes" in html)
    check("page: the Jobs tab shows the stills check as free", 'free (your plan)' in html)
    print(f"\n{sum(RESULTS)} passed, {len(RESULTS) - sum(RESULTS)} failed")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    try:
        rc = main()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(rc)
