"""Record explicit editing verdicts and publish the technique deck."""
import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile


CHOICES = {"liked": 1, "okay": 0, "disliked": -1}


def cards_used(edit, deck):
    used = {card for segment in (edit or {}).get("segments", []) for card in (segment.get("moves") or [])}
    if ((edit or {}).get("grade") or {}).get("look"):
        used.add("one_look_grade")
    return [{"id": c["id"], "label": f'{c["zh"]} {c["en"]}'} for c in deck["cards"] if c["id"] in used]


def _read(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line] if path.is_file() else []


def _write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as file:
        temp = Path(file.name)
        try:
            file.write(content)
            file.flush()
            os.fsync(file.fileno())
            file.close()
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)


def _jsonl(path, rows):
    _write(path, "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))


def _history(root, backup, pid, changed, stamp):
    path = Path(root) / "docs" / "HISTORY.md"
    if not path.is_file():
        return
    heading = "|---|---|---|---|---|---|"
    text = path.read_text(encoding="utf-8")
    if heading not in text or backup.name in text:
        return
    at = text.index("\n", text.index(heading)) + 1
    row = (f"| {stamp} | Auto-edit learning | Recorded {changed} editing verdict(s) for {pid}. | "
           f"Grace confirmed these technique ratings in Studio. | kb/craft/technique-feedback.jsonl, kb/craft/techniques.md | "
           f"_to_delete/{backup.name}/ |\n")
    _write(path, text[:at] + row + text[at:])


def record(root, edir, pid, style, values, *, used=None, render=None, note=""):
    import techniques

    if not isinstance(values, dict) or not values:
        raise ValueError("Choose a verdict first.")
    if not isinstance(note, str) or len(note) > 500:
        raise ValueError("Keep the reason to 500 characters.")
    kb = Path(techniques.KB)
    path = kb / "technique-feedback.jsonl"
    lock_path = kb / ".technique-feedback.lock"
    with lock_path.open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        deck = techniques.load()
        valid = {c["id"] for c in deck["cards"]}
        if not isinstance(style, str) or style not in (deck.get("style_leans") or {}):
            raise ValueError("Choose a style for these verdicts.")
        if any(card not in valid or (used is not None and card not in used) or
               not isinstance(value, str) or value not in CHOICES for card, value in values.items()):
            raise ValueError("Choose one rating for each technique shown.")
        timestamp = datetime.datetime.now(datetime.timezone.utc)
        stable = f"{pid}/{style}/{render}" if render else timestamp.isoformat()
        ident = hashlib.sha256(stable.encode()).hexdigest()[:16]
        clean = " ".join(note.replace("—", "-").split())[:500]
        local = Path(edir) / "feedback.jsonl"
        saved = _read(local)
        rows = [{"id": f"{ident}/{card}", "batch": ident, "card": card, "style": style, "film": pid,
                 "date": timestamp.astimezone(techniques.NY).date().isoformat(),
                 "by": "grace", "value": CHOICES[value], "note": clean or value, "render": render}
                for card, value in values.items()]
        previous = [row for row in saved if row.get("batch") == ident]
        if previous:
            rows = previous
        else:
            _jsonl(local, saved + rows)
        old = _read(path)
        seen = {row["id"] for row in old}
        missing = [row for row in rows if row["id"] not in seen]
        if missing or previous:
            archive = Path(root).parent / "_to_delete" / f"edit-verdicts-{ident}"
            archive.mkdir(parents=True, exist_ok=True)
            for file in (path, Path(techniques.PAGE), Path(root) / "docs" / "HISTORY.md"):
                target = archive / file.name
                if file.is_file() and not target.exists():
                    shutil.copy2(file, target)
            if missing:
                _jsonl(path, old + missing)
            _write(Path(techniques.PAGE), techniques.render(techniques.load()))
            _history(root, archive, pid, len(rows), timestamp.astimezone(techniques.NY).strftime("%Y-%m-%d %H:%M"))
    return rows


def learned(style=None):
    import techniques

    deck = techniques.load()
    styles = list(deck.get("style_leans") or {})
    if not styles:
        return {"styles": [], "cards": []}
    style = style if isinstance(style, str) and style in styles else styles[0]
    cards = []
    for card in deck["cards"]:
        label, reasons = techniques.style_score(deck, style, card)
        if card.get("where") in ("edit", "both"):
            cards.append({"id": card["id"], "name": f'{card["zh"]} {card["en"]}', "label": label, "reasons": reasons})
    return {"styles": styles, "style": style, "cards": cards}
