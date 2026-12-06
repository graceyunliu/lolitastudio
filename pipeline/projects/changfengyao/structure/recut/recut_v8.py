# 长风谣 re-cut v4 (faster, with the S08b crowd fight;  (v3 timing + the clips' own sound effects under the song) (Nov 30, Claude): faster wuxia pacing, cut to the guide track.
# Song plays from the start (Grace: keep the first line); the film runs the full 36.8 s.
import subprocess, os, json
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
C = 'media/clips/%s_seedance_dreamina.mp4'
SONG, SONG_IN = 'changfengyao_liuyuning.mp3', 0.0
# (clip, in, out, speed, why)
EDL = [
 # Hook 0 to 3 s: six 0.5 s action hits on the half beats, straight cuts, bursts inside the shots (wuxia lean: no white flash)
 ('S06_v1', 0.6, 1.4, 1.6, 'hook 1: killers leap in'),
 ('S04_v3', 2.3, 2.8, 1.0, 'hook 2: first clash, sparks'),
 ('S08b_v1', 1.5, 2.0, 1.0, 'hook 3: his strike'),
 ('S05_v1', 4.6, 5.1, 1.0, 'hook 4: blades lock'),
 ('S08b_v1', 4.8, 5.3, 1.0, 'hook 5: diving killer cut down, sparks'),
 ('S09_v1', 1.3, 1.8, 1.0, 'hook 6: the sweep arc'),
 # Story from 3 s
 ('S02_v1', 0.0, 1.5, 1.0, 'he walks in (calm after the hook)'),
 ('S03_v1', 2.0, 3.4, 1.0, 'the draw'),
 ('S04_v3', 1.9, 3.9, 1.0, 'lunge and clash'),
 ('S04_v3', 4.4, 6.8, 1.7, 'he breaks off, she chases'),
 ('S04_v2', 5.6, 6.8, 1.5, 'chase from above'),
 ('S05_v1', 1.2, 3.4, 1.3, 'exchange in the grove'),
 ('S05_v1', 4.7, 5.5, 1.0, 'blades lock'),
 ('S06_v1', 0.5, 2.4, 1.6, 'killers drop'),
 ('S06b_v1', 1.4, 2.1, 1.0, 'the look'),
 ('S08_v1', 0.5, 1.7, 1.2, 'killers close in'),
 ('S07_v1', 0.3, 2.8, 1.4, 'they turn back to back'),
 ('S08b_v1', 0.4, 6.5, 1.0, 'crowd fight (Grace: looks great)'),
 ('S08b_v1', 8.0, 9.35, 1.0, 'overhead ring'),
 ('S08b_v1', 11.0, 11.6, 1.0, 'they face the crowd'),
 ('S08b_v1', 12.0, 12.5, 1.0, 'blades crossed'),
 ('S09_v3', 1.0, 1.6, 1.0, 'killers cut down'),
 ('S08b_v1', 12.5, 14.3, 1.0, 'regroup back to back on the dip'),
 ('S08_v1', 2.45, 4.0, 1.0, 'the last wave closes in'),
 ('S09_v1', 0.0, 2.2, 1.0, 'the sweep: one arc, killers thrown (the spin after it is cut, Grace)'),
 ('S09_v2', 2.2, 3.7, 1.0, 'match on the killers in the air: the bamboo falls on the last hits'),
 ('S10_v1', 1.5, 4.85, 1.0, 'they stand among the fallen as the music fades'),
]
os.makedirs('media/renders/recut_tmp', exist_ok=True)
parts = []
aparts = []
for i, (c, a, b, sp, why) in enumerate(EDL):
    out = f'media/renders/recut_tmp/p{i:02d}.mp4'
    vf = f'setpts=(PTS-STARTPTS)/{sp},scale=1920:1080:flags=lanczos,fps=30,format=yuv420p'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-to', str(b), '-i', C % c, '-an', '-vf', vf, '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', out], check=True)
    parts.append(out)
    aout = f'media/renders/recut_tmp/a{i:02d}.wav'
    dur_p = (b - a) / sp
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-to', str(b), '-i', C % c, '-vn', '-af', f'atempo={sp},aresample=48000,apad,atrim=0:{dur_p:.4f},afade=t=in:d=0.02,afade=t=out:st={max(0,dur_p-0.03):.4f}:d=0.03', '-ac', '2', aout], check=True)
    aparts.append(aout)
with open('media/renders/recut_tmp/list.txt', 'w') as f:
    f.writelines(f"file '{os.path.basename(p)}'\n" for p in parts)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'media/renders/recut_tmp/list.txt', '-c', 'copy', 'media/renders/recut_tmp/video.mp4'], check=True)
with open('media/renders/recut_tmp/alist.txt', 'w') as f:
    f.writelines(f"file '{os.path.basename(p)}'\n" for p in aparts)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'media/renders/recut_tmp/alist.txt', '-c', 'pcm_s16le', 'media/renders/recut_tmp/sfx.wav'], check=True)
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'media/renders/recut_tmp/video.mp4']).decode())
fade = 0.8
out = 'media/renders/changfengyao-recut-v8.mp4'
SFX_DB = -4   # sound effects relative to the song; raise toward 0 for louder hits
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'media/renders/recut_tmp/video.mp4', '-ss', str(SONG_IN), '-i', SONG, '-i', 'media/renders/recut_tmp/sfx.wav',
  '-filter_complex', f"[0:v]fade=t=out:st={dur-fade}:d={fade}[v];[1:a]atrim=0:{dur},aresample=48000,volume=-3dB[m];[2:a]volume={SFX_DB}dB[s];[m][s]amix=inputs=2:normalize=0:duration=first,afade=t=out:st={dur-1.2}:d=1.2,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
  '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-c:a', 'aac', '-b:a', '256k', '-shortest', out], check=True)
t = 0.0; rows = []
for (c, a, b, sp, why) in EDL:
    d = (b - a) / sp; rows.append(f'{t:5.2f}-{t+d:5.2f}  {c:8s} {a:.2f}-{b:.2f} x{sp}  {why}'); t += d
open('structure/recut/recut_v8_timeline.txt', 'w').write('\n'.join(rows) + f'\ntotal {t:.2f} s, song from {SONG_IN} s\n')
print('\n'.join(rows)); print('total', round(t, 2), 'video', dur)
