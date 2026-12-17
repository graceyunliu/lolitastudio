#!/usr/bin/env python3
"""Auto-edit in Studio, Phase 2 (Nov 30 2026): song, direction, measures, repair pass, plan card, inbox.
Called by bin/ui.py (endpoints /api/edit/* and /api/song); writes only under the project's edit/ folder, plus the
song file in source/ and filed inbox videos in media/clips (with a take in takes.csv), as the spec says.

    python3 bin/autoedit.py plan <project>      measure, repair pass and plan, print the plan card in words
"""
import csv
import datetime
import glob
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tools"))
import lgc  # noqa: E402
import edit_model  # noqa: E402
import edit_plan  # noqa: E402
import fight_wiring  # noqa: E402
import edit_repair  # noqa: E402
import frame_review as FR  # noqa: E402
import measure  # noqa: E402
import song as songm  # noqa: E402
import music_bank  # noqa: E402
from studio_files import atomic_write, take_lock  # noqa: E402

AUDIO = (".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg")
VIDEO = (".mp4", ".mov", ".m4v", ".webm")
LOCK = threading.RLock()
_PREVIEW_WORKERS = set()
_REVIEW_WORKERS = set()
KB = os.path.join(os.path.dirname(lgc.ROOT), "kb", "craft")


def _tools():
    try:
        import videogen as V
        return V.tool("ffmpeg") or "ffmpeg", V.tool("ffprobe") or "ffprobe"
    except Exception:
        return shutil.which("ffmpeg") or "ffmpeg", shutil.which("ffprobe") or "ffprobe"


def _ctx(pid):
    d, p, shots, edit, takes, media = lgc.load(pid)
    return d, p, shots, media, edit_model.edit_dir(d, p.get("_version"))


def _lineage(job):
    """One cut and its revisions: the project version plus how the cut is made. A new plan's first cut, an ordinary Cut export
    and the Cut tab's own build are separate lineages; a revision of one of them is not."""
    kind = "export" if job.get("export") else "plan" if job.get("plan_ref") else "cut"
    return "%s:%s" % (job.get("version") or "main", kind)


def frame_evidence(d, job, round_, mode=None):
    """Complete frame sheets for this round (editing.md section 0c): every decoded frame of the cut when it is the first finished
    cut of its lineage, 2 frames a second when it is a later revision, and every decoded frame of each source clip that has not
    had its first-pass review (a replacement clip counts as new, judged by content). Never raises; a failed scan leaves the
    round's frame review incomplete, and the Editor review with it."""
    import edit_engine

    out = {"complete": False, "mode": mode, "problem": None, "cut": None, "clips": []}
    try:
        ff, fp = _tools()
        edir = edit_model.edit_dir(d, job.get("version"))
        lineage = _lineage(job)
        ledger = FR.read_ledger(edir)
        mode = mode or FR.cut_mode(ledger, lineage)
        out.update(mode=mode, lineage=lineage)
        qc = os.path.join(os.path.dirname(os.path.dirname(round_["file"])), "qc")
        stem = os.path.splitext(os.path.basename(round_["file"]))[0]
        timeline = round_.get("timeline") or {}
        cut = FR.evidence(round_["file"], os.path.join(qc, stem, "frames"), mode, ff, fp, timeline=timeline, edit=round_.get("edit"))
        out["cut"] = FR.summary(cut)
        clips, seen = [], set()
        for seg in timeline.get("segments") or []:
            path = edit_engine.clip_path(seg, job.get("clips_dir") or "", d)
            if path not in seen and os.path.isfile(path):
                seen.add(path)
                clips.append((os.path.basename(path), path))
        for name, path, ident in FR.pending_clips(ledger, clips):
            rec = FR.evidence(path, os.path.join(qc, "clips", "%s-%s" % (os.path.splitext(name)[0], ident[:8]), "frames"), "full", ff, fp)
            out["clips"].append(FR.summary(rec))
        problems = [("the cut: " + (cut.get("error") or cut["status"]))] if cut["status"] != "complete" else []
        problems += ["%s: %s" % (c.get("file") and os.path.basename(c["file"]), c.get("error") or c["status"]) for c in out["clips"] if c["status"] != "complete"]
        out["problem"] = "; ".join(problems) or None
        out["complete"] = not problems
    except Exception as e:  # a broken scan must never break a render
        out["problem"] = "the frame scan did not run: %s" % str(e)[-160:]
    return out


def _json(path, default=None):
    try:
        return json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        return default


def _write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".part"
    json.dump(data, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def settings_file(edir):
    return os.path.join(edir, "direction.yaml")


def _direction_settings(edir):
    import yaml

    path = settings_file(edir)
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as file:
        return yaml.safe_load(file) or {}


def is_dialogue(p):
    """A project with the dialogue module: the clips' own sound carries the lines, so no song is picked for it on its own."""
    return "dialogue" in ((p.get("project") or {}).get("modules") or [])


def keep_sound_on(p, saved):
    """Keep the clips' own sound unless Grace turned it off: a project with the dialogue module defaults to on, since
    stripping the clips' sound removes every spoken line (Dec 7: the first film of 罗真与杨也 came out silent)."""
    if "keep_clip_sound" in (saved or {}):
        return bool(saved["keep_clip_sound"])
    mods = (p.get("project") or {}).get("modules") or []
    return "dialogue" in mods


def settings(pid):
    """Direction and style for this project's edit. Stored in edit/direction.yaml once Grace sets them; until then the
    direction is read from her note in structure/edit-plan.md and the style is guessed from the project's style folder."""
    d, p, shots, media, edir = _ctx(pid)
    s = _direction_settings(edir)
    out = {"direction": s.get("direction"), "direction_from": "you" if s.get("direction") else None,
           "deck_style": s.get("deck_style"), "style_from": "you" if s.get("deck_style") else None, "keep_clip_sound": keep_sound_on(p, s)}
    if not out["direction"]:
        ep = os.path.join(d, "structure", "edit-plan.md")
        if os.path.exists(ep):
            m = re.search(r"Project direction from Grace \(([^)]*)\):\s*([^.\n]+)", open(ep, encoding="utf-8").read())
            if m:
                out["direction"], out["direction_from"] = m.group(2).strip(), f"your note of {m.group(1)} in the edit plan"
    if not out["deck_style"]:
        st = (p.get("project") or {}).get("style") or ""
        txt = st
        for g in glob.glob(os.path.join(KB, "styles", st, "*.md")) if st else []:
            txt += open(g, encoding="utf-8").read()[:4000]
        out["deck_style"] = edit_plan.deck_style_guess(txt)
        out["style_from"] = f"the project's style ({st})" if out["deck_style"] else None
    return out


def set_direction(pid, body):
    import yaml
    d, p, shots, media, edir = _ctx(pid)
    cur = settings(pid)
    direction = " ".join(str(body.get("direction") if body.get("direction") is not None else cur.get("direction") or "").split())[:300]
    style = body.get("deck_style") or cur.get("deck_style")
    keep = bool(body["keep_clip_sound"]) if "keep_clip_sound" in body else bool(cur.get("keep_clip_sound"))
    if style and style not in edit_plan.STYLE_WORDS:
        return {"ok": False, "msg": "Pick 仙侠, 武侠 or 现代."}
    os.makedirs(edir, exist_ok=True)
    with LOCK:
        with open(settings_file(edir), "w", encoding="utf-8") as f:
            f.write("# The project direction (Grace's own line) and the deck style for the edit. Set in Studio's Cut tab.\n")
            yaml.safe_dump({"direction": direction, "deck_style": style, "keep_clip_sound": keep, "set": datetime.datetime.now().isoformat(timespec="minutes")}, f, allow_unicode=True)
    return {"ok": True, "direction": direction, "deck_style": style, "keep_clip_sound": keep}


def song_candidates(d, media):
    out = []
    for base in (os.path.join(d, "source"), os.path.join(media, "inbox"), d):     # d: a song dropped in the project folder itself (changfengyao, Nov 30)
        if os.path.isdir(base):
            out += [os.path.join(base, f) for f in sorted(os.listdir(base)) if f.lower().endswith(AUDIO)]
    return out


def song_state(pid):
    d, p, shots, media, edir = _ctx(pid)
    s = _json(os.path.join(edir, "song.json"))
    return s, song_candidates(d, media)


def set_song(pid, name=None, raw=None, path=None):
    """A song file (audio, or a TikTok export with the sound): kept in source/ and measured into edit/song.json."""
    d, p, shots, media, edir = _ctx(pid)
    ff, fp = _tools()
    src = None
    if raw is not None:
        base = re.sub(r"[^\w.\-]+", "_", os.path.basename(name or "song.wav")) or "song.wav"
        os.makedirs(os.path.join(d, "source"), exist_ok=True)
        src = os.path.join(d, "source", base)
        n = 1
        while os.path.exists(src):
            stem, ext = os.path.splitext(base)
            src = os.path.join(d, "source", f"{stem}_{n}{ext}")
            n += 1
        open(src, "wb").write(raw)
    elif path:
        byname = [c for c in song_candidates(d, media) if os.path.basename(c) == os.path.basename(path)]
        src = byname[0] if byname and not os.path.isabs(path) else (path if os.path.isabs(path) else os.path.join(d, path))
        if not os.path.exists(src) or not os.path.abspath(src).startswith(os.path.abspath(d) + os.sep):
            return {"ok": False, "msg": "That file is not in this project."}
    else:
        c = song_candidates(d, media)
        if len(c) != 1:
            return {"ok": False, "msg": "Drop the song file (or the TikTok export with the sound) here."}
        src = c[0]
    if src.lower().endswith(VIDEO):            # a TikTok export: take its sound
        wav = os.path.splitext(src)[0] + "-sound.wav"
        r = subprocess.run([ff, "-v", "error", "-y", "-i", src, "-vn", "-ac", "2", "-ar", "44100", wav], capture_output=True, text=True)
        if r.returncode:
            return {"ok": False, "msg": "Studio could not find a sound track in that file."}
        src = wav
    try:
        m = songm.measure(src, ff)
    except RuntimeError as x:
        return {"ok": False, "msg": str(x)[:300]}
    m["path"] = os.path.relpath(src, d)
    _write_json(os.path.join(edir, "song.json"), m)
    return {"ok": True, "msg": f"Song measured: {m['tempo']:g} bpm, {len(m['beats'])} beats, loudest {m['loudest'][0]:g} to {m['loudest'][1]:g} s.", "song": m}


# ---------------------------------------------------------------- music bank (AGE-462)

def bank_enabled(p):
    """The bank row is for projects without dialogue: music videos, wordless fights and showcases."""
    return "dialogue" not in ((p.get("project") or {}).get("modules") or [])


def _bank_new_files():
    return [os.path.basename(f) for f, _sha in music_bank.pending()]


def _fit_file(edir):
    return os.path.join(edir, "fit.json")


def fit_view(pid, plan=None, mat=None, song=None):
    d, p, shots, media, edir = _ctx(pid)
    plan = plan or _json(os.path.join(edir, "plan.json"))
    song = song or _json(os.path.join(edir, "song.json"))
    if not plan or not song or not song.get("from_bank"):
        return []
    mat = mat or _json(os.path.join(edir, "material.json")) or {}
    done = (_json(_fit_file(edir)) or {}).get("applied") or {}
    key = f"{song.get('file')}@{song.get('offset', 0):g}"
    return [x for x in music_bank.fit_proposals(plan, song, mat) if x["id"] not in done.get(key, [])]


def bank_view(pid):
    """What the Cut tab's music bank row shows; None for a dialogue project (the row is hidden)."""
    d, p, shots, media, edir = _ctx(pid)
    if not bank_enabled(p):
        return None
    data = music_bank.load()
    out = {"songs": sum(1 for e in data.values() if e.get("kind") == "song"), "mixes": sum(1 for e in data.values() if e.get("kind") == "mix"),
           "new_files": _bank_new_files(), "scanning": bool(music_bank.STATE["running"]), "last": music_bank.STATE["last"],
           "matches": [], "note": "", "fit": []}
    plan = _json(os.path.join(edir, "plan.json"))
    mat = _json(os.path.join(edir, "material.json")) or {}
    if not out["songs"]:
        out["note"] = "The music bank is empty: put songs in the music source folder and press Scan."
    elif not plan:
        out["note"] = "Draft the plan first: the best matches are found against the rough cut."
    else:
        curve = music_bank.cut_curve(plan, mat)
        if curve:
            for m in music_bank.matches(curve, data, music_bank.shortlist(d)):
                e = data[m["file"]]
                m["loudness"] = (e.get("loud_per_s") or [])[int(m["start"]):int(m["start"]) + int(curve["length"]) + 1]
                out["matches"].append(m)
            out["cut"] = {"energy": curve["energy"], "payoff": curve["payoff"], "held": curve["held"], "length": curve["length"]}
        out["fit"] = fit_view(pid, plan, mat)
    return out


def pick_bank_song(pid, file, start):
    """Use a section of a banked song as the film's song: the stored measurement, nothing decoded or measured again."""
    d, p, shots, media, edir = _ctx(pid)
    if not bank_enabled(p):
        return {"ok": False, "msg": "A dialogue project does not use the music bank."}
    entry = music_bank.load().get(os.path.basename(file or ""))
    if not entry or entry.get("kind") != "song":
        return {"ok": False, "msg": "That song is not in the music bank (a long mix is not matched until a track is chosen)."}
    plan = _json(os.path.join(edir, "plan.json"))
    curve = music_bank.cut_curve(plan, _json(os.path.join(edir, "material.json")) or {}) if plan else None
    if not curve:
        return {"ok": False, "msg": "Draft the plan first: the section is cut to the rough cut's length."}
    src = os.path.join(music_bank.BANK_DIR, entry["file"])
    if not os.path.isfile(src):
        return {"ok": False, "msg": "The song file is no longer in the music source folder."}
    length = curve["length"]
    start = max(0.0, min(float(start or 0), float(entry["duration"]) - length))
    base = re.sub(r"[^\w.\-]+", "_", entry["file"]) or "song.mp3"
    os.makedirs(os.path.join(d, "source"), exist_ok=True)
    dst = os.path.join(d, "source", base)
    if not os.path.exists(dst):
        shutil.copyfile(src, dst)
    sj = music_bank.song_json(entry, start, length, os.path.join("source", base))
    _write_json(os.path.join(edir, "song.json"), sj)
    return {"ok": True, "msg": f"Song set from the music bank: {entry['file']}, {music_bank.mmss(start)} to {music_bank.mmss(start + sj['duration'])}. Nothing was measured again.", "song": sj}


def apply_fit(pid, ids=None):
    """Grace's group approval of the fit proposals: music side moves the song's section start (stored numbers again), video side
    holds or trims a shot by under half a second in the plan's draft edit. A plan that was already approved goes back to draft."""
    d, p, shots, media, edir = _ctx(pid)
    f = os.path.join(edir, "plan.json")
    plan = _json(f)
    song = _json(os.path.join(edir, "song.json"))
    props = fit_view(pid, plan, None, song)
    if ids:
        props = [x for x in props if x["id"] in ids]
    if not props:
        return {"ok": False, "msg": "There are no fit proposals to apply."}
    segs = {sg.get("shot"): sg for sg in (plan.get("draft_edit") or {}).get("segments") or []}
    notes = []
    music = [x for x in props if x["side"] == "music"]
    for x in props:
        if x["side"] != "video":
            continue
        sg = segs.get(x["shot"])
        if not sg:
            continue
        sec = float(x["seconds"])
        if sec > 0:
            sg["hold_end"] = round(float(sg.get("hold_end") or 0) + sec, 3)
            notes.append(f"{x['shot']}: held {sec:g} s longer")
        else:
            pcs = sg.get("pieces") or []
            if pcs and pcs[-1][1] - pcs[-1][0] > abs(sec) * (pcs[-1][2] or 1) + 0.3:
                pcs[-1][1] = round(pcs[-1][1] - abs(sec) * (pcs[-1][2] or 1), 3)
                notes.append(f"{x['shot']}: trimmed {abs(sec):g} s")
    if music:
        entry = music_bank.load().get(os.path.basename(song.get("file") or ""))
        if entry:
            new_start = max(0.0, min(float(entry["duration"]) - float(song["duration"]), float(song.get("offset") or 0) + float(music[0]["seconds"])))
            sj = music_bank.song_json(entry, new_start, float(song["duration"]), song["path"])
            _write_json(os.path.join(edir, "song.json"), sj)
            key = f"{song.get('file')}@{float(sj['offset']):g}"
            notes.append(f"song section now starts at {music_bank.mmss(new_start)}")
    old_key = f"{song.get('file')}@{float(song.get('offset') or 0):g}"
    ledger = _json(_fit_file(edir)) or {"applied": {}}
    new_key = f"{song.get('file')}@{float((_json(os.path.join(edir, 'song.json')) or song).get('offset') or 0):g}"
    for k in {old_key, new_key}:
        ledger["applied"].setdefault(k, [])
        ledger["applied"][k] = sorted(set(ledger["applied"][k]) | {x["id"] for x in props})
    _write_json(_fit_file(edir), ledger)
    plan.setdefault("changes", []).append({"text": "Fit to the song: " + "; ".join(notes or ["no change was possible"]), "date": datetime.datetime.now().isoformat(timespec="minutes").replace("T", " ")})
    if plan.get("status") == "approved":
        plan["status"] = "draft"
    _write_json(f, plan)
    return {"ok": True, "msg": "Applied: " + "; ".join(notes) + "." if notes else "Nothing could be applied.", "notes": notes}


def beat_shots(d):
    """{beat id: [its shot ids]} from groups.yaml (empty when the project has no beats)."""
    try:
        return {g["id"]: list(g.get("shots") or []) for g in lgc.load_groups(d) if isinstance(g, dict) and g.get("id")}
    except Exception:
        return {}


def material(pid, kept_files):
    """The clips the plan may use, in story order: each shot's kept clip, plus every clip the current cut already uses."""
    d, p, shots, media, edir = _ctx(pid)
    cur = edit_model.load(d, p.get("_version")) or {}
    used = [os.path.basename(s["clip"]) for s in cur.get("segments") or []] if edit_model.is_fixed(cur) else []
    names = [os.path.basename(f) for f in kept_files] + [u for u in used if u not in [os.path.basename(f) for f in kept_files]]
    seen, items = set(), []
    order = sorted(shots, key=lambda s: (s["time"][0] if isinstance(s.get("time"), list) and s["time"] else 1e9, s["id"]))
    rank = {s["id"]: i for i, s in enumerate(order)}
    groups = beat_shots(d)
    for n in names:
        m = re.match(r"([A-Za-z]{1,4}\d{1,3}[a-z]?)_", n)
        sid = m.group(1) if m else None
        covers = None
        if sid not in rank and sid in groups:        # a beat's kept take stands for all of its shots; it sits where its first shot sits
            covers = [x for x in groups[sid] if x in rank]
            sid = covers[0] if covers else None
        path = os.path.join(p["_clips"], n)
        if n in seen or sid not in rank or not os.path.exists(path):
            continue
        seen.add(n)
        items.append({"clip": n, "shot": sid, "path": path, "covers": covers or [sid], "pos": (rank[sid], used.index(n) if n in used else -1, n)})
    items.sort(key=lambda x: x["pos"])
    return items, order


def edit_log():
    f = os.path.join(KB, "editing.md")
    rows = []
    if os.path.exists(f):
        t = open(f, encoding="utf-8").read()
        sec = t.split("## Edit log", 1)[-1].split("\n## ", 1)[0]
        for l in sec.split("\n"):
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            if len(c) >= 5 and re.match(r"\d{4}-\d\d-\d\d", c[0]):
                rows.append({"date": c[0], "project": c[1], "feeling": c[2], "style": c[3], "signature": c[4]})
    return rows


def deck():
    import techniques
    return techniques.load()


def story_line(d, p, shots=()):
    ep = os.path.join(d, "structure", "edit-plan.md")
    if os.path.exists(ep):
        m = re.search(r"## 1\. Story\s*\n(.+?)(?:\n\n|\n##)", open(ep, encoding="utf-8").read(), re.S)
        if m:
            s = m.group(1).strip().replace("**", "")
            return re.split(r"(?<=[.!?])\s", s)[0]
    story = (p.get("project") or {}).get("logline") or p.get("logline")
    if isinstance(story, str) and story.strip():
        return " ".join(story.split())[:260]
    beats = [" ".join(str(s.get("beat") or "").split()) for s in shots if s.get("status") != "cut"]
    beats = [beat for beat in beats if beat]
    if beats:
        return " → ".join(dict.fromkeys((beats[0], beats[-1])))[:260]
    return (p.get("project") or {}).get("title", "")


def join_sheets(edir, plan, clips_dir, ff):
    """Frame sheets for the Editor's eye: at every join between two shots of the same place, the last 4 frames before
    and the first 4 after (0.1 s apart); and the last 2 s of every long piece. Written to edit/sheets/."""
    sd = os.path.join(edir, "sheets")
    os.makedirs(sd, exist_ok=True)
    out = []
    flat = [s for sec in plan["sections"] for s in sec["shots"]]
    scenes = {s["shot"]: sec["scene"] for sec in plan["sections"] for s in sec["shots"]}

    def sheet(name, frames):
        cmd = [ff, "-v", "error", "-y"]
        for clip, t in frames:
            cmd += ["-ss", f"{max(t, 0):.3f}", "-i", os.path.join(clips_dir, clip)]
        g = ";".join(f"[{i}:v]scale=180:-2,setsar=1[f{i}]" for i in range(len(frames))) + ";" + \
            "".join(f"[f{i}]" for i in range(len(frames))) + f"hstack=inputs={len(frames)}[o]"
        f = os.path.join(sd, name)
        r = subprocess.run(cmd + ["-filter_complex", g, "-map", "[o]", "-frames:v", "1", "-q:v", "4", f], capture_output=True, text=True)
        return f if r.returncode == 0 else None
    for a, b in zip(flat, flat[1:]):
        if scenes.get(a["shot"]) and scenes.get(a["shot"]) == scenes.get(b["shot"]) and a.get("pieces") and b.get("pieces"):
            ea, sb = float(a["pieces"][-1][1]), float(b["pieces"][0][0])
            f = sheet(f"join-{a['shot']}-{b['clip'][:6]}.jpg", [(a["clip"], ea - 0.1 * k) for k in (4, 3, 2, 1)] + [(b["clip"], sb + 0.1 * k) for k in range(4)])
            if f:
                out.append({"kind": "join", "between": [a["shot"], b["shot"]], "file": os.path.relpath(f, edir)})
    for s in flat:
        if s.get("pieces"):
            e = float(s["pieces"][-1][1])
            if e - float(s["pieces"][0][0]) > 4:
                f = sheet(f"end-{s['clip'][:6]}.jpg", [(s["clip"], e - 2 + 0.25 * k) for k in range(8)])
                if f:
                    out.append({"kind": "end", "shot": s["shot"], "file": os.path.relpath(f, edir)})
    return out


def make_cards(pid):
    """Shots the edit makes (make: edit: a black or title card) get a clip here: black at the shot's planned length with
    its `caption` drawn in the middle. Written once to the clips folder as <shot>_card.mp4 -> the card files."""
    import edit_engine
    d, p, shots, media, edir = _ctx(pid)
    ff, _ = _tools()
    W, H = frame_size(p)
    out = []
    for s in shots:
        if not lgc.edit_made(s) or s.get("status") == "cut":
            continue
        f = os.path.join(p["_clips"], f"{s['id']}_card.mp4")
        if not os.path.exists(f):
            t = s.get("time") if isinstance(s.get("time"), list) and len(s["time"]) == 2 else [0, 3]
            dur = max(float(t[1]) - float(t[0]), 1.0)
            vf = edit_engine.caption_filter(s.get("caption") or "", W, H, 0.4, dur - 0.3, size=H * 0.06, y=None).replace(
                "y=h*0.80-text_h/2", "y=(h-text_h)/2") if s.get("caption") else "null"
            os.makedirs(p["_clips"], exist_ok=True)
            tmp = f[:-4] + ".part.mp4"
            r = subprocess.run([ff, "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:r=30:d={dur:.3f}",
                                "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo", "-t", f"{dur:.3f}", "-vf", vf,
                                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", tmp],
                               capture_output=True, text=True)
            if r.returncode or not os.path.exists(tmp):
                raise RuntimeError(f"could not make the {s['id']} card: {(r.stderr or '')[-300:]}")
            os.replace(tmp, f)
        out.append(f)
    return out


def add_captions(plan, shots):
    """A shot's `caption` (on-screen text such as 五年后) rides on its segment; cards already carry theirs."""
    by = {s["id"]: s for s in shots}
    for seg in (plan.get("draft_edit") or {}).get("segments") or []:
        m = re.match(r"([A-Za-z]{1,4}\d{1,3}[a-z]?)_", os.path.basename(str(seg.get("clip") or "")))
        s = by.get(m.group(1)) if m else None
        if s and s.get("caption") and not lgc.edit_made(s):
            seg["caption"] = s["caption"]
    return plan


def beat_script(order, items):
    """The shot list the planner sees: a kept beat take covering several shots plans as ONE shot (its first), as long as all of them,
    and the shots it covers drop out, so they do not show up as footage gaps."""
    cover = {i["shot"]: i["covers"] for i in items if len(i.get("covers") or []) > 1}
    if not cover:
        return order
    hidden = {x for first, c in cover.items() for x in c if x != first}
    by = {s["id"]: s for s in order}
    out = []
    for s in order:
        if s["id"] in hidden:
            continue
        c = cover.get(s["id"])
        if c:
            ts = [by[x]["time"] for x in c if x in by and isinstance(by[x].get("time"), list) and len(by[x]["time"]) == 2]
            if ts:
                s = {**s, "time": [min(t[0] for t in ts), max(t[1] for t in ts)]}
        out.append(s)
    return out


def make_plan(pid, kept_files, log=None):
    """Measure, repair pass, plan. Writes edit/material.json, flaws.yaml, plan.json, plan.md, sheets/."""
    log = log or (lambda m: None)
    d, p, shots, media, edir = _ctx(pid)
    ff, fp = _tools()
    try:
        kept_files = list(kept_files) + [c for c in make_cards(pid) if c not in kept_files]
    except RuntimeError as x:
        return {"ok": False, "msg": str(x)}
    items, order = material(pid, kept_files)
    if not items:
        return {"ok": False, "msg": "No kept clips yet: keep a clip on the Shots tab, or drop one in the inbox."}
    log(f"measuring {len(items)} clips")
    mat, ran = measure.measure_clips(edir, [i["path"] for i in items], ff, fp, os.path.join(p["_vroot"], "qc", "material.json"))
    durs = {k: v["duration"] for k, v in mat["clips"].items()}
    log("repair pass")
    flaws, new = edit_repair.run(d, edir, [i["path"] for i in items], mat, durs)
    sng = _json(os.path.join(edir, "song.json"))
    if not sng and not is_dialogue(p):      # Dec 12: a dialogue film gets no song unless Grace sets one herself
        c = song_candidates(d, media)
        if len(c) == 1:
            r = set_song(pid, path=c[0])
            sng = r.get("song")
    st = settings(pid)
    log("planning")
    for i in items:
        i["duration"] = durs.get(i["clip"])
    beats = fight_wiring.beat_map(d) if fight_wiring.enabled(p) else []
    main_impact = next((row["shot"] for row in beats if row["phase"] == "击中" and row["main"]), None)
    script = beat_script(order, items)
    if main_impact and not any(shot.get("story_peak") is True for shot in order):
        script = [{**shot, "story_peak": True} if shot["id"] == main_impact else shot for shot in order]
    fps, fps_why = edit_model.edit_rate(d, p.get("_version"), [i["path"] for i in items], p.get("project"), fp)
    plan = edit_plan.draft(pid, (p.get("project") or {}).get("title") or pid, story_line(d, p, script), script, items, mat, flaws, sng,
                           st.get("direction") or "", deck(), st.get("deck_style"), edit_log(), (p.get("project") or {}).get("target_seconds"),
                           music=((p.get("project") or {}).get("format") == "music_video"), fps=fps)
    plan["fps_why"] = fps_why
    if plan.get("status") == "empty":
        return {"ok": False, "msg": plan["msg"]}
    plan["direction_from"] = st.get("direction_from")
    plan["style_from"] = st.get("style_from")
    plan["measured"] = {"ran": ran, "reused": len(items) - ran}
    if fight_wiring.enabled(p):
        fight_wiring.apply_cues(plan, beats, deck(), plan.get("style"))
        if beats:
            plan["fight_reference"] = "structure/beat-map.md"
        else:
            plan["notes"].append("The fight beat map is missing or has no recognized rows. Add it before refining the cut.")
    # Inputs opened for this artifact. Earlier session reading never satisfies the gate.
    plan["sources_read"] = ["pipeline/team/cards/editor.md", "kb/craft/editing.md", "kb/craft/techniques.yaml"]
    if fight_wiring.enabled(p):
        plan["sources_read"] += ["kb/craft/fight-rhythm.md", "structure/beat-map.md"]
    plan["draft_edit"]["size"] = frame_size(p)
    add_captions(plan, shots)
    old = _json(os.path.join(edir, "plan.json"))
    if old and old.get("changes"):
        plan["changes"] = old["changes"]
    plan["sheets"] = join_sheets(edir, plan, p["_clips"], ff)
    with LOCK:
        if old and old.get("status") == "approved":
            hist = os.path.join(edir, "plans")
            os.makedirs(hist, exist_ok=True)
            os.replace(os.path.join(edir, "plan.json"), os.path.join(hist, f"plan-{old['made'].replace(':', '')}.json"))
        _write_json(os.path.join(edir, "plan.json"), plan)
        open(os.path.join(edir, "plan.md"), "w", encoding="utf-8").write(edit_plan.render_md(plan))
    return {"ok": True, "msg": "The plan is ready.", "plan": plan}


def frame_size(p):
    """The film's frame: 16:9 projects are 1920x1080, vertical ones 1080x1920."""
    return [1920, 1080] if (p.get("_aspect") or (p.get("project") or {}).get("aspect_ratio") or "9:16") == "16:9" else [1080, 1920]


def _plan_ref(plan):
    return hashlib.sha256(json.dumps([plan.get("made"), plan.get("draft_edit")], sort_keys=True).encode()).hexdigest()


def _approved_edit(p, edir, plan):
    edit = dict(plan["draft_edit"])
    edit["size"] = frame_size(p)
    edit["source"] = {**(edit.get("source") or {}), "kind": "plan"}
    edit["provenance"] = {"edit_plan": os.path.relpath(os.path.join(edir, "plan.md"), p.get("_dir") or os.path.dirname(edir))}
    if keep_sound_on(p, _direction_settings(edir)):
        edit["keep_sound"] = True
    else:
        edit.pop("keep_sound", None)
    song = _json(os.path.join(edir, "song.json")) or {}
    if song.get("path"):
        edit["audio"] = song["path"]
        if song.get("offset"):                 # a section of a longer song from the music bank (AGE-462)
            edit["audio_offset"] = float(song["offset"])
    return edit


def fixed_edit(d, p):
    """Read the active edit, including plans approved before Studio saved an edit file."""
    version = p.get("_version")
    edit = edit_model.load(d, version)
    if edit_model.is_fixed(edit):
        return edit
    edir = edit_model.edit_dir(d, version)
    plan = _json(os.path.join(edir, "plan.json")) or {}
    if plan.get("status") == "approved" and (plan.get("draft_edit") or {}).get("segments"):
        return _approved_edit(p, edir, plan)
    return None


def _queue_preview(d, p, edir, plan, edit=None):
    import videogen as V

    if edit is None:
        edit = _approved_edit(p, edir, plan)
    version = p.get("_version")
    snapshot = json.dumps([version, plan.get("made"), edit], sort_keys=True)
    job_id = "edit-" + hashlib.sha256(snapshot.encode()).hexdigest()[:24]
    out = os.path.join(p["_vroot"], "renders", job_id + ".mp4")
    score_plan = {k: plan[k] for k in ("sections", "repairs", "gaps", "length", "peak", "fight_reference") if k in plan}
    with V.jobs_lock(d):
        jobs = V.read_jobs(d)
        existing = next((j for j in jobs if j["pid"] == job_id), None)
        if existing is None:
            existing = {"pid": job_id, "kind": "edit", "state": "edit_running", "version": version,
                        "file": out, "clips_dir": p["_clips"], "edit": edit, "shot": "cut", "est_cost": 0,
                        "aspect": p.get("_aspect"), "target": (p.get("project") or {}).get("target_seconds"),
                        "score_plan": score_plan, "plan_ref": _plan_ref(plan)}
            V.write_jobs(d, jobs + [existing])
        elif existing["state"] == "edit_done" and not existing.get("rounds"):
            existing.update(state="edit_running", score_plan=score_plan, target=(p.get("project") or {}).get("target_seconds"),
                            aspect=p.get("_aspect"), plan_ref=_plan_ref(plan))
            V.write_jobs(d, jobs)
    return existing


def register_render(d, p, out, edit, timeline, check, archive=False, ratings=None):
    """Register an ordinary Cut export under its own identity."""
    import edit_review
    import edit_score
    import edittools
    import videogen as V

    ff, _ = _tools()
    try:
        strips = edit_review.frame_strips(out, timeline, {}, ff)
    except (OSError, subprocess.SubprocessError):
        strips = []
    duration = edittools.probe(out).get("duration", timeline["length"])
    score_plan = {"target": (p.get("project") or {}).get("target_seconds")}
    score = edit_score.score(edit, timeline, score_plan, duration, check) if edit else []
    round_ = {"file": out, "identity": edit_review.render_identity(out), "check": check, "score": score,
              "timeline": timeline, "strips": strips, "edit": edit, "ratings": ratings or {},
              "built_at": datetime.datetime.now().isoformat(timespec="seconds")}
    job_id = "export-" + hashlib.sha256(out.encode()).hexdigest()[:24]
    job = {"pid": job_id, "kind": "edit", "state": "edit_done", "version": p.get("_version"), "file": out,
           "clips_dir": p["_clips"], "edit": edit, "shot": "cut", "est_cost": 0, "aspect": p.get("_aspect"),
           "target": score_plan["target"], "score_plan": score_plan, "rounds": [round_], "export": True, "check": check}
    job["archive"] = archive
    job["preview_only"] = archive and "-preview" in os.path.basename(out)
    with V.jobs_lock(d):
        jobs = V.read_jobs(d)
        if not any(j["pid"] == job_id for j in jobs):
            V.write_jobs(d, jobs + [job])
    if not archive:
        _auto_review(d, job_id)


def _start_preview(d, job):
    import edit_engine
    import edit_review
    import edit_score
    import edittools
    import videogen as V

    key = (os.path.realpath(d), job["pid"])
    with LOCK:
        if key in _PREVIEW_WORKERS or job["state"] != "edit_running":
            return
        if not any(j["pid"] == job["pid"] and j["state"] == "edit_running" for j in V.read_jobs(d)):
            return
        _PREVIEW_WORKERS.add(key)

    def run():
        try:
            ff, fp = _tools()
            work = os.path.join(os.path.dirname(job["file"]), "_" + job["pid"])
            score_plan = {**(job.get("score_plan") or {}), "target": job.get("target")}
            rounds = list(job.get("rounds") or [])
            correction = edit_score.opening_revision(job["edit"])
            candidates = [(job["file"], job["edit"], None)]
            if correction is not None:
                revised = os.path.splitext(job["file"])[0] + "-r2.mp4"
                candidates.append((revised, correction, "Removed the flash from the first frame."))
            pending = job.get("revision")
            if pending:
                candidates = [(pending["file"], pending["edit"], pending["reason"])] if len(rounds) == pending["after"] else []
            else:
                candidates = candidates[len(rounds):]
            for out, edit, reason in candidates:
                if os.path.isfile(out):
                    timeline = edit_engine.timeline(edit, job["clips_dir"], project_dir=d, ffprobe=fp)
                else:
                    import knowledge_gate
                    knowledge_gate.require_edit(d, edit, "approved auto-edit plan")
                    timeline = edit_engine.render(edit, job["clips_dir"], out, work, preview=not job.get("export"),
                                                  project_dir=d, ffmpeg=ff, ffprobe=fp, write_map=False)
                project = {"_aspect": job.get("aspect"), "project": {"target_seconds": job.get("target")}}
                check_edit = {**edit, "guide_audio": bool(edit.get("audio") or edit.get("keep_sound")) or None,
                              "_spans": edittools.spans_from_timeline(timeline)}
                chk = edittools.auto_check(d, project, os.path.join(d, "media"), out, check_edit, preview=not job.get("export"))
                score = edit_score.score(edit, timeline, score_plan, edittools.probe(out)["duration"], chk)
                try:
                    earlier = rounds[pending["from_round"]]["timeline"] if pending else None
                    strips = edit_review.frame_strips(out, timeline, score_plan, ff, earlier=earlier)
                except (OSError, subprocess.SubprocessError):
                    strips = []
                rounds.append({"file": out, "identity": edit_review.render_identity(out), "check": chk, "score": score, "reason": reason, "timeline": timeline,
                               "strips": strips, "edit": edit, "built_at": datetime.datetime.now().isoformat(timespec="seconds"),
                               "made_by": "editor" if pending and pending.get("editor") else "studio_edit_engine",
                               "from_round": pending.get("from_round") if pending else None,
                               "change_time": pending.get("change_time") if pending else None})
                rounds[-1]["frames"] = frame_evidence(d, job, rounds[-1])
                if pending and pending.get("room_proposal"):
                    rounds[-1]["room_proposal"] = pending["room_proposal"]
                V.update_job(d, job["pid"], rounds=rounds)
            latest = rounds[-1]
            plan_warning = None
            if pending:
                if pending.get("editor"):
                    rounds[pending["from_round"]]["review"]["revision"] = f"Applied in Version {len(rounds)}."
                for note in job.get("pins") or []:
                    if note["id"] in pending.get("notes", []):
                        note.update(state="built", result_round=len(rounds) - 1)
                with LOCK:
                    f = os.path.join(edit_model.edit_dir(d, job.get("version")), "plan.json")
                    plan = _json(f) or {}
                    if (plan.get("status") == "approved" and job.get("plan_ref") == _plan_ref(plan)
                            and (_latest_preview(d, job.get("version")) or {}).get("pid") == job["pid"]):
                        notes = plan.setdefault("notes", [])
                        note = f"Round {len(rounds)}: {pending['reason']}"
                        if note not in notes:
                            notes.append(note)
                        plan["preview_edit"] = latest["edit"]
                        try:
                            summary = edit_plan.render_md(plan)
                            _write_json(f, plan)
                            atomic_write(os.path.join(os.path.dirname(f), "plan.md"), summary)
                        except (OSError, ValueError, TypeError, KeyError):
                            plan_warning = "The revision is ready. Studio couldn’t update the written plan."
            V.update_job(d, job["pid"], state="edit_done", file=latest["file"], check=latest["check"], rounds=rounds,
                         pins=job.get("pins") or [], revision=None, error=plan_warning)
        except Exception as e:
            if job.get("revision"):
                earlier = job["rounds"]
                pending = job["revision"]
                if pending.get("editor"):
                    earlier[pending["from_round"]]["review"]["revision"] = "Revised preview could not be built."
                V.update_job(d, job["pid"], state="edit_done", error="The revised preview failed. The earlier round is still available.",
                             rounds=earlier, revision=None)
            else:
                V.update_job(d, job["pid"], state="edit_failed", error=str(e)[-400:])
        finally:
            with LOCK:
                _PREVIEW_WORKERS.discard(key)
            _auto_review(d, job["pid"])

    threading.Thread(target=run, daemon=True).start()


def _auto_review(d, job_id):
    import room
    import videogen as V

    # The Room must already be set up. Starting Studio does not trigger a setup smoke call.
    setup = _json(os.path.join(room.TEAM, "setup.json")) or {}
    if not setup.get("ok") or room.paused():
        return
    # Ignore jobs from another project version currently closed in Studio.
    try:
        _, p, _, _, _ = _ctx(os.path.basename(d))
    except (OSError, ValueError, SystemExit):
        return
    job = next((j for j in V.read_jobs(d) if j["pid"] == job_id and j["state"] == "edit_done"), None)
    if job and not job.get("archive") and job.get("version") == p.get("_version"):
        for index, round_ in enumerate(job.get("rounds") or []):
            if round_.get("built_at") and not round_.get("review"):
                start_editor_review(os.path.basename(d), {"job": job_id, "round": index}, automatic=True)
                break


def resume_previews():
    import videogen as V

    for pid in os.listdir(lgc.PROJ):
        d = os.path.join(lgc.PROJ, pid)
        try:
            for job in V.read_jobs(d):
                if job.get("kind") != "edit":
                    continue
                rounds = job.get("rounds") or []
                interrupted = [r for r in rounds if (r.get("review") or {}).get("status") == "running"]
                if interrupted:
                    for round_ in interrupted:
                        round_["review"] = {"status": "error", "reply": "Studio restarted during Editor review. Try again."}
                    V.update_job(d, job["pid"], rounds=rounds)
                if job["state"] == "edit_running":
                    _start_preview(d, job)
                elif job["state"] == "edit_done" and not interrupted:
                    _auto_review(d, job["pid"])
        except (OSError, ValueError) as e:
            print(f"Could not resume edit previews for {pid}: {e}", file=sys.stderr)


def _latest_preview(d, version):
    import videogen as V

    return next((j for j in reversed(V.read_jobs(d)) if j.get("kind") == "edit" and j.get("version") == version and not j.get("export")), None)


def _job_for_review(d, version, job_id):
    import videogen as V

    return next((job for job in reversed(V.read_jobs(d)) if job.get("kind") == "edit" and
                 job.get("version") == version and job.get("pid") == job_id), None)


def round_for_file(d, p, file):
    import videogen as V

    for job in reversed(V.read_jobs(d)):
        if job.get("kind") != "edit" or job.get("version") != p.get("_version"):
            continue
        for index, round_ in enumerate(job.get("rounds") or []):
            if round_.get("file") == file:
                return round_, _round_edit(job, index)
    return {}, None


def ratings_for_round(d, p, job_id, index):
    job = _job_for_review(d, p.get("_version"), job_id)
    rounds = (job or {}).get("rounds") or []
    if type(index) is int and 0 <= index < len(rounds):
        return rounds[index].get("ratings") or {}
    return {}


def cut_snapshot(d, p, job_id, index):
    job = _job_for_review(d, p.get("_version"), job_id)
    rounds = (job or {}).get("rounds") or []
    if type(index) is not int or not 0 <= index < len(rounds):
        return None
    round_ = rounds[index]
    return _round_edit(job, index) if os.path.isfile(round_.get("file") or "") else None


def preview_state(pid):
    d, p, _, _, _ = _ctx(pid)
    job = _latest_preview(d, p.get("_version"))
    return _review_state(d, job) if job else None


def review_states(d, p):
    import videogen as V

    return [_review_state(d, job) for job in reversed(V.read_jobs(d))
            if job.get("kind") == "edit" and job.get("version") == p.get("_version")]


def _review_state(d, job):
    import edit_review

    rounds = job.get("rounds") or []
    reviewing = (os.path.realpath(d), job["pid"]) in _REVIEW_WORKERS
    return {"state": job["state"], "file": job["file"] if rounds or job["state"] == "edit_done" else None,
            "error": job.get("error"), "check": job.get("check"), "preview_only": job.get("preview_only", False),
            "job": job["pid"], "reviewing": reviewing, "export": bool(job.get("export")),
            "rounds": [{**{k: r.get(k) for k in ("file", "score", "reason", "strips", "review", "timeline", "check", "checker",
                                                  "made_by", "checker_required", "built_at", "from_round", "change_time", "seen", "watched", "approved", "note_review", "ratings", "frames")},
                        "gates": edit_review.cut_gates(r)} for r in rounds],
            "kept_round": job.get("kept_round", len(rounds) - 1),
            "pins": job.get("pins") or [], "timeline": rounds[-1]["timeline"] if rounds else None}


def _round_edit(job, index):
    import edit_score
    rounds = job["rounds"]
    edit = job.get("edit")
    return rounds[index].get("edit") or ((edit_score.opening_revision(edit) or edit) if edit and index == 1 else edit)


def _queue_review_revision(d, job, index, edit, reason, when, notes=(), editor=False, room_proposal=None):
    import videogen as V
    rounds = job["rounds"]
    path = os.path.join(os.path.dirname(job["file"]), f'{job["pid"]}-r{len(rounds)+1}.mp4')
    pending = {"after": len(rounds), "file": path, "edit": edit, "reason": reason, "from_round": index,
               "change_time": when, "notes": list(notes), "editor": editor}
    if room_proposal:
        pending["room_proposal"] = room_proposal
    updated = V.update_job(d, job["pid"], state="edit_running", revision=pending, error=None,
                           kept_round=job.get("kept_round", len(rounds) - 1))
    _start_preview(d, updated)
    return {"ok": True, "msg": f"Building Version {len(rounds) + 1}."}


def _room_cut(d, p, job_id, index):
    import edit_review

    job = _job_for_review(d, p.get("_version"), job_id)
    rounds = (job or {}).get("rounds") or []
    if type(index) is not int or not 0 <= index < len(rounds):
        raise ValueError("Open a finished cut in Studio first.")
    round_ = rounds[index]
    file = round_["file"]
    render_root = os.path.realpath(os.path.join(p["_vroot"], "renders"))
    identity = edit_review.render_identity(file)
    if (not os.path.realpath(file).startswith(render_root + os.sep) or not identity
            or (round_.get("identity") and round_["identity"] != identity)):
        raise ValueError("That render changed or is missing. Open the cut again before requesting an edit.")
    return job, round_, identity


def room_cut_context(pid, job_id, index, playhead):
    """Capture the actual render behind the player's version and time."""
    d, p, *_ = _ctx(pid)
    job, round_, identity = _room_cut(d, p, job_id, index)
    timeline = round_["timeline"]
    if type(playhead) not in (int, float) or not math.isfinite(playhead):
        raise ValueError("The cut’s playhead is unavailable.")
    label = os.path.basename(round_["file"]) if job.get("export") else f"Version {index + 1}"
    return {"job": job["pid"], "round": index, "identity": identity, "label": label,
            "playhead": round(min(max(playhead, 0), timeline["length"]), 3), "length": timeline["length"],
            "strips": [os.path.relpath(row["file"], d) for row in (round_.get("strips") or [])[:8]
                       if os.path.realpath(row["file"]).startswith(os.path.realpath(d) + os.sep)],
            "segments": [{"clip": os.path.basename(seg["clip"]), "start": seg["land"], "end": seg["end"],
                          "effects": seg.get("effects") or []}
                         for seg in timeline["segments"][:30]]}


CUT_ACTIONS = ("trim_cut", "remove_cut_effect")


def _room_effect_edit(edit, timeline, args):
    import edit_notes
    import edit_review

    time, effect = args.get("time"), args.get("effect")
    if (type(time) not in (int, float) or not math.isfinite(time) or not 0 <= time <= timeline["length"]
            or not isinstance(effect, str) or effect not in edit_review.REMOVABLE_EFFECTS):
        raise ValueError("Choose a supported effect and its time on this cut.")
    matches = [(i, event["t"]) for i, track in enumerate(timeline["segments"]) for event in track["effects"]
               if event["key"] == effect and abs(time - event["t"]) <= 0.1]
    if len(matches) != 1:
        raise ValueError("The effect couldn’t be located at that time. Choose its exact marker on this version.")
    index, when = matches[0]
    revised = edit_review.revised_edit(edit, [{"strip": 1, "segment": index, "effect": effect}],
                                     {"action": "remove_effect", "strip": 1})
    if revised is None:
        raise ValueError("This effect can’t be removed from the recorded edit.")
    name = edit_notes.EFFECT_NAMES.get(effect, (effect.replace("_", " "),))[0]
    if effect == "punch" and edit["segments"][index].get("burst"):
        name = "zoom-blur burst and punch"
    title = f"Remove {name} at {when:.2f} s"
    return revised, when, title, f"{title}. Keep the shot timing.", {"time": when, "effect": effect}


def _room_cut_change(directory, clips_dir, round_, edit, operation, args):
    import edit_engine
    import edit_notes

    if operation == "remove_cut_effect":
        return _room_effect_edit(edit, round_["timeline"], args)
    pin = edit_notes.pin(round_["timeline"], edit, args.get("start"), args.get("end"))
    if not pin or "end" not in pin:
        raise ValueError("Choose a valid start and end inside this cut.")
    start, end = pin["time"], pin["end"]
    try:
        revised = edit_notes.trim_range(edit, directory, clips_dir, start, end, _tools()[1])
    except (OSError, edit_engine.RenderError) as exc:
        raise ValueError(str(exc)) from None
    return (revised, start, f"Trim {start:.2f}–{end:.2f} s", edit_notes.trim_description(revised, start, end),
            {"start": start, "end": end})


def room_edit(pid, cut, operation, args, proposal=None):
    """Validate a Room edit, or queue the same change when Grace applies its card."""
    if operation not in CUT_ACTIONS:
        raise ValueError("This edit isn’t available in the Room.")
    d, p, *_ = _ctx(pid)
    index = cut["round"]
    with LOCK:
        job, round_, identity = _room_cut(d, p, cut["job"], index)
        if identity != cut["identity"]:
            raise ValueError("This cut changed since the Room saw it. Open the current cut and ask again.")
        pending = job.get("revision") or {}
        if proposal and (pending.get("room_proposal") == proposal
                         or any(row.get("room_proposal") == proposal for row in job["rounds"])):
            return {"ok": True, "already": True, "msg": "This revision was already started."}
        if proposal and (job["state"] != "edit_done" or (os.path.realpath(d), job["pid"]) in _REVIEW_WORKERS):
            raise ValueError("Wait for the current build or Editor review to finish.")
        edit = _round_edit(job, index)
        if not edit:
            raise ValueError("This cut needs its editable timeline before Studio can revise it.")
        revised, when, title, detail, action = _room_cut_change(
            d, job["clips_dir"], round_, edit, operation, args)
        if proposal:
            return _queue_review_revision(d, job, index, revised, detail, when, room_proposal=proposal)
        return {"action": action, "title": title, "detail": detail}


def _cut_report(pid, round_, edit):
    """AGE-461 item 6: the measured six-dimension cut check for this round's render, as {"text", "sheets"}; None when it cannot be made
    (the review then goes ahead without it, as before)."""
    try:
        import cut_check
        shots = _ctx(pid)[2]
        rep = cut_check.report(round_["file"], round_.get("timeline"), edit, shots)
        round_["cut_check"] = {k: rep[k] for k in ("render", "length", "dimensions", "joins_sheets")}
        return {"text": "\n".join(cut_check.lines(rep)), "sheets": rep.get("joins_sheets") or []}
    except Exception:
        return None


def room_edit_statuses(pid):
    import edit_review
    import videogen

    d, p, *_ = _ctx(pid)
    status = {}
    for job in videogen.read_jobs(d):
        if job.get("kind") != "edit" or job.get("version") != p.get("_version"):
            continue
        for index, round_ in enumerate(job.get("rounds") or []):
            proposal = round_.get("room_proposal")
            identity = round_.get("identity")
            if proposal and identity and identity == edit_review.render_identity(round_["file"]):
                status[proposal] = {"state": "ready", "round": index}
        pending = (job.get("revision") or {}).get("room_proposal")
        if pending:
            status[pending] = {"state": "started"}
    return status


def _review_notes(pid, d, job, rounds, index, notes):
    import edit_review
    import videogen as V

    key = (os.path.realpath(d), job["pid"])
    current = rounds[index]
    _REVIEW_WORKERS.add(key)

    def run():
        try:
            reply = edit_review.editor_review(
                pid, d, current.get("strips") or [], current.get("score") or [],
                timeline=current["timeline"], edit=_round_edit(job, index), notes=notes)
            current["note_review"] = {"status": reply["status"], "reply": reply["reply"],
                                      "note_ids": [n["id"] for n in notes]}
        except Exception:
            current["note_review"] = {"status": "error", "reply": "Editor feedback on these notes could not be saved."}
        finally:
            with LOCK:
                try:
                    V.update_job(d, job["pid"], rounds=rounds)
                finally:
                    _REVIEW_WORKERS.discard(key)

    threading.Thread(target=run, daemon=True).start()


def review_action(pid, body):
    import edit_notes
    import edit_review
    import videogen as V

    d, p, _, _, edir = _ctx(pid)
    index, action = body.get("round"), body.get("action")
    with LOCK:
        job = _job_for_review(d, p.get("_version"), body.get("job"))
        rounds = (job or {}).get("rounds") or []
        if not job or body.get("job") != job["pid"] or type(index) is not int or not 0 <= index < len(rounds):
            return {"ok": False, "msg": "Choose a finished preview version."}
        if job["state"] != "edit_done" or (os.path.realpath(d), job["pid"]) in _REVIEW_WORKERS:
            return {"ok": False, "msg": "Wait for the current build or Editor review to finish."}
        current = rounds[index]
        if current.get("identity") and current["identity"] != edit_review.render_identity(current["file"]):
            return {"ok": False, "msg": "The render file changed. Export it again before reviewing or approving it."}
        pins = job.get("pins") or []
        edit = _round_edit(job, index)
        if action in ("seen", "watched"):
            current["seen"] = True
            if action == "watched":
                current["watched"] = True
            V.update_job(d, job["pid"], rounds=rounds)
        elif action == "rate_move":
            cid, rating = body.get("card"), body.get("rating")
            if (rating not in ("liked", "okay", "disliked") or not isinstance(cid, str)
                    or not any(cid in (segment.get("moves") or []) for segment in (edit or {}).get("segments", []))):
                return {"ok": False, "msg": "Choose a technique used in this version."}
            current.setdefault("ratings", {})[cid] = rating
            V.update_job(d, job["pid"], rounds=rounds)
        elif action in ("keep", "approve"):
            if action == "approve":
                if not current.get("watched"):
                    return {"ok": False, "msg": "Watch this version before approving it."}
                current["approved"] = datetime.datetime.now().isoformat(timespec="seconds")
                import approvals
                current["approved_by"] = approvals.stamp(approvals.of(body))
            previous = job.get("kept_round")
            V.update_job(d, job["pid"], kept_round=index, rounds=rounds)
            try:                           # AGE-418: which edit version Grace kept, approved or went back to
                import debrief
                debrief.log_signal(d, "edit_version", action=action, round=index, previous=previous)
            except OSError:
                pass
        elif action == "verdict":
            note = next((n for n in pins if n["id"] == body.get("id") and n.get("result_round") == index), None)
            if note is None or body.get("verdict") not in ("Fixed", "Still open"):
                return {"ok": False, "msg": "That note does not belong to this version."}
            note["verdict"] = body["verdict"]
            current["open_notes"] = [n["id"] for n in pins if n.get("result_round") == index and n.get("verdict") == "Still open"]
            V.update_job(d, job["pid"], pins=pins, rounds=rounds)
        elif action == "pin":
            pin = edit_notes.pin(current["timeline"], edit, body.get("time"), body.get("end"))
            if pin is None or len(pins) >= 200:
                return {"ok": False, "msg": "Choose a valid time or a range of at least one frame inside this version."}
            pins.append({**pin, "id": len(pins) + 1, "round": index, "state": "draft", "text": ""})
            V.update_job(d, job["pid"], pins=pins)
        elif action in ("save", "leave"):
            note = next((n for n in pins if n["id"] == body.get("id") and n["round"] == index and
                         n["state"] in ("draft", "answered")), None)
            if note is None:
                return {"ok": False, "msg": "That note can no longer be changed."}
            if action == "save":
                text, trim = body.get("text"), body.get("trim", note.get("trim", False))
                if type(trim) is not bool or (trim and "end" not in note):
                    return {"ok": False, "msg": "Choose a time range before asking for a trim."}
                if not isinstance(text, str) or (not text.strip() and not trim):
                    return {"ok": False, "msg": "Say what should change."}
                note.update(text=" ".join(text.split())[:750], trim=trim, state="draft")
                note.pop("answer", None)
            else:
                note["state"] = "left"
            V.update_job(d, job["pid"], pins=pins)
        elif action in ("answer", "make"):
            states = ("draft", "answered") if action == "answer" else ("answered",)
            notes = [n for n in pins if n["round"] == index and n["state"] in states and (n["text"] or n.get("trim"))]
            if not notes:
                return {"ok": False, "msg": "Write and save a note first."}
            current_review = (current.get("review") or {}).get("proposal") or {}
            blocked = [s.get("segment") for s in current.get("strips") or [] if s.get("strip") == current_review.get("strip")]
            replies, revised = edit_notes.answer(
                notes, edit, d, job["clips_dir"], measures=measure.load(edir)["clips"],
                flaws=edit_repair.load(edir), peak=(job.get("score_plan") or {}).get("peak"), blocked=blocked, ffprobe=_tools()[1])
            if action == "answer":
                for note, reply in zip(notes, replies):
                    note.update(state="answered", answer=reply)
                V.update_job(d, job["pid"], pins=pins)
                editorial = [n for n in notes if not n.get("trim")]
                if editorial:
                    _review_notes(pid, d, job, rounds, index, editorial)
                    return {"ok": True, "msg": "Your notes are saved. The Editor is reading them."}
                return {"ok": True, "msg": "Trim checked. Review the proposed change before making the next version."}
            else:
                if any(n["round"] == index and n["state"] == "draft" for n in pins):
                    return {"ok": False, "msg": "Answer all pins or leave them before making the version."}
                if any(n.get("answer") != r for n, r in zip(notes, replies)):
                    return {"ok": False, "msg": "The answer changed. Send the notes again before building."}
                changes = [r for r in replies if r["kind"] == "apply"]
                if not changes:
                    return {"ok": False, "msg": "These notes need a decision before Studio can build."}
                reason = " ".join(r["detail"] for r in changes) if "end" in changes[0] else (
                    f"Your notes at {changes[0]['time']:.2f} s. " + " ".join(r["detail"] for r in changes))
                return _queue_review_revision(d, job, index, revised, reason, changes[0]["time"], [r["id"] for r in changes])
        elif action == "make_editor":
            review = current.get("review") or {}
            proposal = review.get("proposal") or {}
            revised = edit_review.revised_edit(edit, current.get("strips") or [], proposal) if edit else None
            if not revised or not review.get("can_build"):
                return {"ok": False, "msg": "The Editor's suggestion needs an editing decision."}
            if len(rounds) >= 3:
                return {"ok": False, "msg": "The Editor's three-round limit has been reached."}
            strip = next(s for s in current["strips"] if s["strip"] == proposal["strip"])
            reason = f"Editor suggestion at {proposal['time']:.2f} s. Removed {strip['label']}."
            return _queue_review_revision(d, job, index, revised, reason, proposal["time"], editor=True)
        else:
            return {"ok": False, "msg": "Unknown review action."}
    return {"ok": True, "msg": "Saved."}


def start_editor_review(pid, body, automatic=False):
    import edit_review
    import videogen as V

    d, p, _, _, edir = _ctx(pid)
    index = body.get("round")
    with LOCK:
        job = _job_for_review(d, p.get("_version"), body.get("job"))
        if not job or job["pid"] != body.get("job") or job["state"] != "edit_done":
            return {"ok": False, "msg": "Open the latest finished preview first."}
        rounds = job.get("rounds") or []
        if type(index) is not int or not 0 <= index < len(rounds):
            return {"ok": False, "msg": "Choose a preview round."}
        key = (os.path.realpath(d), job["pid"])
        if key in _REVIEW_WORKERS:
            return {"ok": False, "msg": "The Editor is already reviewing this preview."}
        round_ = rounds[index]
        if automatic and (round_.get("review") or not round_.get("built_at")):
            return {"ok": False, "msg": "The automatic review was already attempted."}
        if (round_.get("review") or {}).get("status") == "done":
            return {"ok": False, "msg": "The Editor has already reviewed this round."}
        round_["review"] = {"status": "running", "reply": "The Editor is reviewing this cut."}
        V.update_job(d, job["pid"], rounds=rounds)
        _REVIEW_WORKERS.add(key)

    def run():
        try:
            if not round_.get("strips") or any("segment" not in s for s in round_["strips"]):
                round_["strips"] = edit_review.frame_strips(round_["file"], round_["timeline"],
                                                            job.get("score_plan") or {}, _tools()[0])
            frames = round_.get("frames") or {}
            mode_now = FR.cut_mode(FR.read_ledger(edit_model.edit_dir(d, job.get("version"))), _lineage(job))
            if not frames.get("complete") or frames.get("mode") != mode_now:
                round_["frames"] = frames = frame_evidence(d, job, round_, mode_now)
                V.update_job(d, job["pid"], rounds=rounds)
            cut_report = _cut_report(pid, round_, _round_edit(job, index))
            round_["review"] = edit_review.editor_review(
                pid, d, round_["strips"], round_["score"], timeline=round_["timeline"], edit=_round_edit(job, index),
                notes=[n for n in job.get("pins") or [] if n.get("result_round") == index or n["round"] == index],
                fight_cues=fight_wiring.beat_map(d) if fight_wiring.enabled(p) else None, frames=frames, cut_report=cut_report)
            reviewed = round_["review"].get("frames") or {}
            if round_["review"].get("status") == "done" and reviewed.get("complete"):
                outcome = ("%d findings" % len(round_["review"].get("findings") or [])) if round_["review"].get("findings") else "no issue raised"
                FR.record_review(edit_model.edit_dir(d, job.get("version")), frames["lineage"], frames["cut"],
                                 frames.get("clips") or [], outcome, reviewed.get("opened"), index)
            round_["checker_required"] = True
            round_["checker"] = edit_review.independent_cut_check(
                d, round_.get("strips") or [], round_.get("timeline") or {}, round_.get("made_by") or "studio_edit_engine", cut_report=cut_report)
            # AGE-461 item 7: score the anchor cut in the same round; a moved standard means this round's verdict cannot be trusted
            try:
                import anchor_cut
                anchor = anchor_cut.check_round(d, round_.get("made_by") or "studio_edit_engine")
            except Exception:
                anchor = None
            if anchor:
                round_["anchor"] = anchor
                if anchor.get("drifted") and round_["checker"].get("status") == "done":
                    round_["checker"] = {"status": "error", "verdict": "not_run", "maker": round_["checker"].get("maker"), "reviewer": "independent_checker",
                                         "summary": "The standard moved: " + "; ".join(anchor["reasons"]) + ". Run the check again."}
            review = round_["review"]
            proposal = review.get("proposal") or {}
            if proposal:
                edit = _round_edit(job, index)
                revised = edit_review.revised_edit(edit, round_["strips"], proposal) if edit else None
                review["can_build"] = revised is not None and len(rounds) < 3
                review["revision"] = ("Ready to build if you choose Make Version." if review["can_build"] else
                                      "This suggestion needs an editing decision.")
            V.update_job(d, job["pid"], rounds=rounds)
        except Exception:
            round_["review"] = {"status": "error", "reply": "Studio could not finish the Editor review. Try again."}
            V.update_job(d, job["pid"], rounds=rounds)
        finally:
            with LOCK:
                _REVIEW_WORKERS.discard(key)
            if automatic:
                _auto_review(d, job["pid"])

    threading.Thread(target=run, daemon=True).start()
    return {"ok": True, "msg": "The Editor is reviewing this round."}


def approve(pid, body, build_preview=False):
    d, p, shots, media, edir = _ctx(pid)
    f = os.path.join(edir, "plan.json")
    plan = _json(f)
    if not plan:
        return {"ok": False, "msg": "No plan yet."}
    act = body.get("action")
    now = datetime.datetime.now().isoformat(timespec="minutes")
    if act == "approve":
        if reason := lgc.production_prerequisite(d, p, shots):
            return {"ok": False, "msg": reason}
        if not (plan.get("draft_edit") or {}).get("segments"):
            return {"ok": False, "msg": "Draft the plan again before approving it."}
        plan["status"], plan["approved"] = "approved", now.replace("T", " ")
        import approvals
        plan["approved_by"] = approvals.stamp(approvals.of(body))
        msg = "Plan approved."
    elif act == "change":
        txt = " ".join(str(body.get("text") or "").split())[:1000]
        if not txt:
            return {"ok": False, "msg": "Say what to change."}
        plan["status"] = "change_asked"
        plan.setdefault("changes", []).append({"text": txt, "date": now.replace("T", " ")})
        msg = "Saved. The plan stays a draft; the Editor redrafts it with your words."
    elif act == "notyet":
        plan["status"] = "not_yet"
        msg = "Left as a draft."
    else:
        return {"ok": False, "msg": "unknown action"}
    with LOCK:
        if act == "approve":
            latest = _json(f) or {}
            if _plan_ref(latest) != _plan_ref(plan):
                return {"ok": False, "msg": "The plan changed. Open the new draft before approving it."}
            edit = _approved_edit(p, edir, plan)
            path = edit_model.edit_file(d, p.get("_version"))
            if edit_model.read(path) != edit:
                edit_model.write(path, edit, recover=True)
        _write_json(f, plan)
        open(os.path.join(edir, "plan.md"), "w", encoding="utf-8").write(edit_plan.render_md(plan))
        if act == "approve" and build_preview:
            job = _queue_preview(d, p, edir, plan, edit=edit)
            _start_preview(d, job)
            msg = {"edit_running": "Plan approved. Building the preview.",
                   "edit_done": "The preview is ready.",
                   "edit_failed": "The preview failed. See the edit plan for details."}[job["state"]]
    return {"ok": True, "msg": msg, "status": plan["status"]}


def card_view(pid):
    """What the plan card shows, in plain words (R17): no ids, paths or JSON unless details are opened."""
    d, p, shots, media, edir = _ctx(pid)
    plan = _json(os.path.join(edir, "plan.json"))
    sng = _json(os.path.join(edir, "song.json"))
    st = settings(pid)
    out = {"direction": st.get("direction") or "", "direction_from": st.get("direction_from"), "deck_style": st.get("deck_style"),
           "style_words": edit_plan.STYLE_WORDS.get(st.get("deck_style"), ""), "style_from": st.get("style_from"), "keep_clip_sound": bool(st.get("keep_clip_sound")),
           "styles": [{"id": k, "words": v} for k, v in edit_plan.STYLE_WORDS.items()],
           "song": None, "songs": [os.path.basename(x) for x in song_candidates(d, media)], "plan": None}
    if sng:
        out["song"] = {"file": sng["file"], "tempo": sng["tempo"], "beats": sng["beats"], "half_beats": sng.get("half_beats") or [],
                       "duration": sng["duration"], "loudest": sng["loudest"], "loudness": sng.get("loudness_db") or [], "rate": sng.get("loudness_rate", 10),
                       "from_bank": bool(sng.get("from_bank"))}
    if plan:
        def mv(m):
            if not m:
                return None
            tag = {"direction": "your direction", "signature": "signature", "exploration": "trying something new"}.get(m.get("by"), "")
            return {"name": f"{m.get('zh')} {m.get('en')}", "why": m.get("why"), "label": m.get("label"), "tag": tag}
        secs = []
        for s in plan["sections"]:
            secs.append({"name": s["name"], "feeling": s["feeling"], "start": s["start"], "end": s["end"], "peak": s.get("peak"),
                         "shots": [{"shot": x.get("label") or x["shot"], "words": x["words"], "beats": x["beats"], "seconds": round(x["end"] - x.get("land", x["start"]), 1), "start": x["start"], "land": x.get("land", x["start"]), "end": x["end"],
                                    "into_from": x["start"] if x.get("transition_beats") else None,
                                    "into": mv(x.get("transition_in")), "moves": [mv(m) for m in x["moves"]],
                                    "repairs": [edit_repair.plain(r["flaw"] + ": " + r["words"]) for r in x["repairs"]]} for x in s["shots"]]})
        out["plan"] = {"status": plan["status"], "made": plan["made"].replace("T", " "), "approved": plan.get("approved"), "story": plan["story"],
                       "direction": plan["direction"], "style_words": plan["style_words"], "opening": plan["opening"], "peak": plan["peak"],
                       "placeholder": plan["placeholder"], "length": plan["length"], "sections": secs,
                       "mode": plan.get("mode"), "mode_line": plan.get("mode_line") or "", "direction_echo": plan.get("direction_echo") or "",
                       "song_length": plan.get("song_length"), "review": plan.get("review") or [], "offers": plan.get("offers") or [],
                       "look": {k: v for k, v in (plan.get("look") or {}).items() if k != "name"} or None,
                       "signature": {k: v for k, v in (plan.get("signature") or {}).items() if k != "card"} or None,
                       "exploration": {k: v for k, v in (plan.get("exploration") or {}).items() if k != "card"} or None,
                       "repairs": [{"shot": r.get("label") or r["shot"], "text": edit_repair.plain(r["flaw"] + ": " + r["words"]), "fix": r["fix"],
                                    "window": r.get("window"), "by": r.get("found_by")} for r in plan["repairs"]],
                       "gaps": plan["gaps"], "notes": plan.get("notes") or [], "changes": plan.get("changes") or [],
                       "sheets": [dict(x, file=os.path.join(edir, x["file"])) for x in plan.get("sheets") or []]}
    out["inbox"] = inbox_list(pid)
    out["bank"] = bank_view(pid)
    return out


# ---------------------------------------------------------------- inbox (R16)

SHOT_RX = re.compile(r"(?:^|[^A-Za-z0-9])([Ss]\d{1,3}[a-z]?)(?=$|[^A-Za-z0-9])")


def match_shot(name, shot_ids):
    """The shot a dropped file belongs to, by its name: the shot id as a word (jiuweihu4_S02.mp4, 'S02 take 2.mov',
    s02.mp4). None when the name has no shot id, or two different ones."""
    stem = os.path.splitext(os.path.basename(name))[0]
    ids = {i.upper(): i for i in shot_ids}
    hits = []
    for m in SHOT_RX.finditer(stem):
        k = m.group(1).upper()
        if k in ids and ids[k] not in hits:
            hits.append(ids[k])
        elif k not in ids:
            k2 = re.sub(r"^S0*", "S", k)
            for i in shot_ids:
                if re.sub(r"^S0*", "S", i.upper()) == k2 and i not in hits:
                    hits.append(i)
    return hits[0] if len(hits) == 1 else None


def inbox_list(pid):
    d, p, shots, media, edir = _ctx(pid)
    ib = os.path.join(media, "inbox")
    ids = [s["id"] for s in shots]
    out = []
    if os.path.isdir(ib):
        for f in sorted(os.listdir(ib)):
            if f.lower().endswith(VIDEO):
                out.append({"file": f, "shot": match_shot(f, ids)})
    return out


def inbox_file(pid, body):
    """Files inbox videos as takes: by name, or the one file Grace matched to a shot."""
    d, p, shots, media, edir = _ctx(pid)
    ids = [s["id"] for s in shots]
    ib = os.path.join(media, "inbox")
    todo = []
    if body.get("file"):
        if body.get("shot") not in ids:
            return {"ok": False, "msg": "Pick the shot this clip is for."}
        todo = [(os.path.basename(body["file"]), body["shot"])]
    else:
        todo = [(x["file"], x["shot"]) for x in inbox_list(pid) if x["shot"]]
    done = []
    with LOCK:
        for f, sid in todo:
            src = os.path.join(ib, f)
            if not os.path.exists(src):
                continue
            os.makedirs(p["_clips"], exist_ok=True)
            ext = os.path.splitext(f)[1].lower()
            n = 1
            while glob.glob(os.path.join(p["_clips"], f"{sid}_v{n}_*")):
                n += 1
            dst = os.path.join(p["_clips"], f"{sid}_v{n}_inbox{ext}")
            shutil.move(src, dst)
            tp = os.path.join(d, "takes.csv")
            with take_lock(tp):
                new = not os.path.exists(tp)
                with open(tp, "a", newline="", encoding="utf-8") as fh:
                    w = csv.writer(fh)
                    if new:
                        w.writerow(["date", "shot", "type", "tool", "model", "prompt_ref", "cost_usd", "credits", "keeper", "failure_reasons", "file", "version"])
                    w.writerow([datetime.date.today().isoformat(), sid, "video", "inbox", "", f"filed from the inbox ({f})", "0", "", "", "",
                                os.path.basename(dst), p.get("_version") or ""])
            done.append(f"{f} -> {sid} take {os.path.basename(dst)}")
    left = [x["file"] for x in inbox_list(pid)]
    return {"ok": True, "msg": (f"Filed {len(done)}: " + "; ".join(done)) if done else "Nothing to file.", "left": left}


def main(argv):
    if len(argv) < 3 or argv[1] != "plan":
        sys.exit(__doc__)
    import ui
    pid = argv[2]
    st = ui.state(pid)
    r = make_plan(pid, [i["file"] for i in st["cut"]["items"] if not i.get("fixed")], print)
    if not r["ok"]:
        sys.exit(r["msg"])
    print(edit_plan.render_md(r["plan"]))


if __name__ == "__main__":
    main(sys.argv)
