"""Keep a still (AGE-459): the moment Grace really likes a still, save the prompt that made it and why, by picks.

One tap in the picture viewer. The prompt comes from the still's own record (the .json Studio writes beside every still
it made or filed from a ChatGPT job); a still saved by hand has none, so Studio asks for one paste and nothing more.
State lives in <project>/learning/kept-stills.yaml; each kept still is also written to <project>/source/kept-stills.md
(the file Claude started by hand for aurora-lake on Dec 10) so seats and ChatGPT can read it. A pattern picked on two or
more kept stills becomes a proposed line for kb/shenmei/templates.md, "Stills Grace kept"; nothing is filed there until
Grace approves it. Kept is not approved: a still can be the start frame without being special, and the other way round.
"""
import csv
import datetime
import json
import os
import re
import sys

import yaml

PIPE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio_files  # noqa: E402

TEMPLATES = os.path.join(os.path.dirname(PIPE), "kb", "shenmei", "templates.md")
SECTION = "## Stills Grace kept"
IMAGE = (".png", ".jpg", ".jpeg", ".webp")
# What a still prompt can be doing that made it work (the ticket's list, from the two aurora-lake prompts). Each has the
# words that show the prompt does it; the options Grace sees are the ones her prompt really contains.
PATTERNS = (
    ("photo_frame", "Written as a photograph (lens, film, grain)", r"photograph|\b\d{2,3}\s?mm\b|film grain|shallow depth|unretouched|照片|摄影|胶片|颗粒|镜头焦段"),
    ("real_skin", "Real skin and flaws, with a no-list", r"pores|freckle|skin tone|chapped|no airbrush|real people|毛孔|雀斑|真实皮肤|肤质"),
    ("light_per_face", "One light per face, named by its source", r"side-?lit|lit by|firelight|light on (?:his|her|their)|rim light|侧光|逆光|火光|光源"),
    ("physical_event", "The effect written as a physical event", r"not an effect|steam|cracking|heav(?:es|ing)|mid-air|shockwave|chunks|蒸汽|碎裂|裂开|飞溅"),
    ("colour_zones", "Colour limited by zone", r"only at (?:its|the) edges|blue-white|one small red|colou?r(?:s)? (?:only|limited)|at (?:its|the) core|主色|只有一处|冷暖"),
    ("matte_materials", "Matte, worn materials", r"matte|worn|scuffed|dull|powdery|no sparkle|no gloss|哑光|磨损|做旧|粗糙"),
    ("locked_edit", "An edit that locks the layout and changes few things", r"same exact scene|same camera position|change only|keep everything else|保持不变|只改|其余不变"),
)
LABEL = {pid: label for pid, label, _ in PATTERNS}


def _read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def _dir(project):
    return project if os.path.isabs(str(project)) else os.path.join(PIPE, "projects", str(project))


def _state_file(directory):
    # not under source/: every seat's knowledge pack carries source/, and the .md there already holds the prompts
    return os.path.join(directory, "learning", "kept-stills.yaml")


def _doc(directory):
    path = _state_file(directory)
    if not os.path.isfile(path):
        return {"kept": [], "proposals": []}
    with open(path, encoding="utf-8") as fh:
        doc = yaml.safe_load(fh) or {}
    doc.setdefault("kept", [])
    doc.setdefault("proposals", [])
    return doc


def _rel(directory, path):
    """The still as a path inside the project, or None when it is not an image of this project."""
    full = os.path.realpath(path if os.path.isabs(path) else os.path.join(directory, path))
    root = os.path.realpath(directory)
    if not full.startswith(root + os.sep) or not full.lower().endswith(IMAGE) or not os.path.isfile(full):
        return None
    return os.path.relpath(full, root)


def _record(directory, rel):
    """What Studio already knows about how this still was made: (prompt, references, tool)."""
    full = os.path.join(directory, rel)
    prompt, refs, tool = "", [], ""
    side = os.path.splitext(full)[0] + ".json"
    if os.path.isfile(side):
        try:
            with open(side, encoding="utf-8") as fh:
                data = json.load(fh)
        except ValueError:
            data = {}
        if isinstance(data, dict):
            prompt = str(data.get("prompt") or "").strip()
            refs = [str(r.get("path") if isinstance(r, dict) else r) for r in data.get("references") or data.get("refs") or []]
            tool = str(data.get("request_source") or data.get("model") or "")
    takes = os.path.join(directory, "takes.csv")
    if os.path.isfile(takes):
        with open(takes, encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                if os.path.basename((row.get("file") or "").strip()) == os.path.basename(rel) and (row.get("type") or "") == "still":
                    tool = " ".join(x for x in ((row.get("tool") or "").strip(), (row.get("model") or "").strip()) if x) or tool
    return prompt, refs, tool


def _excerpt(prompt, pattern, n=170):
    """The sentence of the prompt that does the thing, cut to n characters."""
    m = re.search(pattern, prompt, re.I)
    if not m:
        return ""
    start = max(prompt.rfind(".", 0, m.start()), prompt.rfind(";", 0, m.start()), prompt.rfind("\n", 0, m.start()), prompt.rfind("。", 0, m.start())) + 1
    ends = [i for i in (prompt.find(c, m.end()) for c in (".", ";", "\n", "。")) if i != -1]
    text = " ".join(prompt[start:(min(ends) + 1 if ends else len(prompt))].split())
    return text if len(text) <= n else text[:n - 1].rstrip() + "…"


def options(prompt):
    """3 or 4 picks written from the prompt's own parts. With no prompt to read, every pattern is offered."""
    if not (prompt or "").strip():
        return [{"id": pid, "label": label, "from": ""} for pid, label, _ in PATTERNS]
    hit = [{"id": pid, "label": label, "from": _excerpt(prompt, pat)} for pid, label, pat in PATTERNS if re.search(pat, prompt, re.I)]
    rest = [{"id": pid, "label": label, "from": ""} for pid, label, pat in PATTERNS if not re.search(pat, prompt, re.I)]
    return (hit[:4] + rest)[:max(3, min(4, len(hit)))]


def _parent(directory, rel, prompt, refs):
    """The earlier still this one is an edit of: a still of this project among its references, when the prompt says it is an edit."""
    if not re.search(PATTERNS[-1][2] + r"|same (?:scene|frame|image)|redo of|edit of|同一(?:场景|画面)", prompt or "", re.I):
        return None
    for ref in refs:
        other = _rel(directory, ref) if ref else None
        if other and other != rel and (os.sep + "stills" + os.sep) in (os.sep + other):
            return other
    return None


def look(project, path):
    """What the Keep panel shows for one still."""
    directory = _dir(project)
    rel = _rel(directory, path)
    if not rel:
        return {"ok": False, "msg": "That file is not a still of this project."}
    doc = _doc(directory)
    entry = next((k for k in doc["kept"] if k["file"] == rel), None)
    prompt, _refs, tool = _record(directory, rel)
    prompt = prompt or (entry or {}).get("prompt") or ""
    return {"ok": True, "file": rel, "kept": bool(entry), "picks": (entry or {}).get("picks") or [], "note": (entry or {}).get("note") or "",
            "tool": tool, "has_prompt": bool(prompt), "options": options(prompt),
            "proposals": [p for p in doc["proposals"] if p.get("status") == "pending"]}


def _md_block(entry):
    quote = "\n".join("> " + line if line.strip() else ">" for line in (entry.get("prompt") or "").splitlines())
    lines = [f"<!-- studio:kept {entry['file']} -->",
             f"## {entry['date']} · {os.path.splitext(os.path.basename(entry['file']))[0]}",
             f"- File: `{entry['file']}` · Tool: {entry.get('tool') or 'not recorded'} · Kept by Grace in Studio"]
    if entry.get("parent"):
        lines.append(f"- An edit of: `{entry['parent']}`")
    lines += (["- Prompt, word for word:", "", quote, ""] if quote else ["- Prompt: not recorded (the still was saved by hand and no prompt was pasted)."])
    if entry.get("picks"):
        lines.append("- What Grace picked: " + "; ".join(LABEL.get(p, p) for p in entry["picks"]) + ".")
    if entry.get("note"):
        lines.append(f"- Her note: {entry['note']}")
    return "\n".join(lines) + "\n"


def _cut(text, rel):
    """(text before, text after) Studio's own entry for one still, or None when it has none."""
    marker = f"<!-- studio:kept {rel} -->"
    if marker not in text:
        return None
    start = text.index(marker)
    own = text.find("\n## ", start)
    ends = [i for i in (text.find("\n<!-- studio:kept ", start + 1), text.find("\n## ", own + 1) if own != -1 else -1) if i != -1]
    return text[:start], (text[min(ends) + 1:] if ends else "")


def _write_md(directory, entry):
    path = os.path.join(directory, "source", "kept-stills.md")
    text = _read(path) if os.path.isfile(path) else (
        "# Kept stills: the prompt behind every still Grace really liked\n\nOne entry per kept still: the file, the tool, the prompt word for word, "
        "and what Grace picked as the reason. Studio writes an entry when she taps Keep this on a still.\n")
    block = _md_block(entry)
    cut = _cut(text, entry["file"])
    if cut:                     # kept again with other picks: the entry is replaced, never doubled
        text = cut[0] + block + ("\n" + cut[1] if cut[1] else "")
    else:
        text = text.rstrip("\n") + "\n\n" + block
    studio_files.write_text(path, text)


def _propose(doc, project_name):
    """A pattern picked on two or more kept stills that has no proposal yet gets one."""
    fresh = []
    taken = max([int(str(p.get("id", "p0"))[1:]) for p in doc["proposals"] if str(p.get("id", ""))[1:].isdigit()] + [0])
    for pid, label, pat in PATTERNS:
        stills = [k for k in doc["kept"] if pid in (k.get("picks") or [])]
        if len(stills) < 2 or any(p.get("pattern") == pid for p in doc["proposals"]):
            continue
        quotes = [q for q in (_excerpt(k.get("prompt") or "", pat, 140) for k in stills) if q][:2]
        text = (f"**{label}:** picked on {len(stills)} stills Grace kept in {project_name} ("
                + ", ".join(os.path.basename(k["file"]) for k in stills[:4]) + ")."
                + (" From the prompts: " + "; ".join(f'"{q}"' for q in quotes) + "." if quotes else ""))
        fresh.append({"id": f"p{taken + len(fresh) + 1}", "pattern": pid, "text": text, "status": "pending",
                      "files": [k["file"] for k in stills]})
    doc["proposals"] += fresh
    return fresh


def keep(project, path, picks=None, note="", pasted_prompt=""):
    """Mark a still as kept. Safe to call again for the same still: the entry is replaced."""
    directory = _dir(project)
    rel = _rel(directory, path)
    if not rel:
        return {"ok": False, "msg": "That file is not a still of this project."}
    doc = _doc(directory)
    old = next((k for k in doc["kept"] if k["file"] == rel), None)
    prompt, refs, tool = _record(directory, rel)
    source = "studio record" if prompt else ""
    if not prompt and (pasted_prompt or "").strip():
        prompt, source = pasted_prompt.strip(), "pasted by Grace"
    if not prompt and old:
        prompt, source = old.get("prompt") or "", old.get("prompt_source") or ""
    known = [pid for pid in (picks or []) if pid in LABEL]
    entry = {"file": rel, "date": (old or {}).get("date") or datetime.date.today().isoformat(), "tool": tool, "prompt": prompt,
             "prompt_source": source or "none", "picks": known, "note": " ".join(str(note or "").split())[:400]}
    parent = _parent(directory, rel, prompt, refs)
    if parent:
        entry["parent"] = parent
    doc["kept"] = [k for k in doc["kept"] if k["file"] != rel] + [entry]
    fresh = _propose(doc, os.path.basename(os.path.normpath(directory)))
    os.makedirs(os.path.join(directory, "source"), exist_ok=True)
    os.makedirs(os.path.join(directory, "learning"), exist_ok=True)
    studio_files.write_yaml(_state_file(directory), doc)
    _write_md(directory, entry)
    try:
        import debrief
        debrief.log_signal(directory, "kept_still", file=rel, picks=known)
    except Exception as exc:        # the signal is soft evidence; a kept still is never lost over it
        print(f"kept still signal not logged: {exc}", file=sys.stderr)
    return {"ok": True, "file": rel, "prompt_saved": bool(prompt), "proposals": [p for p in doc["proposals"] if p.get("status") == "pending"],
            "new_proposals": fresh}


def unkeep(project, path):
    directory = _dir(project)
    rel = _rel(directory, path)
    doc = _doc(directory)
    if not rel or not any(k["file"] == rel for k in doc["kept"]):
        return {"ok": False, "msg": "That still is not marked as kept."}
    doc["kept"] = [k for k in doc["kept"] if k["file"] != rel]
    studio_files.write_yaml(_state_file(directory), doc)
    path_md = os.path.join(directory, "source", "kept-stills.md")
    if os.path.isfile(path_md):
        cut = _cut(_read(path_md), rel)
        if cut:
            studio_files.write_text(path_md, (cut[0].rstrip("\n") + "\n\n" + cut[1]).rstrip("\n") + "\n")
    return {"ok": True}


def decide(project, proposal_id, approve, who=None):
    """One tap. Approving adds the line under "Stills Grace kept" in kb/shenmei/templates.md; rejecting changes nothing there."""
    directory = _dir(project)
    doc = _doc(directory)
    for p in doc["proposals"]:
        if p.get("id") != proposal_id:
            continue
        if p.get("status") != "pending":
            return {"ok": False, "msg": f"already {p['status']}"}
        p["status"] = "approved" if approve else "rejected"
        p["decided"] = datetime.datetime.now().isoformat(timespec="minutes")
        if who:
            p["by"] = who
        if approve:
            text = _read(TEMPLATES) if os.path.isfile(TEMPLATES) else ""
            line = f"- {p['text']} (approved by Grace {p['decided'][:10]})\n"
            if SECTION in text:
                start = text.index(SECTION)
                nxt = text.find("\n## ", start + 1)
                head = text[:nxt].rstrip("\n") if nxt != -1 else text.rstrip("\n")
                text = head + "\n" + line + ("\n" + text[nxt + 1:] if nxt != -1 else "")
            else:
                text = text.rstrip("\n") + f"\n\n{SECTION}\n\n" + line
            studio_files.write_text(TEMPLATES, text)
        studio_files.write_yaml(_state_file(directory), doc)
        return {"ok": True, "status": p["status"]}
    return {"ok": False, "msg": "no such proposal"}


def kept_files(project):
    """Paths inside the project of every kept still (for the star on a tile)."""
    return [k["file"] for k in _doc(_dir(project))["kept"]]


def closest(project, card_text, limit=1):
    """The kept prompts nearest to a new card, by shared words: what the next still starts from."""
    words = lambda t: set(re.findall(r"[a-z]{4,}|[\u4e00-\u9fff]{2}", (t or "").lower()))  # noqa: E731
    want = words(card_text)
    scored = []
    for k in _doc(_dir(project))["kept"]:
        if not k.get("prompt"):
            continue
        have = words(k["prompt"])
        scored.append((len(want & have) / (len(want | have) or 1), k))
    scored.sort(key=lambda row: -row[0])
    return [k for score, k in scored[:limit] if score > 0 or not want]
