#!/usr/bin/env python3
"""AGE-431, first piece: check verdicts against Grace's decisions, from a project's own records."""
import contextlib
import io
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import judge_agreement as JA  # noqa: E402

FAILS = []


def check(name, got, want):
    if got != want:
        FAILS.append(f"{name}: got {got!r}, want {want!r}")


def project(checks, takes):
    """checks: {file name: [(shot, still cell, verdict)]}; takes: [(shot, type, keeper, file)]"""
    d = tempfile.mkdtemp(prefix="judge-")
    os.mkdir(os.path.join(d, "structure"))
    for name, rows in checks.items():
        with open(os.path.join(d, "structure", name), "w", encoding="utf-8") as fh:
            fh.write("# Stills check\n\n| Shot | Still | Notes | Verdict |\n|---|---|---|---|\n")
            for shot, still, verdict in rows:
                fh.write(f"| {shot} | {still} | fine | {verdict} |\n")
    with open(os.path.join(d, "takes.csv"), "w", encoding="utf-8") as fh:
        fh.write("date,shot,type,tool,model,prompt_ref,cost_usd,credits,keeper,failure_reasons,file,version\n")
        for shot, kind, keeper, file in takes:
            fh.write(f"2026-12-09,{shot},{kind},openai,m,ref,0.07,,{keeper},,{file},\n")
    return d


check("still_name", [JA.still_name("S2-07a", c) for c in ("start c4", "start c6 fix c1", "End gpt2", "start", "the wide", "start c4 (approved)")],
      ["S2-07a_start_c4.png", "S2-07a_start_c6_fix_c1.png", "S2-07a_end_gpt2.png", None, None, "S2-07a_start_c4_approved.png"])
check("check files in order", sorted(["stills-check-2026-12-09-10.md", "stills-check-2026-12-09.md", "stills-check-2026-12-09-2.md"], key=JA._order),
      ["stills-check-2026-12-09.md", "stills-check-2026-12-09-2.md", "stills-check-2026-12-09-10.md"])

d = project(
    {"stills-check-2026-12-09.md": [("S01", "start c1", "KEEP"), ("S01", "start c2", "REDO"), ("S02", "start c1", "KEEP"),
                                    ("S03", "start c1", "FIX"), ("S04", "start c1", "KEEP"), ("S05", "start c1", "REDO")],
     # a later check changes its mind about S03 c1 and sees a still the first never saw
     "stills-check-2026-12-09-2.md": [("S03", "start c1", "KEEP"), ("S03", "start c2", "REDO"), ("S06", "start c1", "KEEP")],
     "notes.md": [("S01", "start c1", "REDO")]},                      # not a check report: ignored
    [("S01", "still", "yes", "S01_start_c1.png"),        # KEEP, approved: agree
     ("S01", "still", "no", "S01_start_c2.png"),         # REDO, rejected: agree
     ("S02", "still", "no", "S02_start_c1.png"),         # KEEP, rejected: the check was too lenient
     ("S03", "still", "candidate", "S03_start_c1.png"),  # logged as a candidate first...
     ("S03", "still", "yes", "S03_start_c1.png"),        # ...then approved; the later check said KEEP: agree
     ("S03", "still", "candidate", "S03_start_c2.png"),  # REDO, passed over for c1
     ("S04", "still", "candidate", "S04_start_c1.png"),  # KEEP, never decided (no still of S04 approved)
     ("S05", "still", "yes", "S05_start_c1.png"),        # REDO, approved: the check was too strict
     ("S07", "still", "yes", "S07_start_c1.png"),        # approved with no check on record
     ("S01", "video", "yes", "S01_v1.mp4")])             # takes are not stills
a = JA.agreement(d)
check("approved that were KEEP", a["approved"], (2, 3))
check("rejected that were FIX or REDO", a["rejected"], (1, 2))
check("what became of the KEEPs", a["keeps"], {"approved": 2, "rejected": 1, "passed over": 0, "undecided": 1})
check("too lenient", a["lenient"], ["S02_start_c1.png"])
check("too strict", a["strict"], ["S05_start_c1.png"])
check("decided without a check", a["unchecked"], 1)
check("passed over is counted apart", a["table"].get(("REDO", "passed over")), 1)
check("checked but not in the take log is left out", sum(a["table"].values()), 7)

text = "\n".join(JA.report("demo", a))
check("report names the files", "S02_start_c1.png" in text and "S05_start_c1.png" in text, True)
check("report gives the shares", "2 of 3 (67%)" in text and "1 of 2 (50%)" in text, True)

empty = JA.agreement(project({}, []))
check("empty project", (empty["table"], JA.report("x", empty)[1]), ({}, "No still has both a check verdict and a row in the take log."))
check("merge adds up", JA.merge([a, a])["approved"], (4, 6))

buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    code = JA.main([d, d])
check("main runs and warns how to read it", (code, "agreement is not correctness" in buf.getvalue(), "All 2 projects" in buf.getvalue()), (0, True, True))

if FAILS:
    print("\n".join(FAILS))
    sys.exit(1)
print("judge agreement: all checks pass")
