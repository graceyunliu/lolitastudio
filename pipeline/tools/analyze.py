#!/usr/bin/env python3
"""Measure a project's clips for the edit (layer 1 of the automated edit loop).

    python3 tools/analyze.py <project> [clip ...]

Writes projects/<id>/media/qc/material.json. Per clip, sampled at 10 fps on a small frame:
motion (optical flow, camera and subject), pan/tilt/zoom direction, change between frames,
detail (sharpness), uniformity (mist, white, black fills), faces, warmth and brightness.
Then a summary: dead stretches, peak moments, occlusion moments, the camera move per stretch,
and how well each clip's last frame matches every other clip's first frame (match cuts).
Numbers only; the Editor decides. See kb/craft/editing.md section 0.
"""
import glob, json, os, sys
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(os.path.dirname(HERE), "projects")
FPS, W, H = 10, 180, 320
try:  # face finder is optional (OpenCV 5 builds may not ship the Haar cascades)
    CASCADE = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
except Exception:
    CASCADE = None


def frames(path):
    cap = cv2.VideoCapture(path)
    src = cap.get(cv2.CAP_PROP_FPS) or 30
    step, i = src / FPS, 0
    nxt = 0.0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if i >= nxt - 1e-6:
            yield i / src, f
            nxt += step
        i += 1


def smooth(a, k=5):
    a = np.asarray(a, float)
    if len(a) < k:
        return a
    return np.convolve(np.pad(a, (k // 2, k // 2), mode="edge"), np.ones(k) / k, mode="valid")


def runs(mask, t, min_len):
    out, start = [], None
    for k, m in enumerate(list(mask) + [False]):
        if m and start is None:
            start = k
        if not m and start is not None:
            if t[k - 1] - t[start] + 1 / FPS >= min_len:
                out.append([round(t[start], 2), round(t[k - 1] + 1 / FPS, 2)])
            start = None
    return out


def measure(path):
    rows, prev, first, last = [], None, None, None
    yy, xx = np.mgrid[0:H, 0:W]
    rx, ry = (xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)
    for k, (t, f) in enumerate(frames(path)):
        small = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        r = {"t": round(t, 2)}
        if prev is not None:
            fl = cv2.calcOpticalFlowFarneback(prev, g, None, 0.5, 3, 15, 3, 5, 1.2, 0)
            fx, fy = fl[..., 0], fl[..., 1]
            r["motion"] = float(np.mean(np.hypot(fx, fy)))
            r["pan"] = float(np.mean(fx))
            r["tilt"] = float(np.mean(fy))
            r["zoom"] = float(np.mean(fx * rx + fy * ry))
            r["change"] = float(np.mean(cv2.absdiff(prev, g)))
        else:
            r.update(motion=0.0, pan=0.0, tilt=0.0, zoom=0.0, change=0.0)
        r["detail"] = float(cv2.Laplacian(g, cv2.CV_64F).var())
        r["spread"] = float(np.std(g))
        b, gg, rr = [float(np.mean(small[..., c])) for c in range(3)]
        r["warm"] = rr - b
        r["luma"] = 0.3 * rr + 0.59 * gg + 0.11 * b
        if k % 5 == 0 and CASCADE is not None:
            big = cv2.cvtColor(cv2.resize(f, (360, 640), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
            r["faces"] = int(len(CASCADE.detectMultiScale(big, 1.1, 5, minSize=(28, 28))))
        rows.append(r)
        if first is None:
            first = g.copy()
        last = g.copy()
        prev = g
    if rows:
        rows[0]["motion"] = rows[1]["motion"] if len(rows) > 1 else 0.0
    return rows, first, last


def summarize(rows, film_med):
    t = np.array([r["t"] for r in rows])
    mo = smooth([r["motion"] for r in rows])
    ch = smooth([r["change"] for r in rows])
    det = smooth([r["detail"] for r in rows])
    spr = smooth([r["spread"] for r in rows])
    s = {"duration": round(float(t[-1] + 1 / FPS), 2) if len(t) else 0}
    s["dead"] = runs(mo < 0.35 * film_med, t, 0.7)
    # peaks: local maxima of motion + change, at least 1 s apart, top 3
    score = mo / (np.median(mo) + 1e-6) + ch / (np.median(ch) + 1e-6)
    cand = [k for k in range(2, len(score) - 2) if score[k] == max(score[k - 2:k + 3])]
    cand.sort(key=lambda k: -score[k])
    peaks = []
    for k in cand:
        if all(abs(t[k] - p["t"]) >= 1.0 for p in peaks):
            peaks.append({"t": round(float(t[k]), 2), "score": round(float(score[k]), 2)})
        if len(peaks) == 3:
            break
    s["peaks"] = sorted(peaks, key=lambda p: p["t"])
    # occlusions: detail or spread falls well below the clip's own median (mist, white, a foreground sweep)
    occ = (det < 0.45 * np.median(det)) | (spr < 0.5 * np.median(spr))
    s["occlusions"] = runs(occ, t, 0.2)
    # camera move per stretch (1 s windows)
    moves = []
    pan, tilt, zoom = (smooth([r[k] for r in rows], 9) for k in ("pan", "tilt", "zoom"))
    for a in np.arange(0, s["duration"], 1.0):
        idx = (t >= a) & (t < a + 1.0)
        if not idx.any():
            continue
        p, ti, z, m = pan[idx].mean(), tilt[idx].mean(), zoom[idx].mean(), mo[idx].mean()
        if m < 0.35 * film_med:
            lab = "still"
        else:
            comp = {"pan right" if p < 0 else "pan left": abs(p), "rise" if ti > 0 else "descend": abs(ti),
                    "push in" if z > 0 else "pull out": abs(z) * 2}
            lab = max(comp, key=comp.get) if max(comp.values()) > 0.25 * m else "subject motion"
        if moves and moves[-1]["move"] == lab:
            moves[-1]["to"] = round(float(a + 1.0), 1)
        else:
            moves.append({"from": round(float(a), 1), "to": round(float(a + 1.0), 1), "move": lab})
    s["moves"] = moves
    f = [r for r in rows if "faces" in r and r["faces"]]
    s["faces"] = [r["t"] for r in f]
    s["warm"] = round(float(np.mean([r["warm"] for r in rows])), 1)
    s["luma"] = round(float(np.mean([r["luma"] for r in rows])), 1)
    return s


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    pid = sys.argv[1]
    d = os.path.join(PROJ, pid)
    clips = sys.argv[2:] or sorted(os.path.basename(p) for p in glob.glob(os.path.join(d, "media", "clips", "*.mp4")))
    data, firsts, lasts = {}, {}, {}
    for c in clips:
        rows, fi, la = measure(os.path.join(d, "media", "clips", c))
        data[c] = {"rows": rows}
        firsts[c], lasts[c] = fi, la
    film_med = float(np.median([r["motion"] for c in data for r in data[c]["rows"]]))
    for c in data:
        data[c]["summary"] = summarize(data[c]["rows"], film_med)
    match = []
    for a in clips:
        for b in clips:
            if a != b and lasts[a] is not None and firsts[b] is not None:
                sim = 1 - float(np.mean(cv2.absdiff(lasts[a], firsts[b]))) / 255
                match.append({"out_of": a, "into": b, "similarity": round(sim, 3)})
    match.sort(key=lambda m: -m["similarity"])
    out = {"project": pid, "fps": FPS, "film_median_motion": round(film_med, 3), "clips": data, "match_cuts": match[:8]}
    os.makedirs(os.path.join(d, "media", "qc"), exist_ok=True)
    p = os.path.join(d, "media", "qc", "material.json")
    json.dump(out, open(p, "w"), indent=1)
    for c in clips:
        s = data[c]["summary"]
        print(f"{c[:6]:7s} {s['duration']:5.1f}s warm{s['warm']:+.0f} dead={s['dead']} peaks={[p['t'] for p in s['peaks']]} "
              f"occl={s['occlusions'][:4]} faces={s['faces'][:6]}")
        print("        moves:", "; ".join(f"{m['from']:.0f}-{m['to']:.0f} {m['move']}" for m in s["moves"]))
    print("match cuts:", [(m["out_of"][:6], m["into"][:6], m["similarity"]) for m in match[:4]])
    print(p)


if __name__ == "__main__":
    main()
