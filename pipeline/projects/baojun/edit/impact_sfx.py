#!/usr/bin/env python3
"""Impact sound layer for a montage render (baojun duel G03 impact pass, Dec 4 2026).

Reads the edit file and the render's map.json, finds every hit in film time, and mixes over the render's audio:
  whoosh   rising filtered noise ending on each strike (strength 2 and 3)
  clash    each blade contact's own clash from the Seedance clip, found near the contact and lifted (segments not in
           NO_CLASH). Grace, Dec 4 08:12: picked the clip's own clash over a code-made ring and over no clash (clash test round 1).
  thud     a deep hit, 40 Hz falling to 28 Hz, under strength-3 hits
v3 (Grace, 07:38): the music never stops or dips; it is a steady bed under the hits (BED gain), the freeze holds the picture
only, and each hit sound starts on contact and rings through the held frames.
Usage: python3 edit/impact_sfx.py <render.mp4> <edit.yaml> <out.mp4>
Untested as a kb recipe until Grace judges it (plan: structure/edit-plan-duel-g03.md, Impact pass).
"""
import json
import os
import subprocess
import sys
import wave

import numpy as np
import yaml

RATE = 44100
NO_CLASH = {5, 19, 21}      # the ring, the lotus array, the blade glow: no blade contact
BED = 0.35       # the render's own mix (song, clip sound, engine booms) as a steady bed under the hits


def hits_in_film_time(spec, film_map, fps):
    out = []
    for i, (seg, m) in enumerate(zip(spec["segments"], film_map["segments"])):
        held = 0
        skip = seg.get("skip_hit_effects") or []
        for h in sorted(seg.get("hits") or [], key=lambda x: x["at"]):
            t = m["start"] + h["at"] + held / fps
            out.append((i, t, h["strength"]))
            if "hit_stop" not in skip:
                held += h["strength"] - 1
    return out


def freeze_spans(spec, film_map):
    spans = []
    for seg, m in zip(spec["segments"], film_map["segments"]):
        fz = seg.get("freeze")
        if fz and float(fz.get("dur", 0)) > 0 and not fz.get("keep_sound"):
            a = m["start"] + float(fz["at"])
            spans.append((a, a + float(fz["dur"])))
    return spans


def source_time(seg, at):
    """Segment output time -> source clip time, walking the pieces (speed changes)."""
    for a, b, sp in seg["pieces"]:
        d = (b - a) / sp
        if at <= d:
            return a + at * sp
        at -= d
    return seg["pieces"][-1][1]


def native_clash(src, t, search=(-0.1, 0.15)):
    """The clip's own clash: the loudest 10 ms near the contact, then 0.5 s with a gentle decay, peak-normalised."""
    i0, i1 = int((t + search[0]) * RATE), int((t + search[1]) * RATE)
    w = src[max(i0, 0):i1]
    if len(w) < 441:
        return None
    rms = [np.sqrt(np.mean(w[k:k + 441] ** 2)) for k in range(0, len(w) - 441, 220)]
    peak = max(i0, 0) + int(np.argmax(rms)) * 220
    c = src[max(peak - int(0.03 * RATE), 0): peak + int(0.5 * RATE)].copy()
    c *= np.exp(-np.arange(len(c)) / RATE / 0.35)
    return c / (np.abs(c).max() + 1e-9)


def env(n, attack, decay):
    t = np.arange(n) / RATE
    return np.minimum(1, t / max(attack, 1e-4)) * np.exp(-np.maximum(0, t - attack) / decay)


def whoosh(dur=0.22):
    n = int(dur * RATE)
    rng = np.random.default_rng(7)
    noise = rng.standard_normal(n)
    # sweep a simple one-pole low-pass upward: dark to bright as the blade arrives
    out = np.zeros(n)
    y = 0.0
    for k in range(n):
        a = 0.02 + 0.5 * (k / n) ** 2
        y += a * (noise[k] - y)
        out[k] = y
    shape = (np.arange(n) / n) ** 2.2
    return 0.9 * out * shape / (np.abs(out).max() + 1e-9)


def clash(dur=0.45):
    n = int(dur * RATE)
    t = np.arange(n) / RATE
    partials = [(2350, 1.0, 0.16), (3120, 0.7, 0.12), (4730, 0.5, 0.09), (6210, 0.35, 0.06), (1480, 0.4, 0.22)]
    ring = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in partials)
    rng = np.random.default_rng(3)
    burst = rng.standard_normal(n) * np.exp(-t / 0.012)
    s = 0.55 * ring / np.abs(ring).max() + 0.45 * burst / np.abs(burst).max()
    return s * env(n, 0.001, 0.3)


def thud(dur=0.7):
    n = int(dur * RATE)
    t = np.arange(n) / RATE
    f = 40 - 12 * (t / dur)
    phase = 2 * np.pi * np.cumsum(f) / RATE
    body = np.sin(phase) * np.exp(-t / 0.22)
    click = np.sin(2 * np.pi * 120 * t) * np.exp(-t / 0.015)
    return 0.95 * body + 0.25 * click


def place(track, sound, at, gain):
    i = int(at * RATE)
    if i < 0:
        sound, i = sound[-i:], 0
    j = min(len(track), i + len(sound))
    if j > i:
        track[i:j] += gain * sound[: j - i]


def main(render, spec_path, out):
    spec = yaml.safe_load(open(spec_path, encoding="utf-8"))
    film_map = json.load(open(render[:-4] + ".map.json", encoding="utf-8"))
    fps = film_map.get("fps", 30)
    length = float(film_map["length"])
    layer = np.zeros(int((length + 1) * RATE))
    hits = hits_in_film_time(spec, film_map, fps)
    clip = spec["segments"][0]["clip"]
    src_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(spec_path))), "media", "clips", clip)
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", src_path, "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    src = np.frombuffer(pcm, dtype=np.int16).astype(float) / 32768
    w, c, th = whoosh(), clash(), thud()
    for seg_i, t, s in hits:
        if s >= 2:
            place(layer, w, t - len(w) / RATE + 0.01, 0.8 if s == 2 else 1.0)
        if seg_i not in NO_CLASH:
            seg = spec["segments"][seg_i]
            hit_at = t - film_map["segments"][seg_i]["start"]
            nc = native_clash(src, source_time(seg, hit_at))
            place(layer, nc if nc is not None else c, t - 0.03, 0.6 if s == 1 else 0.9 if s == 2 else 1.1)
        if s == 3:
            place(layer, th, t, 1.6)
    layer = np.tanh(layer)   # soft clip: loud hits saturate instead of cracking
    sfx = render[:-4] + ".sfx.wav"
    with wave.open(sfx, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((layer * 32767 * 0.9).astype(np.int16).tobytes())
    fg = (f"[0:a]volume={BED}[m];[1:a]aformat=channel_layouts=stereo,atrim=duration={length:.3f}[s];"
          f"[m][s]amix=inputs=2:duration=first:normalize=0,volume=2.3,alimiter=limit=0.66:level=false[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", render, "-i", sfx, "-filter_complex", fg,
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out], check=True)
    for seg_i, t, s in hits:
        print(f"seg{seg_i:02d} {t:6.2f}s strength {s}")
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
