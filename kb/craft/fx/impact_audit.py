#!/usr/bin/env python3
"""Impact audit: finds every move in a cut that will read as flat (Grace, Dec 19 2026).

    python3 kb/craft/fx/impact_audit.py <cut.mp4> [spec.json] [--sheets <folder>]

quality-gates.md principles 2 and 5: every move picks a lane (fast and heavy, true slow motion, soft, normal); AI takes
drift into the in-between lane, which reads as floating with no force. This scans every frame with optical flow
(OpenCV Farneback on the moving part of the picture) and reports:
  FLOAT      a move of 0.3 s or more at an even, middling speed (neither fast nor slow): bodies drifting, flying or
             sliding with no change of speed. Fix: throw or knockback -> cut out the travel, contact to contact;
             a body moving on its own (fist, turn, step) -> ramp it (speed up the approach, real speed on contact).
  CONTACT    a sharp stop or burst (speed changes by half or more within 3 frames, i.e. a hit, a landing, a slam).
             With a spec: UNMARKED if no hit is within 2 frames of it. Fix with timing first: land the cut on the
             contact frame, a short hit-stop, the take's own sound raised there; a zoom or shake only if that is
             not enough (they soften the frame; editing.md 1c, Dec 22).
  EASE       a move that slows to a stop gradually over 0.35 s+ (a landing, a slide, a hand settling onto the
             ground) with no frame that hits. Fix: cut from the moment of contact to the rest (throw) or speed up the
             settle and put a hit on the stop.
  STATUE     0.4 s or more with almost no movement inside a shot (a held pose reads as a photo).
             Fix: trim it, unless it is a planned hold with something moving in it.
A spec may list "holds": [[take, src_from, src_to], ...] (choice beats, breaths, 亮相); findings inside them are
tagged as planned holds instead of fight moves.
With a spec (build_hunt.py / build_mv.py format) each finding names the segment and the source take and seconds.
Calibrated on the hunt MV (Dec 19): Grace's flat moments (sword push into the birch, palm slam, fist clench,
landing and slide) must all come out FLOAT or STATUE. Thresholds are relative to the cut's own motion, not fixed.
"""
import json, os, subprocess, sys
import numpy as np
import cv2

def frames(path, w=180):
    cap = cv2.VideoCapture(path); fps = cap.get(cv2.CAP_PROP_FPS) or 24; out = []
    while True:
        ok, f = cap.read()
        if not ok: break
        h = int(f.shape[0] * w / f.shape[1]); out.append(cv2.cvtColor(cv2.resize(f, (w, h)), cv2.COLOR_BGR2GRAY))
    return out, fps

def motion(fr):
    m, cut = [0.0], [False]
    for a, b in zip(fr, fr[1:]):
        d = float(np.mean(cv2.absdiff(a, b)))
        flow = cv2.calcOpticalFlowFarneback(a, b, None, 0.5, 3, 15, 3, 5, 1.2, 0)
        mag = np.linalg.norm(flow, axis=2).ravel()
        cam = np.median(mag)                       # whole-frame (camera) motion
        top = np.percentile(mag, 90)               # the moving subject
        m.append(float(max(top - cam, 0) + 0.3 * cam)); cut.append(d > 40)
    return np.array(m), cut

def segmap(spec, n, fps):
    if not spec: return None
    S = json.load(open(spec)); out = []; t = 0
    for i, g in enumerate(S["segs"]):
        d = g[3] if g[0] == "freeze" else (g[2] - g[1]) / g[3]; out.append((t, t + d, i, g)); t += d
    hits = []
    for h in S.get("hits", []):
        st, en, i, g = out[h[0]]; hits.append(st + (h[1] - g[1]) / g[3])
    return out, hits, S

def in_hold(sm, t):
    if not sm: return False
    holds = sm[2].get("holds", [])
    for st, en, i, g in sm[0]:
        if st <= t < en and g[0] != "freeze":
            src = g[1] + (t - st) * g[3]
            return any(g[0] == h[0] and h[1] <= src <= h[2] for h in holds)
    return False

def where(sm, t):
    if not sm: return ""
    for st, en, i, g in sm[0]:
        if st <= t < en:
            if g[0] == "freeze": return f"  [seg {i} freeze {g[1]}]"
            return f"  [seg {i} {g[0]} src {g[1] + (t - st) * g[3]:.2f}s x{g[3]}]"
    return ""

def main(argv):
    path = argv[1]; spec = argv[2] if len(argv) > 2 and not argv[2].startswith("--") else None
    sheets = argv[argv.index("--sheets") + 1] if "--sheets" in argv else None
    fr, fps = frames(path); m, cut = motion(fr); n = len(m); sm = segmap(spec, n, fps)
    sm_ = np.convolve(m, np.ones(3) / 3, mode="same")
    mov = sm_[sm_ > 0.5]; lo, hi = (np.percentile(mov, 35), np.percentile(mov, 92)) if len(mov) else (1, 3)
    shot = np.cumsum(cut)
    if sm:  # planned segment boundaries are cuts too
        b = np.zeros(n, int)
        for st, en, i, g in sm[0]: b[min(n - 1, int(round(st * fps))):] = i
        shot = b * 1000 + shot
    F = []
    # FLOAT: even middling speed for 0.3 s+
    i = 0
    while i < n:
        if not (lo <= sm_[i] <= hi): i += 1; continue
        j = i
        while j + 1 < n and shot[j + 1] == shot[i] and lo <= sm_[j + 1] <= hi: j += 1
        if lo <= sm_[i] <= hi and (j - i + 1) / fps >= 0.3:
            seg = sm_[i:j + 1]; cv = float(np.std(seg) / (np.mean(seg) + 1e-6))
            if cv < 0.35: F.append((i / fps, "FLOAT", f"{(j - i + 1) / fps:.2f}s at an even middling speed (mean {np.mean(seg):.1f}, film band {lo:.1f}-{hi:.1f}, evenness {cv:.2f})", i, j))
        i = j + 1
    # EASE: a move that slows to a stop gradually (a landing, a slide, a hand settling) with no frame that hits
    for k in range(n - 8):
        if sm_[k] < hi * 0.6 or (k and sm_[k - 1] >= hi * 0.6): continue
        j = k
        while j + 1 < n and shot[j + 1] == shot[k] and sm_[j + 1] <= sm_[j] * 1.08 and sm_[j + 1] > max(0.25, 0.12 * hi): j += 1
        dur = (j - k) / fps; drops = [m[x - 1] - m[x] for x in range(k + 1, j + 1)]
        if dur >= 0.35 and sm_[k] - sm_[j] > 0.5 * sm_[k] and (not drops or max(drops) < 0.4 * sm_[k]):
            F.append((k / fps, "EASE", f"{dur:.2f}s slowing from {sm_[k]:.1f} to {sm_[j]:.1f} with no hard stop (reads as drifting to rest)", k, j))
    # CONTACT: sharp change of speed within a shot
    hits = sm[1] if sm else []
    for k in range(3, n - 3):
        if shot[k] != shot[k - 3] or shot[k] != shot[k + 3]: continue
        before, after = np.mean(m[k - 3:k]), np.mean(m[k:k + 3])
        big = max(before, after)
        if big > hi and min(before, after) < 0.5 * big and abs(m[k] - m[k - 1]) == max(abs(m[x] - m[x - 1]) for x in range(k - 2, k + 3)):
            marked = any(abs(h - k / fps) <= 2 / fps for h in hits)
            kind = "stop" if after < before else "burst"
            F.append((k / fps, "CONTACT", f"sharp {kind} ({before:.1f} -> {after:.1f})" + ("" if not sm else (" marked" if marked else " UNMARKED: add a hit here")), k, k))
    # STATUE: almost no movement for 0.4 s+ inside one shot
    still = sm_ < max(0.25, 0.12 * hi); i = 0
    while i < n:
        if not still[i]: i += 1; continue
        j = i
        while j + 1 < n and still[j + 1] and shot[j + 1] == shot[i]: j += 1
        if still[i] and (j - i + 1) / fps >= 0.4 and i > 0 and j < n - int(fps):
            F.append((i / fps, "STATUE", f"{(j - i + 1) / fps:.2f}s with almost no movement", i, j))
        i = j + 1
    F.sort()
    # merge contacts within 4 frames
    out = []
    for f in F:
        if out and f[1] == "CONTACT" and out[-1][1] == "CONTACT" and f[3] - out[-1][4] <= 4: continue
        out.append(f)
    print(f"impact audit: {os.path.basename(path)}  {n} frames  moving band {lo:.1f}-{hi:.1f}")
    for t, kind, note, a, b in out:
        if kind == "CONTACT" and sm and " marked" in note: continue
        tag = "  (planned hold: judge it as a hold, not a fight move)" if kind in ("FLOAT", "STATUE", "EASE") and in_hold(sm, t) else ""
        print(f"{t:6.2f}s  {kind:8s} {note}{where(sm, t)}{tag}")
    if sheets:
        os.makedirs(sheets, exist_ok=True)
        for t, kind, note, a, b in out:
            if kind == "CONTACT" and " marked" in note: continue
            s0 = max(0, a / fps - 0.25); d = (b - a) / fps + 0.5
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s0:.3f}", "-t", f"{d:.3f}", "-i", path, "-vf",
                            f"fps=12,scale=120:-1,drawtext=text='%{{eif\\:(t+{s0:.2f})*100\\:d}}':x=2:y=2:fontsize=12:fontcolor=yellow:box=1:boxcolor=black,tile=12x1",
                            "-frames:v", "1", f"{sheets}/{kind.lower()}-{t:06.2f}.jpg"])

if __name__ == "__main__":
    main(sys.argv)
