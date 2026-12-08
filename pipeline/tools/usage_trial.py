#!/usr/bin/env python3
"""Before and after test for the scoped task files (usage budget plan, slice 2, 2026-12-07).

Runs the real group-prompt task on a SCRATCH copy of one project (never the real project, real usage log or real kb):
the same group once reading the whole project files (LGC_TASK_SCOPE=0) and once reading its own small files, then prints
tokens, cost, turns, files opened and any ruled-out look words in each prompt. THIS MAKES PAID CLAUDE CALLS.

    python3 tools/usage_trial.py --dry                    sizes only, no calls, free
    python3 tools/usage_trial.py --run                    11 calls, about $6
    python3 tools/usage_trial.py --run --groups G04 G08   your own list (before and after for each)
"""
import argparse, glob, json, os, shutil, subprocess, sys, tempfile

PIPE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PIPE, "bin"))
PROJECT, MODEL = "project", "seedance25"
BOTH = ["G04", "G08", "G12"]          # before and after
AFTER_ONLY = ["G05", "G07", "G09", "G10", "G13"]   # G05, G08, G10 are the low bun / high bun continuity case


def build_scratch():
    root = tempfile.mkdtemp(prefix="usage-trial-")
    pipe = os.path.join(root, "pipeline")
    for d in ("bin", "rules", "team", "universes"):
        if os.path.isdir(os.path.join(PIPE, d)):
            shutil.copytree(os.path.join(PIPE, d), os.path.join(pipe, d), ignore=shutil.ignore_patterns("__pycache__", "usage.jsonl", "setup.json", "*.bak*"))
    for f in glob.glob(os.path.join(pipe, "team", "usage*.jsonl")):
        os.remove(f)
    src = os.path.join(PIPE, "projects", PROJECT)
    dst = os.path.join(pipe, "projects", PROJECT)
    os.makedirs(dst)
    for name in os.listdir(src):
        if name in ("media", "tasks", "stills", "masters"):
            continue
        a, b = os.path.join(src, name), os.path.join(dst, name)
        shutil.copytree(a, b) if os.path.isdir(a) else shutil.copy2(a, b)
    for sub in ("masters", "stills"):
        if os.path.isdir(os.path.join(src, sub)):
            shutil.copytree(os.path.join(src, sub), os.path.join(dst, sub), ignore=shutil.ignore_patterns("*.mp4", "*.mov"))
    clips = os.path.join(src, "media", "clips")
    os.makedirs(os.path.join(dst, "media", "clips"))
    for c in os.listdir(clips) if os.path.isdir(clips) else []:
        open(os.path.join(dst, "media", "clips", c), "w").close()
    # only the knowledge files the packs list, copied (a link out of the folder would be unreadable to the seat)
    import capability_tasks as C
    for pack in ("group_prompt", "group_prompt_fight"):
        for row in C.resolve_pack(pack, os.path.join(PIPE, "projects", PROJECT), pipe=PIPE)["sources"]:
            if row["path"].startswith("kb" + os.sep):
                t = os.path.join(root, row["path"])
                os.makedirs(os.path.dirname(t), exist_ok=True)
                shutil.copy2(os.path.join(os.path.dirname(PIPE), row["path"]), t)
    return root, pipe


def sizes(pipe, group, scope):
    env = dict(os.environ, LGC_TASK_SCOPE="1" if scope else "0")
    code = ("import sys,json;sys.path.insert(0,'bin');import capability_tasks as C,task_pack as T;"
            f"t=C.prepare({PROJECT!r},'write_group_prompt',scope={{'group':{group!r}}},inputs={{}},model={MODEL!r},pipe={pipe!r});"
            "print(json.dumps(T.sizes(__import__('os').path.dirname("+repr(pipe)+"),t['knowledge_pack'])))")
    r = json.loads(subprocess.run([sys.executable, "-c", code], cwd=pipe, env=env, capture_output=True, text=True).stdout.strip().splitlines()[-1])
    return {"bytes": r["after"] if scope else r["before"]}


def usage_rows(pipe):
    f = os.path.join(pipe, "team", "usage.jsonl")
    return [json.loads(l) for l in open(f, encoding="utf-8")] if os.path.exists(f) else []


def run_one(pipe, group, scope):
    env = dict(os.environ, LGC_TASK_SCOPE="1" if scope else "0")
    n = len(usage_rows(pipe))
    r = subprocess.run([sys.executable, "bin/capability_runner.py", "group-prompt", PROJECT, group, "--model", MODEL], cwd=pipe, env=env, capture_output=True, text=True)
    new = usage_rows(pipe)[n:]
    u = new[-1] if new else {}
    use = u.get("usage") or {}
    prompt = ""
    try:
        out = json.loads(r.stdout)
        prompt = json.dumps(out, ensure_ascii=False)
    except ValueError:
        pass
    import images
    d = os.path.join(pipe, "projects", PROJECT)
    shots = []
    try:
        import yaml
        gs = yaml.safe_load(open(os.path.join(d, "groups.yaml"), encoding="utf-8"))["groups"]
        ids = next(g["shots"] for g in gs if g["id"] == group)
        ss = {s["id"]: s for s in yaml.safe_load(open(os.path.join(d, "shots.yaml"), encoding="utf-8"))["shots"]}
        shots = [(w, ss[i].get("scene")) for i in ids for w in images.frame_people(d, ss[i])]
    except Exception:
        pass
    hits = images.look_violations(d, shots, prompt) if prompt and shots else []
    return {"group": group, "scope": scope, "exit": r.returncode, "status": u.get("status"), "turns": u.get("turns"),
            "files_opened": u.get("files_opened"), "cost": u.get("total_cost_usd"),
            "tokens": {k: use.get(k) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")},
            "ruled_out_words_in_prompt": hits, "error": (r.stderr or "")[-200:] if r.returncode else None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true"); ap.add_argument("--run", action="store_true")
    ap.add_argument("--groups", nargs="*")
    a = ap.parse_args()
    if not (a.dry or a.run):
        ap.error("say --dry or --run")
    root, pipe = build_scratch()
    print("scratch copy:", root, "(safe to delete afterwards)")
    both = a.groups or BOTH
    after = [] if a.groups else AFTER_ONLY
    for g in both + after:
        print(g, "bytes to read: before", sizes(pipe, g, False)["bytes"], "after", sizes(pipe, g, True)["bytes"])
    if a.dry:
        return 0
    rows = [run_one(pipe, g, s) for g in both for s in (False, True)] + [run_one(pipe, g, True) for g in after]
    for r in rows:
        print(json.dumps(r, ensure_ascii=False))
    print("total cost: $%.2f" % sum(float(r["cost"] or 0) for r in rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
