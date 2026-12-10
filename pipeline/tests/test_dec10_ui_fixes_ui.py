#!/usr/bin/env python3
"""The Dec 8 redo-log fixes in the real page, used like a person would (Grace, Dec 10 2026).

    AGE-425  a prompt waiting on Grace shows "Prompt ready to review" with a Review button on its own beat card, and the
             NEXT line for a Studio assignment opens the tab the work is on.
    AGE-426  redrawing the Beats tab replaces only the beat that changed; the others stay (video, typing, scroll).
    AGE-428  the Scenes tab has Run blocking and Rebuild sheets, and says when each last ran.

    python3 tests/test_dec10_ui_fixes_ui.py            (from the pipeline folder)

Headless Chromium through Playwright against a second Studio on a throwaway copy of jiuweihu4. Screenshots:
docs/usability/dec10-fixes-2026-12-10/. No paid call, no Claude call; nothing in the real projects changes.
"""
import os
import socket
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_ui_tabs as base  # noqa: E402

SHOTS = os.path.join(base.SRC, "docs", "usability", "dec10-fixes-2026-12-10")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{str(detail)[:400]}]"))


BEATS = """(titles) => {
  const sh = S.shots[0] ? S.shots[0].id : "S01";
  const mk = (id, title) => ({id, title, shots: [sh], t0: 0, t1: 4, duration: 4, billed_s: 4, min_s: 4, max_s: 15, model: "seedance_dreamina",
    takes: [], rejected: [], keeper_take: null, takes_meta: [], segments: [[sh, 0, 4]], start: null, end: null, chain: false, anchor: sh,
    start_src: "approved start", end_src: "", missing: [], jobs: [], intro: "intro", prompt_custom: "", prompt_auto: "auto prompt " + id,
    prompt_provenance: {}, revision_required: false, look: "", look_source: "project", hold_on: false, hold: "", hold_possible: true});
  S.beats = titles.map((t, i) => mk("G" + (i + 1), t));
  CAPT = [{id: "task_p2", capability: "write_group_prompt", status: "needs_approval", scope: {group: "G2"}}];
  tab("beats"); renderBeats();
  return document.querySelectorAll("#beats .beat").length; }"""


def main():
    base.setup()
    sp = base.get_playwright()
    if not sp:
        if os.environ.get("LGC_SKIP_BROWSER") == "1":
            print("SKIP Dec 10 fixes UI (Playwright not installed; skipped on purpose)")
            return 0
        print("FAIL Dec 10 fixes UI did not run: Playwright with Chromium is not installed.")
        return 1
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    pr = base.start_studio(port)
    os.makedirs(SHOTS, exist_ok=True)
    try:
        with sp() as p:
            br = p.chromium.launch()
            pg = br.new_page(viewport={"width": 1512, "height": 900})
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
            pg.goto(f"http://127.0.0.1:{port}/?project=jiuweihu4&tab=scenes", wait_until="domcontentloaded")
            pg.wait_for_selector("#scenetools #scblock", timeout=30000)
            t = pg.inner_text("#scenetools")
            check("Scenes tab has Run blocking and Rebuild sheets, and no last-run text before anything ran",
                  pg.query_selector("#scsheets") is not None and "last run" not in t and "rebuilt" not in t, t)
            pg.click("#scsheets")
            pg.wait_for_function("document.querySelector('#scenetools')?.innerText.includes('Sheets rebuilt')", timeout=60000)
            check("Rebuild sheets says when it ran", "Sheets rebuilt" in pg.inner_text("#scenetools"), pg.inner_text("#scenetools"))
            pg.click("#scblock")
            pg.wait_for_function("document.querySelector('#scenetools')?.innerText.includes('Blocking last run')", timeout=120000)
            t = pg.inner_text("#scenetools")
            check("Run blocking says when it ran and shows what it said", "Blocking last run" in t and pg.query_selector("#scblockout") is not None, t[:300])
            pg.locator("#tab-scenes").screenshot(path=os.path.join(SHOTS, "1-scenes-tools.png"))

            pg.goto(f"http://127.0.0.1:{port}/?project=jiuweihu4&tab=beats", wait_until="domcontentloaded")
            pg.wait_for_selector("#beats", state="attached", timeout=30000)
            time.sleep(1)
            n = pg.evaluate(BEATS, ["First beat", "Second beat", "Third beat", "Fourth beat"])
            check("four beat cards are on the page", n == 4, n)
            card = pg.inner_text("#beat-G2")
            check("the beat with a prompt waiting says Prompt ready to review, with a Review button",
                  "Prompt ready to review" in card and pg.query_selector("#beat-G2 [data-prod=review-prompt]") is not None, card[:300])
            check("a beat with nothing waiting does not say it", "Prompt ready to review" not in pg.inner_text("#beat-G1"), pg.inner_text("#beat-G1")[:200])
            pg.locator("#beat-G2").screenshot(path=os.path.join(SHOTS, "2-beat-prompt-ready.png"))

            pg.evaluate("""() => { S.next_list = [{text: "You: review and approve a video prompt on the Beats tab", kind: "task_approval", tab: "beats", blocked: false}];
              S.next = S.next_list[0].text; tab("story"); renderHeader(); }""")
            pg.click("#next .ln")
            check("the NEXT line for a Studio assignment opens the tab it names", pg.evaluate("curTab()") == "beats", pg.evaluate("curTab()"))

            # AGE-426: redraw in place
            pg.evaluate("""() => { document.querySelector('#beat-G4').__keep = 'yes'; document.querySelector('#beat-G1').__keep = 'yes';
              const sc = document.scrollingElement; document.body.style.minHeight = '5000px'; sc.scrollTop = 200; window.__top = sc.scrollTop; }""")
            pg.evaluate("""() => { S.beats[0].title = 'First beat, renamed'; renderBeats(); }""")
            r = pg.evaluate("""() => ({g1: document.querySelector('#beat-G1').__keep || '', g4: document.querySelector('#beat-G4').__keep || '',
              g1title: document.querySelector('#beat-G1 h3').innerText, top: document.scrollingElement.scrollTop, want: window.__top})""")
            check("only the beat that changed was replaced", r["g1"] == "" and r["g4"] == "yes" and r["g1title"] == "First beat, renamed", r)
            check("the scroll position stays", r["want"] == 200 and r["top"] == r["want"], r)
            pg.evaluate("""() => { const t = document.querySelector('#beat-G4 textarea'); for (let d = t.closest('details'); d; d = d.parentElement && d.parentElement.closest('details')) d.open = true; t.focus(); t.value = 'typed by Grace'; S.beats[3].title = 'Fourth, changed'; renderBeats(); }""")
            kept = pg.evaluate("""() => ({v: document.querySelector('#beat-G4 textarea').value, title: document.querySelector('#beat-G4 h3').innerText})""")
            check("a card Grace is typing in is not replaced under her", kept["v"] == "typed by Grace" and kept["title"] != "Fourth, changed", kept)
            pg.evaluate("""() => { document.activeElement.blur(); renderBeats(); }""")
            check("once she leaves it, the next redraw brings the change in", pg.evaluate("document.querySelector('#beat-G4 h3').innerText") == "Fourth, changed")
            pg.evaluate("""() => { document.querySelector('#beat-G4').__keep = 'yes'; renderBeats(); }""")
            same = pg.evaluate("""() => document.querySelector('#beat-G4').__keep || ''""")
            check("a redraw with nothing changed leaves every beat as it was", same == "yes", same)
            pg.evaluate("""() => { S.beats.push(Object.assign({}, S.beats[0], {id: 'G5', title: 'Fifth'})); renderBeats(); }""")
            check("a new beat is added", pg.evaluate("document.querySelectorAll('#beats .beat').length") == 5)
            check("the page has no script errors", not errs, errs)
            br.close()
    finally:
        pr.terminate()
    print(f"\n{sum(RESULTS)}/{len(RESULTS)} checks passed")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
