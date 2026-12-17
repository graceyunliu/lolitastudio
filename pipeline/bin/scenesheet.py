#!/usr/bin/env python3
"""Scene sheets: one working call sheet per scene, in the QIONGQI scene sheet format (sheet 01, Nov 2026).

    lgc.py scenesheet <id> [--scene NAME]   ->  projects/<id>/structure/scene-sheet-<scene>.html

Every part of the page is computed from the project's own files, for any project with a scenes.yaml:
  - header (eyebrow, title, lede) and a Decisions card (the line, the sun or key light, blocking flags, feelings, geography)
  - 1. top-down sketch: set shapes and props, the dashed line of action with "cameras stay on this side", camera setups
       lettered A, B, C... in shot order with their field-of-view cones, people at their first mark with a facing tick,
       later marks as dashed circles, moves inside a shot as dashed arrows, the sun, a scale bar and north; a legend beside it
  - 2. shot table: spot, who is in frame left to right (from blocking.project, never typed), looking at, starts with,
       ends with, and the feeling column (the shot's `intent`, Grace's line; empty until she writes one)
  - 3. prompt blocks: the Layout line per shot (blocking.prompt_line) and the shot's video prompt, with copy buttons
  - continuity checks from blocking.check
Clicking a shot row highlights that camera's cone on the sketch.

Optional scenes.yaml keys, read only here (blocking.py ignores them):
  title: a display title for the scene         summary: one or two lines for the lede
  shapes: [{kind: ground|wall|street|water, label: ..., rect: [x0, y0, x1, y1]} or {..., poly: [[x, y], ...]}]
  sheet: {focus_radius: 8, camera_radius: 4, view: [x0, y0, x1, y1], colors: {<cast id>: her|him|foe|other}}
Without shapes only what the data knows (marks, props as dashed circles, cameras, the line) is drawn, and the sheet says so.
"""
import datetime, html, math, os, re, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import blocking as B  # noqa: E402


def E(x):
    return html.escape("" if x is None else str(x), quote=True)


# ---------------------------------------------------------------- people: role colour, labels
_HER_SUB = ("woman", "girl", "fox", "lady", "princess", "她", "女")
_HER_WORD = ("her", "she", "hers")
_FOE_SUB = ("hunter", "killer", "assassin", "thug", "guard", "soldier", "bandit", "enemy", "刺客", "杀手", "猎")
_FOE_WORD = ("men",)
_HIM_SUB = ("swordsman", "boy", "prince", "他", "男")
_HIM_WORD = ("man", "him", "he")
ROLE_CLASS = {"her": "her", "him": "him", "foe": "foe", "other": "oth"}
ROLE_VAR = {"her": "--ivy", "him": "--him", "foe": "--men", "other": "--warm"}
_PRONOUN_OBJ = {"she": "her", "he": "him", "they": "them"}


def role_of(cid, name, override=None):
    """her (purple), him (slate), foe (rust: hunters, killers), other. scenes.yaml sheet.colors overrides."""
    if override in ROLE_CLASS:
        return override
    t = (str(cid) + " " + str(name)).lower()
    words = re.findall(r"[a-z]+", t)
    if any(s in t for s in _FOE_SUB) or any(w in _FOE_WORD for w in words):
        return "foe"
    if any(s in t for s in _HER_SUB) or any(w in _HER_WORD for w in words):
        return "her"
    if any(s in t for s in _HIM_SUB) or any(w in _HIM_WORD for w in words) or any(w.endswith("man") for w in words):
        return "him"
    return "other"


def short_label(name):
    """'she (the woman in red, or the white fox)' -> 'she'; 'masked killers (glow end)' -> 'masked killers'."""
    return str(name).split(" (")[0].strip() or str(name)


def labels_for(cast):
    """cast id -> short label, unique within the scene (falls back to the full name on a clash)."""
    short = {k: short_label(v) for k, v in cast.items()}
    out = {}
    for k, v in cast.items():
        out[k] = short[k] if list(short.values()).count(short[k]) == 1 else str(v)
    return out


def obj(label):
    return _PRONOUN_OBJ.get(label.lower(), label)


def human(mark):
    if isinstance(mark, (list, tuple)):
        return "(%s, %s)" % (mark[0], mark[1])
    return str(mark).replace("_", " ")


def compass(deg):
    names = ["east", "north-east", "north", "north-west", "west", "south-west", "south", "south-east"]
    return names[int(round((float(deg) % 360) / 45.0)) % 8]


def fmt_s(x):
    return ("%.1f" % x).rstrip("0").rstrip(".")


# ---------------------------------------------------------------- the projection, as words (the table uses only these)
def frame_order(c, lay):
    """Split a shot's layout (blocking.shot_layout) into (in_frame, not_in_frame).

    in_frame is sorted left to right by the projection u from blocking.project (-1 is the left edge, 1 the right edge),
    so the table's left-to-right order is computed, never typed. not_in_frame keeps shots' order (out of frame or behind
    the camera)."""
    inside = [L for L in lay if L["u"] is not None and -1 <= L["u"] <= 1]
    inside.sort(key=lambda L: L["u"])
    outside = [L for L in lay if not (L["u"] is not None and -1 <= L["u"] <= 1)]
    return inside, outside


def size_words(depth):
    return "close to camera" if depth < 2.5 else "mid-ground" if depth < 8 else "far, about %d m away" % round(depth)


def where_words(side):
    return {"left third": "on the left third", "center": "at center", "right third": "on the right third"}.get(side, side)


def move_words(L):
    if not L["moves"]:
        return ""
    se = L["side_end"]
    if se.startswith("out of"):
        return "exits " + se.replace("out of frame ", "frame ") + " by the end"
    if se.startswith("behind"):
        return "moves behind the camera by the end"
    if se == L["side"]:
        return "moves, still " + where_words(se) + " at the end"
    return "moves " + where_words(se).replace("on the ", "to the ").replace("at center", "to center") + " by the end"


def in_frame_text(c, lay, labels):
    """'Left to right: the man on the left third, mid-ground; she just ...'. Not in frame: listed after."""
    inside, outside = frame_order(c, lay)
    parts = []
    for L in inside:
        bits = [labels.get(L["char"], L["name"]) + " " + where_words(L["side"]), size_words(L["depth"])]
        if L.get("elev"):
            bits.append("%s m up" % fmt_s(float(L["elev"])))
        mv = move_words(L)
        if mv:
            bits.append(mv)
        parts.append(", ".join(bits))
    out = []
    if parts:
        out.append(("Left to right: " if len(parts) > 1 else "") + "; ".join(parts) + ".")
    else:
        out.append("Nobody in frame.")
    if outside:
        out.append("Not in frame: " + "; ".join(labels.get(L["char"], L["name"]) + " (" + L["side"] + ")" for L in outside) + ".")
    return out, [L["char"] for L in inside]


def mark_at(scene, p):
    for k, v in (scene.get("marks") or {}).items():
        if abs(float(v[0]) - p[0]) < 1e-6 and abs(float(v[1]) - p[1]) < 1e-6:
            return k
    return None


def look_text(scene, shot, L, labels, mark_owner):
    raw = ((shot.get("blocking") or {}).get(L["char"]) or {}).get("facing")
    who = labels.get(L["char"], L["name"])
    marks = scene.get("marks") or {}
    if raw is None:
        tgt = "no facing set"
    elif isinstance(raw, str) and raw in (shot.get("blocking") or {}):
        tgt = "at " + obj(labels.get(raw, raw))
    elif isinstance(raw, str) and raw in marks:
        ow = mark_owner.get(raw)
        tgt = ("toward " + obj(labels.get(ow, ow))) if ow and ow != L["char"] else ("toward the " + human(raw) + " mark")
    elif isinstance(raw, (int, float)):
        tgt = "faces " + compass(raw)
    elif isinstance(raw, (list, tuple)):
        tgt = "toward a point on the plan"
    else:
        tgt = str(raw)
    cam_rel = L.get("facing")
    if cam_rel and isinstance(cam_rel, str) and cam_rel != raw:
        tgt += "; " + cam_rel
    return who + ": " + tgt + "."


# ---------------------------------------------------------------- geometry of the sketch
class View(object):
    W = 760
    PADX, PADT, PADB = 34, 46, 70

    def __init__(self, x0, y0, x1, y1, max_h=880, min_h=420):
        aw = self.W - 2 * self.PADX
        vw, vh = max(x1 - x0, 1.0), max(y1 - y0, 1.0)
        k = min(aw / vw, max_h / vh)
        cx = (x0 + x1) / 2.0
        vw2 = aw / k                      # fill the width: show more of the world, never stretch it
        x0, x1 = cx - vw2 / 2, cx + vw2 / 2
        if vh * k < min_h:
            cy = (y0 + y1) / 2.0
            vh = min_h / k
            y0, y1 = cy - vh / 2, cy + vh / 2
        self.x0, self.y0, self.x1, self.y1, self.k = x0, y0, x1, y1, k
        self.ih = (y1 - y0) * k
        self.H = int(round(self.PADT + self.ih + self.PADB))
        self.rect = (self.PADX, self.PADT, self.W - self.PADX, self.PADT + self.ih)

    def T(self, p):
        return (self.PADX + (p[0] - self.x0) * self.k, self.PADT + (self.y1 - p[1]) * self.k)

    def inside(self, p, m=0.0):
        return self.x0 + m <= p[0] <= self.x1 - m and self.y0 + m <= p[1] <= self.y1 - m

    def edge_point(self, target_svg, inset=18):
        """Where the ray from the sketch centre toward a point (svg coords) meets the sketch border, inset."""
        rx0, ry0, rx1, ry1 = self.rect
        rx0 += inset; ry0 += inset; rx1 -= inset; ry1 -= inset
        cx, cy = (rx0 + rx1) / 2, (ry0 + ry1) / 2
        dx, dy = target_svg[0] - cx, target_svg[1] - cy
        ts = []
        if dx > 1e-9: ts.append((rx1 - cx) / dx)
        if dx < -1e-9: ts.append((rx0 - cx) / dx)
        if dy > 1e-9: ts.append((ry1 - cy) / dy)
        if dy < -1e-9: ts.append((ry0 - cy) / dy)
        t = min(ts) if ts else 0
        return cx + dx * t, cy + dy * t

    def clip_line(self, a, d):
        """Liang-Barsky on the infinite line a + t d against the world view; returns two world points or None."""
        t0, t1 = -1e9, 1e9
        for p, q in ((-d[0], a[0] - self.x0), (d[0], self.x1 - a[0]), (-d[1], a[1] - self.y0), (d[1], self.y1 - a[1])):
            if abs(p) < 1e-12:
                if q < 0:
                    return None
                continue
            r = q / p
            if p < 0:
                t0 = max(t0, r)
            else:
                t1 = min(t1, r)
        if t0 > t1:
            return None
        return (a[0] + d[0] * t0, a[1] + d[1] * t0), (a[0] + d[0] * t1, a[1] + d[1] * t1)


def placed_props(scene):
    """Props the map can draw: {name: {pos...}}. The visual bibles step writes a scene's props as a list of plain
    descriptions with no position (Dec 16, luozhen-yangye-3: the sheet stopped rebuilding on that list); those have
    nothing to place, so the map leaves them out. Entries that are not a mapping are skipped the same way."""
    props = scene.get("props")
    return {name: prop for name, prop in props.items() if isinstance(prop, dict)} if isinstance(props, dict) else {}


def compute_view(scene, people_pts, cams, cfg):
    if cfg.get("view"):
        x0, y0, x1, y1 = [float(v) for v in cfg["view"]]
        return x0, y0, x1, y1
    R = float(cfg.get("focus_radius", 8))
    pts = list(people_pts) or [tuple(c["at"]) for c in cams.values()]
    mx, my = statistics.median([p[0] for p in pts]), statistics.median([p[1] for p in pts])
    core = [p for p in pts if math.hypot(p[0] - mx, p[1] - my) <= R] or pts
    x0, x1 = min(p[0] for p in core), max(p[0] for p in core)
    y0, y1 = min(p[1] for p in core), max(p[1] for p in core)

    def near(p, lim):
        dx = max(x0 - p[0], 0, p[0] - x1)
        dy = max(y0 - p[1], 0, p[1] - y1)
        return math.hypot(dx, dy) <= lim
    RC = float(cfg.get("camera_radius", 4))   # cameras farther than this from the people are pinned to the edge
    extra = [tuple(map(float, c["at"])) for c in cams.values() if near(c["at"], RC)]
    for pr in placed_props(scene).values():
        if near(pr["at"], 3.0) and float(pr.get("r", 0.5)) < 3.0:
            extra.append(tuple(map(float, pr["at"])))
    allp = core + extra
    m = 1.3
    # a camera just past that box is drawn where it is rather than pinned to the edge
    bx0, by0 = min(p[0] for p in allp) - m, min(p[1] for p in allp) - m
    bx1, by1 = max(p[0] for p in allp) + m, max(p[1] for p in allp) + m
    for c in cams.values():
        q = (float(c["at"][0]), float(c["at"][1]))
        if q not in allp and math.hypot(max(bx0 - q[0], 0, q[0] - bx1), max(by0 - q[1], 0, q[1] - by1)) <= 2.0:
            allp.append(q)
    x0, x1 = min(p[0] for p in allp) - m, max(p[0] for p in allp) + m
    y0, y1 = min(p[1] for p in allp) - m, max(p[1] for p in allp) + m
    if x1 - x0 < 6:
        c = (x0 + x1) / 2; x0, x1 = c - 3, c + 3
    if y1 - y0 < 6:
        c = (y0 + y1) / 2; y0, y1 = c - 3, c + 3
    return x0, y0, x1, y1


# ---------------------------------------------------------------- label placement (no overlaps where it can help it)
def text_w(s, size, mono=False):
    w = 0.0
    for ch in str(s):
        w += size * (1.0 if ord(ch) > 0x2E80 else (0.62 if mono else 0.56))
    return w


class Placer(object):
    def __init__(self, W, H):
        self.W, self.H, self.boxes = W, H, []

    def block(self, x0, y0, x1, y1, weight=1.0):
        self.boxes.append((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), weight))

    def block_circle(self, x, y, r):
        self.block(x - r, y - r, x + r, y + r, weight=3.0)   # text over a dot or a camera hurts more than text over text

    def _box(self, x, y, w, size, anchor):
        bx = x if anchor == "start" else x - w if anchor == "end" else x - w / 2
        return (bx - 2, y - size * 0.85, bx + w + 2, y + size * 0.3)

    def _cost(self, b):
        c = 0.0
        if b[0] < 2 or b[1] < 2 or b[2] > self.W - 2 or b[3] > self.H - 2:
            c += 1e6
        for o in self.boxes:
            ix = min(b[2], o[2]) - max(b[0], o[0])
            iy = min(b[3], o[3]) - max(b[1], o[1])
            if ix > 0 and iy > 0:
                c += ix * iy * (o[4] if len(o) > 4 else 1.0)
        return c

    def place(self, text, x, y, cls, r=0, size=12, mono=False, cands=None):
        w = text_w(text, size, mono)
        if cands is None:
            cands = []
            for s in (1.0, 1.9, 2.9):
                g = r * s + 5 * s
                cands += [(g, 4, "start"), (-g, 4, "end"), (0, -g - 2, "middle"), (0, g + size, "middle"),
                          (g * .8, -g * .7, "start"), (-g * .8, -g * .7, "end"), (g * .8, g * .7 + size * .6, "start"), (-g * .8, g * .7 + size * .6, "end")]
        best = None
        for i, (dx, dy, an) in enumerate(cands):
            tx = x + dx
            b = self._box(tx, y + dy, w, size, an)
            if b[0] < 2:                      # slide back inside the sketch rather than lose the label
                tx += 2 - b[0]
            elif b[2] > self.W - 2:
                tx -= b[2] - (self.W - 2)
            b = self._box(tx, y + dy, w, size, an)
            cost = self._cost(b) + i * 0.5
            if best is None or cost < best[0]:
                best = (cost, tx, y + dy, an, b)
        _, tx, ty, an, b = best
        self.boxes.append(b)
        return '<text x="%.1f" y="%.1f" class="%s" text-anchor="%s">%s</text>' % (tx, ty, cls, an, E(text))


def edge_side(rect, e):
    x0, y0, x1, y1 = rect
    d = {"W": abs(e[0] - x0), "E": abs(e[0] - x1), "N": abs(e[1] - y0), "S": abs(e[1] - y1)}
    return min(d, key=d.get)


def spread(items, rect, gap=3.0, rounds=80):
    """Push overlapping markers apart (fixed ones never move) and keep them inside the sketch."""
    x0, y0, x1, y1 = rect
    for _ in range(rounds):
        moved = False
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                a, b = items[i], items[j]
                if a["fixed"] and b["fixed"]:
                    continue
                dx, dy = b["x"] - a["x"], b["y"] - a["y"]
                dd = math.hypot(dx, dy)
                need = a["r"] + b["r"] + gap
                if dd >= need:
                    continue
                if dd < 1e-6:
                    dx, dy, dd = 1.0, 0.35, math.hypot(1.0, 0.35)
                push, ux, uy = need - dd, dx / dd, dy / dd
                if a["fixed"]:
                    b["x"] += ux * push; b["y"] += uy * push
                elif b["fixed"]:
                    a["x"] -= ux * push; a["y"] -= uy * push
                else:
                    a["x"] -= ux * push / 2; a["y"] -= uy * push / 2
                    b["x"] += ux * push / 2; b["y"] += uy * push / 2
                moved = True
        for it in items:
            if not it["fixed"]:
                it["x"] = min(max(it["x"], x0 + it["r"] + 2), x1 - it["r"] - 2)
                it["y"] = min(max(it["y"], y0 + it["r"] + 2), y1 - it["r"] - 2)
        if not moved:
            break


# ---------------------------------------------------------------- one scene
def _num(x):
    return "%.1f" % x


def letters(n):
    out = []
    for i in range(n):
        out.append(chr(65 + i) if i < 26 else chr(65 + i // 26 - 1) + chr(65 + i % 26))
    return out


def scene_shots(shots, sid):
    return [s for s in shots if s.get("scene") == sid and s.get("camera_setup") and s.get("status") != "cut"]


def build_scene(p, scene, shots, all_scenes, aspect, today=None):
    """Return the HTML page (str) for one scene. p is lgc.load()'s project dict; shots are this project's shots."""
    today = today or datetime.date.today().isoformat()
    pr = p.get("project", {}) or {}
    sid = scene["id"]
    cfg = scene.get("sheet") or {}
    cast = dict(scene.get("cast") or {})
    names = {}
    for sc in all_scenes.values():
        names.update(sc.get("cast") or {})
    sh = scene_shots(shots, sid)
    # characters that appear in blocking but not in cast still get a label
    for s in sh:
        for ch in (s.get("blocking") or {}):
            cast.setdefault(ch, names.get(ch, ch))
    labels = labels_for(cast)
    roles = {k: role_of(k, v, (cfg.get("colors") or {}).get(k)) for k, v in cast.items()}
    order = list(cast.keys())
    numbers = {k: str(i + 1) for i, k in enumerate(order)}
    cams = scene.get("cameras") or {}
    # camera letters in shot order, then any setup no shot uses
    used = []
    for s in sh:
        if s["camera_setup"] not in used and s["camera_setup"] in cams:
            used.append(s["camera_setup"])
    unused = [k for k in cams if k not in used]
    L_OF = dict(zip(used + unused, letters(len(used) + len(unused))))
    shots_of = {k: [s["id"] for s in sh if s["camera_setup"] == k] for k in cams}

    # layouts
    rows = []
    for s in sh:
        try:
            c, lay = B.shot_layout(scene, s, names)
            rows.append((s, c, lay, None))
        except Exception as e:  # unknown mark or setup: the row says so
            rows.append((s, None, [], str(e)))

    # where people stand, in shot order
    track = {}
    for s, c, lay, err in rows:
        for L in lay:
            track.setdefault(L["char"], []).append((s["id"], L))
    mark_owner = {}
    for s, c, lay, err in rows:
        for L in lay:
            m = mark_at(scene, L["start"])
            if m and m not in mark_owner:
                mark_owner[m] = L["char"]
    for s, c, lay, err in rows:
        for L in lay:
            m = mark_at(scene, L["end"])
            if m and m not in mark_owner:
                mark_owner[m] = L["char"]

    def LN(m):
        """A line end in words: the person who stands on that mark, else the mark's name."""
        ow = None if isinstance(m, (list, tuple)) else mark_owner.get(m)
        return "%s (%s)" % (labels.get(ow, ow), human(m)) if ow and human(m) != labels.get(ow, ow) else human(m)
    people_pts = []
    for ch, ent in track.items():
        for _, L in ent:
            people_pts += [tuple(L["start"]), tuple(L["end"])]
    view_bounds = compute_view(scene, people_pts, cams, cfg)
    V = View(*view_bounds)
    line = scene.get("line")
    if line:
        A, Bm = B.pos(scene, line[0]), B.pos(scene, line[1])
        dx, dy = Bm[0] - A[0], Bm[1] - A[1]
        length = math.hypot(dx, dy)
        if length < 1e-9:
            line = None
        else:
            d = (dx / length, dy / length)
            if not cfg.get("view") and V.clip_line(A, d) is None:
                # Keep the normal crop and extend it only as far as the nearest point on the configured axis.
                x0, y0, x1, y1 = view_bounds
                x, y = (x0 + x1) / 2, (y0 + y1) / 2
                t = (x - A[0]) * d[0] + (y - A[1]) * d[1]
                ax, ay = A[0] + t * d[0], A[1] + t * d[1]
                margin = 1.3
                V = View(min(x0, ax - margin), min(y0, ay - margin), max(x1, ax + margin), max(y1, ay + margin))
    axis_segment = V.clip_line(A, d) if line else None
    W, H, k = V.W, V.H, V.k
    P = Placer(W, H)
    rx0, ry0, rx1, ry1 = V.rect
    svg = []
    add = svg.append

    # ----- ground and shapes
    add('<defs><clipPath id="vclip"><rect x="%s" y="%s" width="%s" height="%s"/></clipPath>' % (_num(rx0), _num(ry0), _num(rx1 - rx0), _num(ry1 - ry0)))
    for role in ROLE_CLASS.values():
        add('<marker id="ah-%s" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            '<path d="M0,0 L10,5 L0,10 z" class="%sf"/></marker>' % (role, role))
    add('</defs>')
    add('<rect x="%s" y="%s" width="%s" height="%s" class="floor"/>' % (_num(rx0), _num(ry0), _num(rx1 - rx0), _num(ry1 - ry0)))
    add('<g clip-path="url(#vclip)">')
    shape_labels = []
    shapes = scene.get("shapes") or []
    kind_cls = {"ground": "floor groundshape", "floor": "floor groundshape", "wall": "wall", "street": "street", "water": "water"}
    for shp in shapes:
        cls = kind_cls.get(str(shp.get("kind", "ground")), "floor groundshape")
        if shp.get("rect"):
            x0, y0, x1, y1 = [float(v) for v in shp["rect"]]
            a, b = V.T((x0, y1)), V.T((x1, y0))
            add('<rect x="%s" y="%s" width="%s" height="%s" class="%s"/>' % (_num(a[0]), _num(a[1]), _num(b[0] - a[0]), _num(b[1] - a[1]), cls))
            cx, cy = (max(x0, V.x0) + min(x1, V.x1)) / 2, (max(y0, V.y0) + min(y1, V.y1)) / 2
        elif shp.get("poly"):
            pts = [V.T((float(q[0]), float(q[1]))) for q in shp["poly"]]
            add('<polygon points="%s" class="%s"/>' % (" ".join("%s,%s" % (_num(x), _num(y)) for x, y in pts), cls))
            cx = sum(float(q[0]) for q in shp["poly"]) / len(shp["poly"]); cy = sum(float(q[1]) for q in shp["poly"]) / len(shp["poly"])
        else:
            continue
        if shp.get("label"):
            shape_labels.append((shp["label"], V.T((cx, cy)), shp))
    # props: centre and radius only, so dashed circles
    prop_labels = []
    for nm, prp in placed_props(scene).items():
        a = V.T(prp["at"]); r = float(prp.get("r", 0.5)) * k
        add('<circle cx="%s" cy="%s" r="%s" class="prop"/>' % (_num(a[0]), _num(a[1]), _num(r)))
        prop_labels.append((nm, prp, a, r))

    # ----- the line of action
    cam_side_n = None
    line_ok = None
    if line:
        signs = {}
        for kname, cc in cams.items():
            cr = d[0] * (cc["at"][1] - A[1]) - d[1] * (cc["at"][0] - A[0])
            signs[kname] = 1 if cr > 0 else -1
        pos_n = sum(1 for v in signs.values() if v > 0)
        maj = 1 if pos_n >= len(signs) - pos_n else -1
        line_ok = [kname for kname, v in signs.items() if v != maj]
        cam_side_n = (-d[1] * maj, d[0] * maj)       # world normal pointing to the cameras' side
        if axis_segment:
            a, b = map(V.T, axis_segment)
            add('<line x1="%s" y1="%s" x2="%s" y2="%s" class="axis"/>' % (_num(a[0]), _num(a[1]), _num(b[0]), _num(b[1])))
    add('</g>')

    # ----- cameras: cones first (under everything), boxes after
    cam_items = []
    for kname in used + unused:
        cc = cams[kname]
        h = B.hfov(cc.get("lens", 35), cc.get("aspect", aspect))
        depth = 0.0
        for s, c, lay, err in rows:
            if s["camera_setup"] == kname:
                for L in lay:
                    if L["depth"] is not None and L["u"] is not None and abs(L["u"]) <= 1.2:
                        depth = max(depth, L["depth"])
        Lc = max(depth + 1.5, 3.0)
        at = (float(cc["at"][0]), float(cc["at"][1]))
        f = float(cc["facing"])
        pa = (at[0] + Lc * math.cos(math.radians(f - h / 2)), at[1] + Lc * math.sin(math.radians(f - h / 2)))
        pb = (at[0] + Lc * math.cos(math.radians(f + h / 2)), at[1] + Lc * math.sin(math.radians(f + h / 2)))
        high = float(cc.get("height", 1.6)) > 3.0
        cam_items.append((kname, cc, at, pa, pb, high))
    add('<g clip-path="url(#vclip)" class="L-all">')
    for kname, cc, at, pa, pb, high in cam_items:
        pts = [V.T(at), V.T(pa), V.T(pb)]
        add('<g class="camg cone" data-cam="%s"><polygon points="%s" class="fov nostroke%s"/><path d="M %s %s L %s %s L %s %s" class="fovedge%s"/></g>' % (
            E(kname), " ".join("%s,%s" % (_num(x), _num(y)) for x, y in pts), " dashed" if high else "",
            _num(pts[1][0]), _num(pts[1][1]), _num(pts[0][0]), _num(pts[0][1]), _num(pts[2][0]), _num(pts[2][1]), " dashed" if high else ""))
    add('</g>')

    # ----- people (positions) collected now, drawn after cameras; obstacles registered first so labels avoid them
    R_MAIN, R_GHOST, BOX = 16, 11, 26
    person_svg, ghosts, mains, moves, chips = [], [], {}, [], {}
    for ch in order:
        if ch not in track:
            continue
        seen = []
        for shot_id, L in track[ch]:
            for kind, q in (("start", L["start"]), ("end", L["end"])):
                if kind == "end" and not L["moves"]:
                    continue
                q = (float(q[0]), float(q[1]))
                hit = next((x for x in seen if math.hypot(x["p"][0] - q[0], x["p"][1] - q[1]) < 0.05), None)
                if hit is None:
                    hit = {"p": q, "shots": [], "facing": None, "elev": 0}
                    seen.append(hit)
                tag = shot_id if kind == "start" else shot_id + " end"
                if tag not in hit["shots"] and not (kind == "start" and shot_id + " end" in hit["shots"]):
                    hit["shots"].append(tag)
                if kind == "start" and hit["facing"] is None and isinstance(L.get("facing_deg"), (int, float)):
                    hit["facing"] = float(L["facing_deg"])
                if kind == "start":
                    hit["elev"] = hit["elev"] or L.get("elev") or 0
            if L["moves"]:
                moves.append((ch, shot_id, (float(L["start"][0]), float(L["start"][1])), (float(L["end"][0]), float(L["end"][1]))))
        inview = [x for x in seen if V.inside(x["p"])]
        offview = [x for x in seen if not V.inside(x["p"])]
        if inview:
            mains[ch] = inview[0]
            ghosts += [(ch, x) for x in inview[1:]]
        for x in offview:
            chips.setdefault(ch, []).append(x)
    for ch, x in mains.items():
        a = V.T(x["p"]); P.block_circle(a[0], a[1], R_MAIN + 2)
    for ch, x in ghosts:
        a = V.T(x["p"]); P.block_circle(a[0], a[1], R_GHOST + 1)

    edge_svg = []
    # edge names
    if cam_side_n is not None:
        nx, ny = cam_side_n
        if abs(ny) >= abs(nx):
            cam_edge, far_edge = ("SOUTH", "NORTH") if ny < 0 else ("NORTH", "SOUTH")
            ys = {"SOUTH": ry1 + 18, "NORTH": ry0 - 10}
            for txt_, yy in (("%s END, camera side" % cam_edge, ys[cam_edge]), (far_edge, ys[far_edge])):
                edge_svg.append('<text x="%s" y="%s" class="lbl" text-anchor="middle">%s</text>' % (_num((rx0 + rx1) / 2), _num(yy), txt_))
                w_ = text_w(txt_, 13)
                P.block((rx0 + rx1) / 2 - w_ / 2, yy - 11, (rx0 + rx1) / 2 + w_ / 2, yy + 3)
        else:
            cam_edge, far_edge = ("WEST", "EAST") if nx < 0 else ("EAST", "WEST")
            xs = {"WEST": rx0 - 10, "EAST": rx1 + 10}
            cyy = (ry0 + ry1) / 2
            for txt_, ed in (("%s SIDE, camera side" % cam_edge, cam_edge), (far_edge, far_edge)):
                xx = xs[ed] + (4 if ed == "WEST" else 0)
                edge_svg.append('<text transform="translate(%s %s) rotate(-90)" class="lbl" text-anchor="middle">%s</text>' % (_num(xx), _num(cyy), txt_))
                w_ = text_w(txt_, 13)
                P.block(xx - 11, cyy - w_ / 2, xx + 3, cyy + w_ / 2)
    # ----- markers that may need nudging apart: camera boxes, chips for people beyond the sketch, the sun.
    # People never move (their marks are data); a camera box that is pushed off its spot gets a leader line to it.
    items = []
    for ch, x in mains.items():
        a = V.T(x["p"]); items.append({"kind": "fixed", "x": a[0], "y": a[1], "r": R_MAIN + 1, "fixed": True})
    for ch, x in ghosts:
        a = V.T(x["p"]); items.append({"kind": "fixed", "x": a[0], "y": a[1], "r": R_GHOST, "fixed": True})
    for kname, cc, at, pa, pb, high in cam_items:
        a = V.T(at)
        off = not V.inside(at)
        if off:
            a = V.edge_point(a, inset=BOX / 2 + 4)
        items.append({"kind": "cam", "name": kname, "cc": cc, "at": at, "tx": a[0], "ty": a[1], "x": a[0], "y": a[1],
                      "r": BOX / 2 + 1.5, "fixed": False, "off": off, "high": high})
    for ch in order:
        groups = {}
        for x in chips.get(ch, []):
            e = V.edge_point(V.T(x["p"]), inset=16)
            groups.setdefault(edge_side(V.rect, e), []).append((x, e))
        for side_, xs in groups.items():
            items.append({"kind": "chip", "ch": ch, "xs": xs, "x": sum(e[0] for _, e in xs) / len(xs), "y": sum(e[1] for _, e in xs) / len(xs),
                          "r": R_GHOST + 1, "fixed": False})
    sun = scene.get("sun")
    if isinstance(sun, dict) and sun.get("bearing") is not None:
        brg = float(sun["bearing"])
        cxw, cyw = (V.x0 + V.x1) / 2, (V.y0 + V.y1) / 2
        e = V.edge_point(V.T((cxw + 1000 * math.cos(math.radians(brg)), cyw + 1000 * math.sin(math.radians(brg)))), inset=22)
        items.append({"kind": "sun", "x": e[0], "y": e[1], "r": 12, "fixed": False})
    spread(items, V.rect)
    cam_boxes = [(it["name"], it["cc"], it["at"], (it["x"], it["y"]), it["off"], it["high"]) for it in items if it["kind"] == "cam"]

    sun_svg, box_svg, chip_svg = [], [], []
    for it in items:
        if it["kind"] == "fixed":
            continue
        P.block_circle(it["x"], it["y"], it["r"])
        if it["kind"] == "sun":
            sun_svg.append('<circle cx="%s" cy="%s" r="34" class="lampglow"/><circle cx="%s" cy="%s" r="9" class="lamp"/>' % (_num(it["x"]), _num(it["y"]), _num(it["x"]), _num(it["y"])))
        elif it["kind"] == "chip":
            role = ROLE_CLASS[roles.get(it["ch"], "other")]
            chip_svg.append('<circle cx="%s" cy="%s" r="%d" class="%s"/><text x="%s" y="%s" class="pt pts" text-anchor="middle">%s</text>' % (
                _num(it["x"]), _num(it["y"]), R_GHOST, role, _num(it["x"]), _num(it["y"] + 4), E(numbers[it["ch"]])))
        elif it["kind"] == "cam":
            kname, letter = it["name"], L_OF[it["name"]]
            cls = "cam" + (" camhi" if it["high"] else "") + (" camoff" if it["off"] else "")
            lead = ""
            if not it["off"] and math.hypot(it["x"] - it["tx"], it["y"] - it["ty"]) > 3:
                lead = '<line x1="%s" y1="%s" x2="%s" y2="%s" class="camlead"/><circle cx="%s" cy="%s" r="3.5" class="camdot"/>' % (
                    _num(it["tx"]), _num(it["ty"]), _num(it["x"]), _num(it["y"]), _num(it["tx"]), _num(it["ty"]))
            box_svg.append('<g class="camg box" data-cam="%s" tabindex="0" role="button" aria-label="Camera %s, %s">%s<rect x="%s" y="%s" width="%d" height="%d" rx="6" class="%s"/>'
                           '<text x="%s" y="%s" class="camt" text-anchor="middle">%s</text></g>' % (
                               E(kname), letter, E(kname), lead, _num(it["x"] - BOX / 2), _num(it["y"] - BOX / 2), BOX, BOX, cls, _num(it["x"]), _num(it["y"] + 5.5), letter))

    # ----- move paths
    mv_svg = []
    for ch, shot_id, a0, a1 in moves:
        role = ROLE_CLASS[roles.get(ch, "other")]
        s0, s1 = V.T(a0), V.T(a1)
        L_ = math.hypot(s1[0] - s0[0], s1[1] - s0[1])
        if L_ < 2:
            continue
        ux, uy = (s1[0] - s0[0]) / L_, (s1[1] - s0[1]) / L_
        st_r = R_MAIN if (ch in mains and mains[ch]["p"] == a0) else R_GHOST
        b0 = (s0[0] + ux * (st_r + 1), s0[1] + uy * (st_r + 1))
        b1 = (s1[0] - ux * (R_GHOST + 2), s1[1] - uy * (R_GHOST + 2))
        if math.hypot(b1[0] - b0[0], b1[1] - b0[1]) < 4:
            b0, b1 = s0, s1
        mv_svg.append('<path d="M %s %s L %s %s" class="path p-%s" marker-end="url(#ah-%s)"/>' % (_num(b0[0]), _num(b0[1]), _num(b1[0]), _num(b1[1]), role, role))
    # ----- people drawn
    def tick(a, deg, r, size, role):
        t = math.radians(deg)
        vx, vy = math.cos(t), -math.sin(t)
        px, py = -vy, vx
        tip = (a[0] + vx * (r + size + 1), a[1] + vy * (r + size + 1))
        b1 = (a[0] + vx * (r - 1) + px * size * .55, a[1] + vy * (r - 1) + py * size * .55)
        b2 = (a[0] + vx * (r - 1) - px * size * .55, a[1] + vy * (r - 1) - py * size * .55)
        return '<polygon points="%s,%s %s,%s %s,%s" class="face %sf"/>' % tuple([_num(v) for v in (tip[0], tip[1], b1[0], b1[1], b2[0], b2[1])] + [role])
    for ch, x in ghosts:
        role = ROLE_CLASS[roles.get(ch, "other")]
        a = V.T(x["p"])
        if x["facing"] is not None:
            person_svg.append(tick(a, x["facing"], R_GHOST, 6, role))
        person_svg.append('<circle cx="%s" cy="%s" r="%d" class="ghost g-%s"/><text x="%s" y="%s" class="ghostt" text-anchor="middle">%s</text>' % (
            _num(a[0]), _num(a[1]), R_GHOST, role, _num(a[0]), _num(a[1] + 4), E(numbers[ch])))
    for ch, x in mains.items():
        role = ROLE_CLASS[roles.get(ch, "other")]
        a = V.T(x["p"])
        if x["facing"] is not None:
            person_svg.append(tick(a, x["facing"], R_MAIN, 10, role))
        person_svg.append('<circle cx="%s" cy="%s" r="%d" class="%s"/><text x="%s" y="%s" class="pt" text-anchor="middle">%s</text>' % (
            _num(a[0]), _num(a[1]), R_MAIN, role, _num(a[0]), _num(a[1] + 5), E(numbers[ch])))
    # ----- labels, most important first: names, later marks, moves, camera notes, chips, sun, line, ground
    who_svg = []
    for ch, x in mains.items():
        a = V.T(x["p"])
        first = x["shots"][0] if x["shots"] else ""
        who_svg.append(P.place("%s · %s" % (labels[ch], first), a[0], a[1], "small who", r=R_MAIN))
    for ch, x in ghosts:
        a = V.T(x["p"])
        who_svg.append(P.place(", ".join(x["shots"]), a[0], a[1], "ghostt t-" + ROLE_CLASS[roles.get(ch, "other")], r=R_GHOST, mono=True))
    for ch, shot_id, a0, a1 in moves:
        s0, s1 = V.T(a0), V.T(a1)
        if math.hypot(s1[0] - s0[0], s1[1] - s0[1]) < 2 or not (V.inside(a0) or V.inside(a1)):
            continue
        m = ((s0[0] + s1[0]) / 2, (s0[1] + s1[1]) / 2)
        who_svg.append(P.place(shot_id, m[0], m[1], "ghostt t-" + ROLE_CLASS[roles.get(ch, "other")], r=3, mono=True))
    lab_svg, lab_all = [], []          # lab_all: notes on the all-cameras view only (camera spots, chips)
    shared_boxes = []

    class _Shared(list):               # lab_svg.append also remembers the box P just placed, for the per-shot layers
        def append(self, x):
            shared_boxes.append(P.boxes[-1])
            list.append(self, x)
    lab_svg = _Shared()
    for it in items:
        if it["kind"] == "cam":
            letter = L_OF[it["name"]]
            if it["off"]:
                wx = V.x0 + (it["tx"] - V.PADX) / k; wy = V.y1 - (it["ty"] - V.PADT) / k
                lab_all.append(P.place("%s: %d m off" % (letter, round(math.hypot(it["at"][0] - wx, it["at"][1] - wy))), it["x"], it["y"], "small", r=BOX / 2))
            elif it["high"]:
                lab_all.append(P.place("%s: %s m up" % (letter, fmt_s(float(it["cc"].get("height")))), it["x"], it["y"], "small", r=BOX / 2))
        elif it["kind"] == "chip":
            ds, sh_ = [], []
            for x, ee in it["xs"]:
                wx = V.x0 + (ee[0] - V.PADX) / k; wy = V.y1 - (ee[1] - V.PADT) / k
                ds.append(math.hypot(x["p"][0] - wx, x["p"][1] - wy))
                sh_ += x["shots"]
            dtxt = ("about %d m" % round(min(ds))) if round(min(ds)) == round(max(ds)) else ("%d to %d m" % (round(min(ds)), round(max(ds))))
            lab_all.append(P.place("%s, %s beyond this edge (%s)" % (labels[it["ch"]], dtxt, ", ".join(sh_)), it["x"], it["y"], "small", r=R_GHOST))
        elif it["kind"] == "sun":
            src = sun.get("source")
            txt = ("key light: %s" % src if src else "sun") + ", %s, bearing %s" % (sun.get("elevation", "elevation not set"), fmt_s(float(sun["bearing"])))
            lab_svg.append(P.place(txt, it["x"], it["y"], "small", r=10))
    if line and cam_side_n is not None:
        seg = axis_segment
        if seg:
            people_c = (statistics.median([q[0] for q in people_pts]), statistics.median([q[1] for q in people_pts])) if people_pts else ((V.x0 + V.x1) / 2, (V.y0 + V.y1) / 2)
            cand_pts = [(seg[0][0] + (seg[1][0] - seg[0][0]) * t_, seg[0][1] + (seg[1][1] - seg[0][1]) * t_) for t_ in (0.08, 0.92, 0.2, 0.8)]
            cand_pts.sort(key=lambda q: -math.hypot(q[0] - people_c[0], q[1] - people_c[1]))
            q = V.T(cand_pts[0])
            nx, ny = cam_side_n[0], -cam_side_n[1]   # svg normal toward the cameras

            def an_for(vx):
                return "start" if vx > 0.35 else "end" if vx < -0.35 else "middle"
            g = 14
            lab_svg.append(P.place("line of action: %s to %s" % tuple((labels.get(mark_owner.get(e_), human(e_)) if not isinstance(e_, (list, tuple)) else "(%s, %s)" % (_num(e_[0]), _num(e_[1]))) for e_ in (line[0], line[1])), q[0], q[1], "small",
                                   cands=[(-nx * g * s_, -ny * g * s_ + 4, an_for(-nx)) for s_ in (1, 2, 3)]))
            lab_svg.append(P.place("cameras stay on this side", q[0], q[1], "lbl",
                                   cands=[(nx * g * s_, ny * g * s_ + 4, an_for(nx)) for s_ in (1, 2, 3, 4)]))
    for text, a, shp in shape_labels:
        ys = [a[1]] + [ry0 + 18 + (ry1 - ry0 - 36) * f_ for f_ in (0.0, 1.0, 0.1, 0.9, 0.25, 0.75, 0.4, 0.6, 0.5)]
        sx0, sx1 = a[0] - 120, a[0] + 120
        if shp.get("rect"):
            sx0 = max(V.T((float(shp["rect"][0]), 0))[0], rx0) + 8
            sx1 = min(V.T((float(shp["rect"][2]), 0))[0], rx1) - 8
        xs_ = [a[0], (sx0 + a[0]) / 2, (sx1 + a[0]) / 2]
        lab_svg.append(P.place(text, a[0], a[1], "lbl", cands=[(xx - a[0], yy - a[1], "middle") for yy in ys for xx in xs_]))
    for nm, prp, a, r in prop_labels:
        if V.inside(prp["at"]):
            lab_svg.append(P.place(human(nm), a[0], a[1], "small", r=r * 0.7))
        else:
            e = V.edge_point(a, inset=14)
            cxw, cyw = (V.x0 + V.x1) / 2, (V.y0 + V.y1) / 2
            dist = math.hypot(prp["at"][0] - cxw, prp["at"][1] - cyw)
            lab_svg.append(P.place("%s, centre about %d m %s" % (human(nm), round(dist), compass(math.degrees(math.atan2(prp["at"][1] - cyw, prp["at"][0] - cxw)))),
                                   e[0], e[1], "small", r=4))
    # ----- one layer per shot (Grace, Nov 26 21:50): the sketch opens on one shot at a time, with that shot's camera and
    # cone, the people at their marks for that shot and the moves inside it. "Show all cameras" shows the layer above.
    cam_at = {it["name"]: it for it in items if it["kind"] == "cam"}
    cone_of = {kname: (at, pa, pb, high) for kname, cc, at, pa, pb, high in cam_items}
    shot_svg = []
    for s, c, lay, err in rows:
        kname = s["camera_setup"]
        Ps = Placer(W, H)
        for b_ in shared_boxes:               # the labels shown in both views (line, ground, props, sun) are kept clear
            Ps.block(*b_[:4], weight=0.5)
        g = ['<g class="L-shot" data-shot="%s">' % E(s["id"])]
        letter = L_OF.get(kname, "?")
        if kname in cone_of:
            at, pa, pb, high = cone_of[kname]
            pts = [V.T(at), V.T(pa), V.T(pb)]
            g.append('<g clip-path="url(#vclip)"><g class="camg cone hi" data-cam="%s"><polygon points="%s" class="fov nostroke%s"/>'
                     '<path d="M %s %s L %s %s L %s %s" class="fovedge%s"/></g></g>' % (
                         E(kname), " ".join("%s,%s" % (_num(x), _num(y)) for x, y in pts), " dashed" if high else "",
                         _num(pts[1][0]), _num(pts[1][1]), _num(pts[0][0]), _num(pts[0][1]), _num(pts[2][0]), _num(pts[2][1]), " dashed" if high else ""))
        people_g, label_g = [], []
        out_ids = {id(L) for L in frame_order(c, lay)[1]} if c is not None else set()
        for L in lay:
            role = ROLE_CLASS[roles.get(L["char"], "other")]
            num = numbers.get(L["char"], "?")
            q0 = (float(L["start"][0]), float(L["start"][1]))
            q1 = (float(L["end"][0]), float(L["end"][1]))
            a = V.T(q0)
            name = labels.get(L["char"], L["name"])
            outf = id(L) in out_ids
            if not V.inside(q0):
                e = V.edge_point(a, inset=16)
                wx = V.x0 + (e[0] - V.PADX) / k; wy = V.y1 - (e[1] - V.PADT) / k
                Ps.block_circle(e[0], e[1], R_GHOST + 1)
                people_g.append('<circle cx="%s" cy="%s" r="%d" class="%s"/><text x="%s" y="%s" class="pt pts" text-anchor="middle">%s</text>' % (
                    _num(e[0]), _num(e[1]), R_GHOST, role, _num(e[0]), _num(e[1] + 4), E(num)))
                label_g.append((("%s, about %d m beyond this edge" % (name, round(math.hypot(q0[0] - wx, q0[1] - wy)))) + (" (not in frame)" if outf else ""),
                                e[0], e[1], R_GHOST))
                continue
            if L["moves"] and math.hypot(q1[0] - q0[0], q1[1] - q0[1]) > 0.05:
                b = V.T(q1) if V.inside(q1) else V.edge_point(V.T(q1), inset=16)
                Lm = math.hypot(b[0] - a[0], b[1] - a[1])
                if Lm >= 2:
                    ux, uy = (b[0] - a[0]) / Lm, (b[1] - a[1]) / Lm
                    b0 = (a[0] + ux * (R_MAIN + 1), a[1] + uy * (R_MAIN + 1))
                    b1 = (b[0] - ux * (R_GHOST + 2), b[1] - uy * (R_GHOST + 2))
                    if math.hypot(b1[0] - b0[0], b1[1] - b0[1]) < 4:
                        b0, b1 = a, b
                    people_g.append('<path d="M %s %s L %s %s" class="path p-%s" marker-end="url(#ah-%s)"/>' % (_num(b0[0]), _num(b0[1]), _num(b1[0]), _num(b1[1]), role, role))
                    people_g.append('<circle cx="%s" cy="%s" r="%d" class="ghost g-%s"/><text x="%s" y="%s" class="ghostt" text-anchor="middle">%s</text>' % (
                        _num(b[0]), _num(b[1]), R_GHOST, role, _num(b[0]), _num(b[1] + 4), E(num)))
                    Ps.block_circle(b[0], b[1], R_GHOST + 1)
                    label_g.append(("ends here" + ("" if V.inside(q1) else ", beyond this edge"), b[0], b[1], R_GHOST))
            if isinstance(L.get("facing_deg"), (int, float)):
                people_g.append(tick(a, float(L["facing_deg"]), R_MAIN, 10, role))
            people_g.append('<circle cx="%s" cy="%s" r="%d" class="%s%s"/><text x="%s" y="%s" class="pt" text-anchor="middle">%s</text>' % (
                _num(a[0]), _num(a[1]), R_MAIN, role, " outframe" if outf else "", _num(a[0]), _num(a[1] + 5), E(num)))
            Ps.block_circle(a[0], a[1], R_MAIN + 2)
            label_g.insert(0, (name + (" (not in frame)" if outf else ""), a[0], a[1], R_MAIN))
        box = ""
        if kname in cam_at:
            it = cam_at[kname]
            cls = "cam" + (" camhi" if it["high"] else "") + (" camoff" if it["off"] else "")
            lead = ""
            if not it["off"] and math.hypot(it["x"] - it["tx"], it["y"] - it["ty"]) > 3:
                lead = '<line x1="%s" y1="%s" x2="%s" y2="%s" class="camlead"/><circle cx="%s" cy="%s" r="3.5" class="camdot"/>' % (
                    _num(it["tx"]), _num(it["ty"]), _num(it["x"]), _num(it["y"]), _num(it["tx"]), _num(it["ty"]))
            box = ('<g class="camg box hi" data-cam="%s">%s<rect x="%s" y="%s" width="%d" height="%d" rx="6" class="%s"/>'
                   '<text x="%s" y="%s" class="camt" text-anchor="middle">%s</text></g>') % (
                       E(kname), lead, _num(it["x"] - BOX / 2), _num(it["y"] - BOX / 2), BOX, BOX, cls, _num(it["x"]), _num(it["y"] + 5.5), letter)
            Ps.block_circle(it["x"], it["y"], BOX / 2 + 2)
            if it["off"]:
                wx = V.x0 + (it["tx"] - V.PADX) / k; wy = V.y1 - (it["ty"] - V.PADT) / k
                label_g.append(("%s: %d m off" % (letter, round(math.hypot(it["at"][0] - wx, it["at"][1] - wy))), it["x"], it["y"], BOX / 2))
            elif it["high"]:
                label_g.append(("%s: %s m up" % (letter, fmt_s(float(it["cc"].get("height")))), it["x"], it["y"], BOX / 2))
        cap = "%s · camera %s · %s" % (s["id"], letter, " · ".join(x for x in [kname, str(s.get("framing") or "").split(",")[0].strip()] if x))
        g.append('<g clip-path="url(#vclip)">' + "".join(x for x in people_g if 'class="path' in x) + '</g>')
        g += [x for x in people_g if 'class="path' not in x]
        g.append(box)
        for txt_, x_, y_, r_ in label_g:
            g.append(Ps.place(txt_, x_, y_, "small who", r=r_))
        g.append('<text x="%s" y="%s" class="lbl shotcap">%s</text>' % (_num(rx0 + 8), _num(ry1 - 10), E(cap)))   # bottom left, clear of the sun and the north edge
        if err:
            g.append('<text x="%s" y="%s" class="small">Blocking error: %s</text>' % (_num(rx0 + 8), _num(ry1 - 28), E(err)))
        g.append("</g>")
        shot_svg.append("".join(g))

    # scale bar and north, below the sketch
    sb = 1.0
    for cand in (0.5, 1, 2, 5, 10, 20, 50):
        if cand * k <= 150:
            sb = cand
    y_sb = ry1 + 44
    foot = ['<line x1="%s" y1="%s" x2="%s" y2="%s" class="scale"/>' % (_num(rx0 + 4), _num(y_sb), _num(rx0 + 4 + sb * k), _num(y_sb)),
            '<text x="%s" y="%s" class="small" text-anchor="middle">%s m</text>' % (_num(rx0 + 4 + sb * k / 2), _num(y_sb - 8), fmt_s(sb)),
            '<g transform="translate(%s %s)"><line x1="0" y1="14" x2="0" y2="-12" class="scale"/><polygon points="0,-20 -6,-6 6,-6" class="ink"/>'
            '<text x="0" y="30" class="small" text-anchor="middle">N</text></g>' % (_num(rx1 - 14), _num(ry1 + 32))]

    title = scene.get("title") or human(sid).capitalize()
    desc = "Top-down sketch of %s, north up. %d camera spots lettered in shot order, %d people." % (title, len(cam_items), len(track))
    svg_doc = ['<svg viewBox="0 0 %d %d" role="img" aria-labelledby="sk-t sk-d" xmlns="http://www.w3.org/2000/svg"%s>' % (W, H, ' class="many"' if len(cam_items) > 4 else ""),
               '<title id="sk-t">Top-down sketch of %s</title><desc id="sk-d">%s</desc>' % (E(title), E(desc))]
    svg_doc += svg + sun_svg + ['<g clip-path="url(#vclip)" class="L-all">'] + mv_svg + ['</g>']
    # boxes drawn below people, labels on top of all; the all-cameras layer, then one layer per shot
    svg_doc += ['<g class="L-all">'] + box_svg + person_svg + chip_svg + lab_all + who_svg + ['</g>'] + shot_svg
    svg_doc += edge_svg + lab_svg + foot + ["</svg>"]
    svg_html = "\n".join(svg_doc)

    # ---------------------------------------------------------------- legend
    leg = []
    for ch in order:
        if ch not in track:
            continue
        role = roles.get(ch, "other")
        ent = track[ch]
        first_s, firstL = ent[0]
        fm = mark_at(scene, firstL["start"])
        mv = ["%s (%s to %s)" % (sid_, human(mark_at(scene, L["start"]) or "a point"), human(mark_at(scene, L["end"]) or "a point")) for sid_, L in ent if L["moves"]]
        txt = "<strong>%s %s</strong>%s. First at %s in %s." % (
            E(numbers[ch]), E(labels[ch]), (" " + E(_extra_name(cast[ch], labels[ch]))) if str(cast[ch]) != labels[ch] else "",
            "the <code>%s</code> mark" % E(fm) if fm else "a point on the plan", E(first_s))
        txt += (" Moves in " + E("; ".join(mv)) + ".") if mv else " Does not move inside a shot."
        if ch in chips:
            txt += " Some marks are beyond the sketch: the chip on the edge says how far."
        leg.append('<li><span class="sw" style="background:var(%s)"></span>%s</li>' % (ROLE_VAR[role], txt))
    leg.append('<li><span class="sw" style="background:transparent;border:1.5px dashed var(--muted)"></span>The solid dot is where each person is first; dashed circles with the same number are their later marks, labelled with the shots. The small triangle shows where they face. Dashed arrows are moves inside a shot.</li>')
    if line:
        side_word = compass(math.degrees(math.atan2(cam_side_n[1], cam_side_n[0]))) if cam_side_n else ""
        lr = _line_screen_rule(scene, line, cams, aspect, LN)
        desc = "The dashed line is the line of action" if axis_segment else "The line of action is outside this sketch crop"
        txt = "%s, from <code>%s</code> to <code>%s</code>. " % (desc, E(line[0]), E(line[1]))
        if line_ok:
            txt += "Cameras %s are on the other side of it; check that it is meant." % E(", ".join(L_OF[x] for x in line_ok))
        else:
            txt += "All %d cameras are on the %s side." % (len(cams), E(side_word))
        if lr:
            txt += " " + E(lr)
        leg.append('<li><span class="sw" style="background:var(--cam)"></span>%s</li>' % txt)
    camli = []
    for kname, cc, at, a, off, high in cam_boxes:
        bits = ["%smm" % fmt_s(float(cc.get("lens", 35))), "%s m high" % fmt_s(float(cc.get("height", 1.6)))]
        if cc.get("tilt"):
            bits.append("tilted %s %s" % ("down" if float(cc["tilt"]) < 0 else "up", fmt_s(abs(float(cc["tilt"])))))
        bits.append("facing " + compass(cc["facing"]))
        if off:
            bits.append("beyond the sketch")
        ss = shots_of.get(kname) or []
        camli.append('<li><strong>%s</strong> <code>%s</code> · %s. %s</li>' % (
            L_OF[kname], E(kname), E(", ".join(bits)), ("Shot%s %s." % ("s" if len(ss) > 1 else "", E(", ".join(ss)))) if ss else "No shot uses it."))
    n_marks = len(scene.get("marks") or {})
    n_props = len(placed_props(scene))
    if shapes:
        geo = "The ground and walls come from the scene's <code>shapes</code> in scenes.yaml. Props are a centre and a radius only, so they are dashed circles."
    else:
        geo = ("scenes.yaml has marks, props and cameras for this scene but no shapes for the ground, walls or water, so none are drawn. "
               "Props are a centre and a radius only, so they are dashed circles. Add a <code>shapes</code> list to the scene to draw them.")
    geo += " Cones show the lens width for %s; their length stops just past the farthest person that camera sees." % E(aspect)
    legend_html = ('<div class="card legend"><h3>How to read it</h3><ul>%s</ul><h3>Camera spots</h3><ul>%s</ul><p class="note">%s</p>'
                   '<p class="note">The sketch shows one shot at a time: its camera and cone, and where each person stands in that shot. '
                   'Use the arrow keys or click a shot row to step through the shots; "Show all cameras" puts every spot and mark on one view.</p></div>') % (
                       "".join(leg), "".join(camli), geo)

    # ---------------------------------------------------------------- shot table
    trs = []
    lines_for = []
    for s, c, lay, err in rows:
        setup = s["camera_setup"]
        dur = ""
        t = s.get("time")
        if isinstance(t, (list, tuple)) and len(t) == 2:
            try:
                dur = "%s s" % fmt_s(float(t[1]) - float(t[0]))
            except (TypeError, ValueError):
                dur = ""
        spot_small = " · ".join(x for x in [setup, s.get("framing") or "", ("camera " + str(s.get("camera"))) if s.get("camera") else "", dur] if x)
        if err:
            frame_cell = '<span class="err">Blocking error: %s</span>' % E(err)
            look_cell = start_cell = end_cell = ""
        else:
            ftxt, _ = in_frame_text(c, lay, labels)
            frame_cell = "<br>".join(E(x) for x in ftxt)
            if s.get("composition"):
                frame_cell += "<small>Shot list says: %s</small>" % E(s["composition"])
            inside, outside = frame_order(c, lay)
            look_cell = "<br>".join(E(look_text(scene, s, L, labels, mark_owner)) for L in inside) or "Nobody in frame."
            emo = s.get("emotion")
            if isinstance(emo, dict) and emo:
                look_cell += "<small>Emotion: %s</small>" % E("; ".join("%s %s" % (labels.get(kk, kk), vv) for kk, vv in emo.items()))
            elif emo:
                look_cell += "<small>Emotion: %s</small>" % E(emo)
            stf = re.sub(r"^\s*\S+\.(png|jpe?g|webp)\s*:\s*", "", str(s.get("start_frame") or ""), flags=re.I).strip()
            start_cell = E(stf or s.get("subject_action") or "")
            sm = ["%s at %s" % (labels.get(L["char"], L["name"]), mark_at(scene, L["start"]) or "a point (%s, %s)" % (fmt_s(L["start"][0]), fmt_s(L["start"][1]))) for L in lay]
            if sm:
                start_cell += "<small>Marks: %s.</small>" % E("; ".join(sm))
            enf = str(s.get("end_frame") or "").strip()
            if enf and not enf.lower().startswith("none"):
                end_cell = E(re.sub(r"^\s*\S+\.(png|jpe?g|webp)\s*:\s*", "", enf, flags=re.I))
            else:
                end_cell = E(s.get("subject_action") or "")
                if enf:
                    end_cell += "<small>No end still (%s).</small>" % E(re.sub(r"^none\s*:?\s*", "", enf, flags=re.I) or "first frame only")
            em = ["%s at %s" % (labels.get(L["char"], L["name"]), mark_at(scene, L["end"]) or "a point") for L in lay if L["moves"]]
            if em:
                end_cell += "<small>Ends on: %s.</small>" % E("; ".join(em))
            lines_for.append((s, c, lay))
        feel = E(s.get("intent") or "")
        trs.append('<tr data-cam="%s" data-shot="%s" tabindex="0"><td class="shot">%s</td><td class="spot">%s<small>%s</small></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td class="feel">%s</td></tr>' % (
            E(setup), E(s["id"]), E(s["id"]), L_OF.get(setup, "?"), E(spot_small), frame_cell, look_cell, start_cell, end_cell, feel))
    table_html = ('<div class="tablewrap" tabindex="0" role="region" aria-label="Shot table, scrolls sideways on small screens"><table><thead><tr>'
                  '<th>Shot</th><th>Spot</th><th>In frame, and which side</th><th>Looking at</th><th>Starts with</th><th>Ends with</th><th>Feeling (you)</th>'
                  '</tr></thead><tbody>%s</tbody></table></div>') % "\n".join(trs)

    # ---------------------------------------------------------------- decisions (from the data)
    flags = _flags_for(all_scenes, shots, names, [s["id"] for s in sh])
    dec = []
    if line:
        if line_ok:
            dec.append("<li><strong>The line.</strong> Open. Cameras %s are across the line from %s to %s; set <code>cross_line: true</code> on the shot if it is meant.</li>" % (
                E(", ".join("%s (%s)" % (L_OF[x], x) for x in line_ok)), E(LN(line[0])), E(LN(line[1]))))
        else:
            dec.append("<li><strong>The line.</strong> Settled. It runs from %s to %s, and all %d cameras stay on the %s side. %s</li>" % (
                E(LN(line[0])), E(LN(line[1])), len(cams), E(compass(math.degrees(math.atan2(cam_side_n[1], cam_side_n[0])))), E(_line_screen_rule(scene, line, cams, aspect, LN) or "")))
    else:
        dec.append("<li><strong>The line.</strong> Open. scenes.yaml has no <code>line</code> for this scene, so nothing checks the 180 degree rule.</li>")
    if isinstance(sun, dict) and sun.get("bearing") is not None:
        dec.append("<li><strong>%s.</strong> Settled. Bearing %s, %s, one fixed position for every shot (scenes.yaml).</li>" % (
            "Key light" if sun.get("source") else "Sun", E(fmt_s(float(sun["bearing"]))), E(sun.get("elevation", "elevation not set"))))
    else:
        dec.append("<li><strong>Sun or key light.</strong> Open. No <code>sun</code> in scenes.yaml for this scene.</li>")
    opn = [f_ for f_ in flags if f_[2] == "open"]
    if opn:
        dec.append("<li><strong>Blocking flags.</strong> Open: %d to fix or accept with <code>flags_ok</code>. %s</li>" % (
            len(opn), E(" ".join("%s: %s." % (i, m.rstrip(".")) for i, m, _ in opn))))
    else:
        dec.append("<li><strong>Blocking flags.</strong> Settled. None open%s.</li>" % (
            " (%d accepted or marked fine if intended, listed at the end)" % len(flags) if flags else ""))
    n_int = sum(1 for s in sh if (s.get("intent") or "").strip())
    if n_int:
        dec.append("<li><strong>Feelings.</strong> %s. Your feeling line is set on %d of %d shots; the last column shows it.</li>" % (
            "Settled" if n_int == len(sh) else "Partly open", n_int, len(sh)))
    else:
        dec.append("<li><strong>Feelings.</strong> Still open. The last column of the shot table is empty on purpose, for you to fill in (Studio's feeling line on each shot).</li>")
    dec.append("<li><strong>Geography.</strong> %s</li>" % ("Ground and walls drawn from <code>shapes</code>." if shapes else
                                                         "Only marks, %d props and the cameras are in the data; no walls or ground are drawn rather than guessed." % n_props))
    decide_html = '<details class="card decide"><summary><strong>Planning decisions</strong> · %d items</summary><ol>%s</ol></details>' % (len(dec), "".join(dec))

    # ---------------------------------------------------------------- prompt blocks
    pb = []
    for s, c, lay in lines_for:
        sid_ = s["id"]
        layout = B.prompt_line(c, lay)
        refs = s.get("refs") or []
        chips_html = ('<div class="refs" aria-label="References to attach">%s</div>' % "".join('<span class="chip">%s</span>' % E(r) for r in refs)) if refs else ""
        inside, outside = frame_order(c, lay)
        chk = []
        for L in inside:
            lab_ = labels.get(L["char"], L["name"])
            t_ = "%s %s %s, %s" % (lab_, "are" if _plural(lab_) else "is", where_words(L["side"]), size_words(L["depth"]))
            if L.get("facing") and isinstance(L["facing"], str):
                t_ += ", " + L["facing"]
            chk.append("<li>%s.</li>" % E(t_))
        for L in outside:
            lab_ = labels.get(L["char"], L["name"])
            chk.append("<li>%s %s not in the frame (%s).</li>" % (E(lab_), "are" if _plural(lab_) else "is", E(L["side"])))
        block = ['<div class="pblock"><h3>%s · spot %s · %s</h3>' % (E(sid_), L_OF.get(s["camera_setup"], "?"), E(s.get("beat") or "")), chips_html,
                 '<div class="promptbox"><pre id="lay-%s">%s</pre></div>' % (E(sid_), E(layout)),
                 '<div class="row"><button type="button" data-copy="lay-%s">Copy layout line</button><span class="cstatus" role="status" aria-live="polite"></span></div>' % E(sid_)]
        mp = (s.get("motion_prompt") or "").strip()
        if mp:
            block += ['<div class="promptbox"><pre id="mo-%s">%s</pre></div>' % (E(sid_), E(mp)),
                      '<div class="row"><button type="button" data-copy="mo-%s">Copy video prompt</button><span class="cstatus" role="status" aria-live="polite"></span></div>' % E(sid_)]
        else:
            block.append('<p class="note">No video prompt yet: the Seedance engineer writes it before clips.</p>')
        if chk:
            block.append('<h4>Approve the still when</h4><ul class="check">%s</ul>' % "".join(chk))
        block.append("</div>")
        pb.append("".join(block))
    prompts_html = ('<section aria-labelledby="pr-h"><h2 id="pr-h">3. Prompt blocks</h2><p>The layout line for each still comes from the same projection as the table. '
                    'Paste it into the still prompt with the references shown.</p>%s</section>') % "\n".join(pb)

    # ---------------------------------------------------------------- continuity card
    if flags:
        tag = {"open": "to fix", "warn": "fine if intended", "ok": "accepted (flags_ok)"}
        cont = "".join("<li><strong>%s</strong> %s <small>(%s)</small></li>" % (E(i), E(m), tag[st]) for i, m, st in flags)
    else:
        cont = "<li>No flags.</li>"
    cont_html = ('<section class="card" aria-labelledby="cc-h"><h2 id="cc-h">Continuity checks</h2><p class="note">From <code>blocking.py</code>, the same check as '
                 '<code>lgc.py blocking</code>: mark jumps, crossing the line, screen-side flips, people out of frame, first appearances too far away.</p><ul class="check">%s</ul></section>') % cont

    # ---------------------------------------------------------------- page
    ids = [s["id"] for s in sh]
    span = ("shots %s to %s" % (ids[0], ids[-1])) if len(ids) > 1 else ("shot %s" % ids[0] if ids else "no shots yet")
    eyebrow = "%s · scene sheet · %s · %s · %s" % (pr.get("title") or pr.get("id") or "", sid, span, aspect)
    lede = (str(scene.get("summary")).strip() + " ") if scene.get("summary") else ""
    lede += "%d shots · %d camera spots · %d people or groups." % (len(sh), len(used), len(track))
    body = ['<div class="wrap">',
            '<header><div class="eyebrow">%s</div><h1>%s</h1><p class="lede">%s</p></header>' % (E(eyebrow), E(title), lede),
            '<section aria-labelledby="sk-h"><h2 id="sk-h">1. Top-down sketch</h2>'
            '<div class="stepper row" role="group" aria-label="Step through the shots"><button type="button" id="shprev" aria-label="Previous shot">&#8592; Previous</button>'
            '<span id="shnow" class="shnow" role="status" aria-live="polite"></span><button type="button" id="shnext" aria-label="Next shot">Next &#8594;</button>'
            '<button type="button" id="shall" class="ghostbtn" aria-pressed="false">Show all cameras</button>'
            '<span class="note">Arrow keys step through the shots.</span></div>'
            '<div class="sketchwrap"><div class="card sketch">%s</div>%s</div></section>' % (svg_html, legend_html),
            decide_html,
            '<section aria-labelledby="st-h"><h2 id="st-h">2. Shot table</h2><p class="note">Click a row to show that shot on the sketch. '
            '<span id="camstatus" role="status" aria-live="polite"></span></p>%s</section>' % table_html,
            prompts_html, cont_html, "</div>"]
    return PAGE_HEAD.replace("__TITLE__", E("%s · scene sheet · %s" % (pr.get("title") or "", title))) + "\n".join(body) + PAGE_JS + "</body>\n</html>\n"


def _plural(label):
    w = re.findall(r"[A-Za-z]+", str(label))
    return bool(w) and w[-1].lower().endswith("s") and not w[-1].lower().endswith("ss")


def _extra_name(full, label):
    """The rest of a cast name after its short label: 'she (the woman in red)' -> '(the woman in red)'."""
    full = str(full)
    return full[len(label):].strip() if full.startswith(label) and full[len(label):].strip() else "(" + full + ")"


def _line_screen_rule(scene, line, cams, aspect, LN=None):
    """'From every camera, him is left of hunters on screen' when that holds for every camera that sees both sides."""
    try:
        A, Bm = B.pos(scene, line[0]), B.pos(scene, line[1])
    except KeyError:
        return ""
    rel = set()
    for cc in cams.values():
        c = dict(cc); c.setdefault("aspect", aspect)
        ua, _, _ = B.project(c, A)
        ub, _, _ = B.project(c, Bm)
        if ua is None or ub is None:
            # one end behind the camera: compare bearings instead
            yaw = math.radians(c["facing"])
            ra = (A[0] - c["at"][0]) * math.sin(yaw) - (A[1] - c["at"][1]) * math.cos(yaw)
            rb = (Bm[0] - c["at"][0]) * math.sin(yaw) - (Bm[1] - c["at"][1]) * math.cos(yaw)
            rel.add("L" if ra < rb else "R")
        else:
            rel.add("L" if ua < ub else "R")
    if rel == {"L"}:
        return "So from every camera %s is screen left of %s." % ((LN or human)(line[0]), (LN or human)(line[1]))
    if rel == {"R"}:
        return "So from every camera %s is screen right of %s." % ((LN or human)(line[0]), (LN or human)(line[1]))
    return ""


def _flags_for(all_scenes, shots, names, ids):
    """blocking.check for this scene's shots: (shot, message, 'open' | 'warn' | 'ok'), the way lgc._flag_list counts them."""
    try:
        iss = B.check(all_scenes, shots, names)
    except Exception:
        return []
    by = {s["id"]: s for s in shots}
    out = []
    for i, m in iss:
        if i not in ids:
            continue
        if "fine if intended" in str(m):
            out.append((i, str(m), "warn")); continue
        fo = (by.get(i) or {}).get("flags_ok")
        ok = fo is True or (isinstance(fo, list) and any(str(w) in str(m) for w in fo))
        out.append((i, str(m), "ok" if ok else "open"))
    return out


def sheets_for(d, p, shots, scene=None, today=None):
    """{scene id: html} for every scene in the project's scenes.yaml (or only `scene`)."""
    aspect = p.get("_aspect") or "9:16"
    scenes = B.load_scenes(d, aspect=p["_aspect"] if p.get("_version") else None)
    out = {}
    for sid, sc in scenes.items():
        if scene and sid != scene:
            continue
        asp = aspect if p.get("_version") else sc.get("aspect") or next((c.get("aspect") for c in (sc.get("cameras") or {}).values()), aspect)
        out[sid] = build_scene(p, sc, shots, scenes, asp, today=today)
    return out


def out_path(d, sid):
    return os.path.join(d, "structure", "scene-sheet-%s.html" % re.sub(r"[^A-Za-z0-9_.-]+", "-", str(sid)))


# ---------------------------------------------------------------- page template: the QIONGQI sheet's CSS, unchanged, plus a marked block of additions
PAGE_HEAD = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;700&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@500&display=swap" rel="stylesheet">
<style>
/* Layout idea: a working call sheet. Narrow reading column, sketch first, wide table, prompt block last. */
:root {
  --paper: #f4f2f7;
  --card: #ffffff;
  --ink: #1d1a26;
  --muted: #5e5a6d;
  --line: #d6d2e0;
  --ivy: #6b3fa0;
  --men: #a04a2a;
  --cam: #0b7a86;
  --warm: #c98a1b;
  --floor: #e7e3ef;
  --wall: #c9c3d6;
  --him: #4a5b73;
  --water: #9fc3d6;
  --font-display: "Bricolage Grotesque", "Helvetica Neue", Arial, "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Noto Sans SC", "Microsoft YaHei", sans-serif;
  --font-body: "IBM Plex Sans", system-ui, -apple-system, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Noto Sans SC", "Microsoft YaHei", sans-serif;
  --font-mono: "IBM Plex Mono", ui-monospace, Menlo, "PingFang SC", "Noto Sans CJK SC", monospace;
  color-scheme: light;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --paper: #14121b; --card: #1c1927; --ink: #ece9f4; --muted: #a29db4; --line: #38334a;
    --ivy: #b48cf0; --men: #e08b62; --cam: #4cc3d1; --warm: #e8b04a; --floor: #211e2e; --wall: #2f2a40;
    --him: #a7b6cc; --water: #2c4656;
    color-scheme: dark;
  }
}
:root[data-theme="dark"] {
  --paper: #14121b; --card: #1c1927; --ink: #ece9f4; --muted: #a29db4; --line: #38334a;
  --ivy: #b48cf0; --men: #e08b62; --cam: #4cc3d1; --warm: #e8b04a; --floor: #211e2e; --wall: #2f2a40;
  --him: #a7b6cc; --water: #2c4656;
  color-scheme: dark;
}
* { box-sizing: border-box; }
html { background: var(--paper); }
body { margin: 0; background: var(--paper); color: var(--ink); font-family: var(--font-body); font-size: 16px; line-height: 1.55; }
.wrap { max-width: 1040px; margin: 0 auto; padding: 32px 20px 72px; display: flex; flex-direction: column; gap: 36px; }
header { display: flex; flex-direction: column; gap: 8px; }
.eyebrow { font-family: var(--font-mono); font-size: 13px; color: var(--muted); letter-spacing: .04em; }
h1 { font-family: var(--font-display); font-size: clamp(30px, 5vw, 44px); line-height: 1.05; margin: 0; text-wrap: balance; }
h2 { font-family: var(--font-display); font-size: 24px; margin: 0 0 4px; text-wrap: balance; }
p { margin: 0; max-width: 68ch; }
.lede { color: var(--muted); max-width: 68ch; }
section { display: flex; flex-direction: column; gap: 14px; }
.card { background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 18px 20px; }
.decide { border-left: 4px solid var(--warm); }
.decide ol { margin: 8px 0 0; padding-left: 20px; display: flex; flex-direction: column; gap: 8px; }
.decide li { max-width: 72ch; }
.sketchwrap { display: grid; grid-template-columns: minmax(0, 1.5fr) minmax(0, 1fr); gap: 20px; align-items: start; }
@media (max-width: 820px) { .sketchwrap { grid-template-columns: 1fr; } }
.sketch { padding: 10px; }
.sketch svg { width: 100%; height: auto; display: block; }
.legend { display: flex; flex-direction: column; gap: 10px; font-size: 15px; }
.legend h3 { font-family: var(--font-display); font-size: 17px; margin: 0; }
.legend ul { margin: 0; padding-left: 18px; display: flex; flex-direction: column; gap: 6px; }
.sw { display: inline-block; width: 12px; height: 12px; border-radius: 50%; margin-right: 6px; vertical-align: -1px; }
/* svg styling through tokens */
.floor { fill: var(--floor); }
.wall { fill: var(--wall); }
.street { fill: var(--warm); opacity: .35; }
.lbl { font: 600 12px var(--font-body); fill: var(--muted); letter-spacing: .05em; }
.small { font: 500 12px var(--font-body); fill: var(--muted); }
.prop { fill: none; stroke: var(--muted); stroke-width: 1.5; stroke-dasharray: 3 3; }
.lamp { fill: var(--warm); }
.lampglow { fill: var(--warm); opacity: .16; }
.scale { stroke: var(--muted); stroke-width: 2; }
.ink { fill: var(--muted); }
.axis { stroke: var(--ink); stroke-width: 1.5; stroke-dasharray: 6 4; opacity: .55; }
.axis2 { stroke: var(--ink); stroke-width: 1; stroke-dasharray: 2 6; opacity: .35; }
.fov { fill: var(--cam); opacity: .10; stroke: var(--cam); stroke-width: 1; stroke-opacity: .55; }
.fov.dashed { stroke-dasharray: 5 4; opacity: .07; }
.cam { fill: var(--card); stroke: var(--cam); stroke-width: 2.5; }
.camhi { stroke-dasharray: 4 3; }
.camt { font: 700 15px var(--font-mono); fill: var(--cam); }
.ivy { fill: var(--ivy); }
.man { fill: var(--men); }
.face { opacity: .95; }
.ivyf { fill: var(--ivy); }
.manf { fill: var(--men); }
.pt { font: 700 15px var(--font-mono); fill: #fff; }
.ghost { fill: none; stroke: var(--muted); stroke-width: 1.5; stroke-dasharray: 3 3; }
.ghostt { font: 600 12px var(--font-mono); fill: var(--muted); }
.push { fill: none; stroke: var(--muted); stroke-width: 1.5; stroke-dasharray: 2 3; }
.fov.pov { fill: var(--warm); stroke: var(--warm); opacity: .12; stroke-dasharray: 2 3; }
.povt { font: 700 12px var(--font-mono); fill: var(--warm); }
.girl { fill: var(--warm); }
.girlarrow { stroke: var(--warm); stroke-width: 2; }
.path { fill: none; stroke: var(--men); stroke-width: 2; stroke-dasharray: 5 4; }
/* table */
.tablewrap { overflow-x: auto; border: 1px solid var(--line); border-radius: 10px; background: var(--card); }
table { border-collapse: collapse; width: 100%; min-width: 1000px; font-size: 14.5px; }
td:nth-child(3), td:nth-child(5), td:nth-child(6) { min-width: 190px; }
th, td { text-align: left; vertical-align: top; padding: 12px 14px; border-bottom: 1px solid var(--line); }
th { font-family: var(--font-mono); font-size: 12px; font-weight: 500; text-transform: uppercase; letter-spacing: .05em; color: var(--muted); background: color-mix(in srgb, var(--card) 85%, var(--line)); position: sticky; top: 0; }
tr:last-child td { border-bottom: 0; }
td.shot { font-family: var(--font-mono); font-weight: 500; font-size: 16px; white-space: nowrap; }
td.spot { font-family: var(--font-mono); font-weight: 500; color: var(--cam); min-width: 150px; max-width: 170px; }
td.spot small { font-family: var(--font-body); font-weight: 400; }
td:nth-child(4) { min-width: 170px; }
td small { display: block; color: var(--muted); margin-top: 4px; font-size: 13px; }
td.feel { min-width: 130px; background-image: repeating-linear-gradient(transparent 0 25px, var(--line) 25px 26px); }
.note { color: var(--muted); font-size: 14.5px; max-width: 80ch; }
/* prompt */
.refs { display: flex; flex-wrap: wrap; gap: 8px; }
.chip { font-family: var(--font-mono); font-size: 13px; padding: 4px 10px; border: 1px solid var(--line); border-radius: 999px; background: var(--card); }
.promptbox { position: relative; }
pre { margin: 0; white-space: pre-wrap; overflow-wrap: anywhere; font-family: var(--font-mono); font-size: 13.5px; line-height: 1.6; background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 18px 20px 18px; }
button { font: 600 14px var(--font-body); color: var(--paper); background: var(--ink); border: 0; border-radius: 8px; padding: 9px 16px; cursor: pointer; align-self: flex-start; }
button:hover { background: var(--cam); }
button:focus-visible, a:focus-visible { outline: 3px solid var(--warm); outline-offset: 2px; }
.check { margin: 0; padding-left: 20px; display: flex; flex-direction: column; gap: 6px; }
.row { display: flex; gap: 12px; align-items: center; flex-wrap: wrap; }
#status { font-size: 14px; color: var(--muted); }
/* ---- additions for Studio's generated sheets (lgc.py scenesheet): per-person colours, highlight on click ---- */
.her { fill: var(--ivy); } .herf { fill: var(--ivy); }
.him { fill: var(--him); } .himf { fill: var(--him); }
.foe { fill: var(--men); } .foef { fill: var(--men); }
.oth { fill: var(--warm); } .othf { fill: var(--warm); }
.ghost.g-her { stroke: var(--ivy); } .ghost.g-him { stroke: var(--him); } .ghost.g-foe { stroke: var(--men); } .ghost.g-oth { stroke: var(--warm); }
.ghostt.t-her { fill: var(--ivy); } .ghostt.t-him { fill: var(--him); } .ghostt.t-foe { fill: var(--men); } .ghostt.t-oth { fill: var(--warm); }
.path.p-her { stroke: var(--ivy); } .path.p-him { stroke: var(--him); } .path.p-foe { stroke: var(--men); } .path.p-oth { stroke: var(--warm); }
.pt.pts { font-size: 12px; }
.water { fill: var(--water); opacity: .6; }
.small.who { fill: var(--ink); font-weight: 600; }
.camoff { stroke-dasharray: 2 2; }
.camg.box { cursor: pointer; }
.camlead { stroke: var(--cam); stroke-width: 1.2; opacity: .8; }
.camdot { fill: var(--cam); }
svg.many .fov { opacity: 1; fill-opacity: .045; }
svg.many .fov.dashed { fill-opacity: .03; }
.fov.nostroke { stroke: none; }
.fovedge { fill: none; stroke: var(--cam); stroke-width: 1; stroke-opacity: .55; }
.fovedge.dashed { stroke-dasharray: 5 4; }
svg.many .fovedge { stroke-opacity: .35; }
svg.focus .camg.cone:not(.hi) .fovedge { stroke-opacity: .08; }
.camg.cone.hi .fovedge { stroke-opacity: .9; stroke-width: 2; }
.camg.box:focus-visible rect { outline: none; stroke: var(--warm); }
svg.focus .camg.cone:not(.hi) .fov { opacity: 1; fill-opacity: .012; stroke-opacity: .10; }
.camg.cone.hi .fov { opacity: 1; fill-opacity: .28; stroke-width: 2; stroke-opacity: .9; }
.camg.box.hi .cam { fill: var(--cam); }
.camg.box.hi .camt { fill: var(--card); }
tr[data-cam] { cursor: pointer; }
tr[data-cam].hi td { background-color: color-mix(in srgb, var(--cam) 12%, var(--card)); }
tr[data-cam]:focus-visible { outline: 3px solid var(--warm); outline-offset: -3px; }
.legend code, .note code, .decide code { font-family: var(--font-mono); font-size: .9em; }
.pblock { display: flex; flex-direction: column; gap: 10px; padding-top: 6px; }
.pblock h3 { font-family: var(--font-display); font-size: 18px; margin: 8px 0 0; }
.pblock h4 { font-family: var(--font-display); font-size: 15px; margin: 4px 0 0; }
.cstatus, #camstatus { font-size: 14px; color: var(--muted); }
.err { color: var(--men); font-weight: 600; }
/* one shot at a time (Nov 26): the sketch shows one L-shot layer; "Show all cameras" shows the L-all layer instead */
.sketch svg .L-shot { display: none; }
.sketch svg.mode-shot .L-all { display: none; }
.sketch svg.mode-shot .L-shot.on { display: inline; }
.outframe { opacity: .45; }
.shotcap { fill: var(--cam); font-size: 13px; }
.stepper { margin: 0 0 12px; }
.shnow { font: 600 15px var(--font-body); color: var(--ink); min-width: 15ch; }
button.ghostbtn { background: transparent; color: var(--ink); box-shadow: inset 0 0 0 1.5px var(--ink); }
button.ghostbtn[aria-pressed="true"] { background: var(--cam); color: var(--paper); box-shadow: none; }
tr[data-shot].cur td { background-color: color-mix(in srgb, var(--cam) 16%, var(--card)); }
tr[data-shot].cur td.shot { box-shadow: inset 4px 0 0 var(--cam); }
</style>
</head>
<body>
"""

PAGE_JS = r"""
<script>
(function () {
  var svg = document.querySelector(".sketch svg");
  var status = document.getElementById("camstatus");
  var on = "";
  function pick(cam, letter) {
    on = (on === cam) ? "" : cam;
    if (svg) {
      svg.classList.toggle("focus", !!on);
      svg.querySelectorAll(".camg").forEach(function (g) { g.classList.toggle("hi", g.getAttribute("data-cam") === on); });
    }
    document.querySelectorAll("tr[data-cam]").forEach(function (r) { r.classList.toggle("hi", r.getAttribute("data-cam") === on); });
    if (status) status.textContent = on ? ("Camera " + letter + " (" + on + ") is lit on the sketch.") : "";
  }
  function letterOf(cam) {
    var t = svg && svg.querySelector('.camg.box[data-cam="' + cam + '"] text');
    return t ? t.textContent : "";
  }
  // one shot at a time: arrow keys, the buttons and the table rows step through the shots; #S03 opens at S03
  var rows = Array.prototype.slice.call(document.querySelectorAll("tr[data-shot]"));
  var ids = rows.map(function (r) { return r.getAttribute("data-shot"); });
  var cur = -1, all = false;
  var now = document.getElementById("shnow"), allb = document.getElementById("shall");
  function show(i, fromHash) {
    if (!ids.length || !svg) return;
    cur = (i + ids.length) % ids.length; all = false;
    svg.classList.add("mode-shot");
    svg.querySelectorAll(".L-shot").forEach(function (g) { g.classList.toggle("on", g.getAttribute("data-shot") === ids[cur]); });
    rows.forEach(function (r, j) { r.classList.toggle("cur", j === cur); });
    var cam = rows[cur].getAttribute("data-cam");
    if (now) now.textContent = ids[cur] + " · camera " + letterOf(cam) + " · " + (cur + 1) + " of " + ids.length;
    if (allb) allb.setAttribute("aria-pressed", "false");
    if (!fromHash && history.replaceState) history.replaceState(null, "", "#" + ids[cur]);
  }
  function showAll() {
    if (!svg) return;
    all = !all;
    if (!all) { show(cur < 0 ? 0 : cur); return; }
    svg.classList.remove("mode-shot");
    rows.forEach(function (r) { r.classList.remove("cur"); });
    if (now) now.textContent = "All " + ids.length + " shots, every camera";
    if (allb) allb.setAttribute("aria-pressed", "true");
  }
  function fromHash() {
    var h = decodeURIComponent((location.hash || "").replace(/^#/, ""));
    var j = ids.indexOf(h);
    if (j < 0) j = ids.map(function (x) { return x.toUpperCase(); }).indexOf(h.toUpperCase());
    show(j < 0 ? (cur < 0 ? 0 : cur) : j, true);
  }
  window.addEventListener("hashchange", fromHash);
  document.addEventListener("keydown", function (e) {
    var t = e.target && e.target.tagName;
    if (t === "INPUT" || t === "TEXTAREA" || t === "SELECT" || e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.key === "ArrowRight" || e.key === "ArrowDown") { e.preventDefault(); show(all ? cur : cur + 1); }
    else if (e.key === "ArrowLeft" || e.key === "ArrowUp") { e.preventDefault(); show(all ? cur : cur - 1); }
  });
  var pv = document.getElementById("shprev"), nx = document.getElementById("shnext");
  if (pv) pv.addEventListener("click", function () { show(cur - 1); });
  if (nx) nx.addEventListener("click", function () { show(cur + 1); });
  if (allb) allb.addEventListener("click", showAll);
  rows.forEach(function (r, j) {
    var cam = r.getAttribute("data-cam");
    r.addEventListener("click", function () { if (all) pick(cam, letterOf(cam)); else show(j); });
    r.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); if (all) pick(cam, letterOf(cam)); else show(j); } });
  });
  fromHash();
  if (svg) svg.querySelectorAll(".camg.box").forEach(function (g) {
    var cam = g.getAttribute("data-cam");
    g.addEventListener("click", function () { pick(cam, letterOf(cam)); });
    g.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(cam, letterOf(cam)); } });
  });
  document.querySelectorAll("button[data-copy]").forEach(function (btn) {
    var st = btn.parentNode.querySelector(".cstatus");
    btn.addEventListener("click", function () {
      var text = document.getElementById(btn.getAttribute("data-copy")).innerText;
      function done(msg) { if (st) { st.textContent = msg; setTimeout(function () { st.textContent = ""; }, 3000); } }
      try {
        navigator.clipboard.writeText(text).then(function () { done("Copied."); }, function () { done("Copy was blocked. Select the text and copy it by hand."); });
      } catch (e) { done("Copy was blocked. Select the text and copy it by hand."); }
    });
  });
})();
</script>
"""
