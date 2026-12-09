#!/usr/bin/env python3
"""Stills job tests (2026-11-26, production chat): bin/stillsjob.py writes one job file per batch for the ChatGPT desktop
app (route A). Checks: every path is an absolute Mac path that exists, the output goes to media/inbox/<key>.png, the card
text carries no internal labels or file names, a missing or unapproved master leaves that still out with a WARNING, an
end still needs its approved start still, the layout guide is left off when it is a solid block or out of date, a project
with no kit gets a card written from Studio's data, and nothing but the job file is written.

    python3 tests/test_stillsjob.py            (from the pipeline folder)

Runs on a throwaway copy under the system temp folder (bin, rules, templates, jiuweihu3 and the jiuweihu2 reference
folders the kit names; files over 2 MB are linked, never written). No paid call, no network.
"""
import ast, glob, hashlib, os, re, shutil, subprocess, sys, tempfile

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# live projects (2026-11-29): this suite matches the ChatGPT kit's masters by content, so it needs Grace's real master
# images and cannot use the frozen stand-ins in tests/fixtures/projects-2026-11-29/; files are copied, never linked
PROJ_SRC = os.path.join(SRC, "projects")
TMP = tempfile.mkdtemp(prefix="stillsjobtest-")
LGC = os.path.join(TMP, "lolitagc")
PIPE = os.path.join(LGC, "pipeline")
P = os.path.join(PIPE, "projects")
D3 = os.path.join(P, "jiuweihu3")
MAC = "/Users/graceliu/lolitagc"
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{str(detail)[:400]}]"))


def copy_tree(src, dst, skip=("room", "__pycache__", "release", "clips", "renders")):
    for root, dirs, files in os.walk(src):
        dirs[:] = [x for x in dirs if x not in skip]
        out = os.path.join(dst, os.path.relpath(root, src))
        os.makedirs(out, exist_ok=True)
        for f in files:
            a, b = os.path.join(root, f), os.path.join(out, f)
            shutil.copy2(a, b)                 # always a real copy, never a link (2026-11-29)


def run(*args):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    env.pop("LGC_MAC_ROOT", None)
    r = subprocess.run([sys.executable, "bin/stillsjob.py"] + list(args), cwd=PIPE, capture_output=True, text=True,
                       timeout=180, env=env)
    return r.returncode, r.stdout + r.stderr


def jobs():
    return sorted(glob.glob(os.path.join(D3, "structure", "stills-job-*.md")))


def clear_jobs():
    for f in jobs():
        os.remove(f)


def snapshot():
    out = {}
    for root, dirs, files in os.walk(D3):
        for f in files:
            q = os.path.join(root, f)
            if os.path.islink(q):
                out[os.path.relpath(q, D3)] = "link"
            else:
                out[os.path.relpath(q, D3)] = hashlib.md5(open(q, "rb").read()).hexdigest()
    return out


def stills(text):
    """-> [{out, refs: [(path, role)], card}] parsed back from a job file."""
    out = []
    for blk in re.split(r"^## Still \d+ of \d+\s*$", text, flags=re.M)[1:]:
        blk = blk.split("\n## ")[0]
        o = re.search(r"^Output path: (.+)$", blk, re.M).group(1).strip()
        refs = [(m.group(1), m.group(2)) for m in re.finditer(r"^\d+\. (/\S+) : (.+)$", blk, re.M)]
        card = blk.split("Card (the image to make):", 1)[1].strip()
        out.append(dict(out=o, refs=refs, card=card))
    return out


def local(mac):
    return os.path.join(LGC, mac[len(MAC):].lstrip("/")) if mac.startswith(MAC + "/") else mac


LABELS = [(r"\bS\d{1,3}\b", "shot id"), (r"\b[A-Z]\d*-\d{1,3}\b", "kit label"), (r"\.(png|jpe?g|webp|md|ya?ml)\b", "file name"),
          (r"\blocation [A-Z]\b", "location letter"), (r"\bapproved\b", "approved"), (r"\bStudio\b", "Studio"),
          (r"\b\w+_\w+\b", "id with underscore")]


def labels_in(card):
    return [n for r, n in LABELS if re.search(r, card, re.I if n == "file name" else 0)]


def edit_yaml(path, fn):
    import yaml
    y = yaml.safe_load(open(path, encoding="utf-8"))
    fn(y)
    open(path, "w", encoding="utf-8").write(yaml.safe_dump(y, allow_unicode=True, sort_keys=False))


def main():
    os.makedirs(P)
    for d in ("bin", "rules", "templates"):
        shutil.copytree(os.path.join(SRC, d), os.path.join(PIPE, d), ignore=shutil.ignore_patterns("__pycache__", "*.bak*"))
    copy_tree(os.path.join(PROJ_SRC, "jiuweihu3"), D3)
    for sub in ("official-character-references", "from-first-video"):
        copy_tree(os.path.join(PROJ_SRC, "jiuweihu2", "masters", sub), os.path.join(P, "jiuweihu2", "masters", sub))
    clear_jobs()
    for f in glob.glob(os.path.join(D3, "media", "inbox", "*")):
        os.remove(f)
    sys.path.insert(0, os.path.join(PIPE, "bin"))
    import stillsjob as J
    # The S10 job below was written for jiuweihu3 before Grace approved the couple master into project.yaml (late Nov 26).
    # The copy is pinned to that state so the "kit image that is not an approved master" note is still tested (slice 1 fix).
    pf = os.path.join(D3, "project.yaml")
    kept = [l for l in open(pf, encoding="utf-8") if "id: couple," not in l]
    open(pf, "w", encoding="utf-8").write("".join(kept))

    # ---- 1. the test job: S10 start
    before = snapshot()
    rc, out = run("jiuweihu3", "S10_start")
    js = jobs()
    check("S10_start: exit 0 and one job file", rc == 0 and len(js) == 1, out)
    if not js:
        return
    name = os.path.basename(js[0])
    check("job file is structure/stills-job-<date>-S10_start.md", re.match(r"^stills-job-\d{4}-\d{2}-\d{2}-S10_start\.md$", name), name)
    after = snapshot()
    new = sorted(set(after) - set(before))
    changed = sorted(k for k in before if before[k] != after.get(k))
    check("only the job and its request record are written", set(new) == {
        "structure/" + name, "structure/" + name + ".requests.json"} and not changed, (new, changed))
    mac_job = f"{MAC}/pipeline/projects/jiuweihu3/structure/{name}"
    check("prints the job's Mac path and the paste line", f"Job file: {mac_job}" in out and f"Open the job file {mac_job}" in out, out)
    text = open(js[0], encoding="utf-8").read()
    st = stills(text)
    check("one still in the job", len(st) == 1, len(st))
    s = st[0]
    check("output path is the project's media/inbox/S10_start.png on the Mac",
          s["out"] == f"{MAC}/pipeline/projects/jiuweihu3/media/inbox/S10_start.png", s["out"])
    check("the inbox folder exists and the output file does not yet", os.path.isdir(os.path.dirname(local(s["out"])))
          and not os.path.exists(local(s["out"])))
    allp = [p for p, _ in s["refs"]] + [s["out"]]
    check("every path is absolute and on the Mac lolitagc folder", all(p.startswith(MAC + "/") and os.path.isabs(p) for p in allp), allp)
    check("every reference image exists (Mac path mapped to this folder)", all(os.path.isfile(local(p)) for p, _ in s["refs"]),
          [p for p, _ in s["refs"] if not os.path.isfile(local(p))])
    names = [os.path.basename(p) for p, _ in s["refs"]]
    check("S10 start references: layout guide, the man full body, the woman, the location (in that order)",
          names == ["S10_view.png", "man-full-body-turnaround-16x9.png", "girl-turnaround-16x9.png", "location-riverbank-ref.png"], names)
    check("masters come from project.yaml paths (jiuweihu3/masters)", all("/jiuweihu3/masters/" in p for p, _ in s["refs"][1:]), s["refs"])
    role = dict((os.path.basename(p), r) for p, r in s["refs"])
    check("location role: look only, mirrored, ignore its sun", "location" in role["location-riverbank-ref.png"]
          and "mirrored" in role["location-riverbank-ref.png"] and "sun" in role["location-riverbank-ref.png"], role)
    check("layout guide role: positions only, copy nothing else", "layout guide" in role["S10_view.png"] and "copy nothing else" in role["S10_view.png"])
    check("no internal labels or file names in the card text", not labels_in(s["card"]) and not J.has_label(s["card"]), labels_in(s["card"]))
    check("no file names or labels in any reference role", not any(labels_in(r) for _, r in s["refs"]), [labels_in(r) for _, r in s["refs"]])
    check("S10 start is the aerial looking steeply down with no horizon (the tilt up is S10 end's)",
          "tilted steeply down" in s["card"] and "No horizon" in s["card"] and not re.search(r"tilt(s|ed)? up", s["card"]), s["card"][:300])
    check("card names camera position, who is where and facing, geography, sun side, frozen instant",
          all(w in s["card"] for w in ("Camera:", "In frame:", "Geography", "Sun:", "Frozen instant:", "toward frame right")), s["card"][:200])
    check("card ends with the style and 'Vertical 9:16, no text.'", s["card"].endswith("Vertical 9:16, no text.") and "Stylized cinematic" in s["card"])
    check("header tells ChatGPT the job (verbatim) and to change nothing else",
          J.HEADER.format(shape="9:16") in text and "Do not change, move, rename or delete any other file or folder" in text)
    look = text.split("## The fixed look", 1)[1].split("## Still 1", 1)[0] if "## The fixed look" in text else ""
    check("fixed look block once, before the stills, no stray rule lines", text.count("## The fixed look") == 1 and look and "\n---\n" not in look)
    check("fixed look: crescent moon mark and the mole under her LEFT eye, never 'red dot'",
          "crescent" in look and "LEFT eye" in look and "red dot" not in look.lower(), look[:200])
    check("fixed look: characters, sun and style suffix", all(w in look for w in ("**The woman", "**The man", "**The fox", "**The sun", "Stylized cinematic")))
    check("fixed look carries no labels or file names", not re.search(r"\.(png|jpe?g)\b|\bP\d-\d|\bS\d\d\b|\bStudio\b", look), re.findall(r"\S*\.png|P\d-\d+|S\d\d|Studio", look))
    check("the kit's chat-only lines are gone (one image per request, reply ready)", "Wait for my next message" not in text and '"ready"' not in text)
    check("couple master not in project.yaml: noted for Grace, not attached", "couple-scale-master-9x16.png, which is not an approved master" in text
          and "couple-scale" not in " ".join(p for p, _ in s["refs"]))
    check("no em dashes in the job file", chr(0x2014) not in text)

    # ---- 2. a missing or unapproved master leaves that still out, the rest go on
    pj = os.path.join(D3, "project.yaml")
    keep = open(pj, encoding="utf-8").read()
    clear_jobs()
    edit_yaml(pj, lambda y: [m.update(approved=False) for m in y["masters"] if m["id"] == "man_full"])
    rc, out = run("jiuweihu3", "S02_start,S10_start")
    t = open(jobs()[0], encoding="utf-8").read() if jobs() else ""
    outs = [x["out"] for x in stills(t)]
    check("unapproved master: S10_start left out with a WARNING, S02_start still in the job",
          rc == 0 and len(outs) == 1 and outs[0].endswith("/S02_start.png") and "WARNING S10_start: master man_full is not approved" in t, (out, outs))
    check("the WARNING is in the section ChatGPT skips, and in the command output",
          t.index("WARNING S10_start") > t.index("## For Grace (ChatGPT: ignore this section)") and "WARNING S10_start" in out)
    open(pj, "w", encoding="utf-8").write(keep)
    clear_jobs()
    edit_yaml(pj, lambda y: [m.update(file="masters/gone.png") for m in y["masters"] if m["id"] == "girl"])
    rc, out = run("jiuweihu3", "S10_start")
    check("missing master file: nothing to do, exit 1, no job written", rc == 1 and not jobs() and "master girl file masters/gone.png not found" in out, out)
    open(pj, "w", encoding="utf-8").write(keep)

    # ---- 3. end stills (approvals set here, so the test does not depend on what Grace has approved today)
    clear_jobs()
    rv = os.path.join(D3, "review.yaml")
    keep_rv = open(rv, encoding="utf-8").read() if os.path.exists(rv) else None

    def approvals(y):
        y = y if isinstance(y, dict) else {}
        y.setdefault("_", {})
        y["_"].setdefault("S04", {})["keeper_still"] = "S04_start_gpt1.png"
        y["_"].setdefault("S10", {}).pop("keeper_still", None)
        return y
    import yaml
    open(rv, "w", encoding="utf-8").write(yaml.safe_dump(approvals(yaml.safe_load(keep_rv or "") or {}), allow_unicode=True, sort_keys=False))
    rc, out = run("jiuweihu3", "S10_end,S04_end")
    t = open(jobs()[0], encoding="utf-8").read() if jobs() else ""
    st = stills(t)
    check("end still with no approved start: left out with a WARNING", "WARNING S10_end: the start still of this shot is not approved yet" in t, out)
    check("end still: the approved start still is the first reference, 'match this exactly except'",
          len(st) == 1 and st[0]["refs"][0][0].endswith("/media/stills/S04_start_gpt1.png") and "match this exactly" in st[0]["refs"][0][1]
          and "except" in st[0]["refs"][0][1], st)
    check("end still: no layout guide", st and not any("_view.png" in p for p, _ in st[0]["refs"]))
    check("end still card has no labels", st and not labels_in(st[0]["card"]), st and labels_in(st[0]["card"]))
    if keep_rv is None:
        os.remove(rv)
    else:
        open(rv, "w", encoding="utf-8").write(keep_rv)

    # ---- 4. an inbox file of the same name is never overwritten
    clear_jobs()
    ib = os.path.join(D3, "media", "inbox", "S02_start.png")
    open(ib, "wb").write(b"x")
    rc, out = run("jiuweihu3", "S02_start")
    check("inbox already has the file: still left out, nothing written", rc == 1 and not jobs() and "already has S02_start.png" in out, out)
    os.remove(ib)

    # ---- 5. layout guide: solid block, readable, out of date
    import lgc
    lgc.PROJ = P
    d, p, shots, _, _, media = lgc.load("jiuweihu3")
    sh = {x["id"]: x for x in shots}
    vd = os.path.join(media, "qc", "blocking")
    ok1, why1 = J.guide_check(d, sh["S01"], os.path.join(vd, "S01_view.png"))
    check("S01 guide (85mm slab) is refused as a solid block", not ok1 and "solid block" in why1, why1)
    ok10, why10 = J.guide_check(d, sh["S10"], os.path.join(vd, "S10_view.png"))
    check("S10 guide is readable and current", ok10, why10)
    ok9, why9 = J.guide_check(d, sh["S09"], os.path.join(vd, "S09_view.png"))
    check("S09 guide (two large blocks, heads in frame) is still readable", ok9, why9)
    ok8, why8 = J.guide_check(d, sh["S08"], os.path.join(vd, "S08_view.png"))
    check("S08 guide (fur blur touching the top corner) is still readable", ok8, why8)
    sy = os.path.join(D3, "scenes.yaml")
    keep_s = open(sy, encoding="utf-8").read()
    edit_yaml(sy, lambda y: y["scenes"][0]["cameras"]["c10_aerial"].update(at=[4.0, -16.0]))
    clear_jobs()
    rc, out = run("jiuweihu3", "S10_start")
    t = open(jobs()[0], encoding="utf-8").read() if jobs() else ""
    st = stills(t)
    check("blocking moved since the guide was drawn: guide not attached, NOTE says out of date",
          st and not any("_view.png" in p_ for p_, _ in st[0]["refs"]) and "out of date" in t, out)
    check("without the guide the card says nothing about a layout guide", st and "layout guide" not in st[0]["card"], st and st[0]["card"][:300])
    open(sy, "w", encoding="utf-8").write(keep_s)

    # ---- 6. a project with no kit: the card is written from Studio's own data
    kits = glob.glob(os.path.join(D3, "source", "*chatgpt-kit*.md"))
    for k in kits:
        os.rename(k, k + ".off")
    clear_jobs()
    rc, out = run("jiuweihu3", "S03_start")
    t = open(jobs()[0], encoding="utf-8").read() if jobs() else ""
    st = stills(t)
    c = st[0]["card"] if st else ""
    check("no kit: S03_start still written", rc == 0 and len(st) == 1, out)
    check("no kit: card has camera, in frame, geography, sun on the left, no labels",
          all(w in c for w in ("Camera:", "In frame:", "Geography in this frame:", "Sun:", "out of frame to the left")) and not labels_in(c), (labels_in(c), c[:500]))
    check("no kit: S03 references are every master the shot needs (woman, man, location) plus the guide",
          st and sorted(os.path.basename(p_) for p_, _ in st[0]["refs"]) == sorted(["S03_view.png", "girl-turnaround-16x9.png",
                                                                                    "man-upper-body-turnaround-16x9.png", "location-riverbank-ref.png"]),
          st and [os.path.basename(p_) for p_, _ in st[0]["refs"]])
    check("no kit: fixed look still has the signatures and the style", "crescent" in t and "Stylized cinematic" in t)
    for k in kits:
        os.rename(k + ".off", k)

    # ---- 7. unit checks and code rules
    check("plain() drops a label sentence and a parenthesis with a file name",
          J.plain("Shot P3-10 start. The shoal (see S10_view.png) from above.") == "The shoal from above.", J.plain("Shot P3-10 start. The shoal (see S10_view.png) from above."))
    check("plain() keeps words like him and hit (marks with plain names are not labels)",
          J.plain("He holds him after the hit.", ["S10", "her_kneel"]) == "He holds him after the hit.")
    check("to_mac / to_local round trip", J.to_local(J.to_mac(os.path.join(D3, "shots.yaml"))) == os.path.join(D3, "shots.yaml")
          and J.to_mac(os.path.join(D3, "shots.yaml")) == f"{MAC}/pipeline/projects/jiuweihu3/shots.yaml")
    check("a bad key is refused", J.build_still(dict(d=d, p=p, P={}, shots=shots, media=media, kit=None, by_md5={}, shot_ids=[], roles={}), "S10")[1])
    for f in ("bin/stillsjob.py", "tests/test_stillsjob.py"):
        src = open(os.path.join(SRC, f), encoding="utf-8").read()
        try:
            ast.parse(src, feature_version=(3, 9))
            ok = True
        except SyntaxError as e:
            ok = e
        check(f"{f}: Python 3.9 grammar", ok is True, ok)
        check(f"{f}: no em dashes", chr(0x2014) not in src)


if __name__ == "__main__":
    try:
        main()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    print(f"\n{sum(RESULTS)} passed, {len(RESULTS) - sum(RESULTS)} failed")
    sys.exit(0 if RESULTS and all(RESULTS) else 1)
