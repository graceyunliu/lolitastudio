#!/usr/bin/env python3
"""Project shelves tests (2026-11-27): project.shelf in project.yaml (production | inventory | parked, production when
absent; Done is worked out from the files and wins), the Projects menu sections, the card menu and its route, the home
sort and the project Studio opens on.

    python3 tests/test_shelves.py            (from the pipeline folder)

Runs on a throwaway copy under the system temp folder (pipeline code plus copies of changfengyao, etsy, formats,
eigen-bs and jiuweihu3; files over 2 MB are linked, never written). A second Studio runs from that copy on a free port
with no .env. No paid call, no Claude call, no network; nothing in the real pipeline/projects is changed.

Parts:
1. server: shelf_text edits only the shelf line (insert, replace with its comment kept, flow style, CRLF, block
   scalar title, a nested or top-level shelf key left alone, refusals), upcoming() shelves and sort, Done wins over a
   shelf, set_shelf refuses bad ids and shelves and writes only project.yaml, open_pick.
2. route: /api/shelf behind the Origin check (another site's Origin refused, nothing written); Studio opened on a done
   project starts on an In production one.
3. node: the page's script parses.
4. browser (headless Chromium through Playwright, when installed; else SKIP): In production open, Inventory, Parked and
   Done one line each with counts, expand on click and stay expanded after a reload, the card menu moves a project
   without opening it, Video ideas still there, no page errors.
"""
import ast, difflib, json, os, re, shutil, socket, subprocess, sys, tempfile, time, urllib.request

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix="shelvestest-")
PIPE = os.path.join(TMP, "pipeline")
REAL = ("changfengyao", "etsy", "formats", "eigen-bs", "jiuweihu3")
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


def pyaml(pid):
    return os.path.join(PIPE, "projects", pid, "project.yaml")


def set_line(pid, shelf):
    """Test setup only: put the shelf line the tests expect into the copy (or take it out with None)."""
    t = open(pyaml(pid), encoding="utf-8").read()
    t = re.sub(r"(?m)^  shelf:.*\n", "", t)
    if shelf:
        t = re.sub(r"(?m)^(  title:.*\n)", lambda m: m.group(1) + f"  shelf: {shelf}\n", t, count=1)
    open(pyaml(pid), "w", encoding="utf-8").write(t)


def setup():
    os.makedirs(os.path.join(PIPE, "projects"))
    for d in ("bin", "rules", "templates", "team", "universes"):
        if os.path.isdir(os.path.join(SRC, d)):
            shutil.copytree(os.path.join(SRC, d), os.path.join(PIPE, d), ignore=shutil.ignore_patterns("__pycache__", "*.bak*"))
    for f in ("studio.yaml", "ideas.yaml"):
        if os.path.exists(os.path.join(SRC, f)):
            shutil.copy2(os.path.join(SRC, f), os.path.join(PIPE, f))
    for pid in REAL:
        if os.path.isdir(os.path.join(SRC, "projects", pid)):
            copy_project(pid)
    set_line("changfengyao", "production")
    set_line("etsy", None)              # no shelf line: In production by default
    set_line("formats", "inventory")
    set_line("eigen-bs", "parked")
    set_line("jiuweihu3", "parked")     # done from the files: Done wins over the shelf
    sys.path.insert(0, os.path.join(PIPE, "bin"))


def tree(d):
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


def changed(a, b):
    return sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))


def ndiff(a, b):
    return [l for l in difflib.unified_diff(a.splitlines(True), b.splitlines(True), n=0) if l[:1] in "+-" and l[:3] not in ("+++", "---")]


# ---------------------------------------------------------------- 1. server
def server_parts(ui):
    import yaml
    T1 = ("# lolitagc project file\nproject:\n  id: demo\n  title: \"长风谣: snow\"     # quoted: the colon\n"
          "  format: music_video            # music_video | narrative_short\n  budget_cap_usd: 0\n\nsong:\n  title: \"\"\n"
          "gates:\n  intent: open        # audience\nnotes: \"\"\n")
    o = ui.shelf_text(T1, "inventory")
    d = ndiff(T1, o)
    check("shelf_text: missing shelf is one line inserted, nothing else changes", len(d) == 1 and d[0].startswith("+  shelf: inventory"), d)
    check("shelf_text: inserted under project: after the title line", o.splitlines()[4].startswith("  shelf: inventory") and "title:" in o.splitlines()[3], o.splitlines()[:6])
    check("shelf_text: the result parses and reads the shelf", (yaml.safe_load(o)["project"]["shelf"] == "inventory"))
    T2 = T1.replace("  format:", "  shelf: inventory   # Grace: keep this note\n  format:")
    o = ui.shelf_text(T2, "parked")
    d = ndiff(T2, o)
    check("shelf_text: an existing shelf line is replaced in place, its comment kept",
          len(d) == 2 and d[0].startswith("-  shelf: inventory") and d[1] == "+  shelf: parked   # Grace: keep this note\n", d)
    check("shelf_text: same shelf again changes nothing", ui.shelf_text(o, "parked") == o)
    T3 = "project: {id: _demo, title: blocking demo, media_root: media}\ngates: {intent: done}\n"
    o = ui.shelf_text(T3, "parked")
    check("shelf_text: flow style gets , shelf: inside the braces", yaml.safe_load(o)["project"]["shelf"] == "parked" and len(ndiff(T3, o)) == 2 and o.endswith("gates: {intent: done}\n"), o)
    check("shelf_text: flow style with a shelf already is replaced", yaml.safe_load(ui.shelf_text(o, "production"))["project"]["shelf"] == "production")
    T4 = T1.replace("\n", "\r\n")
    o = ui.shelf_text(T4, "parked")
    check("shelf_text: CRLF files keep CRLF on the new line", "  shelf: parked" in o and o.count("\r\n") == T4.count("\r\n") + 1 and "\n" not in o.replace("\r\n", ""), repr(o[:200]))
    T5 = "project:\n  id: demo\n  title: >\n    a long\n    title\n  format: music_video\n"
    o = ui.shelf_text(T5, "inventory")
    y5 = yaml.safe_load(o)
    check("shelf_text: a block scalar title is not split (inserted after id)", y5["project"]["title"].strip() == "a long title" and y5["project"]["shelf"] == "inventory" and o.splitlines()[2].startswith("  shelf:"), o)
    T6 = "shelf: old   # top level, not the project's\nproject:\n  id: demo\n  title: x\n  versions:\n    - id: v\n      shelf: nested\n"
    o = ui.shelf_text(T6, "parked")
    y6 = yaml.safe_load(o)
    check("shelf_text: a top-level or nested shelf key is left alone", y6["shelf"] == "old" and y6["project"]["versions"][0]["shelf"] == "nested" and y6["project"]["shelf"] == "parked", o)
    for name, txt, sh in (("no project: block", "gates: {}\n", "parked"), ("unknown shelf", T1, "done"), ("project: is a list", "project:\n  - a\n", "parked")):
        try:
            ui.shelf_text(txt, sh)
            check(f"shelf_text refuses: {name}", False, "no error")
        except ValueError:
            check(f"shelf_text refuses: {name}", True)

    U = ui.upcoming()
    by = {p["id"]: p for p in U["projects"]}
    check("upcoming: each project has a shelf", all(p.get("shelf") in ("production", "inventory", "parked", "done") for p in U["projects"]), [(p["id"], p.get("shelf")) for p in U["projects"]])
    check("upcoming: no shelf line reads In production", by["etsy"]["shelf"] == "production" and by["etsy"]["shelf_file"] == "production", by["etsy"].get("shelf"))
    check("upcoming: inventory and parked come from the file", by["formats"]["shelf"] == "inventory" and by["eigen-bs"]["shelf"] == "parked")
    check("upcoming: Done is derived and wins over the shelf line", by["jiuweihu3"]["shelf"] == "done" and by["jiuweihu3"]["shelf_file"] == "parked" and by["jiuweihu3"]["state"] == "done", by["jiuweihu3"])
    order = [p["shelf"] for p in U["projects"]]
    rank = {"production": 0, "inventory": 1, "parked": 2, "done": 3}
    check("upcoming: home sort is In production, Inventory, Parked, Done", order == sorted(order, key=rank.get), order)
    check("open_pick: a done project opens the first In production one", ui.open_pick("jiuweihu3") == U["projects"][0]["id"] and U["projects"][0]["shelf"] == "production", ui.open_pick("jiuweihu3"))
    check("open_pick: a parked project opens an In production one", by.get(ui.open_pick("eigen-bs"), {}).get("shelf") == "production")
    check("open_pick: an In production project opens itself", ui.open_pick("etsy") == "etsy" and ui.open_pick("changfengyao") == "changfengyao")

    before = tree(os.path.join(PIPE, "projects"))
    # Dec 8: "done" is a valid move now (Move to Done waives the release stage), so it is tested on its own at the end
    bad = [ui.set_shelf({"id": "../formats", "shelf": "parked"}), ui.set_shelf({"id": "formats", "shelf": "nowhere"}),
           ui.set_shelf({"id": "nosuch", "shelf": "parked"}), ui.set_shelf({"id": "../formats", "shelf": "done"}), ui.set_shelf({"id": "formats/..", "shelf": "parked"}), ui.set_shelf({})]
    check("set_shelf: bad ids and shelves are refused, nothing written", not any(r.get("ok") for r in bad) and not changed(before, tree(os.path.join(PIPE, "projects"))), bad)
    t0 = open(pyaml("formats"), encoding="utf-8").read()
    r = ui.set_shelf({"id": "formats", "shelf": "parked"})
    t1 = open(pyaml("formats"), encoding="utf-8").read()
    ch = changed(before, tree(os.path.join(PIPE, "projects")))
    check("set_shelf: writes only that project's project.yaml and its recovery copy", r.get("ok") and ch == ["formats/.project.yaml.previous", "formats/project.yaml"], (r, ch))
    check("set_shelf: only the shelf line differs", ndiff(t0, t1) == ["-  shelf: inventory\n", "+  shelf: parked\n"], ndiff(t0, t1))
    check("set_shelf: the card moves to Parked", next(p for p in ui.upcoming()["projects"] if p["id"] == "formats")["shelf"] == "parked")
    ui.set_shelf({"id": "formats", "shelf": "inventory"})
    t0 = open(pyaml("etsy"), encoding="utf-8").read()
    ui.set_shelf({"id": "etsy", "shelf": "production"})
    t1 = open(pyaml("etsy"), encoding="utf-8").read()
    d = ndiff(t0, t1)
    check("set_shelf: a project without the line gets one line inserted", len(d) == 1 and d[0].startswith("+  shelf: production"), d)
    tpl = open(os.path.join(PIPE, "templates", "project.yaml"), encoding="utf-8").read()
    check("template: new projects get shelf: production under project:", re.search(r"(?m)^project:\n(  .*\n)*?  shelf: production", tpl) is not None)


# ---------------------------------------------------------------- 2. route
def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def start_studio(port, pid):
    home = os.path.join(TMP, "home")
    os.makedirs(home, exist_ok=True)
    env = {"HOME": home, "PATH": os.path.dirname(sys.executable) + os.pathsep + "/usr/bin:/bin", "TMPDIR": TMP, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": os.environ.get("PYTHONPATH", "")}
    log = open(os.path.join(TMP, "studio.log"), "w")
    pr = subprocess.Popen([sys.executable, "bin/lgc.py", "ui", pid, "--port", str(port), "--no-open"], cwd=PIPE, env=env,
                          stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    for _ in range(120):
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/api/fp", timeout=2)
            return pr
        except Exception:
            time.sleep(0.25)
    return pr


def get(port, path):
    with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=60) as r:
        return json.loads(r.read() or b"{}")


def post(port, path, body, origin=None):
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=json.dumps(body).encode(), method="POST",
                                 headers=dict({"Content-Type": "application/json"}, **({"Origin": origin} if origin else {})))
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def route_parts(port):
    st = get(port, "/api/state")
    up = get(port, "/api/upcoming")
    first = up["projects"][0]
    check("open: Studio started on a done project opens on In production", st.get("id") == first["id"] and first["shelf"] == "production", (st.get("id"), first["id"]))
    before = tree(os.path.join(PIPE, "projects"))
    code, body = post(port, "/api/shelf", {"id": "formats", "shelf": "parked"}, origin="https://evil.example")
    check("route: another site's Origin is refused and nothing is written", code == 403 and not changed(before, tree(os.path.join(PIPE, "projects"))), (code, body))
    code, body = post(port, "/api/shelf", {"id": "formats", "shelf": "parked"}, origin=f"http://127.0.0.1:{port}")
    check("route: Studio's own page moves the project", code == 200 and body.get("ok") and "shelf: parked" in open(pyaml("formats"), encoding="utf-8").read(), (code, body))
    check("route: /api/upcoming shows the new shelf", next(p for p in get(port, "/api/upcoming")["projects"] if p["id"] == "formats")["shelf"] == "parked")
    post(port, "/api/shelf", {"id": "formats", "shelf": "inventory"})
    src = open(os.path.join(PIPE, "bin", "ui.py"), encoding="utf-8").read()
    i = src.index("def do_POST")
    check("route: /api/shelf is a POST behind the Origin check", src.index("room.origin_ok", i) < src.index('"/api/shelf"', i))


# ---------------------------------------------------------------- 3. node
def node_parts(html):
    js = "\n".join(re.findall(r"<script>(.*?)</script>", html, re.S))
    f = os.path.join(TMP, "page.js")
    open(f, "w", encoding="utf-8").write(js)
    r = subprocess.run(["node", "--check", f], capture_output=True, text=True, timeout=60)
    check("node: the page's script parses", r.returncode == 0, r.stderr[-400:])
    helpers = re.search(r"const SHELVES=.*?\nfunction shelfSave[^\n]*\n", html, re.S).group(0)
    src = helpers + "console.log(JSON.stringify([shelfOf({shelf:'parked'}),shelfOf({state:'done'}),shelfOf({state:'active'}),shelfOpen('inventory')]))"
    r = subprocess.run(["node", "-e", src], capture_output=True, text=True, timeout=60)
    check("node: shelfOf falls back for an older server; shelfOpen survives no localStorage", r.stdout.strip() == '["parked","done","production",false]', r.stdout + r.stderr[-300:])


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
    if os.path.isdir("/tmp/pylib/playwright"):          # the sweep's install on the Cowork VM (temporary)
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


SECS = """() => [...document.querySelectorAll('#uplist .shelf')].map(s => ({k: s.dataset.sec,
  label: s.querySelector('.shelfh').innerText.replace(/^[\u25b8\u25be]\\s*/, '').trim(), open: !s.querySelector('.upg').hidden,
  cards: s.querySelectorAll('.upp').length, h: s.querySelector('.shelfh').getBoundingClientRect().height}))"""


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
        pg = br.new_page(viewport={"width": 1512, "height": 793})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        pg.on("dialog", lambda d: d.dismiss())

        def open_modal():
            pg.goto(f"{B}/?project=changfengyao", wait_until="domcontentloaded")
            pg.wait_for_function("document.querySelector('#title').innerText.trim()!=='…' && document.querySelector('#home')", timeout=30000)
            pg.click("#home")
            pg.wait_for_selector("#uplist .shelf", timeout=30000)

        open_modal()
        if os.environ.get("SHELVES_SHOT"):
            pg.screenshot(path=os.environ["SHELVES_SHOT"])
        heads = pg.eval_on_selector_all("#uplist h4", "e => e.map(x => x.innerText.trim())")
        prod = pg.eval_on_selector_all("#uplist > .upg:first-of-type .upp", "e => e.map(x => x.querySelector('.t').innerText)")
        check("modal: In production is first and open", heads and heads[0].startswith("In production") and len(prod) == 2, (heads, prod))
        S = pg.evaluate(SECS)
        check("modal: Inventory (1), Parked (1), Done (1), one line each, closed",
              [s["label"] for s in S] == ["Inventory (1)", "Parked (1)", "Done (1)"] and not any(s["open"] for s in S) and all(s["h"] < 50 for s in S), S)
        check("modal: Video ideas section still there", any(h.startswith("Video ideas") for h in heads), heads)
        pg.click('#uplist [data-tog="inventory"]')
        S = pg.evaluate(SECS)
        check("modal: Inventory expands on click", S[0]["open"] and S[0]["cards"] == 1, S)
        open_modal()
        S = pg.evaluate(SECS)
        check("modal: the open section is remembered after a reload", S[0]["open"] and not S[1]["open"], S)
        url = pg.url
        pg.click('#uplist .upmenu[data-menu="formats"]')
        vis = pg.eval_on_selector('#uplist .shmenu[data-for="formats"]', "m => !m.hidden && m.getBoundingClientRect().height > 0")
        items = pg.eval_on_selector_all('#uplist .shmenu[data-for="formats"] button', "e => e.map(b => [b.innerText.trim(), b.disabled])")
        if os.environ.get("SHELVES_SHOT"):
            pg.screenshot(path=os.environ["SHELVES_SHOT"].replace(".png", "-menu.png"))
        check("card menu: opens without opening the project", vis and pg.url == url, (vis, pg.url))
        check("card menu: three moves plus Move to Done, the current shelf ticked and greyed",
              [i[0].replace("✓ ", "") for i in items] == ["Move to In production", "Move to Inventory", "Move to Parked", "Move to Done"] and items[1][1] and not items[2][1] and not items[3][1], items)
        pg.click('#uplist .shmenu[data-for="formats"] [data-shelf="parked"]')
        pg.wait_for_function("[...document.querySelectorAll('#uplist .shelfh')].some(b => b.innerText.includes('Parked (2)'))", timeout=15000)
        S = pg.evaluate(SECS)
        check("card menu: Move to Parked updates the counts in place", [s["label"] for s in S] == ["Inventory (0)", "Parked (2)", "Done (1)"] and pg.url == url, (S, pg.url))
        check("card menu: project.yaml now says parked", "  shelf: parked" in open(pyaml("formats"), encoding="utf-8").read())
        pg.click('#uplist [data-tog="inventory"]')
        open_modal()
        pg.click('#uplist [data-tog="done"]')
        pg.click('#uplist .upmenu[data-menu="jiuweihu3"]')
        note = pg.eval_on_selector('#uplist .shmenu[data-for="jiuweihu3"]', "m => m.innerText")
        check("card menu on a Done card says Done comes from the files", "Done comes from the files" in note, note)
        pg.keyboard.press("Escape")
        pg.click("#uplist h4")                                       # a click elsewhere closes the menu
        check("card menu: a click elsewhere closes it", pg.eval_on_selector('#uplist .shmenu[data-for="jiuweihu3"]', "m => m.hidden"))
        check("browser: no page errors", not errs, errs)
        br.close()


def main():
    setup()
    import ui
    html = open(os.path.join(PIPE, "bin", "ui.html"), encoding="utf-8").read()
    server_parts(ui)
    if shutil.which("node"):
        node_parts(html)
    else:
        skip("node checks", "node is not installed")
    set_line("etsy", None)
    port = free_port()
    pr = start_studio(port, "jiuweihu3")
    try:
        route_parts(port)
        browser_parts(port)
    finally:
        pr.terminate()
        try:
            pr.wait(10)
        except Exception:
            pr.kill()
    # Move to Done (Dec 8): waives the release stage with a reason, and the card is counted under Done
    r = ui.set_shelf({"id": "etsy", "shelf": "done"})
    etsy = open(pyaml("etsy"), encoding="utf-8").read()
    check("set_shelf done: release stage waived with the Projects menu reason", r.get("ok") and "Move to Done" in etsy and re.search(r"(?m)^  release: waived", etsy), (r, etsy[-400:]))
    check("set_shelf done: the card is counted under Done", next(p for p in ui.upcoming()["projects"] if p["id"] == "etsy")["shelf"] == "done")
    for f in ("bin/ui.py", "bin/ui.html", "tests/test_shelves.py", "templates/project.yaml"):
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
