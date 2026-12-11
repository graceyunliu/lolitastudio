#!/usr/bin/env python3
"""The planner (auto-edit R5 and R7, Nov 30 2026; ux-spec v4 "Rules the planner follows", editing.md section 0).

draft(...) turns the measures, the repair pass, the song and Grace's direction into a plan: the story in one line;
sections with their feeling placed on the song (the biggest image on the loudest stretch); shot lengths in beats; moves
from the technique deck by feeling, the style's lean and the project direction; one signature, one exploration move;
the repairs; the gaps. It also writes the draft edit (segments with `land` and `fit`) that the auto-cut (Phase 3)
starts from. Everything is plain data (edit/plan.json); edit/plan.md is written from it in the edit-plan format.
The Editor seat refines a plan in the auto-cut job; this code is the part that must always hold.
"""
import datetime
import json
import os
import re

STYLE_WORDS = {"xianxia": "仙侠", "wuxia": "武侠", "modern": "现代"}
QUIET = ("wonder", "quiet", "tender", "calm", "breath", "peace", "soft", "certainty", "travelling", "stillness", "sorrow", "longing")
LIFT = ("joy", "lightness", "freedom", "power", "playful")
AWE = ("awe", "scale", "held", "majesty")
PEAK = ("peak", "climax", "高潮", "exhilaration", "thrill", "release")
IMPACT = re.compile(r"震撼|燃|爆|炸|\b(?:impact|epic|hype fight)\b")
HIT_MOVES = ("impact_frame", "hit_stop", "punch_zoom", "handheld", "sub_boom")
ENERGY_DIR = ("douyin", "抖音", "fast", "energy", "energetic", "many cuts", "movement", "hype", "punchy", "flashing",
              "紧凑", "緊湊", "快节奏", "快節奏", "节奏快", "節奏快", "加快", "快剪", "更快", "快一点", "快一點")
HOOK_DIR = ("hook", "钩子", "鉤子", "open with hits", "cold open")
SCORE_LABEL = {"prefer": "prefer", "allow": "lean yes", "avoid": "avoid", None: "unsure"}
LOOK_BY_STYLE = {"xianxia": ("teal_gold", "teal shadows, gold highlights", "one look for the whole film; the teal and gold of jiuweihu4 v13, which Grace liked")}


def _words(x):
    return " ".join(str(x or "").lower().split())


def deck_style_guess(style_text):
    t = style_text or ""
    if re.search(r"仙侠|山海经|xianxia|immortal", t, re.I):
        return "xianxia"
    if re.search(r"武侠|wuxia|martial", t, re.I):
        return "wuxia"
    if re.search(r"现代|modern|vlog|urban", t, re.I):
        return "modern"
    return None


def lean(deck, style, card):
    L = (deck.get("style_leans") or {}).get(style) or {}
    c = next((entry for entry in deck.get("cards") or [] if entry["id"] == card), None)
    if c and any(row.get("style") == style for row in c.get("evidence") or []):
        from techniques import style_score

        label, _ = style_score(deck, style, c)
        return {"prefer": "prefer", "lean yes": "allow", "avoid": "avoid"}.get(label)
    for k in ("prefer", "allow", "avoid"):
        if card in (L.get(k) or []):
            return k
    return None


def card(deck, cid):
    return next((c for c in deck.get("cards") or [] if c["id"] == cid), {"id": cid, "zh": cid, "en": cid})


def tried(deck, style, cid):
    return ((card(deck, cid).get("styles") or {}).get(style) or "untested") in ("tried", "proven")


def feelings_of(emotion, intent=None):
    """Every feeling a shot has, from the script (shots.yaml `emotion`: a text, or one line per character) and from
    Grace's own note in Studio (`intent`). Data stays per character; this only reads it. -> [(who or None, text)]"""
    out = []
    if isinstance(emotion, dict):
        for k, v in emotion.items():
            t = " ".join(str(v or "").split())
            if t:
                out.append((str(k), t))
    elif isinstance(emotion, (list, tuple)):
        for v in emotion:
            out += feelings_of(v)
    else:
        for part in str(emotion or "").split(";"):
            part = " ".join(part.split())
            if not part:
                continue
            m = re.match(r"^([\w\u4e00-\u9fff ]{1,24}):\s*(.+)$", part)
            out.append((m.group(1).strip(), m.group(2).strip()) if m else (None, part))
    note = " ".join(str(intent or "").split())
    if note:
        out.append((None, note))
    return out


def _bucket_text(text):
    w = _words(text)
    if any(k in w for k in PEAK):
        return "peak"
    if IMPACT.search(w):
        return "impact"
    if any(k in w for k in AWE):
        return "awe"
    if any(k in w for k in LIFT):
        return "lift"
    if any(k in w for k in QUIET):
        return "quiet"
    return "steady"


OPPOSED = (frozenset(("peak", "quiet")), frozenset(("impact", "quiet")))


def read_feeling(emotion, intent=None):
    """All of a shot's feelings read together. buckets: the set; bucket: what the planner uses (precedence peak, awe, lift,
    quiet, steady; `steady` = no feeling-based move, also while the feelings conflict); conflict: two feelings that pull
    toward opposite moves (not merely two characters feeling differently); text: what the card shows."""
    items = feelings_of(emotion, intent)
    per = [(w, t, _bucket_text(t)) for w, t in items]
    bs = {b for _, _, b in per}
    conflict = any(pair <= bs for pair in OPPOSED)
    primary = "steady"
    for b in ("peak", "impact", "awe", "lift", "quiet"):
        if b in bs:
            primary = b
            break
    return {"items": per, "buckets": bs, "bucket": "steady" if conflict else primary, "conflict": conflict,
            "text": "; ".join((f"{w}: {t}" if w else t) for w, t, _ in per)}


def bucket(emotion):
    return read_feeling(emotion)["bucket"]


def t_mmss(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


ENERGY_FEEL = ("impact", "hype", "energy", "speed", "thrill", "tension", "a jolt", "urgency")


def _move(deck, style, cid, why, by, direction_energy=False):
    """A move with its reason. by: style (the style leans to it), rule (the planner's rules ask for it, e.g. transitions
    that connect images), direction (the style is unsure and Grace's direction lets it in), signature, exploration."""
    c = card(deck, cid)
    from techniques import style_score

    lab, _ = style_score(deck, style, c)
    if by == "style" and lab == "unsure":
        energetic = any(any(k in f for k in ENERGY_FEEL) for f in (c.get("feeling") or []))
        by = "direction" if (direction_energy and energetic and c.get("kind") != "transition" and not why.startswith("same place")) else "rule"
    return {"card": cid, "zh": c.get("zh"), "en": c.get("en"), "label": lab, "by": by, "why": why,
            "tried": tried(deck, style, cid)}


LEAD_SLACK = 0.25  # a still stretch measured from 0.1 s is still the clip's frozen opening (Dec 7, 罗真与杨也: G01 kept 2.4 s of it)


def _loud(path, lo, hi, floor=-38.0):
    """True when the clip has speech-level sound in lo..hi, so a frozen picture there is a held line, not dead air."""
    import re
    import subprocess
    if not path or not os.path.isfile(path):
        return False
    try:
        r = subprocess.run(["ffmpeg", "-v", "info", "-ss", str(lo), "-t", str(max(hi - lo, 0.1)), "-i", path, "-vn",
                            "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return False
    m = re.search(r"mean_volume:\s*(-?[\d.]+) dB", r.stderr)
    return bool(m) and float(m.group(1)) > floor


def _moving_starts(windows, dead):
    out = []
    for start, end in windows:
        for lo, hi in sorted(dead):
            if lo - LEAD_SLACK <= start < hi:
                start = hi
        if end - start > 0.2:
            out.append((start, end))
    return out


def pick_pieces(windows, need, peak=None, clip_len=None, *, motion=(), dead=()):
    """Fill a shot at normal speed, favoring the strongest clean movement."""
    windows = _moving_starts(windows, dead)
    if not windows:
        return None, 0.0
    fit = [w for w in windows if w[1] - w[0] >= need]
    if fit:
        if motion:
            starts = set()
            for lo, hi in fit:
                last = hi - need
                starts.update((lo, last))
                starts.update(t for row in motion for t in (row["t"], row["t"] - need) if lo <= t <= last)
                starts.update(b for _, b in dead if lo <= b <= last)
            allowed = [t for t in starts if not any(lo <= t < hi for lo, hi in dead)]
            if allowed:
                a = max(allowed, key=lambda t: (sum(row["change"] for row in motion if t <= row["t"] <= t + need),
                                                -abs(t + need / 2 - peak) if peak is not None else 0, -t))
                return [[round(a, 3), round(a + need, 3), 1.0]], need
        w = min(fit, key=lambda w: (0 if (peak is not None and w[0] <= peak <= w[1]) else 1, -(w[1] - w[0])))
        c = peak if (peak is not None and w[0] <= peak <= w[1]) else (w[0] + w[1]) / 2
        a = min(max(w[0], c - need * 0.45), w[1] - need)
        if any(lo <= a < hi for lo, hi in dead):
            a = next((hi for lo, hi in sorted(dead) if lo <= a < hi <= w[1] - need), w[0])
        return [[round(a, 3), round(a + need, 3), 1.0]], need
    out, got = [], 0.0
    for w in windows:
        take = min(w[1] - w[0], need - got)
        if take <= 0.2:
            break
        out.append([round(w[0], 3), round(w[0] + take, 3), 1.0])
        got += take
    return out, got


CALM_DIR = ("quiet", "slow", "calm", "gentle", "still", "breathe", "安静", "安靜", "放慢", "慢节奏", "慢節奏",
            "节奏慢", "節奏慢", "慢一点", "慢一點", "留白", "缓慢", "緩慢")
DISSOLVES = ("ink_bleed", "shape_dissolve", "light_leak")
SNAP_TOL = 0.15


def planned_len(s):
    t = s.get("time")
    if isinstance(t, (list, tuple)) and len(t) == 2:
        try:
            v = float(t[1]) - float(t[0])
            if v > 0:
                return v
        except (TypeError, ValueError):
            pass
    try:
        v = float(s.get("seconds") or 0)
        return v if v > 0 else None
    except (TypeError, ValueError):
        return None


def allowed(deck, style, cid):
    """The one gate every move and join passes: the style's avoid list (kb/craft/techniques.yaml style_leans) is the only list."""
    return lean(deck, style, cid) != "avoid"


def _impact_speed(pieces, windows, still):
    """Replace time saved in a still stretch with more clean source in the same take."""
    if len(pieces) != 1 or not still:
        return pieces
    start, end, speed = pieces[0]
    if speed != 1:
        return pieces
    limit = next((hi for lo, hi in windows if lo - .001 <= start and end <= hi + .001), end)
    spans, cursor = [], start
    for lo, hi in still:
        left, right = max(cursor, lo), min(hi, limit)
        if right <= left:
            continue
        if left > cursor:
            spans.append((cursor, left, 1))
        spans.append((left, right, round(min(1.7, 1.4 + .1 * max(hi - lo - 1, 0)), 2)))
        cursor = right
    spans.append((cursor, limit, 1))
    needed, retimed = end - start, []
    for lo, hi, rate in spans:
        used = min(hi - lo, needed * rate)
        if used > .000001:
            retimed.append([lo, round(lo + used, 6), rate])
            needed -= used / rate
        if needed <= .000001:
            return retimed if any(rate > 1 for _, _, rate in retimed) else pieces
    return pieces


def _apply_impact(segment, shot, material, deck, style, notes, fps=30):
    """Place measured source hits on the cut and reserve held frames inside the shot."""
    skip = [move for move in HIT_MOVES if not allowed(deck, style, move)]
    if skip:
        names = ", ".join(card(deck, move)["en"] for move in skip)
        notes.append(f"{shot['shot']} 震撼: {names} omitted for {STYLE_WORDS.get(style, style)}.")
    if segment.get("freeze"):
        return
    pieces = segment["pieces"]
    if allowed(deck, style, "speed_ramp"):
        trimmed = _impact_speed(pieces, material["windows"], material["dead"])
        if trimmed is not pieces:
            pieces = shot["pieces"] = segment["pieces"] = trimmed
            segment["moves"].append("speed_ramp")
            shot["moves"].append(dict(_move(deck, style, "speed_ramp", "Shortens a measured still stretch.", "rule"),
                                      recipe="impact"))
            saved = sum((end - start) * (1 - 1 / rate) for start, end, rate in pieces)
            notes.append(f"{shot['shot']} 震撼: replaced {saved:.2f} s of still picture with more clean footage.")
    if len(skip) == len(HIT_MOVES):
        return
    events, cursor = {}, 0.0
    for start, end, speed in pieces:
        for hit in material["hits"]:
            if start <= hit["t"] < end:
                frame = round((cursor + (hit["t"] - start) / speed) * fps)
                if frame > 0:
                    events[frame] = max(events.get(frame, 0), hit["strength"])
        cursor += (end - start) / speed
    retained, reserve = [], 0
    for frame, strength in sorted(events.items()):
        extra = strength - 1 if "hit_stop" not in skip else 0
        if frame + reserve + extra >= round(cursor * fps):
            break
        retained.append((frame, strength))
        reserve += extra
    if not retained:
        notes.append(f"{shot['shot']} 震撼: no measured hits within the selected footage.")
        return
    tail = pieces[-1]
    if (tail[1] - tail[0]) / tail[2] <= reserve / fps:
        notes.append(f"{shot['shot']} 震撼: the last source piece is too short to reserve the held frames.")
        return
    if reserve:
        tail[1] = round(tail[1] - reserve * tail[2] / fps, 6)
    segment["hits"] = [{"at": round(frame / fps, 6), "strength": strength} for frame, strength in retained]
    if skip:
        segment["skip_hit_effects"] = skip
    for move in HIT_MOVES:
        if move not in skip and move not in segment["moves"] and (move != "hit_stop" or reserve):
            segment["moves"].append(move)
            shot["moves"].append(dict(_move(deck, style, move, "Timed to a measured impact.", "rule"),
                                      recipe="impact"))
    times = ", ".join(f"{frame / fps:.2f}" for frame, _ in retained)
    notes.append(f"{shot['shot']} 震撼: measured hits at {times} s within the shot.")


def direction_read(direction):
    d = _words(direction)
    contrast = bool(re.search(r"(故友|旧友|舊友|老朋友).*(立场不同|立場不同|立场对立|立場對立|站在不同)", d))
    # Take explicit pace cues independently of the story note. A simple negative cancels the next cue.
    pace = re.sub(r"(?:不要|别太|別太|别|別|不宜)(?:太|那么|那麼)?[^，。！？,;]*", "", d)
    short_cues = re.split(r"[\s，。！？、,;.!?]+", pace)
    energy = any(k in pace for k in ENERGY_DIR) or "快" in short_cues
    calm = (any(k in pace for k in CALM_DIR) or "慢" in short_cues) and not energy
    impact = bool(IMPACT.search(pace)) and not calm
    hook = any(k in d for k in HOOK_DIR)
    q = " ".join(str(direction or "").split())
    if not d:
        echo = "No direction set: the style's defaults apply."
    elif impact:
        echo = f'Your direction: "{q}", so measured impacts get the 震撼 effects the style allows.'
    elif energy:
        echo = f'Your direction: "{q}", so cuts stay tight and hits come in where the style allows them.'
    elif calm:
        echo = f'Your direction: "{q}", so joins are soft dissolves, there is no flash, punch or burst, and the signature stays off the first shot.'
    elif hook:
        echo = f'Your direction: "{q}", so the opening is planned as a hook.'
    elif contrast:
        echo = f'Your direction: "{q}". I read this as old friends on opposing sides. The pace follows the shot plan.'
    else:
        echo = f'I did not recognise a direction word in "{q}"; the style\'s defaults apply.'
    if contrast and (energy or calm or hook or impact):
        echo += " I also read them as old friends on opposing sides."
    return {"energy": energy, "calm": calm, "hook": hook, "impact": impact, "echo": echo}


def draft(pid, title, story, shots, material, measures, flaws, song, direction, deck, style, edit_log=(), target_s=None, music=None, fps=30):
    """shots: [{id, time, beat, emotion, scene, status}] in story order; material: [{clip, shot, duration}] in story order.
    music: True only when project.yaml format says music_video (autoedit passes it); None = decided by whether a song with beats is given.
    Modes: "music" (planned times fit the song: cuts follow the plan and snap to beats), "seconds" (no beat grid: the plan's
    times are the baseline), "legacy" (an old music video whose planned times do not match its song: today's beat allocation)."""
    dr = direction_read(direction)
    energy, calm, hook = dr["energy"], dr["calm"], dr["hook"]
    impact_direction = dr["impact"]
    sh = {s["id"]: s for s in shots}
    has_beats = bool(song and song.get("beats"))
    if music is None:
        music = has_beats
    live = [s for s in shots if s.get("status") != "cut"]
    plans = [planned_len(s) for s in live]
    notes, gaps, offers, review = [], [], [], []
    mode_note = None
    if music and has_beats:
        sec = float(song.get("duration") or song["beats"][-1])
        total = sum(p for p in plans if p)
        if plans and all(plans) and abs(total - sec) <= 1.0:
            mode = "music"
        else:
            mode = "legacy"
            mode_note = (f"Your shot times add up to {total:g} s and the song section is {sec:g} s, so the planner keeps its own beat "
                         f"allocation. Re-time the shots to the song to plan on your times.")
    else:
        mode = "seconds"
        if music:
            mode_note = "There is no song file with beats, so cuts follow your planned shot times and nothing snaps to a beat. Add the song file to snap cuts to its beats."
    if mode_note:
        notes.append(mode_note)
    if direction and not (energy or calm or hook or impact_direction):
        notes.append(dr["echo"])
    if mode == "seconds":
        beats, loud, song_end, period = [], None, None, 0.5
    else:
        beats = [float(b) for b in song["beats"]]
        loud = song.get("loudest") or [0, 0]
        song_end = float(song.get("duration") or beats[-1])
        period = (beats[-1] - beats[0]) / max(len(beats) - 1, 1)
    tol = min(SNAP_TOL, 0.25 * period)
    items = []
    for m in material:
        s = sh.get(m["shot"]) or {}
        ms = (measures.get("clips") or {}).get(os.path.basename(m["clip"])) or {}
        fl = [f for f in flaws if f["clip"] == os.path.basename(m["clip"])]
        from edit_repair import clean_windows
        win = clean_windows(float(m.get("duration") or ms.get("duration") or 5), fl)
        dead = [x for x in (ms.get("dead") or []) if not (x[0] <= LEAD_SLACK and _loud(m.get("path") or m.get("clip"), x[0], x[1]))]
        win = _moving_starts(win, dead)
        if not win:
            gaps.append(f"{m['shot']} has no usable start outside the measured still stretches")
            continue
        pk = [p["t"] for p in (ms.get("peaks") or []) if any(w[0] <= p["t"] <= w[1] for w in win)]
        fe = read_feeling(s.get("emotion"), s.get("intent"))
        items.append({"clip": os.path.basename(m["clip"]), "shot": m["shot"], "scene": s.get("scene"), "beat": s.get("beat") or "",
                      "emotion": fe["text"], "feel": fe, "bucket": fe["bucket"], "windows": win,
                      "clean": round(sum(w[1] - w[0] for w in win), 2), "peak": pk[0] if pk else None,
                      "energy": ms.get("median_change") or 0, "motion": ms.get("rows") or [], "dead": dead,
                      "flaws": fl, "planned": planned_len(s), "hits": ms.get("hits") or []})
    if not items:
        return {"status": "empty", "msg": "No kept clips yet: keep a clip on the Shots tab, or drop one in the inbox."}
    seen_conf = set()
    for it in items:
        if it["feel"]["conflict"] and it["shot"] not in seen_conf:
            seen_conf.add(it["shot"])
            who = " and ".join((f"{w}: {t}" if w else t) for w, t, b in it["feel"]["items"] if b in ("peak", "impact", "quiet"))
            review.append({"kind": "feelings", "shot": it["shot"],
                           "text": f"{it['shot']}: the feelings pull in opposite directions ({who}). The plan uses a neutral move for it for now. Open the shot and keep the feeling that should lead."})
    story_peak = [i for i, it in enumerate(items) if sh.get(it["shot"], {}).get("story_peak") is True]
    pk_i = [i for i, it in enumerate(items) if it["bucket"] == "peak"]
    ci = (story_peak or pk_i or [max(range(len(items)), key=lambda i: (i >= len(items) / 3, items[i]["energy"]))])[0]
    pre, post = items[:ci], items[ci + 1:]
    fw = {"quiet": 1.25 if not energy else 1.05, "lift": 1.0, "awe": 1.0, "steady": 0.9, "peak": 1.0, "impact": 1.0}
    kc = 0

    def allocate(group, total, start_k):
        if not group:
            return []
        if total < 2 * len(group):
            while group and total < 2 * len(group):
                weakest = min(group, key=lambda it: (it["clean"] * fw[it["bucket"]]))
                notes.append(f"{weakest['shot']} left out: not enough song before the peak for it")
                group = [g for g in group if g is not weakest]
        if not group:
            return []
        cap = [max(2, min(12, int(it["clean"] / period))) for it in group]
        mean_motion = sum(it["energy"] for it in group) / len(group)
        w = [(it["planned"] or min(it["clean"], 6.0)) * fw[it["bucket"]]
             * (0.75 + min(2.5, it["energy"] / mean_motion) / 2 if mean_motion else 1)
             for it in group]
        n = [max(2, min(cap[i], int(round(total * w[i] / sum(w))))) for i in range(len(group))]
        while sum(n) < total and any(n[i] < cap[i] for i in range(len(group))):
            i = max((i for i in range(len(group)) if n[i] < cap[i]), key=lambda i: w[i] / n[i])
            n[i] += 1
        while sum(n) > total:
            i = max((i for i in range(len(group)) if n[i] > 2), key=lambda i: n[i] / w[i])
            n[i] -= 1
        if sum(n) < total:
            gaps.append(f"not enough clean picture to fill {total - sum(n)} beats before the peak at normal speed")
        out, k = [], start_k
        for it, b in zip(group, n):
            out.append((it, k, b))
            k += b
        return out

    plan_shots = []
    if hook:
        notes.append("Your direction asks for a hook: the opening hits come from the auto-cut (Phase 3); this plan opens on the story.")
    if mode == "legacy":
        kc = min(range(len(beats)), key=lambda k: abs(beats[k] - loud[0]))
        kc = max(kc, 2 * ci) if ci else kc
        plan_shots += allocate(pre, kc, 0) if pre else []
        if pre and plan_shots:
            kc = plan_shots[-1][1] + plan_shots[-1][2]
        kend = min(range(len(beats)), key=lambda k: abs(beats[k] - loud[1]))
        xb_last = 2 if post else 0
        nb_c = max(2, min(12, kend - kc - xb_last if post else len(beats) - 1 - kc, int(items[ci]["clean"] / period)))
        plan_shots.append((items[ci], kc, nb_c))
        k = kc + nb_c
        tail_beats = len(beats) - 1 - k
        if post:
            plan_shots += allocate(post, max(2 * len(post), tail_beats), k + xb_last)
    else:
        plan_shots = [(it, None, None) for it in items]
    count = {}
    for it in items:
        count[it["shot"]] = count.get(it["shot"], 0) + 1
    # signature: calm keeps it to a freeze (or none) and never on the first shot
    sig_id = None
    sig_pool = ("time_freeze",) if calm else ("step_print", "time_freeze")
    sig_cands = [c for c in sig_pool if allowed(deck, style, c)]
    last_sig = next((r.get("signature") for r in reversed(list(edit_log)) if r.get("project") != pid and r.get("style") == style), None)
    for c in sig_cands:
        if not last_sig or card(deck, c)["zh"] not in str(last_sig) and card(deck, c)["en"].lower() not in str(last_sig).lower():
            sig_id = c
            break
    sig_id = sig_id or (sig_cands[0] if sig_cands else None)
    sig_i = None
    if sig_id:
        cands = [i for i, (it, _, _) in enumerate(plan_shots) if it is not items[ci] and it["bucket"] in ("lift", "awe", "steady") and not (calm and i == 0)]
        sig_i = max(cands, key=lambda i: plan_shots[i][0]["energy"]) if cands else None
    explore = None
    n_ink = 0
    shots_out, segs = [], []
    cursor, prev_L = 0.0, None
    nearest = (lambda t: min(range(len(beats)), key=lambda k: abs(beats[k] - t))) if beats else None

    def pick(cands):
        learned_rank = {"prefer": -2, "lean yes": -1, "unsure": 0, "lean no": 1, "avoid": 2}
        from techniques import style_score

        def learned_priority(candidate):
            move = card(deck, candidate[0])
            if any(row.get("style") == style for row in move.get("evidence") or []):
                return learned_rank[style_score(deck, style, move)[0]]
            return 0

        for cid, why, by in sorted(cands, key=learned_priority):
            if allowed(deck, style, cid):
                return _move(deck, style, cid, why, by, energy)
        return None

    for i, (it, k0, nb) in enumerate(plan_shots):
        prev = plan_shots[i - 1][0] if i else None
        moves, tr, xb = [], None, 0
        if prev is not None:
            same = prev["scene"] and prev["scene"] == it["scene"]
            sim = next((x["similarity"] for x in (measures.get("matches") or []) if x["out_of"] == prev["clip"] and x["into"] == it["clip"]), 0)
            if it is items[ci]:
                if calm:
                    tr = pick([("shape_dissolve", "calm: the peak comes in on a slow dissolve, no flash", "style"), ("cut_on_action", "the peak comes in on the cut, on the movement", "style")])
                    xb = 2 if tr and tr["card"] in DISSOLVES else 0
                else:
                    tr = pick([("white_flash", "enters the peak section: the one white flash, on the landing beat", "style"),
                               ("cut_on_action", "the peak comes in on the cut, on the movement", "style")])
                    if not allowed(deck, style, "white_flash"):
                        notes.append(f"闪白 white flash is a no for {STYLE_WORDS.get(style, style)}, so the peak comes in on the cut"
                                     + ("; the burst inside the shot stays." if energy and allowed(deck, style, "zoom_blur_burst") else "."))
            elif i == len(plan_shots) - 1 and post and it in post:
                c = "light_leak"
                tr = pick([(c, "the arrival: light carries the ride into the last place, over 2 beats", "exploration" if not tried(deck, style, c) else "style"),
                           ("shape_dissolve", "the arrival: the last place dissolves in", "style"), ("cut_on_action", "the arrival: cut on the movement", "style")])
                xb = 2 if tr and tr["card"] in DISSOLVES else 0
                if tr and tr["card"] == c and not tried(deck, style, c) and not explore:
                    explore = {"card": c, "zh": card(deck, c)["zh"], "en": card(deck, c)["en"], "shot": it["shot"], "why": "never tried in " + STYLE_WORDS.get(style, style or "") + "; it fits the arrival"}
            elif same and sim >= 0.9:
                tr = pick([("match_cut", f"same place, the last frame meets the next first frame ({int(sim * 100)}% alike): a straight cut on the beat", "style")])
            elif not same:
                if lean(deck, style, "ink_bleed") == "prefer" and n_ink < 2:
                    tr = pick([("ink_bleed", "a change of place: the next place shows through spreading ink, over 2 beats, starting on a beat", "style")])
                    n_ink += 1
                if tr is None:
                    tr = pick([("shape_dissolve", "a change of place: the shapes dissolve into each other over 2 beats, starting on a beat", "style")])
                xb = 2 if tr else 0
            elif calm:
                tr = pick([("shape_dissolve", "same place, calm: a soft dissolve instead of a hard cut", "style"), ("cut_on_action", "same place: cut on the movement", "style")])
                xb = 2 if tr and tr["card"] in DISSOLVES else 0
            else:
                tr = pick([("cut_on_action", "same place: cut on the beat, on the movement", "style")])
            if tr and tr["card"] not in DISSOLVES:
                xb = 0
        if i == sig_i:
            moves.append(_move(deck, style, sig_id, "the film's signature, once: the marked moment on her power", "signature", energy))
        b = it["bucket"]
        if it is items[ci]:
            if energy and allowed(deck, style, "zoom_blur_burst"):
                moves.append(_move(deck, style, "zoom_blur_burst", "the peak comes in: a zoom-blur burst with a punch on the landing beat", "style", energy))
            elif energy and allowed(deck, style, "punch_zoom"):
                moves.append(_move(deck, style, "punch_zoom", "exhilaration: one hit on the landing beat", "style", energy))
            elif calm and allowed(deck, style, "breathing_push"):
                moves.append(_move(deck, style, "breathing_push", "calm: the peak is held with a slow push, no hit", "style", energy))
        elif i != sig_i:
            qt = next((t for w, t, bb in it["feel"]["items"] if bb == "quiet"), None) if not it["feel"]["conflict"] else None
            if qt and allowed(deck, style, "breathing_push"):
                who = next((w for w, t, bb in it["feel"]["items"] if bb == "quiet" and t == qt), None)
                moves.append(_move(deck, style, "breathing_push", f"{(who + ': ') if who else ''}{qt}: a slow push, no hit", "style", energy))
            elif b == "awe" and lean(deck, style, "time_freeze") == "prefer" and sig_id != "time_freeze" and i == max(j for j, x in enumerate(plan_shots) if x[0]["bucket"] == "awe"):
                moves.append(_move(deck, style, "time_freeze", "awe held, then released: a short freeze before the release, on a beat", "style", energy))
        cids = [m["card"] for m in moves] + ([tr["card"]] if tr else [])
        reps = [f for f in it["flaws"] if f.get("confirmed")]
        fz_dur = (round(period, 3) if "time_freeze" in cids else 0.0)
        shortened = None
        if mode == "legacy":
            land = (beats[k0] if k0 < len(beats) else song_end) if i else 0.0
            nxt_k = plan_shots[i + 1][1] if i + 1 < len(plan_shots) else None
            end = beats[nxt_k] if nxt_k is not None and nxt_k < len(beats) else song_end
            x = (beats[k0] - beats[k0 - xb] if xb and k0 - xb >= 0 else 0)
            start = land - x
            need = end - start
            pcs, got = pick_pieces(it["windows"], max(0.2, need - fz_dur), it["peak"], motion=it["motion"], dead=it["dead"])
            got += fz_dur
            if pcs is None or got < need - 0.05:
                gaps.append(f"{it['shot']}: {need:.1f} s needed at normal speed, {got:.1f} s of clean picture")
            nbeats = nb
            D = need
        else:
            P = (it["planned"] / count[it["shot"]]) if it["planned"] else it["clean"]
            if not it["planned"] and not any(n.startswith(f"{it['shot']} has no planned time") for n in notes):
                notes.append(f"{it['shot']} has no planned time in the script, so its footage length ({it['clean']:.1f} s) is used.")
            tent = cursor + P
            if mode == "music":
                kk = nearest(tent)
                if abs(beats[kk] - tent) <= tol:
                    end = beats[kk]
                else:
                    end = tent
                    if i < len(plan_shots) - 1:
                        notes.append(f"The cut after {it['shot']} is {abs(beats[kk] - tent):.1f} s off the beat; the plan's time is kept.")
            else:
                end = tent
            L = end - cursor
            if i == 0 or not tr or tr["card"] not in DISSOLVES:
                x = 0.0
            elif mode == "music":
                kl = nearest(cursor)
                nbx = (4 if calm else 2)
                x = beats[kl] - beats[max(kl - nbx, 0)]
            else:
                x = 1.5 if calm else 0.8
            if x:
                x = round(min(x, 0.45 * L, 0.45 * (prev_L or L)), 3)
            D = L + x
            pcs, got = pick_pieces(it["windows"], D - fz_dur, it["peak"], motion=it["motion"], dead=it["dead"])
            if pcs is None or got < D - fz_dur - 0.05:
                Lnew = max((got or 0.0) + fz_dur - x, 0.2)
                if mode == "music":
                    bb = [t for t in beats if t <= cursor + Lnew + 1e-6 and t > cursor + 0.3]
                    if bb:
                        Lnew = bb[-1] - cursor
                shortened = (L, Lnew)
                L = Lnew
                D = L + x
                pcs, got = pick_pieces(it["windows"], max(D - fz_dur, 0.2), it["peak"], motion=it["motion"], dead=it["dead"])
                lab = it["shot"]
                if x:
                    notes.append(f"{lab} has {it['clean']:.1f} s of picture, the plan wanted {shortened[0]:.1f} s plus {x:.1f} s under the dissolve, so it is shortened to {L:.1f} s. Make a longer {it['shot']} to restore it.")
                else:
                    notes.append(f"{lab} has {it['clean']:.1f} s of picture, the plan wanted {shortened[0]:.1f} s, so it is shortened. Make a longer {it['shot']} to restore it.")
            elif it["clean"] - (D - fz_dur) > 0.5:
                sp = it["clean"] - (D - fz_dur)
                offers.append({"shot": it["shot"], "spare": round(sp, 1),
                               "text": f"{it['shot']} has {sp:.1f} s more clean picture than planned. Use Change to ask for the extra time."})
            land, end, start, need = cursor, cursor + L, cursor - x, D
            nbeats = round(L / period) if mode == "music" and period else None
            cursor += L
            prev_L = L
        many = count[it["shot"]] > 1
        vm = re.match(r"[A-Za-z]{1,4}\d{1,3}[a-z]?_(v\d+)", it["clip"])
        shots_out.append({"shot": it["shot"], "label": it["shot"] + (f" {vm.group(1)}" if many and vm else ""), "clip": it["clip"], "words": it["beat"], "feeling": it["emotion"], "bucket": b,
                          "start": round(start, 3), "land": round(land, 3), "end": round(end, 3), "land_beat": k0, "beats": nbeats,
                          "length": round(end - land, 3),
                          "pieces": pcs, "transition_in": tr, "transition_beats": xb if mode == "legacy" else (1 if x else 0), "moves": moves,
                          "repairs": [{"flaw": f["flaw"], "words": f["words"], "window": f["window"], "fix": f["fix"], "found_by": f["found_by"]} for f in reps],
                          "peak": it is items[ci]})
        seg = {"clip": it["clip"], "shot": it["shot"], "pieces": pcs or [[0.0, 1.0, 1.0]], "note": it["beat"][:80]}
        if mode == "legacy":
            if i:
                seg["land"] = k0
            if xb:
                seg["xfade_beats"] = xb
                seg["xfade_type"] = "fade"
        else:
            if i:
                seg["land_t"] = round(land, 3)
            if x:
                seg["xfade_in"] = x
                seg["xfade_type"] = "fade"
        if "breathing_push" in cids:
            seg["zoom"] = [1.0, 1.06 if (calm and it is items[ci]) else 1.04]
        if "punch_zoom" in cids or "zoom_blur_burst" in cids:
            seg["punch"] = {"at": 0.0, "amount": 0.1, "tau": 0.2}
        if "zoom_blur_burst" in cids:
            seg["burst"] = {"at": 0.0, "tau": 0.3}
        if "ink_bleed" in cids:
            seg["xfade_type"] = "ink"
        if "white_flash" in cids:
            seg["flash_in"] = 0.12
        if "light_leak" in cids:
            seg["light_wipe_in"] = 0.8
        if "step_print" in cids:
            seg["step_print"] = {"at": round(min(max(0.2, need * 0.55), need - 0.8), 2), "dur": round(1.5 * period, 2), "fps": 8, "smear": 6}
        if "time_freeze" in cids:
            seg["freeze"] = {"at": round(need * 0.6, 2), "dur": round(period, 3)}
        if reps:
            seg["repair"] = "; ".join(f"{f['flaw']}: {f['words']}" for f in reps)
        seg["moves"] = cids
        if pcs and not it["feel"]["conflict"] and (b == "impact" or (impact_direction and b != "quiet")):
            _apply_impact(seg, shots_out[-1], it, deck, style, notes, fps)
        segs.append(seg)
    sections = []
    for s in shots_out:
        it = next(x for x in items if x["clip"] == s["clip"])
        if sections and sections[-1]["scene"] == it["scene"] and not s["peak"] and not sections[-1]["peak"]:
            sections[-1]["shots"].append(s)
            sections[-1]["end"] = s["end"]
        else:
            sections.append({"scene": it["scene"], "name": s["words"].split("(")[0].strip()[:60], "feeling": s["feeling"], "start": s["start"],
                             "end": s["end"], "shots": [s], "peak": s["peak"]})
    for s in shots:
        if s.get("status") != "cut" and s["id"] not in {m["shot"] for m in material}:
            gaps.append(f"{s['id']} ({s.get('beat') or ''}) has no clip")
    for f in flaws:
        if f.get("fix") == "regenerate":
            gaps.append(f"regenerate {f['shot']}: {f['words']}")
    if mode == "legacy":
        length = round(song_end, 1)
        picture_end = song_end
        if target_s and abs(float(target_s) - length) > 5:
            notes.append(f"The song section is {length:g} s; project.yaml's target is {target_s} s. The cut follows the song.")
    else:
        picture_end = round(cursor, 3)
        length = round(cursor, 2)
    opening = shots_out[0]
    pi = [s["peak"] for s in shots_out].index(True)
    mode_line = {"music": "Music video: cuts follow your plan and snap to the song's beats.",
                 "legacy": "Music video, old shot times: the planner keeps its own beat allocation (see the note below).",
                 "seconds": "No beat grid: shots follow their planned length."}[mode]
    plan = {
        "status": "draft", "made": datetime.datetime.now().isoformat(timespec="minutes"), "approved": None, "changes": [],
        "project": pid, "fps": int(fps), "title": title, "story": story, "direction": direction or "", "style": style, "style_words": STYLE_WORDS.get(style, style or ""),
        "mode": mode, "mode_line": mode_line, "direction_echo": dr["echo"], "review": review, "offers": offers,
        "song": None if mode == "seconds" else {"file": song.get("file"), "tempo": song.get("tempo"), "beats": len(beats), "duration": song_end, "loudest": loud},
        "song_length": (round(song_end, 1) if mode == "music" and abs(song_end - picture_end) > 0.5 else None),
        "placeholder": False, "hook": False,
        "opening": f"Opens on the story: {opening['shot']}, {opening['words']}" + ("" if hook else " (no hook; your direction does not ask for one)"),
        "peak": {"shot": items[ci]["shot"], "words": items[ci]["beat"], "start": shots_out[pi]["land"], "end": shots_out[pi]["end"], "loudest": loud},
        "sections": sections, "signature": None, "exploration": explore,
        "repairs": [dict(r, shot=s["shot"], label=s.get("label") or s["shot"]) for s in shots_out for r in s["repairs"]], "gaps": gaps, "notes": notes, "length": length,
        "draft_edit": {"base": "montage", "source": {"kind": "plan", "style": style}, "size": [1080, 1920], "fps": int(fps),
                       "grade": {"contrast": 1.05, "saturation": 1.0, "grain": 4}, "fade_out_s": 1.0, "end_t": picture_end, "segments": segs},
    }
    if mode != "seconds":
        plan["draft_edit"]["song"] = {"beats": beats, "duration": song_end}
    lk = LOOK_BY_STYLE.get(style)
    if lk and lean(deck, style, "one_look_grade") == "prefer":
        plan["look"] = {"name": lk[0], "words": lk[1], "zh": card(deck, "one_look_grade").get("zh"), "en": card(deck, "one_look_grade").get("en"), "why": lk[2]}
        plan["draft_edit"]["grade"]["look"] = lk[0]
    if any(seg.get("hits") for seg in segs) and allowed(deck, style, "film_grain"):
        plan["draft_edit"]["grade"].update(look="film_hard", grain=9)
        plan["look"] = {"name": "film_hard", "words": "Hard film contrast and grain",
                        "zh": card(deck, "film_grain")["zh"], "en": card(deck, "film_grain")["en"],
                        "why": "The 震撼 recipe calls for a high-contrast film look."}
    if sig_i is not None:
        s = shots_out[sig_i]
        plan["signature"] = {"card": sig_id, "zh": card(deck, sig_id)["zh"], "en": card(deck, sig_id)["en"], "shot": s["shot"], "words": s["words"],
                             "why": "one marked moment per film" + (f"; the last film's signature was {last_sig}" if last_sig else "")}
    return plan


def render_md(plan):
    """plan.json as the edit-plan page (editing.md section 0), plain words."""
    L = [f"# Edit plan: {plan['title']} (auto-edit draft, {plan['made'].replace('T', ' ')})", "",
         "Drafted by Studio's planner (docs/specs/auto-edit-2026-11-29). Grace approves the last line.", "",
         "## 1. Story", plan.get("story") or "", "",
         "## 2. Direction, style, song",
         (f"- {plan['direction_echo']}" if plan.get("direction_echo") else (f"- Your direction: \"{plan['direction']}\"" if plan.get("direction") else "- No project direction yet.")),
         *([f"- {plan['mode_line']}"] if plan.get("mode_line") else []),
         f"- About {plan['length']:g} s of picture" + (f" (the song is {plan['song_length']:g} s)." if plan.get("song_length") else "."),
         f"- Style: {plan['style_words']}",
         *([f"- Frame rate: {plan['fps']} fps ({plan['fps_why']})."] if plan.get("fps_why") and plan.get("fps") != 30 else []),
         (f"- Song: {plan['song']['file']}, {plan['song']['tempo']:g} bpm, {plan['song']['duration']:g} s; loudest {plan['song']['loudest'][0]:g} to {plan['song']['loudest'][1]:g} s"
          if plan.get("song") else "- Song: none."),
         f"- {plan['opening']}",
         f"- The peak: {plan['peak']['shot']} ({plan['peak']['words']}) from {plan['peak']['start']:.1f} to {plan['peak']['end']:.1f} s" + (", on the loudest stretch." if plan['peak'].get('loudest') else "."), "",
         "## 3. Sections", "", "| Section | Time | Feeling | Shots, beats | Moves and why |", "|---|---|---|---|---|"]
    for sec in plan["sections"]:
        mv = []
        for s in sec["shots"]:
            for m in ([s["transition_in"]] if s.get("transition_in") else []) + s["moves"]:
                tag = {"direction": " (your direction)", "signature": " (signature)", "exploration": " (trying something new)"}.get(m["by"], "")
                mv.append(f"{m['zh']} {m['en']}{tag}: {m['why']} [{m['label']}]")
        L.append(f"| {sec['name']} | {sec['start']:.1f} to {sec['end']:.1f} s | {sec['feeling']} | "
                 + ", ".join((f"{s['shot']} {s['beats']} beats" if s.get("beats") else f"{s['shot']} {s['end'] - s['land']:.1f} s") for s in sec["shots"]) + " | " + "<br>".join(mv) + " |")
    L += ["", "## 4. Signature and exploration"]
    if plan.get("signature"):
        g = plan["signature"]
        L.append(f"- Signature: {g['zh']} {g['en']} on {g['shot']} ({g['why']}).")
    if plan.get("exploration"):
        x = plan["exploration"]
        L.append(f"- Trying something new: {x['zh']} {x['en']} into {x['shot']} ({x['why']}).")
    if plan.get("look"):
        L.append(f"- One look: {plan['look']['zh']} {plan['look']['en']}, {plan['look']['words']} ({plan['look']['why']}).")
    L += ["", "## 5. Repairs (before any style move)"]
    from edit_repair import plain
    for r in plan["repairs"] or []:
        L.append(f"- {r['shot']}: {plain(r['flaw'] + ': ' + r['words'])} Fix: {r['fix']}" + (f" ({r['window'][0]:g} to {r['window'][1]:g} s left out)." if r.get("window") and r["window"][1] is not None else "."))
    if not plan["repairs"]:
        L.append("- None recorded yet; the join sheets go to the Editor in the auto-cut.")
    L += ["", "## 6. Gaps (not covered with effects)"] + [f"- {g}" for g in plan["gaps"]] + (["- None."] if not plan["gaps"] else [])
    if plan.get("notes") or plan.get("offers") or plan.get("review"):
        L += ["", "## 7. Notes"] + [f"- {n}" for n in plan.get("notes") or []] + [f"- {o['text']}" for o in plan.get("offers") or []]
        L += [f"- For your review: {r['text']}" for r in plan.get("review") or []]
    for c in plan.get("changes") or []:
        L.append(f"- Grace asked for a change ({c['date']}): \"{c['text']}\"")
    L += ["", "## Sources read"]
    for source in plan.get("sources_read") or []:
        L.append(f"- `{source}`")
    if not plan.get("sources_read"):
        L.append("- Missing. Reopen the Editor card and its required sources before approval.")
    L += ["", f"Approved by Grace: {plan['approved'] or 'not yet'}"]
    return "\n".join(L) + "\n"
