#!/usr/bin/env python3
"""Stage E in the real page (Grace, Dec 10 2026), used like a person would: the Story tab opens Story concepts, the
cards the Showrunner drafted wait there, Add to the shelf writes one card to kb/story/concepts with its setting, Leave
out writes nothing, and Draft asks for a new batch (faked here: no Claude call). Screenshots:
docs/usability/story-concepts-2026-12-10/. Runs on a throwaway copy."""
import json
import os
import re
import shutil
import socket
import sys
import time

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_ui_tabs as base  # noqa: E402

SHOTS = os.path.join(base.SRC, "docs", "usability", "story-concepts-2026-12-10")
RESULTS = []
REF = "20261206_taobudiaoheng-nyc-reunion-fanedit"


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{str(detail)[:400]}]"))


def draft(cid, title, title_en, setting="modern"):
    return {"id": cid, "title": title, "title_en": title_en, "setting": setting, "origin": ["modern_romance"],
            "means": f"{title_en}: the mechanism in one line.", "story_uses": ["one use"], "how_to_shoot": ["one way"],
            "seen_in": [{"ref": REF, "what": "the hotel walk", "files": [f"kb/craft/sources/narrative-refs/{REF}_notes.txt"]}],
            "status": "waiting", "drafted_at": "2026-12-10T03:30:00"}


def fixture():
    root = base.TMP
    shelf = os.path.join(root, "kb", "story", "concepts")
    os.makedirs(shelf, exist_ok=True)
    shutil.copy(os.path.join(os.path.dirname(base.SRC), "kb", "story", "concepts", "README.md"), shelf)
    refs = os.path.join(root, "kb", "craft", "sources", "narrative-refs")
    os.makedirs(refs, exist_ok=True)
    shutil.copy(os.path.join(os.path.dirname(base.SRC), "kb", "craft", "sources", "narrative-refs", f"{REF}_notes.txt"), refs)
    os.makedirs(os.path.join(base.PIPE, "reports"), exist_ok=True)
    state = {"drafts": [draft("breakup-by-logistics", "只谈搬家", "A breakup told only through logistics"),
                        draft("unseen-reunion", "看不见的重逢", "A reunion one of them doesn't see", "any")],
             "last_batch": {"at": "2026-12-10T03:30:00", "cards": 2, "references": 39, "period_refs_left_out": ["a", "b"], "notes": ""}}
    json.dump(state, open(os.path.join(base.PIPE, "reports", "story-concept-drafts.json"), "w"), ensure_ascii=False)
    d = os.path.join(base.PIPE, "projects", "concepttest")
    for sub in ("source", "masters", "media"):
        os.makedirs(os.path.join(d, sub), exist_ok=True)
    yaml.safe_dump({"project": {"id": "concepttest", "title": "Concept test", "shelf": "production", "format": "narrative_short",
                                "modules": [], "aspect_ratio": "9:16", "media_root": "media"}, "gates": {}},
                   open(os.path.join(d, "project.yaml"), "w"), allow_unicode=True)
    open(os.path.join(d, "source", "idea.md"), "w").write("a modern story\n")
    return shelf


def main():
    base.setup()
    shelf = fixture()
    sp = base.get_playwright()
    if not sp:
        if os.environ.get("LGC_SKIP_BROWSER") == "1":
            print("SKIP story concepts UI (Playwright not installed; skipped on purpose)")
            return 0
        print("FAIL story concepts UI did not run: Playwright with Chromium is not installed.")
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
            pg.goto(f"http://127.0.0.1:{port}/?project=concepttest&tab=story", wait_until="domcontentloaded")
            pg.wait_for_selector("#concepts-open", state="attached", timeout=30000)
            pg.evaluate("document.querySelector('#concepts-open').closest('details').open = true")
            pg.click("#concepts-open")
            pg.wait_for_selector("#concepts [data-concept]", timeout=15000)
            head = pg.inner_text(".review-head")
            titles = pg.eval_on_selector_all("#concepts [data-concept] h3", "e => e.map(x => x.innerText)")
            check("Story concepts opens from the Story tab with the waiting cards", "2 waiting for you" in head and len(titles) == 2
                  and "只谈搬家" in titles[0], (head, titles))
            check("the shelf count shows the modern shelf", re.search(r"story shelf: \d+ period, \d+ modern, \d+ any", head), head)
            check("each card says its setting and where it was seen",
                  pg.inner_text('[data-concept="unseen-reunion"] .review-state') == "Any setting" and "the hotel walk" in pg.inner_text("#concepts"))
            pg.locator("#mbox").screenshot(path=os.path.join(SHOTS, "1-waiting-cards.png"))
            import urllib.request, urllib.error
            req = urllib.request.Request(f"http://127.0.0.1:{port}/api/story-concepts/decide?project=concepttest", method="POST",
                                         data=json.dumps({"id": "breakup-by-logistics", "decision": "approve",
                                                          "_actor": {"by": "grace", "via": "studio page"}}).encode(),
                                         headers={"Content-Type": "application/json", "X-Studio-Agent": "test"})
            try:
                forged = json.loads(urllib.request.urlopen(req, timeout=10).read())
            except urllib.error.HTTPError as exc:
                forged = json.loads(exc.read() or b"{}")
            check("a direct call claiming to be Grace is refused and the card keeps waiting",
                  not forged.get("ok") and "Only Grace" in (forged.get("msg") or "") and not os.path.exists(os.path.join(shelf, "breakup-by-logistics.md")), forged)
            pg.click('[data-concept="breakup-by-logistics"] [data-concept-decide="approve"]')
            path = os.path.join(shelf, "breakup-by-logistics.md")
            for _ in range(40):
                if os.path.exists(path):
                    break
                time.sleep(0.25)
            check("Add to the shelf writes the card, labelled modern", os.path.exists(path) and "library_setting: modern" in open(path).read())
            pg.wait_for_function("document.querySelectorAll('#concepts [data-concept]').length === 1", timeout=10000)
            pg.click('[data-concept="unseen-reunion"] [data-concept-decide="reject"]')
            pg.wait_for_selector("#concepts-draft", timeout=10000)
            check("Leave out writes nothing to the shelf", not os.path.exists(os.path.join(shelf, "unseen-reunion.md")))
            text = pg.inner_text("#concepts")
            check("with nothing waiting, Draft is offered and the decided cards are listed", "Draft up to ten" in pg.inner_text("#concepts-draft") and "Decided · 2" in text, text[:300])
            pg.locator("#mbox").screenshot(path=os.path.join(SHOTS, "2-draft-next.png"))
            sent = []

            def fake(route):                 # never start a real draft (it would call Claude)
                sent.append(route.request.url)
                route.fulfill(status=200, content_type="application/json", body='{"ok": true, "msg": "The Showrunner is reading your modern references."}')
            pg.route(re.compile(r"/api/story-concepts/draft"), fake)
            pg.click("#concepts-draft")
            for _ in range(40):
                if sent:
                    break
                time.sleep(0.1)
            check("Draft asks Studio for a new batch", bool(sent), sent)
            rec = json.load(open(os.path.join(base.PIPE, "reports", "story-concept-drafts.json")))["drafts"][0]
            check("the approval records Grace in the page", (rec.get("approved") or {}).get("by") == "grace", rec.get("approved"))
            check("browser: no page errors", not errs, errs)
            br.close()
    finally:
        pr.terminate()
    print(f"\n{sum(RESULTS)} passed, {len(RESULTS) - sum(RESULTS)} failed")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    finally:
        shutil.rmtree(base.TMP, ignore_errors=True)
