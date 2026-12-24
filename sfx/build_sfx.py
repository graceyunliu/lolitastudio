#!/usr/bin/env python3
"""Rebuilds the sfx library: cuts from our own clips (CUTS), code-made sounds (MADE) and picks from two free Kenney packs (KENNEY, zips in _kenney/, CC0). Needs numpy, scipy, ffmpeg.
Usage: python3 sfx/build_sfx.py            Writes the wavs, sources.csv. Never put these in `music source/` (Studio scans it as songs)."""
import csv, os, subprocess, tempfile, zipfile
import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt
from scipy.io import wavfile
R = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(os.path.dirname(HERE), "pipeline", "projects")
SD, EG = "_seedance_dreamina", "_eigen_h3"
# out name, project, clip, start, end, highpass Hz, kind (hit | loop | seq), what it is
CUTS = [
 ("fight/sword_draw_ring", "changfengyao", "S03_v1"+SD, 1.2, 3.8, 700, "hit", "blade leaving leather, thin ring at the end"),
 ("fight/sword_clash_heavy", "changfengyao", "S04_v2"+SD, 0.1, 2.6, 60, "hit", "heavy clash with a low body and a ringing tail"),
 ("fight/sword_clash_long_ring", "changfengyao", "S05_v1"+SD, 1.15, 3.7, 150, "hit", "clash with the longest metal ring"),
 ("fight/sword_clash_short_bright", "changfengyao", "S06b_v1"+SD, 3.26, 4.05, 200, "hit", "short bright contact"),
 ("fight/sword_clash_with_boom", "changfengyao", "S04_v2"+SD, 11.2, 13.05, 60, "hit", "clash with low weight under it"),
 ("fight/blade_whoosh_short", "changfengyao", "S09_v1"+SD, 0.5, 1.25, 120, "hit", "one blade swing"),
 ("fight/blade_burst_snow", "changfengyao", "S09_v1"+SD, 1.28, 2.2, 60, "hit", "swing that bursts into snow"),
 ("fight/body_landing_snow", "changfengyao", "S06b_v1"+SD, 0.95, 2.2, 50, "hit", "heavy landing in snow"),
 ("fight/bow_release", "jiuweihu3", "S05_v2_kling4", 0.33, 1.3, 110, "hit", "bowstring and arrow leaving"),
 ("fight/title_hit_metallic", "eigen-cd", "CD11_v2_eigen_h3_pro", 5.9, 11.8, 40, "hit", "big trailer hit with a metallic tail"),
 ("movement/footsteps_snow_slow", "lenggong", "L20_v2"+EG, 6.3, 9.8, 350, "seq", "steps in snow, one every 0.7 s"),
 ("movement/footstep_snow_single", "lenggong", "L20_v2"+EG, 7.8, 8.35, 350, "hit", "one snow step"),
 ("movement/boots_march_snow", "changfengyao", "S08_v1"+SD, 0.55, 3.95, 100, "seq", "many boots, slow march"),
 ("movement/footsteps_stone", "jiuweihu4", "S03_v1"+SD, 0.05, 4.0, 150, "seq", "light steps on stone"),
 ("movement/footsteps_wet_stone_rain", "eigenshorts", "N02_v1_eigen_h3_pro", 0.3, 9.7, 250, "seq", "slow steps on wet stone, rain behind"),
 ("movement/wood_door_shut", "lenggong", "L16_v2"+EG, 2.7, 4.7, 60, "hit", "old wooden door creaks and shuts"),
 ("movement/wingbeats_large", "xiayi", "X02W_v1_wan3", 4.1, 6.55, 60, "seq", "five big wingbeats (crane)"),
 ("place/rain_night_frogs_loop", "linu", "C06_v2_eigen_h3_pro", 0.4, 7.1, 350, "loop", "steady rain with faint frogs"),
 ("place/fire_crackle_loop", "lenggong", "L04_v2"+EG, 6.7, 12.2, 700, "loop", "charcoal ticks and crackle"),
 ("place/night_insects_loop", "linu", "K09_v1"+EG, 0.3, 7.4, 900, "loop", "autumn night insects"),
 ("place/water_lapping_loop", "jiuweihu2", "G6b_v2_kling4", 0.05, 2.95, 300, "loop", "small close water, drips"),
 ("place/water_drops", "lenggong", "L05_v2"+EG, 0.5, 4.3, 700, "seq", "drops falling in a quiet place"),
 ("place/wind_snow_gust", "changfengyao", "S02_v1"+SD, 0.05, 4.0, 60, "seq", "one gust with snow hiss"),
 ("place/wind_high_loop", "jiuweihu4", "S05_v2"+SD, 6.2, 9.95, 80, "loop", "steady high-altitude wind"),
 ("place/wind_huge_swell", "tiangong", "T05W_v1_wan3", 1.9, 6.4, 40, "seq", "wind that rises from nothing to huge"),
 ("magic/mist_whoosh_soft", "jiuweihu2", "G6b_v2_kling4", 3.0, 5.75, 40, "hit", "soft deep swell, mist gathering and letting go"),
 ("emotion/temple_bell", "linu", "F07_v1"+EG, 5.65, 10.15, 90, "hit", "one far temple bell, long decay"),
 ("emotion/night_drum", "lenggong", "L15_v2"+EG, 0.35, 1.3, 50, "hit", "one watchman's drum beat (更鼓)"),
]

I, G = "kenney_impact-sounds.zip", "kenney_rpg-audio.zip"
# out name, zip, files (several = a walk), seconds between steps, highpass Hz, what it is
KENNEY = [
 ("fight/knife_draw_small", G, ["drawKnife1"], 0, 200, "small blade drawn, quick"),
 ("fight/blade_slice", G, ["knifeSlice2"], 0, 200, "blade slicing"),
 ("fight/punch_heavy", I, ["impactPunch_heavy_000"], 0, 35, "heavy body hit"),
 ("fight/punch_medium", I, ["impactPunch_medium_002"], 0, 40, "sharper body hit"),
 ("fight/impact_soft_deep", I, ["impactSoft_heavy_001"], 0, 30, "deep soft thump, for layering under landings"),
 ("fight/metal_tick_small", I, ["impactMetal_light_003"], 0, 150, "small light metal contact"),
 ("fight/wood_plank_break", I, ["impactPlank_medium_001"], 0, 40, "plank hit or crack"),
 ("movement/cloth_move_soft", G, ["cloth1"], 0, 90, "cloth moving, heavier"),
 ("movement/cloth_move_light", G, ["cloth3"], 0, 120, "cloth moving, lighter"),
 ("movement/belt_and_cloth", G, ["clothBelt"], 0, 250, "belt with cloth, getting dressed or turning"),
 ("movement/footsteps_wood_walk", I, [f"footstep_wood_00{i}" for i in range(5)], 0.55, 40, "five steps on wood"),
 ("movement/footsteps_grass_walk", I, [f"footstep_grass_00{i}" for i in range(5)], 0.62, 40, "five steps on grass"),
 ("movement/footsteps_carpet_walk", I, [f"footstep_carpet_00{i}" for i in (0, 1, 3, 2, 4)], 0.55, 50, "five soft indoor steps"),
 ("movement/wood_creak", G, ["creak2"], 0, 150, "old wood creaking"),
 ("movement/wood_door_open", G, ["doorOpen_2"], 0, 50, "door opening"),
 ("movement/paper_page_turn", G, ["bookFlip1"], 0, 200, "page or letter turning"),
 ("emotion/bell_struck_close", I, ["impactBell_heavy_001"], 0, 100, "bell struck close by"),
]

def bp(x, lo, hi, n=2):
    return sosfilt(butter(n, [lo, hi], "band", fs=R, output="sos"), x)
def t(d): return np.arange(int(d*R))/R
rng = np.random.default_rng(22)
def noise(d): return rng.standard_normal(int(d*R))
def sweep(d, f0, f1, env, q=0.6):
    """Noise whose band moves from f0 to f1 (crossfaded fixed bands, no zipper noise)."""
    k = 14; fs = np.geomspace(f0, f1, k); pos = np.linspace(0, k-1, int(d*R)); n = noise(d); y = np.zeros_like(n)
    for i, f in enumerate(fs):
        y += bp(n, f*(1-q/2), min(f*(1+q/2), 20000))*np.clip(1-np.abs(pos-i), 0, 1)
    return y*env
def st(fn): return np.stack([fn(), fn()], 1)          # two different noises = natural width
def boom():
    u = t(2.6); f = 34+40*np.exp(-u*9); s = np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-u*2.1)
    c = lambda: s+0.25*bp(noise(2.6), 60, 260)*np.exp(-u*7)
    return st(c)
def thud():
    u = t(0.7); s = np.sin(2*np.pi*np.cumsum(48+90*np.exp(-u*40))/R)*np.exp(-u*9)
    return st(lambda: s+0.5*bp(noise(0.7), 90, 900)*np.exp(-u*38))
def riser():
    u = t(3.0)/3.0; return st(lambda: sweep(3.0, 180, 5200, u**2.6))
def build():
    u = t(2.4)/2.4; trem = 0.75+0.25*np.sin(2*np.pi*np.cumsum(4+14*u)/R)
    return st(lambda: (sweep(2.4, 90, 1400, u**1.8)+0.35*sweep(2.4, 2500, 9000, u**3))*trem)
def release():
    u = t(2.2); return st(lambda: sweep(2.2, 5000, 160, np.minimum(u/0.015, 1)*np.exp(-u*2.6)))
def shimmer():
    u = t(3.0); e = np.sin(np.pi*np.clip(u/3.0, 0, 1))**1.3
    def one():
        g = np.interp(u, np.arange(0, 3.2, 0.06), rng.uniform(0, 1, len(np.arange(0, 3.2, 0.06)))**3)
        return (bp(noise(3.0), 6500, 14000)*g+0.25*bp(noise(3.0), 3500, 7000))*e
    return st(one)
def whoosh(d, pk, f):
    u = t(d)/d; e = np.where(u < pk, (u/pk)**2.2, ((1-u)/(1-pk))**1.7); k = np.where(u < pk, u/pk, 1)
    return st(lambda: sweep(d, f, f*4.5, e))
def heart():
    n = int(1.7*R); y = np.zeros(n)
    for at, g in ((0.10, 1.0), (0.42, 0.7)):
        u = t(0.3); b = np.sin(2*np.pi*np.cumsum(42+38*np.exp(-u*35))/R)*np.exp(-u*17)*np.minimum(u/0.004, 1)*g
        i = int(at*R); y[i:i+len(b)] += b
    y = np.tile(y, 3); return np.stack([y, y], 1)
def room():
    return st(lambda: bp(noise(13), 40, 420, 1)+0.05*bp(noise(13), 420, 5000, 1))
MADE = [
 ("fight/boom_low", boom, "hit", "low boom under a big hit"), ("fight/thud_body", thud, "hit", "short body impact"),
 ("fight/whoosh_fast", lambda: whoosh(0.38, 0.6, 700), "hit", "fast swing or cut"),
 ("movement/whoosh_slow_pass", lambda: whoosh(1.1, 0.55, 260), "hit", "slow pass-by, sleeve or camera move"),
 ("magic/energy_build", build, "rise", "power gathering, cut on the end"), ("magic/energy_release", release, "hit", "power let go"),
 ("magic/shimmer_air", shimmer, "hit", "airy sparkle, no notes"),
 ("emotion/riser_3s", riser, "rise", "tension rising for 3 s, cut on the end"),
 ("emotion/heartbeat_loop", heart, "madeloop", "slow heartbeat, about 70 a minute"),
 ("place/room_tone_loop", room, "loop", "quiet indoor air, goes under whole scenes"),
]
def load(f, a, b):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vn", "-ac", "2", "-ar", str(R), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2)[int(a*R):int(b*R)].astype(float)
def finish(x, hp, kind):
    if hp: x = sosfiltfilt(butter(2, hp, "high", fs=R, output="sos"), x, axis=0)
    if kind == "loop":                                   # end is blended into the start, so it repeats without a click
        f = int(min(1.0, len(x)/R/4)*R); r = np.linspace(0, 1, f)[:, None]
        body = x[f:].copy(); body[-f:] = body[-f:]*np.sqrt(1-r)+x[:f]*np.sqrt(r); x = body
    elif kind != "madeloop":
        a, b = int(0.004*R), int(min(0.35, len(x)/R*0.25)*R)
        if kind == "seq": a = int(0.08*R)
        if kind == "rise": b = int(0.02*R)               # builds must stop hard, on the cut
        x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b:] *= (np.linspace(1, 0, b)**1.5)[:, None]
    pk = np.abs(x).max(); g = 10**(-3/20)/pk
    if kind == "loop": g = min(10**(-27/20)/np.sqrt(np.mean(x**2)), 10**(-6/20)/pk)
    return x*g
def kenney(z, names, gap):
    with tempfile.TemporaryDirectory() as d, zipfile.ZipFile(os.path.join(HERE, "_kenney", z)) as zf:
        xs = [load(zf.extract(f"Audio/{n}.ogg", d), 0, 9) for n in names]
    y = np.zeros((int(gap*R)*(len(xs)-1)+max(map(len, xs)), 2))
    for i, x in enumerate(xs): y[i*int(gap*R):i*int(gap*R)+len(x)] += x/np.abs(x).max()*(1, 0.86, 0.95, 0.82, 0.9)[i]
    return np.pad(y, ((int(0.01*R), int(0.03*R)), (0, 0)))
def main():
    rows, old = [], {}
    csvp = os.path.join(HERE, "sources.csv")
    if os.path.exists(csvp):                             # keep verdicts and preview numbers across rebuilds
        old = {r["file"]: r for r in csv.DictReader(open(csvp))}
    for n, p, c, a, b, hp, kind, what in CUTS:
        x = finish(load(os.path.join(P, p, "media", "clips", c+".mp4"), a, b), hp, kind); rows.append((n, x, kind, what, f"own clip: {p}/media/clips/{c}.mp4 {a}-{b} s"))
    for n, fn, kind, what in MADE: rows.append((n, finish(fn(), 0, kind), kind, what, "made in code: build_sfx.py"))
    for n, z, fs, gap, hp, what in KENNEY: rows.append((n, finish(kenney(z, fs, gap), hp, "hit"), "hit", what, f"Kenney (CC0): {z} {' '.join(fs)}"))
    with open(csvp, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["file", "what", "seconds", "loops", "source", "preview_no", "grace_verdict"])
        for n, x, kind, what, src in sorted(rows, key=lambda r: r[0]):
            o = os.path.join(HERE, n+".wav"); os.makedirs(os.path.dirname(o), exist_ok=True)
            wavfile.write(o, R, (np.clip(x, -1, 1)*32767).astype(np.int16))
            w.writerow([n+".wav", what, round(len(x)/R, 2), "yes" if "loop" in kind else "", src, old.get(n+".wav", {}).get("preview_no") or "", old.get(n+".wav", {}).get("grace_verdict") or ""])
if __name__ == "__main__": main()
