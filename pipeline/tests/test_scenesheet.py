#!/usr/bin/env python3
"""Scene sheet tests (2026-11-26): the shot table's "who is in frame, left to right" comes from the projection in
blocking.py, never typed; camera letters follow shot order; every row lights a cone that exists; the page and its SVG
parse; no em dashes; Python 3.9 grammar.

    python3 tests/test_scenesheet.py            (from the pipeline folder)

Reads frozen jiuweihu3 and changfengyao fixtures. Pages are built in memory, and command tests write only to throwaway copies.
"""
import ast, html.parser, os, re, shutil, subprocess, sys, tempfile
import xml.etree.ElementTree as ET

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(SRC, "bin"))
import blocking as B  # noqa: E402
import lgc  # noqa: E402
import scenesheet as SS  # noqa: E402

FIXTURES = os.path.join(SRC, "tests", "fixtures", "projects-2026-11-29")
lgc.PROJ = FIXTURES

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else "  [%s]" % detail))


def lay_for(cam, people, facing=None):
    """people: {id: (x, y)} -> blocking.shot_layout output for a one-shot scene."""
    scene = {"id": "t", "marks": {}, "cameras": {"c": dict(cam, aspect="9:16")}}
    shot = {"id": "S01", "camera_setup": "c", "blocking": {k: {"start": list(v), "facing": facing} for k, v in people.items()}}
    return B.shot_layout(scene, shot, {k: k for k in people})


# ---------------------------------------------------------------- 1. the projection order, synthetic
c, lay = lay_for({"at": [0, 0], "facing": 90, "lens": 24}, {"a": (-2, 6), "b": (2, 6), "m": (0, 6)})
ins, out = SS.frame_order(c, lay)
check("facing north: west is left, east is right", [L["char"] for L in ins] == ["a", "m", "b"], [L["char"] for L in ins])
c, lay = lay_for({"at": [0, 0], "facing": 270, "lens": 24}, {"a": (-2, -6), "b": (2, -6), "m": (0, -6)})
ins, out = SS.frame_order(c, lay)
check("facing south: the order flips (east is left)", [L["char"] for L in ins] == ["b", "m", "a"], [L["char"] for L in ins])
c, lay = lay_for({"at": [0, 0], "facing": 0, "lens": 50}, {"near": (3, 0.4), "far": (12, -0.2)})
ins, out = SS.frame_order(c, lay)
check("facing east: north is left; depth does not change the order", [L["char"] for L in ins] == ["near", "far"], [L["char"] for L in ins])
c, lay = lay_for({"at": [0, 0], "facing": 90, "lens": 85}, {"in": (0, 5), "wide": (6, 5), "back": (0, -3)})
ins, out = SS.frame_order(c, lay)
check("out of frame and behind camera are not in the order", [L["char"] for L in ins] == ["in"] and sorted(L["char"] for L in out) == ["back", "wide"],
      ([L["char"] for L in ins], [L["char"] for L in out]))
txt, order = SS.in_frame_text(c, lay, {"in": "she", "wide": "the man", "back": "the hunters"})
check("table text lists who is not in frame and why", "Not in frame:" in txt[-1] and "behind camera" in txt[-1] and "out of frame right" in txt[-1], txt)
c, lay = lay_for({"at": [0, 0], "facing": 90, "lens": 24}, {"a": (-2, 6), "b": (2, 6)})
txt, order = SS.in_frame_text(c, lay, {"a": "the man", "b": "she"})
check("table text reads left to right in projection order", txt[0].startswith("Left to right: the man on the left third") and txt[0].index("the man") < txt[0].index("she"), txt)

# ---------------------------------------------------------------- 2. frozen projects, built in memory
seen_expect = set()
for pid, expect in (("jiuweihu3", {"S03": ["man", "her"], "S06": ["man", "her"]}),
                    ("changfengyao", {"S04": ["swordsman", "swordswoman"], "S05": ["swordsman", "swordswoman"]})):
    d, p, shots, *_ = lgc.load(pid)
    scenes = B.load_scenes(d, aspect=p["_aspect"] if p.get("_version") else None)
    names = {}
    for sc in scenes.values():
        names.update(sc.get("cast") or {})
    pages = SS.sheets_for(d, p, shots, today="2026-11-26")
    check(pid + ": one page per scene", sorted(pages) == sorted(scenes), sorted(pages))
    for sid, page in pages.items():
        sc = scenes[sid]
        sh = SS.scene_shots(shots, sid)
        labels = SS.labels_for(dict(sc.get("cast") or {}))
        rows = re.findall(r'<tr data-cam="([^"]+)" data-shot="[^"]+" tabindex="0"><td class="shot">([^<]+)</td><td class="spot">([A-Z]+)<small>.*?</small></td><td>(.*?)</td>', page, re.S)
        check(pid + ": a table row per shot of the scene", [r[1] for r in rows] == [s["id"] for s in sh], [r[1] for r in rows])
        # the in-frame cell names people in the projection's left-to-right order, for every shot
        bad = []
        for s in sh:
            c, lay = B.shot_layout(sc, s, names)
            ins, _ = SS.frame_order(c, lay)
            want = [labels.get(L["char"], L["name"]) for L in ins]
            us = sorted(ins, key=lambda L: L["u"])
            if [L["u"] for L in ins] != [L["u"] for L in us]:
                bad.append(s["id"] + " not sorted by u")
            cell = next(r[3] for r in rows if r[1] == s["id"])
            cell = cell.split("<small>")[0].split("Not in frame")[0]
            pos = [cell.find(w + " ") for w in want]
            if -1 in pos or pos != sorted(pos):
                bad.append("%s %s %s" % (s["id"], want, pos))
        check(pid + ": every row's in-frame order matches the projection", not bad, bad)
        for shot_id, want in expect.items():
            s = next((x for x in sh if x["id"] == shot_id), None)
            if s is None:          # changfengyao was split into five scenes on Nov 27: each expected shot is checked in its own scene
                continue
            seen_expect.add((pid, shot_id))
            c, lay = B.shot_layout(sc, s, names)
            got = [L["char"] for L in SS.frame_order(c, lay)[0]]
            check("%s %s: %s left to right" % (pid, shot_id, " then ".join(want)), got == want, got)
        # camera letters in shot order
        first = []
        for s in sh:
            if s["camera_setup"] not in first:
                first.append(s["camera_setup"])
        letters = {}
        for cam, _, letter, _ in rows:
            letters.setdefault(cam, letter)
        check(pid + ": camera letters A, B, C... in shot order", [letters[k] for k in first] == SS.letters(len(first)), [letters[k] for k in first])
        cones = set(re.findall(r'<g class="camg cone" data-cam="([^"]+)"', page))
        boxes = set(re.findall(r'<g class="camg box" data-cam="([^"]+)"', page))
        check(pid + ": every row lights a cone and a camera box that exist", all(r[0] in cones and r[0] in boxes for r in rows), [r[0] for r in rows if r[0] not in cones])
        # parse: html and the svg as xml
        hp = html.parser.HTMLParser(); hp.feed(page); hp.close()
        svg = re.search(r"<svg .*?</svg>", page, re.S).group(0)
        try:
            ET.fromstring(svg); ok = True; err = ""
        except ET.ParseError as e:
            ok, err = False, str(e)
        check(pid + ": the sketch SVG parses as XML", ok, err)
        check(pid + ": no em dashes", chr(0x2014) not in page and "&mdash;" not in page)
        check(pid + ": QIONGQI format parts present", all(x in page for x in ('class="eyebrow"', "<h1>", 'class="lede"', 'class="card decide"', "1. Top-down sketch",
                                                                                 'class="card legend"', "2. Shot table", "Feeling (you)", "3. Prompt blocks",
                                                                                 "--ivy: #6b3fa0", "Bricolage Grotesque", "prefers-color-scheme: dark")))
        check(pid + ": the axis line and 'cameras stay on this side'", 'class="axis"' in page and "cameras stay on this side" in page)
        if sid == "grove_chase_1":
            explicit = {**sc, "sheet": {"view": [0, 8, 4, 12]}}
            local = {**scenes, sid: explicit}
            cropped = SS.build_scene(p, explicit, sh, local, p["_aspect"])
            check("grove chase: an explicit crop stays fixed and explains its off-sketch axis",
                  'class="axis"' not in cropped and "line of action is outside this sketch crop" in cropped)
        check(pid + ": sun or key light drawn from scenes.yaml", ('class="lamp"' in page) == bool((sc.get("sun") or {}).get("bearing") is not None))
        check(pid + ": CJK fallback fonts in the page", "PingFang SC" in page and "Noto Sans CJK SC" in page)
        check(pid + ": feelings column empty where no intent", all(('<td class="feel"></td>' in page) for s in sh if not s.get("intent")))
    check(pid + ": every expected left-to-right shot was found in one of its scenes", all((pid, k) in seen_expect for k in expect),
          sorted(k for k in expect if (pid, k) not in seen_expect))
    # role colours
    r = {k: SS.role_of(k, v) for k, v in names.items()}
    if pid == "jiuweihu3":
        check("jiuweihu3 colours: she purple, the man slate, hunters rust", r.get("her") == "her" and r.get("man") == "him" and r.get("hunters") == "foe", r)
    else:
        check("changfengyao colours: swordswoman purple, swordsman slate, killers rust",
              r.get("swordswoman") == "her" and r.get("swordsman") == "him" and r.get("killers_n") == "foe" and r.get("killers_s") == "foe", r)

# ---------------------------------------------------------------- 2b. one shot at a time (Grace, Nov 26 21:50)
for pid in ("jiuweihu3", "changfengyao"):
    d, p, shots, *_ = lgc.load(pid)
    scenes = B.load_scenes(d, aspect=p["_aspect"] if p.get("_version") else None)
    for sid, page in SS.sheets_for(d, p, shots, today="2026-11-26").items():
        sh = [s for s in shots if s.get("scene") == sid and s.get("camera_setup")]
        layers = re.findall(r'<g class="L-shot" data-shot="([^"]+)">(.*?)</g>(?=<g class="L-shot"|\n)', page, re.S)
        lay_ids = [x[0] for x in layers]
        check(pid + ": one sketch layer per shot, in shot order", lay_ids == [s["id"] for s in sh], (lay_ids, [s["id"] for s in sh]))
        rows = re.findall(r'<tr data-cam="([^"]+)" data-shot="([^"]+)"', page)
        check(pid + ": every table row names its shot (rows step through the shots)", [r[1] for r in rows] == lay_ids, rows)
        cam_of = {r[1]: r[0] for r in rows}
        ok_cam, ok_people, ok_moves = True, True, True
        for shot_id, g in layers:
            cones = re.findall(r'class="camg cone hi" data-cam="([^"]+)"', g)
            boxes = re.findall(r'class="camg box hi" data-cam="([^"]+)"', g)
            if cones != [cam_of[shot_id]] or boxes != [cam_of[shot_id]]:
                ok_cam = False
            s = next(x for x in sh if x["id"] == shot_id)
            c, lay = B.shot_layout(scenes[sid], s, {})
            n_people = len(re.findall(r'class="(?:her|him|foe|oth)(?: outframe)?"', g))
            if n_people != len(lay):
                ok_people = False
            if len(re.findall(r'class="path p-', g)) > sum(1 for L in lay if L["moves"]):
                ok_moves = False
        check(pid + ": each shot layer has only that shot's camera and cone", ok_cam)
        check(pid + ": each shot layer has one dot per person in that shot's blocking", ok_people)
        check(pid + ": move arrows only for people who move inside the shot", ok_moves)
        check(pid + ": the all-cameras view is kept, as the L-all layer", page.count('class="L-all"') >= 3 and 'class="camg cone" data-cam' in page)
        check(pid + ": stepper, arrow keys, rows, Show all cameras, #S03 in the page script",
              all(x in page for x in ('id="shprev"', 'id="shnext"', 'id="shall"', ">Show all cameras<", '"ArrowRight"', '"ArrowLeft"', "hashchange",
                                      "history.replaceState", ".sketch svg.mode-shot .L-shot.on { display: inline; }", ".sketch svg .L-shot { display: none; }")))
        check(pid + ": QIONGQI styling kept (palette and fonts)", "--ivy: #6b3fa0" in page and "Bricolage Grotesque" in page)
        js = re.search(r"<script>(.*?)</script>", page, re.S).group(1)
        jf = os.path.join(tempfile.gettempdir(), "scenesheet-%s.js" % pid)
        open(jf, "w").write(js)
        if shutil.which("node"):
            r = subprocess.run(["node", "--check", jf], capture_output=True, text=True)
            check(pid + ": the page script parses (node --check)", r.returncode == 0, r.stderr[-300:])
            os.remove(jf)

# ---------------------------------------------------------------- 3. no shapes in the data: nothing invented, and the sheet says so
d, p, shots, *_ = lgc.load("jiuweihu3")
page = SS.sheets_for(d, p, shots)["river_bend"]
check("no shapes in scenes.yaml: no walls drawn, and a note says so", 'class="wall"' not in page and "no shapes for the ground" in page)
d, p, shots, *_ = lgc.load("changfengyao")
page = SS.sheets_for(d, p, shots)["bamboo_road"]
check("shapes in scenes.yaml are drawn", ('class="wall"' in page) == bool(B.load_scenes(d)["bamboo_road"].get("shapes")))

# ---------------------------------------------------------------- 4. the command, on a throwaway copy
TMP = tempfile.mkdtemp(prefix="scenesheet-test-")
try:
    PIPE = os.path.join(TMP, "pipeline")
    os.makedirs(os.path.join(PIPE, "projects"))
    shutil.copytree(os.path.join(SRC, "bin"), os.path.join(PIPE, "bin"), ignore=shutil.ignore_patterns("__pycache__"))
    for x in ("rules", "templates"):
        if os.path.isdir(os.path.join(SRC, x)):
            shutil.copytree(os.path.join(SRC, x), os.path.join(PIPE, x))
    src_p = os.path.join(FIXTURES, "jiuweihu3")
    dst_p = os.path.join(PIPE, "projects", "jiuweihu3")
    os.makedirs(dst_p)
    for f in ("project.yaml", "shots.yaml", "scenes.yaml", "review.yaml"):
        if os.path.exists(os.path.join(src_p, f)):
            shutil.copy(os.path.join(src_p, f), dst_p)
    r = subprocess.run([sys.executable, os.path.join(PIPE, "bin", "lgc.py"), "scenesheet", "jiuweihu3", "--scene", "river_bend"], capture_output=True, text=True)
    out = os.path.join(dst_p, "structure", "scene-sheet-river_bend.html")
    check("lgc.py scenesheet <id> --scene writes structure/scene-sheet-<scene>.html", r.returncode == 0 and os.path.exists(out), r.stderr[-400:])
    r = subprocess.run([sys.executable, os.path.join(PIPE, "bin", "lgc.py"), "scenesheet", "jiuweihu3", "--scene", "nope"], capture_output=True, text=True)
    check("an unknown scene name is an error, not an empty page", r.returncode != 0 and "no scene nope" in (r.stderr + r.stdout))
    check("a scene sheet does not count as a story file", "scene-sheet" in lgc._NOT_STORY)
finally:
    shutil.rmtree(TMP, ignore_errors=True)

# ---------------------------------------------------------------- 4b. Studio: sheets listed in the Scenes tab, redrawn when the data changes
TMP2 = tempfile.mkdtemp(prefix="scenesheet-studio-")
try:
    PIPE = os.path.join(TMP2, "pipeline")
    os.makedirs(os.path.join(PIPE, "projects"))
    shutil.copytree(os.path.join(SRC, "bin"), os.path.join(PIPE, "bin"), ignore=shutil.ignore_patterns("__pycache__"))
    for x in ("rules", "templates"):
        if os.path.isdir(os.path.join(SRC, x)):
            shutil.copytree(os.path.join(SRC, x), os.path.join(PIPE, x))
    dst_p = os.path.join(PIPE, "projects", "jiuweihu3")
    os.makedirs(dst_p)
    for f in ("project.yaml", "shots.yaml", "scenes.yaml", "review.yaml"):
        if os.path.exists(os.path.join(FIXTURES, "jiuweihu3", f)):
            shutil.copy(os.path.join(FIXTURES, "jiuweihu3", f), dst_p)
    code = r"""
import sys, os, json, time
sys.path.insert(0, 'bin')
import ui, scenesheet as SS
out = {}
out['first'] = ui.ensure_scene_sheets('jiuweihu3')
f = SS.out_path(os.path.join(ui.lgc.PROJ, 'jiuweihu3'), 'river_bend')
out['exists'] = os.path.exists(f)
m1 = os.path.getmtime(f)
out['again'] = ui.ensure_scene_sheets('jiuweihu3')
time.sleep(1.1)
sy = os.path.join(ui.lgc.PROJ, 'jiuweihu3', 'shots.yaml')
os.utime(sy, None)
out['after_touch'] = ui.ensure_scene_sheets('jiuweihu3')
out['newer'] = os.path.getmtime(f) > m1
time.sleep(1.1)
os.utime(os.path.join(ui.lgc.PROJ, 'jiuweihu3', 'scenes.yaml'), None)
out['state_regen'] = 'scenes' in ui.state('jiuweihu3') and os.path.getmtime(f) > m1
sc = [x for x in ui.scenes_info('jiuweihu3') if x.get('kind') == 'generated']
out['listed'] = [(x['id'], x['scene'], len(x['shots']), os.path.basename(x['html'])) for x in sc]
print(json.dumps(out))
"""
    r = subprocess.run([sys.executable, "-c", code], cwd=PIPE, capture_output=True, text=True, timeout=120)
    try:
        o = __import__("json").loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        o = {"error": r.stdout[-500:] + r.stderr[-1500:]}
    check("Studio: the sheet is made when it is missing", o.get("first") == ["river_bend"] and o.get("exists"), o)
    check("Studio: nothing is redrawn when scenes.yaml and shots.yaml have not changed", o.get("again") == [], o)
    check("Studio: touching shots.yaml redraws the sheet", o.get("after_touch") == ["river_bend"] and o.get("newer"), o)
    check("Studio: loading the project state redraws it after scenes.yaml changes", o.get("state_regen") is True, o)
    check("Studio: the Scenes tab lists the generated sheet with its shots", (o.get("listed") or [[None]])[0][:2] == ["sheet:river_bend", "river_bend"]
          and o["listed"][0][2] >= 1 and o["listed"][0][3] == "scene-sheet-river_bend.html", o)
finally:
    shutil.rmtree(TMP2, ignore_errors=True)
uih = open(os.path.join(SRC, "bin", "ui.html"), encoding="utf-8").read()
check("Studio page: Scenes tab shows a generated sheet in its iframe, with the shot in the hash", 'sc.kind==="generated"' in uih and '#"+encodeURIComponent(sceneHash)' in uih)
check("Studio page: the drawer's Blocking has 'Open scene sheet', and the old maps are under a closed 'Technical view'",
      'id="dsheet">Open scene sheet</button>' in uih and '<details class="techview"' in uih and "<summary" in uih
      and uih.index('<details class="techview"') < uih.index('id="dmaps"'))
check("Studio page: Open scene sheet opens the sheet at the shot", "sceneSel=sc.id;sceneHash=s.id" in uih)
uip = open(os.path.join(SRC, "bin", "ui.py"), encoding="utf-8").read()
check("Studio: blocking runs from the page redraw the sheet too", 'if args[0] == "blocking":\n        ensure_scene_sheets(pid)' in uip)

# ---------------------------------------------------------------- 5. grammar and text rules
# Dec 16: the visual bibles step writes a scene's props as a list of descriptions (no positions); the map skips them
import scenesheet as _SSP
check("props written as a list of descriptions place nothing", _SSP.placed_props({"props": ["a bench by the left wall"]}) == {})
check("props with positions are kept; a bare description among them is skipped",
      _SSP.placed_props({"props": {"box": {"pos": [1, 2]}, "note": "by the door"}}) == {"box": {"pos": [1, 2]}})
check("no props", _SSP.placed_props({}) == {})

for f in ("bin/scenesheet.py", "bin/lgc.py", "bin/ui.py", "tests/test_scenesheet.py"):
    src = open(os.path.join(SRC, f), encoding="utf-8").read()
    try:
        ast.parse(src, feature_version=(3, 9)); ok = True; err = ""
    except SyntaxError as e:
        ok, err = False, str(e)
    check("Python 3.9 grammar: " + f, ok, err)
    if f not in ("bin/lgc.py", "bin/ui.py"):
        check("no em dashes: " + f, chr(0x2014) not in src)

print("\n%d of %d passed" % (sum(RESULTS), len(RESULTS)))
sys.exit(0 if all(RESULTS) else 1)
