#!/usr/bin/env python3
"""AGE-444: "Approve N stills the check kept" approves the newest KEEP of every shot that has one, and lists skipped shots.

    python3 pipeline/tests/test_kept_stills.py

Runs in a throwaway copy of the pipeline code under the temp folder with one hand-made project (tiny PNGs, hand-written
check reports and their .stills.json). No Claude call, no server, no network, no real project. Part 1 tests
bin/kept_stills.plan on its own; part 2 reads Studio's page state (ui.state) and approves through ui.review, the
route the button calls (run as a script, so without Grace's override rights); part 3 checks the page uses Studio's list.
"""
import base64, hashlib, json, os, shutil, subprocess, sys, tempfile

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix="keptstills-")
PIPE = os.path.join(TMP, "pipeline")
HOME = os.path.join(TMP, "home")
PID = "kepttest"
PD = os.path.join(PIPE, "projects", PID)
ST = os.path.join(PD, "media", "stills")
RESULTS = []
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFBQIAX8jx0gAAAABJRU5ErkJggg==")

IDS = ["S2-07c", "S01", "S02", "S03", "S04", "S05", "S06", "S07", "S08"]
SHOTS = "shots:\n" + "".join(f"- id: {i}\n  time: [{n * 4}, {n * 4 + 4}]\n  beat: beat {n}\n  subject_action: she moves\n"
                             f"  motion_prompt: She moves, take {n}.\n  status: planned\n" for n, i in enumerate(IDS))


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"\n      {str(detail)[:1800]}"))


def env():
    e = dict(os.environ)
    e.update({"HOME": HOME, "PYTHONDONTWRITEBYTECODE": "1"})
    e.pop("ANTHROPIC_API_KEY", None)
    return e


def still(name, salt=""):
    """A tiny still; every file gets its own bytes so its sha1 is its own."""
    with open(os.path.join(ST, name), "wb") as f:
        f.write(PNG + (name + salt).encode())


def sha(name):
    return hashlib.sha1(open(os.path.join(ST, name), "rb").read()).hexdigest()


def report(fname, rows):
    """rows: [(shot, still name, verdict)] -> the .md table and its exact-image .stills.json."""
    sd = os.path.join(PD, "structure")
    os.makedirs(sd, exist_ok=True)
    open(os.path.join(sd, fname), "w", encoding="utf-8").write(
        "| Shot | Still | Notes | Verdict |\n|---|---|---|---|\n" + "".join(f"| {s} | {n} | x | **{v}** |\n" for s, n, v in rows))
    man = {n: {"sha1": sha(n), "size": os.path.getsize(os.path.join(ST, n)), "shot": s, "verdict": v} for s, n, v in rows}
    open(os.path.join(sd, fname[:-3] + ".stills.json"), "w").write(json.dumps(man))


def takes(rows):
    """rows: [(file, keeper)] in the order the stills came in."""
    f = os.path.join(PD, "takes.csv")
    head = open(f, encoding="utf-8").readline().strip().split(",") if os.path.exists(f) else ["date", "shot", "type", "file", "keeper"]
    import csv
    with open(f, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=head)
        w.writeheader()
        for name, keeper in rows:
            w.writerow({k: {"date": "2026-12-09", "shot": name.split("_")[0], "type": "still", "file": name, "keeper": keeper}.get(k, "") for k in head})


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
    subprocess.run([sys.executable, "bin/lgc.py", "init", PID, "--title", "Kept test", "--format", "music_video"],
                   cwd=PIPE, env=env(), check=True, capture_output=True)
    open(os.path.join(PD, "shots.yaml"), "w", encoding="utf-8").write(SHOTS)
    os.makedirs(ST, exist_ok=True)
    # the ticket's shot: c7 KEEP, c8 FIX, then c8's fix c1 KEEP in a second check round
    for n in ("S2-07c_start_c7.png", "S2-07c_start_c8.png", "S2-07c_start_c8_fix_c1.png",
              "S01_start_gpt1.png",                                   # one candidate, KEEP
              "S02_start_gpt1.png", "S02_start_gpt2.png",             # KEEP, then a newer still no check has seen
              "S03_start_gpt1.png", "S03_start_gpt2.png",             # KEEP, then a newer FIX: the older KEEP is the newest KEEP
              "S04_start_gpt1.png",                                   # KEEP, then the picture changes
              "S05_start_gpt1.png",                                   # KEEP, then Grace rejects it
              "S06_start_gpt1.png",                                   # only FIX
              "S07_start_gpt1.png", "S07_end_gpt1.png",               # start KEEP and end KEEP: only the start is offered
              "S08_start_gpt1.jpg"):                                  # KEEP in an old report with no exact-image record
        still(n)
    report("stills-check-2026-12-09.md", [
        ("S2-07c", "S2-07c_start_c7.png", "KEEP"), ("S2-07c", "S2-07c_start_c8.png", "FIX"),
        ("S01", "S01_start_gpt1.png", "KEEP"), ("S02", "S02_start_gpt1.png", "KEEP"),
        ("S03", "S03_start_gpt1.png", "KEEP"), ("S03", "S03_start_gpt2.png", "FIX"),
        ("S04", "S04_start_gpt1.png", "KEEP"), ("S05", "S05_start_gpt1.png", "KEEP"), ("S06", "S06_start_gpt1.png", "FIX"),
        ("S07", "S07_start_gpt1.png", "KEEP"), ("S07", "S07_end_gpt1.png", "KEEP")])
    report("stills-check-2026-12-09-2.md", [("S2-07c", "S2-07c_start_c8_fix_c1.png", "KEEP")])
    sd = os.path.join(PD, "structure")                # an old-style report: a table, no .stills.json
    open(os.path.join(sd, "stills-check-2026-12-01.md"), "w").write("| S08 | start gpt1 | x | **KEEP** |\n")
    still("S04_start_gpt1.png", salt="changed after the check")
    takes([("S2-07c_start_c7.png", ""), ("S2-07c_start_c8.png", ""), ("S01_start_gpt1.png", ""), ("S02_start_gpt1.png", ""),
           ("S03_start_gpt1.png", ""), ("S03_start_gpt2.png", ""), ("S04_start_gpt1.png", ""), ("S05_start_gpt1.png", "no"),
           ("S06_start_gpt1.png", ""), ("S07_start_gpt1.png", ""), ("S07_end_gpt1.png", ""), ("S08_start_gpt1.jpg", ""),
           ("S2-07c_start_c8_fix_c1.png", ""), ("S02_start_gpt2.png", "")])


def py(code):
    r = subprocess.run([sys.executable, "-c", "import sys, json; sys.path.insert(0, 'bin')\n" + code], cwd=PIPE, env=env(),
                       capture_output=True, text=True, timeout=180)
    if r.returncode:
        raise RuntimeError(r.stderr[-2500:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def t_plan(k, where):
    ap = {x["shot"]: x["name"] for x in k["approve"]}
    sk = {x["shot"]: x["why"] for x in k["skipped"]}
    check(f"{where}: no error", not k.get("error"), k)
    check(f"{where}: the ticket's shot gets its newest KEEP (the fix of c8), not c7", ap.get("S2-07c") == "S2-07c_start_c8_fix_c1.png", k)
    check(f"{where}: one still per shot", len(k["approve"]) == len(ap), k)
    check(f"{where}: a plain KEEP is approved", ap.get("S01") == "S01_start_gpt1.png", k)
    check(f"{where}: an older KEEP under a newer FIX is still the newest KEEP", ap.get("S03") == "S03_start_gpt1.png", k)
    check(f"{where}: only the start still is offered when the end is KEEP too", ap.get("S07") == "S07_start_gpt1.png", k)
    check(f"{where}: exactly those four shots", sorted(ap) == ["S01", "S03", "S07", "S2-07c"], k)
    check(f"{where}: a newer unchecked still skips the shot and names it", "S02" in sk and "S02_start_gpt2.png" in sk["S02"] and "older than a newer still" in sk["S02"], k)
    check(f"{where}: a picture changed after its check is skipped with that reason", "changed after its check" in sk.get("S04", ""), k)
    check(f"{where}: a KEEP Grace rejected is skipped with that reason", "you rejected" in sk.get("S05", ""), k)
    check(f"{where}: a shot with only FIX is not listed at all", "S06" not in ap and "S06" not in sk, k)
    check(f"{where}: every approve row names its check report", all(x.get("report", "").startswith("structure/stills-check") for x in k["approve"]), k)


def t_unit():
    k = py(f"""import kept_stills as K, lgc, os
d = {PD!r}; st = {ST!r}
rows = [dict(id=i, status="planned", keeper_still=None, end_frame_file=None, chain_from=None,
             stills=lgc._shot_files([st], i, lgc.IMGX)) for i in {IDS!r}]
out = K.plan(d, rows)
rows2 = [dict(r, keeper_still="x.png") if r["id"] == "S01" else dict(r, status="cut") if r["id"] == "S03"
         else dict(r, chain_from="S01") if r["id"] == "S07" else r for r in rows]
out["left_out"] = sorted(x["shot"] for x in K.plan(d, rows2)["approve"])
out["empty"] = K.plan(os.path.join(d, "nowhere"), rows)
print(json.dumps(out))
""")
    t_plan(k, "plan")
    check("plan: approved, cut and chained shots are left out", k["left_out"] == ["S2-07c"], k["left_out"])
    check("plan: a project with no check reports gives two empty lists", k["empty"] == {"approve": [], "skipped": []}, k["empty"])


def t_state_and_approve():
    """The page state carries the list, and approving each listed still through the button's route works."""
    r = py(f"""import ui, lgc
P = {PID!r}
k = ui.state(P)["kept_stills"]
res = [ui.review(P, {{"shot": x["shot"], "action": "start", "file": x["file"]}}) for x in k["approve"]]
d, p, shots, *_ = lgc.load(P)
after = ui.state(P)["kept_stills"]
print(json.dumps({{"k": k, "res": res, "keepers": {{s["id"]: s.get("keeper_still") for s in shots}}, "after": after}}))
""")
    k = r["k"]
    t_plan(k, "page state")
    check("page state: an old check with no exact-image record is skipped with that reason",
          any(x["shot"] == "S08" and "no record of the exact picture" in x["why"] for x in k["skipped"]), k["skipped"])
    check("the approval route accepts every listed still", len(r["res"]) == 4 and all(x.get("ok") for x in r["res"]), r["res"])
    check("the ticket's shot is approved on the fix of c8", r["keepers"].get("S2-07c") == "S2-07c_start_c8_fix_c1.png", r["keepers"])
    check("the skipped shots stay unapproved", not any(r["keepers"].get(i) for i in ("S02", "S04", "S05", "S06", "S08")), r["keepers"])
    check("after the click nothing is left to approve and the skipped list is unchanged",
          r["after"]["approve"] == [] and r["after"]["skipped"] == k["skipped"], r["after"])


def t_page():
    h = open(os.path.join(SRC, "bin", "ui.html"), encoding="utf-8").read()
    i = h.index("const keptByCheck=")
    line = h[i:h.index("\n", i)]
    check("the page takes the list from Studio (S.kept_stills)", "S.kept_stills" in line, line)
    check("the page no longer builds the file name from the report's Still cell", "check.still.replace" not in h)
    check("the page shows the skipped shots and why", "keptSkipText" in h and 'id="keepskipped"' in h)
    check("a still the server refuses is named, not counted as approved", "Not approved:" in h)


def main():
    try:
        setup()
        for t in (t_unit, t_state_and_approve, t_page):
            try:
                t()
            except Exception as e:
                check(f"{getattr(t, '__name__', 'test')} ran", False, f"{type(e).__name__}: {e}")
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    bad = RESULTS.count(False)
    print(f"\n{len(RESULTS) - bad} passed, {bad} failed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
