#!/usr/bin/env python3
"""lolitagc local app: one window for a project.

    python3 bin/lgc.py ui <id> [--port 8777] [--no-open]

Reads and writes the same files as the CLI, so the app, the CLI and any chat see one truth:
  reads   project.yaml, shots.yaml, scenes.yaml, takes.csv, jobs.jsonl, prompts.yaml, media folders
  writes  review.yaml        approvals per version (keeper_still, end_frame_file, keeper_clip, status, review_note)
          takes.csv          keeper / reject columns of existing rows
          media/inbox        images dropped in from ChatGPT
  runs    the existing commands (ingest, blocking --maps, version); paid steps (frames, video) only after
          an estimate and a one-time confirmation, through the CLI so its budget checks apply; finished clips
          are collected every 20 s while any are generating.
Room tab: /api/room* and /api/team* are handled by bin/room.py (seats are headless Claude Code calls on Grace's plan).
Every POST must come from Studio's own page (Origin check) or from a tool that sends no Origin (curl, the CLI).
Local only: binds 127.0.0.1. Standard library + pyyaml + Pillow (thumbnails).
"""
import contextlib, csv, shutil, datetime, hashlib, io, json, os, re, subprocess, sys, threading, time, urllib.parse, webbrowser
import tempfile
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lgc  # noqa: E402
import room  # noqa: E402  (Studio Room: bin/room.py)
import roomapply  # noqa: E402  (Room cards: apply, undo, dismiss; bin/roomapply.py)
import edit_engine  # noqa: E402  (the one render engine, auto-edit Phase 1, Nov 30)
import edit_model  # noqa: E402  (edit/edit.yaml, migration)
import autoedit  # noqa: E402  (auto-edit Phase 2: song, direction, repair pass, plan card, inbox)
import music_bank  # noqa: E402  (AGE-462: the music bank)
import debrief  # noqa: E402  (AGE-418: the end-of-film debrief)
import still_keeps  # noqa: E402  (AGE-459: keep a still, with its prompt and why)
import moments  # noqa: E402  (Weekly moments store, AGE-452)
import moments_fetch  # noqa: E402  (Weekly moments fetch and match, AGE-451, AGE-453)
import character_bibles  # noqa: E402
import edit_learning  # noqa: E402
import audience  # noqa: E402
import audience_jobs  # noqa: E402
import audience_tests  # noqa: E402
import demand_workspace  # noqa: E402
import capability_tasks  # noqa: E402
import capability_runner  # noqa: E402
import approvals  # noqa: E402  (who approved what; only Grace overrides, Dec 9)
import knowledge_feedback  # noqa: E402
import knowledge_health_service  # noqa: E402
import reference_study  # noqa: E402
import story_review  # noqa: E402
import studio_routes  # noqa: E402
import studio_preproduction_routes  # noqa: F401,E402 (registers modular routes)
import story_concept_routes  # noqa: F401,E402 (Stage E: story concept drafts Grace approves)
from studio_files import append_jsonl, atomic_write, take_lock  # noqa: E402

IMG = (".png", ".jpg", ".jpeg", ".webp")


def code_sig():
    """Newest change to the pipeline code; Studio.app restarts the server when this moves."""
    # Dec 8: only the program files. rules/*.yaml are read from disk on each call, and another chat editing a rule used to flag
    # the server stale, so the Dock restarted it in the middle of a running task ("interrupted: Studio restarted while it was working").
    fs = [os.path.join(HERE, f) for f in os.listdir(HERE) if f.endswith(".py")]
    return max(os.path.getmtime(f) for f in fs)


START_SIG = code_sig()
LOCK = threading.RLock()        # re-entrant: the Room's Apply holds it while it calls set_shot_field (2026-11-28)


# ---------------------------------------------------------------- state
def _run(fn, *args, **kw):
    """Call a CLI function, capture what it prints. SystemExit messages come back as errors."""
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            r = fn(*args, **kw)
        return True, buf.getvalue(), r
    except SystemExit as e:
        return False, buf.getvalue() + (str(e.code) if e.code not in (None, 0) else ""), None
    except Exception as e:  # surface, never crash the server
        return False, buf.getvalue() + f"{type(e).__name__}: {e}", None


def _files(dirs, pat, exts, names=None):
    out, seen = [], set()
    for dd in dirs:
        if dd and (dd in names if names is not None else os.path.isdir(dd)):
            for f in (names[dd] if names is not None else os.listdir(dd)):
                fp = os.path.join(dd, f)
                if pat.match(f) and f.lower().endswith(exts) and fp not in seen:
                    seen.add(fp)
                    out.append(fp)
    return sorted(out, key=lambda x: os.path.getmtime(x), reverse=True)


def _abs(d, p, media, f):
    if not f:
        return None
    f = str(f)
    if os.path.isabs(f):
        return f if os.path.exists(f) else None
    for base in (p.get("_stills_v"), os.path.join(media, "stills"), p.get("_clips"), d, media):
        if base and os.path.exists(os.path.join(base, f)):
            return os.path.join(base, f)
    return None


# ---------- slice 1 (Nov 27): stills check per shot, rules by tab, pipeline wording for Grace ----------
def stills_check(d, media_dirs=(), shots=None, verdicts=None):
    """Per shot, the stills-check verdict for its CURRENT stills (lgc.stills_verdicts: rows for rejected or superseded
    stills do not count; start and end apart in by_kind), the still cell, the check's date, and stale=True when a
    current still came in after the check (lgc.newer_than_check: by the picture or the version names, never by the
    file date)."""
    V = verdicts if verdicts is not None else lgc.stills_verdicts(d, shots, [x for x in media_dirs if x] or None)
    out = {}
    for sid, v in V.items():
        cur = v.get("current") or {}
        dirs = [x for x in media_dirs if x]
        newer = False
        for n in [x for x in cur.values() if x]:
            fp = next((os.path.join(dd, n) for dd in dirs if os.path.exists(os.path.join(dd, n))), None)
            if fp and lgc.newer_than_check(v, fp):
                newer = True
        bk = v.get("by_kind") or {}
        out[sid] = {"verdict": v["verdict"], "still": v.get("still", ""), "file": v["file"], "date": v.get("day") or "",
                    "by_kind": bk if len(set(bk.values())) > 1 else {}, "stale": newer}
    return out


_LESSON_PHASE_TABS = {"intent": ["story"], "source": ["story"], "structure": ["story"], "continuity": ["refs", "bridge"],
                      "plan": ["shots", "scenes", "beats"], "produce": ["shots", "bridge", "beats"], "edit": ["cut"],
                      "release": ["cut"], "learn": ["cut"]}
_LESSON_WORDS = [      # strong words only: a rule that names everything would show on every tab
    (("still", "chatgpt", "portrait", "headroom", "start frame", "end frame"), ("shots", "bridge")),
    (("master", "turnaround", "costume", "signature", "character sheet", "reference image"), ("refs",)),
    (("beat take", "one take", "group"), ("beats",)),
    (("clip", "motion prompt", "kling", "wan", "eigen", "seedance", "camera move"), ("shots",)),
    (("edit", "export", "join", "transition", "caption", "post", "tiktok", "assembly", "final cut"), ("cut",)),
    (("story", "script", "song", "lyric", "hook", "audience", "treatment"), ("story",)),
    (("blocking", "geography", "axis", "sun", "eyeline", "layout line", "scene sheet"), ("scenes",)),
]


def lesson_tabs(l):
    """Which Studio tabs a lesson is about: its phase trigger, shot-level triggers, and words in the rule."""
    t = l.get("trigger") or {}
    tabs = set(_LESSON_PHASE_TABS.get(t.get("phase"), []))
    if any(k in t for k in ("tier", "risk_tag", "field_empty", "model")):
        tabs.add("shots")
    r = str(l.get("rule") or "").lower()
    for words, ts in _LESSON_WORDS:
        if re.search(r"\b(" + "|".join(re.escape(w) for w in words) + r")(s|es|ed|ing)?\b", r):
            tabs.update(ts)
    return sorted(tabs)


def lesson_whose(l):
    ev = str(l.get("evidence") or "")
    if ev == "standing":
        return "your rule"
    if l.get("confirmed") is False:
        return "Claude's guess, not confirmed" + (f" ({ev})" if ev and ev != "none" else "")
    return "confirmed" + (f", {ev}" if ev else "")


_PLAIN = [
    (re.compile(r"identical job already (\w+) \(([^)]*)\)\. Use --again for another take\.?"),
     lambda m: f"The same clip was already {m.group(1)} ({m.group(2)}). Press \u201cIt's a new take: allow it\u201d for another take."),
    (re.compile(r"\s*\((?:needs [^)]*, )?or --force\)"), ""),
    (re.compile(r"[,;]?\s*(?:or|then)\s+(?:run\s+|paste\s+)?`(?:python3 )?(?:bin/)?lgc\.py[^`]*`(?:\s+into a Claude chat)?"), ""),
    (re.compile(r"`(?:python3 )?(?:bin/)?lgc\.py ([a-z]+)[^`]*`"), lambda m: f"the {m.group(1)} step"),
    (re.compile(r"(^|[\s(])--[a-z][\w-]*"), lambda m: m.group(1)),
]


def plain_msg(t):
    """A pipeline message rewritten for Grace: no CLI flags, no `lgc.py ...` commands."""
    t = str(t or "")
    for rx, rep in _PLAIN:
        t = rx.sub(rep, t)
    return re.sub(r"\s+([,.;:)])", r"\1", re.sub(r"\(\s*\)", "", t)).replace("  ", " ").strip()


STILL_KEY = re.compile(r"^[A-Za-z]{1,4}\d{1,3}[a-z]?_(start|end)$")
STILLS_CODEX_LOCK = threading.Lock()


def stills_job(pid, body):
    """Make ChatGPT job: runs bin/stillsjob.py for the picked still keys. Writes only the job file
    (projects/<id>/structure/stills-job-<date>-<keys>.md). Stills it cannot include are listed with the reason."""
    keys = list(dict.fromkeys(str(k).strip() for k in (body.get("keys") or []) if str(k).strip()))
    if not keys:
        return {"ok": False, "msg": "Pick at least one still.", "skipped": [], "notes": []}
    bad = [k for k in keys if not STILL_KEY.match(k)]
    if bad or len(keys) > 80:
        return {"ok": False, "msg": ("Not still names: " + ", ".join(bad[:5])) if bad else "At most 80 stills in one job.", "skipped": [], "notes": []}
    import stillsjob as SJ
    made_inbox = False
    media = lgc.load(pid)[5]
    if media and os.path.isdir(media) and not os.path.isdir(os.path.join(media, "inbox")):
        os.makedirs(os.path.join(media, "inbox"), exist_ok=True)       # where ChatGPT saves the stills (an empty folder, no file)
        made_inbox = True
    with LOCK:
        ok, out, res = _run(SJ.build_job, pid, keys)
    if made_inbox and not (ok and res and res[0]):
        with contextlib.suppress(OSError):
            os.rmdir(os.path.join(media, "inbox"))                      # nothing written: leave the project as it was
    if not ok or not res:
        last = (out or "").strip().splitlines()
        return {"ok": False, "msg": plain_msg(last[-1] if last else "the job could not be written"), "skipped": [], "notes": []}
    path, _text, warns, notes, _d = res
    skipped = []
    for w in warns:
        k, _, why = str(w).partition(": ")
        skipped.append({"key": k if k in keys else "", "why": plain_msg(why.replace(" Left out of this job.", "").strip() if k in keys else w)})
    gone = {x["key"] for x in skipped}
    included = [k for k in keys if k not in gone]
    if not path:
        return {"ok": False, "msg": "No still could go into a job; nothing was written.", "skipped": skipped, "notes": [plain_msg(n) for n in notes]}
    mac = SJ.to_mac(path) or path
    try:
        requests = json.loads(Path(path + ".requests.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        requests = {}
    notes = [plain_msg(n) for n in notes] + (["Made the project's empty inbox folder (media/inbox), where ChatGPT saves the stills."] if made_inbox else [])
    return {"ok": True, "path": mac, "local": path, "paste": SJ.paste_line(mac), "included": included, "skipped": skipped,
            "notes": notes, "requests": requests}


def start_stills_codex(pid, body):
    import stills_codex
    import videogen

    with STILLS_CODEX_LOCK:
        if any(t["pid"] == pid and t["kind"] == "stills_codex" and t["state"] == "running" for t in TASKS):
            return {"ok": False, "msg": "This project already has a ChatGPT stills run."}
        d, p, _, _, _, media = lgc.load(pid)
        job = stills_job(pid, body)
        if not job["ok"]:
            return job
        env = room.child_env()
        env = {name: value for name, value in env.items()
               if not name.startswith(("OPENAI_", "CODEX_API_", "CHATGPT_"))}
        command, notice = stills_codex.signed_in(env)
        if not command:
            return {**job, "notice": notice}
        reservation = stills_codex.reserve(d)
        if not reservation:
            return {**job, "notice": "A ChatGPT stills run still holds this project's workspace. Try again when it stops."}
        receipt = "stills-" + os.urandom(12).hex()
        started = datetime.datetime.now().isoformat(timespec="seconds")
        try:
            with videogen.jobs_lock(d):
                rows = videogen.read_jobs(d)
                for row in rows:
                    if row["state"] == "stills_running":
                        row.update(state="stills_interrupted", msg="Studio closed before this run reported its results.")
                rows.append({"pid": receipt, "kind": "stills", "provider": "codex", "shot": "", "state": "stills_running",
                             "keys": job["included"], "version": p.get("_version"), "submitted": started, "cost_usd": 0})
                videogen.write_jobs(d, rows)
        except BaseException:
            reservation.close()
            raise
        inbox = Path(media) / "inbox"

        def publish(key, image):
            with tempfile.NamedTemporaryFile(dir=inbox, suffix=".part") as handle:
                with image.open("rb") as source:
                    shutil.copyfileobj(source, handle)
                handle.flush()
                try:
                    os.link(handle.name, inbox / (key + ".png"))
                except FileExistsError:
                    return False
            return True

        def complete():
            made, notice = stills_codex.run(command, env, job, publish, reservation=reservation)
            left = [key for key in job["included"] if key not in made]
            messages = [notice] if notice else []
            if made:
                with LOCK:
                    if lgc.load(pid)[1].get("_version") != p.get("_version"):
                        messages.append("The project version changed. These images are in the inbox.")
                        notice = messages[-1]
                    else:
                        request_log = {"requests": job["requests"]} if job.get("requests") else {}
                        filed = ingest(pid, None, ready_files={key + ".png" for key in made}, **request_log)
                        messages.append(("Ready to review: " if filed["ok"] else "Saved in the inbox: ") + ", ".join(made) + ".")
                        if not filed["ok"]:
                            notice = messages[-1]
            if left:
                messages.append("Still missing: " + ", ".join(left) + ".")
            state = "done" if not left and not notice else "partial" if made else "failed"
            return state, " ".join(messages), made, left

        def run():
            try:
                state, msg, made, left = complete()
            except Exception:
                state, msg, made, left = "failed", "Studio could not finish filing the stills. Check the inbox.", [], job["included"]
            try:
                videogen.update_job(d, receipt, state="stills_" + state, msg=msg, made=made, missing=left,
                                    finished=datetime.datetime.now().isoformat(timespec="seconds"))
            finally:
                reservation.close()
            return state == "done", msg

        task = _task(pid, "", "stills_codex", "Making " + ", ".join(job["included"]), 0, run)
        task.update(keys=job["included"], receipt=receipt)
        return {**job, "task": task["id"]}


def _flags(d, p, shots):
    try:
        import blocking as B
        scenes = B.load_scenes(d, aspect=p["_aspect"] if p.get("_version") else None)
        if not scenes:
            return {}, []
        names = {}
        for sc in scenes.values():
            names.update(sc.get("cast") or {})
        iss = B.check(scenes, shots, names)
    except Exception as e:
        return {}, [("blocking", f"check failed: {e}")]
    by = {}
    for i, m in iss:
        for sid in set(re.findall(r"[A-Z]+\d+(?:-\d+)?[a-z]?", str(i))):
            by.setdefault(sid, []).append(f"{i}: {m}")
    return by, iss


# ---------------------------------------------------------------- craft hints (automatic, never blocking; craft-notes notes 3, 7, 10, 13, 18)
_MOVES = {"push in": ["push in", "pushes in", "push-in", "dolly in", "dollies in", "zoom in", "zooms in", "moves closer", "creeps in", "推近", "推进"],
          "pull back": ["pull back", "pulls back", "pull out", "pulls out", "dolly out", "dollies out", "zoom out", "zooms out", "拉远"],
          "orbit": ["orbit", "arc around", "arcs around", "circles", "环绕"],
          "pan or tilt": [" pan ", "pans ", "tilt", "whip pan", "rotates", "摇镜", "摇摄", "横摇", "轻摇", "向左摇", "向右摇"],
          "crane": ["crane", "rises above", "rises over", "boom up", "升镜", "升降镜头", "镜头升起"],
          "tracking": ["tracking", "tracks", "follows", "follow shot", "跟拍", "跟随"]}
_MOTION = ["move", "moving", "walk", "run", "rush", "charge", "strike", "swing", "leap", "jump", "dive", "spin", "turn", "rise", "fall",
           "flash", "lightning", "explod", "burst", "shatter", "boil", "steam", "whip", "sweep", "fly", "flies", "drift", "lift", "raise",
           "open", "close", "pull", "push", "wipe", "gust", "wave", "ripple", "crack", "surge", "blast", "dolly", "pan", "orbit", "track", "zoom", "crane", "tilt"]
_VAGUE = ["cinematic", "epic", "dynamic", "dramatic", "beautiful", "stunning", "电影感", "大片"]
_CROWD = ["crowd", "army", "ranks", "soldiers", "warriors", "villagers", "dozens", "hundreds", "军", "群"]
_CONTACT = ["strikes his", "strikes her", "hits him", "hits her", "grabs", "grab ", "embrace", "hug", "kiss", "punch", "kicks", "clash", "hand on his", "hand on her", "catches her", "catches him"]
_BODY = ["runs at", "runs toward", "runs towards", "runs across", "running at", "running toward", "sprints", "leaps", "jumps", "spins", "somersault", "cartwheel", "fights", "fighting", "kicks"]


def _framing_code(s):
    return (str(s.get("framing") or "").split(",")[0].split()[0:1] or [""])[0].upper()


def _camera_moves(prompt):
    """Find affirmative camera moves within each instruction clause."""
    parts = re.split(r"[。；;，,\n]+|\b(?:then|but)\b|(?:随后|然后|接着)", prompt.lower())
    moves = set()
    for clause in parts:
        # Remove explicit prohibitions before matching. English alternatives
        # in the same clause remain part of the prohibition.
        clause = re.sub(r"\b(?:without|never|no|do not|does not|don['’]t|doesn['’]t)\b.*", "", clause)
        for label, aliases in _MOVES.items():
            for alias in aliases:
                term = alias.strip()
                if term not in clause:
                    continue
                if term.isascii():
                    found = re.search(r"(?<![\w-])" + re.escape(term) + r"(?![\w-])", clause)
                else:
                    found = any(not re.search(r"(?:不|勿|别|禁止|避免|没有)(?:要|再|会|做)?$", clause[:m.start()])
                                for m in re.finditer(re.escape(term), clause))
                if found:
                    moves.add(label)
                    break
    return [label for label in _MOVES if label in moves]


def craft_hints(d, shots, p=None):
    """Per shot: plain-language hints from the shot list, timings and prompts. Free, no input, never blocking."""
    out = {}
    live = [s for s in shots if s.get("status") != "cut"]
    timed = sorted([s for s in live if isinstance(s.get("time"), list) and len(s["time"]) == 2], key=lambda s: s["time"][0])
    by_scene = {}
    for s in live:
        if s.get("scene"):
            by_scene.setdefault(s["scene"], set()).add(lgc.resolve_model(p or {}, s)[0])
    prev = None
    for s in timed:
        h = []
        try:
            txt = " " + (lgc.video_prompt(d, s)["base"] or "").lower() + " "
        except Exception:
            txt = " "
        a, b = s["time"]
        moving = any(w in txt for w in _MOTION)
        if a < 3 and not moving:
            h.append("Opening seconds: nothing in this prompt clearly moves. Viewers decide in about 3 s whether to stay.")
        if b - a > 4 and not moving:
            h.append(f"{b - a:.1f} s with nothing changing in the frame. Over about 4 s, give it a camera move, a light change or the world reacting.")
        moves = _camera_moves(txt)
        if len(moves) >= 2:
            h.append(f"Two camera moves in one shot ({' and '.join(moves)}). Models do one main move well; consider two shots joined by the last frame.")
        if any(w in txt for w in _VAGUE) and not moves:
            h.append("Words like \"cinematic\" or \"epic\" don't tell the model anything. Name the move, its speed and who moves.")
        weak = []
        if any(w in txt for w in _CROWD) and _framing_code(s) in ("WS", "EWS", "EWS,", "MWS"):
            weak.append("a crowd in a wide")
        if any(w in txt for w in _CONTACT):
            weak.append("people touching or striking each other")
        if any(w in txt for w in _BODY):
            weak.append("full-body action")
        if weak:
            h.append("Hard for video models: " + ", ".join(weak) + ". Close or partial views, POV or a fast montage hide it better.")
        if prev is not None and _framing_code(s) in ("CU", "ECU") and _framing_code(prev) in ("WS", "EWS", "MWS"):
            h.append(f"Close-up straight after a wide ({prev['id']}). A reaction or medium shot first (承) lets the audience catch the peak (转).")
        if s.get("scene") and len(by_scene.get(s["scene"], ())) > 1:
            h.append(f"This scene uses more than one model ({', '.join(sorted(by_scene[s['scene']]))}). Switching models mid-scene shows as a jump; switch between scenes.")
        if h:
            out[s["id"]] = h
        prev = s
    return out


def _chain_last(d, p, media, ch, shots):
    """For a chained shot (start_frame "chain: ..."): the last frame saved beside the kept clip it chains from, if on disk."""
    if not ch:
        return None
    prev = next((x for x in shots if x.get("id") == ch), {})
    kc = _abs(d, p, media, prev.get("keeper_clip"))
    if not kc:
        return None
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        lf = os.path.splitext(kc)[0] + "_last" + ext
        if os.path.exists(lf):
            return lf
    return None


def state(pid):
    import stillscheck
    import prop_refs
    import blocking

    loaded = lgc.load(pid)
    d, p, shots, edit, takes, media = loaded
    exact_checks = stillscheck.image_checks(d)
    room_scenes = scene_rooms(d, p, shots, media, pid)
    rooms_by_scene = {str(scene["id"]): {room["id"]: room for room in scene["rooms"]} for scene in room_scenes}
    props_by_scene = {str(scene["id"]): scene["props"] for scene in room_scenes}
    source_scenes = {str(key): value for key, value in blocking.load_scenes(d).items()} if any(props_by_scene.values()) else {}
    pr = p.get("project", {})
    PG = lgc.progress(p, shots, d)          # stages from the files (cached per evidence fingerprint); clicked gates still count
    ph = PG["phase"]
    cap = lgc.cap_of(p)                     # None = free project (cap 0 or null): shown as "$0 · free", never STOP
    spent = lgc.spend(takes)
    left = (float(cap) - spent) if cap is not None else None
    per = {}
    for t in takes:
        if t.get("type") != "test":
            try:
                per[t.get("version") or "shared"] = per.get(t.get("version") or "shared", 0) + float(t.get("cost_usd") or 0)
            except ValueError:
                pass
    buys = lgc.buys(p, takes)              # models in use (project.video_model or models.yaml current_video) with a known rate; else none
    flags, _ = _flags(d, p, shots)
    rej = _rejected_files(d)
    t2v_ = bool(pr.get("allow_text_to_video"))
    try:
        verd = lgc.stills_verdicts(d, shots, [p.get("_stills_v"), os.path.join(media, "stills")]) if not t2v_ else {}
    except Exception:
        verd = {}
    try:
        checks = stills_check(d, (p.get("_stills_v"), os.path.join(media, "stills")), shots, verd)
    except Exception:
        checks = {}
    try:
        hints = craft_hints(d, shots, p)
    except Exception as e:
        hints = {}
    jobs = []
    jf = os.path.join(d, "jobs.jsonl")
    if os.path.exists(jf):
        for l in open(jf, encoding="utf-8"):
            try:
                jobs.append(json.loads(l))
            except ValueError:
                pass
    import autofix as _af
    af_state = _af.load_state(d)
    out_shots = []
    still_dirs = [p.get("_stills_v"), os.path.join(media, "stills")]
    clip_dirs = [p.get("_clips")]
    names = {directory: os.listdir(directory) for directory in dict.fromkeys(still_dirs + clip_dirs)
             if directory and os.path.isdir(directory)}
    for s in shots:
        pat = re.compile(rf"^{re.escape(s['id'])}[_.\-]", re.I)
        stills = _files(still_dirs, pat, IMG, names)
        clips = _files(clip_dirs, pat, (".mp4", ".mov"), names)
        ks = _abs(d, p, media, s.get("keeper_still"))
        kc = _abs(d, p, media, s.get("keeper_clip"))
        end_file = _abs(d, p, media, s.get("end_frame_file"))
        model, model_src = lgc.resolve_model(p, s)
        chain = lgc.chain_from(s, shots) if not t2v_ else None
        end_from = lgc.end_from(s, shots) if not t2v_ else None
        end_state = lgc.chain_end_state(s, shots, stills, verd.get(s["id"]), rej)[0] if not t2v_ else None
        end_shot = next((x for x in shots if x.get("id") == end_from), {}) if end_from else {}
        live_stills = lgc.after_refs(p, d, s, lgc.stills_to_check(s, stills, rej)) if not t2v_ and s.get("status") != "cut" and chain is None else []
        image_checks = {f: stillscheck.image_verdict(exact_checks, s["id"], f) for f in stills}
        scene_key = str(s.get("scene"))
        visible_props = prop_refs.links_for(source_scenes.get(scene_key), s)
        out_shots.append(dict(
            id=s["id"], beat=s.get("beat"), lyric=s.get("lyric"), time=s.get("time"), tier=s.get("tier"),
            model=model, model_src=model_src, shot_model=s.get("model"),
            status=s.get("status", "planned"), framing=s.get("framing"), has_motion=lgc.has_motion_prompt(s), make=s.get("make"), decision=s.get("decision"),
            composition=s.get("composition"), camera=s.get("camera"), action=s.get("subject_action"),
            motion_prompt=s.get("motion_prompt"), start_frame=s.get("start_frame"), end_frame=s.get("end_frame"),
            set=s.get("set"), notes=s.get("notes"), review_note=s.get("review_note"), risk_tags=s.get("risk_tags") or [],
            prop_refs=[prop for prop in props_by_scene.get(scene_key, []) if str(prop["id"]) in visible_props],
            scene=s.get("scene"), room=rooms_by_scene.get(scene_key, {}).get(str(s.get("room"))),
            camera_setup=s.get("camera_setup"), intent=(s.get("intent") or "").strip(), intent_by=s.get("intent_by"), mood_on=s.get("mood_line") is not False, hints=hints.get(s["id"], []),
            keeper_still=ks, end_frame_file=end_file, keeper_clip=kc,
            thumb=ks or next((f for f in stills if f != end_file and os.path.basename(f) not in rej), None), ref_image=_abs(d, p, media, s.get("ref_image")), stills=stills, clips=clips, flags=flags.get(s["id"], []),
            rejected=[f for f in stills + clips if os.path.basename(f) in rej and f not in (ks, kc, end_file)],
            jobs=[dict({k: j.get(k) for k in ("state", "model", "provider", "duration", "est_cost", "file", "version", "submitted", "sent", "pid", "poll_error", "error")},
                       canvas=(j.get("request") or {}).get("canvas") if isinstance(j.get("request"), dict) else None)
                  for j in jobs if j.get("shot") == s["id"]],
            check=checks.get(s["id"]), image_checks=image_checks,
            end_planned=lgc._end_still_named(s), end_needed=lgc.end_needed(s),
            chain_from=chain, chain_last=_chain_last(d, p, media, chain, shots),
            check_needed=any(f not in (ks, end_file) and image_checks.get(f) is None
                             for f in live_stills)
                         or (not t2v_ and not ks and s.get("status") != "cut" and end_state == "check"),
            end_from=end_from, end_from_file=_abs(d, p, media, end_shot.get("end_frame_file")), end_state=end_state,
            clips_latest=clips,
            autofix=_af.shot_state(d, p, media, s["id"], af_state) if not t2v_ else None,
        ))
    try:                                       # AGE-444: the newest exactly-checked KEEP per shot, and the shots skipped with why
        import kept_stills
        kept = kept_stills.plan(d, out_shots, rejected=rej) if not t2v_ else {"approve": [], "skipped": []}
    except Exception as e:
        kept = {"approve": [], "skipped": [], "error": f"{type(e).__name__}: {e}"}
    beats = beats_state(d, p, shots, media, jobs)
    seg = {}                                   # shot -> (beat, start, end) inside the beat's take
    for b in beats:
        for sid, a_, b_ in b["segments"]:
            seg[sid] = {"beat": b["id"], "title": b["title"], "a": a_, "b": b_, "take": b["keeper_take"] or (b["takes"][0] if b["takes"] else None),
                        "kept": bool(b["keeper_take"])}
    for o in out_shots:
        o["segment"] = seg.get(o["id"])
    rvv = lgc._review(d).get(p.get("_version") or "_") or {}
    cut_mode = (rvv.get("_cut") or {}).get("mode") or "both"
    cut = cut_list(out_shots, beats, {k: (v or {}).get("cut") for k, v in rvv.items() if isinstance(v, dict)}, cut_mode)
    cut_look = (rvv.get("_cut") or {}).get("look") or {}
    final_cut = (rvv.get("_cut") or {}).get("final")
    fixed = autoedit.fixed_edit(d, p)
    if edit_model.is_fixed(fixed):          # auto-edit Phase 1: a cut from a montage or a plan; its segments are the Cut list
        cut = fixed_cut_view(fixed, p, d, cut)
    rdir = os.path.join(p["_vroot"], "renders")
    renders = sorted((os.path.join(rdir, f) for f in os.listdir(rdir) if "compile" in f and f.endswith(".mp4") and ".part." not in f), key=os.path.getmtime, reverse=True) if os.path.isdir(rdir) else []
    lessons = [{"id": l["id"], "rule": l["rule"], "why": "; ".join(h), "tabs": lesson_tabs(l), "whose": lesson_whose(l)}
               for l, h in lgc.active_lessons(p, shots, ph)]
    next_list = lgc.next_steps(p, shots, takes, edit, verdicts=verd)
    try:       # the plan's review items (feelings that pull in opposite directions) show in NEXT too
        import edit_model as _em
        _pl = json.load(open(os.path.join(_em.edit_dir(d, p.get("_version")), "plan.json"), encoding="utf-8"))
        for _r in _pl.get("review") or []:
            next_list.append({"who": "You", "text": "You: review the edit plan: " + _r["text"], "kind": "plan_review", "shots": [_r["shot"]], "blocked": False})
    except (OSError, ValueError, KeyError, ImportError):
        pass
    P = lgc._prompts_yaml(d)
    keys = [s["id"] for s in shots] + list((P.get("prompts") or {}).keys())
    inbox = os.path.join(media, "inbox")
    inbox_files = sorted(f for f in os.listdir(inbox) if f.lower().endswith(IMG)) if os.path.isdir(inbox) else []
    song = (p.get("song") or {}) if lgc.is_mv(p) else {}
    fmt, rub, _ = lgc.story_rubric(p)
    scf = os.path.join(d, "structure", "story-check.md")
    R = lgc.yload(os.path.join(lgc.ROOT, "rules", "story-check.yaml")) if os.path.exists(os.path.join(lgc.ROOT, "rules", "story-check.yaml")) else {}
    formats = [{"id": f, "label": ((R or {}).get("formats") or {}).get(f, {}).get("label", f)} for f in lgc.FORMATS]
    try:
        preproduction = capability_runner.preproduction_state(pid)
    except capability_tasks.CapabilityTaskError:
        preproduction = None
    try:
        claude_window = room.usage_header()      # usage budget plan slice 0: this window's tasks and logged cost, in the header
    except Exception:
        claude_window = None
    try:
        planning_spent = room.project_spend(pid)
    except Exception:
        planning_spent = None
    return dict(
        room_scenes=room_scenes,
        claude_window=claude_window,
        planning_spent=planning_spent,
        id=pid, title=pr.get("title"), format=pr.get("format"), modules=list(pr.get("modules") or []),
        module_info=[{"id": k, "label": v[0], "adds": v[1]} for k, v in MODULES.items()], target=pr.get("target_seconds"), phase=ph,
        phases=lgc.PHASES, gates={g: p.get("gates", {}).get(g, "open") for g in lgc.PHASES},
        gate_state={g: PG["gates"][g] for g in lgc.PHASES}, gates_done=PG["done"], progress_line=PG["line"],
        version=p.get("_version"), versions=[v.get("id") for v in pr.get("versions") or []], aspect=p.get("_aspect"), t2v=bool(pr.get("allow_text_to_video")), video_model=lgc.resolve_model(p, {})[0], video_seed=pr.get("video_seed"), eigen_expand=_eigen_expand_default(),
        **still_info(p),
        cap=cap, free=cap is None, spent=round(spent, 2), tests=round(lgc.spend(takes, tests=True), 2), by_version=per, buys=buys,
        next_list=next_list, next="; ".join(x["text"] for x in next_list), lessons=lessons,
        stills_check_running=any(t_.get("pid") == pid and t_.get("kind") == "stillscheck" and t_["state"] == "running" for t_ in TASKS),
        open_questions=[q["q"] for q in lgc.questions(p)], questions=lgc.questions(p), answered=lgc.answered_questions(p),
        decisions=[{"q": q, "a": a} for q, a in decisions(p)],
        formats=formats, rubric=rub, character_bibles=bible_view(d, p), audience_test=audience_tests.project_state(p),
        story_check=open(scf, encoding="utf-8").read() if os.path.exists(scf) else None,
        story_check_date=datetime.date.fromtimestamp(os.path.getmtime(scf)).isoformat() if os.path.exists(scf) else None,
        outline_review=story_review.state(d, p),
        style=pr.get("style"), style_stages=pr.get("style_stages"),
        song={"lines": song.get("lines") or [], "beat_grid": song.get("beat_grid")} if song else None,
        masters=[{**m, "path": _abs(d, p, media, m.get("file"))} for m in p.get("masters") or []],
        refs_need=lgc.refs_needed(p, shots, d), recurring_cast=sorted(lgc.recurring_cast(d)),
        shots=out_shots, kept_stills=kept, beats=beats, beat_frames=1, cut_fill=1, room=1, cut=cut, cut_look=cut_look, final_cut=final_cut, edited=edited_cuts(d, p),
        gate_notes={g: _gate_note(d, g) for g in lgc.PHASES}, release_platforms=lgc.release_platforms(p),
        debrief=debrief.state(d), still_keeps=[os.path.join(d, f) for f in still_keeps.kept_files(d)], release_package=os.path.isfile(os.path.join(d, "release", "release-package.yaml")), release_record=p.get("release") if isinstance(p.get("release"), dict) else {},
                renders=renders[:8], keys=keys, inbox=inbox_files, inbox_dir=inbox,
        skin=studio_settings().get("skin", "plain"),
        bible=pr.get("bible"), dev=dev_state(d, p), preproduction=preproduction, taste_health=knowledge_feedback.project_health(pid, lgc.ROOT), knowledge_health=knowledge_health_service.compact(), scenes=(ensure_scene_sheets(pid) and None) or scenes_info(pid, loaded), scene_tools=scene_tools(pid), script=script_info(d), idea=story_idea(d), shotlist=_doc_info(d, "shotlist"),
        projects=sorted(x for x in os.listdir(lgc.PROJ) if not x.startswith((".", "_")) and os.path.isdir(os.path.join(lgc.PROJ, x))),
    )


# ---------- Upcoming (ideas and planned projects) and New project ----------
HOME_DIR = os.path.dirname(lgc.ROOT)          # ~/lolitagc
IDEA_DIRS = {"seed": "01-world-seeds", "hypothesis": "03-creative-hypotheses"}
STYLES_DIR = os.path.join(HOME_DIR, "kb", "craft", "styles")


def upcoming():
    projects = []
    for x in sorted(os.listdir(lgc.PROJ)):
        if x.startswith((".", "_")) or not os.path.isdir(os.path.join(lgc.PROJ, x)):
            continue
        try:
            d, p, shots, edit, takes, media = lgc.load(x)
            pr = p.get("project", {})
            PG = lgc.progress(p, shots, d)      # from the files, cached per project fingerprint
            ph = PG["phase"]
            rel = PG["gates"]["release"]["state"] in ("done", "waived")
            done = bool(rel or ph == "done")
            projects.append({"id": x, "title": pr.get("title") or x, "format": pr.get("format"), "phase": ph,
                             "gates_done": PG["done"], "gates_total": PG["total"], "progress": PG["line"],
                             "phase_i": lgc.PHASES.index(ph) if ph in lgc.PHASES else len(lgc.PHASES),
                             "questions": len(lgc.questions(p)),
                             "shots": len(shots), "spent": round(lgc.spend(takes), 2), "cap": lgc.cap_of(p),
                             "aspect": pr.get("aspect_ratio"), "universe": pr.get("universe"), "seed": pr.get("seed"),
                             "created": str(pr.get("created") or ""), "song": ((p.get("song") or {}).get("title") or None),
                             "state": ("done" if done
                                       else "next" if not shots and lgc.spend(takes) == 0 and ph in ("intent", "source", "structure")
                                       else "active"),
                             "audience_test": audience_tests.project_state(p),
                             "shelf": "done" if done else shelf_of(pr), "shelf_file": shelf_of(pr)})   # shelf_file: the shelf project.yaml names (production when absent)
        except Exception as e:
            projects.append({"id": x, "title": x, "error": f"{type(e).__name__}: {e}", "shelf": "production"})
    projects.sort(key=home_key)   # In production first, then Inventory, Parked, Done; furthest along first inside each
    ideas = [x for x in load_ideas() if x.get("status") != "archived"]
    styles = sorted(x for x in os.listdir(STYLES_DIR) if os.path.isdir(os.path.join(STYLES_DIR, x))) if os.path.isdir(STYLES_DIR) else []
    universes = sorted({pp.get("universe") for pp in projects if pp.get("universe")})
    rf = os.path.join(lgc.ROOT, "rules", "story-check.yaml")
    R = (lgc.yload(rf) or {}) if os.path.exists(rf) else {}
    formats = [{"id": f, "label": (R.get("formats") or {}).get(f, {}).get("label", f)} for f in lgc.FORMATS]
    return {"projects": projects, "ideas": ideas, "styles": styles, "universes": universes, "formats": formats,
            "audience": audience_jobs.summaries(lgc.ROOT),
            "demand_reports": demand_workspace.idea_reports(lgc.ROOT)}


# ---------------------------------------------------------------- shelves (Projects menu)
# project.shelf in project.yaml: production (the default when absent) | inventory | parked. Done is never stored:
# it is worked out from the files (progress done or release done) and wins over the shelf.
SHELVES = ("production", "inventory", "parked")
SHELF_RANK = {"production": 0, "inventory": 1, "parked": 2, "done": 3}
SHELF_COMMENT = "# production | inventory | parked (Projects menu; Done is worked out from the files)"


def shelf_of(pr):
    v = str((pr or {}).get("shelf") or "").strip().lower()
    return v if v in SHELVES else "production"


def home_key(q):
    """Projects menu order: shelf first (In production at the top), then furthest along, then title."""
    return (SHELF_RANK.get(q.get("shelf") or "production", 0), -(q.get("phase_i") or 0), -(q.get("gates_done") or 0),
            str(q.get("title") or q.get("id")))


def shelf_text(text, shelf):
    """project.yaml text with only the shelf line under project: set to `shelf` (inserted if missing).
    Comments, order and every other line stay as they are. Raises ValueError when it can't do that safely."""
    if shelf not in SHELVES:
        raise ValueError(f"unknown shelf {shelf!r}")
    try:
        a = yaml.safe_load(text) or {}
    except yaml.YAMLError as e:
        raise ValueError(f"project.yaml does not parse ({str(e).splitlines()[0]})")
    if not isinstance(a, dict) or not isinstance(a.get("project"), dict):
        raise ValueError("project: is not a mapping")
    lines = text.splitlines(True)
    nl = "\n"
    top = next((i for i, l in enumerate(lines) if re.match(r"project:(\s|$)", l)), None)
    if top is None:
        raise ValueError("no project: block")
    head = lines[top]
    fm = re.match(r"project:\s*\{(.*)\}(\s*#.*)?\s*$", head)
    if fm:                                         # flow style: project: {id: x, title: y}
        inner = fm.group(1)
        if re.search(r"(^|,)\s*shelf\s*:", inner):
            inner = re.sub(r"((?:^|,)\s*shelf\s*:\s*)[^,}]*", lambda m: m.group(1) + shelf, inner, count=1)
        else:
            inner = inner.rstrip() + f", shelf: {shelf}"
        lines[top] = "project: {" + inner + "}" + (fm.group(2) or "") + (nl if head.endswith(nl) else "")
    elif re.match(r"project:\s*(#.*)?$", head.rstrip("\r\n")):
        end = len(lines)
        for j in range(top + 1, len(lines)):
            l = lines[j]
            if l.strip() and not l.lstrip().startswith("#") and not l[0].isspace():
                end = j
                break
        kids = [j for j in range(top + 1, end) if lines[j].strip() and not lines[j].lstrip().startswith("#")]
        if not kids:
            raise ValueError("project: block is empty")
        ind = re.match(r"\s*", lines[kids[0]]).group(0)
        at = [j for j in kids if re.match(r"\s*", lines[j]).group(0) == ind and re.match(r"\s*shelf\s*:", lines[j])]
        if at:
            j = at[0]
            m = re.match(r"(\s*shelf\s*:\s*)([^#\r\n]*?)(\s*#.*)?(\r?\n)?$", lines[j])
            lines[j] = m.group(1) + shelf + (m.group(3) or "") + (m.group(4) or "")
        else:
            after = top
            for j in kids:                          # after a one-line title (or id) when there is one, so id and title stay on top
                if re.match(r"\s*", lines[j]).group(0) != ind:
                    continue
                mm = re.match(r"\s*(id|title)\s*:\s*(.*)$", lines[j].rstrip("\r\n"))
                if not mm:
                    break
                v = mm.group(2).strip()
                if not v or v[0] in "|>":
                    break
                try:
                    yaml.safe_load(lines[j].strip())
                except Exception:
                    break
                after = j
            ending = "\r\n" if lines[after].endswith("\r\n") else nl
            if not lines[after].endswith(nl):
                lines[after] += nl
            lines.insert(after + 1, f"{ind}shelf: {shelf}   {SHELF_COMMENT}{ending}")
    else:
        raise ValueError("project: is not a mapping")
    out = "".join(lines)
    try:
        b = yaml.safe_load(out) or {}
    except yaml.YAMLError:
        raise ValueError("the edit would not parse")
    pa, pb = dict(a.get("project") or {}), dict(b.get("project") or {})
    if pb.pop("shelf", None) != shelf:
        raise ValueError("the shelf line did not read back")
    pa.pop("shelf", None)
    a.pop("project", None), b.pop("project", None)
    if pa != pb or a != b:
        raise ValueError("something besides the shelf would change")
    return out


def set_shelf(b):
    """POST /api/shelf {id, shelf}: edits only the shelf line in that project's project.yaml."""
    pid, shelf = str(b.get("id") or ""), str(b.get("shelf") or "")
    if shelf == "done":
        # Done is worked out from the files (release stage done or skipped), so "Move to Done" skips the release stage with a reason
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", pid) or not os.path.isfile(os.path.join(lgc.PROJ, pid, "project.yaml")):
            return {"ok": False, "msg": "No such project"}
        r = set_gate(pid, {"gate": "release", "state": "waived", "note": "Closed from the Projects menu (Move to Done)"})
        return dict(r, id=pid, shelf="done") if r.get("ok") else r
    if shelf not in SHELVES:
        return {"ok": False, "msg": "Pick In production, Inventory, Parked or Done"}
    f = os.path.join(lgc.PROJ, pid, "project.yaml")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", pid) or not os.path.isfile(f):
        return {"ok": False, "msg": "No such project"}
    with LOCK:
        text = open(f, encoding="utf-8").read()
        try:
            new = shelf_text(text, shelf)
        except ValueError as e:
            return {"ok": False, "msg": f"Couldn't change the shelf in project.yaml: {e}"}
        if new != text:
            atomic_write(f, new, recover=True)
    return {"ok": True, "id": pid, "shelf": shelf}


def open_pick(pid):
    """The project Studio opens on: `pid` when it is In production and not done, else the first In production
    project in the Projects menu order. Reads only project.yaml for the shelf, then the In production ones in full."""
    rows = []
    for x in sorted(os.listdir(lgc.PROJ)):
        f = os.path.join(lgc.PROJ, x, "project.yaml")
        if x.startswith((".", "_")) or not os.path.isfile(f):
            continue
        try:
            pr = (lgc.yload(f) or {}).get("project") or {}
            if shelf_of(pr) != "production":
                continue
            d, p, shots, edit, takes, media = lgc.load(x)
            PG = lgc.progress(p, shots, d)
            ph = PG["phase"]
            if ph == "done" or PG["gates"]["release"]["state"] in ("done", "waived"):
                continue
            rows.append({"id": x, "title": (p.get("project") or {}).get("title") or x, "shelf": "production",
                         "phase_i": lgc.PHASES.index(ph) if ph in lgc.PHASES else len(lgc.PHASES), "gates_done": PG["done"]})
        except (Exception, SystemExit):
            continue
    rows.sort(key=home_key)
    if any(r["id"] == pid for r in rows) or not rows:
        return pid
    return rows[0]["id"]


SETTINGS_FILE = os.path.join(lgc.ROOT, "studio.yaml")   # personal, per install; git-ignored


def studio_settings():
    try:
        return (lgc.yload(SETTINGS_FILE) or {}) if os.path.exists(SETTINGS_FILE) else {}
    except Exception:
        return {}


def set_skin(b):
    skin = b.get("skin")
    if skin not in ("plain", "gothic", "xinzhongshi", "pastel"):
        return {"ok": False, "msg": "unknown look"}
    with LOCK:
        st = studio_settings()
        st["skin"] = skin
        open(SETTINGS_FILE, "w", encoding="utf-8").write("# Studio settings for this install only (not shared). skin: plain | gothic | xinzhongshi | pastel\n"
                                                        + yaml.safe_dump(st, allow_unicode=True, sort_keys=False))
    return {"ok": True, "skin": skin}


IDEAS_FILE = os.path.join(lgc.ROOT, "ideas.yaml")


def load_ideas():
    if not os.path.exists(IDEAS_FILE):
        return []
    return [x for x in ((lgc.yload(IDEAS_FILE) or {}).get("ideas") or []) if isinstance(x, dict) and x.get("id")]


def save_ideas(ideas):
    head = ("# Video ideas: the slate Studio shows under Projects > Video ideas. One line per idea; Studio and Claude both edit this file.\n"
            "# status: idea | ready (material exists) | started (has a project) | archived (hidden)\n")
    body = yaml.safe_dump({"ideas": ideas}, allow_unicode=True, sort_keys=False, width=200)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=os.path.dirname(IDEAS_FILE),
                                     prefix=".ideas-", delete=False) as f:
        path = f.name
        try:
            f.write(head + body)
            f.close()
            os.replace(path, IDEAS_FILE)
        finally:
            if os.path.exists(path):
                os.unlink(path)


def idea_edit(b, *, source_study=None):
    """op: add {title, note} | archive {id} | update {id, title?, note?, status?}"""
    with LOCK:
        ideas = load_ideas()
        op = b.get("op")
        if op == "add":
            title = (b.get("title") or "").strip()
            if not title:
                return {"ok": False, "msg": "Give the idea a title"}
            if source_study:
                existing = next((row for row in ideas if row.get("source_study") == source_study
                                 and row.get("status") != "archived"), None)
                if existing:
                    return {"ok": True, "id": existing["id"]}
            n = max([int(re.sub(r"\D", "", x["id"]) or 0) for x in ideas] + [0]) + 1
            it = {"id": f"V{n:02d}", "title": title, "note": (b.get("note") or "").strip(), "status": "idea",
                  "added": datetime.date.today().isoformat()}
            if source_study:
                it["source_study"] = source_study
            ideas.append(it)
        else:
            it = next((x for x in ideas if x["id"] == b.get("id")), None)
            if not it:
                return {"ok": False, "msg": "no such idea"}
            if op == "archive":
                it["status"] = "archived"
            elif op == "update":
                if "post_url" in b or "post_why" in b:
                    try:
                        source = audience.idea_source(b.get("post_url", it.get("post_url", "")),
                                                      b.get("post_why", it.get("post_why", "")))
                    except ValueError as e:
                        return {"ok": False, "msg": str(e)}
                    it.update(source)
                for k in ("title", "note", "status", "project", "support_note"):   # support_note: Weekly moments, AGE-453
                    if k in b:
                        it[k] = b[k]
        save_ideas(ideas)
    return {"ok": True, "id": it["id"]}


MOMENTS_BUSY = threading.Lock()


def moments_check(opening=False):
    """AGE-451: fetch the weekly report when due, in the background; never blocks a page and never raises."""
    if not moments_fetch.due(now=None, opening=opening) or not MOMENTS_BUSY.acquire(blocking=False):
        return
    def run():
        try:
            moments_fetch.fetch(lgc.env().get(moments_fetch.KEY), ideas=load_ideas(),
                                note_idea=lambda idea, text: idea_edit({"op": "update", "id": idea, "support_note": text}))
        except Exception as exc:  # noqa: BLE001
            print(f"weekly moments check failed: {exc}", file=sys.stderr)
        finally:
            MOMENTS_BUSY.release()
    threading.Thread(target=run, daemon=True).start()


def moments_state(q):
    moments_check(opening=True)
    return {"ok": True, "page": moments_fetch.page_state(), "token": bool(lgc.env().get(moments_fetch.KEY)),
            "rows": moments.rows(q.get("filter") or "new"), "counts": {f: len(moments.rows(f)) for f in ("new", "later", "making", "dismissed", "all")}}


def audience_decision(body):
    with LOCK:
        ideas = load_ideas()
        idea = next((item for item in ideas if item["id"] == body.get("id") and item.get("status") != "archived"), None)
        if not idea or idea.get("project"):
            raise ValueError("This decision belongs to an idea that has not started a project.")
        action = body.get("action")
        if action == "approve":
            test = audience_tests.approve(lgc.ROOT, idea, body.get("reading"), body.get("test"), body.get("replaces"))
            previous = idea.get("test")
            if previous and previous["id"] != test["id"]:
                idea.setdefault("test_history", []).append(previous)
            idea["test"] = test
            idea["audience_decision"] = {"kind": "approved", "reading": body["reading"]}
        elif action == "decline":
            job = audience_tests.proposal(lgc.ROOT, idea["id"], body.get("reading"))
            idea["audience_decision"] = {"kind": "declined", "reading": job["id"]}
            current = idea.get("test") or {}
            if current.get("from_reading") == job["id"]:
                if body.get("replaces") != current["id"]:
                    raise ValueError("Confirm removal of the approved test.")
                idea.setdefault("test_history", []).append(idea.pop("test"))
        elif action == "angle":
            job = audience_tests.proposal(lgc.ROOT, idea["id"], body.get("reading"))
            title = audience_tests.line(body.get("title"), 180)
            angle = audience_tests.line(body.get("angle"))
            idea.setdefault("audience_angles", []).append(
                {"from_reading": job["id"], "previous_title": idea["title"], "previous_angle": idea.get("angle"),
                 "previous_test": idea.pop("test", None), "angle": angle})
            idea.update(title=title, angle=angle, audience_decision={"kind": "angle", "reading": job["id"]})
        elif action == "aside":
            reason = audience_tests.line(body.get("reason"), 300)
            prior = idea.get("status")
            if prior != "set_aside":
                idea["before_set_aside"] = prior if prior in ("idea", "ready") else "idea"
            idea.update(status="set_aside", aside_reason=reason)
        elif action == "restore" and idea.get("status") == "set_aside":
            idea["status"] = idea.pop("before_set_aside", "idea")
        else:
            raise ValueError("Choose an audience decision.")
        save_ideas(ideas)
    return {"ok": True, "idea": idea}


def project_audience_test(pid, body):
    with LOCK:
        d, p, *_ = lgc.load(pid)
        try:
            test = audience_tests.update_project(p, body)
            if test != p.get("test"):
                audience_tests.write_project(os.path.join(d, "project.yaml"), test)
        except (OSError, ValueError, KeyError) as exc:
            return {"ok": False, "msg": str(exc) if isinstance(exc, ValueError) else "Could not save the project test."}
        return {"ok": True, "test": audience_tests.project_state({**p, "test": test})}


def audience_endpoint(action, body):
    idea_id = body.get("id")
    idea = next((x for x in load_ideas() if x["id"] == idea_id and x.get("status") != "archived"), None)
    if idea is None:
        return {"ok": False, "msg": "That video idea is unavailable."}
    token = lgc.env().get("APIFY_TOKEN")
    root = lgc.ROOT
    try:
        if action in ("status", "open"):
            return {"ok": True, "idea": idea, "jobs": audience_jobs.status(root, idea_id, opened=action == "open"),
                    "setup": not bool(token)}
        if action == "decide":
            return audience_decision(body)
        if action == "lookup":
            post = audience_jobs.post_preview(body.get("link"))
            saved = idea_edit({"op": "update", "id": idea_id, "post_url": post["url"],
                              "post_why": body.get("why") or "What do viewers ask for that could inform this idea?"})
            return {**saved, "post": post}
        if action == "budget":
            return audience_jobs.raise_budget(root, body.get("amount"))
        if action == "estimate":
            return audience_jobs.estimate(root, idea, body, token)
        if action == "spend":
            return audience_jobs.approve(root, idea, body, token)
        if action == "reread":
            return audience_jobs.retry(root, idea_id, token)
        if action == "summarise":
            return audience_jobs.summarise_saved(root, idea_id, body.get("reading"))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return {"ok": False, "msg": str(exc) if isinstance(exc, ValueError) else "Studio could not finish this step. Try again."}
    return {"ok": False, "msg": "Audience Check action unavailable."}


def idea_doc(path):
    rp = os.path.realpath(path or "")
    if not any(rp.startswith(os.path.realpath(os.path.join(HOME_DIR, s)) + os.sep) for s in IDEA_DIRS.values()) or not rp.endswith(".md"):
        return {"error": "not an idea file"}
    return {"path": rp, "text": open(rp, encoding="utf-8").read()}


def _style_block(style):
    f = os.path.join(STYLES_DIR, style or "", "style.md")
    if not style or not os.path.exists(f):
        return None
    t = open(f, encoding="utf-8").read()
    m = re.search(r"## Prompt block[^\n]*\n+((?:>[^\n]*\n?)+)", t)
    return " ".join(l.lstrip("> ").strip() for l in m.group(1).splitlines()).strip() if m else None


def connect_started_idea(pid, ideas, idea, test):
    if test:
        room.pin_audience_test(pid, test)
    idea.update(status="started", project=pid)
    save_ideas(ideas)


def new_project(b):
    import argparse
    pid = (b.get("id") or "").strip().lower()
    title = (b.get("title") or "").strip()
    fmt = b.get("format") or "music_video"
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{1,40}", pid):
        return {"ok": False, "msg": "Folder name: lowercase letters, numbers, - or _ (e.g. jiuweihu2)"}
    if not title:
        return {"ok": False, "msg": "Give it a title"}
    if fmt not in lgc.FORMATS:
        return {"ok": False, "msg": f"unknown type {fmt}"}
    try:
        target = int(b.get("target") or 40)
        budget = float(b.get("budget") or 15)
    except ValueError:
        return {"ok": False, "msg": "Length and budget must be numbers"}
    aspect = b.get("aspect") or "9:16"
    uni = (b.get("universe") or "").strip()
    with LOCK:
        idea_id = b.get("idea_id")
        ideas = load_ideas() if idea_id else []
        idea = next((item for item in ideas if item["id"] == idea_id), None)
        if idea_id and (not idea or idea.get("status") == "archived"):
            return {"ok": False, "msg": "That video idea is unavailable."}
        if idea and idea.get("project"):
            if idea["project"] == pid:
                return {"ok": True, "id": pid, "msg": "Project already created."}
            return {"ok": False, "msg": "This idea already has a project."}
        path = os.path.join(lgc.PROJ, pid, "project.yaml")
        if os.path.exists(os.path.dirname(path)):
            existing = (lgc.yload(path) or {}) if os.path.isfile(path) else {}
            if idea and existing.get("idea_id") == idea_id:
                connect_started_idea(pid, ideas, idea, existing.get("test"))
                return {"ok": True, "id": pid, "msg": "Project already created."}
            return {"ok": False, "msg": f"A project called {pid} already exists"}
        test = (idea or {}).get("test")
        test = dict(test) if test and not b.get("start_without_test") else None
        if b.get("audience_test_id") and b["audience_test_id"] != (test or {}).get("id"):
            return {"ok": False, "msg": "The approved audience test changed. Open the idea again before starting."}
        new_universe = bool(uni)
        if uni:
            for project_file in Path(lgc.PROJ).glob("*/project.yaml"):
                with contextlib.suppress(OSError, yaml.YAMLError):
                    existing = (lgc.yload(project_file) or {}).get("project") or {}
                    if str(existing.get("universe") or "").strip().casefold() == uni.casefold():
                        new_universe = False
                        break
        lgc.cmd_init(argparse.Namespace(id=pid, title=title, target=target, budget=budget, media=None, format=fmt))
        d = os.path.join(lgc.PROJ, pid)
        f = os.path.join(d, "project.yaml")
        t = open(f, encoding="utf-8").read()
        mods = (["music_video"] if fmt == "music_video" else []) + (["historical"] if b.get("historical") else []) + ["character_continuity"] + (["fight"] if b.get("fight") is True else []) + (["dialogue"] if b.get("dialogue") is True or (b.get("dialogue") is None and has_speaker_lines(b.get("notes"))) else [])
        t = re.sub(r"(\bmodules:\s*)\[[^\]]*\]", lambda m: m.group(1) + "[" + ", ".join(mods) + "]", t, count=1)
        if aspect == "16:9":
            t = t.replace('aspect_ratio: "9:16"', 'aspect_ratio: "16:9"').replace("resolution: [1080, 1920]", "resolution: [1920, 1080]")
        elif aspect == "both":
            t = t.replace("resolution: [1080, 1920]\n", "resolution: [1080, 1920]\n  active_version: vertical          # which version commands work on\n"
                          "  versions:\n    - {id: vertical,  aspect_ratio: \"9:16\", resolution: [1080, 1920]}\n"
                          "    - {id: landscape, aspect_ratio: \"16:9\", resolution: [1920, 1080]}\n", 1)
        style = b.get("style") or None
        if style:
            t = re.sub(r"(\n  style:)[^\n]*", lambda m: m.group(1) + f" {style}", t, count=1)
        if uni:
            t = re.sub(r"(\n  universe:)[^\n]*", lambda m: m.group(1) + " " + json.dumps(uni, ensure_ascii=False), t, count=1)
        if new_universe:
            t = t.replace("\n  new_universe: false", "\n  new_universe: true", 1)
        if b.get("seed"):
            t = t.replace("\n  created:", f"\n  seed: {json.dumps(b['seed'], ensure_ascii=False)}   # where the idea came from\n  created:", 1)
        if b.get("notes"):
            nl = "notes: " + json.dumps(b["notes"], ensure_ascii=False)
            t = re.sub(r"(?m)^notes:.*$", lambda m: nl, t, count=1) if re.search(r"(?m)^notes:", t) else t + "\n" + nl + "\n"
        src = b.get("masters_from")
        copied = 0
        if src and os.path.isdir(os.path.join(lgc.PROJ, src, "masters")):
            sp = lgc.yload(os.path.join(lgc.PROJ, src, "project.yaml")) or {}
            ms = sp.get("masters") or []
            if ms:
                shutil.copytree(os.path.join(lgc.PROJ, src, "masters"), os.path.join(d, "masters"), dirs_exist_ok=True)
                lines = "\n".join("  - " + json.dumps(m, ensure_ascii=False) for m in ms)
                t = t.replace("masters: []", f"masters:            # copied from {src} at creation\n{lines}", 1)
                copied = len(ms)
        if idea:
            if idea.get("pitch"):
                t = t.replace("\n  created:", f"\n  bible: {json.dumps(idea['pitch'], ensure_ascii=False)}\n  created:", 1)
            t = t.rstrip() + "\n\n" + yaml.safe_dump({"idea_id": idea_id}, allow_unicode=True)
            if test:
                t += yaml.safe_dump({"test": test}, allow_unicode=True, sort_keys=False)
        audience_jobs.atomic_text(Path(f), t)
        if aspect == "both":
            for v in ("vertical", "landscape"):
                for sub in ("stills", "clips", "renders", "qc"):
                    os.makedirs(os.path.join(d, "media", v, sub), exist_ok=True)
        blk = _style_block(style)
        size = "[1360, 768]" if aspect == "16:9" else "[768, 1360]"
        pv = [f"# Prompts for `lgc.py gen {pid} <key>`. The suffix is added to every prompt unless no_suffix: true.",
              f"size: {size}"]
        if blk:
            pv += [f"# style: kb/craft/styles/{style} (picked at creation). 九万字 kept stills photoreal and added the style only at video:",
                   "# to do that here, replace still_suffix with a photoreal line.",
                   "suffix: >-", "  " + blk, "still_suffix: >-", "  " + blk, "video_suffix: >-", "  " + blk]
        else:
            pv += ["suffix: \"\""]
        pv += ["prompts: {}"]
        open(os.path.join(d, "prompts.yaml"), "w", encoding="utf-8").write("\n".join(pv) + "\n")
        sc_aspect = "16:9" if aspect == "16:9" else "9:16"
        for fn, txt in (("scenes.yaml", f"# Set geography. Marks are metres on a top-down plan (x east, y north).\naspect: \"{sc_aspect}\"\nscenes: []\n"), ("groups.yaml", "groups: []   # beats: shots generated together\n")):
            if not os.path.exists(os.path.join(d, fn)):
                open(os.path.join(d, fn), "w", encoding="utf-8").write(txt)
        if idea:
            connect_started_idea(pid, ideas, idea, test)
    return {"ok": True, "id": pid, "msg": f"Created {title} ({pid})" + (f", with {copied} references from {src}" if copied else "")}


CUT_MODES = ("both", "shots", "beats")


def cut_list(out_shots, beats, fx=None, mode="both"):
    """Approved material in story order.
    shots: each shot's kept clip.  beats: each beat's kept take.  both: a kept beat take covers its shots, other shots use their kept clip."""
    fx = fx or {}
    if mode == "beats":
        items, missing = [], []
        for b in sorted(beats, key=lambda x: x.get("t0") or 0):
            if b.get("keeper_take"):
                items.append({"id": b["id"], "label": f"{b['id']} {b.get('title') or ''}", "shots": b.get("shots") or [], "file": b["keeper_take"],
                              "kind": "beat", "fx": fx.get(b["id"]) or {}})
            else:
                missing.append(b["id"])
        return {"items": items, "missing": missing, "mode": mode}
    order = sorted(out_shots, key=lambda x: (x["time"][0] if isinstance(x.get("time"), list) and x["time"] else 1e9, x["id"]))
    bmap = {b["id"]: b for b in beats if b.get("keeper_take")} if mode == "both" else {}
    items, missing, used = [], [], set()
    for sh in order:
        if sh.get("status") == "cut":
            continue
        sg = sh.get("segment")
        if sg and sg["beat"] in bmap:
            if sg["beat"] not in used:
                b = bmap[sg["beat"]]
                used.add(b["id"])
                items.append({"id": b["id"], "label": f"{b['id']} {b['title']}", "shots": b["shots"], "file": b["keeper_take"], "kind": "beat",
                              "fx": (fx or {}).get(b["id"]) or {}})
            continue
        if sh.get("keeper_clip"):
            items.append({"id": sh["id"], "label": f"{sh['id']} {sh.get('beat') or ''}", "shots": [sh["id"]], "file": sh["keeper_clip"], "kind": "clip",
                          "fx": (fx or {}).get(sh["id"]) or {}})
        else:
            missing.append(sh["id"])
    return {"items": items, "missing": missing, "mode": mode}


def _measure_soon(pid, name):
    """A kept clip is measured in the background (auto-edit R4), so the plan reuses it instead of waiting."""
    def go():
        try:
            d, p, *_ = lgc.load(pid)
            f = name if os.path.isabs(name) else os.path.join(p["_clips"], os.path.basename(name))
            if os.path.exists(f):
                import videogen as V
                autoedit.measure.measure_clips(edit_model.edit_dir(d, p.get("_version")), [f], V.tool("ffmpeg") or "ffmpeg", V.tool("ffprobe") or "ffprobe")
        except Exception:
            pass                       # a measure is a help, never a blocker; the plan measures again if needed
    threading.Thread(target=go, daemon=True).start()


_ED_PROBE = {}
EFFECT_WORDS = {"flash_in": "闪白 white flash in", "flash_out": "闪白 white flash out", "whip_in": "甩镜 whip in", "whip_out": "甩镜 whip out",
                "light_wipe_in": "光效擦除 light wipe in", "light_wipe_out": "光效擦除 light wipe out", "fade_in": "fade in", "fade_out": "fade out",
                "blur_in": "blur in", "glitch": "glitch", "punch": "冲击推近 punch zoom", "step_print": "抽帧 step print", "freeze": "时间凝滞 freeze",
                "mirror": "镜像分屏 mirror split", "shake": "手持 shake", "rgb_hit": "色散 colour split", "flash": "flash", "zoom_punch": "punch-in",
                "burst": "径向模糊冲刺 zoom-blur burst"}


def _render_len(f):
    st = os.stat(f)
    k = (f, st.st_size, int(st.st_mtime))
    if k not in _ED_PROBE:
        _ED_PROBE[k] = _dur(f)
    return _ED_PROBE[k]


def _read_check(d, f):
    """The export check Studio ran on this render (media/qc/<name>-check.json), or None."""
    try:
        with open(os.path.join(d, "media", "qc", os.path.splitext(os.path.basename(f))[0] + "-check.json"), encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def edited_cuts(d, p):
    """The edited versions of this film, newest first (auto-edit, Nov 30; Grace 03:46: show the final version after the
    edits, not only the clips in a row). Each: its render (full before share before preview), a plain label, whether it is
    the current cut in the edit file, and its timeline (segments, effects, repairs) when its edit file is known.
    The same player becomes the review screen in Phase 3 (ux-spec step 6, R11)."""
    rdir = os.path.join(p["_vroot"], "renders")
    edir = edit_model.edit_dir(d, p.get("_version"))
    cur = edit_model.load(d, p.get("_version")) or {}
    cur_v = str((cur.get("source") or {}).get("version") or "") if edit_model.is_fixed(cur) else ""
    rank = {"": 0, "share": 1, "preview": 2}
    found = {}
    for f in (os.listdir(rdir) if os.path.isdir(rdir) else []):
        m = re.match(r"montage-v(\d+)([a-z]?)((?:-[a-z]+)*)\.mp4$", f)
        if m:
            tags = [x for x in m.group(3).split("-") if x]
            kind = next((x for x in tags if x in ("share", "preview")), "")
            key = (int(m.group(1)), m.group(2), "lab" in tags)
        else:
            m = re.match(r".+-compile-edit-v(\d+)\.mp4$", f)
            if not m:
                continue
            kind, key = "", (0, f"r{int(m.group(1)):03d}", False)
        old = found.get(key)
        if not old or rank[kind] < rank[old[1]]:
            found[key] = (os.path.join(rdir, f), kind)
    out = []
    for key in sorted(found, key=lambda k: (k[0], k[1], k[2]), reverse=True):
        f, kind = found[key]
        n, letter, lab = key
        vname = f"v{n}{letter}" if n else ""
        e = edit_model.read(os.path.join(edir, "versions", vname, "edit.yaml")) if vname else None
        if n and str(n) == cur_v and not letter and not lab:
            e = cur
        words = []
        if e:
            if e.get("audio") or (e.get("song") or {}).get("beats"):
                words.append(f"beat-locked to the song{', %g bpm' % float(e['bpm']) if e.get('bpm') else ''}")
            else:
                words.append("before the song (placeholder beat)")
        tl = None
        if e and e.get("segments"):
            try:
                mp = edit_engine.timeline(e, p["_clips"], d)
                tl = {"length": mp["length"], "segments": [
                    {"start": s["start"], "end": s["end"], "land": s["land"],
                     "shot": (re.match(r"([A-Za-z]{1,4}\d{1,3}[a-z]?)_", os.path.basename(s["clip"])) or [None, ""])[1],
                     "note": " ".join(str(s.get("note") or "").split())[:120], "repair": autoedit.edit_repair.plain(s.get("repair") or ""),
                     "effects": [{"t": x["t"], "name": EFFECT_WORDS.get(x["key"], x["key"].replace("_", " "))} for x in s["effects"]]
                                + ([{"t": s["start"], "name": "crossfade in" if (s["transition_in"] or {}).get("type") == "fade" else "transition in"}] if s.get("transition_in") else [])}
                    for s in mp["segments"]]}
            except Exception:
                tl = None
        L = _render_len(f)
        label = (f"Edited cut {vname}" + (" (lab)" if lab else "") if n else f"Studio render {int(letter[1:])} of the current cut") + \
                f" · {int(L // 60)}:{int(round(L % 60)):02d}" + "".join(" · " + w for w in words) + (" · preview size" if kind == "preview" else "")
        out.append({"key": f"{vname}{'-lab' if lab else ''}" or letter, "label": label, "file": f, "current": bool(n and str(n) == cur_v and not letter and not lab),
                    "length": round(L, 2), "timeline": tl, "check": _read_check(d, f)})
    try:
        pv = autoedit.preview_state(os.path.basename(d.rstrip("/"))) or {}
        jobs = autoedit.review_states(d, p) if pv.get("job") or not pv else []
        previews = []
        for candidate in [pv, *(j for j in jobs if j["job"] != pv.get("job"))]:
            primary = candidate is pv
            pv = candidate
            rounds = pv.get("rounds") or ([pv] if pv.get("file") else [])
            kept = pv.get("kept_round", len(rounds) - 1)
            for index, version in enumerate(rounds):
                file = version.get("file")
                if not file or not os.path.isfile(file):
                    continue
                timeline = version.get("timeline")
                if timeline:
                    tl = {**timeline, "segments": [
                        {**seg, "shot": (re.match(r"([A-Za-z]{1,4}\d{1,3}[a-z]?)_", os.path.basename(seg["clip"])) or [None, ""])[1],
                         "effects": [{**x, "name": EFFECT_WORDS.get(x["key"], x["key"].replace("_", " "))} for x in seg["effects"]]}
                        for seg in timeline["segments"]]}
                else:
                    tl = None
                length = tl["length"] if tl else _render_len(file)
                label = (os.path.basename(file) if pv.get("export") else
                         "Version " + str(index + 1) + " · " + (version.get("reason") or "Studio's first cut"))
                previews.append({"key": ((pv.get("job") or "plan") + f"-{index + 1}") if not primary else
                                         ("plan" if index == 0 else f"plan-{index + 1}"), "label": label, "file": file,
                                 "current": primary and index == kept, "length": round(length, 2), "timeline": tl, "check": version.get("check"),
                                 "round": index, "job": pv.get("job")})
        registered_files = {entry["file"] for entry in previews}
        out = previews + [entry for entry in out if entry["file"] not in registered_files]
    except (Exception, SystemExit):
        pass
    return out


def _kept_clips(st):
    """Every kept clip the Cut list shows (a beat's kept take covers its shots), plus each shot's own kept clip (absolute paths)."""
    out = []
    for f in [i.get("file") for i in ((st.get("cut") or {}).get("items") or []) if not i.get("fixed")] + [s.get("keeper_clip") for s in st.get("shots") or []]:
        if f and f not in out:
            out.append(f)
    return out


def edit_state(pid):
    """The Cut tab's auto-edit part (plan card, song, direction, inbox clips) in plain words, plus any plan task running."""
    v = autoedit.card_view(pid)
    v["preview"] = autoedit.preview_state(pid)
    d, p, *_ = lgc.load(pid)
    v["review_jobs"] = autoedit.review_states(d, p)
    run = [t_ for t_ in TASKS if t_.get("pid") == pid and t_.get("kind") == "edit"]
    v["task"] = ({"state": run[-1]["state"], "msg": run[-1].get("msg") or "", "progress": run[-1].get("progress") or ""} if run else None)
    return v


def edit_plan_start(pid, body):
    if any(t_.get("pid") == pid and t_.get("kind") == "edit" and t_["state"] == "running" for t_ in TASKS):
        return {"ok": False, "msg": "A plan is already being drafted."}
    st = state(pid)
    kept = _kept_clips(st)
    holder = {}

    def go():
        r = autoedit.make_plan(pid, kept, lambda m: holder["t"].update(progress=m))
        return r["ok"], r["msg"]
    holder["t"] = _task(pid, "cut", "edit", "draft the edit plan (measure, repair pass, plan)", 0, go)
    return {"ok": True, "msg": "Drafting the plan: measuring the clips and the song, then the repair pass. About a minute."}


def song_upload(pid, name, raw):
    if not str(name or "").lower().endswith(autoedit.AUDIO + autoedit.VIDEO):
        return {"ok": False, "msg": "That isn't a sound or video file Studio can read."}
    return autoedit.set_song(pid, name=name, raw=raw)


def fixed_cut_view(e, p, d, cut):
    src = e.get("source") or {}
    what = {"montage": f"montage v{src.get('version')}", "plan": "the approved plan", "lgc": "edit.yaml"}.get(src.get("kind"), src.get("kind") or "edit")
    items = []
    for i, s in enumerate(e.get("segments") or []):
        ps = edit_engine.pieces_of(s)
        m = re.match(r"([A-Za-z]{1,4}\d{1,3}[a-z]?)_", os.path.basename(s["clip"]))
        shot = s.get("shot") or (m.group(1) if m else "")
        note = " ".join(str(s.get("note") or "").split())
        short = note if len(note) <= 72 else note[:72].rsplit(" ", 1)[0] + "…"
        items.append({"id": f"seg{i + 1}", "label": f"{shot} {short}".strip(), "shots": [shot] if shot else [],
                      "file": edit_engine.clip_path(s, p["_clips"], d), "kind": "segment", "fixed": True,
                      "words": edit_model.describe(s), "repair": s.get("repair"),
                      "fx": {"trim_in": ps[0][0], "trim_out": ps[-1][1]}})
    return {"items": items, "missing": [], "mode": cut.get("mode"), "fixed": {"what": what, "segments": len(items)}}


def set_cutfx(pid, body):
    d, p, *_ = lgc.load(pid)
    if autoedit.fixed_edit(d, p):
        return {"ok": False, "msg": "This cut comes from a montage or a plan, so its segments change through the auto-edit. Per-segment adjusting comes with the review screen."}
    fx = {}
    sp = float(body.get("speed") or 1)
    if abs(sp - 1) > 1e-3:
        fx["speed"] = max(0.25, min(4.0, round(sp, 3)))
    for k in ("trim_in", "trim_out"):
        if body.get(k) not in (None, ""):
            fx[k] = round(max(0.0, float(body[k])), 2)
    if body.get("crop_pos") not in (None, ""):          # where the fill crop sits along the cropped axis: 0 left/top, 50 centre (default, not stored), 100 right/bottom
        cp = round(min(100.0, max(0.0, float(body["crop_pos"]))), 1)
        if abs(cp - 50) > 1e-6:
            fx["crop_pos"] = int(cp) if cp == int(cp) else cp
    if body.get("reverse"):
        fx["reverse"] = True
    for k in ("fade_in", "fade_out"):
        if body.get(k) not in (None, "", 0, "0"):
            fx[k] = round(min(5.0, max(0.0, float(body[k]))), 2)
    for k in ("zoom", "flash"):
        if body.get(k) not in (None, "", "none"):
            fx[k] = body[k]
    for k in ("shake", "glitch", "blur_in", "bw", "ramp"):
        if body.get(k):
            fx[k] = True
    if body.get("freeze") not in (None, "", 0, "0"):
        fx["freeze"] = round(min(5.0, max(0.0, float(body["freeze"]))), 2)
    if body.get("transition") and body["transition"] != "cut":
        fx["transition"] = body["transition"]
        fx["transition_dur"] = round(min(3.0, max(0.1, float(body.get("transition_dur") or 0.5))), 2)
    if body.get("smooth") and fx.get("speed", 1) < 1:
        fx["smooth"] = True
    note = " ".join(str(body.get("note") or "").split())[:600]
    if note:                                           # the edit plan's words for this join, incl. what the render can't do (sound, alignment)
        fx["note"] = note
    _review_write(d, p.get("_version"), body["id"], {"cut": fx or None})
    return {"ok": True, "fx": fx}


def set_gate(pid, body):
    """Marks a stage done, waived (skipped, with a reason) or open again, editing only that line of project.yaml."""
    gate, st, note = body.get("gate"), body.get("state"), " ".join((body.get("note") or "").split())
    if gate not in lgc.PHASES or st not in ("done", "waived", "open"):
        return {"ok": False, "msg": "unknown stage or state"}
    if st == "waived" and not note:
        return {"ok": False, "msg": "Say why it's skipped (it goes in the project record)."}
    if st == "done" and gate in ("produce", "edit", "release", "learn"):
        directory, project, shots, *_ = lgc.load(pid)
        if reason := lgc.production_prerequisite(directory, project, shots):
            return {"ok": False, "msg": reason}
    f = os.path.join(lgc.PROJ, pid, "project.yaml")
    with LOCK:
        t = open(f, encoding="utf-8").read()
        rx = re.compile(rf"^(  {gate}:)[ \t]*([A-Za-z]+)[ \t]*(#.*)?$", re.M)
        m = rx.search(t)
        if not m:
            return {"ok": False, "msg": f"no {gate} line under gates: in project.yaml"}
        old = (m.group(3) or "").lstrip("# ").strip()
        stamp = datetime.date.today().isoformat()
        comment = f"{note} (Grace, {stamp})" if note else (f"set in Studio {stamp}" if st != "open" else "reopened in Studio " + stamp)
        if old and st != "open":
            comment += f" | was: {old}"
        t = t[:m.start()] + f"{m.group(1)} {st:<10}# {comment}" + t[m.end():]
        atomic_write(f, t, recover=True)
    return {"ok": True}


def open_render_review(pid, body):
    """Attach review to a saved file without guessing its original edit settings."""
    import edittools

    d, p, _, _, _, media = lgc.load(pid)
    state_ = state(pid)
    entries = {cut["file"] for cut in state_.get("edited") or []}
    entries.update(state_.get("renders") or [])
    f = body.get("file")
    if not isinstance(f, str) or f not in entries or not allowed_path(pid, f):
        return {"ok": False, "msg": "Choose a saved render from the Cut tab."}
    if any(r["file"] == f for job in autoedit.review_states(d, p) for r in job["rounds"]):
        return {"ok": True, "msg": "Review is available."}
    timeline = autoedit._json(os.path.splitext(f)[0] + ".map.json") or {
        "length": _render_len(f), "fps": 30, "segments": []}
    check = edittools.auto_check(d, p, media, f, preview="-preview" in os.path.basename(f))
    autoedit.register_render(d, p, f, None, timeline, check, archive=True)
    return {"ok": True, "msg": "Review is available on this render."}


def cut_approval_blockers(d, p, shots, file):
    prior = lgc.production_prerequisite(d, p, shots)
    check = "" if lgc.cut_release_ready(d, p, file) else "This exact render needs a passing export check, Editor review and your approval."
    return [reason for reason in (prior, check) if reason]


def is_saved_render(p, file):
    render_folder = os.path.join(p.get("_vroot") or p["_media"], "renders")
    return (os.path.splitext(file)[1].lower() in autoedit.VIDEO
            and os.path.dirname(os.path.realpath(file)) == os.path.realpath(render_folder))


def cut_verdict_card(pid, file):
    d, p, shots, *_ = lgc.load(pid)
    if not file or not is_saved_render(p, file) or not allowed_path(pid, file):
        return {"ok": False, "msg": "Choose a saved render from this project."}
    blockers = cut_approval_blockers(d, p, shots, file)
    if blockers:
        return {"ok": True, "cards": [], "blockers": blockers}
    deck = autoedit.deck()
    round_, snapshot = autoedit.round_for_file(d, p, file)
    snapshot = snapshot or {}
    return {"ok": True, "cards": edit_learning.cards_used(snapshot, deck), "ratings": round_.get("ratings") or {},
            "styles": list(deck.get("style_leans") or {}),
            "style": (snapshot.get("source") or {}).get("style") or autoedit.settings(pid).get("deck_style")}


def bible_view(d, p):
    try:
        data = character_bibles.load(d)
    except (OSError, ValueError, yaml.YAMLError):
        return {"error": "Check the format of bibles/characters.yaml."}
    cards = data.get("characters") or {}
    if not isinstance(cards, dict):
        return {"error": "The character bible needs a characters mapping."}
    approved_masters = {m.get("id") for m in p.get("masters") or [] if isinstance(m, dict) and m.get("approved") is True}
    return {"insert": data.get("use_in_video_prompt") is True,
            "cards": [{"id": cid, "approved": card.get("approved") is True, "master": card.get("master"),
                       "master_ready": card.get("master") in approved_masters, "prompt": card.get("prompt") or {},
                       "signature": card.get("signature"), "source": card.get("source")}
                      for cid, card in cards.items() if isinstance(card, dict)]}


def set_bible_review(pid, body):
    d, p, *_ = lgc.load(pid)
    with LOCK:
        try:
            data = character_bibles.load(d)
            current = bible_view(d, p)
            if not current.get("cards"):
                return {"ok": False, "msg": "Add the character bible before changing its approval."}
            if type(body.get("insert")) is bool:
                if body["insert"] and not any(c["approved"] and c["master_ready"] for c in current["cards"]):
                    return {"ok": False, "msg": "Approve a character bible with an approved master first."}
                data["use_in_video_prompt"] = body["insert"]
            elif type(body.get("approved")) is bool and isinstance(body.get("character"), str):
                card = next((c for c in current["cards"] if c["id"] == body["character"]), None)
                if not card or (body["approved"] and not card["master_ready"]):
                    return {"ok": False, "msg": "The character needs a linked, approved master."}
                data["characters"][body["character"]]["approved"] = body["approved"]
            else:
                return {"ok": False, "msg": "Choose a character approval or prompt-insertion setting."}
            path = os.path.join(d, "bibles", "characters.yaml")
            backup = os.path.join(os.path.dirname(lgc.ROOT), "_to_delete", "character-bible-reviews")
            os.makedirs(backup, exist_ok=True)
            stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
            shutil.copy2(path, os.path.join(backup, f"{pid}-{stamp}.yaml"))
            with tempfile.NamedTemporaryFile(dir=os.path.dirname(path), mode="w", encoding="utf-8", delete=False) as file:
                temp = file.name
                try:
                    yaml.safe_dump(data, file, allow_unicode=True, sort_keys=False)
                    file.close()
                    os.replace(temp, path)
                finally:
                    if os.path.exists(temp):
                        os.unlink(temp)
        except (OSError, ValueError, yaml.YAMLError):
            return {"ok": False, "msg": "Could not save the character bible."}
    return {"ok": True, "bibles": bible_view(d, p)}


def nudge_technique(pid, body):
    d, p, *_ = lgc.load(pid)
    note = body.get("note")
    if not isinstance(note, str) or not note.strip():
        return {"ok": False, "msg": "Add one short reason for the nudge."}
    if not isinstance(body.get("card"), str):
        return {"ok": False, "msg": "Choose a technique."}
    try:
        edit_learning.record(lgc.ROOT, edit_model.edit_dir(d, p.get("_version")), pid, body.get("style"),
                             {body["card"]: body.get("rating")}, note=note)
    except (OSError, ValueError) as exc:
        return {"ok": False, "msg": str(exc)}
    return {"ok": True}


def lock_cut(pid, body):
    """Records a saved compile as THE final cut for this version and marks the edit stage done."""
    d, p, shots, *_ = lgc.load(pid)
    f = body.get("file")
    if body.get("unlock"):
        _review_write(d, p.get("_version"), "_cut", {"final": None})
        return {"ok": True}
    if not f or not is_saved_render(p, f) or not os.path.isfile(f) or not allowed_path(pid, f):
        return {"ok": False, "msg": "file not found"}
    blockers = cut_approval_blockers(d, p, shots, f)
    override = str(body.get("override_reason") or "").strip()[:1000]
    who = approvals.of(body)
    if blockers and not approvals.is_grace(who):
        return {"ok": False, "msg": " ".join(blockers) + " " + approvals.WAITS, "approval_blocked": True, "waits_for_grace": True}
    if blockers and not override:
        return {"ok": False, "msg": " ".join(blockers), "approval_blocked": True}
    if body.get("verdicts"):
        deck = autoedit.deck()
        used = {card["id"] for card in edit_learning.cards_used(autoedit.round_for_file(d, p, f)[1], deck)}
        try:
            identity = __import__("edit_review").render_identity(f)
            edit_learning.record(lgc.ROOT, edit_model.edit_dir(d, p.get("_version")), pid, body.get("style"),
                                 body["verdicts"], used=used, render=f"{os.path.basename(f)}/{identity}", note=body.get("note", ""))
        except (OSError, ValueError) as exc:
            return {"ok": False, "msg": str(exc)}
    m = re.search(r"-compile-(shots|beats|both|edit)-v\d+", os.path.basename(f))
    final = {"file": os.path.basename(f), "method": m.group(1) if m else None,
             "locked": datetime.datetime.now().isoformat(timespec="minutes"), "by": approvals.stamp(who)}
    if blockers:
        final["override"] = approvals.stamp(who, reason=override, checks=blockers, sha1=lgc._sha1(f))
    _review_write(d, p.get("_version"), "_cut", {"final": final})
    try:                      # AGE-437: the release record is written when the cut is locked; it never blocks the lock
        if os.path.join(lgc.ROOT, "tools") not in sys.path:
            sys.path.insert(0, os.path.join(lgc.ROOT, "tools"))
        import release_record
        release_record.write_record(d)
    except Exception as exc:  # noqa: BLE001
        print(f"release record not written: {exc}", file=sys.stderr)
    try:                      # AGE-418: the debrief opens by itself when a cut is locked
        debrief.open_debrief(d)
    except Exception as exc:  # noqa: BLE001
        print(f"debrief not opened: {exc}", file=sys.stderr)
    return {"ok": True}


def set_cutmode(pid, body):
    d, p, *_ = lgc.load(pid)
    m = body.get("mode")
    if m not in CUT_MODES:
        return {"ok": False, "msg": f"unknown mode {m}"}
    _review_write(d, p.get("_version"), "_cut", {"mode": m})
    return {"ok": True}


def set_cutlook(pid, body):
    d, p, *_ = lgc.load(pid)
    look = {k: body[k] for k in ("grade", "grain", "vignette", "letterbox") if body.get(k) not in (None, "", False, "none")}
    _review_write(d, p.get("_version"), "_cut", {"look": look or None})
    return {"ok": True, "look": look}


def current_edit(pid, st=None, sound=False):
    """The cut Studio renders (auto-edit Phase 1): edit/edit.yaml when it is a fixed cut (from a montage or a plan),
    otherwise the Cut list as an edit (kept clips in story order, one segment each, the Cut tab's settings)."""
    d, p, *_ = lgc.load(pid)
    e = autoedit.fixed_edit(d, p)
    if e:
        if sound and e.get("base") == "cut":
            e["keep_sound"] = True
        return e, "edit"
    st = st or state(pid)
    rate = edit_model.edit_rate(d, p.get("_version"), [it["file"] for it in st["cut"]["items"] if it.get("file")], p.get("project"),
                                autoedit._tools()[1], save=False)[0]
    return edit_model.from_cut(st["cut"]["items"], st.get("cut_look") or {}, p.get("_aspect") or "16:9", st["cut"].get("mode") or "both",
                               p["_clips"], d, sound, fps=rate), st["cut"].get("mode") or "both"


def render_compile(pid, body):
    """Renders the current cut into one mp4 in media/<version>/renders through the one engine (bin/edit_engine.py):
    the Cut list (same size, 30 fps, generated audio dropped unless asked) or the fixed edit in edit/edit.yaml."""
    d, p, shots, edit, takes, media = lgc.load(pid)
    st = state(pid)
    sound = bool(body.get("sound"))
    ratings = {}
    if body.get("job"):
        e = autoedit.cut_snapshot(d, p, body["job"], body.get("round"))
        if not e:
            return {"ok": False, "msg": "Choose a finished cut version to export."}
        tagm = "edit"
        ratings = autoedit.ratings_for_round(d, p, body["job"], body.get("round"))
    else:
        e, tagm = current_edit(pid, st, sound)
    if body.get("edited") and tagm != "edit":     # explain the missing creative plan before showing lower-level provenance details
        return {"ok": False, "no_edit": True, "msg": "There is no edited cut yet. Draft and approve the plan in Plan settings."}
    try:
        import knowledge_gate
        knowledge_gate.require_edit(d, e, "Studio current cut")
    except knowledge_gate.GateError as x:
        return {"ok": False, "knowledge_gate": True, "msg": str(x)}
    n_seg = len(e.get("segments") or [])
    if not n_seg:
        return {"ok": False, "msg": "Nothing approved yet to compile."}
    rdir = os.path.join(p["_vroot"], "renders")
    os.makedirs(rdir, exist_ok=True)
    tag = f"{pid}-{p.get('_version') or 'main'}-compile-{tagm}"
    def go(out):
        import videogen as V
        ff = V.tool("ffmpeg")
        if not ff:
            return False, "ffmpeg is not installed on this Mac: install it (brew install ffmpeg) and try again"
        try:
            timeline = edit_engine.render(e, p["_clips"], out, os.path.join(rdir, "_work"), project_dir=d, ffmpeg=ff, ffprobe=V.tool("ffprobe") or "ffprobe")
        except edit_engine.RenderError as x:
            return False, str(x)[-1200:]
        if os.path.exists(out):
            try:
                import edittools     # the export check on every finished film; never fails the render
                check = edittools.auto_check(d, p, media, out, {**e, "_spans": edittools.spans_from_timeline(timeline)})
                autoedit.register_render(d, p, out, e, timeline, check, ratings=ratings)
            except Exception as exc:
                return False, f"Render saved. Could not register its review: {str(exc)[-200:]}"
        return os.path.exists(out), os.path.basename(out)
    with LOCK:
        started = {t.get("output") for t in TASKS if t.get("pid") == pid and t.get("state") == "running"}
        n = 1
        while True:
            out = os.path.join(rdir, f"{tag}-v{n}.mp4")
            if out not in started and not os.path.exists(out):
                break
            n += 1
        task = _task(pid, "cut", "render", f"compile {n_seg} clip(s) -> {os.path.basename(out)}", 0,
                     lambda: go(out))
        task["output"] = out
    return {"ok": True, "task": task["id"], "msg": f"Exporting {os.path.basename(out)}."}


def _dur(f):
    r = subprocess.run([__import__("videogen").tool("ffprobe") or "ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 3.0


def _gate_note(d, gate):
    f = os.path.join(d, "project.yaml")
    m = re.search(rf"^  {gate}:[ \t]*[A-Za-z]+[ \t]*#[ \t]*(.*)$", open(f, encoding="utf-8").read(), re.M) if os.path.exists(f) else None
    return m.group(1).strip() if m else ""


def _take_reviews(d):
    """Latest Script Supervisor review per take file -> {file: {recommendation, summary, brief, task, status}}."""
    out = {}
    try:
        for x in sorted(capability_tasks.list_tasks(d), key=lambda x: str(x.get("updated_at") or "")):
            if x.get("capability") != "review_video":
                continue
            f = str((x.get("scope") or {}).get("take") or "")
            row = {"task": x.get("id"), "status": x.get("status")}
            if x.get("status") == "failed" and x.get("detail"):
                row["reason"] = str(x.get("detail"))[:200]
            ap = (x.get("artifact") or {}).get("path")
            if ap and os.path.isfile(os.path.join(d, ap)):
                a = capability_tasks._load(os.path.join(d, ap))      # cached by file identity (Dec 16)
                checker = a.get("checker") or {}
                # Dec 9 (gap 4): a review counts only for the exact file it watched, like a stills check
                seen = (x.get("scope") or {}).get("take_sha1")
                clip = os.path.join(d, "media", "clips", os.path.basename(f))
                try:
                    current = os.path.isfile(clip) and bool(seen) and lgc._sha1(clip) == seen
                except OSError:
                    current = False
                row.update(recommendation=a.get("recommendation"), summary=a.get("summary"), brief=a.get("revision_brief"),
                           cause=a.get("cause"), sound_review=a.get("sound_review"),
                           checker=checker, evidence=a.get("evidence") or [], stale=not current,
                           ready=(current and x.get("status") in ("needs_approval", "completed") and checker.get("independent") is True
                                  and checker.get("maker") != checker.get("reviewer") and bool(a.get("evidence"))))
            out[f] = row
    except Exception:
        pass
    return out


def beats_state(d, p, shots, media, jobs):
    groups = lgc.load_groups(d)
    reviews = _take_reviews(d)
    out = []
    for g in groups:
        try:
            gi = lgc.group_info(d, p, shots, g, groups)
        except Exception as e:
            out.append({"id": g["id"], "title": g.get("title"), "error": f"{type(e).__name__}: {e}", "shots": g.get("shots") or [], "segments": [], "takes": [], "keeper_take": None})
            continue
        # G01_v2.mp4 from Studio's own runs, and G01_take1.mp4 from takes made on the provider's website (AGE-403)
        pat = re.compile(rf"^{re.escape(g['id'])}_(v|take)\d+(_[A-Za-z0-9._-]+)?\.(mp4|mov)$", re.I)
        takes_ = _files([p.get("_clips")], pat, (".mp4", ".mov"))
        if not gi.get("keeper_clip"):   # no keeper chosen in Studio yet: use the takes log's keeper=yes row for this group
            kept = [r for r in lgc.read_csv(os.path.join(d, "takes.csv"))
                    if str(r.get("shot")) == g["id"] and str(r.get("keeper") or "").lower() == "yes" and r.get("file")]
            hit = next((t_ for r in reversed(kept) for t_ in takes_ if os.path.basename(t_) == os.path.basename(str(r["file"]))), None)
            if hit:
                gi = dict(gi, keeper_clip=hit)
        lasts = {}
        for j in jobs:
            if j.get("shot") == g["id"] and j.get("file"):
                lasts[j["file"]] = j.get("last_frame")
        segs = []
        by = {x["id"]: x for x in shots}
        for sid in gi["shots"]:
            t = by.get(sid, {}).get("time")
            if isinstance(t, list) and len(t) == 2:
                segs.append((sid, round(t[0] - gi["t0"], 2), round(t[1] - gi["t0"], 2)))
        lo, hi = __import__("videogen").duration_range(gi["model"])
        src = {t_: _take_source(t_) for t_ in takes_}
        out.append(dict(gi, start=_abs(d, p, media, gi["start"]), end=_abs(d, p, media, gi["end"]), takes=takes_,
                        keeper_take=_abs(d, p, media, gi["keeper_clip"]), segments=segs, min_s=lo, max_s=hi,
                        billed_s=max(lo, lgc.clip_seconds(gi["duration"])),
                        jobs=[{k: j.get(k) for k in ("state", "model", "est_cost", "file", "submitted")} for j in jobs if j.get("shot") == g["id"]],
                        takes_meta=[{"file": t_, "last_frame": lasts.get(os.path.basename(t_)) or src[t_].get("last_frame"),
                                     "last_path": _abs(d, p, media, lasts.get(os.path.basename(t_)) or src[t_].get("last_frame")),
                                     "src_start": src[t_].get("start"), "src_start_path": _abs(d, p, media, src[t_].get("start")),
                                     "src_end": src[t_].get("end"), "src_end_path": _abs(d, p, media, src[t_].get("end")),
                                     "review": reviews.get(os.path.basename(t_))} for t_ in takes_],
                        rejected=[t_ for t_ in takes_ if os.path.basename(t_) in _rejected_files(d)]))
    return out


def _take_source(clip):
    """Start / end image names a take was made from, and its last frame, from the .json saved beside the clip ({} if none)."""
    try:
        j = json.load(open(os.path.splitext(clip)[0] + ".json", encoding="utf-8"))
    except Exception:
        return {}
    name = lambda x: os.path.basename(str(x)) if x else None
    return {"start": name(j.get("start")), "end": name(j.get("end")), "last_frame": name(j.get("last_frame"))}


def _beat_legacy_clear(d, shots, sid, which):
    """A still was just approved on shot `sid` (which: "start" or "end"). The shot's choice is the one source of truth
    (lgc.group_info reads it first), so drop the legacy copy kept on any beat that takes its frame from this shot:
    keeper_still on beats anchored on it, end_still on beats whose end_frame is it. Returns the beat ids changed."""
    f = os.path.join(d, "groups.yaml")
    if not os.path.exists(f):
        return []
    ids = {s["id"] for s in shots}
    hit = []
    with LOCK:
        groups = lgc.load_groups(d)
        for g in groups:
            if which == "start":
                mine = [i for i in g.get("shots") or [] if i in ids]
                if lgc.anchor_id(g) == sid and "keeper_still" in g:
                    g.pop("keeper_still")
                    hit.append(g["id"])
            elif g.get("end_frame") == sid and "end_still" in g:
                g.pop("end_still")
                hit.append(g["id"])
        if hit:
            _save_groups(d, groups)
    return hit


def _save_groups(d, groups):
    f = os.path.join(d, "groups.yaml")
    head = "".join(l for l in open(f, encoding="utf-8") if l.startswith("#")) if os.path.exists(f) else ""
    body = "groups:\n" + "".join("- " + yaml.safe_dump(g, allow_unicode=True, sort_keys=False, default_flow_style=True, width=1000).strip() + "\n" for g in groups)
    atomic_write(f, head + body, recover=True)


def beat_set(pid, body):
    """Edits one field of one beat in groups.yaml: prompt / look (text, or null to go back to automatic), model, anchor, start, shots."""
    d = os.path.join(lgc.PROJ, pid)
    with LOCK:
        groups = lgc.load_groups(d)
        g = next((x for x in groups if x["id"] == body["beat"]), None)
        if not g:
            return {"ok": False, "msg": f"no beat {body['beat']}"}
        field, val = body["field"], body.get("value")
        if field not in ("prompt", "prompt_source", "prompt_provenance", "input_mode", "references_approved", "look", "model", "anchor", "start", "end_frame", "shots", "title", "hold"):
            return {"ok": False, "msg": f"can't set {field}"}
        if isinstance(val, str):
            val = val.strip() if field in ("prompt",) else " ".join(val.split())
        if field == "hold":
            val = None if val else False        # on = default (remove the key), off = hold: false
        if val is None or (val == "" and field not in ("look",)):
            g.pop(field, None)
        else:
            g[field] = val
        _save_groups(d, groups)
    return {"ok": True}


def _take_keep_check(d, p, shots, name, body):
    """Keep a take (Beats tab or one shot): -> (error reply or None, override record or None).
    Needs a finished independent review of this exact file. A review that says revise or reject blocks Keep;
    only Grace, in Studio's page and with a reason, can keep it anyway (Dec 9)."""
    if reason := lgc.production_prerequisite(d, p, shots):
        return {"ok": False, "msg": reason}, None
    review = _take_reviews(d).get(name) or {}
    if review.get("stale") and review.get("recommendation"):
        return {"ok": False, "msg": "This take changed after its review. Review this exact file before keeping it."}, None
    if not review.get("ready"):
        return {"ok": False, "msg": "This take needs a completed independent review with timestamped evidence before it can be kept."}, None
    verdict = review.get("recommendation")
    if verdict in ("keep",):
        return None, None
    who, why = approvals.of(body), str(body.get("override_reason") or "").strip()[:1000]
    said = {"revise": "revise", "reject": "reject"}.get(verdict, f"no keep ({verdict or 'no verdict'})")
    if not approvals.is_grace(who):
        return {"ok": False, "msg": f"The review says {said}. " + approvals.WAITS, "review_blocked": True, "waits_for_grace": True}, None
    if not why:
        return {"ok": False, "msg": f"The review says {said}. Write why you keep it anyway.", "review_blocked": True}, None
    return None, approvals.stamp(who, reason=why, review=verdict, review_task=review.get("task"))


def beat_review(pid, body):
    d, p, shots, edit, takes, media = lgc.load(pid)
    v, gid, act = p.get("_version"), body["beat"], body["action"]
    name = os.path.basename(body.get("file") or "")
    if act == "keep":
        refused, override = _take_keep_check(d, p, shots, name, body)
        if refused:
            return refused
        _review_write(d, v, gid, {"keeper_clip": name, "status": "keeper",
                                  "keeper_clip_by": approvals.stamp(approvals.of(body)), "keeper_clip_override": override})
        _takes_mark(d, name, keeper="yes", version=v)
    elif act == "unset":
        cur = (lgc._review(d).get(v or "_") or {}).get(gid, {}).get("keeper_clip")
        if cur:
            _takes_mark(d, cur, keeper="candidate", version=v)
        _review_write(d, v, gid, {"keeper_clip": None, "status": None})
    elif act == "reject":
        reason = body.get("reason") or "rejected"
        kind = str(body.get("cause_kind") or "")
        if kind and kind not in capability_tasks.task_pack.CAUSES:
            return {"ok": False, "msg": f"unknown cause {kind}"}
        if kind == "input_still":
            body["cause"] = "start"                      # the existing still-reopening route below
        # AGE-461: takes.csv carries the cause as `cause: note`, so the next prompt task can read it (task_pack.past_causes)
        _takes_mark(d, name, keeper="no", reason=(f"{kind}: {reason}" if kind else reason), version=v)
        cur = (lgc._review(d).get(v or "_") or {}).get(gid, {}).get("keeper_clip")
        if cur == name:
            _review_write(d, v, gid, {"keeper_clip": None, "status": None})
        # Dec 7, G09: the take copied an over-the-shoulder start still; rewriting the prompt could not fix that. When the
        # start frame is the cause, the anchor's still goes back to review instead of the prompt to the engineer.
        if body.get("cause") == "start":
            group = next((g for g in lgc.load_groups(d) if str(g.get("id")) == str(gid)), None)
            anchor = lgc.anchor_id(group) if group else None
            if anchor and group.get("start") != "chain":
                review(pid, {"shot": anchor, "action": "unset", "field": "keeper_still"})
                return {"ok": True, "msg": f"Rejected. {anchor}'s start still is no longer approved: say what it should show in its drawer (Shots tab), remake it, and the beat's prompt stays as it is."}
        # A rejection in a Studio-native project is actionable production feedback, not a dead-end note.
        if os.path.isfile(os.path.join(d, "source", "script-spec.yaml")):
            groups = lgc.load_groups(d)
            group = next((g for g in groups if str(g.get("id")) == str(gid)), None)
            if group:
                task = _assign_revision(pid, d, groups, group, dict({"take": name, "reason": reason}, **({"cause": kind} if kind else {})), "after rejected take")
                if task:
                    return {"ok": True, "revision_task": task["id"], "msg": "Rejected. Studio assigned the feedback to the Seedance engineer; the revised prompt will wait for approval."}
    else:
        return {"ok": False, "msg": f"unknown action {act}"}
    return {"ok": True}


def _assign_revision(pid, d, groups, group, why, label):
    """Mark a beat's prompt as needing revision and start the Seedance engineer, unless a prompt task is already open."""
    gid = group.get("id")
    prev = group.get("revision_required") or {}
    if prev.get("reason") and prev["reason"] not in str(why.get("reason")):      # a send-back keeps the take's rejection reason
        why = dict(why, reason=f"{why.get('reason')} Still to fix from before: {prev['reason']}", take=why.get("take") or prev.get("take"))
    group["revision_required"] = dict(why, at=datetime.datetime.now().isoformat(timespec="seconds"))
    _save_groups(d, groups)
    active = next((t for t in capability_tasks.list_tasks(pid) if t.get("capability") == "write_group_prompt"
                   and str((t.get("scope") or {}).get("group")) == str(gid)
                   and t.get("status") in ("prepared", "running", "needs_approval")), None)
    if active:
        return None
    p = lgc.load(pid)[1]
    model = group.get("model") or lgc.resolve_model(p, {})[0]
    def revise():
        result = capability_runner.run_group_prompt(pid, gid, model)
        return result.get("status") == "needs_approval", result.get("detail") or result.get("status")
    return _task(pid, gid, "capability", f"revise {gid} prompt {label}", 0, revise)


def record_release(pid, body):
    platform = " ".join(str(body.get("platform") or "").split())[:80]
    posted_on = str(body.get("posted_on") or "")
    url = str(body.get("url") or "").strip()[:1000]
    try:
        day = datetime.date.fromisoformat(posted_on)
    except ValueError:
        return {"ok": False, "msg": "Choose the publication date."}
    if not platform or day > datetime.date.today():
        return {"ok": False, "msg": "Choose the platform and a publication date that is not in the future."}
    d = os.path.join(lgc.PROJ, pid); path = os.path.join(d, "project.yaml")
    with LOCK, take_lock(path):
        data = lgc.yload(path) or {}; release = data.setdefault("release", {})
        release.update(posted_on=posted_on, platform=platform)
        if url: release["url"] = url
        atomic_write(path, yaml.safe_dump(data, allow_unicode=True, sort_keys=False), recover=True)
    knowledge_feedback.record(pid, "released", capability="release", detail=f"{platform} · {posted_on}", pipe=lgc.ROOT)
    return {"ok": True, "msg": "Release evidence recorded. Studio can now prepare the learning proposal."}


def _clip_seeds(d, p, sid):
    """Seed actually sent for each clip of a shot, keyed by clip file name: {file: {seed, model, expand}}.
    Reads jobs.jsonl first (request.seed is what the provider got, including the random one Studio picks for Eigen),
    then the .json saved next to each clip, for clips whose job line is gone."""
    out = {}
    def add(j):
        f = j.get("file")
        if not f or not str(f).startswith(sid):
            return
        r = j.get("request") or {}
        seed = r.get("seed", j.get("seed"))
        if seed is None:
            return
        out[os.path.basename(f)] = {"seed": seed, "model": j.get("model"), "expand": bool(r.get("use_pe")) if "use_pe" in r else None}
    cd = p.get("_clips")
    if cd and os.path.isdir(cd):
        for f in os.listdir(cd):
            if f.startswith(sid) and f.endswith(".json"):
                try:
                    add(json.load(open(os.path.join(cd, f), encoding="utf-8")))
                except Exception:
                    pass
    jf = os.path.join(d, "jobs.jsonl")
    if os.path.exists(jf):
        for l in open(jf, encoding="utf-8"):
            try:
                j = json.loads(l)
            except ValueError:
                continue
            if j.get("shot") == sid:
                add(j)
    return out


def shot_detail(pid, sid):
    d, p, shots, edit, takes, media = lgc.load(pid)
    s = next((x for x in shots if x["id"] == sid), None)
    if not s:
        return {"error": f"no shot {sid}"}
    I = lgc._imgs()
    line = None
    try:
        line, _ = I.layout_for(d, s)
    except Exception:
        pass
    qd = os.path.join(p["_vroot"], "qc", "blocking")
    mp, vw = os.path.join(qd, f"{sid}_map.png"), os.path.join(qd, f"{sid}_view.png")
    try:
        seeds = _clip_seeds(d, p, sid)
    except Exception:
        seeds = {}
    rows = [dict(t, seed=(seeds.get(os.path.basename(t.get("file") or "")) or {}).get("seed")) for t in takes
            if t.get("shot") == sid or (t.get("type") == "still" and t.get("shot") in (f"{sid}_start", f"{sid}_end"))]
    import videogen
    retakes = {job["file"]: job["autofix"].get("reason") for job in videogen.read_jobs(d)
               if job.get("shot") == sid and job.get("file") and isinstance(job.get("autofix"), dict)}
    for row in rows:
        if row.get("type") != "still":
            continue
        still = _abs(d, p, media, row.get("file"))
        if not still:
            continue
        try:
            record = json.loads(Path(os.path.splitext(still)[0] + ".json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(record, dict):
            row["request"] = {key: record.get(key) for key in ("prompt", "references", "refs", "retake_reason")}
            row["request"]["retake_reason"] = row["request"]["retake_reason"] or retakes.get(row.get("file"))
    ms = []
    try:                                   # B8 (Grace 02:21): which masters the shot is sent with, and why each
        import videogen as V
        why = V.shot_master_reasons(d, sid)
        refs, missing = V.shot_masters(d, sid)
        on_refs = {str(x).partition(":")[0].strip() for x in (s.get("refs") or [])}
        ms = [{"name": n, "path": pth, "label": note, "why": why.get(n, ""), "removable": n in on_refs} for pth, note, n in refs] \
            + [{"name": n, "path": None, "label": "", "why": why.get(n, ""), "missing": w, "removable": n in on_refs} for n, w in missing]
    except Exception:
        ms = []
    return dict(layout=line, map=mp if os.path.exists(mp) else None, view=vw if os.path.exists(vw) else None, takes=rows, seeds=seeds,
                has_blocking=bool(s.get("scene") and s.get("camera_setup") and s.get("blocking")), masters=ms,
                masters_pool=[{"id": str(m.get("id")), "kind": m.get("kind") or "character"} for m in (lgc.yload(os.path.join(d, "project.yaml")) or {}).get("masters") or []
                              if isinstance(m, dict) and m.get("approved") is True and str(m.get("id")) not in {x["name"] for x in ms}])


# ---------------------------------------------------------------- writes
def _review_write(d, version, sid, fields):
    f = os.path.join(d, "review.yaml")
    with LOCK:
        rv = (lgc.yload(f) or {}) if os.path.exists(f) else {}
        k = version or "_"
        rv.setdefault(k, {}).setdefault(sid, {})
        for a, b in fields.items():
            if b is None:
                rv[k][sid].pop(a, None)
            else:
                rv[k][sid][a] = b
        rv[k][sid]["reviewed"] = datetime.datetime.now().isoformat(timespec="seconds")
        head = "# Written by `lgc.py ui`: approvals per version, merged over shots.yaml by lgc.load(). Safe to edit by hand.\n"
        atomic_write(f, head + yaml.safe_dump(rv, allow_unicode=True, sort_keys=False), recover=True)


def _rejected_files(d):
    """Base names of takes marked keeper=no in takes.csv."""
    f = os.path.join(d, "takes.csv")
    if not os.path.exists(f):
        return set()
    try:
        return {os.path.basename(r.get("file") or "") for r in csv.DictReader(open(f, encoding="utf-8")) if (r.get("keeper") or "").strip().lower() == "no"}
    except Exception:
        return set()


def _takes_mark(d, fname, keeper=None, reason=None, version=None):
    f = os.path.join(d, "takes.csv")
    if not os.path.exists(f):
        return
    with LOCK, take_lock(f):
        rows = list(csv.DictReader(open(f, encoding="utf-8")))
        if not rows:
            return
        hdr = list(rows[0].keys())
        hit = False
        for r in rows:
            if r.get("file") == fname or os.path.basename(r.get("file") or "") == os.path.basename(fname or ""):
                hit = True
                if keeper is not None:
                    r["keeper"] = keeper
                if reason is not None:
                    r["failure_reasons"] = reason
        if not hit and fname:   # a file nobody logged (dropped in by hand or by another chat): log it now so the verdict isn't lost
            kind = "video" if fname.lower().endswith((".mp4", ".mov")) else "still"
            sid = re.split(r"[_.\-]", os.path.basename(fname))[0]
            rows.append({**{h: "" for h in hdr}, "date": datetime.date.today().isoformat(), "shot": sid, "type": kind,
                         "tool": "unlogged", "prompt_ref": "logged by Studio at review", "cost_usd": "",
                         "keeper": keeper or "", "failure_reasons": reason or "", "file": fname, "version": version or ""})
        buffer = io.StringIO(newline="")
        writer = csv.DictWriter(buffer, fieldnames=hdr)
        writer.writeheader()
        writer.writerows(rows)
        atomic_write(f, buffer.getvalue(), recover=True)


def _status_after(d, p, media, s, cleared):
    """Status that matches what is still approved after `cleared` is taken away (never moves a cut shot)."""
    if s.get("status") == "cut":
        return "cut"
    pat = re.compile(rf"^{re.escape(s['id'])}[_.\-]", re.I)
    has_clips = bool(_files([p.get("_clips")], pat, (".mp4", ".mov")))
    has_stills = bool(_files([p.get("_stills_v"), os.path.join(media, "stills")], pat, IMG))
    start = None if cleared == "keeper_still" else s.get("keeper_still")
    clip = None if cleared == "keeper_clip" else s.get("keeper_clip")
    if clip:
        return "keeper"
    if start:
        return "motion_ready" if has_clips else "stills_approved"
    return "stills_ready" if has_stills else "planned"


def review(pid, body):
    d, p, shots, edit, takes, media = lgc.load(pid)
    sid, act = body["shot"], body["action"]
    s = next((x for x in shots if x["id"] == sid), None)
    if not s:
        return {"ok": False, "msg": f"no shot {sid}"}
    v = p.get("_version")
    f = body.get("file")
    name = os.path.basename(f) if f else None
    if f and os.path.isabs(f) and os.path.dirname(f) not in (p.get("_stills_v"), os.path.join(media, "stills"), p.get("_clips")) \
            and os.path.realpath(f).startswith(os.path.realpath(d) + os.sep):
        name = os.path.relpath(os.path.realpath(f), os.path.realpath(d))   # e.g. a scene image in masters/ used as the frame
    st = s.get("status", "planned")
    moved = None
    override = {}
    if act in ("start", "end"):
        import stillscheck

        path = _abs(d, p, media, f)
        if (not path or os.path.splitext(path)[1].lower() not in lgc.IMGX
                or not allowed_path(pid, path, (d, p, shots, edit, takes, media))):
            return {"ok": False, "msg": "Choose an image from this project."}
        chain = lgc.chain_from(s, shots)
        chained_frame = _chain_last(d, p, media, chain, shots) if act == "start" and chain is not None else None
        if not chained_frame or os.path.realpath(path) != os.path.realpath(chained_frame):
            verdict = stillscheck.image_verdict(stillscheck.image_checks(d), sid, path)
            if verdict != "KEEP":
                reason = str(body.get("override_reason") or "").strip()
                message = "This image did not pass its stills check." if verdict else "Run a stills check on this exact image first."
                if not approvals.is_grace(approvals.of(body)):
                    return {"ok": False, "msg": message + " " + approvals.WAITS, "still_check_blocked": True, "waits_for_grace": True}
                if not reason:
                    return {"ok": False, "msg": message, "still_check_blocked": True}
                override[f"{act}_check_override"] = approvals.stamp(approvals.of(body), file=name, sha1=lgc._sha1(path), reason=reason[:1000])
        override.setdefault(f"{act}_check_override", None)
        override[f"{act}_image_sha1"] = lgc._sha1(path)
        override[f"{act}_approved_by"] = approvals.stamp(approvals.of(body))
    if act == "start":
        # any still can be the start, whatever its name (B4, Grace 02:07); the still that is now the end moves to the start
        fields = {"keeper_still": name, "status": "stills_approved" if st in ("planned", "stills_ready", "framed", "idea") else st}
        if s.get("end_frame_file") and os.path.basename(str(s["end_frame_file"])) == os.path.basename(name or ""):
            fields["end_frame_file"], fields["end_image_sha1"], moved = None, None, "end"
        _review_write(d, v, sid, {**fields, **override})
        _takes_mark(d, name, keeper="yes", version=v)
        _beat_legacy_clear(d, shots, sid, "start")
    elif act == "end":
        fields = {"end_frame_file": name}
        if s.get("keeper_still") and os.path.basename(str(s["keeper_still"])) == os.path.basename(name or ""):
            fields["keeper_still"], fields["start_image_sha1"], moved = None, None, "start"
            fields["status"] = _status_after(d, p, media, s, cleared="keeper_still")
        _review_write(d, v, sid, {**fields, **override})
        _takes_mark(d, name, keeper="yes", version=v)
        _beat_legacy_clear(d, shots, sid, "end")
        if re.match(r"none\b", str(s.get("end_frame") or "").strip(), re.I):   # the plan said start only: it wants this end now
            _end_frame_back(pid, d, s, name)
    elif act == "start_only":
        return start_only(pid, s, bool(body.get("on", True)))
    elif act == "clip":
        refused, clip_override = _take_keep_check(d, p, shots, name, body)   # Dec 9: same review check as the Beats tab
        if refused:
            return refused
        _review_write(d, v, sid, {"keeper_clip": name, "status": "keeper",
                                  "keeper_clip_by": approvals.stamp(approvals.of(body)), "keeper_clip_override": clip_override})
        _takes_mark(d, name, keeper="yes", version=v)
        _measure_soon(pid, name)
    elif act == "unset":
        field = body["field"]
        if s.get(field):
            _takes_mark(d, os.path.basename(str(s[field])), keeper="candidate", version=v)
        _review_write(d, v, sid, {field: None, "status": _status_after(d, p, media, s, cleared=field)})
    elif act == "reject":
        _takes_mark(d, name, keeper="no", reason=body.get("reason") or "rejected", version=v)
        for field in ("keeper_clip", "keeper_still", "end_frame_file"):    # rejecting something that was approved also un-approves it
            if s.get(field) and os.path.basename(str(s[field])) == name:
                _review_write(d, v, sid, {field: None, "status": _status_after(d, p, media, s, cleared=field)})
    elif act == "unreject":
        _takes_mark(d, name, keeper="candidate", reason="", version=v)
    elif act == "status":
        _review_write(d, v, sid, {"status": body["value"]})
    elif act == "note":
        _review_write(d, v, sid, {"review_note": body.get("value") or None})
    else:
        return {"ok": False, "msg": f"unknown action {act}"}
    return {"ok": True, **({"moved": moved} if moved else {})}


START_ONLY_TEXT = "none: start only (set in Studio {day})"


def _shot_raw(d, sid):
    """The shot's own entry in shots.yaml (no review.yaml merged), for the plan's text fields."""
    y = lgc.yload(os.path.join(d, "shots.yaml")) or {}
    return next((x for x in (y.get("shots") or []) if isinstance(x, dict) and x.get("id") == sid), {})


def _end_frame_back(pid, d, s, name=None):
    """The plan wants an end again: end_frame back from end_frame_was, or, with none kept, the still's name."""
    raw = _shot_raw(d, s["id"])
    was = raw.get("end_frame_was")
    if was:
        set_shot_field(pid, s["id"], "end_frame", str(was), after="start_frame")
        set_shot_field(pid, s["id"], "end_frame_was", None)
    elif name:
        set_shot_field(pid, s["id"], "end_frame", f"{os.path.basename(name)}: set as the end in Studio {datetime.date.today().isoformat()}", after="start_frame")


def start_only(pid, s, on=True):
    """B4 (Grace, 02:07): "No end frame (start only)". On: the end still goes back to the candidates and the plan's
    end_frame says "none: start only (...)"; the old text is kept in end_frame_was. Off: the old text comes back."""
    d = os.path.join(lgc.PROJ, pid)
    p = lgc.load(pid)[1]
    v = p.get("_version")
    sid = s["id"]
    if on:
        if s.get("end_frame_file"):
            _takes_mark(d, os.path.basename(str(s["end_frame_file"])), keeper="candidate", version=v)
            _review_write(d, v, sid, {"end_frame_file": None})
        raw = _shot_raw(d, sid)
        cur = str(raw.get("end_frame") or "").strip()
        if not re.match(r"none\b", cur, re.I):
            if cur:
                set_shot_field(pid, sid, "end_frame_was", cur, after="end_frame")
            set_shot_field(pid, sid, "end_frame", START_ONLY_TEXT.format(day=datetime.date.today().isoformat()), after="start_frame")
        msg = f"{sid} is start only: the next clip starts on the start still and runs free."
    else:
        _end_frame_back(pid, d, s)
        msg = "End frame text back; pick an end still."
    try:
        s2 = next((x for x in lgc.load(pid)[2] if x.get("id") == sid), {})
    except Exception as e:
        return {"ok": False, "msg": f"saved, but the shot list no longer reads cleanly: {e}"}
    return {"ok": True, "msg": msg, "end_needed": lgc.end_needed(s2), "frames": lgc.clip_frames(s2)}


def bridge_prompt(pid, key):
    d, p, shots, edit, takes, media = lgc.load(pid)
    ok, out, r = _run(lgc._imgs().build_prompt, d, p, lgc._prompts_yaml(d), shots, media, key)
    if not ok:
        return {"ok": False, "msg": out.strip()}
    text, attach, inbox = r
    return {"ok": True, "text": text, "attach": attach, "inbox": inbox}


def ingest(pid, key, by_name=True, ready_files=None, requests=None):
    """File the inbox: each image by its own name (S03_start.png -> S03_start); images whose name says nothing go under `key`.
    Planned shots become stills_ready (frames to review)."""
    d, p, shots, edit, takes, media = lgc.load(pid)
    keys = list((lgc._prompts_yaml(d).get("prompts") or {}).keys()) + [str(m.get("id")) for m in p.get("masters") or [] if isinstance(m, dict)]
    with LOCK:
        ok, out, _ = _run(lgc._imgs().cmd_ingest, d, p, media, key or None, os.path.join(d, "takes.csv"), shot_ids=[x["id"] for x in shots],
                          shots=shots, keys=keys, by_name=by_name, ready_files=ready_files, requests=requests)
    return {"ok": ok, "msg": out.strip()}


# Project add-ons ("modules"). Each one switches on the rules (rules/lessons.yaml triggers), story-check questions and
# knowledge that belong to it. music_video follows the video type and is not toggled by hand. (AGE-393, Dec 7)
MODULES = {
    "dialogue": ("Dialogue", "people speak on screen: lip-sync, who faces camera, voice-over rules"),
    "fight": ("Fight", "a staged fight: fight planning, beat map, fight review and prompts"),
    "historical": ("Historical", "a real period: period-correct dress, objects and wording"),
    "character_continuity": ("Character continuity", "the same faces and costumes across shots"),
    "high_risk_motion": ("Fast motion", "big moves the model often breaks: extra checks before spending"),
    "etsy_listing": ("Etsy listing", "a loop for the shop: listing copy and loop checks"),
}
SPEAKER_LINE = re.compile(r"^\s*[\u4e00-\u9fffA-Za-z·][\u4e00-\u9fffA-Za-z·\s]{0,11}(?:（[^）]{0,12}）|\([^)]{0,12}\))?\s*[：:]\s*\S", re.M)


NOT_SPEAKERS = {"字幕", "场景", "时间", "地点", "人物", "镜头", "注", "备注", "背景", "风格", "标题", "画面", "音乐", "音效", "道具", "服装",
                "scene", "time", "place", "location", "note", "notes", "title", "music", "sfx", "camera", "shot"}


def has_speaker_lines(text):
    """A script or idea with at least two speaker lines (杨也：…, 罗真（低声）：…, LUO ZHEN: …) has dialogue (AGE-392).
    Labels such as 字幕：, 场景：, 时间： are not speakers."""
    n = 0
    for m in SPEAKER_LINE.finditer(str(text or "")):
        name = re.split(r"[（(：:]", m.group(0).strip(), 1)[0].strip()
        if name.lower() not in NOT_SPEAKERS:
            n += 1
    return n >= 2


def _modules_line(t):
    m = re.search(r"(\bmodules:\s*)\[([^\]]*)\]", t)
    return m, ([x.strip() for x in m.group(2).split(",") if x.strip()] if m else [])


def project_modules(pid):
    d = os.path.join(lgc.PROJ, pid)
    return _modules_line(open(os.path.join(d, "project.yaml"), encoding="utf-8").read())[1]


def set_modules(pid, mods, auto=False):
    """Sets project.modules in place (comments survive). Unknown names are refused. A module Grace switches off is
    remembered in modules_off, so automatic detection never adds it back (AGE-392, AGE-393)."""
    bad = [x for x in mods if x not in MODULES]
    if bad:
        return {"ok": False, "msg": f"Unknown add-on: {', '.join(bad)}"}
    f = os.path.join(lgc.PROJ, pid, "project.yaml")
    with LOCK:
        t = open(f, encoding="utf-8").read()
        m, old = _modules_line(t)
        new = (["music_video"] if "music_video" in old else []) + [x for x in MODULES if x in mods]
        if m:
            t = t[:m.start()] + m.group(1) + "[" + ", ".join(new) + "]" + t[m.end():]
        else:
            t = re.sub(r"(?m)^(  format:.*\n)", lambda x: x.group(1) + "  modules: [" + ", ".join(new) + "]\n", t, count=1)
        if not auto:
            off = sorted({x for x in old if x not in new and x != "music_video"})
            mo = re.search(r"(?m)^  modules_off:.*\n", t)
            line = f"  modules_off: [{', '.join(off)}]          # add-ons Grace switched off; never added back automatically\n" if off else ""
            t = t[:mo.start()] + line + t[mo.end():] if mo else (re.sub(r"(?m)^(  modules:.*\n)", lambda x: x.group(1) + line, t, count=1) if line else t)
        atomic_write(f, t, recover=True)
    added = [MODULES[x][0] for x in new if x not in old]
    removed = [MODULES[x][0] for x in old if x not in new and x in MODULES]
    msg = "; ".join(([f"Added {', '.join(added)}: its rules now apply"] if added else []) + ([f"Removed {', '.join(removed)}"] if removed else [])) or "No change."
    return {"ok": True, "modules": new, "msg": msg}


def ensure_dialogue(pid, text):
    """Adds the dialogue add-on when the text has speaker lines, unless Grace switched it off. -> True when added."""
    if not has_speaker_lines(text):
        return False
    f = os.path.join(lgc.PROJ, pid, "project.yaml")
    t = open(f, encoding="utf-8").read()
    mods = _modules_line(t)[1]
    off = re.search(r"(?m)^  modules_off:\s*\[([^\]]*)\]", t)
    if "dialogue" in mods or (off and "dialogue" in off.group(1)):
        return False
    set_modules(pid, [x for x in mods if x != "music_video"] + ["dialogue"], auto=True)
    return True


def set_format(pid, fmt):
    """Sets project.format (and keeps the music_video module in step), editing project.yaml in place so comments survive."""
    if fmt not in lgc.FORMATS:
        return {"ok": False, "msg": f"unknown type {fmt}"}
    d = os.path.join(lgc.PROJ, pid)
    f = os.path.join(d, "project.yaml")
    with LOCK:
        t = open(f, encoding="utf-8").read()
        t = re.sub(r"(\bformat:\s*)[A-Za-z_]+", lambda m: m.group(1) + fmt, t, count=1)
        m = re.search(r"(\bmodules:\s*)\[([^\]]*)\]", t)
        if m:
            mods = [x.strip() for x in m.group(2).split(",") if x.strip()]
            mods = [x for x in mods if x != "music_video"]
            if fmt == "music_video":
                mods.insert(0, "music_video")
            t = t[:m.start()] + m.group(1) + "[" + ", ".join(mods) + "]" + t[m.end():]
        atomic_write(f, t, recover=True)
    return {"ok": True}


# ---------------------------------------------------------------- development: brief -> options -> locked story -> check
DEV_STEPS = [
    ("brief", "Brief", "Source, song, audience, format", ["source/brief.md", "source/song-brief.md"],
     ["The source: the myth, history or script, and what earlier videos in this world already showed",
      "The song (music videos): trending sounds to pick from, or the chosen one with its section and line timings",
      "Who it's for, and what makes them stop scrolling",
      "Format and limits: shape, length, budget"]),
    ("options", "Options", "Two or three story directions", ["structure/treatments.md"],
     ["Two or three directions, each with a logline and a beat outline against the song or the length",
      "Cast and sets each one needs, and its cost risk",
      "A recommendation"]),
    ("story", "Locked story", "The one you pick, with a beat map", ["structure/story.md"],
     ["Title card, logline and caption", "A beat map with times", "Characters and world written into the bibles",
      "Rules for this story"]),
    ("check", "Check", "Checklist for this video type", ["structure/story-check.md"],
     ["The checklist for this video type, run against the story and the shot list", "A verdict and what to fix while it is still free"]),
]


SCRIPT_EXT = (".pdf", ".docx", ".txt", ".md", ".fountain")


def script_file(d):
    """The script the user brought in (source/script.<ext>), or None."""
    item = _doc_info(d, "script")
    return item["path"] if item else None


def _script_text(f):
    ext = os.path.splitext(f)[1].lower()
    if ext in (".txt", ".md", ".fountain"):
        return open(f, encoding="utf-8", errors="replace").read()
    if ext == ".docx":
        import zipfile
        x = zipfile.ZipFile(f).read("word/document.xml").decode("utf-8", "replace")
        x = re.sub(r"</w:p>", "\n", x)
        x = re.sub(r"<w:tab/>", "\t", x)
        x = re.sub(r"<[^>]+>", "", x)
        return x.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"').replace("&#39;", "'")
    if ext == ".pdf":
        exe = shutil.which("pdftotext") or next((p for p in ("/opt/homebrew/bin/pdftotext", "/usr/local/bin/pdftotext") if os.path.exists(p)), None)
        if exe:
            r = subprocess.run([exe, "-layout", f, "-"], capture_output=True, text=True)
            if r.returncode == 0 and r.stdout.strip():
                return r.stdout
        try:
            import pypdf
            return "\n".join(pg.extract_text() or "" for pg in pypdf.PdfReader(f).pages)
        except Exception:
            return None
    return None


def _save_source_document(pid, stem, name, raw):
    """Validate and extract a replacement before publishing its canonical files."""
    ext = os.path.splitext(name or "")[1].lower()
    if ext not in SCRIPT_EXT:
        return {"ok": False, "msg": "Use a PDF, Word (.docx) or text file."}
    if not raw:
        return {"ok": False, "msg": "The file was empty."}
    if ext == ".pdf" and b"%PDF-" not in raw[:1024]:
        return {"ok": False, "msg": "This file is not a readable PDF."}
    directory = Path(lgc.PROJ) / pid / "source"
    destination = stem + ext
    sidecar = stem + "-text.txt"
    metadata = stem + ".yaml"
    label = "Shot list" if stem == "shotlist" else "Script"
    backup = None
    original = []
    changed = []
    try:
        directory.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".document-", dir=directory) as work:
            work = Path(work)
            atomic_write(work / destination, raw)
            try:
                extracted = _script_text(str(work / destination))
            except (zipfile.BadZipFile, KeyError, ValueError, OSError):
                return {"ok": False, "msg": f"{label} could not be read. Your current file is still available."}
            installed = [destination]
            if extracted and ext != ".txt":
                atomic_write(work / sidecar, extracted)
                installed.append(sidecar)
            atomic_write(work / metadata, yaml.safe_dump({"name": name, "file": destination,
                         "added": datetime.date.today().isoformat()}, allow_unicode=True))
            names = [stem + suffix for suffix in SCRIPT_EXT] + [sidecar, metadata]
            if stem == "script":
                names.append("script.orig.txt")
            with LOCK:
                original = [entry for entry in names if (directory / entry).is_file()]
                if original:
                    history = directory / ".document-backups"
                    history.mkdir(exist_ok=True)
                    backup = Path(tempfile.mkdtemp(prefix=stem + "-", dir=history))
                    for entry in original:
                        shutil.copy2(directory / entry, backup / entry)
                try:
                    for entry in installed:
                        os.replace(work / entry, directory / entry)
                        changed.append(entry)
                    for entry in original:
                        if entry not in installed and entry != metadata:
                            os.replace(directory / entry, work / ("retired-" + entry))
                            changed.append(entry)
                    os.replace(work / metadata, directory / metadata)
                except OSError:
                    for entry in reversed(changed):
                        if entry in original:
                            restored = work / ("restore-" + entry)
                            shutil.copy2(backup / entry, restored)
                            os.replace(restored, directory / entry)
                        elif (directory / entry).exists():
                            os.replace(directory / entry, work / ("failed-" + entry))
                    raise
    except OSError:
        detail = f" A copy of the previous files is in {backup.relative_to(directory)}." if backup else ""
        return {"ok": False, "msg": f"{label} could not be replaced.{detail}"}
    note = "" if extracted or ext not in (".pdf", ".docx") else " (no text copy was extracted)"
    return {"ok": True, "msg": f"{label} saved{note}"}


def save_script(pid, name, raw):
    r = _save_source_document(pid, "script", name, raw)
    if r.get("ok"):
        src = os.path.join(lgc.PROJ, pid, "source")
        text = next((open(os.path.join(src, f), encoding="utf-8", errors="replace").read() for f in ("script-text.txt", "script.txt", "script.md")
                     if os.path.isfile(os.path.join(src, f))), "")
        if ensure_dialogue(pid, text):
            r["msg"] = (r.get("msg") or "Script added.") + " It has speaker lines, so Dialogue is on."
    return r


def story_idea(d):
    f = os.path.join(d, "source", "idea.md")
    return open(f, encoding="utf-8").read().strip() if os.path.exists(f) else ""


def save_story_idea(pid, b):
    d = os.path.join(lgc.PROJ, pid)
    os.makedirs(os.path.join(d, "source"), exist_ok=True)
    txt = (b.get("text") or "").strip()
    f = os.path.join(d, "source", "idea.md")
    if txt:
        open(f, "w", encoding="utf-8").write(txt + "\n")
    elif os.path.exists(f):
        os.remove(f)
    if ensure_dialogue(pid, txt):
        return {"ok": True, "msg": "The idea has speaker lines, so Dialogue is on."}
    return {"ok": True}


def _doc_info(d, stem):
    src = os.path.join(d, "source")
    with LOCK:
        mf = os.path.join(src, stem + ".yaml")
        meta = (lgc.yload(mf) or {}) if os.path.exists(mf) else {}
        names = [stem + extension for extension in SCRIPT_EXT]
        active = meta.get("file")
        if active in names:
            names.remove(active)
            names.insert(0, active)
        for name in names:
            path = os.path.join(src, name)
            if os.path.isfile(path):
                return {"path": path, "name": meta.get("name") or name,
                        "added": str(meta.get("added") or datetime.date.fromtimestamp(os.path.getmtime(path)).isoformat())}
    return None


def save_shotlist(pid, name, raw):
    return _save_source_document(pid, "shotlist", name, raw)


def shots_request(pid, b):
    d, p, shots, *_ = lgc.load(pid)
    pr = p.get("project", {})
    mode = b.get("mode")
    sl, sc = _doc_info(d, "shotlist"), script_info(d)
    ms = [m for m in (p.get("masters") or []) if isinstance(m, dict) and m.get("approved")]
    L = [f"Project {pr.get('title')} ({pid}) in Grace's lolitagc pipeline: pipeline/projects/{pid}/.",
         f"Video type {pr.get('format')}, {pr.get('aspect_ratio')}, about {pr.get('target_seconds')} s, budget ${pr.get('budget_cap_usd')}.",
         "Write the shots to shots.yaml, following the field reference in that file's comments (one entry per shot). Read source/, structure/ and bibles/ first."]
    L += decision_lines(p)
    if ms:
        L += ["Approved references (use their ids in each shot's blocking and set lines):"] + [f"  - {m.get('id')} ({m.get('kind')})" for m in ms]
    if mode == "import":
        if not sl:
            return {"ok": False, "text": "Drop the shot list in first."}
        L += ["", f"The director's shot list is {os.path.relpath(sl['path'], d)} (text copy in source/shotlist-text.txt if it exists). It is the plan: bring it in faithfully, don't rewrite it.",
              "- One shot per numbered shot, in her order. Keep her numbering in the id where it fits (S01, S02, S02b for 02-2).",
              "- Copy her words: framing, camera, action (subject_action), lines, sound (sfx) and her direction notes (notes). Don't paraphrase or improve them.",
              "- intent: her directorial intent for the shot, in her words, where she states one (e.g. 'Directorial intent:' or the clearest line of direction). Add `intent_by: director` on those shots. Leave intent empty where she gives none; never write one yourself.",
              "- Add only the technical fields she wouldn't write: time (in/out from the middle of her estimated duration, running), tier C, risk_tags, status planned. Leave model out: the project's video_model is used; write model (with model_by) only on a shot that must use a different one.",
              "- Where she offers two options ('static or subtle push-in'), keep both words in camera and add an open question only if it matters.",
              "- Gaps and conflicts (a missing set, a detail that disagrees with the script or the references) go to open_questions in project.yaml. Don't fill them in."]
    else:
        story_done = next((x["done"] for x in dev_state(d, p) if x["id"] == "story"), False)
        if os.path.exists(os.path.join(d, "structure", "story.md")):
            src = "structure/story.md"
        elif sc:
            src = os.path.relpath(sc["path"], d)
        elif story_done:
            bib = pr.get("bible")
            src = "the locked story" + (f" in the project bible ({bib})" if bib else "") + " and the files in source/"
        else:
            return {"ok": False, "text": "Lock the story first on the Story tab (or bring in a script)."}
        L += ["", f"Draft a shot list from {src}. Grace edits it afterwards.",
              "- Every shot: time, beat, framing, composition, camera (one move), subject_action (one action), set, sfx, transition_out, tier C, model, risk_tags, status planned.",
              "- Leave intent empty on every shot: the feeling line is Grace's to write.",
              "- Put anything she must decide in open_questions in project.yaml."]
    L += ["", "Don't generate any images or video in this step."]
    return {"ok": True, "text": "\n".join(L)}


def beats_request(pid):
    d, p, shots, *_ = lgc.load(pid)
    pr = p.get("project", {})
    if not shots:
        return {"ok": False, "text": "Beats are made from shots. Add shots first."}
    L = [f"Project {pr.get('title')} ({pid}) in Grace's lolitagc pipeline: pipeline/projects/{pid}/.",
         f"Group the {len(shots)} shots in shots.yaml into beats and write them to groups.yaml, following the comments at the top of projects/jiuwanzi/groups.yaml (id, title, shots, anchor; start: chain and end_frame where they help).",
         "A beat is shots made as ONE take: consecutive shots in the same place, with action that runs on from shot to shot, about 15 s or less in total.",
         "- Keep a shot on its own when it needs a different model than the project's video_model, a big camera move, or a precise insert.",
         "- anchor: the shot whose start frame begins the take; everyone who appears anywhere in the beat must be in it.",
         "- Don't change shots.yaml. Put anything Grace must decide in open_questions in project.yaml.",
         ] + decision_lines(p) + [
         "", "Don't generate any images or video in this step."]
    return {"ok": True, "text": "\n".join(L)}


# ---------- scene sheets: a per-scene plan (sketch, shot table, master frame prompt) shown as written ----------

def _scene_dir(d, sid=None):
    sd = os.path.join(d, "scenes")
    return os.path.join(sd, sid) if sid else sd


def _shot_id_from_sheet(x, ids):
    x = x.strip().strip("*")
    m = re.match(r"^S?(\d+)(?:-(\d+))?$", x)
    if not m:
        return None
    base = f"S{int(m.group(1)):02d}"
    sid = base + ("b" if m.group(2) else "")
    return sid if sid in ids else None


def parse_scene_md(txt, master_files, shot_ids):
    """Pull what Studio needs out of a scene sheet written as markdown."""
    title = (re.search(r"^#\s+(.+)$", txt, re.M) or [None, "Scene"])[1].strip()
    sec = lambda name: (re.search(r"(?ms)^##\s+" + name + r"[^\n]*\n(.*?)(?=^##\s|\Z)", txt) or [None, ""])[1].strip()
    head = (re.search(r"(?m)^##\s+Master frame prompt([^\n]*)$", txt) or [None, ""])[1]
    prompt = sec("Master frame prompt")
    approve = sec("Approve the frame when")
    head = re.sub(r"([A-Za-z_]+)(\d+) to [A-Za-z_]+(\d+)(\.(?:png|jpe?g|webp))",
                  lambda m: ", ".join(f"{m.group(1)}{i}{m.group(4)}" for i in range(int(m.group(2)), int(m.group(3)) + 1)), head)
    names = re.findall(r"[\w.-]+\.(?:png|jpe?g|webp)", head, re.I)
    lookup = {os.path.splitext(os.path.basename(f))[0].lower(): f for f in master_files}
    refs = []
    for n in names:
        f = lookup.get(os.path.splitext(n)[0].lower())
        if f and f not in refs:
            refs.append(f)
    rows = []
    for line in txt.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")] if line.strip().startswith("|") else []
        if len(cells) >= 6:
            sid = _shot_id_from_sheet(cells[0], shot_ids)
            if sid:
                rows.append({"shot": sid, "spot": cells[1], "in_frame": cells[2], "looking": cells[3], "starts": cells[4], "ends": cells[5]})
    return {"title": title, "prompt": prompt, "approve": approve, "refs": refs, "rows": rows}


# ---------- generated scene sheets (structure/scene-sheet-<scene>.html, bin/scenesheet.py), Nov 26 21:50 ----------
_SHEET_SEEN = {}
_SHEET_LOCK = threading.Lock()


def _sheet_sources(d):
    """Files a generated sheet is made from: the project's scenes.yaml, shots.yaml and review.yaml (keepers, feelings),
    and the code that draws it."""
    return [os.path.join(d, f) for f in ("scenes.yaml", "shots.yaml", "review.yaml")] + [os.path.join(HERE, f) for f in ("scenesheet.py", "blocking.py")]


def ensure_scene_sheets(pid, force=False):
    """Regenerates structure/scene-sheet-*.html when scenes.yaml, shots.yaml (or the drawing code) is newer than the
    sheets, so a sheet never goes stale. Cheap: five stat calls, and nothing at all when they have not moved since the
    last look. Called when a project's state loads and after blocking runs. Returns the scenes written."""
    d = os.path.join(lgc.PROJ, pid)
    if not os.path.exists(os.path.join(d, "scenes.yaml")):
        return []
    src = _sheet_sources(d)
    sig = tuple(os.path.getmtime(f) if os.path.exists(f) else 0 for f in src)
    if not force and _SHEET_SEEN.get(pid) == sig:
        return []
    with _SHEET_LOCK:
        try:
            import scenesheet as SS
            import blocking as BL
            dd, p, shots, *_ = lgc.load(pid)
            ids = list(BL.load_scenes(dd, aspect=p["_aspect"] if p.get("_version") else None).keys())
            newest = max(sig)
            stale = [x for x in ids if force or not os.path.exists(SS.out_path(dd, x)) or os.path.getmtime(SS.out_path(dd, x)) < newest]
            written = []
            if stale:
                pages = SS.sheets_for(dd, p, shots)
                os.makedirs(os.path.join(dd, "structure"), exist_ok=True)
                for x in stale:
                    if x in pages:
                        tmp = SS.out_path(dd, x) + ".tmp"
                        with open(tmp, "w", encoding="utf-8") as fh:
                            fh.write(pages[x])
                        os.replace(tmp, SS.out_path(dd, x))
                        written.append(x)
            _SHEET_SEEN[pid] = sig
            return written
        except Exception as e:               # a blocking error must never break Studio; the old sheet stays
            sys.stderr.write(f"scene sheet for {pid} not regenerated: {type(e).__name__}: {e}\n")
            _SHEET_SEEN[pid] = sig
            return []


def _scene_runs_path(d):
    return os.path.join(d, "structure", "scene-runs.json")


def note_scene_run(pid, kind, ok=True):
    """AGE-428: when blocking last ran and when the sheets were last rebuilt by hand, for the Scenes tab. Best effort: a
    note that cannot be written never fails the run it describes."""
    d = os.path.join(lgc.PROJ, pid)
    path = _scene_runs_path(d)
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    data[kind] = {"at": datetime.datetime.now().strftime("%b %d, %H:%M"), "ok": bool(ok)}
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        atomic_write(path, json.dumps(data), recover=True)
    except OSError:
        pass


def scene_tools(pid):
    """What the Scenes tab's Run blocking and Rebuild sheets buttons show (AGE-428)."""
    d = os.path.join(lgc.PROJ, pid)
    try:
        with open(_scene_runs_path(d), encoding="utf-8") as fh:
            runs = json.load(fh)
    except (OSError, ValueError):
        runs = {}
    runs = runs if isinstance(runs, dict) else {}
    return {"has_scenes": os.path.exists(os.path.join(d, "scenes.yaml")),
            "blocking_at": (runs.get("blocking") or {}).get("at"), "blocking_ok": (runs.get("blocking") or {}).get("ok"),
            "sheets_at": (runs.get("sheets") or {}).get("at")}


def rebuild_scene_sheets(pid):
    """Redraws every scene sheet from scenes.yaml and shots.yaml now, whether or not Studio thinks they are stale (AGE-428)."""
    d = os.path.join(lgc.PROJ, pid)
    if not os.path.exists(os.path.join(d, "scenes.yaml")):
        return {"ok": False, "msg": "This project has no scenes.yaml yet, so there is nothing to draw."}
    written = ensure_scene_sheets(pid, force=True)
    if written:
        note_scene_run(pid, "sheets", ok=True)
    if not written:
        return {"ok": False, "msg": "No sheet was drawn. Run blocking to see what is wrong with the scenes."}
    return {"ok": True, "msg": f"Rebuilt {len(written)} scene sheet{'s' if len(written) != 1 else ''}."}


def generated_sheets(pid, shots=None):
    """[{id, scene, title, html, updated, shots}] for every structure/scene-sheet-*.html of a project."""
    d = os.path.join(lgc.PROJ, pid)
    sd = os.path.join(d, "structure")
    if not os.path.isdir(sd):
        return []
    sc_yaml = {}
    f = os.path.join(d, "scenes.yaml")
    if os.path.exists(f):
        try:
            sc_yaml = ((lgc.yload(f) or {}).get("scenes") or {})
        except Exception:
            sc_yaml = {}
    if shots is None:
        shots = lgc.load(pid)[2]
    out = []
    for fn in sorted(os.listdir(sd)):
        m = re.match(r"^scene-sheet-(.+)\.html$", fn)
        if not m:
            continue
        scene = m.group(1)
        meta = sc_yaml.get(scene) if isinstance(sc_yaml, dict) else None
        title = (meta or {}).get("title") if isinstance(meta, dict) else None
        path = os.path.join(sd, fn)
        out.append({"id": "sheet:" + scene, "kind": "generated", "scene": scene, "title": f"{title or scene.replace('_', ' ')} · scene sheet",
                    "html": path, "updated": datetime.datetime.fromtimestamp(os.path.getmtime(path)).strftime("%b %d, %H:%M"),
                    "shots": [s["id"] for s in shots if s.get("scene") == scene], "rows": [], "refs": [], "cands": [], "md": "", "master": None})
    return out


def scene_rooms(d, p, shots, media, pid=None):
    """Room views exist even before a scene sheet has been drawn."""
    import geography
    import prop_refs

    path = os.path.join(d, "scenes.yaml")
    if not os.path.isfile(path):
        return []
    out = []
    prop_jobs = {tuple(t["prop_reference"]): t for t in TASKS
                 if t["pid"] == pid and t.get("prop_reference")}
    for scene in (lgc.yload(path) or {}).get("scenes") or []:
        if "id" not in scene:
            continue
        rooms, _ = geography.plan(scene)
        views = []
        for key, row in rooms.items():
            master = row.get("master")
            plate = master if isinstance(master, dict) else {}
            shot = next((s for s in shots if str(s["id"]) == str(master)
                         and str(s.get("scene")) == str(scene["id"]) and str(s.get("room")) == key), {})
            image = _abs(d, p, media, plate.get("file") or shot.get("keeper_still"))
            views.append({"id": key, "name": row.get("name") or key, "look": row.get("look") or "",
                          "master_shot": master if isinstance(master, str) else "", "image": image,
                          "plate": bool(plate), "approved": bool(image and (plate.get("approved") is True or shot.get("keeper_still")))})
        props = []
        for prop in prop_refs.registered(scene):
            master = prop.get("master") or {}
            job = prop_jobs.get((str(scene["id"]), str(prop["id"])), {})
            props.append({"id": prop["id"], "description": prop.get("description"), "master": master,
                          "size": prop.get("size"), "fixed": prop.get("fixed"),
                          "reference_approved": prop_refs.verified_master(prop),
                          "image": _abs(d, p, media, master.get("file")), "job_state": job.get("state"),
                          "job_error": job.get("msg") if job.get("state") == "failed" else None})
        approved_stills = [{"shot": sid, "frame": frame, "image": image}
                           for sid, frame, image in prop_refs.approved_stills(d, p, shots, scene["id"])] if any(prop["fixed"] is False for prop in props) else []
        out.append({"id": scene["id"], "title": scene.get("title") or scene.get("location") or str(scene["id"]),
                    "props": props, "approved_stills": approved_stills,
                    "rooms": views, "doors": (scene.get("floor_plan") or {}).get("doors") or [],
                    "shots": [{"id": s["id"], "room": s.get("room")} for s in shots
                              if str(s.get("scene")) == str(scene["id"]) and s.get("status") != "cut" and not s.get("make")]})
    return out


def edit_prop_reference(pid, body):
    import blocking
    import images
    import prop_refs

    def response(msg, ok=False, **extra):
        return dict(ok=ok, msg=msg, **extra)

    with LOCK:
        d, p, shots, _, takes, _ = lgc.load(pid)
        scene_id, prop_id = str(body.get("scene")), str(body.get("prop"))
        scene = next((row for key, row in blocking.load_scenes(d).items() if str(key) == scene_id), None)
        prop = next((row for row in prop_refs.registered(scene) if str(row["id"]) == prop_id), None)
        if not prop:
            return response("This scene has no recurring prop with that name.")
        master = prop.get("master") or {}
        action = body.get("action")
        task_key = (scene_id, prop_id)
        if any(t["pid"] == pid and t.get("prop_reference") == task_key and t["state"] == "running" for t in TASKS):
            return response("This prop already has a reference image on the way.")
        try:
            if action == "details":
                prop_refs.set_details(d, scene_id, prop_id, body.get("size"), body.get("fixed"))
                return response("Prop details saved.", True)
            if prop_refs.verified_master(prop):
                return response("The approved reference is locked.")
            if action == "pick":
                if prop.get("fixed") is not False:
                    return response("Generate an isolated reference for this fixed prop.")

                source = next((path for sid, frame, path in prop_refs.approved_stills(d, p, shots, scene_id)
                               if str(sid) == str(body.get("shot")) and frame == body.get("frame")
                               and path == body.get("image")), None)
                if not source:
                    return response("That still is no longer an approved image from this scene.")
                prop_refs.set_reference(d, scene_id, prop_id, source, approved=False)
                return response("Still selected. Review it and approve the reference.", True)
            if action == "approve":
                if master.get("approved") or not master.get("file") or not master.get("sha256") or body.get("sha256") != master["sha256"]:
                    return response("The candidate changed. Reopen it before approving.")
                prop_refs.set_reference(d, scene_id, prop_id, os.path.join(d, master["file"]),
                                        approved=True, isolated=body.get("isolated") is True, expected=master)
                return response(f"{prop_id} reference approved.", True)
            if action not in ("quote", "generate"):
                return response("Choose an approved still or generate a candidate.")
            refs = prop_refs.isolation_sources(d, prop)
            quote = prop_refs.candidate_quote(prop, refs)
            cost = quote[-1]
            if action == "quote":
                return response("", True, estimate=cost, model=quote[1].get("label") or quote[0])
            env = lgc.env()
            if not images.openai_key(env):
                return response(images.OPENAI_KEY_MSG)
            left = _left(d, p, takes)
            if left is not None and cost > left:
                return response(f"Reference estimate ${cost:.3f} exceeds the remaining project budget.")
            def generate():
                prop_refs.generate_candidate(d, p, scene_id, prop, env, quote, refs)
                return True, f"{prop_id} candidate ready to approve in Scenes."
            _task(pid, "", "frames", f"Reference for {prop_id}", cost, generate)["prop_reference"] = task_key
            return response("Making one candidate. Review it in Scenes when it arrives.", True)
        except (prop_refs.PropReferenceError, OSError) as exc:
            return response(str(exc))


def edit_room_plan(pid, body, raw=None):
    """Edit the room data used by both stills paths."""
    if raw is not None:
        import io
        from PIL import Image

        if not raw or len(raw) > 24 * 1024 * 1024:
            return {"ok": False, "msg": "Choose an image under 24 MB."}
        try:
            with Image.open(io.BytesIO(raw)) as image:
                ext = {"PNG": ".png", "JPEG": ".jpg", "WEBP": ".webp"}.get(image.format)
                image.verify()
        except (OSError, ValueError, Image.DecompressionBombError):
            ext = None
        if not ext:
            return {"ok": False, "msg": "Choose a readable PNG, JPEG or WebP."}

    with LOCK:
        d, p, shots, _, _, media = lgc.load(pid)
        path = os.path.join(d, "scenes.yaml")
        doc = lgc.yload(path) or {} if os.path.isfile(path) else {}
        scene = next((s for s in doc.get("scenes") or [] if str(s.get("id")) == str(body.get("scene"))), None)
        if scene is None:
            return {"ok": False, "msg": "Choose a scene first."}
        plan = scene.setdefault("floor_plan", {})
        rooms = plan.setdefault("rooms", [])
        doors = plan.setdefault("doors", [])
        key = str(body.get("room") or "")
        room = next((r for r in rooms if str(r.get("id")) == key), None)
        action = body.get("action")
        if action == "save_room":
            name = str(body.get("name") or "").strip()
            look = str(body.get("look") or "").strip()
            if not name or not look:
                return {"ok": False, "msg": "Give the room a name and describe its look."}
            if room is None:
                if key:
                    return {"ok": False, "msg": "This room no longer exists."}
                room = {"id": f"room-{os.urandom(5).hex()}"}
                rooms.append(room)
            room.update(name=name[:160], look=look[:4000])
        elif action in ("save_door", "remove_door"):
            a, b = str(body.get("a") or ""), str(body.get("b") or "")
            ids = {str(r["id"]) for r in rooms}
            if a == b or not {a, b} <= ids:
                return {"ok": False, "msg": "Choose two different rooms in this scene."}
            doors[:] = [door for door in doors if {str(door["a"]), str(door["b"])} != {a, b}]
            if action == "save_door":
                doors.append({"a": a, "b": b, "via": str(body.get("via") or "").strip()[:500]})
        elif room is None:
            return {"ok": False, "msg": "Choose a room first."}
        elif action == "master_shot":
            selected = str(body.get("shot") or "")
            if not any(str(s["id"]) == selected and s.get("status") != "cut" and not s.get("make")
                       and str(s.get("scene")) == str(scene["id"]) and str(s.get("room")) == key for s in shots):
                return {"ok": False, "msg": "Choose a camera shot from this room."}
            room["master"] = selected
        elif action == "upload_plate" and raw is not None:
            rel = "masters/room-" + hashlib.sha256(raw).hexdigest() + ext
            dest = os.path.join(d, rel)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            atomic_write(dest, raw)
            room["master"] = {"file": rel, "approved": False}
        elif action == "approve_plate":
            plate = room.get("master")
            image = _abs(d, p, media, plate.get("file")) if isinstance(plate, dict) else None
            if not image or image != body.get("file"):
                return {"ok": False, "msg": "The room plate changed. Review the current image first."}
            plate["approved"] = True
        else:
            return {"ok": False, "msg": "Choose a room edit."}
        atomic_write(path, yaml.safe_dump(doc, allow_unicode=True, sort_keys=False), recover=True)
    return {"ok": True, "msg": "Room plan saved."}


def scenes_info(pid, loaded=None):
    d, p, shots, edit, takes, media = loaded or lgc.load(pid)
    root = _scene_dir(d)
    gen = generated_sheets(pid, shots)
    if not os.path.isdir(root):
        return gen
    mfiles = [os.path.join(d, "masters", f) for f in sorted(os.listdir(os.path.join(d, "masters")))] if os.path.isdir(os.path.join(d, "masters")) else []
    ids = [s["id"] for s in shots]
    out = []
    for sid in sorted(os.listdir(root)):
        sd = os.path.join(root, sid)
        mdf = os.path.join(sd, "sheet.md")
        if not os.path.isfile(mdf):
            continue
        info = parse_scene_md(open(mdf, encoding="utf-8").read(), mfiles, ids)
        meta_f = os.path.join(sd, "scene.yaml")
        meta = (lgc.yload(meta_f) or {}) if os.path.exists(meta_f) else {}
        htmlf = os.path.join(sd, "sheet.html")
        cands = sorted([os.path.join(sd, f) for f in os.listdir(sd) if re.match(r"master_c\d+\.png$", f)], key=os.path.getmtime)
        out.append({"id": sid, **info, "html": htmlf if os.path.exists(htmlf) else None, "md": open(mdf, encoding="utf-8").read(),
                    "cands": cands, "master": meta.get("master"), "master_id": f"{sid}_master",
                    "running": any(x for x in TASKS if x.get("kind") == "scene" and x.get("shot") == sid and x["state"] == "running")})
    return gen + out


def import_scene(pid, name, raw):
    """Add a scene sheet (.md, or .html with a .md of the same scene) to projects/<pid>/scenes/<id>/."""
    d = os.path.join(lgc.PROJ, pid)
    ext = os.path.splitext(name or "")[1].lower()
    if ext not in (".md", ".html", ".htm"):
        return {"ok": False, "msg": "Use the scene sheet's .md file (and, if you have it, the .html page)."}
    stem = re.sub(r"[^a-z0-9]+", "-", os.path.splitext(os.path.basename(name))[0].lower()).strip("-")
    m = re.search(r"scene-?(\d+)", stem)
    sid = f"scene{int(m.group(1)):02d}" if m else stem[:30] or "scene"
    sd = _scene_dir(d, sid)
    os.makedirs(sd, exist_ok=True)
    open(os.path.join(sd, "sheet.md" if ext == ".md" else "sheet.html"), "wb").write(raw)
    return {"ok": True, "msg": f"{sid}: {'sheet' if ext == '.md' else 'page'} saved", "id": sid}


def scene_master(pid, b):
    """Make master-frame candidates from the sheet's prompt and references, with the project's still model (OpenAI with
    Grace's key when it is set, else GPT Image on Atlas; project.yaml still_model overrides)."""
    sid, n = b.get("scene"), max(1, min(int(b.get("n") or 2), 4))
    sc = next((x for x in scenes_info(pid) if x["id"] == sid), None)
    if not sc:
        return {"ok": False, "msg": "no such scene"}
    if not sc["prompt"]:
        return {"ok": False, "msg": "The sheet has no 'Master frame prompt' section."}
    d, p, shots, edit, takes, media = lgc.load(pid)
    import images as I
    E = lgc.env()
    try:
        sm, _src = I.resolve_still_model(p, E)
    except SystemExit as e:
        return {"ok": False, "msg": str(e)}
    spec = I.still_models()[sm]
    if spec.get("provider") == "openai" and not I.openai_key(E):
        return {"ok": False, "msg": I.OPENAI_KEY_MSG}
    if spec.get("provider") != "openai" and not I.atlas_key(E):
        return {"ok": False, "msg": "no ATLASCLOUD_API_KEY in pipeline/.env"}
    size = I.still_size(spec, I.active_aspect(d, p))
    lab = {f: os.path.splitext(os.path.basename(f))[0] for f in sc["refs"]}
    prompt = sc["prompt"] + I.ref_legend(sc["refs"], {f: f"{lab[f]} reference" for f in sc["refs"]})
    each = I.estimate_still(spec, size, len(sc["refs"][:16]), prompt)[0]
    est = each * n
    left = _left(d, p, takes)
    if left is not None and left < est:
        return {"ok": False, "msg": "Not enough budget left for this."}
    task = {"id": f"scene-{sid}-{int(time.time())}", "pid": pid, "shot": sid, "kind": "scene", "what": f"{sid} master frame x{n}",
            "est": est, "state": "running", "started": datetime.datetime.now().isoformat(timespec="seconds")}
    TASKS.append(task)

    def run():
        sd = _scene_dir(d, sid)
        made = 0
        errs = []
        try:
            items = I.make_stills(sm, spec, E, prompt, sc["refs"][:16], size, n, each, errs)
        except BaseException as e:            # make_stills raises SystemExit for a missing key
            items = []
            errs.append(str(e))
        if errs:
            task["msg"] = errs[-1][:300]
        for item in items:
            k = 1
            while os.path.exists(os.path.join(sd, f"master_c{k}.png")):
                k += 1
            out = os.path.join(sd, f"master_c{k}.png")
            try:
                I.save_still(item, out)
                I.log_still(d, os.path.join(d, "takes.csv"), sid, sm, spec, size, item, out, p.get("_version"), each,
                            {"prompt": prompt, "refs": [os.path.basename(r) for r in sc["refs"]]})
                made += 1
            except Exception as e:
                task["msg"] = str(e)[:300]
        task["state"] = "done" if made else "failed"
        task["finished"] = datetime.datetime.now().isoformat(timespec="seconds")
        task.setdefault("msg", f"{made} made" if made else "nothing made")
    threading.Thread(target=run, daemon=True).start()
    return {"ok": True, "msg": f"Making {n} master frame{'s' if n > 1 else ''} with {spec.get('label') or sm} (about a minute)"}


def scene_approve(pid, b):
    """Approve a master-frame candidate: it becomes the scene's reference and is attached to every shot in the sheet."""
    sid, f = b.get("scene"), b.get("file")
    sc = next((x for x in scenes_info(pid) if x["id"] == sid), None)
    if not sc or f not in sc["cands"]:
        return {"ok": False, "msg": "no such candidate"}
    d = os.path.join(lgc.PROJ, pid)
    rel = f"masters/{sid}_master.png"
    shutil.copy(f, os.path.join(d, rel))
    yaml.safe_dump({"master": os.path.basename(f), "approved": datetime.date.today().isoformat()},
                   open(os.path.join(_scene_dir(d, sid), "scene.yaml"), "w", encoding="utf-8"))
    p = lgc.yload(os.path.join(d, "project.yaml")) or {}
    ms = [m for m in (p.get("masters") or []) if isinstance(m, dict) and m.get("id") != f"{sid}_master"]
    ms.append({"id": f"{sid}_master", "kind": "set", "file": rel, "approved": True})
    _masters_write(d, ms)
    shots = lgc.load(pid)[2]
    for r in sc["rows"]:
        s = next((x for x in shots if x["id"] == r["shot"]), None)
        if s is None:
            continue
        refs = list(s.get("refs") or [])
        known = {m.get("id") for m in ms}
        who = [mid for mid, pat in (("ivy", r"\bIvy\b"), ("man1", r"Man 1\b"), ("man2", r"Man 2\b"), ("man3", r"Man 3\b"))
               if mid in known and re.search(pat, r["in_frame"]) and not re.search(r"silhouette", r["in_frame"], re.I)]
        add = [x for x in [f"{sid}_master"] + who if x not in refs]
        if add:
            set_shot_field(pid, r["shot"], "refs", refs + add, after="set")
        if not (s.get("start_frame") or "").strip():
            set_shot_field(pid, r["shot"], "start_frame", f"Camera spot {r['spot']}. In frame: {r['in_frame']} Looking: {r['looking']} Starts with: {r['starts']}", after="set")
        if not (s.get("end_frame") or "").strip():
            set_shot_field(pid, r["shot"], "end_frame", f"Ends with: {r['ends']}", after="start_frame")
    return {"ok": True, "msg": f"Approved. It's now the reference for {len(sc['rows'])} shots in this scene."}


def script_info(d):
    return _doc_info(d, "script")


def dev_state(d, p):
    marks = p.get("development") or {}
    out, cur = [], None
    sc = script_info(d) if ((p.get("project") or {}).get("format") or "music_video") != "music_video" else None
    for sid, name, blurb, files, covers in DEV_STEPS:
        m = marks.get(sid)
        f = next((x for x in files if os.path.exists(os.path.join(d, x))), None)
        if sc and sid in ("options", "story") and m != "open":
            out.append({"id": sid, "name": name, "blurb": blurb, "covers": covers, "done": True, "date": sc["added"],
                        "file": os.path.relpath(sc["path"], d), "from_script": True})
            continue
        if m == "open":
            done, date = False, None
        elif m:
            done, date = True, str(m)
        elif f:
            done, date = True, datetime.date.fromtimestamp(os.path.getmtime(os.path.join(d, f))).isoformat()
        else:
            done, date = False, None
        if not done and cur is None:
            cur = sid
        out.append({"id": sid, "name": name, "blurb": blurb, "covers": covers, "done": done, "date": date, "file": f or files[0]})
    for x in out:
        x["current"] = x["id"] == cur
    return out


def _yaml_block(t, key, items):
    """Replace (or add before gates:) a top-level list block in project.yaml text, keeping the rest as written."""
    body = key + ":" + ("".join("\n  - " + json.dumps(i, ensure_ascii=False) for i in items) if items else " []") + "\n"
    pat = re.compile(r"(?ms)^" + re.escape(key) + r":.*?(?=^(?!-\s)\S|\Z)")   # a list may be written unindented ("- item" at column 0)
    if pat.search(t):
        return pat.sub(lambda m: body + ("\n" if m.group(0).endswith("\n\n") else ""), t, count=1)
    return t.replace("\ngates:", "\n" + body + "\ngates:", 1) if "\ngates:" in t else t + "\n" + body


REF_KINDS = ("character", "set", "prop", "look", "pair")   # pair: a height and build chart of two people
IMG_EXT = (".png", ".jpg", ".jpeg", ".webp")


def _masters_write(d, ms):
    f = os.path.join(d, "project.yaml")
    t = open(f, encoding="utf-8").read()
    atomic_write(f, _yaml_block(t, "masters", ms), recover=True)


def add_ref(pid, q, raw):
    """Add an image the user already has as a reference (masters/<id><ext>), approved."""
    d = os.path.join(lgc.PROJ, pid)
    rid = re.sub(r"[^a-z0-9_]+", "_", (q.get("id") or "").strip().lower()).strip("_")
    kind = q.get("kind") or "character"
    ext = os.path.splitext(q.get("file") or "")[1].lower()
    if not rid:
        return {"ok": False, "msg": "Give it a short name in letters or numbers, like luozhen (a Chinese-only name can't be used as the file name)"}
    if kind not in REF_KINDS:
        return {"ok": False, "msg": "unknown type"}
    if ext not in IMG_EXT or not raw:
        return {"ok": False, "msg": "Use a PNG, JPG or WebP image"}
    md = os.path.join(d, "masters")
    os.makedirs(md, exist_ok=True)
    p = lgc.yload(os.path.join(d, "project.yaml")) or {}
    ms = [m for m in (p.get("masters") or []) if isinstance(m, dict)]
    old = next((m for m in ms if m.get("id") == rid), None)
    fn = f"masters/{rid}{ext}"
    if old and old.get("file") and old["file"] != fn and os.path.exists(os.path.join(d, old["file"])):
        _ref_set_aside(d, old["file"])
    open(os.path.join(d, fn), "wb").write(raw)
    entry = {"id": rid, "kind": kind, "file": fn, "approved": True}
    who = str(q.get("character") or "").strip()      # Dec 10: an upload can be the reference for a bible character
    if who and (who in lgc.bible_characters(d) or who in lgc.recurring_cast(d)):
        entry["character"] = who
    ms = [entry if m is old else m for m in ms] if old else ms + [entry]
    _masters_write(d, ms)
    return {"ok": True, "msg": f"{rid} {'replaced' if old else 'added'}"}


def _ref_set_aside(d, rel):
    """Move a reference file out of the way (masters/_removed/) instead of deleting it."""
    src = os.path.join(d, rel)
    if not (os.path.exists(src) and os.path.realpath(src).startswith(os.path.realpath(os.path.join(d, "masters")) + os.sep)):
        return
    gone = os.path.join(d, "masters", "_removed")
    os.makedirs(gone, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    shutil.move(src, os.path.join(gone, f"{stamp}-{os.path.basename(src)}"))


def charrefs(pid, b):
    """Character references from the bibles (Dec 7, 罗真与杨也: 13 stills made without any reference came back with the
    wrong person, gender or side; the stills check failed most of them). run false: who needs one and the cost. run
    true: one candidate per character, filed as an unapproved master; Grace approves it on the References tab."""
    import images as I
    d, p, shots, edit, takes, media = lgc.load(pid)
    need = lgc.refs_needed(p, shots, d)
    env = lgc.env()
    try:
        sm, _ = I.resolve_still_model(p, env)
        spec = I.still_models()[sm]
        each = I.estimate_still(spec, I.still_size(spec, I.active_aspect(d, p)), 0, "x" * 3000)[0]
    except SystemExit as e:
        return {"ok": False, "msg": str(e), "need": need}
    if not b.get("run"):
        return {"ok": True, "need": need, "each": round(each, 3), "total": round(each * len(need), 2), "model": spec.get("label") or sm}
    picked = [c for c in (b.get("chars") or need) if c in need]
    if b.get("auto"):      # Dec 10: made by Studio on its own; a character with a candidate waiting for Grace is skipped
        waiting = {str(m.get("id")) for m in p.get("masters") or [] if isinstance(m, dict) and m.get("approved") is not True
                   and m.get("file") and os.path.exists(os.path.join(d, m["file"]))}
        picked = [c for c in picked if c not in waiting]
        if not picked:
            return {"ok": True, "msg": "No new reference candidates needed."}
    if not picked:
        return {"ok": False, "msg": "Every character already has an approved reference."}
    left = _left(d, p, takes)
    if left is not None and each * len(picked) > left:
        return {"ok": False, "msg": f"Nothing was sent: about ${each * len(picked):.2f} needed, ${left:.2f} left in the budget."}

    def go_one(cid):
        def go():
            code, out = _cli(["charref", pid, cid], 900)
            made = [l.strip() for l in out.splitlines() if l.strip().endswith(".png") and os.path.exists(l.strip())]
            if made:
                with LOCK:
                    p2 = lgc.yload(os.path.join(d, "project.yaml")) or {}
                    ms = [m for m in (p2.get("masters") or []) if isinstance(m, dict) and str(m.get("id")) != cid]
                    import masterroles
                    kind = "creature" if masterroles.is_creature({"id": cid, "kind": "character"}) else "character"
                    ms.append({"id": cid, "kind": kind, "file": os.path.relpath(made[-1], d), "approved": False})
                    _masters_write(d, ms)
            return bool(made), out[-400:]
        return go
    for cid in picked:
        _task(pid, f"ref:{cid}", "frames", f"reference for {cid}", each, go_one(cid))
    return {"ok": True, "msg": f"Making {len(picked)} reference{'s' if len(picked) > 1 else ''} ({', '.join(picked)}), about ${each * len(picked):.2f}. They appear here in about a minute; approve each one."}


def edit_ref(pid, b):
    d = os.path.join(lgc.PROJ, pid)
    p = lgc.yload(os.path.join(d, "project.yaml")) or {}
    ms = [m for m in (p.get("masters") or []) if isinstance(m, dict)]
    m = next((x for x in ms if x.get("id") == b.get("id")), None)
    if not m:
        return {"ok": False, "msg": "no such reference"}
    if b.get("remove"):
        if m.get("file"):
            _ref_set_aside(d, m["file"])
        ms = [x for x in ms if x is not m]
        msg = f"{m['id']} removed (file kept in masters/_removed)"
    elif b.get("kind"):
        if b["kind"] not in REF_KINDS:
            return {"ok": False, "msg": "unknown type"}
        m["kind"] = b["kind"]
        msg = f"{m['id']} is now type {m['kind']}"
    else:
        m["approved"] = bool(b.get("approved"))
        msg = f"{m['id']} {'approved' if m['approved'] else 'not approved'}"
    _masters_write(d, ms)
    return {"ok": True, "msg": msg}


def set_devstep(pid, b):
    sid, done = b.get("step"), b.get("done")
    if sid not in [x[0] for x in DEV_STEPS]:
        return {"ok": False, "msg": "unknown step"}
    d = os.path.join(lgc.PROJ, pid)
    f = os.path.join(d, "project.yaml")
    with LOCK:
        t = open(f, encoding="utf-8").read()
        dv = (yaml.safe_load(t) or {}).get("development") or {}
        dv[sid] = datetime.date.today().isoformat() if done else "open"
        body = "development:   # brief, options, story, check: a date when done, open to reopen (Studio's Story tab)\n" + "".join(f"  {k}: {v}\n" for k, v in dv.items())
        pat = re.compile(r"(?ms)^development:.*?(?=^\S|\Z)")
        t = pat.sub(lambda m: body + "\n", t, count=1) if pat.search(t) else t.replace("\ngates:", "\n" + body + "\ngates:", 1)
        open(f, "w", encoding="utf-8").write(t)
    return {"ok": True}


def answer_question(pid, b):
    q = b.get("q")
    d = os.path.join(lgc.PROJ, pid)
    f = os.path.join(d, "project.yaml")
    with LOCK:
        t = open(f, encoding="utf-8").read()
        y = yaml.safe_load(t) or {}
        oq = [x for x in (y.get("open_questions") or []) if lgc.question_text(x) != q]
        if len(oq) == len(y.get("open_questions") or []):
            return {"ok": False, "msg": "question not found"}
        ans = (b.get("a") or "").strip()
        aq = (y.get("answered_questions") or []) + [{"q": q, "a": ans or "done", "date": datetime.date.today().isoformat()}]
        t = _yaml_block(t, "open_questions", oq)
        t = _yaml_block(t, "answered_questions", aq)
        open(f, "w", encoding="utf-8").write(t)
    return {"ok": True}


def decisions(p):
    """Answered open questions as (question, answer) pairs; older entries were plain strings."""
    out = [(str(x), "decided") for x in (p.get("decisions") or []) if x]   # decisions written straight into project.yaml
    for x in p.get("answered_questions") or []:
        if isinstance(x, dict):
            out.append((x.get("q") or "", x.get("a") or "done"))
        else:
            out.append((re.sub(r"\s*\(ticked [\d-]+\)$", "", str(x)), "done"))
    return out


def decision_lines(p):
    D = decisions(p)
    return (["", "Decisions Grace has made (follow them):"] + [f"- {q}" if a == "decided" else f"- {q} -> {a}" for q, a in D]) if D else []


def dev_request(pid, b):
    sid = b.get("step")
    if sid == "check":
        r = storycheck_packet(pid)
        if r.get("ok"):
            r["text"] += "\n\nThen add a short Story check section to the project bible (the doc linked as project.bible) with the verdict."
        return r
    d, p, shots, edit, takes, media = lgc.load(pid)
    pr = p.get("project", {})
    st = next((x for x in DEV_STEPS if x[0] == sid), None)
    if not st:
        return {"ok": False, "text": "unknown step"}
    mv = lgc.is_mv(p)
    song = p.get("song") or {}
    bible = pr.get("bible")
    oq = [q["q"] for q in lgc.questions(p)]
    lines = [f"Project {pr.get('title')} ({pid}) in Grace's lolitagc pipeline: pipeline/projects/{pid}/.",
             f"Video type {pr.get('format')}, {pr.get('aspect_ratio')}, about {pr.get('target_seconds')} s, budget ${pr.get('budget_cap_usd')}"
             + (f", universe {pr.get('universe')}" if pr.get("universe") else "") + (f", style {pr.get('style')}" if pr.get("style") else "") + ".",
             (f"Song: {song.get('title')} ({song.get('artist')})." if mv and song.get("title") else ("Song: not picked yet." if mv else None)),
             (f"Notes: {p.get('notes')}" if p.get("notes") else None),
             ("Open questions: " + "; ".join(oq)) if oq else None,
             f"Project bible: {bible}" if bible else
             f"Project bible: none yet. Create a Claude Doc titled \"{pr.get('title')} · Project bible\" and save its link as `bible:` under `project:` in project.yaml.",
             ] + decision_lines(p) + ["", f"Step {[x[0] for x in DEV_STEPS].index(sid) + 1} of 4: {st[1]}. Read whatever already exists in source/, structure/ and bibles/ first."]
    idea = story_idea(d)
    if idea:
        lines += ["", "Grace's idea, in her words (source/idea.md). Build on it; don't replace it. Where it leaves something open, ask her rather than invent:", idea]
    sc = script_info(d)
    if sc:
        lines += ["", f"Grace brought a script: {os.path.relpath(sc['path'], d)} (text copy in source/script-text.txt if it exists). The script is the locked story; don't rewrite it."]
    if sid == "brief":
        lines += ["", "Research what the idea or script draws on and write a one-page brief to source/brief.md covering:"] + [f"- {c}" for c in st[4]]
        if mv and not song.get("title"):
            lines += ["For the song, give three trending TikTok sounds that fit, each with a link, and say which section would carry the video."]
        lines += ["Add anything Grace must decide to open_questions in project.yaml.", "Then write a Brief section into the project bible."]
        if sc:
            ms = [m for m in (p.get("masters") or []) if isinstance(m, dict) and m.get("approved")]
            lines += ["", "Because this project has a script instead of the Options and Locked story steps, also add these to the project bible:",
                      "- Story: a one-paragraph summary of the script, and say it is the locked story (the original file is in the project).",
                      "- Cast: one card per character in the script (name, who they are, look, how they speak). Use the approved character references below for the look; list any character with no reference as still needed.",
                      "- Settings: one card per place in the script (place, time of day, light, weather, key props). Use the approved set and prop references below; list any place with no reference as still needed.",
                      "Add the reference images to the cards where the doc allows it."]
            lines += [f"  - {m.get('id')} ({m.get('kind') or 'character'}): pipeline/projects/{pid}/{m.get('file')}" for m in ms] or ["  (no approved references yet)"]
    elif sid == "options":
        lines += ["Write two or three story directions to structure/treatments.md, each with:"] + [f"- {c}" for c in st[4]] + \
                 ["Then add an Options section to the project bible and ask Grace to pick one."]
    elif sid == "story":
        lines += ["Grace's pick (fill in before pasting): ____",
                  "Write the locked story to structure/story.md: title card, logline, caption, a beat map with times, rules for this story.",
                  "Write the characters to bibles/characters.md and the world, light and effects to bibles/world.md.",
                  "Then add Story, Characters and World sections to the project bible."]
    lines += ["", "Don't generate any images or video in this step."]
    return {"ok": True, "text": "\n".join(l for l in lines if l is not None)}


def pitch_request(b):
    it = next((x for x in load_ideas() if x["id"] == b.get("id")), None)
    if not it:
        return {"ok": False, "text": "no such idea"}
    t = [f"Write a one-page pitch for video idea {it['id']}: {it['title']}.", f"Note: {it.get('note') or ''}"]
    if it.get("folder"):
        t.append(f"Material: {it['folder']}")
    t += ["Create a Claude Doc titled \"" + it["title"] + " · Pitch\" with: logline, who it's for and why now, the source, format and length,",
          "style, a rough cost against a $15 cap, and the biggest risks. Keep it to one page.",
          f"Then save its link as `pitch:` on {it['id']} in pipeline/ideas.yaml. Don't generate any images or video."]
    return {"ok": True, "text": "\n".join(t)}


def storycheck_packet(pid):
    import argparse
    ok, out, _ = _run(lgc.cmd_storycheck, argparse.Namespace(id=pid))
    p = lgc.load(pid)[1]
    return {"ok": ok, "text": out + ("\n".join(decision_lines(p)) if ok else "")}


def run_cli(pid, args):
    """Free commands only (no provider calls)."""
    allowed = {"blocking", "version", "status", "contact", "joins"}
    if not args or args[0] not in allowed:
        return {"ok": False, "msg": f"not allowed from the app: {args[:1]}"}
    r = subprocess.run([sys.executable, os.path.join(HERE, "lgc.py"), args[0], pid] + args[1:], capture_output=True, text=True, timeout=300)
    if args[0] == "blocking":
        ensure_scene_sheets(pid)          # the sheet follows the blocking (it never goes stale)
        note_scene_run(pid, "blocking", ok=r.returncode == 0)
    return {"ok": r.returncode == 0, "msg": (r.stdout + r.stderr).strip()[-4000:]}


# ---------------------------------------------------------------- paid steps (pass 2)
# Every paid action goes estimate -> confirm token -> spend, and runs through the CLI (`lgc.py frames` / `video`),
# so the app gets exactly the CLI's budget refusals, naming and logging. A token is single-use, expires after
# 5 minutes and only works for the exact request it was estimated for.
TOKENS = {}
TASKS = []          # app-started work: {id, pid, shot, kind, what, est, state running|done|failed, started, finished, msg}
_TID = [0]


def plain_failure(out):
    """AGE-424: a command that died with a Python traceback must never put the traceback on a screen. A refusal from the
    knowledge gate becomes its reasons in plain words; any other error becomes its last line. Output without a traceback
    is returned unchanged."""
    marker = "Traceback (most recent call last)"
    if marker not in (out or ""):
        return out
    before = out[:out.rfind(marker)].rstrip()
    tail = out[out.rfind(marker):].splitlines()
    start = next((i for i in range(len(tail) - 1, 0, -1) if re.match(r"^[\w.]*(?:Error|Exception)\b", tail[i])), None)
    if start is None:
        return (before + "\n" if before else "") + "Studio could not finish this."
    gate = "GateError" in tail[start]
    head = re.sub(r"^[\w.]*(?:Error|Exception):?\s*", "", tail[start]).strip()
    reasons = [x.strip().lstrip("- ").strip() for x in tail[start + 1:] if x.strip()]
    if gate:
        why = "; ".join(reasons) or head
        plain = ("Nothing was sent. The prompt did not pass Studio's knowledge check: " + why
                 + ". Assign the prompt to the Seedance engineer again and approve the new one.")
    else:
        cls = tail[start].split(":")[0].split(".")[-1].strip()
        plain = (head + (" " + "; ".join(reasons) if reasons else "")).strip()
        if not plain or cls in ("KeyError", "IndexError", "TypeError", "AttributeError", "AssertionError"):
            plain = (cls + ": " + plain).rstrip(": ")      # a bare 'shot' or an empty message says nothing without the class
    return (before + "\n" if before else "") + plain


def _cli(args, timeout=600):
    r = subprocess.run([sys.executable, os.path.join(HERE, "lgc.py")] + args, capture_output=True, text=True, timeout=timeout)
    out = (r.stdout + r.stderr).strip()
    return r.returncode, (plain_failure(out) if r.returncode != 0 else out)


def _left(d, p, takes):
    cap = p.get("project", {}).get("budget_cap_usd")
    if cap is None:
        return None
    import videogen as V
    pending = sum(float(j.get("est_cost", 0)) for j in V.read_jobs(d) if j["state"] == "submitted" and j.get("type") != "test")
    running = sum(t["est"] for t in TASKS if t["state"] == "running" and t["kind"] == "frames")
    return round(float(cap) - lgc.spend(takes) - pending - running, 3)


def _eigen_expand_default():
    """Whether Eigen's prompt expansion is on by default (EIGEN_USE_PE in .env)."""
    try:
        import videogen as V
        k = V.keys(lgc.env()).get("eigen")
        return bool(k and k[4])
    except Exception:
        return False


def _sig(body):
    return json.dumps({k: body.get(k) for k in ("kind", "shot", "shots", "beat", "end", "n", "model", "model_ok", "again", "duration", "seed", "expand")},
                      sort_keys=True)


def still_info(p, env=None):
    """The still model the frames window opens on, and the others behind the different-model tick. Says whether an OpenAI
    key is set (True/False only: the key itself never leaves .env)."""
    import images as I
    env = lgc.env() if env is None else env
    try:
        sm, src = I.resolve_still_model(p, env)
        err = None
    except SystemExit as e:
        sm, src, err = None, None, str(e)
    asp = p.get("_aspect") or (p.get("project") or {}).get("aspect_ratio") or "9:16"
    out = []
    for k, spec in I.still_models().items():
        size = I.still_size(spec, asp)
        each = I.estimate_still(spec, size, 3, "x" * 1500)[0]      # a typical still: three references, a long prompt
        flat = spec.get("provider") != "openai"
        out.append({"id": k, "label": spec.get("label") or k, "provider": spec.get("provider"), "quality": spec.get("quality") or "high",
                    "size": size, "each": each, "each_text": (f"${each:.3f} each" if flat else f"about ${each:.2f} each (estimate)")})
    return {"still_model": sm, "still_model_src": src, "still_model_error": err, "still_models": out,
            "openai_key_set": bool(I.openai_key(env))}


def _chain_refusal(shots, body):
    """Start stills are never made for a chained shot (start_frame "chain: ..."): it starts from the last frame of the
    kept clip it chains from. -> the refusal in plain words, or None."""
    sh = next((s for s in shots if s.get("id") == body.get("shot")), None)
    ch = lgc.chain_from(sh, shots) if sh and not body.get("end") else None
    if ch is None:
        return None
    return f"{sh['id']} starts from the last frame of {ch or 'the shot before'}'s kept clip, so it gets no start still."


def still_check(pid, body):
    """The frames window's model against the still model Studio resolves (project.yaml still_model, else OpenAI when the
    key is set, else Atlas). Same shape as model_check, so the page's clipModelPlan and the tick work the same way."""
    import images as I
    d, p, shots, *_ = lgc.load(pid)
    no = _chain_refusal(shots, body)
    if no:
        raise SystemExit(no)
    rm, rsrc = I.resolve_still_model(p, lgc.env())
    m = body.get("model") or rm
    send = [{"shot": body.get("shot"), "model": m, "src": "picked in this window" if body.get("model") and m != rm else rsrc,
             "resolved": rm, "resolved_src": rsrc}]
    differs = [x for x in send if x["model"] != x["resolved"]]
    return {"project": rm, "project_src": rsrc, "send": send, "differs": differs, "off_project": differs, "still": True}


def model_check(pid, body):
    """What model each clip in the Make clip window would go to, against what Studio resolves for that shot
    (lgc.resolve_model: the shot's chosen model, else project.video_model). Nov 26, 21:50: jiuweihu3 sent S01 to S06 to
    kling4 on Atlas while the project says seedance_dreamina, picked in the window's Model menu with nothing to say it
    was off the project's model. Now a model other than the resolved one needs model_ok (the window's "Use a different
    model for this shot" tick), here and again in spend_now(), so an old page or a stray menu pick cannot send it."""
    d, p, shots, *_ = lgc.load(pid)
    pm, psrc = lgc.resolve_model(p, {})
    by = {s["id"]: s for s in shots}
    ids = body.get("shots") or ([body["shot"]] if body.get("shot") else [])
    send = []
    for i in ids:
        rm, rsrc = lgc.resolve_model(p, by.get(i) or {})
        m = body.get("model") or rm
        send.append({"shot": i, "model": m, "src": "picked in this window" if body.get("model") and m != rm else rsrc,
                     "resolved": rm, "resolved_src": rsrc})
    differs = [x for x in send if x["model"] != x["resolved"]]
    return {"project": pm, "project_src": psrc, "send": send, "differs": differs, "off_project": [x for x in send if x["model"] != pm]}


def _model_refusal(mc):
    x = mc["differs"][0]
    if mc.get("still"):
        return (f"{x['model']} is not the still model Studio picked for {x['shot']}: {x['resolved']} "
                f"({'project.yaml still_model' if x['resolved_src'] == 'project' else 'Studio default'}). "
                "Tick 'Use a different model for this shot' to send it anyway, or pick that model.")
    more = f" (and {len(mc['differs']) - 1} more)" if len(mc["differs"]) > 1 else ""
    return (f"{x['model']} is not the model Studio picked for {x['shot']}{more}: {x['resolved']} "
            f"({'the project video_model' if x['resolved_src'] == 'project' else x['resolved_src']}). "
            "Tick 'Use a different model for this shot' to send it anyway, or pick the project model.")


def _frame_args(pid, body, dry):
    a = ["frames", pid, body["shot"], "--n", str(int(body.get("n") or 1))]
    if body.get("end"):
        a.append("--end")
    if body.get("model"):
        a += ["--model", str(body["model"])]
    return a + (["--dry-run"] if dry else [])


def _group_args(pid, body, dry):
    a = ["group", pid, body["beat"]]
    if body.get("model"):
        a += ["--model", body["model"]]
    if body.get("duration"):
        a += ["--duration", str(int(body["duration"]))]
    if body.get("again"):
        a.append("--again")
    return a + (["--dry-run"] if dry else [])


def _video_args(pid, body, dry):
    ids = body.get("shots") or [body["shot"]]
    a = ["video", pid] + ([ids[0]] if len(ids) == 1 else ["--batch", ",".join(ids), "--force"])
    if body.get("model"):
        a += ["--model", body["model"]]
    if body.get("duration") and len(ids) == 1:
        a += ["--duration", str(int(body["duration"]))]
    if body.get("again"):
        a.append("--again")
    if body.get("seed") not in (None, ""):
        a += ["--seed", str(int(body["seed"]))]
    if body.get("expand") in ("on", "off"):
        a += ["--expand", body["expand"]]
    return a + (["--dry-run"] if dry else [])


def set_video_seed(pid, seed):
    """Keeps one video seed for the whole project (project.video_seed), editing project.yaml in place. None clears it."""
    f = os.path.join(lgc.PROJ, pid, "project.yaml")
    with LOCK:
        t = open(f, encoding="utf-8").read()
        t = re.sub(r"^[ \t]+video_seed:.*\n", "", t, flags=re.M)
        if seed is not None:
            line = f"  video_seed: {int(seed)}        # the same seed for every video in this project (set in the cost window)\n"
            m = re.search(r"^  allow_text_to_video:.*\n", t, flags=re.M) or re.search(r"^project:[ \t]*\n", t, flags=re.M)
            if not m:
                return {"ok": False, "msg": "no project: block in project.yaml"}
            t = t[:m.end()] + line + t[m.end():]
        atomic_write(f, t, recover=True)
    return {"ok": True}


# ---------------------------------------------------------------- the one line per shot: what should the audience feel, and why?
# Free keyword match of Grace's feeling against the camera words already in the prompt (craft-notes note 1). No LLM call.
FEELINGS = [  # (name, words in her line, camera words that usually fight it, what usually reads better)
    ("loneliness", ["lonel", "alone", "isolat", "abandon", "孤独", "孤单", "寂寞", "孤"], ["push", "dolly in", "dollies in", "zoom in", "zooms in", "moves closer", "close in", "推近", "推进"],
     "pulling back, or holding wide so she is small in frame, usually reads lonelier"),
    ("fear", ["fear", "afraid", "dread", "terror", "scared", "恐惧", "害怕", "惧"], ["pull back", "pulls back", "pull out", "dolly out", "dollies out", "zoom out", "拉远"],
     "a slow creep in, a low angle or something blocking the foreground usually reads more frightening"),
    ("unease", ["unease", "uneasy", "tense", "tension", "anxious", "不安", "紧张", "焦虑"], ["locked", "static", "perfectly still", "symmetr", "固定"],
     "a slight drift, an off-centre frame or something passing in the foreground usually reads more uneasy (unless the stillness is the point)"),
    ("resolve", ["resolve", "determin", "resolute", "steadfast", "决心", "坚定", "决绝"], ["handheld", "shaky", "shake", "drift", "wobbl", "手持"],
     "a steady follow or a low angle moving with her usually reads more resolute"),
    ("shock", ["shock", "surpris", "stun", "震惊", "惊"], ["slowly", "slow push", "gradual", "gently"],
     "a sudden move, a cut or an abrupt pull back that changes her scale usually reads as shock"),
    ("calm", ["calm", "peace", "serene", "tranquil", "平静", "宁静", "安宁"], ["handheld", "shake", "whip", "fast", "rapid", "手持"],
     "a still frame or a slow, smooth move usually reads calmer"),
    ("power", ["power", "divine", "divinity", "awe", "majest", "godlike", "威", "神性", "压迫"], ["high angle", "overhead", "top-down", "top down", "looking down", "俯"],
     "a low angle, often from behind, usually reads as power or divinity"),
    ("smallness", ["broken", "weak", "humiliat", "powerless", "small", "defeat", "破碎", "卑微", "渺小", "落魄"], ["low angle", "仰"],
     "a high angle looking down usually reads as broken or small"),
]


def camera_note(intent, prompt_text):
    """One line when the feeling and the camera words in the prompt usually pull against each other; else ''."""
    t, p = (intent or "").lower(), (prompt_text or "").lower()
    if not t or not p:
        return ""
    for name, words, clash, better in FEELINGS:
        if any(w in t for w in words):
            hit = next((c for c in clash if c in p), None)
            if hit:
                return f"You wrote {name}, but the prompt says \"{hit}\": {better}. Change the prompt, or keep it if that's the point."
    return ""


def _feelings_for(pid, body):
    """The shots a paid video request covers, with Grace's line, whether it goes in as a mood line, and the camera check."""
    d, p, shots, *_ = lgc.load(pid)
    by = {s["id"]: s for s in shots}
    if body.get("kind") == "beat":
        g = next((x for x in lgc.load_groups(d) if x["id"] == body.get("beat")), {})
        ids = g.get("shots") or []
    else:
        ids = body.get("shots") or [body.get("shot")]
    out = []
    try:
        H = craft_hints(d, shots, p)
    except Exception:
        H = {}
    for i in ids:
        s = by.get(i)
        if not s:
            continue
        vp = lgc.video_prompt(d, s)
        it = (s.get("intent") or "").strip()
        out.append({"shot": i, "beat": s.get("beat") or "", "intent": it, "mood_on": s.get("mood_line") is not False,
                    "note": camera_note(it, vp["base"]), "hints": H.get(i, [])})
    return out


def _fclass(code):
    code = (code or "").upper()
    if code in ("CU", "ECU", "MCU", "BCU"):
        return "close"
    if code in ("WS", "EWS", "VWS", "LS", "ELS"):
        return "wide"
    return "medium" if code else None


def model_stats(fclass=None):
    """Grace's own keep rate per video model, across every project's take log: reviewed takes only (kept or rejected).
    fclass narrows it to close / medium / wide shots."""
    st = {}
    for x in os.listdir(lgc.PROJ):
        d = os.path.join(lgc.PROJ, x)
        tf = os.path.join(d, "takes.csv")
        if x.startswith((".", "_")) or not os.path.exists(tf):
            continue
        fr = {}
        try:
            for s_ in (lgc.yload(os.path.join(d, "shots.yaml")) or {}).get("shots") or []:
                fr[s_.get("id")] = _fclass(str(s_.get("framing") or "").split(",")[0].split(" ")[0])
        except Exception:
            pass
        for r in csv.DictReader(open(tf, encoding="utf-8")):
            if r.get("type") != "video" or r.get("keeper") not in ("yes", "no"):
                continue
            m = (r.get("model") or "").split(" ")[0]
            if not m or m == "?":
                continue
            if fclass and fr.get(r.get("shot")) != fclass:
                continue
            e = st.setdefault(m, {"reviewed": 0, "kept": 0, "cost": 0.0})
            e["reviewed"] += 1
            e["kept"] += r["keeper"] == "yes"
            try:
                e["cost"] += float(r.get("cost_usd") or 0)
            except ValueError:
                pass
    for m, e in st.items():
        e["rate"] = round(e["kept"] / e["reviewed"], 2) if e["reviewed"] else None
        e["per_keeper"] = round(e["cost"] / e["kept"], 2) if e["kept"] else None
    return st


def set_intent(pid, b):
    sid = b.get("shot")
    if b.get("skip"):   # counted for the My style summary: shots paid for without a named feeling
        with LOCK:
            with open(os.path.join(lgc.PROJ, pid, "feel_skips.jsonl"), "a", encoding="utf-8") as fh:
                fh.write(json.dumps({"shot": sid, "at": datetime.datetime.now().isoformat(timespec="seconds")}) + "\n")
        return {"ok": True}
    if "text" in b:
        t = (b.get("text") or "").strip()
        prev = next((x for x in lgc.load(pid)[2] if x["id"] == sid), {})
        if t == (prev.get("intent") or "").strip():
            pass   # unchanged (e.g. confirmed in the cost window): keep whose line it is
        elif not set_shot_field(pid, sid, "intent", t or None, after="motion_prompt"):
            return {"ok": False, "msg": f"no shot {sid}"}
        else:
            set_shot_field(pid, sid, "intent_by", None, after="intent")   # rewritten in Studio: now Grace's
    if "mood_on" in b:
        set_shot_field(pid, sid, "mood_line", None if b.get("mood_on") else False, after="intent")
    d, p, shots, *_ = lgc.load(pid)
    s = next((x for x in shots if x["id"] == sid), {})
    return {"ok": True, "note": camera_note(s.get("intent"), lgc.video_prompt(d, s)["base"]), "intent": s.get("intent") or ""}


def _total_text(items):
    """The total as text when any item is paid in Dreamina credits ("$0.86 + about 170 credits (about $0.56)"), else None
    (the page shows the dollar total as before)."""
    dm = [i for i in items if "cost_text" in i]
    if not dm:
        return None
    parts = []
    usd = sum(i["est"] for i in items if "cost_text" not in i)
    if usd > 0:
        parts.append(f"${usd:.2f}")
    known = [i for i in dm if i.get("credits") is not None]
    if known:
        parts.append(f"about {sum(i['credits'] for i in known)} credits (about ${sum(i['est'] for i in known):.2f})")
    if len(known) < len(dm):
        parts.append("cost in Dreamina credits, rate not set" + (f" for {len(dm) - len(known)} clip{'s' if len(dm) - len(known) > 1 else ''}" if known else ""))
    return " + ".join(parts)


def estimate(pid, body):
    d, p, shots, edit, takes, media = lgc.load(pid)
    if body["kind"] in ("beat", "clips"):
        reason = story_review.blocker(d, p)
        if reason:
            return {"ok": False, "msg": reason, "errors": [reason], "story_blocked": True}
    left = _left(d, p, takes)
    items, errors = [], []
    mc = None
    if body["kind"] == "frames":
        import images as I
        try:
            mc = still_check(pid, body)
        except SystemExit as e:
            mc = None
            errors.append(str(e))
        no = _chain_refusal(shots, body)
        code, out = (1, no) if no else _cli(_frame_args(pid, body, True), 120)
        m = None if no else re.search(r"\[dry run\] (\S+) at (\S+): (\d+) image\(s\), est \$([\d.]+)(?: · model (\S+))?", out)
        if not m:
            if not errors:
                errors.append(out.splitlines()[-1] if out else "dry run failed")
        else:
            which = "end" if body.get("end") else "start"
            spec = I.still_models().get(m.group(5) or "atlas_flare") or {}
            sm_ = re.search(r"^sent: (\[.*\])$", out, re.M)
            try:
                sent_ = json.loads(sm_.group(1)) if sm_ else None
            except ValueError:
                sent_ = None
            items.append({"shot": body["shot"], "sent": sent_, "what": f"{m.group(3)} {which} frame{'s' if m.group(3) != '1' else ''} · {spec.get('label') or 'GPT Image 2.5'} · {spec.get('quality') or 'high'} · {m.group(2)}"
                          + (" · estimate, OpenAI bills per token" if spec.get("provider") == "openai" else ""),
                          "est": float(m.group(4)), "model": m.group(5), "provider": spec.get("provider"),
                          "cost_text": (f"about ${float(m.group(4)):.2f}" if spec.get("provider") == "openai" else f"${float(m.group(4)):.3f}")})
    else:
        mc = model_check(pid, body) if body["kind"] == "clips" else None
        code, out = _cli((_group_args if body["kind"] == "beat" else _video_args)(pid, body, True), 120)
        for line in out.splitlines():
            m = re.match(r"^(\S+): (\S+) on (\S+) \(.*?\), (\d+)s (\S+)(.*?), est \$([\d.]+)", line)
            if m:
                extra = m.group(6).strip().replace("+audio", "with sound")
                it = {"shot": m.group(1), "est": float(m.group(7))}
                if m.group(3) == "dreamina":       # paid in credits: show credits, never "$0" as if free
                    c = re.search(r": about (\d+) credits \(about \$([\d.]+)\)", extra)
                    if c:
                        it.update(credits=int(c.group(1)), cost_text=f"about {c.group(1)} credits (about ${c.group(2)})")
                        extra = extra.replace(c.group(0), "")
                    else:
                        it.update(credits=None, cost_text="cost in Dreamina credits, rate not set")
                        extra = extra.replace(": cost in Dreamina credits, rate not set", "")
                it["what"] = f"{m.group(2)} on {m.group(3)} · {m.group(4)} s · {m.group(5)}" + (f" · {extra}" if extra else "")
                if body["kind"] == "clips":       # what the clip sends (B4, B8, 2026-11-28): the rules lgc._video_one and videogen use
                    s_ = next((x for x in shots if x.get("id") == it["shot"]), None)
                    if s_ is not None:
                        a_, b_ = lgc.clip_frames(s_)
                        t2v_ = "text-to-video" in extra or "no start frame" in extra or "text-to-video" in line
                        if t2v_:
                            a_ = b_ = None
                        try:
                            import videogen as V_
                            sent_ = V_.sent_list(d, it["shot"], m.group(3), _abs(d, p, media, a_), _abs(d, p, media, b_))
                        except Exception:
                            sent_ = None
                        refmode = "no end frame in reference mode" in extra
                        it["frames"] = {"start": a_, "end": None if refmode else b_, "refs": max(0, len(sent_ or []) - (1 if a_ else 0) - (0 if refmode or not b_ else 1))}
                        it["sent"] = sent_
                items.append(it)
            elif line.strip():
                errors.append(line.strip())
    total = round(sum(i["est"] for i in items), 3)
    total_text = _total_text(items)
    if body["kind"] == "frames" and items:                 # stills: Atlas to the tenth of a cent; OpenAI bills per token, so "about"
        total_text = f"about ${total:.2f} (estimate)" if items[0].get("provider") == "openai" else f"${total:.3f}"
    ok = bool(items) and (left is None or total <= left + 1e-9)
    if items and not ok:
        errors.append(f"Over budget: ${total:.2f} needed, ${left:.2f} left.")
    if ok and mc and mc["differs"] and not body.get("model_ok"):
        ok = False                       # priced, but no token until the different model is confirmed
        errors.append(_model_refusal(mc))

    tok = None
    if ok:
        tok = os.urandom(8).hex()
        TOKENS[tok] = (time.time() + 300, _sig(body), pid, total)
    import videogen as V
    lim = {m: V.duration_range(m) for m in V.DURATION}
    feel = _feelings_for(pid, body) if body.get("kind") != "frames" else []
    fc = None
    if body.get("kind") == "clips" and body.get("shot"):
        s_ = next((x for x in lgc.load(pid)[2] if x["id"] == body["shot"]), {})
        fc = _fclass(str(s_.get("framing") or "").split(",")[0].split(" ")[0])
    ms = {"all": model_stats(), "class": fc, "here": model_stats(fc) if fc else None} if body.get("kind") != "frames" else None
    return {"ok": ok, "items": items, "errors": [plain_msg(e) for e in errors],   # pipeline wording rewritten for Grace (no CLI flags)
            "total": total, "total_text": total_text, "left": left, "limits": lim, "feelings": feel, "model_stats": ms,
            "after": None if left is None else round(left - total, 3), "token": tok, "model_check": mc,
            "needs_model_ok": bool(mc and mc["differs"] and not body.get("model_ok")),
            "again_possible": any("identical job already" in e for e in errors)}


def _set_status_if(pid, sid, from_states, to):
    d, p, shots, *_ = lgc.load(pid)
    s = next((x for x in shots if x["id"] == sid), None)
    if s and s.get("status", "planned") in from_states:
        _review_write(d, p.get("_version"), sid, {"status": to})


CAPABILITY_SLOTS = threading.Semaphore(3)


def _task(pid, shot, kind, what, est, fn):
    _TID[0] += 1
    t = dict(id=_TID[0], pid=pid, shot=shot, kind=kind, what=what, est=est, state="running",
             started=datetime.datetime.now().isoformat(timespec="seconds"), finished=None, msg="")
    TASKS.append(t)

    def run():
        try:
            if kind == "capability":     # Dec 7: 10 beats' directions at once used up the Claude session limit; 3 at a time
                with CAPABILITY_SLOTS:
                    ok, msg = fn()
            else:
                ok, msg = fn()
            t.update(state="done" if ok else "failed", msg=msg[-1500:])
        except Exception as e:
            t.update(state="failed", msg=f"{type(e).__name__}: {e}")
        t["finished"] = datetime.datetime.now().isoformat(timespec="seconds")
    threading.Thread(target=run, daemon=True).start()
    return t


def stills_check_plan(pid):
    """What the Run stills check window shows: the shots and stills due, a time guess, whether one is running."""
    import stillscheck as SC
    ctx, items = SC.due(pid)
    import room
    claude, how = room.find_claude()
    return {"ok": True, "shots": [i["shot"] for i in items], "stills": sum(len(i["stills"]) for i in items),
            "minutes": SC.minutes(items) if items else 0, "claude": bool(claude),
            "running": any(t.get("pid") == pid and t.get("kind") == "stillscheck" and t["state"] == "running" for t in TASKS),
            "target": os.path.relpath(SC.target(ctx["d"], datetime.date.today().isoformat()), ctx["d"]),
            "autofix": _autofix_plan(pid, ctx)}


def _autofix_plan(pid, ctx):
    """The stills-check window's auto-fix line (2026-11-28): limit, rate, rounds, whether Atlas is set up, the budget,
    and a paused run waiting for "approve more"."""
    import autofix as A
    import images as I
    c = A.config(ctx["p"])
    cap = lgc.cap_of(ctx["p"])
    left = _left(ctx["d"], ctx["p"], lgc.load(pid)[4]) if cap is not None else None
    note = ""
    if not c.get("enabled", True):
        note = "Auto-fix is off (team/settings.yaml)."
    elif (c.get("provider") == "openai" and not I.openai_key(lgc.env())) or (c.get("provider") != "openai" and not I.atlas_key(lgc.env())):
        note = f"Auto-fix needs the {'OpenAI' if c.get('provider') == 'openai' else 'Atlas'} key in pipeline/.env, so this run only checks."
    elif cap is None:
        note = "This project has no budget for paid stills, so auto-fix pauses before its first still."
    elif left is not None and left < c["each"]:
        note = f"The project budget has ${max(left, 0):.2f} left, so auto-fix pauses before its first still."
    return {"on": bool(c.get("enabled", True)), "line": A.window_line(c), "max_usd": c["max_usd"], "each": c["each"],
            "rounds": c["rounds"], "note": note, "budget_left": left, "paused": A.paused_info(ctx["d"])}


def _stillscheck_task(pid, what, fn_args):
    """One background stills-check task with auto-fix; its Jobs line shows the round and the spend as they go."""
    import stillscheck as SC
    box = {}

    def go():
        while "t" not in box:              # the thread can start before _task returns
            time.sleep(0.01)
        t_ = box["t"]

        def say(m):
            t_["msg"] = str(m)[-600:]
            mm = re.search(r"\$(\d+\.\d\d) so far", str(m))
            if mm:
                t_["spent"] = float(mm.group(1))
        ok, msg, spent = SC.run_autofix(pid, log=say, **fn_args)
        t_["spent"] = spent
        return ok, msg
    box["t"] = _task(pid, "", "stillscheck", what, 0, go)
    return box["t"]


def autofix_continue(pid, body):
    """"Auto-fix paused at $X: approve more?": Grace's yes carries the paused run on with a new allowance of up to
    autofix.max_usd ($1.00), from its last check file. Rounds already used still count."""
    import autofix as A
    if any(t.get("pid") == pid and t.get("kind") == "stillscheck" and t["state"] == "running" for t in TASKS):
        return {"ok": False, "msg": "A stills check is already running for this project. It shows in the Jobs tab."}
    d, p = lgc.load(pid)[:2]
    if not A.paused_info(d):
        return {"ok": False, "msg": "There is no paused auto-fix to carry on."}
    c = A.config(p)
    info = A.paused_info(d)
    if info.get("limit"):       # AGE-443: stopped by the Claude limit, not by the spend cap: check the waiting stills, spend only what is left
        left = max(float(info.get("max") or c["max_usd"]) - float(info.get("spent") or 0), 0.0)
        t = _stillscheck_task(pid, f"Check the new stills, then auto-fix (up to ${left:.2f} left of this run)", {"cont": True, "allowance": left})
        return {"ok": True, "task": t["id"], "msg": f"Claude checks the new stills now. Auto-fix then carries on with the ${left:.2f} left of this run. It shows in the Jobs tab."}
    t = _stillscheck_task(pid, f"Auto-fix, carried on (up to ${c['max_usd']:.2f} more via Atlas)", {"cont": True})
    return {"ok": True, "task": t["id"], "msg": f"Auto-fix carries on, up to ${c['max_usd']:.2f} more. It shows in the Jobs tab."}


def stills_check_run(pid, body):
    """Run stills check (Grace, 2026-11-28): one background task, Claude on her plan (bin/stillscheck.py). Free; writes
    only the check file (and the master crops Claude reads). One run per project at a time."""
    import stillscheck as SC
    if any(t.get("pid") == pid and t.get("kind") == "stillscheck" and t["state"] == "running" for t in TASKS):
        return {"ok": False, "msg": "A stills check is already running for this project. It shows in the Jobs tab."}
    ctx, items = SC.due(pid)
    if not items:
        return {"ok": False, "msg": "Nothing to check: every still is covered by a current stills check."}
    ids = [i["shot"] for i in items]
    t = _stillscheck_task(pid, f"Stills check for {lgc._ids(ids)} (Claude, your plan), then auto-fix", {})
    return {"ok": True, "task": t["id"], "msg": f"Stills check started for {len(ids)} shot{'s' if len(ids) > 1 else ''}. "
            f"About {SC.minutes(items)} minutes; it shows in the Jobs tab, and the verdicts appear on the shots when it is done."}


def spend_now(pid, body):
    tok = body.get("token")
    with LOCK:
        exp = TOKENS.get(tok) if isinstance(tok, str) else None
        if exp and exp[0] < time.time():
            TOKENS.pop(tok)
            exp = None
        if not exp or exp[1] != _sig(body) or exp[2] != pid:
            return {"ok": False, "msg": "This confirmation expired or doesn't match this project and request. Check the cost again."}
        TOKENS.pop(tok)
    if body["kind"] in ("beat", "clips"):
        directory, project, *_ = lgc.load(pid)
        reason = story_review.blocker(directory, project)
        if reason:
            return {"ok": False, "msg": reason}
    if body["kind"] == "frames":
        n = int(body.get("n") or 1)
        try:
            mc = still_check(pid, body)
        except SystemExit as e:
            return {"ok": False, "msg": "Nothing was sent. " + str(e)}
        if mc["differs"] and not body.get("model_ok"):
            return {"ok": False, "msg": "Nothing was sent. " + _model_refusal(mc)}
        est = float(exp[3]) if len(exp) > 3 and exp[3] is not None else 0.044 * n

        def go():
            code, out = _cli(_frame_args(pid, body, False), 900)
            made = [l for l in out.splitlines() if l.strip().endswith(".png") and "failed" not in l]
            if made:
                _set_status_if(pid, body["shot"], ("planned", "idea", "framed"), "stills_ready")
            return bool(made), out
        t = _task(pid, body["shot"], "frames", f"{n} {'end' if body.get('end') else 'start'} frame(s)", est, go)
        return {"ok": True, "msg": f"Making {n} frame(s) for {body['shot']}. They appear on the shot when ready (about a minute).", "task": t["id"]}

    if body["kind"] == "beat":
        d = os.path.join(lgc.PROJ, pid)
        # Studio-native projects must cross the durable prompt task boundary. Legacy productions remain runnable.
        if os.path.isfile(os.path.join(d, "source", "script-spec.yaml")):
            group = next((g for g in lgc.load_groups(d) if str(g.get("id")) == str(body.get("beat"))), None)
            if not group or not (group.get("prompt_provenance") or {}).get("task") or group.get("revision_required"):
                return {"ok": False, "msg": "Assign this beat to the Seedance engineer and approve its prompt before generating video."}
            # Dec 7, G10: an approved 4,977-character prompt went to Dreamina (limit 4,000) and failed. Hand it back instead.
            model = str(body.get("model") or group.get("model") or "")
            limit = capability_runner.PROMPT_LIMITS.get(model)
            if limit and len(str(group.get("prompt") or "")) > limit:
                n = len(str(group["prompt"]))
                groups = lgc.load_groups(d)
                g2 = next(g for g in groups if str(g.get("id")) == str(group.get("id")))
                _assign_revision(pid, d, groups, g2, {"reason": f"The prompt is {n} characters; {model} refuses anything over {limit}. Shorten it, keeping every decision that changes what is on screen."}, "to fit the provider limit")
                return {"ok": False, "msg": f"Nothing was sent. The prompt is {n} characters and Dreamina takes at most {limit}, so Studio gave it back to the Seedance engineer to shorten. Approve the new one, then make the take."}
        def gob():
            code, out = _cli(_group_args(pid, body, False), 900)
            return out.rstrip().endswith("submitted"), out
        t = _task(pid, body["beat"], "beat", f"submit beat {body['beat']}", 0, gob)
        return {"ok": True, "msg": f"Sending beat {body['beat']} as one take. It downloads by itself in a few minutes.", "task": t["id"]}
    ids = body.get("shots") or [body["shot"]]
    mc = model_check(pid, body)
    if mc["differs"] and not body.get("model_ok"):
        return {"ok": False, "msg": "Nothing was sent. " + _model_refusal(mc)}
    if body.get("save_seed") is not None:
        set_video_seed(pid, body["save_seed"] if body["save_seed"] != "" else None)

    def go():
        code, out = _cli(_video_args(pid, body, False), 900)
        sent = [l.split(":")[0] for l in out.splitlines() if l.rstrip().endswith("submitted")]
        return bool(sent), out
    t = _task(pid, ",".join(ids), "clips", f"submit {len(ids)} clip(s)", 0, go)
    return {"ok": True, "msg": f"Sending {len(ids)} clip(s). Clips take a few minutes; they download by themselves.", "task": t["id"]}


def jobs(pid):
    import videogen as V
    d, p, *_ = lgc.load(pid)
    records = V.read_jobs(d)
    source = [j for j in records if j.get("kind") not in ("edit", "stills")]
    J = [dict({k: j.get(k) for k in ("shot", "model", "provider", "duration", "res", "est_cost", "state", "file", "error", "submitted", "finished", "version", "type",
                                     "cost_usd", "pid", "poll_state", "poll_error", "stuck_at", "marked_failed_by", "submit_started")},
              canvas=(j.get("request") or {}).get("canvas") if isinstance(j.get("request"), dict) else None, poll_errors_n=len(j.get("poll_errors") or []))
         for j in source]
    for row, job in zip(J, source):
        if V.submission_unconfirmed(job):
            row["state"] = "submission_unknown"
    tasks = [t for t in TASKS if t["pid"] == pid]
    receipts = {t.get("receipt") for t in tasks}
    for row in records:
        if row.get("kind") == "stills" and row["pid"] not in receipts:
            saved_state = row["state"].removeprefix("stills_")
            tasks.append(dict(id=row["pid"], kind="stills_codex", shot="", keys=row["keys"], est=0,
                              what="ChatGPT stills · " + ", ".join(row["keys"]), started=row["submitted"],
                              state="done" if saved_state == "done" else "failed",
                              msg=row.get("msg") or "Studio closed before this run reported its results."))
    tasks.sort(key=lambda t: t["started"])
    try:
        cap_tasks, cap_events = capability_tasks.list_tasks(pid)[:40], capability_tasks.events(pid)[-40:][::-1]
    except capability_tasks.CapabilityTaskError:
        cap_tasks, cap_events = [], []
    return {"tasks": tasks[-20:][::-1], "jobs": J[-40:][::-1], "capability_tasks": cap_tasks,
            "capability_events": cap_events,
            "running": sum(1 for j in J if j["state"] in ("submitted", "submitting")) + sum(1 for t in TASKS if t["pid"] == pid and t["state"] == "running"),
            "stuck": sum(1 for j in J if j["state"] == "stuck"),
            "unconfirmed": sum(1 for j in J if j["state"] == "submission_unknown"), "others": other_jobs(pid)}


def _job_counts(d):
    """(generating, stuck) from a project's jobs.jsonl, parsed once per version of the file (perf pass 2026-11-29)."""
    f = os.path.join(d, "jobs.jsonl")
    if not os.path.isfile(f):
        return 0, 0
    def parse(x):
        out = []
        with open(x, encoding="utf-8") as fh:
            for l in fh:
                try:
                    out.append(json.loads(l).get("state"))
                except (ValueError, AttributeError):
                    pass
        return out
    st = lgc._parsed(f, parse, list)
    return st.count("submitted"), st.count("stuck")


def other_jobs(pid):
    """Other projects with clips generating or stuck, by title: the Jobs button and tab name them (2026-11-29)."""
    out = []
    for x in sorted(os.listdir(lgc.PROJ)):
        d = os.path.join(lgc.PROJ, x)
        if x == pid or x.startswith((".", "_")) or not os.path.isdir(d):
            continue
        n, k = _job_counts(d)
        if n or k:
            try:
                title = ((lgc.yload(os.path.join(d, "project.yaml")) or {}).get("project") or {}).get("title") or x
            except Exception:
                title = x
            out.append({"id": x, "title": title, "running": n, "stuck": k})
    return out


def job_check(pid, body):
    """Check again (2026-11-28): poll one job now, stuck or not; download it if it is done. Never spends."""
    import videogen as V
    d, p, *_ = lgc.load(pid)
    shot, st, det = V.check_job(d, p["_clips"], lgc.env(), os.path.join(d, "takes.csv"), str(body.get("pid") or ""), p.get("_version") or "")
    if st == "downloaded":
        _set_status_if(pid, shot, ("planned", "idea", "framed", "stills_ready", "stills_approved"), "motion_ready")
    msg = {"downloaded": f"{shot}: done, downloaded {det}.", "failed": f"{shot}: the provider says it failed: {det}",
           "couldn't check": f"{shot}: couldn't check: {det}", "stuck": f"{shot}: still no result. It stays stuck."}.get(st, f"{shot}: {det or st}")
    return {"ok": st != "missing", "state": st, "msg": msg}


def job_fail(pid, body):
    """Mark as failed: frees the shot; never cancels or charges anything at the provider."""
    import videogen as V
    d = lgc.load(pid)[0]
    ok, msg = V.mark_failed(d, str(body.get("pid") or ""))
    return {"ok": ok, "msg": msg}


def collect_now(pid):
    code, out = _cli(["collect", pid], 600)
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[1] == "downloaded":
            _set_status_if(pid, parts[0], ("planned", "idea", "framed", "stills_ready", "stills_approved"), "motion_ready")
    return {"ok": code == 0, "msg": out}


OTHER_COLLECT_S = 120       # other projects' generating clips are checked every 2 minutes (2026-11-29)


def _collector():
    """Every 20 s: if the open project has clips generating, poll the provider and download what's finished. Every
    2 minutes the same for every other project with clips generating, so their stuck limits apply and finished clips
    download without opening them (2026-11-29: changfengyao S04, S05 stayed "generating" for a day)."""
    last = {}
    while True:
        time.sleep(20)
        try:
            _collect_round(last)
        except Exception:
            pass


def _collect_round(last, now=None):
    """One pass of the collector: the open project when it has clips generating, then each other project with clips
    generating that was not checked in the last OTHER_COLLECT_S seconds. Returns the projects collected."""
    now = time.time() if now is None else now
    pid = H.pid
    others = [x for x in sorted(os.listdir(lgc.PROJ)) if x != pid and not x.startswith((".", "_"))
              and os.path.isdir(os.path.join(lgc.PROJ, x))]
    done = []
    for x in [pid] + others:
        if x != pid and now - last.get(x, 0) < OTHER_COLLECT_S:
            continue
        try:
            if _job_counts(os.path.join(lgc.PROJ, x))[0]:
                last[x] = now
                collect_now(x)
                done.append(x)
        except Exception:
            pass
    return done


def vprompt(pid, sid):
    d, p, shots, *_ = lgc.load(pid)
    s = next((x for x in shots if x["id"] == sid), None)
    return lgc.video_prompt(d, s) if s else {"error": f"no shot {sid}"}


def decide_shot(pid, b):
    """Grace answers a stills-check question on one shot (Dec 7, S17: insert of the hand, or her in frame?). The answer
    is saved on the shot as `decision`, goes into every still prompt for it, and clears the shot's "needs you" stop so
    its remake is the next step."""
    import autofix as A
    sid, text = str(b.get("shot") or ""), " ".join(str(b.get("text") or "").split())
    if not sid or not text:
        return {"ok": False, "msg": "Write the decision in a sentence."}
    if len(text) > 600:   # Dec 9: longer text was cut silently and the still never saw the end of it
        return {"ok": False, "msg": f"That decision is {len(text)} characters; Studio keeps 600. Shorten it so nothing is cut off."}
    if not set_shot_field(pid, sid, "decision", text, after="notes"):
        return {"ok": False, "msg": f"No shot {sid}."}
    # stills older than this are remade, not rechecked (lgc._before_decision; Dec 7 S09)
    set_shot_field(pid, sid, "decision_at", datetime.datetime.now().isoformat(timespec="seconds"), after="decision")
    d = os.path.join(lgc.PROJ, pid)
    st = A.load_state(d)
    if sid in (st.get("shots") or {}):
        st["shots"].pop(sid)
        A.save_state(d, st)
    return {"ok": True, "msg": f"Saved on {sid}. Its next still uses your decision: remake it from NEXT or the Make stills window."}


def set_shot_field(pid, sid, field, value, after="subject_action"):
    """Sets (or removes, value=None) one top-level field of one shot in shots.yaml, editing only that line."""
    d = os.path.join(lgc.PROJ, pid)
    f = os.path.join(d, "shots.yaml")
    with LOCK:
        L = open(f, encoding="utf-8").read().split("\n")
        start = next((i for i, l in enumerate(L) if re.match(rf"^- id: {re.escape(sid)}\s*$", l)), None)
        if start is None:
            return False
        end = next((i for i in range(start + 1, len(L)) if L[i].startswith("- ") or (L[i] and not L[i].startswith(" "))), len(L))
        fi = next((i for i in range(start, end) if re.match(rf"^  {field}:", L[i])), None)
        new = None if value is None else f"  {field}: {json.dumps(value, ensure_ascii=False)}   # edited in Studio {datetime.date.today().isoformat()}"
        # A field runs until the shot's next key (two spaces, then a letter or a comment). Everything before that is the
        # field's own: deeper lines, the items of a list (safe_dump writes them as "  - x", not indented), and the blank
        # lines of a quoted text that holds a line break. Dec 11, luozhen-yangye-3: "Add to this shot" failed on every
        # shot whose refs: was already a list (only the key line was replaced, the items were left behind), and a set:
        # with a line break in it took the new field into the middle of its text.
        def field_end(i):
            j = i + 1
            while j < end and not re.match(r"^  [^\s\-]", L[j]):
                j += 1
            while j > i + 1 and not L[j - 1].strip():      # blank lines before the next key or shot stay where they are
                j -= 1
            return j
        if fi is not None:
            L[fi:field_end(fi)] = [new] if new else []
        elif new:
            ai = next((i for i in range(start, end) if re.match(rf"^  {after}:", L[i])), start)
            # past the field's own continuation lines (Dec 7: S09's decision landed inside a two-line note)
            L.insert(field_end(ai) if ai != start else ai + 1, new)
        try:
            yaml.safe_load("\n".join(L))
        except yaml.YAMLError:
            return False        # never write a shots.yaml Studio cannot read back
        atomic_write(f, "\n".join(L), recover=True)
    return True


def shot_refs_set(pid, body):
    """Attach or detach a reference (an approved master) on one shot: shots.yaml `refs:`, as 'id: what it must match'.
    body: shot, add (master id), note (optional), remove (master id). Only approved masters can be attached."""
    d = os.path.join(lgc.PROJ, pid)
    sid = body.get("shot")
    row = next((x for x in lgc.load(pid)[2] if x.get("id") == sid), None)
    if not row:
        return {"ok": False, "msg": f"no shot {sid}"}
    refs = [str(x) for x in (row.get("refs") or [])]
    p = lgc.yload(os.path.join(d, "project.yaml")) or {}
    ms = {str(m.get("id")): m for m in p.get("masters") or [] if isinstance(m, dict)}
    if body.get("remove"):
        gone = str(body["remove"])
        refs = [x for x in refs if x.partition(":")[0].strip() != gone]
        msg = f"{gone} taken off {sid}"
    elif body.get("add"):
        mid = str(body["add"])
        m = ms.get(mid)
        if not m:
            return {"ok": False, "msg": f"no reference called {mid}"}
        if m.get("approved") is not True:
            return {"ok": False, "msg": f"{mid} is not approved yet. Approve it on the References tab first."}
        if any(x.partition(":")[0].strip() == mid for x in refs):
            return {"ok": True, "msg": f"{mid} is already on {sid}", **shot_refs_state(pid, sid)}
        note = " ".join(str(body.get("note") or "").split())
        refs.append(f"{mid}: {note}" if note else mid)
        msg = f"{mid} added to {sid}"
    else:
        return {"ok": False, "msg": "nothing to change"}
    if not set_shot_field(pid, sid, "refs", refs or None, after="set"):
        return {"ok": False, "msg": "Studio could not save this change to the shot"}
    return {"ok": True, "msg": msg, **shot_refs_state(pid, sid)}


def shot_refs_state(pid, sid):
    return {"shot": sid}


def set_look(pid, body):
    """mode project: rewrite prompts.yaml video_suffix (every shot that uses the project look).
       mode shot: this shot gets its own look (video_look). mode none: no look line for this shot. mode default: back to the project look."""
    d = os.path.join(lgc.PROJ, pid)
    mode, text = body.get("mode"), " ".join((body.get("text") or "").split())
    if mode == "project":
        f = os.path.join(d, "prompts.yaml")
        with LOCK:
            t = open(f, encoding="utf-8").read() if os.path.exists(f) else ""
            L = t.split("\n")
            i = next((k for k, l in enumerate(L) if l.startswith("video_suffix:")), None)
            import textwrap
            block = ["video_suffix: >-   # edited in Studio " + datetime.date.today().isoformat()] + ["  " + w for w in textwrap.wrap(text, 110)]
            if i is None:
                L += block
            else:
                j = i + 1
                while j < len(L) and (L[j].startswith(" ") or (L[j].strip() == "" and j + 1 < len(L) and L[j + 1].startswith(" "))):
                    j += 1
                L[i:j] = block
            open(f, "w", encoding="utf-8").write("\n".join(L))
    elif mode in ("shot", "none", "default"):
        set_shot_field(pid, body["shot"], "video_look", None if mode == "default" else ("" if mode == "none" else text), after="motion_prompt")
    else:
        return {"ok": False, "msg": f"unknown mode {mode}"}
    return {"ok": True, **(vprompt(pid, body["shot"]) if body.get("shot") else {})}


def remove_shot(pid, sid):
    """Takes one shot out of shots.yaml (and out of the sequence lists in project.yaml). The removed entry is appended to
    removed_shots.yaml so it can be pasted back. Clips and stills already made stay on disk. Refuses a shot with a kept clip or frame."""
    d = os.path.join(lgc.PROJ, pid)
    f = os.path.join(d, "shots.yaml")
    shot = next((x for x in lgc.load(pid)[2] if x.get("id") == sid), None)
    if not shot:
        return {"ok": False, "msg": f"no shot {sid}"}
    if shot.get("keeper_clip") or shot.get("keeper_still"):
        return {"ok": False, "msg": f"{sid} has a kept clip or frame. Undo the keep first, then remove it."}
    with LOCK:
        L = open(f, encoding="utf-8").read().split("\n")
        start = next((i for i, l in enumerate(L) if re.match(rf"^- id: {re.escape(sid)}\s*$", l)), None)
        if start is None:
            return {"ok": False, "msg": f"no shot {sid} in shots.yaml"}
        end = next((i for i in range(start + 1, len(L)) if L[i].startswith("- ") or (L[i] and not L[i].startswith(" "))), len(L))
        block = L[start:end]
        while block and not block[-1].strip():
            block.pop()
        with open(os.path.join(d, "removed_shots.yaml"), "a", encoding="utf-8") as g:
            g.write(f"# removed in Studio {datetime.datetime.now().isoformat(timespec='seconds')}\n" + "\n".join(block) + "\n")
        del L[start:end]
        if not any(l.startswith("- id:") for l in L):
            L = [("shots: []" if re.match(r"^shots:\s*$", l) else l) for l in L]
        open(f, "w", encoding="utf-8").write("\n".join(L))
        pf = os.path.join(d, "project.yaml")
        t = open(pf, encoding="utf-8").read()

        def drop(m):
            ids = [x.strip() for x in m.group(2).split(",") if x.strip() and x.strip() != sid]
            return m.group(1) + "[" + ", ".join(ids) + "]"
        t2 = re.sub(r"(^\s+shots:\s*)\[([^\]]*)\]", drop, t, flags=re.M)
        if t2 != t:
            open(pf, "w", encoding="utf-8").write(t2)
    try:
        lgc.load(pid)
    except Exception as e:
        return {"ok": False, "msg": f"removed {sid}, but the shot list no longer reads cleanly: {e}"}
    return {"ok": True, "msg": f"Removed {sid}. Its text is kept in removed_shots.yaml."}


def set_motion_prompt(pid, sid, text):
    """Saves the 'what happens' part of a shot's video prompt as shots.yaml motion_prompt, editing only that shot's
    lines so comments and the rest of the file stay as they are. Empty text clears it (falls back to subject_action)."""
    d = os.path.join(lgc.PROJ, pid)
    f = os.path.join(d, "shots.yaml")
    text = " ".join((text or "").split())
    with LOCK:
        L = open(f, encoding="utf-8").read().split("\n")
        start = next((i for i, l in enumerate(L) if re.match(rf"^- id: {re.escape(sid)}\s*$", l)), None)
        if start is None:
            return {"ok": False, "msg": f"no shot {sid} in shots.yaml"}
        end = next((i for i in range(start + 1, len(L)) if L[i].startswith("- ") or (L[i] and not L[i].startswith(" "))), len(L))
        new = f"  motion_prompt: {json.dumps(text, ensure_ascii=False)}   # edited in Studio {datetime.date.today().isoformat()}"
        mi = next((i for i in range(start, end) if re.match(r"^  motion_prompt:", L[i])), None)
        if mi is not None:
            j = mi + 1
            while j < end and (L[j].startswith("    ") or L[j].strip() == "" and j + 1 < end and L[j + 1].startswith("    ")):
                j += 1          # drop continuation lines of a multi-line old value
            L[mi:j] = [new]
        else:
            ai = next((i for i in range(start, end) if re.match(r"^  subject_action:", L[i])), start)
            L.insert(ai + 1, new)
        open(f, "w", encoding="utf-8").write("\n".join(L))
    shot = next((x for x in lgc.load(pid)[2] if x["id"] == sid), {})
    if (shot.get("motion_prompt") or "") != text:
        return {"ok": False, "msg": "saved, but shots.yaml didn't read back the same; check the file"}
    return {"ok": True, **lgc.video_prompt(d, shot)}


WRITERS = {"motion": lambda pid, sid, text: set_motion_prompt(pid, sid, text),
           "field": lambda pid, sid, field, value, after="subject_action": set_shot_field(pid, sid, field, value, after),
           "lock": LOCK}


# ---------------------------------------------------------------- TikTok: send a finished cut to your TikTok drafts (Upload mode)
# You finish it in the TikTok app (inbox notification): sound, caption, disclosure, post. Nothing is ever posted from here.
TT_SCOPES = "user.info.basic,video.upload"
TT_PENDING = {}            # state -> code_verifier (one sign-in at a time)
PORT = [8777]
APPROVAL_ROUTES = ("/api/review", "/api/beat_review", "/api/lockcut", "/api/edit/approve", "/api/edit/fit", "/api/edit/note", "/api/story-concepts/decide", "/api/debrief/decide", "/api/moments/decide", "/api/kept-still/decide")   # record who approved (bin/approvals.py)


def _tt_redirect():
    return f"http://127.0.0.1:{PORT[0]}/tiktok/callback/"


def _tt_token_file():
    return os.path.join(lgc.ROOT, ".tiktok_token.json")


def _tt_curl(args, timeout=300):
    r = subprocess.run(["curl", "-s", "-m", str(timeout)] + args, capture_output=True, text=True)
    try:
        return json.loads(r.stdout or "{}")
    except ValueError:
        return {"error": {"message": (r.stdout or r.stderr)[:300]}}


def _tt_keys():
    e = lgc.env()
    return e.get("TIKTOK_CLIENT_KEY"), e.get("TIKTOK_CLIENT_SECRET")


def tt_set_keys(body):
    """Stores the TikTok app's client key/secret in pipeline/.env (never shown again, never sent anywhere but TikTok)."""
    k, sec = (body.get("client_key") or "").strip(), (body.get("client_secret") or "").strip()
    if not k or not sec:
        return {"ok": False, "msg": "Both the client key and the client secret are needed."}
    f = os.path.join(lgc.ROOT, ".env")
    lines = [l for l in (open(f, encoding="utf-8").read().splitlines() if os.path.exists(f) else [])
             if not l.startswith(("TIKTOK_CLIENT_KEY=", "TIKTOK_CLIENT_SECRET="))]
    lines += [f"TIKTOK_CLIENT_KEY={k}", f"TIKTOK_CLIENT_SECRET={sec}"]
    open(f, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    os.chmod(f, 0o600)
    return {"ok": True}


def tt_status():
    k, sec = _tt_keys()
    tok = json.load(open(_tt_token_file(), encoding="utf-8")) if os.path.exists(_tt_token_file()) else None
    ok = bool(tok and time.time() < tok.get("obtained", 0) + tok.get("refresh_expires_in", 0))
    return {"keys": bool(k and sec), "connected": ok, "redirect_uri": _tt_redirect(), "scopes": TT_SCOPES,
            "open_id": (tok or {}).get("open_id") if ok else None}


def tt_login_url():
    import hashlib as _h, secrets as _s
    k, _ = _tt_keys()
    if not k:
        return None
    verifier = _s.token_urlsafe(48)[:64]
    state = _s.token_hex(8)
    TT_PENDING.clear()
    TT_PENDING[state] = verifier
    q = urllib.parse.urlencode({"client_key": k, "response_type": "code", "scope": TT_SCOPES, "redirect_uri": _tt_redirect(),
                                "state": state, "code_challenge": _h.sha256(verifier.encode()).hexdigest(), "code_challenge_method": "S256"})
    return "https://www.tiktok.com/v2/auth/authorize/?" + q


def _tt_save(js):
    if not js.get("access_token"):
        return False
    js["obtained"] = time.time()
    f = _tt_token_file()
    open(f, "w", encoding="utf-8").write(json.dumps(js))
    os.chmod(f, 0o600)
    return True


def tt_callback(q):
    if q.get("error"):
        return f"TikTok sign-in failed: {q.get('error_description') or q.get('error')}"
    verifier = TT_PENDING.pop(q.get("state", ""), None)
    if not verifier:
        return "This sign-in link expired or didn't come from Studio. Start again from Studio."
    k, sec = _tt_keys()
    js = _tt_curl(["-X", "POST", "https://open.tiktokapis.com/v2/oauth/token/", "-H", "Content-Type: application/x-www-form-urlencoded",
                   "--data-urlencode", f"client_key={k}", "--data-urlencode", f"client_secret={sec}", "--data-urlencode", f"code={q.get('code', '')}",
                   "--data-urlencode", "grant_type=authorization_code", "--data-urlencode", f"redirect_uri={_tt_redirect()}",
                   "--data-urlencode", f"code_verifier={verifier}"], 60)
    return "Connected to TikTok. You can close this tab and go back to Studio." if _tt_save(js) else \
        f"TikTok didn't return a token: {js.get('error_description') or js.get('error') or js}"


def _tt_access():
    f = _tt_token_file()
    if not os.path.exists(f):
        return None
    tok = json.load(open(f, encoding="utf-8"))
    if time.time() < tok["obtained"] + tok.get("expires_in", 0) - 120:
        return tok["access_token"]
    k, sec = _tt_keys()
    js = _tt_curl(["-X", "POST", "https://open.tiktokapis.com/v2/oauth/token/", "-H", "Content-Type: application/x-www-form-urlencoded",
                   "--data-urlencode", f"client_key={k}", "--data-urlencode", f"client_secret={sec}",
                   "--data-urlencode", "grant_type=refresh_token", "--data-urlencode", f"refresh_token={tok.get('refresh_token', '')}"], 60)
    return js["access_token"] if _tt_save(js) else None


def tt_send(pid, body):
    """Uploads a saved cut to the creator's TikTok inbox as a draft (Content Posting API, Upload mode)."""
    f = body.get("file")
    if not f or not allowed_path(pid, f):
        return {"ok": False, "msg": "file not found"}
    if not _tt_access():
        return {"ok": False, "msg": "Connect TikTok first."}

    def go():
        tok = _tt_access()
        size = os.path.getsize(f)
        MB = 1024 * 1024
        if size <= 64 * MB:
            chunk, count = size, 1
        else:                                  # 10 MB chunks; the last one takes the remainder (TikTok allows up to 128 MB for it)
            chunk = 10 * MB
            count = size // chunk
        js = _tt_curl(["-X", "POST", "https://open.tiktokapis.com/v2/post/publish/inbox/video/init/",
                       "-H", f"Authorization: Bearer {tok}", "-H", "Content-Type: application/json; charset=UTF-8",
                       "-d", json.dumps({"source_info": {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": chunk, "total_chunk_count": count}})], 60)
        d_ = js.get("data") or {}
        if not d_.get("upload_url"):
            return False, f"TikTok refused the upload: {(js.get('error') or {}).get('message') or js}"
        import tempfile
        with open(f, "rb") as src:
            for i in range(count):
                a_ = i * chunk
                b_ = size - 1 if i == count - 1 else a_ + chunk - 1
                src.seek(a_)
                part = tempfile.NamedTemporaryFile(delete=False, suffix=".part")
                part.write(src.read(b_ - a_ + 1)); part.close()
                r = subprocess.run(["curl", "-s", "-m", "600", "-o", "/dev/null", "-w", "%{http_code}", "-X", "PUT", d_["upload_url"],
                                    "-H", f"Content-Range: bytes {a_}-{b_}/{size}", "-H", "Content-Type: video/mp4",
                                    "--data-binary", "@" + part.name], capture_output=True, text=True)
                os.unlink(part.name)
                if r.stdout.strip() not in ("200", "201", "206"):
                    return False, f"Upload of part {i + 1}/{count} failed (HTTP {r.stdout.strip()})"
        st = ""
        for _ in range(20):
            time.sleep(3)
            sj = _tt_curl(["-X", "POST", "https://open.tiktokapis.com/v2/post/publish/status/fetch/",
                           "-H", f"Authorization: Bearer {tok}", "-H", "Content-Type: application/json; charset=UTF-8",
                           "-d", json.dumps({"publish_id": d_["publish_id"]})], 30)
            st = (sj.get("data") or {}).get("status") or ""
            if st in ("SEND_TO_USER_INBOX", "PUBLISH_COMPLETE") or "FAIL" in st:
                break
        okk = st in ("SEND_TO_USER_INBOX", "PUBLISH_COMPLETE")
        return okk, ("In your TikTok inbox: open TikTok, tap the notification, add the sound and caption, post."
                      if okk else f"TikTok status: {st or 'no answer yet'} (publish id {d_['publish_id']})")
    _task(pid, "tiktok", "tiktok", f"send {os.path.basename(f)} to TikTok drafts", 0, go)
    return {"ok": True, "msg": "Sending to your TikTok drafts. You'll get a notification in the TikTok app when it's there."}


def save_inbox(pid, name, data):
    d, p, shots, edit, takes, media = lgc.load(pid)
    inbox = os.path.join(media, "inbox")
    os.makedirs(inbox, exist_ok=True)
    base = re.sub(r"[^\w.\-]+", "_", os.path.basename(name)) or "image.png"
    if not base.lower().endswith(IMG + autoedit.VIDEO):         # videos too since the auto-edit inbox (R16, Nov 30)
        base += ".png"
    out, n = os.path.join(inbox, base), 1
    while os.path.exists(out):
        stem, ext = os.path.splitext(base)
        out = os.path.join(inbox, f"{stem}_{n}{ext}")
        n += 1
    open(out, "wb").write(data)
    return {"ok": True, "file": os.path.basename(out)}


def fingerprint(pid):
    """Changes whenever any project file or media folder changes (CLI or another chat), so the app refreshes itself."""
    d, p, *_ = lgc.load(pid)
    h = hashlib.md5()
    sroot = os.path.join(d, "scenes")
    sdirs = [os.path.join(sroot, x) for x in os.listdir(sroot)] if os.path.isdir(sroot) else []
    for root in [d, os.path.join(d, "source"), p.get("_media"), p.get("_vroot"), p.get("_stills_v"), p.get("_clips"), os.path.join(p.get("_media") or d, "stills"),
                 os.path.join(p.get("_media") or d, "inbox"), sroot] + sdirs:
        if root and os.path.isdir(root):
            for f in sorted(os.listdir(root)):
                if f.startswith("."):              # .thumbs, .jobs.lock, .DS_Store: Studio's own caches and locks must not reload the page (2026-11-29)
                    continue
                if root == d and f == "room":      # Room chat files have their own poll; a new bubble must not reload the page
                    continue
                if root == d and f == "jobs.jsonl":   # poll notes are written there; only a job's state reloads the page
                    try:
                        h.update(("jobs" + "|".join(f"{j.get('pid')}:{j.get('state')}" for j in __import__("videogen").read_jobs(d))).encode())
                    except Exception:
                        pass
                    continue
                try:
                    h.update(f"{f}{os.path.getmtime(os.path.join(root, f))}".encode())
                except OSError:
                    pass
    return h.hexdigest()


def allowed_path(pid, path, loaded=None):
    if not room.ROOM_ID.fullmatch(str(pid)) or not path:
        return False
    d, p, *_ = loaded or lgc.load(pid)
    rp = os.path.realpath(path)
    if any(x.startswith(".") or x == "_to_delete" for x in rp.split(os.sep)) or not os.path.isfile(rp):
        return False
    root = os.path.realpath(d)
    if os.path.dirname(root) != os.path.realpath(lgc.PROJ):
        return False
    rel = os.path.relpath(rp, root)
    ext = os.path.splitext(rp)[1].lower()
    if rel.startswith("room/attachments/"):
        return ext in room.ATT_EXT and not re.search(r"token|secret|credential", os.path.basename(rp), re.I)
    if rel.startswith("source/") and os.path.splitext(rel)[0] in ("source/script", "source/shotlist"):
        return ext in SCRIPT_EXT
    if ext == ".html":
        return bool(re.fullmatch(r"structure/scene-sheet-[^/]+\.html|scenes/[^/]+/sheet\.html", rel))
    if ext not in IMG + autoedit.VIDEO + autoedit.AUDIO + (".gif",):
        return False
    if rp.startswith(root + os.sep) or (p.get("_media") and rp.startswith(os.path.realpath(p["_media"]) + os.sep)):
        return True
    return ext in IMG and any(os.path.realpath(ref) == rp for m in p.get("masters") or []
                              if isinstance(m, dict) for ref in [_abs(d, p, p["_media"], m.get("file"))] if ref)


def thumb(pid, path, w, loaded=None):
    """Thumbnail file for a still, made once per picture and width (perf pass 2026-11-29): the cache key is the
    picture's sha1 (worked out once per path, size, mtime, ctime and inode), so a date change keeps the thumbnail and a
    new picture under the same name gets a new one. A thumbnail made under the old key (path + date) is reused."""
    d, p, *_ = loaded or lgc.load(pid)
    cache = os.path.join(p.get("_media") or d, ".thumbs")
    os.makedirs(cache, exist_ok=True)
    key = hashlib.md5(f"{lgc._sha1(path)}:{w}".encode()).hexdigest() + ".jpg"
    out = os.path.join(cache, key)
    if not os.path.exists(out):
        old = os.path.join(cache, hashlib.md5(f"{path}{os.path.getmtime(path)}{w}".encode()).hexdigest() + ".jpg")
        tmp = out + f".{os.getpid()}.{threading.get_ident()}.tmp"
        if os.path.exists(old):
            shutil.copyfile(old, tmp)
        else:
            from PIL import Image
            im = Image.open(path)
            im.thumbnail((w, w * 2))
            im.convert("RGB").save(tmp, "JPEG", quality=82)
        os.replace(tmp, out)               # never serve a half-written file to a second tab
    return out


# ---------------------------------------------------------------- server
class H(BaseHTTPRequestHandler):
    pid = None  # startup default for clients that omit project

    def _select_project(self, query):
        if "project" not in query:
            return True
        project = query["project"]
        directory = os.path.realpath(os.path.join(lgc.PROJ, project))
        if (not room.ROOM_ID.fullmatch(project)
                or os.path.dirname(directory) != os.path.realpath(lgc.PROJ)
                or not os.path.isfile(os.path.join(directory, "project.yaml"))):
            self._send(404, {"ok": False, "error": "unknown project", "msg": "Unknown project."})
            return False
        self.pid = project
        return True

    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False, default=str).encode()
        elif isinstance(body, str):
            body = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _file(self, path, ctype=None, download=False, checked=False, etag=None):
        if not checked and not allowed_path(self.pid, path):
            return self._send(404, {"error": "not found"})
        import mimetypes
        ctype = ctype or mimetypes.guess_type(path)[0] or "application/octet-stream"
        size = os.path.getsize(path)
        rng = self.headers.get("Range")
        with open(path, "rb") as fh:
            if rng and (m := re.match(r"bytes=(\d*)-(\d*)", rng)):
                a = int(m.group(1) or 0)
                b = int(m.group(2)) if m.group(2) else size - 1
                fh.seek(a)
                data = fh.read(b - a + 1)
                self.send_response(206)
                self.send_header("Content-Range", f"bytes {a}-{b}/{size}")
            else:
                data = fh.read()
                self.send_response(200)
        self.send_header("Content-Type", ctype)
        if etag:                                       # thumbnails: the browser keeps them and asks "still this one?" (304)
            self.send_header("ETag", etag)
            self.send_header("Cache-Control", "no-cache")
        if download:                                   # ?dl=1: save to Downloads instead of playing in the page
            self.send_header("Content-Disposition", f'attachment; filename="{os.path.basename(path)}"')
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query, keep_blank_values=True).items()}
        if u.path == "/api/moments":
            return self._send(200, moments_state(q))
        if u.path in ("/demand-research", "/api/demand-research"):
            try:
                if u.path == "/demand-research":
                    return self._send(200, Path(HERE, "demand.html").read_text(encoding="utf-8"), "text/html; charset=utf-8")
                return self._send(200, demand_workspace.state(lgc.ROOT, q.get("study"), load_ideas(), lgc.env().get("APIFY_TOKEN")))
            except ValueError as exc:
                return self._send(400, {"ok": False, "msg": str(exc)})
        if u.path.startswith(("/api/room", "/api/team")):     # rooms are named in the request (?room=); H.pid is never changed here
            try:
                return self._send(*room.handle_get(u.path, q))
            except Exception as e:
                return self._send(500, {"ok": False, "error": f"{type(e).__name__}: {e}"})
        if not self._select_project(q):
            return
        try:
            if u.path == "/":
                return self._send(200, page(), "text/html; charset=utf-8")
            if u.path == "/api/state":
                return self._send(200, state(self.pid))
            if u.path == "/api/shot":
                return self._send(200, shot_detail(self.pid, q["id"]))
            if u.path == "/api/vprompt":
                return self._send(200, vprompt(self.pid, q["id"]))
            if u.path == "/api/tiktok":
                return self._send(200, tt_status())
            if u.path == "/tiktok/login":
                url = tt_login_url()
                if not url:
                    return self._send(200, "<p style='font:16px sans-serif;padding:24px'>Add the TikTok app keys in Studio first.</p>", "text/html; charset=utf-8")
                self.send_response(302); self.send_header("Location", url); self.end_headers(); return
            if u.path.startswith("/tiktok/callback"):
                msg = tt_callback(q)
                return self._send(200, f"<p style='font:16px sans-serif;padding:24px'>{msg}</p>", "text/html; charset=utf-8")
            if u.path == "/api/jobs":
                return self._send(200, jobs(self.pid))
            if u.path == "/api/capabilities":
                return self._send(200, {"capabilities": capability_tasks.catalog(), "events": capability_tasks.events(self.pid)})
            if u.path == "/api/capability/task":
                task = capability_tasks.load_task(self.pid, q.get("task"))
                artifact = None
                ref = task.get("artifact") or {}
                if ref.get("path"):
                    path = os.path.join(lgc.PROJ, self.pid, ref["path"])
                    task_root = os.path.realpath(os.path.join(lgc.PROJ, self.pid, "tasks"))
                    if os.path.realpath(path).startswith(task_root + os.sep) and os.path.isfile(path):
                        with open(path, encoding="utf-8") as fh:
                            artifact = yaml.safe_load(fh) or {}
                if artifact and task.get("capability") == "study_craft_reference":   # AGE-418: her picks lie beside the study
                    artifact = reference_study.overlay(os.path.join(lgc.PROJ, self.pid), task, artifact)
                if artifact and task.get("capability") == "staging":      # Grace's per-scene decisions lie beside the staged file
                    import staging_step
                    artifact = staging_step.overlay(os.path.join(lgc.PROJ, self.pid), task, artifact)
                check = None
                if task.get("capability") == "write_group_prompt" and artifact:
                    check = capability_runner.prompt_problems(artifact.get("prompt"), capability_runner.PROMPT_LIMITS.get(str(task.get("model") or ""))) \
                        + capability_runner.group_look_problems(os.path.join(lgc.PROJ, self.pid), (task.get("inputs") or {}).get("group") or {}, artifact.get("prompt"))
                return self._send(200, {"task": task, "artifact": artifact, "prompt_check": check})
            if u.path == "/api/learning/promotion":
                return self._send(200, capability_runner.learning_promotion(self.pid, q.get("task"), apply=False))
            if u.path == "/api/edit/learning":
                return self._send(200, edit_learning.learned(q.get("style")))
            if u.path == "/api/edit/lock-card":
                return self._send(200, cut_verdict_card(self.pid, q.get("file")))
            if u.path == "/api/edit/state":
                return self._send(200, edit_state(self.pid))
            if u.path == "/api/edit/inbox":
                return self._send(200, {"ok": True, "files": autoedit.inbox_list(self.pid)})
            if u.path == "/api/upcoming":
                return self._send(200, upcoming())
            if u.path == "/api/audience/status":
                return self._send(200, audience_endpoint("status", q))
            if u.path == "/api/idea":
                return self._send(200, idea_doc(q.get("path")))
            if u.path == "/api/fp":
                return self._send(200, {"fp": fingerprint(self.pid), "pid": os.getpid(), "stale": code_sig() > START_SIG})
            if u.path == "/api/kept-still":
                if not allowed_path(self.pid, q.get("path") or ""):
                    return self._send(200, {"ok": False, "msg": "That file is not a still of this project."})
                return self._send(200, still_keeps.look(self.pid, q["path"]))
            if u.path == "/file":
                return self._file(q["path"], download=q.get("dl") == "1")
            if u.path == "/thumb":
                pth = q["path"]
                L = lgc.load(self.pid)                 # once per thumbnail (was twice, plus once more in _file)
                if not allowed_path(self.pid, pth, L):
                    return self._send(404, {"error": "not found"})
                out = thumb(self.pid, pth, int(q.get("w", 480)), L)
                etag = '"' + os.path.basename(out)[:-4] + '"'
                if self.headers.get("If-None-Match") == etag:
                    self.send_response(304)
                    self.send_header("ETag", etag)
                    self.send_header("Cache-Control", "no-cache")
                    self.end_headers()
                    return
                return self._file(out, "image/jpeg", checked=True, etag=etag)
        except Exception as e:
            return self._send(500, {"error": f"{type(e).__name__}: {e}"})
        self._send(404, {"error": "not found"})

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query, keep_blank_values=True).items()}
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n) if n else b""
        if not room.origin_ok(self.headers.get("Origin"), PORT[0]):      # a page on another site must not drive Studio
            return self._send(403, {"ok": False, "msg": "refused: this request came from another site"})
        if u.path == "/api/demand-research":
            if len(raw) > 32768 or self.headers.get_content_type() != "application/json":
                return self._send(400, {"ok": False, "msg": "Send a JSON research request."})
            try:
                body = json.loads(raw)
                if not isinstance(body, dict):
                    raise ValueError("Send a research request object.")
                if body.get("op") == "save_idea":
                    return self._send(200, demand_workspace.save_idea(lgc.ROOT, body, idea_edit))
                return self._send(200, demand_workspace.action(lgc.ROOT, body, load_ideas(), lgc.env().get("APIFY_TOKEN")))
            except (ValueError, TypeError) as exc:
                return self._send(400, {"ok": False, "msg": str(exc)})
            except OSError:
                return self._send(500, {"ok": False, "msg": "Studio could not save this research change. Try again."})
        if u.path == "/api/tab-open":   # AGE-407: which tabs Grace opens, so later priorities come from real use (local only)
            tab_ = re.sub(r"[^a-z_-]", "", str(q.get("tab") or "").lower())[:20]
            if tab_:
                append_jsonl(os.path.join(lgc.ROOT, "usage", "tabs.jsonl"),
                             {"at": datetime.datetime.now().isoformat(timespec="seconds"), "tab": tab_, "project": str(q.get("project") or "")[:60]})
            return self._send(200, {"ok": True})
        if u.path == "/api/scene/prop-reference" and not q.get("project"):
            return self._send(400, {"ok": False, "msg": "Choose a project before changing a prop reference."})
        if u.path in ("/api/estimate", "/api/spend") and not q.get("project"):
            return self._send(400, {"ok": False, "msg": "Choose a project before checking or confirming a cost."})
        if not self._select_project(q):
            return
        try:
            if u.path in roomapply.ROUTES:       # Room cards (2026-11-28): need the drawer's write paths, so handled here
                return self._send(*roomapply.handle_post(u.path, self.headers, raw, WRITERS))
            if u.path.startswith(("/api/room", "/api/team")):
                return self._send(*room.handle_post(u.path, q, self.headers, raw))
            if u.path == "/api/coldread":   # AGE-401: a fresh viewer reads the take with no plan; a second agent compares with the intent
                body = json.loads(raw or b"{}")
                take = os.path.basename(str(body.get("take") or ""))
                d_ = os.path.join(lgc.PROJ, self.pid)
                clip = os.path.join(lgc.load(self.pid)[1].get("_clips") or os.path.join(d_, "media", "clips"), take)
                if not take or not os.path.isfile(clip):
                    return self._send(400, {"ok": False, "msg": "Choose a take to read."})
                def go_cold_read():
                    import cold_read
                    intent = cold_read.intent_for(d_, str(body.get("group") or ""))
                    out = os.path.join(d_, "checks", f"cold-read-{os.path.splitext(take)[0]}-{datetime.datetime.now():%Y%m%d-%H%M%S}")
                    sheets, _ = cold_read.frame_sheets(clip, out)
                    if not sheets:
                        return False, "Could not read frames from the take."
                    res = cold_read.run(take, intent, sheets=sheets, out_dir=out)
                    if res.get("status") != "ok":
                        return False, f"Cold read stopped at {res.get('step')}: {res.get('error')}"
                    verdict = {"reads_as_meant": "reads as meant", "gaps_fixable_downstream": "gaps a new take or cut can fix",
                               "back_to_story": "back to the story: the outline needs the fix"}.get((res.get("meaning_gap") or {}).get("verdict"), "no intent to compare")
                    return True, f"Cold read of {take}: {verdict}. Report: {os.path.relpath(os.path.join(out, 'report.md'), d_)}"
                t = _task(self.pid, str(body.get("group") or ""), "coldread", f"cold read of {take}", 0, go_cold_read)
                return self._send(200, {"ok": True, "task": t["id"], "msg": "A fresh viewer is watching the take. The result appears in Jobs."})
            if u.path == "/api/inbox":
                return self._send(200, save_inbox(self.pid, q.get("name", "image.png"), raw))
            if u.path == "/api/song" and q.get("name"):
                return self._send(200, song_upload(self.pid, q["name"], raw))
            if u.path == "/api/ref":
                return self._send(200, add_ref(self.pid, q, raw))
            if u.path == "/api/reference-study":
                video = reference_study.save_upload(self.pid, q.get("name"), raw)
                note = str(q.get("why") or "")[:4000]
                def go_reference_study():
                    result = reference_study.run(self.pid, video, note)
                    return result.get("status") == "needs_approval", result.get("detail") or result.get("status")
                task = _task(self.pid, "reference", "capability", f"study reference {os.path.basename(video)}", 0, go_reference_study)
                return self._send(200, {"ok": True, "task": task["id"], "msg": "Studio is studying the reference. The result will wait for review in Jobs."})
            if u.path == "/api/decide":
                return self._send(200, decide_shot(self.pid, json.loads(raw or b"{}")))
            if u.path == "/api/charrefs":
                return self._send(200, charrefs(self.pid, json.loads(raw or b"{}")))
            if u.path == "/api/refedit":
                return self._send(200, edit_ref(self.pid, json.loads(raw or b"{}")))
            if u.path == "/api/storyidea":
                return self._send(200, save_story_idea(self.pid, json.loads(raw or b"{}")))
            if u.path == "/api/scene":
                return self._send(200, import_scene(self.pid, q.get("name", ""), raw))
            if u.path == "/api/scene/master":
                return self._send(200, scene_master(self.pid, json.loads(raw or b"{}")))
            if u.path == "/api/scene/approve":
                return self._send(200, scene_approve(self.pid, json.loads(raw or b"{}")))
            if u.path == "/api/scene/prop-reference":
                return self._send(200, edit_prop_reference(self.pid, json.loads(raw or b"{}")))
            if u.path == "/api/scene/sheets":
                return self._send(200, rebuild_scene_sheets(self.pid))
            if u.path == "/api/scene/rooms":
                return self._send(200, edit_room_plan(self.pid, json.loads(raw or b"{}")))
            if u.path == "/api/scene/room-plate":
                return self._send(200, edit_room_plan(self.pid, {**q, "action": "upload_plate"}, raw))
            if u.path == "/api/shotlist":
                return self._send(200, save_shotlist(self.pid, q.get("name", ""), raw))
            if u.path == "/api/beatsrequest":
                return self._send(200, beats_request(self.pid))
            if u.path == "/api/shotsrequest":
                return self._send(200, shots_request(self.pid, json.loads(raw or b"{}")))
            if u.path == "/api/script":
                return self._send(200, save_script(self.pid, q.get("name", ""), raw))
            body = json.loads(raw or b"{}")
            if isinstance(body, dict):      # Dec 9: who is asking, set by the server, never taken from the request
                body.pop("_actor", None)
                if u.path in APPROVAL_ROUTES:
                    body["_actor"] = approvals.actor(self.headers, PORT[0])
            if u.path == "/api/review":
                return self._send(200, review(self.pid, body))
            if u.path == "/api/video_seed":
                return self._send(200, set_video_seed(self.pid, body.get("seed")))
            if u.path == "/api/shot_refs":
                return self._send(200, shot_refs_set(self.pid, body))
            if u.path == "/api/shot_remove":
                return self._send(200, remove_shot(self.pid, body["shot"]))
            if u.path == "/api/prompt":
                return self._send(200, bridge_prompt(self.pid, body["key"]))
            if u.path == "/api/ingest":
                return self._send(200, ingest(self.pid, body.get("key"), by_name=body.get("by_name", True)))
            if u.path == "/api/format":
                return self._send(200, set_format(self.pid, body["format"]))
            if u.path == "/api/modules":
                return self._send(200, set_modules(self.pid, [str(x) for x in body.get("modules") or []]))
            if u.path == "/api/outline-review":
                return self._send(200, queue_outline_review(self.pid, json.loads(raw or b"{}")))
            if u.path == "/api/storycheck":
                return self._send(200, storycheck_packet(self.pid))
            if u.path == "/api/beat":
                return self._send(200, beat_set(self.pid, body))
            if u.path == "/api/beat_review":
                return self._send(200, beat_review(self.pid, body))
            if u.path == "/api/retention/import":      # AGE-461 item 8: paste the post's TikTok retention table
                import retention
                try:
                    rec = retention.import_curve(lgc.load(self.pid)[0], str(body.get("text") or ""), "pasted in Studio")
                except ValueError as exc:
                    return self._send(200, {"ok": False, "msg": str(exc)})
                return self._send(200, {"ok": True, "drops": rec["drops"], "msg": f"{len(rec['points'])} points saved; {len(rec['drops'])} drops lined up in release/post-log-retention.md"})
            if u.path == "/api/tiktok/keys":
                return self._send(200, tt_set_keys(body))
            if u.path == "/api/tiktok/send":
                return self._send(200, tt_send(self.pid, body))
            if u.path == "/api/intent":
                return self._send(200, set_intent(self.pid, body))
            if u.path == "/api/devstep":
                return self._send(200, set_devstep(self.pid, body))
            if u.path == "/api/devrequest":
                return self._send(200, dev_request(self.pid, body))
            if u.path == "/api/question":
                return self._send(200, answer_question(self.pid, body))
            if u.path == "/api/pitchrequest":
                return self._send(200, pitch_request(body))
            if u.path == "/api/skin":
                return self._send(200, set_skin(body))
            if u.path == "/api/ideas":
                return self._send(200, idea_edit(body))
            if u.path.startswith("/api/audience/"):
                trusted = {f"http://127.0.0.1:{PORT[0]}", f"http://localhost:{PORT[0]}"}
                if self.headers.get("Origin") not in trusted:
                    return self._send(403, {"ok": False, "msg": "Open Studio in your browser to use Audience Check."})
                action = u.path.rsplit("/", 1)[-1]
                if action == "project-test":
                    return self._send(200, project_audience_test(self.pid, body))
                if action == "key":
                    with LOCK:
                        return self._send(200, audience.save_key(lgc.ROOT, body.get("token")))
                return self._send(200, audience_endpoint(action, body))
            if u.path == "/api/newproject":
                return self._send(200, new_project(body))
            if u.path == "/api/gate":
                return self._send(200, set_gate(self.pid, body))
            if u.path == "/api/bible/review":
                return self._send(200, set_bible_review(self.pid, body))
            if u.path == "/api/edit/nudge":
                return self._send(200, nudge_technique(self.pid, body))
            if u.path == "/api/edit/open-render":
                return self._send(200, open_render_review(self.pid, body))
            if u.path == "/api/lockcut":
                return self._send(200, lock_cut(self.pid, body))
            if u.path == "/api/cutmode":
                return self._send(200, set_cutmode(self.pid, body))
            if u.path == "/api/cutlook":
                return self._send(200, set_cutlook(self.pid, body))
            if u.path == "/api/cutfx":
                return self._send(200, set_cutfx(self.pid, body))
            if u.path == "/api/song":
                return self._send(200, autoedit.set_song(self.pid, path=body.get("path")))
            if u.path == "/api/edit/direction":
                return self._send(200, autoedit.set_direction(self.pid, body))
            if u.path == "/api/music_bank/scan":          # AGE-462: measure only the songs that are new in the music source folder
                started = music_bank.scan_in_background(ffmpeg=autoedit._tools()[0], ffprobe=autoedit._tools()[1])
                return self._send(200, {"ok": True, "msg": "Measuring the new songs." if started else "The music bank is already being scanned."})
            if u.path == "/api/moments/token":
                r = moments_fetch.save_token(lgc.ROOT, body.get("token"))
                if r.get("ok"):                       # Dec 16: check right away; the last check was the one that found no token
                    moments_fetch.forget_last_check()
                    moments_check()
                return self._send(200, r)
            if u.path == "/api/moments/decide":
                return self._send(200, moments.decide(str(body.get("id") or ""), str(body.get("decision") or ""),
                                                      approvals.stamp(approvals.of(body)), reason=str(body.get("reason") or "")))
            if u.path == "/api/reference-study/picks":
                return self._send(200, reference_study.save_picks(self.pid, str(body.get("task") or ""), body.get("picks") or {}))
            if u.path == "/api/kept-still/keep":
                if not allowed_path(self.pid, str(body.get("path") or "")):
                    return self._send(200, {"ok": False, "msg": "That file is not a still of this project."})
                return self._send(200, still_keeps.keep(self.pid, str(body.get("path")), body.get("picks") or [], str(body.get("note") or ""),
                                                        str(body.get("prompt") or "")))
            if u.path == "/api/kept-still/unkeep":
                return self._send(200, still_keeps.unkeep(self.pid, str(body.get("path") or "")))
            if u.path == "/api/kept-still/decide":
                return self._send(200, still_keeps.decide(self.pid, str(body.get("id") or ""), bool(body.get("approve")), approvals.stamp(approvals.of(body))))
            if u.path == "/api/debrief/answer":
                return self._send(200, debrief.answer(self.pid, body.get("picks") or {}))
            if u.path == "/api/debrief/decide":
                return self._send(200, debrief.decide(self.pid, str(body.get("id") or ""), bool(body.get("approve")), approvals.stamp(approvals.of(body))))
            if u.path == "/api/music_bank/pick":
                r = autoedit.pick_bank_song(self.pid, body.get("file"), body.get("start"))
                if r.get("ok"):
                    r["msg"] += " " + edit_plan_start(self.pid, {})["msg"]
                return self._send(200, r)
            if u.path == "/api/edit/fit":
                return self._send(200, autoedit.apply_fit(self.pid, body.get("ids") or None))
            if u.path == "/api/edit/plan":
                return self._send(200, edit_plan_start(self.pid, body))
            if u.path == "/api/edit/approve":
                return self._send(200, autoedit.approve(self.pid, body, build_preview=True))
            if u.path == "/api/edit/review":
                return self._send(200, autoedit.start_editor_review(self.pid, body))
            if u.path == "/api/edit/note":
                return self._send(200, autoedit.review_action(self.pid, body))
            if u.path == "/api/edit/inbox":
                return self._send(200, autoedit.inbox_file(self.pid, body))
            if u.path == "/api/compile":
                return self._send(200, render_compile(self.pid, body))
            if u.path == "/api/hold":
                ok = set_shot_field(self.pid, body["shot"], "hold", None if body.get("on") else False, after="motion_prompt")
                return self._send(200, {"ok": ok, **vprompt(self.pid, body["shot"])})
            if u.path == "/api/look":
                return self._send(200, set_look(self.pid, body))
            if u.path == "/api/motion":
                return self._send(200, set_motion_prompt(self.pid, body["shot"], body.get("text")))
            if u.path == "/api/estimate":
                return self._send(200, estimate(self.pid, body))
            if u.path == "/api/spend":
                return self._send(200, spend_now(self.pid, body))
            if u.path == "/api/job_check":
                return self._send(200, job_check(self.pid, body))
            if u.path == "/api/job_fail":
                return self._send(200, job_fail(self.pid, body))
            if u.path == "/api/collect":
                return self._send(200, collect_now(self.pid))
            if u.path == "/api/run":
                return self._send(200, run_cli(self.pid, body.get("args") or []))
            if u.path == "/api/reveal":
                pth = body["path"]
                if allowed_path(self.pid, pth) or os.path.isdir(pth):
                    subprocess.run(["open", "-R", pth] if os.path.isfile(pth) else ["open", pth], check=False)
                return self._send(200, {"ok": True})
            if u.path == "/api/shelf":
                return self._send(200, set_shelf(body))
            if u.path == "/api/stillsjob":
                return self._send(200, start_stills_codex(self.pid, body) if body.get("run") is True else stills_job(self.pid, body))
            if u.path == "/api/stillscheck_plan":
                return self._send(200, stills_check_plan(self.pid))
            if u.path == "/api/stillscheck":
                return self._send(200, stills_check_run(self.pid, body))
            modular = studio_routes.dispatch_post(u.path, {"project": self.pid, "body": body,
                "enqueue": lambda scope, what, fn: _task(self.pid, scope, "capability", what, 0, fn),
                "charrefs": lambda: charrefs(self.pid, {"run": True, "auto": True})})
            if modular is not None:
                status, payload = modular
                return self._send(status, payload)
            if u.path == "/api/capability/run":
                capability = body.get("capability")
                if capability in capability_runner.FINISH_SCHEMAS:
                    def go_finish():
                        result = capability_runner.run_finish_task(self.pid, capability)
                        return result.get("status") == "needs_approval", result.get("detail") or result.get("status")
                    label = capability.replace("_", " ")
                    t = _task(self.pid, "project", "capability", label, 0, go_finish)
                    return self._send(200, {"ok": True, "task": t["id"], "msg": f"Studio assigned {label}. The result will wait for approval."})
                if capability == "review_video":
                    group, take = body.get("group"), body.get("take")
                    if not group or not take:
                        return self._send(400, {"ok": False, "msg": "Choose a group take to review."})
                    def go_video_review():
                        result = capability_runner.run_video_review(self.pid, group, take)
                        return result.get("status") == "needs_approval", result.get("detail") or result.get("status")
                    t = _task(self.pid, str(group), "capability", f"specialist review of {os.path.basename(str(take))}", 0, go_video_review)
                    return self._send(200, {"ok": True, "task": t["id"], "msg": "Studio assigned the take to the Script Supervisor. The review will wait for your approval."})
                if capability != "write_group_prompt":
                    return self._send(400, {"ok": False, "msg": "This capability does not have a Studio runner yet."})
                group, model = body.get("group"), body.get("model")
                if not group or not model:
                    return self._send(400, {"ok": False, "msg": "Choose a group and model."})
                def go_capability():
                    result = capability_runner.run_group_prompt(self.pid, group, model)
                    ok = result.get("status") == "needs_approval"
                    return ok, result.get("detail") or result.get("status") or "Capability task finished."
                t = _task(self.pid, str(group), "capability", f"write group prompt for {group}", 0, go_capability)
                return self._send(200, {"ok": True, "task": t["id"], "msg": f"Studio assigned the next prompt task for {group}. The result will wait for approval."})
            if u.path == "/api/capability/sendback":
                # Dec 7: a staged beat prompt could only be approved or left; now it goes back to the engineer with a note
                task_id, note = body.get("task"), " ".join(str(body.get("note") or "").split())
                task = capability_tasks.load_task(self.pid, task_id) if task_id else None
                if not task or task.get("capability") != "write_group_prompt" or task.get("status") != "needs_approval":
                    return self._send(400, {"ok": False, "msg": "Only a staged video prompt can be sent back."})
                if not note:
                    return self._send(400, {"ok": False, "msg": "Write what to change."})
                capability_tasks.transition(self.pid, task_id, "rejected", detail="sent back: " + note[:300])
                d = os.path.join(lgc.PROJ, self.pid)
                groups = lgc.load_groups(d)
                group = next((g for g in groups if str(g.get("id")) == str((task.get("scope") or {}).get("group"))), None)
                if not group:
                    return self._send(400, {"ok": False, "msg": "That beat is no longer in the plan."})
                t = _assign_revision(self.pid, d, groups, group, {"reason": note, "prompt_task": task_id}, "after it was sent back")
                return self._send(200, {"ok": True, "task": (t or {}).get("id"), "msg": f"Sent back. The Seedance engineer is rewriting {group.get('id')}; the new prompt will wait for approval."})
            if u.path == "/api/capability/apply":
                task_id = body.get("task")
                if not task_id:
                    return self._send(400, {"ok": False, "msg": "Choose a staged capability task."})
                result = capability_runner.approve(self.pid, task_id)
                msg = result.get("detail")
                if result.get("capability") == "direct_group_prompt":
                    # Dec 7: an approved direction goes straight to the Seedance engineer (no second click per group)
                    gid = (result.get("scope") or {}).get("group")
                    grp = next((g for g in lgc.load_groups(os.path.join(lgc.PROJ, self.pid)) if str(g.get("id")) == str(gid)), {})
                    model = grp.get("model") or lgc.resolve_model(lgc.load(self.pid)[1], {})[0]
                    pid_ = self.pid

                    def go_prompt(pid_=pid_, gid=gid, model=model):
                        r = capability_runner.run_group_prompt(pid_, gid, model)
                        return r.get("status") == "needs_approval", r.get("detail") or r.get("status")
                    _task(pid_, str(gid), "capability", f"write group prompt for {gid}", 0, go_prompt)
                    msg = f"Direction approved. The Seedance engineer is writing {gid}'s prompt; it comes back for review."
                return self._send(200, {"ok": True, "task": task_id, "msg": msg})
            if u.path == "/api/release/record":
                return self._send(200, record_release(self.pid, body))
            if u.path == "/api/learning/promote":
                return self._send(200, capability_runner.learning_promotion(self.pid, body.get("task"), apply=True))
            if u.path == "/api/autofix_continue":
                return self._send(200, autofix_continue(self.pid, body))
            if u.path == "/api/chatgpt":
                r = subprocess.run(["open", "-a", "ChatGPT"], capture_output=True, text=True)
                return self._send(200, {"ok": r.returncode == 0, "msg": r.stderr.strip()})
        except Exception as e:
            return self._send(500, {"ok": False, "msg": f"{type(e).__name__}: {e}"})
        self._send(404, {"error": "not found"})


def _warm():
    """Read every project's files once at start (parse cache, 2026-11-29): the first Projects menu and project switch
    after a restart then cost about what later ones do. Reads only."""
    try:
        upcoming()
    except Exception:
        pass


def _waiting_for_limit(task, now):
    """A task that failed on Claude's session limit, before the limit lifts. Trying it again would only fail again
    (Dec 7: 266 failed take reviews piled up in three hours and slowed every Studio screen)."""
    import limit_retry
    failed_at = limit_retry.task_failed_at(task)
    return bool(failed_at) and limit_retry.still_limited(task.get("detail"), failed_at, now)


_LIMIT_RETRIED = set()


_OUTLINE_REVIEWS = {}


def queue_outline_review(pid, body):
    directory, project, *_ = lgc.load(pid)
    snapshot = story_review.inputs(directory, project)
    if not snapshot or body.get("revision") != snapshot[0]:
        return {"ok": False, "msg": "The outline changed. Reload Story and try again."}
    with LOCK:
        current = story_review.state(directory, project)
        previous = _OUTLINE_REVIEWS.get(pid)
        if not current or current["revision"] != snapshot[0]:
            return {"ok": False, "msg": "The outline changed. Reload Story and try again."}
        if current["status"] != "pending":
            return {"ok": True, "msg": current["message"]}
        if previous and (previous["task"]["state"] == "running" or
                         previous["revision"] == snapshot[0] and not body.get("retry")):
            task = previous["task"]
            return {"ok": True, "task": task["id"], "msg": task["msg"],
                    "busy": previous["revision"] != snapshot[0]}
        task = _task(pid, "story", "capability", "Check the story", 0,
                     lambda: story_review.run(directory, project, snapshot))
        _OUTLINE_REVIEWS[pid] = dict(revision=snapshot[0], task=task)
        return {"ok": True, "task": task["id"], "msg": "Checking the current outline."}


def auto_retry_prompts(once=False):
    """Dec 7: the Claude session limit stopped three beat prompt rewrites ("start it again on the Beats tab"). Once the stated
    reset has passed, a beat still waiting on a revision whose latest prompt task failed on the limit gets one new try."""
    import limit_retry
    while True:
        try:
            now = datetime.datetime.now().astimezone()
            for pid in sorted(os.listdir(lgc.PROJ)):
                d = os.path.join(lgc.PROJ, pid)
                if pid.startswith("_") or not os.path.isfile(os.path.join(d, "source", "script-spec.yaml")):
                    continue
                tasks = capability_tasks.list_tasks(pid)
                groups = lgc.load_groups(d)
                for g in groups:
                    why = g.get("revision_required")
                    gid = str(g.get("id"))
                    mine = sorted((t for t in tasks if t.get("capability") == "write_group_prompt" and str((t.get("scope") or {}).get("group")) == gid),
                                  key=lambda t: str(t.get("updated_at") or ""))
                    if not why or not mine:
                        continue
                    last = mine[-1]
                    failed_at = limit_retry.task_failed_at(last)
                    key = (pid, last.get("id"))
                    if last.get("status") == "failed" and failed_at and key not in _LIMIT_RETRIED \
                            and limit_retry.retry_due(last.get("detail"), failed_at, now):
                        _LIMIT_RETRIED.add(key)
                        _assign_revision(pid, d, groups, g, why, "after the limit reset")
        except Exception as e:
            print("auto retry prompts:", type(e).__name__, e)
        if once:
            return
        time.sleep(60)


def take_review_candidates(d):
    """Downloaded Studio jobs and browser imports cross the same checker boundary."""
    import videogen as V
    rows = [(j.get("file"), str(j.get("shot") or "")) for j in V.read_jobs(d) if j.get("state") == "downloaded"]
    rows += [(str(row.get("file") or ""), str(row.get("shot") or ""))
             for row in lgc.read_csv(os.path.join(d, "takes.csv")) if str(row.get("tool") or "") == "dreamina-web"]
    rejected = lgc.rejected_names(d)
    return list(dict.fromkeys((f, gid) for f, gid in rows
                              if f and gid and os.path.basename(f) not in rejected))


def stopped_auto_reviews(tasks, now):
    """Automatic review waits for transient failures and stops on evidence failures."""
    stopped, failures = set(), {}
    for task in tasks:
        take = str((task.get("scope") or {}).get("take") or "")
        if not take:
            continue
        if task.get("status") != "failed" or _waiting_for_limit(task, now):
            stopped.add(take)
            continue
        detail = str(task.get("detail") or "")
        if detail.startswith(("agent skipped required knowledge", "agent completed no successful Read",
                              "Could not build review frame evidence", "Review reference unavailable",
                              "The video reviewer returned invalid source paths")):
            stopped.add(take)
        failures[take] = failures.get(take, 0) + 1
    return stopped | {take for take, count in failures.items() if count >= 2}


def auto_review_takes(once=False):
    """Rule 3 (Dec 6, "the builder never grades"): every beat take Dreamina hands back goes to the Script Supervisor for a
    review before Grace looks at it. Every minute: downloaded beat takes in Studio-native projects (with a structured
    script) that have no review task yet get one (it runs in a teammate slot; three at a time)."""
    while True:
        try:
            for pid in sorted(os.listdir(lgc.PROJ)):
                d = os.path.join(lgc.PROJ, pid)
                if pid.startswith("_") or not os.path.isfile(os.path.join(d, "source", "script-spec.yaml")):
                    continue
                now = datetime.datetime.now().astimezone()
                _rt = [x for x in capability_tasks.list_tasks(pid) if x.get("capability") == "review_video"]
                if any(x.get("status") == "failed" and _waiting_for_limit(x, now) for x in _rt):
                    continue
                reviewed = stopped_auto_reviews(_rt, now)
                queued = {t["what"] for t in TASKS if t.get("pid") == pid and t.get("kind") == "capability" and t.get("state") == "running"}
                groups = {str(g.get("id")) for g in lgc.load_groups(d)}
                for f, gid in take_review_candidates(d):
                    if not f or gid not in groups or f in reviewed:
                        continue
                    what = f"specialist review of {f}"
                    if what in queued or not os.path.isfile(os.path.join(d, "media", "clips", f)):
                        continue

                    def go(pid=pid, gid=gid, f=f):
                        r = capability_runner.run_video_review(pid, gid, f)
                        return r.get("status") == "needs_approval", r.get("detail") or r.get("status")
                    _task(pid, gid, "capability", what, 0, go)
                    queued.add(what)
        except Exception as e:
            print("auto take review:", type(e).__name__, e)
        if once:
            return
        time.sleep(60)


def serve(pid, port=8777, open_browser=True):
    lgc.load(pid)  # fail early on a bad id
    try:
        H.pid = open_pick(pid)   # Studio opens on In production (the Dock names jiuwanzi, which is done); ?project= still opens any
    except Exception:
        H.pid = pid
    PORT[0] = port
    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    threading.Thread(target=_collector, daemon=True).start()
    threading.Thread(target=autoedit.resume_previews, daemon=True).start()
    try:                                                                       # AGE-462: songs new in music source are measured once, in the background
        music_bank.scan_in_background(ffmpeg=autoedit._tools()[0], ffprobe=autoedit._tools()[1])
    except Exception:
        pass
    def _moments_loop():                                                      # AGE-451: on start, then every 24 hours while running
        while True:
            moments_check()
            time.sleep(3600)
    threading.Thread(target=_moments_loop, daemon=True).start()
    audience_jobs.resume(lgc.ROOT, lgc.env().get("APIFY_TOKEN"))
    demand_workspace.resume(lgc.ROOT, lgc.env().get("APIFY_TOKEN"))
    threading.Thread(target=room.on_server_start, daemon=True).start()   # closes Room turns cut off by a restart
    threading.Thread(target=capability_tasks.close_interrupted, daemon=True).start()
    threading.Thread(target=auto_review_takes, daemon=True).start()          # every new beat take gets a Script Supervisor review
    threading.Thread(target=auto_retry_prompts, daemon=True).start()        # a prompt rewrite stopped by the Claude limit is tried again after the reset
    threading.Thread(target=__import__("take_import").watch, daemon=True).start()   # Dreamina website downloads filed on their group (AGE-403)   # Studio tasks cut off by a restart are marked failed, not left "working"
    threading.Thread(target=_warm, daemon=True).start()                  # reads every project once, so the first Projects menu is quick
    url = f"http://127.0.0.1:{port}/"
    print(f"lolitagc app for {pid}: {url}   (Ctrl+C to stop)")
    if open_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")


def page():
    f = os.path.join(HERE, "ui.html")
    return approvals.page(open(f, encoding="utf-8").read()) if os.path.exists(f) else "<p>bin/ui.html missing</p>"

if __name__ == "__main__":
    serve(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 8777)
