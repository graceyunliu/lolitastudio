#!/usr/bin/env python3
"""Studio page tests (2026-11-28, Grace 01:12): (1) the shot drawer closes when she switches to a tab that does not use it
(Room, Cut, Story, ...), and coming back to Shots does not reopen it until a card is clicked; (2) in the Room, the
"... is thinking" and "Next: ..." chips keep their own height above the composer and never sit under it or under the
attach button, at her size (Chrome at 160%: a 1890 CSS px wide window, Room text 17 px).

    python3 tests/test_ui_tabs.py            (from the pipeline folder)

Headless Chromium through Playwright against a second Studio started from a throwaway copy (pipeline code and a copy of
jiuweihu4, no .env) on a free port; SKIPs where Playwright is not installed. Saves screenshots of both cases to
docs/usability/tabs-2026-11-28/ for Grace. No paid call, no Claude call; nothing in the real projects changes.
"""
import os, shutil, socket, subprocess, sys, tempfile, time, urllib.request

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix="uitabs-")
PIPE = os.path.join(TMP, "pipeline")
SHOTS = os.path.join(SRC, "docs", "usability", "tabs-2026-11-28")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{str(detail)[:600]}]"))


def setup():
    os.makedirs(os.path.join(PIPE, "projects"))
    for d in ("bin", "rules", "templates", "team", "universes"):
        if os.path.isdir(os.path.join(SRC, d)):
            shutil.copytree(os.path.join(SRC, d), os.path.join(PIPE, d), ignore=shutil.ignore_patterns("__pycache__", "*.bak*", "usage.jsonl", "setup.json"))
    for f in ("ideas.yaml",):
        if os.path.exists(os.path.join(SRC, f)):
            shutil.copy2(os.path.join(SRC, f), os.path.join(PIPE, f))
    # Dec 9: measure the code, not this Mac's state. Grace's Look (studio.yaml) changes with her mood and a
    # usage-limit pause (team/pause.json) puts a banner on screen; both moved the UX budget with no code change.
    with open(os.path.join(PIPE, "studio.yaml"), "w", encoding="utf-8") as fh:
        fh.write("skin: plain\n")
    if os.path.exists(os.path.join(PIPE, "team", "pause.json")):
        os.remove(os.path.join(PIPE, "team", "pause.json"))
    src, dst = os.path.join(SRC, "projects", "jiuweihu4"), os.path.join(PIPE, "projects", "jiuweihu4")
    for root, dirs, files in os.walk(src):
        dirs[:] = [x for x in dirs if x not in ("room", "__pycache__", "clips", "renders", "release", "chatgpt-set")]
        out = os.path.join(dst, os.path.relpath(root, src))
        os.makedirs(out, exist_ok=True)
        for f in files:
            shutil.copy2(os.path.join(root, f), os.path.join(out, f))   # real copies, never links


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


def start_studio(port):
    home = os.path.join(TMP, "home")
    os.makedirs(home, exist_ok=True)
    pythonpath = os.pathsep.join(dict.fromkeys([path for path in sys.path if path] + [os.environ.get("PYTHONPATH", "")]))
    env = {"HOME": home, "PATH": os.path.dirname(sys.executable) + os.pathsep + "/usr/bin:/bin", "TMPDIR": TMP, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": pythonpath}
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


HITS = """() => { const dr = document.querySelector('#drawer').getBoundingClientRect();
  const on = document.querySelector('#drawer').classList.contains('on');
  const hit = [...document.querySelectorAll('#tab-room *')].filter(e => { const r = e.getBoundingClientRect();
    return r.width > 0 && r.height > 0 && r.right > dr.left + 0.5 && r.left < dr.right && r.bottom > dr.top && r.top < dr.bottom; }).length;
  return {on, dopen: document.body.classList.contains('dopen'), hit, dr: [dr.left, dr.right, dr.width], W: innerWidth}; }"""

THINK = """() => { RM.running = true;
  const ts = new Date().toISOString();
  RM.lines = Array.from({length: 40}, (_, i) => ({id: 'm' + i, kind: 'say', speaker: i % 3 ? 'producer' : 'grace', ts,
    text: 'A long enough reply to fill the room so the chat column is under pressure, as on a real evening with many turns. ' + i}));
  RM.first = true;
  RM.inflight = [{avatar: '🎬', name: 'Creative director'}];
  RM.pending = [{name: 'Producer'}, {name: 'Growth'}, {name: 'R&D lead'}, {name: 'Chief of staff'}];
  renderRoom(true);
  const box = e => e.getBoundingClientRect();
  const comp = box(document.querySelector('.rcomp')), att = box(document.querySelector('.rcomp label.btn'));
  const chips = [...document.querySelectorAll('#rthink .rchip')].map(e => { const r = box(e); return [r.left, r.top, r.right, r.bottom]; });
  const think = box(document.querySelector('#rthink'));
  return {chips, comp: [comp.left, comp.top, comp.right, comp.bottom], att: [att.left, att.top, att.right, att.bottom],
          think: [think.top, think.bottom, think.height], font: getComputedStyle(document.querySelector('#rtext')).fontSize,
          text: [...document.querySelectorAll('#rthink .rchip')].map(e => e.innerText)}; }"""


def main():
    setup()
    sp = get_playwright()
    if not sp:
        if os.environ.get("LGC_SKIP_BROWSER") == "1":     # 2026-11-29: a missing browser fails unless skipped on purpose
            print("SKIP browser checks  (Playwright with Chromium is not installed here; skipped on purpose, LGC_SKIP_BROWSER=1)")
            return 0
        print("FAIL browser checks did not run: Playwright with Chromium is not installed here. Install it (python3 -m pip install --user playwright, then python3 -m playwright install chromium), or set LGC_SKIP_BROWSER=1 to skip them on purpose.")
        return 1
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    pr = start_studio(port)
    os.environ["TMPDIR"] = TMP
    os.makedirs(SHOTS, exist_ok=True)
    try:
        with sp() as p:
            try:
                br = p.chromium.launch()
            except Exception as e:                              # 2026-11-29: say so, never pass with nothing tested
                why = f"Chromium would not start: {str(e).splitlines()[0][:160]}"
                if os.environ.get("LGC_SKIP_BROWSER") == "1":
                    print(f"SKIP browser checks  ({why}; skipped on purpose, LGC_SKIP_BROWSER=1)")
                    return 0
                print(f"FAIL browser checks did not run: {why}. Install Chromium for Playwright (python3 -m playwright install chromium), or set LGC_SKIP_BROWSER=1 to skip them on purpose.")
                return 1
            errs = []
            for (w, h, scale, name) in ((1890, 1060, 1.6, "grace-160pct"), (1890, 560, 1.6, "grace-160pct-short"), (1181, 560, 1.6, "laptop-160pct"), (1512, 793, 1, "1512")):
                pg = br.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
                pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
                pg.goto(f"http://127.0.0.1:{port}/?project=jiuweihu4", wait_until="domcontentloaded")
                pg.wait_for_function("document.querySelector('#title').innerText.trim()!=='…'", timeout=30000)
                pg.evaluate("tab('shots')")
                pg.wait_for_timeout(500)
                pg.click('.card[data-id="S01"]')
                pg.wait_for_function("document.querySelector('#drawer').classList.contains('on')", timeout=15000)
                pg.wait_for_timeout(400)
                check(f"{name}: a card opens the drawer on Shots", pg.evaluate("document.body.classList.contains('dopen')"))
                pg.click('#tabs button[data-tab="room"]')
                pg.wait_for_timeout(900)
                r = pg.evaluate(HITS)
                check(f"{name}: switching to Room closes the drawer (#drawer not .on, body not .dopen)", not r["on"] and not r["dopen"], r)
                check(f"{name}: no element of the Room tab meets the drawer's rect", r["hit"] == 0, r)
                side = pg.evaluate("(()=>{const e=document.querySelector('.room .rside');const b=e.getBoundingClientRect();return [b.right, innerWidth]})()")
                check(f"{name}: the Room's side panel ends inside the window", side[0] <= side[1] + 0.5, side)
                pg.screenshot(path=os.path.join(SHOTS, f"room-after-drawer-{name}.png"))
                pg.click('#tabs button[data-tab="shots"]')
                pg.wait_for_timeout(600)
                check(f"{name}: back on Shots the drawer stays closed until a card is clicked",
                      not pg.evaluate("document.querySelector('#drawer').classList.contains('on')"))
                for t in ("cut", "story", "jobs"):
                    pg.click('#tabs button[data-tab="shots"]')
                    pg.wait_for_timeout(300)
                    pg.click('.card[data-id="S01"]')
                    pg.wait_for_timeout(500)
                    pg.click(f'#tabs button[data-tab="{t}"]') if pg.query_selector(f'#tabs button[data-tab="{t}"]:not([hidden])') else pg.evaluate(f"tab('{t}')")
                    pg.wait_for_timeout(300)
                    check(f"{name}: switching to {t} closes the drawer too", not pg.evaluate("document.querySelector('#drawer').classList.contains('on')"))
                pg.evaluate("tab('room')")
                pg.wait_for_timeout(700)
                pg.evaluate("document.querySelectorAll('.room').forEach(e=>e.style.setProperty('--x','1'))")
                t = pg.evaluate(THINK)
                pg.wait_for_timeout(200)
                check(f"{name}: Room text is 17px", t["font"] == "17px", t["font"])
                check(f"{name}: the thinking chips are on screen ({len(t['chips'])}: {', '.join(t['text'])[:80]})", len(t["chips"]) >= 2, t)
                below = [c for c in t["chips"] if c[3] > t["comp"][1] + 0.5]
                check(f"{name}: no chip reaches into the composer (chips end above its top border)", not below, (t["chips"], t["comp"]))
                over = [c for c in t["chips"] if c[2] > t["att"][0] and c[0] < t["att"][2] and c[3] > t["att"][1] and c[1] < t["att"][3]]
                check(f"{name}: no chip sits on the attach button", not over, (t["chips"], t["att"]))
                check(f"{name}: the chip row has its natural height", t["think"][2] >= max(c[3] for c in t["chips"]) - min(c[1] for c in t["chips"]), t["think"])
                pg.screenshot(path=os.path.join(SHOTS, f"room-thinking-{name}.png"))
                pg.close()
            check("no page errors", not errs, errs)
            br.close()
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
