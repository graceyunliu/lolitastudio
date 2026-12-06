#!/usr/bin/env python3
"""Fingerprint of the real projects, taken before and after a test run (auto-edit build, Nov 30 2026): sha1 of every
projects/*/*.yaml and projects/*/edit/**, and size plus modification time of every file under projects/*/media/.
Reads only.   python3 tests/checksum_projects.py   -> one line: the fingerprint and the file counts."""
import glob, hashlib, os

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
h, n_y, n_m = hashlib.sha1(), 0, 0
P = os.path.join(SRC, "projects")
for f in sorted(glob.glob(os.path.join(P, "*", "*.yaml")) + glob.glob(os.path.join(P, "*", "edit*", "**", "*"), recursive=True)):
    if os.path.isfile(f):
        h.update(f.encode() + open(f, "rb").read())
        n_y += 1
for root, dirs, files in os.walk(P):
    if os.sep + "media" not in root:
        continue
    for x in sorted(files):
        st = os.stat(os.path.join(root, x))
        h.update(f"{root}/{x}:{st.st_size}:{st.st_mtime_ns}".encode())
        n_m += 1
print(h.hexdigest()[:16], f"({n_y} yaml and edit files, {n_m} media files)")
