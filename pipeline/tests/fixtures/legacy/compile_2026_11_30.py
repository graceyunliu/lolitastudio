"""Frozen copy of the Cut tab's compile renderer (bin/ui.py, Nov 30 2026, before bin/edit_engine.py), for
tests/test_edit_engine.py: the engine must give the same frames. Do not edit."""
import os
import subprocess

FFPROBE = ["ffprobe"]


def _atempo(sp):
    out, r = [], sp
    while r < 0.5:
        out.append("atempo=0.5"); r /= 0.5
    while r > 2.0:
        out.append("atempo=2.0"); r /= 2.0
    out.append(f"atempo={r:.4f}")
    return ",".join(out)


def _fill(fx, W, H):
    """Every clip in the compile goes through this: scale to cover W x H, then crop to it (no black bars). crop_pos 0..100 places the crop window."""
    try:
        cp = min(100.0, max(0.0, float(fx.get("crop_pos", 50))))
    except (TypeError, ValueError):
        cp = 50.0
    return f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-{W})*{cp / 100:.4f}:(ih-{H})*{cp / 100:.4f}"


def _effects(fx, W, H, L):
    """Per-clip effects, applied after the frame is at its final size. L = clip length before any freeze."""
    f = []
    z = fx.get("zoom")
    if z in ("punch", "push"):
        expr = "min(1+0.6*in_time,1.15)" if z == "punch" else f"1+0.12*in_time/{max(L, 0.5):.3f}"
        f.append(f"scale={2 * W}:{2 * H},zoompan=z='{expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps=30")
    if fx.get("shake"):
        f.append(f"scale={int(W * 1.06) // 2 * 2}:{int(H * 1.06) // 2 * 2},crop={W}:{H}:"
                 f"x='(iw-{W})/2+(iw-{W})/2*sin(t*71)*lt(t,0.45)':y='(ih-{H})/2+(ih-{H})/2*cos(t*57)*lt(t,0.45)'")
    if fx.get("glitch"):
        f.append("rgbashift=rh=-14:bh=14:gv=4:enable='lt(t,0.3)',noise=alls=30:allf=t:enable='lt(t,0.2)'")
    if fx.get("blur_in"):
        f.append("gblur=sigma=24:enable='lt(t,0.12)',gblur=sigma=10:enable='between(t,0.12,0.28)',gblur=sigma=4:enable='between(t,0.28,0.4)'")
    if fx.get("bw"):
        f.append("hue=s=0")
    fl = fx.get("flash")
    if fl in ("white", "blue"):
        f.append(f"fade=t=in:st=0:d=0.25:color={'white' if fl == 'white' else '0xBFD8FF'}")
    return ("," + ",".join(f)) if f else ""


LOOKS = {  # whole-cut colour grades
    "storm": "colorbalance=rs=-0.05:bs=0.12:bm=0.06,eq=contrast=1.08:saturation=0.82",
    "warm": "colorbalance=rs=0.10:rm=0.08:bs=-0.08:bm=-0.04,eq=saturation=1.08",
    "tealorange": "colorbalance=rs=-0.06:gs=0.04:bs=0.10:rh=0.10:gh=0.02:bh=-0.10,eq=contrast=1.06:saturation=1.08",
    "mythic": "eq=contrast=1.22:saturation=0.88:gamma=0.95",
}


def _look(look, W, H):
    f = []
    if look.get("grade") in LOOKS:
        f.append(LOOKS[look["grade"]])
    if look.get("grain"):
        f.append("noise=alls=10:allf=t+u")
    if look.get("vignette"):
        f.append("vignette=PI/5")
    if look.get("letterbox") and W > H:
        bar = int(round((H - W / 2.39) / 2))
        f.append(f"drawbox=x=0:y=0:w=iw:h={bar}:color=black:t=fill,drawbox=x=0:y=ih-{bar}:w=iw:h={bar}:color=black:t=fill")
    return ",".join(f)


XFADE = {"dissolve": "fade", "fadeblack": "fadeblack", "fadewhite": "fadewhite", "blur": "hblur", "wipe": "wipeleft", "zoom": "zoomin",
         "slide": "slideleft", "circle": "circleopen"}


def _dur(f):
    r = subprocess.run([FFPROBE[0], "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 3.0



def legacy_compile(items, look, W, H, out, sound, ff, ffprobe):
    """Body of ui.render_compile.go() as of Nov 30 2026 (before the engine), verbatim but for the arguments."""
    args = [ff, "-loglevel", "error", "-y"]
    for it in items:
        args += ["-i", it["file"]]
    fc, labels, lens = [], [], []
    for i, it in enumerate(items):
        fx = it.get("fx") or {}
        sp = float(fx.get("speed") or 1)
        a_, b_ = fx.get("trim_in"), fx.get("trim_out")
        src = max(0.2, (float(b_) if b_ else _dur(it["file"])) - float(a_ or 0))
        ramp = bool(fx.get("ramp"))
        L = src * 1.25 if ramp else src / sp          # ramp: first half at 2x, second half at 0.5x
        freeze = float(fx.get("freeze") or 0)
        L += freeze
        lens.append(L)
        fi, fo = float(fx.get("fade_in") or 0), float(fx.get("fade_out") or 0)
        vfade = (f",fade=t=in:st=0:d={fi}" if fi else "") + (f",fade=t=out:st={max(0, L - fo):.3f}:d={fo}" if fo else "")
        afade = (f",afade=t=in:st=0:d={fi}" if fi else "") + (f",afade=t=out:st={max(0, L - fo):.3f}:d={fo}" if fo else "")
        trim = (f"trim=start={a_ or 0}" + (f":end={b_}" if b_ else "") + ",setpts=PTS-STARTPTS,") if (a_ or b_) else ""
        rev = "reverse," if fx.get("reverse") else ""
        R = src / 2
        spd = (f"setpts='if(lt(T,{R:.3f}),T/2,{R / 2:.3f}+(T-{R:.3f})*2)/TB'," if ramp else f"setpts=PTS/{sp},")
        smooth = "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1," if fx.get("smooth") and sp < 1 else ""
        eff = _effects(fx, W, H, L - freeze)
        tpad = (",tpad=stop_mode=clone:stop_duration=%s" % freeze) if freeze else ""
        fc.append(f"[{i}:v]{trim}{rev}{spd}{smooth}{_fill(fx, W, H)},fps=30,setsar=1,format=yuv420p{eff}{tpad}{vfade},setsar=1,settb=AVTB[v{i}]")
        if sound:
            has_a = subprocess.run([ffprobe, "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", it["file"]],
                                   capture_output=True, text=True).stdout.strip()
            atrim = (f"atrim=start={a_ or 0}" + (f":end={b_}" if b_ else "") + ",asetpts=PTS-STARTPTS,") if (a_ or b_) else ""
            length = ((b_ or _dur(it["file"])) - (a_ or 0)) / sp
            fc.append(f"[{i}:a]{atrim}{'areverse,' if fx.get('reverse') else ''}{_atempo(sp)},aresample=44100,aformat=channel_layouts=stereo"
                      f"{f',apad=pad_dur={freeze}' if freeze else ''}{afade}[a{i}]" if has_a and not ramp else      # a ramp's sound would warble: silence instead
                      f"anullsrc=r=44100:cl=stereo,atrim=duration={L:.3f}{afade}[a{i}]")
            labels.append(f"[v{i}][a{i}]")
        else:
            labels.append(f"[v{i}]")
    # join in order: a cut is a concat, anything else is an xfade (and acrossfade) that overlaps the two clips
    cv, ca, acc = "[v0]", "[a0]" if sound else None, lens[0]
    for i in range(1, len(items)):
        fx = items[i - 1].get("fx") or {}
        tr = fx.get("transition") or "cut"
        td = min(float(fx.get("transition_dur") or 0.5), lens[i - 1] * 0.9, lens[i] * 0.9)
        nv, na = f"[cv{i}]", f"[ca{i}]"
        if tr == "cut" or td <= 0.04:
            fc.append(f"{cv}[v{i}]concat=n=2:v=1:a=0{nv}")
            if sound:
                fc.append(f"{ca}[a{i}]concat=n=2:v=0:a=1{na}")
            acc += lens[i]
        else:
            fc.append(f"{cv}[v{i}]xfade=transition={XFADE.get(tr, 'fade')}:duration={td:.3f}:offset={acc - td:.3f}{nv}")
            if sound:
                fc.append(f"{ca}[a{i}]acrossfade=d={td:.3f}{na}")
            acc += lens[i] - td
        cv, ca = nv, na
    fc.append(f"{cv}{_look(look, W, H) or 'null'}[v]")
    if sound:
        fc.append(f"{ca}anull[a]")
    args += ["-filter_complex", ";".join(fc), "-map", "[v]"] + (["-map", "[a]", "-c:a", "aac"] if sound else []) + \
            ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-movflags", "+faststart", out]
    r = subprocess.run(args, capture_output=True, text=True)
    return r.returncode == 0 and os.path.exists(out), (r.stderr or "")[-1200:] or os.path.basename(out)
