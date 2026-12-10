"""Story concept cards from Grace's modern references (Stage E, Grace, Dec 10 2026).

The Dec 6 to 8 reference notes in kb/craft/sources/narrative-refs were distilled into craft rules only, so the story
shelf has no modern concepts (shelf: 106 period, 0 modern, 64 any) and Suggest on a modern story has nothing to draw
on. The Showrunner reads those notes and drafts story concept cards from the modern references only, at most ten in a
batch, each a concept the shelf does not have yet. Nothing joins kb/story/concepts until Grace approves that card in
Studio; agents and scripts are refused (bin/approvals.py). A card she approves is written in the shelf's format with
`library_setting` already set, and listed in the shelf's README.

    python3 bin/story_concepts.py          prints the drafts and their state
"""
import datetime
import json
import os
import re
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from studio_files import take_lock, write_text  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
REFS = os.path.join("kb", "craft", "sources", "narrative-refs")
SHELF = os.path.join("kb", "story", "concepts")
DRAFTS = os.path.join("pipeline", "reports", "story-concept-drafts.json")
CAP = 10
TEXT_KINDS = ("notes", "lines", "cuts", "shots")
SETTINGS = ("modern", "any")
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

SCHEMA = {"type": "object", "properties": {
    "cards": {"type": "array", "maxItems": CAP, "items": {"type": "object", "properties": {
        "id": {"type": "string"}, "title": {"type": "string"}, "title_en": {"type": "string"},
        "setting": {"type": "string", "enum": list(SETTINGS)},
        "origin": {"type": "array", "minItems": 1, "items": {"type": "string"}},
        "means": {"type": "string"},
        "story_uses": {"type": "array", "items": {"type": "string"}},
        "how_to_shoot": {"type": "array", "items": {"type": "string"}},
        "seen_in": {"type": "array", "items": {"type": "object", "properties": {
            "ref": {"type": "string"}, "what": {"type": "string"}}, "required": ["ref", "what"]}},
    }, "required": ["id", "title", "title_en", "setting", "origin", "means", "story_uses", "how_to_shoot", "seen_in"]}},
    "period_refs": {"type": "array", "items": {"type": "string"}},
    "notes": {"type": "string"},
}, "required": ["cards", "period_refs"]}

INSTRUCTION = """Draft story concept cards for Studio's story shelf from Grace's modern references.

The references below are Grace's saved short-drama and film references, each with the notes Studio took (lines,
cuts, what she liked). Their craft (camera, editing) is already in Studio's craft rules. What is missing is the
story: the shelf has no concept a present-day story can use.

- Use only references set in the present day (phones, offices, apartments, modern cities, contemporary dating). List
  every period reference (古装, 仙侠, 民国 and other past settings) by its ref name in period_refs and use none of it.
- A concept is a story mechanism a new story can be built on, not a plot summary and not a look. Good examples: a
  breakup told only through logistics; a reunion where one person doesn't see the other; an object that outlives the
  relationship. Say what it means in one or two lines, what a story can do with it (inversions included), and how it
  could be shot in plain words.
- Draft at most ten. Each one must be a concept the existing shelf (listed below) does not already have, and not one
  already drafted for Grace (listed below with what she decided; one she left out must not come back under another
  name). A modern version of an existing period card is fine only if the mechanism itself differs.
- setting: modern if it only works in a present-day story; any if it works in both.
- seen_in: the reference names exactly as listed (the ref field), each with one line on what in it shows the concept.
  Cite at least one reference per card. Do not invent references.
- id: short lowercase English words joined by hyphens, unique. title: a short Chinese name. title_en: the same in English.
- origin: one to three short tags (for example modern_romance, workplace, family, reunion).
Write for Grace: plain words, no jargon."""


def _rel(path, root):
    return os.path.relpath(path, root).replace(os.sep, "/")


def _readme_rows(folder):
    """{ref: "source · what"} from the references' own README table (where Grace's picks are written)."""
    out = {}
    try:
        for ln in open(os.path.join(folder, "README.md"), encoding="utf-8"):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if len(cells) >= 3 and re.match(r"^\d{8}_", cells[0]):
                out[cells[0]] = f"{cells[1]} · {cells[2]}"
    except OSError:
        pass
    return out


def references(root=ROOT, per_ref=4000):
    """[{ref, files, text}] for every reference with Studio's text notes, in name order. The text starts with the
    reference's README line (source, what it is, what Grace liked), then the notes, lines, cuts and shots."""
    folder = os.path.join(root, REFS)
    about = _readme_rows(folder)
    by = {}
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        m = re.match(r"^(.+?)_(%s)\.txt$" % "|".join(TEXT_KINDS), name)
        if m:
            by.setdefault(m.group(1), []).append(name)
    out = []
    for ref, files in sorted(by.items()):
        parts = []
        for f in sorted(files, key=lambda n: TEXT_KINDS.index(re.search(r"_([a-z]+)\.txt$", n).group(1))):
            try:
                parts.append(open(os.path.join(folder, f), encoding="utf-8").read())
            except (OSError, UnicodeDecodeError):
                continue
        head = f"About: {about[ref]}\n" if ref in about else ""
        out.append({"ref": ref, "files": [f"{REFS}/{f}".replace(os.sep, "/") for f in files], "text": (head + "\n".join(parts))[:per_ref]})
    return out


def shelf(root=ROOT):
    """{id: {title, means}} of the cards already on the story shelf."""
    folder = os.path.join(root, SHELF)
    out = {}
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if not name.endswith(".md") or name == "README.md":
            continue
        text = open(os.path.join(folder, name), encoding="utf-8").read()
        title = next((ln[2:].strip() for ln in text.splitlines() if ln.startswith("# ")), name[:-3])
        means = re.search(r"\*\*Means:\*\*\s*(.+)", text)
        out[name[:-3]] = {"title": title, "means": (means.group(1).strip() if means else "")[:240]}
    return out


def problems(cards, refs, existing, period=()):
    """Why drafted cards can't be offered to Grace as they are. -> [message]"""
    out = []
    if len(cards) > CAP:
        out.append(f"{len(cards)} cards drafted; the batch is capped at {CAP}.")
    seen = set()
    for c in cards:
        out += card_problems(c, refs, existing | seen, period)
        seen.add(str(c.get("id") or ""))
    return out


def card_problems(c, refs, existing, period=()):
    """Why one drafted card can't be offered. -> [message]"""
    names = {r["ref"] for r in refs}
    out = []
    cid = str(c.get("id") or "")
    if not SLUG.match(cid):
        out.append(f"card {cid!r}: the id must be lowercase words joined by hyphens.")
    if cid in existing:
        out.append(f"card {cid}: the shelf or an earlier draft already has this id.")
    if c.get("setting") not in SETTINGS:
        out.append(f"card {cid}: setting must be modern or any.")
    cited = [s.get("ref") for s in c.get("seen_in") or []]
    if not cited:
        out.append(f"card {cid}: cites no reference.")
    for ref in cited:
        if ref not in names:
            out.append(f"card {cid}: cites {ref!r}, which is not one of the references.")
    for field in ("title", "title_en", "means"):
        if not str(c.get(field) or "").strip():
            out.append(f"card {cid}: {field} is empty.")
    if not c.get("story_uses"):
        out.append(f"card {cid}: no story uses.")
    if not [x for x in c.get("origin") or [] if str(x).strip()]:
        out.append(f"card {cid}: no origin tag.")
    if cited and all(ref in set(period) for ref in cited):
        out.append(f"card {cid}: cites only period references.")
    return out


def _ask_showrunner(refs, existing, root, earlier=None):
    import room
    seat = room.seat_map().get("showrunner")
    if not seat:
        raise RuntimeError("Showrunner seat not found")
    prompt = (INSTRUCTION + "\n\nThe shelf already has these cards:\n"
              + yaml.safe_dump(existing, allow_unicode=True, sort_keys=False)
              + "\nAlready drafted for Grace (do not draft these again):\n"
              + yaml.safe_dump(earlier or [], allow_unicode=True, sort_keys=False)
              + "\nReferences:\n" + yaml.safe_dump([{"ref": r["ref"], "notes": r["text"]} for r in refs],
                                                     allow_unicode=True, sort_keys=False))
    card = os.path.join(root, "pipeline", "team", seat["card"])
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as fh:
        try:
            fh.write(open(card, encoding="utf-8").read() + "\n\n")
        except OSError:
            pass
        fh.write("This is a Studio task: draft story concept cards. Answer only with the structured result. Do not edit files.\n")
        sysfile = fh.name
    try:
        result = room.call_seat(seat, "task", prompt, sysfile, root, room="library", turn="story-concepts", response_schema=SCHEMA)
    finally:
        os.unlink(sysfile)
    if result.get("status") != "ok":
        raise RuntimeError(f"The Showrunner did not finish the concept drafts: {result.get('error') or result.get('status')}")
    return result.get("artifact") or {}


def load(root=ROOT):
    try:
        return json.load(open(os.path.join(root, DRAFTS), encoding="utf-8"))
    except (OSError, ValueError):
        return {"drafts": []}


def _save(root, state):
    os.makedirs(os.path.dirname(os.path.join(root, DRAFTS)), exist_ok=True)
    write_text(os.path.join(root, DRAFTS), json.dumps(state, ensure_ascii=False, indent=1) + "\n")


DRAFTING_STALE_S = 45 * 60


def drafting(state):
    """True while a batch is being drafted (a marker younger than 45 minutes: a crashed run never blocks for good)."""
    at = (state.get("drafting") or {}).get("at")
    try:
        return bool(at) and (datetime.datetime.now() - datetime.datetime.fromisoformat(at)).total_seconds() < DRAFTING_STALE_S
    except ValueError:
        return False


def _lock(root):
    os.makedirs(os.path.dirname(os.path.join(root, DRAFTS)), exist_ok=True)
    return take_lock(os.path.join(root, DRAFTS))


def draft(root=ROOT, *, ask=None):
    """The Showrunner drafts one batch. A new batch waits until Grace has decided on the last one, and only one batch
    is drafted at a time, so she never has more than ten cards to go through. Cards that break a rule are dropped
    and said in last_batch; the rest are offered. -> state"""
    with _lock(root):
        state = load(root)
        if any(d.get("status") == "waiting" for d in state.get("drafts") or []):
            raise ValueError("Decide on the cards still waiting before Studio drafts more.")
        if drafting(state):
            raise ValueError("The Showrunner is already drafting a batch.")
        state["drafting"] = {"at": datetime.datetime.now().isoformat(timespec="seconds")}
        _save(root, state)
    try:
        refs = references(root)
        if not refs:
            raise ValueError(f"No reference notes found in {REFS}.")
        existing = shelf(root)
        earlier = [{"id": d["id"], "title": d.get("title"), "means": d.get("means"), "grace": d.get("status")} for d in state.get("drafts") or []]
        answer = (ask or _ask_showrunner)(refs, existing, root, earlier)
    except BaseException:
        with _lock(root):
            state = load(root)
            state.pop("drafting", None)
            _save(root, state)
        raise
    with _lock(root):
        state = load(root)
        state.pop("drafting", None)
        taken = set(existing) | {d["id"] for d in state.get("drafts") or []}
        period = set(answer.get("period_refs") or [])
        keep, dropped = [], []
        for c in (answer.get("cards") or [])[:CAP]:
            why = card_problems(c, refs, taken, period)
            if why:
                dropped.append({"id": c.get("id"), "why": why})
            else:
                keep.append(c)
                taken.add(c["id"])
        files = {r["ref"]: r["files"] for r in refs}
        now = datetime.datetime.now().isoformat(timespec="seconds")
        for c in keep:
            c = {k: c.get(k) for k in SCHEMA["properties"]["cards"]["items"]["properties"]}
            for x in c["seen_in"]:
                x["files"] = files.get(x["ref"], [])
            state.setdefault("drafts", []).append({**c, "status": "waiting", "drafted_at": now})
        state["last_batch"] = {"at": now, "cards": len(keep), "references": len(refs), "dropped": dropped,
                               "period_refs_left_out": sorted(period), "notes": answer.get("notes") or ""}
        _save(root, state)
    if not keep:
        raise ValueError("None of the Showrunner's drafts could be offered: "
                         + " ".join(w for d in dropped for w in d["why"][:1])[:600])
    return state


def render(c):
    """One approved draft as a shelf card, in the shelf's format (kb/story/concepts/README.md)."""
    front = {"id": c["id"], "kind": "story_concept", "origin": list(c.get("origin") or []), "library_setting": c["setting"]}
    lines = ["---", yaml.safe_dump(front, allow_unicode=True, sort_keys=False, default_flow_style=None).strip(), "---", "",
             f"# {c['title']} ({c['title_en']})", "",
             f"**Origin:** {' / '.join(c.get('origin') or [])} (drafted by the Showrunner from Grace's modern references, approved by Grace {c.get('approved', {}).get('at', '')[:10]}).", "",
             f"**Means:** {c['means']}", "", "**Story uses**"]
    lines += [f"- {x}" for x in c.get("story_uses") or []]
    lines += ["", "**How to shoot**"] + [f"- {x}" for x in c.get("how_to_shoot") or []] + ["- Our look stays live-action.", "", "**Seen in**"]
    for s in c.get("seen_in") or []:
        where = f" (`../../craft/sources/narrative-refs/{s['ref']}*`)" if s.get("files") else ""
        lines.append(f"- {s['ref']}{where}: {s['what']}")
    return "\n".join(lines) + "\n"


def _cell(text):
    return str(text or "").replace("|", "/").replace("\n", " ").strip()


def _readme_text(root, c):
    """The shelf README with this card's row added after the last card row."""
    path = os.path.join(root, SHELF, "README.md")
    text = open(path, encoding="utf-8").read()
    row = f"| `{c['id']}.md` {_cell(c['title'])} | {_cell(' / '.join(c.get('origin') or []))} (modern references) | {_cell(', '.join(s['ref'] for s in c.get('seen_in') or []))} |"
    lines = text.splitlines()
    last = max((i for i, ln in enumerate(lines) if ln.startswith("| `")), default=None)
    if last is None:
        lines += ["", row]
    else:
        lines.insert(last + 1, row)
    return path, "\n".join(lines) + "\n"


def decide(root, card_id, decision, who, note=""):
    """Grace approves or turns down one drafted card. Approve writes it to the shelf. Only Grace decides:
    any other actor is refused and the card keeps waiting. -> (ok, message)"""
    import approvals
    if not approvals.is_grace(who):
        return False, "Only Grace can add a story concept to the shelf, from Studio's page. Nothing was changed; this waits for her."
    with _lock(root):
        return _decide(root, card_id, decision, who, note)


def _decide(root, card_id, decision, who, note):
    import approvals
    state = load(root)
    c = next((d for d in state.get("drafts") or [] if d.get("id") == card_id), None)
    if not c or c.get("status") != "waiting":
        return False, "That card is not waiting for a decision."
    if decision == "approve":
        path = os.path.join(root, SHELF, f"{card_id}.md")
        if os.path.exists(path):
            return False, f"The shelf already has {card_id}.md; nothing was changed."
        c["approved"] = approvals.stamp(who)
        readme, readme_text = _readme_text(root, c)
        write_text(path, render(c))
        try:
            write_text(readme, readme_text)
        except OSError as exc:              # never a card on the shelf that its state says is still waiting
            os.remove(path)
            return False, f"The shelf list could not be updated ({exc}); nothing was added."
        c["status"], c["file"] = "approved", _rel(path, root)
        msg = f"{c['title']} joined the story shelf ({c['setting']})."
    elif decision == "reject":
        c["status"], c["rejected"] = "rejected", approvals.stamp(who, note=str(note or "")[:300])
        msg = f"{c['title']} was left out."
    else:
        return False, "Choose approve or reject."
    _save(root, state)
    return True, msg


def summary(root=ROOT):
    """What the Knowledge panel shows: the drafts, how many wait, and the modern shelf."""
    import library_labels
    state = load(root)
    drafts = state.get("drafts") or []
    sh = {k: 0 for k in library_labels.SETTINGS}     # the story concepts shelf only (the whole library has more)
    folder = os.path.join(root, SHELF)
    for name in os.listdir(folder) if os.path.isdir(folder) else []:
        if name.endswith(".md") and name != "README.md":
            label = library_labels.card_setting(os.path.join(folder, name))
            sh[label if label in sh else "unlabelled"] = sh.get(label if label in sh else "unlabelled", 0) + 1
    return {"drafts": drafts, "waiting": sum(1 for d in drafts if d.get("status") == "waiting"),
            "approved": sum(1 for d in drafts if d.get("status") == "approved"),
            "last_batch": state.get("last_batch"), "references": len(references(root)), "shelf": sh,
            "drafting": drafting(state)}


if __name__ == "__main__":
    s = summary()
    print(f"{s['waiting']} waiting, {s['approved']} approved; references with notes: {s['references']}; shelf: {s['shelf']}")
    for d in s["drafts"]:
        print(f"- [{d['status']}] {d['id']}: {d['title']} ({d['setting']})")
