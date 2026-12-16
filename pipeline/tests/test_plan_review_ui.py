#!/usr/bin/env python3
"""The shot plan step in the real page (Grace, Dec 10 2026, after the luozhen-yangye-3 plan test), used like a person would:
while the step runs, the Story tab says which seat and which round it is on; when it comes back with problems, the review
never says "Validated and ready", counts the problems as open risks, and lists every problem grouped by cause (it showed
the first 8 of 38). Screenshots: docs/usability/plan-review-2026-12-10/. No paid call, no Claude call; a throwaway copy."""
import os
import socket
import sys
import time

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_ui_tabs as base  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(HERE), "bin"))
SHOTS = os.path.join(base.SRC, "docs", "usability", "plan-review-2026-12-10")
RESULTS = []
APT = "第2场 · 公寓"


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{str(detail)[:400]}]"))


PROBLEMS = ([f"S{i:02d}: 罗真 is out of frame left at the start" for i in range(9, 21)]
            + ["group G3: 20 s is longer than the video model allows (Seedance 2.0: 15 s); split it",
               f"S07, S08: scene '玄关' is not a scene of this project. Scenes: '{APT}' (rooms 玄关, 客厅, 走廊).",
               "S22: no camera setup, so its place, height and the 180-degree line cannot be checked; add one in the scene"])


def fixture():
    d = os.path.join(base.PIPE, "projects", "plantest")
    for sub in ("source", "structure", "bibles", "masters", "media"):
        os.makedirs(os.path.join(d, sub), exist_ok=True)
        open(os.path.join(d, sub, "x.yaml"), "w").write("x: 1\n") if sub in ("source", "structure", "bibles") else None
    yaml.safe_dump({"project": {"id": "plantest", "title": "Plan test", "shelf": "production", "format": "narrative_short",
                                "modules": [], "aspect_ratio": "9:16", "media_root": "media", "setting": "modern",
                                "story_mode": "keep"}, "gates": {}},
                   open(os.path.join(d, "project.yaml"), "w"), allow_unicode=True)
    open(os.path.join(d, "source", "source-brief.md"), "w").write("brief\n")
    yaml.safe_dump({"beats": []}, open(os.path.join(d, "source", "script-spec.yaml"), "w"))
    yaml.safe_dump({"look": "x"}, open(os.path.join(d, "bibles", "project-look.yaml"), "w"))
    yaml.safe_dump({"shots": []}, open(os.path.join(d, "shots.yaml"), "w"))
    yaml.safe_dump({"scenes": []}, open(os.path.join(d, "scenes.yaml"), "w"))
    root = os.path.dirname(base.PIPE)
    for rel in ("kb/craft/camera-moves.md", "kb/craft/composition.md", "kb/shenmei/templates.md", "kb/shenmei/palettes.md",
                "kb/craft/to-try.md", "kb/shenmei/taste-profile.md", "kb/craft/dialogue-scenes.md",
                "kb/craft/techniques.yaml", "kb/shenmei/debrief-picks.md"):
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, "w").write("cards: []\n" if rel.endswith(".yaml") else "fixture\n")
    return d


def main():
    base.setup()
    d = fixture()
    import capability_runner as runner
    import capability_tasks as tasks
    import plan_names
    sp = base.get_playwright()
    if not sp:
        if os.environ.get("LGC_SKIP_BROWSER") == "1":
            print("SKIP plan review UI (Playwright not installed; skipped on purpose)")
            return 0
        print("FAIL plan review UI did not run: Playwright with Chromium is not installed.")
        return 1
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    pr = base.start_studio(port)
    os.makedirs(SHOTS, exist_ok=True)
    time.sleep(2)                          # Studio marks a task left running by a previous start as failed; start ours after it
    task = tasks.prepare("plantest", "plan_shots", scope={"project": "plantest"}, runner="test", pipe=base.PIPE)
    tasks.transition("plantest", task["id"], "running", pipe=base.PIPE)
    tasks.set_progress("plantest", task["id"], "Cinematographer · repair round 1 of 2 · 15 problems", pipe=base.PIPE)
    try:
        with sp() as p:
            br = p.chromium.launch()
            pg = br.new_page(viewport={"width": 1512, "height": 900})
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
            pg.goto(f"http://127.0.0.1:{port}/?project=plantest&tab=story", wait_until="domcontentloaded")
            try:
                pg.wait_for_selector("#prepro-progress", timeout=30000)
            except Exception:
                print("DEBUG", pg.evaluate("JSON.stringify(S&&S.preproduction&&S.preproduction.stages.map(x=>[x.capability,x.done,x.task&&x.task.status,x.task&&x.task.progress]))"), pg.inner_text("#preproduction")[:500], errs)
                raise
            text = pg.inner_text("#prepro-progress")
            check("running step says which seat and round it is on", "Now: Cinematographer · repair round 1 of 2 · 15 problems" in text, text)
            pg.locator("#preproduction").screenshot(path=os.path.join(SHOTS, "1-progress.png"))
            tasks.set_progress("plantest", task["id"], "Script supervisor · reading the cuts", pipe=base.PIPE)
            pg.evaluate("pollJobs()")
            try:
                pg.wait_for_function("document.querySelector('#prepro-progress')?.innerText.includes('Script supervisor')", timeout=15000)
                moved = True
            except Exception:
                moved = False
            check("the progress line follows the step without a reload", moved, pg.inner_text("#preproduction")[:300])

            artifact = {"shots": [{"id": "S01"}], "groups": [], "blocking_maps": [], "recurring_props": [],
                        "studio_check": PROBLEMS, "studio_check_groups": plan_names.group_problems(PROBLEMS),
                        "repair_notes": ["Repair round 1 did not finish (timeout); these problems are from the plan before it."]}
            tasks.save_artifact("plantest", task["id"], artifact, pipe=base.PIPE)
            tasks.transition("plantest", task["id"], "needs_approval", detail="staged", pipe=base.PIPE)
            pg.evaluate("load()")
            pg.wait_for_selector("#preproduction [data-capapply]", timeout=20000)
            pg.click("#preproduction [data-capapply]")
            pg.wait_for_selector("#plan-check", timeout=15000)
            head = pg.inner_text(".review-head .review-state")
            summary = pg.inner_text(".review-summary")
            check("review header counts the open problems", head == f"{len(PROBLEMS)} problems open", head)
            check("decision summary never says Validated and ready with open problems",
                  "Validated" not in summary and f"{len(PROBLEMS)} problems open" in summary, summary)
            check("open risks count the plan check's problems", f"{len(PROBLEMS)} ({len(PROBLEMS)} from Studio's plan check)" in summary.replace("\n", " "), summary)
            items = pg.eval_on_selector_all("#plan-check .review-item, #plan-check li", "e => e.length")
            listed = pg.inner_text("#plan-check")
            check("every problem is listed, not the first 8", all(p_[:40] in listed for p_ in PROBLEMS), (items, listed[:300]))
            groups = pg.eval_on_selector_all("#plan-check details > summary", "e => e.map(x => x.innerText.trim())")
            check("problems are grouped by cause, names first",
                  groups[:2] == ["Scene and room names · 1", "Take length · 1"] and "Camera and blocking · 13" in groups, groups)
            check("a repair round that did not finish is said plainly", "Repair round 1 did not finish" in listed, listed[:300])
            pg.locator("#mbox").screenshot(path=os.path.join(SHOTS, "2-review-with-problems.png"))
            foot = pg.inner_text(".review-foot")
            check("Run again is offered beside Approve; the footer says Studio refuses approval while problems are open",
                  pg.query_selector("#capapprove") and "Run the shot plan again" in foot and "refuses approval" in foot, foot)
            sent = []

            def fake_run(route):                 # never start a real plan (it would call Claude); see what the page asks for
                sent.append(route.request.post_data_json)
                route.fulfill(status=200, content_type="application/json", body='{"ok": true, "msg": "Studio assigned plan shots."}')
            pg.route(__import__("re").compile(r"/api/capability/run"), fake_run)
            pg.click("#caprerun")
            for _ in range(40):
                if sent:
                    break
                time.sleep(0.1)
            check("Run again sets this staged plan aside and starts the step", sent and sent[0].get("capability") == "plan_shots"
                  and sent[0].get("replace_task") == task["id"], sent)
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
