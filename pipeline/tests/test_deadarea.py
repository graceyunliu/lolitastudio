#!/usr/bin/env python3
"""AGE-408: dead areas in a take. Synthetic takes with a known answer."""
import os
import sys
import tempfile

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bin"))
import deadarea as DA  # noqa: E402

FAILS = []
W, H = 640, 360
RNG = np.random.default_rng(7)
GRAIN = RNG.integers(60, 200, size=(H, W)).astype(np.uint8)       # a textured surface (stone, foliage)


def check(name, got, want):
    if got != want:
        FAILS.append(f"{name}: got {got!r}, want {want!r}")


def take(n=5, drift=0, disc=None, disc_drifts=False, flat_background=None):
    """n frames. The background is grain that shifts `drift` pixels a frame (0 = a locked-off shot), or one flat grey.
    disc: (cx, cy, radius) in 0..1 of a flat dark-blue disc; it holds still unless disc_drifts."""
    frames = []
    yy, xx = np.mgrid[0:H, 0:W]
    for i in range(n):
        a = np.full((H, W), flat_background, dtype=np.uint8) if flat_background is not None else np.roll(GRAIN, i * drift, axis=1)
        a = a.copy()
        if disc:
            cx, cy, r = disc
            inside = (xx - cx * W) ** 2 + (yy - cy * H) ** 2 <= (r * H) ** 2
            a[inside] = 40 if not disc_drifts else (40 + 18 * ((xx + 9 * i) // 24 % 2))[inside]
        frames.append(Image.fromarray(a, "L"))
    return frames


# the 九重天 case: cloud and stone move everywhere, but the gate holds a flat still disc
r = DA.dead_areas(take(drift=3, disc=(0.5, 0.45, 0.33)))
check("flat still disc is flagged", len(r["regions"]), 1)
check("it is in the centre", r["regions"][0]["where"], "the centre")
check("its size is about the disc (its soft edge is not counted)", 0.13 <= r["regions"][0]["share"] <= 0.20, True)
check("the note asks, it does not reject", "keep it only if that stillness was planned" in r["notes"][0], True)

# the same disc filled with drifting cloud: alive
check("a disc that moves inside is fine", DA.dead_areas(take(drift=3, disc=(0.5, 0.45, 0.33), disc_drifts=True))["regions"], [])
# a locked-off shot of a textured wall: still but not flat
check("texture without motion is fine", DA.dead_areas(take(drift=0))["regions"], [])
# everything moving, nothing flat
check("a moving textured frame is fine", DA.dead_areas(take(drift=5))["regions"], [])
# a small flat still patch is not worth a note
check("a small patch is ignored", DA.dead_areas(take(drift=3, disc=(0.2, 0.3, 0.12)))["regions"], [])
# a whole frame of one flat colour that never changes: a still, not a take
flat = DA.dead_areas(take(flat_background=120))
check("a flat frozen frame", (len(flat["regions"]), flat["dead"] > 0.95), (1, True))
# the threshold can be moved by the caller
check("a stricter caller sees the small patch", len(DA.dead_areas(take(drift=3, disc=(0.2, 0.3, 0.12)), min_share=0.01)["regions"]), 1)

# paths work as well as images; frames of another size are fitted to the first; one frame is refused
d = tempfile.mkdtemp(prefix="deadarea-")
paths = []
for i, im in enumerate(take(drift=3, disc=(0.5, 0.45, 0.33))):
    p = os.path.join(d, f"f{i}.png")
    (im if i else im.resize((W * 2, H * 2))).save(p)
    paths.append(p)
check("from files of mixed size", len(DA.dead_areas(paths)["regions"]), 1)
try:
    DA.dead_areas(paths[:1])
    check("one frame is refused", "no error", "ValueError")
except ValueError:
    pass

# Dec 16 calibration (九重天 take 1): a camera pushing in on a flat disc in a textured gate. The disc grows, so the first and
# last frames differ, but its inside never changes between neighbouring frames: that is the dead area Grace saw.
import random
from PIL import ImageDraw
random.seed(3)
noise = Image.new("L", (192, 340))
noise.putdata([random.randint(80, 200) for _ in range(192 * 340)])
push = []
for k in range(7):
    im = noise.copy()
    r = 40 + 4 * k
    ImageDraw.Draw(im).ellipse((96 - r, 90 - r, 96 + r, 90 + r), fill=60)
    push.append(im)
check("a flat disc under a camera push is found (neighbouring frames)", bool(DA.dead_areas(push, ends=False)["regions"]), True)
clouds = [noise.rotate(k * 3) for k in range(7)]
check("moving texture is never dead", DA.dead_areas(clouds, ends=False)["regions"], [])
check("span lines say when nothing was found", DA.span_lines([])[0].startswith("No dead area"), True)

if FAILS:
    print("\n".join(FAILS))
    sys.exit(1)
print("dead areas: all checks pass")
