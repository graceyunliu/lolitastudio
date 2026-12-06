"""Advisory-board experiments: submit exact prompts to Eigen (no Studio additions), poll, download into a Studio project.
Usage: python3 eigenlab_run.py submit <project> <spec.json>   |   python3 eigenlab_run.py collect <project>"""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import videogen as V, lgc
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "projects")


def cred(pe):
    c = V.keys(lgc.env())["eigen"]
    return (c[0], c[1], c[2], c[3], bool(pe))


def submit(pid, spec):
    d = os.path.join(ROOT, pid)
    jf = os.path.join(d, "lab_jobs.json")
    jobs = json.load(open(jf)) if os.path.exists(jf) else []
    for it in json.load(open(spec)):
        if any(j["shot"] == it["shot"] for j in jobs):
            continue
        gid, body = V.eigen_submit(cred(it.get("use_pe", False)), it.get("model", "eigen_h3"), it["prompt"], None, None,
                                   it.get("duration", 15), it.get("res", "768p"), it["seed"], aspect=it.get("aspect", "9:16"))
        jobs.append({"shot": it["shot"], "id": gid, "body": body, "state": "submitted"})
        json.dump(jobs, open(jf, "w"), ensure_ascii=False, indent=1)
        print("submitted", it["shot"], gid, flush=True)


def collect(pid):
    d = os.path.join(ROOT, pid)
    jf = os.path.join(d, "lab_jobs.json")
    jobs = json.load(open(jf))
    c = V.keys(lgc.env())["eigen"]
    for j in jobs:
        if j["state"] in ("downloaded", "failed"):
            continue
        st, url, info = V.eigen_poll(c, j["id"])
        if st == "done":
            out = os.path.join(d, "media", "clips", f"{j['shot']}_v1_{j['body']['model']}.mp4")
            os.makedirs(os.path.dirname(out), exist_ok=True)
            tok = V.eigen_token(c)
            subprocess.run(["curl", "-s", "-L", "-H", f"Authorization: Bearer {tok}", "-o", out, url], check=True)
            js = info if isinstance(info, dict) else {}
            meta = {"seed": j["body"]["seed"], "model": j["body"]["model"], "expand": j["body"]["use_pe"], "prompt": j["body"]["prompt"],
                    "response_keys": sorted(js.keys())}
            for k in js:
                if "prompt" in k.lower() and k != "prompt":
                    meta[k] = js[k]
            json.dump(meta, open(out.replace(".mp4", ".json"), "w"), ensure_ascii=False, indent=1)
            j["state"] = "downloaded"
            print("downloaded", j["shot"], flush=True)
        elif st == "failed":
            j["state"] = "failed"
            j["error"] = str(info)
            print("failed", j["shot"], info, flush=True)
    json.dump(jobs, open(jf, "w"), ensure_ascii=False, indent=1)
    print({s: sum(1 for j in jobs if j["state"] == s) for s in ("submitted", "downloaded", "failed")})


if __name__ == "__main__":
    {"submit": lambda: submit(sys.argv[2], sys.argv[3]), "collect": lambda: collect(sys.argv[2])}[sys.argv[1]]()
