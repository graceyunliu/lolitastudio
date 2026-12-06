#!/usr/bin/env python3
"""Tier-B shot: one still + code-only weather. Push-in, 3 rain layers, rising steam,
lightning flashes, ember pulse, grain. Writes an H.264 mp4 (no audio).

usage: tierb_weather.py still.png out.mp4 --face X Y --ember X Y [--sec 5] [--size 1080x1920]
(face/ember in source-image pixels)"""
import argparse, subprocess
import numpy as np, cv2

ap = argparse.ArgumentParser()
ap.add_argument("still"); ap.add_argument("out")
ap.add_argument("--face", nargs=2, type=float, required=True)
ap.add_argument("--ember", nargs=2, type=float)
ap.add_argument("--sec", type=float, default=5.0)
ap.add_argument("--fps", type=int, default=30)
ap.add_argument("--size", default="1080x1920")
ap.add_argument("--push", type=float, default=0.12, help="zoom amount over the shot")
ap.add_argument("--flashes", default="1.5,3.7")
a = ap.parse_args()
W, H = map(int, a.size.split("x"))
rng = np.random.default_rng(7)

src = cv2.imread(a.still, cv2.IMREAD_COLOR).astype(np.float32) / 255.0
sh, sw = src.shape[:2]
# scale so the starting (widest) crop of W*(1+push) x H*(1+push) fits
s = max(W * (1 + a.push) / sw, H * (1 + a.push) / sh)
big = cv2.resize(src, (int(sw * s), int(sh * s)), interpolation=cv2.INTER_LANCZOS4)
bh, bw = big.shape[:2]
fx, fy = a.face[0] * s, a.face[1] * s
ex, ey = (a.ember[0] * s, a.ember[1] * s) if a.ember else (None, None)


def rain_tex(n, length, thick, blur, alpha, w, h):
    t = np.zeros((h, w), np.float32)
    for _ in range(n):
        x, y = rng.integers(0, w), rng.integers(0, h)
        L = int(rng.uniform(0.6, 1.4) * length)
        dx = int(L * 0.12)
        cv2.line(t, (x, y), (x + dx, y + L), float(rng.uniform(0.5, 1.0)), thick, cv2.LINE_AA)
    t = cv2.GaussianBlur(t, (0, 0), blur)
    t = np.vstack([t, t])  # tile vertically for scrolling
    return t * alpha

layers = [  # (texture, speed px/frame)
    (rain_tex(900, 36, 1, 0.7, 0.20, W, H), 34),    # far: thin, dim
    (rain_tex(260, 80, 1, 1.1, 0.26, W, H), 58),    # mid
    (rain_tex(22, 240, 4, 4.0, 0.22, W, H), 95),    # near: few, thick, out of focus
]

# steam: soft noise volumes that drift up and dissolve
def noise(w, h, scale):
    n = rng.random((h // scale + 2, w // scale + 2)).astype(np.float32)
    n = cv2.resize(n, (w, h * 2), interpolation=cv2.INTER_CUBIC)
    return cv2.GaussianBlur(n, (0, 0), scale * 0.6)
steamA, steamB = noise(W, H, 90), noise(W, H, 50)
yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
steam_mask = np.clip(1 - np.abs(yy - 0.62) / 0.38, 0, 1) ** 1.5  # strongest around shoulders/torso
xx = np.linspace(-1, 1, W, dtype=np.float32)[None, :]
steam_mask = steam_mask * np.clip(1.15 - 0.6 * np.abs(xx), 0, 1)

vign = np.clip(1.25 - 0.55 * (xx ** 2 + ((yy - 0.45) * 1.6) ** 2), 0.55, 1.0)[..., None]
flash_t = [float(x) for x in a.flashes.split(",") if x]
N = int(a.sec * a.fps)

proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                         "-r", str(a.fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                         "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
for i in range(N):
    t = i / a.fps
    p = i / max(N - 1, 1)
    ease = p * p * (3 - 2 * p)
    z = 1 + a.push * (1 - ease)              # crop scale: wide -> tight
    cw, ch = W * z, H * z
    cx = np.clip(fx, cw / 2, bw - cw / 2); cy = np.clip(fy + ch * 0.12, ch / 2, bh - ch / 2)
    M = np.float32([[W / cw, 0, -(cx - cw / 2) * W / cw], [0, H / ch, -(cy - ch / 2) * H / ch]])
    f = cv2.warpAffine(big, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    # lightning: fast attack, flicker, decay
    fl = 0.0
    for t0 in flash_t:
        d = t - t0
        if 0 <= d < 0.6:
            fl = max(fl, (1.0 if d < 0.05 else 0.35 if d < 0.1 else 0.8 if d < 0.14 else np.exp(-(d - 0.14) * 7)))
    if fl > 0:
        cool = np.array([1.0, 0.92, 0.80], np.float32)  # BGR: bluish
        f = f + fl * (0.25 * cool + 0.55 * f * cool)
    # ember pulse on the brow mark
    if ex is not None:
        k = 1 + a.push * (1 - ease)
        sx = (ex - (cx - cw / 2)) * W / cw; sy = (ey - (cy - ch / 2)) * H / ch
        g = np.exp(-(((np.arange(W)[None, :] - sx) / 7) ** 2 + ((np.arange(H)[:, None] - sy) / 30) ** 2)).astype(np.float32)
        pulse = 0.18 + 0.22 * np.sin(t * 2.4) ** 2
        f = f + (pulse * g)[..., None] * np.array([0.25, 0.55, 1.0], np.float32)
    # steam (screen blend), rising
    off = int(t * 60) % H
    st = (steamA[H - off:2 * H - off] * 0.6 + steamB[(H - int(t * 95) % H):(2 * H - int(t * 95) % H)] * 0.4)
    st = np.clip((st - 0.40) * 2.4, 0, 1) * steam_mask * 0.7
    f = 1 - (1 - f) * (1 - st[..., None] * np.array([0.92, 0.95, 0.97], np.float32))
    # rain (additive, slightly blue)
    for tex, spd in layers:
        o = int(i * spd) % H
        r = tex[H - o:2 * H - o]
        lum = f.mean(axis=2)
        vis = np.clip(1.15 - lum * 1.4, 0.25, 1.0)  # rain reads against dark areas, not on the lit face
        f = f + (r * vis * (1 + 1.2 * fl))[..., None] * np.array([1.0, 0.97, 0.9], np.float32)
    f = f * vign
    f = f + rng.normal(0, 0.018, (H, W, 1)).astype(np.float32)  # grain
    proc.stdin.write((np.clip(f, 0, 1) * 255).astype(np.uint8).tobytes())
proc.stdin.close(); proc.wait()
print(a.out)
