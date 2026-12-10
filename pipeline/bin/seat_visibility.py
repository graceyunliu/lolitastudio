#!/usr/bin/env python3
"""AGE-446: which seats the Team list shows.

A seat in team/roster.yaml with `hidden: true` is left out of the seat list Grace sees (the card file stays, and the seat can
still be called by name: hiding only changes the list). It comes back by itself as soon as something is wired to it. Wired means
a listening preset in team/presets.yaml names it. (Seats Grace "brings in" by name need no wiring; they work hidden.)

    python3 bin/seat_visibility.py        print the check: stale flags, and shown seats that were never called
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEAM = os.path.join(os.path.dirname(HERE), "team")


def _yaml(path, default):
    import yaml
    try:
        with open(path, encoding="utf-8") as fh:
            return yaml.safe_load(fh) or default
    except (OSError, ValueError):
        return default


def wired(presets):
    """Seat ids some listening preset names."""
    out = set()
    for members in (presets or {}).values():
        if isinstance(members, list):
            out.update(m for m in members if isinstance(m, str))
    return out


def is_hidden(seat, presets):
    return bool(seat.get("hidden")) and seat.get("id") not in wired(presets) and not seat.get("chair")


def visible(roster, presets):
    return [s for s in roster if not is_hidden(s, presets)]


def called_ids(usage_path):
    out = set()
    try:
        for line in open(usage_path, encoding="utf-8"):
            try:
                seat = json.loads(line).get("seat")
            except ValueError:
                continue
            if seat:
                out.add(seat)
    except OSError:
        pass
    return out


def check(roster, presets, called):
    """-> {"hidden_but_wired": [ids whose hidden flag is stale], "shown_never_called": [ids shown but never called and not wired]}"""
    w = wired(presets)
    stale = [s["id"] for s in roster if s.get("hidden") and s["id"] in w]
    idle = [s["id"] for s in roster if not is_hidden(s, presets) and not s.get("chair") and s["id"] not in called and s["id"] not in w]
    return {"hidden_but_wired": stale, "shown_never_called": idle}


def main():
    roster = [x for x in (_yaml(os.path.join(TEAM, "roster.yaml"), {}).get("seats") or []) if isinstance(x, dict) and x.get("id")]
    presets = _yaml(os.path.join(TEAM, "presets.yaml"), {}).get("presets") or {}
    r = check(roster, presets, called_ids(os.path.join(TEAM, "usage.jsonl")))
    print("hidden:", [s["id"] for s in roster if is_hidden(s, presets)])
    print("hidden flag stale (wired to a preset, so shown):", r["hidden_but_wired"] or "none")
    print("shown but never called and in no preset:", r["shown_never_called"] or "none")
    return 1 if r["hidden_but_wired"] or r["shown_never_called"] else 0


if __name__ == "__main__":
    sys.exit(main())
