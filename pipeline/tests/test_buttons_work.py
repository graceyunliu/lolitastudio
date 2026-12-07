#!/usr/bin/env python3
"""Every visible button does something (Dec 7). Grace clicked "Review" on a plan and "Go to Studio assignment" and nothing
happened; unit tests passed because nobody clicked. This clicks every visible, enabled button on every tab of a throwaway
Studio (same fixture as test_ui_tabs: a copy of jiuweihu4, no .env, no keys, free port) and fails any button after which
nothing observable changes: no dialog, no new tab or page, no scroll, no request, no change to the page, no toast.
A JavaScript error during a click also fails it (that is how the Review bug showed).

Safe by construction: the fixture has no provider keys and no Claude sign-in, every paid step asks for a cost window
first, and nothing here touches the real projects.

    python3 tests/test_buttons_work.py      (from the pipeline folder; part of `bin/check ui`)
"""
import json, os, socket, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SRC = os.path.dirname(HERE)

PROBE = r"""() => {
  window.__probe = {mut: 0, req: 0, err: []};
  new MutationObserver(m => { window.__probe.mut += m.length; }).observe(document.body, {subtree: true, childList: true, attributes: true, characterData: true});
  const f = window.fetch; window.fetch = (...a) => { window.__probe.req++; return f(...a); };
  window.addEventListener('error', e => window.__probe.err.push(String(e.message)));
  window.addEventListener('unhandledrejection', e => window.__probe.err.push(String(e.reason)));
  window.open = () => { window.__probe.req++; return null; };
}"""

BUTTONS = r"""(tab) => {
  const root = document.querySelector('#tab-' + tab); if (!root) return [];
  const shown = b => b.offsetParent && !b.closest('details:not([open])') && !b.disabled;
  return [...root.querySelectorAll('button')].filter(shown).map((b, i) => {
    b.dataset.qa = tab + '-' + i;
    return {id: b.dataset.qa, label: (b.textContent || b.title || '').trim().replace(/\s+/g, ' ').slice(0, 60)};
  });
}"""


def run(base):
    base.setup()
    sp = base.get_playwright()
    if not sp:
        if os.environ.get("LGC_SKIP_BROWSER") == "1":
            print("SKIP buttons  (Playwright with Chromium is not installed here; skipped on purpose, LGC_SKIP_BROWSER=1)")
            return 0
        print("FAIL button checks did not run: Playwright with Chromium is not installed. Install it (python3 -m pip install --user playwright, then python3 -m playwright install chromium), or set LGC_SKIP_BROWSER=1 to skip on purpose.")
        return 1
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    pr = base.start_studio(port)
    dead, broken, total = [], [], 0
    try:
        with sp() as p:
            br = p.chromium.launch()
            ctx = br.new_context(viewport={"width": 1512, "height": 793})
            ctx.on("page", lambda pg_: pg_.close())   # a button that opens a new tab counts as doing something
            pg = ctx.new_page()
            url = f"http://127.0.0.1:{port}/?project=jiuweihu4"
            for tab in ["room", "story", "refs", "scenes", "shots", "beats", "cut", "bridge", "jobs"]:
                pg.goto(url + "&tab=" + tab, wait_until="domcontentloaded")
                pg.wait_for_function("document.querySelector('#title').innerText.trim()!=='…'", timeout=30000)
                pg.wait_for_timeout(800)
                for b in pg.evaluate(BUTTONS, tab):
                    if not pg.query_selector(f'[data-qa="{b["id"]}"]'):   # the tab re-rendered: find the same button by its label
                        again = [x for x in pg.evaluate(BUTTONS, tab) if x["label"] == b["label"]]
                        if not again:
                            continue
                        b = again[0]
                    total += 1
                    pg.evaluate(PROBE)
                    pg.wait_for_timeout(900)   # background polling also changes the page: measure it first
                    idle = pg.evaluate("({mut: window.__probe.mut, req: window.__probe.req})")
                    pg.evaluate("window.__probe.mut = 0; window.__probe.req = 0; window.__probe.err = []")
                    before = pg.evaluate("({url: location.href, y: scrollY, modal: !!document.querySelector('#modal.on'), toast: (document.querySelector('#toast')||{}).textContent})")
                    try:
                        pg.click(f'[data-qa="{b["id"]}"]', timeout=3000)
                    except Exception as e:
                        broken.append(f"{tab}: '{b['label']}' could not be clicked ({str(e).splitlines()[0][:80]})")
                        continue
                    pg.wait_for_timeout(900)
                    after = pg.evaluate("({url: location.href, y: scrollY, modal: !!document.querySelector('#modal.on'), toast: (document.querySelector('#toast')||{}).textContent, probe: window.__probe})")
                    if after["probe"]["err"]:
                        broken.append(f"{tab}: '{b['label']}' threw {after['probe']['err'][0][:120]}")
                    elif (after["url"] == before["url"] and abs(after["y"] - before["y"]) < 2 and after["modal"] == before["modal"]
                          and after["toast"] == before["toast"] and after["probe"]["mut"] <= idle["mut"] * 1.5 + 3 and after["probe"]["req"] <= idle["req"]):
                        dead.append(f"{tab}: '{b['label']}' does nothing")
                    if after["modal"]:   # close any dialog it opened, then carry on from the same tab
                        pg.evaluate("document.querySelector('#modal').classList.remove('on')")
                    if after["url"].split("&tab=")[0] != before["url"].split("&tab=")[0] or f"tab={tab}" not in after["url"]:
                        pg.goto(url + "&tab=" + tab, wait_until="domcontentloaded")
                        pg.wait_for_function("document.querySelector('#title').innerText.trim()!=='…'", timeout=30000)
                        pg.wait_for_timeout(500)
            br.close()
    finally:
        pr.terminate()
    for x in broken + dead:
        print("FAIL " + x)
    print(f"{total} buttons clicked; {len(dead)} did nothing; {len(broken)} errored")
    return 1 if dead or broken else 0


def main():
    import test_ui_tabs as base
    try:
        return run(base)
    finally:
        __import__("shutil").rmtree(base.TMP, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
