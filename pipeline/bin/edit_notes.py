"""Conservative answers for a pass of playhead notes."""
import math
import os
import re
from statistics import mean, median

from edit_repair import clean_windows

import edit_engine
import edit_review


EFFECT_NAMES = {
    "flash_in": ("flash", "闪白"),
    "burst": ("zoom blur", "burst", "变焦模糊"),
    "punch": ("punch", "punch-in"),
    "light_wipe_in": ("light leak", "光效擦除", "漏光"),
    "step_print": ("step print", "step-print", "step printing", "抽帧"),
}
REMOVE_HIT = re.compile(r"(?:no hit|remove (?:this |the )?hit)(?: at (\d+(?::\d{1,2})?(?:\.\d+)?))?[.!]?")
BIG_HIT = re.compile(r"make (\d+(?::\d{1,2})?(?:\.\d+)?) the big one[.!]?")
NORMAL_SPEED = re.compile(r"(?:(?:don['’]t|do not) speed up(?: (?:the |this )?[^.!?]+)?|"
                          r"keep (?:this|the shot) at normal speed)[.!]?")


def pin(timeline, edit, seconds, end=None):
    if type(seconds) not in (float, int) or not math.isfinite(seconds) or not 0 <= seconds <= timeline["length"]:
        return None
    bounds = {"time": round(seconds, 3)}
    if end is not None:
        if (type(end) not in (float, int) or not math.isfinite(end)
                or end > timeline["length"] or end - seconds < 1 / timeline.get("fps", 30) - 0.001):
            return None
        bounds["end"] = round(end, 3)
    segments = timeline["segments"]
    if not segments:
        return {**bounds, "segment": None, "shot": "Cut"}
    index = max((i for i, s in enumerate(segments) if s["land"] <= seconds), default=0)
    segment = edit["segments"][index] if edit else segments[index]
    shot = segment.get("shot") or os.path.basename(segment.get("clip") or "Cut").split("_", 1)[0]
    return {**bounds, "segment": index, "shot": shot}


def _piece_window(pieces, start, end):
    kept = []
    for a, b, speed in pieces:
        duration = (b - a) / speed
        lo, hi = max(0, start), min(duration, end)
        if hi - lo > 0.001:
            kept.append([round(a + lo * speed, 5), round(a + hi * speed, 5), speed])
        start -= duration
        end -= duration
    return kept


def trim_range(edit, directory, clips_dir, start, end, ffprobe="ffprobe"):
    """Remove the selected output interval from an editable cut and close the gap."""
    timeline = edit_engine.timeline(edit, clips_dir, directory, ffprobe=ffprobe)
    if not pin(timeline, edit, start, end) or end is None:
        raise edit_engine.RenderError("Choose a range of at least one frame inside this cut.")
    if edit.get("captions"):
        raise edit_engine.RenderError("This cut has timed captions. Trimming requires retiming those captions.")
    source = edit_engine.resolve(edit)
    segments = []
    frame = 1 / timeline["fps"]
    cut_base = timeline["base"] == "cut"
    for segment, track in zip(source["segments"], timeline["segments"]):
        if not os.path.isfile(edit_engine.clip_path(segment, clips_dir, directory)):
            raise edit_engine.RenderError(f"Source footage is missing for {segment.get('shot') or track['clip']}.")
        lo, hi = track["start"], track["end"]
        if max(start, lo) < min(end, track["land"]) - 0.001:
            raise edit_engine.RenderError("This range overlaps a transition. Move an endpoint past the dissolve or choose a hard cut.")
        prepared = {k: v for k, v in segment.items() if k not in ("land", "land_t", "fit", "xfade_beats")}
        if not cut_base:
            # Keep the picture actually used in the source render, even on older plans that ran out of footage.
            prepared["pieces"] = track["pieces"]
        if end <= lo + 0.001 or start >= hi - 0.001:
            segments.append(prepared)
            continue
        if start <= lo + 0.001 and end >= hi - 0.001:
            continue
        if track["effects"] or any(segment.get(key) for key in ("ramp", "reverse", "smooth", "zoom", "freeze", "hold_end")):
            raise edit_engine.RenderError(f"The trim would cut into a timed effect or speed change on {segment.get('shot') or track['clip']}.")
        pieces = track["pieces"]
        if cut_base:
            a, _, speed = pieces[0]
            a, speed = float(a or 0), float(speed or 1)
            pieces = [[a, a + (hi - lo) * speed, speed]]
        before = _piece_window(pieces, 0, start - lo)
        after = _piece_window(pieces, end - lo, hi - lo)
        kept = [before, after] if cut_base else [before + after]
        for group in filter(None, kept):
            minimum = 0.2 if cut_base else 0
            if any(b - a < minimum - 0.001 or (b - a) / speed < frame - 0.002 for a, b, speed in group):
                raise edit_engine.RenderError("The trim would leave less than a usable piece of a shot. Move an endpoint to a shot boundary.")
            part = {k: v for k, v in prepared.items() if k not in ("in", "out", "speed")}
            part["pieces"] = group
            if cut_base and group is after and before:
                part.pop("xfade_in", None)
            segments.append(part)
    if not segments:
        raise edit_engine.RenderError("The trim would remove the whole cut.")
    expected = timeline["length"] - (end - start)
    revised = {**source, "segments": segments, "end_t": round(expected, 3)}
    result = edit_engine.timeline(revised, clips_dir, directory, ffprobe=ffprobe)
    if abs(result["length"] - expected) > frame + 0.002:
        raise edit_engine.RenderError("This trim would change a nearby join. Choose endpoints farther from the transition.")
    return revised


def trim_description(edit, start, end):
    detail = f"Remove {start:.2f}–{end:.2f} s and close the {end - start:.2f} s gap."
    if edit.get("audio") or edit_engine.beat_times(edit):
        detail += " The song stays in place, so check the later cuts against the music."
    return detail


def _tighten(edit, index, directory, clips_dir, measures, flaws, peak, blocked, ffprobe):
    """Transfer one beat of measured quiet footage to measured clean movement."""
    beats = edit_engine.beat_times(edit)
    if len(beats or []) < 3 or not peak.get("shot") or index in blocked:
        return None
    original = edit_engine.timeline(edit, clips_dir, directory, ffprobe=ffprobe)
    if original.get("clamped"):
        return None
    segments = edit_engine.resolve(edit)["segments"]
    frame = 1 / original["fps"]
    period = median(b - a for a, b in zip(beats, beats[1:]))
    source = segments[index]
    source_track = original["segments"][index]

    def piece(i):
        seg, track = segments[i], original["segments"][i]
        rows = track["pieces"]
        if (i in blocked or seg.get("shot") == peak["shot"] or track["transition_in"] or track["effects"]
                or len(rows) != 1 or rows[0][2] != 1 or seg.get("freeze") or seg.get("hold_end")):
            return None
        a, b, _ = rows[0]
        name = os.path.basename(seg["clip"])
        material = measures.get(name) or {}
        if not material.get("duration") or not material.get("rows"):
            return None
        return a, b, name, material

    start = piece(index)
    if start is None:
        return None
    a, b, _, measured = start
    if b - a - period < 2 * period - frame:
        return None
    if not any(lo <= a + frame and hi >= a + period - frame for lo, hi in measured.get("dead", [])):
        return None
    opportunities = []
    for i in range(len(segments)):
        if i == index:
            continue
        destination = piece(i)
        if destination is None:
            continue
        x, y, name, material = destination
        if y - x + period > 12 * period + frame:
            continue
        issues = [f for f in flaws if f.get("clip") == name]
        windows = clean_windows(material["duration"], issues)
        if not any(lo <= y and y + period <= hi for lo, hi in windows):
            continue
        if any(lo < y + period and y < hi for lo, hi in material.get("dead", [])):
            continue
        if any(y <= jump <= y + period for jump in material.get("jumps", [])):
            continue
        motion = [r["change"] for r in material["rows"] if y <= r["t"] < y + period]
        if motion and mean(motion) > max(0.3, material.get("median_change", 0) * 0.75):
            opportunities.append((mean(motion), i, x, y))
    grid = beats + [(a + b) / 2 for a, b in zip(beats, beats[1:])]
    for _, i, x, y in sorted(opportunities, reverse=True):
        candidate = [{k: v for k, v in seg.items() if k not in ("land", "land_t", "fit", "xfade_beats")}
                     for seg in segments]
        candidate[index]["pieces"] = [[round(a + period, 4), b, 1]]
        candidate[i]["pieces"] = [[x, round(y + period, 4), 1]]
        revised = {**edit, "segments": candidate}
        timeline = edit_engine.timeline(revised, clips_dir, directory, ffprobe=ffprobe)
        if timeline.get("clamped") or abs(timeline["length"] - original["length"]) > frame:
            continue
        if any(min(abs(s["land"] - beat) for beat in grid) > frame
               for s in timeline["segments"][1:]):
            continue
        peak_segment = next((s for seg, s in zip(candidate, timeline["segments"]) if seg.get("shot") == peak["shot"]), None)
        loud = peak.get("loudest")
        if not peak_segment or not loud or peak_segment["land"] < loud[0] - frame or peak_segment["end"] > loud[1] + frame:
            continue
        retimed = timeline["segments"][index]
        detail = (f"Shorten {source.get('shot', 'the pinned shot')} from {source_track['end'] - source_track['land']:.2f}s "
                  f"to {retimed['end'] - retimed['land']:.2f}s by cutting its measured quiet opening "
                  f"({a:.2f}–{a + period:.2f}s in the source). Give that beat to "
                  f"{candidate[i].get('shot', 'the moving shot')} at {y:.2f}–{y + period:.2f}s in its source. "
                  "Keep the song, shot order, and total length.")
        return revised, detail
    return None


def _change_hit(edit, index, time, stronger, directory, clips_dir, measured, flaws, ffprobe):
    timeline = edit_engine.timeline(edit, clips_dir, directory, ffprobe=ffprobe)
    fps = timeline["fps"]
    segment = edit["segments"][index]
    track = timeline["segments"][index]
    if timeline.get("clamped") or segment.get("freeze") or segment.get("hold_end") or segment.get("fit"):
        return None
    wanted = round((time - track["start"]) * fps)
    close = [event for event in edit_engine.impact_events(segment, fps) if abs(event[1] - wanted) <= 4]
    if len(close) != 1:
        return None
    source_frame, output_frame, strength, held = close[0]
    if stronger and strength == 3:
        return None
    hits = [hit for hit in segment["hits"] if round(hit["at"] * fps) != source_frame]
    if stronger:
        hits.append({"at": source_frame / fps, "strength": 3})
    extra = 2 if stronger and "hit_stop" not in (segment.get("skip_hit_effects") or ()) else 0
    pieces = [list(piece) for piece in track["pieces"]]
    last = pieces[-1]
    new_end = last[1] + (held - extra) * last[2] / fps
    if new_end > last[1]:
        clip = os.path.basename(segment["clip"])
        duration = (measured.get(clip) or {}).get("duration")
        if not duration or not any(a <= last[1] and new_end <= b for a, b in
                                   clean_windows(duration, [flaw for flaw in flaws if flaw.get("clip") == clip])):
            return None
    if new_end - last[0] < last[2] / fps:
        return None
    last[1] = new_end
    picture_frames = round(sum((end - start) / rate for start, end, rate in pieces) * fps)
    if any(round(hit["at"] * fps) >= picture_frames for hit in hits):
        return None
    changed = {**segment, "pieces": pieces, "hits": hits}
    revised = {**edit, "segments": [*edit["segments"][:index], changed, *edit["segments"][index + 1:]]}
    after = edit_engine.timeline(revised, clips_dir, directory, ffprobe=ffprobe)
    if abs(after["length"] - timeline["length"]) > .5 / fps:
        return None
    time = track["start"] + output_frame / fps
    action = "Strengthen" if stronger else "Remove"
    return revised, f"{action} the impact at {time:.2f} s. Keep the shot length and song."


def _restore_speed(edit, index, time, directory, clips_dir, measured, ffprobe):
    """Restore a measured speed-up only where the remainder can cover its extra time."""
    timeline = edit_engine.timeline(edit, clips_dir, directory, ffprobe=ffprobe)
    segment = edit["segments"][index]
    track = timeline["segments"][index]
    if (timeline["base"] != "montage" or timeline.get("clamped") or track["transition_in"]
            or segment.get("fit") or segment.get("reverse") or segment.get("hold_end")
            or any(effect["key"] != "impact_frame" for effect in track["effects"])):
        return None
    fps = timeline["fps"]
    rendered_frame = round((time - track["start"]) * fps)
    events = edit_engine.impact_events(segment, fps)
    if any(frame < rendered_frame <= frame + held for _, frame, _, held in events):
        return None
    offset = rendered_frame / fps - sum(held for _, frame, _, held in events if frame < rendered_frame) / fps
    pieces = [list(piece) for piece in track["pieces"]]
    still = (measured.get(os.path.basename(segment["clip"])) or {}).get("dead") or []
    cursor = 0.0
    for i, (start, end, rate) in enumerate(pieces):
        play_end = cursor + (end - start) / rate
        if cursor <= offset < play_end and rate > 1 and i < len(pieces) - 1 and any(
                lo <= start + .001 and end <= hi + .001 for lo, hi in still):
            delay = (end - start) - (play_end - cursor)
            tail = pieces[-1]
            tail[1] -= delay * tail[2]
            if tail[1] - tail[0] < tail[2] / fps:
                return None
            pieces[i][2] = 1
            break
        cursor = play_end
    else:
        return None

    changed = {**segment, "pieces": pieces}
    if segment.get("hits"):
        hits = []
        picture_end = sum((end - start) / rate for start, end, rate in pieces)
        for hit in segment["hits"]:
            at = round(hit["at"] * fps) / fps
            if at >= play_end:
                at += delay
            elif at >= cursor:
                at = cursor + (at - cursor) * rate
            if round(at * fps) >= round(picture_end * fps):
                return None
            hits.append({**hit, "at": at})
        changed["hits"] = hits
    if all(piece[2] == 1 for piece in pieces):
        changed["moves"] = [move for move in segment.get("moves", []) if move != "speed_ramp"]
    revised = {**edit, "segments": [*edit["segments"][:index], changed, *edit["segments"][index + 1:]]}
    after = edit_engine.timeline(revised, clips_dir, directory, ffprobe=ffprobe)
    if after.get("clamped") or abs(after["length"] - timeline["length"]) > .5 / fps:
        return None
    return revised, (f"Restore normal speed from {track['start'] + cursor:.2f} s and shorten the end of "
                     "that shot to keep the overall length and song.")


def answer(notes, edit, directory, clips_dir, *, measures=None, flaws=(), peak=None, blocked=(), ffprobe="ffprobe"):
    """Answer one pass. Render only edits that preserve the approved constraints."""
    revised = edit
    replies = []
    trims = []
    timing_changed = False
    for note in notes:
        index, text = note["segment"], note["text"].lower()
        base = {"id": note["id"], "time": note["time"], "shot": note["shot"]}
        if "end" in note:
            base["end"] = note["end"]
            if note.get("trim"):
                trims.append((note, base))
                replies.append(base)
            else:
                replies.append({**base, "kind": "decision",
                                "detail": "Range feedback saved. Choose Remove this range, or pin the exact shorter section you want removed."})
            continue
        if not revised or index is None:
            replies.append({**base, "kind": "decision",
                            "detail": "Studio can save the note on this render. Making a revision needs an edit file for this version."})
            continue
        segment = revised["segments"][index]
        if not os.path.isfile(edit_engine.clip_path(segment, clips_dir, directory)):
            replies.append({**base, "kind": "footage", "detail": f"The source clip for {note['shot']} is missing from this cut."})
            continue
        if NORMAL_SPEED.fullmatch(text.strip()):
            try:
                restored = _restore_speed(revised, index, note["time"], directory, clips_dir, measures or {}, ffprobe)
            except (OSError, edit_engine.RenderError):
                restored = None
            if restored:
                revised, detail = restored
                replies.append({**base, "kind": "apply", "detail": detail})
            else:
                replies.append({**base, "kind": "decision", "detail":
                                "Pin the sped-up stretch inside a shot that has enough room at the end."})
            continue
        remove_hit, big_hit = REMOVE_HIT.fullmatch(text.strip()), BIG_HIT.fullmatch(text.strip())
        if segment.get("hits") and (remove_hit or big_hit):
            given = (remove_hit or big_hit).group(1)
            at = sum(float(part) * 60 ** i for i, part in enumerate(reversed(given.split(":")))) if given else note["time"]
            try:
                change = _change_hit(revised, index, at, bool(big_hit), directory, clips_dir,
                                     measures or {}, flaws, ffprobe)
            except (OSError, edit_engine.RenderError):
                change = None
            if change:
                revised, detail = change
                replies.append({**base, "kind": "apply", "detail": detail})
            else:
                replies.append({**base, "kind": "decision",
                                "detail": "Pin a single impact with enough clean footage to keep the shot length."})
            continue
        targets = [effect for effect, names in EFFECT_NAMES.items()
                   if segment.get(effect) and any(name in text for name in names)]
        # Require an explicit removal. A note to shorten, soften or move an effect is a different edit.
        remove = re.match(r"^(remove|drop|take out|delete|去掉|删掉)\s*", text)
        ambiguous = re.search(r"\b(but|except|and|instead|shorten|move)\b", text)
        if remove and not ambiguous and len(targets) == 1:
            effect = targets[0]
            new = edit_review.revised_edit(revised, [{"strip": 1, "segment": index, "effect": effect}],
                                           {"action": "remove_effect", "strip": 1})
            if new is not None:
                revised = new
                replies.append({**base, "kind": "apply", "detail":
                                f"Remove the {EFFECT_NAMES[effect][0]} on {note['shot']}. Keep the shot timing and song."})
                continue
        if re.fullmatch(r"(?:this (?:feels|is) |feels )?too slow[.!]?", text) and measures:
            try:
                tightened = _tighten(revised, index, directory, clips_dir, measures, flaws, peak or {}, blocked, ffprobe)
            except (OSError, edit_engine.RenderError):
                tightened = None
            if tightened:
                revised, detail = tightened
                timing_changed = True
                replies.append({**base, "kind": "apply", "detail": detail})
                continue
        replies.append({**base, "kind": "decision", "detail":
                        f"Choose a more specific trim or effect change for {note['shot']}, or leave it as it is. "
                        "Studio could not make this change within the approved cut."})
    applied = []
    for note, reply in sorted(trims, key=lambda pair: pair[0]["time"], reverse=True):
        start, end = note["time"], note["end"]
        try:
            if not revised:
                raise edit_engine.RenderError("Making a trim needs an editable cut for this version.")
            if timing_changed:
                raise edit_engine.RenderError("Another note changes the timing. Apply that change first or leave that note for later.")
            if any(start < hi and end > lo for lo, hi in applied):
                raise edit_engine.RenderError("This trim overlaps another selected trim. Combine them into one range.")
            revised = trim_range(revised, directory, clips_dir, start, end, ffprobe)
        except (OSError, edit_engine.RenderError) as exc:
            reply.update(kind="decision", detail=str(exc))
            continue
        applied.append((start, end))
        reply.update(kind="apply", detail=trim_description(revised, start, end))
    return replies, revised
