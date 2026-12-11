#!/usr/bin/env python3
"""First-pass review scan: every frame of a cut, by number (editing.md section 0c, L089).

    python3 kb/craft/fx/frame_scan.py <cut.mp4> [--sheets <folder>]

Prints, for every frame of the file: hard jumps (cuts or glitches), near-still runs, one-frame flashes and brightness
jumps. With --sheets it also writes a tile sheet at the full frame rate for each flagged window, so the eye looks at
every frame where something happened. Needs ffmpeg and ffprobe on the PATH (Python 3.9 is enough, no packages).
"""
import os
import re
import subprocess
import sys
import tempfile

JUMP = 10.0      # YDIF above this is a cut or a glitch; check each one is a planned cut
STILL = 0.9      # YDIF below this is the same picture
STILL_FRAMES = 6  # a still run this long reads as a photo inside a shot
BRIGHT = 20.0    # brightness change between two frames, on a 0 to 255 scale


def stats(path):
    out = {}
    for key in ("YDIF", "YAVG"):
        f = tempfile.mktemp(suffix=".txt")
        subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf",
                        "scale=180:-1,signalstats,metadata=print:key=lavfi.signalstats.%s:file=%s" % (key, f),
                        "-an", "-f", "null", "-"], check=True)
        out[key] = re.findall(r"pts_time:([\d.]+)\nlavfi.signalstats.%s=([\d.]+)" % key, open(f).read())
        os.remove(f)
    return [(float(t), float(y), float(d)) for (t, y), (_, d) in zip(out["YAVG"], out["YDIF"])]


def scan(frames):
    jumps = [(round(t, 2), round(d)) for t, y, d in frames if d > JUMP]
    runs, s = [], None
    for i, (t, y, d) in enumerate(frames):
        if d < STILL:
            s = i if s is None else s
        else:
            if s is not None and i - s >= STILL_FRAMES:
                runs.append((round(frames[s][0], 2), round(frames[i - 1][0], 2), i - s))
            s = None
    if s is not None and len(frames) - s >= STILL_FRAMES:
        runs.append((round(frames[s][0], 2), round(frames[-1][0], 2), len(frames) - s))
    bright = [(round(frames[i][0], 2), round(frames[i][1] - frames[i - 1][1])) for i in range(1, len(frames))
              if abs(frames[i][1] - frames[i - 1][1]) > BRIGHT]
    return jumps, runs, bright


def sheet(path, folder, name, t0, t1, fps):
    n = max(1, int(round((t1 - t0) * fps)))
    cols = 10
    rows = (n + cols - 1) // cols
    out = os.path.join(folder, name + ".jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % t0, "-t", "%.3f" % (t1 - t0), "-i", path, "-vf",
                    "fps=%s,scale=110:-1,drawtext=text='%%{pts\\:hms}':x=2:y=2:fontsize=11:fontcolor=white:box=1:boxcolor=black@0.6,tile=%dx%d" % (fps, cols, rows),
                    "-frames:v", "1", out], check=True)
    return out


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    path = argv[1]
    fr = stats(path)
    fps = len(fr) / (fr[-1][0] + 1.0 / 30) if fr else 24
    jumps, runs, bright = scan(fr)
    print("%d frames, %.2f s" % (len(fr), fr[-1][0]))
    print("hard jumps (cuts or glitches, check each is planned):", jumps)
    print("near-still runs of %d frames or more:" % STILL_FRAMES, runs)
    print("brightness jumps (flashes):", bright)
    if "--sheets" in argv:
        folder = argv[argv.index("--sheets") + 1]
        os.makedirs(folder, exist_ok=True)
        wins = [(a - 0.1, b + 0.1) for a, b, _ in runs] + [(t - 0.15, t + 0.25) for t, _ in bright]
        for i, (a, b) in enumerate(sorted(wins)):
            print("sheet:", sheet(path, folder, "scan-%02d" % (i + 1), max(0, a), b, round(fps)))


if __name__ == "__main__":
    main(sys.argv)
