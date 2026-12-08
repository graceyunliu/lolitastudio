#!/usr/bin/env python3
"""Cold read and meaning gap (AGE-401): "did we build the right thing?"

Grace's Dec 6 procedure, as Studio's own check:
  1. Cold read: a fresh agent sees only frames from the video (no plan, no story, no prompt) and says what is happening,
     who wants what, who stands in the way, what is at stake, and the one-sentence story. Like a test screening.
  2. Meaning gap: a second, separate agent compares that cold read with what we meant (intent, per part) and lists each
     gap with the stage where it started: story, plan, prompt, model or edit. A story-stage gap means re-prompting or
     re-cutting cannot fix it; the work goes back to the outline.

The maker never runs either step on its own work, and the viewer never sees the intent (rule 3: the builder never grades).
A plan can be cold-read before any generation: `plan_text` gives the viewer shot descriptions with intent lines removed.

Usage:
  bin/cold_read.py video <clip.mp4> --intent <intent.md> [--project <id>]   # frames, cold read, meaning gap, report
  bin/cold_read.py plan <project>                                           # cold read of the plan before generation
Output: pipeline/projects/_checks/<name>-<time>/ with frames, cold-read.json, meaning-gap.json and report.md.
"""
import argparse
import datetime
import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from studio_files import write_text  # noqa: E402
PIPE = os.path.dirname(HERE)
CHECKS = os.path.join(PIPE, "projects", "_checks")
STAGES = ["story", "plan", "prompt", "model", "edit"]

COLD_READ_SCHEMA = {
    "type": "object",
    "properties": {
        "what_happens": {"type": "array", "items": {"type": "string"}, "description": "What a viewer sees happen, in order, one line per moment, citing the frame time"},
        "who_wants_what": {"type": "string"},
        "who_stands_in_the_way": {"type": "string"},
        "what_is_at_stake": {"type": "string"},
        "one_sentence_story": {"type": "string"},
        "confusing_moments": {"type": "array", "items": {"type": "string"}, "description": "Moments a viewer could not follow, with the frame time"},
        "files_opened": {"type": "array", "items": {"type": "string"}, "description": "Every file opened, by name"},
    },
    "required": ["what_happens", "who_wants_what", "who_stands_in_the_way", "what_is_at_stake", "one_sentence_story", "confusing_moments", "files_opened"],
}

GAP_SCHEMA = {
    "type": "object",
    "properties": {
        "gaps": {"type": "array", "items": {"type": "object", "properties": {
            "part": {"type": "string", "description": "Which part of the intent, by its label"},
            "meant": {"type": "string"},
            "read_as": {"type": "string"},
            "stage": {"type": "string", "enum": STAGES},
            "why_this_stage": {"type": "string"},
            "fix": {"type": "string"},
        }, "required": ["part", "meant", "read_as", "stage", "why_this_stage", "fix"]}},
        "landed": {"type": "array", "items": {"type": "string"}, "description": "Intended meanings the viewer did get"},
        "verdict": {"type": "string", "enum": ["reads_as_meant", "gaps_fixable_downstream", "back_to_story"]},
    },
    "required": ["gaps", "landed", "verdict"],
}

VIEWER_SYSTEM = """You are a first-time viewer at a test screening. You know nothing about this film: no script, no plan,
no prompt, no title. You may open only the image files named in the message. Do not open or search for any other file.
Describe what a viewer would actually understand from the pictures, not what the makers might have meant. If something is
unclear, say it is unclear; never fill a gap with a guess about the intent. Answer in English. List every file you opened."""

GAP_SYSTEM = """You compare what a first-time viewer understood with what the makers meant. You did not make this film.
For each intended meaning that did not land, say where the gap started, using the earliest stage that explains it:
story (the outline itself lacks it: no opponent, nothing at stake, no choice), plan (the shots chosen cannot show it),
prompt (the prompt did not ask for it), model (the prompt asked and the model did not render it), edit (the footage has it
and the cut loses it). A story-stage gap cannot be fixed by re-prompting or re-cutting; say so in the fix.
Do not open any files: everything you need is in the message. Answer in English."""


def _ffmpeg():
    sys.path.insert(0, HERE)
    try:
        import videogen
        return videogen.tool("ffmpeg") or "ffmpeg", videogen.tool("ffprobe") or "ffprobe"
    except Exception:
        return "ffmpeg", "ffprobe"


def duration(clip, ffprobe):
    r = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", clip],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def frame_sheets(clip, out_dir, fps=1.0, per_sheet=12, width=480):
    """One frame per second (Grace's step 3), tiled 4x3 with the time burnt into each tile so the viewer can cite it."""
    ffmpeg, ffprobe = _ffmpeg()
    os.makedirs(out_dir, exist_ok=True)
    dur = duration(clip, ffprobe)
    n = max(1, int(dur * fps + 0.999))
    sheets = []
    for i, start in enumerate(range(0, n, per_sheet)):
        out = os.path.join(out_dir, f"frames-{i + 1:02d}.jpg")
        t0 = start / fps
        vf = (f"fps={fps},scale={width}:-2,drawtext=text='%{{pts\\:hms}}':x=8:y=8:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.6,"
              f"tile=4x3:padding=4:color=black")
        cmd = [ffmpeg, "-v", "error", "-nostdin", "-y", "-ss", f"{t0:.2f}", "-t", f"{per_sheet / fps:.2f}", "-i", clip,
               "-vf", vf.replace("%{pts\\:hms}", "%{pts\\:hms\\:" + f"{t0:.2f}" + "}"), "-frames:v", "1", out]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:   # drawtext needs a font; fall back to plain tiles, times given in the manifest instead
            cmd = [ffmpeg, "-v", "error", "-nostdin", "-y", "-ss", f"{t0:.2f}", "-t", f"{per_sheet / fps:.2f}", "-i", clip,
                   "-vf", f"fps={fps},scale={width}:-2,tile=4x3:padding=4:color=black", "-frames:v", "1", out]
            r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 0 and os.path.isfile(out):
            sheets.append({"file": out, "start": t0, "end": min(dur, (start + per_sheet) / fps)})
    return sheets, dur


def plan_text(project_dir):
    """The plan as a stranger would read it: shot descriptions only. Intent ("feeling") lines, story notes and prompts
    are removed so the cold read tests whether the shots alone carry the story (Grace's step 7, before any spend)."""
    import yaml
    data = yaml.safe_load(open(os.path.join(project_dir, "shots.yaml"), encoding="utf-8")) or {}
    shots = data.get("shots") if isinstance(data, dict) else data
    lines = []
    for s in shots or []:
        what = " ".join(str(s.get(k) or "") for k in ("framing", "subject_action", "action", "set") if s.get(k)).strip()
        if what:
            lines.append(f"{s.get('id', '?')} ({s.get('time', '')}): {what}")
    return "\n".join(lines)


def intent_for(project_dir, group=""):
    """What we meant, for the meaning-gap step: the story structure, then the group's title and Grace's feeling lines for its
    shots. Never given to the viewer."""
    import yaml
    parts = []
    story = os.path.join(project_dir, "structure", "story.md")
    if os.path.isfile(story):
        parts.append(open(story, encoding="utf-8").read().strip())
    if group:
        try:
            groups = (yaml.safe_load(open(os.path.join(project_dir, "groups.yaml"), encoding="utf-8")) or {}).get("groups") or []
            shots = {s.get("id"): s for s in ((yaml.safe_load(open(os.path.join(project_dir, "shots.yaml"), encoding="utf-8")) or {}).get("shots") or [])}
        except (OSError, yaml.YAMLError):
            groups, shots = [], {}
        g = next((x for x in groups if x.get("id") == group), None)
        if g:
            lines = [f"This take is {group}: {g.get('title', '')}"]
            lines += [f"- {sid}: {shots[sid].get('intent')}" for sid in g.get("shots") or [] if shots.get(sid, {}).get("intent")]
            parts.append("\n".join(lines))
    return "\n\n".join(p for p in parts if p)


def viewer_prompt(sheets=None, text=None):
    if text is not None:
        return ("Here is a list of shots for a short film, in order, as a stranger would read them. Read it as if you were watching.\n\n"
                + text + "\n\nSay what you understood.")
    manifest = "\n".join(f"- {os.path.basename(s['file'])}: frames from {s['start']:.0f} s to {s['end']:.0f} s, one per second, left to right, top to bottom"
                         for s in sheets)
    paths = "\n".join(s["file"] for s in sheets)
    return ("Open these images, in order, and watch the film they show:\n" + paths + "\n\n" + manifest +
            "\n\nThen say what you understood. Cite frame times like 0:07.")


def gap_prompt(cold, intent):
    return ("What the makers meant, by part:\n\n" + intent.strip() + "\n\nWhat a first-time viewer understood (cold read):\n\n"
            + json.dumps(cold, ensure_ascii=False, indent=2) + "\n\nList every gap and what landed.")


def _call(seat_id, system_text, prompt, schema, cwd):
    sys.path.insert(0, HERE)
    import room
    sysfile = os.path.join(cwd, f"{seat_id}.system.md")
    write_text(sysfile, system_text)
    seat = {"id": seat_id, "name": seat_id.replace("_", " "), "model": None}
    return room.call_seat(seat, "task", prompt, sysfile, cwd, response_schema=schema)


def check_viewer_isolation(cold, sheets):
    """The viewer may open only the frame sheets. Anything else means the read is not cold; it is flagged, not trusted."""
    allowed = {os.path.basename(s["file"]) for s in sheets or []}
    opened = [os.path.basename(str(f)) for f in cold.get("files_opened") or []]
    return [f for f in opened if f not in allowed and not f.endswith(".system.md")]


def report_md(name, cold, gap, leaks, source):
    L = [f"# Cold read: {name}", "", f"Source: {source}", ""]
    if leaks:
        L += [f"**Not a cold read:** the viewer opened files other than the frames ({', '.join(leaks)}). Treat the result as unreliable.", ""]
    L += ["## What a first-time viewer understood", "", f"**One sentence:** {cold.get('one_sentence_story', '')}", "",
          f"- Wants: {cold.get('who_wants_what', '')}", f"- In the way: {cold.get('who_stands_in_the_way', '')}",
          f"- At stake: {cold.get('what_is_at_stake', '')}", ""]
    if cold.get("confusing_moments"):
        L += ["Confusing moments:", *[f"- {x}" for x in cold["confusing_moments"]], ""]
    if gap:
        verdict = {"reads_as_meant": "Reads as meant.", "gaps_fixable_downstream": "Gaps that a new prompt, take or cut can fix.",
                   "back_to_story": "Back to the story: at least one gap starts in the outline. Re-prompting or re-cutting will not fix it."}
        L += ["## Meaning gap", "", f"**Verdict:** {verdict.get(gap.get('verdict'), gap.get('verdict', ''))}", ""]
        for g in gap.get("gaps") or []:
            L += [f"- **{g.get('part')}** ({g.get('stage')}): meant \"{g.get('meant')}\", read as \"{g.get('read_as')}\". {g.get('why_this_stage')} Fix: {g.get('fix')}"]
        if gap.get("landed"):
            L += ["", "Landed:", *[f"- {x}" for x in gap["landed"]]]
    return "\n".join(L) + "\n"


def run(name, intent, sheets=None, text=None, out_dir=None, call=_call):
    """One cold read plus meaning gap. `call(seat_id, system, prompt, schema, cwd)` is room.call_seat in Studio, a fake in tests."""
    out_dir = out_dir or os.path.join(CHECKS, f"{re.sub(r'[^A-Za-z0-9_-]+', '-', name)[:60]}-{datetime.datetime.now():%Y%m%d-%H%M%S}")
    os.makedirs(out_dir, exist_ok=True)
    r1 = call("cold_viewer", VIEWER_SYSTEM, viewer_prompt(sheets, text), COLD_READ_SCHEMA, out_dir)
    if r1.get("status") != "ok":
        return {"status": "failed", "step": "cold_read", "error": r1.get("error") or r1.get("status"), "dir": out_dir}
    if sheets and call is _call:
        missing_reads = __import__("room").missing_successful_reads(r1.get("meta"), [row["file"] for row in sheets], out_dir)
        if missing_reads:
            return {"status": "failed", "step": "cold_read", "error": "viewer did not successfully open every frame sheet", "missing": missing_reads, "dir": out_dir}
    cold = r1["artifact"]
    leaks = check_viewer_isolation(cold, sheets) if sheets else []
    write_text(os.path.join(out_dir, "cold-read.json"), json.dumps(cold, ensure_ascii=False, indent=2))
    gap = None
    if intent and intent.strip():
        r2 = call("meaning_checker", GAP_SYSTEM, gap_prompt(cold, intent), GAP_SCHEMA, out_dir)
        if r2.get("status") != "ok":
            return {"status": "failed", "step": "meaning_gap", "error": r2.get("error") or r2.get("status"), "dir": out_dir, "cold_read": cold}
        gap = r2["artifact"]
        bad = [g for g in gap.get("gaps") or [] if g.get("stage") not in STAGES]
        if bad:
            return {"status": "failed", "step": "meaning_gap", "error": "gap without a known stage", "dir": out_dir}
        write_text(os.path.join(out_dir, "meaning-gap.json"), json.dumps(gap, ensure_ascii=False, indent=2))
    source = "plan text (intent removed)" if text is not None else ", ".join(os.path.basename(s["file"]) for s in sheets or [])
    write_text(os.path.join(out_dir, "report.md"), report_md(name, cold, gap, leaks, source))
    return {"status": "ok", "dir": out_dir, "cold_read": cold, "meaning_gap": gap, "not_cold": leaks,
            "back_to_story": bool(gap and (gap.get("verdict") == "back_to_story" or any(g.get("stage") == "story" for g in gap.get("gaps") or [])))}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("video")
    v.add_argument("clip")
    v.add_argument("--intent", help="text file: what we meant, by part")
    v.add_argument("--name")
    pl = sub.add_parser("plan")
    pl.add_argument("project")
    pl.add_argument("--intent", help="text file; default: the project's structure/story.md")
    a = ap.parse_args(argv)
    if a.cmd == "video":
        name = a.name or os.path.splitext(os.path.basename(a.clip))[0]
        out_dir = os.path.join(CHECKS, f"{re.sub(r'[^A-Za-z0-9_-]+', '-', name)[:60]}-{datetime.datetime.now():%Y%m%d-%H%M%S}")
        sheets, _ = frame_sheets(a.clip, out_dir)
        if not sheets:
            print("Could not read frames from the video.")
            return 1
        intent = open(a.intent, encoding="utf-8").read() if a.intent else ""
        res = run(name, intent, sheets=sheets, out_dir=out_dir)
    else:
        d = os.path.join(PIPE, "projects", a.project)
        intent_file = a.intent or os.path.join(d, "structure", "story.md")
        intent = open(intent_file, encoding="utf-8").read() if os.path.isfile(intent_file) else ""
        res = run(f"{a.project}-plan", intent, text=plan_text(d))
    print(json.dumps({k: res.get(k) for k in ("status", "dir", "back_to_story", "not_cold", "error", "step")}, ensure_ascii=False))
    return 0 if res.get("status") == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
