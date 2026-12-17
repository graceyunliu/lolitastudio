"""Resolve reusable character lines by the shot's structured cast."""
import pickle
from pathlib import Path

import yaml


_CACHE = {}


def load(directory):
    # Dec 16: one page load read and parsed this file 57 times (half the time left in the page state). The parse is kept
    # per file while its size and modified time stand; every caller still gets its own fresh copy.
    path = Path(directory) / "bibles" / "characters.yaml"
    try:
        stat = path.stat()
    except FileNotFoundError:
        return {}
    key, stamp = str(path), (stat.st_mtime_ns, stat.st_size)
    held = _CACHE.get(key)
    if held and held[0] == stamp:
        return pickle.loads(held[1])
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    if not isinstance(data, dict):
        raise ValueError("bibles/characters.yaml must contain a mapping.")
    _CACHE[key] = (stamp, pickle.dumps(data))
    return data


def shot_cast(shot):
    cast = shot.get("characters")
    if isinstance(cast, list):
        return list(dict.fromkeys(name for name in cast if isinstance(name, str) and name))
    blocking = shot.get("blocking")
    return list(blocking) if isinstance(blocking, dict) else []


def context(directory, shot, chinese, approved_masters=None):
    data = load(directory)
    bibles = data.get("characters") or {}
    if not isinstance(bibles, dict):
        raise ValueError("The characters section in the bible must contain a mapping.")
    aliases = {alias: character for character, card in bibles.items() if isinstance(card, dict)
               for alias in card.get("aliases") or [] if isinstance(alias, str)}
    lang = "zh" if chinese else "en"
    opposite = "en" if chinese else "zh"
    state = shot.get("character_states") or {}
    state = state if isinstance(state, dict) else {}
    used = set()
    result, missing = [], []
    for cast_id in shot_cast(shot):
        character = aliases.get(cast_id, cast_id)
        if character in used:
            continue
        used.add(character)
        card = bibles.get(character)
        if not isinstance(card, dict):
            missing.append(cast_id)
            continue
        lines = card.get("prompt") or {}
        line = (lines.get(lang) or lines.get(opposite)) if isinstance(lines, dict) else None
        if not isinstance(line, str) or not line.strip():
            missing.append(cast_id)
            continue
        override = state.get(cast_id, state.get(character))
        if isinstance(override, dict):
            override = override.get(lang) or override.get(opposite)
        original = line.strip()
        if isinstance(override, str) and override.strip():
            # Shot-specific state replaces the default state detail, not the costume or face anchor.
            line = f"{original.rstrip('。.; ')}. {override.strip()}"
        else:
            detail = (card.get("state") or {})
            state_line = (detail.get(lang) or detail.get(opposite)) if isinstance(detail, dict) else None
            line = f"{original.rstrip('。.; ')}. {state_line.strip()}" if isinstance(state_line, str) and state_line.strip() else original
        approved = card.get("approved") is True
        if approved_masters is not None:
            approved = approved and card.get("master") in approved_masters
        result.append({"character": character, "line": line, "approved": approved})
    return {"lines": result, "missing": missing if data else [], "insert": data.get("use_in_video_prompt") is True}


def absent(directory, shots):
    data = load(directory)
    cards = data.get("characters") or {}
    if not isinstance(cards, dict):
        raise ValueError("The characters section in the bible must contain a mapping.")
    aliases = {alias for card in cards.values() if isinstance(card, dict) for alias in card.get("aliases") or []}
    visible = {char for shot in shots if shot.get("status") != "cut" for char in shot_cast(shot)}
    return sorted(visible - set(cards) - aliases)
