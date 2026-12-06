#!/usr/bin/env python3
"""History tests (2026-11-28): every change is logged twice, as a row at the top of docs/HISTORY.md and an entry at the
top of CHANGELOG.md (team/house-rules.md, "Every change gets logged"). Fails when CHANGELOG.md has an entry dated newer
than the newest HISTORY.md row, so a change logged in one but not the other is caught. Also checks that both are newest
first, that every HISTORY row has its six cells and a why, and that neither has an em dash.

    python3 tests/test_history.py            (from the pipeline folder)

Reads the two files only; writes nothing.
"""
import os, re, sys

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = []
QUIET = [False]
STAMP = re.compile(r"(\d{4}-\d\d-\d\d)(?:\D{0,40}?(\d\d:\d\d))?")


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    if QUIET[0]:
        return
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{str(detail)[:600]}]"))


def stamp(text):
    """'2026-11-28 00:58 ...', '2026-11-27, 21:05 (...)', '2026-11-26 about 22:25', '2026-11-27 · ...' -> (date, time or '')."""
    m = STAMP.match(text.strip())
    return (m.group(1), m.group(2) or "") if m else None


def newer(a, b):
    """a is newer than b: a later date, or the same date and both have times and a's is later."""
    return a[0] > b[0] or (a[0] == b[0] and a[1] and b[1] and a[1] > b[1])


def in_order(stamps):
    """Newest first: no stamp is newer than the last timed stamp of its date above it, nor of any later date."""
    last = None
    for i, s in enumerate(stamps):
        if last and newer(s, last):
            return False, (last, s, i)
        if last is None or s[0] != last[0] or s[1]:
            last = s
    return True, None


def changelog_stamps(text):
    out = []
    for l in text.split("\n"):
        if l.startswith("## "):
            s = stamp(l[3:])
            if s:
                out.append(s)
    return out


def history_rows(text):
    rows = []
    for l in text.split("\n"):
        if l.startswith("| 20"):
            cells = [c.strip() for c in l.strip().strip("|").split("|")]
            rows.append(cells)
    return rows


def main(changelog=None, history=None):
    cl = changelog if changelog is not None else open(os.path.join(SRC, "CHANGELOG.md"), encoding="utf-8").read()
    hi = history if history is not None else open(os.path.join(SRC, "docs", "HISTORY.md"), encoding="utf-8").read()
    cs = changelog_stamps(cl)
    rows = history_rows(hi)
    hs = [stamp(r[0]) for r in rows]
    check("CHANGELOG.md has dated entries", len(cs) > 0, len(cs))
    check("docs/HISTORY.md has rows", len(rows) > 0, len(rows))
    if not cs or not rows:
        return
    ok, why = in_order(cs)
    check("CHANGELOG.md entries are newest first", ok, why)
    ok, why = in_order(hs)
    check("HISTORY.md rows are newest first", ok, why)
    newest_cl = max(cs, key=lambda s: (s[0], s[1]))
    newest_hi = hs[0]
    check(f"no CHANGELOG entry is newer than the newest HISTORY row (CHANGELOG {' '.join(newest_cl).strip()}, HISTORY {' '.join(newest_hi).strip()})",
          not newer(newest_cl, newest_hi) and newest_cl[0] <= newest_hi[0], (newest_cl, newest_hi))
    check("the newest CHANGELOG entry is the first one", cs[0][0] == newest_cl[0], (cs[0], newest_cl))
    bad = [r[0] + " " + r[2][:40] for r in rows if len(r) != 6]
    check("every HISTORY row has six cells (when, area, what, why, files, backup)", not bad, bad[:5])
    bad = [r[0] + " " + r[2][:40] for r in rows if len(r) == 6 and not r[3]]
    check("every HISTORY row has a why ('reason not recorded' when none was given)", not bad, bad[:5])
    check("the HISTORY table header names the six columns",
          "| When | Area | What changed | Why | Files | Backup |" in hi)
    check("no em dash in HISTORY.md", "\u2014" not in hi)
    check("CHANGELOG.md points to docs/HISTORY.md at the top", "docs/HISTORY.md" in "\n".join(cl.split("\n")[:6]))
    rules = open(os.path.join(SRC, "team", "house-rules.md"), encoding="utf-8").read()
    check("team/house-rules.md has the 'Every change gets logged' rule", "## Every change gets logged" in rules
          and 'A change without a "why" is not done.' in rules)


def self_test():
    """The check itself: a CHANGELOG entry with no HISTORY row is caught."""
    hi = "| When | Area | What changed | Why | Files | Backup |\n|---|---|---|---|---|---|\n| 2026-11-28 00:58 | stills | x | y | f | none |\n"
    global RESULTS
    keep, RESULTS = RESULTS, []
    QUIET[0] = True
    main("# c\ndocs/HISTORY.md\n\n## 2026-11-28 01:30 later change\n- x\n\n## 2026-11-28 00:58 a\n", hi)
    caught = not all(RESULTS)
    RESULTS = []
    main("# c\ndocs/HISTORY.md\n\n## 2026-11-29 · next day\n- x\n", hi)
    caught_day = not all(RESULTS)
    RESULTS = []
    main("# c\ndocs/HISTORY.md\n\n## 2026-11-28 00:58 a\n", hi)
    clean = all(r for r in RESULTS[:5])
    RESULTS = keep
    QUIET[0] = False
    check("self test: a CHANGELOG entry later the same day with no HISTORY row fails", caught)
    check("self test: a CHANGELOG entry on a later day with no HISTORY row fails", caught_day)
    check("self test: matching newest stamps pass", clean)


if __name__ == "__main__":
    print("-- self test (made-up files)")
    self_test()
    print("-- the real CHANGELOG.md and docs/HISTORY.md")
    main()
    print(f"\n{sum(RESULTS)} passed, {len(RESULTS) - sum(RESULTS)} failed")
    sys.exit(0 if all(RESULTS) else 1)
