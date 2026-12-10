#!/usr/bin/env python3
"""How often the stills check and Grace agree, from records Studio already keeps (AGE-431, first piece).

AGE-431 asks for the checker to be run on shots Grace has already rated, with the agreement printed. This tool does the
half that needs no new model run: it reads what the check already said and what Grace already decided.

  the check's verdicts   structure/stills-check*.md, rows "| S03 | start gpt2 | ... | KEEP |"; for a still checked more
                         than once, the newest check file wins
  Grace's decisions      takes.csv, type still: keeper yes (approved), no (rejected), candidate (never decided).
                         A candidate of a shot where she approved a different still is counted as "passed over".

It prints, per project and in total:
  - of the stills Grace approved, how many the check had called KEEP
  - of the stills Grace rejected, how many the check had called FIX or REDO
  - what happened to the check's KEEPs
and it lists every disagreement by file name, because those are the cases to calibrate the checker on:
  check too lenient   the check said KEEP and Grace rejected it
  check too strict    the check said FIX or REDO and Grace approved it

Three limits, printed with the numbers. Grace usually saw the verdict before she decided, and some approvals were the
one-click "approve what the check kept", so agreement is flattered. "Passed over" is not a rejection: she may simply
have liked another candidate more. And agreement is not correctness: on the first 罗真与杨也 film the check and Grace
agreed on stills that later showed seven continuity faults. The second half of AGE-431, running the checker fresh on
stills it has not seen with Grace's verdict hidden, is what measures the checker itself.

Read-only. Usage: python3 pipeline/tools/judge_agreement.py [project ...]   (no names: every project that has both files)
"""
import csv
import os
import re
import sys

PIPE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROW = re.compile(r"^\|\s*([A-Z]+\d+(?:-\d+)?[a-z]?)\s*\|\s*([^|]*?)\s*\|.*\|\s*\**\s*(KEEP|FIX|REDO)\s*\**\s*\|$")
ORDER = re.compile(r"stills-check-(\d{4}-\d{2}-\d{2})(?:-(\d+))?\.md$")


def _order(name):
    m = ORDER.search(name)
    return (m.group(1), int(m.group(2) or 1)) if m else ("", 0)


def still_name(shot, cell):
    """'S2-07a' + 'start c6 fix c1' -> 'S2-07a_start_c6_fix_c1.png'; None when the cell names no version."""
    words = re.findall(r"[a-z]+\d*", cell.lower())
    if not words or words[0] not in ("start", "end") or len(words) < 2:
        return None
    return f"{shot}_{'_'.join(words)}.png"


def check_verdicts(directory):
    """{still file: (verdict, check file)}; a later check of the same still replaces an earlier one."""
    sd = os.path.join(directory, "structure")
    out = {}
    names = sorted((f for f in os.listdir(sd) if ORDER.search(f)), key=_order) if os.path.isdir(sd) else []
    for name in names:
        with open(os.path.join(sd, name), encoding="utf-8") as fh:
            for line in fh:
                m = ROW.match(line.strip())
                if m:
                    still = still_name(m.group(1), m.group(2))
                    if still:
                        out[still] = (m.group(3), name)
    return out


def decisions(directory):
    """{still file: 'approved' | 'rejected' | 'passed over' | 'undecided'} from takes.csv."""
    path = os.path.join(directory, "takes.csv")
    if not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8", newline="") as fh:
        rows = [r for r in csv.DictReader(fh) if (r.get("type") or "").strip() == "still" and (r.get("file") or "").strip()]
    approved_shots = {r["shot"] for r in rows if (r.get("keeper") or "").strip().lower() == "yes"}
    out = {}
    for r in rows:                                   # a still can be logged twice (candidate, then decided): the last row wins
        keeper = (r.get("keeper") or "").strip().lower()
        out[os.path.basename(r["file"].strip())] = ("approved" if keeper == "yes" else "rejected" if keeper == "no"
                                                     else "passed over" if r["shot"] in approved_shots else "undecided")
    return out


def agreement(directory):
    """-> {table: {(verdict, decision): n}, lenient: [files], strict: [files], unchecked: n, approved, rejected}"""
    verdicts, decided = check_verdicts(directory), decisions(directory)
    table, lenient, strict = {}, [], []
    for still, (verdict, _name) in sorted(verdicts.items()):
        d = decided.get(still)
        if d is None:
            continue                                 # checked, but not in the take log (a file made outside Studio)
        table[verdict, d] = table.get((verdict, d), 0) + 1
        if verdict == "KEEP" and d == "rejected":
            lenient.append(still)
        if verdict in ("FIX", "REDO") and d == "approved":
            strict.append(still)
    n = lambda verdict_set, d: sum(v for (vd, dd), v in table.items() if vd in verdict_set and dd == d)   # noqa: E731
    return {"table": table, "lenient": lenient, "strict": strict,
            "unchecked": sum(1 for s, d in decided.items() if s not in verdicts and d in ("approved", "rejected")),
            "approved": (n({"KEEP"}, "approved"), n({"KEEP", "FIX", "REDO"}, "approved")),
            "rejected": (n({"FIX", "REDO"}, "rejected"), n({"KEEP", "FIX", "REDO"}, "rejected")),
            "keeps": {d: n({"KEEP"}, d) for d in ("approved", "rejected", "passed over", "undecided")}}


def _share(a, b):
    return f"{a} of {b}" + (f" ({a / b:.0%})" if b else "")


def report(name, a):
    lines = [f"## {name}"]
    if not a["table"]:
        return lines + ["No still has both a check verdict and a row in the take log."]
    lines.append(f"- Stills Grace approved that the check had called KEEP: {_share(*a['approved'])}")
    lines.append(f"- Stills Grace rejected that the check had called FIX or REDO: {_share(*a['rejected'])}")
    k = a["keeps"]
    lines.append(f"- The check's KEEPs: {k['approved']} approved, {k['rejected']} rejected, {k['passed over']} passed over "
                 f"for another candidate, {k['undecided']} never decided")
    if a["unchecked"]:
        lines.append(f"- Decided by Grace with no check verdict on record: {a['unchecked']}")
    if a["lenient"]:
        lines.append("- Check too lenient (it said KEEP, Grace rejected): " + ", ".join(a["lenient"]))
    if a["strict"]:
        lines.append("- Check too strict (it said FIX or REDO, Grace approved): " + ", ".join(a["strict"]))
    return lines


def merge(results):
    total = {"table": {}, "lenient": [], "strict": [], "unchecked": 0, "approved": (0, 0), "rejected": (0, 0),
             "keeps": {d: 0 for d in ("approved", "rejected", "passed over", "undecided")}}
    for a in results:
        for key, v in a["table"].items():
            total["table"][key] = total["table"].get(key, 0) + v
        total["unchecked"] += a["unchecked"]
        total["approved"] = tuple(x + y for x, y in zip(total["approved"], a["approved"]))
        total["rejected"] = tuple(x + y for x, y in zip(total["rejected"], a["rejected"]))
        for d in total["keeps"]:
            total["keeps"][d] += a["keeps"][d]
    return total


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    root = os.path.join(PIPE, "projects")
    names = argv or sorted(n for n in os.listdir(root)
                           if os.path.isfile(os.path.join(root, n, "takes.csv")) and os.path.isdir(os.path.join(root, n, "structure")))
    results = []
    for name in names:
        directory = name if os.path.isdir(name) else os.path.join(root, name)
        a = agreement(directory)
        if a["table"]:
            results.append(a)
            print("\n".join(report(os.path.basename(os.path.normpath(directory)), a)) + "\n")
    if len(results) > 1:
        t = merge(results)
        print("\n".join(report(f"All {len(results)} projects", t)[:4]) + "\n")
    if results:
        print("Read with care: Grace usually saw the verdict before deciding, and some approvals were the one-click "
              "\"approve what the check kept\", so agreement is flattered. A still that was passed over was not "
              "necessarily bad. And agreement is not correctness: it says the check matches Grace's choices, not that "
              "either was right.")
    else:
        print("No project has both stills-check reports and a take log with decided stills.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
