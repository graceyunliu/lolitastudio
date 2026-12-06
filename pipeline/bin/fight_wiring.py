"""Reference tracking and edit cues for staged screen fights."""
import math
from pathlib import Path
import re

import edit_engine


PHASES = ("定场", "起势", "攻", "挡", "击中", "亮相", "收势")
VIDEO = {".mp4", ".mov", ".m4v", ".webm"}
RAMP_SPEEDS = {"ramp up", "ramp down", "slow-mo"}


def enabled(p):
    return "fight" in ((p.get("project") or {}).get("modules") or [])


def references(kb):
    kb = Path(kb)
    grammar = kb / "fight-rhythm.md"
    table = grammar.read_text(encoding="utf-8").partition("## Reference clips studied")[2] if grammar.is_file() else ""
    studied = set()
    for line in table.splitlines():
        if re.match(r"\| R\d+ \|", line):
            names = re.findall(r"`([^`]+\.(?:mp4|mov|m4v|webm))`", line, re.I)
            prefix = re.sub(r"_part\d+\.[^.]+$", "", names[0]) if names else ""
            studied.update(prefix + name if prefix and name.startswith("_part") else name for name in names)
    files = (kb / "sources" / "fight-refs").glob("*")
    return sorted(file.name for file in files if file.is_file() and file.suffix.lower() in VIDEO and file.name not in studied)


def beat_map(directory):
    path = Path(directory) / "structure" / "beat-map.md"
    if not path.is_file():
        return []
    columns = None
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            if columns and rows:
                break
            continue
        cells = [text.strip().strip("`") for text in line.strip("|").split("|")]
        if all(key in cells for key in ("Shot", "In", "Dur", "Phase")):
            columns = cells
            continue
        if columns is None or len(cells) != len(columns):
            continue
        row = dict(zip(columns, cells))
        phase = row["Phase"]
        if phase not in PHASES or not re.fullmatch(r"[A-Za-z]{1,4}\d{1,3}[a-z]?", row["Shot"]):
            continue
        try:
            start, duration = float(row["In"]), float(row["Dur"])
        except ValueError:
            continue
        if math.isfinite(start) and math.isfinite(duration) and start >= 0 and duration > 0:
            rows.append({"shot": row["Shot"], "start": start, "duration": duration,
                         "phase": phase, "speed": row.get("Speed (edit)", "").strip().lower(),
                         "main": bool(re.search(r"main (?:peak|impact)|高潮", row.get("Note", ""), re.I))})
    return rows


def _ramp_pieces(start, end, speed):
    # Keep the source range and its output duration. Only change speed within it.
    split = .35 if speed == "slow-mo" else .5
    first = {"slow-mo": .75, "ramp up": .8, "ramp down": 1.2}[speed]
    middle = round(start + (end - start) * split * first, 4)
    second = (end - middle) / ((end - start) - (middle - start) / first)
    return [[start, middle, first], [middle, end, second]]


def _phrase_boundaries(cues, shot, start, end, fps):
    """Map contiguous beat-map rows to the selected source frames."""
    runtime = shot["end"] - shot["land"]
    if (abs(end - start - runtime) > .5 / fps
            or any(abs(left["start"] + left["duration"] - right["start"]) > .001
                   for left, right in zip(cues, cues[1:]))):
        return []
    boundaries = [start, *(round(start + cue["start"] - shot["land"], 4) for cue in cues[1:]), end]
    if any(right - left < 4 / fps for left, right in zip(boundaries, boundaries[1:])):
        return []
    return boundaries


def _phrase_pieces(cues, shot, start, end, fps):
    boundaries = _phrase_boundaries(cues, shot, start, end, fps)
    speeds = {cue["speed"] for cue in cues}
    if not boundaries or not speeds & RAMP_SPEEDS or speeds - (RAMP_SPEEDS | {"", "normal"}):
        return []
    pieces = []
    for cue, left, right in zip(cues, boundaries, boundaries[1:]):
        if cue["speed"] in RAMP_SPEEDS:
            pieces.extend(_ramp_pieces(left, right, cue["speed"]))
        else:
            pieces.append([left, right, 1])
    return pieces


def _phrase_freeze(cues, shot, start, end, fps, allow_ramp):
    freezes = [i for i, cue in enumerate(cues) if cue["speed"] == "freeze"]
    speeds = {"", "normal", "freeze"} | (RAMP_SPEEDS if allow_ramp else set())
    if len(freezes) != 1 or any(cue["speed"] not in speeds for cue in cues):
        return None
    index = freezes[0]
    boundaries = _phrase_boundaries(cues, shot, start, end, fps)
    if not boundaries or cues[index]["phase"] not in ("击中", "亮相"):
        return None
    left, right = boundaries[index:index + 2]
    frames = int(min(.3, (right - left) / 5) * fps)
    if not frames:
        return None
    hold = frames / fps
    speed = (right - left) / (right - left - hold)
    at = round((left - start + (right - left - hold) * .6) * fps) / fps
    pieces = []
    for i, (cue, a, b) in enumerate(zip(cues, boundaries, boundaries[1:])):
        if cue["speed"] in RAMP_SPEEDS:
            pieces.extend(_ramp_pieces(a, b, cue["speed"]))
        else:
            pieces.append([a, b, speed if i == index else 1])
    return pieces, {"at": at, "dur": hold}


def _cues_at_occurrence(cues, shot, fps):
    """A shot can appear in both the cold open and the main cut."""
    phrases = [cues[:1]]
    for previous, cue in zip(cues, cues[1:]):
        if cue["start"] - (previous["start"] + previous["duration"]) > .001:
            phrases.append([])
        phrases[-1].append(cue)
    if len(phrases) == 1:
        return cues
    return next((phrase for phrase in phrases
                 if abs(phrase[0]["start"] - shot["land"]) <= .5 / fps
                 and abs(phrase[-1]["start"] + phrase[-1]["duration"] - shot["end"]) <= .5 / fps), cues)


def apply_cues(plan, rows, deck, style):
    """Use explicit compatible timing cues without moving any shot boundaries."""
    import edit_plan

    if not rows:
        return
    edit = plan["draft_edit"]
    sections = [(section, shot) for section in plan["sections"] for shot in section["shots"]]
    occupied = {id(section) for section in plan["sections"]
                if any(move.get("by") != "signature" for shot in section["shots"] for move in shot.get("moves") or [])}
    has_freeze = any(s.get("freeze") or any(event[3] for event in edit_engine.impact_events(s, edit.get("fps") or 30))
                     for s in edit["segments"])
    fps = edit.get("fps") or 30
    notes = []
    retimed = []
    for segment, (section, shot) in zip(edit["segments"], sections):
        cues = [row for row in rows if row["shot"] == shot["shot"]]
        if not cues:
            continue
        cues = _cues_at_occurrence(cues, shot, fps)
        phases = ", ".join(dict.fromkeys(row["phase"] for row in cues))
        existing = segment.get("note") or ""
        segment["note"] = f"{existing} · Fight beat: {phases}".strip(" ·")
        if "亮相" in phases:
            notes.append(f"{shot['shot']} · 亮相: let the pose read.")
        if len(cues) > 1:
            map_end = cues[-1]["start"] + cues[-1]["duration"]
            if max(abs(cues[0]["start"] - shot["land"]), abs(map_end - shot["end"])) > .5 / fps:
                if any(cue["speed"] in RAMP_SPEEDS or cue["speed"] == "freeze" for cue in cues):
                    retimed.append(shot["shot"])
                continue
        if cues[0]["phase"] == "击中" and not (segment.get("xfade_in") or segment.get("xfade_beats")):
            notes.append(f"{shot['shot']} · cut into the marked impact at {shot['land']:.2f}s.")
        pieces = edit_engine.pieces_of(segment)
        runtime = shot["end"] - shot["land"]
        if (len(pieces) != 1
                or segment.get("xfade_in") or segment.get("xfade_beats") or segment.get("fit")
                or segment.get("freeze") or segment.get("hold_end") or segment.get("hits") or id(section) in occupied):
            continue
        start, end, speed = pieces[0]
        if speed != 1 or end is None or abs(end - start - runtime) > .06 or runtime < .5:
            continue
        cue = cues[0]
        whole_shot = len(cues) == 1 and abs(cue["duration"] - runtime) <= .15
        ramp = []
        allow_ramp = edit_plan.allowed(deck, style, "speed_ramp")
        if allow_ramp:
            if whole_shot and cue["speed"] in RAMP_SPEEDS:
                ramp = _ramp_pieces(start, end, cue["speed"])
            elif len(cues) > 1:
                ramp = _phrase_pieces(cues, shot, start, end, fps)
        freeze = None
        if not has_freeze and edit_plan.allowed(deck, style, "time_freeze"):
            if whole_shot and cue["speed"] == "freeze" and cue["phase"] in ("击中", "亮相"):
                hold = max(1, round(min(.3, runtime / 5) * fps)) / fps
                freeze = [[start, round(end - hold, 4), 1]], {"at": round(runtime - 2 * hold, 4), "dur": round(hold, 4)}
            elif len(cues) > 1:
                freeze = _phrase_freeze(cues, shot, start, end, fps, allow_ramp)
        if ramp:
            segment["pieces"] = ramp
            if "speed_ramp" not in segment["moves"]:
                segment["moves"].append("speed_ramp")
            shot.setdefault("moves", []).append(edit_plan._move(deck, style, "speed_ramp", "From the fight beat map.", "rule", False))
            occupied.add(id(section))
            timing = cue["speed"] if whole_shot else "speed cues within the shot"
            notes.append(f"{shot['shot']} · {timing} from the beat map, within its existing shot length.")
        elif freeze:
            segment["pieces"], segment["freeze"] = freeze
            segment["freeze"]["keep_sound"] = True
            combined = any(cue["speed"] in RAMP_SPEEDS for cue in cues)
            cards = ("speed_ramp", "time_freeze") if combined else ("time_freeze",)
            for card in cards:
                if card not in segment["moves"]:
                    segment["moves"].append(card)
                move = edit_plan._move(deck, style, card, "From the fight beat map.", "rule")
                if combined:
                    move["recipe"] = "fight_timing"
                shot.setdefault("moves", []).append(move)
            occupied.add(id(section))
            has_freeze = True
            timing = "speed cues and a brief freeze" if combined else "brief freeze"
            notes.append(f"{shot['shot']} · {timing} from the beat map, within its existing shot length.")
        elif len(cues) > 1 and any(row["speed"] == "freeze" for row in cues):
            notes.append(f"{shot['shot']} · review the marked freeze before applying it.")
    if retimed:
        shots = ", ".join(dict.fromkeys(retimed))
        notes.append(f"The fight map timing differs from this cut on {shots}. Review their speed and freeze cues before applying them.")
    plan["notes"].extend(dict.fromkeys(notes))


def draft_table(shots, beats=()):
    lines = ["# Fight beat map draft", "", "Check the phases and the main impact against the footage and song.",
             "", "| # | Shot | In | Dur | Phase | Action | Speed (edit) | Song cue | Note |",
             "|---|---|---|---|---|---|---|---|---|"]
    for shot in shots:
        span = shot.get("time")
        if shot.get("status") == "cut" or not isinstance(span, list) or len(span) != 2:
            continue
        try:
            start, end = map(float, span)
        except (TypeError, ValueError):
            continue
        if not math.isfinite(start) or not math.isfinite(end) or start < 0 or end <= start:
            continue
        action = " ".join(str(shot.get("beat") or shot.get("subject_action") or "").replace("|", "/").split())
        phase = shot.get("fight_phase")
        if phase not in PHASES:
            phase = "击中" if "[CLASH-FX]" in action else "Review"
        cue = f"Nearest song beat {min(beats, key=lambda t: abs(t - start)):.2f}s" if beats else ""
        lines.append(f"| {len(lines)-5} | {shot['id']} | {start:.2f} | {end-start:.2f} | {phase} | {action} | normal | {cue} | |")
    return "\n".join(lines) + "\n"
