"""Finishing pass for an AI fight clip: speed ramps, hit-stops, impact frames,
shake, zoom punch, then a film grade, grain and a low boom on each hit.
Usage: python3 finish.py <frames_dir> <src.wav> <out.mp4>
"""
import sys, subprocess, numpy as np, cv2, wave

FR, SRC_WAV, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
FPS = 24
W, H = 1280, 720

# (start_s, end_s, speed) over the source timeline. >1 = faster.
SEGMENTS = [
    (0.00, 1.88, 1.6),   # opening hold: push through it
    (1.88, 2.88, 1.6),   # dash blur: shorter wipe
    (2.88, 5.25, 1.0),   # first clash + exchange: real time
    (5.25, 6.00, 1.15),  # low angle sweep
    (6.00, 7.00, 1.5),   # big tree wide: was slow
    (7.00, 9.00, 1.15),  # ring + spin clashes
    (9.00, 9.88, 1.4),   # trunk wipe + drop
    (9.88, 10.50, 1.0),  # pillar strike
    (10.50, 12.30, 1.35),# standoff: keep it, but tighter
    (12.30, 13.00, 1.0), # red burst
    (13.00, 16.30, 1.7), # kneel / stand: was 3 s of stillness
    (16.30, 18.00, 1.2), # leaf + ink
]
# hits on the source timeline: (time_s, strength 1..3)
HITS = [(3.00, 3), (3.50, 1), (4.00, 1), (4.38, 1), (4.62, 3), (5.25, 2),
        (8.00, 2), (8.38, 1), (8.75, 1), (10.00, 3), (12.38, 3)]

n_src = len(__import__('os').listdir(FR))
def src_frame(i):
    i = max(0, min(n_src - 1, i))
    return cv2.imread(f"{FR}/{i+1:04d}.jpg")

# 1. build the output frame list: (src_index, hit_strength_if_contact)
seq = []          # list of (src_idx, tag) ; tag: None or ('hit', strength, k)
audio_map = []    # (out_start_s, src_start_s, src_end_s, speed) for audio
hit_frames = {round(t * FPS): s for t, s in HITS}
for a, b, sp in SEGMENTS:
    audio_map.append((len(seq) / FPS, a, b, sp))
    t = a
    while t < b - 1e-6:
        i = int(round(t * FPS))
        # a hit inside this step?
        for hi, s in hit_frames.items():
            if abs(hi - i) <= (sp - 1) * 0.5 + 0.5 and ('used', hi) not in seq:
                seq.append(('used', hi))  # marker so a hit fires once
                seq.append((hi, ('hit', s)))
                for k in range(s - 1):          # hit-stop: hold the contact frame
                    seq.append((hi, ('hold', s)))
                break
        else:
            seq.append((i, None))
        t += sp / FPS
seq = [x for x in seq if x[0] != 'used']

# 2. per-frame camera: shake + zoom punch decaying after each hit
n = len(seq)
zoom = np.full(n, 1.05); dx = np.zeros(n); dy = np.zeros(n); flash = np.zeros(n)
hit_out = []
rng = np.random.default_rng(7)
for j, (_, tag) in enumerate(seq):
    if tag and tag[0] == 'hit':
        s = tag[1]; hit_out.append((j / FPS, s))
        flash[j] = [0, .55, .8, 1.0][s]
        if j + 1 < n: flash[j + 1] = max(flash[j + 1], [0, .15, .35, .5][s])
        for k in range(0, 8):
            if j + k >= n: break
            decay = (1 - k / 8) ** 2
            zoom[j + k] = max(zoom[j + k], 1.05 + [0, .03, .06, .10][s] * decay)
            amp = [0, 6, 12, 20][s] * decay
            dx[j + k] += rng.uniform(-amp, amp); dy[j + k] += rng.uniform(-amp, amp)

def frame_out(j):
    i, tag = seq[j]
    f = src_frame(i).astype(np.float32)
    z = zoom[j]
    cw, ch = W / z, H / z
    cx = W / 2 + dx[j]; cy = H / 2 + dy[j]
    x0 = int(np.clip(cx - cw / 2, 0, W - cw)); y0 = int(np.clip(cy - ch / 2, 0, H - ch))
    f = cv2.resize(f[y0:y0 + int(ch), x0:x0 + int(cw)], (W, H), interpolation=cv2.INTER_CUBIC)
    if flash[j] > 0:   # impact frame: blow out toward white, keep the shapes
        a = flash[j]
        f = f * (1 + 2.5 * a) + 255 * 0.6 * a
    return np.clip(f, 0, 255).astype(np.uint8)

# 3. audio: retime per segment with atempo, silence on holds, boom on hits
def atempo_chain(sp):
    parts = []
    while sp > 2.0: parts.append('atempo=2.0'); sp /= 2
    parts.append(f'atempo={sp:.4f}')
    return ','.join(parts)
filters, labels = [], []
for k, (o, a, b, sp) in enumerate(audio_map):
    filters.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,{atempo_chain(sp)}[s{k}]")
    labels.append(f"[s{k}]")
filters.append(f"{''.join(labels)}concat=n={len(labels)}:v=0:a=1[voice]")
# boom track
sr = 48000; dur = n / FPS
boom = np.zeros(int(sr * dur) + sr)
for t, s in hit_out:
    L = int(sr * 0.45); tt = np.arange(L) / sr
    env = np.exp(-tt * 9)
    sig = (np.sin(2 * np.pi * (55 - 20 * tt) * tt) + 0.5 * rng.standard_normal(L) * np.exp(-tt * 40)) * env
    st = int(t * sr); boom[st:st + L] += sig[:len(boom) - st] * [0, .35, .6, .9][s]
boom = np.clip(boom, -1, 1)
with wave.open('boom.wav', 'wb') as wv:
    wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(sr)
    wv.writeframes((boom * 32000).astype(np.int16).tobytes())
filters.append("[voice][1:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[aout]")
subprocess.run(['/usr/bin/ffmpeg', '-v', 'error', '-y', '-i', SRC_WAV, '-i', 'boom.wav', '-filter_complex', ';'.join(filters),
                '-map', '[aout]', '-t', f'{dur:.3f}', 'mix.wav'], check=True)

# 4. encode with the grade: S-curve contrast, crushed blacks, grain, vignette, sharpen
grade = ("curves=all='0/0.02 0.08/0.04 0.5/0.48 0.85/0.93 1/1',"
         "eq=saturation=0.88,unsharp=5:5:0.6,noise=alls=9:allf=t,vignette=PI/5,format=yuv420p")
enc = subprocess.Popen(['/usr/bin/ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                        '-r', str(FPS), '-i', '-', '-i', 'mix.wav', '-vf', grade, '-c:v', 'libx264', '-crf', '17',
                        '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-af', 'apad', '-t', f'{n/FPS:.3f}', OUT], stdin=subprocess.PIPE)
for j in range(n):
    enc.stdin.write(frame_out(j).tobytes())
enc.stdin.close(); enc.wait()
print('frames', n, 'seconds', round(n / FPS, 2), 'hits', len(hit_out))
