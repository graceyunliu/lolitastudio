#!/usr/bin/env python3
"""lolitagc production kernel.

Commands
  init <id> --title T [--target 40] [--budget 15] [--media PATH] [--format music_video]
  status <id>            phase, gates, spend vs cap, shot counts, active lessons, NEXT ACTION
  brief <id>             compact context packet for an LLM session (spec section 12)
  contact <id> [stills|clips]   contact sheet of media_root/stills or /clips in shot order
  qc <id> <clip> [--step 0.5]   frame strip for drift checks (0.1 for suspected defects)
  render <id> [--preview]       build the cut from edit.yaml -> media_root/renders/<id>-vN.mp4
  joins <id>             last frame of each keeper clip beside the first frame of the next, in shot order (post-generation continuity)
  blocking <id> [--maps]  per-shot screen layout + prompt line, continuity checks, top-down maps and camera-view guides
  scenesheet <id> [--scene NAME]   one scene sheet page per scene (QIONGQI format): top-down sketch, lettered camera spots,
                         shot table from the blocking projection, prompt blocks -> structure/scene-sheet-<scene>.html
  video <id> <shot> [--model wan3|kling4|eigen_h3|eigen_h3_pro] [--provider atlas|fal|eigen] [--start F] [--end F] [--prompt T] [--duration 5]
                    [--res 720p] [--max-cost X] [--dry-run [--payload]] [--test] [--again] [--no-audio] [--wait SEC]
                         image-to-video through Atlas (default, cheapest) or fal; defaults come from the shot in shots.yaml
                         Dreamina: masters come from project.yaml masters: (id -> file, approved); a shot missing one is
                         SKIPPED (warning, skips.jsonl, no job) and the batch goes on; --dry-run --payload prints what would be sent
  video <id> --batch S01,S02 ...   same, for several shots (only shots with status stills_approved unless --force)
  collect <id> [--wait SEC]          poll running jobs, download finished clips, log takes
  version <id> [name]       show or switch the active version (e.g. landscape / vertical); per-version media, edit file and spend
  beats <id> --bpm B --downbeat T | --tap   set the beat grid (writes source/beats.yaml; shows in status)
  group <id> [G] [--dry-run|--show|--model M]   beats: list them, show a beat's prompt, or make a beat as one take (Seedance by default)
  storycheck <id>           story-check packet for a Claude chat (rubric depends on the video type: project.format)
  ui <id> [--port 8777]     local app: header, shot board, approvals, blocking maps, ChatGPT bridge (opens in the browser)
  prompts <id> <key|shot>   ready-to-paste ChatGPT prompt + which approved images to attach (reference images or a shot)
  ingest <id> [key|shot] [--by-name]    file media/inbox images as <key>_gpt<n>, log at $0, build a comparison sheet.
                         With no key or with --by-name, use names such as S03_start, S04_end or S09_hit2. A key alone applies
                         to every image. With --by-name, the key applies only to filenames Studio cannot recognize.
  frames <id> <shot> [--end] [--n 1] [--model M] [--dry-run]   shot start/end frames via GPT Image 2.5 Flare: OpenAI with
                         your key (openai_flare, the default when OPENAI_API_KEY is in .env; per-token, estimate shown) or
                         Atlas (atlas_flare, $0.044 each); --model also takes openai_sunburst; project.yaml still_model sets it
                         for a project. Approved reference images + the camera-view layout guide; end frames from the approved start
  frames <id> --fix FILE "instruction"              edit one image in place-style (only the named change)
  gen <id> <key> [--n 2] [--model flux-2-dev] [--ref FILE ...] [--seed N]
                         image from prompts.yaml[key] (+ shared suffix) via Cloudflare Workers AI (free tier);
                         saves media_root/stills/<key>_cN.jpg and logs each take

Projects live in pipeline/projects/<id>/ (project.yaml, shots.yaml, takes.csv, edit.yaml).
Needs python3 + pyyaml + ffmpeg.
"""
import contextlib
import functools
import argparse, csv, datetime, json, os, re, shutil, subprocess, sys, tempfile
import pickle
import yaml
from studio_files import take_lock
import studio_config

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
# ffmpeg/ffprobe: a copy bundled in pipeline/tools (Macs without Homebrew), then Homebrew, then the system.
studio_config.set_process_value("PATH", os.pathsep.join(([os.path.join(ROOT, "tools")] if sys.platform == "darwin" else []) +
                                                        [studio_config.get("PATH", ""), "/opt/homebrew/bin", "/usr/local/bin"]))
PROJ = os.path.join(ROOT, "projects")
TPL = os.path.join(ROOT, "templates")
PHASES = ["intent", "source", "structure", "continuity", "plan", "produce", "edit", "release", "learn"]
REQ = ["time", "beat", "tier", "framing", "composition", "camera", "subject_action", "emotion", "set", "transition_out"]


# ---------------------------------------------------------------- parse cache (perf pass 2026-11-29)
# Studio asked for the same files dozens of times per request (prompts.yaml 21 times per /api/state). A file is parsed
# once per version: the key is its size, mtime, ctime (ns) and inode, taken before the read, so any write gives a new key.
# Callers get a deep copy and may change it freely. Writes never go through here.
_PARSED = {}
_PARSED_MAX = 6000   # was 600: a project with 800+ task files made a full scan evict every entry, so nothing was ever a hit (2026-12-08)
_PARSED_LOCK = __import__("threading").Lock()


def _parsed(path, parse, copy_):
    st = os.stat(path)                       # a missing file raises, as open() did
    key = (st.st_size, st.st_mtime_ns, st.st_ctime_ns, st.st_ino)   # ctime: a restore that sets an old mtime still counts
    hit = _PARSED.get(path)
    if hit is not None and hit[0] == key:
        return copy_(hit[1])
    v = parse(path)
    with _PARSED_LOCK:
        if len(_PARSED) >= _PARSED_MAX:
            _PARSED.pop(next(iter(_PARSED)), None)
        _PARSED[path] = (key, v)
    return copy_(v)


_YLOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)   # C parser when PyYAML has it: same result, much faster


def _yparse(path):
    # Dec 16: the cache holds the parsed file pickled. Unpickling hands each caller a fresh copy several times faster
    # than copy.deepcopy, which had become the cost of a page load (1,800 copies, about a second on a large project).
    with open(path, encoding="utf-8") as fh:
        return pickle.dumps(yaml.load(fh, Loader=_YLOADER), pickle.HIGHEST_PROTOCOL)


def yload(path):
    """yaml.safe_load(open(path)) with the parse cache: same result, a fresh copy each call."""
    return _parsed(path, _yparse, pickle.loads)


def _cparse(path):
    with open(path, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def read_csv(path):
    """list(csv.DictReader(open(path))) with the parse cache: a fresh list of fresh rows each call."""
    return _parsed(path, _cparse, lambda rows: [dict(r) for r in rows])


def load(pid):
    d = os.path.join(PROJ, pid)
    if not os.path.isdir(d):
        sys.exit(f"no project {pid} in {PROJ}")
    y = lambda f: (yload(os.path.join(d, f)) or {}) if os.path.exists(os.path.join(d, f)) else {}
    p = y("project.yaml")
    pr = p.get("project", {})
    versions = pr.get("versions") or []
    av = pr.get("active_version") or (versions[0]["id"] if versions else None)
    vinfo = next((v for v in versions if v.get("id") == av), {}) if av else {}
    p["_version"] = av
    p["_aspect"] = vinfo.get("aspect_ratio") or pr.get("aspect_ratio", "9:16")
    p["_resolution"] = vinfo.get("resolution") or pr.get("resolution", [1080, 1920])
    shots = (y("shots.yaml").get("shots") or [])
    shots = [s for s in shots if s and s.get("id")]
    if av:  # per-version overrides: shots[].versions.<id> {framing, composition, camera_setup, ...}
        for s_ in shots:
            ov = (s_.get("versions") or {}).get(av)
            if ov:
                s_.update(ov)
    rv = y("review.yaml")  # written by `lgc.py ui`: {<version or _>: {<shot>: {keeper_still, keeper_clip, status, review_note}}}
    for s_ in shots:
        ov = (rv.get(av or "_") or {}).get(s_["id"])
        if ov:
            s_.update(ov)
    ef = f"edit.{av}.yaml" if av and os.path.exists(os.path.join(d, f"edit.{av}.yaml")) else "edit.yaml"
    p["_edit_file"] = ef
    edit = y(ef).get("edit") or {}
    takes = []
    tp = os.path.join(d, "takes.csv")
    if os.path.exists(tp):
        takes = read_csv(tp)
    cands = p.get("project", {}).get("media_root") or d
    if not isinstance(cands, list):
        cands = [cands]
    cands = [c if os.path.isabs(os.path.expanduser(c)) else os.path.normpath(os.path.join(d, c)) for c in cands]
    cands = [os.path.expanduser(c) for c in cands]
    media = next((c for c in cands if os.path.isdir(c)), cands[0])
    p["_media"] = media
    # shared assets (masters, reference images) stay in media/stills; per-version frames, clips, renders and qc go in media/<version>/
    vroot = os.path.join(media, av) if av else media
    p["_vroot"] = vroot
    p["_stills_v"] = os.path.join(vroot, "stills")
    p["_clips"] = os.path.join(vroot if av else media, pr.get("clips_dir", "clips"))
    for shot in shots:
        for field, kind in (("keeper_still", "start"), ("end_frame_file", "end")):
            name, digest = shot.get(field), shot.get(f"{kind}_image_sha1")
            if not name or not digest:
                continue
            roots = (p["_stills_v"], os.path.join(media, "stills"), p["_clips"], d, media)
            candidate = next((os.path.join(root, name) for root in roots if os.path.isfile(os.path.join(root, name))), None)
            try:
                still_current = candidate is not None and _sha1(candidate) == digest
            except OSError:
                still_current = False
            if not still_current:
                shot.pop(field, None)
                shot.setdefault("stale_frame_approvals", []).append(kind)
                if kind == "start" and shot.get("status") in ("stills_approved", "motion_ready"):
                    shot["status"] = "stills_ready"
    p["_dir"], p["_shots"] = d, shots          # for progress() / phase_of(p): stages derived from the files
    return d, p, shots, edit, takes, media


def is_mv(p):
    """The song map (song.lines, beat grid, `beats`) belongs to the music_video module only."""
    pr = p.get("project", {})
    return pr.get("format") == "music_video" or "music_video" in (pr.get("modules") or [])


def production_prerequisite(d, p, shots):
    """Known upstream failures that prevent accepting footage or a finished cut."""
    import blocking
    import geography
    import story_review

    story = story_review.blocker(d, p)
    if story:
        return story.replace("Video generation paused. ", "", 1)
    if geography.required(p):
        try:
            scenes = blocking.load_scenes(d)
            problems = geography.lint(scenes, shots)
        except Exception:
            return "The room and connection check failed to run. Check the scene plan."
        if problems:
            location, problem = problems[0]
            return f"Fix the scene plan before approval. {location}: {problem}"
        flags = _flag_list(d, p, shots)
        if flags is None:
            return "The blocking check failed to run. Check the scene plan."
        if flags:
            affected, finding = flags[0]
            return f"{', '.join(affected)}: {finding}"
        for shot in shots:
            if shot.get("status") == "cut":
                continue
            try:
                _imgs().room_reference(d, p, p["_media"], shot, shots, "start", editing=True)
            except geography.RoomMasterError as error:
                return str(error)
            except (OSError, ValueError, yaml.YAMLError):
                return "The room master check failed to run. Check the scene plan."
    stale = next((shot for shot in shots if shot.get("status") != "cut" and shot.get("stale_frame_approvals")), None)
    return f"{stale['id']} has a replacement frame that needs review." if stale else ""


def spend(takes, tests=False):
    """Production spend. Takes with type 'test' (style/model tests) are tracked separately and never count toward the cap."""
    tot = 0.0
    for t in takes:
        if (t.get("type") == "test") != tests:
            continue
        try:
            tot += float(t.get("cost_usd") or 0)
        except ValueError:
            pass
    return tot


def phase_of(p):
    """The current stage, derived from evidence in the files (progress()); a gate clicked done or waived still counts.
    A bare dict without the loaded project falls back to the clicked gates only."""
    if p.get("_dir"):
        return progress(p)["phase"]
    g = p.get("gates", {})
    for ph in PHASES:
        if g.get(ph, "open") not in ("done", "waived"):
            return ph
    return "done"


# ---------------------------------------------------------------- derived progress (truth fixes, 2026-11-26)
# Each stage's state comes from evidence in the files; gates in project.yaml are never written here. A gate Grace
# clicked (done or waived) still counts. With no evidence a stage is "unknown" (neutral dot), never guessed.
VIDX = (".mp4", ".mov", ".m4v", ".webm")
IMGX = (".png", ".jpg", ".jpeg", ".webp")
_PROGRESS = {}          # (project dir, version, mtimes of the evidence files) -> result; cheap to check, so polls stay light
_STORY_RX = re.compile(r"(story|beat|plan|treatment|outline)", re.I)
_NOT_STORY = ("blocking-report", "stills-check", "card-check", "chatgpt-kit", "casting", "scene-sheet")


def _ls(path, exts=None):
    try:
        fs = [f for f in os.listdir(path) if not f.startswith(".")]
    except (OSError, TypeError):
        return []
    return [f for f in fs if not exts or f.lower().endswith(exts)]


def question_text(q):
    """Open questions may be plain strings or {q, blocks}."""
    if isinstance(q, dict):
        return str(q.get("q") or q.get("text") or q.get("question") or "")
    return str(q or "")


def questions(p):
    """Open questions as [{q, blocks}]. `blocks:` (optional) lists shot ids or step kinds (stills, clips, masters,
    blocking, edit, release) that must wait for the answer; without it a question blocks nothing but is shown."""
    out = []
    for x in p.get("open_questions") or []:
        t = question_text(x).strip()
        if not t:
            continue
        b = x.get("blocks") if isinstance(x, dict) else None
        if isinstance(b, str):
            b = [b]
        out.append({"q": t, "blocks": [str(i) for i in (b or [])]})
    return out


def answered_questions(p):
    """answered_questions as [{q, a, date}]; old entries are plain strings (question and answer in one line)."""
    out = []
    for x in p.get("answered_questions") or []:
        if isinstance(x, dict):
            out.append({"q": question_text(x), "a": str(x.get("a") or x.get("answer") or ""), "date": str(x.get("date") or "")})
        elif x:
            out.append({"q": str(x), "a": "", "date": ""})
    return out


def cap_of(p):
    """The budget cap in USD, or None for a free project: a cap of 0 or null means no paid spend planned, never STOP."""
    c = p.get("project", {}).get("budget_cap_usd")
    try:
        c = float(c) if c is not None else None
    except (TypeError, ValueError):
        return None
    return c if c and c > 0 else None


def video_models(p):
    """Models whose rates the header uses: project.video_model (one id or a list), else models.yaml `current_video`."""
    m = p.get("project", {}).get("video_model")
    if not m:
        f = os.path.join(ROOT, "rules", "models.yaml")
        m = ((yload(f) or {}).get("current_video") if os.path.exists(f) else None)
    if isinstance(m, str):
        m = [m]
    return [str(x) for x in (m or [])]


# The old shots template comment suggested "wan3 (...) | kling4 (...)", so planners wrote one of these on every shot at
# creation (jiuweihu3: kling4 on all 10). They are template defaults, not choices: in a project that sets
# project.video_model, a shot model equal to one of them is treated as unset unless the shot also has `model_by:`
# (who chose it, set by a person or seat after creation). Old projects with no video_model keep their shot models.
TEMPLATE_SHOT_MODELS = ("wan3", "kling4")
_MODELS_Y = {}


def models_yaml():
    """rules/models.yaml, cached per mtime."""
    f = os.path.join(ROOT, "rules", "models.yaml")
    try:
        mt = os.path.getmtime(f)
    except OSError:
        return {}
    if _MODELS_Y.get("mt") != mt:
        _MODELS_Y.update(mt=mt, y=yload(f) or {})
    return _MODELS_Y["y"]


def resolve_model(p, s):
    """The video model for one shot, and where it came from -> (model, source). Order: the shot's own model when a
    person or seat chose it (source "shot"), else project.video_model ("project"), else models.yaml current_video[0]
    ("studio"). A shot model equal to a template default (TEMPLATE_SHOT_MODELS) with no `model_by` counts as unset when
    the project sets video_model. Used by `lgc.py video`, Studio's cards, drawer and Make clip dialog, and the lessons."""
    pm = (p.get("project") or {}).get("video_model")
    pm = [pm] if isinstance(pm, str) else [str(x) for x in (pm or [])]
    s = s or {}
    sm = str(s.get("model") or "").strip()
    if sm and (s.get("model_by") or not pm or sm not in TEMPLATE_SHOT_MODELS):
        return sm, "shot"
    if pm:
        return pm[0], "project"
    cur = models_yaml().get("current_video") or []
    cur = [cur] if isinstance(cur, str) else cur
    return (str(cur[0]), "studio") if cur else ("wan3", "fallback")


def has_motion_prompt(s):
    """True when the shot's video prompt was written (motion_prompt). Without it the clip would send the fallback
    action line (subject_action), so NEXT asks the Seedance engineer first and the drawer asks for an extra confirm."""
    return bool(str((s or {}).get("motion_prompt") or "").strip())


def buys(p, takes):
    """What the rest of the budget buys, as [{model, seconds, rate}], only for the models in use and only where
    rules/models.yaml has a USD per second rate (720p). Free projects, unknown models and missing rates: []."""
    cap = cap_of(p)
    f = os.path.join(ROOT, "rules", "models.yaml")
    if cap is None or not os.path.exists(f):
        return []
    V = (yload(f) or {}).get("video") or {}
    left = cap - spend(takes)
    out = []
    for k in video_models(p):
        r = ((V.get(k) or {}).get("usd_per_sec") or {}).get("720p")
        try:
            r = float(r)
        except (TypeError, ValueError):
            continue
        if r > 0 and left > 0:
            out.append({"model": k, "seconds": int(round(left / r)), "rate": r})
    return out


def _check_order(f):
    """Stills-check files in the order they were written, from the name (stills-check-<day>.md, then -2, -3 ...), never
    from the file date: a copy or a test run touches file dates (2026-11-28)."""
    m = re.match(r"stills-check-(\d{4}-\d{2}-\d{2})(?:-(\d+))?\.md$", f)
    return (m.group(1), int(m.group(2) or 1), f) if m else ("", 0, f)


_RANK = {"KEEP": 0, "FIX": 1, "REDO": 2}


def stills_verdicts(d, shots=None, dirs=None):
    """Verdicts from structure/stills-check*.md tables (rows "| S03 | start gpt2 | ... | **FIX** |").
    A shot's verdict comes from the rows for its CURRENT stills (current_stills: the approved one, else the newest
    candidate that is not rejected), in the newest check file that has such a row; rows for rejected or superseded
    stills never drive it (2026-11-28: jiuweihu4 S02 had "start gpt2 FIX" and "start gpt1 REDO" for the dropped gpt1,
    and the last row won). A row that names no version counts as current. Several current rows: the worst verdict;
    by_kind says start and end apart. Files are ordered by name, never by file date.
    shots: the shots (with keeper_still and end_frame_file merged), for the approved stills; dirs: still folders
    (default media/stills). -> {shot: {verdict, file, mtime, dir, shot, day, versions, manifest, still, by_kind}};
    versions: every version the shot's rows in that file name (what the check saw), per kind."""
    sd = os.path.join(d, "structure")
    fs = sorted((f for f in _ls(sd, (".md",)) if f.startswith("stills-check")), key=_check_order)
    rx = re.compile(r"^\|\s*([A-Z]+\d+(?:-\d+)?[a-z]?)\s*\|\s*([^|]*?)\s*\|.*\|\s*\**\s*(KEEP|FIX|REDO)\s*\**\s*\|$")
    per = []                                   # [(file, rows {sid: [(still cell, verdict)]}, manifest, day, mtime)]
    for f in fs:
        fp = os.path.join(sd, f)
        rows = {}
        for line in open(fp, encoding="utf-8"):
            m = rx.match(line.strip())
            if m:
                rows.setdefault(m.group(1), []).append((m.group(2), m.group(3)))
        man = None
        mf = os.path.join(sd, f[:-3] + ".stills.json")
        if os.path.exists(mf):
            try:
                man = json.load(open(mf, encoding="utf-8")) or {}
            except (OSError, ValueError):
                man = None
        per.append((f, rows, man, (re.findall(r"\d{4}-\d{2}-\d{2}", f) or [""])[-1], os.path.getmtime(fp)))
    by_id = {s.get("id"): s for s in (shots or []) if isinstance(s, dict)}
    dirs = [x for x in (dirs or [os.path.join(d, "media", "stills")]) if x]
    rej = rejected_names(d)
    out = {}
    for sid in dict.fromkeys(sid for _, rows, *_ in per for sid in rows):
        cur = current_stills(by_id.get(sid) or {"id": sid}, _shot_files(dirs, sid, IMGX), rej, d)
        tags = {still_tag(n) for n in cur.values() if n}
        for f, rows, man, day, mt in reversed(per):
            rr = rows.get(sid)
            if not rr:
                continue
            live, bk = [], {}
            for still, vd in rr:
                ok, hit = row_is_current(still, tags)
                if not ok:
                    continue                           # a row for a rejected or superseded still
                live.append((still, vd))
                for k in (hit or ["start"]):
                    k = k or "start"
                    if _RANK[vd] >= _RANK.get(bk.get(k), -1):
                        bk[k] = vd
            if not live:
                continue
            vers = {"start": set(), "end": set(), "any": set()}
            for still, _ in rr:
                for k, tg in _named_versions(still).items():
                    vers[k] |= tg
            out[sid] = {"verdict": max((v for _, v in live), key=_RANK.get), "file": "structure/" + f, "mtime": mt, "dir": d,
                        "shot": sid, "day": day, "versions": vers, "manifest": man, "still": " · ".join(s for s, _ in live),
                        "by_kind": bk, "current": cur, "judged_current": True}
            break
        if sid not in out:
            # no check judged the shot's current stills: the newest check that has rows for it still says what it saw
            # (its stills are older than the current one, so newer_than_check sends the current one to a check)
            f, rows, man, day, mt = next(x for x in reversed(per) if x[1].get(sid))
            rr = rows[sid]
            vers = {"start": set(), "end": set(), "any": set()}
            for still, _ in rr:
                for k, tg in _named_versions(still).items():
                    vers[k] |= tg
            out[sid] = {"verdict": max((v for _, v in rr), key=_RANK.get), "file": "structure/" + f, "mtime": mt, "dir": d, "shot": sid,
                        "day": day, "versions": vers, "manifest": man, "still": " · ".join(s for s, _ in rr), "by_kind": {}, "current": cur,
                        "judged_current": False}
    return out


def row_is_current(still, tags):
    """Does a stills-check row (its Still cell, e.g. "start gpt2, end gpt1") judge one of the shot's current stills?
    tags: {(kind, version)} of the current stills (still_tag). A row that names no version counts as current.
    -> (bool, [kinds it judges])"""
    nv = _named_versions(still)
    named = {(k, tg) for k in ("start", "end") for tg in nv[k]} | {("any", tg) for tg in nv["any"]}
    if not named:
        return True, [k for k, _ in tags]
    hit = [k for k, tg in tags if (k, tg) in named or ("any", tg) in named]
    return bool(hit), hit


def current_stills(s, files, rejected=(), d=None):
    """The stills a shot is on now, per kind: {"start": name, "end": name}. The approved one (keeper_still,
    end_frame_file) when set, else the newest candidate of that kind that is not rejected: the newest row in takes.csv,
    or a higher version of that still's family (gpt9 over gpt2) even if it is not logged yet. Never by file date."""
    order = _takes_order(d) if d else {}
    out = {}
    for kind, field in (("start", "keeper_still"), ("end", "end_frame_file")):
        if s.get(field):
            out[kind] = os.path.basename(str(s[field]))
            continue
        c = [os.path.basename(f) for f in files if os.path.basename(f) not in rejected and still_tag(f)[0] in (kind, None if kind == "start" else "~")]
        if not c:
            out[kind] = None
            continue
        def ver(n):
            m = _TAG_RX.match(still_tag(n)[1] or "")
            return (m.group(1), int(m.group(2))) if m and m.group(2) else (None, 0)
        # the newest still logged in takes.csv (stills are logged as they come in) ...
        best = max(c, key=lambda n: (order.get(n, -1), ver(n)[1], n))
        fam = ver(best)[0]
        if fam:            # ... or a higher version of its family (gpt9 over gpt2), logged or not
            best = max([n for n in c if ver(n)[0] == fam], key=lambda n: (ver(n)[1], order.get(n, -1), n))
        out[kind] = best
    if out.get("start") and out.get("start") == out.get("end"):
        out["end"] = None
    return out


_TAKES_ORDER = {}


def _takes_order(d):
    """{still name: its last row number in takes.csv} (rows are appended as stills come in)."""
    f = os.path.join(d, "takes.csv")
    try:
        st = os.stat(f)
    except OSError:
        return {}
    k = (st.st_size, st.st_mtime_ns)
    if _TAKES_ORDER.get(f, (None,))[0] != k:
        o = {}
        try:
            for i, r in enumerate(csv.DictReader(open(f, encoding="utf-8"))):
                n = os.path.basename(r.get("file") or "")
                if n:
                    o[n] = i
        except Exception:
            o = {}
        _TAKES_ORDER[f] = (k, o)
    return _TAKES_ORDER[f][1]


_TAG_RX = re.compile(r"^([a-z]+)(\d*)$")


def still_tag(name):
    """A still's kind and version from its name: S04_start_gpt3.png -> ("start", "gpt3"); S01_start.png -> ("start", "");
    S02_end_b.png -> ("end", "b"); a still made from another keeps the whole tail: S01_start_gpt1_fix_c1.png -> ("start",
    "gpt1_fix_c1"); a name with neither start nor end -> (None, the last part)."""
    b = os.path.splitext(os.path.basename(str(name)))[0]
    m = re.search(r"_(start|end)(?:_([A-Za-z0-9_\-]+))?$", b, re.I)
    if m:
        return m.group(1).lower(), re.sub(r"[\-]+", "_", (m.group(2) or "").lower())
    parts = re.split(r"[_.\-]", b)
    return None, (parts[-1].lower() if len(parts) > 1 else "")


_VER_RX = re.compile(r"\b(?:((?i:start|end))\s+)?([a-z]+\d+(?:[\s_]+(?:fix|redo|c\d+|[a-z]+\d+)\b)*)")   # versions are lower case (gpt2); S09 is a shot


def _named_versions(still):
    """What a stills-check row's Still column names: "start gpt2, end gpt1", "start gpt2 (end gpt1 KEEP)", "gpt1",
    "start gpt1 fix c1", "S04_start_gpt2.png" -> {"start": {...}, "end": {...}, "any": {...}} (any: a version with no
    kind, e.g. "gpt1"). Versions are written the way still_tag writes them ("gpt1_fix_c1")."""
    out = {"start": set(), "end": set(), "any": set()}
    s = str(still or "")
    rxf = r"[A-Z]+\d+(?:-\d+)?[a-z]?_[\w\-]+\.(?:png|jpe?g|webp)"
    for fn in re.findall(rxf, s, re.I):
        k, tg = still_tag(fn)
        if tg:
            out[k or "any"].add(tg)
    s2 = re.sub(rxf, " ", s, flags=re.I)
    for m in _VER_RX.finditer(s2):
        out[(m.group(1) or "any").lower()].add(re.sub(r"[\s_]+", "_", m.group(2).lower()))
    return out


@functools.lru_cache(maxsize=4096)
def _content_sha(path, version):
    import hashlib

    h = hashlib.sha1()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _sha1(f):
    """Retain content digests for recent file versions, including in-place edits."""
    st = os.stat(f)
    return _content_sha(f, (st.st_size, st.st_mtime_ns, st.st_ctime_ns, st.st_ino))


_TAKES_DAYS = {}


def _takes_days(d):
    """{still name: the latest day takes.csv logged it} for a project, cached by the file's size and date."""
    f = os.path.join(d, "takes.csv")
    try:
        st = os.stat(f)
    except OSError:
        return {}
    k = (f, st.st_size, st.st_mtime_ns)
    if _TAKES_DAYS.get(f, (None,))[0] != k:
        days = {}
        try:
            for r in csv.DictReader(open(f, encoding="utf-8")):
                n = os.path.basename(r.get("file") or "")
                if n and re.match(r"\d{4}-\d{2}-\d{2}$", str(r.get("date") or "")):
                    days[n] = max(days.get(n, ""), r["date"])
        except Exception:
            days = {}
        _TAKES_DAYS[f] = (k, days)
    return _TAKES_DAYS[f][1]


def newer_than_check(v, f):
    """True when still f came in after the stills check v (one verdict from stills_verdicts), so the check does not cover
    it. Never from the file date (2026-11-28: test runs touched jiuweihu4's real stills and every shot said "a newer
    still came in after the check"). 1. The check's manifest: a listed still is newer only if the picture changed
    (sha1). 2. Otherwise (no manifest, or a still it does not list): the versions the shot's rows name, per kind; named or superseded (same family, lower
    number than a named one) is covered, anything else is newer. 3. The rows name no version for that kind: newer only
    when takes.csv logs the still on a day after the check's day (a same-day still counts as covered)."""
    if not v:
        return True
    name = os.path.basename(f)
    man = v.get("manifest")
    if isinstance(man, dict) and isinstance(man.get(name), dict):
        try:
            return _sha1(f) != man[name].get("sha1")
        except OSError:
            return False
    kind, tag = still_tag(name)
    vers = v.get("versions") or {}
    named = set(vers.get(kind or "any") or set()) | set(vers.get("any") or set())
    if named:
        if tag in named or any(n.startswith(tag + "_") for n in named if tag):
            return False                               # named, or the source of a still made from it (gpt2 -> gpt2_fix_c1)
        m = _TAG_RX.match(tag or "")
        if m and m.group(2):
            fam, n = m.group(1), int(m.group(2))
            lower = [int(x.group(2)) for x in map(_TAG_RX.match, named) if x and x.group(1) == fam and x.group(2)]
            if lower and n < max(lower):
                return False
        return True
    day = _takes_days(v.get("dir") or "").get(name)
    return bool(day and v.get("day") and day > v["day"])


def _shot_files(dirs, sid, exts):
    rx = re.compile(r"^" + re.escape(sid) + r"[_.\-]", re.I)
    out = []
    for dd in dict.fromkeys(x for x in dirs if x):
        for f in _ls(dd, exts):
            if rx.match(f):
                out.append(os.path.join(dd, f))
    return out


def _end_still_named(s):
    """The shot's end_frame text names an end still (e.g. "S04_end.png: ..."); "none: CUT" and plain prose do not."""
    return bool(re.search(r"\b" + re.escape(s["id"]) + r"_end\.(png|jpe?g|webp)\b", str(s.get("end_frame") or ""), re.I))


def end_needed(s):
    """The plan wants an end still: end_frame names one (S04_end.png: ...) or describes one; "none: ..." or empty does not."""
    if _end_still_named(s):
        return True
    t = str(s.get("end_frame") or "").strip()
    return bool(t) and not re.match(r"none\b", t, re.I)


def chain_from(s, shots=()):
    """A shot whose start_frame begins with "chain:" starts from the last frame of another shot's kept clip, so it never
    gets a start still of its own. -> that shot's id (the first shot id named in the text, else the shot before it in
    shots.yaml), "" when none can be found, None when the shot is not chained."""
    t = str(s.get("start_frame") or "").strip()
    if not re.match(r"chain\s*:", t, re.I):
        return None
    ids = [x.get("id") for x in shots if x.get("id")]
    for m in re.findall(r"\b[A-Z]+\d+(?:-\d+)?[a-z]?\b", t):
        if m in ids and m != s.get("id"):
            return m
    if s.get("id") in ids:
        i = ids.index(s["id"])
        return ids[i - 1] if i > 0 else ""
    return ""


def end_from(s, shots=()):
    """A chained shot whose end_frame says its end still is made from another shot's end still ("S11_end.png: made from
    the S09 end still ...", "made from S09 approved end still") -> that shot's id. None when the shot is not chained or
    its end_frame says no such thing (then its end still is made from its own approved start, as for any shot)."""
    if chain_from(s, shots) is None:
        return None
    ids = {x.get("id") for x in shots if x.get("id")}
    rx = r"\bfrom\s+(?:the\s+)?(?:approved\s+)?([A-Z]+\d+(?:-\d+)?[a-z]?)(?:'s)?(?:\s+approved)?(?:\s+|_)end\b"
    for m in re.finditer(rx, str(s.get("end_frame") or "")):
        if m.group(1) in ids and m.group(1) != s.get("id"):
            return m.group(1)
    return None


def chain_end_state(s, shots, files, v=None, rejected=()):
    """What the end still of a chained shot needs, when end_frame names it and says it is made from another shot's end
    still (end_from), whether or not the chained start is approved yet. -> (state, live end stills) where state is
    "make" (no end still yet, or only ones older than a FIX/REDO stills-check verdict), "check" (one no current stills
    check covers), "pick" (covered: Grace picks it) or None (not such a shot, or its end still is approved)."""
    if not _end_still_named(s) or s.get("end_frame_file") or not end_from(s, shots):
        return None, []
    ends = [f for f in files if re.search(r"_end[_.\-]", os.path.basename(f), re.I) and os.path.basename(f) not in rejected]
    if v and v.get("verdict") in ("FIX", "REDO"):
        ends = [f for f in ends if os.path.exists(f) and newer_than_check(v, f)]
    if not ends:
        return "make", []
    return ("pick" if check_covers(v, ends) else "check"), ends


def rejected_names(d):
    """Base names of the takes marked keeper=no in takes.csv (rejected stills and clips)."""
    f = os.path.join(d, "takes.csv")
    if not os.path.exists(f):
        return set()
    try:
        return {os.path.basename(r.get("file") or "") for r in csv.DictReader(open(f, encoding="utf-8"))
                if (r.get("keeper") or "").strip().lower() == "no"}
    except Exception:
        return set()


def stills_to_check(s, files, rejected=()):
    """The stills a stills check must cover for a shot: not rejected; end stills only when the plan has an end."""
    need_end = end_needed(s)
    out = [f for f in files if os.path.basename(f) not in rejected
           and (need_end or not re.search(r"_end[_.\-]", os.path.basename(f), re.I))]
    # Dec 7, 罗真与杨也 S09/S10: stills made before the shot's decision are for a shot that no longer exists; when newer
    # ones exist, only those are checked (the old ones stay on disk and under Other versions)
    try:
        t = datetime.datetime.fromisoformat(str(s.get("decision_at"))).timestamp() if s.get("decision_at") else None
    except ValueError:
        t = None
    newer = [f for f in out if t and os.path.exists(f) and os.path.getmtime(f) >= t]
    return newer if newer else out


def check_covers(v, files):
    """A stills-check verdict covers a shot's stills when it exists and no still (start or end) came in after it."""
    return bool(v) and not any(newer_than_check(v, f) for f in files if os.path.exists(f))


def _flag_list(d, p, shots):
    """Blocking flags that still need a fix: the blocking check, minus warnings ("fine if intended") and flags a shot
    accepts with `flags_ok: true` or `flags_ok: [L011, ...]` (any listed word found in the flag)."""
    try:
        import blocking as B
        scenes = B.load_scenes(d, aspect=p["_aspect"] if p.get("_version") else None)
        if not scenes:
            return []
        names = {}
        for sc in scenes.values():
            names.update(sc.get("cast") or {})
        iss = B.check(scenes, shots, names)
    except Exception:
        return None
    by = {s["id"]: s for s in shots}
    out = []
    for i, m in iss:
        if "fine if intended" in str(m):
            continue
        ids = sorted(set(re.findall(r"[A-Z]+\d+(?:-\d+)?[a-z]?", str(i)))) or [str(i)]
        ok = True
        for sid in ids:
            fo = (by.get(sid) or {}).get("flags_ok")
            if not (fo is True or (isinstance(fo, list) and any(str(w) in str(m) for w in fo))):
                ok = False
        if not ok:
            out.append((ids, str(m)))
    return out


def _missing(p, s):
    """Shot-list fields a shot still lacks. Text-to-video projects (allow_text_to_video) need only time and what happens."""
    if p.get("project", {}).get("allow_text_to_video"):
        return [f for f in ("time",) if not s.get(f)] + ([] if (s.get("motion_prompt") or s.get("subject_action")) else ["motion_prompt"])
    # emotion: {} is a deliberate "no one performs in this shot" (empty shots, black cards, a cat alone);
    # only a missing key counts. Blocking already keys on a non-empty emotion the same way.
    return [f for f in REQ if not (f in s if f == "emotion" else s.get(f))]


def _evidence_key(d, p):
    paths = [os.path.join(d, f) for f in ("project.yaml", "shots.yaml", "review.yaml", "scenes.yaml", "groups.yaml", "takes.csv", "jobs.jsonl", "retro.md")]
    paths += [os.path.join(d, x) for x in ("source", "structure", "release", "masters", "media/qc")]
    media = p.get("_media") or d
    paths += [p.get("_stills_v") or "", os.path.join(media, "stills"), p.get("_clips") or "", os.path.join(p.get("_vroot") or media, "renders"),
              os.path.join(media, "renders")]
    sd = os.path.join(d, "structure")
    paths += [os.path.join(sd, f) for f in _ls(sd, (".md",)) if f.startswith("stills-check")]
    rv = _review(d).get(p.get("_version") or "_") or {}
    final = (rv.get("_cut") or {}).get("final")
    if isinstance(final, dict) and final.get("file"):
        paths += [os.path.join(p.get("_vroot") or media, "renders", os.path.basename(final["file"]))]
    k = []
    for x in paths:
        try:
            k.append(os.stat(x).st_mtime_ns)
        except OSError:
            k.append(0)
    return (d, p.get("_version"), tuple(k))


def release_platforms(p):
    release = p.get("release")
    platforms = release.get("platforms") if isinstance(release, dict) else None
    return [value for value in platforms if isinstance(value, str) and value.strip()] if isinstance(platforms, list) else []


def cut_release_ready(d, p, file):
    """Only the recorded, checked and approved render can be released."""
    import edit_review
    import videogen

    if not file:
        return False
    final = ((_review(d).get(p.get("_version") or "_") or {}).get("_cut") or {}).get("final") or {}
    if isinstance(final, dict) and final.get("file") == os.path.basename(file):
        override = final.get("override") or {}
        path = os.path.join(p.get("_vroot") or p.get("_media") or d, "renders", final["file"])
        try:
            if (override.get("reason") and (not os.path.isabs(file) or os.path.realpath(file) == os.path.realpath(path))
                    and override.get("sha1") == _sha1(path)):
                return True
        except OSError:
            return False
    try:
        jobs = videogen.read_jobs(d)
    except (OSError, ValueError):
        return False
    for job in reversed(jobs):
        if (job.get("kind") != "edit" or not job.get("export") or job.get("preview_only")
                or job.get("version") != p.get("_version")):
            continue
        for round_ in job.get("rounds") or []:
            path = round_.get("file")
            if round_.get("identity") and path and (path == file or os.path.basename(path) == file):
                return os.path.isfile(path) and edit_review.cut_gates(round_)["passed"]
    return False


def progress(p, shots=None, d=None):
    """Derived state of every stage, from files only. -> {gates: {g: {state, why, src}}, phase, done, total, line, ...}
    state: done | waived | active (partly there) | unknown (no evidence). src: files | clicked | none."""
    pr = p.get("project", {})
    d = d or p.get("_dir") or os.path.join(PROJ, pr.get("id", ""))
    shots = shots if shots is not None else (p.get("_shots") or [])
    key = (_evidence_key(d, p), tuple((s["id"], tuple(s.get("stale_frame_approvals") or []))
                                      for s in shots if s.get("stale_frame_approvals")))
    hit = _PROGRESS.get(key)
    if hit:
        return hit
    media = p.get("_media") or d
    rvv = _review(d).get(p.get("_version") or "_") or {}
    G = {}

    def put(g, st, why=""):
        G[g] = {"state": st, "why": why, "src": "files" if st != "unknown" else "none"}

    # intent: length, budget and (music video) rights route are set
    miss = [n for n, ok in (("target length", pr.get("target_seconds")), ("budget", "budget_cap_usd" in pr),
                            ("rights route", (not is_mv(p)) or (p.get("song") or {}).get("rights_route"))) if not ok]
    put("intent", "done" if not miss else "active" if len(miss) < 3 else "unknown", ("missing " + ", ".join(miss)) if miss else "length, budget and rights set")
    # source: music video = the section is set (or a song brief / beat grid); other formats = anything in source/
    src = _ls(os.path.join(d, "source"))
    if is_mv(p):
        sg = p.get("song") or {}
        if (sg.get("section_in") is not None and sg.get("section_out") is not None) or sg.get("section") or "song-brief.md" in src or sg.get("beat_grid"):
            put("source", "done", "song section set")
        elif sg.get("title"):
            put("source", "active", f"song {sg.get('title')}: section not set")
        else:
            put("source", "unknown")
    else:
        put("source", "done" if src else "unknown", f"{len(src)} file(s) in source/" if src else "")
    # structure: a story file (story, beats, plan, treatment, outline) and the story check
    story = [f"{sub}/{f}" for sub in ("source", "structure") for f in sorted(_ls(os.path.join(d, sub), (".md", ".txt", ".pdf", ".docx")))
             if _STORY_RX.search(f) and not any(n in f for n in _NOT_STORY) and f != "story-check.md"]
    checked = os.path.exists(os.path.join(d, "structure", "story-check.md"))
    if checked:
        put("structure", "done", "story check written")
    elif story:
        put("structure", "active", f"story in {story[0]}; story check not run")
    else:
        put("structure", "unknown")
    # continuity: masters approved
    ms = [m for m in (p.get("masters") or []) if isinstance(m, dict)]
    ok = [m for m in ms if m.get("approved")]
    if not ms or pr.get("allow_text_to_video"):
        put("continuity", "unknown")
    else:
        put("continuity", "done" if len(ok) == len(ms) else "active", f"masters {len(ok)}/{len(ms)} approved")
    # plan: shot list complete, blocking on shots with people, no unfixed blocking flags
    live = [s for s in shots if s.get("status") != "cut"]
    flags = []
    plan_check_failed = False
    if not live:
        put("plan", "unknown")
    else:
        missing = [(s["id"], _missing(p, s)) for s in live]
        missing = [(i, m) for i, m in missing if m]
        nb = [s["id"] for s in live if s.get("emotion") and not (s.get("scene") and s.get("camera_setup") and s.get("blocking"))]
        flags = _flag_list(d, p, live)
        why = []
        if flags is None:
            plan_check_failed = True
            flags = []
            why.append("the blocking check failed to run")
        try:
            import blocking as _B
            nomap = _B.coverage(d, live, media) if not (p.get("project") or {}).get("allow_text_to_video") else []
        except Exception:
            plan_check_failed = True
            nomap = []
            why.append("the blocking coverage check failed to run")
        if nomap:
            why.append(f"{len(nomap)} shot(s) have no blocking map ({nomap[0][0]}: {nomap[0][1]})")
        # Dec 7, 罗真与杨也: the cut went from an empty gallery to her at a painting to a different hall, and nothing in the plan said
        # which room each shot was in or how the camera got between them. The floor plan and every cut's connection are checked here.
        try:
            import geography as _G
            geo = _G.lint(_B.load_scenes(d), live) if _G.required(p) else []
        except Exception as exc:
            plan_check_failed = True
            geo = [("scene geography", f"the floor plan check could not run ({type(exc).__name__}); check the scene data")]
        if geo:
            why.append(f"{len(geo)} floor plan / connection problem(s) ({geo[0][0]}: {geo[0][1][:110]})")
        if missing:
            why.append(f"{len(missing)} shot(s) missing fields ({missing[0][0]} lacks {', '.join(missing[0][1][:3])})")
        if nb:
            why.append(f"no blocking on {', '.join(nb[:6])}")
        if flags:
            why.append(f"{len(flags)} blocking flag(s) on {', '.join(sorted({i for ids, _ in flags for i in ids}))}")
        put("plan", "active" if why else "done", "; ".join(why) if why else f"{len(live)} shots complete, blocking clean")
    # produce: approved start stills and kept clips per shot (a kept beat take covers its shots)
    t2v = bool(pr.get("allow_text_to_video"))
    gf = os.path.join(d, "groups.yaml")
    try:
        groups = ((yload(gf) or {}).get("groups") or []) if os.path.exists(gf) else []
    except Exception:
        groups = []
    beat_kept = set()
    for g in groups:
        if isinstance(g, dict) and (rvv.get(g.get("id")) or {}).get("keeper_clip"):
            beat_kept.update(g.get("shots") or [])
    sdirs = [p.get("_stills_v"), os.path.join(media, "stills")]
    approved = [s["id"] for s in live if s.get("keeper_still") or s.get("status") in ("stills_approved", "motion_ready", "keeper")]
    kept = [s["id"] for s in live if s.get("keeper_clip") or s.get("status") == "keeper" or s["id"] in beat_kept or edit_made(s)]
    if not live:
        put("produce", "unknown")
    else:
        any_media = any(_shot_files(sdirs, s["id"], IMGX) or _shot_files([p.get("_clips")], s["id"], VIDX) for s in live)
        line = (f"clips {len(kept)}/{len(live)} kept" if t2v else f"stills {len(approved)}/{len(live)} approved · clips {len(kept)}/{len(live)} kept")
        if len(kept) == len(live):
            put("produce", "done", line)
        elif approved or kept or any_media:
            put("produce", "active", line)
        else:
            put("produce", "unknown", line)
    # A render opens the edit stage. The locked render must pass its own review gates.
    rdirs = [os.path.join(p.get("_vroot") or media, "renders"), os.path.join(media, "renders")]
    renders = sorted({f for r in dict.fromkeys(rdirs) for f in _ls(r, VIDX)})
    final = (rvv.get("_cut") or {}).get("final")
    final_file = final.get("file") if isinstance(final, dict) else None
    release_ready = cut_release_ready(d, p, final_file)
    put("edit", "done" if release_ready else "active" if final or renders else "unknown",
        "Approved cut locked as final" if release_ready else "Review and approve the final render on the Cut tab"
        if final or renders else "")
    # release: a video in release/, a file named "posted", or release notes in project.yaml
    rel = _ls(os.path.join(d, "release"))
    rnote = p.get("release") if isinstance(p.get("release"), dict) else {}
    posted = [f for f in rel if f.lower().endswith(VIDX) or "posted" in f.lower()]
    if posted or rnote.get("posted") or rnote.get("url"):
        put("release", "done", f"posted: release/{posted[0]}" if posted else "posted (project.yaml release)")
    else:
        put("release", "unknown")
    # learn: a post log or retro (views after 24 h / 7 d, what worked)
    logs = [f for f in rel if re.search(r"(post-?log|results|views|retro)", f, re.I)]
    if os.path.exists(os.path.join(d, "retro.md")) or os.path.exists(os.path.join(d, "structure", "retro.md")) or logs or p.get("results") or p.get("post_log"):
        put("learn", "done", "post log or retro written")
    else:
        put("learn", "unknown")
    # a gate Grace clicked done or waived still counts
    clicked = p.get("gates") or {}
    for g in PHASES:
        c = clicked.get(g)
        if g == "plan" and c == "done" and plan_check_failed:
            continue
        if g != "edit" and c in ("done", "waived") and G[g]["state"] != "done":
            G[g] = {"state": c, "why": f"marked {c} in Studio" + (f" (files: {G[g]['why']})" if G[g]["why"] else ""), "src": "clicked"}
    last = -1
    for i, g in enumerate(PHASES):
        if G[g]["state"] != "unknown":
            last = i
    if last < 0:
        phase = PHASES[0]
    elif G[PHASES[last]]["state"] == "active":
        phase = PHASES[last]
    else:
        phase = PHASES[last + 1] if last + 1 < len(PHASES) else "done"
    done_n = sum(1 for g in PHASES if G[g]["state"] in ("done", "waived"))
    line = (G[phase]["why"] if phase in G else "") or ("all stages done" if phase == "done" else "")
    if phase in ("plan", "produce") and G["produce"]["why"] and G["produce"]["state"] != "unknown":
        line = G["produce"]["why"]
    res = {"gates": G, "phase": phase, "done": done_n, "total": len(PHASES), "line": line, "flags": flags,
           "approved": approved, "kept": kept, "groups": groups}
    if len(_PROGRESS) > 200:
        _PROGRESS.clear()
    _PROGRESS[key] = res
    return res


def _short(t, n=110):
    t = " ".join(str(t).split())
    return t if len(t) <= n else t[: n - 1].rstrip() + "…"


def _ids(xs, n=6):
    xs = list(xs)
    return ", ".join(xs[:n]) + (f" and {len(xs) - n} more" if len(xs) > n else "")


TASK_LABELS = {"develop_source": ("the source brief", "Story"), "design_structure": ("the structured script", "Story"),
               "build_bibles": ("the visual bibles", "Story"), "plan_shots": ("the shot and group plan", "Story"),
               "write_group_prompt": ("a video prompt", "Beats"), "review_video": ("a take review", "Beats"),
               "direct_group_prompt": ("a beat's creative direction", "Beats")}
PLURAL = {"write_group_prompt": "video prompts", "direct_group_prompt": "beats' creative directions", "review_video": "take reviews"}


def task_steps(d):
    """Studio assignments in flight (AGE-399): the latest state of each capability from tasks.jsonl, so NEXT says the same
    thing as the tab that shows the assignment. -> [{who, text, kind, shots, blocked}] running first, then approvals, then failures."""
    path = os.path.join(d, "tasks.jsonl")
    last, groups = {}, {}
    with contextlib.suppress(OSError):
        for line in open(path, encoding="utf-8"):
            with contextlib.suppress(ValueError):
                e = json.loads(line)
                if e.get("capability") and e.get("status"):
                    # per task for per-beat work (10 beats' prompts are 10 assignments); one line per project step otherwise,
                    # so an older superseded draft of an approved step is not shown
                    key = e["capability"]
                    if e["capability"] in PLURAL and e.get("task"):
                        if e["task"] not in groups:    # Dec 16: one read per task, not per event (1,630 reads on one page load)
                            tf = os.path.join(d, "tasks", e["task"], "task.yaml")
                            groups[e["task"]] = ((yload(tf) or {}).get("scope") or {}).get("group") if os.path.exists(tf) else None
                        grp = groups[e["task"]] or e["task"]
                        key = (e["capability"], str(grp))      # the latest assignment per beat
                    last[key] = e
    out = {"running": [], "needs_approval": [], "failed": []}
    seen, count = {}, {}
    for e in last.values():
        st = "running" if e["status"] in ("running", "prepared") else e["status"]
        count[(e["capability"], st)] = count.get((e["capability"], st), 0) + 1
        seen.setdefault((e["capability"], st), e)
    for (cap, st_), e in seen.items():
        n_ = count[(cap, st_)]
        label, tab = TASK_LABELS.get(cap, (cap.replace("_", " "), "Story"))
        if n_ > 1:
            label = f"{n_} {PLURAL.get(cap, label)}"
        st = e["status"]
        if st in ("running", "prepared"):
            out["running"].append({"who": "Studio", "text": f"Studio: working on {label} (results wait for you on the {tab} tab)", "kind": "task_running", "tab": tab.lower(), "shots": [], "blocked": False})
        elif cap == "review_video":
            continue                   # shown on the take, and Studio retries a failed one itself; the decision is keep or reject
        elif st == "needs_approval":
            out["needs_approval"].append({"who": "You", "text": f"You: review and approve {label} on the {tab} tab", "kind": "task_approval", "tab": tab.lower(), "shots": [], "blocked": False})
        elif st == "failed":
            why = {"timeout": "it ran out of time"}.get(str(e.get("detail") or ""), str(e.get("detail") or "it stopped"))
            out["failed"].append({"who": "You", "text": f"You: {label} did not finish ({why}); start it again on the {tab} tab", "kind": "task_failed", "tab": tab.lower(), "shots": [], "blocked": False})
    return out["needs_approval"] + out["failed"] + out["running"]


def has_edited_render(p, d):
    """True when the Cut tab has an edited film to review (same file names ui.edited_cuts reads)."""
    rdir = os.path.join(p.get("_vroot") or d, "renders")
    with contextlib.suppress(OSError):
        return any(re.match(r"montage-v\d+.*\.mp4$", f) or re.match(r".+-compile-edit-v\d+\.mp4$", f) for f in os.listdir(rdir))
    return False


def order_next(free, held, qline, limit=4):
    """Order of the NEXT list (AGE-400). The step that moves the project forward comes first. Open questions lead only
    when one of them is holding a step back (or nothing else can move); otherwise they follow the free steps, so a
    posting-only question never sits in front of production work. The question line is always kept within the limit."""
    limit = max(1, limit)
    if not qline:
        return (free + held)[:limit]
    if held or not free:
        return [qline] + (free + held)[:limit - 1]
    head = free[:max(1, limit - 1)]
    return head + [qline] + held[:max(0, limit - 1 - len(head))]


def next_steps(p, shots, takes, edit=None, limit=4, verdicts=None):
    """NEXT as a short list: the open questions as one line, then the next work steps by owner (You, ChatGPT, Claude,
    Studio). A question blocks only the steps its `blocks:` names. -> [{who, text, kind, shots, blocked}]"""
    pr = p.get("project", {})
    pid = pr.get("id", "")
    d = p.get("_dir") or os.path.join(PROJ, pid)
    P = progress(p, shots, d)
    G, phase = P["gates"], P["phase"]
    media = p.get("_media") or d
    Q = questions(p)
    blockers = {}
    for q in Q:
        for b in q["blocks"]:
            blockers.setdefault(b.strip().lower(), q["q"])
    steps = []

    def add(who, kind, ids, make, group):
        ids = list(ids)
        free_ids = [i for i in ids if i.lower() not in blockers]
        waits = [i for i in ids if i.lower() in blockers]
        blocked = bool(group in blockers or kind in blockers or (ids and not free_ids))
        text = make(free_ids if free_ids else ids)
        if blocked:
            text += " (waits for the answer to a question)"
        elif waits:
            text += f" ({_ids(waits)} wait{'s' if len(waits) == 1 else ''} for a question)"
        steps.append({"who": who, "text": f"{who}: {text}", "kind": kind, "shots": ids if blocked else free_ids, "blocked": blocked})

    live = [s for s in shots if s.get("status") != "cut"]
    cap = cap_of(p)
    if cap is not None and spend(takes) >= cap:
        steps.append({"who": "You", "text": f"You: STOP: spend ${spend(takes):.2f} has reached the ${cap:g} cap. Raise the cap, or finish with what is kept.",
                      "kind": "stop", "shots": [], "blocked": False})

    def g_intent():
        if G["intent"]["state"] != "done":
            add("You", "intent", [], lambda _: f"set the project basics ({G['intent']['why'] or 'length, budget, rights route'})", "intent")

    def g_source():
        if G["source"]["state"] in ("done", "waived"):
            return
        if is_mv(p):
            add("You", "source", [], lambda _: "pick the song and its section (in and out on the sound)", "source")
        else:
            add("Studio", "source", [], lambda _: "assign and approve the source brief on the Story tab", "source")

    def g_structure():
        if G["structure"]["state"] in ("done", "waived"):
            return
        if not os.path.isfile(os.path.join(d, "source", "source-brief.md")):
            add("Studio", "source_brief", [], lambda _: "review and approve the Showrunner's source brief on the Story tab", "structure")
        elif not os.path.isfile(os.path.join(d, "source", "script-spec.yaml")):
            add("Studio", "structure", [], lambda _: "assign the structured script to the Showrunner on the Story tab", "structure")
        elif G["structure"]["state"] == "active":
            add("Studio", "storycheck", [], lambda _: "run and resolve the story check on the Story tab", "structure")
        else:
            add("Studio", "structure", [], lambda _: "continue preproduction on the Story tab", "structure")

    def g_continuity():
        ms = [m for m in (p.get("masters") or []) if isinstance(m, dict)]
        un = [str(m.get("id")) for m in ms if not m.get("approved")]
        if G["continuity"]["state"] in ("done", "waived") or pr.get("allow_text_to_video"):
            return
        if not ms:
            add("Studio", "masters", [], lambda _: "assign and approve the visual bibles on the Story tab", "masters")
        elif un:
            add("You", "masters", [], lambda _: f"approve or fix masters: {_ids(un)} ({len(ms) - len(un)} of {len(ms)} approved)", "masters")

    def g_plan():
        if not live:
            if phase == "plan":
                add("Studio", "shotlist", [], lambda _: "assign and approve the shot and group plan on the Story tab", "blocking")
            return
        if G["plan"]["state"] in ("done", "waived"):
            return
        miss = [s["id"] for s in live if _missing(p, s)]
        nb = [s["id"] for s in live if s.get("emotion") and not (s.get("scene") and s.get("camera_setup") and s.get("blocking"))]
        fl = sorted({i for ids, _ in P["flags"] for i in ids})
        if miss:
            add("Claude", "shotlist", miss, lambda x: f"complete shots.yaml for {_ids(x)} (missing fields)", "blocking")
        if nb:
            add("Claude", "blocking", nb, lambda x: f"add scene, camera and blocking for {_ids(x)}", "blocking")
        if fl:
            add("Claude", "blocking", fl, lambda x: f"fix the blocking flag{'s' if len(x) > 1 else ''} on {_ids(x)}, or mark {'them' if len(x) > 1 else 'it'} ok (flags_ok)", "blocking")

    def g_produce():
        if not live or G["produce"]["state"] in ("done", "waived"):
            return
        import stillscheck

        t2v = bool(pr.get("allow_text_to_video"))
        exact_checks = stillscheck.image_checks(d) if not t2v else {}
        sdirs = [p.get("_stills_v"), os.path.join(media, "stills")]
        V = verdicts if verdicts is not None else (stills_verdicts(d, shots, sdirs) if not t2v else {})
        jobs = []
        jf = os.path.join(d, "jobs.jsonl")
        if os.path.exists(jf):
            for l in open(jf, encoding="utf-8"):
                try:
                    jobs.append(json.loads(l))
                except ValueError:
                    pass
        running = {j.get("shot") for j in jobs if j.get("state") == "submitted" and (j.get("version") or None) == (p.get("_version") or None)}
        in_group, anchors, gl = {}, {}, [g for g in P["groups"] if isinstance(g, dict) and g.get("id")]
        for g in gl:
            for sid in g.get("shots") or []:
                in_group[sid] = g["id"]
            if g.get("start") != "chain":
                anchors[anchor_id(g)] = g["id"]
        fix, make_start, make_end, review_, clips_make, clips_review, gen = [], [], [], [], [], [], []
        need_refs = [] if t2v else refs_needed(p, shots, d)    # stills without the people's references miss them (Dec 7)
        end_src = {}                               # chained shot -> the shot whose end still its end still is made from
        need_check, chain_ready, rej = [], [], rejected_names(d)   # stills no stills check covers yet (Claude first); chained starts whose clip is kept
        need_prompt = []                  # ready for a clip, but no video prompt written yet: the Seedance engineer goes first
        by_id = {s["id"]: s for s in live}
        beats_make, beats_review = [], []
        rvv = _review(d).get(p.get("_version") or "_") or {}
        for g in gl:                      # beats: one take per beat from its anchor's start still (or the previous take)
            if (rvv.get(g["id"]) or {}).get("keeper_clip") or g["id"] in running:
                continue
            if all(edit_made(by_id.get(i)) for i in (g.get("shots") or []) if i in by_id):
                continue
            if _shot_files([p.get("_clips")], g["id"], VIDX):
                beats_review.append(g["id"])
            elif g.get("start") == "chain" or (anchor_id(g) in P["approved"]) or t2v:
                lack = [i for i in (g.get("shots") or []) if i in by_id and not has_motion_prompt(by_id[i])]
                if lack and not str(g.get("prompt") or "").strip():
                    need_prompt += lack
                else:
                    beats_make.append(g["id"])
        for s in live:
            sid = s["id"]
            if sid in P["kept"] or edit_made(s):
                continue
            if sid in in_group and sid not in anchors:      # made as part of its beat's take: no own still or clip
                continue
            files = _shot_files(sdirs, sid, IMGX)
            starts = [f for f in files if not re.search(r"_end[_.\-]", os.path.basename(f), re.I)]
            ends = [f for f in files if re.search(r"_end[_.\-]", os.path.basename(f), re.I)]
            clips = _shot_files([p.get("_clips")], sid, VIDX)
            approved = sid in P["approved"]
            if sid in running or in_group.get(sid) in running:
                gen.append(sid)
                continue
            chain = chain_from(s, shots) if not t2v else None
            if chain is not None and not approved:     # starts from the previous shot's kept clip: no still to make or check
                pk = next((x for x in shots if x.get("id") == chain), {})
                if pk.get("keeper_clip"):
                    chain_ready.append(sid)
            elif not t2v and not approved and starts and (_before_refs(p, d, s, starts) or _before_decision(s, [f for f in starts if os.path.basename(f) not in rej])):
                make_start.append(sid)                 # every still predates the people's approved references or the decision: remake
            elif not t2v and not approved:
                v = V.get(sid)
                newer = [f for f in starts if v and newer_than_check(v, f)]
                if v and v["verdict"] in ("FIX", "REDO") and not newer:
                    fix.append((sid, v["verdict"]))
                elif starts:
                    candidates = after_refs(p, d, s, stills_to_check(s, files, rej))
                    results = [stillscheck.image_verdict(exact_checks, sid, path) for path in candidates]
                    if "KEEP" in results:
                        review_.append(sid)
                    if None in results:
                        need_check.append(sid)
                else:
                    make_start.append(sid)
            ce, chained_ends = chain_end_state(s, shots, files, V.get(sid), rej) if chain is not None else (None, [])
            if ce == "pick" and any(stillscheck.image_verdict(exact_checks, sid, path) is None for path in chained_ends):
                ce = "check"
            if ce == "make":                           # chained, end made from another shot's end still: asked for now
                make_end.append(sid)
                end_src[sid] = end_from(s, shots)
            elif ce == "check":
                need_check.append(sid)
            elif ce == "pick" and not approved:
                review_.append(sid)
            elif ce is None and not t2v and _end_still_named(s) and not s.get("end_frame_file") and not ends and (chain is None or approved):
                make_end.append(sid)
            if sid in in_group:
                continue
            if approved or t2v:
                if clips and not s.get("keeper_clip"):
                    clips_review.append(sid)
                elif not clips:
                    (clips_make if has_motion_prompt(s) else need_prompt).append(sid)
        if need_refs:
            add("You", "refs", [], lambda _: f"make and approve character references for {', '.join(need_refs)} (References tab); stills use them", "stills")
            fix, make_start, make_end = [], [], []
        if fix:
            vs = sorted({v for _, v in fix})
            add("ChatGPT", "stills_fix", [i for i, _ in fix], lambda x: f"fix {_ids(x)} (stills check {'/'.join(vs)})", "stills")
        if make_start or make_end:
            def mk(x, a=make_start, b=make_end, src=end_src):
                st = [i for i in a if i in x]
                en = [i for i in b if i in x]
                parts = []
                if st:
                    parts.append(f"{_ids(st)} start" if len(st) < 6 else f"start stills for {len(st)} shots")
                if en:
                    fr = []
                    for i in en:
                        if src.get(i):
                            ok = bool(next((y for y in shots if y.get("id") == src[i]), {}).get("end_frame_file"))
                            who = "" if len(en) == 1 else f"{i} "
                            fr.append(f"{who}made from {src[i]}'s approved end still" if ok else f"{who}made from {src[i]}'s end still, once that is approved")
                    parts.append(f"{_ids(en)} end" + (f" ({'; '.join(fr)})" if fr else ""))
                return "make stills: " + "; ".join(parts)
            add("ChatGPT", "stills_make", list(dict.fromkeys(make_start + make_end)), mk, "stills")
        if need_check:
            add("Claude", "stills_check", need_check, lambda x: f"stills check for {_ids(x)}", "stills")
        if review_:
            def rv(x, wait=need_check):
                now, later = [i for i in x if i not in wait], [i for i in x if i in wait]
                if not later:
                    return f"approve stills for {_ids(now)}"
                if not now:
                    return f"approve stills for {_ids(later)} after the stills check"
                return f"approve stills for {_ids(now)}; {_ids(later)} after the stills check"
            add("You", "stills_review", review_, rv, "stills")
        if chain_ready:
            add("You", "stills_review", chain_ready, lambda x: f"approve the start of {_ids(x)}: the last frame of the kept clip {'it chains' if len(x) == 1 else 'each chains'} from", "stills")
        if gen:
            steps.append({"who": "Studio", "text": f"Studio: {len(gen)} clip{'s' if len(gen) > 1 else ''} generating ({_ids(gen)})",
                          "kind": "clips_running", "shots": gen, "blocked": False})
        if clips_review:
            add("You", "clips_review", clips_review, lambda x: f"keep or reject clips for {_ids(x)}", "clips")
        if beats_review:
            add("You", "clips_review", beats_review, lambda x: f"keep or reject beat takes for {_ids(x)} (Beats tab)", "clips")
        need_prompt = list(dict.fromkeys(need_prompt))
        if need_prompt:
            add("Seedance engineer", "video_prompts", need_prompt,
                lambda x: f"write video prompts for {_ids(x)} ({len(x)} shot{'s' if len(x) > 1 else ''})", "prompts")
        if clips_make:
            add("Studio", "clips_make", clips_make, lambda x: f"make clips for {len(x)} shot{'s' if len(x) > 1 else ''} ({_ids(x, 4)}; you confirm the cost)", "clips")
        if beats_make:
            add("Studio", "clips_make", beats_make, lambda x: f"make beat takes for {_ids(x)} (Beats tab; you confirm the cost)", "clips")

    def g_edit():
        if G["edit"]["state"] == "active" and not has_edited_render(p, d):   # AGE-399: say what the Cut tab says when there is no cut yet
            import edit_model
            plan_path = os.path.join(edit_model.edit_dir(d, p.get("_version")), "plan.json")
            try:
                with open(plan_path, encoding="utf-8") as source:
                    plan = json.load(source)
            except (OSError, ValueError):
                plan = None
            approved = isinstance(plan, dict) and plan.get("status") == "approved"
            action = "build the approved cut" if approved else "create the edit plan"
            add("You", "edit", [], lambda _: f"{action} on the Cut tab", "edit")
        elif G["edit"]["state"] == "active":
            add("You", "edit", [], lambda _: "check the latest render’s gates on the Cut tab, approve it, then lock it as final", "edit")
        elif G["edit"]["state"] != "done":
            plan = os.path.join(PROJ, p.get("id", ""), "structure", "edit-plan.md")
            ptxt = open(plan, encoding="utf-8").read() if os.path.exists(plan) else ""
            if not ptxt:
                add("Editor", "edit", [], lambda _: "write the edit plan (structure/edit-plan.md, kb/craft/editing.md section 0) before any cut", "edit")
            elif not re.search(r"Approved by Grace:\s*(?!not yet)\S", ptxt):
                add("You", "edit", [], lambda _: "read and approve the edit plan (structure/edit-plan.md, last line)", "edit")
            else:
                add("You", "edit", [], lambda _: "build the cut on the Cut tab, save it as an mp4, then Lock as final", "edit")

    def g_release():
        if G["release"]["state"] not in ("done", "waived"):
            if G["edit"]["state"] != "done":
                g_edit()
                return
            destination = " and ".join(release_platforms(p)) or "your release platforms"
            add("You", "release", [], lambda _: f"post the approved cut to {destination} and put the posted mp4 in release/", "release")

    def g_learn():
        if G["learn"]["state"] not in ("done", "waived"):
            add("You", "learn", [], lambda _: "after 24 h and 7 d note views and what worked (release/post-log.md); Claude turns it into lessons", "learn")

    fn = {"intent": g_intent, "source": g_source, "structure": g_structure, "continuity": g_continuity, "plan": g_plan,
          "produce": g_produce, "edit": g_edit, "release": g_release, "learn": g_learn}
    if phase in PHASES:
        if PHASES.index(phase) <= PHASES.index("structure"):
            fn[phase]()
        else:
            early = PHASES.index(phase) <= PHASES.index("produce")     # after produce, open bits of earlier stages are history
            order = [phase] + (["produce"] if phase == "plan" else []) + [g for g in ("continuity", "plan") if early and G[g]["state"] == "active"]
            for g in dict.fromkeys(order):
                fn[g]()
    import character_bibles
    import fight_wiring

    if fight_wiring.enabled(p):
        kb = os.path.join(os.path.dirname(ROOT), "kb", "craft")
        new_refs = fight_wiring.references(kb)
        if new_refs:
            add("Claude", "fight_refs", [], lambda _: f"study {len(new_refs)} new fight reference clip(s) in the craft library", "plan")
        if phase in ("structure", "plan", "edit"):
            beats = fight_wiring.beat_map(d)
            if not any(row["phase"] == "击中" for row in beats):
                add("Claude", "fight_map", [], lambda _: "write the fight beat map and mark the main impact (structure/beat-map.md)", "plan")
            elif phase == "edit":
                plan_path = os.path.join(d, "structure", "edit-plan.md")
                with contextlib.suppress(OSError):
                    if "beat-map.md" not in open(plan_path, encoding="utf-8").read():
                        add("Editor", "fight_map", [], lambda _: "use the fight beat map when reviewing cuts, speeds and pauses", "edit")
    bible_path = os.path.join(d, "bibles", "characters.yaml")
    if os.path.isfile(bible_path) and phase in ("continuity", "plan", "produce"):
        try:
            missing_bibles = character_bibles.absent(d, shots)
            if missing_bibles:
                add("Production designer", "bibles", [],
                    lambda _: f"add bible entries for {', '.join(missing_bibles[:5])}", "masters")
        except (OSError, ValueError, yaml.YAMLError):
            add("Production designer", "bibles", [], lambda _: "check the character bible format", "masters")
    steps = task_steps(d) + steps   # assignments in flight come first, so NEXT matches the tab that shows them (AGE-399)
    free = [s for s in steps if not s["blocked"]]
    held = [s for s in steps if s["blocked"]]
    qline = None
    if Q:
        qline = {"who": "You", "kind": "question", "shots": [], "blocked": False,
                 "text": (f"1 question: {_short(Q[0]['q'])}" if len(Q) == 1 else f"{len(Q)} questions, first: {_short(Q[0]['q'])}")}
    lines = order_next(free, held, qline, limit)
    if not lines:
        lines.append({"who": "", "kind": "done", "shots": [], "blocked": False,
                      "text": "Project complete." if phase == "done" else "Nothing Studio can see to do next."})
    return lines


def shot_people_motion(shot):
    """Classify change of blocking marks. Missing blocking leaves the motion unknown."""
    blocking = shot.get("blocking")
    if not isinstance(blocking, dict) or not blocking:
        return None
    emotion = shot.get("emotion")
    complete = not isinstance(emotion, dict) or emotion.keys() <= blocking.keys()
    for marks in blocking.values():
        if not isinstance(marks, dict):
            complete = False
            continue
        start = marks.get("start", marks.get("at"))
        end = marks.get("end", start)
        if not start or not end:
            complete = False
        elif start != end:
            return "moving"
    return "held" if complete else None


def active_lessons(p, shots, phase, *, lessons=None, model=None, strict=False):
    from geography import MOVES
    from capability_tasks import project_setting

    path = os.path.join(ROOT, "rules", "lessons.yaml")
    L = (yload(path) or {}).get("lessons", []) if lessons is None else lessons
    pr = p.get("project", {})
    mods = set(pr.get("modules") or [])
    facts = {
        "aspect": pr.get("aspect_ratio"),
        "setting": project_setting(p),
        "still_model": pr.get("still_model"),
        "reference_route": pr.get("reference_route"),
        "new_universe": pr.get("new_universe") is True,
        "in_universe": bool(pr.get("universe")),
    }
    project_model = model or resolve_model(p, {})[0]
    live = [s for s in shots if s.get("status") not in ("cut", "keeper")]
    scoped_shot_keys = ("has_people", "has_end_frame", "camera_motion", "people_motion")
    out = []
    for l in L:
        t = l.get("trigger", {})
        if t.get("always") and (not isinstance(l.get("reason"), str) or not l["reason"].strip()):
            raise ValueError(f"{l['id']}: an always lesson requires a reason")
        qualifiers = [key for key in facts if key in t]
        if any(t[key] != facts[key] for key in qualifiers):
            continue
        if "video_model" in t:
            if not project_model.startswith(str(t["video_model"])):
                continue
            qualifiers.append("video_model")
        scoped_shots = any(key in t for key in scoped_shot_keys)
        if (qualifiers or scoped_shots) and "phase" in t and t["phase"] != phase:
            continue

        if strict and any(t[key] != value for key, value in
                          (("format", pr.get("format")), ("phase", phase)) if key in t):
            continue
        if strict and "module" in t and t["module"] not in mods:
            continue
        hit = list(qualifiers)
        if t.get("always"):
            hit.append("all")
        if "format" in t and t["format"] == pr.get("format"):
            hit.append("format")
        if "module" in t and t["module"] in mods:
            hit.append("module")
        if "phase" in t and t["phase"] == phase:
            hit.append("phase")
        sh = live
        if "tier" in t:
            sh = [s for s in sh if s.get("tier") == t["tier"]]
        if "risk_tag" in t:
            sh = [s for s in sh if t["risk_tag"] in (s.get("risk_tags") or [])]
        if "field_empty" in t:
            sh = [s for s in sh if not s.get(t["field_empty"])]
        if "model" in t:
            prefixes = t["model"] if isinstance(t["model"], list) else [t["model"]]
            sh = [s for s in sh if resolve_model(p, s)[0].startswith(tuple(map(str, prefixes)))]
        if "has_people" in t:
            sh = [s for s in sh if bool(any(isinstance(s.get(key), dict) and s[key]
                                          for key in ("blocking", "emotion"))) == t["has_people"]]
        if "has_end_frame" in t:
            sh = [s for s in sh if end_needed(s) == t["has_end_frame"]]
        if "camera_motion" in t:
            moves = {"static": ("static",), "moving": tuple(move for move in MOVES if move != "static")}
            sh = [s for s in sh if s.get("camera_move") in moves.get(t["camera_motion"], ())]
        if "people_motion" in t:
            sh = [s for s in sh if shot_people_motion(s) == t["people_motion"]]
        shot_keys = scoped_shots or any(k in t for k in ("tier", "risk_tag", "field_empty", "model"))
        if (scoped_shots or (strict and shot_keys)) and not sh:
            continue
        if sh and shot_keys:
            hit.append("shots " + ",".join(s["id"] for s in sh[:8]) + ("…" if len(sh) > 8 else ""))
        if hit:
            out.append((l, hit))
    return out


def next_action(p, shots, takes, edit, phase=None):
    """One-line NEXT for older callers (brief, Studio's `next`): the lines of next_steps() joined with "; "."""
    return "; ".join(x["text"] for x in next_steps(p, shots, takes, edit))


def cmd_init(a):
    d = os.path.join(PROJ, a.id)
    if os.path.exists(d):
        sys.exit(f"{d} exists")
    os.makedirs(d)
    for sub in ["source", "structure", "bibles", "masters", "release"]:
        os.makedirs(os.path.join(d, sub))
    t = open(os.path.join(TPL, "project.yaml"), encoding="utf-8").read()
    t = (t.replace("__ID__", a.id).replace("__TARGET__", str(a.target))
          .replace("__BUDGET__", str(a.budget)).replace("__MEDIA__", a.media or "media")
          .replace("__DATE__", datetime.date.today().isoformat()).replace("format: music_video", f"format: {a.format}"))
    cur = models_yaml().get("current_video") or []
    cur = [cur] if isinstance(cur, str) else cur
    t = t.replace("__VIDEO_MODEL__", str(cur[0]) if cur else "null")      # the project's one video model, set at creation
    if (env().get("OPENAI_API_KEY") or "").strip():                       # stills on Grace's OpenAI credits when her key is set
        t = t.replace("__STILL_MODEL__", "openai_flare")
    else:                                                                 # no key now: no line, Studio picks at run time
        t = re.sub(r"\n[ \t]*still_model: __STILL_MODEL__[^\n]*", "", t, count=1)
    if a.format != "music_video":
        t = re.sub(r"\nsong:.*?\n\n", "\n", t, count=1, flags=re.S)
    t = t.replace("__TITLE__", json.dumps(a.title, ensure_ascii=False))
    open(os.path.join(d, "project.yaml"), "w", encoding="utf-8").write(t)
    for f in ["edit.yaml", "takes.csv"]:
        shutil.copy(os.path.join(TPL, f), os.path.join(d, f))
    tpl = open(os.path.join(TPL, "shots.yaml"), encoding="utf-8").read().splitlines()
    head = [l for l in tpl if l.startswith("#")]
    body = ["# " + l for l in tpl if not l.startswith("#")]
    open(os.path.join(d, "shots.yaml"), "w", encoding="utf-8").write("\n".join(head + ["shots: []", "", "# Field reference:"] + body) + "\n")
    media = a.media or os.path.join(d, "media")
    if not os.path.isabs(media):
        media = os.path.join(d, media)
    for sub in ["stills", "clips", "renders", "qc"]:
        os.makedirs(os.path.join(media, sub), exist_ok=True)
    print(f"created {d}\nmedia: {media}")


def cmd_status(a):
    d, p, shots, edit, takes, media = load(a.id)
    pr = p.get("project", {})
    ph = phase_of(p)
    PG = progress(p)
    cap = cap_of(p)
    print(f"# {pr.get('title')} ({a.id})  ·  {pr.get('format')}  ·  target {pr.get('target_seconds')} s")
    print(f"phase: {ph}" + (f" ({PG['line']})" if PG.get("line") else "") + (f"  ·  version: {p['_version']} ({p['_aspect']})" if p.get("_version") else ""))
    mark = {"done": "✔", "waived": "✔", "active": "~", "unknown": "·"}
    print("stages (from the files): " + "  ".join(f"{g}:{mark.get(PG['gates'][g]['state'], '·')}" for g in PHASES) + f"  ({PG['done']}/{PG['total']} done; ~ partly, · unknown)")
    for g in PHASES:
        x = PG["gates"][g]
        if x["state"] != "unknown" and x["why"]:
            print(f"  {g}: {x['state']}, {x['why']}")
    print(f"spend: ${spend(takes):.2f}" + (f" of ${cap:g} cap" if cap is not None else " · free (no paid spend planned)") + f"  ·  takes logged: {len(takes)}"
          + (f"  ·  tests (outside budget): ${spend(takes, tests=True):.2f}" if spend(takes, tests=True) else ""))
    if p.get("_version"):
        per = {}
        for t in takes:
            if t.get("type") != "test":
                try:
                    k = t.get("version") or "shared"
                    per[k] = per.get(k, 0) + float(t.get("cost_usd") or 0)
                except ValueError:
                    pass
        print("  by version: " + (", ".join(f"{k} ${v:.2f}" for k, v in sorted(per.items())) if per else "nothing spent"))
    song = p.get("song") or {}
    if is_mv(p) and (song.get("lines") or song.get("beat_grid")):
        bg = song.get("beat_grid")
        print(f"song: {len(song.get('lines') or [])} lines mapped" + (f", beat grid {bg.get('bpm')} bpm from {bg.get('downbeat')} s" if isinstance(bg, dict) else ", no beat grid yet (cut on line starts; set one with `lgc.py beats`)"))
    B_ = buys(p, takes)
    if B_:
        print(f"left: ${cap - spend(takes):.2f} buys about " + " or ".join(f"{b['seconds']} s of {b['model']} 720p" for b in B_))
    if shots:
        dur = sum((s["time"][1] - s["time"][0]) for s in shots if isinstance(s.get("time"), list) and len(s["time"]) == 2)
        from collections import Counter
        c = Counter(s.get("status", "planned") for s in shots)
        tiers = Counter(s.get("tier", "?") for s in shots)
        print(f"shots: {len(shots)} ({dur:.1f} s)  ·  " + ", ".join(f"{k} {v}" for k, v in c.items()) + "  ·  tiers " + ", ".join(f"{k}:{v}" for k, v in sorted(tiers.items())))
    al = active_lessons(p, shots, ph)
    if al:
        print("\nrules in play:")
        for l, hit in al:
            print(f"  {l['id']} {l['rule']}  [{'; '.join(hit)}]" + ("" if l.get("confirmed") else "  (unconfirmed)") + (f"  (evidence: {l['evidence']})" if l.get("evidence") in ("none", "once") else "") + (f"\n      note: {l['note']}" if l.get("note") else ""))
    print("\nNEXT:")
    for x in next_steps(p, shots, takes, edit):
        print(f"  - {x['text']}")


def cmd_brief(a):
    d, p, shots, edit, takes, media = load(a.id)
    ph = phase_of(p)
    print("## Project\n" + yaml.safe_dump({k: p[k] for k in ("project", "song", "gates", "open_questions") if k in p and (k != "song" or is_mv(p))}, allow_unicode=True, sort_keys=False))
    print(f"## Phase: {ph}\n## Next action: {next_action(p, shots, takes, edit, ph)}\n")
    print("## Active rules")
    for l, hit in active_lessons(p, shots, ph):
        print(f"- {l['rule']}")
    open_shots = [s for s in shots if s.get("status") not in ("keeper", "cut")]
    if open_shots:
        print("\n## Open shots\n" + yaml.safe_dump(open_shots[:12], allow_unicode=True, sort_keys=False))


def cmd_contact(a):
    d, p, shots, edit, takes, media = load(a.id)
    src = p["_clips"] if a.kind == "clips" else os.path.join(media, p.get("project", {}).get("stills_dir", "stills"))
    files = sorted(f for f in os.listdir(src) if re.search(r"\.(png|jpe?g|webp|mp4|mov)$", f, re.I))
    if not files:
        sys.exit(f"nothing in {src}")
    os.makedirs(os.path.join(media, "qc"), exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="lgc-contact-")
    tiles = []
    for i, f in enumerate(files):
        o = os.path.join(tmp, f"{i:03d}.png")
        inp = os.path.join(src, f)
        if f.lower().endswith((".mp4", ".mov")):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.5", "-i", inp, "-frames:v", "1", "-vf",
                            f"scale=360:-1,drawtext=text='{f}':x=8:y=8:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.5", o], check=False)
        else:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", inp, "-vf",
                            f"scale=360:-1,drawtext=text='{f}':x=8:y=8:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.5", o], check=False)
        if os.path.exists(o):
            tiles.append(o)
    out = os.path.join(media, "qc", f"contact-{a.kind}.jpg")
    cols = 4
    rows = (len(tiles) + cols - 1) // cols
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", os.path.join(tmp, "%03d.png"), "-vf",
                    f"scale=360:640:force_original_aspect_ratio=decrease,pad=360:640:(ow-iw)/2:(oh-ih)/2,tile={cols}x{rows}", "-frames:v", "1", out], check=True)
    shutil.rmtree(tmp)
    print(out)


def cmd_qc(a):
    d, p, shots, edit, takes, media = load(a.id)
    clip = a.clip if os.path.isabs(a.clip) else os.path.join(p["_clips"], a.clip)
    out = os.path.join(media, "qc", os.path.splitext(os.path.basename(clip))[0] + f"-every{a.step}s.jpg")
    fps = 1.0 / a.step
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", clip, "-vf",
                    f"fps={fps},scale=270:-1,drawtext=text='%{{pts\\:hms}}':x=6:y=6:fontsize=14:fontcolor=white:box=1:boxcolor=black@0.5,tile=6x5",
                    "-frames:v", "1", out], check=True)
    print(out)


def cmd_render(a):
    """Renders edit.yaml (`edit: ops`) through the one engine (bin/edit_engine.py, Nov 30): the ops become segments
    (bin/edit_model.from_ops) and render like the Cut tab's compile. Cuts are straight cuts now (it used to blend 0.04 s)."""
    import edit_engine, edit_model, knowledge_gate
    d, p, shots, edit, takes, media = load(a.id)
    if not (edit.get("ops") or []):
        sys.exit("edit.yaml has no ops")
    try:
        knowledge_gate.require_edit(d, edit, "edit.yaml")
    except knowledge_gate.GateError as x:
        sys.exit(str(x))
    e = edit_model.from_ops(edit, p.get("_resolution", [1080, 1920]))
    rdir = os.path.join(p["_vroot"], "renders")
    os.makedirs(rdir, exist_ok=True)
    n = 1
    while os.path.exists(os.path.join(rdir, f"{a.id}-v{n}.mp4")):
        n += 1
    out = os.path.join(rdir, f"{a.id}-v{n}.mp4")
    ff = shutil.which("ffmpeg") or "ffmpeg"
    try:
        mp = edit_engine.render(e, p["_clips"], out, os.path.join(rdir, "_work"), preview=a.preview, project_dir=d,
                                ffmpeg=ff, ffprobe=shutil.which("ffprobe") or "ffprobe")
    except edit_engine.RenderError as x:
        sys.exit(str(x))
    ga = edit.get("guide_audio")
    if ga:
        gp = ga if os.path.isabs(ga) else os.path.join(media, ga)
        wa = out.replace(".mp4", "-guide.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-i", gp, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-shortest", wa], check=True)
        print(wa)
    print(out, f"{mp['length']:.2f}s")


def env():
    e = {}
    for f in [os.path.join(ROOT, ".env")]:
        if os.path.exists(f):
            for line in open(f, encoding="utf-8"):
                if "=" in line and not line.strip().startswith("#"):
                    k, v = line.strip().split("=", 1)
                    e[k] = v
    e.update(studio_config.prefixed(("CF_", "FAL_", "ATLAS")))
    return e


def cmd_gen(a):
    import base64, json, random
    d, p, shots, edit, takes, media = load(a.id)
    pf = os.path.join(d, "prompts.yaml")
    P = yload(pf) or {}
    item = (P.get("prompts") or {}).get(a.key)
    if not item:
        sys.exit(f"no prompt '{a.key}' in prompts.yaml")
    text = item["prompt"] if isinstance(item, dict) else item
    suffix = P.get("suffix", "")
    if not (isinstance(item, dict) and item.get("no_suffix")):
        text = text.rstrip(". ") + ". " + suffix
    W, H = (item.get("size") if isinstance(item, dict) and item.get("size") else P.get("size", [768, 1360]))
    refs = list(a.ref or []) + (item.get("refs", []) if isinstance(item, dict) else [])
    E = env()
    if not E.get("CF_ACCOUNT_ID") or not E.get("CF_API_TOKEN"):
        sys.exit("missing CF_ACCOUNT_ID / CF_API_TOKEN in pipeline/.env")
    url = f"https://api.cloudflare.com/client/v4/accounts/{E['CF_ACCOUNT_ID']}/ai/run/@cf/black-forest-labs/{a.model}"
    sd = os.path.join(media, "stills")
    os.makedirs(sd, exist_ok=True)
    n0 = 1
    while os.path.exists(os.path.join(sd, f"{a.key}_c{n0}.jpg")):
        n0 += 1
    tp = os.path.join(d, "takes.csv")
    for i in range(a.n):
        seed = a.seed if a.seed is not None else random.randint(1, 2**31 - 1)
        cmd = ["curl", "-s", "-m", "170", "-X", "POST", "-H", f"Authorization: Bearer {E['CF_API_TOKEN']}", url,
               "-F", f"prompt={text}", "-F", f"width={W}", "-F", f"height={H}", "-F", f"steps={a.steps}", "-F", f"seed={seed}"]
        for j, r in enumerate(refs[:4]):
            rp = r if os.path.isabs(r) else os.path.join(sd, r)
            cmd += ["-F", f"input_image_{j}=@{rp}"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        try:
            js = json.loads(res.stdout)
        except Exception:
            print("bad response:", res.stdout[:300]); continue
        img = (js.get("result") or {}).get("image")
        if not js.get("success") or not img:
            print("failed:", js.get("errors")); continue
        out = os.path.join(sd, f"{a.key}_c{n0 + i}.jpg")
        open(out, "wb").write(base64.b64decode(img))
        with take_lock(tp), open(tp, "a", encoding="utf-8", newline="") as f:
            csv.writer(f).writerow([datetime.date.today().isoformat(), a.key, "still", "cloudflare-workers-ai", a.model,
                                    f"prompts.yaml#{a.key} seed={seed}" + (f" refs={'+'.join(os.path.basename(r) for r in refs)}" if refs else ""),
                                    "0", "", "", "", os.path.basename(out), p.get("_version") or ""])
        print(out)


def cmd_blocking(a):
    sys.path.insert(0, HERE)
    import blocking as B
    d, p, shots, edit, takes, media = load(a.id)
    scenes = B.load_scenes(d, aspect=p["_aspect"] if p.get("_version") else None)
    if not scenes:
        sys.exit("no scenes.yaml in project")
    names = {}
    for sc in scenes.values():
        names.update(sc.get("cast") or {})
    qd = os.path.join(p["_vroot"], "qc", "blocking")
    os.makedirs(qd, exist_ok=True)
    lines = [f"# Blocking report · {p.get('project', {}).get('title')} ({datetime.date.today().isoformat()})", ""]
    lines += ["Generated by `lgc.py blocking`. Paste each Layout line into the still prompt for that shot.", ""]
    for s in shots:
        if s.get("status") == "cut" or not s.get("scene") or not s.get("camera_setup"):
            continue
        sc = scenes.get(s["scene"])
        try:
            c, lay = B.shot_layout(sc, s, names)
        except Exception as e:
            lines += [f"## {s['id']}", f"- ERROR: {e}", ""]; continue
        pl = B.prompt_line(c, lay)
        s_layout = pl
        lines += [f"## {s['id']} · {s.get('beat','')}", "", f"`{s['scene']}` · camera `{s['camera_setup']}`", "", pl, ""]
        if a.maps:
            B.draw_map(sc, s, c, lay, names, os.path.join(qd, f"{s['id']}_map.png"))
            B.draw_view(c, lay, s, os.path.join(qd, f"{s['id']}_view.png"))
    iss = B.check(scenes, shots, names)
    lines += ["## Continuity checks", ""]
    lines += [f"- **{i}** {m}" for i, m in iss] or ["- none"]
    out = os.path.join(d, "structure", "blocking-report.md")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(out)
    for i, m in iss:
        print(f"  ! {i}: {m}")
    if a.maps:
        print("maps:", qd)


def cmd_scenesheet(a):
    """One self-contained HTML scene sheet per scene, in the QIONGQI format, from scenes.yaml + shots.yaml (bin/scenesheet.py)."""
    sys.path.insert(0, HERE)
    import scenesheet as SS
    d, p, shots, edit, takes, media = load(a.id)
    if not os.path.exists(os.path.join(d, "scenes.yaml")):
        sys.exit("no scenes.yaml in project")
    pages = SS.sheets_for(d, p, shots, scene=a.scene)
    if not pages:
        sys.exit(f"no scene {a.scene} in scenes.yaml" if a.scene else "no scenes in scenes.yaml")
    os.makedirs(os.path.join(d, "structure"), exist_ok=True)
    for sid, page in pages.items():
        out = SS.out_path(d, sid)
        open(out, "w", encoding="utf-8").write(page)
        print(out)


def cmd_joins(a):
    d, p, shots, edit, takes, media = load(a.id)
    ops = [o.get("clip") for o in (edit.get("ops") or []) if o.get("clip")]
    if not ops:
        ops = [s.get("keeper_clip") for s in shots if s.get("keeper_clip") and s.get("status") != "cut"]
    if len(ops) < 2:
        sys.exit("need at least two clips in edit.yaml ops or shots keeper_clip")
    tmp = tempfile.mkdtemp(prefix="lgc-joins-")
    rows = []
    for i in range(len(ops) - 1):
        A = os.path.join(p["_clips"], ops[i]); Bc = os.path.join(p["_clips"], ops[i + 1])
        fa, fb = os.path.join(tmp, f"{i:02d}a.png"), os.path.join(tmp, f"{i:02d}b.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.1", "-i", A, "-frames:v", "1", "-vf", "scale=360:-1", fa])
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", Bc, "-frames:v", "1", "-vf", "scale=360:-1", fb])
        r = os.path.join(tmp, f"{i:02d}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", fa, "-i", fb, "-filter_complex",
                        f"[0][1]hstack,pad=iw:ih+40:0:40:white,drawtext=text='{ops[i]} END | {ops[i+1]} START':x=10:y=10:fontsize=20", r])
        rows.append(r)
    out = os.path.join(p["_vroot"], "qc", "joins.jpg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    args = ["ffmpeg", "-v", "error", "-y"]
    for r in rows:
        args += ["-i", r]
    args += ["-filter_complex", "".join(f"[{i}]" for i in range(len(rows))) + f"vstack=inputs={len(rows)}" if len(rows) > 1 else "null", out]
    subprocess.run(args, check=True)
    shutil.rmtree(tmp)
    print(out)


# ---------------------------------------------------------------- beats (groups of shots made as one take)
def load_groups(d):
    f = os.path.join(d, "groups.yaml")
    return [g for g in ((yload(f) or {}).get("groups") or []) if g and g.get("id")] if os.path.exists(f) else []


def markdown_prompt(d, source):
    """Resolve a reviewed Markdown prompt section without copying it into groups.yaml.

    source: {file: structure/prompts.md, heading: "G1", prepend_heading: "Shared opening"}.
    The first fenced block under each named heading is used. Heading matching is a
    case-insensitive substring so headings may retain human labels and shot ranges.
    """
    if not isinstance(source, dict) or not source.get("file") or not source.get("heading"):
        raise ValueError("prompt_source needs file and heading")
    path = source["file"] if os.path.isabs(source["file"]) else os.path.join(d, source["file"])
    if not os.path.isfile(path):
        raise ValueError(f"prompt_source file does not exist: {source['file']}")
    text = open(path, encoding="utf-8").read()

    def block(name):
        headings = list(re.finditer(r"(?m)^#{1,6}\s+(.+?)\s*$", text))
        hit = next((m for m in headings if str(name).lower() in m.group(1).lower()), None)
        if not hit:
            raise ValueError(f"heading not found in {source['file']}: {name}")
        end = next((m.start() for m in headings if m.start() > hit.start()), len(text))
        section = text[hit.end():end]
        fenced = re.search(r"```[^\n]*\n(.*?)\n```", section, re.S)
        if not fenced:
            raise ValueError(f"no fenced prompt under heading {name} in {source['file']}")
        return fenced.group(1).strip()

    parts = []
    if source.get("prepend_heading"):
        parts.append(block(source["prepend_heading"]))
    parts.append(block(source["heading"]))
    return "\n".join(parts)


def _review(d):
    f = os.path.join(d, "review.yaml")
    return (yload(f) or {}) if os.path.exists(f) else {}


def edit_made(s):
    """A shot the edit makes (a title or black card): no still, no clip, no beat take. Plan step writes make: edit."""
    return str((s or {}).get("make") or "").lower() == "edit"


def anchor_id(g):
    """The shot whose start still opens a beat's take: `anchor` when it names one of the beat's shots, else its first shot.
    (Dec 7, 罗真与杨也: the plan step wrote anchors as descriptions, every shot looked 'made inside a beat' and NEXT went blank.)"""
    shots_ = [str(x) for x in (g.get("shots") or [])]
    a = g.get("anchor")
    return str(a) if a is not None and str(a) in shots_ else (shots_[0] if shots_ else None)


def referenced_people(p):
    """Who an approved master picture stands for: its id, and the bible names it carries (`cast:`, `character:`).
    Dec 12, luozhen-yangye-3 G4: 罗真's picture is filed as `luozhen` with `character: 罗真`, but blocking names her 罗真,
    so the beat was refused ("not in the start frame: 罗真 (S14)") although her picture goes with the take."""
    import videogen as V
    out = set()
    for m in p.get("masters") or []:
        if isinstance(m, dict) and m.get("approved") and m.get("file"):
            out.add(str(m.get("id")))
            out.update(V.master_people(m))
    return out


def group_info(d, p, shots, g, groups=None):
    """Everything about one beat: its shots, time span, anchor frame, presence check and the assembled prompt."""
    by = {s["id"]: s for s in shots}
    gs = [by[i] for i in g.get("shots") or [] if i in by]
    times = [s["time"] for s in gs if isinstance(s.get("time"), list) and len(s["time"]) == 2]
    t0, t1 = (min(t[0] for t in times), max(t[1] for t in times)) if times else (0.0, 0.0)
    anchor = by.get(anchor_id(g) or "", {})
    rv = (_review(d).get(p.get("_version") or "_") or {}).get(g["id"]) or {}
    # start frame: the anchor shot's approved start frame, or (chain) the last frame of the previous beat's kept take.
    # One source of truth (docs/SPEC-beats-page-2026-11-23.md, a): the shot's approved still wins; the beat's own
    # keeper_still / end_still in groups.yaml are legacy and only used while the shot has none approved.
    start, start_src = anchor.get("keeper_still") or g.get("keeper_still"), f"{anchor.get('id')} start frame"
    if g.get("start") == "chain" and groups:
        i = [x["id"] for x in groups].index(g["id"])
        if i > 0:
            prev = groups[i - 1]
            pk = ((_review(d).get(p.get("_version") or "_") or {}).get(prev["id"]) or {}).get("keeper_clip")
            jf = os.path.join(d, "jobs.jsonl")
            lf = None
            if pk and os.path.exists(jf):
                for l in open(jf, encoding="utf-8"):
                    j = json.loads(l)
                    if j.get("file") == pk:
                        lf = j.get("last_frame")
            start, start_src = lf, f"last frame of {prev['id']}'s kept take" + ("" if lf else " (keep a take of " + prev["id"] + " first)")
    endshot = by.get(g.get("end_frame") or "", {})
    end = (endshot.get("end_frame_file") if endshot else None) or g.get("end_still")
    if not end and gs:   # Dec 7, 罗真与杨也 G07: "Use as end" on the beat's last shot was ignored unless the beat also named an end shot
        end = gs[-1].get("end_frame_file") or None
    # presence: everyone placed in any shot of the beat must be visible in the start frame
    present = set((anchor.get("blocking") or {}).keys())
    # Dec 7, 罗真与杨也 G01: someone who walks into a later shot of the beat is not "missing" from the start frame when
    # their approved reference image goes with the take (Dreamina gets the masters); only an unreferenced person is.
    refd = referenced_people(p)
    present |= refd if "dreamina" in str(g.get("model") or resolve_model(p, anchor)[0]) else set()
    missing = []
    if g.get("input_mode") != "reference_images":
        for s_ in gs:
            for who in (s_.get("blocking") or {}):
                if who not in present and g.get("start") != "chain":
                    missing.append((s_["id"], who))
    # prompt
    parts = []
    sys.path.insert(0, HERE)
    import images as I
    for k, s_ in enumerate(gs):
        a, b = (s_["time"][0] - t0, s_["time"][1] - t0) if isinstance(s_.get("time"), list) else (0, 0)
        vp = video_prompt(d, s_)
        lay = ""
        try:
            lay = (I.layout_for(d, s_)[0] or "").replace("Everyone holds these positions.", "").replace("Layout:", "").strip()
        except Exception:
            pass
        head = f"Shot {k + 1} ({a:.1f}-{b:.1f} s), {'' if k == 0 else 'cut to '}{s_.get('framing') or ''}"
        parts.append(f"{head}: {vp['base'].rstrip('. ')}." + (f" {vp['mood']}" if vp.get("mood") else "") + (f" {lay}" if lay else ""))
    P = _prompts_yaml(d)
    look = g.get("look") if g.get("look") is not None else (P.get("video_suffix") or "").strip()
    dur = max(0.0, t1 - t0)
    intro = (f"{len(gs)}-shot sequence, {dur:.0f} seconds, one continuous scene in one place. " if len(gs) > 1 else "") + \
        ("Keep every person, costume, prop, the light and the weather exactly as in the first frame; no one appears who is not already visible in the first frame."
         if start else "Keep every person, costume, prop, the light and the weather the same from shot to shot.") + \
        (f" The first frame is the establishing view ({anchor.get('framing') or 'wide'}): hold it for half a second, then cut to Shot 1."
         if gs and anchor.get("id") and anchor.get("id") != gs[0]["id"] and g.get("start") != "chain" else "")
    hold = HOLD_LINE if any(s_.get("blocking") for s_ in gs) and g.get("hold") is not False else ""
    sourced = markdown_prompt(d, g["prompt_source"]) if g.get("prompt_source") else None
    base = (g.get("prompt") or sourced or "\n".join(parts)).strip()
    base = re.sub(r"[;,]?\s*[^;,.]*\bmusic\b[^;,.]*", "", base)
    sound = sound_line(gs)
    full = intro + "\n" + base + ("\n" + look if look else "") + ("\n" + hold if hold else "") + "\n" + sound
    if (g.get("prompt_provenance") or {}).get("task") and g.get("prompt"):
        # Dec 7, 罗真与杨也: a prompt the Seedance engineer wrote and Grace approved is sent exactly as approved. Studio's
        # wrapper lines (intro, hold, sound) made the sent text differ from the approved one, and the prompt gate refused
        # every beat ("prompt changed after its check").
        full = str(g["prompt"]).strip()
    pm = (p.get("project") or {}).get("video_model")
    pm = pm[0] if isinstance(pm, list) and pm else pm
    return dict(id=g["id"], title=g.get("title") or "", shots=[s_["id"] for s_ in gs], t0=t0, t1=t1, duration=dur,
                anchor=anchor.get("id"), start=start, start_src=start_src, end=end, end_src=endshot.get("id") if end else None,
                missing=missing, model=g.get("model") or pm or "seedance2", prompt_auto="\n".join(parts), prompt_custom=g.get("prompt") or sourced,
                prompt_source=g.get("prompt_source"), input_mode=g.get("input_mode") or "first_frame",
                references_approved=g.get("references_approved") is True,
                intro=intro, look=look, look_source="beat" if g.get("look") is not None else "project", hold=hold, full=full,
                prompt_provenance=g.get("prompt_provenance"), chain=g.get("start") == "chain", hold_on=g.get("hold") is not False,
                keeper_clip=rv.get("keeper_clip"), status=rv.get("status"))


def cmd_group(a):
    sys.path.insert(0, HERE)
    import videogen as V
    d, p, shots, edit, takes, media = load(a.id)
    groups = load_groups(d)
    if not a.group:
        for g in groups:
            gi = group_info(d, p, shots, g, groups)
            print(f"{gi['id']} {gi['title']:<12} {','.join(gi['shots']):<24} {gi['t0']:.1f}-{gi['t1']:.1f}s  start: {gi['start'] or 'none'} ({gi['start_src']})"
                  + (f"  MISSING from start frame: {', '.join(f'{w} ({s_})' for s_, w in gi['missing'])}" if gi["missing"] else ""))
        return
    g = next((x for x in groups if x["id"] == a.group), None)
    if not g:
        sys.exit(f"no beat {a.group} in groups.yaml")
    gi = group_info(d, p, shots, g, groups)
    if a.show:
        print(gi["full"]); return
    if not a.dry_run:
        from story_review import blocker
        if reason := blocker(d, p):
            sys.exit(reason)
    model = a.model or gi["model"]
    lo, hi = V.duration_range(model, env())
    dur = int(a.duration or max(lo, clip_seconds(gi["duration"])))
    if dur > hi:
        sys.exit(f"{gi['id']}: {gi['duration']:.1f} s is longer than {model} allows ({hi} s). Split the beat, or chain the second half (start: chain).")
    t2v_ok = bool((p.get("project") or {}).get("allow_text_to_video"))
    reference_only = gi.get("input_mode") == "reference_images"
    text_only = model in V.TEXT_ONLY or (t2v_ok and model in V.T2V and not gi["start"] and not reference_only)   # no start frame needed or used
    if reference_only and not gi.get("references_approved"):
        sys.exit(f"{gi['id']}: its reference set is not approved (set references_approved: true only after reviewing every refs image).")
    if not gi["start"] and not text_only and not reference_only:
        sys.exit(f"{gi['id']}: no start frame ({gi['start_src']}). Approve a start frame on {gi['anchor']}.")
    if gi["missing"] and not a.force and not text_only:
        sys.exit(f"{gi['id']}: not in the start frame: " + ", ".join(f"{w} ({s_})" for s_, w in gi["missing"]) + ". Remake the anchor frame with them in it, or --force.")
    sd = p.get("_stills_v") or os.path.join(media, "stills")
    def _find(f):
        if os.path.isabs(f):
            return f
        for base in (sd, os.path.join(media, "stills"), p["_clips"], d):
            if os.path.exists(os.path.join(base, f)):
                return os.path.join(base, f)
        return os.path.join(sd, f)
    start, end = (_find(gi["start"]) if gi["start"] and not text_only else None), (_find(gi["end"]) if gi["end"] and not text_only else None)
    for f_ in ([start] if start else []) + ([end] if end else []):
        if not os.path.exists(f_):
            sys.exit(f"{gi['id']}: frame file not found: {f_}")
    cap = p.get("project", {}).get("budget_cap_usd")
    pending = sum(float(j.get("est_cost", 0)) for j in V.read_jobs(d) if j["state"] in V.PENDING_COST_STATES and j.get("type") != "test")   # stuck: may have been charged
    left = (float(cap) - spend(takes) - pending) if cap is not None else None
    try:
        prompt = gi["full"]
        if text_only and gi["start"]:
            prompt = prompt.replace("Keep every person, costume, prop, the light and the weather exactly as in the first frame; no one appears who is not already visible in the first frame.",
                                    "Keep every person, costume, prop, the light and the weather the same from shot to shot.")
            prompt = re.sub(r" The first frame is the establishing view \([^)]*\): hold it for half a second, then cut to Shot 1\.", "", prompt)
        import knowledge_gate
        # Dec 7: a look the character bible rules out in this scene is refused here too (罗真's bun on top of her head)
        import images as I
        _pairs = []
        for _sid in gi.get("shots") or []:
            _s = next((x for x in shots if x.get("id") == _sid), {})
            _pairs += [(w, _s.get("scene")) for w in I.frame_people(d, _s)]
        _bad = I.look_violations(d, _pairs, prompt)
        if _bad:
            sys.exit(f"Nothing was sent. {gi['id']}'s prompt says " + "; ".join(f'"{ph}" for {w}' for w, _, ph in _bad)
                     + ", which the character bible rules out in this scene. Press Assign prompt to Seedance engineer on this beat.")
        try:
            knowledge_gate.require_prompt(d, gi["id"], prompt, gi.get("prompt_provenance"))
        except knowledge_gate.GateError as e:       # Dec 7, G11: the cost window showed a Python traceback
            sys.exit(f"Nothing was sent. {gi['id']}'s prompt was approved against an older version of the project ("
                     + "; ".join(l.strip("- ") for l in str(e).splitlines()[1:]) + "). Press Assign prompt to Seedance engineer on this beat and approve the new prompt.")
        print(V.submit(d, gi["id"], model, a.provider, start, end, prompt, dur, "720p", None, env(), left, None,
                       jtype="video", dry=a.dry_run, again=a.again, audio=True, version=p.get("_version") or "", aspect=p.get("_aspect", "9:16")))
    except SystemExit as e:
        print(e)


# Was "Only the named action happens; everyone else holds their position." -> froze people into stick figures (Grace, S15, 2026-11-13).
HOLD_LINE = ("Everyone stays on their own side of the frame and no one new enters, but people move naturally and fully: "
             "bodies, robes, hair and weather all in motion. The camera does only what is described.")


# World colours removed 2026-11-26 (Grace, 20:04): Studio no longer adds a universe's `magic` line to any video or beat
# prompt. It put every character's powers into every shot. Each character's effect colours live in that character's
# bible; the Seedance engineer writes the ones a shot needs into its motion_prompt. universes/*.yaml stay as reference.


def mood_line(s):
    """Grace's one line per shot (what the audience should feel, and why), sent to the video model as a mood line.
    Off for one shot with `mood_line: false`."""
    t = (s.get("intent") or "").strip()
    return f"Mood: {t.rstrip('. ')}." if t and s.get("mood_line") is not False else ""


def _no_music(x):
    """Drop anything about music from a sound description (music is added in the edit, never generated)."""
    M = r"(?:music|songs?|score|soundtrack|melody|bgm|instrumental|jazz|band)"
    out = []
    for p in re.split(r"(?<=[.;])\s+", str(x or "").strip()):
        p = p.strip().rstrip(".;").strip()
        if not p or re.fullmatch(r"(none|n/a|-|no sfx|silence only)(\s*\(.*\))?", p, re.I):
            continue
        if re.search(M, p, re.I):
            p = re.sub(r"\s*(?:\b(?:against|over|under|with|and|through|cuts through|beneath|amid)\b\s+)?(?:the\s+)?(?:\w+\s+){0,2}" + M + r"\b[^,;.]*", "", p, flags=re.I)
            p = re.sub(r"\s+(?:grow|grows|fades?|swells?|plays?|continues?)\b.*$", "", p, flags=re.I).strip(" ,")
            for _ in range(3):   # trim words left dangling by the cut ("from", "briefly", "accompanied by")
                p = re.sub(r"[\s,]*\b(?:from|to|into|of|by|briefly|accompanied|abrupt transition|as|while|against|over)\s*$", "", p, flags=re.I).strip(" ,")
            p = re.sub(r"^(?:accompanied by|with)\s+", "", p, flags=re.I)
            if len(p.split()) < 2 or re.search(M, p, re.I) or re.fullmatch(r"an?(?:\s+\w+)?", p, re.I):
                continue
        out.append(p)
    return "; ".join(out)


def sound_line(shots_):
    """Sound effects and dialogue for one shot or a beat, never music."""
    fx, said = [], []
    for s in shots_:
        f = _no_music(s.get("sfx")).rstrip(". ")
        if f and f not in fx:
            fx.append(f)
        for ln in (s.get("lines") or []) + ([s["dialogue"]] if isinstance(s.get("dialogue"), str) and s.get("dialogue") else (s.get("dialogue") or [] if isinstance(s.get("dialogue"), list) else [])):
            if ln and ln not in said:
                said.append(str(ln))
    out = ""
    if fx:
        out += "Sound effects: " + "; ".join(fx) + "."
    if said:
        out += (" " if out else "") + "Dialogue: " + " ".join(x.rstrip() for x in said)
    return (out + (" " if out else "") + NO_MUSIC_EN).strip()


NO_MUSIC_EN = "No background music, no score, no instruments: only the sounds of what is on screen."
NO_MUSIC_ZH = "全程没有背景音乐，没有配乐，没有任何乐器声，只有画面里发生的声音。"


def video_prompt(d, s):
    """The video prompt for a shot, in its three parts: what happens (motion_prompt, else subject_action),
    the look (prompts.yaml video_suffix) and, for blocked shots, the hold line. Used by `video` and by Studio."""
    base = (s.get("motion_prompt") or "").strip()
    src = "motion_prompt"
    if not base:
        base, src = (s.get("subject_action") or "").strip(), "subject_action"
    if "video_look" in s and s.get("video_look") is not None:      # per-shot look: custom text, or "" for none
        suffix, look_src = str(s.get("video_look")).strip(), ("shot" if str(s.get("video_look")).strip() else "none")
    else:
        suffix, look_src = (_prompts_yaml(d).get("video_suffix") or "").strip(), "project"
    hold = HOLD_LINE if s.get("blocking") and s.get("hold") is not False else ""
    mood = mood_line(s)
    base = re.sub(r"[;,]?\s*[^;,.]*\bmusic\b[^;,.]*", "", base).strip()   # no music in what happens, either
    sound = sound_line([s])
    if sound and re.search(r"[\u4e00-\u9fff]", base):                  # Chinese prompt: say "no music" in Chinese too (Eigen ignored the English line)
        sound = sound.replace(NO_MUSIC_EN, "").strip()
        sound = (sound + " " if sound else "") + NO_MUSIC_ZH
    import character_bibles

    try:
        project_config = os.path.join(d, "project.yaml")
        config = (yload(project_config) or {}) if os.path.isfile(project_config) else {}
        approved_masters = {m.get("id") for m in config.get("masters") or [] if isinstance(m, dict) and m.get("approved") is True}
        bible = character_bibles.context(d, s, chinese=bool(re.search(r"[\u4e00-\u9fff]", base)),
                                        approved_masters=approved_masters)
    except (OSError, ValueError, yaml.YAMLError):
        bible = {"lines": [], "missing": [], "insert": False, "error": "Check the format of bibles/characters.yaml."}
    identity = [entry["line"] for entry in bible["lines"] if bible["insert"] and entry["approved"] and entry["line"] not in base]
    full = base
    for part in (*identity, mood, suffix, hold, sound):
        if part and full:
            if full.rstrip().endswith(("。", "！", "？")):     # a Chinese prompt already ends its sentence
                full = full.rstrip() + " " + part
            else:
                full = full.rstrip(". ") + ". " + part
    return {"base": base, "source": src, "suffix": suffix, "look_source": look_src, "hold": hold, "full": full,
            "mood": mood, "sound": sound, "character_bible": bible, "intent": (s.get("intent") or "").strip(), "mood_on": s.get("mood_line") is not False,
            "hold_possible": bool(s.get("blocking")), "hold_on": bool(s.get("blocking")) and s.get("hold") is not False,
            "project_look": (_prompts_yaml(d).get("video_suffix") or "").strip()}


def _scene_prompt(s, full):
    """Text-to-video has no start frame to carry the place and the framing, so the prompt must: set, framing and camera first."""
    bits = []
    for key, lab in (("set", ""), ("framing", "Shot: "), ("camera", "Camera: ")):
        v = str(s.get(key) or "").strip().rstrip(".")
        if v:
            bits.append(lab + v + ".")
    return " ".join(bits + [full]).strip()


def clip_seconds(x):
    """A clip's length in whole seconds from its slot: the next whole second up, never one more for a whole number
    (10.0 -> 10, 9.2 -> 10, 4 -> 4). Until 2026-11-28 the old rule (round after adding almost a second) sent 10 s and 12 s shots as 11 s and 13 s."""
    import math
    return max(1, int(math.ceil(float(x) - 1e-6)))


_IMG_END = (".png", ".jpg", ".jpeg", ".webp")


def clip_frames(s):
    """(start, end) still names a clip of shot s sends, by the rule _video_one uses: start = keeper_still, else a
    start_frame that names an image file; end = end_frame_file, else an end_frame that names an image file. None for
    a side that is not sent. The Make clip window shows this ("Sends: start + end" or "start only")."""
    st = s.get("keeper_still") or s.get("start_frame")
    st = st if st and str(st).lower().endswith(_IMG_END) else None
    en = s.get("end_frame_file") or (s.get("end_frame") if str(s.get("end_frame") or "").lower().endswith(_IMG_END) else None)
    return (os.path.basename(str(st)) if st else None), (os.path.basename(str(en)) if en else None)


def _video_one(a, d, p, shots, takes, media, V, E, shot_id, left):
    s = next((x for x in shots if x.get("id") == shot_id), {})
    model = a.model or resolve_model(p, s)[0]
    if getattr(a, "expand", None):        # per-run override of Eigen's prompt expansion
        E = dict(E, EIGEN_USE_PE="true" if a.expand == "on" else "false")
    sd = p.get("_stills_v") if p.get("_version") and os.path.isdir(p.get("_stills_v", "")) else os.path.join(media, "stills")
    start = a.start or s.get("keeper_still") or s.get("start_frame")
    end = a.end or s.get("end_frame_file") or (s.get("end_frame") if str(s.get("end_frame", "")).lower().endswith((".png", ".jpg", ".jpeg", ".webp")) else None)
    has_img = bool(start) and str(start).lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
    t2v_ok = bool((p.get("project") or {}).get("allow_text_to_video"))    # project opt-in: Kling, Wan, Seedance may run from text alone
    text_only = model in V.TEXT_ONLY or (t2v_ok and model in V.T2V and not has_img)
    if text_only:
        start = end = None
    elif not has_img:
        raise SystemExit(f"{shot_id}: no start frame file (set keeper_still in shots.yaml or pass --start)")
    def _find(f):
        if os.path.isabs(f):
            return f
        for base in (sd, os.path.join(media, "stills"), d):
            if os.path.exists(os.path.join(base, f)):
                return os.path.join(base, f)
        return os.path.join(sd, f)
    start = _find(start) if start else None
    end = _find(end) if end else None
    for f_ in ([start] if start else []) + ([end] if end else []):
        if not os.path.exists(f_):
            raise SystemExit(f"{shot_id}: frame file not found: {f_}")
    prompt = a.prompt or video_prompt(d, s)["full"]
    if not prompt:
        raise SystemExit(f"{shot_id}: no motion prompt (set motion_prompt in shots.yaml or pass --prompt)")
    if text_only and not a.prompt:
        prompt = _scene_prompt(s, prompt)
    import knowledge_gate
    try:
        knowledge_gate.require_prompt(d, shot_id, prompt, s.get("prompt_provenance"))
    except knowledge_gate.GateError as e:        # AGE-424: the Make clip window showed a Python traceback
        raise SystemExit(f"Nothing was sent. {shot_id}'s prompt did not pass Studio's knowledge check ("
                         + "; ".join(l.strip("- ") for l in (str(e).splitlines()[1:] or str(e).splitlines())) + "). Assign the prompt to the Seedance engineer again and approve the new one.")
    dur = a.duration or (clip_seconds(s["time"][1] - s["time"][0]) if isinstance(s.get("time"), list) and len(s["time"]) == 2 else 5)
    lo, hi = V.duration_range(model, env())
    if a.duration and not (lo <= a.duration <= hi):
        raise SystemExit(f"{shot_id}: {model} takes {lo}-{hi} s, not {a.duration} s")
    dur = min(max(dur, lo), hi)
    if a.res == "1080p" and not a.allow_1080:
        raise SystemExit("1080p is blocked (doubles the price); generate at 720p and upscale at export, or pass --allow-1080")
    return V.submit(d, shot_id, model, a.provider, start, end, prompt, dur, a.res, (a.seed if a.seed is not None else (p.get("project") or {}).get("video_seed")), E, left, a.max_cost,
                    jtype="test" if a.test else "video", dry=a.dry_run, again=a.again, audio=a.audio,
                    version=p.get("_version") or "", aspect=p.get("_aspect", "9:16"), payload=bool(getattr(a, "payload", False)))


def cmd_video(a):
    sys.path.insert(0, HERE)
    import videogen as V
    d, p, shots, edit, takes, media = load(a.id)
    if not a.dry_run:
        from story_review import blocker
        if reason := blocker(d, p):
            sys.exit(reason)
    E = env()
    cap = p.get("project", {}).get("budget_cap_usd")
    ids = a.batch.split(",") if a.batch else [a.shot]
    for sid in ids:
        s = next((x for x in shots if x.get("id") == sid), {})
        if a.batch and s.get("status") != "stills_approved" and not a.force:
            print(f"skip {sid}: status {s.get('status')} (needs stills_approved, or --force)"); continue
        try:
            left = None
            if cap is not None and not a.test:
                pending = sum(float(j.get("est_cost", 0)) for j in V.read_jobs(d)
                              if j["state"] in V.PENDING_COST_STATES and j.get("type") != "test")
                ledger_path = os.path.join(d, "takes.csv")
                ledger = read_csv(ledger_path) if os.path.isfile(ledger_path) else []
                left = float(cap) - spend(ledger) - pending
            msg = _video_one(a, d, p, shots, takes, media, V, E, sid, left)
            print(msg)
        except SystemExit as e:
            print(e)
    if a.wait and not a.dry_run:
        for r in V.collect(d, p["_clips"], E, os.path.join(d, "takes.csv"), wait=a.wait, version=p.get("_version") or ""):
            print("  ", *r)


def cmd_collect(a):
    sys.path.insert(0, HERE)
    import videogen as V
    d, p, shots, edit, takes, media = load(a.id)
    os.makedirs(p["_clips"], exist_ok=True)
    res = V.collect(d, p["_clips"], env(), os.path.join(d, "takes.csv"), wait=a.wait, version=p.get("_version") or "")
    for r in res:
        print(*r)
    if not res:
        print("no jobs")
    done = [r[0] for r in res if len(r) >= 2 and r[1] == "downloaded"]
    if done and not getattr(a, "from_ui", False):
        try:                      # same as Studio's own collector: a shot with a new clip moves to "clips to review"
            import ui as U
            for sid in done:
                U._set_status_if(a.id, sid, ("planned", "idea", "framed", "stills_ready", "stills_approved"), "motion_ready")
        except Exception as e:
            print(f"(status not updated: {e})")


def _imgs():
    sys.path.insert(0, HERE)
    import images as I
    return I


def _prompts_yaml(d):
    f = os.path.join(d, "prompts.yaml")
    return (yload(f) or {}) if os.path.exists(f) else {}


def cmd_prompts(a):
    d, p, shots, edit, takes, media = load(a.id)
    _imgs().cmd_prompts(d, p, _prompts_yaml(d), shots, media, a.key)


def cmd_ingest(a):
    d, p, shots, edit, takes, media = load(a.id)
    _imgs().cmd_ingest(d, p, media, a.key, os.path.join(d, "takes.csv"), shot_ids=[x["id"] for x in shots], shots=shots,
                       keys=list((_prompts_yaml(d).get("prompts") or {}).keys()) + [str(m.get("id")) for m in p.get("masters") or [] if isinstance(m, dict)],
                       by_name=True if getattr(a, "by_name", False) else None)


def bible_characters(d):
    """Characters in bibles/characters.yaml -> {id: entry} (a mapping or a list of entries with id/name)."""
    f = os.path.join(d, "bibles", "characters.yaml")
    try:
        ch = (yload(f) or {}).get("characters") if os.path.exists(f) else None
    except Exception:
        ch = None
    if isinstance(ch, dict):
        return {str(k): v for k, v in ch.items()}
    if isinstance(ch, list):
        return {str(x.get("id") or x.get("name")): x for x in ch if isinstance(x, dict) and (x.get("id") or x.get("name"))}
    return {}


def _before_refs(p, d, s, files):
    """True when a shot shows people with approved references and every one of its stills is older than the newest of
    those references (made while Studio was guessing their faces)."""
    who = set((s.get("emotion") or {}) if isinstance(s.get("emotion"), dict) else []) | set((s.get("blocking") or {}) if isinstance(s.get("blocking"), dict) else [])
    ts = []
    for m in p.get("masters") or []:
        if isinstance(m, dict) and m.get("approved") and str(m.get("id")) in who and m.get("file"):
            f = m["file"] if os.path.isabs(m["file"]) else os.path.join(d, m["file"])
            if os.path.exists(f):
                ts.append(os.path.getmtime(f))
    return bool(ts) and all(os.path.getmtime(f) < max(ts) for f in files if os.path.exists(f))


def _before_decision(s, files):
    """True when the shot has a decision saved in Studio (decision_at) and every still is older than it: they were made
    for a shot that has since been changed, so the next step is a remake, not a check (Dec 7, 罗真与杨也 S09)."""
    at = s.get("decision_at")
    try:
        t = datetime.datetime.fromisoformat(str(at)).timestamp() if at else None
    except ValueError:
        t = None
    return bool(t) and all(os.path.getmtime(f) < t for f in files if os.path.exists(f))


def after_refs(p, d, s, files):
    """A shot's stills minus those made before its people's approved references, when newer ones exist (the old ones
    guessed the faces: not worth checking, fixing or approving)."""
    if not files or not _before_refs(p, d, s, [files[0]]) and not any(_before_refs(p, d, s, [f]) for f in files):
        return files
    newer = [f for f in files if not _before_refs(p, d, s, [f])]
    return newer or files


def cast_name(raw):
    """'罗真 (background, unaware)', '罗真 <dash> lead', '罗真, lead', '罗真：主角' -> '罗真'."""
    name = re.split(r"\s*[\u2014\u2013]\s*|\s+-\s+|[\uff08(,\uff0c:\uff1a\u3001/;\uff1b]", str(raw or ""), maxsplit=1)[0]
    return name.strip()


def recurring_cast(d):
    """Everyone listed in two or more beats of the structured script (source/script-spec.yaml) -> {name: beats}."""
    f = os.path.join(d, "source", "script-spec.yaml")
    try:
        beats = (yload(f) or {}).get("beats") or [] if os.path.exists(f) else []
    except Exception:
        beats = []
    count = {}
    for beat in beats:
        if not isinstance(beat, dict):
            continue
        cast = beat.get("characters") or []
        if isinstance(cast, str):        # "罗真、杨也" written as one string
            cast = re.split(r"[,\uff0c\u3001/;\uff1b]", cast)
        names = {cast_name(x) for x in cast if isinstance(x, str)}
        for name in names:
            if name:
                count[name] = count.get(name, 0) + 1
    return {name: n for name, n in count.items() if n >= 2}


def reference_for(name, p, d):
    """The approved reference picture for one character, or None. A picture counts when its id is the character's
    name or a bible alias, when it was added for that character (character:), or when the bible card names it."""
    cards = bible_characters(d)
    card = cards.get(name)
    if card is None:
        card = next((c for c in cards.values() if isinstance(c, dict) and name in (c.get("aliases") or [])), None)
        name = next((k for k, c in cards.items() if c is card), name) if card is not None else name
    names = {str(x).lower() for x in {name} | set((card or {}).get("aliases") or [] if isinstance(card, dict) else [])}
    linked = (card or {}).get("master") if isinstance(card, dict) else None
    for m in p.get("masters") or []:
        if isinstance(m, dict) and m.get("approved") is True and (str(m.get("id")).lower() in names or str(m.get("character") or "").lower() in names
                                                                  or (linked and m.get("id") == linked)):
            return m
    return None


def in_bible(name, d):
    cards = bible_characters(d)
    return name in cards or any(isinstance(c, dict) and name in (c.get("aliases") or []) for c in cards.values())


def recurring_without_reference(d, p):
    """Recurring characters (two or more beats, animals included) with no approved reference picture (Grace, Dec 10).
    The plan cannot be approved while this list is not empty; nobody can waive it for cost."""
    return [(name, n) for name, n in sorted(recurring_cast(d).items(), key=lambda kv: (-kv[1], kv[0])) if not reference_for(name, p, d)]


def refs_needed(p, shots, d):
    """Bible characters who appear in a live shot (emotion or blocking), or in two or more beats of the structured
    script, and have no approved reference image."""
    seen = []
    for s in shots:
        if s.get("status") == "cut" or edit_made(s):
            continue
        for k in list((s.get("emotion") or {}) if isinstance(s.get("emotion"), dict) else []) + list((s.get("blocking") or {}) if isinstance(s.get("blocking"), dict) else []):
            if k not in seen:
                seen.append(k)
    seen += [name for name, _ in recurring_without_reference(d, p) if name not in seen]
    chars = bible_characters(d)
    return [c for c in chars if c in seen and not reference_for(c, p, d)]


def cmd_charref(a):
    d, p, shots, edit, takes, media = load(a.id)
    cap = p.get("project", {}).get("budget_cap_usd")
    left = (float(cap) - spend(takes)) if cap is not None else None
    entry = bible_characters(d).get(a.char)
    if entry is None:
        sys.exit(f"no character {a.char} in bibles/characters.yaml")
    _imgs().cmd_charref(d, p, media, a.char, entry, env(), left, os.path.join(d, "takes.csv"), n=a.n)


def cmd_frames(a):
    d, p, shots, edit, takes, media = load(a.id)
    cap = p.get("project", {}).get("budget_cap_usd")
    left = (float(cap) - spend(takes)) if cap is not None else None
    _imgs().cmd_frames(d, p, _prompts_yaml(d), shots, media, a.shot, "end" if a.end else "start", a.n, env(), left,
                       os.path.join(d, "takes.csv"), fix=(a.fix[0], a.fix[1], list(getattr(a, "fix_ref", None) or [])) if a.fix else None, dry=a.dry_run,
                       model=getattr(a, "model", None))


def cmd_version(a):
    d, p, shots, edit, takes, media = load(a.id)
    vs = [v["id"] for v in p.get("project", {}).get("versions") or []]
    if not a.name:
        print("versions:", ", ".join(vs) or "none", "| active:", p.get("_version"))
        return
    if a.name not in vs:
        sys.exit(f"unknown version {a.name}; known: {vs}")
    f = os.path.join(d, "project.yaml")
    t = open(f, encoding="utf-8").read()
    if re.search(r"^  active_version:.*$", t, re.M):
        t = re.sub(r"^  active_version:.*$", f"  active_version: {a.name}", t, flags=re.M)
    else:
        t = t.replace("  versions:", f"  active_version: {a.name}          # which version commands work on (lgc.py version <id> <name>)\n  versions:", 1)
    open(f, "w", encoding="utf-8").write(t)
    for sub in ("stills", "clips", "renders", "qc"):
        os.makedirs(os.path.join(media, a.name, sub), exist_ok=True)
    print(f"active version: {a.name}")


def cmd_beats(a):
    d, p, shots, edit, takes, media = load(a.id)
    if not is_mv(p):
        sys.exit("beats is part of the music_video module; this project is " + str(p.get("project", {}).get("format")))
    song = p.get("song") or {}
    length = float(song.get("section_seconds") or a.length or 60)
    if a.tap:
        import time as _t
        print("Play the sound from its start. Press Enter on every beat (16+ taps), then type q and Enter.")
        t0 = None
        taps = []
        while True:
            x = input()
            now = _t.time()
            if x.strip().lower() == "q":
                break
            if t0 is None:
                t0 = now - (a.offset or 0)
            taps.append(now - t0)
        if len(taps) < 4:
            sys.exit("need at least 4 taps")
        gaps = sorted(b - c for c, b in zip(taps, taps[1:]))
        bpm = round(60 / gaps[len(gaps) // 2], 1)
        down = round(taps[0], 2)
    else:
        if not a.bpm:
            sys.exit("give --bpm and --downbeat, or use --tap")
        bpm, down = a.bpm, (a.downbeat or 0.0)
    step = 60.0 / bpm
    beats = []
    t = down
    while t - step >= 0:
        t -= step
    while t <= length:
        beats.append(round(t, 3))
        t += step
    out = os.path.join(d, "source", "beats.yaml")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    k0 = min(range(len(beats)), key=lambda i: abs(beats[i] - down)) if beats else 0
    bars = [b for i, b in enumerate(beats) if (i - k0) % 4 == 0]
    yaml.safe_dump({"bpm": bpm, "downbeat": down, "length": length, "beats": beats, "bars": bars,
                    "set": datetime.date.today().isoformat(), "method": "tap" if a.tap else "bpm+downbeat"},
                   open(out, "w", encoding="utf-8"), sort_keys=False)
    f = os.path.join(d, "project.yaml")
    t = open(f, encoding="utf-8").read()
    t = re.sub(r"^  beat_grid:.*$", f"  beat_grid: {{bpm: {bpm}, downbeat: {down}, file: source/beats.yaml}}", t, count=1, flags=re.M)
    open(f, "w", encoding="utf-8").write(t)
    print(f"{bpm} bpm, downbeat {down} s, {len(beats)} beats in {length:.0f} s -> {out}")


FORMATS = ["music_video", "narrative_short", "pov_short", "explainer", "fight"]


def story_rubric(p):
    f = os.path.join(ROOT, "rules", "story-check.yaml")
    R = (yload(f) or {}) if os.path.exists(f) else {}
    project = p.get("project") or {}
    fmt = project.get("format")
    rubric = (R.get("formats") or {}).get(fmt) or {}
    checks = R.get("modules") or {}
    extras = [q for module in project.get("modules") or [] for q in checks.get(module) or []]
    if rubric and extras:
        rubric = {**rubric, "questions": (rubric.get("questions") or []) + extras}
    return fmt, rubric, R.get("common") or []


def cmd_storycheck(a):
    """Prints the packet a Claude chat uses to write structure/story-check.md (format-aware rubric + story + shots)."""
    d, p, shots, edit, takes, media = load(a.id)
    fmt, rub, common = story_rubric(p)
    if not rub:
        sys.exit(f"no story-check rubric for format {fmt}; add it to rules/story-check.yaml")
    print(f"# Story check request: {p['project'].get('title')} ({a.id}) · {rub.get('label', fmt)}\n")
    print(f"Write the result to projects/{a.id}/structure/story-check.md. Lens: {rub.get('weigh', '')}")
    if rub.get("weigh_less"):
        print("Weigh less: " + "; ".join(rub["weigh_less"]))
    print("\n## Questions (pass / flag / n/a each)")
    for q in rub.get("questions") or []:
        print(f"- [{q['id']}] {q['q']}")
    print("\n## Always\n" + "\n".join(f"- {c}" for c in common))
    for f in ("structure/story.md", "structure/script.md", "source/script-text.txt", "source/script.txt", "bibles/characters.md"):
        fp = os.path.join(d, f)
        if os.path.exists(fp):
            print(f"\n## {f}\n" + open(fp, encoding="utf-8").read())
    if is_mv(p):
        print("\n## song.lines\n" + yaml.safe_dump((p.get("song") or {}).get("lines") or [], allow_unicode=True, sort_keys=False))
    print("\n## shots")
    for s in shots:
        print(f"- {s['id']} {s.get('time')} tier {s.get('tier')} | {s.get('beat')} | {s.get('lyric') or ''} | {s.get('framing')} | {s.get('subject_action')}"
              + (f" | Grace's feeling: {s['intent']}" if s.get("intent") else ""))


def cmd_beatmap(a):
    import fight_wiring

    d, p, shots, *_ = load(a.id)
    if not fight_wiring.enabled(p):
        sys.exit("Turn on the fight module for this project first.")
    beats = []
    guide = os.path.join(d, "source", "beats.yaml")
    if os.path.isfile(guide):
        beat_data = yload(guide) or {}
        if isinstance(beat_data, dict):
            beats = [x for x in beat_data.get("beats") or [] if type(x) in (int, float)]
    text = fight_wiring.draft_table(shots, beats)
    if a.write:
        path = os.path.join(d, "structure", "beat-map.md")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        try:
            with open(path, "x", encoding="utf-8") as file:
                file.write(text)
        except FileExistsError:
            sys.exit("A beat map already exists. Review and merge the suggested rows by hand.")
        print(path)
    else:
        print(text, end="")


def cmd_ui(a):
    sys.path.insert(0, HERE)
    import ui
    ui.serve(a.id, a.port, open_browser=not a.no_open)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    i = sp.add_parser("init"); i.add_argument("id"); i.add_argument("--title", required=True)
    i.add_argument("--target", type=int, default=40); i.add_argument("--budget", type=float, default=15)
    i.add_argument("--media"); i.add_argument("--format", default="music_video"); i.set_defaults(f=cmd_init)
    for name, fn in [("status", cmd_status), ("brief", cmd_brief)]:
        s = sp.add_parser(name); s.add_argument("id"); s.set_defaults(f=fn)
    c = sp.add_parser("contact"); c.add_argument("id"); c.add_argument("kind", nargs="?", default="stills", choices=["stills", "clips"]); c.set_defaults(f=cmd_contact)
    q = sp.add_parser("qc"); q.add_argument("id"); q.add_argument("clip"); q.add_argument("--step", type=float, default=0.5); q.set_defaults(f=cmd_qc)
    r = sp.add_parser("render"); r.add_argument("id"); r.add_argument("--preview", action="store_true"); r.set_defaults(f=cmd_render)
    j = sp.add_parser("joins"); j.add_argument("id"); j.set_defaults(f=cmd_joins)
    b = sp.add_parser("blocking"); b.add_argument("id"); b.add_argument("--maps", action="store_true"); b.set_defaults(f=cmd_blocking)
    ss = sp.add_parser("scenesheet"); ss.add_argument("id"); ss.add_argument("--scene"); ss.set_defaults(f=cmd_scenesheet)
    v = sp.add_parser("video"); v.add_argument("id"); v.add_argument("shot", nargs="?"); v.add_argument("--batch")
    v.add_argument("--model", choices=["wan3", "kling4", "seedance2", "seedance25", "seedance_dreamina", "eigen_h3", "eigen_h3_pro"]); v.add_argument("--provider", choices=["atlas", "fal", "eigen", "dreamina"])
    v.add_argument("--start"); v.add_argument("--end"); v.add_argument("--prompt"); v.add_argument("--duration", type=int)
    v.add_argument("--res", default="720p"); v.add_argument("--allow-1080", action="store_true"); v.add_argument("--seed", type=int)
    v.add_argument("--expand", choices=["on", "off"], help="Eigen prompt expansion for this run (default: EIGEN_USE_PE in .env)")
    v.add_argument("--max-cost", type=float); v.add_argument("--dry-run", action="store_true"); v.add_argument("--payload", action="store_true", help="with --dry-run, Dreamina: print what would be sent (masters, prompt, credits); no network"); v.add_argument("--test", action="store_true")
    v.add_argument("--no-audio", dest="audio", action="store_false", help="ask for a silent clip (default keeps the model's sound; Wan charges the same either way)");
    v.add_argument("--again", action="store_true"); v.add_argument("--force", action="store_true"); v.add_argument("--wait", type=int, default=0)
    v.set_defaults(f=cmd_video)
    co = sp.add_parser("collect"); co.add_argument("id"); co.add_argument("--wait", type=int, default=0); co.set_defaults(f=cmd_collect)
    vv = sp.add_parser("version"); vv.add_argument("id"); vv.add_argument("name", nargs="?"); vv.set_defaults(f=cmd_version)
    bt = sp.add_parser("beats"); bt.add_argument("id"); bt.add_argument("--bpm", type=float); bt.add_argument("--downbeat", type=float)
    bt.add_argument("--tap", action="store_true"); bt.add_argument("--offset", type=float, default=0.0); bt.add_argument("--length", type=float)
    bt.set_defaults(f=cmd_beats)
    pr = sp.add_parser("prompts"); pr.add_argument("id"); pr.add_argument("key"); pr.set_defaults(f=cmd_prompts)
    ig = sp.add_parser("ingest")
    ig.add_argument("id")
    ig.add_argument("key", nargs="?", help="File every image under this key, unless --by-name is set")
    ig.add_argument("--by-name", action="store_true", help="Use recognized filenames first and the key only as a fallback")
    ig.set_defaults(f=cmd_ingest)
    fr = sp.add_parser("frames"); fr.add_argument("id"); fr.add_argument("shot", nargs="?"); fr.add_argument("--end", action="store_true")
    fr.add_argument("--n", type=int, default=1); fr.add_argument("--fix", nargs=2, metavar=("FILE", "INSTRUCTION"))
    fr.add_argument("--fix-ref", action="append", default=[], help="with --fix: a reference image attached after the one to edit (repeat)")
    fr.add_argument("--model", help="still model: openai_flare, openai_sunburst or atlas_flare (rules/models.yaml images)")
    fr.add_argument("--dry-run", action="store_true"); fr.set_defaults(f=cmd_frames)
    cr = sp.add_parser("charref"); cr.add_argument("id"); cr.add_argument("char"); cr.add_argument("--n", type=int, default=1)
    cr.set_defaults(f=cmd_charref)
    gr = sp.add_parser("group"); gr.add_argument("id"); gr.add_argument("group", nargs="?"); gr.add_argument("--model", choices=["wan3", "kling4", "seedance2", "seedance25", "seedance_dreamina", "eigen_h3", "eigen_h3_pro"])
    gr.add_argument("--provider", choices=["atlas", "fal", "eigen", "dreamina"]); gr.add_argument("--duration", type=int); gr.add_argument("--dry-run", action="store_true")
    gr.add_argument("--again", action="store_true"); gr.add_argument("--force", action="store_true"); gr.add_argument("--show", action="store_true"); gr.set_defaults(f=cmd_group)
    sc = sp.add_parser("storycheck"); sc.add_argument("id"); sc.set_defaults(f=cmd_storycheck)
    bm = sp.add_parser("beatmap")
    bm.add_argument("id")
    bm.add_argument("--write", action="store_true", help="Save a draft only if the project has no beat map")
    bm.set_defaults(f=cmd_beatmap)
    u = sp.add_parser("ui"); u.add_argument("id"); u.add_argument("--port", type=int, default=8777); u.add_argument("--no-open", action="store_true"); u.set_defaults(f=cmd_ui)
    g = sp.add_parser("gen"); g.add_argument("id"); g.add_argument("key"); g.add_argument("--n", type=int, default=2)
    g.add_argument("--model", default="flux-2-dev"); g.add_argument("--ref", action="append"); g.add_argument("--seed", type=int)
    g.add_argument("--steps", type=int, default=28); g.set_defaults(f=cmd_gen)
    import edittools   # lgc.py check (export check) and lgc.py card (HyperFrames title cards)
    edittools.register(sp, load, TPL)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
