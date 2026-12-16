#!/usr/bin/env python3
"""Browser test, Dec 16 (AGE-454): the Weekly moments list in Demand Research. Throwaway Studio, seeded moment store,
no GitHub token (so the page asks for one), no Claude call.

    python3 tests/test_moments_ui.py      (from the pipeline folder)
"""
import os, socket, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin"))
import test_ui_tabs as T
import moments as M


def report(date, *rows):
    return {"run": {"date": date, "top20_likes": 5}, "moments": [{"title": t, "want": f"想看{t}", "angle": "克制地拍", "lane": "古风/仙侠",
            "tag": "gap", "support": n, "samples": [{"text": "c", "likes": 9, "date": date, "video": "v", "url": "u"}]} for t, n in rows]}


def main():
    T.setup()
    home = os.path.join(T.PIPE, "demand_research", "moments")
    M.add_report(report("2026-12-07", ("师父的背影", 2), ("雪夜重逢", 4), ("红线", 5)), home=home)
    M.add_report(report("2026-12-14", ("师父的背影", 2)), home=home)
    sp = T.get_playwright()
    if not sp:
        print("SKIP browser checks (Playwright not installed)" if os.environ.get("LGC_SKIP_BROWSER") == "1" else "FAIL Playwright not installed")
        return 0 if os.environ.get("LGC_SKIP_BROWSER") == "1" else 1
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    pr = T.start_studio(port)
    try:
        with sp() as p:
            br = p.chromium.launch()
            pg = br.new_page(viewport={"width": 1400, "height": 900})
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
            pg.goto(f"http://127.0.0.1:{port}/demand-research?view=moments", wait_until="domcontentloaded")
            pg.wait_for_selector("[data-moment]", timeout=30000)
            titles = pg.locator("[data-moment] h3").all_inner_texts()
            T.check("New lists the three moments over the bar, most people first", titles[0] == "红线" and sorted(titles[1:]) == sorted(["雪夜重逢", "师父的背影"]), titles)
            T.check("a moment seen twice says so", "Seen 2 weeks" in pg.inner_text('[data-moment="M001"]'))
            T.check("the rail shows the new count", "3 new" in pg.inner_text("#dr-nav"))
            T.check("without a token the page asks for one", pg.is_visible("#gh-key"))
            pg.click('[data-moment="M002"] [data-mdo="later"]')
            pg.wait_for_function("!document.querySelector('[data-moment=\"M002\"]')", timeout=10000)
            pg.click('[data-moment="M003"] [data-mdo="dismiss"]')
            pg.click('[data-moment="M003"] [data-reason="Seen it everywhere"]')
            pg.wait_for_function("!document.querySelector('[data-moment=\"M003\"]')", timeout=10000)
            pg.click('[data-mfilter="dismissed"]')
            pg.wait_for_selector('[data-moment="M003"]', timeout=10000)
            T.check("Not for me keeps her reason", "Seen it everywhere" in pg.inner_text('[data-moment="M003"]'))
            store = {m["id"]: m for m in M.load(home)["moments"]}
            T.check("decisions record who made them", store["M003"]["decided_by"] and store["M002"]["state"] == "later", store["M003"].get("decided_by"))
            pg.click('[data-mfilter="all"]')
            pg.wait_for_selector('[data-mfilter="all"][aria-pressed="true"]', timeout=10000)
            T.check("the chosen filter keeps its label visible", pg.inner_text('[data-mfilter="all"]').startswith("All"))
            T.check("a flat trend shows no arrow", "Seen 2 weeks · 2 · 2" in pg.inner_text('[data-moment="M001"]'))
            pg.screenshot(path=os.path.join(T.TMP, "moments.png"))
            T.check("no page errors", not errs, errs)
            br.close()
    finally:
        pr.terminate()
    ok = sum(T.RESULTS); print(f"\n{ok} passed, {len(T.RESULTS) - ok} failed")
    return 0 if all(T.RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
