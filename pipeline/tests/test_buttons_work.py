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
OUT = os.path.join(SRC, "docs", "usability", "buttons")   # evidence: report.md plus a screenshot of every failure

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
    dead, broken, total, clicked = [], [], 0, []
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith(".png"):
            os.remove(os.path.join(OUT, f))
    try:
        with sp() as p:
            br = p.chromium.launch()
            ctx = br.new_context(viewport={"width": 1512, "height": 793})
            pg = ctx.new_page()
            ctx.on("page", lambda pg_: pg_.close() if pg_ is not pg else None)   # a button that opens a new tab counts as doing something
            asked = []
            def on_dialog(d):   # a confirm ("Remove luna?") counts as doing something; always cancel, so nothing is deleted
                asked.append(d.message)
                d.dismiss()
            pg.on("dialog", on_dialog)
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
                    asked_before = len(asked)
                    before = pg.evaluate("({url: location.href, y: scrollY, modal: !!document.querySelector('#modal.on'), toast: (document.querySelector('#toast')||{}).textContent})")
                    try:
                        try:
                            # like a person: bring it to the middle of the screen first, clear of the sticky header
                            pg.evaluate("(id) => document.querySelector(`[data-qa=\"${id}\"]`).scrollIntoView({block: 'center'})", b["id"])
                            pg.click(f'[data-qa="{b["id"]}"]', timeout=3000)
                        except Exception:
                            pg.wait_for_timeout(1500)   # a message may be fading over it: a person would wait too
                            if not pg.query_selector(f'[data-qa="{b["id"]}"]'):
                                # Dec 9: the last click's load() re-rendered the tab after we found this button (state now takes
                                # longer); a person would find the same button again, so find it by its label
                                again = [x for x in pg.evaluate(BUTTONS, tab) if x["label"] == b["label"]]
                                if again:
                                    b = again[0]
                            pg.click(f'[data-qa="{b["id"]}"]', timeout=3000)
                    except Exception as e:
                        cover = pg.evaluate("""(id) => { const b = document.querySelector(`[data-qa="${id}"]`); if (!b) return 'it disappeared';
                            const r = b.getBoundingClientRect(); if (!r.width) return 'it has no size';
                            const e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
                            return e === b || b.contains(e) ? 'not covered' : 'covered by ' + (e ? (e.id ? '#' + e.id : e.tagName.toLowerCase() + '.' + String(e.className).split(' ')[0]) : 'nothing (off screen)'); }""", b["id"])
                        e = Exception(f"{cover}; {str(e).splitlines()[0][:60]}")
                        broken.append(f"{tab}: '{b['label']}' could not be clicked ({str(e).splitlines()[0][:80]})")
                        clicked.append((tab, b["label"], "could not click"))
                        continue
                    pg.wait_for_timeout(900)
                    after = pg.evaluate("({url: location.href, y: scrollY, modal: !!document.querySelector('#modal.on'), toast: (document.querySelector('#toast')||{}).textContent, probe: window.__probe})")
                    shot = os.path.join(OUT, f"{tab}-{len(clicked):03d}.png")
                    if after["probe"]["err"]:
                        broken.append(f"{tab}: '{b['label']}' threw {after['probe']['err'][0][:120]}")
                        pg.screenshot(path=shot); clicked.append((tab, b["label"], "error: " + after["probe"]["err"][0][:80], os.path.basename(shot)))
                    elif len(asked) > asked_before:
                        clicked.append((tab, b["label"], "asked to confirm (cancelled by the test)"))
                    elif (after["url"] == before["url"] and abs(after["y"] - before["y"]) < 2 and after["modal"] == before["modal"]
                          and after["toast"] == before["toast"] and after["probe"]["mut"] <= idle["mut"] * 1.5 + 3 and after["probe"]["req"] <= idle["req"]):
                        dead.append(f"{tab}: '{b['label']}' does nothing")
                        pg.screenshot(path=shot); clicked.append((tab, b["label"], "does nothing", os.path.basename(shot)))
                    else:
                        what = "opened a dialog" if after["modal"] and not before["modal"] else "changed tab or page" if after["url"] != before["url"] \
                            else "showed a message" if after["toast"] != before["toast"] else "scrolled" if abs(after["y"] - before["y"]) >= 2 \
                            else "sent a request" if after["probe"]["req"] > idle["req"] else "changed the page"
                        clicked.append((tab, b["label"], what))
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
    import datetime
    rows = "\n".join(f"| {r[0]} | {r[1] or '(icon)'} | {r[2]} | {r[3] if len(r) > 3 else ''} |" for r in clicked)
    with open(os.path.join(OUT, "report.md"), "w", encoding="utf-8") as fh:
        fh.write(f"# Every button clicked ({datetime.datetime.now():%Y-%m-%d %H:%M})\n\nThrowaway copy of jiuweihu4, 1512x793. "
                 f"{total} buttons clicked; {len(dead)} did nothing; {len(broken)} errored.\n\n| Tab | Button | What happened | Screenshot |\n|---|---|---|---|\n{rows}\n")
    return 1 if dead or broken else 0


def main():
    import test_ui_tabs as base
    try:
        return run(base)
    finally:
        __import__("shutil").rmtree(base.TMP, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
