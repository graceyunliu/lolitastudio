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
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(f"\n{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
