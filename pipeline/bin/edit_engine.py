#!/usr/bin/env python3
"""Studio's one render engine (auto-edit Phase 1, Nov 30 2026; spec docs/specs/auto-edit-2026-11-29/tech-spec.md section 3).

Compile (Cut tab), `lgc.py render` and `tools/montage.py` all call render() here, from one edit file
(projects/<id>/edit/edit.yaml, see bin/edit_model.py). Python 3.9 and ffmpeg only.

An edit is a dict: global keys plus `segments`. Two bases keep every old film rendering as it did:
  base: montage   the montage look (Nov 29): each segment is scaled to 2x and goes through zoompan, vignette per segment only when grade.vignette is set (off by default since Dec 5 2026),
                  contrast, grain and a fade out over the whole cut. New and planned edits use it.
  base: cut       the Cut tab's compile look: fill and crop at the output size, the Cut tab's grades, grain, vignette,
                  letterbox, captions; the whole cut in one ffmpeg graph, as compile did.

Segment keys (montage base): clip, pieces [[in, out, speed], ...] (or in/out/speed), zoom [from, to], punch {at, amount, tau},
shake {amp, start, end}, whip_in, whip_out, flash_in, flash_out, flash_color, rgb_hit, step_print {at, dur, fps, smear},
freeze {at, dur, keep_sound}, hold_end, light_wipe_in, light_wipe_out, reverse, eq, smooth, crop_pos, glitch, blur_in, bw, mirror {at, dur},
fade_in, fade_out, keep_sound, xfade_in (s) or xfade_beats, xfade_type (any ffmpeg xfade, or ink: the ink bleed join, with
`ink: {color, center}`), land (beat index) or land_t (s), fit: last_piece, burst {at, tau, amount} (zoom-blur burst), repair, note.
Global: grade {contrast, saturation, grain, look (a name in LOOKS, e.g. teal_gold, or a filter string)}.
Segment keys (cut base): clip, pieces (one piece; out null = to the end), smooth, ramp, reverse, crop_pos, crop_band {top, height},
zoom (punch | push | [from, to]), shake (true), glitch, blur_in, bw, flash (white | blue), hold_end, fade_in, fade_out,
xfade_in, xfade_type, keep_sound, repair, note.
Times inside a segment are segment time; effects after a freeze count the hold.
"""
import copy
import hashlib
import json
import math
import os
import re
import subprocess
import studio_config

XFADE = {"dissolve": "fade", "fadeblack": "fadeblack", "fadewhite": "fadewhite", "blur": "hblur", "wipe": "wipeleft", "zoom": "zoomin",
         "slide": "slideleft", "circle": "circleopen"}
LOOKS = {  # whole-cut colour grades (the Cut tab's Look menu)
    "storm": "colorbalance=rs=-0.05:bs=0.12:bm=0.06,eq=contrast=1.08:saturation=0.82",
    "warm": "colorbalance=rs=0.10:rm=0.08:bs=-0.08:bm=-0.04,eq=saturation=1.08",
    "tealorange": "colorbalance=rs=-0.06:gs=0.04:bs=0.10:rh=0.10:gh=0.02:bh=-0.10,eq=contrast=1.06:saturation=1.08",
    "mythic": "eq=contrast=1.22:saturation=0.88:gamma=0.95",
    # teal shadows, gold highlights: the whole-cut look of jiuweihu4 v13 (lab, Nov 30), which Grace liked
    "teal_gold": "colorbalance=rs=-0.05:bs=0.07:bm=0.02:rh=0.07:gh=0.03:bh=-0.07,eq=contrast=1.04:saturation=0.88:gamma=1.06",
    "film_hard": "curves=all='0/0.02 0.08/0.04 0.5/0.48 0.85/0.93 1/1',eq=saturation=0.88,unsharp=5:5:0.6",
}
LOOK_WORDS = {"storm": "cold storm blue", "warm": "warm sunset", "tealorange": "teal and orange", "mythic": "high-contrast mythic",
              "teal_gold": "teal shadows, gold highlights", "film_hard": "hard film contrast"}
INK_TEXTURE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "kb", "craft", "fx", "ink-noise-540x960.png")


def look_filter(look):
    """A named look (LOOKS) or, for a hand-written edit file, a filter string."""
    if not look:
        return None
    if look in LOOKS:
        return LOOKS[look]
    if "=" in str(look):
        return str(look)
    raise RenderError(f"unknown look {look}: use one of {', '.join(LOOKS)} or a filter string")
MONTAGE_KEYS = {"clip", "pieces", "in", "out", "speed", "zoom", "punch", "shake", "whip_in", "whip_out", "flash_in", "flash_out",
                "flash_color", "rgb_hit", "step_print", "freeze", "hold_end", "light_wipe_in", "light_wipe_out", "reverse", "eq",
                "smooth", "crop_pos", "glitch", "blur_in", "bw", "mirror", "fade_in", "fade_out", "keep_sound", "xfade_in",
                "xfade_beats", "xfade_type", "land", "land_t", "fit", "repair", "note", "shot", "id", "moves", "burst", "ink",
                "hits", "hit_sound", "skip_hit_effects", "caption"}
HIT_EFFECTS = {"impact_frame", "hit_stop", "punch_zoom", "handheld", "sub_boom"}
HIT_SOUNDS = {"thud", "clash", "whoosh", "none"}
CUT_KEYS = {"clip", "pieces", "in", "out", "speed", "smooth", "ramp", "reverse", "crop_pos", "crop_band", "zoom", "shake", "glitch",
            "blur_in", "bw", "flash", "hold_end", "fade_in", "fade_out", "xfade_in", "xfade_type", "keep_sound", "repair", "note",
            "shot", "id", "moves", "kind", "caption"}


class RenderError(Exception):
    pass


def _run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RenderError("ffmpeg failed:\n" + " ".join(cmd)[-3000:] + "\n" + (r.stderr or "")[-1500:])
    return r


def _normalize_loudness(source, output, ffmpeg="ffmpeg"):
    """Measured EBU R128 pass, then one linear-gain encode to the delivery target."""
    target = "loudnorm=I=-14:TP=-2:LRA=11"
    first = subprocess.run([ffmpeg, "-v", "info", "-i", source, "-af", target + ":print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True)
    blocks = re.findall(r"\{[^{}]+\}", first.stderr or "", re.S)
    if first.returncode or not blocks:
        raise RenderError("loudness measurement failed:\n" + (first.stderr or "")[-1800:])
    try:
        measured = json.loads(blocks[-1])
        filt = (target + f":measured_I={measured['input_i']}:measured_TP={measured['input_tp']}"
                f":measured_LRA={measured['input_lra']}:measured_thresh={measured['input_thresh']}"
                f":offset={measured['target_offset']}:linear=true:print_format=summary")
    except (KeyError, ValueError, json.JSONDecodeError) as exc:
        raise RenderError(f"loudness measurement was unreadable: {exc}") from exc
    second = subprocess.run([ffmpeg, "-v", "error", "-y", "-i", source, "-map", "0:v:0", "-map", "0:a:0",
                             "-c:v", "copy", "-af", filt, "-ar", "48000", "-c:a", "aac", "-b:a", "192k", output],
                            capture_output=True, text=True)
    if second.returncode:
        raise RenderError("two-pass loudness normalization failed:\n" + (second.stderr or "")[-1800:])


_PROBE = {}


def probe(ffprobe, path):
    """{duration, w, h, audio} for a file; cached by path, size and date."""
    st = os.stat(path)
    k = (path, st.st_size, st.st_mtime)
    if k in _PROBE:
        return _PROBE[k]
    out = {"duration": None, "w": None, "h": None, "audio": False}
    r = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True)
    try:
        out["duration"] = float(r.stdout.strip())
    except ValueError:
        pass
    r = subprocess.run([ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    try:
        w, h = r.stdout.strip().split("\n")[0].split(",")[:2]
        out["w"], out["h"] = int(w), int(h)
    except ValueError:
        pass
    r = subprocess.run([ffprobe, "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    out["audio"] = bool(r.stdout.strip())
    _PROBE[k] = out
    return out


def pieces_of(seg):
    p = seg.get("pieces")
    if p:
        return [list(x) for x in p]
    return [[seg.get("in", 0.0), seg.get("out"), seg.get("speed", 1.0)]]


def clip_path(seg, clips_dir, project_dir=None):
    c = seg["clip"]
    if os.path.isabs(c):
        return c
    for base in (clips_dir, project_dir):
        if base and os.path.exists(os.path.join(base, c)):
            return os.path.join(base, c)
    return os.path.join(clips_dir, c)


def impact_events(seg, fps, picture_frames=None):
    """Return (input frame, output frame, strength, extra frames) for each impact."""
    hits = seg.get("hits")
    if not hits:
        return []
    if not isinstance(hits, list):
        raise RenderError("hits must be a list of times and strengths")
    marks = {}
    for hit in hits:
        at = hit.get("at") if isinstance(hit, dict) else None
        strength = hit.get("strength") if isinstance(hit, dict) else None
        if (type(at) not in (float, int) or not math.isfinite(at) or at < 0
                or type(strength) is not int or not 1 <= strength <= 3):
            raise RenderError("each hit needs a non-negative time and a strength from 1 to 3")
        frame = round(at * fps)
        if picture_frames is None or frame < picture_frames:
            marks[frame] = max(marks.get(frame, 0), strength)
    events, held = [], 0
    for frame, strength in sorted(marks.items()):
        extra = strength - 1 if "hit_stop" not in (seg.get("skip_hit_effects") or ()) else 0
        events.append((frame, frame + held, strength, extra))
        held += extra
    return events


def _holds(seg):
    fz = seg.get("freeze") or {}
    return (float(fz.get("dur", 0)) if isinstance(fz, dict) and fz else 0.0) + float(seg.get("hold_end") or 0)


def beat_times(edit):
    s = edit.get("song") or {}
    b = s.get("beats") or edit.get("beats")
    return [float(x) for x in b] if b else None


def resolve(edit):
    """Beat locking: `land` (beat index; `land_t` seconds) is where a segment becomes fully visible, `xfade_beats` the length
    of the transition into it in beats, `fit: last_piece` moves the last piece's out point so the segment ends exactly
    where the next one lands (the end of the film for the last one: `end_t`, or the song's end). Returns a copy with
    concrete xfade_in and piece times; segments without these keys are left as they are."""
    e = copy.deepcopy(edit)
    for index, segment in enumerate(e.get("segments") or []):
        skipped = segment.get("skip_hit_effects") or []
        if not isinstance(skipped, list):
            raise RenderError(f"segment {index + 1}: skip_hit_effects must be a list")
        unknown = sorted(set(skipped) - HIT_EFFECTS)
        if unknown:
            raise RenderError(f"segment {index + 1}: unknown skip_hit_effects: {', '.join(unknown)}; use {', '.join(sorted(HIT_EFFECTS))}")
        hit_sound = segment.get("hit_sound")
        if hit_sound is not None and hit_sound not in HIT_SOUNDS:
            raise RenderError(f"segment {index + 1}: unknown hit_sound {hit_sound}; use {', '.join(sorted(HIT_SOUNDS))}")
    segs = e.get("segments") or []
    if not any(("land" in s or "land_t" in s or "xfade_beats" in s or s.get("fit")) for s in segs):
        return e
    beats = beat_times(e)

    def at(s, i):
        if s.get("land_t") is not None:
            return float(s["land_t"])
        if s.get("land") is not None:
            if not beats:
                raise RenderError(f"segment {i + 1} lands on a beat but the edit has no song beats")
            k = int(s["land"])
            if not 0 <= k < len(beats):
                raise RenderError(f"segment {i + 1}: beat {k} is outside the song ({len(beats)} beats)")
            return beats[k]
        return None

    lands = [at(s, i) for i, s in enumerate(segs)]
    if segs and lands[0] is None:
        lands[0] = 0.0
    for i, s in enumerate(segs):
        if s.get("xfade_beats") and i:
            if s.get("land") is None or not beats:
                raise RenderError(f"segment {i + 1}: xfade_beats needs land and the song's beats")
            k0 = int(s["land"]) - int(s["xfade_beats"])
            s["xfade_in"] = round(beats[int(s["land"])] - beats[max(k0, 0)], 4)
    end_t = e.get("end_t")
    if end_t is None and (e.get("song") or {}).get("duration"):
        end_t = float(e["song"]["duration"]) - float((e.get("song") or {}).get("offset") or 0)
    for i, s in enumerate(segs):
        if s.get("fit") != "last_piece":
            continue
        start = (lands[i] if lands[i] is not None else 0.0) - (float(s.get("xfade_in") or 0) if i else 0.0)
        nxt = lands[i + 1] if i + 1 < len(segs) else end_t
        if nxt is None:
            raise RenderError(f"segment {i + 1}: fit needs the next segment's landing or the film's end")
        D = nxt - start
        ps = pieces_of(s)
        other = sum((float(b) - float(a)) / float(sp) for a, b, sp in ps[:-1])
        fps = int(e.get("fps", 30))
        events = impact_events(s, fps)
        hit_hold = sum(hit[3] for hit in events) / fps
        need = D - other - _holds(s) - hit_hold
        a, _, sp = ps[-1]
        if need < 0.05:
            raise RenderError(f"segment {i + 1} is too long for its beats: needs {need:.2f} s in its last piece")
        if events and events[-1][0] >= round((D - hit_hold) * fps):
            raise RenderError(f"segment {i + 1}: a hit is outside the picture available between beats")
        ps[-1][1] = round(float(a) + need * float(sp), 3)
        s["pieces"] = ps
        s.pop("in", None), s.pop("out", None), s.pop("speed", None)
    return e


def output_size(edit, infos, preview=False):
    """Explicit size wins; otherwise keep the first source clip's native frame."""
    size = edit.get("size")
    if not size and infos:
        first = infos[0]
        if first.get("w") and first.get("h"):
            size = [first["w"], first["h"]]
    W, H = size or [1080, 1920]
    div = 2 if preview else 1
    return int(W) // div, int(H) // div


def clamp_to_footage(e, srcs, infos):
    """Montage base: no piece may ask for more picture than its clip has (a trim past the end silently gives a shorter
    segment, so the map, the timeline and the file would disagree). Pieces are cut back to the clip's real length; a piece
    wholly past the end is dropped. A no-op when every piece is inside its clip (within 0.05 s). Returns (edit, notes);
    notes: [{index, clip, asked, has}] in seconds of picture (the segment's own length, before and after)."""
    notes = []
    for i, (seg, info) in enumerate(zip(e.get("segments") or [], infos)):
        dur = (info or {}).get("duration")
        if not dur or seg.get("kind") == "still":
            continue
        pcs = pieces_of(seg)
        if all(o is None or float(o) <= dur + 0.05 for _, o, _ in pcs):
            continue
        asked = sum((float(o) - float(a)) / float(sp) for a, o, sp in pcs)
        keep = []
        for a, o, sp in pcs:
            a = float(a or 0)
            if a >= dur - 0.05:
                continue
            keep.append([a, round(min(float(o), dur), 3), sp])
        if not keep:
            raise RenderError(f"segment {i + 1} ({seg.get('clip')}): the plan starts after the end of the clip ({dur:.1f} s)")
        seg["pieces"] = keep
        seg.pop("in", None), seg.pop("out", None), seg.pop("speed", None)
        has = sum((o - a) / float(sp) for a, o, sp in keep)
        notes.append({"index": i, "clip": seg.get("clip"), "asked": round(asked, 3), "has": round(has, 3)})
    return e, notes


# ---------------------------------------------------------------- montage base

def _atempo(sp):
    out, r = [], sp
    while r < 0.5:
        out.append("atempo=0.5"); r /= 0.5
    while r > 2.0:
        out.append("atempo=2.0"); r /= 2.0
    out.append(f"atempo={r:.4f}")
    return ",".join(out)


def montage_duration(seg, pcs, fps=30):
    picture = sum((o - i) / s for i, o, s in pcs) + _holds(seg)
    return picture + sum(hit[3] for hit in impact_events(seg, fps, round(picture * fps))) / fps


def _impact_spans(events):
    holds = [(frame, extra) for frame, _, _, extra in events if extra]
    if not holds:
        return []
    # Split at each contact, then clone the first frame of each suffix with tpad.
    spans = [(0, holds[0][0], 0)]
    spans.extend((frame, holds[i + 1][0] if i + 1 < len(holds) else None, extra)
                 for i, (frame, extra) in enumerate(holds))
    if spans[0][1] == 0:
        spans.pop(0)
    return spans


def _impact_holds(chains, source, events, fps):
    spans = _impact_spans(events)
    if not spans:
        return source
    inputs = [f"[hitin{i}]" for i in range(len(spans))]
    if len(inputs) > 1:
        chains.append(f"{source}fps={fps},split={len(inputs)}{''.join(inputs)}")
    else:
        chains.append(f"{source}fps={fps}{inputs[0]}")
    labels = []
    for i, (start, end, extra) in enumerate(spans):
        trim_end = f":end_frame={end}" if end is not None else ""
        pad = f",tpad=start_mode=clone:start={extra}" if extra else ""
        label = f"[hitout{i}]"
        chains.append(f"{inputs[i]}trim=start_frame={start}{trim_end},setpts=PTS-STARTPTS{pad}{label}")
        labels.append(label)
    if len(labels) == 1:
        return labels[0]
    chains.append(f"{''.join(labels)}concat=n={len(labels)}:v=1:a=0[hits]")
    return "[hits]"


def _audio_with_holds(chains, source, events, fps, prefix):
    """Split source timing at frame boundaries and insert silence in each hold."""
    rate = 44100
    spans = _impact_spans(events)
    if spans:
        inputs = [f"[{prefix}in{i}]" for i in range(len(spans))]
        prep = f"{source}aresample={rate},aformat=channel_layouts=stereo,apad"
        chains.append(prep + (f",asplit={len(inputs)}" if len(inputs) > 1 else "") + "".join(inputs))
        labels = []
        for i, (start, end, extra) in enumerate(spans):
            trim_end = f":end_sample={round(end * rate / fps)}" if end is not None else ""
            delay = round((start + extra) * rate / fps) - round(start * rate / fps)
            pad = f",adelay={delay}S:all=1" if delay else ""
            label = f"[{prefix}out{i}]"
            chains.append(f"{inputs[i]}atrim=start_sample={round(start * rate / fps)}{trim_end},asetpts=PTS-STARTPTS{pad}{label}")
            labels.append(label)
        source = labels[0]
        if len(labels) > 1:
            source = f"[{prefix}audio]"
            chains.append(f"{''.join(labels)}concat=n={len(labels)}:v=0:a=1{source}")
    return source


def _impact_audio(chains, source, events, fps, duration, boom=True, kind="thud"):
    """Insert silence in the source during holds, then mix a short bass hit on each contact."""
    rate = 44100
    source = _audio_with_holds(chains, source, events, fps, "holda")
    booms = []
    for i, (_, frame, strength, _) in enumerate(events if boom else ()):
        gain = (.35, .6, .9)[strength - 1]
        sounds = {
            "thud": f"{gain}*(0.75*sin(2*PI*(55*t-22.2222*t*t))*exp(-10*t)+0.12*(2*random(0)-1)*exp(-30*t))",
            "clash": f"{gain}*(0.45*sin(2*PI*1900*t)*exp(-13*t)+0.35*(2*random(0)-1)*exp(-18*t))",
            "whoosh": f"{gain}*(0.38*(2*random(0)-1)*sin(PI*min(t/0.32,1))*exp(-2*t))",
            "none": "0",
        }
        sound = sounds[kind]
        delay = round(frame * rate / fps)
        label = f"[boom{i}]"
        chains.append(f"aevalsrc='{sound}':s={rate}:d=0.45,aformat=channel_layouts=stereo,adelay={delay}S:all=1{label}")
        booms.append(label)
    bed = f"{source}aresample={rate},aformat=channel_layouts=stereo,apad,atrim=duration={duration:.6f}"
    if booms:
        chains.append(f"{bed}[hitbed]")
        chains.append(f"[hitbed]{''.join(booms)}amix=inputs={len(booms) + 1}:duration=first:normalize=0[a]")
    else:
        chains.append(f"{bed}[a]")


# On-screen Chinese text (Dec 7, 罗真与杨也: 五年后 / 五年前 cards): a font that has the characters. macOS ships Hiragino
# Sans GB and STHeiti; Linux test machines fall back to Noto CJK or DejaVu (no CJK, tests only).
CJK_FONTS = ["/System/Library/Fonts/Hiragino Sans GB.ttc", "/System/Library/Fonts/STHeiti Medium.ttc",
             "/System/Library/Fonts/STHeiti Light.ttc", "/System/Library/Fonts/PingFang.ttc",
             "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"]


def text_font():
    return next((f for f in CJK_FONTS if os.path.exists(f)), CJK_FONTS[-1])


def caption_filter(text, W, H, start=0.0, end=None, fade=0.4, size=None, y=None):
    """One line of text, centred, fading in and out between start and end (seconds in the clip it is drawn on)."""
    txt = str(text).replace("\\", "\\\\").replace("'", "\u2019").replace(":", "\\:").replace("%", "\\%")
    a0, a1 = float(start), float(end if end is not None else start + 3)
    fd = min(float(fade), max((a1 - a0) / 3, 0.01))
    al = f"if(lt(t,{a0}),0,if(lt(t,{a0 + fd}),(t-{a0})/{fd},if(lt(t,{a1 - fd}),1,if(lt(t,{a1}),({a1}-t)/{fd},0))))"
    fs = int(size or (H * 0.045))
    yy = f"{int(y)}" if y is not None else "h*0.80-text_h/2"
    return (f"drawtext=fontfile='{text_font()}':text='{txt}':fontsize={fs}:fontcolor=white:alpha='{al}':borderw=2:"
            f"bordercolor=black@0.5:x=(w-text_w)/2:y={yy}")


def montage_segment(seg, src, out, W, H, fps, div, ffmpeg="ffmpeg", src_info=None, sound=False, source_sound=True, vignette=None):
    """The command that renders one segment (montage base) and its length. The filter graph is montage.py's (Nov 30) where
    a segment uses only its keys, so every montage made before renders the same."""
    pcs = [[float(a), float(b), float(c)] for a, b, c in pieces_of(seg)]
    picture = sum((b - a) / speed for a, b, speed in pcs) + _holds(seg)
    hits = impact_events(seg, fps, round(picture * fps))
    skip_hits = seg.get("skip_hit_effects") or ()
    D = picture + sum(hit[3] for hit in hits) / fps
    N = max(int(round(D * fps)), 1)
    chains, labels = [], []
    for k, (a, b, s) in enumerate(pcs):
        smooth = f"minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:vsbmc=1," if seg.get("smooth") and s < 1 else ""
        chains.append(f"[0:v]trim=start={a}:end={b},setpts=(PTS-STARTPTS)/{s},{smooth}fps={fps}[p{k}]")
        labels.append(f"[p{k}]")
    if len(labels) > 1:
        chains.append("".join(labels) + f"concat=n={len(labels)}:v=1:a=0[c]")
        last = "[c]"
    else:
        last = "[p0]"
    if seg.get("reverse"):
        chains.append(f"{last}reverse[r]")
        last = "[r]"
    sp = seg.get("step_print")
    if sp:
        a, d = float(sp["at"]), float(sp.get("dur", 0.8))
        rate, smear = int(sp.get("fps", 8)), int(sp.get("smear", 0))
        mid = f"tmix=frames={smear}," if smear > 1 else ""
        chains.append(f"{last}split=3[sa][sb][sc]")
        chains.append(f"[sa]trim=end={a},setpts=PTS-STARTPTS[qa]")
        chains.append(f"[sb]trim=start={a}:end={a + d},setpts=PTS-STARTPTS,{mid}fps={rate},fps={fps}[qb]")
        chains.append(f"[sc]trim=start={a + d},setpts=PTS-STARTPTS[qc]")
        chains.append("[qa][qb][qc]concat=n=3:v=1:a=0[stp]")
        last = "[stp]"
    fz = seg.get("freeze")
    freeze_sound = bool(fz and fz.get("keep_sound") is True)
    if fz:
        a, d = float(fz["at"]), float(fz.get("dur", 0.4))
        chains.append(f"{last}split=2[fa][fb]")
        if freeze_sound:
            at_frame, hold_frames = round(a * fps), round(d * fps)
            chains.append(f"[fa]trim=end_frame={at_frame},setpts=PTS-STARTPTS[fq]")
            chains.append(f"[fb]trim=start_frame={at_frame},setpts=PTS-STARTPTS,tpad=start_mode=clone:start={hold_frames}[fr]")
        else:
            chains.append(f"[fa]trim=end={a},setpts=PTS-STARTPTS[fq]")
            chains.append(f"[fb]trim=start={a},setpts=PTS-STARTPTS,tpad=start_mode=clone:start_duration={d}[fr]")
        chains.append("[fq][fr]concat=n=2:v=1:a=0[frz]")
        last = "[frz]"
    if seg.get("hold_end"):
        chains.append(f"{last}tpad=stop_mode=clone:stop_duration={float(seg['hold_end'])}[hld]")
        last = "[hld]"
    last = _impact_holds(chains, last, hits, fps)
    head = ";".join(chains)
    z0, z1 = (seg.get("zoom") or [1.0, 1.0])
    zexpr = f"{z0}+({z1}-{z0})*on/{N}"
    pu = seg.get("punch")
    if pu:
        at = pu.get("at", 0)
        zexpr += f"+{pu['amount']}*if(gte(on/{fps},{at}),exp(-(on/{fps}-{at})/{pu.get('tau', 0.18)}),0)"
    wi, wo = float(seg.get("whip_in", 0) or 0), float(seg.get("whip_out", 0) or 0)
    base = 1.12 if (wi or wo) else 1.0
    xs, ys = "0", "0"
    sh = seg.get("shake")
    if sh:
        amp, a, b = float(sh.get("amp", 12)), float(sh.get("start", 0)), float(sh.get("end", D))
        env = f"if(between(on/{fps},{a},{b}),1,0)*(1-(on/{fps}-{a})/{max(b - a, 0.05)}*0.6)"
        xs += f"+{amp}*{env}*sin(on*2.1)"
        ys += f"+{amp}*{env}*cos(on*2.9)"
    for _, frame, strength, _ in hits:
        since = f"(on-{frame})"
        active = f"between({since},0,7)"
        if "punch_zoom" not in skip_hits:
            zexpr += f"+if({active},{(.03, .06, .10)[strength - 1]}*exp(-{since}/{fps * .12}),0)"
        if "handheld" not in skip_hits:
            decay = f"if({active},{(6, 12, 20)[strength - 1]}*pow(1-{since}/8,2),0)"
            xs += f"+{decay}*sin({since}*2.1)"
            ys += f"+{decay}*cos({since}*2.9)"
    slide = ""
    if wi:
        slide += f"+if(lt(on/{fps},{wi}),-({W * 2}*0.2)*(1-on/{fps}/{wi}),0)"
    if wo:
        slide += f"+if(gt(on/{fps},{D - wo}),({W * 2}*0.2)*((on/{fps}-({D - wo}))/{wo}),0)"
    z = f"({zexpr})*{base}"
    fit = f"scale={W * 2}:{H * 2}:flags=lanczos"
    sw, shh = (src_info or {}).get("w"), (src_info or {}).get("h")
    off_aspect = bool(sw and shh and abs(sw / shh - W / H) > 0.01 * (W / H))
    if seg.get("crop_pos") is not None or off_aspect:          # fill, never stretch, when the clip's shape differs from the frame
        cp = min(100.0, max(0.0, float(seg.get("crop_pos", 50)))) / 100
        fit = (f"scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase:flags=lanczos,"
               f"crop={W * 2}:{H * 2}:(iw-{W * 2})*{cp:.4f}:(ih-{H * 2})*{cp:.4f}")
    zp = (f"{fit},zoompan=z='{z}':x='iw/2-(iw/zoom/2)+({xs}){slide}':y='ih/2-(ih/zoom/2)+({ys})'"
          f":d=1:s={W}x{H}:fps={fps}")
    post = [zp]
    if wi:
        post.append(f"gblur=sigma=22:sigmaV=0.1:enable='lt(t,{wi})'")
    if wo:
        post.append(f"gblur=sigma=22:sigmaV=0.1:enable='gt(t,{D - wo})'")
    if seg.get("rgb_hit") is not None:
        a = float(seg["rgb_hit"])
        post.append(f"rgbashift=rh=-12:bh=12:enable='between(t,{a},{a + 0.16})'")
    if seg.get("glitch"):
        post.append("rgbashift=rh=-14:bh=14:gv=4:enable='lt(t,0.3)',noise=alls=30:allf=t:enable='lt(t,0.2)'")
    if seg.get("blur_in"):
        post.append("gblur=sigma=24:enable='lt(t,0.12)',gblur=sigma=10:enable='between(t,0.12,0.28)',gblur=sigma=4:enable='between(t,0.28,0.4)'")
    if seg.get("bw"):
        post.append("hue=s=0")
    for key, inward in (("light_wipe_out", False), ("light_wipe_in", True)):
        lw = float(seg.get(key) or 0)
        if lw:
            a = 0.0 if inward else max(D - lw, 0.0)
            pr = f"clip((T-{a})/{lw},0,1)"
            if inward:
                pos, sig, gain = f"(0.5+0.8*{pr})*W", f"(0.45-0.34*{pr})*W", f"(210-60*{pr})"
            else:
                pos, sig, gain = f"(-0.3+0.8*{pr})*W", f"(0.11+0.34*{pr}*{pr})*W", f"(150+60*{pr})"
            band = f"exp(-pow(X-({pos})-(H-Y)*0.25,2)/(2*pow({sig},2)))"
            post.append(f"geq=lum='min(250,lum(X,Y)+{gain}*{band})':cb='cb(X,Y)-26*{band}':cr='cr(X,Y)+24*{band}':enable='between(t,{a},{a + lw})'")
    if seg.get("caption"):                                   # on-screen text for this shot (shot's `caption`)
        post.append(caption_filter(seg["caption"], W, H, 0.3, D - 0.2))
    # Vignette only when the edit asks for it (grade.vignette: true/1, or an angle). Grace, Dec 5 2026: not on every video.
    if vignette:
        post.append("vignette=PI/5" if vignette is True or vignette == 1 else f"vignette=angle={vignette}")
    for _, frame, strength, _ in hits if "impact_frame" not in skip_hits else ():
        for offset, amount in enumerate(((.55, .8, 1)[strength - 1], (.15, .35, .5)[strength - 1])):
            gain = 1 + 2.5 * amount
            lift = 255 * .6 * amount
            channel = f"'clip(val*{gain:.4f}+{lift:.4f},0,255)'"
            post.append(f"lutrgb=r={channel}:g={channel}:b={channel}:enable='eq(n,{frame + offset})'")
    col = seg.get("flash_color") or "white"
    if seg.get("flash_in"):
        post.append(f"fade=t=in:st=0:d={seg['flash_in']}:color={col}")
    if seg.get("flash_out"):
        post.append(f"fade=t=out:st={D - seg['flash_out']}:d={seg['flash_out']}:color={col}")
    if seg.get("fade_in"):
        post.append(f"fade=t=in:st=0:d={float(seg['fade_in'])}")
    if seg.get("fade_out"):
        post.append(f"fade=t=out:st={D - float(seg['fade_out'])}:d={float(seg['fade_out'])}")
    if seg.get("eq"):
        post.append("eq=" + seg["eq"])
    mi = seg.get("mirror")
    bu = seg.get("burst")
    end = "[pm]" if (mi or bu) else "[v]"
    fg = head + f";{last}" + ",".join(post) + f",format=yuv420p{end}"
    if mi:   # 镜像分屏 mirror split: the left half mirrored over the right for a moment (仙侠 avoids it)
        a, d = float(mi.get("at", 0)), float(mi.get("dur", 0.25))
        out_ = "[pb]" if bu else "[v]"
        fg += (f";[pm]split[ma][mb];[mb]crop=iw/2:ih:0:0,hflip[mc];"
               f"[ma][mc]overlay=W/2:0:enable='between(t,{a},{a + d})'{out_}")
    if bu:   # 径向模糊冲刺 zoom-blur burst (lab recipe, kb/craft/ffmpeg-effects.md): five centre-cropped copies scaled up, averaged,
             # mixed over the shot by an envelope that is full at `at` and decays with `tau`
        src_ = "[pb]" if mi else "[pm]"
        a, tau, k_ = float(bu.get("at", 0)), float(bu.get("tau", 0.3)), float(bu.get("amount", 0.035))
        sc = "".join(f"[c{k}]scale=iw*{1 + k_ * k:.3f}:ih*{1 + k_ * k:.3f},crop={W}:{H}[z{k}];" for k in range(1, 6))
        env = f"exp(-T/{tau})" if not a else f"if(lt(T,{a}),0,exp(-(T-{a})/{tau}))"
        fg += (f";{src_}split=2[o][r];[r]split=6[c0][c1][c2][c3][c4][c5];{sc}[c0][z1]blend=all_mode=average[b1];"
               "[z2][z3]blend=all_mode=average[b2];[z4][z5]blend=all_mode=average[b3];[b1][b2]blend=all_mode=average[b4];"
               f"[b4][b3]blend=all_expr='A*0.67+B*0.33'[rad];[o][rad]blend=all_expr='A+(B-A)*{env}',format=yuv420p[v]")
    amap = []
    if sound:
        has_a = source_sound and bool((src_info or {}).get("audio"))
        if has_a and not seg.get("reverse") and not sp and (not fz or freeze_sound):
            ach = [f"[0:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,{_atempo(s)}[ap{k}]" for k, (a, b, s) in enumerate(pcs)]
            if len(pcs) > 1:
                ach.append("".join(f"[ap{k}]" for k in range(len(pcs))) + f"concat=n={len(pcs)}:v=0:a=1[ac]")
                al = "[ac]"
            else:
                al = "[ap0]"
            if freeze_sound:
                al = _audio_with_holds(ach, al, [(at_frame, at_frame, 1, hold_frames)], fps, "freezea")
        elif hits:
            ach = [f"anullsrc=r=44100:cl=stereo,atrim=duration={picture:.6f}[silent]"]
            al = "[silent]"
        else:          # reversed, step-printed or frozen sound would warble: silence instead
            ach, al = [], None
        if hits:
            _impact_audio(ach, al, hits, fps, D, boom="sub_boom" not in skip_hits,
                          kind=str(seg.get("hit_sound") or "thud"))
        elif al:
            ach.append(f"{al}aresample=44100,aformat=channel_layouts=stereo,apad,atrim=duration={D:.4f}[a]")
        else:
            ach.append(f"anullsrc=r=44100:cl=stereo,atrim=duration={D:.4f}[a]")
        fg += ";" + ";".join(ach)
        amap = ["-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
    cmd = [ffmpeg, "-v", "error", "-y", "-i", src, "-filter_complex", fg, "-map", "[v]"] + amap + ["-frames:v", str(N),
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "14" if div == 1 else "22", "-pix_fmt", "yuv420p", out]
    return cmd, D


def ink_texture(work_hint=None):
    """The still ink texture for the ink bleed join: kb/craft/fx/ink-noise-540x960.png (two blurred random fields)."""
    if os.path.exists(INK_TEXTURE):
        return INK_TEXTURE
    raise RenderError("the ink bleed needs its texture, kb/craft/fx/ink-noise-540x960.png, which is missing")


def montage_join(edit, outs, durs, out, fps, prev, ffmpeg="ffmpeg", base_dir=None, sound=False, W=None, H=None):
    segs = edit["segments"]
    t = 0.0
    for i, D in enumerate(durs):
        t -= float(segs[i].get("xfade_in") or 0) if i else 0.0
        t += D
    g = edit.get("grade") or {}
    fo = float(edit.get("fade_out_s", 1.2))
    chain = [f"eq=contrast={g.get('contrast', 1.04)}:saturation={g.get('saturation', 1.0)}"]
    if g.get("look"):
        chain.append(look_filter(g["look"]))
    if g.get("grain"):
        chain.append(f"noise=alls={g['grain']}:allf=t")
    if g.get("letterbox") and W and H and W > H:
        bar = int(round((H - W / 2.39) / 2))
        chain.append(f"drawbox=x=0:y=0:w=iw:h={bar}:color=black:t=fill,drawbox=x=0:y=ih-{bar}:w=iw:h={bar}:color=black:t=fill")
    chain.append(f"fade=t=out:st={t - fo}:d={fo}")
    enc_ = edit.get("encode") or {}
    enc = ["-c:v", "libx264", "-preset", str(enc_.get("preset") or studio_config.get("MONTAGE_PRESET", "medium")),
           "-crf", str(enc_["crf"] if enc_.get("crf") is not None else studio_config.get("MONTAGE_CRF", "16")) if not prev else "24", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    cmd = [ffmpeg, "-v", "error", "-y"]
    for o in outs:
        cmd += ["-i", o]
    au = edit.get("audio")
    if au:
        cmd += ["-ss", str(float(edit.get("audio_offset", 0))), "-i", au if os.path.isabs(au) else os.path.join(base_dir or "", au)]
    fg = [f"[{i}:v]setpts=PTS-STARTPTS,fps={fps},format=yuv420p,settb=AVTB[s{i}]" for i in range(len(outs))]
    cur, cdur = "[s0]", durs[0]
    acur = "[0:a]" if sound else None
    extra = []
    n_in = len(outs) + (1 if au else 0)
    for i in range(1, len(outs)):
        seg = segs[i]
        xd = float(seg.get("xfade_in") or 0)
        lab = f"[j{i}]"
        if xd and seg.get("xfade_type") == "ink":
            # 水墨晕染转场 ink bleed (lab recipe, kb/craft/ffmpeg-effects.md): the next shot shows through ink spreading from the
            # centre (a radial gradient mixed 62/38 with a still ink texture, thresholded by progress), dark ink along the edge
            ik = seg.get("ink") or {}
            cx, cy = (ik.get("center") or [0.5, 0.45])[:2]
            tex = ik.get("texture") or ink_texture(base_dir)
            NI, KI = n_in + len(extra), n_in + len(extra) + 1
            extra += [["-loop", "1", "-framerate", str(fps), "-i", tex],
                      ["-f", "lavfi", "-i", f"color=c={ik.get('color', '0x3a2418')}:s={W}x{H}:r={fps}"]]
            a = cdur - xd
            fg += [f"{cur}split[c1_{i}][c2_{i}]", f"[c1_{i}]trim=end={a:.4f},setpts=PTS-STARTPTS,format=yuv420p[c1t_{i}]",
                   f"[c2_{i}]trim=start={a:.4f},setpts=PTS-STARTPTS[c2t_{i}]",
                   f"[s{i}]split[n1_{i}][n2_{i}]", f"[n1_{i}]trim=end={xd:.4f},setpts=PTS-STARTPTS[n1t_{i}]",
                   f"[n2_{i}]trim=start={xd:.4f},setpts=PTS-STARTPTS,format=yuv420p[n2t_{i}]",
                   f"[{NI}:v]scale={W}:{H},format=gray,trim=end={xd:.4f},setpts=PTS-STARTPTS,geq=lum='255*clip(((clip(T/{xd:.4f},0,1)*1.35)-(0.62*hypot((X-W*{cx})/(W*0.5),(Y-H*{cy})/(H*0.55))/1.15+0.38*lum(X,Y)/255))*9,0,1)'[m_{i}]",
                   f"[m_{i}]split[m1_{i}][m2_{i}]", f"[m2_{i}]geq=lum='255*min(1,2.6*(lum(X,Y)/255)*(1-lum(X,Y)/255))'[em_{i}]",
                   f"[c2t_{i}][n1t_{i}][m1_{i}]maskedmerge[ab_{i}]", f"[{KI}:v]format=yuv420p,trim=end={xd:.4f},setpts=PTS-STARTPTS[k_{i}]",
                   f"[ab_{i}][k_{i}][em_{i}]maskedmerge,format=yuv420p[inkp_{i}]",
                   f"[c1t_{i}][inkp_{i}][n2t_{i}]concat=n=3:v=1:a=0,settb=AVTB{lab}"]
            cdur += durs[i] - xd
        elif xd:
            fg.append(f"{cur}[{i}:v]xfade=transition={seg.get('xfade_type', 'fade')}:duration={xd}:offset={cdur - xd:.4f},settb=AVTB{lab}".replace(f"[{i}:v]", f"[s{i}]"))
            cdur += durs[i] - xd
        else:
            fg.append(f"{cur}[s{i}]concat=n=2:v=1:a=0,settb=AVTB{lab}")
            cdur += durs[i]
        cur = lab
        if sound:
            fg.append(f"{acur}[{i}:a]" + (f"acrossfade=d={xd}" if xd else "concat=n=2:v=0:a=1") + f"[ja{i}]")
            acur = f"[ja{i}]"
    fg.append(f"{cur}{','.join(chain)}[vout]")
    if au and sound:     # clip sound under/alongside the song (see below)
        ducks, cursor = [], 0.0
        for index, (segment, duration) in enumerate(zip(segs, durs)):
            if index:
                cursor -= float(segment.get("xfade_in") or 0)
            freeze = segment.get("freeze") or {}
            if isinstance(freeze, dict) and freeze.get("duck_song"):
                start = cursor + float(freeze.get("at") or 0)
                end = start + float(freeze.get("dur") or 0)
                ducks.append(f"if(between(t\\,{start:.4f}\\,{end:.4f})\\,0.15\\,1)")
            cursor += duration
        music_volume = "0.8" + ("*" + "*".join(ducks) if ducks else "")
        fg.append(f"{acur}aresample=44100,aformat=channel_layouts=stereo[mc];[{len(outs)}:a]aresample=44100,aformat=channel_layouts=stereo,volume='{music_volume}'[ms];"
                  f"[mc][ms]amix=inputs=2:duration=longest:normalize=0,atrim=duration={t:.4f},"
                  "aresample=48000[mix]")
    for x in extra:
        cmd += x
    cmd += ["-filter_complex", ";".join(fg), "-map", "[vout]"]
    if au and sound:     # Balance the clip sounds and song before normalizing the finished mix.
        cmd += ["-map", "[mix]", "-c:a", "aac", "-b:a", "192k", "-t", f"{t:.3f}"]
    elif au:
        cmd += ["-map", f"{len(outs)}:a", "-c:a", "aac", "-b:a", "192k", "-t", f"{t:.3f}"]
    elif sound:
        cmd += ["-map", "0:a" if acur == "[0:a]" else acur, "-c:a", "aac", "-b:a", "192k"]
    return cmd + enc + [out], t


# ---------------------------------------------------------------- cut base (the Cut tab's compile)

def _fill(seg, W, H):
    try:
        cp = min(100.0, max(0.0, float(seg.get("crop_pos", 50))))
    except (TypeError, ValueError):
        cp = 50.0
    return f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-{W})*{cp / 100:.4f}:(ih-{H})*{cp / 100:.4f}"


def _cut_effects(seg, W, H, L, fps):
    f = []
    z = seg.get("zoom")
    if z in ("punch", "push"):
        expr = "min(1+0.6*in_time,1.15)" if z == "punch" else f"1+0.12*in_time/{max(L, 0.5):.3f}"
        f.append(f"scale={2 * W}:{2 * H},zoompan=z='{expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={fps}")
    elif isinstance(z, (list, tuple)) and len(z) == 2:
        nfr = max(int(L * fps), 1)
        f.append(f"scale={W * 2}:{H * 2},zoompan=z='{z[0]}+({z[1]}-{z[0]})*on/{nfr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={fps}")
    if seg.get("shake"):
        f.append(f"scale={int(W * 1.06) // 2 * 2}:{int(H * 1.06) // 2 * 2},crop={W}:{H}:"
                 f"x='(iw-{W})/2+(iw-{W})/2*sin(t*71)*lt(t,0.45)':y='(ih-{H})/2+(ih-{H})/2*cos(t*57)*lt(t,0.45)'")
    if seg.get("glitch"):
        f.append("rgbashift=rh=-14:bh=14:gv=4:enable='lt(t,0.3)',noise=alls=30:allf=t:enable='lt(t,0.2)'")
    if seg.get("blur_in"):
        f.append("gblur=sigma=24:enable='lt(t,0.12)',gblur=sigma=10:enable='between(t,0.12,0.28)',gblur=sigma=4:enable='between(t,0.28,0.4)'")
    if seg.get("bw"):
        f.append("hue=s=0")
    fl = seg.get("flash")
    if fl in ("white", "blue"):
        f.append(f"fade=t=in:st=0:d=0.25:color={'white' if fl == 'white' else '0xBFD8FF'}")
    return ("," + ",".join(f)) if f else ""


def cut_length(seg, info):
    a_, b_, sp = pieces_of(seg)[0]
    sp = float(sp or 1)
    src = max(0.2, (float(b_) if b_ else (info.get("duration") or 3.0)) - float(a_ or 0))
    L = src * 1.25 if seg.get("ramp") else src / sp
    return L + float(seg.get("hold_end") or 0), src


def cut_chain(seg, i, W, H, fps, info, sound):
    """One segment's chains (cut base): the Cut tab's per-clip chain of Nov 30, labelled [v<i>] and [a<i>]. The cut base
    renders in one ffmpeg graph, as compile always did (a zoompan feeding an xfade renders differently when split up)."""
    a_, b_, sp = pieces_of(seg)[0]
    a_ = a_ or 0
    sp = float(sp or 1)
    L, src = cut_length(seg, info)
    freeze = float(seg.get("hold_end") or 0)
    ramp = bool(seg.get("ramp"))
    fi, fo = float(seg.get("fade_in") or 0), float(seg.get("fade_out") or 0)
    vfade = (f",fade=t=in:st=0:d={fi}" if fi else "") + (f",fade=t=out:st={max(0, L - fo):.3f}:d={fo}" if fo else "")
    afade = (f",afade=t=in:st=0:d={fi}" if fi else "") + (f",afade=t=out:st={max(0, L - fo):.3f}:d={fo}" if fo else "")
    trim = (f"trim=start={a_ or 0}" + (f":end={b_}" if b_ else "") + ",setpts=PTS-STARTPTS,") if (a_ or b_) else ""
    rev = "reverse," if seg.get("reverse") else ""
    R = src / 2
    spd = (f"setpts='if(lt(T,{R:.3f}),T/2,{R / 2:.3f}+(T-{R:.3f})*2)/TB'," if ramp else f"setpts=PTS/{sp},")
    smooth = f"minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:vsbmc=1," if seg.get("smooth") and sp < 1 else ""
    band = seg.get("crop_band")
    pre = f"crop=iw:ih*{band.get('height', 1.0)}:0:ih*{band.get('top', 0.0)}," if band else ""
    eff = _cut_effects(seg, W, H, L - freeze, fps)
    tpad = (",tpad=stop_mode=clone:stop_duration=%s" % freeze) if freeze else ""
    fc = [f"[{i}:v]{trim}{rev}{spd}{smooth}{pre}{_fill(seg, W, H)},fps={fps},setsar=1,format=yuv420p{eff}{tpad}{vfade},setsar=1,settb=AVTB[v{i}]"]
    if sound:
        has_a = info.get("audio")
        atrim = (f"atrim=start={a_ or 0}" + (f":end={b_}" if b_ else "") + ",asetpts=PTS-STARTPTS,") if (a_ or b_) else ""
        fc.append(f"[{i}:a]{atrim}{'areverse,' if seg.get('reverse') else ''}{_atempo(sp)},aresample=44100,aformat=channel_layouts=stereo"
                  f"{f',apad=pad_dur={freeze}' if freeze else ''}{afade}[a{i}]" if has_a and not ramp else
                  f"anullsrc=r=44100:cl=stereo,atrim=duration={L:.3f}{afade}[a{i}]")
    return fc, L


def _cut_look(edit, W, H):
    g = edit.get("grade") or {}
    f = []
    if g.get("look"):
        f.append(look_filter(g["look"]))
    if any(k in g for k in ("contrast", "saturation", "gamma")):
        f.append(f"eq=contrast={g.get('contrast', 1.0)}:saturation={g.get('saturation', 1.0)}:gamma={g.get('gamma', 1.0)}")
    gr = g.get("grain")
    if gr is True:
        f.append("noise=alls=10:allf=t+u")
    elif gr:
        f.append(f"noise=alls={gr}:allf=t")
    vg = g.get("vignette")
    if vg is True:
        f.append("vignette=PI/5")
    elif vg:
        f.append(f"vignette=angle={vg}")
    if g.get("letterbox") and W > H:
        bar = int(round((H - W / 2.39) / 2))
        f.append(f"drawbox=x=0:y=0:w=iw:h={bar}:color=black:t=fill,drawbox=x=0:y=ih-{bar}:w=iw:h={bar}:color=black:t=fill")
    return f


def _captions(edit, W, H):
    out = []
    for cp in edit.get("captions") or []:
        a0, a1, fd = float(cp["start"]), float(cp["end"]), float(cp.get("fade", 0.4))
        txt = cp["text"].replace("'", "\\'").replace(":", "\\:")
        al = f"if(lt(t,{a0}),0,if(lt(t,{a0+fd}),(t-{a0})/{fd},if(lt(t,{a1-fd}),1,if(lt(t,{a1}),({a1}-t)/{fd},0))))"
        out.append(f"drawtext=fontfile={cp.get('font') or text_font()}:text='{txt}':"
                   f"fontsize={int(cp.get('size', 38) * W / 1080)}:fontcolor=white:alpha='{al}':borderw=2:bordercolor=black@0.55:"
                   f"shadowx=2:shadowy=2:shadowcolor=black@0.5:x=(w-text_w)/2:y={int(cp.get('y', 380) * H / 1920)}")
    return out


def cut_command(edit, srcs, infos, out, W, H, fps, ffmpeg, sound):
    """The whole cut (cut base) as one ffmpeg command: the Cut tab's compile of Nov 30, from the edit's segments."""
    segs = edit["segments"]
    args = [ffmpeg, "-loglevel", "error", "-y"]
    for s in srcs:
        args += ["-i", s]
    fc, lens = [], []
    for i, seg in enumerate(segs):
        ch, L = cut_chain(seg, i, W, H, fps, infos[i], sound)
        fc += ch
        lens.append(L)
    cv, ca, acc = "[v0]", "[a0]" if sound else None, lens[0]
    starts = [0.0]
    for i in range(1, len(segs)):
        td0 = float(segs[i].get("xfade_in") or 0)
        td = min(td0 or 0.5, lens[i - 1] * 0.9, lens[i] * 0.9)
        nv, na = f"[cv{i}]", f"[ca{i}]"
        if not td0 or td <= 0.04:
            fc.append(f"{cv}[v{i}]concat=n=2:v=1:a=0{nv}")
            if sound:
                fc.append(f"{ca}[a{i}]concat=n=2:v=0:a=1{na}")
            starts.append(acc)
            acc += lens[i]
        else:
            fc.append(f"{cv}[v{i}]xfade=transition={segs[i].get('xfade_type') or 'fade'}:duration={td:.3f}:offset={acc - td:.3f}{nv}")
            if sound:
                fc.append(f"{ca}[a{i}]acrossfade=d={td:.3f}{na}")
            starts.append(acc - td)
            acc += lens[i] - td
        cv, ca = nv, na
    fin = _cut_look(edit, W, H) + _captions(edit, W, H)
    fo = float(edit.get("fade_out_s") or 0)
    if fo:
        fin.append(f"fade=t=out:st={max(acc - fo, 0):.3f}:d={fo}")
    fc.append(f"{cv}{','.join(fin) or 'null'}[v]")
    if sound:
        fc.append(f"{ca}anull[a]")
    enc = edit.get("encode") or {}
    args += ["-filter_complex", ";".join(fc), "-map", "[v]"] + (["-map", "[a]", "-c:a", "aac"] if sound else []) + \
            ["-c:v", "libx264", "-preset", str(enc.get("preset") or "veryfast"), "-crf", str(enc.get("crf") or 20)] + \
            (["-pix_fmt", str(enc["pix_fmt"])] if enc.get("pix_fmt") else []) + ["-movflags", "+faststart", out]
    return args, acc, starts, lens


# ---------------------------------------------------------------- one entry point

def _cached(work, idx, cmd, src, ext):
    """Segment idx's file in `work` and the hash of its recipe and source. The file keeps a fixed name (seg00.mp4, so the
    folder never fills up); a sidecar .key says which recipe made it, so only a changed segment renders again."""
    st = os.stat(src)
    h = hashlib.sha1(json.dumps([cmd[:-1], src, st.st_size, int(st.st_mtime)]).encode()).hexdigest()[:16]
    return os.path.join(work, f"seg{idx:02d}{ext}"), h


def _render_to(cmd, final, key=None):
    """Renders unless `final` was made by the same recipe. Written to a .part file and renamed when ffmpeg finished, so a
    killed render never leaves a half file that looks done."""
    kf = final + ".key"
    if key and os.path.exists(final) and os.path.getsize(final) > 0 and os.path.exists(kf):
        with open(kf, encoding="utf-8") as fh:
            if fh.read().strip() == key:
                return False
    part = final[:-4] + ".part" + final[-4:]
    _run(cmd[:-1] + [part])
    os.replace(part, final)
    if key:
        with open(kf, "w", encoding="utf-8") as fh:
            fh.write(key)
    return True


def effect_times(seg, D, fps=30):
    """Segment-time moments of every timed effect (for the map, markers and notes)."""
    ev = []
    for k in ("flash_in", "whip_in", "light_wipe_in", "fade_in", "blur_in", "glitch"):
        if seg.get(k):
            ev.append((k, 0.0))
    for k in ("flash_out", "whip_out", "light_wipe_out", "fade_out"):
        if seg.get(k):
            ev.append((k, max(D - float(seg[k]), 0.0)))
    for k, sub in (("punch", "at"), ("step_print", "at"), ("freeze", "at"), ("mirror", "at"), ("shake", "start"), ("burst", "at")):
        v = seg.get(k)
        if isinstance(v, dict):
            ev.append((k, float(v.get(sub, 0) or 0)))
        elif v and k in ("shake",):
            ev.append((k, 0.0))
    if seg.get("rgb_hit") is not None:
        ev.append(("rgb_hit", float(seg["rgb_hit"])))
    if seg.get("flash") in ("white", "blue"):
        ev.append(("flash", 0.0))
    if seg.get("zoom") in ("punch",):
        ev.append(("zoom_punch", 0.0))
    if "impact_frame" not in (seg.get("skip_hit_effects") or ()):
        for _, frame, _, _ in impact_events(seg, fps):
            if frame < round(D * fps):
                ev.append(("impact_frame", frame / fps))
    return ev


def render(edit, clips_dir, out, work, preview=False, project_dir=None, ffmpeg="ffmpeg", ffprobe="ffprobe", log=None,
           segments_only=False, write_map=True):
    """Renders an edit to `out`. Segments are cached in `work` (any folder; Studio uses media/renders/_work).
    Returns the map: per segment its output start, landing and end, source clip, pieces and timed effects."""
    log = log or (lambda m: None)
    e = resolve(edit)
    segs = e.get("segments") or []
    if not segs:
        raise RenderError("the edit has no segments")
    base = e.get("base") or "montage"
    if base not in ("montage", "cut"):
        raise RenderError(f"unknown base {base}")
    keys = MONTAGE_KEYS if base == "montage" else CUT_KEYS
    for i, s in enumerate(segs):
        bad = sorted(set(s) - keys)
        if bad:
            raise RenderError(f"segment {i + 1} ({s.get('clip')}): unknown keys for base {base}: {', '.join(bad)}")
    fps = int(e.get("fps", 30))
    div = 2 if preview else 1
    os.makedirs(work, exist_ok=True)
    source_sound = bool(e.get("keep_sound") or any(s.get("keep_sound") for s in segs))
    sound = source_sound or bool(base == "montage" and e.get("audio") and any(s.get("hits") for s in segs))
    outs, durs, rendered, srcs, infos = [], [], 0, [], []
    for i, seg in enumerate(segs):
        src = clip_path(seg, clips_dir, project_dir)
        if not os.path.exists(src):
            raise RenderError(f"segment {i + 1}: clip not found: {seg['clip']}")
        srcs.append(src)
        infos.append(probe(ffprobe, src))
    W, H = output_size(e, infos, preview)
    clamped = []
    if base == "montage":
        e, clamped = clamp_to_footage(e, srcs, infos)
        segs = e["segments"]
        for i, seg in enumerate(segs):
            cmd, D = montage_segment(seg, srcs[i], "x.mp4", W, H, fps, div, ffmpeg, infos[i], sound, source_sound, vignette=(e.get("grade") or {}).get("vignette"))
            f, key = _cached(work, i, cmd, srcs[i], ".mp4")
            cmd[-1] = f
            rendered += _render_to(cmd, f, key)
            outs.append(f)
            durs.append(D)
            log(f"seg{i:02d} {os.path.basename(seg['clip'])[:3]} len {D:4.2f}s  {str(seg.get('note', ''))[:70]}")
        cmd, total = montage_join(e, outs, durs, out, fps, preview, ffmpeg, project_dir, sound, W, H)
        starts, t = [], 0.0
        for i, D in enumerate(durs):
            t -= float(segs[i].get("xfade_in") or 0) if i else 0.0
            starts.append(t)
            t += D
    else:
        cmd, total, starts, durs = cut_command(e, srcs, infos, out, W, H, fps, ffmpeg, sound)
    mp = {"base": base, "length": round(total, 3), "fps": fps, "size": [W, H], "segments": []}
    if clamped:
        mp["clamped"] = clamped
    for i, seg in enumerate(segs):
        xd = float(seg.get("xfade_in") or 0) if i else 0.0
        mp["segments"].append({
            "index": i, "clip": seg["clip"], "start": round(starts[i], 3), "land": round(starts[i] + xd, 3),
            "end": round(starts[i] + durs[i], 3), "pieces": pieces_of(seg),
            "effects": [{"key": k, "t": round(starts[i] + x, 3)} for k, x in effect_times(seg, durs[i], fps)],
            "transition_in": ({"type": seg.get("xfade_type") or "fade", "dur": xd} if xd else None),
            "repair": seg.get("repair"), "note": seg.get("note")})
    if segments_only:
        mp["cached_segments"] = len(segs) - rendered if base == "montage" else 0
        return mp
    d = os.path.dirname(out)
    if d:
        os.makedirs(d, exist_ok=True)
    part = out[:-4] + ".part" + out[-4:]          # the film itself is always made fresh, and only renamed into place when done
    _run(cmd[:-1] + [part])
    normalize = bool(base == "montage" and sound and e.get("audio"))
    if normalize:
        normalized = out[:-4] + ".normalized.part" + out[-4:]
        if os.path.exists(normalized):
            os.unlink(normalized)
        _normalize_loudness(part, normalized, ffmpeg)
        os.replace(normalized, out)
        os.unlink(part)
    else:
        os.replace(part, out)
    mp["cached_segments"] = len(segs) - rendered if base == "montage" else 0
    if write_map:
        with open(os.path.splitext(out)[0] + ".map.json", "w", encoding="utf-8") as fh:
            json.dump(mp, fh, indent=1, ensure_ascii=False)
    return mp


def timeline(edit, clips_dir, project_dir=None, ffprobe="ffprobe"):
    """The map of an edit without rendering it: per segment its output start, landing and end, source clip, pieces,
    timed effects, repair and note (the same numbers render() writes to map.json). The review player draws from it."""
    e = resolve(edit)
    segs = e.get("segments") or []
    fps = int(e.get("fps", 30))
    base = e.get("base") or "montage"
    durs, clamped = [], []
    if base == "montage":
        srcs = [clip_path(s, clips_dir, project_dir) for s in segs]
        infos = [probe(ffprobe, f) if os.path.exists(f) else {"duration": None} for f in srcs]
        e, clamped = clamp_to_footage(e, srcs, infos)
        segs = e.get("segments") or []
    for s in segs:
        if base == "montage":
            durs.append(montage_duration(s, [[float(a), float(b), float(c)] for a, b, c in pieces_of(s)], fps))
        else:
            src = clip_path(s, clips_dir, project_dir)
            info = probe(ffprobe, src) if os.path.exists(src) else {"duration": None}
            durs.append(cut_length(s, info)[0])
    starts, t = [], 0.0
    for i, D in enumerate(durs):
        if i:
            x = float(segs[i].get("xfade_in") or 0)
            if base == "cut":
                x = min(x or 0.5, durs[i - 1] * 0.9, D * 0.9) if x else 0.0
                x = x if x > 0.04 else 0.0
            t -= x
        starts.append(t)
        t += D
    mp = {"base": base, "length": round(t, 3) if segs else 0.0, "fps": fps, "segments": []}
    if clamped:
        mp["clamped"] = clamped
    for i, seg in enumerate(segs):
        xd = (durs[i - 1] + starts[i - 1] - starts[i]) if i and starts[i] < starts[i - 1] + durs[i - 1] - 1e-9 else 0.0
        mp["segments"].append({
            "index": i, "clip": seg["clip"], "start": round(starts[i], 3), "land": round(starts[i] + xd, 3),
            "end": round(starts[i] + durs[i], 3), "pieces": pieces_of(seg),
            "effects": [{"key": k, "t": round(starts[i] + x, 3)} for k, x in effect_times(seg, durs[i], fps)],
            "transition_in": ({"type": seg.get("xfade_type") or "fade", "dur": round(xd, 3)} if xd else None),
            "repair": seg.get("repair"), "note": seg.get("note")})
    return mp


def commands(edit, clips_dir, out, work, preview=False, project_dir=None, ffmpeg="ffmpeg", ffprobe="ffprobe"):
    """The ffmpeg commands render() would run, without running them (tests compare them with the old renderers)."""
    e = resolve(edit)
    segs = e["segments"]
    fps = int(e.get("fps", 30))
    div = 2 if preview else 1
    base = e.get("base") or "montage"
    source_sound = bool(e.get("keep_sound") or any(s.get("keep_sound") for s in segs))
    sound = source_sound or bool(base == "montage" and e.get("audio") and any(s.get("hits") for s in segs))
    srcs = [clip_path(s, clips_dir, project_dir) for s in segs]
    infos = [probe(ffprobe, s) for s in srcs]
    W, H = output_size(e, infos, preview)
    if base != "montage":
        return [cut_command(e, srcs, infos, out, W, H, fps, ffmpeg, sound)[0]]
    cmds, outs, durs = [], [], []
    e, _ = clamp_to_footage(e, srcs, infos)
    segs = e["segments"]
    for i, seg in enumerate(segs):
        f = os.path.join(work, f"seg{i:02d}.mp4")
        cmd, D = montage_segment(seg, srcs[i], f, W, H, fps, div, ffmpeg, infos[i], sound, source_sound, vignette=(e.get("grade") or {}).get("vignette"))
        cmds.append(cmd)
        outs.append(f)
        durs.append(D)
    j, _ = montage_join(e, outs, durs, out, fps, preview, ffmpeg, project_dir, sound, W, H)
    return cmds + [j]
