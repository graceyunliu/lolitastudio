#!/usr/bin/env python3
"""Stills job for ChatGPT (route A, Grace 2026-11-26 21:59): one job file per batch of stills, written for the ChatGPT
desktop app on Grace's Mac, which can read and write files in her folders. ChatGPT opens the job file, reads the listed
reference images from disk, makes each still and saves it into the project's media/inbox under the exact name given.
Nothing is copied or dragged by hand. Ingest afterwards as before: `lgc.py ingest <id>`.

    python3 bin/stillsjob.py <project> <key>[,<key>...] [--out PATH]
    python3 bin/stillsjob.py jiuweihu3 S10_start
    python3 bin/stillsjob.py jiuweihu3 S04_end,S09_end

Writes projects/<id>/structure/stills-job-<date>-<keys>.md (or --out) and prints the one line to paste into ChatGPT.
Changes nothing else: no project file, no image, no paid call, no network.

Per still:
- masters come from project.yaml `masters:` (approved only), by the same rule Dreamina uses (videogen.shot_masters).
  A master the shot needs that is missing or not approved: a WARNING line in the job and the still is left out.
- the card text, in plain words: the project's newest ChatGPT kit (source/*chatgpt-kit*.md, the shot's "Paste" block),
  else written from Studio's own data (shots.yaml, scenes.yaml, blocking). Internal labels (shot ids, kit labels, file
  names, camera and mark ids, "approved", "Studio") are taken out; a card that still has one is left out with a WARNING.
- the layout guide (media/qc/blocking/<shot>_view.png) only for start stills, only if the kit asks for it (or there is
  no kit), only if it is readable (not a solid block filling the frame) and only if it matches the current blocking.
- an end still lists the shot's approved start still first ("match this exactly except ...").
- every path is written as it is on Grace's Mac (/Users/graceliu/lolitagc/...) and checked to exist.
"""
import argparse, datetime, glob, hashlib, os, re, sys, tempfile
import studio_config

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                 # .../lolitagc/pipeline
LGC_DIR = os.path.dirname(ROOT)              # .../lolitagc
sys.path.insert(0, HERE)
MAC_LGC = "/Users/graceliu/lolitagc"         # Grace's Mac; LGC_MAC_ROOT overrides

HEADER = ("This is a job file from Studio. Read the whole file first. For each still below: open the listed reference "
          "images from disk at the exact paths given and use them as references (faces, hair, costume, scale, place look); "
          "generate the image at {shape}; save it to the exact output path given (create no other files, edit no other files); "
          "then reply with the list of files you saved.")
HEADER2 = ("Do not change, move, rename or delete any other file or folder. Save each image as a PNG, {shape_long} "
           "with no border and no text. If a reference image will not open or "
           "an output path cannot be written, stop and say which one; never use another image or another path instead.")

SOLID_SHARE = 0.5       # figures covering more of the guide than this are a solid block: the guide would mislead
STALE_SHARE = 0.01      # figure pixels that differ from a fresh drawing by more than this: the guide is out of date

ABBR = [(r"\bEWS\b", "extreme wide shot"), (r"\bWS\b", "wide shot"), (r"\bMCU\b", "medium close shot"),
        (r"\bMS\b", "medium shot"), (r"\bCU\b", "close shot"), (r"\bDOF\b", "depth of field")]
FILE_RE = r"[\w.\-]+\.(?:png|jpe?g|webp|md|ya?ml|html|mp4|mov|csv|json)\b"
LABEL_RE = r"\b[A-Z]\d*-\d{1,3}\b"          # kit labels such as P3-10
SHOTID_RE = r"\bS\d{1,3}[a-z]?\b"


# ---------- paths on Grace's Mac ----------
def mac_root():
    return (studio_config.get("LGC_MAC_ROOT") or MAC_LGC).rstrip("/")


def to_mac(path):
    """A file under the lolitagc folder -> its path on Grace's Mac. None for a file outside lolitagc."""
    a = os.path.normpath(os.path.abspath(path))
    rel = os.path.relpath(a, os.path.normpath(LGC_DIR))
    if rel.startswith(".."):
        return None
    return mac_root() + "/" + rel.replace(os.sep, "/")


def to_local(mac):
    """A Mac path -> the same file as this shell sees it (/Users/graceliu/lolitagc maps to the lolitagc folder here)."""
    r = mac_root()
    if mac == r or mac.startswith(r + "/"):
        return os.path.join(LGC_DIR, *mac[len(r):].strip("/").split("/"))
    return mac


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ---------- plain words ----------
def has_label(s, shot_ids=()):
    """True when text carries an internal label: a file name, a kit label, a shot id, a camera or mark id, 'approved',
    'Studio', or a letter-named location."""
    if re.search(FILE_RE, s, re.I) or re.search(LABEL_RE, s) or re.search(SHOTID_RE, s):
        return True
    if any(re.search(r"\b" + re.escape(i) + r"\b", s) for i in shot_ids if i):
        return True
    if re.search(r"\b\w+_\w+\b", s) or re.search(r"\blocation [A-Z]\b", s) or re.search(r"\bapproved\b", s, re.I):
        return True
    return bool(re.search(r"\bStudio\b", s))


def sentences(text):
    return [x for x in re.split(r"(?<=[.!?])\s+(?=[A-Z(\"])", text.strip()) if x.strip()]


def plain(text, shot_ids=(), drop=()):
    """Take internal labels out of card or look text, sentence by sentence. drop: regexes; a sentence matching one goes."""
    t = text
    for a, b in [(r"\bStudio layout:", "In short:"), (r"\bStudio's own\b", "the"), (r"\bStudio's\b", "the"),
                 (r"\byour approved\b", "your"), (r"\bapproved\s+", ""), (r"\bEach shot message\b", "Each still's card"),
                 (r"\bmy message\b", "the card"), (r"\bmy words\b", "the card's words"), (r"\bshot message\b", "card")]:
        t = re.sub(a, b, t)
    for a, b in ABBR:
        t = re.sub(a, b, t)
    # parentheses that hold a file name or a label go whole
    t = re.sub(r"\s*\((?:[^()]*?)(?:" + FILE_RE + "|" + LABEL_RE + ")(?:[^()]*?)\)", "", t, flags=re.I)
    out = []
    for s in sentences(t):
        if any(re.search(d, s, re.I) for d in drop):
            continue
        if has_label(s, shot_ids):
            parts = re.split(r",\s+", s)
            if has_label(parts[0], shot_ids):
                continue                                   # the sentence is about the label: drop it
            keep = [x for x in parts if not has_label(x, shot_ids)]
            s = ", ".join(keep).rstrip(" ,;:")
            s = s if s.endswith((".", "!", "?")) else s + "."
        out.append(s)
    return " ".join(out).strip()


# ---------- the project's ChatGPT kit ----------
def find_kit(d):
    fs = [f for f in glob.glob(os.path.join(d, "source", "*chatgpt-kit*.md")) if "_to_delete" not in f]
    if not fs:
        return None

    def ver(f):
        m = re.search(r"-v(\d+)", os.path.basename(f))
        return (int(m.group(1)) if m else 1, os.path.getmtime(f))
    return max(fs, key=ver)


def parse_kit(path):
    """-> {'message1': text, 'files': {basename: path}, 'roles': {basename: words}, 'sections': {(n, which): {...}}}"""
    text = open(path, encoding="utf-8").read()
    lines = text.splitlines()
    kit = {"path": path, "message1": "", "files": {}, "roles": {}, "sections": {}}
    for ln in lines:                                       # "Files for Message 1": absolute paths
        m = re.match(r"^\s*-\s+(/\S+\.(?:png|jpe?g|webp))", ln, re.I)
        if m:
            kit["files"].setdefault(os.path.basename(m.group(1)), m.group(1))
    m1 = re.search(r"^## Message 1.*?$(.*?)^## ", text, re.S | re.M)
    if m1:
        kit["message1"] = m1.group(1)
        att = re.search(r"\*\*The images I have attached:\*\*\n((?:- .*\n?)+)", m1.group(1))
        if att:
            for ln in att.group(1).splitlines():
                mm = re.match(r"^- (.+?\.(?:png|jpe?g|webp)(?:\s+and\s+[\w.\-]+\.(?:png|jpe?g|webp))*):\s*(.+)$", ln, re.I)
                if mm:
                    for nm in re.findall(FILE_RE, mm.group(1), re.I):
                        kit["roles"][nm] = mm.group(2).strip()
    cur = None
    for ln in lines:
        h = re.match(r"^###\s+(.*?)(\d+)\s+(start|end)\s*$", ln)
        if h:
            cur = {"label": (h.group(1) + h.group(2)).strip(), "attach": [], "guide": False, "paste": [], "mode": None}
            kit["sections"][(int(h.group(2)), h.group(3))] = cur
            continue
        if cur is None:
            continue
        if ln.startswith("## ") or ln.strip() == "---":
            cur = None
            continue
        if ln.startswith("Attach"):
            cur["mode"] = "attach"
        elif ln.strip() == "Paste:":
            cur["mode"] = "paste"
        elif cur["mode"] == "attach":
            a = re.match(r"^\s*\d+\.\s+(.*)$", ln)
            if a:
                item = a.group(1)
                if "layout guide" in item:
                    cur["guide"] = True
                elif re.search(r"\bstart\b", item) and re.search(r"approved|your ", item):
                    cur["attach"].append(("start", None))
                else:
                    p = re.search(r"(/\S+\.(?:png|jpe?g|webp))", item, re.I)
                    if p:
                        cur["attach"].append(("file", p.group(1)))
        elif cur["mode"] == "paste" and ln.strip():
            cur["paste"].append(ln.strip())
    return kit


def kit_section(kit, shot_id, which):
    m = re.search(r"(\d+)$", str(shot_id))
    if not kit or not m:
        return None
    return kit["sections"].get((int(m.group(1)), which))


def fixed_look(kit, P, sig_text, with_guide, shot_ids):
    """The fixed look block, once per job: characters, world, light, rules (from the kit's Message 1), signatures, style."""
    out = []
    if kit and kit["message1"]:
        blocks = [b.strip() for b in re.split(r"\n\s*\n", kit["message1"]) if b.strip() and b.strip() != "---"]
        started = False
        for b in blocks:
            if not started and not b.startswith("**"):
                continue                                   # the chat intro ("I am going to ask you for ...")
            started = True
            if b.startswith("**The images I have attached") or b.startswith("**Style") or re.search(r"reply only with", b):
                continue
            if b.startswith("**How to read the layout guide") and not with_guide:
                continue
            if b.startswith("**Rules"):
                rules = [re.sub(r"^\d+\.\s*", "", x) for x in b.splitlines()[1:] if re.match(r"^\d+\.", x)]
                rules = [r for r in rules if not re.search(r"wait for my next|one image per request", r, re.I)]
                rules = [r.replace("When I say a shot is an end image, I will attach its start image.",
                                   "An end still lists its start image first.") for r in rules]
                rules = [plain(r, shot_ids) for r in rules]
                if not with_guide:
                    rules = [r for r in rules if "layout guide" not in r]
                out.append("**Rules for every image:**\n" + "\n".join(f"{i + 1}. {r}" for i, r in enumerate(r_ for r_ in rules if r_)))
                continue
            if "\n- " in b or b.startswith("- "):           # a header line with bullets: clean each line
                ls = []
                for x in b.splitlines():
                    pre = "- " if x.startswith("- ") else ""
                    y = plain(x[len(pre):], shot_ids)
                    if y:
                        ls.append(pre + y)
                out.append("\n".join(ls))
                continue
            hd = re.match(r"^(\*\*[^*]+\*\*)\s*(.*)$", b, re.S)
            if hd:
                head = re.sub(r"\s*\([^)]*" + FILE_RE + r"[^)]*\)", "", hd.group(1), flags=re.I)
                body = plain(hd.group(2), shot_ids)
                out.append((head + "\n" + body).strip() if "\n" in b[:len(hd.group(1)) + 2] else (head + " " + body).strip())
            else:
                y = plain(b, shot_ids)
                if y:
                    out.append(y)
    elif with_guide:
        out.append("**How to read the layout guide.** It is a plain picture of the camera view: grey sky, brown ground, flat "
                   "coloured block figures and two thin white lines that split the frame into thirds. Match where each "
                   "person stands from left to right, who is nearer the camera (bigger block) and where the horizon falls. "
                   "Ignore its colours, its block shapes and every word printed on it; never draw blocks, labels or text.")
    if sig_text:
        out.append("**Signatures (check every face against these, zoomed in):**\n" + sig_text)
    st = style_suffix(P)
    if st:
        out.append("**Style, in every image:**\n" + st)
    return "\n\n".join(out)


def signatures(d, shot_ids):
    """bibles/signatures.md -> plain bullet lines per character (placeholders and notes left out)."""
    f = os.path.join(d, "bibles", "signatures.md")
    if not os.path.exists(f):
        return ""
    out, who = [], None
    for ln in open(f, encoding="utf-8").read().splitlines():
        h = re.match(r"^##\s+(.+)$", ln)
        if h:
            who = re.sub(r"\s*\([^)]*\)", "", h.group(1)).strip()
            continue
        b = re.match(r"^\s*-\s+(.+)$", ln)
        if who and b and not re.match(r"(?i)to be read", b.group(1)):
            y = plain(b.group(1), shot_ids)
            if y:
                out.append(f"- {who}: {y}")
    return "\n".join(out)


def style_suffix(P):
    return (P.get("still_suffix") or P.get("suffix") or "").strip()


# ---------- layout guide ----------
def figure_mask(path):
    from PIL import Image
    import blocking as B
    im = Image.open(path).convert("RGB")
    cols = set(bytes(c) for c in B.COL)
    raw = im.tobytes()
    return [raw[i:i + 3] in cols for i in range(0, len(raw), 3)], im.size


def guide_check(d, shot, view):
    """-> (ok, why). Readable: some figure, figures under half the frame, no wide slab cut off at the top edge (the S01 slab
    fails all three); current: its figures match a fresh drawing from today's blocking."""
    import images as I
    import blocking as B
    if not os.path.isfile(view):
        return False, "no layout guide on disk (run `lgc.py blocking <id> --maps`)"
    try:
        line, cl = I.layout_for(d, shot)
    except Exception as e:                                 # a mark or camera the scene does not have
        return False, f"the blocking for this shot does not resolve ({e})"
    if not cl:
        return False, "the shot has no blocking"
    tmp = tempfile.mkdtemp(prefix="stillsjob-")
    fresh = os.path.join(tmp, "view.png")
    B.draw_view(cl[0], cl[1], shot, fresh)
    fm, fsz = figure_mask(fresh)
    n = float(len(fm))
    share = sum(fm) / n
    os.remove(fresh)
    os.rmdir(tmp)
    if share == 0:
        return False, "nobody is in the layout guide's frame"
    if share > SOLID_SHARE:
        return False, f"the layout guide is a solid block ({share:.0%} of the frame), it would mislead"
    if sum(fm[:fsz[0]]) > fsz[0] / 3.0:
        return False, "a figure in the layout guide runs off the top of the frame as a wide slab (head cut off), it would mislead"
    dm, dsz = figure_mask(view)
    if dsz != fsz or sum(1 for a, b in zip(fm, dm) if a != b) / n > STALE_SHARE:
        return False, "the layout guide on disk is out of date against the blocking (run `lgc.py blocking <id> --maps`)"
    return True, ""


GUIDE_ROLE = ("layout guide: where each person stands from left to right and who is nearer the camera; copy nothing "
              "else from it (not its colours, block shapes, grey background or any word printed on it)")


# ---------- the card written from Studio's own data (projects with no kit section) ----------
def sun_words(scene, c):
    s = scene.get("sun") or {}
    if s.get("bearing") is None:
        return ""
    import blocking as B
    rel = (float(s["bearing"]) - float(c.get("facing", 0)) + 540) % 360 - 180      # + is to the camera's left
    half = B.hfov(c.get("lens", 35), c.get("aspect", "9:16")) / 2
    side = "left" if rel > 0 else "right"
    low = str(s.get("elevation", "low"))
    if abs(rel) > 100:
        return (f"Sun: {low}, behind the camera; light falls on the faces toward us, shadows fall away from the camera.")
    tilt = float(c.get("tilt", 0) or 0)
    if tilt < -25:
        where = "beyond the top edge of the frame" + ("" if abs(rel) < half else f", off to the {side}")
        return f"Sun: {low}, {where}; long shadows fall toward the bottom of the frame."
    where = f"in frame at the {side} edge" if abs(rel) <= half else f"out of frame to the {side}"
    other = "right" if side == "left" else "left"
    return (f"Sun: {low}, {where}; warm rim light on the {side}-hand edges of people and trees, the sides facing us in soft "
            f"shade, shadows falling toward the lower {other}.")


def geography(scene, c):
    import blocking as B
    bits = []
    for name, pr in (scene.get("props") or {}).items():
        at = pr.get("at") if isinstance(pr, dict) else None
        if not at:
            continue
        u, depth, _ = B.project(c, (float(at[0]), float(at[1])))
        nm = name.replace("_", " ")
        bits.append(f"the {nm} " + ("behind the camera" if u is None else
                                    ("in frame on the " + B.side(u)) if -1 <= u <= 1 else B.side(u).replace("out of frame", "out of frame to the")))
    return ("Geography in this frame: " + "; ".join(bits) + ".") if bits else ""


def written_card(d, p, P, shot, which, shot_ids):
    import images as I
    import blocking as B
    parts = []
    scene, c = None, None
    if shot.get("scene"):
        sc = B.load_scenes(d).get(shot["scene"])
        if sc:
            scene, c = sc, ((sc.get("cameras") or {}).get(shot["camera_setup"]) if shot.get("camera_setup") else None)
    if which == "end":
        parts.append("Same camera, framing, lens, light and background as the start image listed first; only what the action "
                     "has changed is different.")
        ef = str(shot.get("end_frame") or "")
        ef = re.sub(r"^[^:]*\.(?:png|jpe?g|webp):\s*", "", ef)
        if ef and not ef.lower().startswith("none"):
            parts.append("End frame: " + ef)
    else:
        if c:
            h = float(c.get("height", 1.6))
            ang = "low, below eye level" if h < 1.0 else "high above the ground" if h > 3.0 else "at eye level"
            tilt = float(c.get("tilt", 0) or 0)
            tw = f", tilted down about {abs(tilt):.0f} degrees" if tilt < -5 else f", tilted up about {tilt:.0f} degrees" if tilt > 5 else ", level"
            parts.append(f"Camera: about {h:.1f} metres above the ground ({ang}){tw}, {c.get('lens', 35)}mm lens.")
        if shot.get("framing"):
            parts.append("Framing: " + str(shot["framing"]))
        if shot.get("decision"):                         # Grace's answer to a stills-check question wins over the layout
            parts.append("Decided: " + str(shot["decision"]))
        if I.people_line(p, shot):
            parts.append(I.people_line(p, shot))
        sf = str(shot.get("start_frame") or "")
        sf = re.sub(r"^[^:]*\.(?:png|jpe?g|webp):\s*", "", sf)
        if sf and not sf.lower().startswith("none"):
            parts.append(sf)
        if c:
            line, cl = I.layout_for(d, shot)
            if line:
                parts.append("In frame: " + re.sub(r"^Layout:\s*", "", line))
        if shot.get("composition"):
            parts.append("Composition: " + str(shot["composition"]))
        if shot.get("subject_action"):
            parts.append("Frozen instant: the first moment of this action: " + str(shot["subject_action"]))
    if shot.get("set"):
        parts.append("Place: " + str(shot["set"]))
    try:
        import geography as geo
        rl = geo.room_line(scene, shot.get("room")) if scene else ""
    except Exception:
        rl = ""
    if rl:      # Dec 7: the same room sentence on every still of this room, from the floor plan, so a still cannot drift to another hall
        parts.append(rl)
    if scene and c:
        g = geography(scene, c)
        if g:
            parts.append(g)
        s = sun_words(scene, c)
        if s:
            parts.append(s)
    emo = shot.get("emotion") or {}
    if isinstance(emo, dict) and emo:
        parts.append("Expressions: " + "; ".join(f"{k} {v}" for k, v in emo.items()))
    elif isinstance(emo, str) and emo.strip():       # a plain line ("awe, scale"), as in jiuweihu4
        parts.append("Feeling: " + emo.strip())
    if which != "end" and shot.get("decision"):          # said last too: a decision that only sits first loses to a spec line that disagrees
        parts.append("Final correction, it overrides anything above that disagrees: " + str(shot["decision"]))
    text = " ".join(x.rstrip(". ") + "." for x in parts if x)
    return text


# ---------- one still ----------
def kit_master(f, ms_by_md5):
    """A file the kit names -> the approved project.yaml master with the same content (or, when the kit's file is not
    on disk, the same file name), else None."""
    loc = to_local(f) if os.path.isabs(f) else None
    if loc and os.path.isfile(loc):
        return ms_by_md5.get(md5(loc))
    base = os.path.basename(f)
    return next((m for m in ms_by_md5.values() if os.path.basename(str(m.get("file") or "")) == base), None)


def master_roles(kit, ms_by_md5):
    """kit Message 1 file descriptions, keyed by master id (matched by file content)."""
    roles = {}
    if not kit:
        return roles
    for nm, words in kit["roles"].items():
        m = kit_master(kit["files"].get(nm) or nm, ms_by_md5)
        if m:
            roles[m["id"]] = words
    return roles


ROLE_BY_KIND = {"character": "keep this character's face, hair, costume and proportions exactly; one pose only, not the sheet's layout",
                "set": "location: look only (landscape, textures, painting style); do not copy its light, its sun or its camera angle",
                "prop": "keep this object exactly", "reference": "reference for the look only",
                "look": "reference for the look only (light, colour, mood)",
                # a phoenix or fox master is not a person (2026-11-28, bin/masterroles.py)
                "creature": "keep this creature's look, colours and proportions exactly; one pose only, not the sheet's layout"}


def _kind_role(mm):
    import masterroles
    return masterroles.role(mm, ROLE_BY_KIND)


def build_still(ctx, key):
    """-> (still dict, None) or (None, warning text)."""
    import videogen as V
    import images as I
    d, p, P, shots, media, kit = ctx["d"], ctx["p"], ctx["P"], ctx["shots"], ctx["media"], ctx["kit"]
    m = re.match(r"^(.+)_(start|end)$", key)
    if not m:
        return None, f"{key}: not a still key (use the shot id and start or end, like S10_start)"
    sid, which = m.group(1), m.group(2)
    shot = next((s for s in shots if s.get("id") == sid), None)
    if not shot:
        return None, f"{key}: no shot {sid} in shots.yaml"
    if which == "start":
        import lgc
        ch = lgc.chain_from(shot, shots)
        if ch is not None:
            return None, (f"{key}: this shot starts from the last frame of {ch or 'the shot before'}'s kept clip, so it gets no "
                          "start still. Left out of this job.")
    out_local = os.path.join(media, "inbox", key + ".png")
    out_mac = to_mac(out_local)
    if not out_mac:
        return None, f"{key}: the project's media folder is outside lolitagc, so ChatGPT cannot be given its path"
    if not os.path.isdir(os.path.dirname(out_local)):
        return None, f"{key}: the inbox folder {os.path.dirname(out_mac)} does not exist"
    if os.path.exists(out_local):
        return None, f"{key}: the inbox already has {key}.png; ingest or move it first so nothing is overwritten"
    req, missing = V.shot_masters(d, sid)
    if missing:
        return None, f"{key}: " + "; ".join(f"master {n} {why}" for n, why in missing) + ". Left out of this job."
    ms = {str(x["id"]): x for x in (p.get("masters") or []) if isinstance(x, dict) and x.get("id")}
    sec = kit_section(kit, sid, which)
    notes, refs = [], []
    import lgc
    src_id = lgc.end_from(shot, shots) if which == "end" else None
    if src_id:
        # a chained shot whose end still is made from another shot's approved end still (end_frame says so)
        src = next((x for x in shots if x.get("id") == src_id), {})
        sf = src.get("end_frame_file")
        if not sf:
            return None, (f"{key}: made from {src_id}'s end still, which is not approved yet; approve it first. "
                          "Left out of this job.")
        sp = I.resolve(d, os.path.join(media, "stills"), sf)
        if not os.path.isfile(sp):
            return None, f"{key}: {src_id}'s approved end still {sf} is not on disk"
        refs.append((sp, "the last image of the shot just before this one: this image is made from it. Keep the same "
                         "people, costumes, place, light and weather, and change only what the card below says"))
    elif which == "end":
        ks = shot.get("keeper_still")
        if not ks:
            if lgc.chain_from(shot, shots) is not None:
                return None, (f"{key}: this shot starts from the last frame of a kept clip; approve that start first "
                              "(the end still is made from it). Left out of this job.")
            return None, f"{key}: the start still of this shot is not approved yet; approve it first (the end still is made from it)"
        sp = I.resolve(d, os.path.join(media, "stills"), ks)
        if not os.path.isfile(sp):
            return None, f"{key}: the approved start still {ks} is not on disk"
        refs.append((sp, "the start image of this same shot: match this exactly (camera, framing, lens, light, background "
                         "and anyone who stays) except what the card below says has changed"))
    guide = False
    if which == "start" and (sec["guide"] if sec else True) and not shot.get("decision"):
        view = os.path.join(p.get("_vroot") or media, "qc", "blocking", f"{sid}_view.png")
        ok, why = guide_check(d, shot, view)
        if ok:
            refs.append((view, GUIDE_ROLE))
            guide = True
        elif sec and sec["guide"]:
            notes.append(f"{key}: layout guide not attached: {why}.")
    elif which == "start" and sec and not sec["guide"]:
        notes.append(f"{key}: no layout guide, as the kit says for this shot.")
    # the set master: the approved still of this scene's wide, so every later still of the scene is the same room
    try:
        import geography as geo
        scn = (ctx.get("scenes") or {}).get(shot.get("scene")) if isinstance(ctx.get("scenes"), dict) else None
        if scn is None:
            import blocking as _Bk
            scn = _Bk.load_scenes(d).get(shot.get("scene"))
        mid_shot = geo.master_shot(scn, shots) if scn else None
        mshot = next((x for x in shots if str(x.get("id")) == str(mid_shot)), None) if mid_shot else None
        if which == "start" and mshot and mshot is not shot and mshot.get("keeper_still") and (shot.get("room") and geo.plan(scn)[0]):
            mp = I.resolve(d, os.path.join(media, "stills"), mshot["keeper_still"])
            if os.path.isfile(mp):
                refs.append((mp, f"the room (set master, shot {mshot['id']}): same room, same walls, ceiling, windows, floor and light; "
                                 "only the camera angle and the people change. Do not use its people or its framing"))
            else:
                notes.append(f"{key}: the set master {mshot['id']} has no approved still on disk yet, so the room is not attached.")
        elif which == "start" and mshot and mshot is not shot and not mshot.get("keeper_still") and shot.get("room") and geo.plan(scn)[0]:
            notes.append(f"{key}: the set master {mshot['id']} is not approved yet; approve it first so this still can match its room.")
    except Exception as exc:
        notes.append(f"{key}: set master not attached ({exc}).")
    # the camera setup's reference: the approved still of an earlier shot from this same setup (same camera, distance, room)
    try:
        import geography as geo
        sref = geo.setup_reference(shot, shots) if which == "start" else None
        if sref:
            rp = I.resolve(d, os.path.join(media, "stills"), sref["keeper_still"])
            if os.path.isfile(rp) and not any(os.path.abspath(rp) == os.path.abspath(r[0]) for r in refs):
                refs.append((rp, f"the same camera setup ({shot['camera_setup']}, shot {sref['id']}): same camera position, lens, distance "
                                 "between the people, room and furniture; only the moment (pose, expression, what is in their hands) changes as the card says"))
    except Exception as exc:
        notes.append(f"{key}: setup reference not attached ({exc}).")
    # masters: the kit's list for this still when it has one (mapped to project.yaml masters by content), then the
    # shot's set masters; with no kit section, every master the shot needs. Required ones were checked above.
    chosen = []
    if sec:
        for kind, f in sec["attach"]:
            if kind != "file":
                continue
            mm = kit_master(f, ctx["by_md5"])
            if mm:
                if str(mm["id"]) not in chosen:
                    chosen.append(str(mm["id"]))
            else:
                notes.append(f"{key}: the kit lists {os.path.basename(f)}, which is not an approved master in project.yaml, "
                             f"so it is not attached (add it to project.yaml masters to attach it).")
        for path, _, name in req:
            mid = name if name in ms else None
            if mid and (ms[mid].get("kind") or "character") != "character" and mid not in chosen:
                chosen.append(mid)
    else:
        chosen = [name for _, _, name in req if name in ms]
        chosen.sort(key=lambda i: 0 if (ms[i].get("kind") or "character") == "character" else 1)
    looks = []
    for mid in chosen:
        mm = ms[mid]
        path, why = V._master_file(d, mm.get("file"))
        if not path or mm.get("approved") is not True:
            return None, f"{key}: master {mid} {why or 'is not approved in project.yaml'}. Left out of this job."
        role = ctx["roles"].get(mid) or _kind_role(mm)
        role = plain(role, ctx["shot_ids"]) or _kind_role(mm)
        look = I.scene_look(d, mid, shot.get("scene")) if (mm.get("kind") or "character") == "character" else None
        if look:            # Dec 7: a character with a different look in this scene keeps only the face from the master
            role = "keep this character's face and proportions exactly, not the hair or costume (this scene's are in the card); one pose only, not the sheet's layout"
            looks.append(f"{mid}: {look}")
        if (mm.get("kind") or "character") == "set" and not role.lower().startswith("location"):
            role = "location: look only. " + role
        refs.append((path, role))
    extra = [name for p_, _, name in req if name in ms and name not in chosen]
    if extra and sec:
        notes.append(f"{key}: the kit does not attach {', '.join(extra)} for this still, so it is left off (the shot needs it; it is approved).")
    # card text
    drop = [] if guide else [r"layout guide"]
    if sec and sec["paste"]:
        src = " ".join(sec["paste"])
    else:
        src = written_card(d, p, P, shot, which, ctx["shot_ids"])
    card = plain(src, ctx["shot_ids"], drop=drop)
    if looks:
        card = card.rstrip() + " Hair and costume in this scene: " + "; ".join(looks) + "."
    bad = I.look_violations(d, [(w, shot.get("scene")) for w in I.frame_people(d, shot)], card)
    if bad:                 # Dec 7: a look the bible rules out in this scene is never sent (罗真's bun on top of her head)
        return None, f"{key}: left out of this job. Its card says " + "; ".join(f'"{ph}" for {w}' for w, _, ph in bad) + ", which the character bible rules out in this scene."
    st = style_suffix(P)
    if st and st[:60] not in card:
        card = card.rstrip() + " Style: " + st
    wide = (p.get("_aspect") or (p.get("project") or {}).get("aspect_ratio") or "9:16") == "16:9"
    card = re.sub(r"\s*vertical 9:16, no text\.?\s*$", "", card, flags=re.I) if wide else card
    if not re.search(r"(vertical 9:16|wide 16:9), no text\.?\s*$", card, re.I):
        card = card.rstrip() + (" Wide 16:9, no text." if wide else " Vertical 9:16, no text.")
    if has_label(card, ctx["shot_ids"]):
        bad = [s for s in sentences(card) if has_label(s, ctx["shot_ids"])]
        return None, f"{key}: the card still carries an internal label ({bad[0][:80]}...). Left out of this job."
    rows = []
    for path, role in refs:
        mac = to_mac(path)
        if not mac or not os.path.isfile(to_local(mac)):
            return None, f"{key}: reference {path} does not exist on the Mac path {mac}. Left out of this job."
        rows.append((mac, role))
    return dict(key=key, shot=sid, which=which, out=out_mac, refs=rows, card=card, notes=notes, guide=guide), None


def job_name(keys):
    k = "-".join(keys) if len(keys) <= 4 else f"{keys[0]}-and-{len(keys) - 1}-more"
    return f"stills-job-{datetime.date.today().isoformat()}-{k}.md"


def build_job(pid, keys, out=None):
    import yaml
    import lgc
    d, p, shots, _, _, media = lgc.load(pid)
    pf = os.path.join(d, "prompts.yaml")
    P = (yaml.safe_load(open(pf, encoding="utf-8")) or {}) if os.path.exists(pf) else {}
    kp = find_kit(d)
    kit = parse_kit(kp) if kp else None
    by_md5 = {}
    for mm in p.get("masters") or []:
        if isinstance(mm, dict) and mm.get("approved") is True and mm.get("file"):
            f = mm["file"] if os.path.isabs(mm["file"]) else os.path.join(d, mm["file"])
            if os.path.isfile(f):
                by_md5.setdefault(md5(f), mm)
    shot_ids = [s["id"] for s in shots]
    cams = []
    import blocking as B
    for sc in B.load_scenes(d).values():
        cams += [str(i) for i in list((sc.get("cameras") or {}).keys()) + list((sc.get("marks") or {}).keys())
                 if re.search(r"[_\d]", str(i))]          # c10_aerial, her_kneel; plain words (him, hit) stay words
    ctx = dict(d=d, p=p, P=P, shots=shots, media=media, kit=kit, by_md5=by_md5, shot_ids=shot_ids + cams,
               roles=master_roles(kit, by_md5))
    stills, warns, notes = [], [], []
    for k in keys:
        s, w = build_still(ctx, k)
        if s:
            stills.append(s)
            notes += s["notes"]
        else:
            warns.append(w)
    title = (p.get("project") or {}).get("title") or pid
    wide = (p.get("_aspect") or (p.get("project") or {}).get("aspect_ratio") or "9:16") == "16:9"
    shape = "16:9 (wide)" if wide else "9:16"
    shape_long = "wide 16:9 (for example 1672 x 941 or 1920 x 1080)," if wide else "tall 9:16 (for example 941 x 1672 or 1080 x 1920),"
    L = [f"# Stills job from Studio: {title}", "", HEADER.format(shape=shape), "", HEADER2.format(shape_long=shape_long), ""]
    if stills:
        L += [f"Stills in this job: {len(stills)}. Output files: " + ", ".join(os.path.basename(s["out"]) for s in stills) + ".", ""]
        look = fixed_look(kit, P, signatures(d, ctx["shot_ids"]), any(s["guide"] for s in stills), ctx["shot_ids"])
        L += ["## The fixed look (read once; it applies to every still below)", "", look, ""]
        for i, s in enumerate(stills, 1):
            L += [f"## Still {i} of {len(stills)}", "", f"Output path: {s['out']}", "",
                  "Reference images (open each from disk, in this order):"]
            L += [f"{j}. {mac} : {role}" for j, (mac, role) in enumerate(s["refs"], 1)] or ["(none)"]
            L += ["", "Card (the image to make):", "", s["card"], ""]
    L += ["## When you are done", "",
          "Reply with the list of files you saved, one full path per line, and confirm that you changed nothing else. "
          "If you could not make a still, say which output path and why.", ""]
    if warns or notes:
        L += ["## For Grace (ChatGPT: ignore this section)", ""]
        L += [f"- WARNING {w}" for w in warns] + [f"- NOTE {n}" for n in notes] + [""]
    text = "\n".join(L).replace(chr(0x2014), ", ").replace(chr(0x2013), "-")
    if not stills:
        return None, text, warns, notes, d
    path = out or os.path.join(d, "structure", job_name(keys))
    if not out:
        base, n = path[:-3], 2
        while os.path.exists(path):
            path = f"{base}-{n}.md"
            n += 1
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path, text, warns, notes, d


def paste_line(job_mac):
    return (f"Open the job file {job_mac} on my Mac, read all of it, then do exactly what it says: make each still from the "
            f"listed reference images and save it to the exact path given. Change nothing else.")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Write a stills job file for the ChatGPT desktop app.")
    ap.add_argument("project")
    ap.add_argument("keys", help="S10_start or S04_end,S09_end")
    ap.add_argument("--out", help="write the job here instead of projects/<id>/structure/")
    a = ap.parse_args(argv)
    keys = [k.strip() for k in a.keys.split(",") if k.strip()]
    path, text, warns, notes, d = build_job(a.project, keys, a.out)
    for w in warns:
        print("WARNING " + w)
    for n in notes:
        print("NOTE " + n)
    if not path:
        print("No still could go into a job; nothing written.")
        return 1
    mac = to_mac(path) or path
    print(f"Job file: {mac}")
    print("Paste into ChatGPT (desktop app):")
    print(paste_line(mac))
    return 0


if __name__ == "__main__":
    sys.exit(main())
