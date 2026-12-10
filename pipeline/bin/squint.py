#!/usr/bin/env python3
"""The squint test, measured (AGE-416).

From kb/craft/composition.md, "The squint test, with numbers": blur the frame, drop the colour, squeeze it to four
grey levels. A good frame still reads as three or four big blocks of brightness and the brightest block is where the
eye should go; a frame that breaks into many small pieces was never organized.

`squint(image)` does exactly that and counts. It never fails a still by itself: the result is advice for the stills
check and for Grace, with a small preview picture of what the squint sees.

    blocks      how many big blocks the frame reads as (each at least BIG of the frame)
    held        the share of the frame those big blocks cover; the rest is small pieces
    brightest   where the brightest block sits (x, y from 0 to 1, top-left origin) and its share of the frame
    on_focus    True or False when a focus point is given, else None
    notes       plain sentences, empty when the frame reads

Not wired into the stills check. NOT CALIBRATED: the thresholds below were only looked at on nine stills of one white
gallery (the Dec 9 and 10 acceptance stills). Before the notes are shown to anyone, run it over stills Grace has
already judged and move the constants until its notes agree with her.
"""
from collections import deque

import numpy as np
from PIL import Image, ImageFilter

WIDTH = 96          # the frame is judged this many pixels wide: a thumbnail, as a phone viewer's first glance
LEVELS = 4
BIG = 0.05          # a block is "big" from 5 percent of the frame
BLOCKS_OK = (2, 6)  # fewer reads as one flat field, more as clutter; "three or four" is the aim, not the limit
HELD_MIN = 0.72     # the big blocks should cover at least this share; under it the frame has broken into pieces
NEAR = 0.22         # how far (as a share of the frame diagonal) the focus may sit from the brightest block


def _grey(image):
    im = image if isinstance(image, Image.Image) else Image.open(image)
    im = im.convert("L")
    h = max(8, round(WIDTH * im.height / im.width))
    im = im.resize((WIDTH, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(WIDTH / 40))
    return np.asarray(im, dtype=np.float32)


def levels(image):
    """The frame as a small grid of 0..3 (dark to bright) after the blur. The four levels are equal steps of plain
    brightness, with no contrast stretch: a white room stays one light field, as it does to a squinting eye. (A stretch
    was tried first; it turned the soft shading of a white gallery wall into ten "blocks".)"""
    a = _grey(image)
    return np.clip(a / 256.0 * LEVELS, 0, LEVELS - 1).astype(np.int8)


def _components(grid):
    """4-connected regions of equal level -> [(level, [(y, x), ...])]."""
    h, w = grid.shape
    seen = np.zeros((h, w), dtype=bool)
    out = []
    for y in range(h):
        for x in range(w):
            if seen[y, x]:
                continue
            lv = grid[y, x]
            cells, queue = [], deque([(y, x)])
            seen[y, x] = True
            while queue:
                cy, cx = queue.popleft()
                cells.append((cy, cx))
                for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                    if 0 <= ny < h and 0 <= nx < w and not seen[ny, nx] and grid[ny, nx] == lv:
                        seen[ny, nx] = True
                        queue.append((ny, nx))
            out.append((int(lv), cells))
    return out


def _solid(cells, h, w, depth=2):
    """Is this region a block, or only the thin band the blur leaves around a bright shape's edge? A block still has
    a core after `depth` cells are peeled off all round."""
    mask = np.zeros((h + 2, w + 2), dtype=bool)
    ys, xs = zip(*cells)
    mask[np.array(ys) + 1, np.array(xs) + 1] = True
    for _ in range(depth):
        mask[1:-1, 1:-1] &= mask[:-2, 1:-1] & mask[2:, 1:-1] & mask[1:-1, :-2] & mask[1:-1, 2:]
        mask[0, :] = mask[-1, :] = mask[:, 0] = mask[:, -1] = False
    return int(mask.sum()) >= 0.01 * h * w


def _where(x, y):
    col = "left" if x < 1 / 3 else "right" if x > 2 / 3 else "centre"
    row = "top" if y < 1 / 3 else "bottom" if y > 2 / 3 else "middle"
    return "the centre" if (col, row) == ("centre", "middle") else f"the {row} {col}".replace("middle ", "")


def squint(image, focus=None):
    """focus: (x, y) from 0 to 1 where the eye should go (for example the main person's face), or None."""
    grid = levels(image)
    h, w = grid.shape
    total = h * w
    comps = _components(grid)
    big = [c for c in comps if len(c[1]) / total >= BIG and _solid(c[1], h, w)]
    held = sum(len(c[1]) for c in big) / total
    top = max((c[0] for c in comps), default=0)
    bright = max((c for c in comps if c[0] == top), key=lambda c: len(c[1]), default=None)
    notes = []
    result = {"blocks": len(big), "held": round(held, 3), "brightest": None, "on_focus": None, "notes": notes}
    if bright is None or len({c[0] for c in comps}) == 1:
        notes.append("the frame is one flat field of brightness; nothing leads the eye")
        return result
    ys = [c[0] for c in bright[1]]
    xs = [c[1] for c in bright[1]]
    bx, by = (sum(xs) / len(xs) + 0.5) / w, (sum(ys) / len(ys) + 0.5) / h
    result["brightest"] = {"x": round(bx, 3), "y": round(by, 3), "share": round(len(bright[1]) / total, 3)}
    if len(big) < BLOCKS_OK[0]:
        notes.append(f"squinted, the frame is {len(big)} big block; it has no clear light-and-dark structure")
    elif len(big) > BLOCKS_OK[1]:
        notes.append(f"squinted, the frame breaks into {len(big)} big blocks; three or four read at a glance")
    if held < HELD_MIN:
        notes.append(f"only {held:.0%} of the frame sits in big blocks; the rest is small pieces, so it reads as busy")
    if focus is not None:
        fx, fy = float(focus[0]), float(focus[1])
        x0, x1, y0, y1 = min(xs) / w, (max(xs) + 1) / w, min(ys) / h, (max(ys) + 1) / h
        inside = x0 <= fx <= x1 and y0 <= fy <= y1
        near = ((bx - fx) ** 2 + (by - fy) ** 2) ** 0.5 <= NEAR * 2 ** 0.5
        result["on_focus"] = bool(inside or near)
        if not result["on_focus"]:
            notes.append(f"the brightest block is in {_where(bx, by)}, away from the focus in {_where(fx, fy)}; "
                         f"the eye goes to the bright patch first")
    return result


def preview(image, out, scale=6):
    """Save what the squint sees: the four-level picture, enlarged. -> out"""
    grid = levels(image)
    shades = np.array([20, 95, 170, 245], dtype=np.uint8)
    im = Image.fromarray(shades[grid], "L")
    im.resize((im.width * scale, im.height * scale), Image.NEAREST).save(out)
    return out


if __name__ == "__main__":
    import sys

    for path in sys.argv[1:]:
        r = squint(path)
        print(f"{path}: {r['blocks']} blocks, {r['held']:.0%} held, brightest {r['brightest']}"
              + ("" if not r["notes"] else " | " + "; ".join(r["notes"])))
