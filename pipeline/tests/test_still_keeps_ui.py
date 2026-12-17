#!/usr/bin/env python3
"""Browser test, Dec 16 (AGE-459): Keep this on a still opened large, in headless Chromium against a throwaway Studio
(copy of the code and of jiuweihu4). A still Studio has a record for is kept with its prompt and no paste; one saved by
hand asks for one paste; a reason picked on two kept stills is proposed, and only a tap adds it to the copy's
kb/shenmei/templates.md. Nothing in the real project or kb is touched.

    python3 tests/test_still_keeps_ui.py      (from the pipeline folder)
"""
import json, os, socket, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_ui_tabs as T

PROMPT = "One image, 9:16. An unretouched film photograph, shot on a 50mm lens, matte, visible film grain. Her face side-lit by firelight."


def main():
    T.setup()
    proj = os.path.join(T.PIPE, "projects", "jiuweihu4")
    stills = os.path.join(proj, "media", "stills")
    first, second = os.path.join(stills, "S01_start_gpt1.png"), os.path.join(stills, "S01_end_gpt1.png")
    os.makedirs(stills, exist_ok=True)
    for path in (first, second):              # a checkout without the media folder still gets two real pictures
        if not os.path.isfile(path):
            from PIL import Image
            Image.new("RGB", (360, 640), (40, 60, 90)).save(path)
    with open(os.path.splitext(first)[0] + ".json", "w", encoding="utf-8") as fh:
        json.dump({"prompt": PROMPT, "request_source": "ChatGPT stills job"}, fh)
    side = os.path.splitext(second)[0] + ".json"
    if os.path.exists(side):
        os.remove(side)                       # this one was "saved by hand": no record
    kb = os.path.join(T.TMP, "kb", "shenmei")
    os.makedirs(kb, exist_ok=True)
    templates = os.path.join(kb, "templates.md")
    with open(templates, "w", encoding="utf-8") as fh:
        fh.write("# Templates\n\n## Stills Grace kept (prompt log)\n\n- an older line\n\n## Posters\n\n- poster line\n")
    sp = T.get_playwright()
    if not sp:
        print("SKIP browser checks (Playwright not installed)" if os.environ.get("LGC_SKIP_BROWSER") == "1" else "FAIL Playwright not installed")
        return 0 if os.environ.get("LGC_SKIP_BROWSER") == "1" else 1
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    pr = T.start_studio(port)
    md = os.path.join(proj, "source", "kept-stills.md")
    try:
        with sp() as p:
            br = p.chromium.launch()
            pg = br.new_page(viewport={"width": 1512, "height": 900})
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
            pg.goto(f"http://127.0.0.1:{port}/?project=jiuweihu4", wait_until="domcontentloaded")
            pg.wait_for_function("document.querySelector('#title').innerText.trim()!=='…'", timeout=30000)
            pg.evaluate("tab('shots')")
            pg.wait_for_timeout(500)
            pg.click('.card[data-id="S01"]')
            pg.wait_for_selector("#drawer.on", timeout=15000)
            pg.locator('#drawer img[data-z*="S01_start_gpt1.png"]').first.evaluate("el => el.click()")
            pg.wait_for_selector("#zoom.on #keepopen", timeout=15000)
            T.check("a still opened large offers Keep this", "Keep this" in pg.inner_text("#keepopen"))
            pg.click("#keepopen")
            pg.wait_for_selector("#keepsave", timeout=15000)
            T.check("opening the panel does not close the picture", pg.is_visible("#zoom.on img"))
            text = pg.inner_text(".keepbar")
            T.check("the picks come from the prompt's own parts", "Written as a photograph" in text and "50mm" in text and "Real skin" not in text, text)
            T.check("a still with a record asks for no paste", pg.locator("#keepprompt").count() == 0 and "saved with it" in text)
            pg.check('.keepopts input[value="matte_materials"]')
            pg.screenshot(path=os.path.join(T.TMP, "keep-this.png"))
            pg.click("#keepsave")
            pg.wait_for_function("document.querySelector('#keepsave').textContent==='Saved'", timeout=15000)
            saved = open(md, encoding="utf-8").read() if os.path.isfile(md) else ""
            T.check("one tap saves the prompt word for word and the pick", "> " + PROMPT in saved and "Matte, worn materials" in saved, saved[-400:])
            pg.mouse.click(8, 8)
            pg.wait_for_timeout(300)
            pg.evaluate("load()")
            pg.wait_for_timeout(1500)
            T.check("closing the picture leaves the shot open", pg.is_visible("#drawer.on"))
            T.check("the tile shows it is kept to learn from", "kept to learn from" in pg.inner_text("#drawer"))
            pg.locator('#drawer img[data-z*="S01_end_gpt1.png"]').first.evaluate("el => el.click()")
            pg.wait_for_selector("#zoom.on #keepopen", timeout=15000)
            pg.click("#keepopen")
            pg.wait_for_selector("#keepsave", timeout=15000)
            T.check("a still saved by hand asks for one paste", pg.locator("#keepprompt").count() == 1)
            pg.fill("#keepprompt", "Same exact scene. Change only the ice: flat, dull and matte.")
            pg.check('.keepopts input[value="matte_materials"]')
            before = open(templates, encoding="utf-8").read()
            pg.click("#keepsave")
            pg.wait_for_selector(".keepprop", timeout=15000)
            T.check("a reason picked on two kept stills is proposed", "picked on 2 stills" in pg.inner_text("#keepprops"), pg.inner_text("#keepprops"))
            T.check("nothing reaches the kb before a tap", open(templates, encoding="utf-8").read() == before)
            pg.click('.keepprop button[data-yes="1"]')
            pg.wait_for_function("!document.querySelector('.keepprop')", timeout=15000)
            after = open(templates, encoding="utf-8").read()
            T.check("the tap adds one line inside its own section", "Matte, worn materials" in after and after.index("Matte, worn materials") < after.index("## Posters")
                    and len(after.splitlines()) == len(before.splitlines()) + 1, after)
            pg.mouse.click(8, 8)
            pg.locator('#drawer img[data-z*="S01_end_gpt1.png"]').first.evaluate("el => el.click()")
            pg.wait_for_selector("#zoom.on #keepopen", timeout=15000)
            T.check("a kept still says so when opened again", "Kept to learn from" in pg.inner_text("#keepopen"))
            pg.click("#keepopen")
            pg.wait_for_selector("#keepundo", timeout=15000)
            T.check("the paste is not asked for twice", pg.locator("#keepprompt").count() == 0)
            pg.click("#keepundo")
            pg.wait_for_function("!document.querySelector('.keepbar')", timeout=15000)
            T.check("undo removes the entry", "S01_end_gpt1" not in open(md, encoding="utf-8").read() and "S01_start_gpt1" in open(md, encoding="utf-8").read())
            real = os.path.join(T.SRC, "projects", "jiuweihu4", "source", "kept-stills.md")
            T.check("the real project is untouched", not os.path.isfile(real) or "S01_start_gpt1" not in open(real, encoding="utf-8").read())
            T.check("no page errors", not errs, "; ".join(errs))
            br.close()
    finally:
        pr.terminate()
    ok = sum(T.RESULTS); print(f"\n{ok} passed, {len(T.RESULTS) - ok} failed")
    return 0 if all(T.RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
