#!/usr/bin/env python3
"""AGE-461 item 6 (Grace, Dec 11): the cut check of kb/craft/quality-gates.md section 2, measured.

Six dimensions, each with the facts Studio can measure and findings that carry a time in the cut. Studio measures; the Editor and
the independent checker judge, and nothing here fails a cut by itself (thresholds are starting values to calibrate against Grace's
keeps). A dimension Studio cannot measure on this computer says "not run" and why.

  opening          movement in the first 0.5 s, black at the first frame, the time of the first face
  story            every planned shot present in the cut, in order, and where each lands
  rhythm           shot lengths against the plan, bursts with no rest, two long holds of the same size in a row
  joins            the last frame before and the first frame after every cut, side by side, and the change across it
  sound_picture    each sound onset against the nearest picture hit, in frames
  text             burned subtitles read back with OCR against the script, and how long each stays on screen

    python3 bin/cut_check.py <render.mp4> [--map <render.map.json>] [--edit <edit.json>] [--shots <shots.yaml>] [--out <folder>]

Python 3.9 compatible.
"""
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops, ImageDraw, ImageStat

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import take_evidence as te

TESSDATA = os.path.join(os.path.dirname(HERE), "models", "tessdata")
MOVE = 0.5            # mean luma change per frame (0 to 255) that counts as "the picture moves"
OPEN_MOVE_BY = 0.5    # seconds
HOOK_BY = 1.5         # seconds
BURST = 4.0           # a run of short shots longer than this with no rest is a burst without a rest
SHORT, REST = 1.5, 1.5
HOLD, HOLD_SAME = 3.0, 0.15
JOIN_JUMP = 30.0      # brightness change across a join (0 to 255) worth a look
OFFSET_OK = 2         # frames
CJK = re.compile(r"[㐀-鿿]")
DIMENSIONS = ("opening", "story", "rhythm", "joins", "sound_picture", "text")


def _dim(state="ok", facts=None, findings=None):
    return {"state": state, "facts": facts or [], "findings": findings or []}


def _shot_of(clip):
    m = re.match(r"([A-Za-z]{1,4}\d{1,3}[a-z]?)_", os.path.basename(str(clip or "")))
    return m.group(1) if m else None


def _luma(img):
    return ImageStat.Stat(img.convert("L")).mean[0]


def opening(render, fps, motion):
    facts, findings = [], []
    early = [m for t, m in motion if t <= OPEN_MOVE_BY and t > 0]
    top = max(early) if early else 0.0
    facts.append(f"strongest frame-to-frame change in the first {OPEN_MOVE_BY} s: {top:.2f} (a picture that moves is above {MOVE})")
    first = te.read_frame(render, 0.0, 240)
    if first is not None and _luma(first) < 12:
        findings.append({"time": 0.0, "finding": "the cut opens on black", "change": "start on the first picture, no fade in from black"})
    elif top < MOVE:
        findings.append({"time": 0.0, "finding": f"nothing moves in the first {OPEN_MOVE_BY} s", "change": "open on a frame that is already moving, or trim the still lead-in"})
    status = te.face_tool_status()
    if status:
        facts.append("time of the first face: not measured (" + status + ")")
    else:
        face_at = None
        with tempfile.TemporaryDirectory() as tmp:
            paths = te._frames_to_dir(render, tmp, 0.0, 4.0, 4, 480)
            for i, p in enumerate(paths):
                im = Image.open(p).convert("RGB")
                if te.faces(im):
                    face_at = i / 4.0
                    break
        if face_at is None:
            facts.append("no face in the first 4 s")
            findings.append({"time": 0.0, "finding": "no face in the first 4 s", "change": "bring a face or the conflict into the first 1.5 s if this cut is a story cut (a music video may not need it)"})
        else:
            facts.append(f"first face at {face_at:.2f} s (the hook should land by {HOOK_BY} s)")
            if face_at > HOOK_BY:
                findings.append({"time": face_at, "finding": f"the first face appears at {face_at:.2f} s", "change": f"move a face or the conflict earlier than {HOOK_BY} s"})
    return _dim("flag" if findings else "ok", facts, findings)


def story(timeline, shots):
    segs = (timeline or {}).get("segments") or []
    landed, ends = {}, {}
    order = []
    for s in segs:
        sid = _shot_of(s.get("clip"))
        if sid and sid not in landed:
            landed[sid] = round(float(s.get("land") or 0), 2)
            ends[sid] = round(float(s.get("end") or 0), 2)
            order.append(sid)
    facts = [f"shots in the cut: {len(order)}"] + [f"{sid} lands at {t:.2f} s" for sid, t in landed.items()][:60]
    if not shots:
        return _dim("not_run", facts + ["no shot list given, so no shot could be checked as present"])
    wanted = [str(s["id"]) for s in shots if s.get("id") and str(s.get("status") or "") != "cut"]
    findings = []
    after = 0.0
    for sid in wanted:
        if sid in landed:
            after = ends[sid]
            continue
        findings.append({"time": after, "finding": f"{sid} is in the plan but not in the cut", "change": f"put {sid} back after {after:.2f} s, or mark it cut in the plan"})
    seen = [x for x in order if x in wanted]
    expected = [x for x in wanted if x in landed]
    if seen != expected:
        for sid, exp in zip(seen, expected):
            if sid != exp:
                findings.append({"time": landed[sid], "finding": f"{sid} comes before {exp}, against the plan's order", "change": "reorder, or change the plan if the order is intended"})
                break
    return _dim("flag" if findings else "ok", facts, findings)


def rhythm(timeline, shots):
    segs = (timeline or {}).get("segments") or []
    lens = [(round(float(s.get("land") or 0), 2), round(float(s.get("end") or 0) - float(s.get("land") or 0), 2), _shot_of(s.get("clip"))) for s in segs]
    facts = [f"{len(lens)} shots; lengths in seconds: " + ", ".join(f"{l:.1f}" for _t, l, _s in lens[:60])]
    findings = []
    plan = {str(s["id"]): s["time"] for s in shots or [] if s.get("id") and isinstance(s.get("time"), (list, tuple)) and len(s["time"]) == 2}
    for t, length, sid in lens:
        if sid in plan:
            planned = float(plan[sid][1]) - float(plan[sid][0])
            if planned > 0 and abs(length - planned) > max(0.5, 0.25 * planned):
                findings.append({"time": t, "finding": f"{sid} runs {length:.1f} s, the plan says {planned:.1f} s", "change": f"set {sid} to about {planned:.1f} s or update the plan"})
    run_start, run_len = None, 0.0
    for t, length, sid in lens:
        if length < SHORT:
            run_start = t if run_start is None else run_start
            run_len += length
            if run_len > BURST:
                findings.append({"time": run_start, "finding": f"a burst of short shots runs {run_len:.1f} s with no rest of {REST} s or more", "change": f"give a shot in this run at least {REST} s to land"})
                run_start, run_len = None, 0.0
        elif length >= REST:
            run_start, run_len = None, 0.0
    for (t0, l0, s0), (t1, l1, s1) in zip(lens, lens[1:]):
        if l0 >= HOLD and l1 >= HOLD and abs(l0 - l1) <= HOLD_SAME * max(l0, l1):
            findings.append({"time": t1, "finding": f"two long holds of nearly the same length in a row ({l0:.1f} s, {l1:.1f} s)", "change": "shorten one or vary the framing between them"})
    return _dim("flag" if findings else "ok", facts, findings)


def joins(render, timeline, out_dir, fps):
    segs = (timeline or {}).get("segments") or []
    cuts = [(i, float(s.get("land") or 0), s) for i, s in enumerate(segs) if i and float(s.get("land") or 0) > 0]
    if not cuts:
        return _dim("not_run", ["no cuts in the timeline"]), []
    findings, rows, facts = [], [], []
    step = 1.0 / fps
    for i, t, seg in cuts:
        a, b = te.read_frame(render, max(0.0, t - step), 360), te.read_frame(render, t, 360)
        if a is None or b is None:
            continue
        la, lb = _luma(a), _luma(b)
        diff = ImageStat.Stat(ImageChops.difference(a.convert("L").resize((96, 54)), b.convert("L").resize((96, 54)))).mean[0]
        planned = bool(seg.get("transition_in"))
        facts.append(f"join {i} at {t:.2f} s: brightness {la:.0f} to {lb:.0f}, picture change {diff:.0f}" + (" (planned transition)" if planned else ""))
        if abs(la - lb) >= JOIN_JUMP and not planned:
            findings.append({"time": round(t, 2), "finding": f"join {i}: brightness jumps from {la:.0f} to {lb:.0f}", "change": "check the light on both sides; trim, regrade or pick another take"})
        rows.append((i, t, a, b))
    sheets = []
    per = 6
    os.makedirs(out_dir, exist_ok=True)
    for n in range(0, len(rows), per):
        chunk = rows[n:n + per]
        w, h = chunk[0][2].size
        sheet = Image.new("RGB", (2 * w + 6, len(chunk) * (h + 6) - 6), (0, 0, 0))
        for k, (i, t, a, b) in enumerate(chunk):
            sheet.paste(te._label(a, f"join {i}: last frame before the cut, {max(0.0, t - step):.2f}s"), (0, k * (h + 6)))
            sheet.paste(te._label(b, f"join {i}: first frame after, {t:.2f}s"), (w + 6, k * (h + 6)))
        path = os.path.join(out_dir, f"joins-{n // per + 1:02d}.jpg")
        sheet.save(path, quality=86)
        sheets.append(path)
    return _dim("flag" if findings else "ok", facts[:80], findings), sheets


def sound_picture(render, fps, motion):
    ev = te.audio_evidence(render, fps=fps, motion=motion)
    if not ev.get("sound"):
        return _dim("not_run", ["no sound in this cut"]), ev
    base = sorted(m for _t, m in motion)[len(motion) // 2] if motion else 0.0
    gate = max(1.0, 2 * base)
    peaks = [i for i in range(1, len(motion) - 1) if motion[i][1] >= gate and motion[i][1] >= motion[i - 1][1] and motion[i][1] >= motion[i + 1][1]]
    facts, findings = [ev["summary"]], []
    for o in ev["onsets"]:
        near = [p for p in peaks if abs(p - o["frame"]) <= 6]
        if not near:
            findings.append({"time": o["time"], "finding": f"sound at frame {o['frame']} with no picture hit within 6 frames", "change": "check what makes this sound; cut it or add the hit"})
            continue
        p = min(near, key=lambda q: abs(q - o["frame"]))
        off = p - o["frame"]
        facts.append(f"sound at frame {o['frame']}, picture hit at frame {p}: offset {off:+d} frames")
        if abs(off) > OFFSET_OK:
            findings.append({"time": o["time"], "finding": f"the picture hit is {off:+d} frames from its sound (allowed: {OFFSET_OK})", "change": f"slide the sound {off:+d} frames, or the cut by {-off:+d}"})
    return _dim("flag" if findings else "ok", facts[:60], findings), ev


def _ocr_tool():
    exe = shutil.which("tesseract")
    if not exe:
        return None, "tesseract is not installed (brew install tesseract)"
    if os.path.isfile(os.path.join(TESSDATA, "chi_sim.traineddata")):
        return (exe, ["--tessdata-dir", TESSDATA, "-l", "chi_sim"]), ""
    langs = subprocess.run([exe, "--list-langs"], capture_output=True, text=True).stdout
    if "chi_sim" in langs:
        return (exe, ["-l", "chi_sim"]), ""
    return None, "no Chinese OCR data (pipeline/models/tessdata/chi_sim.traineddata is missing)"


def _norm(text):
    return re.sub(r"[\s\W_]+", "", text or "", flags=re.U)


def read_back(render, cp, height, tool):
    """The burned caption read back from the frame in the middle of its time on screen (None when the band is unreadable)."""
    mid = (float(cp["start"]) + float(cp["end"])) / 2.0
    frame = te.read_frame(render, mid, 1080)
    if frame is None:
        return None
    scale = frame.height / float(height or frame.height)
    size = float(cp.get("size", 38)) * frame.height / 1920.0
    top = max(0, int(float(cp.get("y", 380)) * frame.height / 1920.0 - size * 0.3))
    band = frame.crop((0, top, frame.width, min(frame.height, int(top + size * 2.2)))).convert("L")
    band = band.resize((band.width * 2, band.height * 2))
    band = band.point(lambda v: 0 if v > 230 else 255)          # white text with a dark edge: make it dark on light
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "band.png")
        band.save(path)
        exe, args = tool
        r = subprocess.run([exe, path, "stdout", "--psm", "7"] + args, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def text(render, edit, height):
    caps = [c for c in ((edit or {}).get("captions") or []) if c.get("text") and "start" in c and "end" in c]
    if not caps:
        return _dim("not_run", ["no burned captions in this edit"])
    tool, why = _ocr_tool()
    facts, findings = [], []
    if tool is None:
        facts.append("read-back not run: " + why)
    for cp in caps:
        shown = float(cp["end"]) - float(cp["start"])
        chars = len(_norm(cp["text"]))
        need = max(1.0, chars / (5.0 if CJK.search(cp["text"]) else 15.0))
        facts.append(f"\"{cp['text'][:20]}\" on screen {cp['start']:.2f} to {cp['end']:.2f} s ({shown:.1f} s; about {need:.1f} s needed to read it)")
        if shown + 0.05 < need:
            findings.append({"time": round(float(cp["start"]), 2), "finding": f"\"{cp['text'][:20]}\" stays {shown:.1f} s; reading it takes about {need:.1f} s", "change": f"hold it to {float(cp['start']) + need:.2f} s"})
        if tool is not None:
            got = read_back(render, cp, height, tool)
            if got is None:
                facts.append(f"  read-back of \"{cp['text'][:20]}\" failed")
                continue
            ratio = difflib.SequenceMatcher(None, _norm(got), _norm(cp["text"])).ratio()
            facts.append(f"  read back \"{got[:30]}\" (match {ratio:.0%})")
            if ratio < 0.75:
                findings.append({"time": round(float(cp["start"]), 2), "finding": f"the burned subtitle reads \"{got[:30]}\", the script says \"{cp['text'][:30]}\" (OCR; confirm by eye)", "change": "check the caption text, font and contrast at this time"})
    return _dim("flag" if findings else "ok", facts[:80], findings)


def report(render, timeline=None, edit=None, shots=None, out_dir=None):
    """The six dimensions for one rendered cut. `timeline` is the render's map (segments with land/end/clip), `edit` carries the
    captions, `shots` is the project's shot list. Never raises for a dimension that cannot be measured; it says not_run."""
    out_dir = out_dir or os.path.join(os.path.dirname(render), "qc", os.path.splitext(os.path.basename(render))[0], "cutcheck")
    fps, total, dur = te.clip_info(render)
    try:
        motion = te.motion_by_frame(render)
    except te.EvidenceError:
        motion = []
    rep = {"render": os.path.basename(render), "length": round(dur, 2), "dimensions": {}, "joins_sheets": []}
    dims = rep["dimensions"]

    def run(name, fn):
        try:
            return fn()
        except (te.EvidenceError, OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
            dims[name] = _dim("not_run", [f"could not be measured: {str(exc)[:100]}"])
            return None
    got = run("opening", lambda: opening(render, fps, motion))
    if got:
        dims["opening"] = got
    dims["story"] = story(timeline, shots)
    dims["rhythm"] = rhythm(timeline, shots)
    got = run("joins", lambda: joins(render, timeline, out_dir, fps))
    if got:
        dims["joins"], rep["joins_sheets"] = got
    got = run("sound_picture", lambda: sound_picture(render, fps, motion))
    if got:
        dims["sound_picture"] = got[0]
        rep["sound_evidence"] = got[1]
    size = (timeline or {}).get("size")
    got = run("text", lambda: text(render, edit, (size[1] if isinstance(size, (list, tuple)) and len(size) == 2 else 0)))
    if got:
        dims["text"] = got
    for name in DIMENSIONS:
        dims.setdefault(name, _dim("not_run", ["not measured"]))
    return rep


def lines(rep):
    """The report as text for the Editor, the independent checker and the terminal."""
    out = [f"Cut check for {rep['render']} ({rep['length']} s), the six dimensions of kb/craft/quality-gates.md section 2."
           " Studio measured these; you judge them. Thresholds are starting values."]
    for name in DIMENSIONS:
        d = rep["dimensions"][name]
        out.append(f"\n{name.replace('_', ' ').upper()}: {d['state']}")
        out += ["  " + f for f in d["facts"][:12]]
        out += [f"  FLAG at {f['time']:.2f} s: {f['finding']}. Change: {f['change']}" for f in d["findings"]]
    if rep.get("joins_sheets"):
        out.append("\nJoins sheets (open every one): " + ", ".join(rep["joins_sheets"]))
    return out


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("render")
    ap.add_argument("--map")
    ap.add_argument("--edit")
    ap.add_argument("--shots")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    timeline = json.load(open(a.map, encoding="utf-8")) if a.map else None
    edit = json.load(open(a.edit, encoding="utf-8")) if a.edit else None
    shots = None
    if a.shots:
        import yaml
        data = yaml.safe_load(open(a.shots, encoding="utf-8")) or {}
        shots = data.get("shots") if isinstance(data, dict) else data
    rep = report(a.render, timeline, edit, shots, a.out)
    print("\n".join(lines(rep)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
