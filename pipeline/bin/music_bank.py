#!/usr/bin/env python3
"""Music bank (AGE-462): every song in `music source/` is measured once, and the bank's songs are matched to a rough cut.

1. scan(): audio files in `music source/` whose sha1 is not yet in `kb/shenmei/songs-data.json` are measured once (song.py plus
   sections, quiet breaks and loudness per second) and appended to songs-data.json and songs.md. A file already listed is never
   measured again, whatever it is called. A long mix (over about 20 min) only gets loudness and track starts; measure a chosen
   track when it is used. Only audio files are taken (the Dreamina mp4 in the folder is not a song).
2. cut_curve(): the rough cut's energy per second from the plan (its shots' motion in edit/material.json) plus its payoff
   (the plan's peak) and its held shots.
3. matches(): slides each bank song across that curve (the shortlist first, then the rest) and scores two things: the song's
   loudest stretch against the cut's payoff, and the song's quiet breaks against the cut's held shots. No AI call. The top 2
   songs come back with the section times and a one-line reason each.
4. song_json(): a section of a banked song as the planner's edit/song.json, built from the stored numbers (nothing measured).
5. fit_proposals(): small edits that land the payoff on the song's loudest stretch and the biggest hits on beats, for Grace to
   approve as a group.

Python 3.9, no numpy.
"""
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import song as songm  # noqa: E402
import studio_files  # noqa: E402

REPO = os.path.dirname(os.path.dirname(HERE))
BANK_DIR = os.path.join(REPO, "music source")
DATA = os.path.join(REPO, "kb", "shenmei", "songs-data.json")
NOTES = os.path.join(REPO, "kb", "shenmei", "songs.md")
AUDIO = (".mp3", ".wav", ".m4a", ".flac", ".ogg", ".aac", ".opus")
MIX_OVER = 1200.0        # seconds: longer than this is a mix, not a song
LOCK = threading.Lock()
STATE = {"running": False, "last": None}

# Matcher weights and limits (starting values; calibrate against Grace's picks)
W_PAYOFF, W_HELD, W_SHAPE = 0.55, 0.30, 0.15
SHORTLIST_BONUS = 0.06
QUIET_DB = 7.0           # a quiet break: at least this far under the song's median loudness
HELD_MIN = 1.5           # a cut shot held at least this long counts as a held shot
MAX_NUDGE = 0.5          # seconds of video fit (trim, hold or freeze) a proposal may use
BEAT_TOL = 0.066         # two frames at 30 fps: a hit this close to a beat is already on it


# ---------------------------------------------------------------- catalog files
def load(data_path=None):
    data_path = data_path or DATA
    if not os.path.isfile(data_path):
        return {}
    with open(data_path, encoding="utf-8") as fh:
        return json.load(fh)


def save(data, data_path=None):
    data_path = data_path or DATA
    studio_files.write_text(data_path, json.dumps(data, ensure_ascii=False) + "\n")


_SHA = {}


def sha16(path):
    """First 16 hex digits of the file's sha1, remembered by name, size and date so a refresh never re-reads a long mix."""
    st = os.stat(path)
    key = (path, st.st_size, int(st.st_mtime))
    if key not in _SHA:
        _SHA[key] = _sha16(path)
    return _SHA[key]


def _sha16(path):
    h = hashlib.sha1()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def bank_files(bank_dir=None):
    bank_dir = bank_dir or BANK_DIR
    if not os.path.isdir(bank_dir):
        return []
    return [os.path.join(bank_dir, f) for f in sorted(os.listdir(bank_dir)) if f.lower().endswith(AUDIO) and not f.startswith(".")]


def pending(bank_dir=None, data_path=None):
    """[(path, sha1)] of audio files in the bank that are not in the catalog yet (matched by sha1, not by name)."""
    known = {v.get("sha1") for v in load(data_path).values()}
    out = []
    for path in bank_files(bank_dir):
        sha = sha16(path)
        if sha not in known:
            out.append((path, sha))
    return out


# ---------------------------------------------------------------- measuring a new file
def probe_duration(path, ffprobe="ffprobe"):
    r = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path], capture_output=True, text=True)
    try:
        return round(float(r.stdout.strip()), 1)
    except ValueError:
        raise RuntimeError("ffprobe could not read the length of " + os.path.basename(path))


def loud_per_second(path, ffmpeg="ffmpeg"):
    """RMS dB for each second, by ffmpeg alone (for long mixes: no sample list in Python)."""
    r = subprocess.run([ffmpeg, "-v", "error", "-nostdin", "-i", path, "-vn", "-af",
                        "aresample=8000,asetnsamples=n=8000:p=0,astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level:file=-",
                        "-f", "null", "-"], capture_output=True, text=True)
    out = []
    for m in re.finditer(r"RMS_level=(-?[\d.]+|-?inf)", r.stdout):
        v = m.group(1)
        out.append(-90 if "inf" in v else int(round(float(v))))
    if not out:
        raise RuntimeError("ffmpeg could not measure the loudness of " + os.path.basename(path))
    return out


def track_starts(path, ffmpeg="ffmpeg"):
    """Seconds where a new track probably starts in a long mix: the end of each quiet gap, plus 0."""
    r = subprocess.run([ffmpeg, "-v", "info", "-nostdin", "-i", path, "-vn", "-af", "silencedetect=noise=-38dB:d=1.2", "-f", "null", "-"], capture_output=True, text=True)
    starts = [0] + [int(round(float(m.group(1)))) for m in re.finditer(r"silence_end: ([\d.]+)", r.stderr)]
    return sorted(set(starts))


def _mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def sections(loud, win=8, min_gap=12, cap=9, floor_db=2.5):
    """Section starts from the loudness per second: the biggest changes between the 8 s before and the 8 s after."""
    n = len(loud)
    if n < 2 * win + 2 * min_gap:
        return [{"start": 0.0, "end": float(n), "mean_db": round(_mean(loud), 1)}]
    nov = {i: abs(_mean(loud[i:i + win]) - _mean(loud[i - win:i])) for i in range(win, n - win)}
    cuts = []
    for i in sorted(nov, key=lambda k: -nov[k]):
        if nov[i] < floor_db or len(cuts) >= cap - 1:
            break
        if i >= min_gap and n - i >= min_gap and all(abs(i - c) >= min_gap for c in cuts):
            cuts.append(i)
    edges = [0] + sorted(cuts) + [n]
    return [{"start": float(a), "end": float(b), "mean_db": round(_mean(loud[a:b]), 1)} for a, b in zip(edges, edges[1:])]


def quiet_breaks(loud, run=3):
    if not loud:
        return []
    med = sorted(loud)[len(loud) // 2]
    out, start = [], None
    for i, v in enumerate(loud + [10 ** 6]):
        if v < med - QUIET_DB:
            start = i if start is None else start
        else:
            if start is not None and i - start >= run:
                out.append([start, i])
            start = None
    return out


def best_window(loud, span):
    if len(loud) <= span:
        return [0, len(loud)]
    run = sum(loud[:span])
    best, bi = run, 0
    for i in range(1, len(loud) - span + 1):
        run += loud[i + span - 1] - loud[i - 1]
        if run > best:
            best, bi = run, i
    return [bi, bi + span]


def measure_entry(path, sha, ffmpeg="ffmpeg", ffprobe="ffprobe"):
    """One catalog entry for a new file. A mix gets loudness and track starts only; a song gets everything."""
    name = os.path.basename(path)
    dur = probe_duration(path, ffprobe)
    if dur > MIX_OVER:
        return {"file": name, "sha1": sha, "duration": dur, "loud_per_s": loud_per_second(path, ffmpeg), "kind": "mix", "track_starts": track_starts(path, ffmpeg)}
    m = songm.measure(path, ffmpeg)
    sm = m["loudness_db"]
    per_s = [int(round(_mean(sm[i:i + 10]))) for i in range(0, len(sm), 10)]
    rise = max(range(2, max(3, len(per_s) - 2)), key=lambda i: _mean(per_s[i:i + 2]) - _mean(per_s[i - 2:i]), default=0)
    return {"file": name, "sha1": sha, "duration": dur, "loud_per_s": per_s, "kind": "song", "tempo": m["tempo"], "beats": m["beats"],
            "sections": sections(per_s), "loudest_6s": [int(round(x)) for x in m["loudest"]],
            "biggest_rise": {"at": rise, "db": round(_mean(per_s[rise:rise + 2]) - _mean(per_s[max(0, rise - 2):rise]), 1)},
            "quiet_breaks": quiet_breaks(per_s), "best_windows": {str(n): best_window(per_s, n) for n in (15, 30, 40) if n <= len(per_s)},
            "vocal_spans": [], "vocal_language": "", "measured_by": "studio", "measure_version": songm.VERSION}


def mmss(s):
    s = float(s)
    return f"{int(s // 60)}:{s % 60:04.1f}".replace(".0", "") if s % 1 else f"{int(s // 60)}:{int(s % 60):02d}"


def notes_block(e):
    title = os.path.splitext(e["file"])[0]
    lines = ["", "", f"## {title}", "",
             f"- **File:** `music source/{e['file']}` · sha1 `{e['sha1']}` · {mmss(e['duration'])}" + (f" · about {e['tempo']:g} BPM (measured; check)" if e.get("tempo") else ""),
             "- **Kind:** " + ("long mix; pick a track, then measure only that track." if e["kind"] == "mix" else "new in the bank. **Fits:** not written yet: listen and fill in (Studio only measures)."),
             "- **Used in:** none yet."]
    if e["kind"] == "mix":
        lines.append(f"- **Long mix:** {len(e['track_starts'])} track starts found (quiet gaps): " + ", ".join(mmss(t) for t in e["track_starts"][:15]) + (" …." if len(e["track_starts"]) > 15 else "."))
    else:
        lines.append("- **Shape:** " + "; ".join(f"{mmss(s['start'])} to {mmss(s['end'])} ({s['mean_db']:g} dB)" for s in e["sections"]))
        lines.append(f"- **Loudest 6 s:** {mmss(e['loudest_6s'][0])} to {mmss(e['loudest_6s'][1])}. **Biggest rise:** {mmss(e['biggest_rise']['at'])} ({e['biggest_rise']['db']:+g} dB over 2 s)."
                     + (" **Quiet breaks:** " + ", ".join(f"{mmss(a)} to {mmss(b)}" for a, b in e["quiet_breaks"]) if e["quiet_breaks"] else ""))
        lines.append("- **Starting sections** (loudest stretch of that length): " + "; ".join(f"{k} s {mmss(v[0])} to {mmss(v[1])}" for k, v in e["best_windows"].items()) + ".")
        lines.append("- **Voice:** not checked by Studio (no speech tool); listen.")
    return "\n".join(lines) + "\n"


def scan(bank_dir=None, data_path=None, notes_path=None, ffmpeg="ffmpeg", ffprobe="ffprobe", log=None):
    """Measure every audio file that is not in the catalog yet, once. Returns {added, errors, total}."""
    bank_dir, data_path, notes_path = bank_dir or BANK_DIR, data_path or DATA, notes_path or NOTES
    with LOCK:
        added, errors = [], []
        todo = pending(bank_dir, data_path)
        for path, sha in todo:
            name = os.path.basename(path)
            if log:
                log(f"measuring {name}")
            try:
                entry = measure_entry(path, sha, ffmpeg, ffprobe)
            except Exception as exc:        # one bad file never stops the rest
                errors.append({"file": name, "error": str(exc)[:200]})
                continue
            data = load(data_path)
            data[name] = entry
            save(data, data_path)
            if os.path.isfile(notes_path):
                with open(notes_path, encoding="utf-8") as fh:
                    text = fh.read().rstrip("\n")
                studio_files.write_text(notes_path, text + notes_block(entry))
            added.append(name)
        return {"added": added, "errors": errors, "total": len(load(data_path))}


def scan_in_background(**kw):
    """Studio start and the Cut tab button: scan on a thread, never twice at once."""
    if STATE["running"]:
        return False
    STATE["running"] = True

    def run():
        try:
            STATE["last"] = scan(**kw)
        except Exception as exc:
            STATE["last"] = {"added": [], "errors": [{"file": "", "error": str(exc)[:200]}], "total": None}
        finally:
            STATE["running"] = False
    threading.Thread(target=run, daemon=True).start()
    return True


# ---------------------------------------------------------------- the rough cut as a curve
def _clip_energy(material, clip, t0, t1):
    """Mean frame-to-frame change of a clip between source seconds t0 and t1."""
    rows = ((material or {}).get("clips", {}).get(clip) or {}).get("rows") or []
    vals = [r["change"] for r in rows if t0 - 1e-6 <= r["t"] <= t1 + 1e-6]
    return _mean(vals) if vals else None


def cut_curve(plan, material):
    """{length, energy: [per second], payoff: [a, b], held: [[a, b]]} for a drafted plan, from its shots and their measured motion."""
    shots = [s for sec in plan.get("sections") or [] for s in sec["shots"]]
    if not shots:
        return None
    length = max(s["end"] for s in shots)
    n = int(math.ceil(length))
    acc, cnt, energies = [0.0] * n, [0] * n, []
    for s in shots:
        e = None
        pcs = s.get("pieces") or []
        if pcs:
            vals = [_clip_energy(material, s.get("clip"), p[0], p[1]) for p in pcs]
            vals = [v for v in vals if v is not None]
            e = _mean(vals) if vals else None
        if e is None:
            e = 1.0
        energies.append(e)
        for sec in range(int(s["start"]), int(math.ceil(s["end"]))):
            if 0 <= sec < n:
                acc[sec] += e
                cnt[sec] += 1
    energy = [acc[i] / cnt[i] if cnt[i] else 0.0 for i in range(n)]
    pk = plan.get("peak") or {}
    payoff = [float(pk["start"]), float(pk["end"])] if pk.get("start") is not None else None
    med = sorted(energies)[len(energies) // 2]
    held = [[s["start"], s["end"]] for s, e in zip(shots, energies)
            if s["end"] - s["start"] >= HELD_MIN and (s.get("bucket") == "quiet" or e <= med * 0.9) and not s.get("peak")]
    return {"length": round(length, 2), "energy": energy, "payoff": payoff, "held": held}


# ---------------------------------------------------------------- matching
def _rank(loud, v):
    """Share of the song's seconds at or below v (0 to 1): how loud v is for this song."""
    return sum(1 for x in loud if x <= v) / len(loud) if loud else 0.0


def _corr(a, b):
    n = min(len(a), len(b))
    if n < 3:
        return 0.0
    a, b = a[:n], b[:n]
    ma, mb = _mean(a), _mean(b)
    sa = math.sqrt(sum((x - ma) ** 2 for x in a))
    sb = math.sqrt(sum((x - mb) ** 2 for x in b))
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb) if sa and sb else 0.0


def score_window(entry, offset, curve):
    """0..1 for the cut laid on the song starting at `offset` seconds (None when the cut does not fit before the song ends)."""
    loud = entry.get("loud_per_s") or []
    L = curve["length"]
    if offset + L > len(loud) + 0.5:
        return None
    seg = loud[int(offset):int(offset) + int(math.ceil(L))]
    pay, why_pay = 0.5, None
    if curve.get("payoff"):
        a, b = curve["payoff"]
        part = loud[int(offset + a):max(int(offset + a) + 1, int(math.ceil(offset + b)))]
        if part:
            top = max(part)
            # loud for the song (rank) and the loudest of the stretch the cut covers (a payoff should sit on the cut's loudest seconds)
            pay = 0.6 * _rank(loud, top) + 0.4 * (1.0 if top >= max(seg) - 0.5 else max(0.0, 1 - (max(seg) - top) / 8.0))
    held, nheld = 0.5, 0
    if curve.get("held"):
        med = _mean(seg)         # quieter than the stretch the cut covers
        sc = []
        for a, b in curve["held"]:
            part = loud[int(offset + a):max(int(offset + a) + 1, int(math.ceil(offset + b)))]
            if part:
                sc.append(max(0.0, min(1.0, (med - _mean(part)) / 8.0 + 0.4)))      # quieter than the song's median = good
        if sc:
            held, nheld = _mean(sc), len(sc)
    shape = (_corr(seg, curve["energy"]) + 1) / 2
    return W_PAYOFF * pay + (W_HELD * held if curve.get("held") else W_HELD * 0.5) + W_SHAPE * shape


def best_offset(entry, curve):
    loud = entry.get("loud_per_s") or []
    best = None
    for off in range(0, max(0, len(loud) - int(math.ceil(curve["length"]))) + 1):
        s = score_window(entry, off, curve)
        if s is not None and (best is None or s > best[0]):
            best = (s, off)
    return best


def reason(entry, offset, curve, shortlisted):
    loud = entry.get("loud_per_s") or []
    bits = []
    if curve.get("payoff"):
        a, b = curve["payoff"]
        part = loud[int(offset + a):max(int(offset + a) + 1, int(math.ceil(offset + b)))]
        if part:
            top_t = offset + a + part.index(max(part))
            lo = entry.get("loudest_6s") or [0, 0]
            hit = lo[0] - 1 <= top_t <= lo[1] + 1
            bits.append(f"the {'loudest stretch of the song' if hit else 'loudest part here'} (song {mmss(top_t)}) lands on your payoff at {mmss(a)}")
    med = _mean(loud[int(offset):int(offset) + int(math.ceil(curve["length"]))])
    for a, b in curve.get("held") or []:
        part = loud[int(offset + a):max(int(offset + a) + 1, int(math.ceil(offset + b)))]
        if part and _mean(part) <= med - 3:
            bits.append(f"it goes quiet (song {mmss(offset + a)} to {mmss(offset + b)}) under the held shot at {mmss(a)}")
        if len(bits) >= 2:
            break
    if not bits:
        bits.append("its rise and fall follows the cut's energy")
    line = "; ".join(bits)
    return ("On your shortlist, " + line) if shortlisted else (line[:1].upper() + line[1:])


def matches(curve, data=None, shortlist=(), top=2):
    """[{file, title, start, end, score, reason, shortlisted, tempo}], best first. Mixes are left out (measure a track first)."""
    data = load() if data is None else data
    if not curve:
        return []
    short = {s.lower() for s in shortlist}
    rows = []
    for name, e in data.items():
        if e.get("kind") != "song" or not e.get("loud_per_s"):
            continue
        b = best_offset(e, curve)
        if not b:
            continue
        sc, off = b
        sl = os.path.splitext(name)[0].lower() in short or name.lower() in short or any(s and s in name.lower() for s in short)
        rows.append({"file": name, "title": re.split(r"\s+_\s+", os.path.splitext(name)[0])[0].strip(" .")[:60], "start": off, "end": round(off + curve["length"], 2),
                     "score": round(sc + (SHORTLIST_BONUS if sl else 0), 3), "shortlisted": sl, "tempo": e.get("tempo"),
                     "reason": reason(e, off, curve, sl)})
    rows.sort(key=lambda r: (-r["score"], r["file"]))
    return rows[:top]


def shortlist(project_dir):
    """Song names from `shortlist:` in source/song-brief.md (a YAML-ish list or a comma line); empty when there is none."""
    p = os.path.join(project_dir, "source", "song-brief.md")
    if not os.path.isfile(p):
        return []
    with open(p, encoding="utf-8") as fh:
        text = fh.read()
    m = re.search(r"(?mi)^\s*shortlist:\s*(.*)$", text)
    if not m:
        return []
    out = [x.strip(" -`\"'") for x in re.split(r"[,;]", m.group(1)) if x.strip(" -`\"'")]
    if not out:
        for line in text[m.end():].splitlines():
            if re.match(r"^\s*-\s+", line):
                out.append(re.sub(r"^\s*-\s+", "", line).strip(" `\"'"))
            elif line.strip():
                break
    return out[:3]


# ---------------------------------------------------------------- choosing a section: the planner's song.json from stored numbers
def song_json(entry, start, length, path_rel):
    """edit/song.json for entry[start : start + length], without decoding any audio. Beats are relative to the section start."""
    end = min(float(entry["duration"]), start + length)
    dur = round(end - start, 3)
    beats = [round(b - start, 3) for b in entry.get("beats") or [] if start <= b <= end]
    per_s = entry.get("loud_per_s") or []
    sm = []
    for i in range(int(dur * 10)):
        t = start + i / 10.0
        k = int(t)
        a = per_s[min(k, len(per_s) - 1)]
        b = per_s[min(k + 1, len(per_s) - 1)]
        sm.append(round(a + (b - a) * (t - k), 2))
    return {"file": entry["file"], "offset": float(start), "duration": dur, "measure_version": songm.VERSION, "tempo": entry.get("tempo") or 0,
            "beats": beats, "half_beats": [round((a + b) / 2, 3) for a, b in zip(beats, beats[1:])], "loudness_db": sm, "loudness_rate": 10,
            "loudest": songm.loudest(sm), "path": path_rel, "from_bank": True, "bank_sha1": entry.get("sha1")}


# ---------------------------------------------------------------- fit proposals
def fit_proposals(plan, song, material, loud_entry=None):
    """A short list of small edits so the payoff lands on the song's loudest stretch and the biggest hits land on beats.
    Each: {id, side: video|music, shot, text, seconds}. Nothing is applied here; Grace approves the group."""
    out = []
    beats = song.get("beats") or []
    if not beats or not plan:
        return out
    period = _mean([b - a for a, b in zip(beats, beats[1:])]) or 0.5
    pk = plan.get("peak") or {}
    lo = song.get("loudest") or [0, 0]
    if pk.get("start") is not None:
        gap = round(lo[0] - float(pk["start"]), 2)       # + : the loud stretch starts after the payoff
        gap = gap if abs(gap) <= 6 else None
        if gap is not None and abs(gap) >= 0.15:
            if abs(gap) <= MAX_NUDGE:
                prev = _shot_before(plan, pk.get("shot"))
                out.append({"id": "peak-video", "side": "video", "shot": prev or pk.get("shot"),
                            "text": (f"Hold the shot before the payoff for {abs(gap):g} s longer" if gap > 0 else f"Trim {abs(gap):g} s from the shot before the payoff") + f", so {pk.get('shot')} lands on the song's loudest stretch ({lo[0]:g} s).",
                            "seconds": gap})
            else:
                bars = round(abs(gap) / (period * 4)) or 1
                out.append({"id": "peak-music", "side": "music", "shot": pk.get("shot"),
                            "text": (f"Shift the song's start {abs(gap):g} s " + ("later" if gap > 0 else "earlier")) + f" so its loudest stretch lands on {pk.get('shot')}"
                                    + (f" (or {'repeat' if gap < 0 else 'cut'} {bars} bar{'s' if bars > 1 else ''})." if bars else "."),
                            "seconds": gap})
    hits = []
    for sec in plan.get("sections") or []:
        for s in sec["shots"]:
            row = ((material or {}).get("clips", {}).get(s.get("clip")) or {})
            for h in (row.get("hits") or []) + (row.get("peaks") or []):
                src = h.get("t")
                if src is None:
                    continue
                for p in s.get("pieces") or []:
                    if p[0] <= src <= p[1] and p[2]:
                        hits.append((s["start"] + (src - p[0]) / p[2], h.get("score", 1.0), s.get("label") or s["shot"]))
                        break
    hits = sorted(hits, key=lambda h: -h[1])[:4]
    for t, _sc, shot in hits:
        near = min(beats, key=lambda b: abs(b - t))
        d = round(near - t, 3)
        if abs(d) <= BEAT_TOL:
            continue
        if abs(d) <= MAX_NUDGE:
            out.append({"id": f"hit-{shot}-{t:.1f}", "side": "video", "shot": shot,
                        "text": f"Move the hit in {shot} at {t:.1f} s by {abs(d):g} s {'later' if d > 0 else 'earlier'} to land on the beat at {near:.2f} s: " + ("hold or freeze a few frames before it." if d > 0 else "trim a few frames before it, or a short speed ramp."),
                        "seconds": d})
    return out[:6]


def _shot_before(plan, shot):
    prev = None
    for sec in plan.get("sections") or []:
        for s in sec["shots"]:
            if s["shot"] == shot:
                return prev
            prev = s["shot"]
    return None


def main(argv):
    r = scan(log=print)
    print(json.dumps(r, ensure_ascii=False))
    return 1 if r["errors"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
