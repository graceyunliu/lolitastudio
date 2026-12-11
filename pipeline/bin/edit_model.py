#!/usr/bin/env python3
"""The edit file (auto-edit Phase 1, Nov 30 2026; tech-spec section 2).

One folder per project version: projects/<id>/edit/ (edit.<version>/ when the project has versions):
  edit.yaml        the cut: global keys (base, size, fps, grade, fade_out_s, song, direction, deck_style) and segments
  versions/<name>/ earlier cuts, each with its edit.yaml (v11, v12 from montage files; cut from the Cut tab; lgc-v1 from lgc's edit.yaml)
  song.json, material.json, flaws.yaml, plan.json, plan.md, sheets/   (Phase 2: measures, repair pass and plan)

Migration (R1): the Cut tab's per-clip settings (review.yaml `cut`, `_cut.look`) become one segment per clip, in Cut order;
montage*.yaml files keep their segments; lgc.py's edit.yaml ops become segments too. The old keys stay readable.
Rule for which cut is current: an edit made from a montage or a plan is fixed (its segments are the cut). A project
without one follows its Cut list: Studio builds the edit from the kept clips each time, so a new keeper shows up in it.

    python3 bin/edit_model.py migrate <project>     write edit/ for a project that has none (never overwrites)
    python3 bin/edit_model.py show <project>        the current edit's segments in plain words
"""
import copy
import datetime
import glob
import os
import re
import sys

import yaml
from studio_files import atomic_write

HERE = os.path.dirname(os.path.abspath(__file__))
XFADE = {"dissolve": "fade", "fadeblack": "fadeblack", "fadewhite": "fadewhite", "blur": "hblur", "wipe": "wipeleft", "zoom": "zoomin",
         "slide": "slideleft", "circle": "circleopen"}
HEADER = ("# Studio's edit file (auto-edit, Nov 30 2026). The Cut tab, compile, lgc.py render and tools/montage.py render from it\n"
          "# (bin/edit_engine.py). Hand-editable; keys in bin/edit_engine.py. source says where this cut came from.\n")


def edit_dir(d, version=None):
    return os.path.join(d, f"edit.{version}" if version else "edit")


def edit_file(d, version=None):
    return os.path.join(edit_dir(d, version), "edit.yaml")


def read(path):
    if not os.path.exists(path):
        return None
    return yaml.safe_load(open(path, encoding="utf-8")) or None


def write(path, edit, *, recover=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    text = yaml.safe_dump(edit, allow_unicode=True, sort_keys=False, default_flow_style=None, width=140)
    atomic_write(path, HEADER + text, recover=recover)


def load(d, version=None):
    return read(edit_file(d, version))


def is_fixed(edit):
    """A fixed edit's segments are the cut; one that follows the Cut list is rebuilt from the kept clips."""
    return bool(edit) and ((edit.get("source") or {}).get("kind") not in (None, "cut"))


def _rel(path, clips_dir, d):
    p = os.path.abspath(path)
    for base in (clips_dir, d):
        if base and p.startswith(os.path.abspath(base) + os.sep):
            return os.path.relpath(p, base)
    return p


def from_montage(spec, name=None):
    e = {"base": "montage", "source": {"kind": "montage", "file": name, "version": spec.get("version")}}
    for k, v in spec.items():
        if k != "segments":
            e[k] = copy.deepcopy(v)
    e["segments"] = copy.deepcopy(spec.get("segments") or [])
    return e


def cut_size(aspect):
    return [1280, 720] if (aspect or "16:9") == "16:9" else [720, 1280]


def from_cut(items, look=None, aspect="9:16", mode="both", clips_dir=None, d=None, sound=False, fps=30):
    """The Cut list (kept clips in story order, per-clip settings) as an edit: one segment per clip, base cut."""
    look = look or {}
    g = {}
    if look.get("grade"):
        g["look"] = look["grade"]
    for k in ("grain", "vignette", "letterbox"):
        if look.get(k):
            g[k] = True
    segs = []
    for it in items:
        fx = dict(it.get("fx") or {})
        s = {"clip": _rel(it["file"], clips_dir, d), "id": it.get("id"), "kind": it.get("kind") or "clip",
             "pieces": [[fx.get("trim_in") or 0.0, fx.get("trim_out"), float(fx.get("speed") or 1)]]}
        for k in ("smooth", "ramp", "reverse", "crop_pos", "zoom", "flash", "shake", "glitch", "blur_in", "bw", "fade_in", "fade_out", "note"):
            if fx.get(k) not in (None, "", False):
                s[k] = fx[k]
        if fx.get("freeze"):
            s["hold_end"] = fx["freeze"]
        segs.append(s)
    for i, it in enumerate(items[:-1]):               # the Cut tab keeps a transition on the clip it leaves; the edit keeps it on the one it enters
        fx = it.get("fx") or {}
        if fx.get("transition") and fx["transition"] != "cut":
            segs[i + 1]["xfade_in"] = float(fx.get("transition_dur") or 0.5)
            segs[i + 1]["xfade_type"] = XFADE.get(fx["transition"], "fade")
    e = {"base": "cut", "source": {"kind": "cut", "mode": mode}, "size": cut_size(aspect), "fps": int(fps), "grade": g, "segments": segs}
    if sound:
        e["keep_sound"] = True
    return e


def from_ops(ed, resolution=(1080, 1920)):
    """lgc.py's edit.yaml (`edit: ops`) as an edit, base cut. Cuts are straight cuts (the old renderer blended 0.04 s at each)."""
    ops = ed.get("ops") or []
    g0 = ed.get("grade") or {}
    g = {k: g0[k] for k in ("contrast", "saturation", "gamma") if k in g0}
    if g0.get("vignette"):
        g["vignette"] = g0["vignette"]
    if g0.get("grain"):
        g["grain"] = g0["grain"]
    segs = []
    for op in ops:
        sp = float(op.get("speed", 1.0))
        s = {"clip": op["clip"], "pieces": [[float(op.get("in", 0) or 0), op.get("out"), sp]]}
        if op.get("zoom"):
            s["zoom"] = [float(op["zoom"][0]), float(op["zoom"][1])]
        if op.get("reverse"):
            s["reverse"] = True
        if sp < 0.9:
            s["smooth"] = True
        if op.get("crop"):
            s["crop_band"] = {"top": op["crop"].get("top", 0.0), "height": op["crop"].get("height", 1.0)}
        if op.get("hold_last"):
            s["hold_end"] = float(op["hold_last"])
        if op.get("reason"):
            s["note"] = op["reason"]
        segs.append(s)
    for i, op in enumerate(ops[:-1]):
        if op.get("transition") in ("fade", "fadewhite", "fadeblack") and float(op.get("transition_s") or 0):
            segs[i + 1]["xfade_in"] = float(op["transition_s"])
            segs[i + 1]["xfade_type"] = op["transition"]
    return {"base": "cut", "source": {"kind": "lgc", "version": ed.get("version")}, "size": list(ed.get("size") or resolution),
            "fps": int(ed.get("fps", 30)), "grade": g, "fade_out_s": float(ed.get("fade_out_s") or 0), "captions": ed.get("captions") or [],
            "encode": {"preset": "veryfast", "crf": 18, "pix_fmt": "yuv420p"}, "segments": segs}


def rate_file(d, version=None):
    return os.path.join(edit_dir(d, version), "rate.json")


def edit_rate(d, version, paths, project=None, ffprobe="ffprobe", save=True):
    """(fps, why) for an edit, chosen before planning so the planner, frame-timed effects, preview and export share it
    (editing.md section 0c, Dec 10 2026). A saved rate wins, then the rate of an edit that already exists (existing edits keep
    theirs), then: the project's `edit_fps`, 24 when every source clip is 24 fps, else the 30 fps fallback for mixed or
    unknown rates. The choice is saved next to the edit unless save is False (the Cut tab derives its edit on every look)."""
    import json
    try:
        with open(rate_file(d, version), encoding="utf-8") as fh:
            saved = json.load(fh)
        if int(saved["fps"]) > 0:
            return int(saved["fps"]), saved.get("why") or "saved with the edit"
    except (OSError, ValueError, KeyError, TypeError):
        pass
    existing = load(d, version)
    if existing and existing.get("fps"):
        return int(existing["fps"]), "the edit already in the project"
    import frame_review
    fps, why = frame_review.choose_rate(paths, ffprobe, project)
    if save:
        os.makedirs(edit_dir(d, version), exist_ok=True)
        atomic_write(rate_file(d, version), json.dumps({"fps": fps, "why": why, "chosen": datetime.date.today().isoformat()}, ensure_ascii=False) + "\n")
    return fps, why


def montage_files(d):
    out = []
    for f in sorted(glob.glob(os.path.join(d, "montage*.yaml"))):
        try:
            spec = yaml.safe_load(open(f, encoding="utf-8")) or {}
        except yaml.YAMLError:
            continue
        if spec.get("segments"):
            out.append((os.path.basename(f), spec))
    return out


def migrate(d, version=None, cut_items=None, look=None, aspect="9:16", mode="both", clips_dir=None, ops_edit=None, resolution=(1080, 1920)):
    """Writes edit/ for a project that has none. Every earlier cut becomes a version; the current edit.yaml is the newest
    montage if there is one, else the Cut list. Returns a list of plain lines saying what it did. Never overwrites."""
    ed = edit_dir(d, version)
    if os.path.exists(os.path.join(ed, "edit.yaml")):
        return ["edit/edit.yaml already exists; nothing changed"]
    said, newest = [], None
    stamp = datetime.date.today().isoformat()
    for name, spec in montage_files(d):
        e = from_montage(spec, name)
        v = f"v{spec.get('version') or name}"
        write(os.path.join(ed, "versions", v, "edit.yaml"), e)
        said.append(f"{name} -> versions/{v} ({len(e['segments'])} segments)")
        if newest is None or float(spec.get("version") or 0) >= float(newest[1].get("version") or 0):
            newest = (v, e)
    if cut_items:
        e = from_cut(cut_items, look, aspect, mode, clips_dir, d)
        write(os.path.join(ed, "versions", "cut", "edit.yaml"), e)
        said.append(f"Cut list -> versions/cut ({len(e['segments'])} segments)")
    if ops_edit and ops_edit.get("ops"):
        e = from_ops(ops_edit, resolution)
        v = f"lgc-v{ops_edit.get('version') or 1}"
        write(os.path.join(ed, "versions", v, "edit.yaml"), e)
        said.append(f"edit.yaml (lgc render) -> versions/{v} ({len(e['segments'])} segments)")
    if newest:
        cur = copy.deepcopy(newest[1])
        cur["source"]["migrated"] = stamp
        write(os.path.join(ed, "edit.yaml"), cur)
        said.append(f"current cut: {newest[0]} (fixed: its segments are the cut)")
    elif said:
        write(os.path.join(ed, "edit.yaml"), {"base": "cut", "source": {"kind": "cut", "mode": mode, "migrated": stamp}, "segments": []})
        said.append("current cut: follows the Cut list")
    return said


def describe(seg):
    """One segment in plain words (R17)."""
    ps = []
    for a, b, s in ([list(x) for x in seg.get("pieces")] if seg.get("pieces") else [[seg.get("in", 0), seg.get("out"), seg.get("speed", 1)]]):
        sp = float(s or 1)
        ps.append(f"{float(a or 0):.1f} to {('%.1f' % float(b)) if b is not None else 'end'} s" + ("" if abs(sp - 1) < 1e-3 else f" at {sp:g}x"))
    words = ["plays " + ", then ".join(ps)]
    names = {"punch": "punch zoom", "shake": "shake", "whip_in": "whip in", "whip_out": "whip out", "flash_in": "white flash in",
             "flash_out": "white flash out", "rgb_hit": "colour split", "step_print": "step print", "freeze": "freeze",
             "light_wipe_in": "light wipe in", "light_wipe_out": "light wipe out", "reverse": "reversed", "glitch": "glitch",
             "blur_in": "blur in", "bw": "black and white", "mirror": "mirror split", "hold_end": "holds the last frame",
             "fade_in": "fades in", "fade_out": "fades out", "smooth": "smooth slow motion", "ramp": "speed ramp"}
    for k, w in names.items():
        if seg.get(k) not in (None, False, 0, ""):
            words.append(w)
    z = seg.get("zoom")
    if z:
        words.append("punch-in" if z == "punch" else "slow push")
    if seg.get("flash") in ("white", "blue"):
        words.append(f"flash {seg['flash']}")
    if seg.get("xfade_in"):
        words.append(f"{'crossfade' if (seg.get('xfade_type') or 'fade') == 'fade' else seg.get('xfade_type')} in {float(seg['xfade_in']):.2f} s")
    return " · ".join(words)


def main(argv):
    if len(argv) < 3 or argv[1] not in ("migrate", "show"):
        sys.exit(__doc__)
    sys.path.insert(0, HERE)
    import lgc
    pid = argv[2]
    d, p, *_ = lgc.load(pid)
    if argv[1] == "show":
        e = load(d, p.get("_version"))
        if not e:
            sys.exit("no edit/edit.yaml yet")
        for i, s in enumerate(e.get("segments") or []):
            print(f"{i + 1:2d}. {s['clip']}: {describe(s)}")
        return
    import ui
    st = ui.state(pid)
    ops = (lgc.yload(os.path.join(d, p["_edit_file"])) or {}).get("edit") if os.path.exists(os.path.join(d, p["_edit_file"])) else None
    for line in migrate(d, p.get("_version"), st["cut"]["items"], st.get("cut_look"), p.get("_aspect"), st["cut"].get("mode"),
                        p["_clips"], ops, p.get("_resolution") or (1080, 1920)):
        print(line)


if __name__ == "__main__":
    main(sys.argv)
