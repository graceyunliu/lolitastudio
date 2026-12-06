import sys, json, os, subprocess, copy
sys.path.insert(0, "/mnt/user-data/uploads/lolitagc/pipeline/bin")
import edit_engine as EE
F = [p for p in os.popen("ls /tmp/iff/x/imageio_ffmpeg/binaries/ffmpeg*").read().split()][0]
P = "/mnt/user-data/uploads/lolitagc/pipeline/projects/jiuweihu4"
C = P + "/media/clips"
b = json.load(open(P + "/structure/tiktok-autocut-analysis.json"))["beats"]
W, H, FPS = 720, 1280, 30
fz = round(b[33] - b[27] - 2.1, 3)
ride = [[0.4, round(0.4 + b[38] - b[34], 3), 1.0], [3.6, round(3.6 + b[42] - b[38], 3), 1.0], [6.0, round(6.0 + b[46] - b[42], 3), 1.0], [9.4, 0, 1.0]]
segs = [
 dict(clip="S01_v1_seedance_dreamina.mp4", land_t=0.0, pieces=[[1.8, 0, 1.0]], fit="last_piece", zoom=[1.0, 1.04], note="lotus path, quiet open, slow push"),
 dict(clip="S02_v1_seedance_dreamina.mp4", land=6, pieces=[[0.0, 0.5, 1.0], [3.65, 0, 1.0]], fit="last_piece", step_print={"at": 2.81, "dur": 0.7, "fps": 8, "smear": 6}, note="her dance; step print on the landing; ends on her face"),
 dict(clip="S03_v1_seedance_dreamina.mp4", land=16, xfade_beats=2, xfade_type="fade", pieces=[[0.4, 0, 1.0]], fit="last_piece", note="INK BLEED in (2 beats)"),
 dict(clip="S05_v1_seedance_dreamina.mp4", land=19, xfade_beats=1, xfade_type="vuwind", pieces=[[1.0, 0, 1.0]], fit="last_piece", note="wind wipe up into the cliff rise"),
 dict(clip="S05_v2_seedance_dreamina.mp4", land=23, pieces=[[7.4, 0, 1.0]], fit="last_piece", note="cloud sea, cut on the beat"),
 dict(clip="S06_v1_seedance_dreamina.mp4", land=27, pieces=[[5.0, 5.5, 1.0], [5.5, 7.1, 1.0], [7.1, 0, 1.0]], fit="last_piece", freeze={"at": 2.1, "dur": fz}, punch={"at": round(2.1 + fz, 3), "amount": 0.12, "tau": 0.25}, shake={"amp": 8, "start": round(2.1 + fz, 3), "end": round(2.1 + fz + 0.4, 3)}, note="match cut; wings freeze, release on beat 33"),
 dict(clip="S07_v1_seedance_dreamina.mp4", land=34, pieces=ride, fit="last_piece", punch={"at": 0.0, "amount": 0.08, "tau": 0.25}, light_wipe_out=round(b[48] - b[45], 3), note="ride on the loud stretch: ZOOM-BLUR BURST on entry, jump cuts every 4 beats"),
 dict(clip="S09_v1_seedance_dreamina.mp4", land=48, xfade_beats=3, xfade_type="fade", light_wipe_in=0.8, pieces=[[1.0, 0, 1.6]], fit="last_piece", note="light leak into 扶桑, crane down, fade"),
]
edit = {"base": "montage", "size": [W, H], "fps": FPS, "song": {"beats": b, "duration": 24.0}, "end_t": 24.0, "segments": segs, "grade": {"contrast": 1.0, "saturation": 1.0}}
work = "/tmp/rm/work"; os.makedirs(work, exist_ok=True)
e = EE.resolve(edit)
mp = EE.render(edit, C, "/tmp/rm/x.mp4", work, ffmpeg=F, ffprobe="ffprobe", segments_only=True)
outs, durs = [], []
for i, seg in enumerate(e["segments"]):
    cmd, D = EE.montage_segment(seg, C + "/" + seg["clip"], "x.mp4", W, H, FPS, 1, F, EE.probe("ffprobe", C + "/" + seg["clip"]), False)
    f, key = EE._cached(work, i, cmd, C + "/" + seg["clip"], ".mp4")
    outs.append(f); durs.append(D)
# zoom-blur burst on the ride's first frames
sc = "".join(f"[c{k}]scale=iw*{1+0.035*k:.3f}:ih*{1+0.035*k:.3f},crop={W}:{H}[z{k}];" for k in range(1, 6))
burst = f"/tmp/rm/s6burst.mp4"
subprocess.run([F, "-v", "error", "-y", "-i", outs[6], "-filter_complex",
  f"[0:v]split=2[o][r];[r]split=6[c0][c1][c2][c3][c4][c5];{sc}[c0][z1]blend=all_mode=average[b1];[z2][z3]blend=all_mode=average[b2];[z4][z5]blend=all_mode=average[b3];[b1][b2]blend=all_mode=average[b4];[b4][b3]blend=all_expr='A*0.67+B*0.33'[rad];[o][rad]blend=all_expr='A+(B-A)*exp(-T/0.3)',format=yuv420p[v]",
  "-map", "[v]", "-c:v", "libx264", "-crf", "14", burst], check=True)
outs[6] = burst
subprocess.run([F, "-v", "error", "-y", "-i", "/tmp/lab/noise.png", "-vf", f"scale={W}:{H}", "/tmp/rm/noise.png"], check=True)
# join
fg = [f"[{i}:v]setpts=PTS-STARTPTS,fps={FPS},format=yuv420p,settb=AVTB[s{i}]" for i in range(len(outs))]
n = len(outs); NOISE = n; INK = n + 1; AUD = n + 2
cur, cdur = "[s0]", durs[0]
for i in range(1, n):
    s = e["segments"][i]; xd = float(s.get("xfade_in") or 0)
    if i == 2:   # ink bleed
        a = cdur - xd
        fg += [f"{cur}split[c1][c2]", f"[c1]trim=end={a:.4f},setpts=PTS-STARTPTS[c1t]", f"[c2]trim=start={a:.4f},setpts=PTS-STARTPTS[c2t]",
               f"[s{i}]split[n1][n2]", f"[n1]trim=end={xd:.4f},setpts=PTS-STARTPTS[n1t]", f"[n2]trim=start={xd:.4f},setpts=PTS-STARTPTS[n2t]",
               f"[{NOISE}:v]format=gray,trim=end={xd:.4f},setpts=PTS-STARTPTS,geq=lum='255*clip(((clip(T/{xd:.4f},0,1)*1.35)-(0.62*hypot((X-W*0.5)/(W*0.5),(Y-H*0.45)/(H*0.55))/1.15+0.38*lum(X,Y)/255))*9,0,1)'[m]",
               "[m]split[m1][m2]", "[m2]geq=lum='255*min(1,2.6*(lum(X,Y)/255)*(1-lum(X,Y)/255))'[em]",
               "[c2t][n1t][m1]maskedmerge[ab]", f"[{INK}:v]format=yuv420p,trim=end={xd:.4f},setpts=PTS-STARTPTS[k]", "[ab][k][em]maskedmerge,format=yuv420p[inkp]",
               f"[c1t][inkp][n2t]concat=n=3:v=1:a=0,settb=AVTB[j{i}]"]
        cdur += durs[i] - xd
    elif xd:
        fg.append(f"{cur}[s{i}]xfade=transition={s.get('xfade_type','fade')}:duration={xd}:offset={cdur - xd:.4f},settb=AVTB[j{i}]"); cdur += durs[i] - xd
    else:
        fg.append(f"{cur}[s{i}]concat=n=2:v=1:a=0,settb=AVTB[j{i}]"); cdur += durs[i]
    cur = f"[j{i}]"
LOOK = "colorbalance=rs=-0.05:bs=0.07:bm=0.02:rh=0.07:gh=0.03:bh=-0.07,eq=contrast=1.04:saturation=0.88:gamma=1.06,noise=alls=4:allf=t"
fg.append(f"{cur}{LOOK},fade=t=out:st={cdur - 1.0:.3f}:d=1.0[vout]")
cmd = [F, "-v", "error", "-y"] + sum([["-i", o] for o in outs], []) + ["-loop", "1", "-framerate", str(FPS), "-i", "/tmp/rm/noise.png",
       "-f", "lavfi", "-i", f"color=c=0x3a2418:s={W}x{H}:r={FPS}", "-i", P + "/source/song-ref-tiktok-24s.wav",
       "-filter_complex", ";".join(fg), "-map", "[vout]", "-map", f"{AUD}:a", "-c:a", "aac", "-b:a", "192k", "-t", f"{cdur:.3f}",
       "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "/tmp/rm/jiuweihu4-v13.mp4"]
subprocess.run(cmd, check=True)
t = 0
for i, D in enumerate(durs):
    xd = float(e["segments"][i].get("xfade_in") or 0) if i else 0
    t -= xd; print(i, e["segments"][i]["clip"][:6], "start", round(t, 2), "land", round(t + xd, 2), "len", round(D, 2), e["segments"][i]["note"]); t += D
print("total", round(cdur, 2))
json.dump(e, open("/tmp/rm/v13-resolved.json", "w"), ensure_ascii=False, indent=1)
