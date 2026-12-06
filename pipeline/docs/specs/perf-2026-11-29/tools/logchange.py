#!/usr/bin/env python3
"""Adds a HISTORY.md row at the top of its table and a CHANGELOG.md entry at the top (perf pass 2026-11-29).
    python3 logchange.py "<when>" "<area>" "<what>" "<why>" "<files>" "<backup>" "<changelog title>" "<changelog bullets, | separated>"
"""
import os, sys
PIPE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
when, area, what, why, files, backup, title, bullets = sys.argv[1:9]
for x in (what, why, title, bullets):
    assert "—" not in x, "no em dash"
h = os.path.join(PIPE, "docs", "HISTORY.md")
t = open(h, encoding="utf-8").read()
head = "| When | Area | What changed | Why | Files | Backup |\n|---|---|---|---|---|---|\n"
assert head in t
row = "| " + " | ".join(c.replace("|", "/") for c in (when, area, what, why, files, backup)) + " |\n"
open(h, "w", encoding="utf-8").write(t.replace(head, head + row, 1))
c = os.path.join(PIPE, "CHANGELOG.md")
t = open(c, encoding="utf-8").read()
i = t.index("\n## ")
entry = f"\n## {when} {title}\n\n" + "\n".join("- " + b.strip() for b in bullets.split("|")) + "\n"
open(c, "w", encoding="utf-8").write(t[:i] + entry + t[i:])
print("logged")
