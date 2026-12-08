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
STOP = {"the", "and", "with", "from", "this", "that", "video", "project", "story", "about", "into", "for", "a", "an", "of", "to", "in"}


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
                tags = []
                for key in ("origin", "feeling", "use", "tags"):
                    value = meta.get(key) or []
                    tags += value if isinstance(value, list) else [value]
                rows.append({"path": os.path.relpath(path, root), "library": library, "title": _title(path, text),
                             "tags": [str(value) for value in tags if value], "tokens": _tokens(text[:20000]),
                             "sha256": hashlib.sha256(text.encode()).hexdigest()})
    return rows


def retrieve(root, query, limit=9):
    wanted = _tokens(query)
    ranked = []
    for row in index(root):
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
    # Seed the result with several libraries, then fill by relevance. This keeps
    # sparse one-line ideas from collapsing into one giant visual library.
    chosen, used = [], set()
    for library in LIBRARIES:
        match = next((row for _score, _path, row in ranked if row["library"] == library), None)
        if match and match["path"] not in used:
            chosen.append(match); used.add(match["path"])
    for _score, _path, row in ranked:
        if len(chosen) >= limit:
            break
        if row["path"] not in used:
            chosen.append(row); used.add(row["path"])
    return [{key: row[key] for key in ("path", "library", "title", "tags", "matched", "score", "confidence", "sha256")}
            for row in chosen[:limit]]


def state(rows):
    """Whether retrieval is broad enough to shape story options without forcing irrelevant references."""
    libraries = sorted({row.get("library") for row in rows or [] if row.get("library")})
    usable = len(rows or []) >= 3 and len(libraries) >= 2
    return {"status": "matched" if usable else "insufficient", "candidate_count": len(rows or []),
            "libraries": libraries, "reason": None if usable else "fewer than three relevant items across two libraries"}
