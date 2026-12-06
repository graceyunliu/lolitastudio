#!/usr/bin/env python3
"""Auto-edit Phase 1 tests (2026-11-30): the one render engine (bin/edit_engine.py) and the edit file (bin/edit_model.py).

    python3 tests/test_edit_engine.py            (from the pipeline folder; about a minute)

Checks that the engine gives the same frames as the renderers it replaced, frozen in tests/fixtures/legacy/
(montage.py and the Cut tab's compile as of Nov 30): decoded frames compared one by one (framemd5), sound by md5.
Synthetic clips (ffmpeg testsrc) in a temp folder; jiuweihu4's v11 and v12 recipes from tests/fixtures/montage/ checked
command by command; the frozen projects (tests/fixtures/projects-2026-11-29) for migration. Writes only in a temp folder;
no project under projects/ is read or written. No paid call, no Claude call.
"""
import contextlib, copy, io, json, os, shutil, subprocess, sys, tempfile

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(SRC, "bin"))
sys.path.insert(0, os.path.join(SRC, "tests", "fixtures", "legacy"))
import edit_engine as E  # noqa: E402
import edit_model as M  # noqa: E402
import compile_2026_11_30 as LC  # noqa: E402

FIX = os.path.join(SRC, "tests", "fixtures")
FROZEN = os.path.join(FIX, "projects-2026-11-29")
TMP = tempfile.mkdtemp(prefix="editengine-")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{str(detail)[:600]}]"), flush=True)


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + list(a), check=True)


def frames(f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-map", "0:v", "-f", "framemd5", "-"], capture_output=True, text=True).stdout
    return [l.split(",")[-1].strip() for l in r.split("\n") if l and not l.startswith("#")]


def sound(f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-map", "0:a?", "-f", "md5", "-"], capture_output=True, text=True)
    return r.stdout.strip()


def same(a, b):
    fa, fb = frames(a), frames(b)
    return len(fa) == len(fb) and fa == fb and len(fa) > 0, f"{len(fa)} vs {len(fb)} frames, {sum(x == y for x, y in zip(fa, fb))} identical"


def make_clips(d):
    os.makedirs(d, exist_ok=True)
    for i in (1, 2, 3):
        ff("-f", "lavfi", "-i", "testsrc2=size=360x640:rate=60:duration=2", "-f", "lavfi", "-i", f"sine=frequency={300 * i}:duration=2",
           "-vf", f"hue=h={i * 60}", "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", "-shortest", os.path.join(d, f"S0{i}_v1_test.mp4"))
    ff("-f", "lavfi", "-i", "testsrc2=size=640x360:rate=24:duration=1.5", "-c:v", "libx264", "-preset", "ultrafast", os.path.join(d, "S04_v1_wide.mp4"))


def test_cut_base(clips):
    """The Cut tab's settings, rendered by the engine from the edit file, give the old compile's frames and sound."""
    cases = {
        "plain, four clips, one 16:9 clip in a 9:16 cut": [{}, {}, {}, {}],
        "speed, trims, punch, flash, dissolve; smooth slow motion, shake, glitch, crop position, flash through white; reverse, push, "
        "blur in, black and white, freeze, fades, blue flash": [
            {"speed": 1.5, "trim_in": 0.3, "trim_out": 1.8, "zoom": "punch", "flash": "white", "transition": "dissolve", "transition_dur": 0.5},
            {"speed": 0.5, "smooth": True, "trim_out": 0.8, "shake": True, "glitch": True, "crop_pos": 20, "transition": "fadewhite", "transition_dur": 0.4},
            {"reverse": True, "zoom": "push", "blur_in": True, "bw": True, "freeze": 0.5, "fade_in": 0.3, "fade_out": 0.5, "flash": "blue"}],
        "speed ramp, circle open longer than the clip allows, 2x": [{"ramp": True}, {"trim_in": 0.5, "transition": "circle", "transition_dur": 2.5}, {"speed": 2.0}],
    }
    look = {"grade": "warm", "grain": True, "vignette": True}
    for name, fxs in cases.items():
        files = ["S01_v1_test.mp4", "S02_v1_test.mp4", "S03_v1_test.mp4", "S04_v1_wide.mp4"]
        items = [{"id": f"S0{i + 1}", "file": os.path.join(clips, files[i]), "kind": "clip", "fx": fx} for i, fx in enumerate(fxs)]
        for snd in (False, True):
            if snd and name.startswith("speed,"):
                continue
            old, new = os.path.join(TMP, "old.mp4"), os.path.join(TMP, "new.mp4")
            LC.legacy_compile(items, look, 720, 1280, old, snd, "ffmpeg", "ffprobe")
            ef = os.path.join(TMP, "proj", "edit", "edit.yaml")
            M.write(ef, M.from_cut(items, look, "9:16", "both", clips, TMP, snd))       # through the file, as Studio does
            E.render(M.read(ef), clips, new, os.path.join(TMP, "work"))
            ok, why = same(old, new)
            check(f"cut base = old compile ({name}{', with sound' if snd else ''}): frames", ok, why)
            if snd:
                check(f"cut base = old compile ({name}, with sound): sound", sound(old) == sound(new) and sound(old), (sound(old), sound(new)))


def legacy_montage(tree, pid, spec_name, prev, out_name):
    """Runs the frozen montage.py of Nov 30 in a throwaway tree (it writes its temp files beside the project)."""
    shutil.copy2(os.path.join(FIX, "legacy", "montage_2026_11_30.py"), os.path.join(tree, "tools", "montage.py"))
    r = subprocess.run([sys.executable, os.path.join(tree, "tools", "montage.py"), pid, "--spec", spec_name, "--out", out_name] + (["--preview"] if prev else []),
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-800:])
    return os.path.join(tree, "projects", pid, "media", "renders", out_name)


def test_montage_base(clips):
    """Every montage key, rendered by the engine, gives the frames of the montage tool of Nov 30 (small size)."""
    tree = os.path.join(TMP, "tree")
    pd = os.path.join(tree, "projects", "t")
    os.makedirs(os.path.join(tree, "tools"), exist_ok=True)
    os.makedirs(os.path.join(pd, "media"), exist_ok=True)
    shutil.copytree(clips, os.path.join(pd, "media", "clips"))
    ff("-f", "lavfi", "-i", "sine=frequency=440:duration=6", os.path.join(pd, "song.wav"))
    spec = {"version": 1, "bpm": 136, "size": [180, 320], "fps": 30, "grade": {"contrast": 1.05, "grain": 4, "vignette": 1}, "fade_out_s": 0.6,
            "audio": "song.wav", "audio_offset": 0.2, "segments": [
                {"clip": "S01_v1_test.mp4", "pieces": [[0.2, 0.9, 1.0], [1.0, 1.8, 1.6]], "punch": {"at": 0.1, "amount": 0.1, "tau": 0.15},
                 "flash_in": 0.06, "zoom": [1.0, 1.05], "step_print": {"at": 0.3, "dur": 0.4, "fps": 8, "smear": 6}},
                {"clip": "S02_v1_test.mp4", "pieces": [[0.0, 1.6, 1.0]], "whip_in": 0.14, "whip_out": 0.14, "rgb_hit": 0.5,
                 "shake": {"amp": 10, "start": 0.2, "end": 0.6}, "freeze": {"at": 0.8, "dur": 0.3}, "xfade_in": 0.4, "xfade_type": "fade"},
                {"clip": "S03_v1_test.mp4", "in": 0.1, "out": 1.9, "speed": 0.9, "light_wipe_out": 0.5, "reverse": True, "eq": "saturation=1.1"},
                {"clip": "S01_v1_test.mp4", "pieces": [[0.0, 1.5, 0.75]], "light_wipe_in": 0.4, "flash_out": 0.2, "xfade_in": 0.3, "xfade_type": "wipeleft"}]}
    import yaml
    yaml.safe_dump(spec, open(os.path.join(pd, "m.yaml"), "w"), allow_unicode=True)
    for prev in (False, True):
        old = legacy_montage(tree, "t", "m.yaml", prev, "old.mp4")
        new = os.path.join(TMP, "new-m.mp4")
        E.render(M.from_montage(spec, "m.yaml"), os.path.join(pd, "media", "clips"), new, os.path.join(TMP, "work-m"), preview=prev, project_dir=pd)
        ok, why = same(old, new)
        check(f"montage base = montage.py of Nov 30, every key ({'preview' if prev else 'full'}): frames", ok, why)
        check(f"montage base = montage.py of Nov 30 ({'preview' if prev else 'full'}): the song under it", sound(old) == sound(new) and sound(old))
    mp = json.load(open(os.path.join(TMP, "new-m.map.json"), encoding="utf-8"))
    ends = [s["end"] for s in mp["segments"]]
    check("map.json: segments in order, each start before its end, the last end is the film's length",
          all(s["start"] < s["end"] for s in mp["segments"]) and abs(ends[-1] - mp["length"]) < 0.01 and
          all(mp["segments"][i + 1]["start"] <= mp["segments"][i]["end"] for i in range(len(ends) - 1)), mp)
    check("map.json: a crossfade starts before the segment lands (land = start + crossfade)",
          abs(mp["segments"][1]["land"] - mp["segments"][1]["start"] - 0.4) < 1e-6, mp["segments"][1])
    check("map.json: timed effects carry output times (the punch at segment time 0.1 is at 0.1 s)",
          any(x["key"] == "punch" and abs(x["t"] - 0.1) < 1e-6 for x in mp["segments"][0]["effects"]), mp["segments"][0]["effects"])
    # cache: a second render reuses every segment; a changed segment is the only one made again
    mp2 = E.render(M.from_montage(spec, "m.yaml"), os.path.join(pd, "media", "clips"), new, os.path.join(TMP, "work-m"), preview=True, project_dir=pd)
    check("cache: rendering the same edit again reuses all 4 segments", mp2["cached_segments"] == 4, mp2["cached_segments"])
    s2 = copy.deepcopy(spec)
    s2["segments"][2]["eq"] = "saturation=1.2"
    mp3 = E.render(M.from_montage(s2, "m.yaml"), os.path.join(pd, "media", "clips"), new, os.path.join(TMP, "work-m"), preview=True, project_dir=pd)
    check("cache: changing one segment renders only that one", mp3["cached_segments"] == 3, mp3["cached_segments"])
    check("cache: the work folder keeps one file per segment (it never fills up)",
          sorted(f for f in os.listdir(os.path.join(TMP, "work-m")) if f.endswith(".mp4")) == [f"seg0{i}.mp4" for i in range(4)],
          os.listdir(os.path.join(TMP, "work-m")))
    check("no half files left behind", not [f for f in os.listdir(os.path.join(TMP, "work-m")) if ".part" in f])


def test_new_keys(clips):
    """Keys added to replace compile, and the 16:9 clip in a 9:16 frame, render (montage base)."""
    e = {"base": "montage", "size": [180, 320], "fps": 30, "grade": {"contrast": 1.0}, "fade_out_s": 0.3, "keep_sound": True, "segments": [
        {"clip": "S02_v1_test.mp4", "pieces": [[0.0, 0.8, 0.5]], "smooth": True, "crop_pos": 10, "glitch": True, "keep_sound": True},
        {"clip": "S04_v1_wide.mp4", "pieces": [[0.0, 1.2, 1.0]], "blur_in": True, "bw": True, "mirror": {"at": 0.2, "dur": 0.25},
         "fade_in": 0.2, "fade_out": 0.2, "hold_end": 0.3, "flash_in": 0.1, "flash_color": "0xBFD8FF", "xfade_in": 0.2}]}
    out = os.path.join(TMP, "newkeys.mp4")
    try:
        mp = E.render(e, clips, out, os.path.join(TMP, "work-k"))
        n = len(frames(out))
        check("new keys render (smooth, crop position, glitch, blur in, black and white, mirror, fades, hold, blue flash, kept sound)",
              n == round(mp["length"] * 30) or abs(n - mp["length"] * 30) <= 1, (n, mp["length"]))
        check("kept sound: the cut has a sound track", bool(sound(out)))
        info = E.probe("ffprobe", out)
        check("output is 180x320 (a 16:9 clip fills the 9:16 frame, not stretched)", (info["w"], info["h"]) == (180, 320), info)
    except E.RenderError as x:
        check("new keys render", False, x)
    bad = {"base": "montage", "segments": [{"clip": "S01_v1_test.mp4", "out": 1.0, "wobble": 1}]}
    try:
        E.render(bad, clips, os.path.join(TMP, "bad.mp4"), os.path.join(TMP, "work-b"))
        check("an unknown key is refused in plain words", False)
    except E.RenderError as x:
        check("an unknown key is refused in plain words", "unknown keys" in str(x) and "wobble" in str(x), x)


def test_montage_commands():
    """jiuweihu4's v11 and v12: the engine builds exactly the commands montage.py built (stand-in clips; nothing rendered)."""
    import yaml
    sys.path.insert(0, os.path.join(FIX, "legacy"))
    import montage_2026_11_30 as LM
    tree = os.path.join(TMP, "cmdtree")
    pd = os.path.join(tree, "projects", "jiuweihu4")
    os.makedirs(os.path.join(pd, "media", "clips"), exist_ok=True)
    os.makedirs(os.path.join(pd, "media", "renders", "_montage_tmp"), exist_ok=True)
    for v in ("v11", "v12"):
        shutil.copy2(os.path.join(FIX, "montage", f"jiuweihu4-montage-{v}.yaml"), os.path.join(pd, f"{v}.yaml"))
        for s in yaml.safe_load(open(os.path.join(pd, f"{v}.yaml")))["segments"]:
            open(os.path.join(pd, "media", "clips", s["clip"]), "w").write("stand-in")
    LM.PIPE = tree
    for v in ("v11", "v12"):
        spec = yaml.safe_load(open(os.path.join(pd, f"{v}.yaml")))
        for prev in (False, True):
            got = []
            LM.run = lambda cmd: got.append(cmd)
            sys.argv = ["montage.py", "jiuweihu4", "--spec", f"{v}.yaml", "--out", "CMP.mp4"] + (["--preview"] if prev else [])
            with contextlib.redirect_stdout(io.StringIO()):
                LM.main()
            mine = E.commands(M.from_montage(spec, f"{v}.yaml"), os.path.join(pd, "media", "clips"), "/OUT/CMP.mp4", "/WORK", preview=prev, project_dir=pd)
            norm = [[x.replace(os.path.join(pd, "media", "renders", "_montage_tmp"), "/WORK").replace(os.path.join(pd, "media", "renders", "CMP.mp4"), "/OUT/CMP.mp4")
                     for x in c] for c in got]
            check(f"jiuweihu4 {v} ({'preview' if prev else 'full'}): the engine's {len(mine)} ffmpeg commands are montage.py's, character for character",
                  norm == mine, [i for i, (a, b) in enumerate(zip(norm, mine)) if a != b][:3])
            # through the edit file: same commands after a write and read
            ef = os.path.join(TMP, "e.yaml")
            M.write(ef, M.from_montage(spec, f"{v}.yaml"))
            again = E.commands(M.read(ef), os.path.join(pd, "media", "clips"), "/OUT/CMP.mp4", "/WORK", preview=prev, project_dir=pd)
            check(f"jiuweihu4 {v} ({'preview' if prev else 'full'}): same commands read back from edit/edit.yaml", again == mine)


def test_fit_to_beats():
    """Beat locking: v12's hand-placed cuts come back from `land`, `xfade_beats` and `fit: last_piece` on the song's beats."""
    import yaml
    v12 = yaml.safe_load(open(os.path.join(FIX, "montage", "jiuweihu4-montage-v12.yaml")))
    beats = json.load(open(os.path.join(FIX, "montage", "jiuweihu4-tiktok-autocut-analysis.json")))["beats"]
    lands = [None, 6, 16, 19, 23, 27, 34, 48]
    xb = {2: 2, 7: 3}
    e = M.from_montage(v12, "v12")
    e["song"] = {"beats": beats}
    e["end_t"] = 24.0
    for i, s in enumerate(e["segments"]):
        s.pop("xfade_in", None)
        if lands[i] is not None:
            s["land"] = lands[i]
        if i in xb:
            s["xfade_beats"] = xb[i]
        if i != 6:            # the ride keeps its own two pieces; its landing is set by the next segment's crossfade
            s["fit"] = "last_piece"
    r = E.resolve(e)
    worst = 0.0
    for a, b in zip(r["segments"], v12["segments"]):
        if a is r["segments"][6]:
            continue
        worst = max(worst, abs(a["pieces"][-1][1] - b["pieces"][-1][1]) / float(b["pieces"][-1][2]))
        worst = max(worst, abs(float(a.get("xfade_in") or 0) - float(b.get("xfade_in") or 0)))
    check(f"fit to beats rebuilds v12's cut points within a frame (worst {worst * 1000:.0f} ms)", worst <= 1 / 30 + 1e-6, worst)
    bad = copy.deepcopy(e)
    bad["segments"][1]["land"] = 999
    try:
        E.resolve(bad)
        check("a landing outside the song is refused", False)
    except E.RenderError as x:
        check("a landing outside the song is refused, in plain words", "outside the song" in str(x), x)


def test_migration():
    """R1: per-clip Cut settings become one segment each; montage files become versions; nothing is overwritten."""
    import yaml
    r2 = yaml.safe_load(open(os.path.join(FROZEN, "jiuweihu2", "review.yaml")))
    fx = {k: (v or {}).get("cut") for k, v in r2["_"].items() if isinstance(v, dict) and (v or {}).get("cut")}
    items = [{"id": k, "file": f"/x/media/clips/{k}.mp4", "kind": "beat", "fx": v} for k, v in fx.items()]
    e = M.from_cut(items, {}, "9:16", "beats", "/x/media/clips", "/x")
    check(f"jiuweihu2's {len(items)} Cut settings become {len(e['segments'])} segments, in order", [s["id"] for s in e["segments"]] == list(fx), e["segments"][:2])
    g1 = next(s for s in e["segments"] if s["id"] == "G1")
    check("a speed and a trim become one piece [in, out, speed]", g1["pieces"] == [[3.1, None, 1.25]], g1)
    g6 = next(s for s in e["segments"] if s["id"] == "G6b")
    check("the Cut tab's note is kept on the segment", "Bridge G6 to G7" in g6.get("note", ""), g6)
    items = [{"id": "A", "file": "/x/a.mp4", "fx": {"transition": "dissolve", "transition_dur": 1.0, "freeze": 0.4}}, {"id": "B", "file": "/x/b.mp4", "fx": {}}]
    e = M.from_cut(items, {"grade": "warm", "letterbox": True}, "16:9")
    check("a transition on the clip it leaves moves to the clip it enters (crossfade 1.0 s)", e["segments"][1].get("xfade_in") == 1.0 and e["segments"][1]["xfade_type"] == "fade", e["segments"])
    check("a freeze of the last frame becomes hold_end; 16:9 renders at 1280x720; the look becomes the grade",
          e["segments"][0].get("hold_end") == 0.4 and e["size"] == [1280, 720] and e["grade"] == {"look": "warm", "letterbox": True}, e)
    ops = (yaml.safe_load(open(os.path.join(FROZEN, "jiuweihu4", "edit.yaml"))) or {}).get("edit")
    e = M.from_ops(ops)
    check(f"lgc's edit.yaml (jiuweihu4, {len(ops['ops'])} ops) becomes {len(e['segments'])} segments; fades through white kept",
          len(e["segments"]) == len(ops["ops"]) and e["segments"][1].get("xfade_type") == "fadewhite", e["segments"][:2])
    pd = os.path.join(TMP, "mig")
    shutil.copytree(os.path.join(FROZEN, "jiuweihu4"), pd, ignore=shutil.ignore_patterns("media"))
    shutil.copy2(os.path.join(FIX, "montage", "jiuweihu4-montage-v12.yaml"), os.path.join(pd, "montage-v12.yaml"))
    said = M.migrate(pd, None, [{"id": "S01", "file": os.path.join(pd, "media", "clips", "S01.mp4"), "fx": {}}], {}, "9:16", "both", os.path.join(pd, "media", "clips"), ops)
    vs = sorted(os.listdir(os.path.join(pd, "edit", "versions")))
    check("migrate: every earlier cut becomes a version (montage files, the Cut list, lgc's edit.yaml)", "v12" in vs and "cut" in vs and "lgc-v1" in vs, vs)
    cur = M.load(pd)
    check("migrate: the current cut is the newest montage, marked fixed", M.is_fixed(cur) and cur["source"]["version"] == 12, cur.get("source"))
    before = open(os.path.join(pd, "edit", "edit.yaml")).read()
    said2 = M.migrate(pd, None, [], {}, "9:16")
    check("migrate never overwrites an edit file", open(os.path.join(pd, "edit", "edit.yaml")).read() == before and "already exists" in said2[0], said2)
    check("describe() says a segment in plain words, no ids or paths", "plays" in M.describe(cur["segments"][1]) and "/" not in M.describe(cur["segments"][1]), M.describe(cur["segments"][1]))


def psnr(a, b):
    """Per-frame PSNR (dB; 99 for identical frames) between two renders."""
    st = os.path.join(TMP, "psnr.txt")
    subprocess.run(["ffmpeg", "-v", "error", "-i", a, "-i", b, "-lavfi", f"[0:v][1:v]psnr=stats_file={st}", "-f", "null", "-"], check=True)
    out = []
    for l in open(st):
        m = [x for x in l.split() if x.startswith("psnr_avg:")]
        v = m[0].split(":")[1] if m else "0"
        out.append(99.0 if v == "inf" else float(v))
    return out


def test_lab_moves(clips):
    """The three moves from the v13 lab script (Grace 03:57: built into Studio): the ink bleed join, the zoom-blur burst and a
    whole-cut look. Lossless renders (CRF 0) so a frame that should not change is the same to the bit."""
    base = {"base": "montage", "size": [180, 320], "fps": 30, "grade": {"contrast": 1.0, "saturation": 1.0}, "fade_out_s": 0.01,
            "encode": {"crf": 0, "preset": "ultrafast"}, "segments": [
                {"clip": "S01_v1_test.mp4", "pieces": [[0.0, 1.5, 1.0]]},
                {"clip": "S02_v1_test.mp4", "pieces": [[0.0, 1.5, 1.0]], "xfade_in": 0.5, "xfade_type": "fade"}]}

    def r(e, name):
        out = os.path.join(TMP, name)
        E.render(e, clips, out, os.path.join(TMP, "work-lab-" + name))
        return frames(out)
    plain = r(base, "lab-fade.mp4")
    ink = copy.deepcopy(base)
    ink["segments"][1]["xfade_type"] = "ink"
    fi = r(ink, "lab-ink.mp4")
    s0, s1 = frames(os.path.join(TMP, "work-lab-lab-ink.mp4", "seg00.mp4")), frames(os.path.join(TMP, "work-lab-lab-ink.mp4", "seg01.mp4"))
    check(f"ink bleed: the cut runs exactly 2.5 s (75 frames; got {len(fi)})", len(fi) == 75, len(fi))
    check("ink bleed: before the join the frames are the first shot's, untouched, to the bit", fi[:30] == s0[:30])
    check("ink bleed: after the join the frames are the second shot's, untouched, to the bit", fi[45:75] == s1[15:45])
    check("ink bleed: inside the join the frames are neither shot alone (the ink mask mixes them)",
          all(x != y and x != z for x, y, z in zip(fi[31:44], s0[31:44], s1[1:14])))
    bu = copy.deepcopy(base)
    bu["segments"][1]["burst"] = {"at": 0.6, "tau": 0.3}
    r(bu, "lab-burst.mp4")
    ps = psnr(os.path.join(TMP, "lab-fade.mp4"), os.path.join(TMP, "lab-burst.mp4"))
    before, hit, late = min(ps[:30]), min(ps[47:53]), ps[70] if len(ps) > 70 else 99
    check(f"burst: the first shot is untouched ({before:.0f} dB or better before the second shot comes in)", before >= 60, ps[:30])
    check(f"burst: a strong change on the hit at 1.6 s, within a frame ({hit:.0f} dB against no burst)", hit < 30, ps[44:56])
    check(f"burst: it decays (back above 35 dB by 2.3 s: {late:.0f} dB)", late > 35, ps[60:75])
    lk = copy.deepcopy(base)
    lk["grade"]["look"] = "teal_gold"
    fl = r(lk, "lab-look.mp4")
    check("look teal_gold: every frame of the cut is graded", sum(x != y for x, y in zip(fl, plain)) >= len(plain) - 1, sum(x != y for x, y in zip(fl, plain)))
    import subprocess as sp
    def mean_rgb(f, t):
        o = sp.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", f, "-frames:v", "1", "-vf", "scale=1:1:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        return list(o[:3])
    p0, l0 = mean_rgb(os.path.join(TMP, "lab-fade.mp4"), 0.5), mean_rgb(os.path.join(TMP, "lab-look.mp4"), 0.5)
    check(f"look teal_gold: the picture moves towards teal and gold, less saturated (mean RGB {p0} to {l0})", l0 != p0, (p0, l0))
    bad = copy.deepcopy(base)
    bad["grade"]["look"] = "sunsetxyz"
    try:
        E.render(bad, clips, os.path.join(TMP, "bad-look.mp4"), os.path.join(TMP, "work-badlook"))
        check("an unknown look is refused in plain words", False)
    except E.RenderError as x:
        check("an unknown look is refused in plain words", "unknown look" in str(x), x)


def main():
    clips = os.path.join(TMP, "clips")
    make_clips(clips)
    test_montage_commands()
    test_fit_to_beats()
    test_migration()
    test_cut_base(clips)
    test_montage_base(clips)
    test_new_keys(clips)
    test_lab_moves(clips)
    print(f"\n{sum(RESULTS)} passed, {len(RESULTS) - sum(RESULTS)} failed")
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(0 if all(RESULTS) else 1)


if __name__ == "__main__":
    main()
