#!/usr/bin/env python3
"""Song measure (auto-edit R3, Nov 30 2026): tempo, beats, half-beats and the loudness curve of a song section, with
ffmpeg and plain Python (Studio's own Python 3.9; no numpy, no librosa, nothing to install).

    python3 bin/song.py <audio or video file> [--offset S] [--duration S] [--json]

It follows librosa's onset_strength and beat_track (0.10, default settings) step by step, so its beats are the ones the
jiuweihu4 analysis got from librosa: mel spectrogram (2048-point FFT, hop 512 at 22050 Hz, 128 mel bands, dB), the
rise in each band summed into an onset curve, the tempo from the averaged autocorrelation (weighted towards 120 bpm),
the beats by dynamic programming (Ellis 2007), weak beats at the ends trimmed. Beats are kept as times, never a grid,
since a song's tempo drifts. Loudness: RMS in decibels at 10 Hz, smoothed over 1 s; the loudest stretch is the 6 s with
the highest mean.
"""
import array
import cmath
import json
import math
import os
import subprocess
import sys
import studio_config

SR = 22050
N_FFT = 2048
HOP = 512
N_MELS = 128
VERSION = 2


def decode(path, ffmpeg="ffmpeg", offset=0.0, duration=None):
    """Mono samples at 22050 Hz as floats in -1..1 (any audio or video file ffmpeg can read)."""
    cmd = [ffmpeg, "-v", "error", "-nostdin"] + (["-ss", str(offset)] if offset else []) + ["-i", path] + \
          (["-t", str(duration)] if duration else []) + ["-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-acodec", "pcm_s16le", "-"]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode:
        raise RuntimeError("ffmpeg could not read the sound: " + r.stderr.decode("utf-8", "replace")[-400:])
    a = array.array("h")
    a.frombytes(r.stdout[: len(r.stdout) // 2 * 2])
    if sys.byteorder != "little":
        a.byteswap()
    return [x / 32768.0 for x in a]


_TW = {}


def fft(a):
    """Iterative radix-2 FFT (complex list, length a power of two)."""
    n = len(a)
    if n not in _TW:
        bits = n.bit_length() - 1
        rev = [int(format(i, "0%db" % bits)[::-1], 2) for i in range(n)]
        _TW[n] = (rev, [cmath.exp(-2j * math.pi * k / n) for k in range(n // 2)])
    rev, tw = _TW[n]
    a = [a[r] for r in rev]
    size = 2
    while size <= n:
        half, step = size // 2, n // size
        tws = tw[::step][:half]
        for start in range(0, n, size):
            for k in range(half):
                i = start + k
                j = i + half
                t = a[j] * tws[k]
                u = a[i]
                a[i] = u + t
                a[j] = u - t
        size *= 2
    return a


def _hz_to_mel(f):
    f_sp, min_log_hz, min_log_mel, logstep = 200.0 / 3, 1000.0, 15.0, math.log(6.4) / 27.0
    return f / f_sp if f < min_log_hz else min_log_mel + math.log(f / min_log_hz) / logstep


def _mel_to_hz(m):
    f_sp, min_log_hz, min_log_mel, logstep = 200.0 / 3, 1000.0, 15.0, math.log(6.4) / 27.0
    return f_sp * m if m < min_log_mel else min_log_hz * math.exp(logstep * (m - min_log_mel))


def mel_filters():
    """librosa.filters.mel(sr=22050, n_fft=2048, n_mels=128), Slaney scale and norm, as sparse rows (start bin, weights)."""
    nb = 1 + N_FFT // 2
    freqs = [SR / 2 * i / (nb - 1) for i in range(nb)]
    lo, hi = _hz_to_mel(0.0), _hz_to_mel(SR / 2.0)
    mel_f = [_mel_to_hz(lo + (hi - lo) * i / (N_MELS + 1)) for i in range(N_MELS + 2)]
    rows = []
    for m in range(N_MELS):
        a, b, c = mel_f[m], mel_f[m + 1], mel_f[m + 2]
        enorm = 2.0 / (c - a)
        w = []
        start = None
        for k, f in enumerate(freqs):
            v = max(0.0, min((f - a) / (b - a), (c - f) / (c - b)))
            if v > 0:
                if start is None:
                    start = k
                w.append(v * enorm)
            elif start is not None:
                break
        rows.append((start or 0, w))
    return rows


def mel_db(y):
    """Mel power spectrogram in dB (frames x 128), librosa's defaults: centred frames padded with zeros, periodic Hann."""
    pad = N_FFT // 2
    y = [0.0] * pad + y + [0.0] * pad
    T = 1 + (len(y) - N_FFT) // HOP
    win = [0.5 - 0.5 * math.cos(2 * math.pi * n / N_FFT) for n in range(N_FFT)]
    fb = mel_filters()
    S = []
    for t in range(T):
        s = t * HOP
        X = fft([y[s + n] * win[n] for n in range(N_FFT)])
        P = [(z.real * z.real + z.imag * z.imag) for z in X[: N_FFT // 2 + 1]]
        S.append([sum(w * P[k0 + i] for i, w in enumerate(ws)) for k0, ws in fb])
    db = [[10.0 * math.log10(max(1e-10, v)) for v in row] for row in S]
    top = max(max(r) for r in db) - 80.0
    return [[max(v, top) for v in r] for r in db]


def onset_strength(db):
    """librosa.onset.onset_strength as beat_track calls it: the median rise across mel bands, lag 1, shifted by
    lag + n_fft // (2 * hop)."""
    T = len(db)
    flux = []
    for t in range(1, T):
        v = sorted(max(0.0, x - y) for x, y in zip(db[t], db[t - 1]))
        n = len(v)
        flux.append(v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2)
    env = [0.0] * (1 + N_FFT // (2 * HOP)) + flux
    return env[:T]


def _std(x):
    m = sum(x) / len(x)
    return math.sqrt(sum((v - m) ** 2 for v in x) / max(len(x) - 1, 1))


def tempo(env, start_bpm=120.0, std_bpm=1.0, win=384, max_tempo=320.0):
    """librosa.feature.tempo: the mean autocorrelation tempogram (384-frame Hann windows, each scaled to its peak),
    weighted by a log-normal prior around 120 bpm. Returns bpm and the lag in frames."""
    T = len(env)
    half = win // 2
    # linear ramp padding to zero at both ends, as librosa pads the onset curve
    left = [env[0] * i / half for i in range(half)] if T else []
    right = [env[-1] * (half - 1 - i) / half for i in range(half)] if T else []
    x = left + env + right
    hann = [0.5 - 0.5 * math.cos(2 * math.pi * n / win) for n in range(win)]
    nfft = 1
    while nfft < 2 * win:
        nfft *= 2
    acc = [0.0] * win
    for t in range(T):
        seg = [x[t + n] * hann[n] for n in range(win)]
        F = fft([complex(v) for v in seg] + [0j] * (nfft - win))
        ac = fft([complex(z.real * z.real + z.imag * z.imag) for z in F])
        r = [ac[k].real / nfft for k in range(win)]
        mx = max(abs(v) for v in r) or 1.0
        for k in range(win):
            acc[k] += r[k] / mx
    tg = [v / max(T, 1) for v in acc]
    best, bl = -1e18, 1
    for lag in range(1, win):
        bpm = 60.0 * SR / (HOP * lag)
        if bpm > max_tempo:
            continue
        prior = -0.5 * ((math.log2(bpm) - math.log2(start_bpm)) / std_bpm) ** 2
        s = math.log1p(1e6 * max(tg[lag], 0.0)) + prior
        if s > best:
            best, bl = s, lag
    return 60.0 * SR / (HOP * bl), bl


def beat_track(env, bpm, tightness=100.0):
    """librosa.beat.beat_track's dynamic programme: frames of the beats."""
    if not any(env):
        return []
    fft_res = SR / HOP
    period = round(60.0 * fft_res / bpm)
    sd = _std(env) or 1.0
    on = [v / sd for v in env]
    w = [math.exp(-0.5 * (i * 32.0 / period) ** 2) for i in range(-period, period + 1)]
    T = len(on)
    local = []
    for t in range(T):          # convolve 'same'
        s = 0.0
        for j, wv in enumerate(w):
            k = t + period - j
            if 0 <= k < T:
                s += on[k] * wv
        local.append(s)
    window = list(range(-2 * period, -int(round(period / 2.0)) + 1))
    txwt = [-tightness * (math.log(-x / period)) ** 2 for x in window]
    thresh = 0.01 * max(local)
    cum = [0.0] * T
    back = [-1] * T
    first = True
    for i, sc in enumerate(local):
        z = max(0, min(-window[0], len(window)))
        cand = txwt[:]
        for k in range(z, len(window)):
            cand[k] += cum[window[k]]
        bi = max(range(len(cand)), key=lambda k: cand[k])
        cum[i] = sc + cand[bi]
        if first and sc < thresh:
            back[i] = -1
        else:
            back[i] = window[bi]
            first = False
        window = [x + 1 for x in window]
    # last beat: the last local maximum of the cumulative score above half the median of the maxima
    maxes = [i for i in range(T) if (i == 0 or cum[i] > cum[i - 1]) and (i == T - 1 or cum[i] >= cum[i + 1])]
    vals = sorted(cum[i] for i in maxes)
    med = (vals[len(vals) // 2] if len(vals) % 2 else (vals[len(vals) // 2 - 1] + vals[len(vals) // 2]) / 2) if vals else 0.0
    cands = [i for i in maxes if cum[i] * 2 > med]
    if not cands:
        return []
    beats = [max(cands)]
    while back[beats[-1]] >= 0:
        beats.append(back[beats[-1]])
    beats.reverse()
    # trim weak beats at the ends (smoothed local score under half its RMS), librosa's slice included
    lb = [local[b] for b in beats]
    hw = [0.0, 0.5, 1.0, 0.5, 0.0]
    sm = []
    for i in range(len(lb)):
        s = 0.0
        for j, wv in enumerate(hw):
            k = i + 2 - j
            if 0 <= k < len(lb):
                s += lb[k] * wv
        sm.append(s)
    thr = 0.5 * math.sqrt(sum(v * v for v in sm) / len(sm))
    valid = [i for i, v in enumerate(sm) if v > thr]
    return beats[min(valid):max(valid)] if valid else []


def loudness(y, rate=10):
    step = SR // rate
    db = []
    for i in range(0, len(y) - step + 1, step):
        e = sum(v * v for v in y[i:i + step]) / step
        db.append(round(10 * math.log10(e + 1e-10), 2))
    k = rate // 2
    sm = []
    for i in range(len(db)):
        w = db[max(0, i - k): i + k + 1]
        sm.append(round(sum(w) / len(w), 2))
    return sm


def loudest(sm, rate=10, span=6.0):
    n = int(span * rate)
    if len(sm) <= n:
        return [0.0, round(len(sm) / rate, 2)]
    run = sum(sm[:n])
    best, bi = run, 0
    for i in range(1, len(sm) - n + 1):
        run += sm[i + n - 1] - sm[i - 1]
        if run > best:
            best, bi = run, i
    return [round(bi / rate, 2), round((bi + n) / rate, 2)]


def measure(path, ffmpeg="ffmpeg", offset=0.0, duration=None):
    """Everything the planner needs from a song section, as plain data (edit/song.json)."""
    y = decode(path, ffmpeg, offset, duration)
    env = onset_strength(mel_db(y))
    bpm, lag = tempo(env)
    fr = beat_track(env, bpm)
    beats = [round(f * HOP / SR, 3) for f in fr]
    sm = loudness(y)
    return {"file": os.path.basename(path), "offset": offset, "duration": round(len(y) / SR, 3), "measure_version": VERSION,
            "tempo": round(bpm, 1), "beats": beats, "half_beats": [round((a + b) / 2, 3) for a, b in zip(beats, beats[1:])],
            "loudness_db": sm, "loudness_rate": 10, "loudest": loudest(sm)}


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    off = float(argv[argv.index("--offset") + 1]) if "--offset" in argv else 0.0
    du = float(argv[argv.index("--duration") + 1]) if "--duration" in argv else None
    m = measure(argv[1], studio_config.get("FFMPEG", "ffmpeg"), off, du)
    if "--json" in argv:
        print(json.dumps(m))
    else:
        print(f"{m['tempo']} bpm, {len(m['beats'])} beats from {m['beats'][0] if m['beats'] else '-'} s, loudest {m['loudest'][0]} to {m['loudest'][1]} s")


if __name__ == "__main__":
    main(sys.argv)
