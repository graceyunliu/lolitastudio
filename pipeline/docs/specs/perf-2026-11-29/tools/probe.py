#!/usr/bin/env python3
"""Read-only probe of Studio's GET routes (perf pass 2026-11-29). Imports bin/ui.py in this process and calls the
route functions against the real projects with every write blocked: a write-mode open() inside projects/ goes to a
throwaway file in /tmp and is reported; makedirs/rename/replace/utime/remove inside projects/ are refused and reported.
Counts per call: files opened for reading, listdir, stat-like calls, os.walk, yaml parses.

    python3 probe.py <pid> [route ...]      routes: state upcoming fp jobs shot:<id>
    python3 probe.py <pid> --profile state  cProfile, top 30 by cumulative time
"""
import builtins, collections, cProfile, io, os, pstats, sys, tempfile, time

PIPE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
BIN = os.environ.get("PROBE_BIN") or os.path.join(PIPE, "bin")
PROJ = os.path.realpath(os.path.join(PIPE, "projects"))
sys.path.insert(0, BIN)
C = collections.Counter()
BLOCKED = []
_open, _listdir, _stat, _walk, _scandir = builtins.open, os.listdir, os.stat, os.walk, os.scandir
TMP = tempfile.mkdtemp(prefix="probe-", dir="/tmp")


def inside(p):
    try:
        r = os.path.realpath(os.fspath(p)); return r.startswith(PROJ + os.sep) or r == PROJ
    except TypeError:
        return False


def g_open(f, mode="r", *a, **k):
    if isinstance(f, (str, bytes, os.PathLike)) and any(c in mode for c in "wax+") and inside(f):
        BLOCKED.append(("write", os.path.relpath(os.fspath(f), PIPE)))
        return _open(os.path.join(TMP, str(len(BLOCKED))), mode, *a, **k)
    if isinstance(f, (str, os.PathLike)):
        C["open_read"] += 1
        C["open:" + os.path.basename(os.fspath(f))] += 1
    return _open(f, mode, *a, **k)


def refuse(name, real):
    def w(p, *a, **k):
        if inside(p):
            BLOCKED.append((name, os.path.relpath(os.fspath(p), PIPE)))
            if name == "makedirs":
                return None
            return None
        return real(p, *a, **k)
    return w


def g_listdir(p="."):
    C["listdir"] += 1
    return _listdir(p)


def g_stat(p, *a, **k):
    C["stat"] += 1
    return _stat(p, *a, **k)


def g_walk(p, *a, **k):
    C["walk"] += 1
    return _walk(p, *a, **k)


def g_scandir(p="."):
    C["scandir"] += 1
    return _scandir(p)


builtins.open = g_open
io.open = g_open
os.listdir, os.stat, os.walk, os.scandir = g_listdir, g_stat, g_walk, g_scandir
for n in ("makedirs", "mkdir", "rename", "replace", "utime", "remove", "unlink", "symlink", "link", "rmdir"):
    setattr(os, n, refuse(n, getattr(os, n)))
import shutil
for n in ("copy", "copy2", "copyfile", "move", "rmtree"):
    real = getattr(shutil, n)
    setattr(shutil, n, (lambda real, n: (lambda a, b=None, *x, **k: BLOCKED.append((n, str(b or a))) if inside(b or a) else real(a, b, *x, **k)))(real, n))

import yaml
_safe = yaml.safe_load
def g_yaml(s, *a, **k):
    C["yaml_parse"] += 1
    return _safe(s, *a, **k)
yaml.safe_load = g_yaml

t0 = time.perf_counter()
import ui  # noqa
import_ms = (time.perf_counter() - t0) * 1000


def route(pid, r):
    if r == "state":
        return ui.state(pid)
    if r == "upcoming":
        return ui.upcoming()
    if r == "fp":
        return {"fp": ui.fingerprint(pid), "stale": ui.code_sig() > ui.START_SIG}
    if r == "jobs":
        return ui.jobs(pid)
    if r.startswith("thumbs"):            # every still of the project through allowed_path + thumb, as /thumb does (w=480)
        st = ui.state(pid)
        fs = [f for sh in st["shots"] for f in sh["stills"]][:int(r[7:] or 30)]
        t = time.perf_counter(); hit = 0
        for f in fs:
            key = os.path.join((ui.lgc.load(pid)[1].get("_media")), ".thumbs")
            C.clear()
            if ui.allowed_path(pid, f):
                out = ui.thumb(pid, f, 480)
                hit += out.startswith(key)
        return {"n": len(fs), "ms_each": round((time.perf_counter() - t) * 1000 / max(1, len(fs)), 1), "blocked_writes": len(BLOCKED)}
    if r.startswith("shot:"):
        return ui.shot_detail(pid, r[5:])
    raise SystemExit("unknown route " + r)


if __name__ == "__main__":
    import json
    pid = sys.argv[1]
    args = sys.argv[2:]
    if args[:1] == ["--profile"]:
        pr = cProfile.Profile()
        route(pid, args[1])        # warm
        pr.enable()
        route(pid, args[1])
        pr.disable()
        st = pstats.Stats(pr)
        st.sort_stats("cumulative").print_stats(int(os.environ.get("TOP", 35)))
        sys.exit()
    print(f"import ui: {import_ms:.0f} ms")
    for r in args or ["state", "upcoming", "fp", "jobs"]:
        for run in ("cold", "warm", "warm"):
            C.clear()
            t = time.perf_counter()
            out = route(pid, r)
            ms = (time.perf_counter() - t) * 1000
            size = len(json.dumps(out, ensure_ascii=False, default=str).encode())
            top = ", ".join(f"{k[5:]} x{v}" for k, v in C.most_common() if k.startswith("open:"))[:300]
            print(f"{r:10s} {run}: {ms:7.0f} ms  {size/1024:6.1f} KB  reads {C['open_read']}  listdir {C['listdir']}  stat {C['stat']}  walk {C['walk']}  yaml {C['yaml_parse']}")
            if run == "cold":
                print("           most read:", top)
    print("blocked writes:", sorted(set(BLOCKED))[:30] or "none")
