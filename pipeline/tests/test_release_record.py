#!/usr/bin/env python3
"""AGE-437: the release record, from a project's own files."""
import contextlib
import io
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import release_record as RR  # noqa: E402

FAILS = []


def check(name, got, want):
    if got != want:
        FAILS.append(f"{name}: got {got!r}, want {want!r}")


d = tempfile.mkdtemp(prefix="release-")
os.mkdir(os.path.join(d, "structure"))
with open(os.path.join(d, "project.yaml"), "w", encoding="utf-8") as fh:
    fh.write('project:\n  title: "Demo film"\n  aspect_ratio: "16:9"\n  target_seconds: 30\n  budget_cap_usd: 10.0\n')
with open(os.path.join(d, "takes.csv"), "w", encoding="utf-8") as fh:
    fh.write("date,shot,type,tool,model,prompt_ref,cost_usd,credits,keeper,failure_reasons,file,version\n"
             "2026-12-09,S01,still,openai,m,r,0.50,,candidate,,S01_start_c1.png,\n"
             "2026-12-09,S01,still,openai,m,r,,,yes,,S01_start_c1.png,\n"          # the decision row repeats the file with no cost
             "2026-12-09,S01,still,openai,m,r,0.50,,no,,S01_start_c2.png,\n"
             "2026-12-09,S02,still,chatgpt-desktop,m,r,0,,yes,,S02_start_gpt1.png,\n"
             "2026-12-09,S02,still,openai,m,r,0.50,,candidate,,S02_start_c1.png,\n"
             "2026-12-09,S01,video,dreamina,m,r,1.00,600,yes,,S01_v1.mp4,\n"
             "2026-12-09,S01,video,dreamina,m,r,1.00,600,no,,S01_v2.mp4,\n"
             "2026-12-09,S01,audio,x,m,r,9.00,,yes,,S01.wav,\n"                    # not a still or a take: left out
             "2026-12-09,S03,still,openai,m,r,not-a-number,,candidate,,S03_start_c1.png,\n")
with open(os.path.join(d, "review.yaml"), "w", encoding="utf-8") as fh:
    fh.write("_:\n"
             "  S01: {status: stills_approved, keeper_still: S01_start_c1.png, keeper_clip: S01_v1.mp4}\n"
             "  S02: {status: stills_approved, keeper_still: S02_start_gpt1.png,\n"
             "        start_check_override: {reason: the check misread the lamp, by: grace}}\n"
             "  S03: {status: stills_ready}\n")
with open(os.path.join(d, "structure", "stills-check-2026-12-09.md"), "w", encoding="utf-8") as fh:
    fh.write("| Shot | Still | Notes | Verdict |\n|---|---|---|---|\n| S01 | start c1 | fine | KEEP |\n| S02 | start gpt1 | lamp | REDO |\n")

r = RR.record(d)
check("stills", r["made"]["still"], {"all": 5, "kept": 2, "rejected": 1, "undecided": 2})
check("takes", r["made"]["video"], {"all": 2, "kept": 1, "rejected": 1, "undecided": 0})
check("a file logged twice costs once", r["cost"]["still"]["all"], 1.5)
check("total and kept", (r["total"], r["kept_total"]), (3.5, 1.5))
check("credits", r["cost"]["video"]["credits"], 1200)
check("tools", r["tools"]["still"], {"openai": 4, "chatgpt-desktop": 1})
check("shots", r["shots"], {"reviewed": 3, "with_still": 2, "with_take": 1})
check("checks", (r["checks"]["KEEP"], r["checks"]["REDO"], r["checks"]["not checked"]), (["S01_start_c1.png"], ["S02_start_gpt1.png"], []))
check("overrides", r["overrides"], ["S02: start_check_override (the check misread the lamp)"])

text = "\n".join(RR.lines(r))
for want in ("# Release record: Demo film", "16:9, 30 s target", "Stills: 5 made, 2 kept, 1 rejected, 2 never decided (4 from openai, 1 from chatgpt-desktop)",
             "Total logged: $3.50 of a $10.00 cap", "Stills: $1.50; $0.75 per kept one", "Takes: $2.00; $2.00 per kept one; 1,200 Dreamina credits",
             "Spent on work that was not kept: $2.00 (57% of the total)", "1 of 2 approved stills had a KEEP from the stills check",
             "Approved although the check said REDO: S02_start_gpt1.png", "S02: start_check_override (the check misread the lamp)",
             "Claude usage by the seats"):
    check(f"line: {want[:40]}", want in text, True)

# an empty project still makes a record, and a missing folder is refused
e = tempfile.mkdtemp(prefix="release-empty-")
text = "\n".join(RR.lines(RR.record(e)))
check("empty project", all(w in text for w in ("Stills: none logged", "Takes: none logged", "No approved still on record", "None recorded")), True)
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    check("missing folder", RR.main([os.path.join(e, "nope")]), 1)
    check("no argument", RR.main([]), 2)
    check("runs", RR.main([d]), 0)

# AGE-437: locking a cut writes release/release-record.md, with the checker's agreement with Grace
path = RR.write_record(d)
body = open(path, encoding="utf-8").read()
check("record file written", os.path.basename(path), "release-record.md")
check("record file has the record and the agreement", "Release record" in body and "stills check and Grace" in body, True)
import inspect
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin"))
import ui
check("lock_cut writes it", "release_record.write_record(d)" in inspect.getsource(ui.lock_cut), True)

if FAILS:
    print("\n".join(FAILS))
    sys.exit(1)
print("release record: all checks pass")
