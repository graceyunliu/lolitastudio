"""A song file sitting in the project folder itself is offered on the plan card (2026-11-30, changfengyao_liuyuning.mp3)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "bin"))
import autoedit, lgc
R = []
def check(n, ok): R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n)
d, p, shots, edit, takes, media = lgc.load("changfengyao")
names = [os.path.basename(x) for x in autoedit.song_candidates(d, media)]
check("changfengyao_liuyuning.mp3 is offered", "changfengyao_liuyuning.mp3" in names)
check("no file is listed twice", len(names) == len(set(names)))
print(f"\n{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
