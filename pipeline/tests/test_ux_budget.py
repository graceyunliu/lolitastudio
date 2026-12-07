#!/usr/bin/env python3
"""Studio UX budget as a browser test (AGE-398). Runs bin/ux_check.js in a real Chromium on every tab of a throwaway
Studio (same fixture and helpers as test_ui_tabs: a copy of jiuweihu4, no .env, free port, no paid or Claude call).

Limits live in rules/ux-budget.yaml (first-screen words, one primary button, no internal words). Most tabs are over budget
today, so this works as a ratchet, the usual way to tighten a quality bar without breaking every build on day one:
  - the first run records each tab's numbers in rules/ux-baseline.json and passes;
  - later runs fail when a tab gets worse than its recorded numbers (more words beyond a small tolerance, more primary
    buttons, new internal words), or when a tab that was within budget falls out of it;
  - when a tab improves, the baseline is lowered to the new numbers, so the bar only moves one way.
Screenshots of every tab go to docs/usability/ux-budget/ as evidence.

    python3 tests/test_ux_budget.py      (from the pipeline folder; part of `bin/check ui`)
"""
import json, os, socket, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SRC = os.path.dirname(HERE)
BASELINE = os.path.join(SRC, "rules", "ux-baseline.json")
SHOTS = os.path.join(SRC, "docs", "usability", "ux-budget")
WORD_TOLERANCE = 10
VIEWPORT = {"width": 1512, "height": 793}


def measure(pg):
    code = open(os.path.join(SRC, "bin", "ux_check.js"), encoding="utf-8").read().strip()
    if code.endswith(";"):
        code = code[:-1]
    return pg.evaluate(f"async () => await {code}")


def compare(now, before, word_tolerance=WORD_TOLERANCE):
    """-> (failures, improved). Pure, so the ratchet rule is unit-testable without a browser."""
    fails, improved = [], {}
    for tab, r in now.items():
        b = before.get(tab)
        if not b:
            continue
        if r["words_above_fold"] > b["words_above_fold"] + word_tolerance:
            fails.append(f"{tab}: {r['words_above_fold']} first-screen words, was {b['words_above_fold']}")
        if r["primary"] > b["primary"]:
            fails.append(f"{tab}: {r['primary']} primary buttons, was {b['primary']}")
        new_words = [f for f in r["fails"] if f.startswith("internal words")]
        if new_words and not any(f.startswith("internal words") for f in b.get("fails", [])):
            fails.append(f"{tab}: {new_words[0]}")
        if b.get("pass") and not r["pass"]:
            fails.append(f"{tab}: was within budget, now {'; '.join(r['fails'])}")
        if r["words_above_fold"] < b["words_above_fold"] or r["primary"] < b["primary"] or (r["pass"] and not b.get("pass")):
            improved[tab] = r
    return fails, improved


def main():
    import test_ui_tabs as base   # fixture, Studio start-up and Playwright discovery (imported here: it makes a temp folder)
    try:
        return _run(base)
    finally:
        __import__("shutil").rmtree(base.TMP, ignore_errors=True)


def _run(base):
    base.setup()
    sp = base.get_playwright()
    if not sp:
        if os.environ.get("LGC_SKIP_BROWSER") == "1":
            print("SKIP UX budget  (Playwright with Chromium is not installed here; skipped on purpose, LGC_SKIP_BROWSER=1)")
            return 0
        print("FAIL UX budget did not run: Playwright with Chromium is not installed. Install it (python3 -m pip install --user playwright, then python3 -m playwright install chromium), or set LGC_SKIP_BROWSER=1 to skip on purpose.")
        return 1
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    pr = base.start_studio(port)
    os.makedirs(SHOTS, exist_ok=True)
    try:
        with sp() as p:
            br = p.chromium.launch()
            pg = br.new_page(viewport=VIEWPORT)
            pg.goto(f"http://127.0.0.1:{port}/?project=jiuweihu4", wait_until="domcontentloaded")
            pg.wait_for_function("document.querySelector('#title').innerText.trim()!=='…'", timeout=30000)
            now = measure(pg)
            for tab in now:
                pg.evaluate(f"tab({json.dumps(tab)})")
                pg.wait_for_timeout(600)
                pg.screenshot(path=os.path.join(SHOTS, f"{tab}.png"))
            br.close()
    finally:
        pr.terminate()
    for tab, r in sorted(now.items()):
        print(("PASS " if r["pass"] else "OVER ") + f"{tab}: {r['words_above_fold']} words, {r['primary']} primary" + ("" if r["pass"] else f"  ({'; '.join(r['fails'])})"))
    if not os.path.isfile(BASELINE):
        json.dump(now, open(BASELINE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"Baseline recorded in rules/ux-baseline.json ({sum(r['pass'] for r in now.values())} of {len(now)} tabs within budget). Later runs fail if a tab gets worse.")
        return 0
    before = json.load(open(BASELINE, encoding="utf-8"))
    fails, improved = compare(now, before)
    for f in fails:
        print("FAIL " + f)
    if improved and not fails:
        before.update(improved)
        json.dump(before, open(BASELINE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("Baseline lowered for: " + ", ".join(sorted(improved)))
    print(f"{sum(r['pass'] for r in now.values())} of {len(now)} tabs within budget; {len(fails)} regressions")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
