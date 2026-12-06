#!/usr/bin/env python3
"""Montage renderer: renders a montage*.yaml through Studio's one engine (bin/edit_engine.py, since Nov 30 2026).

    python3 tools/montage.py <project> [--preview] [--out NAME] [--spec FILE]

Reads projects/<project>/montage.yaml (or --spec), renders into media/renders/ (NAME, default montage-v<version>.mp4),
segments cached in media/renders/_montage_tmp (a segment renders again only when its recipe changed).
The segment keys are listed in bin/edit_engine.py. The renderer of Nov 29 and 30 is kept in
tests/fixtures/legacy/montage_2026_11_30.py; the engine gives the same frames for every montage made with it.
MONTAGE_PRESET and MONTAGE_CRF set the final encode (default medium, 16; preview 24).
"""
import os
import shutil
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PIPE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PIPE, "bin"))
import edit_engine  # noqa: E402
import edit_model  # noqa: E402
import knowledge_gate  # noqa: E402


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    pid = sys.argv[1]
    prev = "--preview" in sys.argv
    name = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
    if name and not name.endswith(".mp4"):
        name += ".mp4"
    pdir = os.path.join(PIPE, "projects", pid)
    sf = sys.argv[sys.argv.index("--spec") + 1] if "--spec" in sys.argv else "montage.yaml"
    spec = yaml.safe_load(open(os.path.join(pdir, sf), encoding="utf-8"))
    e = edit_model.from_montage(spec, sf)
    try:
        knowledge_gate.require_edit(pdir, e, sf)
    except knowledge_gate.GateError as x:
        sys.exit(str(x))
    outname = name or f"montage-v{spec.get('version', 1)}{'-preview' if prev else ''}.mp4"
    out = os.path.join(pdir, "media", "renders", outname)
    try:
        mp = edit_engine.render(e, os.path.join(pdir, "media", "clips"), out, os.path.join(pdir, "media", "renders", "_montage_tmp"),
                                preview=prev, project_dir=pdir, ffmpeg=shutil.which("ffmpeg") or "ffmpeg",
                                ffprobe=shutil.which("ffprobe") or "ffprobe")
    except edit_engine.RenderError as x:
        sys.exit(str(x))
    bpm = float(spec.get("bpm", 120))
    beat = 60.0 / bpm
    for s in mp["segments"]:
        print(f"seg{s['index']:02d} {os.path.basename(s['clip'])[:3]} {s['start']:6.2f}s  beat {s['start'] / beat:6.1f}  "
              f"len {s['end'] - s['start']:4.2f}s  {str(s.get('note') or '')[:70]}", flush=True)
    print(f"{out}  {mp['length']:.2f}s ({mp['length'] / beat:.0f} beats at {bpm:g} bpm)")


if __name__ == "__main__":
    main()
