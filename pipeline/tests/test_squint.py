#!/usr/bin/env python3
"""AGE-416: the squint test, measured. Synthetic frames with a known answer."""
import os
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bin"))
import squint as SQ  # noqa: E402

FAILS = []
W, H = 960, 540


def check(name, got, want):
    if got != want:
        FAILS.append(f"{name}: got {got!r}, want {want!r}")


def frame(background, *boxes):
    """A grey frame with rectangles: (x0, y0, x1, y1, grey) in 0..1."""
    im = Image.new("L", (W, H), background)
    draw = ImageDraw.Draw(im)
    for x0, y0, x1, y1, grey in boxes:
        draw.rectangle([x0 * W, y0 * H, x1 * W, y1 * H], fill=grey)
    return im


# three clear blocks: dark floor, mid wall, one bright window on the right
good = frame(110, (0, 0.6, 1, 1, 30), (0.62, 0.15, 0.9, 0.5, 240))
r = SQ.squint(good)
check("three blocks", r["blocks"], 3)
check("three blocks read", r["notes"], [])
check("brightest is the window", (round(r["brightest"]["x"], 1), round(r["brightest"]["y"], 1)), (0.8, 0.3))
check("no focus given", r["on_focus"], None)

# the focus on the bright patch, then away from it
check("focus on the bright patch", SQ.squint(good, focus=(0.75, 0.3))["on_focus"], True)
away = SQ.squint(good, focus=(0.12, 0.8))
check("focus away", away["on_focus"], False)
check("focus away says where", "top right" in away["notes"][0] and "bottom left" in away["notes"][0], True)
check("focus just beside the patch still counts", SQ.squint(good, focus=(0.55, 0.3))["on_focus"], True)

# one flat field
flat = SQ.squint(frame(128))
check("flat field", (flat["blocks"], flat["brightest"], len(flat["notes"])), (1, None, 1))

# a white room with soft shading stays one light field with a small bright patch: no contrast stretch
soft = frame(205, (0, 0, 0.5, 1, 215), (0.45, 0.4, 0.55, 0.6, 250))
check("soft shading is not blocks", SQ.squint(soft)["blocks"], 1)

# clutter: a checkerboard of small light and dark squares
boxes = [(x / 16, y / 9, (x + 1) / 16, (y + 1) / 9, 235 if (x + y) % 2 else 25) for x in range(16) for y in range(9)]
busy = SQ.squint(frame(128, *boxes))
check("clutter holds little in big blocks", busy["held"] < SQ.HELD_MIN, True)
check("clutter is named", any("busy" in n for n in busy["notes"]), True)

# too many big blocks: eight vertical bands alternating dark, mid, bright
bands = [(i / 8, 0, (i + 1) / 8, 1, (30, 110, 240, 170)[i % 4]) for i in range(8)]
many = SQ.squint(frame(128, *bands))
check("eight bands", many["blocks"], 8)
check("eight bands is too many", any("breaks into 8" in n for n in many["notes"]), True)

# colour is dropped, a path works as well as an image, and the preview is written
d = tempfile.mkdtemp(prefix="squint-")
path = os.path.join(d, "f.png")
Image.merge("RGB", (good, good, good)).save(path)
check("from a file", SQ.squint(path)["blocks"], 3)
out = SQ.preview(path, os.path.join(d, "squint.png"))
with Image.open(out) as im:
    check("preview shades", set(np.unique(np.asarray(im)).tolist()) <= {20, 95, 170, 245}, True)
    check("preview shape", im.width / im.height > 1.5, True)

if FAILS:
    print("\n".join(FAILS))
    sys.exit(1)
print("squint: all checks pass")
