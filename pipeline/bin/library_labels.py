"""Every library card says which setting it fits: period, modern or any (Grace, Dec 10 2026).

The label is decided by a model (the Asset librarian seat) the first time Studio sees a card, and stored on the
card itself as `library_setting:` (its own key, so it never collides with a card's own `setting` field): in the
frontmatter of a Markdown card, or as a top-level line in a YAML library file whose top level is a mapping.
Story retrieval only offers cards whose label fits the project's setting (bin/knowledge_retrieval.py), so a
finished modern script is never handed a guzhuang card. Cards are labelled lazily: develop_source labels any new
card before it retrieves, and `python3 bin/library_labels.py` labels everything and prints the shelf.
"""
import os
import re
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import knowledge_retrieval  # noqa: E402
from studio_files import write_text  # noqa: E402

SETTINGS = ("period", "modern", "any")
KEY = "library_setting"
SCHEMA = {"type": "object", "properties": {"labels": {"type": "array", "items": {"type": "object", "properties": {
    "path": {"type": "string"}, "setting": {"type": "string", "enum": list(SETTINGS)}, "why": {"type": "string"}},
    "required": ["path", "setting", "why"]}}}, "required": ["labels"]}
INSTRUCTION = """Label each library card below with the story setting it fits.
- period: it only works in a historical or ancient-world story (古装, 武侠, 仙侠 set in the past, palace, dynasty costume, period architecture).
- modern: it only works in a present-day story (phones, offices, apartments, modern cities, contemporary dating).
- any: it works in both (an emotion, a relationship shape, a structure, a camera or editing technique, a colour idea).
Judge what the card would put on screen, not where it was first seen. When in doubt between one setting and any, choose any.
Return one label per path, with a short reason."""


def card_setting(path):
    """The stored label of one card file, or None when it has none yet."""
    try:
        text = open(path, encoding="utf-8").read()
    except (OSError, UnicodeDecodeError):
        return None
    if path.endswith((".yaml", ".yml")):
        match = re.search(r"(?m)^(?:library_)?setting:\s*([a-z]+)", text)
        value = match.group(1) if match else None
    else:
        value = knowledge_retrieval.label(knowledge_retrieval._frontmatter(text) or {})
    return value if value in SETTINGS else None


def set_card_setting(path, setting, why=""):
    """Store the label on the card, keeping everything else as it was."""
    if setting not in SETTINGS:
        raise ValueError(f"setting must be one of {SETTINGS}")
    text = open(path, encoding="utf-8").read()
    note = f"  # library label: period | modern | any{(' (' + why.strip().replace(chr(10), ' ')[:120] + ')') if why else ''}"
    if path.endswith((".yaml", ".yml")):
        # only a plain single-document mapping gets a top-level line; anything else is left untouched (never corrupted)
        if text.lstrip().startswith(("---", "%")) or not isinstance(yaml.safe_load(text), dict):
            raise ValueError(f"{path}: not a single YAML mapping, so the label can't be stored on it")
        if re.search(r"(?m)^library_setting:.*$", text):
            text = re.sub(r"(?m)^library_setting:.*$", f"library_setting: {setting}{note}", text, count=1)
        else:
            text = f"library_setting: {setting}{note}\n" + text
    elif text.startswith("---\n") and "\n---\n" in text[4:]:
        end = text.index("\n---\n", 4)
        head = text[4:end]
        if re.search(r"(?m)^library_setting:.*$", head):
            head = re.sub(r"(?m)^library_setting:.*$", f"library_setting: {setting}", head, count=1)
        else:
            head = head.rstrip("\n") + f"\nlibrary_setting: {setting}"
        text = "---\n" + head + text[end:]
    else:
        text = f"---\nlibrary_setting: {setting}\n---\n\n" + text
    write_text(path, text)


def unlabelled(root):
    return [row for row in knowledge_retrieval.index(root) if row.get("setting") not in SETTINGS]


def shelf(root):
    """How many cards each setting has; 'unlabelled' counts cards the librarian has not seen yet."""
    counts = {"period": 0, "modern": 0, "any": 0, "unlabelled": 0}
    for row in knowledge_retrieval.index(root):
        counts[row.get("setting") if row.get("setting") in SETTINGS else "unlabelled"] += 1
    return counts


def _ask_librarian(rows, root):
    import room
    seat = room.seat_map().get("asset_librarian")
    if not seat:
        raise RuntimeError("Asset librarian seat not found")
    cards = []
    for row in rows:
        try:
            text = open(os.path.join(root, row["path"]), encoding="utf-8").read()
        except (OSError, UnicodeDecodeError):
            continue
        cards.append({"path": row["path"], "library": row["library"], "title": row["title"], "tags": row.get("tags") or [],
                      "start": re.sub(r"\s+", " ", text[:900])})
    prompt = INSTRUCTION + "\n\nCards:\n" + yaml.safe_dump(cards, allow_unicode=True, sort_keys=False)
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as fh:
        fh.write("You are Studio's Asset librarian. You label library cards. Answer only with the structured result.\n")
        sysfile = fh.name
    try:
        result = room.call_seat(seat, "task", prompt, sysfile, root, room="library", turn="library-labels", response_schema=SCHEMA)
    finally:
        os.unlink(sysfile)
    if result.get("status") != "ok":
        raise RuntimeError(f"Library labelling did not finish: {result.get('error') or result.get('status')}")
    return (result.get("artifact") or {}).get("labels") or []


def label(root, *, batch=40, ask=None):
    """Label every card that has no setting yet. -> {labelled, failed, shelf}"""
    ask = ask or _ask_librarian
    todo = unlabelled(root)
    labelled, failed = 0, []
    for start in range(0, len(todo), batch):
        part = todo[start:start + batch]
        wanted = {row["path"] for row in part}
        try:
            answers = ask(part, root)
        except Exception as exc:          # one failed batch leaves its cards unlabelled; retrieval skips them
            failed += [f"{row['path']}: {exc}" for row in part]
            continue
        for answer in answers:
            if answer.get("path") in wanted and answer.get("setting") in SETTINGS:
                try:
                    set_card_setting(os.path.join(root, answer["path"]), answer["setting"], answer.get("why", ""))
                except (OSError, ValueError, yaml.YAMLError) as exc:
                    failed.append(str(exc))
                    wanted.discard(answer["path"])
                    continue
                wanted.discard(answer["path"])
                labelled += 1
        failed += [f"{path}: no label returned" for path in sorted(wanted)]
    return {"labelled": labelled, "failed": failed, "shelf": shelf(root)}


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(HERE))
    out = label(root)
    s = out["shelf"]
    print(f"Labelled {out['labelled']} card(s). Shelf: {s['period']} period, {s['modern']} modern, {s['any']} any, {s['unlabelled']} unlabelled.")
    for line in out["failed"][:20]:
        print("  not labelled:", line)
