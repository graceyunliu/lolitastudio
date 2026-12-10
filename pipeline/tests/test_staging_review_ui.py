#!/usr/bin/env python3
"""The staging step in the real page (AGE-445, Dec 10 2026), used like a person would: the step header says five approvals,
a running staging step says "scene 2 of 3" and is never "rejected" with an Assign button, the review shows one card per scene
(top-down map, the sheet in plain lines, advice beside it), a scene Studio still refuses cannot be approved, Grace approves
scenes one at a time, and Change sends only that scene back with her words. Screenshots: docs/usability/staging-review-2026-12-10/.
No paid call, no Claude call; a throwaway copy."""
import copy
import os
import re
import socket
import sys
import time

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_ui_tabs as base  # noqa: E402
import test_staging_step as fx  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(HERE), "bin"))
SHOTS = os.path.join(base.SRC, "docs", "usability", "staging-review-2026-12-10")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{str(detail)[:400]}]"))


def fixture():
    d = os.path.join(base.PIPE, "projects", "stgtest")
    fx.project(d)
    p = os.path.join(d, "project.yaml")
    doc = yaml.safe_load(open(p, encoding="utf-8"))
    doc["project"].update({"id": "stgtest", "shelf": "production", "format": "narrative_short", "media_root": "media", "story_mode": "keep"})
    doc["gates"] = {}
    yaml.safe_dump(doc, open(p, "w", encoding="utf-8"), allow_unicode=True)
    os.makedirs(os.path.join(d, "masters"), exist_ok=True)
    os.makedirs(os.path.join(d, "media"), exist_ok=True)
    root = os.path.dirname(base.PIPE)
    for rel in ("kb/craft/staging.md", "kb/craft/dialogue-scenes.md", "kb/craft/camera-moves.md"):
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, "w").write("fixture\n")
    return d


def main():
    base.setup()
    d = fixture()
    import capability_tasks as tasks
    import staging_step as SG
    sp = base.get_playwright()
    if not sp:
        if os.environ.get("LGC_SKIP_BROWSER") == "1":
            print("SKIP staging review UI (Playwright not installed; skipped on purpose)")
            return 0
        print("FAIL staging review UI did not run: Playwright with Chromium is not installed.")
        return 1
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    pr = base.start_studio(port)
    os.makedirs(SHOTS, exist_ok=True)
    time.sleep(2)
    task = tasks.prepare("stgtest", "staging", scope={"project": "stgtest"}, runner="test", pipe=base.PIPE)
    tasks.transition("stgtest", task["id"], "running", pipe=base.PIPE)
    tasks.set_progress("stgtest", task["id"], "Staging director · scene 2 of 3 · drafting", pipe=base.PIPE)
    try:
        with sp() as p:
            br = p.chromium.launch()
            pg = br.new_page(viewport={"width": 1512, "height": 900})
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
            pg.goto(f"http://127.0.0.1:{port}/?project=stgtest&tab=story", wait_until="domcontentloaded")
            pg.wait_for_selector("#prepro-progress", timeout=30000)
            box = pg.inner_text("#preproduction")
            check("header says five approvals", "Five approvals to a production-ready plan" in box, box[:300])
            check("a running step says which scene it is on", "scene 2 of 3" in pg.inner_text("#prepro-progress"), pg.inner_text("#prepro-progress"))
            check("a running staging step says working, never rejected, and offers no Assign",
                  "working" in box and "rejected" not in box.lower() and "Assign Staging" not in box, box[:400])
            pg.locator("#preproduction").screenshot(path=os.path.join(SHOTS, "1-working.png"))

            by_id = {str(r["id"]): r for r in fx.SCENES}
            result = {"pieces": {"s1": copy.deepcopy(fx.GOOD), "s2": copy.deepcopy(fx.NO_BYSTANDER), "s3": copy.deepcopy(fx.NO_MASTER)}, "errors": {}}
            tasks.save_artifact("stgtest", task["id"], SG.build_artifact(by_id, result), pipe=base.PIPE)
            tasks.transition("stgtest", task["id"], "needs_approval", detail="staged", pipe=base.PIPE)
            pg.evaluate("load()")
            pg.wait_for_selector("#preproduction [data-capapply]", timeout=20000)
            pg.click("#preproduction [data-capapply]")
            pg.wait_for_selector(".stg-scene", timeout=15000)
            check("one card per scene", pg.eval_on_selector_all(".stg-scene", "e => e.length") == 3)
            check("each card has a top-down map", pg.eval_on_selector_all(".stg-scene .stg-map svg", "e => e.length") == 3)
            plain = pg.inner_text(".stg-scene")
            check("the sheet reads in plain lines, no field names", "cameras" not in plain and "bystanders" not in plain and "{" not in plain, plain[:300])
            check("advice sits beside the sheet", "Worth a look" in pg.inner_text('[data-stg="s3"]') and "Worth a look" not in pg.inner_text('[data-stg="s1"]'), pg.inner_text('[data-stg="s3"]')[:300])
            check("a scene Studio still refuses cannot be approved", pg.is_disabled('[data-stg-approve="s2"]') and "Studio still refuses" in pg.inner_text('[data-stg="s2"]'))
            check("the step cannot be approved before every scene is", pg.is_disabled("#capapprove"))
            check("header counts scenes", "0 of 3 scenes approved" in pg.inner_text(".review-focus"), pg.inner_text(".review-focus"))
            pg.locator("#mbox").screenshot(path=os.path.join(SHOTS, "2-review.png"))

            pg.click('[data-stg-approve="s1"]')
            pg.wait_for_function("document.querySelector('[data-stg=\"s1\"]')?.innerText.includes('Approved by')", timeout=15000)
            check("Grace approves one scene alone", "1 of 3 scenes approved" in pg.inner_text(".review-focus") and not pg.query_selector('[data-stg-approve="s1"]'))
            check("the others stay waiting", pg.query_selector('[data-stg-approve="s3"]') is not None)
            saved = yaml.safe_load(open(SG._state_path(d, tasks.load_task("stgtest", task["id"], base.PIPE)), encoding="utf-8"))
            check("who approved is recorded", saved["s1"]["approved_by"] == "grace" and saved["s1"]["approved_at"], saved)
            sent = []

            def fake_change(route):             # never redo a scene for real (it would call Claude)
                sent.append(route.request.post_data_json)
                route.fulfill(status=200, content_type="application/json", body='{"ok": true, "msg": "The Staging director is redoing this scene."}')
            pg.route(re.compile(r"/api/staging/change-scene"), fake_change)
            pg.click('[data-stg-change="s3"]')
            pg.fill('[data-stg="s3"] textarea', "put the cat back on the mat")
            pg.locator("#mbox").screenshot(path=os.path.join(SHOTS, "3-change-box.png"))
            pg.click('text="Send back this scene"')
            for _ in range(40):
                if sent:
                    break
                time.sleep(0.1)
            check("Change sends only that scene with her words", sent and sent[0].get("scene") == "s3" and sent[0].get("note") == "put the cat back on the mat"
                  and sent[0].get("task") == task["id"], sent)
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
        __import__("shutil").rmtree(base.TMP, ignore_errors=True)
