#!/usr/bin/env python3
"""Video generation gateway for lolitagc (Atlas Cloud default, fal.ai fallback).

Every call: estimates cost first, refuses if it would break the shot's max cost or the project cap,
forces 720p unless told otherwise, keeps generated audio (same price on Wan; render strips it, mute in the edit), uploads the frames, submits asynchronously,
records the job in jobs.jsonl (so nothing is submitted twice), and on completion downloads
the clip to media/clips/<shot>_v<n>.mp4 with a sidecar .json, and logs the take in takes.csv.
Uses only the python standard library + curl.
"""
import base64, contextlib, datetime, fcntl, hashlib, json, math, mimetypes, os, re, subprocess, time
import tempfile
import io
from studio_files import atomic_write, take_lock
import uuid

MODELS = {  # our name -> provider model ids and rates (USD per second at 720p). Atlas wan3 verified from a real bill 2026-11-13 ($0.24 for 3 s 720p; the listed $0.04 is the 480p rate). Atlas kling4 verified 2026-11-13: $0.42861 per 3 s at 720p = $0.14287/s (listed $0.11 was low).
    "wan3":   {"atlas": ("alibaba/wan-3.0/image-to-video", 0.08), "fal": ("alibaba/wan-3.0/image-to-video", 0.10)},
    "kling4": {"atlas": ("kwaivgi/kling-v4.0/image-to-video", 0.14287), "fal": ("kling/v4/image-to-video", 0.157)},
    # Seedance: listed Atlas rates 2026-11-13, not yet verified on a bill. Takes a shot list in the prompt (multi-shot), 4-15 s (2.0) / 4-30 s (2.5).
    "seedance2":  {"atlas": ("bytedance/seedance-2.0/image-to-video", 0.19515)},   # billed 0.975744 per 5 s t2v 2026-11-16
    "seedance25": {"atlas": ("bytedance/seedance-2.5/image-to-video", 0.30296)},   # billed 1.514799 per 5 s t2v 2026-11-16
    # Eigen Studio (ex-Seedance engineers' model, own server, login + Bearer token, doc 2026-11-14). TEXT-TO-VIDEO ONLY: start/end frames are not used.
    # No per-second price known (account from the admin), so the estimate is $0; set the rate here once it is known.
    "eigen_h3":     {"eigen": ("eigen_h3", 0.0)},
    "eigen_h3_pro": {"eigen": ("eigen_h3_pro", 0.0)},
    # Seedance paid from Grace's Dreamina (即梦) account credits through the official Dreamina CLI on her Mac (2026-11-24). No API key:
    # she installs the CLI and runs `dreamina login` herself. The model is the CLI's default unless DREAMINA_MODEL_VERSION is set in .env.
    # Cost is in credits, not dollars: the 0.0 here is unused; submit() estimates credits from rules/models.yaml (dreamina_rate) and the
    # credits actually used are recorded after submit (see dreamina_submit).
    "seedance_dreamina": {"dreamina": ("dreamina-default", 0.0)},
}
TEXT_ONLY = ("eigen_h3", "eigen_h3_pro")   # models that take no start frame
# Text-to-video endpoints of the image-to-video models (Atlas model pages, 2026-11-16). Used ONLY when a project sets
# `allow_text_to_video: true` and the shot has no start frame; otherwise a missing start frame still refuses, as before.
# Rates assumed equal to the image-to-video ones until a bill says otherwise. Seedance's t2v parameter names are unverified.
T2V = {"wan3": {"atlas": "alibaba/wan-3.0/text-to-video"},
       "kling4": {"atlas": "kwaivgi/kling-v4.0/text-to-video"},
       "seedance2": {"atlas": "bytedance/seedance-2.0/text-to-video"},
       "seedance25": {"atlas": "bytedance/seedance-2.5/text-to-video"},
       "seedance_dreamina": {"dreamina": "dreamina-default"}}   # same CLI; dreamina_submit picks text2video when there is no start frame
DURATION = {"wan3": (2, 10), "kling4": (3, 10), "seedance2": (4, 15), "seedance25": (4, 30), "eigen_h3": (5, 15), "eigen_h3_pro": (5, 15), "seedance_dreamina": (4, 15)}   # (min, max) seconds we allow; Eigen rounds up to its tiers 5/7/10/12/15

# Dec 10 (Grace): seedance_dreamina is not one model. The longest take is the Dreamina model actually selected: DREAMINA_MODEL
# in .env, else the CLI's Seedance 2.0 (DREAMINA_PREFER). Seedance 2.5 takes 30 s; Seedance 2.0 (Pro, Fast, Mini) takes 15 s.
DREAMINA_MAX_SECONDS = ((r"seedance[\s_-]*2[.\-_ ]?5", 30), (r"seedance[\s_-]*2[.\-_ ]?0", 15), (r"seedance", 15))


def dreamina_selected(env=None):
    """The Dreamina model Studio will send to: DREAMINA_MODEL in .env, else Seedance 2.0 (what DREAMINA_PREFER picks)."""
    if env is None:
        try:
            import lgc
            env = lgc.env()
        except Exception:
            env = {}
    return (env.get("DREAMINA_MODEL") or "").strip() or "Seedance 2.0"


def duration_range(model, env=None, default=(3, 10)):
    """(min, max) seconds for one take of this Studio model. For seedance_dreamina the max follows the selected Dreamina model."""
    model = str(model or "")
    lo, hi = DURATION.get(model, default)
    if model == "seedance_dreamina":
        name = dreamina_selected(env)
        hi = next((n for pat, n in DREAMINA_MAX_SECONDS if re.search(pat, name, re.I)), hi)
    return lo, hi
RES_MULT = {"480p": 0.5, "720p": 1.0, "1080p": 2.0}  # fal Wan pricing shape; used only as a guard estimate


def tool(name):
    """Finds ffmpeg/ffprobe even when the app was opened from the Dock (minimal PATH, no Homebrew)."""
    import shutil
    import sys
    bundled = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools", name) if sys.platform == "darwin" else None  # Mac binary
    for c in (bundled, shutil.which(name), f"/opt/homebrew/bin/{name}", f"/usr/local/bin/{name}", f"/usr/bin/{name}"):
        if c and os.path.exists(c):
            return c
    return None


def curl_json(args):
    r = subprocess.run(["curl", "-s", "-m", "120"] + args, capture_output=True, text=True)
    try:
        return json.loads(r.stdout)
    except Exception:
        raise RuntimeError(f"bad response: {r.stdout[:300]} {r.stderr[:200]}")


def keys(env):
    eg = None
    if env.get("EIGEN_BASE_URL") and env.get("EIGEN_USERNAME") and env.get("EIGEN_PASSWORD"):
        eg = (env["EIGEN_BASE_URL"].strip().rstrip("/"), env["EIGEN_USERNAME"], env["EIGEN_PASSWORD"],
              (env.get("EIGEN_HARDWARE") or "rtx5090").strip(), str(env.get("EIGEN_USE_PE", "true")).strip().lower() not in ("0", "false", "no", "off"))
    dm = dreamina_bin()
    if dm:
        def _num(k, dflt):
            try:
                return float(env.get(k) or dflt)
            except ValueError:
                return dflt
        dm = (dm, (env.get("DREAMINA_MODEL") or "").strip() or None, dreamina_rate(env)[2],
              _num("DREAMINA_MAX_CREDITS", DREAMINA_MAX_CREDITS))
    return {"atlas": env.get("ATLASCLOUD_API_KEY") or env.get("ATLAS_API_KEY"), "fal": env.get("FAL_KEY"), "eigen": eg, "dreamina": dm}


def estimate(model, provider, duration, res):
    rate = MODELS[model][provider][1]
    mult = RES_MULT.get(res, 1.0) if model == "wan3" else (1.0 if res == "720p" else 1.5)
    return round(rate * duration * mult, 3)


def cheapest(model, have):
    opts = [(v[1], p) for p, v in MODELS[model].items() if have.get(p)]
    return min(opts)[1] if opts else None


# ---------- providers ----------
def atlas_upload(key, path):
    js = curl_json(["-X", "POST", "-H", f"Authorization: Bearer {key}", "https://api.atlascloud.ai/api/v1/model/uploadMedia",
                    "-F", f"file=@{path}"])
    url = js.get("url") or (js.get("data") or {}).get("url") or (js.get("data") or {}).get("download_url")
    if not url:
        raise RuntimeError(f"atlas upload failed: {js}")
    return url


def atlas_submit(key, model_id, prompt, start, end, duration, res, seed, audio=False, aspect="9:16"):
    body = {"model": model_id, "prompt": prompt, "duration": duration, "resolution": res}
    if start:
        body["image"] = atlas_upload(key, start)
    else:                                           # text-to-video: the shape is a parameter (no start frame to carry it); names differ per model
        body["aspect_ratio" if "kling" in model_id else "ratio"] = aspect
    if end:
        body["last_image"] = atlas_upload(key, end)
    if "wan" in model_id:
        body["audio"] = bool(audio)
    if "seedance" in model_id:
        body.update(generate_audio=bool(audio), return_last_frame=True)
        if start:
            body["ratio"] = "adaptive"   # last frame: start of the next take in a chain
    if seed is not None and not (not start and "kling" in model_id):   # Kling text-to-video has no seed parameter
        body["seed"] = seed
    js = curl_json(["-X", "POST", "-H", f"Authorization: Bearer {key}", "-H", "Content-Type: application/json",
                    "https://api.atlascloud.ai/api/v1/model/generateVideo", "-d", json.dumps(body)])
    pid = (js.get("data") or {}).get("id") or js.get("prediction_id")
    if not pid:
        raise RuntimeError(f"atlas submit failed: {js}")
    return pid, body


def atlas_poll(key, pid):
    js = curl_json(["-H", f"Authorization: Bearer {key}", f"https://api.atlascloud.ai/api/v1/model/prediction/{pid}"])
    d = js.get("data") or {}
    st = d.get("status")
    if st == "completed":
        outs = d.get("outputs") or [None]
        vid = next((o for o in outs if o and str(o).split("?")[0].lower().endswith((".mp4", ".mov", ".webm"))), outs[0])
        return "done", vid, d
    if st == "failed":
        return "failed", None, d.get("error")
    if str(st or "").lower() in RUN_STATES:
        return "running", None, {"raw": json.dumps(js)[-600:]}
    return "error", None, {"msg": f"Atlas gave no state Studio knows ({st or 'no reply'})", "raw": json.dumps(js)[-1500:]}


def data_uri(path):
    mt = mimetypes.guess_type(path)[0] or "image/png"
    return f"data:{mt};base64," + base64.b64encode(open(path, "rb").read()).decode()


def fal_submit(key, model_id, prompt, start, end, duration, res, seed, audio=False, aspect="9:16"):
    body = {"prompt": prompt, "start_image_url": data_uri(start), "duration": duration, "resolution": res}
    if end:
        body["end_image_url"] = data_uri(end)
    if "wan" in model_id:
        body.update({"audio": bool(audio), "aspect_ratio": aspect})
    if seed is not None:
        body["seed"] = seed
    js = curl_json(["-X", "POST", "-H", f"Authorization: Key {key}", "-H", "Content-Type: application/json",
                    f"https://queue.fal.run/{model_id}", "-d", json.dumps(body)])
    if not js.get("request_id"):
        raise RuntimeError(f"fal submit failed: {js}")
    return js["request_id"] + "|" + js.get("status_url", "") + "|" + js.get("response_url", ""), {k: v for k, v in body.items() if not k.endswith("_url")}


def fal_poll(key, pid):
    rid, status_url, response_url = pid.split("|")
    js = curl_json(["-H", f"Authorization: Key {key}", status_url])
    st = js.get("status")
    if st == "COMPLETED":
        r = curl_json(["-H", f"Authorization: Key {key}", response_url])
        return "done", ((r.get("video") or {}).get("url")), r
    if st in ("FAILED", "ERROR") or js.get("error"):
        return "failed", None, js
    if str(st or "").lower() in RUN_STATES:
        return "running", None, {"raw": json.dumps(js)[-600:]}
    return "error", None, {"msg": f"fal gave no state Studio knows ({st or 'no reply'})", "raw": json.dumps(js)[-1500:]}


# ---- Eigen Studio: login -> Bearer token, text-to-video, idempotent submit, authenticated download. cred = (base, user, password, hardware, use_pe)
EIGEN_TIERS = (5, 7, 10, 12, 15)                      # duration is a tier key, not exact seconds
EIGEN_RES = {"480p": "480p", "640p": "640p", "720p": "768p", "768p": "768p", "1080p": "768p"}   # nearest to what the gateway asks for
_EIGEN_TOKENS = {}


def _eigen_http(method, base, path, token=None, body=None, idem=None):
    """-> (http status, parsed json or None, raw text). The body goes through stdin so the password never shows in the process list."""
    args = ["curl", "-s", "-m", "120", "-X", method, "-w", "\n%{http_code}", base.rstrip("/") + path]
    if token:
        args += ["-H", "Authorization: Bearer " + token]
    if idem:
        args += ["-H", "Idempotency-Key: " + idem]
    inp = None
    if body is not None:
        args += ["-H", "Content-Type: application/json", "--data-binary", "@-"]
        inp = json.dumps(body)
    r = subprocess.run(args, capture_output=True, text=True, input=inp)
    text, _, code = r.stdout.rpartition("\n")
    try:
        status = int(code)
    except ValueError:
        status = 0
    try:
        js = json.loads(text)
    except Exception:
        js = None
    return status, js, text


def eigen_token(cred, force=False):
    base, user, pw = cred[0], cred[1], cred[2]
    tok = _EIGEN_TOKENS.get(base)
    if tok and not force and tok[1] > time.time() + 60:
        return tok[0]
    st, js, text = _eigen_http("POST", base, "/v1/auth/token", body={"username": user, "password": pw})
    if st != 200 or not isinstance(js, dict) or not js.get("access_token"):
        raise RuntimeError("eigen login failed (HTTP %s): %s" % (st, text[:150]))
    _EIGEN_TOKENS[base] = (js["access_token"], time.time() + float(js.get("expires_in") or 600))
    return js["access_token"]


def eigen_call(cred, method, path, body=None, idem=None):
    st = js = text = None
    for attempt in (0, 1):                             # a 401 means the token expired: log in again once
        st, js, text = _eigen_http(method, cred[0], path, eigen_token(cred, force=bool(attempt)), body, idem)
        if st != 401:
            break
    return st, js, text


def eigen_submit(cred, model_id, prompt, start, end, duration, res, seed, audio=False, aspect="9:16"):
    if len(prompt) > 2000:
        raise RuntimeError("eigen takes prompts up to 2000 characters; this one is %d. Shorten it." % len(prompt))
    tier = next((t for t in EIGEN_TIERS if t >= duration), EIGEN_TIERS[-1])
    import random
    seed = int(seed) if seed is not None else random.randint(0, 2147483647)   # their default seed is 0, which would repeat every take
    body = {"model": model_id, "hardware": cred[3], "use_pe": bool(cred[4]), "prompt": prompt, "resolution": EIGEN_RES.get(res, "768p"),
            "aspect_ratio": aspect if aspect in ("16:9", "9:16", "1:1") else "9:16", "duration": tier, "seed": seed}
    idem = "lgc-" + hashlib.sha1((model_id + prompt + str(seed) + repr(time.time())).encode()).hexdigest()[:32]   # one key per submit; reused only for retries of the same submit
    for attempt in range(3):
        st, js, text = eigen_call(cred, "POST", "/v1/generations", body, idem)
        if st in (200, 202) and isinstance(js, dict) and js.get("id"):
            return js["id"], body
        if st == 0 or st >= 500:                       # result unknown: retry with the SAME key so it cannot double-submit
            time.sleep(3)
            continue
        if st == 429:
            raise RuntimeError("eigen: queue full (20 jobs) or login rate limit; wait and retry")
        raise RuntimeError("eigen submit failed (HTTP %s): %s" % (st, text[:250]))
    raise RuntimeError("eigen submit: no answer after 3 tries (is the tunnel URL in .env still current?)")


def eigen_poll(cred, pid):
    st, js, text = eigen_call(cred, "GET", "/v1/generations/" + pid)
    if st in (404, 410):
        return "failed", None, "eigen job not found or deleted (HTTP %s)" % st
    if st != 200 or not isinstance(js, dict):          # network blip or an old tunnel URL: keep the job, say so, ask again later
        return "error", None, {"msg": f"Eigen answered HTTP {st}", "raw": str(text)[-1500:]}
    s = js.get("status")
    if s == "completed":
        if not js.get("download_url"):
            return "running", None, None
        return "done", cred[0].rstrip("/") + js["download_url"], js
    if s in ("queued", "running"):
        return "running", None, {"raw": json.dumps(js)[-600:]}
    return "failed", None, js.get("error") or s


# ---- Dreamina (即梦), paid from Grace's Dreamina credits, through the official `dreamina-canvas` CLI on her Mac (v1.4, 2026-11-24).
# Setup: lolitagc/"Set up Dreamina.command" (official installer + browser sign-in). Each Studio project gets one Dreamina canvas
# (id kept in <project>/.dreamina.json); every clip is a video node on it, so it is also visible on dreamina.capcut.com.
# Flow (commands and fields from the CLI's own `schema`): resource upload (start/end frames) -> node create video --run with a
# --credit-ceiling (the server quotes first and refuses above the ceiling; nothing is charged then) -> operation wait --timeout 0
# (poll) -> resource download. cred = (binary, model or None, USD per credit, max credits per clip)
DREAMINA_USD_PER_CREDIT = 60 / 18000         # her plan: $60 for 18,000 credits (told us 2026-11-25; was 26 / 3000). Override: DREAMINA_USD_PER_CREDIT in .env
DREAMINA_MAX_CREDITS = 400                   # most credits one clip may use unless DREAMINA_MAX_CREDITS in .env says otherwise
DREAMINA_PREFER = (r"seedance\s*2\.0$", r"seedance\s*2\.0(?!.*(fast|mini))", r"seedance\s*2\.5", r"seedance")   # when DREAMINA_MODEL is unset
DREAMINA_SETUP = "Dreamina isn't set up on this Mac: double-click 'Set up Dreamina.command' in your lolitagc folder"
DREAMINA_SIGNIN = "Dreamina isn't signed in: double-click 'Set up Dreamina.command' in your lolitagc folder to sign in again"


def _norm_dm(x):
    return re.sub(r"[^a-z0-9.]", "", str(x or "").lower())


def dreamina_rate(env=None):
    """What one second of the Dreamina model Studio will use costs, from rules/models.yaml (video.seedance_dreamina):
    -> (model name, credits per second or None, USD per credit). The model is DREAMINA_MODEL in .env, else the entry's
    `dreamina_model` (Seedance 2.0 Pro). A name matches a `credits_per_sec` key ignoring case, spaces and dashes;
    "Seedance 2.0" matches "Seedance 2.0 Pro". No table, or a model not in it: credits per second is None (rate not set)."""
    env = env or {}
    ent = {}
    try:
        import yaml
        f = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rules", "models.yaml")
        ent = ((yaml.safe_load(open(f, encoding="utf-8")) or {}).get("video") or {}).get("seedance_dreamina") or {}
    except Exception:
        ent = {}
    try:
        upc = float(env.get("DREAMINA_USD_PER_CREDIT") or ent.get("usd_per_credit") or DREAMINA_USD_PER_CREDIT)
        if not math.isfinite(upc) or upc <= 0:
            raise ValueError("credit rate must be positive")
    except (TypeError, ValueError):
        upc = DREAMINA_USD_PER_CREDIT
    name = (env.get("DREAMINA_MODEL") or "").strip() or str(ent.get("dreamina_model") or "").strip() or "Seedance 2.0"
    rates = ent.get("credits_per_sec") or {}
    for k, v in rates.items():
        if _norm_dm(k) in (_norm_dm(name), _norm_dm(name) + "pro"):
            try:
                return str(k), float(v), upc
            except (TypeError, ValueError):
                break
    return name, None, upc


def dreamina_cost_text(credits, usd):
    """The one way Studio writes a Dreamina cost: never "$0" for a model paid in credits."""
    return f"about {int(round(credits))} credits (about ${usd:.2f})" if credits is not None else "cost in Dreamina credits, rate not set"


class DreaminaNoDownload(RuntimeError):
    pass


def dreamina_bin():
    """Finds dreamina-canvas even when Studio was opened from the Dock (minimal PATH). The installer puts it in ~/.local/bin."""
    import shutil
    for c in (os.path.join(os.path.expanduser("~"), ".local", "bin", "dreamina-canvas"), shutil.which("dreamina-canvas"),
              "/opt/homebrew/bin/dreamina-canvas", "/usr/local/bin/dreamina-canvas"):
        if c and os.path.isfile(c) and os.access(c, os.X_OK):
            return c
    return None


def _dc(b, args, timeout=180):
    """-> (exit code, parsed JSON envelope or {}, raw output). Always JSON and never an interactive prompt."""
    r = subprocess.run([b, "--format", "json", "--non-interactive"] + args, capture_output=True, text=True, timeout=timeout)
    raw = (r.stdout or "") + ("\n" + r.stderr if r.stderr else "")
    try:
        js = json.loads(r.stdout)
    except Exception:
        js = _dm_json(raw)
    return r.returncode, (js if isinstance(js, dict) else {}), raw


def _dm_json(out):
    dec, best, i = json.JSONDecoder(), {}, out.find("{")
    while i != -1:
        try:
            obj, n = dec.raw_decode(out[i:])
            if isinstance(obj, dict):
                best = obj
            i = out.find("{", i + n)
        except ValueError:
            i = out.find("{", i + 1)
    return best


def _dc_err(js, raw):
    e = js.get("error") or {}
    det = "; ".join(x.get("detail", "") for x in (e.get("diagnostics") or []) if isinstance(x, dict) and x.get("detail"))
    msg = " ".join(filter(None, [e.get("message"), det])) or " ".join(raw.split())[-250:] or "no output"
    return msg + (f" (code {e.get('code')})" if e.get("code") is not None else "")


def _dc_login(code, js):
    return code == 11 or (js.get("error") or {}).get("code") == 3


def dreamina_ready(cred):
    """Checked on the dry run, so the cost dialog says what's missing before anything is pressed."""
    if not cred:
        raise RuntimeError(DREAMINA_SETUP)
    code, js, raw = _dc(cred[0], ["auth", "status"], 30)
    if _dc_login(code, js) or not (js.get("data") or {}).get("loggedIn"):
        raise RuntimeError(DREAMINA_SIGNIN)


def dreamina_canvas(cred, d):
    """The project's Dreamina canvas, created on first use. The id is written before the create call, so a retry reuses it."""
    import uuid
    f = os.path.join(d, ".dreamina.json")
    st = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
    if st.get("projectId") and st.get("created"):
        return st
    st.setdefault("projectId", str(uuid.uuid4()))
    json.dump(st, open(f, "w", encoding="utf-8"), indent=1)
    code, js, raw = _dc(cred[0], ["canvas", "create", "Studio " + os.path.basename(d.rstrip("/")), "--project-id", st["projectId"]], 120)
    if _dc_login(code, js):
        raise RuntimeError(DREAMINA_SIGNIN)
    pr = (js.get("data") or {}).get("project") or {}
    if code != 0 or not pr.get("projectId"):
        raise RuntimeError("dreamina: couldn't create the project's canvas: " + _dc_err(js, raw))
    st.update(projectId=pr["projectId"], webUrl=pr.get("webUrl"), created=True)
    json.dump(st, open(f, "w", encoding="utf-8"), indent=1)
    return st


def _dc_flag(spec, name):
    return next((x for x in (spec.get("flags") or []) if str(x.get("flag", "")).lstrip("-") == name), None)


def dreamina_model(cred, mode):
    """-> (model item, mode spec). DREAMINA_MODEL picks one by canonical id or display name; otherwise Seedance 2.0 first."""
    want = cred[1]
    code, js, raw = _dc(cred[0], ["model", "find", want or "seedance", "--type", "video"], 60)
    if _dc_login(code, js):
        raise RuntimeError(DREAMINA_SIGNIN)
    items = [(i, m) for i in ((js.get("data") or {}).get("items") or []) for m in (i.get("modes") or []) if m.get("name") == mode]
    if want:
        exact = [x for x in items if want in (x[0].get("model"), x[0].get("displayName"))]
        items = exact or items
    else:
        def rank(x):
            n = str(x[0].get("displayName") or x[0].get("model") or "").lower()
            return next((k for k, r in enumerate(DREAMINA_PREFER) if re.search(r, n)), 99)
        items = sorted([x for x in items if rank(x) < 99], key=rank)
    if not items:
        raise RuntimeError(f"dreamina: no {'model ' + want if want else 'Seedance model'} that does {mode} on this account ({_dc_err(js, raw) if code else 'none listed'})")
    return items[0]


REF_MODES = ("m2v", "multimodal", "multi_modal", "reference", "omni")   # Dreamina modes that take several reference images
LGC_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # .../lolitagc (bin -> pipeline -> lolitagc)
MASTER_ROLE = {"character": "keep this person's face, hair and costume exactly", "set": "keep this place's look and layout",
               "prop": "keep this object exactly", "reference": "reference for the look only",
               "look": "reference for the look only (light, colour, mood)",
               "pair": "height, build and clothes only: keep how tall each person is next to the other, their build and what they wear; not their faces, pose or the background"}   # same words as images.ROLE (stills)


class MissingMasters(RuntimeError):
    """A shot needs a master that is missing or not approved: the shot is skipped, nothing is sent for it."""
    def __init__(self, shot, missing):
        self.shot, self.missing = shot, missing
        RuntimeError.__init__(self, f"SKIPPED {shot}: " + "; ".join(f"master {n} {why}" for n, why in missing)
                              + ". Nothing was sent for this shot and nothing was spent; the other shots go on.")


def _shot_row(d, shot):
    """The shot's row in shots.yaml, or the beat's row in groups.yaml (beats are looked up first, as before)."""
    import yaml
    for fn in ("groups.yaml", "shots.yaml"):
        p = os.path.join(d, fn)
        if not os.path.exists(p):
            continue
        data = yaml.safe_load(open(p, encoding="utf-8")) or {}
        rows = data if isinstance(data, list) else next((v for v in data.values() if isinstance(v, list)), [])
        for r in rows:
            if isinstance(r, dict) and r.get("id") == shot:
                return r
    return {}


def project_masters(d):
    """`masters:` in <project>/project.yaml: [{id, kind, file, approved}, ...]."""
    import yaml
    p = os.path.join(d, "project.yaml")
    if not os.path.exists(p):
        return []
    return [m for m in ((yaml.safe_load(open(p, encoding="utf-8")) or {}).get("masters") or []) if isinstance(m, dict) and m.get("id")]


def _inside_lolitagc(path):
    """True for a path under the lolitagc folder (written that way; '..' is resolved, links Grace made are not followed)."""
    a, root = os.path.normpath(os.path.abspath(path)), os.path.normpath(os.path.abspath(LGC_ROOT))
    try:
        return os.path.commonpath([a, root]) == root
    except ValueError:
        return False


def _master_file(d, f):
    """A master's `file:` -> (absolute path or None, why not). Relative paths are relative to the project folder;
    absolute paths are accepted only inside lolitagc."""
    f = str(f or "").strip()
    if not f:
        return None, "has no file: in project.yaml"
    q = f if os.path.isabs(f) else os.path.join(d, f)
    if os.path.isabs(f) and not _inside_lolitagc(q):
        return None, f"file {f} is outside the lolitagc folder"
    if not os.path.isfile(q):
        return None, f"file {f} not found"
    return q, ""


def is_insert(row):
    """An insert (hands, an object): framing says insert, or the camera setup is an insert one. Dec 7, 罗真与杨也 S17: the
    hand insert was sent with 罗真's master five times and came back each time as her face in her scene 1 coat, because the
    master shows her face and that coat. People in an insert's blocking get no character master; `refs:` still apply."""
    f = str(row.get("framing") or "").lower()
    # Dec 11, luozhen-yangye-3: the staging sheet named its setup "钥匙圈insert", so "starts with insert" missed it
    return "insert" in f or "insert" in str(row.get("camera_setup") or "").lower()


def master_people(m):
    """The bible names a master stands for: its `cast:` (a name or a list) and its `character:` (Dec 10: a picture added
    on the References tab "For 罗真" is filed under a Latin id with `character: 罗真`). Dec 11, luozhen-yangye-3: only
    `cast:` was read, so those pictures were never sent with a still or a take ("Masters sent with it: none")."""
    cast = m.get("cast")
    names = [cast] if isinstance(cast, str) else list(cast or [])
    if isinstance(m.get("character"), str) and m["character"].strip():
        names.append(m["character"].strip())
    return [str(n) for n in names if str(n).strip()]


def shot_master_names(d, shot, row=None):
    """What a shot or beat needs, in order -> [(name, note)]: every `refs:` entry ('name' or 'name: what it must match'),
    then people in its blocking or emotion whose name is a master id (or a master's `cast:` or `character:` name), then the set or scene
    if it names a master id. Names that are not masters (her, hunters) need nothing from here."""
    row = row if row is not None else _shot_row(d, shot)
    ms = project_masters(d)
    alias = {}
    for m in ms:
        alias[str(m["id"])] = str(m["id"])
        for c in master_people(m):
            alias.setdefault(str(c), str(m["id"]))
    out, seen = [], set()
    for x in row.get("refs") or []:
        name, _, note = str(x).partition(":")
        name = name.strip()
        if name and name not in seen:
            seen.add(name)
            out.append((name, note.strip()))
    extra = []
    for k in (() if is_insert(row) else ("blocking", "emotion")):
        if isinstance(row.get(k), dict):
            extra += list(row[k].keys())
    # a beat (groups.yaml row with shots): the people of its shots, each shot by its own rule (an insert adds nobody).
    # Dec 7, 罗真与杨也: beats were sent with the start still only, while the presence check and the prompts assumed the
    # characters' references went with them.
    if isinstance(row.get("shots"), list) and row.get("shots") and shot != row.get("shots")[0]:
        for sid in row["shots"]:
            srow = _shot_row(d, sid) if sid != shot else {}
            if srow and srow is not row and not srow.get("shots"):
                for x in srow.get("refs") or []:      # Dec 8: a beat also takes its shots' own `refs:` (the height pair on S07 never reached G05)
                    name, _, note = str(x).partition(":")
                    name = name.strip()
                    if name and name not in seen:
                        seen.add(name)
                        out.append((name, note.strip()))
                for k in (() if is_insert(srow) else ("blocking", "emotion")):
                    if isinstance(srow.get(k), dict):
                        extra += list(srow[k].keys())
    extra += [str(row.get(k) or "").strip() for k in ("set", "scene")]
    for k in extra:
        mid = alias.get(str(k))
        if mid and mid not in seen and not any(alias.get(n) == mid for n in seen):
            seen.add(mid)
            out.append((mid, ""))
    return out


def prop_shots(d, unit, row=None, *, include_group_refs=False):
    """Resolve the shot rows affected by a single shot or grouped request."""
    row = row if row is not None else _shot_row(d, unit)
    ids = row.get("shots") or []
    if not ids:
        return [row] if row else []
    import lgc
    path = os.path.join(d, "shots.yaml")
    doc = lgc.yload(path) or {} if os.path.isfile(path) else {}
    selected = [s for s in doc.get("shots") or [] if s.get("id") in ids]
    if include_group_refs and row.get("refs"):
        return [dict(s, refs=list(s.get("refs") or []) + list(row["refs"])) for s in selected]
    return selected


def video_prop_refs(d, unit):
    import images
    rows = prop_shots(d, unit, include_group_refs=True)
    refs = {}
    for shot in rows:
        refs.update(images.still_references(d, {}, os.path.join(d, "media"), shot, rows, "start", props_only=True))
    return list(refs.items())


def _row_scene(d, shot, row=None):
    """The scene a shot, or a beat (by its first shot), belongs to; None when it cannot be told."""
    r = row if row is not None else _shot_row(d, shot)
    if isinstance(r, dict) and r.get("scene"):
        return r.get("scene")
    for sid in (r.get("shots") or []) if isinstance(r, dict) else []:
        try:
            scene = (_shot_row(d, sid) or {}).get("scene")
        except Exception:
            scene = None
        if scene:
            return scene
    return None


def shot_masters(d, shot, row=None):
    """The reference images a shot or beat must be sent with, from project.yaml `masters:` (id -> file, approved).
    A name that is a master id (or the file name of a master) uses that master's file, which must exist and be approved.
    Only a name with no masters entry falls back to the old lookup (<project>/masters/<name>, <project>/<name>, an
    absolute path inside lolitagc). -> (refs [(path, note, name)], missing [(name, why)])."""
    ms = project_masters(d)
    by_id = {str(m["id"]): m for m in ms}
    by_file = {}
    for m in ms:
        f = str(m.get("file") or "")
        if f:
            by_file.setdefault(f, m)
            by_file.setdefault(os.path.basename(f), m)
    for m in ms:
        for c in master_people(m):
            by_id.setdefault(str(c), m)
    import prop_refs
    registered_names = {name for s in prop_shots(d, shot, row, include_group_refs=True)
                        for name in prop_refs.registered_names(prop_refs.scene_for(d, s))}
    refs, missing, used = [], [], set()
    for name, note in shot_master_names(d, shot, row):
        if name.casefold() in registered_names:
            continue
        m = by_id.get(name) or by_file.get(name) or by_file.get(os.path.basename(name))
        if m:
            if m.get("approved") is not True:
                missing.append((name, "is not approved in project.yaml"))
                continue
            path, why = _master_file(d, m.get("file"))
            if not path:
                missing.append((name, why))
                continue
            if not note:
                import images                          # face only when the bible dresses this person for the shot's scene
                note = images.master_label(m, d, _row_scene(d, shot, row)) \
                    if (m.get("kind") or "character") == "character" else f"{m['id']}, {_mroles().role(m, MASTER_ROLE)}"
        else:                                          # no masters entry: the old convention
            path = None
            for c in (os.path.join(d, "masters", name), os.path.join(d, name)) + ((name,) if os.path.isabs(name) else ()):
                if os.path.isfile(c):
                    path = c
                    break
            if path and not _inside_lolitagc(path):
                missing.append((name, f"file {name} is outside the lolitagc folder"))
                continue
            if not path:
                missing.append((name, f"has no masters entry in project.yaml and no file {os.path.join('masters', name)}"))
                continue
        key = os.path.realpath(path)
        if key not in used:
            used.add(key)
            refs.append((path, note, name))
    return refs, missing


def record_skip(d, shot, model, provider, missing, version=""):
    """A skipped shot is written to <project>/skips.jsonl (never to jobs.jsonl: no job, no spend)."""
    with jobs_lock(d):
        with open(os.path.join(d, "skips.jsonl"), "a", encoding="utf-8") as fh:
            fh.write(json.dumps(dict(shot=shot, model=model, provider=provider, version=version, reason="missing masters",
                                     missing=[{"master": n, "why": w} for n, w in missing],
                                     at=datetime.datetime.now().isoformat(timespec="seconds")), ensure_ascii=False) + "\n")


def dreamina_refs(d, shot, props=None):
    """Reference images for a shot or beat -> [(path, note)]. Raises MissingMasters when one it needs is missing."""
    refs, missing = shot_masters(d, shot)
    if missing:
        raise MissingMasters(shot, missing)
    if props is None:
        props = video_prop_refs(d, shot)
    combined = dict(props)
    for path, role, _ in refs:
        combined.setdefault(path, role)
    return list(combined.items())


def _mroles():
    import masterroles
    return masterroles


def dreamina_images(start, end, refs):
    """The images Dreamina gets, in upload order, each with its label: the ONE list both the upload loop and the
    prompt's "Image k" labels are built from (2026-11-28, Grace 02:17: the end still was uploaded as image 2 while
    the prompt numbered the masters from 2, so every master label was off by one). Reference mode (refs): the start
    frame, then the references, never the end frame (Grace's decision). first_last_frame (no refs): start, then end,
    unchanged. -> [(path, label)]"""
    if refs:
        out = [(start, "the opening frame: the shot begins exactly on it")] if start else []
        return out + [(p, note or "reference") for p, note in refs]
    return [(x, lab) for x, lab in ((start, "the opening frame"), (end, "the closing frame")) if x]


def dreamina_prompt(prompt, start, refs, end=None):
    """The prompt Dreamina gets in a reference mode: what each attached image is (numbered in upload order, from
    dreamina_images), then the shot's prompt. first_last_frame and t2v: the prompt as is."""
    if not refs:
        return prompt
    out = []
    for k, (p_, lab) in enumerate(dreamina_images(start, end, refs), start=1):
        out.append("Image 1 is the opening frame: the shot begins exactly on it." if k == 1 and start and p_ == start else f"Image {k}: {lab}.")
    return " ".join(out) + " " + prompt


def sent_list(d, shot, provider, start, end, refs=None):
    """What a clip sends, in upload order, for the Make clip window, jobs.jsonl and the clip's sidecar (2026-11-28,
    Grace 02:21: "how do I see what's sent in as references?"). Dreamina: dreamina_images(), the same list the upload
    loop and the prompt's Image k labels use. Every other provider: the start and end frames. -> [{file, path, label}]"""
    if provider == "dreamina":
        try:
            refs = refs if refs is not None else dreamina_refs(d, shot)
        except Exception:
            refs = []
        imgs = dreamina_images(start, end, refs)
    else:
        imgs = [(x, lab) for x, lab in ((start, "the opening frame"), (end, "the closing frame")) if x]
    out = []
    for p_, lab in imgs:
        nice = "Start frame" if p_ == start else ("End frame" if p_ == end else lab)
        out.append({"file": os.path.basename(p_), "path": p_, "label": nice})
    return out


def shot_master_reasons(d, shot, row=None):
    """Why each master is sent with a shot, in Grace's words -> {master id or name: why} (same order of rules as
    shot_master_names: refs, then the blocking and feeling line, then the set or scene)."""
    row = row if row is not None else _shot_row(d, shot)
    ms = project_masters(d)
    alias = {}
    for m in ms:
        alias[str(m["id"])] = str(m["id"])
        for c in master_people(m):
            alias.setdefault(str(c), str(m["id"]))
    out = {}
    for x in row.get("refs") or []:
        name = str(x).partition(":")[0].strip()
        if name:
            out.setdefault(name, "named in the shot's refs")
    for k, why in (("blocking", "in the shot's blocking"), ("emotion", "named in the shot's feeling line")):
        if isinstance(row.get(k), dict):
            for n in row[k].keys():
                mid = alias.get(str(n))
                if mid:
                    out.setdefault(mid, f"{why} ({n})")
    for k in ("set", "scene"):
        mid = alias.get(str(row.get(k) or "").strip())
        if mid:
            out.setdefault(mid, f"the shot's {k}")
    return out


def dreamina_frames_note(start, end, refs):
    """What a Dreamina clip sends, in Grace's words, for the plan line and the Make clip window."""
    if refs:
        return (f"start + {len(refs)} reference{'s' if len(refs) != 1 else ''}" if start else f"{len(refs)} reference{'s' if len(refs) != 1 else ''}, no start frame") \
            + (" (no end frame in reference mode)" if end else "")
    return "start + end frames" if start and end else ("start frame only" if start else "text only")


def dreamina_plan(d, shot, prompt, start, end, duration, res, aspect, ceiling, env=None, *, refs=None):
    """What dreamina_submit would send, worked out with no network and no CLI call (the dry run's --payload).
    The CLI picks the exact model and snaps the length to an allowed value only when sent; both are said here."""
    env = env or {}
    refs = dreamina_refs(d, shot) if refs is None else refs
    name, cps, upc = dreamina_rate(env)
    want = (env.get("DREAMINA_MODEL") or "").strip() or None
    cr = cps * duration if cps else None
    return {"shot": shot, "provider": "dreamina (dreamina-canvas CLI on the Mac, Grace's credits)",
            "mode": ("reference mode: the first of " + ", ".join(REF_MODES) + " that the model offers") if refs else ("first_last_frame" if start else "t2v"),
            "model": want or "CLI's Seedance 2.0 (DREAMINA_MODEL not set in .env; Studio prefers Seedance 2.0, not Fast or Mini)",
            "priced_as": name, "credits_per_sec": cps, "duration_s": duration, "duration_note": "the CLI snaps to the nearest length the model allows (a tie goes to the longer one)",
            "resolution": res, "ratio": aspect, "start_frame": start, "end_frame": None if refs else end,
            "sends": dreamina_frames_note(start, end, refs),
            "masters": [{"name": n, "file": p, "note": note} for p, note, n in shot_masters(d, shot)[0]],
            "uploads_in_order": [p for p, _ in dreamina_images(start, end, refs)],
            "image_labels": [f"Image {k}: {lab}" for k, (_, lab) in enumerate(dreamina_images(start, end, refs), start=1)],
            "prompt": dreamina_prompt(prompt, start, refs, end), "credit_ceiling": int(ceiling) if ceiling is not None else None,
            "est_credits": cr, "est_usd": round(cr * upc, 3) if cr is not None else None, "usd_per_credit": upc}


def dreamina_submit(cred, d, shot, prompt, start, end, duration, res, aspect, ceiling, *, refs=None):
    import uuid
    b = cred[0]
    refs = dreamina_refs(d, shot) if refs is None else refs
    cv = dreamina_canvas(cred, d)
    proj = cv["projectId"]
    if refs:                                         # several reference images: the start frame becomes image 1, the references follow
        got = None
        for m in REF_MODES:
            try:
                got = (m,) + tuple(dreamina_model(cred, m))
                break
            except RuntimeError:
                continue
        if not got:
            code, js, raw = _dc(b, ["model", "find", cred[1] or "seedance", "--type", "video"], 60)
            names = sorted({m.get("name") for i in ((js.get("data") or {}).get("items") or []) for m in (i.get("modes") or [])})
            raise RuntimeError(f"this Dreamina model has no reference-image mode (modes it offers: {', '.join(map(str, names)) or 'none'}). Nothing was charged.")
        mode, item, spec = got
        prompt = dreamina_prompt(prompt, start, refs, end)
        start = start if start else None
    else:
        mode = "first_last_frame" if start else "t2v"
        item, spec = dreamina_model(cred, mode)
    args = ["node", "create", "video", "--project-id", proj, "--mode", mode, "--model", item["model"], "--prompt=" + prompt,
            "--title=" + f"{os.path.basename(d.rstrip('/'))} {shot}", "--run", "--credit-ceiling", str(int(ceiling))]
    fd = _dc_flag(spec, "duration")
    if fd and fd.get("values"):
        vals = sorted(float(v) for v in fd["values"])
        dur = min(vals, key=lambda v: (abs(v - duration), -v))   # nearest allowed length (a tie goes to the longer one)
    else:
        dur = float(duration)
        if fd and fd.get("min") is not None:
            dur = max(dur, float(fd["min"]))
        if fd and fd.get("max") is not None:
            dur = min(dur, float(fd["max"]))
    args.append(f"--duration={dur:g}")
    fr = _dc_flag(spec, "resolution")
    rv = (fr or {}).get("values") or []
    resv = next((v for v in rv if str(v).lower() == res.lower()), None) or (next((v for v in rv if "720" in str(v)), None) if rv else res.upper())
    if resv:
        args.append("--resolution=" + str(resv))
    if not start or refs:                            # with a start frame the clip keeps the frame's shape (not in a reference mode)
        fa = _dc_flag(spec, "ratio")
        if not fa or not fa.get("values") or aspect in fa["values"]:
            args.append("--ratio=" + aspect)
    for f, _lab in dreamina_images(start, end, refs):   # the same list, in the same order, as the prompt's Image k labels
        code, js, raw = _dc(b, ["resource", "upload", "--file", f, "--project-id", proj, "--type", "image"], 300)
        rid = (js.get("data") or {}).get("resourceId")
        if _dc_login(code, js):
            raise RuntimeError(DREAMINA_SIGNIN)
        if code != 0 or not rid:
            raise RuntimeError(f"dreamina: couldn't upload {os.path.basename(f)}: " + _dc_err(js, raw))
        args += ["--ref", "res:" + rid]
    sid = str(uuid.uuid4())                          # our own submit id, so the job can be followed even if the reply is lost
    args += ["--submit-id", sid]
    code, js, raw = _dc(b, args, 300)
    if _dc_login(code, js):
        raise RuntimeError(DREAMINA_SIGNIN)
    if code == 10:                                   # the quote is above the ceiling: node saved, nothing charged
        need = (js.get("creditConfirmation") or {}).get("minimumCreditCeiling")
        raise RuntimeError(f"dreamina: this clip needs {need or 'more'} credits, above the cap of {int(ceiling)} for one clip "
                           f"(raise DREAMINA_MAX_CREDITS in .env, or the project budget). Nothing was charged.")
    data = js.get("data") or js.get("partialData") or {}
    if code not in (0, 20):                          # 20: accepted, status not confirmed yet; follow it like any other
        raise RuntimeError("dreamina: " + _dc_err(js, raw))
    q = data.get("quote") or {}
    body = {"mode": mode, "model": item["model"], "display_name": item.get("displayName"), "duration": dur, "resolution": resv,
            "aspect_ratio": aspect if not start else "from start frame", "canvas": cv.get("webUrl"), "project_id": proj,
            "node_id": (data.get("node") or {}).get("nodeId"), "credits_quoted": q.get("maxCredits"), "credit_ceiling": int(ceiling)}
    return f"{sid}|{proj}", body


def dreamina_poll(cred, pid):
    sid, proj = pid.split("|")[:2]
    code, js, raw = _dc(cred[0], ["operation", "wait", sid, "--project-id", proj, "--timeout", "0"], 90)
    if _dc_login(code, js):
        raise RuntimeError(DREAMINA_SIGNIN)
    if not js:                                       # an empty or unreadable reply is an error, never "running" (2026-11-28)
        tail = " ".join(str(raw or "").split())[-200:]
        return "error", None, {"msg": (tail or "no reply from the Dreamina CLI") + (f" (exit {code})" if code else ""), "raw": raw[-1500:]}
    data = js.get("data") or js.get("partialData") or {}
    rs = data.get("resources") or []
    good = [r for r in rs if str(r.get("state", "")).lower() in ("succeeded", "success", "completed")]
    if good:
        return "done", "dreamina:" + good[0]["resourceId"], data
    st = str(data.get("state", "")).lower()
    bad = ("failed", "canceled", "cancelled", "rejected")
    if (rs and all(str(r.get("state", "")).lower() in bad for r in rs)) or st in bad:
        r0 = rs[0] if rs else {}
        return "failed", None, " ".join(filter(None, [r0.get("message"), "; ".join(x.get("detail", "") for x in (r0.get("diagnostics") or []))])) or _dc_err(js, raw)
    if st in RUN_STATES or any(str(r.get("state", "")).lower() in RUN_STATES for r in rs):
        return "running", None, {"raw": raw[-600:]}
    if (js.get("error") or {}).get("code") == 40011:  # "No final result was observed within this wait period": not finished yet
        return "running", None, {"raw": raw[-600:]}
    if code not in (0, 20) or js.get("error"):        # a CLI error, an unknown operation id ...: say it, keep the job
        return "error", None, {"msg": _dc_err(js, raw) + (f" (exit {code})" if code else ""), "raw": raw[-1500:]}
    return "error", None, {"msg": f"Dreamina gave no state Studio knows ({st or 'none'})", "raw": raw[-1500:]}


def dreamina_download(cred, pid, url, f):
    """Downloads the finished clip to f; returns the credits the resource reports (or None)."""
    import shutil, tempfile
    sid, proj = pid.split("|")[:2]
    rid = url.split(":", 1)[1]
    tmp = tempfile.mkdtemp(prefix="lgc-dreamina-")
    try:
        out = os.path.join(tmp, "clip.mp4")
        code, js, raw = _dc(cred[0], ["resource", "download", rid, "--project-id", proj, "-o", out], 600)
        got = (js.get("data") or {}).get("path") or out
        if code != 0 or not os.path.exists(got) or os.path.getsize(got) < 10000:
            raise DreaminaNoDownload(_dc_err(js, raw) if code else "the downloaded file is empty")
        shutil.move(got, f)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    try:
        code, js, raw = _dc(cred[0], ["resource", "get", rid, "--project-id", proj], 60)
        c = (js.get("data") or {}).get("creditsAmount")
        return float(c) if c else None
    except Exception:
        return None


SUBMIT = {"atlas": atlas_submit, "fal": fal_submit, "eigen": eigen_submit}          # dreamina is called from submit() (needs the project folder)
# Stuck jobs (2026-11-28, Grace 12:34: "2 generating" for 10 hours). A poll that cannot tell the state returns "error"
# (never "running"); every error is logged with the raw reply on the job (poll_errors in jobs.jsonl). A job that has not
# finished after its provider's limit becomes "stuck": the collector stops polling it by itself, Studio shows it with
# Check again and Mark as failed (which only frees the shot; it never cancels or charges anything).
STUCK_AFTER = {"dreamina": 45 * 60, "atlas": 30 * 60, "fal": 30 * 60, "eigen": 60 * 60}
RUN_STATES = {"running", "queued", "pending", "processing", "submitted", "in_progress", "in_queue", "generating", "waiting", "created",
              "started", "starting", "scheduled"}
POLL = {"atlas": atlas_poll, "fal": fal_poll, "eigen": eigen_poll, "dreamina": dreamina_poll}


# ---------- job bookkeeping ----------
def jobs_path(d):
    return os.path.join(d, "jobs.jsonl")


def read_jobs(d):
    p = jobs_path(d)
    return [json.loads(l) for l in open(p, encoding="utf-8")] if os.path.exists(p) else []


def write_jobs(d, jobs):
    """Publish the complete log while the caller holds jobs_lock."""
    path = jobs_path(d)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=d, prefix=".jobs-", delete=False) as f:
        tmp = f.name
        try:
            for j in jobs:
                f.write(json.dumps(j, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())
            f.close()
            os.replace(tmp, path)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)


@contextlib.contextmanager
def jobs_lock(d):
    """jobs.jsonl is written by `video` (append) and `collect` (state changes), sometimes at the same moment from
    different processes (Studio's background collector + a submit). Every change is a locked read-modify-write."""
    fh = open(os.path.join(d, ".jobs.lock"), "w")
    fcntl.flock(fh, fcntl.LOCK_EX)
    try:
        yield
    finally:
        fcntl.flock(fh, fcntl.LOCK_UN)
        fh.close()


def update_job(d, pid, **changes):
    with jobs_lock(d):
        jobs = read_jobs(d)
        for j in jobs:
            if j["pid"] == pid:
                j.update(changes)
        write_jobs(d, jobs)
        return next((j for j in jobs if j["pid"] == pid), None)


def append_job(d, job):
    with jobs_lock(d):
        write_jobs(d, read_jobs(d) + [job])


UNCONFIRMED_STATES = ("submitting", "submission_unknown")
PENDING_COST_STATES = ("submitted", "stuck", "downloading", *UNCONFIRMED_STATES)


def submission_unconfirmed(job, now=None):
    if job.get("state") == "submission_unknown":
        return True
    if job.get("state") != "submitting":
        return False
    try:
        started = datetime.datetime.fromisoformat(job["submit_started"]).timestamp()
    except (ValueError, TypeError, KeyError):
        return True
    return (time.time() if now is None else now) - started >= 900


def _check_duplicate(jobs, sig, shot, again):
    for job in reversed(jobs):
        if job.get("sig") != sig:
            continue
        state = job.get("state")
        if state in UNCONFIRMED_STATES:
            raise SystemExit(f"{shot}: an identical submission is still pending or unconfirmed. Check Jobs before sending it again.")
        if not again and state in ("submitted", "stuck", "downloading", "downloaded"):
            detail = job.get("file") or job["pid"][:12]
            raise SystemExit(f"{shot}: identical job already {state} ({detail}). Use --again for another take.")


def _reserve_submission(d, sig, shot, again, fields):
    with jobs_lock(d):
        jobs = read_jobs(d)
        _check_duplicate(jobs, sig, shot, again)
        pid = "submit-" + uuid.uuid4().hex
        write_jobs(d, jobs + [{**fields, "sig": sig, "shot": shot, "pid": pid, "state": "submitting",
                               "submit_started": datetime.datetime.now().isoformat(timespec="seconds")}])
        return pid


def next_take(clips_dir, shot):
    pat = re.compile(rf"^{re.escape(shot)}_v(\d+)(?:_[A-Za-z0-9._-]+)?\.mp4$")    # P02_v4.mp4 (older) or P02_v4_kling4.mp4 (model in the name)
    have = [int(m.group(1)) for f in (os.listdir(clips_dir) if os.path.isdir(clips_dir) else []) for m in [pat.match(f)] if m]
    return max(have, default=0) + 1


def _log_take(j, f, takes_csv, version):
    """Adds the take to takes.csv, or fills in a placeholder row Studio made for the same file (keeps your keep/reject)."""
    json.dump(j, open(f.replace(".mp4", ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    import csv
    name = os.path.basename(f)
    fields = {"date": datetime.date.today().isoformat(), "shot": j["shot"], "type": j.get("type", "video"), "tool": j["provider"],
              "model": f"{j['model']} {j['res']} {j['duration']}s" + (" +expand" if isinstance(j.get("request"), dict) and j["request"].get("use_pe") else ""), "prompt_ref": f"jobs.jsonl {j['pid'][:16]}",
              "cost_usd": str(j["est_cost"]), "file": name, "version": j.get("version") or version}
    with take_lock(takes_csv):
        rows = list(csv.DictReader(open(takes_csv, encoding="utf-8"))) if os.path.exists(takes_csv) else []
        hit = [r for r in rows if os.path.basename(r.get("file") or "") == name]
        if hit and all((r.get("cost_usd") or "") not in ("", "0") or r.get("tool") != "unlogged" for r in hit) and any(r.get("cost_usd") for r in hit):
            return                                    # already logged with a cost
        if hit:
            for k, v in fields.items():
                if k != "date":
                    hit[0][k] = v
            hdr = list(rows[0].keys())
            buffer = io.StringIO(newline="")
            writer = csv.DictWriter(buffer, fieldnames=hdr)
            writer.writeheader()
            writer.writerows(rows)
            atomic_write(takes_csv, buffer.getvalue(), recover=True)
            return
        with open(takes_csv, "a", encoding="utf-8") as fh:
            csv.writer(fh).writerow([fields["date"], fields["shot"], fields["type"], fields["tool"], fields["model"], fields["prompt_ref"],
                                     fields["cost_usd"], "", "", "", name, fields["version"]])


def finish_stuck(d, clips_dir, takes_csv, version=""):
    """Jobs left in "downloading" (a crash after the download): finish them if the file is complete, else retry the download."""
    out = []
    import csv
    logged = set()
    if os.path.exists(takes_csv):
        logged = {os.path.basename(r.get("file") or "") for r in csv.DictReader(open(takes_csv, encoding="utf-8"))}
    for j in [x for x in read_jobs(d) if x["state"] == "downloading"]:
        f = os.path.join(clips_dir, j.get("file") or "")
        if j.get("file") and os.path.exists(f) and os.path.getsize(f) > 10000:
            j = update_job(d, j["pid"], state="downloaded", finished=j.get("finished") or datetime.datetime.now().isoformat(timespec="seconds"))
            _log_take(j, f, takes_csv, version)
            out.append((j["shot"], "downloaded", os.path.basename(f)))
        else:
            update_job(d, j["pid"], state="submitted", file=None)
    return out


def note_poll(d, j, st, info):
    """Records a poll that did not finish the job: a recognised running state, or an error with the raw reply (kept on
    the job as poll_errors, the last 20). Only writes when something changed, so jobs.jsonl is not rewritten every 20 s."""
    now = datetime.datetime.now().isoformat(timespec="seconds")
    info = info if isinstance(info, dict) else {"msg": str(info or ""), "raw": ""}
    if st == "running":
        if j.get("poll_state") != "running" or j.get("poll_error"):
            update_job(d, j["pid"], poll_state="running", poll_error=None, last_progress=now, last_reply=(info.get("raw") or "")[-600:] or None)
        return
    msg = str(info.get("msg") or "no reply")[:300]
    errs = list(j.get("poll_errors") or [])[-19:] + [{"at": now, "msg": msg, "raw": str(info.get("raw") or "")[-1500:]}]
    update_job(d, j["pid"], poll_state="error", poll_error=msg, last_poll=now, poll_errors=errs)


def mark_stuck(d, now=None):
    """Jobs still not finished after their provider's limit (STUCK_AFTER, counted from when they were sent) become
    "stuck", with the last reply saved. -> [(shot, "stuck", why)]"""
    now = now or time.time()
    out = []
    for j in read_jobs(d):
        if j.get("state") != "submitted":
            continue
        lim = STUCK_AFTER.get(j.get("provider"), 60 * 60)
        try:
            t0 = datetime.datetime.fromisoformat(str(j.get("submitted"))).timestamp()
        except ValueError:
            continue
        if now - t0 > lim:
            last = (j.get("poll_errors") or [{}])[-1]
            why = (f"No result after {int((now - t0) // 60)} min (the limit for {j.get('provider')} is {lim // 60} min)."
                   + (f" Last check: couldn't check: {j['poll_error']}" if j.get("poll_error") else " Last check: still running."))
            update_job(d, j["pid"], state="stuck", stuck_at=datetime.datetime.now().isoformat(timespec="seconds"), error=why,
                       stuck_reply=(last.get("raw") or j.get("last_reply") or "")[-1500:] or None)
            out.append((j["shot"], "stuck", why))
    return out


def check_job(d, clips_dir, env, takes_csv, pid, version=""):
    """Check again (one job, stuck or not): poll it once now; download it if it is done. -> (shot, status, detail)"""
    j = next((x for x in read_jobs(d) if x["pid"] == pid), None)
    if not j:
        return None, "missing", "no such job"
    if j.get("state") in UNCONFIRMED_STATES:
        return j["shot"], "unconfirmed", "No provider job ID was saved. Check the provider’s history before retrying."
    res = collect(d, clips_dir, env, takes_csv, 0, version, only={pid})
    j2 = next((x for x in read_jobs(d) if x["pid"] == pid), {})
    hit = next((r for r in res if r[0] == j["shot"] and r[1] not in ("running",)), None)
    if hit:
        return hit
    if j2.get("poll_state") == "error":
        return j["shot"], "couldn't check", j2.get("poll_error")
    return j["shot"], j2.get("state"), "still running" if j2.get("poll_state") == "running" else ""


def mark_failed(d, pid, by="grace"):
    """Mark as failed: frees the shot. It never cancels anything at the provider and never charges or refunds; Studio
    can't tell whether the provider charged for it."""
    j = next((x for x in read_jobs(d) if x["pid"] == pid), None)
    if not j or (j.get("state") not in ("submitted", "stuck") and not submission_unconfirmed(j)):
        return False, "Only a generating, stuck, or unconfirmed job can be marked as failed."
    cv = (j.get("request") or {}).get("canvas") if isinstance(j.get("request"), dict) else None
    note = ("Marked as failed in Studio. Nothing was cancelled or charged by Studio; Studio can't tell whether "
            + ({"dreamina": "Dreamina charged credits for it: check the Dreamina canvas" + (f" ({cv})" if cv else "")}.get(j.get("provider"))
               or f"{j.get('provider')} charged for it: check its dashboard") + ".")
    update_job(d, pid, state="failed", marked_failed_by=by, marked_failed_at=datetime.datetime.now().isoformat(timespec="seconds"),
               error=note + (f" Before: {j.get('error')}" if j.get("error") else ""))
    return True, note


def collect(d, clips_dir, env, takes_csv, wait=0, version="", only=None):
    """Poll pending jobs (and, with only=, those stuck jobs); download finished ones. Returns list of (shot, status, file).
    A poll that cannot tell the state is logged on the job and the job keeps waiting; past its limit it becomes stuck."""
    K = keys(env)
    t0 = time.time()
    out = []
    os.makedirs(clips_dir, exist_ok=True)
    out += finish_stuck(d, clips_dir, takes_csv, version)
    while True:
        pending = [j for j in read_jobs(d) if j["state"] == "submitted" or (only and j["pid"] in only and j["state"] == "stuck")]
        for j in pending:
            try:
                st, url, info = POLL[j["provider"]](K[j["provider"]], j["pid"])
            except Exception as e:
                st, url, info = "error", None, {"msg": f"{type(e).__name__}: {e}", "raw": ""}
            if st in ("running", "error"):
                note_poll(d, j, st, info)
                continue
            if st == "done" and url:
                with jobs_lock(d):          # claim it, so a second collector can't download it too or reuse the file name
                    cur = next((x for x in read_jobs(d) if x["pid"] == j["pid"]), None)
                    if not cur or cur["state"] not in ("submitted", "stuck"):
                        continue
                    n = next_take(clips_dir, j["shot"])
                    f = os.path.join(clips_dir, f"{j['shot']}_v{n}_{re.sub(r'[^A-Za-z0-9._-]+', '', str(j.get('model') or ''))}{'-expand' if isinstance(j.get('request'), dict) and j['request'].get('use_pe') else ''}.mp4".replace("_.mp4", ".mp4"))
                    open(f, "wb").close()
                    jobs_ = read_jobs(d)
                    for x in jobs_:
                        if x["pid"] == j["pid"]:
                            x.update(state="downloading", file=os.path.basename(f))
                    write_jobs(d, jobs_)
                dm_credits = None
                try:
                    if j["provider"] == "eigen":       # their downloads need the Bearer token; -f so an error page is never saved as an mp4
                        subprocess.run(["curl", "-sfL", "-m", "600", "-H", "Authorization: Bearer " + eigen_token(K["eigen"]), "-o", f, url], check=True)
                    elif j["provider"] == "dreamina":  # the CLI downloads with her sign-in
                        dm_credits = dreamina_download(K["dreamina"], j["pid"], url, f)
                    else:
                        subprocess.run(["curl", "-s", "-L", "-m", "300", "-o", f, url], check=True)
                except DreaminaNoDownload as e:    # finished on Dreamina, but the CLI won't hand it over: retry a few times, then say where it is
                    n_ = int(j.get("dl_tries") or 0) + 1
                    if n_ >= 3:
                        os.path.exists(f) and os.path.getsize(f) == 0 and os.remove(f)
                        cv = (j.get("request") or {}).get("canvas") or "your Dreamina canvas"
                        update_job(d, j["pid"], state="failed", file=None, dl_tries=n_, error=f"made on Dreamina but Studio couldn't download it ({str(e)[:150]}). Get it from {cv}")
                        out.append((j["shot"], "failed", "made on Dreamina, download failed"))
                    else:
                        update_job(d, j["pid"], state="submitted", file=None, dl_tries=n_)
                        out.append((j["shot"], "download failed, will retry", str(e)[:80]))
                    continue
                except Exception as e:
                    update_job(d, j["pid"], state="submitted", file=None)
                    out.append((j["shot"], "download failed, will retry", str(e)[:80]))
                    continue
                last = None
                try:              # the last frame is a nice-to-have (chaining); it must never stop the clip being logged
                    for o in ((info or {}).get("outputs") or []) if isinstance(info, dict) else []:
                        if o and str(o).split("?")[0].lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                            last = f.replace(".mp4", "_last" + os.path.splitext(str(o).split("?")[0])[1].lower())
                            subprocess.run(["curl", "-s", "-L", "-m", "120", "-o", last, o], check=False)
                    ff = tool("ffmpeg")
                    if not last and ff:   # no frame returned: pull the last frame out of the clip ourselves
                        lp = f.replace(".mp4", "_last.png")
                        r_ = subprocess.run([ff, "-loglevel", "error", "-y", "-sseof", "-0.1", "-i", f, "-frames:v", "1", lp])
                        last = lp if r_.returncode == 0 and os.path.exists(lp) else None
                except Exception:
                    last = None
                extra = {}
                try:                    # Atlas reports what it actually charged on the finished request: record that instead of our estimate
                    if isinstance(info, dict) and info.get("price") not in (None, ""):
                        extra = {"est_cost": round(float(info["price"]), 6), "billed": True, "est_before_bill": j.get("est_cost")}
                except (TypeError, ValueError):
                    extra = {}
                if j["provider"] == "dreamina" and dm_credits:   # the credits the finished clip reports, at her plan's rate
                    extra = {"est_cost": round(dm_credits * K["dreamina"][2], 4), "billed": True, "credits": dm_credits, "est_before_bill": j.get("est_cost")}
                j = update_job(d, j["pid"], state="downloaded", file=os.path.basename(f), last_frame=os.path.basename(last) if last else None,
                               finished=datetime.datetime.now().isoformat(timespec="seconds"), **extra)
                _log_take(j, f, takes_csv, version)
                out.append((j["shot"], "downloaded", os.path.basename(f)))
            elif st == "failed":
                update_job(d, j["pid"], state="failed", error=str(info)[:300])
                out.append((j["shot"], "failed", str(info)[:120]))
        if not [j for j in read_jobs(d) if j["state"] == "submitted"] or time.time() - t0 > wait:
            break
        time.sleep(8)
    out += mark_stuck(d)
    still = [(j["shot"], "couldn't check" if j.get("poll_state") == "error" else "running", j["pid"][:12]) for j in read_jobs(d) if j["state"] == "submitted"]
    return out + still


def submit(d, shot, model, provider, start, end, prompt, duration, res, seed, env, budget_left, max_cost, jtype="video", dry=False, again=False, audio=False, version="", aspect="9:16", payload=False):
    K = keys(env)
    provider = provider or cheapest(model, K) or next(iter(MODELS[model]))
    if provider not in MODELS[model]:
        raise SystemExit(f"{model} is not available on {provider} (only: {', '.join(MODELS[model])})")
    import prop_refs
    try:
        props = video_prop_refs(d, shot)
    except prop_refs.PropReferenceError as error:
        raise SystemExit(str(error)) from error
    if props and provider != "dreamina":
        raise SystemExit(f"{shot}: {provider} cannot attach recurring prop references. Choose Dreamina. Nothing was sent.")
    refs = None
    if provider == "dreamina":
        try:
            refs = dreamina_refs(d, shot, props)
        except MissingMasters as e:
            if not dry:
                record_skip(d, shot, model, provider, e.missing, version)
            raise SystemExit(str(e))
        except (OSError, ValueError) as exc:
            raise SystemExit(f"{shot}: could not read reference images: {exc}. Nothing was sent.") from exc
    if provider == "dreamina":                     # checked on the dry run too, so the cost dialog says what's missing before anything is pressed
        try:
            dreamina_ready(K.get(provider))
        except RuntimeError as e:
            raise SystemExit(f"{shot}: {e}")
    if not K.get(provider) and not dry:
        need = {"atlas": "ATLASCLOUD_API_KEY", "fal": "FAL_KEY", "eigen": "EIGEN_BASE_URL, EIGEN_USERNAME and EIGEN_PASSWORD"}[provider]
        raise SystemExit(f"no API key for {provider}: add {need} to pipeline/.env")
    model_id = MODELS[model][provider][0]
    if not start and model not in TEXT_ONLY:          # text-to-video run of an image-to-video model (project opted in, see T2V)
        if provider not in T2V.get(model, {}):
            raise SystemExit(f"{model} has no text-to-video endpoint on {provider} (only: {', '.join(T2V.get(model, {})) or 'none'})")
        model_id = T2V[model][provider]
    est = estimate(model, provider, duration, res)
    sig = f"{version}|{shot}|{model}|{provider}|{os.path.basename(start or '')}|{os.path.basename(end or '')}|{duration}|{res}|{int(bool(audio))}|{hashlib.sha1(prompt.encode()).hexdigest()[:10]}"
    if props:
        sig += "|" + hashlib.sha256(repr(props).encode()).hexdigest()[:12]
    if provider == "eigen" and K.get("eigen") and K["eigen"][4]:
        sig += "|expand"          # the same prompt with expansion on is a different job from the one with it off
    _check_duplicate(read_jobs(d), sig, shot, again)
    dm_note, dm_cap = "", None
    if provider == "dreamina":                     # Dreamina quotes in credits when sent; the cap is the most one clip may use
        upc = K["dreamina"][2]
        caps = [K["dreamina"][3]] + ([max_cost / upc] if max_cost is not None else []) + ([budget_left / upc] if jtype != "test" and budget_left is not None else [])
        dm_cap = int(max(0, min(caps)))
        if dm_cap < 1:
            raise SystemExit(f"REFUSED {shot}: no budget left for Dreamina credits")
        name, cps, upc_r = dreamina_rate(env)
        if cps:                                    # a known rate: the estimate is the credits it should use, in dollars too
            cr = cps * duration
            est = round(cr * upc_r, 3)
            dm_note = f" Dreamina {name} at {cps:g} credits/s: {dreamina_cost_text(cr, est)}; quoted when sent, at most {dm_cap} credits per clip"
        else:
            dm_note = f" Dreamina {name}: {dreamina_cost_text(None, 0)}; quoted when sent, at most {dm_cap} credits per clip (about ${dm_cap * upc:.2f})"
    if provider == "dreamina":
        dm_note += f" · sends {dreamina_frames_note(start, end, refs)}"
    plan = f"{shot}: {model} on {provider} ({model_id}), {duration}s {res}{' +audio' if audio and model == 'wan3' else ''}{dm_note}, est ${est:.2f}{' (text-to-video, no start frame)' if not start else ''}"
    if max_cost is not None and est > max_cost:
        raise SystemExit(f"REFUSED {plan}: above --max-cost ${max_cost}")
    if jtype != "test" and budget_left is not None and est > budget_left:
        raise SystemExit(f"REFUSED {plan}: only ${budget_left:.2f} left in the project budget")
    if dry:
        if payload and provider == "dreamina":     # what would be sent, worked out offline (no CLI call, no network)
            pl = dreamina_plan(d, shot, prompt, start, end, duration, res, aspect, dm_cap, env, refs=refs)
            return plan + "  [dry run, nothing submitted]\nPAYLOAD " + json.dumps(pl, ensure_ascii=False, indent=1)
        return plan + "  [dry run, nothing submitted]"
    # Persist the links after cost and dry-run checks. Clear stale links as shots change.
    if props or os.path.isfile(os.path.join(d, "shots.yaml")):
        rows = prop_shots(d, shot)
        prop_refs.record_links(d, {s["id"]: prop_refs.links_for(prop_refs.scene_for(d, s), s) for s in rows})
    sent = sent_list(d, shot, provider, start, end, refs=refs)
    end_sent = any(x["path"] == end for x in sent) if end else False
    reservation = _reserve_submission(
        d, sig, shot, again, {"model": model, "provider": provider, "type": jtype, "version": version,
                             "duration": duration, "res": res, "est_cost": est})
    try:
        if provider == "eigen":
            pid, body = eigen_submit(K[provider], model_id, prompt, None, None, duration, res, seed, audio, aspect)
        elif provider == "fal":
            pid, body = fal_submit(K[provider], model_id, prompt, start, end, duration, res, seed, audio, aspect)
        elif provider == "dreamina":
            try:
                pid, body = dreamina_submit(K[provider], d, shot, prompt, start, end, duration, res, aspect, dm_cap, refs=refs)
            except MissingMasters as e:
                update_job(d, reservation, state="failed", error=str(e), est_cost=0)
                record_skip(d, shot, model, provider, e.missing, version)
                raise SystemExit(str(e))
            except RuntimeError as e:
                raise SystemExit(f"{shot}: {e}")
        else:
            pid, body = SUBMIT[provider](K[provider], model_id, prompt, start, end, duration, res, seed, audio, aspect=aspect)
        if not pid:
            raise RuntimeError("Provider returned no job ID.")
        billed = {}
        if provider == "dreamina" and body.get("credits_quoted"):   # counts against the budget until the real figure comes back
            est = round(float(body["credits_quoted"]) * K["dreamina"][2], 4)
            billed = {"credits": body["credits_quoted"]}
            plan += f" (quoted {body['credits_quoted']} credits, about ${est:.2f})"
        fields = dict(shot=shot, model=model, provider=provider, model_id=model_id, pid=pid, state="submitted", type=jtype, version=version, **billed,
                         sent=[{"file": x["file"], "label": x["label"], **({"path": x["path"]} if prop_refs.is_prop_reference(x["label"]) else {})} for x in sent],
                         start=os.path.basename(start) if start else None, end=os.path.basename(end) if end and end_sent else None, prompt=prompt, duration=body.get("duration", duration) if provider == "dreamina" else duration,
                         res=res, seed=seed, est_cost=est, sig=sig, submitted=datetime.datetime.now().isoformat(timespec="seconds"),
                         request={k: v for k, v in body.items() if k not in ("image", "last_image")})
        with jobs_lock(d):
            jobs = read_jobs(d)
            reserved = next(job for job in jobs if job["pid"] == reservation)
            reserved.update(fields)
            write_jobs(d, jobs)
    except BaseException as exc:
        with jobs_lock(d):
            jobs = read_jobs(d)
            reserved = next((job for job in jobs if job["pid"] == reservation and job["state"] == "submitting"), None)
            if reserved is not None and ("Nothing was charged" in str(exc) or "request parameters are invalid" in str(exc)):
                reserved.update(state="failed", error=str(exc).strip().splitlines()[-1][:300])   # refused before sending: safe to try again
                write_jobs(d, jobs)
            elif reserved is not None:
                # Dec 7: keep what went wrong; "check the provider's history" alone left Grace with nothing to act on
                reserved.update(state="submission_unknown", cause=f"{type(exc).__name__}: {str(exc)[-400:]}",
                                error="Studio did not save a provider job ID. Check the provider’s history before trying again. Cause: "
                                      + (str(exc).strip().splitlines() or [type(exc).__name__])[-1][:200])
                write_jobs(d, jobs)
        raise
    return plan + "  submitted"
