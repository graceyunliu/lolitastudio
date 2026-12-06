#!/usr/bin/env python3
"""Prints the JSON of state/upcoming/jobs for a project (through probe.py, writes blocked), so two code versions can be
compared: PROBE_BIN=<old bin> python3 same.py pid > a.json; python3 same.py pid > b.json; cmp."""
import json, os, re, sys
sys.argv = sys.argv[:1]
import probe
pid = os.environ["PID"]
out = {"state": probe.ui.state(pid), "upcoming": probe.ui.upcoming(), "jobs": probe.ui.jobs(pid), "shot": probe.ui.shot_detail(pid, probe.ui.state(pid)["shots"][0]["id"])}
s = json.dumps(out, ensure_ascii=False, default=str, sort_keys=True, indent=0)
root = os.path.dirname(os.path.dirname(probe.BIN))
s = s.replace(os.path.realpath(os.path.dirname(probe.BIN)) + "/..", "").replace(os.path.dirname(probe.BIN), "<PIPE>").replace(os.path.realpath(probe.PIPE), "<PIPE>").replace(probe.PIPE, "<PIPE>")
print(s)
print("blocked:", probe.BLOCKED, file=sys.stderr)
