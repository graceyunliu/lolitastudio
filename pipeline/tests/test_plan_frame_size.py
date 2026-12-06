"""The plan's film follows the project's shape: 16:9 projects render 1920x1080 (preview half that), vertical ones 1080x1920 (2026-11-30)."""
import os, sys, subprocess, tempfile, shutil, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "bin"))
import autoedit, edit_engine as E, lgc
R = []
def check(n, ok): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n)
check("16:9 project frame", autoedit.frame_size({"_aspect": "16:9"}) == [1920, 1080])
check("9:16 project frame", autoedit.frame_size({"_aspect": "9:16"}) == [1080, 1920])
check("aspect read from the project file when no version", autoedit.frame_size({"project": {"aspect_ratio": "16:9"}}) == [1920, 1080])
d, p, *_ = lgc.load("changfengyao")
check("changfengyao is a 16:9 project", autoedit.frame_size(p) == [1920, 1080])
clip = sorted(glob.glob(os.path.join(d, "media", "clips", "*.mp4")))[0]
tmp = tempfile.mkdtemp(prefix="psize-")
try:
    e = {"base": "montage", "size": autoedit.frame_size(p), "fps": 30, "end_t": 1.5, "segments": [{"clip": os.path.basename(clip), "pieces": [[0, 1.5, 1.0]]}]}
    out = os.path.join(tmp, "o.mp4")
    E.render(e, os.path.dirname(clip), out, os.path.join(tmp, "w"), preview=True, project_dir=d, write_map=False)
    wh = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip()
    check("the rendered preview is landscape (960x540)", wh == "960,540")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(f"\n{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
