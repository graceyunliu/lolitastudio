#!/usr/bin/env python3
"""OpenAI stills tests (2026-11-27, production chat): GPT Image 2.5 Flare (and Sunburst) on the OpenAI Images API with
Grace's own key, for every project.

    python3 tests/test_openai.py            (from the pipeline folder)

Runs on a throwaway copy under the system temp folder (bin, rules, templates and a small made-up project). OpenAI is a
stand-in HTTP server on 127.0.0.1 that records every request and answers like the Images API (base64 PNG and usage);
the copy's .env points OPENAI_BASE_URL at it and holds a made-up key. No real OpenAI call, no network, nothing in
pipeline/projects or pipeline/.env is read for its key or changed.
"""
import base64, email.parser, email.policy, glob, http.server, json, os, re, shutil, struct, subprocess, sys, tempfile, threading, time, zlib

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix="openaitest-")
LGC = os.path.join(TMP, "lolitagc")
PIPE = os.path.join(LGC, "pipeline")
P = os.path.join(PIPE, "projects")
PID = "oaitest"
D = os.path.join(P, PID)
KEY = "sk-test-" + os.urandom(12).hex()          # made up; the real key is never read
RESULTS, OUTPUTS, REQS = [], [], []
MODE = {"m": "ok"}


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{str(detail)[:600]}]"))


def png(w=8, h=8, rgb=(200, 40, 40)):
    raw = b"".join(b"\x00" + bytes(rgb) * w for _ in range(h))
    ch = lambda t, b: struct.pack(">I", len(b)) + t + b + struct.pack(">I", zlib.crc32(t + b) & 0xffffffff)
    return b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw)) + ch(b"IEND", b"")


OUT_PNG = png(4, 4, (10, 200, 10))
USAGE = {"input_tokens": 5000, "input_tokens_details": {"text_tokens": 400, "image_tokens": 4600}, "output_tokens": 3900, "total_tokens": 8900}


class Fake(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n)
        ct = self.headers.get("Content-Type") or ""
        rec = {"path": self.path, "auth": self.headers.get("Authorization"), "ctype": ct, "fields": {}, "files": []}
        if ct.startswith("multipart/form-data"):
            msg = email.parser.BytesParser(policy=email.policy.HTTP).parsebytes(b"Content-Type: " + ct.encode() + b"\r\n\r\n" + body)
            for part in msg.iter_parts():
                name = part.get_param("name", header="content-disposition")
                fn = part.get_filename()
                data = part.get_payload(decode=True)
                if fn is not None:
                    rec["files"].append({"name": name, "filename": fn, "type": part.get_content_type(), "size": len(data or b"")})
                else:
                    rec["fields"][name] = (data or b"").decode("utf-8")
        elif "json" in ct:
            rec["json"] = json.loads(body.decode("utf-8"))
        REQS.append(rec)
        m = MODE["m"]
        if m == "401":
            self._send(401, {"error": {"message": f"Incorrect API key provided: {KEY}. Check it.", "type": "invalid_request_error"}})
            return
        nimg = int((rec.get("json") or {}).get("n") or rec["fields"].get("n") or 1)
        out = {"created": 1764200000 + len(REQS), "data": [{"b64_json": base64.b64encode(OUT_PNG).decode()} for _ in range(nimg)],
               "output_format": "png", "quality": "high", "size": "1152x2048"}
        if m != "nousage":
            out["usage"] = USAGE
        self._send(200, out)

    def _send(self, code, js):
        b = json.dumps(js).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)


def write_env(key=True, base=None):
    lines = ["ATLASCLOUD_API_KEY=", "OPENAI_API_KEY=" + (KEY if key else "")]
    if base:
        lines.append("OPENAI_BASE_URL=" + base)
    open(os.path.join(PIPE, ".env"), "w").write("\n".join(lines) + "\n")


def cli(*args):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", NO_PROXY="127.0.0.1,localhost", no_proxy="127.0.0.1,localhost")
    for k in ("OPENAI_API_KEY", "OPENAI_BASE_URL"):
        env.pop(k, None)
    r = subprocess.run([sys.executable, "bin/lgc.py"] + list(args), cwd=PIPE, capture_output=True, text=True, timeout=180, env=env)
    OUTPUTS.append(r.stdout + r.stderr)
    return r.returncode, r.stdout + r.stderr


def yedit(fn, f="project.yaml"):
    import yaml
    path = os.path.join(D, f)
    y = yaml.safe_load(open(path, encoding="utf-8")) or {}
    fn(y)
    open(path, "w", encoding="utf-8").write(yaml.safe_dump(y, allow_unicode=True, sort_keys=False))


def takes():
    import csv
    return list(csv.DictReader(open(os.path.join(D, "takes.csv"), encoding="utf-8")))


def jobs():
    f = os.path.join(D, "jobs.jsonl")
    return [json.loads(l) for l in open(f)] if os.path.exists(f) else []


def skips():
    f = os.path.join(D, "skips.jsonl")
    return [json.loads(l) for l in open(f)] if os.path.exists(f) else []


def src_snapshot():
    return {f: os.path.getmtime(f) for f in glob.glob(os.path.join(SRC, "projects", "*", "project.yaml")) + [os.path.join(SRC, ".env")] if os.path.exists(f)}


def main():
    before = src_snapshot()
    os.makedirs(P)
    for d_ in ("bin", "rules", "templates"):
        shutil.copytree(os.path.join(SRC, d_), os.path.join(PIPE, d_), ignore=shutil.ignore_patterns("__pycache__", "*.bak*"))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Fake)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    BASE = f"http://127.0.0.1:{srv.server_address[1]}/v1"

    # ---- 0. new projects: still_model: openai_flare only when the key is set at creation
    write_env(key=False)
    code, out = cli("init", "nokey", "--title", "No key")
    t = open(os.path.join(P, "nokey", "project.yaml"), encoding="utf-8").read()
    check("init without a key: no still_model line, no placeholder left", code == 0 and "still_model" not in t and "__STILL_MODEL__" not in t, (code, out))
    write_env(key=True, base=BASE)
    code, out = cli("init", PID, "--title", "OpenAI test", "--budget", "5")
    t = open(os.path.join(D, "project.yaml"), encoding="utf-8").read()
    check("init with a key: project.yaml gets still_model: openai_flare", code == 0 and re.search(r"(?m)^  still_model: openai_flare\b", t), (code, out))
    check("the template itself keeps only the placeholder", "__STILL_MODEL__" in open(os.path.join(PIPE, "templates", "project.yaml")).read())

    # ---- the test project: two masters (girl approved, fox not), shots for each case
    os.makedirs(os.path.join(D, "masters"), exist_ok=True)
    open(os.path.join(D, "masters", "girl.png"), "wb").write(png())
    open(os.path.join(D, "masters", "fox.png"), "wb").write(png(rgb=(250, 120, 0)))
    open(os.path.join(D, "masters", "river bank.png"), "wb").write(png(rgb=(0, 80, 200)))
    yedit(lambda y: (y["project"].pop("still_model", None), y.update(masters=[
        {"id": "girl", "kind": "character", "file": "masters/girl.png", "approved": True},
        {"id": "fox", "kind": "character", "file": "masters/fox.png", "approved": False},
        {"id": "riverbank", "kind": "set", "file": "masters/river bank.png", "approved": True}])))
    open(os.path.join(D, "shots.yaml"), "w", encoding="utf-8").write(json.dumps({"shots": [
        {"id": "S01", "framing": "medium shot", "subject_action": "she looks up", "refs": ["girl", "riverbank"], "status": "planned"},
        {"id": "S02", "framing": "close-up", "subject_action": "the fox turns", "refs": ["fox"], "status": "planned"},
        {"id": "S03", "framing": "wide shot", "set": "an empty field at dawn", "status": "planned"},
        {"id": "S04", "framing": "medium shot", "subject_action": "she walks", "blocking": {"girl": {"mark": "A"}}, "status": "planned"},
    ]}, ensure_ascii=False))
    sd = os.path.join(D, "media", "stills")

    # ---- 1. key missing
    write_env(key=False, base=BASE)
    yedit(lambda y: y["project"].update(still_model="openai_flare"))
    n0 = len(REQS)
    code, out = cli("frames", PID, "S01")
    check("key missing: clear message", code != 0 and "Add your OpenAI key to pipeline/.env (OPENAI_API_KEY=...)" in out, out)
    code, out = cli("frames", PID, "S01", "--dry-run")
    check("key missing: the dry run (Studio's estimate) says it too", code != 0 and "Add your OpenAI key to pipeline/.env" in out, out)
    check("key missing: no request sent", len(REQS) == n0)
    yedit(lambda y: y["project"].pop("still_model", None))
    code, out = cli("frames", PID, "S01", "--dry-run")
    check("no key and no still_model: Studio falls back to Atlas", code == 0 and "model atlas_flare" in out, out)

    # ---- 2. key set: openai_flare is the default
    write_env(key=True, base=BASE)
    code, out = cli("frames", PID, "S01", "--dry-run")
    m = re.search(r"\[dry run\] S01_start at (\S+): 1 image\(s\), est \$([\d.]+) · model (\S+)", out)
    check("key set, no still_model: dry run picks openai_flare at 1152x2048", m and m.group(3) == "openai_flare" and m.group(1) == "1152x2048", out)
    check("dry run: estimate is per token and above zero", m and 0.05 < float(m.group(2)) < 1.0 and "verify on the OpenAI pricing page" in out, out)
    check("dry run: sends nothing and writes no skip", len(REQS) == n0 and not skips())

    # ---- 3. start frame with masters from project.yaml
    code, out = cli("frames", PID, "S01")
    r = REQS[-1] if len(REQS) > n0 else {}
    check("S01: one request to /v1/images/edits", len(REQS) == n0 + 1 and r.get("path") == "/v1/images/edits", [x.get("path") for x in REQS[n0:]])
    check("S01: key sent as Bearer auth", r.get("auth") == "Bearer " + KEY)
    check("S01: approved masters attached as image[] in order (girl, riverbank; file with a space)",
          [f["filename"] for f in r.get("files", [])] == ["girl.png", "river bank.png"] and all(f["name"] == "image[]" and f["type"] == "image/png" for f in r.get("files", [])), r.get("files"))
    f_ = r.get("fields", {})
    check("S01: model gpt-image-2.5-flare, size 1152x2048, quality high, n 1, png",
          (f_.get("model"), f_.get("size"), f_.get("quality"), f_.get("n"), f_.get("output_format")) == ("gpt-image-2.5-flare", "1152x2048", "high", "1", "png"), f_)
    check("S01: prompt names each attached image", "image 1: girl" in f_.get("prompt", "") and "image 2: riverbank" in f_.get("prompt", ""), f_.get("prompt", "")[-300:])
    outp = os.path.join(sd, "S01_start_c1.png")
    check("S01: the PNG from the answer is saved as S01_start_c1.png", os.path.exists(outp) and open(outp, "rb").read() == OUT_PNG and outp in out, out)

    # ---- 4. cost logged from usage, in takes.csv, the sidecar and jobs.jsonl
    sys.path.insert(0, os.path.join(PIPE, "bin"))
    import images as I
    spec = I.still_models()["openai_flare"]
    want = I.usage_cost(spec, USAGE)
    check("usage cost: 400 text x $5 + 4600 image x $8 + 3900 out x $30 per 1M", abs(want - (400 * 5 + 4600 * 8 + 3900 * 30) / 1e6) < 1e-9, want)
    tk = [t_ for t_ in takes() if t_["file"] == "S01_start_c1.png"]
    check("takes.csv: one row, tool openai, model and size, cost from usage",
          len(tk) == 1 and tk[0]["tool"] == "openai" and tk[0]["model"] == "gpt-image-2.5-flare high 1152x2048" and abs(float(tk[0]["cost_usd"]) - want) < 1e-9
          and "out 3900" in tk[0]["prompt_ref"] and "4600 image" in tk[0]["prompt_ref"], tk)
    side = json.load(open(outp.replace(".png", ".json")))
    check("sidecar: usage, est_cost and cost_usd", side.get("usage") == USAGE and side.get("cost_usd") == want and side.get("est_cost") > 0 and side.get("cost_src") == "usage", side)
    jb = [j for j in jobs() if j.get("file") == "S01_start_c1.png"]
    check("jobs.jsonl: a done still job with usage tokens, estimate and cost", len(jb) == 1 and jb[0]["type"] == "still" and jb[0]["state"] == "done"
          and jb[0]["usage"]["output_tokens"] == 3900 and jb[0]["cost_usd"] == want and jb[0]["est_cost"] > 0 and jb[0]["provider"] == "openai", jb)
    check("cost line printed", "from OpenAI usage" in out, out)

    import lgc as L
    spent = L.spend(L.load(PID)[4])
    check("the still counts against the project budget (lgc.spend)", abs(spent - want) < 1e-9, spent)

    # ---- 5. masters by the Dreamina rule: missing / not approved skips the shot
    n1 = len(REQS)
    code, out = cli("frames", PID, "S02", "--dry-run")
    check("S02 (fox not approved) dry run: warning, nothing written", code != 0 and "WARNING SKIPPED S02: master fox is not approved in project.yaml" in out and not skips(), out)
    code, out = cli("frames", PID, "S02")
    sk = skips()
    check("S02 run: skipped with a warning, no request, skips.jsonl names the master",
          code != 0 and "SKIPPED S02" in out and len(REQS) == n1 and len(sk) == 1 and sk[0]["missing"][0]["master"] == "fox" and sk[0]["provider"] == "openai", (out, sk))
    yedit(lambda y: y["masters"].__setitem__(2, dict(y["masters"][2], file="masters/gone.png")))
    code, out = cli("frames", PID, "S01")
    check("a master whose file is missing skips the shot too", code != 0 and "master riverbank file masters/gone.png not found" in out and len(REQS) == n1, out)
    yedit(lambda y: y["masters"].__setitem__(2, dict(y["masters"][2], file="masters/river bank.png")))
    code, out = cli("frames", PID, "S04")
    r = REQS[-1]
    check("S04: a blocking name that is a master id attaches that master", code == 0 and [f["filename"] for f in r["files"]] == ["girl.png"], (out, r.get("files")))

    # ---- 6. text only: generations
    code, out = cli("frames", PID, "S03", "--n", "2")
    r = REQS[-1]
    check("S03 (no references): /v1/images/generations with JSON", code == 0 and r["path"] == "/v1/images/generations" and r["json"]["model"] == "gpt-image-2.5-flare"
          and r["json"]["n"] == 2 and r["json"]["size"] == "1152x2048", (out, r.get("path"), r.get("json", {}).get("n")))
    tk = [t_ for t_ in takes() if t_["file"].startswith("S03_start_c")]
    check("--n 2: one call, two files, the usage cost split between them", len(tk) == 2 and all(abs(float(t_["cost_usd"]) - want / 2) < 1e-9 for t_ in tk), tk)

    # ---- 7. end frame from the approved start
    open(os.path.join(D, "review.yaml"), "w").write(json.dumps({"_": {"S01": {"keeper_still": "S01_start_c1.png", "status": "stills_approved"}}}))
    code, out = cli("frames", PID, "S01", "--end")
    r = REQS[-1]
    check("S01 end: the approved start frame is image 1, then the masters",
          code == 0 and [f["filename"] for f in r["files"]] == ["S01_start_c1.png", "girl.png", "river bank.png"] and "image 1: the approved start frame" in r["fields"]["prompt"], (out, r.get("files")))
    check("S01 end: saved as S01_end_c1.png", os.path.exists(os.path.join(sd, "S01_end_c1.png")))
    code, out = cli("frames", PID, "S04", "--end")
    check("S04 end without an approved start: refused", code != 0 and "approve a start frame first" in out, out)

    # ---- 8. --fix edits only the named image
    n2 = len(REQS)
    code, out = cli("frames", PID, "S01", "--fix", "S01_start_c1.png", "make the sky warmer")
    r = REQS[-1]
    check("--fix: edits with only the source image and the instruction", code == 0 and len(REQS) == n2 + 1 and [f["filename"] for f in r["files"]] == ["S01_start_c1.png"]
          and r["fields"]["prompt"].startswith("make the sky warmer. Change nothing else"), (out, r.get("files")))
    check("--fix: saved as S01_start_c1_fix_c1.png", os.path.exists(os.path.join(sd, "S01_start_c1_fix_c1.png")), os.listdir(sd))

    # ---- 9. no usage in the answer: the estimate is logged and marked
    MODE["m"] = "nousage"
    code, out = cli("frames", PID, "S04")
    MODE["m"] = "ok"
    tk = takes()[-1]
    check("no usage: cost is the estimate, marked (cost estimated)", code == 0 and float(tk["cost_usd"]) > 0 and "(cost estimated)" in tk["prompt_ref"], tk)

    # ---- 10. Sunburst: same code, other model id
    code, out = cli("frames", PID, "S04", "--model", "openai_sunburst")
    check("--model openai_sunburst sends gpt-image-2.5-sunburst", code == 0 and REQS[-1]["fields"]["model"] == "gpt-image-2.5-sunburst", out)
    code, out = cli("frames", PID, "S04", "--model", "nope", "--dry-run")
    check("an unknown still model is refused with the known ones", code != 0 and "unknown still model nope" in out and "openai_flare" in out, out)

    # ---- 11. budget refusal
    n3 = len(REQS)
    yedit(lambda y: y["project"].update(budget_cap_usd=round(L.spend(L.load(PID)[4]) + 0.05, 4)))
    code, out = cli("frames", PID, "S01", "--n", "2")
    check("budget: refused before any request when the estimate is over what is left", code != 0 and "REFUSED" in out and len(REQS) == n3, out)
    yedit(lambda y: y["project"].update(budget_cap_usd=5))

    # ---- 12. errors never show the key
    MODE["m"] = "401"
    code, out = cli("frames", PID, "S04")
    MODE["m"] = "ok"
    check("OpenAI error: shown, with the key masked", "OpenAI answered 401" in out and KEY not in out and "***" in out, out)

    # ---- 13. the key reaches curl on stdin, never in its arguments; curl follows the proxy settings in the environment
    real = subprocess.run
    seen = []

    def spy(args, **kw):
        seen.append((list(args), kw.get("input")))
        return real(args, **kw)
    keep = dict(os.environ)
    os.environ.update(http_proxy=BASE.rsplit("/v1", 1)[0], NO_PROXY="", no_proxy="")
    I.subprocess.run = spy
    try:
        code_, js_ = I._openai_http(KEY, "http://example.invalid/v1/images/generations", json_body={"model": "gpt-image-2.5-flare", "prompt": "x", "n": 1})
    finally:
        I.subprocess.run = real
        os.environ.clear()
        os.environ.update(keep)
    check("curl argv never holds the key; stdin config does", seen and all(KEY not in a for a in seen[0][0]) and KEY in (seen[0][1] or ""), seen[:1] and seen[0][0])
    check("curl uses the proxy from the environment (request reached the stand-in proxy with the full URL)",
          code_ == 200 and REQS[-1]["path"] == "http://example.invalid/v1/images/generations", (code_, REQS[-1].get("path")))
    check("no --noproxy or --proxy flag that would override the environment", not any(a in ("--noproxy", "--proxy", "-x") for a in seen[0][0]))

    # ---- 14. Studio: frames window default, estimate, the different-model tick
    import ui
    write_env(key=True, base=BASE)
    S = ui.state(PID)
    check("state: still_model openai_flare (Studio default, key set)", S.get("still_model") == "openai_flare" and S.get("still_model_src") == "studio" and S.get("openai_key_set") is True, (S.get("still_model"), S.get("still_model_src")))
    ids = [m["id"] for m in S.get("still_models") or []]
    check("state: lists flare, sunburst and Atlas with an estimate each", set(ids) == {"openai_flare", "openai_sunburst", "atlas_flare"}
          and all(m["each"] > 0 for m in S["still_models"]) and "estimate" in next(m for m in S["still_models"] if m["id"] == "openai_flare")["each_text"], S.get("still_models"))
    html = open(os.path.join(PIPE, "bin", "ui.html"), encoding="utf-8").read()
    mm = re.search(r"// <clipModelPlan>.*?// </clipModelPlan>", html, re.S)
    mlbl = re.search(r"const MLBL=\{[^\n]*?\};", html)
    sl = re.search(r"const stillOf=.*?\nconst stillEach=.*?\nconst stillLabel=.*?\n", html, re.S)
    lib = (mlbl.group(0) if mlbl else "") + "\n" + (sl.group(0) if sl else "") + "\n" + (mm.group(0) if mm else "")

    def page(state, body, r):
        src = lib + "\nconst [S,body,r]=JSON.parse(process.argv[1]);const b=clipBodyDefault(S,body);" \
              "console.log(JSON.stringify({body:b,plan:clipModelPlan(S,b,r),each:stillEach(S),label:stillLabel(S)}));"
        o = subprocess.run(["node", "-e", src, json.dumps([state, body, r])], capture_output=True, text=True, timeout=30)
        try:
            return json.loads(o.stdout)
        except ValueError:
            return {"error": o.stderr[-400:]}
    if not shutil.which("node"):
        check("node is installed for the window test", False)
    else:
        pg = page(S, {"kind": "frames", "shot": "S04", "n": 1}, None)
        b0 = pg.get("body") or {}
        check("window: opens on openai_flare", b0.get("model") == "openai_flare", pg)
        check("window: the drawer buttons say the OpenAI estimate", pg.get("label") == "OpenAI GPT Image 2.5 Flare (your credits)" and pg.get("each", "").startswith("about $"), pg)
        ran = []
        real_cli, real_task = ui._cli, ui._task
        ui._cli = lambda args, timeout=600: (ran.append(list(args)) or (0, "")) if "--dry-run" not in args else real_cli(args, timeout)
        ui._task = lambda *a, **k: (ran.append(["task"] + [str(x) for x in a[:5]]) or {"id": 0})
        try:
            r = ui.estimate(PID, b0)
            pl = page(S, b0, r).get("plan") or {}
            check("estimate: OK with a token, the OpenAI label and 'about $ (estimate)'", r.get("ok") and r.get("token") and pl.get("label") == "OpenAI GPT Image 2.5 Flare (your credits)"
                  and "(estimate)" in (r.get("total_text") or "") and not pl.get("need_tick"), (r.get("errors"), r.get("total_text"), pl))
            check("estimate: the item says model, quality and size", "OpenAI GPT Image 2.5 Flare (your credits) · high · 1152x2048" in r["items"][0]["what"], r.get("items"))
            out_ = ui.spend_now(PID, dict(b0, token=r["token"]))
            check("spend: runs frames with --model openai_flare, the task carries the estimate", out_.get("ok") and ran and ran[-1][0] == "task" and abs(float(ran[-1][5]) - r["total"]) < 1e-9, (out_, ran[-1:]))
            b1 = dict(b0, model="atlas_flare")
            r1 = ui.estimate(PID, b1)
            pl1 = page(S, b1, r1).get("plan") or {}
            check("Atlas picked in the window: no token until the tick", not r1.get("ok") and r1.get("needs_model_ok") and pl1.get("need_tick") and pl1.get("differs") == ["S04"]
                  and any("Use a different model for this shot" in e for e in r1.get("errors") or []), (r1.get("errors"), pl1))
            r2 = ui.estimate(PID, dict(b1, model_ok=True))
            check("with the tick: Atlas priced at $0.044", r2.get("ok") and abs(r2["total"] - 0.044) < 1e-9 and r2.get("total_text") == "$0.044" and "Atlas" in r2["items"][0]["what"], (r2.get("errors"), r2.get("items")))
            ui.TOKENS["t-x"] = (time.time() + 300, ui._sig(b1), PID, 0.044)
            n_ran = len(ran)
            out_ = ui.spend_now(PID, dict(b1, token="t-x"))
            check("server: a different still model without the tick is refused, nothing run", not out_.get("ok") and "Nothing was sent" in out_.get("msg", "") and len(ran) == n_ran, out_)
            check("the frame args carry the model", ui._frame_args(PID, b0, True)[-3:] == ["--model", "openai_flare", "--dry-run"], ui._frame_args(PID, b0, True))
        finally:
            ui._cli, ui._task = real_cli, real_task
        yedit(lambda y: y["project"].update(still_model="openai_sunburst"))
        S2 = ui.state(PID)
        check("project.yaml still_model overrides Studio's default", S2.get("still_model") == "openai_sunburst" and S2.get("still_model_src") == "project", S2.get("still_model"))
        yedit(lambda y: y["project"].pop("still_model", None))
        write_env(key=False, base=BASE)
        S3 = ui.state(PID)
        pg3 = page(S3, {"kind": "frames", "shot": "S04", "n": 1}, None)
        check("no key: the window opens on Atlas, $0.044 each", S3.get("still_model") == "atlas_flare" and S3.get("openai_key_set") is False
              and (pg3.get("body") or {}).get("model") == "atlas_flare" and pg3.get("each") == "$0.044 each", (S3.get("still_model"), pg3))
        write_env(key=True, base=BASE)
    check("page: the drawer buttons use the still model's estimate (no fixed $0.044)", "Start frames via API · ${esc(stillEach(S))}" in html and "Start frames via API · $0.044 each" not in html)
    check("page: the frames window has the still model menu and the tick", 'id="mm"' in html and "Still model <select" in html and "MSRC3" in html)
    js = max(re.findall(r"<script>(.*?)</script>", html, re.S), key=len)
    jf = os.path.join(TMP, "page.js")
    open(jf, "w").write(js)
    if shutil.which("node"):
        r_ = subprocess.run(["node", "--check", jf], capture_output=True, text=True)
        check("ui.html script parses (node --check)", r_.returncode == 0, r_.stderr[:300])

    # ---- 15. the key is nowhere: outputs, state, files
    blob = "\n".join(OUTPUTS) + json.dumps(ui.state(PID), default=str)
    check("key never appears in any command output or Studio state", KEY not in blob)
    leaks = []
    for root, _, files in os.walk(LGC):
        for f in files:
            pth = os.path.join(root, f)
            if pth == os.path.join(PIPE, ".env"):
                continue
            try:
                if KEY.encode() in open(pth, "rb").read():
                    leaks.append(pth)
            except OSError:
                pass
    check("key never written to any file but .env (takes, jobs, sidecars, skips)", not leaks, leaks)
    check("real projects and the real .env untouched", src_snapshot() == before)

    srv.shutdown()
    shutil.rmtree(TMP, ignore_errors=True)
    print(f"\n{sum(RESULTS)} passed, {len(RESULTS) - sum(RESULTS)} failed")
    sys.exit(0 if all(RESULTS) else 1)


if __name__ == "__main__":
    main()
