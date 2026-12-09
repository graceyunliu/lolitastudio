#!/usr/bin/env python3
"""Bring takes made on the Dreamina website into Studio (AGE-403).

Grace makes many takes on the Dreamina website and downloads them; Studio then cannot see them, so its checks never run
and the shots show "no frame yet". This finds those downloads and files each one on the right project and group.

How a download is matched:
  - Dreamina names a download `dreamina-<date>-<id>-<first ~40 characters of the prompt>....mp4`.
  - Studio compares that opening with every prompt it knows: each group's prompt and every prompt file the takes log
    names. Punctuation, spaces and the characters Dreamina swaps for safe ones are ignored.
  - The video's length narrows it further when the prompt or model names one (for example "30s").
  - A download whose bytes equal a take already in the project is skipped, so nothing is imported twice.

What happens next:
  - exactly one match: the take is copied to media/clips/<group>_take<n>.mp4 with a sidecar .json naming its source, and
    a takes.csv row is added (tool dreamina-web, prompt file, date). Nothing is marked a keeper; the checkers and Grace decide.
  - several matches or none: nothing is copied; the report lists the candidates so the choice is one click, not a rename.

Usage: bin/take_import.py [--dir <folder>]... [--project <id>] [--apply]
Without --apply it only reports. Folders default to every lolitagc folder whose name starts with "testing".
"""
import argparse
import datetime
import glob
import hashlib
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PIPE = os.path.dirname(HERE)
LGC = os.path.dirname(PIPE)
sys.path.insert(0, HERE)
from studio_files import append_text, write_text  # noqa: E402

NAME = re.compile(r"^dreamina-(\d{4}-\d{2}-\d{2})-(\d+)-(.+?)(?:\.{2,}|…)?\.(mp4|mov)$", re.I)
SECONDS = re.compile(r"(\d{1,2})\s*(?:s|秒)\b", re.I)


def norm(text):
    """Comparable form: no spaces or punctuation (Dreamina swaps ':' and '/' for '_' in file names)."""
    return re.sub(r"[\s\W_]+", "", str(text or ""), flags=re.U).lower()


def parse_download(path):
    m = NAME.match(os.path.basename(path))
    if not m:
        return None
    return {"file": path, "date": m.group(1), "id": m.group(2), "prefix": m.group(3)}


def sha1(path, _cache={}):
    st = os.stat(path)
    key = (path, st.st_size, st.st_mtime_ns)
    if key not in _cache:
        h = hashlib.sha1()
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        _cache[key] = h.hexdigest()
    return _cache[key]


def seconds_of(path):
    import subprocess
    try:
        import videogen
        ffprobe = videogen.tool("ffprobe") or "ffprobe"
    except Exception:
        ffprobe = "ffprobe"
    r = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return None


def _read(path):
    try:
        return open(path, encoding="utf-8").read()
    except (OSError, UnicodeDecodeError):
        return ""


def prompt_candidates(project_dir):
    """[{group, prompt_ref, text, seconds}] for one project: group prompts first, then prompt files named in takes.csv."""
    import lgc
    out = []
    pid = os.path.basename(project_dir)
    try:
        d, p, shots, edit, takes, media = lgc.load(pid)
        groups = lgc.load_groups(d)
    except (Exception, SystemExit):
        return out
    for g in groups:
        text = ""
        if g.get("prompt_source"):
            try:
                text = lgc.markdown_prompt(d, g["prompt_source"]) or ""
            except Exception:
                text = ""
        if text:
            m = SECONDS.search(str(g.get("model") or "") + " " + text[:400])
            out.append({"group": g["id"], "prompt_ref": (g["prompt_source"] or {}).get("file", ""), "text": text,
                        "seconds": int(m.group(1)) if m else None})
    for r in lgc.read_csv(os.path.join(d, "takes.csv")):
        ref = str(r.get("prompt_ref") or "")
        f = ref.split(" (")[0].strip()
        full = os.path.join(d, f)
        if f and os.path.isfile(full) and not any(c["prompt_ref"] == f and c["group"] == r.get("shot") for c in out):
            m = SECONDS.search(str(r.get("model") or ""))
            out.append({"group": str(r.get("shot") or ""), "prompt_ref": f, "text": _read(full),
                        "seconds": int(m.group(1)) if m else None})
    return out


def known_hashes(project_dir):
    """sha1 -> file for every take already in the project (clips and the takes log's files)."""
    out = {}
    for f in glob.glob(os.path.join(project_dir, "media", "clips", "*.mp4")) + glob.glob(os.path.join(project_dir, "media", "tests", "*.mp4")):
        try:
            out[sha1(f)] = f
        except OSError:
            pass
    return out


def match(download, projects, seconds=None):
    """-> (status, details). status: already | matched | ambiguous | unmatched."""
    h = sha1(download["file"])
    for pid, info in projects.items():
        if h in info["hashes"]:
            return "already", {"project": pid, "as": os.path.basename(info["hashes"][h])}
    pre = norm(download["prefix"])
    hits = []
    for pid, info in projects.items():
        for c in info["prompts"]:
            if pre and norm(c["text"]).startswith(pre):
                hits.append(dict(c, project=pid, text=None))
    if seconds is not None and len(hits) > 1:
        timed = [c for c in hits if c["seconds"] and abs(c["seconds"] - seconds) <= 1.5]
        if timed:
            hits = timed
    groups = {(c["project"], c["group"]) for c in hits}
    if len(groups) == 1:
        c = hits[0]
        return "matched", {"project": c["project"], "group": c["group"], "prompt_ref": c["prompt_ref"]}
    if not hits:
        return "unmatched", {}
    return "ambiguous", {"candidates": sorted({(c["project"], c["group"], c["prompt_ref"]) for c in hits})}


def next_take_name(clips_dir, group):
    n = 1
    while os.path.exists(os.path.join(clips_dir, f"{group}_take{n}.mp4")):
        n += 1
    return f"{group}_take{n}.mp4"


def import_take(download, project, group, prompt_ref, seconds=None):
    d = os.path.join(PIPE, "projects", project)
    clips = os.path.join(d, "media", "clips")
    os.makedirs(clips, exist_ok=True)
    name = next_take_name(clips, group)
    dest = os.path.join(clips, name)
    shutil.copy2(download["file"], dest)
    write_text(os.path.splitext(dest)[0] + ".json", json.dumps({
        "source": os.path.basename(download["file"]), "tool": "dreamina-web", "imported": datetime.datetime.now().isoformat(timespec="seconds"),
        "prompt_ref": prompt_ref, "seconds": seconds}, ensure_ascii=False, indent=1) + "\n")
    row = [download["date"], group, "video", "dreamina-web", f"imported from the Dreamina website ({round(seconds) if seconds else '?'}s)",
           prompt_ref, "", "", "", "", name, ""]
    takes = os.path.join(d, "takes.csv")
    import csv, io
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerow(row)
    append_text(takes, buf.getvalue())
    return dest


def default_dirs():
    """The real browser download crossing, plus legacy testing folders used during rollout."""
    downloads = os.path.join(os.path.expanduser("~"), "Downloads")
    return ([downloads] if os.path.isdir(downloads) else []) + \
           sorted(p for p in glob.glob(os.path.join(LGC, "testing*")) if os.path.isdir(p))


def scan(dirs=None, project=None, apply=False):
    projects = {}
    root = os.path.join(PIPE, "projects")
    for pid in sorted(os.listdir(root)):
        d = os.path.join(root, pid)
        if pid.startswith("_") or not os.path.isfile(os.path.join(d, "project.yaml")) or (project and pid != project):
            continue
        prompts = prompt_candidates(d)
        if prompts:
            projects[pid] = {"prompts": prompts, "hashes": known_hashes(d)}
    report = []
    for folder in dirs or default_dirs():
        for f in sorted(glob.glob(os.path.join(folder, "**", "dreamina-*"), recursive=True)):
            dl = parse_download(f)
            if not dl:
                continue
            secs = seconds_of(f)
            status, info = match(dl, projects, secs)
            row = {"file": os.path.basename(f), "date": dl["date"], "seconds": round(secs, 1) if secs else None, "status": status, **info}
            if status == "matched" and apply:
                dest = import_take(dl, info["project"], info["group"], info["prompt_ref"], secs)
                row.update(status="imported", to=os.path.basename(dest))
                projects[info["project"]]["hashes"][sha1(dest)] = dest
            report.append(row)
    return report


def watch(every_s=300):
    """Studio runs this in the background: import unambiguous downloads as they appear (AGE-403). Never deletes anything."""
    import time
    while True:
        try:
            scan(apply=True)
        except Exception as e:   # a bad file must not stop Studio
            sys.stderr.write(f"take import: {type(e).__name__}: {e}\n")
        time.sleep(every_s)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", action="append")
    ap.add_argument("--project")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    rep = scan(a.dir, a.project, a.apply)
    for r in rep:
        print(json.dumps(r, ensure_ascii=False))
    counts = {}
    for r in rep:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    print(json.dumps({"summary": counts}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
