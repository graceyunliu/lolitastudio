#!/usr/bin/env python3
"""Auto-fix tests (2026-11-28): after a stills check, FIX stills go to Atlas as an edit with the check's fix line, REDO
stills are made again, the new stills are checked again, at most 2 rounds per shot and at most $1.00 a run, inside the
project budget. Never OpenAI direct, never an approval, never shots.yaml.

    python3 tests/test_autofix.py            (from the pipeline folder)

A stand-in claude (writes check files with an autofix block) and a stand-in Atlas server on 127.0.0.1 (uploads,
generateImage, prediction, image download). No real Claude call, no real Atlas call, no network. Runs on a throwaway
copy under the system temp folder (pipeline code and a copy of jiuweihu4 with its approvals taken out); stills, inbox
images and masters are real copies, never links, so nothing in the real project can change.
"""
import csv, hashlib, json, os, re, shutil, stat, subprocess, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix="autofixtest-")
PIPE = os.path.join(TMP, "pipeline")
PID = "jiuweihu4"
RESULTS = []
PNG = __import__("base64").b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFBQIAX8jx0gAAAABJRU5ErkJggg==")

FAKE = r'''#!/usr/bin/env python3
"""Stand-in claude for auto-fix: a check file whose verdicts come from FAKE_AF_PLAN ({"S01 start": "FIX", ...};
"!" = stays FIX after fixes, "?" = needs Grace). Only the newest still of each shot and kind gets the plan's verdict;
a still Studio made (_fix or _c<n> in its name) is KEEP unless "!"."""
import json, os, re, sys
brief = sys.stdin.read()
cnt, lim = os.environ.get("FAKE_CALL_COUNT"), os.environ.get("FAKE_LIMIT_CALL")
if cnt and lim:      # AGE-443: the Nth call of the test hits the Claude plan limit
    n = (int(open(cnt).read() or 0) if os.path.exists(cnt) else 0) + 1
    open(cnt, "w").write(str(n))
    if n == int(lim):
        print(json.dumps({"type": "result", "subtype": "error", "is_error": True,
                          "result": "You've hit your usage limit \u00b7 resets 6:20pm (America/New_York)"}))
        sys.exit(0)
log = os.environ.get("FAKE_SC_LOG")
if log:
    with open(log, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"brief": brief}) + "\n")
plan = json.loads(os.environ.get("FAKE_AF_PLAN") or "{}")
ref = os.environ.get("FAKE_AF_REF") or ""
rows, lines = [], []
for sid, block in re.findall(r"^### (\S+)\n\nStills to judge:\n((?:- `[^`]+`\n)+)", brief, re.M):
    files = re.findall(r"`([^`]+)`", block)
    newest = {}
    for f in files:
        k = "end" if re.search(r"_end[_.\-]", os.path.basename(f)) else "start"
        newest[k] = f
    for f in files:
        name = os.path.basename(f).rsplit(".", 1)[0]
        k = "end" if re.search(r"_end[_.\-]", name + ".") else "start"
        p = plan.get(f"{sid} {k}", "KEEP")
        made = "_fix" in name or re.search(r"_c\d+$", name)
        v = p.rstrip("!?")
        if made and not p.endswith("!"):
            v = "KEEP"
        if newest.get(k) != f and not made:
            v = "KEEP"
        rows.append(f"| {sid} | {os.path.basename(f)} | 9:16 | ok | ok | ok | ok | **{v}** |")
        if v == "FIX":
            att = f + ("; " + ref if ref and sid == "S04" else "; masters/not-there.png")
            lines.append(f"{sid} {k} | FIX | {'needs Grace' if p.endswith('?') else 'auto'} | {att} | Edit this image: keep everything, fix the {k} of {sid}, vertical 9:16, no text.")
        elif v == "REDO":
            lines.append(f"{sid} {k} | REDO | {'needs Grace' if p.endswith('?') else 'auto'} | - | {'the tree is a design choice' if p.endswith('?') else 'wrong camera height for ' + sid}")
md = ("# Stills check: test (2026-11-28)\n\nChecked by the stand-in. Nothing was changed or approved.\n\n## Verdicts\n\n"
      "| Shot | Still | Shape | Who | Direction | Identity | Joins | Verdict |\n|---|---|---|---|---|---|---|---|\n"
      + "\n".join(rows) + "\n\n```autofix\n" + "\n".join(lines) + "\n```\n\n## Notes\n\n- test\n")
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": md}))
'''


class Atlas(BaseHTTPRequestHandler):
    calls = []
    n = [0]

    def log_message(self, *a):
        pass

    def _js(self, obj):
        b = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_POST(self):
        ln = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(ln) if ln else b""
        port = self.server.server_address[1]
        if self.path.startswith("/openai"):
            Atlas.calls.append({"path": self.path})
            return self._js({"error": "OpenAI must not be called by auto-fix"})
        if self.path.endswith("/uploadMedia"):
            m = re.search(rb'filename="([^"]+)"', body)
            Atlas.calls.append({"path": "upload", "file": m.group(1).decode() if m else ""})
            Atlas.n[0] += 1
            return self._js({"url": f"http://127.0.0.1:{port}/u/{Atlas.n[0]}"})
        if self.path.endswith("/generateImage"):
            js = json.loads(body or b"{}")
            Atlas.n[0] += 1
            Atlas.calls.append({"path": "generate", "model": js.get("model"), "images": js.get("images"), "prompt": js.get("prompt"),
                                "auth": self.headers.get("Authorization")})
            return self._js({"data": {"id": f"pred{Atlas.n[0]}"}})
        self._js({})

    def do_GET(self):
        port = self.server.server_address[1]
        if "/prediction/" in self.path:
            pid = self.path.rsplit("/", 1)[1]
            return self._js({"data": {"status": "completed", "outputs": [f"http://127.0.0.1:{port}/img/{pid}.png"]}})
        if self.path.startswith("/img/"):
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(PNG)))
            self.end_headers()
            self.wfile.write(PNG)
            return
        self._js({})


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{str(detail)[:700]}]"))


def copy_project(pid):
    # frozen copy (2026-11-29): tests read tests/fixtures/projects-2026-11-29/ (tests/fixtures/make_frozen.py), not Grace's
    # live projects, which move on while she works; LGC_TESTS_LIVE=1 reads the live ones
    src = os.path.join(SRC, "projects", pid) if os.environ.get("LGC_TESTS_LIVE") == "1" else os.path.join(SRC, "tests", "fixtures", "projects-2026-11-29", pid)
    dst = os.path.join(PIPE, "projects", pid)
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    for root, dirs, files in os.walk(src):
        dirs[:] = [x for x in dirs if x not in ("room", "__pycache__", "clips", "renders", "release", "chatgpt-set")]
        out = os.path.join(dst, os.path.relpath(root, src))
        os.makedirs(out, exist_ok=True)
        for f in files:
            shutil.copy2(os.path.join(root, f), os.path.join(out, f))      # real copies only: nothing links to the project
    d = dst
    aside = os.path.join(TMP, "aside", str(time.time()))
    os.makedirs(aside, exist_ok=True)
    for sub in ("structure", os.path.join("media", "inbox")):
        sd = os.path.join(d, sub)
        for f in os.listdir(sd) if os.path.isdir(sd) else []:
            if sub != "structure" or f.startswith(("stills-check", "stills-job", "autofix")):
                shutil.move(os.path.join(sd, f), os.path.join(aside, f))
    import yaml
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
    R = list(csv.reader(open(tf, encoding="utf-8")))
    h = R[0]
    ki, ti = h.index("keeper"), h.index("type")
    out = [h] + [r for r in R[1:] if len(r) > ti and r[ti] != "video"]
    for r in out[1:]:
        if r[ti] == "still":
            r[ki] = "candidate"
    with open(tf, "w", encoding="utf-8", newline="") as fh:
        csv.writer(fh).writerows(out)
    t0 = time.time() - 3600
    for root, _, files in os.walk(os.path.join(d, "media", "stills")):
        for f in files:
            os.utime(os.path.join(root, f), (t0, t0))
    jf = os.path.join(d, "jobs.jsonl")
    open(jf, "w").close()
    # Test data (2026-11-28 02:30): the real jiuweihu4 shots became start only at 02:20 (Grace: Dreamina gets the start
    # frame and the masters, no end frame). These tests are about end stills too, so the copy keeps an end in the plan
    # for S04 (its own end still) and S11 (made from S09's). Only the copy changes.
    import re as _re
    sf = os.path.join(d, "shots.yaml")
    y = open(sf, encoding="utf-8").read()
    for sid, txt in (("S04", "S04_end.png: the same two by the lit lanterns, the ember glowing in his open hand"),
                     ("S11", "S11_end.png: made from the S09 end still: high and wide, the pair tiny under the same tree")):
        if f"- id: {sid}" in y:
            i = y.index(f"- id: {sid}")
            j = y.find("\n- id:", i + 5)
            blk = y[i:j if j > 0 else len(y)]
            new = _re.sub(r"^  end_frame:.*$", "  end_frame: " + json.dumps(txt), blk, flags=_re.M)
            y = y[:i] + new + (y[j:] if j > 0 else "")
    open(sf, "w", encoding="utf-8").write(y)


def set_settings(**kw):
    import yaml
    f = os.path.join(PIPE, "team", "settings.yaml")
    st = yaml.safe_load(open(f, encoding="utf-8")) or {}
    st.setdefault("autofix", {}).update(kw)
    yaml.safe_dump(st, open(f, "w", encoding="utf-8"), allow_unicode=True, sort_keys=False)


def set_env(port, atlas=True):
    with open(os.path.join(PIPE, ".env"), "w") as fh:
        if atlas:
            fh.write("ATLASCLOUD_API_KEY=test-atlas-key\n")
        fh.write(f"OPENAI_API_KEY=sk-test-openai\nOPENAI_BASE_URL=http://127.0.0.1:{port}/openai\n")


def set_cap(v):
    import yaml
    f = os.path.join(PIPE, "projects", PID, "project.yaml")
    s = open(f, encoding="utf-8").read()
    s2 = re.sub(r"(budget_cap_usd:\s*)[^\s#]+", lambda m: m.group(1) + str(v), s, count=1)
    open(f, "w", encoding="utf-8").write(s2)
    return yaml.safe_load(s2)["project"]["budget_cap_usd"]


def md5(f):
    return hashlib.md5(open(f, "rb").read()).hexdigest() if os.path.exists(f) else None


def setup():
    os.makedirs(os.path.join(PIPE, "projects"))
    for d in ("bin", "rules", "templates", "team", "universes"):
        if os.path.isdir(os.path.join(SRC, d)):
            shutil.copytree(os.path.join(SRC, d), os.path.join(PIPE, d), ignore=shutil.ignore_patterns("__pycache__", "*.bak*", "usage.jsonl", "setup.json"))
    copy_project(PID)
    fake = os.path.join(TMP, "fake_claude_af.py")
    open(fake, "w").write(FAKE)
    os.chmod(fake, os.stat(fake).st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)
    os.environ["LGC_CLAUDE"] = fake
    os.environ["FAKE_SC_LOG"] = os.path.join(TMP, "calls.jsonl")
    os.environ["LGC_ATLAS_POLL_S"] = "0.02"
    for k in ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy", "ALL_PROXY", "all_proxy"):
        os.environ.pop(k, None)
    os.environ["NO_PROXY"] = os.environ["no_proxy"] = "127.0.0.1,localhost"
    sys.path.insert(0, os.path.join(PIPE, "bin"))


def gens():
    return [c for c in Atlas.calls if c["path"] == "generate"]


def main():
    setup()
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Atlas)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    os.environ["LGC_ATLAS_BASE_URL"] = f"http://127.0.0.1:{port}"
    set_env(port)
    import lgc, room, ui, images
    import autofix as A
    import stillscheck as SC
    room.setup_status = lambda max_age=1800: {"ok": True, "msg": "Claude ready (test)"}
    d = os.path.join(PIPE, "projects", PID)
    st_dir = os.path.join(d, "media", "stills")
    check("test copy: no still, inbox image or master is a link to the real project",
          not any(os.path.islink(os.path.join(r, f)) for r, _, fs in os.walk(d) for f in fs))

    # ---- parse, config, the window line
    md = "x\n```autofix\nS01 end | FIX | auto | media/stills/S01_end_gpt1.png; masters/a.png | Edit this image: keep it, vertical 9:16, no text.\n" \
         "S03 start | REDO | auto | - | wrong camera height\nS11 end | REDO | needs Grace | - | the tree is a design choice\nnot a line\n```\n"
    L = A.parse(md)
    check("parse: three lines, fields read", [(x["shot"], x["which"], x["verdict"], x["mode"]) for x in L]
          == [("S01", "end", "FIX", "auto"), ("S03", "start", "REDO", "auto"), ("S11", "end", "REDO", "grace")], L)
    check("parse: the FIX line's still comes first, then its references", L[0]["attach"] == ["media/stills/S01_end_gpt1.png", "masters/a.png"]
          and L[0]["text"].startswith("Edit this image:") and L[1]["attach"] == [], L[0])
    check("parse: a ~~~ fence works too", len(A.parse(md.replace("```autofix", "~~~autofix").replace("```\n", "~~~\n"))) == 3)
    c = A.config({})
    check("config: $1.00 a run, 2 rounds, atlas_flare at $0.044", c["max_usd"] == 1.0 and c["rounds"] == 2 and c["still_model"] == "atlas_flare"
          and abs(c["each"] - 0.044) < 1e-9, c)
    check("window line: 'Auto-fix: up to $1.00 via Atlas ($0.044 a still), 2 rounds'",
          A.window_line(c) == "Auto-fix: up to $1.00 via Atlas ($0.044 a still), 2 rounds", A.window_line(c))
    set_settings(still_model="openai_flare")
    check("config: OpenAI in the settings is refused; auto-fix stays on Atlas", A.config({})["still_model"] == "atlas_flare")
    check("config: only a project's own autofix_still_model picks another model",
          A.config({"project": {"autofix_still_model": "openai_flare"}})["still_model"] == "openai_flare")
    check("config: a project whose stills come from OpenAI direct fixes them there too (Grace, Dec 7)",
          A.config({"project": {"still_model": "openai_flare"}})["still_model"] == "openai_flare")
    set_settings(still_model="atlas_flare")

    # ---- a full run: check, two rounds of auto-fix, a stuck shot, a design question for Grace
    plan = {"S01 start": "FIX", "S04 start": "FIX", "S04 end": "FIX", "S05 start": "REDO", "S06 start": "FIX!", "S11 end": "REDO?"}
    masters = [m["file"] for m in (lgc.load(PID)[1].get("masters") or []) if isinstance(m, dict) and m.get("approved") and m.get("file")]
    os.environ["FAKE_AF_PLAN"] = json.dumps(plan)
    os.environ["FAKE_AF_REF"] = masters[0] if masters else ""
    rv0, sh0 = md5(os.path.join(d, "review.yaml")), md5(os.path.join(d, "shots.yaml"))
    takes0 = len(list(csv.reader(open(os.path.join(d, "takes.csv"), encoding="utf-8"))))
    S0 = ui.stills_check_plan(PID)
    check("window: the auto-fix line, no note (key set, budget left)", S0["autofix"]["line"] == "Auto-fix: up to $1.00 via Atlas ($0.044 a still), 2 rounds"
          and not S0["autofix"]["note"] and S0["autofix"]["paused"] is None, S0.get("autofix"))
    log = []
    ok, msg, spent = SC.run_autofix(PID, log=log.append)
    G = gens()
    check("run: ok; 6 stills sent to Atlas (4 in round 1, 2 in round 2), $0.26", ok and len(G) == 6 and abs(spent - 0.264) < 1e-6, (msg, len(G), spent, log[-8:]))
    check("run: every request is GPT Image 2.5 on Atlas with the Atlas key", all(g["model"] == images.IMG_MODEL and g["auth"] == "Bearer test-atlas-key" for g in G), G[:1])
    check("run: OpenAI was never called", not any(c_["path"].startswith("/openai") for c_ in Atlas.calls))
    up = [c_["file"] for c_ in Atlas.calls if c_["path"] == "upload"]
    check("run: the S01 fix uploads only S01_start_gpt1.png (a missing reference is dropped)", "S01_start_gpt1.png" in up, up[:12])
    i4 = up.index("S04_start_gpt2.png") if "S04_start_gpt2.png" in up else -1
    check("run: the S04 start fix uploads the still first, then the check's reference", i4 >= 0 and masters and up[i4 + 1] == os.path.basename(masters[0]), up)
    fx = [g for g in G if "Edit this image" in (g["prompt"] or "")]
    check("run: FIX requests carry the check's fix line", len(fx) == 5 and all("Edit the first attached image" in g["prompt"] or "S04" not in g["prompt"] for g in fx), [g["prompt"][:120] for g in fx])
    rd = [g for g in G if "Edit this image" not in (g["prompt"] or "")]
    check("run: the REDO is a fresh still from the card (masters attached, not an edit)", len(rd) == 1 and len(rd[0]["images"] or []) >= 1, rd)
    st = A.load_state(d)
    S_ = st["shots"]
    check("state: S01, S04, S05 fixed", all(S_.get(k, {}).get("state") == "fixed" for k in ("S01", "S04", "S05")), S_)
    check("state: S06 stuck after 2 tries, with the check's reason", S_.get("S06", {}).get("state") == "stuck" and S_["S06"].get("round") == 2
          and "Edit this image" in (S_["S06"].get("reason") or ""), S_.get("S06"))
    check("state: S11 (needs Grace) was never sent; it waits for Grace with the reason", S_.get("S11", {}).get("state") == "grace"
          and "design choice" in S_["S11"].get("reason", "") and not any("S11" in (g["prompt"] or "") for g in G), S_.get("S11"))
    check("state: the run is done, $0.26 spent", st["run"]["state"] == "done" and abs(st["run"]["spent"] - 0.264) < 1e-6, st["run"])
    check("message: fixed, stuck after 2 tries, for you, nothing approved",
          "stuck after 2 tries: S06" in msg and "for you: S11" in msg and "Nothing was approved" in msg and "$0.26" in msg, msg)
    check("S04 end waited for the fixed start, then was fixed in round 2", any("S04 end waits for the fixed start" in l for l in log)
          and os.path.exists(os.path.join(st_dir, "S04_end_gpt2_fix_c1.png")), [l for l in log if "S04" in l])
    T = list(csv.DictReader(open(os.path.join(d, "takes.csv"), encoding="utf-8")))
    new = T[takes0 - 1:]
    check("takes.csv: 6 new still rows on Atlas at $0.044, none a keeper", len(new) == 6 and all(r["tool"] == "atlas" and abs(float(r["cost_usd"]) - 0.044) < 1e-9
          and r["keeper"] == "candidate" for r in new), [(r["file"], r["tool"], r["cost_usd"], r["keeper"]) for r in new])
    J = [json.loads(l) for l in open(os.path.join(d, "jobs.jsonl"), encoding="utf-8") if l.strip()]
    check("jobs.jsonl: 6 auto-fix still lines with their round", len([j for j in J if j.get("autofix")]) == 6 and {j["autofix"]["round"] for j in J} == {1, 2}, J[:2])
    check("budget: the 6 stills count against the project", abs(lgc.spend(lgc.load(PID)[4]) - 0.264) < 1e-6, lgc.spend(lgc.load(PID)[4]))
    check("nothing approved, shots.yaml untouched", md5(os.path.join(d, "review.yaml")) == rv0 and md5(os.path.join(d, "shots.yaml")) == sh0)
    checks = sorted(f for f in os.listdir(os.path.join(d, "structure")) if f.startswith("stills-check") and f.endswith(".md"))   # each has its .stills.json manifest too
    check("three check files: the first, and one per round (never overwritten)", len(checks) == 3, checks)
    br = [json.loads(l)["brief"] for l in open(os.environ["FAKE_SC_LOG"], encoding="utf-8")]
    check("re-checks list only the new stills (and S04's waiting end)", "S04_end_gpt2.png" in br[1] and "S01_start_gpt1_fix_c1.png" in br[1]
          and "S03_start" not in br[1] and "S04_end_gpt2_fix_c1.png" in br[2] and "S01" not in br[2].split("## Shots to check")[1], br[1][-900:])
    S = ui.state(PID)
    by = {s["id"]: s for s in S["shots"]}
    check("Studio sends autofix per shot: S06 stuck, S11 grace, S01 nothing", (by["S06"]["autofix"] or {}).get("state") == "stuck"
          and (by["S11"]["autofix"] or {}).get("state") == "grace" and by["S01"]["autofix"] is None, {k: by[k]["autofix"] for k in ("S01", "S06", "S11")})
    html = open(os.path.join(PIPE, "bin", "ui.html"), encoding="utf-8").read()
    lib = re.search(r"// <slice1-pure>.*?// </slice1-pure>", html, re.S).group(0)
    if shutil.which("node"):
        js = lib + """
const S=JSON.parse(require('fs').readFileSync(process.argv[1],'utf8'));const o={};
for(const id of ["S06","S11","S01"]){const s=S.shots.find(x=>x.id===id);o[id]=drawerStep(s,S,null)}
const s6=S.shots.find(x=>x.id==="S06");o.run=drawerStep(Object.assign({},s6,{autofix:{state:"running",round:1,rounds:2}}),S,null);
o.pause=drawerStep(Object.assign({},s6,{autofix:{state:"paused",spent:0.088,rounds:2}}),S,null);
console.log(JSON.stringify(o));"""
        jf = os.path.join(TMP, "s.json")
        json.dump(S, open(jf, "w"), default=str)
        r = subprocess.run(["node", "-e", js, jf], capture_output=True, text=True, timeout=60)
        o = json.loads(r.stdout.strip().splitlines()[-1]) if r.returncode == 0 else {}
        check("drawer: 'Stuck after 2 tries: <reason>' with ChatGPT as the action", o.get("S06", {}).get("text", "").startswith("Stuck after 2 tries: Edit this image")
              and o["S06"]["gpt"] == "main", o.get("S06") or r.stderr[:400])
        check("drawer: S11 'Needs you: the tree is a design choice'", o.get("S11", {}).get("text") == "Needs you: the tree is a design choice", o.get("S11"))
        check("drawer: 'Auto-fixing (round 1 of 2)' while it runs", o.get("run", {}).get("text", "").startswith("Auto-fixing (round 1 of 2)"), o.get("run"))
        check("drawer: 'Auto-fix paused at $0.09: approve more?'", o.get("pause", {}).get("text", "").startswith("Auto-fix paused at $0.09: approve more?"), o.get("pause"))
        check("drawer: a fixed shot is back to the normal steps", o.get("S01", {}).get("key") in ("pick", "check"), o.get("S01"))
    # Grace makes her own S06 start: the stuck line goes away
    nf = os.path.join(st_dir, "S06_start_gpt8.png")
    open(nf, "wb").write(PNG)
    os.utime(nf, (time.time() + 5, time.time() + 5))
    S = ui.state(PID)
    check("a still Grace makes after the stuck line clears it", next(s for s in S["shots"] if s["id"] == "S06")["autofix"] is None)

    # ---- paused at the run's limit, then "approve more"
    copy_project(PID)
    Atlas.calls.clear()
    set_settings(max_usd=0.10)
    ok, msg, spent = SC.run_autofix(PID, log=None)
    check("limit $0.10: two stills, then 'Auto-fix paused at $0.09: approve more?'", len(gens()) == 2 and "Auto-fix paused at $0.09: approve more?" in msg, (len(gens()), msg))
    P = ui.stills_check_plan(PID)
    check("window: the paused run is offered ('approve more')", P["autofix"]["paused"] and "Auto-fix paused at $0.09" in P["autofix"]["paused"]["msg"], P["autofix"])
    S = ui.state(PID)
    pz = [s["id"] for s in S["shots"] if (s["autofix"] or {}).get("state") == "paused"]
    check("drawer data: the shots not sent yet say paused", len(pz) >= 1, [(s["id"], s["autofix"]) for s in S["shots"]])
    set_settings(max_usd=1.0)
    ok, msg, spent = SC.run_autofix(PID, cont=True)
    check("approve more: the paused run carries on and finishes", ok and "Auto-fix done" in msg and A.load_state(d)["run"]["state"] == "done", msg)
    check("approve more: every planned fix went out once in all (6 stills, no repeats beyond the rounds)", len(gens()) == 6, len(gens()))
    check("approve more: S06 still stuck after 2 tries, S11 still for Grace", A.load_state(d)["shots"].get("S06", {}).get("state") == "stuck"
          and A.load_state(d)["shots"].get("S11", {}).get("state") == "grace", A.load_state(d)["shots"])

    # ---- AGE-443: the Claude plan limit hits while the new stills are checked again
    copy_project(PID)
    Atlas.calls.clear()
    set_settings(max_usd=1.0)
    cnt = os.path.join(TMP, "limit-calls.txt")
    open(cnt, "w").write("0")
    os.environ["FAKE_CALL_COUNT"], os.environ["FAKE_LIMIT_CALL"] = cnt, "2"       # call 1 is the check, call 2 the re-check
    ok, msg, spent = SC.run_autofix(PID, log=None)
    run = A.load_state(d)["run"]
    check("limit during the re-check: the run pauses, it does not fail, and the stills it made are kept",
          ok and run["state"] == "paused" and run.get("limit") and len(gens()) == 4 and abs(spent - 4 * 0.044) < 1e-6, (ok, msg, run, len(gens())))
    check("limit: the message says when it resets and that the new stills are not checked yet",
          "it resets about 6:20 pm" in msg and "made but not checked yet" in msg, msg)
    info = A.paused_info(d)
    check("limit: paused_info marks it as a limit pause, with the run's cap and what it spent", info and info["limit"] and info["max"] == 1.0
          and abs(info["spent"] - 4 * 0.044) < 1e-6, info)
    held = {k: v for k, v in A.load_state(d)["shots"].items() if v.get("state") == "paused" and v.get("limit")}
    check("limit: every shot whose new still waits is marked paused, with the limit as the reason", set(held) == {"S01", "S04", "S05", "S06"}
          and all("usage limit" in v["reason"] for v in held.values()), held)
    S = ui.state(PID)
    by = {s["id"]: s for s in S["shots"]}
    check("limit: the shot data tells the drawer it is a limit pause", (by["S01"]["autofix"] or {}).get("limit") is True
          and (by["S01"]["autofix"] or {}).get("state") == "paused", by["S01"]["autofix"])
    P = ui.stills_check_plan(PID)
    check("limit: the window offers the paused run as a limit pause", P["autofix"]["paused"] and P["autofix"]["paused"]["limit"], P["autofix"])
    ok2, msg2, spent2 = SC.run_autofix(PID, cont=True, allowance=1.0 - spent, log=None)
    st2 = A.load_state(d)
    check("limit, after the reset: the waiting stills are checked, then the run finishes", ok2 and st2["run"]["state"] == "done" and not st2["run"].get("limit"), (msg2, st2["run"]))
    check("limit, after the reset: no fix is sent twice (6 stills in all, the same as a run with no limit)", len(gens()) == 6, len(gens()))
    s2 = st2["shots"]
    check("limit, after the reset: S01, S05 fixed; S06 stuck after 2 tries; S11 still for Grace",
          s2.get("S01", {}).get("state") == "fixed" and s2.get("S05", {}).get("state") == "fixed" and s2.get("S06", {}).get("state") == "stuck"
          and s2.get("S11", {}).get("state") == "grace", s2)
    # a limit that has not lifted yet: the run stays paused, with the new stills still kept
    copy_project(PID)
    Atlas.calls.clear()
    open(cnt, "w").write("0")
    os.environ["FAKE_LIMIT_CALL"] = "2"
    SC.run_autofix(PID, log=None)
    open(cnt, "w").write("1")                                                      # the next call is the 2nd again: still limited
    ok3, msg3, _ = SC.run_autofix(PID, cont=True, allowance=0.8, log=None)
    check("limit still on at the second try: still paused, nothing re-sent", ok3 and A.load_state(d)["run"]["state"] == "paused"
          and A.load_state(d)["run"].get("limit") and len(gens()) == 4, (msg3, len(gens())))
    # the button: Studio's own "Check the new stills" route carries the run on with what is left of its cap
    copy_project(PID)
    Atlas.calls.clear()
    open(cnt, "w").write("0")
    os.environ["FAKE_LIMIT_CALL"] = "2"
    SC.run_autofix(PID, log=None)
    r = ui.autofix_continue(PID, {})
    for _ in range(600):
        if not any(t_.get("pid") == PID and t_.get("kind") == "stillscheck" and t_["state"] == "running" for t_ in ui.TASKS):
            break
        time.sleep(0.1)
    check("limit: the window's button route checks the waiting stills and says what is left of the run's cap",
          r.get("ok") and "left of this run" in r.get("msg", "") and "Claude checks the new stills" in r["msg"], r)
    check("limit: after the button the run is done and nothing was re-sent", A.load_state(d)["run"]["state"] == "done" and len(gens()) == 6, (A.load_state(d)["run"], len(gens())))
    # the first check hits the limit: a plain stop that says when, and the stills stay to check
    copy_project(PID)
    open(cnt, "w").write("0")
    os.environ["FAKE_LIMIT_CALL"] = "1"
    ok4, msg4, _ = SC.run_autofix(PID, log=None)
    ctx4, items4 = SC.due(PID)
    check("limit on the first check: stops, says when it resets, and the stills stay marked to check",
          not ok4 and "it resets about 6:20 pm" in msg4 and "stay marked to check" in msg4 and items4, (msg4, len(items4 or [])))
    os.environ.pop("FAKE_LIMIT_CALL", None)
    os.environ.pop("FAKE_CALL_COUNT", None)

    # ---- a free project ($0 cap): no still goes out
    copy_project(PID)
    Atlas.calls.clear()
    set_cap(0)
    ok, msg, spent = SC.run_autofix(PID)
    check("free project: paused before the first still, nothing sent", not gens() and "no budget for paid stills" in msg and spent == 0, msg)
    check("window: the note says so", "no budget for paid stills" in ui.stills_check_plan(PID)["autofix"]["note"])
    # ---- the project budget nearly spent
    copy_project(PID)
    with open(os.path.join(d, "takes.csv"), "a", encoding="utf-8", newline="") as fh:
        csv.writer(fh).writerow(["2026-11-28", "S01", "video", "dreamina", "x", "x", "9.95", "", "yes", "", "S01_v1_x.mp4", ""])
    set_cap(10)
    Atlas.calls.clear()
    ok, msg, spent = SC.run_autofix(PID)
    check("budget left $0.05: one still, then 'The project budget has $0.01 left'", len(gens()) == 1 and "The project budget has $0.01 left" in msg, (len(gens()), msg))

    # ---- no Atlas key: the check runs, nothing is sent
    copy_project(PID)
    Atlas.calls.clear()
    set_env(port, atlas=False)
    ok, msg, spent = SC.run_autofix(PID)
    check("no Atlas key: 'Auto-fix needs the Atlas key in pipeline/.env; nothing was sent.'", not gens() and "needs the Atlas key" in msg, msg)
    check("window: the note says the run only checks", "only checks" in ui.stills_check_plan(PID)["autofix"]["note"])
    set_env(port)

    # ---- Grace's own newer still wins; an inbox still is hers too
    copy_project(PID)
    Atlas.calls.clear()
    t0 = time.time()
    ck = os.path.join(d, "structure", "stills-check-2026-11-28.md")
    open(ck, "w", encoding="utf-8").write("# Stills check: test\n\n| Shot | Still | a | Verdict |\n|---|---|---|---|\n| S01 | start gpt1 | x | **FIX** |\n"
                                          "| S03 | start gpt1 | x | **FIX** |\n\n```autofix\nS01 start | FIX | auto | media/stills/S01_start_gpt1.png | Edit this image: fix it, vertical 9:16, no text.\n"
                                          "S03 start | FIX | auto | media/stills/S03_start_gpt1.png | Edit this image: fix it too, vertical 9:16, no text.\n```\n")
    os.utime(ck, (t0 - 100, t0 - 100))
    mine = os.path.join(st_dir, "S01_start_gpt7.png")
    shutil.copy2(os.path.join(st_dir, "S01_start_gpt1.png"), mine)
    os.utime(mine, (t0, t0))
    os.makedirs(os.path.join(d, "media", "inbox"), exist_ok=True)
    ib = os.path.join(d, "media", "inbox", "S03_start.png")
    open(ib, "wb").write(PNG)
    seen = []

    def recheck(pid, items):
        seen.append(items)
        f = os.path.join(d, "structure", "stills-check-2026-11-28-2.md")
        open(f, "w", encoding="utf-8").write("# Stills check: re\n\n| Shot | Still | a | Verdict |\n|---|---|---|---|\n"
                                             + "".join(f"| {i['shot']} | start x | x | **KEEP** |\n" for i in items))
        return True, "ok", f
    ok, msg, spent = A.run(PID, ck, recheck)
    check("Grace's newer S01 still wins: no Atlas request for S01, and it is what gets checked again",
          not gens() and seen and seen[0][0]["shot"] == "S01" and [os.path.basename(x) for x in seen[0][0]["stills"]] == ["S01_start_gpt7.png"], (gens(), seen))
    s3 = A.load_state(d)["shots"].get("S03", {})
    check("a still of hers in the inbox: S03 is not auto-fixed; she is asked to file it", s3.get("state") == "grace" and "inbox" in s3.get("reason", ""), s3)

    # ---- the page and the method
    check("page: the window shows the auto-fix line, the paused line and 'Approve up to $1.00 more'", "afHtml" in html and "/api/autofix_continue" in html
          and "Approve up to $" in html and "Check the new stills" in html and "Waiting for your Claude limit" in html)
    check("page: the Jobs tab shows the auto-fix spend", "auto-fix (Atlas)" in html)
    meth = open(os.path.join(PIPE, "team", "stills-check-method.md"), encoding="utf-8").read()
    check("method: the autofix block, needs Grace, end after start", "autofix" in meth and "needs Grace" in meth and "only after the start is fixed" in meth)
    for f in ("team/stills-check-method.md", "bin/autofix.py"):
        check(f"no em dash in {f}", "—" not in open(os.path.join(PIPE, f), encoding="utf-8").read())
    import ast
    for f in ("autofix.py", "stillscheck.py", "ui.py", "images.py", "lgc.py"):
        try:
            ast.parse(open(os.path.join(PIPE, "bin", f), encoding="utf-8").read(), feature_version=(3, 9))
            ok = True
        except SyntaxError as e:
            ok = e
        check(f"{f}: Python 3.9 grammar", ok is True, ok)
    srv.shutdown()
    print(f"\n{sum(RESULTS)} passed, {len(RESULTS) - sum(RESULTS)} failed")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    try:
        rc = main()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(rc)
