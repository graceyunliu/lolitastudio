#!/usr/bin/env python3
"""Blocking and continuity for lolitagc projects.

Reads projects/<id>/scenes.yaml (set geography: marks, props, camera setups, the line)
and the `scene`, `camera_setup`, `blocking` fields in shots.yaml. For every shot it:
  1. works out where each character lands on screen (left/center/right third, near/far, facing toward/away/left/right)
  2. writes that as a prompt line, so stills are generated with the same layout every time
  3. draws a top-down map and a camera-view layout guide (silhouettes in the frame) you can use as a reference image
  4. checks continuity against the previous shot: mark jumps, crossing the 180-degree line,
     screen-side flips, characters out of frame or behind camera, first appearance too far away

Coordinates are metres on a top-down plan: x to the east (right on the map), y to the north (up on the map).
Angles are degrees: 0 = east, 90 = north, 180 = west, 270 = south.
"""
import math, os, re
from lgc import yload
from PIL import Image, ImageDraw, ImageFont

SENSOR_W = 20.25  # mm, width of a 9:16 vertical frame cut from a 36x24 sensor (24 mm tall side * 9/16 * ~1.5 crop feel)


SENSOR_W_LANDSCAPE = 36.0  # mm, width of a 16:9 landscape frame on a full-frame sensor


def hfov(lens_mm, aspect="9:16"):
    sw = SENSOR_W_LANDSCAPE if aspect == "16:9" else SENSOR_W
    return math.degrees(2 * math.atan(sw / (2 * lens_mm)))


def load_scenes(d, aspect=None):
    """aspect: the project's active version aspect; when given it overrides scenes.yaml."""
    f = os.path.join(d, "scenes.yaml")
    if not os.path.exists(f):
        return {}
    doc = yload(f) or {}
    out = {}
    # Dec 7, 罗真与杨也: a 16:9 project whose scenes.yaml names no aspect was drawn and checked as 9:16 (layout guides,
    # the blocking check and the stills job all said "tall"). The project's own aspect_ratio is the fallback now.
    proj = None
    pf = os.path.join(d, "project.yaml")
    if os.path.exists(pf):
        try:
            proj = ((yload(pf) or {}).get("project") or {}).get("aspect_ratio")
        except Exception:
            proj = None
    for s in doc.get("scenes", []):
        if "id" not in s:
            continue
        asp = aspect or s.get("aspect", doc.get("aspect", proj or "9:16"))
        for c in (s.get("cameras") or {}).values():
            c["aspect"] = c.get("aspect_fixed") or asp  # 9:16 vertical (default) or 16:9 landscape
        out[s["id"]] = s
    return out


def pos(scene, mark):
    """mark name -> (x, y). Also accepts [x, y]."""
    if isinstance(mark, (list, tuple)):
        return float(mark[0]), float(mark[1])
    m = (scene.get("marks") or {}).get(mark)
    if m is None:
        known = ", ".join(list(scene.get("marks") or {})[:15]) or "none"
        raise KeyError(f"unknown mark '{mark}' in scene {scene['id']}; its marks: {known}")
    return float(m[0]), float(m[1])


def cam(scene, setup):
    c = (scene.get("cameras") or {}).get(setup)
    if c is None:
        raise KeyError(f"unknown camera setup '{setup}' in scene {scene['id']}")
    return c


def project(c, p):
    """Return (u, depth, bearing) for point p seen from camera c. u in [-1, 1] across the frame, <-1 or >1 = out of frame."""
    cx, cy = c["at"]; yaw = math.radians(c["facing"])
    dx, dy = p[0] - cx, p[1] - cy
    fwd = dx * math.cos(yaw) + dy * math.sin(yaw)
    right = dx * math.sin(yaw) - dy * math.cos(yaw)
    if fwd <= 0.05:
        return None, fwd, None
    half = math.tan(math.radians(hfov(c.get("lens", 35), c.get("aspect", "9:16")) / 2))
    return (right / fwd) / half, fwd, math.degrees(math.atan2(dy, dx))


def side(u):
    if u is None:
        return "behind camera"
    if u < -1 or u > 1:
        return "out of frame " + ("left" if u < -1 else "right")
    return "left third" if u < -0.33 else "right third" if u > 0.33 else "center"


def facing_words(c, char_pos, facing):
    """Describe which way the character faces relative to the camera."""
    if facing is None:
        return None
    if isinstance(facing, str):
        return facing
    cx, cy = c["at"]
    to_cam = math.degrees(math.atan2(cy - char_pos[1], cx - char_pos[0]))
    diff = (facing - to_cam + 540) % 360 - 180
    if abs(diff) < 35:
        return "facing camera"
    if abs(diff) > 145:
        return "back to camera"
    # positive diff = turned counter-clockwise from the camera direction = looks toward frame left? compute screen direction
    yaw = math.radians(c["facing"])
    fx, fy = math.cos(math.radians(facing)), math.sin(math.radians(facing))
    right = fx * math.sin(yaw) - fy * math.cos(yaw)
    lr = "frame right" if right > 0 else "frame left"
    return ("three-quarter, looking toward " if abs(diff) < 100 else "profile, looking toward ") + lr


def resolve_facing(scene, f, from_pos):
    """facing may be a number (deg), a mark name (face toward it), or a character id (resolved by caller)."""
    if f is None or isinstance(f, (int, float)):
        return f
    if isinstance(f, (list, tuple)) and len(f) == 2:
        return math.degrees(math.atan2(float(f[1]) - from_pos[1], float(f[0]) - from_pos[0]))
    if isinstance(f, str) and f in (scene.get("marks") or {}):
        tx, ty = pos(scene, f)
        return math.degrees(math.atan2(ty - from_pos[1], tx - from_pos[0]))
    return f


def set_marks(scene):
    """The room's own fixtures (door, table, sofa), drawn in the layout guide so every shot of a scene shows the same room.
    Marks named for a person's spot (..._mark, ..._wall) are not fixtures."""
    out = {}
    for name, m in (scene.get("marks") or {}).items():
        if str(name).endswith(("_mark", "_wall")) or str(name) in (scene.get("cast") or {}):
            continue
        try:
            out[name] = (float(m[0]), float(m[1]))
        except (TypeError, ValueError, IndexError):
            continue
    return out


def shot_layout(scene, shot, names):
    c = {**cam(scene, shot["camera_setup"]), "_set_marks": set_marks(scene)}
    out = []
    bl = shot.get("blocking") or {}
    # first pass: positions
    P = {}
    for ch, b in bl.items():
        P[ch] = {"start": pos(scene, b.get("start", b.get("at"))), "end": pos(scene, b.get("end", b.get("start", b.get("at"))))}
    for ch, b in bl.items():
        p = P[ch]["start"]
        f = b.get("facing")
        if isinstance(f, str) and f in P:
            q = P[f]["start"]; f = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
        f = resolve_facing(scene, f, p)
        u, depth, _ = project(c, p)
        u2, depth2, _ = project(c, P[ch]["end"])
        out.append(dict(char=ch, name=names.get(ch, ch), u=u, depth=depth, side=side(u), facing=facing_words(c, p, f),
                        facing_deg=f, start=P[ch]["start"], end=P[ch]["end"], u_end=u2, side_end=side(u2), moves=P[ch]["start"] != P[ch]["end"],
                        elev=b.get("elevation", 0)))
    return c, out


EYE_HEIGHT = 1.55   # metres, a standing adult's eyes; a person's blocking `elevation` is added to it


def camera_angle(c, lay=None):
    """-> (angle word, height in metres, tilt in degrees) for one camera setup.
    AGE-421: the angle used to be read from the height alone, in three wide bands (under 1.0 m low, over 3.0 m high,
    anything between "eye level"), so 80 of the 105 cameras in the projects folder said "eye level", among them a 1.0 m
    camera looking up at a standing person and a 2.2 m one looking down. The angle is now measured against the eyes of
    the nearest person in frame (their elevation counts), and the tilt is reported too."""
    h = float(c.get("height", 1.6) or 0)
    tilt = float(c.get("tilt", 0) or 0)
    seen = [L for L in (lay or []) if L.get("u") is not None and abs(L["u"]) <= 1 and L.get("depth") is not None]
    elev = float((min(seen, key=lambda L: L["depth"]).get("elev") or 0)) if seen else 0.0
    d = h - (EYE_HEIGHT + elev)
    if tilt <= -60 and d > 2:
        word = "overhead"
    elif d <= -0.45:
        word = "low angle"
    elif d < -0.2:
        word = "slightly below eye level"
    elif d <= 0.2:
        word = "eye level"
    elif d <= 0.9:
        word = "slightly above eye level"
    else:
        word = "high angle"
    return word, h, tilt


def camera_words(c, lay=None):
    """The camera's height and tilt in a few words for a prompt. A level eye-height camera stays just "eye level"."""
    word, h, tilt = camera_angle(c, lay)
    out = word if word == "eye level" else f"{word}, about {h:g} m off the ground"
    if word == "overhead":
        return out + ", looking straight down"
    if tilt > 5:
        out += ", tilted up"
    elif tilt < -5:
        out += ", tilted down"
    return out


def prompt_line(c, lay):
    parts = []
    for L in sorted(lay, key=lambda x: (x["u"] if x["u"] is not None else 9)):
        dist = L["depth"]
        size = "close to camera" if dist < 2.5 else "mid-ground" if dist < 8 else "in the far background"
        where = L["side"] if L["side"].startswith(("out of", "behind")) else f'on the {L["side"]}'
        bits = [f'{L["name"]} {where}', size]
        if L["facing"]:
            bits.append(L["facing"])
        if L["elev"]:
            bits.append("high in the air" if L["elev"] > 2 else "slightly raised")
        if L["moves"]:
            se = L["side_end"]
            bits.append(f'exiting {se.replace("out of frame ", "frame ")} by the end' if se.startswith("out of") else
                        "moving behind the camera by the end" if se.startswith("behind") else f'moving to the {se} by the end')
        parts.append(", ".join(bits))
    return f'Layout: {"; ".join(parts)}. Camera {camera_words(c, lay)}, {c.get("lens", 35)}mm. Everyone holds these positions.'


_CN_SIDE = {"左三分之一": "left third", "居左": "left third", "右三分之一": "right third", "居右": "right third",
            "居中": "center", "正中": "center", "中轴": "center"}
_CN_RX = "|".join(sorted(_CN_SIDE, key=len, reverse=True))


def wanted_side(comp, name, n_people):
    """Which side the shot list asks for, read from Chinese or English text. None when it does not say."""
    if not comp:
        return None
    m = re.search(re.escape(name) + r"[^。；;\n]{0,14}?(" + _CN_RX + ")", comp)
    if m:
        return _CN_SIDE[m.group(1)]
    low = comp.lower()
    if n_people == 1:
        hits = {_CN_SIDE[k] for k in re.findall(_CN_RX, comp)}
        if re.search(r"left third|thirds?\s*l\b", low): hits.add("left third")
        if re.search(r"right third|thirds?\s*r\b", low): hits.add("right third")
        if len(hits) == 1:
            return hits.pop()
    return None


def shot_flags(s, lay, c):
    """Plain-words reasons this shot disagrees with its own blocking. [(who, text)]"""
    out = []
    comp = str(s.get("composition") or "")
    framing = str(s.get("framing") or "")
    wants = {L["name"]: wanted_side(comp, L["name"], len(lay)) for L in lay}
    def _turn():
        # smallest camera turn (degrees, + is counter-clockwise) that puts everyone with a wanted side there
        if not any(wants.values()) or c.get("facing") is None:
            return None
        for d in sorted(range(-60, 61), key=abs):
            c2 = dict(c, facing=c["facing"] + d)
            ok = True
            for L in lay:
                u = project(c2, L["start"])[0]
                if wants[L["name"]] and (u is None or side(u) != wants[L["name"]]):
                    ok = False; break
            if ok:
                return d
        return None
    cam_txt = str(s.get("camera") or "") + " " + str(s.get("subject_action") or "")
    ots = bool(re.search(r"OTS|过肩", framing + comp))
    for L in lay:
        if ots and L["depth"] < 2.5 and L["facing"] and "back to camera" in L["facing"]:
            continue  # the shoulder in the foreground of an over-the-shoulder shot
        want = wanted_side(comp, L["name"], len(lay))
        if want and L["u"] is not None and L["side"] != want:
            d = _turn()
            hint = "" if d is None else (f'; turning the camera {abs(d)} degrees {"left (counter-clockwise)" if d > 0 else "right (clockwise)"}, to facing {c["facing"] + d:g}, puts everyone where the shot list wants' if d else "")
            if d is None:
                hint = "; no camera turn alone fixes both people, so move a mark or the camera position"
            out.append((L["name"], f'shot list wants {L["name"]} on the {want}; the blocking puts them {L["side"]}{hint}'))
    is_cu = bool(re.search(r"CU|特写", framing))
    for L in lay:
        f = L["facing"] or ""
        if is_cu and len(lay) == 1 and "back to camera" in f:
            _f = L.get("facing_deg"); _p = L["start"]
            _h = ""
            if _f is not None:
                _x, _y = _p[0] + 2.2 * math.cos(math.radians(_f)), _p[1] + 2.2 * math.sin(math.radians(_f))
                _h = f'; a camera at [{_x:.1f}, {_y:.1f}] facing {(_f + 180) % 360:.0f} sees their face (check it stays on the camera side of the 180-degree line)'
            out.append((L["name"], f'close-up of {L["name"]} but they have their back to camera; face the mark or move the camera{_h}'))
        if "facing camera" in f and re.search(r"背后|背面|从后|over the shoulder", cam_txt):
            out.append((L["name"], f'{L["name"]} faces the camera, but the shot text follows them from behind'))
    if len(lay) == 2 and re.search(r"对称|同景深|居中对称", comp):
        gap = abs(lay[0]["depth"] - lay[1]["depth"])
        if gap > 3:
            out.append(("both", f'shot list asks for a symmetric two-shot but {lay[0]["name"]} and {lay[1]["name"]} are {gap:.0f} m apart in depth; put them at the same depth'))
    return out


def check(scene_by_id, shots, names):
    issues = []
    last = {}  # char -> (scene, end pos, shot id, u_end)
    prev = None
    seen = set()
    for s in shots:
        if s.get("status") == "cut" or not s.get("scene"):
            continue
        if not s.get("camera_setup"):
            issues.append((s["id"], "no camera setup, so its place, height and the 180-degree line cannot be checked; add one in the scene"))
            continue
        sc = scene_by_id.get(s["scene"])
        if not sc:
            issues.append((s["id"], f"unknown scene {s['scene']}")); continue
        try:
            c, lay = shot_layout(sc, s, names)
        except KeyError as e:
            issues.append((s["id"], str(e))); continue
        for _who, _txt in shot_flags(s, lay, c):
            issues.append((s["id"], _txt))
        tr_in = (prev or {}).get("transition_out", "hard_cut") if prev else None
        comp = str(s.get("composition") or "").lower()
        want = "left third" if re.search(r"thirds?\s*l\b|left third", comp) else "right third" if re.search(r"thirds?\s*r\b|right third", comp) else "center" if "center" in comp or "centre" in comp else None
        thirds = {}
        for L in lay:
            if L["u"] is not None and abs(L["u"]) <= 1 and L["depth"] < 15:
                thirds.setdefault(L["side"], []).append(L["name"])
        for side_, who_ in thirds.items():
            if len(who_) > 1:
                issues.append((s["id"], f'{" and ".join(who_)} share the {side_}; fine if intended (one behind the other), otherwise separate them'))
        if want and lay:
            main = lay[0]
            if main["side"] != want and main["u"] is not None:
                issues.append((s["id"], f'composition says {want} but the camera puts {main["name"]} {main["side"]}; move the camera setup or change the composition'))
        for L in lay:
            ch = L["char"]
            if L["u"] is None:
                issues.append((s["id"], f'{L["name"]} is behind the camera'))
            elif abs(L["u"]) > 1:
                issues.append((s["id"], f'{L["name"]} is {L["side"]} at the start'))
            if ch not in seen:
                seen.add(ch)
                if L["depth"] > 6:
                    issues.append((s["id"], f'first appearance of {L["name"]} is {L["depth"]:.0f} m away; make it a readable medium or close shot (L011)'))
            if ch in last and last[ch][0] == s["scene"]:
                jump = math.dist(last[ch][1], L["start"])
                if jump > 1.0 and tr_in not in ("cut_on_action",) and not s.get("time_jump"):
                    issues.append((s["id"], f'{L["name"]} jumps {jump:.1f} m from where {last[ch][2]} left them; add a movement shot, cut on action, or set time_jump: true'))
                if last[ch][3] is not None and L["u"] is not None and abs(L["u"]) <= 1 and abs(last[ch][3]) <= 1:
                    if (last[ch][3] < -0.33 and L["u"] > 0.33) or (last[ch][3] > 0.33 and L["u"] < -0.33):
                        issues.append((s["id"], f'{L["name"]} flips screen side ({side(last[ch][3])} -> {L["side"]}); check the 180-degree line'))
            last[ch] = (s["scene"], L["end"], s["id"], L["u_end"])
        # 180-degree line
        line = s.get("line") or sc.get("line")
        if prev and prev.get("scene") == s["scene"] and line and not s.get("cross_line"):
            a, b = pos(sc, line[0]), pos(sc, line[1])
            def sgn(p):
                return math.copysign(1, (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]))
            c0 = cam(sc, prev["camera_setup"])["at"]; c1 = c["at"]
            if sgn(c0) != sgn(c1):
                issues.append((s["id"], f'camera crosses the line {line[0]}-{line[1]} from {prev["camera_setup"]} to {s["camera_setup"]}; set cross_line: true if intended'))
        prev = s
    return issues


def coverage(d, shots, media):
    """Shots that have no blocking map, so stills for them cannot be pinned to the set. -> [(shot id, reason)].
    Dec 7, 罗真与杨也: check() skipped every shot without a camera setup and said "none", so S01, S04, S14 and S18 had no map and
    the stills for them came out in a different-looking room. A shot is covered when it has a scene, a camera setup (where the
    camera stands in the room), blocking for anyone on screen, and its camera-view guide file. Title cards and shots marked
    `no_map: <why>` are exempt."""
    out = []
    qd = os.path.join(media, "qc", "blocking")
    for s in shots:
        if s.get("status") == "cut" or s.get("make") or s.get("no_map"):
            continue
        sid = s["id"]
        people = [k for k, v in (s.get("emotion") or {}).items()] if isinstance(s.get("emotion"), dict) else []
        if not s.get("scene"):
            out.append((sid, "no scene"))
        elif not s.get("camera_setup"):
            out.append((sid, "no camera setup: where the camera stands in the room is not mapped"))
        elif (people or s.get("blocking")) and not s.get("blocking"):
            out.append((sid, "people on screen but no blocking"))
        elif not os.path.isfile(os.path.join(qd, f"{sid}_view.png")):
            out.append((sid, "no camera-view guide yet (make the maps)"))
    return out


# ---------- drawing ----------
COL = [(214, 72, 72), (62, 130, 214), (60, 160, 90), (200, 150, 40), (150, 90, 200), (90, 90, 90)]


def font(sz):
    for f in ["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
              "/System/Library/Fonts/PingFang.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(f):
            try:
                return ImageFont.truetype(f, sz)
            except Exception:
                pass
    return ImageFont.load_default()


def draw_map(scene, shot, c, lay, names, out):
    xs = [m[0] for m in (scene.get("marks") or {}).values()] + [c["at"][0]]
    ys = [m[1] for m in (scene.get("marks") or {}).values()] + [c["at"][1]]
    placed = {n: q for n, q in (scene.get("props") or {}).items() if isinstance(q, dict) and q.get("at")} if isinstance(scene.get("props"), dict) else {}
    for p in placed.values():       # Dec 16: the visual bibles step writes props as a list of descriptions; only placed ones are drawn
        xs.append(p["at"][0]); ys.append(p["at"][1])
    x0, x1, y0, y1 = min(xs) - 3, max(xs) + 3, min(ys) - 3, max(ys) + 3
    S = 600
    sc = S / max(x1 - x0, y1 - y0)
    T = lambda p: (40 + (p[0] - x0) * sc, 40 + (y1 - p[1]) * sc)
    im = Image.new("RGB", (S + 80, S + 140), (250, 248, 243)); d = ImageDraw.Draw(im); F = font(16); Fs = font(13)
    # grid
    for gx in range(int(x0), int(x1) + 1):
        d.line([T((gx, y0)), T((gx, y1))], fill=(232, 228, 220))
    for gy in range(int(y0), int(y1) + 1):
        d.line([T((x0, gy)), T((x1, gy))], fill=(232, 228, 220))
    for nm, p in placed.items():
        a, b = T(p["at"]); r = p.get("r", 0.5) * sc
        d.rectangle([a - r, b - r, a + r, b + r], outline=(140, 120, 90), width=2); d.text((a + r + 3, b - 8), nm, fill=(120, 100, 70), font=Fs)
    for nm, p in (scene.get("marks") or {}).items():
        a, b = T(p); d.ellipse([a - 4, b - 4, a + 4, b + 4], outline=(160, 160, 160)); d.text((a + 6, b + 2), nm, fill=(150, 150, 150), font=Fs)
    line = shot.get("line") or scene.get("line")
    if line:
        a, b = pos(scene, line[0]), pos(scene, line[1])
        dx, dy = b[0] - a[0], b[1] - a[1]
        d.line([T((a[0] - dx * 3, a[1] - dy * 3)), T((b[0] + dx * 3, b[1] + dy * 3))], fill=(220, 160, 160), width=1)
    # camera + FOV
    cx, cy = c["at"]; h = hfov(c.get("lens", 35), c.get("aspect", "9:16")); R = max(x1 - x0, y1 - y0)
    for sgn in (-1, 1):
        ang = math.radians(c["facing"] + sgn * h / 2)
        d.line([T((cx, cy)), T((cx + R * math.cos(ang), cy + R * math.sin(ang)))], fill=(90, 90, 90), width=1)
    a, b = T((cx, cy)); d.rectangle([a - 9, b - 6, a + 9, b + 6], fill=(40, 40, 40))
    d.text((a + 12, b + 4), f'{shot["camera_setup"]} {c.get("lens", 35)}mm', fill=(40, 40, 40), font=Fs)
    for i, L in enumerate(lay):
        col = COL[i % len(COL)]
        a, b = T(L["start"])
        if L["moves"]:
            d.line([T(L["start"]), T(L["end"])], fill=col, width=3)
            e1, e2 = T(L["end"]); d.ellipse([e1 - 6, e2 - 6, e1 + 6, e2 + 6], outline=col, width=2)
        d.ellipse([a - 10, b - 10, a + 10, b + 10], fill=col)
        if L["facing_deg"] is not None:
            fa = math.radians(L["facing_deg"])
            d.line([(a, b), (a + 26 * math.cos(fa), b - 26 * math.sin(fa))], fill=col, width=3)
        d.text((a + 12, b - 20), L["name"], fill=col, font=F)
    d.text((40, S + 70), f'{shot["id"]} · {shot.get("beat","")}', fill=(30, 30, 30), font=F)
    d.text((40, S + 95), "top-down · north up · arrows = facing · red line = 180° line", fill=(120, 120, 120), font=Fs)
    im.save(out)


def draw_view(c, lay, shot, out, W=540, H=960, set_marks=None):
    set_marks = set_marks if isinstance(set_marks, dict) else None
    """Camera-view layout guide: grey sky/ground, horizon from camera height, silhouettes sized by distance."""
    if c.get("aspect") == "16:9":
        W, H = 960, 540
    im = Image.new("RGB", (W, H), (200, 204, 210)); d = ImageDraw.Draw(im); F = font(20)
    vf = math.radians(hfov(c.get("lens", 35), c.get("aspect", "9:16"))) * H / W  # approx vertical fov
    f_px = (H / 2) / math.tan(vf / 2)
    tilt = math.radians(c.get("tilt", 0))
    hz = H / 2 + math.tan(tilt) * f_px
    if hz < H:  # horizon can fall below the frame on a steep upward tilt
        d.rectangle([0, max(hz, 0), W, H], fill=(160, 150, 135))
    for name_, mk in (c.get("_set_marks") or set_marks or {}).items():  # the room itself: door, table, sofa as grey blocks on the floor
        u_, z_, _ = project(c, mk)
        if u_ is None or abs(u_) > 1.2 or z_ < 0.5:
            continue
        mx = W / 2 + u_ * W / 2
        yf = hz + c.get("height", 1.6) / z_ * f_px
        yt = hz + (c.get("height", 1.6) - 1.1) / z_ * f_px
        ww = 0.9 / z_ * f_px
        d.rectangle([mx - ww / 2, yt, mx + ww / 2, yf], fill=(120, 118, 114))
        d.text((mx - ww / 2, max(yt - 22, 4)), name_, fill=(40, 40, 40), font=F)
    for L in sorted(lay, key=lambda x: -(x["depth"] or 0)):
        if L["u"] is None or abs(L["u"]) > 1.3:
            continue
        x = W / 2 + L["u"] * W / 2
        z = max(L["depth"], 0.3)
        hgt = L.get("height", 1.7)
        cam_h = c.get("height", 1.6)
        y_feet = hz + (cam_h - L["elev"]) / z * f_px
        y_head = hz + (cam_h - L["elev"] - hgt) / z * f_px
        w = 0.5 / z * f_px
        col = COL[[x["char"] for x in lay].index(L["char"]) % len(COL)]
        d.ellipse([x - w * 0.35, y_head, x + w * 0.35, y_head + (y_feet - y_head) * 0.15], fill=col)
        d.rounded_rectangle([x - w / 2, y_head + (y_feet - y_head) * 0.15, x + w / 2, y_feet], radius=int(w / 4) + 1, fill=col)
        d.text((x - w / 2, max(y_head - 26, 4)), L["name"], fill=(20, 20, 20), font=F)
    for gx in (W / 3, 2 * W / 3):
        d.line([(gx, 0), (gx, H)], fill=(255, 255, 255), width=1)
    d.text((10, H - 30), f'{shot["id"]} camera view · {c.get("lens", 35)}mm', fill=(30, 30, 30), font=F)
    im.save(out)
