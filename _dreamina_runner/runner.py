#!/usr/bin/env python3
"""Dreamina-only runner (Grace approved, Dec 11 2026). Reads queue/job-*.json files, each {"args": [...], "kind": "video"|"image"|"other"},
and runs ONLY `dreamina-canvas --format json --non-interactive <args>` (no shell). Anything outside the allowlist is refused.
Paid generations (node create ... --run) must carry --credit-ceiling=N; video ceilings are added to ledger.json and refused once
the video cap would be passed. Files may only be read or written inside the lolitagc folder. Output: done/<job>.json. Log: runner.log."""
import json, os, subprocess, sys, time, glob, shutil
R = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(R)
ALLOW = {("auth", "status"), ("model", "find"), ("model", "list"), ("schema",), ("canvas", "create"), ("canvas", "list"),
         ("resource", "upload"), ("resource", "download"), ("resource", "get"), ("node", "create"), ("node", "get"), ("node", "edit"),
         ("operation", "wait"), ("operation", "get"), ("credit",), ("credits",), ("balance",)}
VIDEO_CAP = 10000
BIN = next((c for c in (os.path.expanduser("~/.local/bin/dreamina-canvas"), shutil.which("dreamina-canvas"),
                        "/opt/homebrew/bin/dreamina-canvas", "/usr/local/bin/dreamina-canvas") if c and os.path.exists(c)), None)
def log(m):
    line = time.strftime("%H:%M:%S ") + m; print(line, flush=True)
    open(os.path.join(R, "runner.log"), "a").write(line + "\n")
def inside(p): return os.path.realpath(p).startswith(os.path.realpath(ROOT) + os.sep)
def check(job):
    a = job.get("args")
    if not isinstance(a, list) or not a or not all(isinstance(x, str) for x in a): return "args must be a list of strings"
    if not (tuple(a[:2]) in ALLOW or tuple(a[:1]) in ALLOW): return "command not allowed: " + " ".join(a[:2])
    for flag in ("--file", "-o", "--output"):
        if flag in a:
            i = a.index(flag)
            if i + 1 >= len(a) or not inside(a[i + 1]): return f"{flag} must be inside the lolitagc folder"
    for x in a:
        if x.startswith(("--file=", "--output=")) and not inside(x.split("=", 1)[1]): return "path must be inside lolitagc"
    # Grace, Dec 22 2026: node edit is allowed for moving, titling and linking nodes only. Never runs, spends or clears.
    if a[:2] == ["node", "edit"]:
        bad = [x for x in a if x.split("=", 1)[0] in ("--run", "--submit-id", "--credit-token", "--credit-ceiling", "--yes") or x.startswith("--clear")]
        if bad: return "node edit may not run, spend or clear: " + " ".join(bad)
    if a[:2] == ["node", "create"] and "--run" in a:
        c = [x for x in a if x.startswith("--credit-ceiling=")]
        if not c: return "a paid run needs --credit-ceiling=N"
        n = int(c[0].split("=", 1)[1])
        if job.get("kind") == "video":
            led = json.load(open(os.path.join(R, "ledger.json"))) if os.path.exists(os.path.join(R, "ledger.json")) else {"video_committed": 0}
            cf = os.path.join(R, "cap.json"); cap = json.load(open(cf)).get("video_cap", VIDEO_CAP) if os.path.exists(cf) else VIDEO_CAP
            if led["video_committed"] + n > cap: return f"video cap: {led['video_committed']} committed + {n} > {cap}"
        elif job.get("kind") != "image": return "paid run needs kind video or image"
    return None
def main():
    os.chdir(ROOT)
    log(f"Dreamina-only runner started. Binary: {BIN}. Leave this window open; close it to stop.")
    if not BIN: log("dreamina-canvas not found; run 'Set up Dreamina.command' first"); return
    while True:
        for jf in sorted(glob.glob(os.path.join(R, "queue", "job-*.json"))):
            name = os.path.basename(jf)[:-5]; out = os.path.join(R, "done", name + ".json")
            try: job = json.load(open(jf))
            except Exception as e: job = {"args": None}
            os.replace(jf, os.path.join(R, "done", name + ".job.json"))
            err = check(job)
            if err:
                log(f"REFUSED {name}: {err}"); json.dump({"refused": err}, open(out, "w")); continue
            log(f"run {name}: {' '.join(job['args'][:3])}")
            try:
                r = subprocess.run([BIN, "--format", "json", "--non-interactive"] + job["args"], capture_output=True, text=True, timeout=job.get("timeout", 600))
                res = {"code": r.returncode, "stdout": r.stdout[-200000:], "stderr": r.stderr[-20000:]}
            except subprocess.TimeoutExpired:
                res = {"code": -1, "stderr": "timeout"}
            if job["args"][:2] == ["node", "create"] and "--run" in job["args"] and job.get("kind") == "video" and res["code"] in (0, 20):
                p = os.path.join(R, "ledger.json"); led = json.load(open(p)) if os.path.exists(p) else {"video_committed": 0, "runs": []}
                n = int([x for x in job["args"] if x.startswith("--credit-ceiling=")][0].split("=", 1)[1])
                led["video_committed"] += n; led["runs"].append({"job": name, "ceiling": n}); json.dump(led, open(p, "w"), indent=1)
            json.dump(res, open(out, "w")); log(f"done {name}: code {res['code']}")
        open(os.path.join(R, "heartbeat"), "w").write(str(int(time.time())))
        time.sleep(3)
main()
