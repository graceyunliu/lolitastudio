#!/usr/bin/env python3
"""Dead areas in a take, measured (AGE-408).

From kb/craft/composition.md, "No dead areas": every large area of the frame needs texture or motion, unless the
stillness is planned. A big region that is one flat colour and does not move reads as pasted in, and it makes a moving
shot look like a still (九重天 take B, Dec 6: a flat dark-blue disc of sky inside a gate).

`dead_areas(frames)` takes a handful of frames from one take, in order, and finds regions that are both
  still - nothing in them changes from the first frame to the last, and
  flat  - they have no texture in any frame.
A textured wall that does not move is fine. A flat sky that drifts is fine. Only flat AND still is flagged, and only
when one connected region is at least MIN_SHARE of the frame.

The result is advice: "look at this region and keep it only if the stillness was planned". It never rejects a take.

Not wired into the take review. NOT CALIBRATED on real takes: MOVE and FLAT were chosen on synthetic frames. Video
compression adds a little flicker and grain, so both may need raising. The known pair to calibrate on is 九重天 take 1,
A against B: B should be flagged at the first gate and A should not.
"""
from collections import deque

import numpy as np
from PIL import Image, ImageFilter

WIDTH = 96          # frames are compared this many pixels wide
MOVE = 3.0          # a pixel is still when its brightness never differs by more than this (0 to 255) between frames
FLAT = 2.5          # a pixel is flat when brightness varies by less than this within its small neighbourhood
MIN_SHARE = 0.12    # one dead region must cover at least this share of the frame to be mentioned


def _load(frame, size=None):
    im = frame if isinstance(frame, Image.Image) else Image.open(frame)
    im = im.convert("L")
    size = size or (WIDTH, max(8, round(WIDTH * im.height / im.width)))
    return np.asarray(im.resize(size, Image.BILINEAR), dtype=np.float32), size


def _texture(a):
    """Local contrast: the spread of brightness in each pixel's 3x3 neighbourhood."""
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "L")
    hi = np.asarray(im.filter(ImageFilter.MaxFilter(3)), dtype=np.float32)
    lo = np.asarray(im.filter(ImageFilter.MinFilter(3)), dtype=np.float32)
    return hi - lo


def _regions(mask):
    h, w = mask.shape
    seen = np.zeros((h, w), dtype=bool)
    out = []
    for y in range(h):
        for x in range(w):
            if not mask[y, x] or seen[y, x]:
                continue
            cells, queue = [], deque([(y, x)])
            seen[y, x] = True
            while queue:
                cy, cx = queue.popleft()
                cells.append((cy, cx))
                for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        queue.append((ny, nx))
            out.append(cells)
    return out


def _where(x, y):
    col = "left" if x < 1 / 3 else "right" if x > 2 / 3 else "centre"
    row = "top" if y < 1 / 3 else "bottom" if y > 2 / 3 else "middle"
    return "the centre" if (col, row) == ("centre", "middle") else f"the {row} {col}".replace("middle ", "")


def dead_areas(frames, min_share=MIN_SHARE):
    """frames: two or more frames of one take, in time order (paths or PIL images).
    -> {regions: [{box: [x0, y0, x1, y1] from 0 to 1, share, where}], dead: share of the frame, notes: [str]}"""
    frames = list(frames)
    if len(frames) < 2:
        raise ValueError("dead_areas needs at least two frames of the take")
    first, size = _load(frames[0])
    stack = [first] + [_load(f, size)[0] for f in frames[1:]]
    h, w = first.shape
    motion = np.zeros((h, w), dtype=np.float32)
    for a, b in zip(stack, stack[1:]):
        motion = np.maximum(motion, np.abs(b - a))
    motion = np.maximum(motion, np.abs(stack[-1] - stack[0]))     # slow drift shows between the two ends
    texture = np.max(np.stack([_texture(a) for a in stack]), axis=0)
    dead = (motion < MOVE) & (texture < FLAT)
    total = h * w
    regions = []
    for cells in _regions(dead):
        share = len(cells) / total
        if share < min_share:
            continue
        ys = [c[0] for c in cells]
        xs = [c[1] for c in cells]
        cx, cy = (sum(xs) / len(xs) + 0.5) / w, (sum(ys) / len(ys) + 0.5) / h
        regions.append({"box": [round(min(xs) / w, 3), round(min(ys) / h, 3), round((max(xs) + 1) / w, 3), round((max(ys) + 1) / h, 3)],
                        "share": round(share, 3), "where": _where(cx, cy)})
    regions.sort(key=lambda r: -r["share"])
    notes = [f"about {r['share']:.0%} of the frame, in {r['where']}, is one flat colour and never moves across the take; "
             f"keep it only if that stillness was planned" for r in regions]
    return {"regions": regions, "dead": round(float(dead.sum()) / total, 3), "notes": notes}


if __name__ == "__main__":
    import sys

    r = dead_areas(sys.argv[1:])
    print(f"{r['dead']:.0%} of the frame is flat and still")
    for note in r["notes"]:
        print("-", note)
