#!/usr/bin/env python3
"""Builds a frozen test copy of real projects (2026-11-29, perf pass): tests that used to copy Grace's live projects
read this instead, so they stop failing when she works.

    python3 tests/fixtures/make_frozen.py OUT_DIR pid [pid ...]       pid+ keeps renders/ and release/; plain pid leaves them out

Text files (yaml, csv, jsonl, md, txt, json, html) are copied as they are. Every image becomes a small stand-in of the
same kind, shape and name (its own colour, so each has its own sha1), except Studio's own layout guides
(media/qc/blocking, copied), and every video a few placeholder bytes; file
dates are kept. Left out: room/ (chat), .thumbs, locks, backups, and media/renders/ and release/ unless the id is
written with a + (without them a copy is "in production", as tests of the shot drawer expect). Reads the real projects only; writes only under OUT_DIR.
"""
import hashlib, os, shutil, sys

SRC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TEXT = (".yaml", ".yml", ".csv", ".jsonl", ".md", ".txt", ".json", ".html")
IMG = (".png", ".jpg", ".jpeg", ".webp")
VID = (".mp4", ".mov", ".m4v", ".webm")
SKIP_DIRS = {"room", ".thumbs", "__pycache__", "_removed"}


def stand_in(src, dst):
    from PIL import Image
    try:
        with Image.open(src) as im:
            w, h = im.size
    except Exception:
        w, h = 16, 9
    k = 48.0 / max(w, h)
    c = hashlib.md5(os.path.basename(src).encode()).digest()
    Image.new("RGB", (max(1, int(w * k)), max(1, int(h * k))), (c[0], c[1], c[2])).save(
        dst, "PNG" if dst.lower().endswith(".png") else "WEBP" if dst.lower().endswith(".webp") else "JPEG")


def freeze(pid, out, keep_release=False):
    src = os.path.join(SRC, "projects", pid)
    dst = os.path.join(out, pid)
    n = 0
    for root, dirs, files in os.walk(src):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS and not x.startswith(".")
                         and (keep_release or x not in ("renders", "release")))
        o = os.path.join(dst, os.path.relpath(root, src))
        os.makedirs(o, exist_ok=True)
        for f in sorted(files):
            if f.startswith(".") or ".bak" in f:
                continue
            a, b = os.path.join(root, f), os.path.join(o, f)
            ext = os.path.splitext(f)[1].lower()
            if ext in TEXT:
                shutil.copy2(a, b)
            elif ext in IMG and os.sep + os.path.join("qc", "blocking") + os.sep in a + os.sep and os.path.getsize(a) < 400_000:
                shutil.copy2(a, b)                  # layout guides are Studio's own drawings: tests compare them to a fresh drawing
            elif ext in IMG:
                stand_in(a, b)
            elif ext in VID:
                with open(b, "wb") as fh:
                    fh.write(b"stand-in video for tests: " + f.encode())
            else:
                continue
            st = os.stat(a)
            os.utime(b, ns=(st.st_atime_ns, st.st_mtime_ns))
            n += 1
    jf = os.path.join(dst, "jobs.jsonl")           # no clip is generating in a frozen copy
    if os.path.exists(jf):
        L = [l for l in open(jf, encoding="utf-8") if '"state": "submitted"' not in l]
        open(jf, "w", encoding="utf-8").writelines(L)
    return n


if __name__ == "__main__":
    out = sys.argv[1]
    for pid in sys.argv[2:]:
        print(pid, freeze(pid.rstrip("+"), out, pid.endswith("+")), "files")
