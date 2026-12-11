"""Small deterministic tagged/text retrieval for Studio's creative libraries."""
import hashlib
import os
import re

import yaml


LIBRARIES = {
    "story": "kb/story/concepts",
    "guzhuang": "kb/guzhuang/cards",
    "shenmei": "kb/shenmei/cards",
    "craft": "kb/craft",
}
STOP = {"the", "and", "with", "from", "this", "that", "video", "project", "story", "about", "into", "for", "a", "an", "of", "to", "in",
        # Dec 10: filler words matched fight manuals to a breakup story; they carry no story meaning
        "her", "his", "him", "she", "they", "them", "their", "you", "your", "our", "its", "are", "was", "were", "has", "have",
        "had", "not", "but", "all", "one", "two", "who", "what", "when", "then", "than", "after", "again", "before", "over",
        "out", "off", "just", "only", "also", "each", "every", "some", "more", "most", "very", "can", "will", "would", "should",
        "things", "thing", "meet", "meets", "grace", "studio", "format", "title", "setting", "modern", "period", "short",
        "narrative", "scene", "scenes", "shot", "shots", "beat", "beats", "line", "lines", "time", "first", "last", "here", "there"}


def _tokens(text):
    words = {value.lower() for value in re.findall(r"[A-Za-z][A-Za-z0-9_-]{2,}|[\u3400-\u9fff]{1,4}", str(text))}
    return {value for value in words if value not in STOP}


def _frontmatter(text):
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---\n", 4)
    return yaml.safe_load(text[4:end]) or {} if end >= 0 else {}


def _title(path, text):
    match = re.search(r"^#\s+(.+)$", text, re.M)
    return match.group(1).strip() if match else os.path.splitext(os.path.basename(path))[0].replace("-", " ")


LABELS = ("period", "modern", "any")


def label(meta):
    """A card's library label: `library_setting`, or a plain `setting` whose value is exactly a label (cards written
    by other sessions use that); any other `setting` value is the card's own field, not a label."""
    for key in ("library_setting", "setting"):
        if (meta or {}).get(key) in LABELS:
            return meta[key]
    return None


def index(root):
    rows = []
    for library, relative in LIBRARIES.items():
        base = os.path.join(root, relative)
        if not os.path.isdir(base):
            continue
        for current, dirs, names in os.walk(base):
            dirs[:] = [name for name in dirs if not name.startswith(("sources", "."))]
            for name in sorted(names):
                if not name.endswith((".md", ".yaml", ".yml")) or name == "README.md":
                    continue
                path = os.path.join(current, name)
                try:
                    text = open(path, encoding="utf-8").read()
                except (OSError, UnicodeDecodeError):
                    continue
                meta = _frontmatter(text)
                if name.endswith((".yaml", ".yml")):     # a YAML library file keeps its label as a top-level line
                    found = re.search(r"(?m)^(?:library_)?setting:\s*([a-z]+)", text)
                    meta = {**meta, "library_setting": found.group(1) if found else None}
                tags = []
                for key in ("origin", "feeling", "use", "tags"):
                    value = meta.get(key) or []
                    tags += value if isinstance(value, list) else [value]
                rows.append({"path": os.path.relpath(path, root), "library": library, "title": _title(path, text),
                             "setting": label(meta),
                             "tags": [str(value) for value in tags if value], "tokens": _tokens(text[:20000]),
                             "sha256": hashlib.sha256(text.encode()).hexdigest()})
    return rows


def retrieve(root, query, limit=9, *, setting=None, exclude=(), libraries=None):
    """Library cards relevant to the query. With a setting, only cards labelled for it or for any setting are
    offered (bin/library_labels.py); unlabelled cards are left out. `exclude` removes paths (no repeats, Dec 10)."""
    wanted = _tokens(query)
    ranked = []
    # Keep the canonical files in the library inventory. Tasks receive these in scoped pieces.
    skip = set(exclude or ()) | {"kb/craft/techniques.yaml", "kb/craft/techniques.md", "kb/craft/to-try.md"}
    for row in index(root):
        if row["path"] in skip or (libraries and row["library"] not in libraries):
            continue
        if setting and row.get("setting") not in (setting, "any"):
            continue
        overlap = wanted & row["tokens"]
        tag_overlap = wanted & _tokens(" ".join(row["tags"]))
        relevance = len(overlap) * 10 + len(tag_overlap) * 5
        if not relevance:
            continue
        score = relevance
        if row["library"] == "story":
            score += 2
        ranked.append((score, row["path"], {**row, "matched": sorted(overlap | tag_overlap)[:8],
                                             "score": score, "confidence": "strong" if score >= 20 else "possible"}))
    ranked.sort(key=lambda item: (-item[0], item[1]))
    # Dec 10 (Grace): no more "one card from every library" seeding. It handed a finished modern script a guzhuang
    # card just to fill a library slot. Cards are offered by relevance only, from the shelf that fits.
    return [{key: row[key] for key in ("path", "library", "title", "tags", "setting", "matched", "score", "confidence", "sha256")}
            for _score, _path, row in ranked[:limit]]


def state(rows, setting=None):
    """Whether enough fitting cards were found to shape Studio's suggestions without forcing unrelated ones."""
    libraries = sorted({row.get("library") for row in rows or [] if row.get("library")})
    usable = len(rows or []) >= 3
    where = f" for a {setting} story" if setting else ""
    return {"status": "matched" if usable else "insufficient", "candidate_count": len(rows or []), "setting": setting,
            "libraries": libraries, "reason": None if usable else f"fewer than three relevant library cards fit{where}"}
