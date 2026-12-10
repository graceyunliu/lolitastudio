#!/usr/bin/env python3
"""Slice 1 tests (2026-11-27): the usability sweep's layout rules and the "Make ChatGPT job" button.

    python3 tests/test_slice1.py            (from the pipeline folder)

Runs on a throwaway copy under the system temp folder (pipeline code plus copies of jiuweihu3, changfengyao and etsy;
files over 2 MB are linked, never written). A second Studio runs from that copy on a free port with no .env and no
provider keys. No paid call, no Claude call, no network; nothing in the real pipeline/projects is changed.

Parts:
1. server: per-shot stills check, rules by tab, pipeline wording rewritten, the job route (writes only the job file,
   lists unapproved masters as skipped, refuses another site's Origin).
2. node: the page's script parses and its pure helpers (plainMsg, jobPlan, jobKeys, rulesFor) run on Studio's data.
3. static: no "100vh minus N px", no drawer push, drawer and window widths.
4. browser (headless Chromium through Playwright, when installed; else SKIP): header single row, drawer overlays,
   drawer first screen, sections closed, Cut player and buttons visible at 1512x793 and 1280x720, rules popover,
   NEXT "+N more", wide screen width, and the job window end to end.
"""
import ast, json, os, re, shutil, socket, subprocess, sys, tempfile, time, urllib.request

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix="slice1test-")
PIPE = os.path.join(TMP, "pipeline")
REAL = ("jiuweihu3", "changfengyao", "etsy")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{str(detail)[:600]}]"))


def skip(name, why):
    print(f"SKIP {name}  ({why})")


def copy_project(pid):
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
    for d in ("bin", "rules", "templates", "team", "universes"):
        if os.path.isdir(os.path.join(SRC, d)):
            shutil.copytree(os.path.join(SRC, d), os.path.join(PIPE, d), ignore=shutil.ignore_patterns("__pycache__", "*.bak*"))
    for f in ("ideas.yaml",):
        if os.path.exists(os.path.join(SRC, f)):
            shutil.copy2(os.path.join(SRC, f), os.path.join(PIPE, f))
    # Dec 9: measure the code, not this Mac's state. Grace's Look (studio.yaml) changes with her mood and a
    # usage-limit pause (team/pause.json) puts a banner on screen; both made layout checks fail with no code change.
    with open(os.path.join(PIPE, "studio.yaml"), "w", encoding="utf-8") as fh:
        fh.write("skin: plain\n")
    for f in ("pause.json",):
        if os.path.exists(os.path.join(PIPE, "team", f)):
            os.remove(os.path.join(PIPE, "team", f))
    for pid in REAL:
        if os.path.isdir(os.path.join(SRC, "projects", pid)):
            copy_project(pid)
    sys.path.insert(0, os.path.join(PIPE, "bin"))


def tree(d):
    """Every file under a project (path -> (size, mtime)), to prove what a step wrote."""
    out = {}
    for root, dirs, files in os.walk(d):
        dirs[:] = [x for x in dirs if x != "__pycache__"]
        for f in files:
            p = os.path.join(root, f)
            try:
                st = os.lstat(p)
                out[os.path.relpath(p, d)] = (st.st_size, st.st_mtime)
            except OSError:
                pass
    return out


def set_yaml(pid, fn):
    import yaml
    f = os.path.join(PIPE, "projects", pid, "project.yaml")
    y = yaml.safe_load(open(f, encoding="utf-8"))
    fn(y)
    open(f, "w", encoding="utf-8").write(yaml.safe_dump(y, allow_unicode=True, sort_keys=False))


def pure_js(html):
    m = re.search(r"// <slice1-pure>.*?// </slice1-pure>", html, re.S)
    return m.group(0) if m else ""


def node(src, arg):
    out = subprocess.run(["node", "-e", src, json.dumps(arg)], capture_output=True, text=True, timeout=60)
    try:
        return json.loads(out.stdout)
    except ValueError:
        return {"error": out.stderr[-600:]}


# ---------------------------------------------------------------- 1. server
def server_parts(ui, html):
    P = os.path.join(PIPE, "projects")
    S = ui.state("jiuweihu3")
    sh = S["shots"]
    check("state: every shot carries check, end_planned and clips_latest", all("check" in s and "end_planned" in s and "clips_latest" in s for s in sh))
    has_check = os.path.isdir(os.path.join(P, "jiuweihu3", "structure")) and any(f.startswith("stills-check") for f in os.listdir(os.path.join(P, "jiuweihu3", "structure")))
    if has_check:
        v = [s for s in sh if s["check"]]
        check("state: jiuweihu3 shots show the stills-check verdict, still and date", v and all(s["check"]["verdict"] in ("KEEP", "FIX", "REDO") and re.match(r"\d{4}-\d{2}-\d{2}$", s["check"]["date"]) for s in v), [s["check"] for s in v][:3])
    check("state: clips_latest is the shot's clips, newest first", all(sorted(s["clips_latest"]) == sorted(s["clips"]) for s in sh)
          and all([os.path.getmtime(f) for f in s["clips_latest"]] == sorted([os.path.getmtime(f) for f in s["clips_latest"]], reverse=True) for s in sh))
    L = S["lessons"]
    check("state: each rule in play names its tabs and whose it is", L and all(isinstance(l.get("tabs"), list) and l.get("whose") for l in L), L[:2])
    pm = ui.plain_msg
    check("wording: 'Use --again' becomes the window's own button",
          pm("S01: identical job already downloaded (F03L_v3_eigen_h3.mp4). Use --again for another take.")
          == "S01: The same clip was already downloaded (F03L_v3_eigen_h3.mp4). Press “It's a new take: allow it” for another take.")
    check("wording: no CLI flag or lgc.py command survives", all("--" not in pm(x) and "lgc.py" not in pm(x) for x in (
        "skip S02: status planned (needs stills_approved, or --force)",
        "run the story check (Story tab: Copy request for Claude, or `lgc.py storycheck jiuweihu3`)",
        "guide out of date, run `lgc.py blocking jiuweihu3 --maps`",
        "Remake the anchor frame with them in it, or --force.")), [pm(x) for x in ("skip S02: status planned (needs stills_approved, or --force)",)])
    src = open(os.path.join(PIPE, "bin", "ui.py"), encoding="utf-8").read()
    check("estimate: every error line goes through plain_msg; again_possible still read from the raw line",
          '"errors": [plain_msg(e) for e in errors]' in src and 'any("identical job already" in e for e in errors)' in src)

    # the job route, in process
    d = os.path.join(P, "jiuweihu3")
    inbox = os.path.join(d, "media", "inbox")
    before = tree(d)
    keys = [s["id"] + "_start" for s in sh if not s["keeper_still"] and s["status"] != "cut"] or ["S10_start"]
    keys = keys[:3] + [s["id"] + "_end" for s in sh if s["keeper_still"] and not s["end_frame_file"] and s["end_planned"]][:2]
    r = ui.stills_job("jiuweihu3", {"keys": keys})
    after = tree(d)
    new = sorted(set(after) - set(before))
    changed = sorted(k for k in before if k in after and after[k] != before[k])
    if r.get("ok"):
        check("job route: returns the Mac path of the job file and the one paste line", r["path"].startswith("/") and r["path"].endswith(".md")
              and "/structure/stills-job-" in r["path"] and r["path"] in r["paste"] and r["paste"].startswith("Open the job file "), r)
        job = os.path.relpath(r["local"], d)   # Dec 9 (AGE-440): plus its request record, <job>.md.requests.json
        check("job route: writes only the job file and its request record (nothing changed)", sorted(new) == sorted([job, job + ".requests.json"]) and not changed, (new, changed))
        check("job route: included plus skipped account for every key asked", sorted(r["included"] + [x["key"] for x in r["skipped"]]) == sorted(set(keys)), r)
    else:
        check("job route: nothing written when no still could go in", not new and not changed and r.get("skipped"), (r, new))
    check("job route: the inbox is untouched", {k: v for k, v in after.items() if k.startswith("media/inbox")} == {k: v for k, v in before.items() if k.startswith("media/inbox")})
    bad = ui.stills_job("jiuweihu3", {"keys": ["../../etc/x_start", "S01_start"]})
    check("job route: refuses anything that is not a still name", not bad["ok"] and "Not still names" in bad["msg"], bad)
    check("job route: refuses an empty pick", not ui.stills_job("jiuweihu3", {"keys": []})["ok"])
    # unapproved masters: listed as skipped with the reason, nothing written
    set_yaml("jiuweihu3", lambda y: [m.update(approved=False) for m in (y.get("masters") or []) if isinstance(m, dict)])
    b2 = tree(d)
    r2 = ui.stills_job("jiuweihu3", {"keys": ["S01_start", "S06_start"]})
    a2 = tree(d)
    check("job route: masters not approved are skipped with the reason, and no file is written",
          not r2["ok"] and len(r2["skipped"]) == 2 and all("approved" in x["why"] for x in r2["skipped"]) and set(a2) == set(b2), r2)
    check("job route: skipped reasons are in plain words (no CLI flags)", all("--" not in x["why"] and "lgc.py" not in x["why"] for x in r2["skipped"]))
    shutil.copy2(os.path.join(SRC, "projects", "jiuweihu3", "project.yaml"), os.path.join(d, "project.yaml"))
    return S


# ---------------------------------------------------------------- 2. node
def node_parts(ui, html, S):
    js = "\n;\n".join(re.findall(r"<script[^>]*>(.*?)</script>", html, re.S))
    jf = os.path.join(TMP, "ui.js")
    open(jf, "w", encoding="utf-8").write(js)
    r = subprocess.run(["node", "--check", jf], capture_output=True, text=True)
    check("ui.html script parses (node --check)", r.returncode == 0, r.stderr[:300])
    lib = pure_js(html)
    check("ui.html: the pure helpers are marked for this test", "function plainMsg" in lib and "function jobPlan" in lib and "function jobKeys" in lib and "function rulesFor" in lib)
    o = node(lib + "\nconst x=JSON.parse(process.argv[1]);console.log(JSON.stringify(x.map(plainMsg)));",
             ["S01: identical job already downloaded (a.mp4). Use --again for another take.",
              "Claude: run the story check (Story tab: Copy request for Claude, or `lgc.py storycheck x`)",
              "out of date, run `lgc.py blocking x --maps`", "skip S02: status planned (needs stills_approved, or --force)"])
    check("page: plainMsg leaves no CLI flag or lgc.py command", isinstance(o, list) and all("--" not in x and "lgc.py" not in x for x in o)
          and "It's a new take: allow it" in o[0], o)
    out = node(lib + "\nconst S=JSON.parse(process.argv[1]);const P=jobPlan(S);console.log(JSON.stringify({P,k:jobKeys(P,{starts:true,ends:false,fixes:false}),"
               "ka:jobKeys(P,{starts:true,ends:true,fixes:true}),r:rulesFor(S.lessons,'shots').map(l=>l.id)}));", S)
    P = out.get("P") or {}
    sh = S["shots"]
    want = [s["id"] + "_start" for s in sh if not s["keeper_still"] and s["status"] != "cut"]
    check("job plan: default = every shot without an approved start still", out.get("k") == want, (out.get("k"), want))
    check("job plan: end stills only for shots with an approved start and no end frame", [i["key"] for i in P.get("ends", [])]
          == [s["id"] + "_end" for s in sh if s["keeper_still"] and not s["end_frame_file"] and s["status"] != "cut"])
    check("job plan: fixes = shots marked FIX or REDO in the latest stills check", [i["shot"] for i in P.get("fixes", [])]
          == [s["id"] for s in sh if s.get("check") and s["check"]["verdict"] in ("FIX", "REDO") and s["status"] != "cut"])
    check("job plan: keys never repeat", len(out.get("ka") or []) == len(set(out.get("ka") or [])))
    check("rules: rulesFor picks the rules tagged for the tab", out.get("r") == [l["id"] for l in S["lessons"] if "shots" in l["tabs"]])


# ---------------------------------------------------------------- 3. static
def static_parts(html):
    check("layout: no '100vh minus N px' left in ui.html", not re.search(r"calc\(100d?vh\s*-\s*\d", html))
    check("layout: the drawer no longer pushes the header or main (no margin-right rule)", "body.dopen header" not in html and "margin-right:min(640px" not in html)
    check("layout: drawer overlays under the header, min(720px, 50vw) on wide screens, full width below",
          ".drawer{position:fixed;top:var(--hh,0px);right:0;bottom:0;width:100vw;" in html and "@media (min-width:1100px){.drawer{width:min(720px,50vw)}}" in html)
    check("layout: content width capped at 1680 px with grids adding columns", "--padx:max(24px,calc((100vw - 1680px) / 2))" in html and "padding:20px var(--padx) 80px" in html)
    check("layout: windows are min(720px, 92vw) wide", "width:min(720px,92vw)" in html and ".mbox{max-height:90vh;overflow:auto}" in html)
    check("layout: card titles two lines with the full text on hover", '<div class="cbeat" title="${esc(s.beat||"")}"' in html and "-webkit-line-clamp:2" in html)
    check("layout: Rules in play is a popover, not a block inside main", 'id="lessons"' not in html and 'id="pop"' in html and "rulesPop(false)" in html)
    check("layout: the header measures itself (--hh) for the drawer and media caps", '"--hh",H.offsetHeight+"px"' in html and "ResizeObserver" in html)
    check("job: the button is on the Shots tab and in the ChatGPT tab", 'id="gptjob"' in html and 'id="bjob"' in html and "jobDialog()" in html)
    src = open(os.path.join(PIPE, "bin", "ui.py"), encoding="utf-8").read()
    i = src.index("def do_POST")
    check("job route: /api/stillsjob is a POST behind the Origin check", src.index("room.origin_ok", i) < src.index('"/api/stillsjob"', i))


# ---------------------------------------------------------------- 4. browser
def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def start_studio(port):
    home = os.path.join(TMP, "home")
    os.makedirs(home, exist_ok=True)
    env = {"HOME": home, "PATH": os.path.dirname(sys.executable) + os.pathsep + "/usr/bin:/bin", "TMPDIR": TMP, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": os.environ.get("PYTHONPATH", "")}
    log = open(os.path.join(TMP, "studio.log"), "w")
    pr = subprocess.Popen([sys.executable, "bin/lgc.py", "ui", "jiuweihu3", "--port", str(port), "--no-open"], cwd=PIPE, env=env,
                          stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    for _ in range(80):
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/api/fp", timeout=2)
            return pr
        except Exception:
            time.sleep(0.25)
    return pr


def post(port, path, body, origin=None):
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=json.dumps(body).encode(), method="POST",
                                 headers=dict({"Content-Type": "application/json"}, **({"Origin": origin} if origin else {})))
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")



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
    # the sweep's install on the Cowork VM (temporary): /tmp/pylib, browsers in /tmp/pwb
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


GEOM = """() => {
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); return {x:r.left, y:r.top, w:r.width, h:r.height, b:r.bottom, r:r.right}; };
  const vis = e => e && !e.hidden && getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().width > 0;
  const hrow = document.querySelector('#hrow');
  const kids = [...hrow.children].filter(vis).map(R);
  return {W: innerWidth, H: innerHeight, header: R(document.querySelector('#hdr')), hrow: R(hrow), kids,
    main: R(document.querySelector('main')), mainMR: getComputedStyle(document.querySelector('main')).marginRight,
    gates: [...document.querySelectorAll('#gates .gate, #gates .gate-summary')].map(R), card: R(document.querySelector('.card')),   /* Dec 7: the dots became one stage summary button */
    drawer: R(document.querySelector('#drawer')), drawerOn: document.querySelector('#drawer').classList.contains('on')};
}"""


def browser_parts(port):
    sp = get_playwright()
    if not sp:
        no_browser("Playwright with Chromium is not installed here")
        return
    B = f"http://127.0.0.1:{port}"
    with sp() as p:
        try:
            br = p.chromium.launch()
        except Exception as e:
            no_browser(f"Chromium would not start: {str(e)[:120]}")
            return
        pg = br.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        pg.on("dialog", lambda d: d.dismiss())

        def open_proj(pid, w, h):
            pg.set_viewport_size({"width": w, "height": h})
            pg.goto(f"{B}/?project={pid}", wait_until="domcontentloaded")
            pg.wait_for_function("document.querySelector('#title').innerText.trim()!=='…'", timeout=30000)
            pg.wait_for_timeout(900)

        for pid in ("jiuweihu3", "changfengyao"):
            for (w, h) in ((1512, 793), (1280, 720)):
                tag = f"{pid} {w}x{h}"
                open_proj(pid, w, h)
                pg.evaluate("tab('shots')")
                pg.wait_for_timeout(300)
                g0 = pg.evaluate(GEOM)
                hr = g0["hrow"]
                # Dec 7: the header now also carries the NEXT line under the tabs (about 40 px), so the budget is 160
                check(f"{tag}: header is one status row plus tabs and the NEXT line (header {g0['header']['h']:.0f}px)",
                      g0["header"]["h"] <= 160 and hr["h"] <= 68 and   # Dec 9: status row 68 px since AGE-405 (Dec 8), accepted by Grace
                       all(k["y"] >= hr["y"] - 1 and k["b"] <= hr["b"] + 1 for k in g0["kids"]), (g0["header"], hr, g0["kids"]))
                check(f"{tag}: stage summary on screen", g0["gates"] and all(x["x"] >= 0 and x["r"] <= w for x in g0["gates"]), g0["gates"][:2])
                # open the drawer on a shot with a stills-check verdict when there is one
                sid = pg.evaluate("(S.shots.find(s=>s.check&&s.check.verdict!=='KEEP')||S.shots.find(s=>s.keeper_still)||S.shots[0]).id")
                pg.click(f'.card[data-id="{sid}"]')
                pg.wait_for_function("document.querySelector('#dnow')!==null", timeout=15000)
                pg.wait_for_timeout(700)
                g1 = pg.evaluate(GEOM)
                check(f"{tag}: opening the drawer leaves the header the same height", abs(g1["header"]["h"] - g0["header"]["h"]) < 1, (g0["header"], g1["header"]))
                # 2026-11-28 (Grace): the drawer still overlays the header and main, but the board ends left of it, so the
                # cards reflow and none is hidden under it (tests/test_drawer_steps.py checks every card's rect)
                check(f"{tag}: the drawer overlays (main keeps its width and margin; the first card stays left of the drawer)",
                      abs(g1["main"]["w"] - g0["main"]["w"]) < 1 and g1["mainMR"] == "0px" and abs(g1["card"]["x"] - g0["card"]["x"]) < 1 and g1["card"]["r"] <= g1["drawer"]["x"], (g0["main"], g1["main"], g1["mainMR"], g1["card"], g1["drawer"]))
                want = min(720, w * 0.5)
                check(f"{tag}: drawer width min(720px, 50vw) and it starts under the header", abs(g1["drawer"]["w"] - want) < 2 and abs(g1["drawer"]["y"] - g1["header"]["b"]) < 2, (g1["drawer"], want))
                check(f"{tag}: stage dots still on screen with the drawer open", all(x["x"] >= 0 and x["r"] <= w for x in g1["gates"]))
                fs = pg.evaluate("""() => { const H = innerHeight, on = e => { if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.top >= 0 && r.bottom <= H + 1; };
                   const st = (document.querySelector('#dstep') || {dataset: {}}).dataset.step || '';
                   return {inuse: on(document.querySelector('#dinuse')) || S.t2v, step: st, steptext: on(document.querySelector('#dstep')) && document.querySelector('#dstep').innerText.trim(),
                     clip: !['clip', 'review', 'done'].includes(st) || on(document.querySelector('#dclip')) || on(document.querySelector('#dbeatlink')),
                     gpt: !['fix', 'make', 'makeend'].includes(st) || on(document.querySelector('#dgpt')) || S.t2v, sum: on(document.querySelector('#dsum')) && document.querySelector('#dsum').innerText.trim().length > 10,
                     secs: [...document.querySelectorAll('#drawer details.dsec')].map(d => d.dataset.sec), open: [...document.querySelectorAll('#drawer details.dsec')].filter(d => d.open && !(d.dataset.sec === 'clips' && (S.shots.find(x => x.id === dOpenFor) || {}).clips?.length)).length,
                     verdict: (document.querySelector('#dverdict') || {}).innerText || '', check: (S.shots.find(s => s.id === openShot) || {}).check }; }""")
                # 2026-11-28: one next-step line on top, and only the buttons that fit that step (tests/test_drawer_steps.py)
                check(f"{tag}: drawer first screen shows the next step, the frame in use, the step's buttons and the summary line",
                      fs["inuse"] and fs["step"] and fs["steptext"] and fs["clip"] and fs["gpt"] and fs["sum"], fs)
                check(f"{tag}: drawer sections in order, all closed by default", fs["secs"] == ["clips", "spec", "blocking", "vprompt", "versions", "note", "history"] and fs["open"] == 0, fs)   # Clips may start open when the shot has clips (ui.html, Nov 30); every other section starts closed   # Nov 30: Clips first, the thing Grace reviews most
                if fs.get("check"):
                    check(f"{tag}: drawer shows the stills-check verdict", fs["check"]["verdict"] in fs["verdict"], fs)
                pg.keyboard.press("Escape")
                pg.wait_for_timeout(300)
                # rules in play: a popover under its chip; the page under it does not move
                if pg.evaluate("!document.querySelector('#lessonsBtn').hidden"):
                    y0 = pg.evaluate("document.querySelector('#tab-shots').getBoundingClientRect().top")
                    pg.click("#lessonsBtn")
                    pg.wait_for_timeout(300)
                    rp = pg.evaluate("""() => { const p = document.querySelector('#pop').getBoundingClientRect(), b = document.querySelector('#lessonsBtn').getBoundingClientRect();
                        return {on: document.querySelector('#pop').classList.contains('on'), top: p.top, bottom: p.bottom, btn: b.bottom, y: document.querySelector('#tab-shots').getBoundingClientRect().top,
                          head: document.querySelector('#pop .poph').innerText}; }""")
                    check(f"{tag}: Rules in play opens as a popover under its chip, rules for this tab first, page unmoved",
                          rp["on"] and rp["top"] >= rp["btn"] and rp["bottom"] <= h + 1 and abs(rp["y"] - y0) < 1 and "SHOTS" in rp["head"].upper(), rp)
                    pg.keyboard.press("Escape")
                n = pg.evaluate("(S.next_list||[]).length")
                if n > 1:
                    pg.click("#nextMore")
                    pg.wait_for_timeout(200)
                    k = pg.evaluate("document.querySelectorAll('#pop .nl .ln').length")
                    check(f"{tag}: NEXT shows its first line and '+{n - 1} more' opens all {n}", k == n and pg.evaluate("document.querySelector('#nextMore').innerText") == f"+{n - 1} more", (k, n))
                    pg.keyboard.press("Escape")
                # Cut (Dec 7): the edited film is the workspace and starts in view; the clips-in-order player and its export
                # controls moved into "Clips in order and export controls" (Nov 30, edited cut first), and open together there
                pg.evaluate("tab('cut')")
                pg.wait_for_timeout(700)
                c = pg.evaluate("""() => { const R = e => { if (!e) return {t: 0, b: 0, h: 0, w: 0}; const r = e.getBoundingClientRect(); return {t: r.top, b: r.bottom, h: r.height, w: r.width}; };
                     const ed = [...document.querySelectorAll('#edworkspace, #edempty')].find(e => e.offsetParent);
                     const det = document.querySelector('#cutv') && document.querySelector('#cutv').closest('details');
                     return {ed: R(ed), H: innerHeight, hdr: document.querySelector('#hdr').getBoundingClientRect().bottom,
                             clipsInSection: !!det, save: !!document.querySelector('#cutrender'), play: !!document.querySelector('#cutplay')}; }""")
                check(f"{tag}: Cut opens on the edited film (or its empty state) in view, clips and export one click away",
                      c["ed"]["w"] > 0 and c["ed"]["t"] >= c["hdr"] - 1 and c["ed"]["t"] < c["H"] and c["clipsInSection"] and c["save"] and c["play"], c)
                txt = pg.evaluate("document.body.innerText")
                check(f"{tag}: no CLI wording on screen", "--again" not in txt and "lgc.py" not in txt)
        # wide screen: content capped at 1680 px, grid adds columns
        open_proj("jiuweihu3", 2560, 1440)
        pg.evaluate("tab('shots')")
        pg.wait_for_timeout(400)
        gw = pg.evaluate("(()=>{const r=document.querySelector('#grid').getBoundingClientRect();return {x:r.left,w:r.width}})()")
        check("2560x1440: content is at most 1680 px wide and centred", gw["w"] <= 1681 and abs(gw["x"] - (2560 - 1680) / 2) < 30, gw)
        # the job window end to end (writes a job file in the test copy only): changfengyao on its default pick,
        # jiuweihu3 with the stills-check fixes ticked (its starts are all approved)
        for pid in ("changfengyao", "jiuweihu3"):
            open_proj(pid, 1512, 793)
            pg.evaluate("tab('shots')")
            d = os.path.join(PIPE, "projects", pid)
            b0 = tree(d)
            pg.click("#gptjob")
            pg.wait_for_timeout(300)
            jb = pg.evaluate("({groups:document.querySelectorAll('#mbox fieldset.jgrp').length, picked:document.querySelector('#jcount').innerText, can:!document.querySelector('#jgo').disabled})")
            check(f"job window ({pid}): three groups (start, end, fixes) with the pick counted", jb["groups"] == 3 and (jb["can"] or jb["picked"] == "Nothing picked"), jb)
            if not jb["can"]:
                for g in ("fixes", "ends"):
                    if pg.evaluate(f"!document.querySelector('.jg[data-g={g}]').disabled") and not pg.evaluate("!document.querySelector('#jgo').disabled"):
                        pg.click(f".jg[data-g={g}]")
                jb["can"] = pg.evaluate("!document.querySelector('#jgo').disabled")
            if not jb["can"] and pg.evaluate("!!document.querySelector('#mbox .jk:not(:disabled)')"):
                pg.click("#mbox .jk:not(:disabled)")          # tick one still by hand
                jb["can"] = pg.evaluate("!document.querySelector('#jgo').disabled")
            if not jb["can"]:
                skip(f"job window ({pid}) end to end", "nothing to pick in this project")
                pg.evaluate("closeModal()")
                continue
            picked = pg.evaluate("jobKeys(jobPlan(S),{starts:document.querySelector('.jg[data-g=starts]').checked,ends:document.querySelector('.jg[data-g=ends]').checked,fixes:document.querySelector('.jg[data-g=fixes]').checked})")
            pg.click("#jgo")
            pg.wait_for_function("document.querySelector('#jclose')", timeout=60000)
            res = pg.evaluate("({paste:(document.querySelector('#jpaste')||{}).value||'', path:(document.querySelector('#jpath')||{}).innerText||'', copy:!!document.querySelector('#jcopy'), skipped:[...document.querySelectorAll('#jskipped li')].map(l=>l.innerText), h3:document.querySelector('#mbox h3').innerText})")
            new = sorted(set(tree(d)) - set(b0))
            ok = res["paste"].startswith("Open the job file ") and res["path"].endswith(".md") and res["path"] in res["paste"] and res["copy"]
            check(f"job window ({pid}): shows the one paste line with Copy and the job file path, or why nothing went in ({len(picked)} picked, {len(res['skipped'])} skipped)",
                  ok or (res["h3"] == "No job file written" and res["skipped"]), res)
            check(f"job window ({pid}): every skipped still names its reason in plain words", all(len(x.split(" ", 1)) == 2 and "--" not in x for x in res["skipped"]), res["skipped"])
            # Dec 9 (AGE-440): the job file now has its request record beside it (<job>.md.requests.json)
            jobs = [n for n in new if not n.endswith(".requests.json")]
            check(f"job window ({pid}): only the job file and its request record were written", len(jobs) <= 1 and all(n.startswith("structure/stills-job-") for n in new)
                  and all(n[:-len(".requests.json")] in jobs for n in new if n.endswith(".requests.json")) and (bool(jobs) == ok), new)
            pg.evaluate("closeModal()")
        # the route over HTTP: another site's Origin is refused before anything runs
        b1 = tree(d)
        code, body = post(port, "/api/stillsjob", {"keys": ["S01_start"]}, origin="https://evil.example")
        check("job route: a request from another site is refused (403) and writes nothing", code == 403 and set(tree(d)) == set(b1), (code, body))
        code, body = post(port, "/api/stillsjob", {"keys": ["S10_start"]}, origin=f"http://127.0.0.1:{port}")
        check("job route: Studio's own page gets a path and a paste line, or the reasons nothing went in",
              code == 200 and ((body.get("ok") and body.get("path", "").endswith(".md") and body.get("paste")) or (not body.get("ok") and body.get("skipped"))), body)
        check("browser: no page errors", not errs, errs)
        br.close()


def main():
    setup()
    import ui
    html = open(os.path.join(PIPE, "bin", "ui.html"), encoding="utf-8").read()
    S = server_parts(ui, html)
    if shutil.which("node"):
        node_parts(ui, html, ui.state("jiuweihu3"))
    else:
        skip("node checks", "node is not installed")
    static_parts(html)
    port = free_port()
    pr = start_studio(port)
    try:
        browser_parts(port)
    finally:
        pr.terminate()
        try:
            pr.wait(10)
        except Exception:
            pr.kill()
    for f in ("bin/ui.py", "bin/ui.html", "tests/test_slice1.py"):
        txt = open(os.path.join(SRC, f), encoding="utf-8").read()
        check(f"no em dash in {f}", chr(0x2014) not in txt)
        if f.endswith(".py"):
            try:
                ast.parse(txt, feature_version=(3, 9))
                check(f"Python 3.9 grammar: {f}", True)
            except SyntaxError as e:
                check(f"Python 3.9 grammar: {f}", False, e)
    print(f"\n{sum(RESULTS)} passed, {len(RESULTS) - sum(RESULTS)} failed")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    try:
        rc = main()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(rc)
