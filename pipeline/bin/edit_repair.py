#!/usr/bin/env python3
"""Repair pass (auto-edit R6, Nov 30 2026; kb/craft/editing.md section 0b, tech-spec section 4b).

Flaws are kept per clip in edit/flaws.yaml, so every later plan starts from them. Three sources:
  recorded   repairs already written on earlier cuts (every `repair:` line in montage*.yaml and edit/versions/*), with
             the window the cut left out, read from the pieces around it
  measure    "look here" flags from bin/measure.py: possible jumps inside a clip, the end of every long clip (drift
             collects there), dead stretches. Never applied on their own: they wait for an eye.
  editor     the Editor's eye on the join sheets (a seat call in the auto-cut job, Phase 3) or Grace's own note
Repair order: trim, then hide, then bridge; what can't be fixed becomes a regeneration card (fix: regenerate).
"""
import datetime
import glob
import os
import re

import yaml

FLAW_WORDS = {"drift": "drift", "background_drift": "background drift", "join_mismatch": "join mismatch", "hidden_jump": "hidden jump",
              "scene_geometry": "the place changes shape", "identity_change": "identity change", "contact_break": "contact break",
              "physics_oddity": "odd physics", "dead_stretch": "dead stretch", "story_gap": "story gap"}
FLAW_ZH = {"drift": "漂移", "background_drift": "背景漂移", "join_mismatch": "接点不齐", "hidden_jump": "暗跳", "scene_geometry": "场景变形",
           "identity_change": "人物变样", "contact_break": "接触穿模", "physics_oddity": "物理异常", "dead_stretch": "空镜过长", "story_gap": "情节缺口"}


def flaws_file(edir):
    return os.path.join(edir, "flaws.yaml")


def load(edir):
    f = flaws_file(edir)
    if os.path.exists(f):
        return (yaml.safe_load(open(f, encoding="utf-8")) or {}).get("flaws") or []
    return []


def save(edir, flaws):
    os.makedirs(edir, exist_ok=True)
    tmp = flaws_file(edir) + ".part"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("# Flaws found in this project's clips (auto-edit repair pass). Kept per clip, so every plan starts from them.\n"
                "# window: source seconds the viewer must not see. fix: trim | hide | bridge | regenerate. confirmed: false = look here.\n")
        yaml.safe_dump({"flaws": flaws}, f, allow_unicode=True, sort_keys=False, width=140)
    os.replace(tmp, flaws_file(edir))


def plain(text):
    """'physics_oddity: she dropped in ...' -> '物理异常 odd physics: she dropped in ...' (no ids on a card)."""
    m = re.match(r"\s*([a-z_]+)\s*:\s*(.*)", text or "", re.S)
    if m and m.group(1) in FLAW_WORDS:
        return f"{FLAW_ZH[m.group(1)]} {FLAW_WORDS[m.group(1)]}: {m.group(2).strip()}"
    return text or ""


def _pieces(seg):
    p = seg.get("pieces")
    return [list(x) for x in p] if p else [[seg.get("in", 0.0), seg.get("out"), seg.get("speed", 1.0)]]


def window_from(seg, text, duration=None):
    """What the earlier cut left out of the clip around this repair: a gap between pieces, else the tail it cut, else the head."""
    ps = sorted(_pieces(seg), key=lambda x: float(x[0] or 0))
    gaps = [[float(a[1]), float(b[0])] for a, b in zip(ps, ps[1:]) if a[1] is not None and float(b[0]) - float(a[1]) > 0.1]
    if gaps:
        return max(gaps, key=lambda g: g[1] - g[0]), "trim"
    last = ps[-1][1]
    if last is not None and (duration is None or float(last) < duration - 0.2):
        return [round(float(last), 2), round(duration, 2) if duration else None], "trim"
    first = float(ps[0][0] or 0)
    if first > 0.1:
        return [0.0, first], "trim"
    return None, "hide"


def recorded(d, edir, durations=None):
    """Repairs written on earlier cuts of this project, one per clip and flaw."""
    durations = durations or {}
    out, seen = [], set()
    srcs = []
    for f in sorted(glob.glob(os.path.join(d, "montage*.yaml"))):
        srcs.append((os.path.basename(f), f))
    for f in sorted(glob.glob(os.path.join(edir, "versions", "*", "edit.yaml"))):
        srcs.append(("edit " + os.path.basename(os.path.dirname(f)), f))
    for label, f in srcs:
        try:
            spec = yaml.safe_load(open(f, encoding="utf-8")) or {}
        except yaml.YAMLError:
            continue
        ver = spec.get("version") or (spec.get("source") or {}).get("version")
        for seg in spec.get("segments") or []:
            txt = seg.get("repair")
            if not txt:
                continue
            m = re.match(r"\s*([a-z_]+)\s*:", txt)
            flaw = m.group(1) if m and m.group(1) in FLAW_WORDS else "drift"
            key = (seg["clip"], flaw)
            if key in seen:
                continue
            seen.add(key)
            win, fix = window_from(seg, txt, durations.get(seg["clip"]))
            sm = re.match(r"([A-Za-z]{1,4}\d{1,3}[a-z]?)_", os.path.basename(seg["clip"]))
            out.append({"clip": seg["clip"], "shot": sm.group(1) if sm else "", "flaw": flaw, "window": win, "fix": fix,
                        "words": re.sub(r"^\s*[a-z_]+\s*:\s*", "", txt).strip(), "found_by": f"recorded ({label}{' v' + str(ver) if ver and str(ver) not in label else ''})",
                        "confirmed": True, "date": datetime.date.today().isoformat()})
    return out


def measure_flags(material, clips):
    """Look-here flags from the measures (never applied without an eye)."""
    out = []
    for c in clips:
        m = (material.get("clips") or {}).get(os.path.basename(c))
        if not m:
            continue
        sm = re.match(r"([A-Za-z]{1,4}\d{1,3}[a-z]?)_", os.path.basename(c))
        shot = sm.group(1) if sm else ""
        for t in m.get("jumps") or []:
            out.append({"clip": os.path.basename(c), "shot": shot, "flaw": "hidden_jump", "window": [round(max(0, t - 0.2), 2), round(t + 0.2, 2)],
                        "fix": "hide", "words": f"a sudden change at {t:.1f} s: the model may have cut inside the clip", "found_by": "measure", "confirmed": False})
        if m.get("duration", 0) > 6:
            a = round(m["duration"] - 2.0, 2)
            out.append({"clip": os.path.basename(c), "shot": shot, "flaw": "drift", "window": [a, m["duration"]], "fix": "trim",
                        "words": f"the last 2 s of a long clip, where drift collects: check faces, costumes and positions after {a:.1f} s",
                        "found_by": "measure", "confirmed": False})
    return out


def run(d, edir, clips, material, durations=None):
    """The repair pass: merges recorded repairs and measure flags into edit/flaws.yaml (a flaw already there is kept as
    it is, with Grace's or the Editor's word on it), returns all flaws for these clips."""
    have = load(edir)
    keys = {(f["clip"], f["flaw"], f.get("found_by", "").split(" ")[0]) for f in have}
    new = []
    for f in recorded(d, edir, durations) + measure_flags(material, clips):
        k = (f["clip"], f["flaw"], f["found_by"].split(" ")[0])
        if k not in keys and not any(h["clip"] == f["clip"] and h["flaw"] == f["flaw"] and h.get("confirmed") for h in have if not f.get("confirmed")):
            keys.add(k)
            new.append(f)
    allf = have + new
    if new or not os.path.exists(flaws_file(edir)):
        save(edir, allf)
    names = {os.path.basename(c) for c in clips}
    return [f for f in allf if f["clip"] in names], len(new)


def clean_windows(duration, flaws):
    """Parts of a clip the plan may use: the whole clip minus every confirmed flaw window that is trimmed."""
    cuts = sorted([float(f["window"][0]), float(f["window"][1] if f["window"][1] is not None else duration)]
                  for f in flaws if f.get("confirmed") and f.get("fix") == "trim" and f.get("window"))
    out, t = [], 0.0
    for a, b in cuts:
        if a > t + 0.05:
            out.append([round(t, 3), round(a, 3)])
        t = max(t, b)
    if duration - t > 0.05:
        out.append([round(t, 3), round(duration, 3)])
    return out
