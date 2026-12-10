#!/usr/bin/env python3
"""Staging checks on a shot plan, from the checker rubric (Katz, Film Directing: Shot by Shot).

These read only what the plan already holds: scenes.yaml (marks, cameras, the line) and each shot's scene,
camera_setup, framing and blocking. Nobody looks at a picture here, and no model is asked anything.

Every finding carries a level:
  "must"   - the plan is missing something a later step needs. Breaking it is always a mistake.
  "advice" - a staging technique. Breaking it is sometimes right, so it is shown to Grace and never blocks.

Rubric lines covered (the ids are the rubric's):
  D2  each person's facing is recorded at each mark                                  must
  D5  paired close setups match each other (lens, height, distance)                  advice
  D6  a scene that will be cut has one shot wide enough to hold both people          advice
  D7  the scene reuses its camera setups                                             advice
  D8  someone seen from behind is seen from the front in another shot                advice
D5 to D8 are dialogue staging. They run only in a scene where two people face each other in some shot.

Already covered elsewhere, so not repeated here: S1 and S2 (the 180-degree line, blocking.check), S8 (screen-side
flips, blocking.check), P1 to P3 (rooms and room masters, geography), P5 (recurring props, prop_checks).

Not wired into the plan gate. `problems()` returns the findings; the caller decides where they are shown.
"""
import math
import re

import blocking as B

# The size a shot is framed at, read from the start of its framing text ("CU 罗真, 85mm", "过肩二人, 50mm").
_SIZES = (("ECU", r"ECU|大特写"), ("OTS", r"OTS|过肩"), ("MCU", r"MCU|中近景"), ("CU", r"CU|特写"), ("MS", r"MS|中景"),
          ("WS", r"EWS|WS|LS|全景|远景"))


def size_of(shot):
    text = str(shot.get("framing") or "")
    for name, rx in _SIZES:
        if re.search(rx, text, re.I):
            return name
    return None


def _camera_shots(shots, scene_id):
    return [s for s in shots if s.get("scene") == scene_id and s.get("status") != "cut" and not s.get("make")
            and s.get("camera_setup")]


def _layouts(scene, shots, names):
    """[(shot, camera, layout)] for the shots of one scene that resolve; a shot blocking.check already rejects is skipped."""
    out = []
    for s in shots:
        if not s.get("blocking"):
            continue
        try:
            c, lay = B.shot_layout(scene, s, names)
        except (KeyError, TypeError, ValueError):
            continue
        out.append((s, c, lay))
    return out


def _in_frame(L):
    return L["u"] is not None and abs(L["u"]) <= 1


def _toward(L, other, within=35):
    """Is L turned toward `other`? Both are layout rows of the same shot."""
    f = L.get("facing_deg")
    if not isinstance(f, (int, float)) or L["start"] == other["start"]:
        return False
    want = math.degrees(math.atan2(other["start"][1] - L["start"][1], other["start"][0] - L["start"][0]))
    return abs((f - want + 540) % 360 - 180) <= within


def exchanges(rows):
    """The pairs who face each other in some shot of this scene: {frozenset({a, b})}. These are the people a dialogue
    scene is staged around. A cat watching a door, or a man watching a woman who never turns, is not an exchange, and
    the dialogue-staging lines (D5 to D8) do not apply to it."""
    out = set()
    for _s, _c, lay in rows:
        for i, a in enumerate(lay):
            for b in lay[i + 1:]:
                if _toward(a, b) and _toward(b, a):
                    out.add(frozenset((a["char"], b["char"])))
    return out


def facing_recorded(scene, shots):
    """D2: the plan says which way each person faces. Without it the layout line cannot say who looks where."""
    out = []
    for s in shots:
        for who, b in (s.get("blocking") or {}).items():
            if isinstance(b, dict) and b.get("facing") is None:
                out.append((s["id"], "D2", "must", f"{who} has a mark but no facing; say what or whom they face"))
    return out


def master_holds_everyone(scene, rows, pairs):
    """D6: a scene that is cut into several shots has one shot that shows the two people of each exchange together."""
    if len(rows) < 3:
        return []
    name = {L["char"]: L["name"] for _s, _c, lay in rows for L in lay}
    out = []
    for pair in sorted(pairs, key=sorted):
        if any(pair <= {L["char"] for L in lay if _in_frame(L)} for _s, _c, lay in rows):
            continue
        who = " and ".join(sorted(name[c] for c in pair))
        out.append((f"scene {scene['id']}", "D6", "advice",
                    f"no shot holds {who} in frame together; a wide master lets the viewer place them"))
    return out


def faces_are_covered(scene, rows, pairs):
    """D8: a person we only ever see from behind in a scene. One shot from the front fixes it."""
    seen, name = {}, {}
    for _s, _c, lay in rows:
        for L in lay:
            if _in_frame(L) and L["facing"]:
                seen.setdefault(L["char"], []).append(L["facing"])
                name[L["char"]] = L["name"]
    out = []
    talking = set().union(*pairs) if pairs else set()
    for who, facings in seen.items():
        if who in talking and all("back to camera" in f for f in facings):
            out.append((f"scene {scene['id']}", "D8", "advice",
                        f"{name[who]} is only ever seen from behind in this scene ({len(facings)} shot{'s' if len(facings) != 1 else ''}); "
                        f"give one setup that faces them"))
    return out


def setups_are_reused(scene, shots):
    """D7: a real crew returns to a few camera positions. A scene where every shot stands somewhere new gives the
    stills model that many chances to redraw the room."""
    used = [s["camera_setup"] for s in shots]
    if len(used) >= 4 and len(set(used)) == len(used):
        return [(f"scene {scene['id']}", "D7", "advice",
                 f"all {len(used)} shots in this scene use a different camera setup; returning to a few setups keeps the room steady")]
    return []


def _subject(lay):
    """The one person a close shot is about: alone in frame, or the one facing us over the other's shoulder."""
    seen = [L for L in lay if _in_frame(L)]
    if len(seen) == 1:
        return seen[0]
    front = [L for L in seen if L["facing"] and "back to camera" not in L["facing"]]
    return front[0] if len(seen) == 2 and len(front) == 1 else None


def paired_setups_match(scene, rows, pairs):
    """D5: the two close-ups (or the two over-the-shoulders) of an exchange share lens, height and distance, so the
    two faces are the same size on screen and the cut between them is not felt."""
    by_size = {}
    for s, c, lay in rows:
        size = size_of(s)
        subj = _subject(lay)
        if size in ("CU", "MCU", "OTS", "ECU") and subj is not None:
            by_size.setdefault(size, {}).setdefault(subj["char"], (s, c, subj))
    out = []
    for size, per in by_size.items():
        people = sorted(per)
        for i, a in enumerate(people):
            for b in people[i + 1:]:
                (sa, ca, la), (sb, cb, lb) = per[a], per[b]
                if frozenset((a, b)) not in pairs or sa["camera_setup"] == sb["camera_setup"]:
                    continue
                diffs = []
                if ca.get("lens", 35) != cb.get("lens", 35):
                    diffs.append(f"lens {ca.get('lens', 35)}mm against {cb.get('lens', 35)}mm")
                ha, hb = float(ca.get("height", 1.6)), float(cb.get("height", 1.6))
                if abs(ha - hb) > 0.2:
                    diffs.append(f"height {ha:g} m against {hb:g} m")
                da, db = math.dist(ca["at"], la["start"]), math.dist(cb["at"], lb["start"])
                if min(da, db) > 0 and max(da, db) / min(da, db) > 1.25:
                    diffs.append(f"distance {da:.1f} m against {db:.1f} m")
                if diffs:
                    out.append((sb["id"], "D5", "advice",
                                f"the {size} of {la['name']} ({sa['camera_setup']}) and of {lb['name']} ({sb['camera_setup']}) do not match: "
                                + "; ".join(diffs) + ". Matching them makes the two faces the same size"))
    return out


def fight_only(project):
    """A project with the fight add-on and without the dialogue one: two people squared up are fighting, not talking."""
    mods = ((project or {}).get("project") or {}).get("modules") or []
    return "fight" in mods and "dialogue" not in mods


def problems(scene_by_id, shots, names=None, project=None):
    """-> [(shot id or "scene <id>", rubric id, "must" | "advice", text)], in scene order.
    `project` is the loaded project.yaml; in a fight-only project the dialogue-staging lines (D5 to D8) stay silent."""
    names = names or {}
    talk = not fight_only(project)
    out = []
    for sid, scene in scene_by_id.items():
        mine = _camera_shots(shots, sid)
        if not mine:
            continue
        cast = dict(names, **(scene.get("cast") or {}))
        rows = _layouts(scene, mine, cast)
        out += facing_recorded(scene, mine)
        pairs = exchanges(rows)
        if not pairs or not talk:   # nobody faces anybody, or it is a fight: the dialogue-staging lines stay silent
            continue
        out += master_holds_everyone(scene, rows, pairs)
        out += faces_are_covered(scene, rows, pairs)
        out += setups_are_reused(scene, mine)
        out += paired_setups_match(scene, rows, pairs)
    return out


def lines(findings, level=None):
    """Plain sentences for a report, optionally one level only."""
    return [f"{where}: {text} (rubric {rid})" for where, rid, lv, text in findings if level in (None, lv)]


if __name__ == "__main__":
    import os
    import sys
    from lgc import yload

    d = sys.argv[1]
    shots_doc = yload(os.path.join(d, "shots.yaml")) or {}
    pf = os.path.join(d, "project.yaml")
    found = problems(B.load_scenes(d), shots_doc.get("shots") or [], project=yload(pf) if os.path.exists(pf) else None)
    for row in lines(found):
        print(row)
    print(f"{sum(1 for f in found if f[2] == 'must')} must, {sum(1 for f in found if f[2] == 'advice')} advice")
