#!/usr/bin/env python3
"""AGE-415: the knowledge health report lists library files no pack loads, and the files the ticket named are now loaded.

    python3 pipeline/tests/test_unloaded_kb.py

Pure file reads in a throwaway folder plus the real packs file. No model call, no network."""
import os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tools"))
import knowledge_health as K
from pathlib import Path

R = []
def check(name, ok, detail=""):
    R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"\n      {detail}"))

with tempfile.TemporaryDirectory() as td:
    root = Path(td)
    (root / "pipeline/rules").mkdir(parents=True)
    (root / "pipeline/rules/knowledge-packs.yaml").write_text(
        "version: 1\npacks:\n  a:\n    required: [kb/craft/one.md, kb/story/concepts/]\n    conditional:\n      fight: [kb/craft/two.md]\n"
        "    when:\n      - trigger: {setting: period}\n        files: [kb/guzhuang/three.md]\n", encoding="utf-8")
    files = ["kb/craft/one.md", "kb/craft/two.md", "kb/guzhuang/three.md", "kb/story/concepts/x.md", "kb/craft/orphan.md",
             "kb/craft/sources/clip.md", "kb/guzhuang/cards/c.md", "kb/craft/README.md", "kb/craft/techniques.md", "kb/shenmei/accounts/a.md"]
    got = K.unloaded(root, files)
    check("a file in no pack is listed", got == ["kb/craft/orphan.md"], got)
    check("required, conditional, when and folder entries all count as loaded", not {"kb/craft/one.md", "kb/craft/two.md", "kb/guzhuang/three.md", "kb/story/concepts/x.md"} & set(got), got)
    check("evidence folders, README and the generated deck page are left out", not {f for f in files if "sources" in f or "cards" in f or "accounts" in f or f.endswith("README.md") or f.endswith("techniques.md")} & set(got), got)

real = set(K.unloaded(K.ROOT, K.library_files(K.ROOT)))
TICKET = ["kb/guzhuang/architecture.md", "kb/guzhuang/eras.md", "kb/guzhuang/vocab.md", "kb/guzhuang/lessons.md", "kb/shenmei/templates.md", "kb/shenmei/artists.md",
          "kb/craft/pov-and-seams.md", "kb/craft/camera-paths-no-3d.md", "kb/craft/faces.md", "kb/craft/style-openers.md", "kb/craft/seedream-prompting.md",
          "kb/craft/mv-edit-study-2026-11-30.md", "kb/craft/text-overlay.md", "kb/craft/ffmpeg-effects.md"]
check("every file the ticket named is now loaded by a pack", not real & set(TICKET), sorted(real & set(TICKET)))
check("the report carries the list", "unloaded" in K.build(K.ROOT) and "## Files no pack loads" in K.markdown(K.build(K.ROOT)))
bad = R.count(False); print(f"\n{len(R)-bad} passed, {bad} failed"); sys.exit(1 if bad else 0)
