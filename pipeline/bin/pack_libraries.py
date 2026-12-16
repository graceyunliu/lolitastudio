"""Turn canonical craft libraries into small, inspectable task inputs."""
import os
import json
import re
from pathlib import Path

import yaml

from studio_files import write_text

DECK = "kb/craft/techniques.yaml"
FIGHT_LIBRARY = "kb/craft/sources/fight-refs/fight-prompts-library.md"
FIGHT_RULES = "pipeline/rules/fight-prompt-sections.yaml"
TRY = "kb/craft/to-try.md"
CONCEPTS = "kb/story/concepts/"
EMOTIONS = "kb/story/emotions.md"
SELECTIVE = {DECK, FIGHT_LIBRARY, TRY, CONCEPTS, EMOTIONS}
# AGE-448: entries whose Trigger is a writing task (叠词, scenery as feeling) load for the packs that write words.
WRITING_PACKS = {"release", "script_development"}
SHOT_FIELDS = ("camera", "camera_move", "camera_setup", "framing", "kind", "anchor", "camera_anchor",
               "phase", "fight_phase", "subject_action", "motion_prompt", "beat", "notes", "moves",
               "techniques", "creative_pass", "title", "action", "beats", "why_saved")


def _words(value):
    if isinstance(value, dict):
        return " ".join(_words(v) for k, v in value.items() if k != "provenance")
    if isinstance(value, (tuple, list)):
        return " ".join(map(_words, value))
    return "" if value is None else str(value)


def _match(text, phrase):
    phrase = phrase.strip().casefold()
    word = re.escape(phrase)
    if re.fullmatch(r"[a-z0-9_-]+", phrase):
        word = re.sub(r"\\-|_", "[ _-]", word)
    if not word:
        return False
    if phrase.isascii():
        word = r"(?<!\w)" + word + r"(?!\w)"
    return bool(re.search(word, text.casefold()))


def _aliases(card):
    return [str(card.get(key) or "") for key in ("id", "en", "zh")] + [
        re.sub(r"^.*?#\d+\s+|^[^\s]+:\s*|^(?:vocab|weiya)\s+", "", a)
        for a in card.get("aliases") or [] if isinstance(a, str)
    ]


def _shot_scope(directory, group_id, shot_id):
    import task_pack

    if not group_id:
        return [shot for shot in task_pack._shots(directory)
                if not shot_id or str(shot.get("id")) == str(shot_id)], {}
    group = next((g for g in task_pack._groups(directory) if str(g.get("id")) == str(group_id)), {})
    return task_pack.group_shots(directory, group), group


def _context(directory, group_id, shot_id, inputs):
    shots, group = _shot_scope(directory, group_id, shot_id)
    rows = [*shots, group, inputs or {}]
    words = " ".join(_words(row.get(key)) for row in rows for key in SHOT_FIELDS)
    words += " " + _words((inputs or {}).get("role_decisions"))
    if not group_id and not shot_id:
        for source in ("source/idea.md", "source/story.md", "structure/story.md"):
            path = Path(directory) / source
            if path.is_file():
                words += " " + path.read_text(encoding="utf-8")
    beat_map = Path(directory) / "structure/beat-map.md"
    if beat_map.is_file():
        beat_text = beat_map.read_text(encoding="utf-8")
        ids = [str(row["id"]) for row in [*shots, group] if row.get("id")]
        words += " " + (beat_text if not (group_id or shot_id) else " ".join(
            line for line in beat_text.splitlines() if any(_match(line, sid) for sid in ids)))
    return shots, words


def _card_reasons(card, shots, words, requested, modules, pack_name):
    cid = card["id"]
    if cid in requested:
        return ["requested by id"]
    if any(_match(words, alias) for alias in _aliases(card)):
        return ["named move in shot, beat or task direction"]
    if card.get("where") == "edit" and pack_name != "edit_planning":
        return []
    reasons = []
    for shot in shots:
        phase = shot.get("fight_phase") or shot.get("phase")
        anchor = shot.get("camera_anchor") or shot.get("anchor")
        kind = shot.get("kind")
        if "fight" in modules and phase and phase in (card.get("phases") or []):
            reasons.append(f"fight phase {phase}")
        if anchor and anchor == card.get("anchor"):
            reasons.append(f"camera anchor {anchor}")
        if kind and kind == card.get("kind"):
            reasons.append(f"shot kind {kind}")
    if "fight" in modules:
        reasons.extend(f"beat-map phase {phase}" for phase in card.get("phases") or [] if _match(words, phase))
    card_modules = card.get("modules") or []
    reasons.extend(f"project module {mod}" for mod in sorted(set(card_modules) & modules))
    return list(dict.fromkeys(reasons))


def emotion_entries(text):
    """-> (preamble, [(heading, body, terms, writing)]) for kb/story/emotions.md, split on `## `. Terms are the heading's
    Chinese words (a one-character heading such as 雪 or 痴 counts too) and the Chinese words of its Trigger line."""
    parts = re.split(r"(?m)^(?=## )", text)
    out = []
    for body in parts[1:]:
        heading = body.splitlines()[0][3:].strip()
        trigger = re.search(r"\*\*Trigger:\*\*(.*)", body)
        trig = trigger.group(1) if trigger else ""
        terms = re.findall(r"[\u3400-\u9fff]{2,}", heading) + re.findall(r"[\u3400-\u9fff]{2,}", trig)
        bare = re.fullmatch(r"([\u3400-\u9fff])", heading)
        if bare:
            terms.insert(0, bare.group(1))
        out.append((heading, body.rstrip() + "\n", list(dict.fromkeys(terms)), trig.strip().lower().startswith("writing")))
    return parts[0], out


def _sections(text):
    headings = list(re.finditer(r"^#{1,2} .+$", text, re.M))
    for i, heading in enumerate(headings):
        number = re.match(r"## (\d+)\.", heading[0])
        if number:
            end = headings[i + 1].start() if i + 1 < len(headings) else len(text)
            yield int(number[1]), text[heading.start():end].strip()


def materialize(pack, directory, root, scope, inputs, task_dir, modules):
    import task_pack

    selected = {row["source"] for row in pack["sources"] if row.get("by_need")}
    if not selected:
        return pack
    unknown = selected - SELECTIVE - {FIGHT_RULES}
    if unknown:
        raise ValueError("Unknown selective library: " + ", ".join(sorted(unknown)))
    shots, words = _context(directory, scope.get("group"), scope.get("shot"), inputs)
    requested = (inputs or {}).get("move_card_ids") or []
    if not isinstance(requested, list) or any(not isinstance(cid, str) for cid in requested):
        raise ValueError("move_card_ids must be a list of move IDs")
    reads = list(pack.get("read_sources", [row["path"] for row in pack["sources"]]))
    hidden = {row["path"] for row in pack["sources"] if row.get("by_need")}
    reads = [path for path in reads if path not in hidden]
    scoped = list(pack.get("scoped_files") or [])
    record = {"moves": [], "fight_sections": [], "to_try_rows": [], "concepts": [], "emotions": []}

    def add(source, name, content, required=True):
        output = Path(task_dir) / "inputs" / name
        output.parent.mkdir(parents=True, exist_ok=True)
        write_text(output, content)
        path = os.path.relpath(output, root)
        row = {"source": source, "path": path, "sha256": task_pack._sha_file(output), "replaces": source}
        if required:
            reads.append(path)
            scoped.append(row)
        return row

    if DECK in selected:
        cards = yaml.safe_load((Path(root) / DECK).read_text(encoding="utf-8"))["cards"]
        known = {card["id"] for card in cards}
        if set(requested) - known:
            raise ValueError("Unknown move card IDs: " + ", ".join(sorted(set(requested) - known)))
        catalog = {}
        index = ["# Move index", "", "For a move you need, open just move-cards/<id>.yaml beside this index. Only selected cards are required.", ""]
        for card in cards:
            cid = card["id"]
            if not re.fullmatch(r"[a-z0-9_-]+", cid):
                raise ValueError(f"Invalid move card ID: {cid}")
            index.append(" · ".join((cid, " / ".join(filter(None, (card.get("en"), card.get("zh")))),
                                    " ".join(str(card.get("use") or "").split()))))
            why = _card_reasons(card, shots, words, requested, modules, pack["name"])
            row = add(DECK, f"move-cards/{cid}.yaml", task_pack._dump(card), required=bool(why))
            catalog[cid] = {"path": row["path"], "sha256": row["sha256"]}
            if why:
                record["moves"].append({"id": cid, "why": why})
        add(DECK, "moves-index.md", "\n".join(index) + "\n")
        record["move_catalog"] = add(DECK, "move-catalog.json", json.dumps(catalog, ensure_ascii=False), required=False)

    if FIGHT_LIBRARY in selected:
        rules = yaml.safe_load((Path(root) / FIGHT_RULES).read_text(encoding="utf-8"))
        sections = dict(_sections((Path(root) / FIGHT_LIBRARY).read_text(encoding="utf-8")))
        for number, triggers in rules.items():
            if number not in sections:
                raise ValueError(f"Missing fight prompt example {number}")
            why = [trigger for trigger in triggers if _match(words, trigger)]
            if why:
                add(FIGHT_LIBRARY, f"fight-example-{number}.md", sections[number] + "\n")
                record["fight_sections"].append({"section": number, "why": why})

    if CONCEPTS in selected:
        import knowledge_retrieval
        for row in pack["sources"]:
            if row["source"] != CONCEPTS or row["path"].endswith("/README.md"):
                continue
            path = Path(root) / row["path"]
            content = path.read_text(encoding="utf-8")
            meta = knowledge_retrieval._frontmatter(content)
            title = knowledge_retrieval._title(str(path), content)
            chinese = re.findall(r"[\u3400-\u9fff]{2,}", title)
            mechanisms = meta.get("mechanisms") or []
            if isinstance(mechanisms, str):
                mechanisms = [mechanisms]
            terms = [meta.get("id") or path.stem, *chinese, *re.findall(r"\(([^()]+)\)", title), *mechanisms]
            why = [term for term in terms if isinstance(term, str) and _match(words, term)]
            if why:
                reads.append(row["path"])
                record["concepts"].append({"path": row["path"], "why": why})

    if EMOTIONS in selected:
        _preamble, entries = emotion_entries((Path(root) / EMOTIONS).read_text(encoding="utf-8"))
        feel = words + " " + " ".join(_words(shot.get(key)) for shot in shots for key in ("emotion", "set"))
        index = ["# 情感词库 index", "", "Only the entries this task's beats, shots or lines call up are given beside this index. "
                 "If a beat needs another one, name it in your answer; do not guess its content.", ""]
        for number, (heading, body, terms, writing) in enumerate(entries, 1):
            why = [term for term in terms if _match(feel, term)]
            if writing and pack["name"] in WRITING_PACKS:
                why.append(f"writing task ({pack['name']})")
            index.append(f"- {heading}" + (" (given)" if why else ""))
            if why:
                add(EMOTIONS, f"emotions/{number:02d}.md", body)
                record["emotions"].append({"entry": heading, "why": why})
        add(EMOTIONS, "emotions-index.md", "\n".join(index) + "\n")

    if TRY in selected:
        original = (Path(root) / TRY).read_text(encoding="utf-8")
        current = original.split("\n## Done", 1)[0]
        keep = [line for line in current.splitlines() if re.match(r"^\|\s*\d+\s*\|", line)]
        chosen = []
        for line in keep:
            cells = [cell.strip() for cell in line.split("|")[1:-1]]
            terms = re.findall(r"[a-zA-Z][a-zA-Z_-]{4,}|[\u3400-\u9fff]{2,}", cells[1].split(" (")[0])
            names = re.findall(r"`techniques\.yaml`\s+([a-z_]+)", line)
            matched = [term for term in [*names, *terms] if _match(words, term)]
            if matched:
                chosen.append(line)
                record["to_try_rows"].append({"row": int(cells[0]), "why": matched})
        if chosen:
            add(TRY, "to-try.md", "Untested candidates relevant to this task.\n\n"
                "| # | Technique | Solves | Cost | Try it on | Details in |\n"
                "|---|---|---|---|---|---|\n" + "\n".join(chosen) + "\n")
    return dict(pack, scoped_files=scoped, read_sources=list(dict.fromkeys(reads)), library_selection=record)
