#!/usr/bin/env python3
"""Images for lolitagc: ChatGPT hand-off (prompts + ingest) and automatic shot frames via the API.

prompts  - builds a ready-to-paste prompt for a reference-image key (prompts.yaml) or a shot (shots.yaml),
           and lists which approved reference images to attach.
ingest   - takes whatever you saved from ChatGPT into media/inbox/, renames it to <key>_gpt<n> (the key from each file's
           own name, e.g. S03_start.png, or one key for all), logs it at $0, makes comparison sheets and moves planned
           shots to stills_ready.
frames   - generates shot start/end frames with GPT Image 2.5 Flare: on the OpenAI Images API with Grace's own key
           (openai_flare, the default when OPENAI_API_KEY is in .env; openai_sunburst too) or on Atlas (atlas_flare),
           using approved reference images and the shot's camera-view layout guide. Budget-checked and logged.
"""
from studio_files import take_lock
import base64, csv, datetime, json, os, re, shutil, subprocess, sys, time
import studio_config

IMG_MODEL = "openai/gpt-image-2.5-flare/edit"
IMG_COST = {"high": 0.044}          # verified on Atlas 2026-11-13 at 1152x2048
IMG_SIZE = "1152x2048"
SIZES = {"9:16": "1152x2048", "16:9": "2048x1152", "1:1": "2048x2048"}


def active_aspect(d, p):
    """One source of truth: project.active_version -> versions[].aspect_ratio; else scenes.yaml aspect; else project aspect_ratio."""
    import yaml
    if p.get("_aspect") and p.get("_version"):
        return p["_aspect"]
    pr = p.get("project", {})
    av = pr.get("active_version")
    for v in pr.get("versions") or []:
        if av and v.get("id") == av:
            return v.get("aspect_ratio", "9:16")
    f = os.path.join(d, "scenes.yaml")
    if os.path.exists(f):
        a = (yaml.safe_load(open(f, encoding="utf-8")) or {}).get("aspect")
        if a:
            return a
    return pr.get("aspect_ratio", "9:16")


def framing_words(aspect):
    return "Vertical 9:16, headroom above heads" if aspect == "9:16" else "Wide 16:9 landscape frame" if aspect == "16:9" else f"{aspect} frame"


def still_frame_line(shot, aspect, which):
    frame = shot.get("end_frame") if which == "end" else shot.get("start_frame")
    description = " ".join(str(value or "") for value in (
        frame, shot.get("composition"), shot.get("subject_action") if which == "start" else None,
    ))
    empty = re.search(r"\bempty (?:[\w-]+ ){0,2}(?:gallery|room|space|hall|corridor|set)\b|\bno people\b",
                      description, re.I)
    people = "No people. " if empty and not shot_people(shot) else ""
    shape = {"9:16": "Vertical 9:16", "16:9": "16:9 landscape frame"}.get(aspect, f"{aspect} frame")
    return f"{people}{shape}, no text."


# ---------- prompt building ----------
_VSTILLS = None   # active version's stills folder, set by callers


def pretty(path):
    """Show paths the way they look on Grace's Mac (~/lolitagc/...), also when run inside Claude's shell mount."""
    h = os.path.expanduser("~")
    return path.replace(h + "/mnt", "~").replace(h, "~")


def resolve(d, sd, f):
    """Find an image named in project files: absolute, relative to the project folder, or in stills/."""
    if os.path.isabs(f):
        return f
    for base in (d, sd, _VSTILLS or sd, os.path.join(d, "media")):
        q = os.path.join(base, f)
        if os.path.exists(q):
            return q
    return os.path.join(sd, f)

def style_suffix(P, stage="still"):
    """prompts.yaml may split the style by stage: still_suffix (for stills/frames) and video_suffix (motion).
    Falls back to the shared `suffix`. See project.style_stages."""
    return (P.get(f"{stage}_suffix") or P.get("suffix") or "").strip()


ROLE = {"character": "keep this person's face, hair and costume exactly", "set": "keep this place's look and layout",
        "prop": "keep this object exactly", "reference": "reference for the look only",
        "look": "reference for the look only (light, colour, mood)",
        "pair": "height, build and clothes only: keep how tall each person is next to the other, their build and what they wear; not their faces, pose or the background"}


def ref_legend(refs, lab):
    """One line telling the image model what each attached image is for, in attach order (craft-notes note 11)."""
    if not refs:
        return ""
    return " Attached images, in order: " + "; ".join(f"image {i + 1}: {lab.get(r, 'reference')}" for i, r in enumerate(refs)) + "."


FACE_ONLY_ROLE = "keep this person's face and build only; their hair and costume for this scene are given in the prompt"


def master_label(m, d=None, scene=None):
    """What a reference picture is for. When the bible gives this person a look of their own for the shot's scene, the
    picture is for the face only (Dec 11, luozhen-yangye-3: the label said 'face, hair and costume exactly' while the
    prompt asked for the apartment look, and the stills check sent the disagreement to Grace four times)."""
    import masterroles                     # a phoenix or fox master is not "this person" (2026-11-28)
    if d and scene not in (None, "") and (m.get("kind") or "character") == "character" and not masterroles.is_creature(m) \
            and scene_look(d, str(m.get("id")), scene):
        return f"{m.get('id')}, {FACE_ONLY_ROLE}"
    return f"{m.get('id')}, {masterroles.role(m, ROLE)}"


def shot_ref_ids(p, shot):
    """Which approved references belong to a shot: people in its blocking or emotion, the set if it names a reference id, plus any listed in refs."""
    _dk = lambda v: list(v.keys()) if isinstance(v, dict) else []      # emotion may be a plain line ("awe, scale"), not a dict
    import videogen                                   # an insert gets no character master (videogen.is_insert, Dec 7 S17)
    people = [] if videogen.is_insert(shot) else _dk(shot.get("blocking")) + _dk(shot.get("emotion"))
    ids = people + [str(x).partition(":")[0].strip() for x in (shot.get("refs") or [])]     # a refs entry may be 'id: what it must match'
    known = {m.get("id") for m in p.get("masters") or [] if isinstance(m, dict)}
    alias = {}                                        # a person's bible name -> the master filed for them (cast: or character:)
    for m in p.get("masters") or []:
        if isinstance(m, dict) and m.get("id"):
            for name in videogen.master_people(m):
                alias.setdefault(name, m["id"])
    for k in ("set", "scene"):
        v = str(shot.get(k) or "").strip()
        if v in known:
            ids.append(v)
    seen = []
    for i in ids:
        i = i if i in known else alias.get(str(i))
        if i in known and i not in seen:
            seen.append(i)
    return seen


def bible_name(d, who):
    """The bible name a reference id stands for ("luozhen" -> "罗真"), or `who` itself. Dec 11, luozhen-yangye-3: a picture
    added on the References tab is filed under a Latin id with `character: 罗真`; looked up by that id the bible has no
    row, so her per-scene look never reached the prompt."""
    import videogen
    try:
        for m in videogen.project_masters(d):
            if str(m.get("id")) == str(who):
                names = videogen.master_people(m)
                if names:
                    return names[0]
    except Exception:                                 # no project.yaml to read: the name is used as given
        pass
    return who


def _scene_numbers(scene):
    """The scene numbers in a scene id: "2" -> {"2"}, "第2场+第3场 · 公寓" -> {"2", "3"}."""
    s = str(scene)
    found = re.findall(r"第\s*(\d+)\s*场", s)
    return set(found) if found else ({s} if s else set())


def _look_for_scene(c, scene):
    """The bible row for one character's look in one scene, or None. Two shapes are read: a key that ends in scenes2_3
    (hair/wardrobe/makeup), and the shape the visual bibles step writes, e.g. 「公寓造型（过去线，第2/3场，固定不变）」
    with 发型/服装/妆容 (Dec 11, luozhen-yangye-3: that shape was not read, so every prompt said to keep the reference
    picture's hair and costume and the stills check kept asking which of the two was right)."""
    want = _scene_numbers(scene)
    for key, look in c.items():
        if not isinstance(look, dict):
            continue
        m = re.search(r"scenes?_?((?:\d+_?)+)$", str(key))
        if m:
            nums = set(m.group(1).strip("_").split("_"))
        else:
            m = re.search(r"第\s*([\d\s/、,，和+及与]+)\s*场", str(key))
            nums = set(re.findall(r"\d+", m.group(1))) if m else set()
        if nums & want:
            return look
    return None


def _bible_row(d, who):
    import yaml
    try:
        b = yaml.safe_load(open(os.path.join(d, "bibles", "characters.yaml"), encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError):
        return None
    if not isinstance(b, dict):
        return None
    rows = b.get("characters") if isinstance(b.get("characters"), dict) else b
    c = rows.get(who)
    if not isinstance(c, dict):
        c = rows.get(bible_name(d, who))
    return c if isinstance(c, dict) else None


def scene_look(d, who, scene):
    """A character's hair and costume for one scene, from bibles/characters.yaml when the bible splits the character by
    scene (a key such as age_28_scenes2_3 with hair/wardrobe). None when it does not. Dec 7, 罗真与杨也: the master shows
    her scene 1 coat and loose hair, and scene 2 and 3 stills kept copying them. `who` is a bible name or a reference id."""
    c = _bible_row(d, who)
    if c is None or scene in (None, ""):
        return None
    look = _look_for_scene(c, scene)
    if look is None:
        return None
    parts = [str(look[k]) for k in ("hair", "发型", "wardrobe", "服装", "makeup", "妆容") if look.get(k)]
    return "; ".join(parts) or None


def scene_never(d, who, scene):
    """Words the bible rules out for a character in one scene (`never:` under the scene's look), e.g. 罗真 in scenes 2
    and 3: low bun. Dec 7: Grace's correction (the bun is on top of her head) as a check in code, not a reminder."""
    c = _bible_row(d, who)
    if c is None or scene in (None, ""):
        return []
    look = _look_for_scene(c, scene)
    return [str(x) for x in ((look or {}).get("never") or [])]


def look_violations(d, people_scenes, text):
    """[(who, scene, phrase)] for every ruled-out phrase that appears in a prompt. people_scenes: [(who, scene)]."""
    def norm(s):
        return re.sub(r"[\s\(\)（）【】\[\]、，,。.:：;；/\-\u2014_\"'“”]+", "", str(s or "").lower())
    low = norm(text)

    def hit(ph):
        q = norm(ph)
        if not q:
            return False
        if q in low:
            return True
        # Dec 7, G05: 「丸子头（低位）」 says 低位丸子头 in the other order. For a Chinese phrase, both halves close together
        # in either order also count.
        if len(q) >= 4 and re.search(r"[\u4e00-\u9fff]", q):
            a, b = q[:len(q) // 2], q[len(q) // 2:]
            w = 1                      # adjacent once punctuation is gone
            for m in re.finditer(re.escape(a), low):
                if b in low[max(0, m.start() - len(b) - w):m.end() + len(b) + w]:
                    return True
        return False
    out = []
    for who, scene in people_scenes:
        for ph in scene_never(d, who, scene):
            if hit(ph) and (who, scene, ph) not in out:
                out.append((who, scene, ph))
    return out


def people_line(p, shot):
    """'People in frame: ... and nobody else' for a still, from the shot's blocking/emotion plus any character named in its
    decision; None for an insert or a shot with nobody. Dec 7, S11: the still came back over-the-shoulder with 杨也."""
    import videogen
    if videogen.is_insert(shot):
        return None
    ppl = shot_people(shot)
    for m in p.get("masters") or []:                  # a person the decision names by their reference id
        mid = str(m.get("id"))
        if (m.get("kind") or "character") == "character" and mid in str(shot.get("decision") or ""):
            name = (videogen.master_people(m) or [mid])[0]   # Dec 11: "luozhen" beside 罗真 read as a third and fourth person
            if name not in ppl and mid not in ppl:
                ppl.append(name)
    return f"People in frame: {', '.join(ppl)} and nobody else, not even the back of a head or a shoulder of anyone else." if ppl else None


def frame_people(d, shot):
    """Everyone in frame: the shot's blocking/emotion plus any character master named in its decision (Dec 7, S10: 罗真's
    soft shoulder is in frame by decision only, and the look lock missed 「低位丸子头」 for her)."""
    import videogen
    ppl = shot_people(shot)
    for m in videogen.project_masters(d):
        mid = str(m.get("id"))
        if (m.get("kind") or "character") == "character" and mid in str(shot.get("decision") or ""):
            name = (videogen.master_people(m) or [mid])[0]   # the bible name the picture stands for, once
            if name not in ppl and mid not in ppl:
                ppl.append(name)
    return ppl


def shot_people(shot):
    out = []
    for k in ("blocking", "emotion"):
        if isinstance(shot.get(k), dict):
            out += [w for w in shot[k] if w not in out]
    return out


def masters_for(p, ids):
    out = []
    for m in p.get("masters") or []:
        if m.get("id") in ids and m.get("approved") and m.get("file"):
            out.append(m)
    return out


def shot_prompt(p, P, shot, layout_line=None, which="start", aspect="9:16"):
    who = [i for i in shot_ref_ids(p, shot) if next((m for m in p.get("masters") or [] if m.get("id") == i and (m.get("kind") or "character") == "character"), None)]
    names = {}
    parts = []
    looks = {w: scene_look(p.get("_dir") or "", w, shot.get("scene")) for w in who} if who else {}
    if who and any(looks.values()):
        parts.append("Use the attached reference images for each character's face and proportions only; their hair and costume in this scene: "
                     + "; ".join(f"{bible_name(p.get('_dir') or '', w)}: {l}" for w, l in looks.items() if l) + ".")
    elif who:
        parts.append("Use the attached reference images for each character's face, hair and costume; keep them identical.")
    if people_line(p, shot):
        parts.append(people_line(p, shot))
    if not who and (shot.get("blocking") or shot.get("emotion")) and "insert" in str(shot.get("framing") or "").lower() + str(shot.get("camera_setup") or "").lower():
        parts.append("An insert: only the hands and the object are in frame; no face, the head is out of frame above the top edge.")
    if shot.get("decision"):                             # Grace's answer to a stills-check question wins over the layout
        parts.append("Decided: " + str(shot["decision"]))
    frame = shot.get("start_frame") if which == "start" else shot.get("end_frame")
    if frame and not re.search(r"\.(png|jpe?g|webp)$", str(frame), re.I):
        parts.append(str(frame))
    parts += [x for x in [shot.get("framing"), shot.get("composition"), shot.get("subject_action") if which == "start" else None,
                          shot.get("set")] if x]
    emo = shot.get("emotion") or {}
    if isinstance(emo, dict) and emo:
        parts.append("Expressions: " + "; ".join(f"{k} {v}" for k, v in emo.items()))
    elif isinstance(emo, str) and emo.strip():
        parts.append("Feeling: " + emo.strip())
    if layout_line:
        parts.append(layout_line)
    if shot.get("decision") and which == "start":        # said last too: a decision that only sits first loses to a spec line that disagrees
        parts.append("Final correction, it overrides anything above that disagrees: " + str(shot["decision"]))
    if which == "end":
        parts.append("This is the END frame of the shot: same place, same light, same people; only what the action changed is different.")
        if shot.get("end_frame") and not re.search(r"\.(png|jpe?g|webp)$", str(shot["end_frame"]), re.I):
            pass
    parts.append(still_frame_line(shot, aspect, which))
    sfx = style_suffix(P)
    if aspect != "9:16":
        sfx = sfx.replace("9:16 vertical", aspect + " landscape").replace("Vertical 9:16", aspect)
    out = " ".join(x.rstrip(". ") + "." for x in parts) + (" " + sfx if sfx else "")
    bad = look_violations(p.get("_dir") or "", [(w, shot.get("scene")) for w in frame_people(p.get("_dir") or "", shot)], out)
    if bad:
        raise SystemExit(f"{shot.get('id')}: nothing made. The still's prompt says " + "; ".join(f"\"{ph}\" for {w}" for w, _, ph in bad)
                         + ", which the character bible rules out in this scene. Change the shot's decision or spec.")
    return out


def layout_for(d, shot, names_override=None):
    """Returns (layout_line, view_png or None) if the shot has blocking."""
    if not (shot.get("scene") and shot.get("camera_setup") and shot.get("blocking")):
        return None, None
    if shot.get("decision"):      # Grace answered a conflict between the layout and the shot (Dec 7, S17): her answer wins
        return None, None
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import blocking as B
    scenes = B.load_scenes(d)
    sc = scenes.get(shot["scene"])
    if not sc:
        return None, None
    names = {}
    for s in scenes.values():
        names.update(s.get("cast") or {})
    c, lay = B.shot_layout(sc, shot, names)
    return B.prompt_line(c, lay), (c, lay)


# ---------- ChatGPT hand-off ----------
def reframe_ref(d, sd, shot, aspect):
    """An approved scene image linked to the shot (shots[].ref_image): attached first, and the prompt asks for it re-framed."""
    f = shot.get("ref_image")
    if not f:
        return None, ""
    shape = "wide 16:9 landscape" if aspect == "16:9" else "tall 9:16 vertical" if aspect == "9:16" else aspect
    return resolve(d, sd, f), (f" Recreate the first attached image as a {shape} frame: the same scene, people, poses, costumes, light and mood."
                               " Extend the scene at the edges where needed; do not crop anyone out or add new people.")


def before_end(d, sd, shot):
    """No approved start frame but an approved end frame: attach the end frame and ask for the moment just before it."""
    if shot.get("keeper_still") or not shot.get("end_frame_file"):
        return None, ""
    what = str(shot.get("start_frame") or "").strip()
    what = what if what and not what.lower().endswith((".png", ".jpg", ".jpeg", ".webp")) else "the moment just before the attached image"
    return resolve(d, sd, shot["end_frame_file"]), (f" The first attached image is the LAST frame of this shot. Make the FIRST frame: {what}."
        " Same place, camera position, lens, light, weather and color as the attached image."
        " Whatever the description says happens during the shot (someone arriving, landing, an effect forming) has NOT happened yet in this frame;"
        " if the first-frame description has no people in it, show no people. This instruction overrides the layout above.")


def build_prompt(d, p, P, shots, media, key):
    """Returns (paste_text, attachments, inbox). Shared by `lgc.py prompts` and the local UI."""
    global _VSTILLS
    _VSTILLS = p.get("_stills_v")
    shot = next((s for s in shots if s.get("id") == key), None)
    sd = os.path.join(media, "stills")
    if shot:
        line, cl = layout_for(d, shot)
        refs = masters_for(p, shot_ref_ids(p, shot))
        view = None
        if cl:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import blocking as B
            view = os.path.join(p.get("_vroot") or media, "qc", "blocking", f"{key}_view.png")
            os.makedirs(os.path.dirname(view), exist_ok=True)
            B.draw_view(cl[0], cl[1], shot, view)
        asp = active_aspect(d, p)
        rf, rline = reframe_ref(d, sd, shot, asp)
        ef, eline = before_end(d, sd, shot)
        text = shot_prompt(p, P, shot, ((line or "") + rline + eline) or None, aspect=asp)
        attach = ([ef] if ef else []) + ([rf] if rf else []) + [resolve(d, sd, m["file"]) for m in refs] + ([view] if view else [])
        lab = {}
        if ef:
            lab[ef] = "the approved end frame this start frame leads into"
        if rf:
            lab[rf] = "the approved scene to re-frame"
        for m in refs:
            lab[resolve(d, sd, m["file"])] = master_label(m, d, shot.get("scene"))
        if view:
            lab[view] = "layout guide only (where each person stands and how big they are; not its colors or shapes)"
        text = text.rstrip() + ref_legend([a_ for a_ in attach if a_], lab)
    else:
        item = (P.get("prompts") or {}).get(key)
        if not item:
            raise SystemExit(f"'{key}' is neither a shot id nor a key in prompts.yaml")
        body = item["prompt"] if isinstance(item, dict) else item
        asp = active_aspect(d, p)
        sfx = style_suffix(P) if asp == "9:16" else style_suffix(P).replace("9:16 vertical", asp + " landscape")
        text = body.rstrip(". ") + ". " + sfx
        rid = re.split(r"_", key)[0]
        attach = [resolve(d, sd, m["file"]) for m in (p.get("masters") or []) if m.get("file") and m.get("approved") and m.get("id") == rid]
        attach += [resolve(d, sd, r) for r in (item.get("refs") or [])] if isinstance(item, dict) else []
    full = ("Generate a vertical portrait image (tallest available ratio):\n" if asp == "9:16" else f"Generate a wide {asp} landscape image:\n") + text
    return full, [a for a in attach if a], os.path.join(media, "inbox")


def cmd_prompts(d, p, P, shots, media, key):
    full, attach, inbox = build_prompt(d, p, P, shots, media, key)
    print("=" * 60)
    print(f"PASTE INTO CHATGPT ({key})")
    print("=" * 60)
    print(full)
    print("\nATTACH:" if attach else "\nATTACH: nothing (no approved reference yet)")
    for a in attach:
        print("  ", pretty(a))
    print(f"\nSAVE results into: {pretty(os.path.join(media, 'inbox'))}  then run: lgc.py ingest {p['project']['id']} {key}")


SETTLE_S = 5        # an inbox file changed in the last 5 s may still be saving: leave it for the next run


def name_key(fname, shot_ids=(), keys=()):
    """The key a file names itself by: S03_start.png -> S03_start, s04_end_a.png -> S04_end, S07.png -> S07,
    "S03_start (1).png" -> S03_start, S09_hit2.png -> S09_hit2;
    otherwise the longest reference key (prompts.yaml, masters) the name starts with.
    None if the name says nothing Studio knows."""
    stem = re.sub(r"\s*\(\d+\)$", "", os.path.splitext(os.path.basename(fname))[0]).strip()
    by = {str(s).lower(): str(s) for s in shot_ids}
    m = re.match(r"^([A-Za-z]+\d+[a-z]?)(?:[_\-\s]+(start|end|hit\d+)(?![a-z]))?(?:[_\-\s].*)?$", stem, re.I)
    if m and m.group(1).lower() in by:
        sid = by[m.group(1).lower()]
        return f"{sid}_{m.group(2).lower()}" if m.group(2) else sid
    s = stem.lower()
    for k in sorted({str(k) for k in keys if k}, key=len, reverse=True):
        kl = k.lower()
        if s == kl or (s.startswith(kl) and s[len(kl)] in "_- "):
            return k
    return None


def key_shot(key, shot_ids=()):
    """The shot a key belongs to (S03_start -> S03), or None for a reference key."""
    by = {str(s).lower(): str(s) for s in shot_ids}
    k = str(key or "")
    if k.lower() in by:
        return by[k.lower()]
    m = re.match(r"^(.+?)_(start|end)$", k, re.I)
    return by.get(m.group(1).lower()) if m else None


def _status_to_stills_ready(d, p, shots, sids):
    """After filing: a shot that was planned becomes "stills_ready" (frames to review) in review.yaml. Never downgrades."""
    import yaml
    cur = {s.get("id"): s.get("status", "planned") for s in (shots or [])}
    todo = [s for s in sids if cur.get(s, "planned") in ("planned", "idea", "framed")]
    if not todo:
        return []
    f = os.path.join(d, "review.yaml")
    rv = (yaml.safe_load(open(f, encoding="utf-8")) or {}) if os.path.exists(f) else {}
    k = p.get("_version") or "_"
    for sid in todo:
        rv.setdefault(k, {}).setdefault(sid, {})["status"] = "stills_ready"
    head = "# Written by `lgc.py ui`: approvals per version, merged over shots.yaml by lgc.load(). Safe to edit by hand.\n"
    open(f, "w", encoding="utf-8").write(head + yaml.safe_dump(rv, allow_unicode=True, sort_keys=False))
    return todo


def cmd_ingest(d, p, media, key, takes_csv, shot_ids=None, shots=None, keys=None, by_name=None, ready_files=None, requests=None):
    """File inbox images. No key: each image by its own name (name_key); names Studio can't read stay in the inbox.
    A key: every image under that key (the old one-key use). by_name=True with a key: by name first, the rest under the key.
    Files changed in the last SETTLE_S seconds are left for the next run. Shots that were planned become stills_ready."""
    inbox = os.path.join(media, "inbox")
    os.makedirs(inbox, exist_ok=True)
    files = sorted(f for f in os.listdir(inbox) if re.search(r"\.(png|jpe?g|webp)$", f, re.I))
    if ready_files is not None:
        files = [f for f in files if f in ready_files]
    if not files:
        raise SystemExit(f"inbox is empty: save ChatGPT images into {inbox}")
    shot_ids = list(shot_ids or [])
    if by_name is None:
        by_name = not key
    now = time.time()
    fresh = [f for f in files if ready_files is None and now - os.path.getmtime(os.path.join(inbox, f)) < SETTLE_S]
    files = [f for f in files if f not in fresh]
    plan, unnamed = [], []
    for f in files:
        k = name_key(f, shot_ids, keys or []) if by_name else None
        k = k or key
        if k:
            plan.append((f, k))
        else:
            unnamed.append(f)
    if not plan:
        msg = []
        if fresh:
            msg.append(f"{len(fresh)} file(s) still saving, try again in a few seconds: {', '.join(fresh)}")
        if unnamed:
            msg.append(f"no shot or key in the name: {', '.join(unnamed)} (name them like S03_start.png, or file them with a key: lgc.py ingest <id> <key>)")
        raise SystemExit("; ".join(msg) or "nothing to file")
    done, touched = [], []
    for f, k in plan:
        sd = os.path.join(media, "stills")
        sid = key_shot(k, shot_ids)
        if p.get("_version") and p.get("_stills_v") and sid:
            sd = p["_stills_v"]   # shot frames are per version; reference images stay shared
        os.makedirs(sd, exist_ok=True)
        n = 1
        while any(os.path.exists(os.path.join(sd, f"{k}_gpt{n}{e}")) for e in (".png", ".jpg", ".jpeg", ".webp")):
            n += 1
        ext = os.path.splitext(f)[1].lower()
        dst = os.path.join(sd, f"{k}_gpt{n}{ext}")
        shutil.move(os.path.join(inbox, f), dst)
        if (requests or {}).get(k):
            from studio_files import write_text
            write_text(os.path.splitext(dst)[0] + ".json", json.dumps(requests[k], ensure_ascii=False, indent=2) + "\n")
        with take_lock(takes_csv), open(takes_csv, "a", encoding="utf-8", newline="") as fh:
            csv.writer(fh).writerow([datetime.date.today().isoformat(), k, "still", "chatgpt-desktop", "chatgpt image (Plus)",
                                     f"ingested from inbox ({f})", "0", "", "candidate", "", os.path.basename(dst), p.get("_version") or ""])
        done.append((dst, k, sd))
        if sid and sid not in touched:
            touched.append(sid)
    for k in dict.fromkeys(k for _, k, _ in done):
        sd = next(x for _, kk, x in done if kk == k)
        sheet = os.path.join(media, "qc", f"compare-{k}.jpg")
        os.makedirs(os.path.dirname(sheet), exist_ok=True)
        cands = sorted(x for x in os.listdir(sd) if x.startswith(k + "_") and re.search(r"\.(png|jpe?g|webp)$", x, re.I))
        try:
            contact(sd, cands, sheet)
            print(f"comparison sheet ({k}):", pretty(sheet))
        except Exception as e:      # no Pillow: the stills are filed anyway
            print(f"no comparison sheet for {k} ({type(e).__name__})")
    for x, k, _ in done:
        print("ingested", os.path.basename(x), f"(key {k})")
    up = _status_to_stills_ready(d, p, shots, touched)
    if up:
        print("frames to review:", ", ".join(up))
    if fresh:
        print(f"left in the inbox, still saving: {', '.join(fresh)}")
    if unnamed:
        print(f"left in the inbox, no shot or key in the name: {', '.join(unnamed)}")


def contact(folder, files, out):
    import tempfile
    tmp = tempfile.mkdtemp(prefix="lgc-cmp-")
    tiles = []
    for i, f in enumerate(files):
        o = os.path.join(tmp, f"{i:03d}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(folder, f), "-vf",
                        f"scale=360:640:force_original_aspect_ratio=decrease,pad=360:640:(ow-iw)/2:(oh-ih)/2:white,"
                        f"drawtext=text='{f}':x=6:y=6:fontsize=16:fontcolor=white:box=1:boxcolor=black@0.55", o])
        if os.path.exists(o):
            tiles.append(o)
    if tiles:
        cols = min(4, len(tiles)); rows = (len(tiles) + cols - 1) // cols
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", os.path.join(tmp, "%03d.png"),
                        "-vf", f"tile={cols}x{rows}", "-frames:v", "1", out])
    shutil.rmtree(tmp)


# ---------- API shot frames ----------
def atlas_key(env):
    return env.get("ATLASCLOUD_API_KEY") or env.get("ATLAS_API_KEY")


def _curl(args):
    r = subprocess.run(["curl", "-s", "-m", "120"] + args, capture_output=True, text=True)
    return json.loads(r.stdout)


def _atlas_base():
    """https://api.atlascloud.ai; LGC_ATLAS_BASE_URL in the process environment points it at a stand-in (tests only)."""
    return (studio_config.get("LGC_ATLAS_BASE_URL") or "https://api.atlascloud.ai").rstrip("/")


def atlas_image(key, prompt, ref_paths, quality="high", size=IMG_SIZE):
    """size: one of SIZES values."""
    base = _atlas_base()
    poll = float(studio_config.get("LGC_ATLAS_POLL_S") or 4)
    urls = []
    for rp in ref_paths[:16]:
        js = _curl(["-X", "POST", "-H", f"Authorization: Bearer {key}", base + "/api/v1/model/uploadMedia", "-F", f"file=@{rp}"])
        u = js.get("url") or (js.get("data") or {}).get("download_url")
        if not u:
            raise RuntimeError(f"upload failed for {rp}: {js}")
        urls.append(u)
    if not urls:
        raise RuntimeError("frames need at least one approved reference image (approve a master first)")
    body = {"model": IMG_MODEL, "images": urls, "prompt": prompt, "size": size, "quality": quality, "output_format": "png"}
    js = _curl(["-X", "POST", "-H", f"Authorization: Bearer {key}", "-H", "Content-Type: application/json",
                base + "/api/v1/model/generateImage", "-d", json.dumps(body)])
    pid = (js.get("data") or {}).get("id")
    if not pid:
        raise RuntimeError(f"submit failed: {js}")
    for _ in range(int(180 / max(poll, 0.01)) if poll < 4 else 45):
        time.sleep(poll)
        d = _curl(["-H", f"Authorization: Bearer {key}", f"{base}/api/v1/model/prediction/{pid}"]).get("data") or {}
        if d.get("status") == "completed":
            return pid, d["outputs"][0]
        if d.get("status") == "failed":
            raise RuntimeError(f"generation failed: {d.get('error')}")
    raise RuntimeError(f"timed out; prediction {pid} still running (check Atlas usage history)")


# Still models: rules/models.yaml `images:` entries that name a provider. atlas_flare is GPT Image 2.5 Flare on Atlas
# (flat $0.044 an image, ATLASCLOUD_API_KEY); openai_flare and openai_sunburst call the OpenAI Images API directly with
# Grace's own key (OPENAI_API_KEY in pipeline/.env), billed per token. Which one a still uses: the window's pick (with
# the different-model tick in Studio), else project.yaml `still_model`, else openai_flare when the key is set, else atlas_flare.
OPENAI_KEY_MSG = "Add your OpenAI key to pipeline/.env (OPENAI_API_KEY=...)"
OPENAI_BASE = "https://api.openai.com/v1"
_OAI_RATES = {"text_in": 5.00, "image_in": 8.00, "image_out": 30.00}          # USD per 1M tokens; models.yaml wins
_OAI_EST = {"out_per_mp": {"low": 190, "medium": 420, "high": 1680, "xhigh": 2990, "max": 6700, "auto": 6700},
            "image_in_each": 1600, "text_chars_per_token": 3, "margin": 1.25}
_OAI_SIZES = {"9:16": "1152x2048", "16:9": "2048x1152", "1:1": "1536x1536"}
STILL_FALLBACK = {
    "atlas_flare": {"provider": "atlas", "model": IMG_MODEL, "label": "GPT Image 2.5 Flare on Atlas", "quality": "high",
                    "usd_per_image": IMG_COST["high"], "sizes": dict(SIZES)},
    "openai_flare": {"provider": "openai", "model": "gpt-image-2.5-flare", "label": "OpenAI GPT Image 2.5 Flare (your credits)",
                     "quality": "high", "sizes": dict(_OAI_SIZES), "usd_per_1m": dict(_OAI_RATES), "est_tokens": dict(_OAI_EST)},
    "openai_sunburst": {"provider": "openai", "model": "gpt-image-2.5-sunburst", "label": "OpenAI GPT Image 2.5 Sunburst (your credits)",
                        "quality": "high", "sizes": dict(_OAI_SIZES), "usd_per_1m": dict(_OAI_RATES), "est_tokens": dict(_OAI_EST)},
}


def still_models():
    """id -> spec for every still model, from rules/models.yaml `images:` (entries with provider atlas or openai) over the
    built-in fallback."""
    out = {k: dict(v) for k, v in STILL_FALLBACK.items()}
    try:
        import yaml
        f = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rules", "models.yaml")
        try:
            import lgc as _L                  # parse cache (2026-11-29); images.py also runs on its own
            y = _L.yload(f) or {}
        except ImportError:
            y = yaml.safe_load(open(f, encoding="utf-8")) or {}
    except Exception:
        y = {}
    for k, v in (y.get("images") or {}).items():
        if isinstance(v, dict) and v.get("provider") in ("atlas", "openai"):
            out[k] = dict(out.get(k) or {}, **v)
    return out


def openai_key(env):
    """The key, or "" when it is missing or empty. Callers only test it; it is never printed or written anywhere."""
    return str((env or {}).get("OPENAI_API_KEY") or "").strip()


def resolve_still_model(p, env, picked=None):
    """-> (still model id, where it came from: picked | project | studio)."""
    models = still_models()
    if picked:
        m, src = str(picked).strip(), "picked"
    else:
        sm = ((p or {}).get("project") or {}).get("still_model")
        if sm:
            m, src = str(sm).strip(), "project"
        else:
            m, src = ("openai_flare" if openai_key(env) else "atlas_flare"), "studio"
    if m not in models:
        raise SystemExit(f"unknown still model {m} ({'project.yaml still_model' if src == 'project' else src}); "
                         f"known: {', '.join(sorted(models))}")
    return m, src


def still_size(spec, aspect):
    sz = spec.get("sizes") or SIZES
    return sz.get(aspect) or sz.get("9:16") or IMG_SIZE


def _rates(spec):
    r = dict(_OAI_RATES)
    r.update({k: float(v) for k, v in (spec.get("usd_per_1m") or {}).items() if k in r})
    return r


def estimate_still(spec, size, n_refs, prompt, quality=None):
    """Dollars for ONE image -> (usd, detail). Atlas: its flat rate. OpenAI: a conservative token estimate from the
    rates and token guesses in rules/models.yaml (output tokens per megapixel by quality, tokens per input image, prompt
    characters per token, times a safety margin). The real cost comes from the response's usage after the call."""
    if spec.get("provider") != "openai":
        return float(spec.get("usd_per_image", IMG_COST["high"])), {"flat": True}
    q = quality or spec.get("quality") or "high"
    t = dict(_OAI_EST, **(spec.get("est_tokens") or {}))
    opm = dict(_OAI_EST["out_per_mp"], **(t.get("out_per_mp") or {}))
    w, h = (int(x) for x in str(size).lower().split("x"))
    r = _rates(spec)
    out_t = float(opm.get(q, opm["max"])) * w * h / 1e6
    img_t = float(t["image_in_each"]) * n_refs
    txt_t = len(prompt or "") / float(t["text_chars_per_token"])
    usd = (out_t * r["image_out"] + img_t * r["image_in"] + txt_t * r["text_in"]) / 1e6 * float(t["margin"])
    return round(usd, 4), {"quality": q, "output_tokens": int(out_t), "image_input_tokens": int(img_t),
                           "text_input_tokens": int(txt_t), "margin": float(t["margin"])}


def usage_cost(spec, usage):
    """Dollars for one OpenAI response (all images in it) from its `usage`, or None when there is none. Input tokens
    without a text/image split are priced at the image rate and every output token at the image output rate (the
    higher rates), so the figure errs high; cached-input discounts are not applied."""
    if not isinstance(usage, dict) or not usage:
        return None
    r = _rates(spec)
    det = usage.get("input_tokens_details") or {}
    if "text_tokens" in det or "image_tokens" in det:
        tt, it = int(det.get("text_tokens") or 0), int(det.get("image_tokens") or 0)
    else:
        tt, it = 0, int(usage.get("input_tokens") or 0)
    ot = int(usage.get("output_tokens") or 0)
    return round((tt * r["text_in"] + it * r["image_in"] + ot * r["image_out"]) / 1e6, 6)


def _scrub(s, key):
    s = str(s)
    return s.replace(key, "***") if key else s


def _mime(path):
    e = os.path.splitext(path)[1].lower()
    return {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}.get(e, "image/png")


def _cq(s):
    return str(s).replace("\\", "\\\\").replace('"', '\\"')


def _openai_http(key, url, form=None, files=None, json_body=None, timeout=600):
    """One POST to the OpenAI API with curl -> (HTTP status, parsed JSON). The key reaches curl as a config line on
    stdin: never on the command line (no `ps`), in a file, a log or any output. curl uses HTTPS_PROXY / https_proxy
    and NO_PROXY from the environment when they are set; no Atlas or other proxy is needed. Tests replace this function."""
    import tempfile
    tmp = tempfile.mkdtemp(prefix="lgc-oai-")
    try:
        out_f = os.path.join(tmp, "out.json")
        args = ["curl", "-sS", "-m", str(int(timeout)), "-K", "-", "-o", out_f, "-w", "%{http_code}", "-X", "POST"]
        if json_body is not None:
            jf = os.path.join(tmp, "req.json")
            with open(jf, "w", encoding="utf-8") as fh:
                json.dump(json_body, fh, ensure_ascii=False)
            args += ["-H", "Content-Type: application/json", "--data-binary", "@" + jf]
        for k, v in form or []:
            args += ["--form-string", f"{k}={v}"]
        for k, path in files or []:
            args += ["-F", f'{k}=@"{_cq(path)}";type={_mime(path)}']
        args.append(url)
        cfg = 'header = "Authorization: Bearer ' + _cq(key) + '"\n'
        r = subprocess.run(args, input=cfg, capture_output=True, text=True, timeout=timeout + 30)
        tail = (r.stdout or "").strip()[-3:]
        code = int(tail) if tail.isdigit() else 0
        if code == 0:
            raise RuntimeError("could not reach OpenAI: " + _scrub((r.stderr or "").strip()[-300:] or f"curl exit {r.returncode}", key))
        try:
            js = json.load(open(out_f, encoding="utf-8")) if os.path.exists(out_f) else {}
        except ValueError:
            js = {"_raw": _scrub(open(out_f, encoding="utf-8", errors="replace").read()[:300], key)}
        return code, js
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def openai_image(key, spec, prompt, ref_paths, size, n=1, quality=None, base=None):
    """GPT Image 2.5 on the OpenAI Images API -> (request id, [png bytes], usage or None).
    No reference images: POST /images/generations (JSON). With references: POST /images/edits (multipart, every image
    as image[], in attach order, at most 16)."""
    base = (base or OPENAI_BASE).rstrip("/")
    fields = {"model": spec["model"], "prompt": prompt, "size": size, "quality": quality or spec.get("quality") or "high",
              "n": int(n), "output_format": "png"}
    fields.update(spec.get("extra") or {})          # any other API field, from models.yaml (e.g. moderation)
    if ref_paths:
        code, js = _openai_http(key, base + "/images/edits", form=[(k, str(v)) for k, v in fields.items()],
                                files=[("image[]", r_) for r_ in ref_paths[:16]])
    else:
        code, js = _openai_http(key, base + "/images/generations", json_body=fields)
    if code != 200:
        err = js.get("error") if isinstance(js, dict) else None
        msg = (err or {}).get("message") if isinstance(err, dict) else None
        raise RuntimeError(_scrub(f"OpenAI answered {code}: {msg or str(js)[:300]}", key))
    imgs = [base64.b64decode(x["b64_json"]) for x in (js.get("data") or []) if isinstance(x, dict) and x.get("b64_json")]
    if not imgs:
        raise RuntimeError("OpenAI returned no image")
    return f"openai-{js.get('created') or int(time.time())}", imgs, js.get("usage")


def make_stills(model_id, spec, env, prompt, refs, size, n, est_each, errs=None):
    """Generate n images with a still model -> list of {data|url, id, usage, cost, cost_src}. Atlas: one call per image
    (a failed one is printed and skipped, as before). OpenAI: one call for all n; each image's cost is the response's
    usage cost divided by n, or the estimate when the response has no usage."""
    out = []
    if spec.get("provider") == "openai":
        key = openai_key(env)
        if not key:
            raise SystemExit(OPENAI_KEY_MSG)
        try:
            rid, imgs, usage = openai_image(key, spec, prompt, refs, size, n=n, base=(env or {}).get("OPENAI_BASE_URL"))
        except Exception as e:
            print("failed:", _scrub(e, key))
            if errs is not None:
                errs.append(_scrub(e, key))
            return out
        c = usage_cost(spec, usage)
        each = round(c / len(imgs), 6) if c is not None else est_each
        for i, b in enumerate(imgs):
            out.append({"data": b, "id": f"{rid}-{i + 1}", "usage": usage, "n_in_call": len(imgs), "cost": each,
                        "cost_src": "usage" if c is not None else "estimate"})
        return out
    key = atlas_key(env)
    if not key:
        raise SystemExit("no ATLASCLOUD_API_KEY in pipeline/.env")
    for i in range(n):
        try:
            pid, url = atlas_image(key, prompt, refs, quality=spec.get("quality") or "high", size=size)
        except Exception as e:
            print("failed:", e)
            if errs is not None:
                errs.append(str(e))
            continue
        out.append({"url": url, "id": pid, "usage": None, "cost": float(spec.get("usd_per_image", IMG_COST["high"])), "cost_src": "flat"})
    return out


def save_still(item, out):
    if item.get("data") is not None:
        with open(out, "wb") as fh:
            fh.write(item["data"])
    else:
        subprocess.run(["curl", "-s", "-L", "-m", "120", "-o", out, item["url"]], check=True)


def _tok_text(u):
    if not isinstance(u, dict):
        return "no usage"
    det = u.get("input_tokens_details") or {}
    if "text_tokens" in det or "image_tokens" in det:
        inp = f"in {det.get('text_tokens', 0)} text + {det.get('image_tokens', 0)} image"
    else:
        inp = f"in {u.get('input_tokens', 0)}"
    return f"tokens {inp}, out {u.get('output_tokens', 0)}"


def log_still(d, takes_csv, shot, model_id, spec, size, item, out, version, est_each, extra=None):
    """Sidecar JSON, one takes.csv row and (OpenAI) one jobs.jsonl line for a finished still. cost_usd in takes.csv is
    what counts against the project budget: OpenAI's usage cost when the response had usage, else the estimate."""
    q = spec.get("quality") or "high"
    side = dict(extra or {})
    side.update({"model": spec.get("model"), "still_model": model_id, "provider": spec.get("provider"), "size": size,
                 "quality": q, "prediction": item["id"], "est_cost": est_each, "cost_usd": item["cost"], "cost_src": item["cost_src"]})
    if item.get("usage") is not None:
        side["usage"] = item["usage"]
        side["usage_images_in_call"] = item.get("n_in_call", 1)
    json.dump(side, open(out.replace(".png", ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sidecar = os.path.basename(out).replace(".png", ".json")
    if spec.get("provider") == "openai":
        tool, mdl = "openai", f"{spec.get('model')} {q} {size}"
        ref = f"{sidecar} {item['id'][:24]} {_tok_text(item.get('usage'))}" + ("" if item["cost_src"] == "usage" else " (cost estimated)")
    else:
        tool, mdl, ref = "atlas", f"gpt-image-2.5 {q} {size}", f"{sidecar} {item['id'][:12]}"
    with take_lock(takes_csv), open(takes_csv, "a", encoding="utf-8", newline="") as fh:
        csv.writer(fh).writerow([datetime.date.today().isoformat(), shot, "still", tool, mdl, ref, f"{item['cost']}", "", "candidate", "",
                                 os.path.basename(out), version or ""])
    if spec.get("provider") == "openai":
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import videogen as V
        now = datetime.datetime.now().isoformat(timespec="seconds")
        V.append_job(d, {"pid": item["id"], "shot": shot, "type": "still", "provider": "openai", "model": spec.get("model"),
                         "still_model": model_id, "quality": q, "size": size, "state": "done", "est_cost": est_each,
                         "cost_usd": item["cost"], "cost_src": item["cost_src"], "usage": item.get("usage"),
                         "usage_images_in_call": item.get("n_in_call", 1), "file": os.path.basename(out),
                         "submitted": now, "finished": now, "version": version or ""})


def openai_masters(d, shot_id):
    """A shot's masters for the OpenAI provider, by the same rule as Dreamina (videogen.shot_masters: project.yaml
    `masters:`, approved only) -> [(path, note)]. Raises videogen.MissingMasters when one it needs is missing."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import videogen as V
    refs, missing = V.shot_masters(d, shot_id)
    if missing:
        raise V.MissingMasters(shot_id, missing)
    return [(p_, n_) for p_, n_, _ in refs]


LAST_SENT = []          # [(path, label)] of the last frame_plan, in attach order: what the frames window shows (2026-11-28)


def room_reference(d, p, media, shot, shots, which, *, editing=False):
    import blocking
    import geography

    if not shot:
        if geography.required(p):
            raise geography.RoomMasterError("Choose a shot and room before editing this still.")
        return None
    scene = blocking.load_scenes(d).get(shot.get("scene"))
    return geography.room_master_reference(p, scene, shot, shots, which,
                                           lambda file: resolve(d, os.path.join(media, "stills"), file),
                                           editing=editing)


def still_references(d, p, media, shot, shots, which, *, editing=False, props_only=False):
    """Resolve registered scene references for generation."""
    import geography
    import prop_refs

    props = prop_refs.resolve_props(d, prop_refs.scene_for(d, shot), shot) if shot else []
    if props_only:
        return props

    room = room_reference(d, p, media, shot, shots, which, editing=editing)
    refs = ([room] if room else []) + props
    source = geography.setup_reference(shot, shots) if shot and which == "start" and not editing else None
    if source:
        path = resolve(d, os.path.join(media, "stills"), source["keeper_still"])
        if path and os.path.isfile(path) and not any(os.path.abspath(path) == os.path.abspath(r[0]) for r in refs):
            role = (f"the same camera setup ({shot['camera_setup']}, shot {source['id']}): same camera position, lens, distance "
                    "between the people, room and furniture; only the moment (pose, expression, what is in their hands) changes as the card says")
            refs.append((path, role))
    return refs


def frame_plan(d, p, P, shots, media, shot, shot_id, which, fix, provider, dry=False):
    """-> (refs, prompt, base): what a frame or fix sends, in attach order. Shared by every still provider; only where the
    masters come from differs (OpenAI: the Dreamina rule, a missing master skips the shot)."""
    sd = os.path.join(media, "stills")
    import geography
    import prop_refs
    try:
        shot_refs = still_references(d, p, media, shot, shots, which, editing=bool(fix))
    except (geography.RoomMasterError, prop_refs.PropReferenceError) as error:
        raise SystemExit(str(error)) from error
    if fix:
        src, instruction = fix[0], fix[1]
        extra = [resolve(d, sd, r) for r in (fix[2] if len(fix) > 2 else []) or []]
        extra = [r for r in extra if os.path.isfile(r)]
        srcp = resolve(d, sd, src)
        prompt = instruction.rstrip(". ") + ". Change nothing else: same people, positions, framing, light and style."
        labels = dict(shot_refs)
        extra = list(dict.fromkeys(path for path in [*labels, *extra] if path != srcp))
        if labels:
            prompt += ref_legend([srcp, *extra], {srcp: "the still to edit", **labels})
        if extra:          # the stills check's references (auto-fix): the first image is the one to edit
            prompt += " Edit the first attached image; the other attached images are references only (faces, hair, costume, place)."
        LAST_SENT[:] = [(srcp, "the still to edit")] + [(r_, labels.get(r_, "reference")) for r_ in extra]
        return [srcp] + extra, prompt, os.path.splitext(os.path.basename(srcp))[0] + "_fix"
    line, cl = layout_for(d, shot)
    lab = dict(shot_refs)
    refs = list(lab)
    if provider == "openai":
        for r_, note in openai_masters(d, shot_id):
            if r_ not in refs:
                refs.append(r_)
                lab[r_] = note
    else:
        prop_names = prop_refs.registered_names(prop_refs.scene_for(d, shot))
        ids = [mid for mid in shot_ref_ids(p, shot) if str(mid).casefold() not in prop_names]
        for m in masters_for(p, ids):
            r_ = resolve(d, sd, m["file"])
            if r_ not in refs:
                refs.append(r_)
                lab[r_] = master_label(m, d, shot.get("scene"))
    src_id = None
    if which == "end":
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import lgc as _L
        src_id = _L.end_from(shot, shots)
    if src_id:
        # a chained shot whose end_frame says its end still is made from another shot's approved end still
        sf = (next((x for x in shots if x.get("id") == src_id), {}) or {}).get("end_frame_file")
        if not sf:
            raise SystemExit(f"{shot_id}: the end frame is made from {src_id}'s end still, which is not approved yet; approve it first")
        refs = [resolve(d, sd, sf)] + refs
        lab[refs[0]] = "the approved last frame of the shot before, which this end frame is made from"
        line = (line or "") + (" Make this END frame from the first attached image: the same people, costumes, place, light and weather,"
                               " changed only as the description says.")
    elif which == "end":
        st = shot.get("keeper_still")
        if not st:
            raise SystemExit(f"{shot_id}: approve a start frame first (keeper_still), the end frame is made from it")
        refs = [resolve(d, sd, st)] + refs
        lab[refs[0]] = "the approved start frame of this shot"
    if which == "start":
        ef, eline = before_end(d, sd, shot)
        if ef:
            refs = [ef] + refs
            lab[ef] = "the approved end frame this start frame leads into"
            line = (line or "") + eline
    if which == "start" and shot.get("ref_image"):
        rf, rline = reframe_ref(d, sd, shot, active_aspect(d, p))
        refs = [rf] + refs
        lab[rf] = "the approved scene to re-frame"
        line = (line or "") + rline
    if cl:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import blocking as B
        view = os.path.join(p.get("_vroot") or media, "qc", "blocking", f"{shot_id}_view.png")
        os.makedirs(os.path.dirname(view), exist_ok=True)
        B.draw_view(cl[0], cl[1], shot, view)
        refs.append(view)
        lab[view] = "layout guide only (where each person stands and how big they are; not its colors or shapes)"
        line = (line or "") + " The last attached image is a layout guide only: match where each person stands and how big they are, not its colors or shapes."
    line = (line or "") + ref_legend(refs, lab)
    prompt = shot_prompt(p, P, shot, line, which, aspect=active_aspect(d, p))
    LAST_SENT[:] = [(r_, lab.get(r_, "reference")) for r_ in refs]
    return refs, prompt, f"{shot_id}_{which}"


def cmd_frames(d, p, P, shots, media, shot_id, which, n, env, budget_left, takes_csv, fix=None, dry=False, model=None):
    global _VSTILLS
    _VSTILLS = p.get("_stills_v")
    shot = next((s for s in shots if s.get("id") == shot_id), None)
    if not shot and not fix:
        raise SystemExit(f"no shot {shot_id} in shots.yaml")
    sm, src = resolve_still_model(p, env, model)
    spec = still_models()[sm]
    prov = spec.get("provider")
    if prov == "openai" and not openai_key(env):
        raise SystemExit(OPENAI_KEY_MSG)
    out_dir = p.get("_stills_v") or os.path.join(media, "stills")     # per-version frames when the project has versions
    os.makedirs(out_dir, exist_ok=True)
    try:
        refs, prompt, base = frame_plan(d, p, P, shots, media, shot, shot_id, which, fix, prov, dry)
    except Exception as e:
        if type(e).__name__ != "MissingMasters":
            raise
        if not dry:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import videogen as V
            V.record_skip(d, shot_id, sm, prov, e.missing, p.get("_version") or "")
        raise SystemExit("WARNING " + str(e))
    if prov == "atlas" and not refs:
        raise SystemExit("frames need at least one approved reference image (approve a master first)")
    if len(refs) > 16:
        import prop_refs
        if any(prop_refs.is_prop_reference(dict(LAST_SENT).get(path)) for path in refs[16:]):
            raise SystemExit(f"{shot_id}: the API reference limit would drop an approved recurring prop. Nothing was sent.")
        print(f"note: {len(refs)} images to attach, the API takes 16; the last {len(refs) - 16} are left out")
        refs = refs[:16]
    size = still_size(spec, active_aspect(d, p))
    each, det = estimate_still(spec, size, len(refs), prompt)
    est = round(each * n, 4)
    if budget_left is not None and est > budget_left:
        raise SystemExit(f"REFUSED: {n} image(s) est ${est:.3f}, only ${budget_left:.2f} left")
    if dry:
        how = (f"{spec.get('quality') or 'high'}, " + ("edits with " + str(len(refs)) + " image(s)" if refs else "generations, text only")) if prov == "openai" else (spec.get("quality") or "high")
        print(f"[dry run] {base} at {size}: {n} image(s), est ${est:.3f} · model {sm} ({spec.get('label')}, {how}; {src})")
        if prov == "openai":
            print(f"estimate per image: about {det['output_tokens']} output, {det['image_input_tokens']} image input and "
                  f"{det['text_input_tokens']} text input tokens, x{det['margin']} margin, at the rules/models.yaml rates "
                  "(verify on the OpenAI pricing page); the real cost from OpenAI's usage is logged after")
        lab_ = dict(LAST_SENT)
        print(f"refs: {[os.path.basename(r) for r in refs]}\nprompt: {prompt}")
        print("sent: " + json.dumps([{"file": os.path.basename(r), "path": r, "label": lab_.get(r, "reference")} for r in refs], ensure_ascii=False))
        return
    if shot:
        import prop_refs
        prop_refs.record_links(d, {shot_id: prop_refs.links_for(prop_refs.scene_for(d, shot), shot)})
    made = make_stills(sm, spec, env, prompt, refs, size, n, each)
    for item in made:
        k = 1
        while os.path.exists(os.path.join(out_dir, f"{base}_c{k}.png")):
            k += 1
        out = os.path.join(out_dir, f"{base}_c{k}.png")
        save_still(item, out)
        log_still(d, takes_csv, shot_id, sm, spec, size, item, out, p.get("_version"), each,
                  {"prompt": prompt, "refs": [os.path.basename(r) for r in refs],
                   "references": [{"path": path, "role": dict(LAST_SENT).get(path, "reference")} for path in refs],
                   **({"retake_reason": fix[1]} if fix else {})})
        if prov == "openai":
            print(f"cost ${item['cost']:.4f} ({'from OpenAI usage' if item['cost_src'] == 'usage' else 'estimated, no usage in the answer'}; "
                  f"{_tok_text(item.get('usage'))})")
        print(out)


# ---------- character references from the bibles (Dec 7, 罗真与杨也) ----------
def charref_prompt(char_id, entry, aspect="16:9"):
    """A reference image for one bible character: the face and look every still must keep. Text only (no references)."""
    import yaml as _y
    import masterroles
    creature = masterroles.is_creature({"id": char_id, "kind": "character"})
    body = _y.safe_dump(entry, allow_unicode=True, sort_keys=False) if not isinstance(entry, str) else entry
    if creature:
        head = (f"Reference sheet for the animal {char_id}: the same animal shown twice side by side, a full side view and a "
                "three-quarter front view, sitting, plain light grey studio background, soft even light, photoreal.")
    else:
        head = (f"Character reference for {char_id}: the same person shown twice side by side, a head-and-shoulders portrait "
                "facing camera and a full-length standing view, neutral expression, plain light grey studio background, soft "
                "even light, photoreal film still, East Asian contemporary adult.")
    return (head + " Follow this character bible exactly (face anchors first; where it lists looks for different scenes, "
            "use the look for the most scenes):\n" + body[:3500] + f"\nFraming {framing_words(aspect)}. No text, no labels, no captions.")


def cmd_charref(d, p, media, char_id, entry, env, budget_left, takes_csv, n=1, model=None):
    """Make n reference candidates for one character into masters/ -> [paths]. Logged like any still (takes.csv row
    'ref:<id>'), so the spend counts against the budget."""
    sm, src = resolve_still_model(p, env, model)
    spec = still_models()[sm]
    if spec.get("provider") == "openai" and not openai_key(env):
        raise SystemExit(OPENAI_KEY_MSG)
    if spec.get("provider") == "atlas":
        raise SystemExit("character references need a text-to-image still model (Atlas Flare needs a reference image)")
    aspect = active_aspect(d, p)
    prompt = charref_prompt(char_id, entry, aspect)
    size = still_size(spec, aspect)
    each, _ = estimate_still(spec, size, 0, prompt)
    if budget_left is not None and each * n > budget_left:
        raise SystemExit(f"REFUSED: {n} image(s) est ${each * n:.3f}, only ${budget_left:.2f} left")
    out_dir = os.path.join(d, "masters")
    os.makedirs(out_dir, exist_ok=True)
    made = make_stills(sm, spec, env, prompt, [], size, n, each)
    outs = []
    for item in made:
        k = 1
        while os.path.exists(os.path.join(out_dir, f"{char_id}_ref_c{k}.png")):
            k += 1
        out = os.path.join(out_dir, f"{char_id}_ref_c{k}.png")
        save_still(item, out)
        log_still(d, takes_csv, f"ref:{char_id}", sm, spec, size, item, out, p.get("_version"), each, {"prompt": prompt, "refs": []})
        print(out)
        outs.append(out)
    return outs
