#!/usr/bin/env python3
"""Perf pass tests (2026-11-29, docs/specs/perf-2026-11-29/): what makes Studio reload, re-read and re-encode.

    python3 tests/test_perf.py            (from the pipeline folder)

Runs on a throwaway copy under the system temp folder: bin, rules, templates and team are copied (shutil, never
links) and a small made-up project is written there. Nothing in pipeline/projects is read or changed; no network.
"""
import os, shutil, struct, sys, tempfile, time, zlib

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix="perftest-")
PIPE = os.path.join(TMP, "lolitagc", "pipeline")
PID = "perftest"
D = os.path.join(PIPE, "projects", PID)
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{str(detail)[:600]}]"))


def png(w=8, h=8, rgb=(200, 40, 40)):
    raw = b"".join(b"\x00" + bytes(rgb) * w for _ in range(h))
    ch = lambda t, b: struct.pack(">I", len(b)) + t + b + struct.pack(">I", zlib.crc32(t + b) & 0xffffffff)
    return b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw)) + ch(b"IEND", b"")


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb" if isinstance(data, bytes) else "w") as fh:
        fh.write(data)


def setup():
    os.makedirs(os.path.join(PIPE, "projects"))
    for d in ("bin", "rules", "templates", "team", "universes"):
        if os.path.isdir(os.path.join(SRC, d)):
            shutil.copytree(os.path.join(SRC, d), os.path.join(PIPE, d), ignore=shutil.ignore_patterns("__pycache__", "*.bak*"),
                            copy_function=shutil.copy2, symlinks=False)
    for f in ("studio.yaml", "ideas.yaml"):
        if os.path.exists(os.path.join(SRC, f)):
            shutil.copy2(os.path.join(SRC, f), os.path.join(PIPE, f))
    write(os.path.join(D, "project.yaml"), "project:\n  id: perftest\n  title: Perf test\n  format: narrative_short\n"
          "  target_seconds: 10\n  budget_cap_usd: 0\n  aspect_ratio: '16:9'\n  media_root: media\n")
    write(os.path.join(D, "shots.yaml"), "shots:\n- id: S01\n  time: 0-5\n  status: planned\n- id: S02\n  time: 5-10\n  status: planned\n")
    write(os.path.join(D, "takes.csv"), "file,cost_usd,type,keeper\n")
    for f in ("S01_start_gpt1.png", "S02_start_gpt1.png"):
        write(os.path.join(D, "media", "stills", f), png(64, 36))
    os.makedirs(os.path.join(D, "media", "inbox"), exist_ok=True)
    os.makedirs(os.path.join(D, "media", "clips"), exist_ok=True)
    # as in a real project: Studio's cache folder, the jobs lock and Finder's file already exist
    write(os.path.join(D, "media", ".thumbs", "old.jpg"), b"x")
    write(os.path.join(D, ".jobs.lock"), "")
    write(os.path.join(D, "media", "stills", ".DS_Store"), b"x")
    sys.path.insert(0, os.path.join(PIPE, "bin"))


def bump():
    time.sleep(0.02)      # mtimes must move on file systems with coarse clocks


def t_fingerprint(ui):
    fp0 = ui.fingerprint(PID)
    check("fingerprint is stable when nothing changes", ui.fingerprint(PID) == fp0)
    bump(); write(os.path.join(D, "media", ".thumbs", "abc.jpg"), b"x")
    check("a new thumbnail in media/.thumbs does not change the fingerprint (no page reload)", ui.fingerprint(PID) == fp0)
    bump(); write(os.path.join(D, ".jobs.lock"), "")
    check("a rewritten .jobs.lock does not change the fingerprint", ui.fingerprint(PID) == fp0)
    bump(); write(os.path.join(D, "media", "stills", ".DS_Store"), b"xy")
    check("a .DS_Store rewritten by Finder does not change the fingerprint", ui.fingerprint(PID) == fp0)
    bump(); write(os.path.join(D, "media", "inbox", "S01_start.png"), png())
    fp1 = ui.fingerprint(PID)
    check("a new image in the inbox changes the fingerprint", fp1 != fp0)
    bump(); write(os.path.join(D, "media", "stills", "S02_end_gpt1.png"), png())
    fp2 = ui.fingerprint(PID)
    check("a new still changes the fingerprint", fp2 != fp1)
    bump(); write(os.path.join(D, "shots.yaml"), open(os.path.join(D, "shots.yaml")).read() + "\n")
    check("an edit to shots.yaml changes the fingerprint", ui.fingerprint(PID) != fp2)
    os.rename(os.path.join(D, "media", "inbox", "S01_start.png"), os.path.join(TMP, "moved.png"))


def t_parse_cache(ui):
    lgc = ui.lgc
    f = os.path.join(D, "prompts.yaml")
    write(f, "prompts:\n  a: one\n")
    a = lgc.yload(f)
    a["prompts"]["a"] = "changed by a caller"
    check("the parse cache hands out copies: a caller's change never reaches the next read", lgc.yload(f)["prompts"]["a"] == "one")
    st = os.stat(f)
    bump(); write(f, "prompts:\n  a: two\n")                        # same size, new content
    os.utime(f, ns=(st.st_atime_ns, st.st_mtime_ns))           # and the old date, as a restore with copystat would
    check("an edit with the same size and the old date is still read fresh (ctime is in the key)", lgc.yload(f)["prompts"]["a"] == "two")
    bump(); write(f, "prompts:\n  a: three, longer\n")
    check("an edit is read at once", lgc.yload(f)["prompts"]["a"] == "three, longer")
    c = os.path.join(D, "takes.csv")
    rows = lgc.read_csv(c)
    bump(); write(c, "file,cost_usd,type,keeper\nS01_v1.mp4,0.5,,\n")
    rows2 = lgc.read_csv(c)
    check("takes.csv through the cache sees a new row", len(rows) == 0 and len(rows2) == 1 and rows2[0]["file"] == "S01_v1.mp4", (rows, rows2))
    rows2[0]["keeper"] = "yes"
    check("csv rows are copies too", lgc.read_csv(c)[0]["keeper"] == "")
    try:
        lgc.yload(os.path.join(D, "nope.yaml"))
        check("a missing file raises as open() did", False)
    except FileNotFoundError:
        check("a missing file raises as open() did", True)
    write(c, "file,cost_usd,type,keeper\n")


def serve(ui):
    import threading
    from http.server import ThreadingHTTPServer
    ui.H.pid = PID
    srv = ThreadingHTTPServer(("127.0.0.1", 0), ui.H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def get(srv, path, headers=None):
    import urllib.request, urllib.error
    req = urllib.request.Request(f"http://127.0.0.1:{srv.server_address[1]}{path}", headers=headers or {})
    try:
        r = urllib.request.urlopen(req, timeout=20)
        return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


def t_thumbs(ui, srv):
    import urllib.parse
    st = os.path.join(D, "media", "stills", "S01_start_gpt1.png")
    write(st, png(640, 360, (10, 120, 200)))
    url = "/thumb?w=480&path=" + urllib.parse.quote(st)
    th = os.path.join(D, "media", ".thumbs")
    n0 = len(os.listdir(th))
    c, h, body = get(srv, url)
    et = h.get("ETag")
    check("/thumb answers 200 with a JPEG, an ETag and Cache-Control no-cache", c == 200 and body[:2] == b"\xff\xd8" and et and h.get("Cache-Control") == "no-cache", (c, h))
    check("one new thumbnail file, no temp file left", len(os.listdir(th)) == n0 + 1 and not [x for x in os.listdir(th) if x.endswith(".tmp")], os.listdir(th))
    c, h, body = get(srv, url, {"If-None-Match": et})
    check("asked again with its ETag: 304, no body", c == 304 and not body, (c, len(body)))
    bump(); os.utime(st, None)
    c, h, _ = get(srv, url, {"If-None-Match": et})
    check("a still whose date changed keeps its thumbnail (304, no new file)", c == 304 and len(os.listdir(th)) == n0 + 1, (c, os.listdir(th)))
    bump(); write(st, png(640, 360, (220, 20, 20)))
    c, h, body = get(srv, url, {"If-None-Match": et})
    check("a new picture under the same name gets a new thumbnail and a new ETag", c == 200 and h.get("ETag") != et and len(os.listdir(th)) == n0 + 2, (c, h.get("ETag"), et))
    c, h, _ = get(srv, "/thumb?w=480&path=" + urllib.parse.quote("/etc/hosts"))
    check("a file outside the project is still refused", c == 404, c)
    for forbidden in (os.path.join(PIPE, ".env"), os.path.join(PIPE, ".tiktok_token.json"),
                      os.path.join(D, "media", ".private", "frame.png"), os.path.join(PIPE, "team", "preview.png")):
        write(forbidden, b"test fixture")
        for route in ("/file", "/thumb"):
            status, _, _ = get(srv, route + "?path=" + urllib.parse.quote(forbidden))
            check(f"{route} refuses {os.path.relpath(forbidden, PIPE)}", status == 404, status)
    # a thumbnail made by the old code (key: path + date + width) is reused, not made again
    import hashlib
    st2 = os.path.join(D, "media", "stills", "S02_start_gpt1.png")
    old = os.path.join(th, hashlib.md5(f"{st2}{os.path.getmtime(st2)}240".encode()).hexdigest() + ".jpg")
    write(old, b"\xff\xd8old-thumb")
    c, h, body = get(srv, "/thumb?w=240&path=" + urllib.parse.quote(st2))
    check("a thumbnail under the old key is reused", c == 200 and body == b"\xff\xd8old-thumb", body[:20])
    c, h, body = get(srv, "/file?path=" + urllib.parse.quote(st))
    check("/file still serves a still", c == 200 and body[:4] == b"\x89PNG", c)


def t_project_requests(srv):
    import json
    import urllib.parse
    import urllib.request
    second = os.path.join(PIPE, "projects", "second")
    write(os.path.join(second, "project.yaml"), "project: {id: second, title: Second, media_root: media}\n")
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    for project in (PID, "second", PID):
        code, _, body = get(srv, "/api/state?project=" + project)
        check("GET reads the requested project", code == 200 and json.loads(body)["id"] == project)
    for project in ("second", PID):
        req = urllib.request.Request(base + "/api/storyidea?project=" + project,
                                     data=json.dumps({"text": project}).encode(), method="POST",
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=20) as response:
            check("POST writes to the requested project", json.load(response)["ok"])
    for project in (PID, "second"):
        _, _, body = get(srv, "/api/state?project=" + project)
        check("each project kept its own update", json.loads(body)["idea"] == project)
    asset = os.path.join(second, "media", "second.png")
    write(asset, png())
    for route in ("/file", "/thumb"):
        path = route + "?path=" + urllib.parse.quote(asset)
        check(f"{route} uses the requested project's asset scope",
              get(srv, path + "&project=second")[0] == 200 and get(srv, path + "&project=" + PID)[0] == 404)
    check("unknown explicit project is rejected", get(srv, "/api/state?project=missing")[0] == 404)
    check("default project stays fixed", json.loads(get(srv, "/api/state")[2])["id"] == PID)


def t_polling():
    """ui.html polls less while the tab is hidden and catches up when it comes back (static checks; no browser)."""
    import re, subprocess
    h = open(os.path.join(SRC, "bin", "ui.html"), encoding="utf-8").read()
    check("no fixed 3 s setInterval on /api/fp any more", not re.search(r"setInterval\([^\n]*api/fp", h))
    check("fp polls every 3 s in front, 30 s hidden", 'setTimeout(fpPoll,pageHidden()?30000:3000)' in h)
    check("jobs poll waits 60 s hidden and checks an active Cut render every 2 s",
          'setTimeout(pollJobs,document.visibilityState==="hidden"?60000:RB.id!==null?2000:J.running?5000:20000)' in h)
    check("Room poll waits 30 s while hidden, 1.5 s while active or building, and 5 s while idle",
          'setTimeout(roomPoll,document.visibilityState==="hidden"?30000:RM.running||building?1500:5000)' in h)
    check("coming back to the tab polls fp, jobs and the open Room at once",
          re.search(r'addEventListener\("visibilitychange",\(\)=>\{if\(pageHidden\(\)\)return;fpPoll\(\);pollJobs\(\);.*roomPoll\(\)', h) is not None)
    js = "\n".join(re.findall(r"<script>(.*?)</script>", h, re.S))
    jf = os.path.join(TMP, "ui.js")
    open(jf, "w", encoding="utf-8").write(js)
    try:
        r = subprocess.run(["node", "--check", jf], capture_output=True, text=True)
        check("ui.html's script parses (node --check)", r.returncode == 0, r.stderr[-400:])
    except FileNotFoundError:
        check("ui.html's script parses (node --check): node is not installed here, so this check cannot run", False)


def t_other_jobs(ui):
    import json
    o = os.path.join(PIPE, "projects", "perfother")
    write(os.path.join(o, "project.yaml"), "project:\n  id: perfother\n  title: 长风谣 test\n  media_root: media\n")
    write(os.path.join(o, "shots.yaml"), "shots: []\n")
    jl = os.path.join(o, "jobs.jsonl")
    write(jl, "\n".join(json.dumps(j) for j in [{"shot": "S04", "state": "submitted", "pid": "a"}, {"shot": "S05", "state": "submitted", "pid": "b"},
                                                {"shot": "S01", "state": "downloaded", "pid": "c"}]) + "\n")
    J = ui.jobs(PID)
    check("/api/jobs names other projects with clips generating, by title", J.get("others") == [{"id": "perfother", "title": "长风谣 test", "running": 2, "stuck": 0}], J.get("others"))
    check("other projects' clips never count in this project's numbers", J["running"] == 0 and J["stuck"] == 0, (J["running"], J["stuck"]))
    seen = []
    keep = ui.collect_now
    ui.collect_now = lambda x: seen.append(x)
    try:
        last = {}
        ui._collect_round(last, now=1000.0)
        check("the collector checks another project's generating clips (not only the open project's)", seen == ["perfother"], seen)
        ui._collect_round(last, now=1060.0)
        check("... at most every 2 minutes", seen == ["perfother"], seen)
        ui._collect_round(last, now=1000.0 + ui.OTHER_COLLECT_S + 1)
        check("... and again after 2 minutes", seen == ["perfother", "perfother"], seen)
        write(os.path.join(D, "jobs.jsonl"), json.dumps({"shot": "S01", "state": "submitted", "pid": "x"}) + "\n")
        seen.clear(); ui._collect_round(last, now=1200.0)
        check("the open project is still checked on every round (20 s)", seen == [PID], seen)
        ui._collect_round(last, now=1220.0)
        check("... every round", seen == [PID, PID], seen)
    finally:
        ui.collect_now = keep
    bump(); write(jl, json.dumps({"shot": "S04", "state": "stuck", "pid": "a"}) + "\n")
    check("a stuck job elsewhere is named as stuck", ui.jobs(PID)["others"] == [{"id": "perfother", "title": "长风谣 test", "running": 0, "stuck": 1}], ui.jobs(PID)["others"])
    write(os.path.join(D, "jobs.jsonl"), "")
    h = open(os.path.join(SRC, "bin", "ui.html"), encoding="utf-8").read()
    check("Jobs tab has the other-projects line and the button names them only when this project has none",
          'id="jothers"' in h and "b.hidden=!J.running&&!J.stuck&&!J.unconfirmed&&!O.length" in h and "(J.running||J.stuck||J.unconfirmed)?" in h)


def t_test_hygiene():
    """Test copies never link to real files, and the suites that broke on Grace's live data read the frozen copy."""
    import glob
    T = {os.path.basename(f): open(f, encoding="utf-8").read() for f in glob.glob(os.path.join(SRC, "tests", "test_*.py"))}
    linkers = [k for k, v in T.items() if k != "test_perf.py" and ("os.symlink(" in v or "os.link(" in v)]
    check("no test links a copied file to the real one (os.symlink, os.link)", not linkers, linkers)
    frozen = [k for k, v in T.items() if "projects-2026-11-29" in v]
    want = {"test_drawer_steps.py", "test_stillscheck.py", "test_chain_end.py", "test_truth.py", "test_shelves.py", "test_slice1.py",
            "test_autofix.py", "test_dreamina.py"}
    check("the suites that copied live projects read tests/fixtures/projects-2026-11-29/", want <= set(frozen), sorted(want - set(frozen)))
    fx = os.path.join(SRC, "tests", "fixtures", "projects-2026-11-29")
    size = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(fx) for f in fs)
    check("the frozen copy stays small (under 10 MB)", size < 10 * 1024 * 1024, size)
    loud = [k for k in ("test_slice1.py", "test_ui_tabs.py", "test_drawer_steps.py", "test_shelves.py") if "LGC_SKIP_BROWSER" not in T.get(k, "")]
    check("browser suites fail when Playwright is missing unless LGC_SKIP_BROWSER=1", not loud, loud)


def main():
    setup()
    import ui
    t_fingerprint(ui)
    t_parse_cache(ui)
    srv = serve(ui)
    t_thumbs(ui, srv)
    t_project_requests(srv)
    t_polling()
    t_other_jobs(ui)
    t_test_hygiene()
    print(f"\n{sum(RESULTS)} passed, {len(RESULTS) - sum(RESULTS)} failed   (copy in {TMP})")
    return all(RESULTS)


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
