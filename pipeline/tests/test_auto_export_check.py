"""Studio runs the export check on every finished edited film and shows it (2026-11-30, Grace 17:46)."""
import os, sys, subprocess, tempfile, shutil, glob, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "bin"))
import edittools, lgc, ui
R = []
def check(n, ok): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n)
check("a 16:9 project uses the 16:9 release spec", edittools.platform_for({"_aspect": "16:9"}) == "release")
check("a vertical project keeps the TikTok spec", edittools.platform_for({"_aspect": "9:16"}) == "tiktok")
tmp = tempfile.mkdtemp(prefix="achk-")
try:
    media = os.path.join(tmp, "media"); os.makedirs(media)
    f = os.path.join(tmp, "land.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=1280x720:r=30:d=3", "-f", "lavfi", "-i", "sine=f=440:d=3", "-shortest",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", f], check=True)
    r = edittools.auto_check(tmp, {"_aspect": "16:9", "project": {}}, media, f, None)
    names = {x[1]: x[0] for x in r["rows"]}
    check("a landscape film passes the 16:9 shape check", names.get("aspect") == "PASS")
    check("sound is measured (loudness row present)", "loudness" in names)
    check("the result is saved next to the media for the panel", os.path.isfile(os.path.join(media, "qc", "land-check.json")))
    check("ui reads it back", (ui._read_check(tmp, f) or {}).get("platform") == "release")
    g = os.path.join(tmp, "silent.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=1280x720:r=30:d=2", "-c:v", "libx264", "-pix_fmt", "yuv420p", g], check=True)
    r2 = edittools.auto_check(tmp, {"_aspect": "16:9", "project": {}}, media, g, {"guide_audio": True})
    s2 = [x for x in r2["rows"] if x[1] == "sound"]
    check("a film that should have sound but has none is a warning", s2 and s2[0][0] == "WARN")
    v = os.path.join(tmp, "vert.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=720x1280:r=30:d=2", "-c:v", "libx264", "-pix_fmt", "yuv420p", v], check=True)
    r3 = edittools.auto_check(tmp, {"_aspect": "16:9", "project": {}}, media, v, None)
    check("a vertical film on a 16:9 project fails the shape check", any(x[1] == "aspect" and x[0] == "FAIL" for x in r3["rows"]))
    check("a broken file never raises", edittools.auto_check(tmp, {"_aspect": "16:9"}, media, os.path.join(tmp, "nope.mp4"), None).get("fails") is not None)
    # a title card on a black ground is planned black, not a failure (2026-12-07 e2e)
    h = os.path.join(tmp, "carded.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=1280x720:r=30:d=2", "-f", "lavfi", "-i", "color=c=black:s=1280x720:r=30:d=3",
                    "-f", "lavfi", "-i", "testsrc2=s=1280x720:r=30:d=2", "-filter_complex", "[0][1][2]concat=n=3:v=1:a=0,format=yuv420p", "-c:v", "libx264", h], check=True)
    ops = lambda mid: [{"clip": "A.mp4", "in": 0, "out": 2}, {"clip": mid, "in": 0, "out": 3}, {"clip": "B.mp4", "in": 0, "out": 2}]
    pp = {"_aspect": "16:9", "project": {}, "_clips": tmp}
    r4 = edittools.auto_check(tmp, pp, media, h, {"ops": ops("S04_card.mp4")})
    b4 = [x for x in r4["rows"] if x[1] == "black"]
    check("black inside a title-card clip is info, not a fail", b4 and all(x[0] == "INFO" for x in b4))
    r5 = edittools.auto_check(tmp, pp, media, h, {"ops": ops("S05_shot.mp4")})
    check("black inside an ordinary clip still fails", any(x[1] == "black" and x[0] == "FAIL" for x in r5["rows"]))
    # segment edits (the auto-edit) give spans through the timeline, not ops
    tl = {"segments": [{"index": 0, "clip": "A.mp4", "start": 0, "end": 2, "pieces": [[0, 2, 1.0]]}, {"index": 1, "clip": "S04_card.mp4", "start": 2, "end": 5, "pieces": [[0, 3, 1.0]]},
                       {"index": 2, "clip": "B.mp4", "start": 5, "end": 7, "pieces": [[0, 2, 1.0]]}]}
    r6 = edittools.auto_check(tmp, pp, media, h, {"segments": [1], "_spans": edittools.spans_from_timeline(tl)})
    check("a segment edit's title card black is info too", any(x[1] == "black" and x[0] == "INFO" and "title card" in x[3] for x in r6["rows"]))
    src = open(os.path.join(HERE, "..", "bin", "ui.py")).read() + open(os.path.join(HERE, "..", "bin", "autoedit.py")).read()
    check("both render paths hand the check the timeline spans", src.count("spans_from_timeline(timeline)") >= 2)
    import autoedit
    check("a dialogue project keeps the clips' sound unless turned off", autoedit.keep_sound_on({"project": {"modules": ["dialogue"]}}, {}) is True)
    check("a saved choice wins over the dialogue default", autoedit.keep_sound_on({"project": {"modules": ["dialogue"]}}, {"keep_clip_sound": False}) is False)
    check("a project with no dialogue module stays silent by default", autoedit.keep_sound_on({"project": {"modules": ["fight"]}}, {}) is False)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(f"\n{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
