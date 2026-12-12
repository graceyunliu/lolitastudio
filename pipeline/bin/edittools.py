"""Edit-gate tools: the export check and HyperFrames title cards (added 2026-11-27).

lgc.py check <id> [render] [--platform tiktok] [--frames full|fast|none]
    Also runs the frame review (bin/frame_review.py): complete numbered contact sheets of every frame (or 2 a second with
    --frames fast) in media/qc/<render>/frames, and the hard jumps, still runs and flashes to look at.
    Checks a render before posting: platform spec, black and frozen spans mapped to shots, sound,
    caption positions against the app's UI, and a contact sheet with the UI shaded. Writes
    media/qc/<render>-check.txt and media/qc/<render>-safe-<platform>.jpg. Exit 1 if anything fails.
    Platform specs and safe zones come from ffmpeg-skill (kajisho5/ffmpeg-skill, MIT, v4.17.0,
    scripts/_platforms.py). The full skill is vendored in pipeline/tools/ffmpeg-skill for the editor
    seat; it needs Python 3.10+ and a real ffprobe, so Studio runs this 3.9 version instead.

lgc.py card <id> --title T [--sub S] [--seal C] [--bg CLIP] [--from SEC] [--dur SEC] [--name N]
    A title or end card rendered with HyperFrames (heygen-com/hyperframes, Apache-2.0, CLI pinned
    0.9.102) from templates/titlecard: vertical calligraphy title (Ma Shan Zheng), subtitle, red seal,
    over a few seconds of a clip or render. Needs Node 22+. Writes media/cards/<name>.mp4.
    Telemetry is off (HYPERFRAMES_NO_TELEMETRY, DO_NOT_TRACK).

Python 3.9 compatible.
"""
import html, json, os, re, shutil, subprocess, sys
import studio_config
import studio_files

# platform specs and UI safe zones, from ffmpeg-skill scripts/_platforms.py (MIT)
PLATFORMS = {
    "tiktok": {"title": "TikTok", "max_duration": 600, "aspects": ["9:16", "1:1"], "min_short": 1080, "fps_max": 60,
               "codecs": ["h264", "hevc"], "lufs": -14, "lufs_tol": 2.0, "tp": -1.0,
               "safe": {"top": 0.10, "bottom": 0.22, "left": 0.05, "right": 0.14}},
    "reels": {"title": "Instagram Reels", "max_duration": 90, "aspects": ["9:16", "4:5", "1:1"], "min_short": 1080, "fps_max": 60,
              "codecs": ["h264", "hevc"], "lufs": -14, "lufs_tol": 2.0, "tp": -1.0,
              "safe": {"top": 0.08, "bottom": 0.20, "left": 0.05, "right": 0.12}},
    "shorts": {"title": "YouTube Shorts", "max_duration": 180, "aspects": ["9:16", "1:1"], "min_short": 1080, "fps_max": 60,
               "codecs": ["h264", "hevc", "vp9", "av1"], "lufs": -14, "lufs_tol": 2.0, "tp": -1.0,
               "safe": {"top": 0.08, "bottom": 0.18, "left": 0.05, "right": 0.12}},
}
PLATFORMS["release"] = {"title": "a 16:9 release", "max_duration": 600, "aspects": ["16:9"], "min_short": 720, "fps_max": 60,
                        "codecs": ["h264", "hevc"], "lufs": -14, "lufs_tol": 2.0, "tp": -1.0,
                        "safe": {"top": 0.05, "bottom": 0.05, "left": 0.05, "right": 0.05}}
HF_VERSION = "0.9.102"


def _run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(f):
    """ffmpeg -i parse (the bundled ffprobe is a stand-in, so read ffmpeg's own header)."""
    err = _run(["ffmpeg", "-hide_banner", "-nostdin", "-i", f]).stderr
    info = {"duration": None, "vcodec": None, "pix_fmt": None, "w": None, "h": None, "fps": None, "audio": False, "acodec": None}
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err)
    if m:
        info["duration"] = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    for line in err.splitlines():
        if "Video:" in line and info["vcodec"] is None:
            mm = re.search(r"Video: (\w+)", line)
            info["vcodec"] = mm.group(1) if mm else None
            mm = re.search(r"Video: \w+[^,]*, (\w+)", line)
            info["pix_fmt"] = mm.group(1).split("(")[0] if mm else None
            mm = re.search(r", (\d{2,5})x(\d{2,5})", line)
            if mm:
                info["w"], info["h"] = int(mm.group(1)), int(mm.group(2))
            mm = re.search(r"([\d.]+) fps", line)
            info["fps"] = float(mm.group(1)) if mm else None
        if "Audio:" in line and not info["audio"]:
            info["audio"] = True
            mm = re.search(r"Audio: (\w+)", line)
            info["acodec"] = mm.group(1) if mm else None
    return info


def _aspect(w, h):
    from math import gcd
    g = gcd(w, h) or 1
    a = f"{w // g}:{h // g}"
    for name, r in (("9:16", 9 / 16), ("16:9", 16 / 9), ("1:1", 1.0), ("4:5", 0.8)):
        if abs(w / h - r) < 0.01:
            return name
    return a


def detect(f, audio):
    """One pass: black spans, frozen spans, and (with sound) loudness and silence."""
    vf = "blackdetect=d=0.08:pix_th=0.10,freezedetect=n=0.003:d=0.5"
    cmd = ["ffmpeg", "-hide_banner", "-nostdin", "-i", f, "-vf", vf]
    if audio:
        cmd += ["-af", "ebur128=peak=true,silencedetect=n=-50dB:d=0.8"]
    else:
        cmd += ["-an"]
    cmd += ["-f", "null", "-"]
    err = _run(cmd).stderr
    black = [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", err)]
    fs = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", err)]
    fe = [float(x) for x in re.findall(r"freeze_end: ([\d.]+)", err)]
    freeze = list(zip(fs, fe + [None] * (len(fs) - len(fe))))
    ss = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    se = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    silence = list(zip(ss, se + [None] * (len(ss) - len(se))))
    lufs = tp = None
    m = re.search(r"Summary:.*?I:\s+(-?[\d.]+) LUFS.*?Peak:\s+(-?[\d.]+) dBFS", err, re.S)
    if m:
        lufs, tp = float(m.group(1)), float(m.group(2))
    return black, freeze, silence, lufs, tp


def op_spans(p, edit):
    """Where each edit op sits on the render's timeline (same arithmetic as cmd_render)."""
    out, t = [], 0.0
    ops = edit.get("ops") or []
    for i, op in enumerate(ops):
        src = op["clip"] if os.path.isabs(op["clip"]) else os.path.join(p["_clips"], op["clip"])
        a = float(op.get("in", 0) or 0)
        b = op.get("out")
        if b is None:
            b = probe(src)["duration"] if os.path.exists(src) else None
        if b is None:
            return out
        ln = (float(b) - a) / float(op.get("speed", 1.0) or 1.0) + float(op.get("hold_last", 0) or 0)
        if i > 0:
            prev = ops[i - 1]
            tk = prev.get("transition")
            td = float(prev.get("transition_s", 0) or 0) if tk in ("fade", "fadewhite", "fadeblack") else 0.0
            t -= td          # straight cuts since the one engine (Nov 30); the old render blended 0.04 s at each
            t = max(t, 0.0)
        shot = re.match(r"(S\d+)", os.path.basename(op["clip"]))
        out.append({"i": i + 1, "start": t, "end": t + ln, "clip": op["clip"], "shot": shot.group(1) if shot else op["clip"],
                    "hold": bool(op.get("hold_last")) or float(op.get("speed", 1.0) or 1.0) < 0.9})
        t += ln
    return out


def spans_from_timeline(timeline):
    """The same span rows op_spans gives, from an edit_engine timeline (segment edits have no ops)."""
    out = []
    for sg in (timeline or {}).get("segments") or []:
        shot = re.match(r"(S\d+)", os.path.basename(str(sg.get("clip", ""))))
        out.append({"i": int(sg.get("index", len(out))) + 1, "start": float(sg["start"]), "end": float(sg["end"]), "clip": sg.get("clip", ""),
                    "shot": shot.group(1) if shot else os.path.basename(str(sg.get("clip", ""))),
                    "hold": any(float(pc[2]) < 0.9 for pc in sg.get("pieces") or [] if len(pc) > 2)})
    return out


def where(spans, t):
    for s in spans:
        if s["start"] <= t < s["end"]:
            return s
    return None


def _fmt(t):
    return "end" if t is None else f"{t:0.2f}s"


def latest_render(p, pid):
    rdir = os.path.join(p["_vroot"], "renders")
    best, n = None, -1
    for f in os.listdir(rdir) if os.path.isdir(rdir) else []:
        m = re.match(re.escape(pid) + r"-v(\d+)\.mp4$", f)
        if m and int(m.group(1)) > n:
            best, n = os.path.join(rdir, f), int(m.group(1))
    return best


def safe_sheet(f, dur, safe, out, cols=4, rows=2):
    n = cols * rows
    step = max(dur / n, 0.1)
    s = safe
    box = (f"drawbox=x=0:y=0:w=iw:h=ih*{s['top']}:color=red@0.35:t=fill,"
           f"drawbox=x=0:y=ih*(1-{s['bottom']}):w=iw:h=ih*{s['bottom']}:color=red@0.35:t=fill,"
           f"drawbox=x=0:y=0:w=iw*{s['left']}:h=ih:color=red@0.20:t=fill,"
           f"drawbox=x=iw*(1-{s['right']}):y=0:w=iw*{s['right']}:h=ih:color=red@0.20:t=fill")
    vf = (f"fps=1/{step:.3f},scale=270:-2,{box},"
          f"drawtext=text='%{{pts\\:hms}}':x=6:y=6:fontsize=16:fontcolor=white:box=1:boxcolor=black@0.55,"
          f"tile={cols}x{rows}:padding=2:color=0x202020")
    r = _run(["ffmpeg", "-v", "error", "-y", "-ss", f"{step / 2:.3f}", "-i", f, "-vf", vf, "-frames:v", "1", out])
    if r.returncode != 0:   # some ffmpeg builds lack drawtext; retry without the timecodes
        vf = f"fps=1/{step:.3f},scale=270:-2,{box},tile={cols}x{rows}:padding=2:color=0x202020"
        _run(["ffmpeg", "-v", "error", "-y", "-ss", f"{step / 2:.3f}", "-i", f, "-vf", vf, "-frames:v", "1", out])
    return out if os.path.exists(out) else None


def run_check(p, media, f, platform, edit, preview=False, sheet=True, target=None):
    spec = PLATFORMS[platform]
    info = probe(f)
    rows = []   # (status, name, value, note)

    def row(st, name, val, note=""):
        rows.append((st, name, val, note))

    dur = info["duration"] or 0.0
    row("PASS" if dur <= spec["max_duration"] else "FAIL", "duration", f"{dur:.2f}s",
        f"max {spec['max_duration']}s" + (f"; project target {target}s" if target else ""))
    if target and abs(dur - float(target)) > max(3.0, 0.15 * float(target)):
        row("WARN", "length vs plan", f"{dur:.1f}s vs {target}s", "more than 15% off the project's target_seconds")
    if info["w"]:
        asp = _aspect(info["w"], info["h"])
        row("PASS" if asp in spec["aspects"] else "FAIL", "aspect", asp, "expected " + "/".join(spec["aspects"]))
        short = min(info["w"], info["h"])
        if preview:
            row("INFO", "resolution", f"{info['w']}x{info['h']}", "preview size; the saved film is full size")
        else:
            row("PASS" if short >= spec["min_short"] else "FAIL", "resolution", f"{info['w']}x{info['h']}",
                f"short side >= {spec['min_short']}")
    row("PASS" if (info["fps"] or 0) <= spec["fps_max"] else "FAIL", "fps", str(info["fps"]), f"<= {spec['fps_max']}")
    row("PASS" if info["vcodec"] in spec["codecs"] else "FAIL", "video codec", str(info["vcodec"]), "/".join(spec["codecs"]))
    row("PASS" if info["pix_fmt"] == "yuv420p" else "WARN", "pixel format", str(info["pix_fmt"]), "yuv420p plays everywhere")

    black, freeze, silence, lufs, tp = detect(f, info["audio"])
    spans = edit.get("_spans") or op_spans(p, edit)
    fade = float(edit.get("fade_out_s", 0) or 0)
    if not info["audio"]:
        if edit.get("guide_audio") in (None, "", "null"):
            row("INFO", "sound", "no audio track", "edit.yaml says the sound is added at posting; pick it in the app")
        else:
            row("WARN", "sound", "no audio track", "a silent upload is often pushed down or rejected")
    else:
        if lufs is not None:
            ok = abs(lufs - spec["lufs"]) <= spec["lufs_tol"]
            row("PASS" if ok else "WARN", "loudness", f"{lufs:.1f} LUFS", f"target {spec['lufs']} +/- {spec['lufs_tol']}")
        if tp is not None:
            row("PASS" if tp <= spec["tp"] + 0.5 else "WARN", "peak", f"{tp:.1f} dBFS", f"<= {spec['tp']}")
        for s0, s1 in silence:
            row("WARN", "silence", f"{_fmt(s0)} to {_fmt(s1)}", "dead air longer than 0.8 s")

    for b0, b1 in black:
        if fade and b1 >= dur - 0.05 and b0 >= dur - fade - 0.05:
            row("INFO", "black", f"{_fmt(b0)} to {_fmt(b1)}", "the planned fade to black at the end")
            continue
        w = where(spans, b0)
        if w and re.search(r"card", os.path.basename(str(w["clip"])), re.I) and where(spans, b1 - 0.02) is w:
            row("INFO", "black", f"{_fmt(b0)} to {_fmt(b1)}", f"op {w['i']} ({w['shot']}) is a title card; its background is meant to be black")
            continue
        row("FAIL" if b1 - b0 >= 0.15 else "WARN", "black", f"{_fmt(b0)} to {_fmt(b1)}",
            f"in op {w['i']} ({w['shot']})" if w else "")
    for z0, z1 in freeze:
        if any(b0 - 0.05 <= z0 and (z1 or dur) <= b1 + 0.05 for b0, b1 in black):
            continue   # a black span also reads as frozen; it is already reported above
        w = where(spans, z0 + 0.01)
        if w and w["hold"]:
            row("INFO", "frozen", f"{_fmt(z0)} to {_fmt(z1)}", f"op {w['i']} ({w['shot']}) has a planned hold or slow-mo")
        else:
            row("WARN", "frozen", f"{_fmt(z0)} to {_fmt(z1)}",
                (f"in op {w['i']} ({w['shot']}); " if w else "") + "the picture stops: a stalled generation or a long hold")

    H = info["h"] or 1920
    s = spec["safe"]
    for cp in edit.get("captions") or []:
        y = int(cp.get("y", 380) * H / 1920)
        size = int(cp.get("size", 38) * H / 1920)
        bad = y < s["top"] * H or (y + size) > (1 - s["bottom"]) * H
        row("FAIL" if bad else "PASS", "caption place", f"\"{cp.get('text', '')[:16]}\" y={cp.get('y')}",
            f"keep text between {int(s['top'] * 1920)} and {int((1 - s['bottom']) * 1920)} px of 1920 ({spec['title']} UI)")

    qc = os.path.join(media, "qc")
    os.makedirs(qc, exist_ok=True)
    base = os.path.splitext(os.path.basename(f))[0]
    sheet = safe_sheet(f, dur, s, os.path.join(qc, f"{base}-safe-{platform}.jpg")) if sheet else None
    fails = sum(1 for r in rows if r[0] == "FAIL")
    warns = sum(1 for r in rows if r[0] == "WARN")
    lines = [f"{os.path.basename(f)} for {spec['title']}"]
    for st, name, val, note in rows:
        lines.append(f"  {st:<4} {name:<15} {val}" + (f"  ({note})" if note else ""))
    lines.append(f"  {len(rows)} checks, {fails} failed, {warns} warnings")
    if sheet:
        lines.append(f"  look: {sheet}  (red = covered by {spec['title']}'s UI; nothing readable or important goes there)")
    txt = "\n".join(lines)
    with open(os.path.join(qc, f"{base}-check.txt"), "w", encoding="utf-8") as fh:
        fh.write(txt + "\n")
    res = {"file": os.path.basename(f), "platform": platform, "title": spec["title"], "fails": fails, "warns": warns,
           "rows": [list(r) for r in rows]}
    with open(os.path.join(qc, f"{base}-check.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False)
    return txt, res


def cmd_check(a, load):
    d, p, shots, edit, takes, media = load(a.id)
    f = a.render
    if f and not os.path.isabs(f):
        f = os.path.join(p["_vroot"], "renders", f)
    f = f or latest_render(p, a.id)
    if not f or not os.path.exists(f):
        sys.exit("no render found; run `lgc.py render " + a.id + "` first or name the file")
    txt, res = run_check(p, media, f, a.platform, edit, target=(p.get("project") or {}).get("target_seconds"))
    print(txt)
    frames_failed = False
    if getattr(a, "frames", "full") != "none":
        frames_failed = not frame_check(f, p, a.frames)
    cut_check_report(f, edit, shots)
    if res["fails"] or frames_failed:
        sys.exit(1)


def cut_check_report(f, edit, shots):
    """AGE-461 item 6: the six dimensions of the cut check (kb/craft/quality-gates.md section 2), measured. Printed after the
    technical rows; it informs the Editor and Grace and never fails the export check by itself."""
    import cut_check
    timeline = None
    try:
        with open(os.path.splitext(f)[0] + ".map.json", encoding="utf-8") as fh:
            timeline = json.load(fh)
    except (OSError, ValueError):
        pass
    rep = cut_check.report(f, timeline, edit, shots)
    print("\n".join(cut_check.lines(rep)))
    stem = os.path.splitext(os.path.basename(f))[0]
    folder = os.path.join(os.path.dirname(os.path.dirname(f)), "qc")
    os.makedirs(folder, exist_ok=True)
    studio_files.write_json(os.path.join(folder, stem + "-cutcheck.json"), rep, indent=None)
    return rep


def frame_check(f, p, mode="full"):
    """The same frame review Studio runs on a cut (bin/frame_review.py): complete sheets and the findings, read against the
    render's map file when there is one. Prints what to look at; returns False when the sheets are incomplete."""
    import frame_review
    stem = os.path.splitext(os.path.basename(f))[0]
    folder = os.path.join(p["_vroot"], "qc", stem, "frames")
    timeline = None
    try:
        with open(os.path.splitext(f)[0] + ".map.json", encoding="utf-8") as fh:
            timeline = json.load(fh)
    except (OSError, ValueError):
        pass
    rec = frame_review.evidence(f, folder, mode, "ffmpeg", "ffprobe", timeline=timeline)
    print(f"  frame review ({'every frame' if mode == 'full' else '2 frames a second'}): {rec['status']}, {rec.get('frames')} frames, "
          f"{len(rec.get('sheets') or [])} sheets in {folder}")
    if rec.get("error"):
        print(f"  FAIL frame review   {rec['error']}")
    todo = [r for r in rec.get("read") or [] if r["verdict"] == "inspect"]
    for r in todo:
        print(f"  LOOK {r['time']:6.2f} s  frame {r['frame']:<4} {r['detail']}  ({r['why']})")
    if rec["status"] == "complete":
        print(f"  {len(todo)} to inspect, {len(rec.get('read') or []) - len(todo)} planned. The Editor decides which are defects.")
    return rec["status"] == "complete"


def platform_for(p):
    """Which spec fits this project: TikTok for vertical ones, the 16:9 release spec for a 16:9 project (Grace, Nov 30)."""
    return "release" if (p.get("_aspect") or (p.get("project") or {}).get("aspect_ratio") or "9:16") == "16:9" else "tiktok"


def auto_check(d, p, media, f, edit=None, preview=False):
    """The check Studio runs on every finished edited film. Never raises: a broken check must not break a render."""
    try:
        return run_check(p, media, f, platform_for(p), edit or {}, preview=preview, sheet=False,
                         target=(p.get("project") or {}).get("target_seconds"))[1]
    except Exception as e:
        return {"file": os.path.basename(f), "error": str(e)[:200], "fails": 0, "warns": 0, "rows": []}


# ---------------------------------------------------------------- HyperFrames title cards
def find_npx():
    extra = ["~/.npm-global/bin", "/opt/homebrew/bin", "/usr/local/bin", "~/.local/bin", "~/.bun/bin", "~/.volta/bin"]
    path = os.pathsep.join([studio_config.get("PATH", "")] + [os.path.expanduser(x) for x in extra])
    nvm = os.path.expanduser("~/.nvm/versions/node")
    if os.path.isdir(nvm):
        path += os.pathsep + os.pathsep.join(os.path.join(nvm, v, "bin") for v in sorted(os.listdir(nvm), reverse=True))
    npx = shutil.which("npx", path=path)
    node = shutil.which("node", path=path)
    ver = None
    if node:
        r = _run([node, "-v"])
        m = re.match(r"v(\d+)", r.stdout.strip())
        ver = int(m.group(1)) if m else None
    return npx, ver, path


def cmd_card(a, load, TPL):
    d, p, shots, edit, takes, media = load(a.id)
    name = a.name or "card"
    tdir = os.path.join(TPL, "titlecard")
    work = os.path.join(media, "cards", name)
    if os.path.isdir(work):
        shutil.rmtree(work)
    shutil.copytree(tdir, work)
    bg = a.bg
    if bg and not os.path.isabs(bg):
        for cand in (os.path.join(p["_clips"], bg), os.path.join(p["_vroot"], "renders", bg)):
            if os.path.exists(cand):
                bg = cand
                break
    bg = bg or latest_render(p, a.id)
    if not bg or not os.path.exists(bg):
        sys.exit("no background: name a clip or render with --bg")
    dur = float(a.dur)
    start = float(a.start)
    if start < 0:
        start = max((probe(bg)["duration"] or 0) + start, 0)
    r = _run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.3f}", "-i", bg, "-t", f"{dur:.3f}", "-an",
              "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30",
              "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", os.path.join(work, "assets", "bg.mp4")])
    if r.returncode != 0:
        sys.exit("could not cut the background: " + r.stderr[-300:])
    page = open(os.path.join(work, "index.html"), encoding="utf-8").read()
    spans = "".join(f"<span>{html.escape(c)}</span>" for c in a.title if not c.isspace())
    page = (page.replace("{{TITLE}}", spans).replace("{{SUB}}", html.escape(a.sub or ""))
                .replace("{{SEAL}}", html.escape(a.seal or "")).replace("{{DUR}}", f"{dur:g}")
                .replace("{{SEAL_DISPLAY}}", "block" if a.seal else "none"))
    with open(os.path.join(work, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(page)
    out = os.path.join(media, "cards", f"{name}.mp4")
    if a.dry_run:
        print("project written (not rendered):", work)
        return
    npx, ver, path = find_npx()
    if not npx or (ver is not None and ver < 22):
        sys.exit(f"HyperFrames needs Node.js 22 or newer (found: {'node ' + str(ver) if ver else 'no node'}). "
                 f"Install it from nodejs.org, then run this again. The card project is ready at {work}")
    env = studio_config.with_values(PATH=path, HYPERFRAMES_NO_TELEMETRY="1", DO_NOT_TRACK="1", HYPERFRAMES_NO_FEEDBACK="1",
               HYPERFRAMES_NO_UPDATE_CHECK="1")
    r = subprocess.run([npx, "--yes", f"hyperframes@{HF_VERSION}", "render", "-o", out], cwd=work, env=env)
    if r.returncode != 0 or not os.path.exists(out):
        sys.exit("HyperFrames render failed; the project is at " + work)
    print(out)
    print("add it to edit.yaml as an op, e.g.  - {clip: " + out + ", in: 0.0, out: null, transition: cut, reason: \"end card\"}")


def register(sp, load, TPL):
    c = sp.add_parser("check", help="export check before posting")
    c.add_argument("id"); c.add_argument("render", nargs="?")
    c.add_argument("--platform", default="tiktok", choices=sorted(PLATFORMS))
    c.add_argument("--frames", default="full", choices=("full", "fast", "none"),
                   help="frame review: every frame (a first pass, default), 2 frames a second (a revision), or none")
    c.set_defaults(f=lambda a: cmd_check(a, load))
    k = sp.add_parser("card", help="HyperFrames title or end card")
    k.add_argument("id"); k.add_argument("--title", required=True); k.add_argument("--sub", default="")
    k.add_argument("--seal", default=""); k.add_argument("--bg"); k.add_argument("--from", dest="start", default="-4")
    k.add_argument("--dur", default="4"); k.add_argument("--name"); k.add_argument("--dry-run", action="store_true")
    k.set_defaults(f=lambda a: cmd_card(a, load, TPL))
