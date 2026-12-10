#!/usr/bin/env python3
"""The technique deck: kb/craft/techniques.yaml (one card per move, camera and edit together).

    python3 tools/techniques.py            check the deck, then write kb/craft/techniques.md
    python3 tools/techniques.py find 甩镜   which card a name or alias belongs to
    python3 tools/techniques.py plan       the cards for the plan gate (where: prompt or both)
    python3 tools/techniques.py edit       the cards for the edit gate (where: edit or both)
    python3 tools/techniques.py phase 击中  the cards for a fight phase
    python3 tools/techniques.py anchor hero the cards for a camera anchor

The check fails on a duplicate id, a name or alias used by two cards, or a bad field value,
so a new post's moves are added to an existing card instead of becoming a second copy.
"""
import json
import os, re, sys
from zoneinfo import ZoneInfo
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
KB = os.path.join(os.path.dirname(os.path.dirname(HERE)), "kb", "craft")
DECK = os.path.join(KB, "techniques.yaml")
PAGE = os.path.join(KB, "techniques.md")
KINDS = {"camera", "shot", "effect", "transition", "edit", "sound"}
WHERE = {"prompt", "edit", "both"}
STATUS = {"untested", "planned", "tried", "proven"}
FORMAT_V = {"yes", "maybe", "no"}
KIND_TITLE = [("camera", "Camera moves"), ("shot", "Angle, focus and framing"), ("effect", "Effects"),
              ("transition", "Transitions"), ("edit", "Edit moves"), ("sound", "Sound moves")]


SOURCE_KEYS = set()
NY = ZoneInfo("America/New_York")
WEIGHTS = {"research": 3, "kb": 3, "grace": 2, "team": 1, "retention": 1}
SEEDS = {"prefer": .6, "allow": .2, "avoid": -.6}
SEEDED_LABELS = {"prefer": "prefer", "allow": "lean yes", "avoid": "avoid", None: "unsure"}
ANCHORS = {"hero", "receiver", "pair_center", "contact_point", "weapon_path", "environment", "subject"}
PHASES = {"定场", "起势", "攻", "挡", "击中", "亮相", "收势"}


def style_score(deck, style, card):
    leans = (deck.get("style_leans") or {}).get(style) or {}
    initial = next((key for key in SEEDS if card["id"] in (leans.get(key) or [])), None)
    evidence = [row for row in card.get("evidence") or [] if row.get("style") == style
                and row.get("by") in WEIGHTS and type(row.get("value")) in (int, float) and -1 <= row["value"] <= 1]
    retention_films = {}
    for row in evidence:
        if row["by"] == "retention" and row.get("film"):
            retention_films.setdefault(row["value"], set()).add(row["film"])
    evidence = [row for row in evidence if row["by"] != "retention"
                or len(retention_films.get(row["value"], ())) >= 3]
    reasons = [{"note": str(row.get("note") or ""), "film": row.get("film"), "date": row.get("date"),
                "by": row["by"]} for row in evidence]
    if initial:
        reasons.insert(0, {"note": f"Starting style guidance: {SEEDED_LABELS[initial]}.", "by": "research"})
    if not evidence:
        return SEEDED_LABELS[initial], reasons
    total = sum(row["value"] * WEIGHTS[row["by"]] for row in evidence) + (3 * SEEDS[initial] if initial else 0)
    weight = sum(WEIGHTS[row["by"]] for row in evidence) + (3 if initial else 0)
    score = round(total / weight, 6)
    label = "prefer" if score >= .4 else "lean yes" if score >= .1 else "unsure" if score > -.1 else "lean no" if score >= -.4 else "avoid"
    return label, reasons


def bare(alias):
    """'c100 #12 快速甩摇' -> '快速甩摇'; 'dir8 Hitchcock dolly zoom' -> 'hitchcock dolly zoom'.
    Only a known source key is stripped, so 'wind transition' stays 'wind transition'."""
    a = alias.strip()
    first = a.split(" ", 1)[0]
    if first in SOURCE_KEYS and " " in a:
        a = a.split(" ", 1)[1]
        if a.startswith("#"):
            a = a.split(" ", 1)[1] if " " in a else a
    return a.strip().lower()


def load():
    with open(DECK, encoding="utf-8") as file:
        d = yaml.safe_load(file)
    by_card = {c["id"]: c for c in d["cards"]}
    evidence_path = os.path.join(KB, "technique-feedback.jsonl")
    if os.path.isfile(evidence_path):
        with open(evidence_path, encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    row = json.loads(line)
                    if row.get("card") in by_card:
                        by_card[row["card"]].setdefault("evidence", []).append(row)
    for c in d["cards"]:  # YAML reads yes/no as booleans
        if c.get("formats"):
            c["formats"] = {k: ("yes" if v is True else "no" if v is False else v) for k, v in c["formats"].items()}
    return d


def check(d):
    errs, ids, names = [], set(), {}
    src = set((d.get("sources") or {}).keys())
    SOURCE_KEYS.update(src)
    for c in d["cards"]:
        if c.get("anchor") and c["anchor"] not in ANCHORS:
            errs.append(f"{c.get('id')}: unknown anchor {c['anchor']}")
        for phase in c.get("phases") or []:
            if phase not in PHASES:
                errs.append(f"{c.get('id')}: unknown phase {phase}")
        for row in c.get("evidence") or []:
            if (row.get("style") not in (d.get("style_leans") or {}) or row.get("by") not in WEIGHTS or
                    type(row.get("value")) not in (int, float) or not -1 <= row["value"] <= 1):
                errs.append(f"{c.get('id')}: invalid evidence")
        for f in c.get("repairs") or []:
            if f not in (d.get("flaws") or {}):
                errs.append(f"{c.get('id')}: unknown flaw {f}")
    for st, v in (d.get("style_leans") or {}).items():
        for s_ in v.get("sources") or []:
            if s_ not in src:
                errs.append(f"style lean {st}: unknown source {s_}")
        for i in (v.get("prefer") or []) + (v.get("allow") or []) + (v.get("avoid") or []):
            if i not in {c.get("id") for c in d["cards"]}:
                errs.append(f"style lean {st}: unknown card {i}")
    for c in d["cards"]:
        i = c.get("id")
        if not i or i in ids:
            errs.append(f"duplicate or missing id: {i}")
        ids.add(i)
        for f in ("zh", "en", "kind", "where", "use"):
            if not c.get(f):
                errs.append(f"{i}: missing {f}")
        if c.get("kind") not in KINDS:
            errs.append(f"{i}: kind {c.get('kind')}")
        if c.get("where") not in WHERE:
            errs.append(f"{i}: where {c.get('where')}")
        for k, v in (c.get("styles") or {}).items():
            if v not in STATUS:
                errs.append(f"{i}: style {k} {v}")
        for k, v in (c.get("formats") or {}).items():
            if v not in FORMAT_V:
                errs.append(f"{i}: format {k} {v}")
        for s in c.get("sources") or []:
            if s not in src:
                errs.append(f"{i}: unknown source {s}")
        for n in [c.get("zh", ""), c.get("en", "")] + [bare(a) for a in c.get("aliases") or []]:
            n = n.strip().lower()
            if not n:
                continue
            if n in names and names[n] != i:
                errs.append(f"name '{n}' is on two cards: {names[n]} and {i}")
            names.setdefault(n, i)
    return errs, names


def render(d):
    cards = d["cards"]
    L = ["---", "library_setting: any", "---", "",          # the library label survives regeneration (else Studio sees an unlabelled card)
         "# Technique deck (generated from techniques.yaml; edit the YAML, not this page)", "",
         f"{len(cards)} cards, camera and edit moves in one deck (Grace, Nov 29 2026). Deduped from the six lists that were in `camera-moves.md`, plus `editing.md` and the montage tool. "
         "`where` says if a move is written into the shot (prompt), done after (edit) or both. Styles not listed are untested. "
         "Run `python3 pipeline/tools/techniques.py` after any change: it refuses a second card for a name that already exists.", "",
         "## Index", "", "| Card | Kind | Where | Feeling | Tried or proven in |", "|---|---|---|---|---|"]
    for c in cards:
        st = ", ".join(f"{k} {v}" for k, v in (c.get("styles") or {}).items() if v in ("tried", "proven", "planned")) or ""
        L.append(f"| {c['zh']} {c['en']} | {c['kind']} | {c['where']} | {', '.join(c.get('feeling') or [])} | {st} |")
    for kind, title in KIND_TITLE:
        sub = [c for c in cards if c["kind"] == kind]
        if not sub:
            continue
        L += ["", f"## {title}"]
        for c in sub:
            start = len(L) + 2
            L += ["", f"### {c['zh']} {c['en']}", f"`{c['id']}` · {c['kind']} · where: {c['where']}" + (f" · risk: {c['risk']}" if c.get("risk") else "")]
            if c.get("aliases"):
                L.append("Also listed as: " + " · ".join(c["aliases"]))
            if c.get("feeling"):
                L.append("Feeling: " + ", ".join(c["feeling"]))
            L.append("Use: " + c["use"])
            if c.get("needs"):
                L.append("Needs: " + c["needs"])
            for p in c.get("prompts") or []:
                L.append(f"> {p}")
            if c.get("edit"):
                L.append("Edit: " + c["edit"])
            if c.get("anchor"):
                L.append("Camera anchor: " + c["anchor"])
            if c.get("phases"):
                L.append("Fight phases: " + ", ".join(c["phases"]))
            for style in sorted({row["style"] for row in c.get("evidence") or []}):
                label, reasons = style_score(d, style, c)
                L.append(f"Learned for {style}: {label}.")
                for reason in reasons:
                    origin = " · ".join(str(reason[k]) for k in ("date", "film", "by") if reason.get(k))
                    L.append(f"- {origin}: {reason['note']}")
            if c.get("formats"):
                L.append("Formats: " + ", ".join(f"{k} {v}" for k, v in c["formats"].items()))
            if c.get("styles"):
                L.append("Styles: " + ", ".join(f"{k} {v}" for k, v in c["styles"].items()))
            if c.get("repairs"):
                L.append("Repairs: " + ", ".join(c["repairs"]))
            for t in c.get("tested") or []:
                L.append("Tested: " + t)
            if c.get("notes"):
                L.append("Note: " + c["notes"])
            L.append("Sources: " + ", ".join(c.get("sources") or []))
            for k in range(start, len(L) - 1):  # markdown line breaks inside a card
                if not L[k].startswith(">") and not L[k + 1].startswith(">"):
                    L[k] += "  "
                elif L[k + 1].startswith(">") and not L[k].startswith(">"):
                    L[k] += "\n"
                elif L[k].startswith(">") and not L[k + 1].startswith(">"):
                    L[k] += "\n"
    leans = d.get("style_leans") or {}
    if leans:
        L += ["", "## Style leans (seeded from research and the kb; updated after each film)", "", "| Style | Prefer | Allow | Avoid |", "|---|---|---|---|"]
        for k, v in leans.items():
            L.append(f"| {k} ({v.get('status', '')}) | {', '.join(v.get('prefer') or [])} | {', '.join(v.get('allow') or [])} | {', '.join(v.get('avoid') or [])} |")
        for k, v in leans.items():
            L += ["", f"**{k}.** {v.get('rules', '')}  ", f"Evidence: {v.get('evidence', '')}"]
    films = {}
    for c in cards:
        for row in c.get("evidence") or []:
            if row.get("render") and row.get("batch"):
                films.setdefault(row["batch"], []).append((c, row))
    if films:
        L += ["", "## Film verdicts", ""]
        for votes in sorted(films.values(), key=lambda rows: rows[0][1]["date"], reverse=True):
            _, vote = votes[0]
            moves = ", ".join(f'{c["zh"]} {c["en"]} ({ {-1:"disliked",0:"okay",1:"liked"}[row["value"]]})'
                              for c, row in votes)
            L.append(f'- {vote["date"]} · {vote["film"]} · {vote["style"]} · {moves}')
    fl = d.get("flaws") or {}
    if fl:
        L += ["", "## Generation flaws and the moves that repair them", "", "Order: trim first, then hide, then bridge.", "", "| Flaw | What it looks like | Repair moves |", "|---|---|---|"]
        for k, v in fl.items():
            ms = [f"{c['zh']} {c['en']}" for c in cards if k in (c.get("repairs") or [])]
            L.append(f"| {k} | {v} | {', '.join(ms)} |")
    L += ["", "## Sources", ""] + [f"- `{k}`: {v}" for k, v in (d.get("sources") or {}).items()]
    return "\n".join(L) + "\n"


def main():
    d = load()
    errs, names = check(d)
    if errs:
        sys.exit("deck has problems:\n  " + "\n  ".join(errs))
    a = sys.argv[1:]
    if a and a[0] in ("phase", "anchor"):
        key = " ".join(a[1:]).strip()
        valid = PHASES if a[0] == "phase" else ANCHORS
        if key not in valid:
            sys.exit(f"Choose {a[0]}: " + ", ".join(sorted(valid)))
        for c in d["cards"]:
            matches = key in (c.get("phases") or []) if a[0] == "phase" else c.get("anchor") == key
            if matches:
                print(f"{c['id']:20s} {c['zh']} {c['en']}")
        return
    if a and a[0] == "repair":
        f = " ".join(a[1:]).strip()
        for c in d["cards"]:
            if f in (c.get("repairs") or []):
                print(f"{c['id']:20s} {c['zh']} {c['en']}")
        return
    if a and a[0] == "find":
        q = " ".join(a[1:]).strip().lower()
        hits = sorted({i for n, i in names.items() if q in n})
        print("\n".join(hits) or "no card; add it as a new card or an alias")
        return
    if a and a[0] in ("plan", "edit"):
        want = {"plan": ("prompt", "both"), "edit": ("edit", "both")}[a[0]]
        for c in d["cards"]:
            if c["where"] in want:
                print(f"{c['id']:20s} {c['zh']} {c['en']} ({', '.join(c.get('feeling') or [])})")
        return
    open(PAGE, "w", encoding="utf-8").write(render(d))
    print(f"ok: {len(d['cards'])} cards, {len(names)} names; wrote {PAGE}")


if __name__ == "__main__":
    main()
