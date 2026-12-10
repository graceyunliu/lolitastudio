#!/usr/bin/env python3
"""Room cards (2026-11-28, docs/specs/room-apply-2026-11-28/): proposals Grace can act on.

A seat proposes; Studio turns each usable proposal into a card under the seat's bubble; Grace applies, undoes or
dismisses it. Seats never write. Text edits (one text field of one shot in shots.yaml, or one passage of a project
.md/.txt file) are written through the Shots drawer's own write functions (passed in as `writers` by ui.py), with a
backup, a read-back check, a proposal_update line, a Studio line in the Room and a row in room/changes.md. Cards that
make something (stills, clips, a beat take, a stills check) are never applied here: the page opens Studio's usual
window, which shows the cost first and spends only when Grace confirms.

Room lines (room.jsonl, appended, never rewritten):
  {"kind": "proposal", "speaker": <seat>, "ref": <bubble id>, "text": <label>, "meta": {pkind, target, text, base, why, label, body}}
  {"kind": "proposal_update", "speaker": "grace", "ref": <proposal id>, "meta": {state, reason, msg, backup, before, after}}
"""
import datetime, json, os, re, shutil
from autoedit import CUT_ACTIONS, room_edit, room_edit_statuses

HERE = os.path.dirname(os.path.abspath(__file__))

# field -> the words a card uses (ux-spec v2). Nothing else is ever written from a card.
EDIT_FIELDS = {"motion_prompt": "motion prompt", "camera": "camera", "framing": "framing", "composition": "composition",
               "subject_action": "action", "camera_setup": "camera setup", "start_frame": "start frame text", "end_frame": "end frame text", "emotion": "feeling",
               "set": "set", "sfx": "sound", "beat": "beat title", "lyric": "lyric", "notes": "notes"}
ORDER = ["beat", "lyric", "framing", "composition", "camera", "camera_setup", "subject_action", "emotion", "set", "sfx", "start_frame", "end_frame",
         "motion_prompt", "notes"]
FIELD_ALIAS = {"motion": "motion_prompt", "prompt": "motion_prompt", "motion_text": "motion_prompt", "video_prompt": "motion_prompt",
               "camera_line": "camera", "camera_move": "camera", "action": "subject_action", "start": "start_frame",
               "start_frame_text": "start_frame", "end": "end_frame", "end_frame_text": "end_frame", "sound": "sfx",
               "feeling": "emotion", "beat_title": "beat"}
KIND_ALIAS = {"edit_text": "edit", "set": "edit", "update": "edit", "set_field": "edit", "edit_field": "edit",
              "stills_check": "stillscheck", "still_check": "stillscheck", "clip": "clips", "frame": "frames", "stills": "frames"}
MAKE = ("frames", "clips", "beat", "stillscheck")
NEVER_ARGS = ("again", "force", "max_cost", "allow_1080", "token", "model_ok", "seed")
NO_DIRS = ("media", "room", "release", "masters", "clips", "renders")
MAX_TEXT = 2000
ROUTES = ("/api/room/apply", "/api/room/undo", "/api/room/dismiss", "/api/room/started")


def _room():
    import room
    return room


def _lgc():
    import lgc
    return lgc


def flat(t):
    return " ".join(str(t or "").split())


def normalize(p):
    """A seat's proposal {kind, args, why} with the usual near misses mapped (tech-spec A1). -> a new dict."""
    if not isinstance(p, dict):
        return {}
    k = re.sub(r"[\s\-]+", "_", str(p.get("kind") or "").strip().lower())
    k = KIND_ALIAS.get(k, k)
    a = dict(p.get("args") or {}) if isinstance(p.get("args"), dict) else {}
    for x, y in (("new", "text"), ("new_text", "text"), ("value", "text"), ("old", "find"), ("from", "find"), ("shot_id", "shot"),
                 ("old_text", "find"), ("path", "file")):
        if x in a and y not in a:
            a[y] = a.pop(x)
    if k == "edit" and isinstance(a.get("shots"), list) and len(a["shots"]) == 1 and not a.get("shot"):
        a["shot"] = a.pop("shots")[0]
    if a.get("field") is not None:
        fld = re.sub(r"[\s\-]+", "_", str(a["field"]).strip().lower())
        a["field"] = FIELD_ALIAS.get(fld, fld)
    if k == "clips" and a.get("shot") and not a.get("shots"):
        a["shots"] = [a.pop("shot")]
    for x in NEVER_ARGS:
        a.pop(x, None)
    return {"kind": k, "args": a, "why": str(p.get("why") or "").strip()[:400]}


def _raw_shots(d):
    import yaml
    try:
        y = yaml.safe_load(open(os.path.join(d, "shots.yaml"), encoding="utf-8")) or {}
    except (OSError, ValueError):
        return []
    return [x for x in (y.get("shots") or []) if isinstance(x, dict)]


def _proj(pid):
    return os.path.join(_lgc().PROJ, pid)


def _safe_file(d, rel):
    """A project text file a passage edit may change, or (None, reason)."""
    rel = str(rel or "").strip()
    if not rel:
        return None, "no file named"
    f = os.path.realpath(os.path.join(d, rel))
    root = os.path.realpath(d)
    if not f.startswith(root + os.sep):
        return None, f"{rel} is outside the project"
    parts = os.path.relpath(f, root).split(os.sep)
    if any(x.startswith((".", "_")) for x in parts):
        return None, f"{rel} is a hidden or system file"
    if parts[0] in NO_DIRS:
        return None, f"files under {parts[0]}/ are never edited from the Room"
    if parts[0] == "structure" and parts[-1].startswith("stills-check"):
        return None, "stills checks are never edited from the Room"
    if not f.lower().endswith((".md", ".txt")):
        return None, f"{rel} is not a .md or .txt file"
    if not os.path.isfile(f):
        return None, f"{rel} does not exist"
    if os.path.getsize(f) > 1024 * 1024:
        return None, f"{rel} is too big"
    return f, None


# Dec 8 (AGE-420): a card can also change one camera or mark of scenes.yaml, make a new camera, or give a shot its camera setup.
SCENE_FIELDS = {"at": "position", "facing": "facing", "height": "height", "lens": "lens", "setup": "whole camera"}


def _scene_doc(d):
    import yaml
    try:
        return yaml.safe_load(open(os.path.join(d, "scenes.yaml"), encoding="utf-8")) or {}
    except (OSError, ValueError):
        return {}


def _scene_obj(doc, sid):
    return next((x for x in (doc.get("scenes") or []) if isinstance(x, dict) and str(x.get("id")) == str(sid)), None)


def _scene_current(d, tg):
    """The JSON text of the camera field / mark / camera now, '' when it is not there yet, None when the scene is gone."""
    sc = _scene_obj(_scene_doc(d), tg["scene"])
    if sc is None:
        return None
    if tg.get("mark"):
        v = (sc.get("marks") or {}).get(tg["mark"])
    else:
        cam = (sc.get("cameras") or {}).get(tg["camera"])
        v = cam if tg["field"] == "setup" else (cam or {}).get(tg["field"])
    return "" if v is None else json.dumps(v, ensure_ascii=False)


def _scene_parse(field, text):
    """-> (normalized JSON text, None) or (None, reason). field 'mark' is an [x, y] mark."""
    try:
        v = json.loads(text) if isinstance(text, str) else text
    except ValueError:
        return None, "the value must be JSON, for example [1.5, -2] or 1.55"
    num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
    pt = lambda x: isinstance(x, list) and len(x) == 2 and all(num(y) and abs(y) <= 60 for y in x)
    if field in ("at", "mark"):
        if not pt(v):
            return None, "a position is two numbers in metres, like [1.5, -2]"
    elif field == "facing":
        if not (num(v) and -360 <= v <= 720):
            return None, "facing is an angle in degrees (0 = east, counter-clockwise)"
    elif field == "height":
        if not (num(v) and 0.2 <= v <= 6):
            return None, "camera height is metres, 0.2 to 6"
    elif field == "lens":
        if not (num(v) and 12 <= v <= 300):
            return None, "lens is millimetres, 12 to 300"
    elif field == "setup":
        if not (isinstance(v, dict) and pt(v.get("at")) and num(v.get("facing")) and num(v.get("height")) and num(v.get("lens"))):
            return None, "a new camera needs at [x, y], facing, height and lens"
        v = {k: v[k] for k in ("at", "facing", "height", "lens")}
    else:
        return None, f"{field} cannot be changed from the Room"
    return json.dumps(v, ensure_ascii=False), None


def _is_field(tg):
    return bool(tg.get("shot")) or tg.get("scene") is not None


def label_for(card):
    pk, tg = card["pkind"], card["target"]
    if pk == "edit" and tg.get("scene") is not None:
        what = f"mark {tg['mark']}" if tg.get("mark") else f"camera {tg['camera']} {SCENE_FIELDS[tg['field']]}"
        return f"Scene {tg['scene']} · {what}"
    if pk == "edit":
        return f"{tg['shot']} · {EDIT_FIELDS[tg['field']]}" if tg.get("shot") else f"{os.path.basename(tg['file'])} · passage"
    if pk == "frames":
        return f"{'End still' if tg.get('end') else 'Start stills'} for {tg['shot']}"
    if pk == "clips":
        return ("Clip for " if len(tg["shots"]) == 1 else "Clips for ") + ", ".join(tg["shots"])
    if pk == "beat":
        return f"Beat take for {tg['beat']}"
    return "Stills check"


def check(pid, p, shots=None, *, cut=None, seat=None):
    """-> (card, None) for a usable proposal, (None, reason) for one Studio cannot use, (None, None) for a kind that is
    only noted (task, gate, version ..., or a beat with no beat id). shots: the raw shots.yaml entries (read if None)."""
    d = _proj(pid)
    n = normalize(p)
    k, a = n.get("kind"), n.get("args") or {}
    if k in CUT_ACTIONS:
        if seat != "editor":
            return None, "the Editor prepares cut revisions"
        if not cut:
            return None, "open the cut you want to revise and ask from there"
        try:
            revision = room_edit(pid, cut, k, a)
        except ValueError as exc:
            return None, str(exc)
        target = {key: cut[key] for key in ("job", "round", "identity")}
        target.update(revision["action"])
        return {"pkind": k, "target": target, "why": n["why"], "text": revision["detail"],
                "label": f"{cut['label']} · {revision['title']}"}, None
    if k not in ("edit",) + MAKE or (k == "beat" and not a.get("beat")):
        return None, None
    shots = _raw_shots(d) if shots is None else shots
    ids = [s.get("id") for s in shots]
    card = {"pkind": k, "why": n["why"]}
    if k == "edit":
        text = a.get("text")
        if not isinstance(text, str) or not text.strip():
            return None, "no new text given"
        if len(text) > MAX_TEXT:
            return None, f"the new text is over {MAX_TEXT} characters"
        if a.get("scene") is not None:
            sc = _scene_obj(_scene_doc(d), a["scene"])
            if sc is None:
                return None, f"scene {a['scene']} does not exist"
            mark, camn = str(a.get("mark") or "").strip(), str(a.get("camera") or "").strip()
            if bool(mark) == bool(camn):
                return None, "name one camera or one mark"
            fld = "mark" if mark else str(a.get("field") or ("setup" if camn not in (sc.get("cameras") or {}) else "")).strip()
            if mark and mark not in (sc.get("marks") or {}):
                return None, f"mark {mark} is not in scene {a['scene']}"
            if camn and fld != "setup" and camn not in (sc.get("cameras") or {}):
                return None, f"camera {camn} is not in scene {a['scene']}; use field setup to make it"
            val, why = _scene_parse(fld, text)
            if why:
                return None, why
            tg = {"scene": str(a["scene"]), "field": "at" if mark else fld}
            tg["mark" if mark else "camera"] = mark or camn
            cur = _scene_current(d, tg)
            if cur is not None and flat(cur) == flat(val):
                return None, "it already says that"
            card.update(target=tg, text=val, base=cur or "")
        elif a.get("file"):
            f, why = _safe_file(d, a["file"])
            if not f:
                return None, why
            find = a.get("find")
            if not isinstance(find, str) or not find.strip():
                return None, "it did not quote the passage to change"
            body = open(f, encoding="utf-8").read()
            c = body.count(find)
            if c == 0:
                return None, f"the passage was not found in {os.path.basename(f)}"
            if c > 1:
                return None, f"the passage is in {os.path.basename(f)} {c} times"
            if find == text:
                return None, f"{os.path.basename(f)} already says that"
            card.update(target={"file": os.path.relpath(f, os.path.realpath(d)), "find": find}, text=text, base=find)
        else:
            sid, fld = str(a.get("shot") or "").strip(), a.get("field")
            if not sid:
                return None, "it named no shot"
            if sid not in ids:
                return None, f"shot {sid} does not exist"
            if fld not in EDIT_FIELDS:
                return None, f"{fld or 'that field'} cannot be changed from the Room"
            if fld == "camera_setup":
                shot_ = next(s for s in shots if s.get("id") == sid)
                sc_ = _scene_obj(_scene_doc(d), shot_.get("scene"))
                if sc_ is None or text.strip() not in (sc_.get("cameras") or {}):
                    return None, f"{text.strip()} is not a camera of scene {shot_.get('scene')}; make it first"
            cur = next(s for s in shots if s.get("id") == sid).get(fld)
            if cur is not None and not isinstance(cur, str):
                return None, f"{sid} {EDIT_FIELDS[fld]} is not plain text"
            if flat(cur) == flat(text):
                return None, f"{sid} {EDIT_FIELDS[fld]} already says that"
            card.update(target={"shot": sid, "field": fld}, text=text.strip(), base=cur or "")
    elif k == "frames":
        sid = str(a.get("shot") or "").strip()
        if sid not in ids:
            return None, f"shot {sid or '(none)'} does not exist"
        end = bool(a.get("end"))
        try:
            nn = int(a.get("n") or (1 if end else 2))
        except (TypeError, ValueError):
            nn = 1 if end else 2
        nn = min(4, max(1, nn))
        card.update(target={"shot": sid, "end": end, "n": nn}, body={"kind": "frames", "shot": sid, "n": nn, **({"end": True} if end else {})})
    elif k == "clips":
        ss = a.get("shots") if isinstance(a.get("shots"), list) else []
        ss = [str(x).strip() for x in ss if str(x).strip()]
        if not ss:
            return None, "it named no shot"
        bad = [x for x in ss if x not in ids]
        if bad:
            return None, f"shot {', '.join(bad)} does not exist"
        if len(ss) > 12:
            return None, "more than 12 shots in one card"
        card.update(target={"shots": ss}, body={"kind": "clips", "shot": ss[0]} if len(ss) == 1 else {"kind": "clips", "shots": ss})
    elif k == "beat":
        import yaml
        try:
            g = yaml.safe_load(open(os.path.join(d, "groups.yaml"), encoding="utf-8")) or {}
        except (OSError, ValueError):
            g = {}
        gl = g.get("groups") if isinstance(g, dict) else g
        bids = [x.get("id") for x in (gl or []) if isinstance(x, dict)]
        if a["beat"] not in bids:
            return None, f"beat {a['beat']} does not exist"
        card.update(target={"beat": a["beat"]}, body={"kind": "beat", "beat": a["beat"]})
    else:
        card.update(target={}, body={})
    card["label"] = label_for(card)
    return card, None


def _key(card):
    return json.dumps([card["pkind"], card["target"], flat(card.get("text"))], sort_keys=True, ensure_ascii=False)


def cards_for(room_id, seat, proposals, seen, *, cut=None):
    """Cards for one posted bubble. seen: a set of card keys already made this turn (duplicates go to the notes).
    -> (cards, left, notes): cards to post, proposals left to the faint line as "noted", faint-line phrases."""
    S = _room().seat_map()
    name = S.get(seat, {}).get("name", seat)
    shots = _raw_shots(_proj(room_id))
    cards, left, notes = [], [], []
    for p in proposals or []:
        try:
            card, why = check(room_id, p, shots, cut=cut, seat=seat)
        except Exception as e:                       # a card never breaks a turn
            card, why = None, f"Studio could not read it ({type(e).__name__})"
        if card:
            k = _key(card)
            if k in seen:
                notes.append(f"{name} proposed the same edit." if card["pkind"] == "edit" else f"{name} proposed the same thing.")
                continue
            seen.add(k)
            cards.append(card)
        elif why:
            notes.append(f"Proposal from {name} could not be used: {why}.")
        else:
            left.append(p)
    return cards, left, notes


def _current(pid, card):
    """The text in the file now for an edit card, or None when the passage is gone (a file edit)."""
    d = _proj(pid)
    tg = card["target"]
    if tg.get("scene") is not None:
        return _scene_current(d, tg)
    if tg.get("shot"):
        s = next((x for x in _raw_shots(d) if x.get("id") == tg["shot"]), None)
        if s is None:
            return None
        v = s.get(tg["field"])
        return v if isinstance(v, str) else ("" if v is None else json.dumps(v, ensure_ascii=False))
    f, _ = _safe_file(d, tg["file"])
    if not f:
        return None
    return open(f, encoding="utf-8").read()


def _is_now(pid, card, text):
    """Does the target hold `text` now (a shot field equal, whitespace collapsed; a passage there exactly once)?"""
    cur = _current(pid, card)
    if cur is None:
        return False
    if _is_field(card["target"]):
        return flat(cur) == flat(text)
    return cur.count(text) == 1


def states(room_id, lines=None):
    """{proposal id: {state, at, reason, msg, stale, now, can_undo, kind}} folded from the room's lines (tech-spec A4)."""
    R = _room()
    L = R.read_lines(room_id) if lines is None else lines
    out, cards = {}, {}
    for r in L:
        if r.get("kind") == "proposal":
            cards[r["id"]] = r
            out[r["id"]] = {"state": "new", "at": None, "kind": (r.get("meta") or {}).get("pkind")}
        elif r.get("kind") == "proposal_update" and r.get("ref") in out:
            m = r.get("meta") or {}
            out[r["ref"]].update(state=m.get("state") or "new", at=str(r.get("ts") or "")[11:16], reason=m.get("reason"), msg=m.get("msg"),
                                 backup=m.get("backup"))
            if m.get("replaced_by"):
                out[r["ref"]]["replaced_by"] = m["replaced_by"]
    revisions = None
    for i, st in out.items():
        c = cards[i].get("meta") or {}
        if c.get("pkind") in CUT_ACTIONS and st["state"] == "started":
            if revisions is None:
                revisions = room_edit_statuses(room_id)
            st.update(revisions.get(i, {"state": "failed", "reason": "This revision could not be opened. Try again from the same cut."}))
            continue
        if c.get("pkind") != "edit":
            continue
        try:
            if st["state"] in ("new", "failed"):
                cur = _current(room_id, c)
                if _is_field(c["target"]):
                    stale = flat(cur) != flat(c.get("base"))
                    now = cur
                else:
                    stale = cur is None or cur.count(c.get("base") or "") != 1
                    now = None if not stale else "(the passage is no longer there)"
                st.update(stale=bool(stale), now=now if stale else None)
            elif st["state"] == "applied":
                st["can_undo"] = _is_now(room_id, c, c.get("text") or "")
        except Exception:
            st.update(stale=False)
    return out


def _find(room_id, pid_):
    for r in _room().read_lines(room_id):
        if r.get("id") == pid_ and r.get("kind") == "proposal":
            return r
    return None


def _update(room_id, ref, state, **meta):
    return _room().append(room_id, "grace", "proposal_update", "", ref=ref, meta=dict(meta, state=state))


def _studio_line(room_id, text, ref, state):
    # no meta.event: the line goes into the seats' "room so far" (history_lines skips event lines)
    return _room().append(room_id, "studio", "system", text, meta={"card": ref, "card_state": state})


def _changes_row(room_id, what, who, why, backup, verb="Applied"):
    f = os.path.join(_room().room_dir(room_id, make=True), "changes.md")
    head = ("# Changes made from the Room\n\nNewest first. Every row is a card Grace applied or undid in Studio's Room; the file as it "
            "was before is in the backup folder named.\n\n| When | What | Proposed by | Why | Backup |\n|---|---|---|---|---|\n")
    old = open(f, encoding="utf-8").read() if os.path.exists(f) else head
    if "|---|---|---|---|---|\n" not in old:
        old = head + old
    cell = lambda s: flat(s).replace("|", "/")[:300]
    row = f"| {datetime.datetime.now():%Y-%m-%d %H:%M} | {verb}: {cell(what)} | {cell(who)} | {cell(why) or 'not given'} | {cell(backup)} |\n"
    i = old.index("|---|---|---|---|---|\n") + len("|---|---|---|---|---|\n")
    open(f, "w", encoding="utf-8").write(old[:i] + row + old[i:])


def _target_file(pid, card):
    d = _proj(pid)
    if card["target"].get("scene") is not None:
        return os.path.join(d, "scenes.yaml")
    return os.path.join(d, "shots.yaml") if card["target"].get("shot") else os.path.realpath(os.path.join(d, card["target"]["file"]))


def _backup(room_id, pid_, f):
    bd = os.path.join(_room().room_dir(room_id, make=True), "backups", pid_)
    os.makedirs(bd, exist_ok=True)
    b = os.path.join(bd, os.path.basename(f))
    n = 2
    while os.path.exists(b):
        b = os.path.join(bd, f"{n}-{os.path.basename(f)}")
        n += 1
    shutil.copy(f, b)
    return b


def _write(pid, card, text, W):
    """Write `text` into the card's target through the drawer's functions; -> (ok, msg)."""
    tg = card["target"]
    if tg.get("scene") is not None:
        import yaml
        f = os.path.join(_proj(pid), "scenes.yaml")
        doc = yaml.safe_load(open(f, encoding="utf-8")) or {}
        sc = _scene_obj(doc, tg["scene"])
        if sc is None:
            return False, f"scene {tg['scene']} was not found in scenes.yaml"
        val = json.loads(text) if text != "" else None
        if tg.get("mark"):
            sc.setdefault("marks", {})[tg["mark"]] = val
        else:
            cams = sc.setdefault("cameras", {})
            if tg["field"] == "setup":
                if val is None:
                    cams.pop(tg["camera"], None)
                else:
                    cams[tg["camera"]] = dict(val, aspect=(cams.get(tg["camera"]) or {}).get("aspect", next((c.get("aspect") for c in cams.values() if c.get("aspect")), "16:9")))
            else:
                cams[tg["camera"]][tg["field"]] = val
        from studio_files import write_text   # Dec 9: shared atomic writer (write-boundary policy), same temp-and-rename as before
        write_text(f, yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=1000))
        try:
            import blocking
            blocking.load_scenes(_proj(pid))
        except Exception as e:
            return False, f"scenes.yaml no longer reads ({type(e).__name__})"
        if not _is_now(pid, card, text) and not (text == "" and flat(_current(pid, card)) == ""):
            return False, "scenes.yaml did not read back the new value"
        return True, None
    if tg.get("shot"):
        if tg["field"] == "motion_prompt":
            r = W["motion"](pid, tg["shot"], text)
            if not r.get("ok"):
                return False, r.get("msg") or "the drawer's save refused it"
        else:
            shots = _raw_shots(_proj(pid))
            s = next((x for x in shots if x.get("id") == tg["shot"]), {})
            i = ORDER.index(tg["field"]) if tg["field"] in ORDER else 0
            after = next((x for x in reversed(ORDER[:i]) if x in s), "id")
            if not W["field"](pid, tg["shot"], tg["field"], text if text != "" else None, after):
                return False, f"shot {tg['shot']} was not found in shots.yaml"
        try:
            _lgc().load(pid)
        except Exception as e:
            return False, f"shots.yaml no longer reads ({type(e).__name__})"
        if not _is_now(pid, card, text) and not (text == "" and flat(_current(pid, card)) == ""):
            return False, "shots.yaml did not read back the new text"
        return True, None
    f = _target_file(pid, card)
    body = open(f, encoding="utf-8").read()
    old = card["_from"]
    if body.count(old) != 1:
        return False, "the passage is no longer there once"
    open(f, "w", encoding="utf-8").write(body.replace(old, text, 1))
    if open(f, encoding="utf-8").read().count(text) < 1:
        return False, "the file did not read back the new text"
    return True, None


def _do(room_id, line, to_text, from_text, force, W, verb):
    """One write with backup and restore. -> result dict."""
    card = dict(line.get("meta") or {})
    pid_ = line["id"]
    if card.get("pkind") != "edit":
        return {"id": pid_, "ok": False, "state": "make", "msg": "This card opens a window in the page; nothing is applied here."}
    f = _target_file(room_id, card)
    with W["lock"]:
        cur = _current(room_id, card)
        if _is_field(card["target"]):
            same = cur is not None and flat(cur) == flat(from_text)
        else:
            same = cur is not None and cur.count(from_text) == 1
        if not same and not force:
            return {"id": pid_, "ok": False, "state": "stale", "now": cur, "msg": "Changed since this was proposed." if verb == "Applied"
                    else "Changed since it was applied: undo not possible."}
        if not _is_field(card["target"]) and (cur is None or cur.count(from_text) != 1):
            return {"id": pid_, "ok": False, "state": "stale", "now": cur, "msg": "The passage is no longer there."}
        b = _backup(room_id, pid_, f)
        card["_from"] = from_text
        try:
            ok, why = _write(room_id, card, to_text, W)
        except Exception as e:
            ok, why = False, f"{type(e).__name__}: {e}"
        if not ok:
            shutil.copy(b, f)
            return {"id": pid_, "ok": False, "state": "failed", "msg": f"Not applied: {why}. Nothing changed.", "backup": b}
    return {"id": pid_, "ok": True, "state": "applied" if verb == "Applied" else "undone", "backup": b, "before": cur}


def _replace_older(room_id, applied_id, card, seat):
    """AGE-429: after an edit is applied, older cards still waiting on the same field are closed as replaced.
    Same field = same target (shot + field, or scene + camera or mark + field); passages in a file are not fields and are
    left alone, as are newer cards (made after the applied one), which keep today's "Changed since" warning.
    Recorded as state "dismissed" with a reason starting "Replaced:" and meta.replaced_by, because the page already
    shows a dismissed card with its reason and no Apply button. -> ids closed."""
    tg = card.get("target") or {}
    if card.get("pkind") != "edit" or not _is_field(tg):
        return []
    L = _room().read_lines(room_id)
    st = states(room_id, L)
    out = []
    for r in L:
        if r.get("kind") != "proposal":
            continue
        if r["id"] == applied_id:
            break                                    # only cards posted before the applied one
        c = r.get("meta") or {}
        if c.get("pkind") == "edit" and c.get("target") == tg and st.get(r["id"], {}).get("state") in ("new", "failed"):
            _update(room_id, r["id"], "dismissed", reason=f"Replaced: Grace applied {seat}'s newer edit to this field"[:120], replaced_by=applied_id)
            out.append(r["id"])
    return out


def apply(room_id, ids, force=False, W=None):
    R = _room()
    S = R.seat_map()
    out = []
    st = states(room_id)
    for i in ids or []:
        line = _find(room_id, i)
        if not line:
            out.append({"id": i, "ok": False, "state": "missing", "msg": "No such card."})
            continue
        if st.get(i, {}).get("state") not in ("new", "failed"):
            out.append({"id": i, "ok": False, "state": st.get(i, {}).get("state"), "msg": "This card was already handled."})
            continue
        m = line.get("meta") or {}
        if m.get("pkind") in CUT_ACTIONS:
            target = m["target"]
            try:
                result = room_edit(room_id, target, m["pkind"], target, proposal=i)
            except ValueError as exc:
                _update(room_id, i, "failed", reason=str(exc))
                out.append({"id": i, "ok": False, "state": "failed", "msg": str(exc)})
            else:
                _update(room_id, i, "started")
                if not result.get("already"):
                    _studio_line(room_id, f"Studio is building a revision for {m['label']}.", i, "started")
                    _changes_row(room_id, m["label"], S.get(line.get("speaker"), {}).get("name", "Editor"),
                                 m.get("why"), "Earlier version preserved", verb="Queued")
                out.append({"id": i, "ok": True, "state": "started", "msg": result["msg"]})
            continue
        res = _do(room_id, line, m.get("text") or "", m.get("base") or "", force, W, "Applied")
        seat = S.get(line.get("speaker"), {}).get("name", line.get("speaker"))
        if res["ok"]:
            rel = os.path.relpath(res["backup"], R.room_dir(room_id))
            _update(room_id, i, "applied", backup="room/" + rel, before=res.get("before"), after=m.get("text"), forced=bool(force))
            _studio_line(room_id, f"Grace applied {seat}'s edit: {m.get('label')}.", i, "applied")
            _changes_row(room_id, f"{m.get('label')}: {_short(m.get('text'))}", seat, m.get("why"), "room/" + rel)
            res["msg"] = f"Applied: {m.get('label')}." + (" The next clip uses it." if (m.get("target") or {}).get("field") == "motion_prompt" else "")
            res["replaced"] = _replace_older(room_id, i, m, seat)
            st = states(room_id)
        elif res["state"] == "failed":
            _update(room_id, i, "failed", reason=res["msg"])
        out.append(res)
    return {"ok": any(r["ok"] for r in out), "results": out}


def _short(t, n=140):
    t = flat(t)
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "..."


def undo(room_id, i, W=None):
    R = _room()
    line = _find(room_id, i)
    if not line:
        return {"ok": False, "msg": "No such card."}
    st = states(room_id).get(i, {})
    if st.get("state") != "applied":
        return {"ok": False, "msg": "Only an applied card can be undone."}
    up = [r for r in R.read_lines(room_id) if r.get("kind") == "proposal_update" and r.get("ref") == i and (r.get("meta") or {}).get("state") == "applied"][-1]
    before = (up.get("meta") or {}).get("before")
    m = line.get("meta") or {}
    if m.get("target", {}).get("file"):
        before = m.get("base")
    res = _do(room_id, line, before if before is not None else "", m.get("text") or "", False, W, "Undone")
    if not res["ok"]:
        return {"ok": False, "msg": res["msg"], "state": res["state"]}
    seat = R.seat_map().get(line.get("speaker"), {}).get("name", line.get("speaker"))
    rel = os.path.relpath(res["backup"], R.room_dir(room_id))
    _update(room_id, i, "undone", backup="room/" + rel)
    _studio_line(room_id, f"Grace undid {seat}'s edit: {m.get('label')}.", i, "undone")
    _changes_row(room_id, m.get("label"), seat, "undone in the Room", "room/" + rel, verb="Undone")
    return {"ok": True, "msg": f"Undone: {m.get('label')}."}


def dismiss(room_id, i, reason=""):
    line = _find(room_id, i)
    if not line:
        return {"ok": False, "msg": "No such card."}
    if states(room_id).get(i, {}).get("state") not in ("new", "failed"):
        return {"ok": False, "msg": "This card was already handled."}
    _update(room_id, i, "dismissed", reason=flat(reason)[:120])
    return {"ok": True, "msg": "Dismissed."}


def started(room_id, i, msg=""):
    R = _room()
    line = _find(room_id, i)
    if not line or (line.get("meta") or {}).get("pkind") not in MAKE:
        return {"ok": False, "msg": "No such card."}
    m = line.get("meta") or {}
    _update(room_id, i, "started", msg=flat(msg)[:200])
    seat = R.seat_map().get(line.get("speaker"), {}).get("name", line.get("speaker"))
    _studio_line(room_id, f"Grace started {seat}'s {m.get('label')}: {flat(msg)[:120] or 'sent'}.", i, "started")
    return {"ok": True}


def handle_post(path, headers, raw, W):
    """POST /api/room/apply|undo|dismiss|started. JSON only (like every Room POST); Origin is checked by ui.py first."""
    ct = (headers.get("Content-Type") or "").split(";")[0].strip().lower()
    if ct != "application/json":
        return 415, {"ok": False, "msg": "refused: Room requests must be application/json"}
    try:
        b = json.loads(raw or b"{}")
    except ValueError:
        return 400, {"ok": False, "msg": "bad JSON"}
    if not isinstance(b, dict):
        return 400, {"ok": False, "msg": "bad JSON"}
    R = _room()
    rid = b.get("room")
    if not R.valid_room(rid):
        return 400, {"ok": False, "msg": f"No project room {rid!r}."}
    if path == "/api/room/apply":
        ids = b.get("ids") or ([b["id"]] if b.get("id") else [])
        return 200, apply(rid, [str(x) for x in ids][:20], bool(b.get("force")), W)
    if path == "/api/room/undo":
        return 200, undo(rid, str(b.get("id") or ""), W)
    if path == "/api/room/dismiss":
        return 200, dismiss(rid, str(b.get("id") or ""), b.get("reason") or "")
    if path == "/api/room/started":
        return 200, started(rid, str(b.get("id") or ""), b.get("msg") or "")
    return 404, {"error": "not found"}


def pack_lines(room_id, lines):
    """For the seats' pack: open cards and the last 5 handled ones (with a dismiss reason)."""
    S = _room().seat_map()
    st = states(room_id, lines)
    cards = [r for r in lines if r.get("kind") == "proposal"]
    nm = lambda r: S.get(r.get("speaker"), {}).get("name", r.get("speaker"))
    open_ = [f"- open: {r.get('text')} ({nm(r)})" for r in cards if st.get(r["id"], {}).get("state") in ("new", "failed")]
    done = [r for r in cards if st.get(r["id"], {}).get("state") not in ("new", "failed")][-5:]
    done_ = [f"- {st[r['id']]['state']}: {r.get('text')} ({nm(r)})" + (f", reason: {st[r['id']]['reason']}" if st[r['id']].get("reason") else "")
             for r in done]
    return open_[-12:] + done_
