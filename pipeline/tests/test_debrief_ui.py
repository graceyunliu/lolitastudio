#!/usr/bin/env python3
"""Browser test, Dec 16 (AGE-418, AGE-394): the Cut tab debrief (tick, save, approve, reject) and the Story tab's
suggested add-on button, in headless Chromium against a throwaway Studio (copy of the code and of jiuweihu4).
Approving a pick must write one line to the copy's kb/shenmei/debrief-picks.md and nothing in the real kb.

    python3 tests/test_debrief_ui.py      (from the pipeline folder)
"""
import os, socket, sys
import yaml
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_ui_tabs as T

ROOT_KB = os.path.join(os.path.dirname(T.TMP), "kb")


def main():
    T.setup()
    proj = os.path.join(T.PIPE, "projects", "jiuweihu4")
    os.makedirs(os.path.join(proj, "debrief"), exist_ok=True)
    with open(os.path.join(proj, "debrief", "debrief.yaml"), "w", encoding="utf-8") as fh:
        yaml.safe_dump({"project": "jiuweihu4", "opened": "2026-12-16T10:00", "answers": {}, "proposals": [], "questions": [
            {"id": "reuse", "prompt": "Which shots would you keep for the next film?", "multi": True, "options": [
                {"id": "keep:S01", "shot": "S01", "label": "S01: the fox looks back"}, {"id": "keep:S02", "shot": "S02", "label": "S02: the river"}]}]},
            fh, allow_unicode=True)
    # AGE-418: a staged reference study waiting for review, for the pick questions
    tdir = os.path.join(proj, "tasks", "t_ref")
    os.makedirs(tdir, exist_ok=True)
    with open(os.path.join(tdir, "artifact.yaml"), "w", encoding="utf-8") as fh:
        yaml.safe_dump({"action": "not_story_concept", "summary": "mist study", "grace_signal": "the mist", "look_findings": ["mist in layers"],
                        "craft_findings": ["slow push"], "story_uses": ["a farewell", "a reunion"], "how_to_shoot": ["rack focus"],
                        "duplicate_of": "", "concept_id": "", "concept_title": "", "origin": [], "means": "", "seen_in": "", "limits": [],
                        "files_opened": []}, fh, allow_unicode=True)
    with open(os.path.join(tdir, "task.yaml"), "w", encoding="utf-8") as fh:
        yaml.safe_dump({"id": "t_ref", "capability": "study_craft_reference", "status": "needs_approval", "owner": "creative_director",
                        "artifact_dir": "tasks/t_ref", "artifact": {"path": "tasks/t_ref/artifact.yaml"}, "scope": {}, "inputs": {},
                        "knowledge_pack": {"name": "reference_study", "sources": [], "digest": ""}}, fh, allow_unicode=True)
    kb = os.path.join(T.TMP, "kb", "shenmei")
    os.makedirs(kb, exist_ok=True)
    picks = os.path.join(kb, "debrief-picks.md")
    with open(picks, "w", encoding="utf-8") as fh:
        fh.write("# Picks\n\n")
    sp = T.get_playwright()
    if not sp:
        print("SKIP browser checks (Playwright not installed)" if os.environ.get("LGC_SKIP_BROWSER") == "1" else "FAIL Playwright not installed")
        return 0 if os.environ.get("LGC_SKIP_BROWSER") == "1" else 1
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    pr = T.start_studio(port)
    try:
        with sp() as p:
            br = p.chromium.launch()
            pg = br.new_page(viewport={"width": 1512, "height": 900})
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
            pg.goto(f"http://127.0.0.1:{port}/?project=jiuweihu4", wait_until="domcontentloaded")
            pg.wait_for_function("document.querySelector('#title').innerText.trim()!=='…'", timeout=30000)
            pg.evaluate("tab('cut')")
            pg.wait_for_timeout(600)
            T.check("the debrief shows on the Cut tab", pg.is_visible("#debrief") and "Quick debrief" in pg.inner_text("#debrief"))
            T.check("what Studio noticed is listed, not filed", "What Studio noticed" in pg.inner_text("#debrief"))
            T.check("each option names its shot", "S01: the fox looks back" in pg.inner_text("#debrief"))
            pg.check('#debrief input[value="keep:S01"]')
            pg.check('#debrief input[value="keep:S02"]')
            pg.click("#debrief-save")
            pg.wait_for_function("document.querySelector('#debrief').innerText.includes('From your debrief')", timeout=15000)
            T.check("two proposals wait for a tap", pg.locator('#debrief [data-dbd][data-ok]').count() == 2)
            T.check("nothing is filed before a tap", open(picks, encoding="utf-8").read().count("\n- ") == 0)
            pg.click('#debrief [data-dbd="p1"][data-ok]')
            pg.wait_for_timeout(1200)
            pg.click('#debrief [data-dbd="p2"]:not([data-ok])')
            pg.wait_for_timeout(1200)
            text = open(picks, encoding="utf-8").read()
            T.check("approve files one line, reject files none", text.count("\n- ") == 1 and "S01" in text and "S02" not in text, text)
            T.check("the debrief closes when nothing is pending", not pg.is_visible("#debrief"))
            pg.evaluate("reviewCapability('t_ref')")
            pg.wait_for_selector("#refinterview", timeout=15000)
            T.check("the reference study asks what pulled her in, from its own findings",
                    "mist in layers" in pg.inner_text("#refinterview") and "Where would you use it?" in pg.inner_text("#refinterview"))
            pg.check('#refinterview input[value="a farewell"]')
            pg.click("#refpicks-save")
            pg.wait_for_timeout(1500)
            saved = yaml.safe_load(open(os.path.join(tdir, "interview.yaml"), encoding="utf-8"))
            T.check("her picks are saved beside the study, nothing else", saved == {"picks": {"use": ["a farewell"]}}, saved)
            T.check("after saving, the picks stay ticked", pg.is_checked('#refinterview input[value="a farewell"]'))
            pg.evaluate("closeModal&&closeModal()")
            html = pg.evaluate("""() => { S.modules = ['character_continuity'];
                return artifactReview('develop_source', {premise: 'p', creative_constraints: [], open_questions: [], source_brief: 'b',
                  suggested_modules: [{module: 'dialogue', reason: 'They talk on screen.'}, {module: 'character_continuity', reason: 'already on'}]}); }""")
            T.check("the Story tab offers the missing add-on with a reason", 'data-apply-module="dialogue"' in html and "They talk on screen." in html, html[:300])
            T.check("an add-on the project has is not offered", 'data-apply-module="character_continuity"' not in html)
            pg.screenshot(path=os.path.join(T.TMP, "debrief.png"))
            T.check("no page errors", not errs, errs)
            br.close()
    finally:
        pr.terminate()
    ok = sum(T.RESULTS); print(f"\n{ok} passed, {len(T.RESULTS) - ok} failed")
    return 0 if all(T.RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
