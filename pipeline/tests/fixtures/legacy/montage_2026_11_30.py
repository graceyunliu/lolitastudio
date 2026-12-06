#!/usr/bin/env python3
"""Montage renderer (Nov 29 2026): fast-cut Douyin-style edits from a montage.yaml.

    python3 tools/montage.py <project> [--preview] [--out NAME] [--spec FILE]
    segment key step_print: {at: s, dur: s, fps: 8, smear: 6} stutters a short window (segment time).

Reads projects/<project>/montage.yaml, renders every segment to its own 30 fps clip, joins them, grades and fades out.
Written because edit.yaml / lgc.py render does straight cuts, one constant speed and one zoom per clip: no speed ramps,
punch-ins, shake, white flashes or whip blurs.

montage.yaml keys per segment:
  clip: S07_v1_seedance_dreamina.mp4          # under media/clips
  pieces: [[0.2, 1.7, 1.0], [2.5, 6.5, 1.6]]  # [source in, source out, speed]; or in/out/speed for one piece
  zoom: [1.0, 1.08]                           # slow push over the segment
  rgb_hit: 5.8                                # chromatic split flicker at this segment time
  punch: {at: 0.0, amount: 0.10, tau: 0.18}   # a zoom hit that decays (on a beat)
  shake: {amp: 14, start: 0.0, end: 0.4}      # px of handheld shake in a time window
  flash_in / flash_out: seconds of fade from / to white
  whip_in / whip_out: seconds of horizontal motion blur plus a sideways slide
  reverse: false
"""
import os
import subprocess
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PIPE = os.path.dirname(HERE)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit("ffmpeg failed:\n" + " ".join(cmd) + "\n" + r.stderr[-1500:])


def seg_duration(seg):
    fz = seg.get("freeze") or {}
    return sum((o - i) / s for i, o, s in seg["_pieces"]) + float(fz.get("dur", 0) if fz else 0)


def render_segment(seg, idx, clips_dir, tmp, W, H, fps, div):
    src = os.path.join(clips_dir, seg["clip"])
    pcs = seg.get("pieces") or [[seg.get("in", 0.0), seg["out"], seg.get("speed", 1.0)]]
    seg["_pieces"] = [[float(a), float(b), float(c)] for a, b, c in pcs]
    D = seg_duration(seg)
    N = max(int(round(D * fps)), 1)
    chains, labels = [], []
    for k, (a, b, s) in enumerate(seg["_pieces"]):
        chains.append(f"[0:v]trim=start={a}:end={b},setpts=(PTS-STARTPTS)/{s},fps={fps}[p{k}]")
        labels.append(f"[p{k}]")
    if len(labels) > 1:
        chains.append("".join(labels) + f"concat=n={len(labels)}:v=1:a=0[c]")
        last = "[c]"
    else:
        last = "[p0]"
    if seg.get("reverse"):
        chains.append(f"{last}reverse[r]")
        last = "[r]"
    sp = seg.get("step_print")
    if sp:
        # Wong Kar-wai step printing on a window (segment time): hold frames at a low rate,
        # optional smear blends neighbouring frames first (ghost trails). kb/craft/camera-moves.md
        a, d = float(sp["at"]), float(sp.get("dur", 0.8))
        rate, smear = int(sp.get("fps", 8)), int(sp.get("smear", 0))
        mid = f"tmix=frames={smear}," if smear > 1 else ""
        chains.append(f"{last}split=3[sa][sb][sc]")
        chains.append(f"[sa]trim=end={a},setpts=PTS-STARTPTS[qa]")
        chains.append(f"[sb]trim=start={a}:end={a + d},setpts=PTS-STARTPTS,{mid}fps={rate},fps={fps}[qb]")
        chains.append(f"[sc]trim=start={a + d},setpts=PTS-STARTPTS[qc]")
        chains.append("[qa][qb][qc]concat=n=3:v=1:a=0[stp]")
        last = "[stp]"
    fz = seg.get("freeze")
    if fz:
        # 时间凝滞 impact freeze: hold the frame at `at` (segment time) for `dur`, then carry on. Later effect times count the hold.
        a, d = float(fz["at"]), float(fz.get("dur", 0.4))
        chains.append(f"{last}split=2[fa][fb]")
        chains.append(f"[fa]trim=end={a},setpts=PTS-STARTPTS[fq]")
        chains.append(f"[fb]trim=start={a},setpts=PTS-STARTPTS,tpad=start_mode=clone:start_duration={d}[fr]")
        chains.append("[fq][fr]concat=n=2:v=1:a=0[frz]")
        last = "[frz]"
    head = ";".join(chains)
    z0, z1 = (seg.get("zoom") or [1.0, 1.0])
    zexpr = f"{z0}+({z1}-{z0})*on/{N}"
    pu = seg.get("punch")
    if pu:
        at = pu.get("at", 0)
        zexpr += f"+{pu['amount']}*if(gte(on/{fps},{at}),exp(-(on/{fps}-{at})/{pu.get('tau', 0.18)}),0)"
    wi, wo = float(seg.get("whip_in", 0) or 0), float(seg.get("whip_out", 0) or 0)
    base = 1.12 if (wi or wo) else 1.0
    xs, ys = "0", "0"
    sh = seg.get("shake")
    if sh:
        amp, a, b = float(sh.get("amp", 12)), float(sh.get("start", 0)), float(sh.get("end", D))
        env = f"if(between(on/{fps},{a},{b}),1,0)*(1-(on/{fps}-{a})/{max(b - a, 0.05)}*0.6)"
        xs += f"+{amp}*{env}*sin(on*2.1)"
        ys += f"+{amp}*{env}*cos(on*2.9)"
    slide = ""
    if wi:
        slide += f"+if(lt(on/{fps},{wi}),-({W * 2}*0.2)*(1-on/{fps}/{wi}),0)"
    if wo:
        slide += f"+if(gt(on/{fps},{D - wo}),({W * 2}*0.2)*((on/{fps}-({D - wo}))/{wo}),0)"
    z = f"({zexpr})*{base}"
    zp = (f"scale={W * 2}:{H * 2}:flags=lanczos,zoompan=z='{z}':x='iw/2-(iw/zoom/2)+({xs}){slide}':y='ih/2-(ih/zoom/2)+({ys})'"
          f":d=1:s={W}x{H}:fps={fps}")
    post = [zp]
    if wi:
        post.append(f"gblur=sigma=22:sigmaV=0.1:enable='lt(t,{wi})'")
    if wo:
        post.append(f"gblur=sigma=22:sigmaV=0.1:enable='gt(t,{D - wo})'")
    if seg.get("rgb_hit") is not None:
        a = float(seg["rgb_hit"])
        post.append(f"rgbashift=rh=-12:bh=12:enable='between(t,{a},{a + 0.16})'")
    for key, inward in (("light_wipe_out", False), ("light_wipe_in", True)):
        lw = float(seg.get(key) or 0)
        if lw:
            # 光效擦除 light wipe: a soft gold band of light. Out: sweeps in from the left and widens to fill the frame at the
            # cut. In: starts wide at the cut and sweeps off to the right. So the light, not a flash, carries the join.
            a = 0.0 if inward else max(D - lw, 0.0)
            pr = f"clip((T-{a})/{lw},0,1)"
            if inward:
                pos, sig, gain = f"(0.5+0.8*{pr})*W", f"(0.45-0.34*{pr})*W", f"(210-60*{pr})"
            else:
                pos, sig, gain = f"(-0.3+0.8*{pr})*W", f"(0.11+0.34*{pr}*{pr})*W", f"(150+60*{pr})"
            band = f"exp(-pow(X-({pos})-(H-Y)*0.25,2)/(2*pow({sig},2)))"
            # gold, not white: a lift, blue pulled down, red pushed up (sunrise gold, Creative director Nov 30)
            post.append(f"geq=lum='min(250,lum(X,Y)+{gain}*{band})':cb='cb(X,Y)-26*{band}':cr='cr(X,Y)+24*{band}':enable='between(t,{a},{a + lw})'")
    post.append("vignette=PI/5")
    if seg.get("flash_in"):
        post.append(f"fade=t=in:st=0:d={seg['flash_in']}:color=white")
    if seg.get("flash_out"):
        post.append(f"fade=t=out:st={D - seg['flash_out']}:d={seg['flash_out']}:color=white")
    if seg.get("eq"):
        post.append("eq=" + seg["eq"])
    fg = head + f";{last}" + ",".join(post) + ",format=yuv420p[v]"
    out = os.path.join(tmp, f"seg{idx:02d}.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", fg, "-map", "[v]", "-frames:v", str(N),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "14" if div == 1 else "22", "-pix_fmt", "yuv420p", out])
    return out, D


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    pid = sys.argv[1]
    prev = "--preview" in sys.argv
    name = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
    if name and not name.endswith(".mp4"):
        name += ".mp4"
    pdir = os.path.join(PIPE, "projects", pid)
    sf = sys.argv[sys.argv.index("--spec") + 1] if "--spec" in sys.argv else "montage.yaml"
    spec = yaml.safe_load(open(os.path.join(pdir, sf), encoding="utf-8"))
    fps = int(spec.get("fps", 30))
    W, H = spec.get("size", [1080, 1920])
    div = 2 if prev else 1
    W, H = W // div, H // div
    tmp = os.path.join(pdir, "media", "renders", "_montage_tmp")
    os.makedirs(tmp, exist_ok=True)
    clips = os.path.join(pdir, "media", "clips")
    bpm = float(spec.get("bpm", 120))
    beat = 60.0 / bpm
    t, outs, durs = 0.0, [], []
    for i, seg in enumerate(spec["segments"]):
        f, D = render_segment(seg, i, clips, tmp, W, H, fps, div)
        xd = float(seg.get("xfade_in") or 0) if i else 0.0
        t -= xd                                    # a crossfade overlaps the previous segment
        print(f"seg{i:02d} {seg['clip'][:3]} {t:6.2f}s  beat {t / beat:6.1f}  len {D:4.2f}s  {seg.get('note', '')[:70]}", flush=True)
        outs.append(f)
        durs.append(D)
        t += D
    g = spec.get("grade") or {}
    fo = float(spec.get("fade_out_s", 1.2))
    chain = [f"eq=contrast={g.get('contrast', 1.04)}:saturation={g.get('saturation', 1.0)}"]
    if g.get("grain"):
        chain.append(f"noise=alls={g['grain']}:allf=t")
    chain.append(f"fade=t=out:st={t - fo}:d={fo}")
    ver = spec.get("version", 1)
    outname = name or f"montage-v{ver}{'-preview' if prev else ''}.mp4"
    out = os.path.join(pdir, "media", "renders", outname)
    enc = ["-c:v", "libx264", "-preset", os.environ.get("MONTAGE_PRESET", "medium"),
           "-crf", os.environ.get("MONTAGE_CRF", "16") if not prev else "24", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    # Joins: straight concat, or xfade where a segment sets `xfade_in` (seconds; `xfade_type`, default fade).
    # Optional `audio` (a file in the project folder) is laid under the cut for review; the posted video still gets its sound in TikTok.
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for o in outs:
        cmd += ["-i", o]
    au = spec.get("audio")
    if au:
        cmd += ["-ss", str(float(spec.get("audio_offset", 0))), "-i", os.path.join(pdir, au)]
    fg = [f"[{i}:v]setpts=PTS-STARTPTS,fps={fps},format=yuv420p,settb=AVTB[s{i}]" for i in range(len(outs))]
    cur, cdur = "[s0]", durs[0]
    for i in range(1, len(outs)):
        seg = spec["segments"][i]
        xd = float(seg.get("xfade_in") or 0)
        lab = f"[j{i}]"
        if xd:
            fg.append(f"{cur}[{i}:v]xfade=transition={seg.get('xfade_type', 'fade')}:duration={xd}:offset={cdur - xd:.4f},settb=AVTB{lab}".replace(f"[{i}:v]", f"[s{i}]"))
            cdur += durs[i] - xd
        else:
            fg.append(f"{cur}[s{i}]concat=n=2:v=1:a=0,settb=AVTB{lab}")
            cdur += durs[i]
        cur = lab
    fg.append(f"{cur}{','.join(chain)}[vout]")
    cmd += ["-filter_complex", ";".join(fg), "-map", "[vout]"]
    if au:
        cmd += ["-map", f"{len(outs)}:a", "-c:a", "aac", "-b:a", "192k", "-t", f"{t:.3f}"]
    run(cmd + enc + [out])
    print(f"{out}  {t:.2f}s ({t / beat:.0f} beats at {bpm:g} bpm)")


if __name__ == "__main__":
    main()
