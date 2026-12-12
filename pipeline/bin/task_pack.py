#!/usr/bin/env python3
"""Each task reads its own part of the project (usage budget plan, slice 2, 2026-12-07).

Before this, every prompt, direction and video-review task had to read the whole groups.yaml (all groups, each with its
own "how this was derived" text), the whole shots.yaml, takes.csv and scenes.yaml, and the review pack listed every clip
of the project. About 363 KB per task, 85K tokens written fresh each time, for a group that needs about 11 KB.

Studio now writes, in code, a small file per task from the real project files and puts those in the knowledge pack instead:

    inputs/group.yaml       the group's own block, without its provenance text
    inputs/shots.yaml       only the group's shots
    inputs/takes.csv        only the takes of the group and its shots
    inputs/scenes.yaml      only the scenes those shots are in
    inputs/neighbors.yaml   the end of the previous group and the start of the next one (continuity across the cut)
    inputs/looks.yaml       every person in the group: the bible look and ruled-out words per scene, and the hair and
                            costume each shot of the whole project declares for them (people named only in a shot's
                            decision count), so a narrower pack never hides a look from another group
    inputs/models.yaml      the model limits and strengths, without prices, credits or routing
    inputs/past-causes.yaml why this project's earlier takes were rejected (prompt and direction tasks only, when any were logged)

The pack's own list of real files and its fingerprint are left as they were, so the knowledge gate still compares the whole
real files: a change anywhere still counts. Only what the agent must read changes (pack["read_sources"]). A missing read
still fails closed: the agent must open every file listed, the small ones included. Clips of other groups drop out of the
review pack. The look table's fingerprint is stored in the pack's scope, so a hair or costume change on another group's
shot makes this task out of date.
"""
import csv
import hashlib
import io
import json
import os
import re

import yaml

from studio_files import write_text

SCOPED_PACKS = {"group_prompt", "group_prompt_fight", "prompt_direction", "video_review"}
# a whole-file source that is replaced by a small file made for the task, and what makes the small file
PROVENANCE = re.compile(r"(^|_)provenance$")
NEIGHBOR_CHARS = 260
HAIR_COSTUME = re.compile(r"丸子头|发髻|髻|发型|头发|刘海|披发|碎发|盘发|马尾|长发|短发|大衣|上衣|外套|针织|衬衫|裙|穿着|服装|戒指|围巾|"
                          r"\b(hair|bun|ponytail|braid|coat|jacket|sweater|knit|shirt|dress|wardrobe|costume|wearing|scarf)\b", re.I)


def _yload(path, default=None):
    try:
        with open(path, encoding="utf-8") as fh:
            v = yaml.safe_load(fh)
        return default if v is None else v
    except (OSError, yaml.YAMLError):
        return default


def _sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def _sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _dump(data):
    return yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=1000)


def slim_group(group):
    """A group's block without its provenance text (the packs it was written from and their fingerprints)."""
    return {k: v for k, v in (group or {}).items() if not PROVENANCE.search(str(k))}


def _groups(directory):
    data = _yload(os.path.join(directory, "groups.yaml"), {})
    rows = data.get("groups") if isinstance(data, dict) else data
    return [r for r in rows or [] if isinstance(r, dict)]


def _shots(directory):
    data = _yload(os.path.join(directory, "shots.yaml"), {})
    rows = data.get("shots") if isinstance(data, dict) else data
    return [r for r in rows or [] if isinstance(r, dict)]


def _clip(text, n=NEIGHBOR_CHARS):
    t = " ".join(str(text or "").split())
    return t if len(t) <= n else t[:n].rstrip() + "..."


def group_shots(directory, group):
    ids = list(group.get("shots") or [])
    by = {s.get("id"): s for s in _shots(directory)}
    return [by[i] for i in ids if i in by]


# ------------------------------------------------------------------ the small files
def scoped_shots(directory, group):
    data = _yload(os.path.join(directory, "shots.yaml"), {})
    out = {k: v for k, v in data.items() if k != "shots" and not PROVENANCE.search(str(k))} if isinstance(data, dict) else {}
    out["shots"] = group_shots(directory, group)
    return _dump(out)


def scoped_scenes(directory, group):
    wanted = {str(s.get("scene")) for s in group_shots(directory, group) if s.get("scene") not in (None, "")}
    data = _yload(os.path.join(directory, "scenes.yaml"), {})
    rows = data.get("scenes") if isinstance(data, dict) else data
    out = {k: v for k, v in data.items() if k != "scenes" and not PROVENANCE.search(str(k))} if isinstance(data, dict) else {}
    out["scenes"] = [r for r in rows or [] if isinstance(r, dict) and str(r.get("scene")) in wanted]
    return _dump(out)


def scoped_takes(directory, group):
    path = os.path.join(directory, "takes.csv")
    try:
        text = open(path, encoding="utf-8", newline="").read()
    except OSError:
        return ""
    ids = [str(x) for x in group.get("shots") or []]
    gid = str(group.get("id"))
    rd = csv.reader(io.StringIO(text))
    rows = list(rd)
    if not rows:
        return ""
    head, body = rows[0], rows[1:]
    try:
        col = head.index("shot")
    except ValueError:
        return text
    keep = [r for r in body if len(r) > col and (r[col] == gid or any(r[col] == i or r[col].startswith(i + "_") for i in ids))]
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(head)
    w.writerows(keep)
    return buf.getvalue()


def scoped_models(root):
    """rules/models.yaml without prices, credits or routing. Sentences of a note that talk about money or setup go too."""
    data = _yload(os.path.join(root, "pipeline", "rules", "models.yaml"), {})
    money = re.compile(r"credit|usd|\$|cost|price|bill|paid|\brate\b|\.env|setup|set up|key|login|tunnel|token|verified|promotional", re.I)
    dropped = {"usd_per_sec", "providers", "credits_per_sec", "usd_per_credit", "usd", "usd_per_image", "verified", "dreamina_model",
               "usd_per_1m", "rates", "checked"}

    def clean(v):
        if isinstance(v, dict):
            return {k: clean(x) for k, x in v.items() if str(k) not in dropped and not re.search(r"usd|credit|price|cost", str(k), re.I)}
        if isinstance(v, str):
            parts = re.split(r"(?<=[.;])\s+", v)
            return " ".join(p for p in parts if not money.search(p)).strip()
        return v
    out = clean(data)
    return _dump({k: v for k, v in out.items() if k in ("current_video", "video", "defaults", "images") and v})


CAUSES = ("input_still", "prompt_abstract", "rule_conflict", "model_limit", "reference_copied", "sound_picture_conflict", "other")
CAUSE_MEANING = {
    "input_still": "the input still had a flaw",
    "prompt_abstract": "the action was written too abstractly, not as physical steps",
    "rule_conflict": "two rules in the prompt conflict",
    "model_limit": "a model limit (a move shorter than its tested length, too many people, a swap)",
    "reference_copied": "a reference image was copied whole (L078)",
    "sound_picture_conflict": "sound and picture aim at different things",
    "other": "other (read the note)",
}


def past_causes(directory, group):
    """AGE-461 item 5: why takes of this project were rejected, from takes.csv failure_reasons written as `cause: note`
    (kb/craft/quality-gates.md 1.5). The Seedance engineer reads them before writing the next prompt, so a known trap is avoided
    rather than regenerated. Rows of this group come first. Empty list when nothing was logged with a cause."""
    path = os.path.join(directory, "takes.csv")
    if not os.path.isfile(path):
        return []
    mine = {str(group.get("id"))} | {str(i) for i in group.get("shots") or []}
    rows = []
    try:
        with open(path, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                m = re.match(r"\s*([a-z_]+)\s*:\s*(.*)$", r.get("failure_reasons") or "", re.S)
                if not m or m.group(1) not in CAUSES:
                    continue
                rows.append({"take": os.path.basename(r.get("file") or ""), "shot": r.get("shot"), "cause": m.group(1),
                             "meaning": CAUSE_MEANING[m.group(1)], "note": m.group(2).strip()[:400],
                             "this_group": str(r.get("shot")) in mine})
    except (OSError, csv.Error):
        return []
    return sorted(rows, key=lambda r: not r["this_group"])


def neighbors(directory, group):
    groups = _groups(directory)
    ids = [str(g.get("id")) for g in groups]
    shots = {s.get("id"): s for s in _shots(directory)}
    try:
        i = ids.index(str(group.get("id")))
    except ValueError:
        return {"previous": None, "next": None}

    def line(g, which):
        if not g:
            return None
        order = [shots[x] for x in g.get("shots") or [] if x in shots]
        if not order:
            return {"group": g.get("id"), "title": g.get("title")}
        s = order[-1] if which == "end" else order[0]
        keys = ("end_frame", "subject_action", "set", "camera") if which == "end" else ("start_frame", "subject_action", "set", "camera")
        out = {"group": g.get("id"), "title": g.get("title"), "shot": s.get("id"), "scene": s.get("scene")}
        out.update({k: _clip(s.get(k)) for k in keys if s.get(k)})
        if g.get("anchor"):
            out["anchor"] = _clip(g.get("anchor"), 160)
        return out
    return {"previous_group_ends_with": line(groups[i - 1], "end") if i > 0 else None,
            "next_group_starts_with": line(groups[i + 1], "start") if i + 1 < len(groups) else None}


def _declared(shot, who):
    """Short snippets of what a shot says about hair or costume, from the plan's own text fields."""
    out = []
    for key in ("start_frame", "end_frame", "subject_action", "decision", "set", "locks", "character_states", "notes", "motion_prompt"):
        v = shot.get(key)
        if isinstance(v, dict):
            v = v.get(who) if who in v else None
        text = " ".join(str(x) for x in v) if isinstance(v, list) else str(v or "")
        for sent in re.split(r"(?<=[。.;；!！?？])\s*", text):
            if HAIR_COSTUME.search(sent) and sent.strip():
                snip = _clip(sent, 140)
                if snip not in out:
                    out.append(snip)
    return out[:3]


def look_table(directory, group):
    """Every person in the group, every scene they are in across the whole project: the bible's look and ruled-out words, and
    what each shot declares. People named only in a shot's decision are counted (frame_people)."""
    import images
    people = []
    for s in group_shots(directory, group):
        for w in images.frame_people(directory, s):
            if w not in people:
                people.append(w)
    table = {}
    for who in people:
        scenes = {}
        for s in _shots(directory):
            if who not in images.frame_people(directory, s):
                continue
            sc = s.get("scene")
            row = scenes.setdefault(str(sc), {"bible_look": images.scene_look(directory, who, sc) or None,
                                              "ruled_out": images.scene_never(directory, who, sc), "shots": {}})
            d = _declared(s, who)
            if d:
                row["shots"][str(s.get("id"))] = d
        table[who] = {"scenes": scenes}
    return table


# ------------------------------------------------------------------ the pack
def _rel(path, root):
    return os.path.relpath(path, root)


def _write(task_dir, name, text, root):
    d = os.path.join(task_dir, "inputs")
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, name)
    write_text(path, text)
    return path


def clip_belongs(name, group):
    ids = [str(group.get("id"))] + [str(x) for x in group.get("shots") or []]
    return any(name.startswith(i + "_") or name.startswith(i + ".") for i in ids)


def looks_digest(directory, group):
    """Fingerprint of the look table: when any shot of the project changes what it says about a person in this group, the
    task's looks are out of date even though the group's own shots did not change."""
    return hashlib.sha256(_dump(look_table(directory, group)).encode("utf-8")).hexdigest()


def scope_pack(pack, directory, root, group_id, task_dir):
    """Adds the task's own small files to the pack. `pack` is resolve_pack's result and is not changed in what the gate
    compares: `sources` and `digest` still describe the whole real files, so a change anywhere still counts. Two lists are
    added: `scoped_files` (each small file, the source it replaces and its fingerprint) and `read_sources` (the paths the
    agent must open: the small files in place of the whole ones, and only this group's clips)."""
    group = next((g for g in _groups(directory) if str(g.get("id")) == str(group_id)), None)
    if group is None:
        return pack
    scoped_files, read, replaced = [], [], set()

    def add(source, name, text, full_path):
        path = _write(task_dir, name, text, root)
        scoped_files.append({"source": source, "path": _rel(path, root), "sha256": _sha_bytes(text.encode("utf-8")),
                             "replaces": _rel(full_path, root) if full_path else None})
        replaced.add(source)
        if _rel(path, root) not in read:
            read.append(_rel(path, root))
    groups_done = False
    for row in pack.get("sources") or []:
        src, full = row.get("source"), os.path.join(root, row["path"])
        if src == "groups.yaml":
            if not groups_done:
                groups_done = True
                add(src, "group.yaml", _dump(slim_group(group)), full)
        elif src == "shots.yaml":
            add(src, "shots.yaml", scoped_shots(directory, group), full)
        elif src == "takes.csv":
            add(src, "takes.csv", scoped_takes(directory, group), full)
        elif src == "scenes.yaml":
            add(src, "scenes.yaml", scoped_scenes(directory, group), full)
        elif src == "pipeline/rules/models.yaml":
            add(src, "models.yaml", scoped_models(root), full)
        elif pack["name"] == "video_review" and src == "bibles/" and os.path.basename(row["path"]) == "characters.yaml":
            # The per-group look table below replaces the whole cast bible for this reviewer.
            continue
        elif src == "structure/" and os.path.basename(row["path"]).startswith("stills-check-"):
            # Dec 11, luozhen-yangye-3: every stills check writes two files into structure/, and each became required
            # reading for every prompt task. After six checks the Creative Director opened the first and the last, and
            # G8's direction was thrown away ("agent skipped required knowledge": checks 2 to 5). A prompt is written
            # from the plan and the kept still, not from the review log of stills that were replaced.
            continue
        elif src == "media/clips/":
            replaced.add(src)
            if clip_belongs(os.path.basename(row["path"]), group):
                read.append(row["path"])
        else:
            read.append(row["path"])
    if pack["name"] in ("group_prompt", "group_prompt_fight", "prompt_direction"):
        causes = past_causes(directory, group)
        if causes:
            path = _write(task_dir, "past-causes.yaml", _dump({"rejected_takes_and_why": causes}), root)
            scoped_files.append({"source": "derived:past-causes.yaml", "path": _rel(path, root), "sha256": _sha_file(path), "replaces": None})
            read.append(_rel(path, root))
    if replaced & {"groups.yaml", "shots.yaml"}:
        for name, data in (("neighbors.yaml", neighbors(directory, group)), ("looks.yaml", look_table(directory, group))):
            path = _write(task_dir, name, _dump(data), root)
            scoped_files.append({"source": "derived:" + name, "path": _rel(path, root), "sha256": _sha_file(path), "replaces": None})
            read.append(_rel(path, root))
    return dict(pack, scoped_files=scoped_files, read_sources=read, scoped_group=str(group_id))


def sizes(root, pack):
    """For reports: bytes the agent has to read, before (every source) and after (read_sources)."""
    def tot(paths):
        return sum(os.path.getsize(os.path.join(root, p)) for p in paths if os.path.isfile(os.path.join(root, p)))
    return {"before": tot(r["path"] for r in pack.get("sources") or []), "after": tot(pack.get("read_sources") or [])}
