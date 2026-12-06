#!/usr/bin/env python3
"""Download every slide listed in posts.tsv into posts/NN_<noteid>/KK.jpg.
Skips files already present, so it can be rerun safely.
Usage: python3 download.py [max_seconds]"""
import csv, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 1e9
T0 = time.time()
jobs = []
for row in csv.reader(open(os.path.join(HERE, "posts.tsv"), encoding="utf-8"), delimiter="\t"):
    n, nid, fids = int(row[0]), row[1], row[10].split()
    d = os.path.join(HERE, "posts", f"{n:02d}_{nid}")
    os.makedirs(d, exist_ok=True)
    for k, f in enumerate(fids, 1):
        out = os.path.join(d, f"{k:02d}.jpg")
        if not os.path.exists(out) or os.path.getsize(out) < 5000:
            jobs.append((f, out))
def get(job):
    f, out = job
    if time.time() - T0 > LIMIT:
        return "skip"
    url = f"https://ci.xiaohongshu.com/{f}?imageView2/2/w/1440/format/jpg"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Referer": "https://www.xiaohongshu.com/"})
    try:
        data = urllib.request.urlopen(req, timeout=30).read()
        if len(data) < 5000:
            return "small"
        open(out, "wb").write(data)
        return "ok"
    except Exception as e:
        return "err"
with ThreadPoolExecutor(6) as ex:
    res = list(ex.map(get, jobs))
print(len(jobs), "pending;", {r: res.count(r) for r in set(res)})
