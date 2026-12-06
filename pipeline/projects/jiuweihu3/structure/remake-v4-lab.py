import sys, json, os, subprocess
sys.path.insert(0, "/mnt/user-data/uploads/lolitagc/pipeline/bin")
import edit_engine as EE
F = os.popen("ls /tmp/iff/x/imageio_ffmpeg/binaries/ffmpeg*").read().split()[0]
P3 = "/mnt/user-data/uploads/lolitagc/pipeline/projects/jiuweihu3"; C = P3 + "/media/clips"
P4 = "/mnt/user-data/uploads/lolitagc/pipeline/projects/jiuweihu4"
b = json.load(open(P4 + "/structure/tiktok-autocut-analysis.json"))["beats"]
W, H, FPS = 720, 1280, 30
BURST_AT = round(b[34] - b[33], 3)
LOOK = os.environ.get("LOOK", "colorbalance=rs=-0.03:bs=0.05:rh=0.05:gh=0.01:bh=-0.04,eq=contrast=1.04:saturation=0.9:gamma=1.04,noise=alls=4:allf=t")
segs = [
 dict(clip="S01_v2_kling4.mp4", land_t=0.0, pieces=[[0.2, 0, 1.0]], fit="last_piece", zoom=[1.0, 1.05], note="she hears them; slow push"),
 dict(clip="S02_v1_kling4.mp4", land=8, pieces=[[0.0, 0, 1.0]], fit="last_piece", zoom=[1.0, 1.08], note="the hunters draw; push"),
 dict(clip="S03_v1_kling4.mp4", land=12, pieces=[[1.8, 0, 1.0]], fit="last_piece", repair="identity_change: she doubles while rising (1.0 to 1.7 s); start at 1.8", note="she rises behind him"),
 dict(clip="S04_v1_kling4.mp4", land=17, pieces=[[0.5, 0, 1.0]], fit="last_piece", note="she runs and becomes the fox; cut on her first stride"),
 dict(clip="S05_v2_kling4.mp4", land=25, pieces=[[0.0, 0, 1.0]], fit="last_piece", repair="dead_stretch: the bow hangs after the arrow leaves; first 0.9 s only", note="the bow fires"),
 dict(clip="S06_v3_kling4.mp4", land=27, pieces=[[1.0, 2.2, 1.0], [2.2, 0, 0.75]], fit="last_piece", repair="dead_stretch: still before the leap and after the tails spin", note="the fox leaps; slows before the hit"),
 dict(clip="S07_v1_kling4.mp4", land=33, pieces=[[1.29, 0, 1.0]], fit="last_piece", punch={"at": BURST_AT, "amount": 0.1, "tau": 0.25}, note="the arrow strikes on the loud entrance; zoom-blur burst on the hit"),
 dict(clip="S08_v1_kling4.mp4", land=36, pieces=[[0.95, 0, 1.0]], fit="last_piece", note="he lunges and catches her; ends on S09's first frame (chain)"),
 dict(clip="S09_v1_kling4.mp4", land=41, pieces=[[0.0, 1.2, 1.0], [1.2, 4.6, 1.4], [4.6, 0, 1.0]], fit="last_piece", note="mist; she turns back, opens her eyes; the film ends on her face (round 2: the aerial dropped)"),
]
edit = {"base": "montage", "size": [W, H], "fps": FPS, "song": {"beats": b, "duration": 24.0}, "end_t": 24.0, "segments": segs, "grade": {"contrast": 1.0, "saturation": 1.0}}
work = "/tmp/j3/work"; os.makedirs(work, exist_ok=True)
e = EE.resolve(edit)
EE.render(edit, C, "/tmp/j3/x.mp4", work, ffmpeg=F, ffprobe="ffprobe", segments_only=True)
outs, durs = [], []
for i, seg in enumerate(e["segments"]):
    cmd, D = EE.montage_segment(seg, C + "/" + seg["clip"], "x.mp4", W, H, FPS, 1, F, EE.probe("ffprobe", C + "/" + seg["clip"]), False)
    f, key = EE._cached(work, i, cmd, C + "/" + seg["clip"], ".mp4"); outs.append(f); durs.append(D)
sc = "".join(f"[c{k}]scale=iw*{1+0.035*k:.3f}:ih*{1+0.035*k:.3f},crop={W}:{H}[z{k}];" for k in range(1, 6))
bf = "/tmp/j3/s6burst.mp4"
subprocess.run([F, "-v", "error", "-y", "-i", outs[6], "-filter_complex",
  f"[0:v]split=2[o][r];[r]split=6[c0][c1][c2][c3][c4][c5];{sc}[c0][z1]blend=all_mode=average[b1];[z2][z3]blend=all_mode=average[b2];[z4][z5]blend=all_mode=average[b3];[b1][b2]blend=all_mode=average[b4];[b4][b3]blend=all_expr='A*0.67+B*0.33'[rad];[o][rad]blend=all_expr='A+(B-A)*if(gte(T,{BURST_AT}),exp(-(T-{BURST_AT})/0.3),0)',format=yuv420p[v]",
  "-map", "[v]", "-c:v", "libx264", "-crf", "14", bf], check=True)
outs[6] = bf
fg = [f"[{i}:v]setpts=PTS-STARTPTS,fps={FPS},format=yuv420p,settb=AVTB[s{i}]" for i in range(len(outs))]
cur, cdur = "[s0]", durs[0]
for i in range(1, len(outs)):
    s = e["segments"][i]; xd = float(s.get("xfade_in") or 0)
    if xd:
        fg.append(f"{cur}[s{i}]xfade=transition={s.get('xfade_type','fade')}:duration={xd}:offset={cdur - xd:.4f},settb=AVTB[j{i}]"); cdur += durs[i] - xd
    else:
        fg.append(f"{cur}[s{i}]concat=n=2:v=1:a=0,settb=AVTB[j{i}]"); cdur += durs[i]
    cur = f"[j{i}]"
fg.append(f"{cur}{LOOK},fade=t=out:st={cdur - 1.0:.3f}:d=1.0[vout]")
out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/j3/jiuweihu3-v4.mp4"
cmd = [F, "-v", "error", "-y"] + sum([["-i", o] for o in outs], []) + ["-i", P4 + "/source/song-ref-tiktok-24s.wav",
       "-filter_complex", ";".join(fg), "-map", "[vout]", "-map", f"{len(outs)}:a", "-c:a", "aac", "-b:a", "192k", "-t", f"{cdur:.3f}",
       "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
subprocess.run(cmd, check=True)
t = 0
for i, D in enumerate(durs):
    xd = float(e["segments"][i].get("xfade_in") or 0) if i else 0
    t -= xd; print(i, e["segments"][i]["clip"][:6], "start", round(t, 2), "land", round(t + xd, 2), "len", round(D, 2), e["segments"][i]["pieces"]); t += D
print("total", round(cdur, 2))
json.dump(e, open("/tmp/j3/j3-resolved.json", "w"), ensure_ascii=False, indent=1)
