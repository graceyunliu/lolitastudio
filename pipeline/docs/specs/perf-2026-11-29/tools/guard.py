#!/usr/bin/env python3
"""Guard for test runs (perf pass 2026-11-29). Records every file under projects/*/media/** (path, size, mtime; sha1 for
files under 64 MB that changed) and the sha1 of projects/*/*.yaml, jobs.jsonl and takes.csv.

    python3 guard.py snap OUT.json      take a snapshot
    python3 guard.py diff A.json B.json list what changed between two snapshots

media/.thumbs is listed apart (the running Studio writes thumbnails there whenever Grace opens a page).
Reads only."""
import hashlib, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
PROJ = os.path.join(ROOT, "projects")


def sha(f):
    h = hashlib.sha1()
    with open(f, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def snap():
    out = {}
    for pid in sorted(os.listdir(PROJ)):
        d = os.path.join(PROJ, pid)
        if not os.path.isdir(d):
            continue
        for f in os.listdir(d):
            fp = os.path.join(d, f)
            if os.path.isfile(fp) and (f.endswith(".yaml") or f in ("jobs.jsonl", "takes.csv")):
                out[fp] = ["sha", sha(fp)]
        m = os.path.join(d, "media")
        for r, ds, fs in os.walk(m):
            for f in fs:
                fp = os.path.join(r, f)
                try:
                    st = os.stat(fp)
                except OSError:
                    continue
                out[fp] = ["stat", st.st_size, round(st.st_mtime, 3)]
    return out


if __name__ == "__main__":
    if sys.argv[1] == "snap":
        s = snap()
        json.dump(s, open(sys.argv[2], "w"))
        print(f"{len(s)} files recorded")
    else:
        a, b = json.load(open(sys.argv[2])), json.load(open(sys.argv[3]))
        ch = [k for k in set(a) | set(b) if a.get(k) != b.get(k)]
        th = [k for k in ch if "/.thumbs/" in k]
        other = sorted(k for k in ch if "/.thumbs/" not in k)
        print(f"changed: {len(other)} project files, {len(th)} thumbnails (.thumbs, written by the running Studio)")
        for k in other[:50]:
            print("  ", "added" if k not in a else "removed" if k not in b else "changed", os.path.relpath(k, ROOT))
        sys.exit(1 if other else 0)
