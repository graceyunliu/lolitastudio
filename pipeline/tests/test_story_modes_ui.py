#!/usr/bin/env python3
"""Story modes and character references in the real page (Grace, Dec 10 2026), used like a person would:
the Story tab offers "Keep my story as written" and "Suggest other directions too" instead of one Assign button;
choosing one is saved on the project; a Suggest review shows her story as card 1 and Studio's suggestions with the
way each differs; References can add an upload for a bible character. Screenshots: docs/usability/story-modes-2026-12-10/.
No paid call, no Claude call; runs on a throwaway copy."""
import base64
import os
import socket
import sys
import time

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_ui_tabs as base  # noqa: E402

SHOTS = os.path.join(base.SRC, "docs", "usability", "story-modes-2026-12-10")
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFBQIAX8jx0gAAAABJRU5ErkJggg==")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{str(detail)[:400]}]"))


def fixture():
    d = os.path.join(base.PIPE, "projects", "storytest")
    for sub in ("source", "structure", "bibles", "masters", "media"):
        os.makedirs(os.path.join(d, sub), exist_ok=True)
    yaml.safe_dump({"project": {"id": "storytest", "title": "Story test", "shelf": "production", "format": "narrative_short",
                                "modules": [], "aspect_ratio": "16:9", "media_root": "media"}, "gates": {}},
                   open(os.path.join(d, "project.yaml"), "w"), allow_unicode=True)
    open(os.path.join(d, "source", "idea.md"), "w").write("罗真 and 杨也 meet again in her Shanghai apartment.\n")
    yaml.safe_dump({"characters": {"罗真": {"face": "x"}, "奶牛猫": {"look": "cow cat"}}},
                   open(os.path.join(d, "bibles", "characters.yaml"), "w"), allow_unicode=True)
    open(os.path.join(base.TMP, "ref.png"), "wb").write(PNG)
    return d


SAMPLE = {"title": "罗真与杨也", "story_mode": "suggest", "open_questions": [], "creative_constraints": [],
          "library": {"setting": "modern", "fitting": 1, "left_out_recent": 3, "shelf": {"period": 104, "modern": 0, "any": 63},
                      "gap": "Only one modern card fits; the suggestion is invented."},
          "directions": [{"id": "yours", "origin": "grace", "label": "Your story", "title": "Her version", "hook": "As written",
                          "premise": "p", "source_brief": "b", "setting": "modern", "used": [], "invented": []},
                         {"id": "s1", "origin": "studio", "label": "Studio's suggestion", "title": "His side", "hook": "h",
                          "premise": "p", "source_brief": "b", "setting": "modern", "differs_by": "point_of_view",
                          "difference": "Told from his side of the door.", "used": [], "invented": ["new"]}]}


def main():
    base.setup()
    d = fixture()
    sp = base.get_playwright()
    if not sp:
        if os.environ.get("LGC_SKIP_BROWSER") == "1":
            print("SKIP story modes UI (Playwright not installed; skipped on purpose)")
            return 0
        print("FAIL story modes UI did not run: Playwright with Chromium is not installed.")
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
            pg.goto(f"http://127.0.0.1:{port}/?project=storytest&tab=story", wait_until="domcontentloaded")
            pg.wait_for_selector("#preproduction [data-storymode]", timeout=30000)
            labels = pg.eval_on_selector_all("#preproduction [data-storymode]", "e => e.map(b => b.innerText.trim())")
            check("Story tab: two choices instead of one Assign button",
                  labels == ["Keep my story as written", "Suggest other directions too"] and not pg.query_selector("#prepro-run"), labels)
            idea = pg.eval_on_selector_all("[data-devmode]", "e => e.map(b => b.innerText.trim())")
            check("idea panel: the same two choices; nothing starts the brief without one",
                  idea == ["Keep my story as written", "Suggest other directions too"] and "Start with the source brief" not in pg.inner_text("body"), idea)
            pg.screenshot(path=os.path.join(SHOTS, "1-story-choice.png"), full_page=True)
            pg.click('#preproduction [data-storymode="keep"]')
            for _ in range(40):
                mode = ((yaml.safe_load(open(os.path.join(d, "project.yaml"))) or {}).get("project") or {}).get("story_mode")
                if mode:
                    break
                time.sleep(0.25)
            check("choosing Keep is saved on the project", mode == "keep", mode)

            pg.evaluate(f"(a) => {{ const box = document.createElement('div'); box.id = 'sample'; box.innerHTML = artifactReview('develop_source', a); document.body.prepend(box); }}", SAMPLE)
            cards = pg.eval_on_selector_all("#sample .direction-card .review-state", "e => e.map(x => x.innerText.trim())")
            text = pg.inner_text("#sample")
            check("Suggest review: her story is card 1, then Studio's suggestion", cards == ["Your story", "Studio's suggestion"], cards)
            check("Suggest review: the suggestion says how it differs", "Point of view: Told from his side of the door." in text, text[:300])
            check("Suggest review: the shelf and the library gap are shown",
                  "104 period, 0 modern, 63 any" in text and "Only one modern card fits" in text and "3 left out" in text, text[:400])
            check("Suggest review: setting comes from her source, no setting picker",
                  "Setting: Modern (from your source)" in text and not pg.query_selector("#sample select[data-direction-setting]"))
            pg.locator("#sample").screenshot(path=os.path.join(SHOTS, "2-suggest-review.png"))
            pg.evaluate("document.getElementById('sample').remove()")

            pg.evaluate("tab('refs')")
            pg.set_input_files("#reffile", os.path.join(base.TMP, "ref.png"))
            pg.wait_for_selector("#refnew [data-rc]", timeout=10000)
            options = pg.eval_on_selector_all("#refnew [data-rc] option", "e => e.map(o => o.innerText.trim())")
            check("References upload: can say which bible character it is for", "For 罗真" in options and "For 奶牛猫" in options, options)
            pg.select_option("#refnew [data-rc]", "奶牛猫")
            pg.fill("#refnew [data-rn]", "cat")
            pg.screenshot(path=os.path.join(SHOTS, "3-reference-for.png"))
            pg.click("#refadd")
            for _ in range(40):
                masters = (yaml.safe_load(open(os.path.join(d, "project.yaml"))) or {}).get("masters") or []
                if masters:
                    break
                time.sleep(0.25)
            check("the upload is saved as 奶牛猫's reference", any(m.get("id") == "cat" and m.get("character") == "奶牛猫" for m in masters), masters)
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
