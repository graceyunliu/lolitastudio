# 长风谣 re-cut v4 (faster, with the S08b crowd fight;  (v3 timing + the clips' own sound effects under the song) (Nov 30, Claude): faster wuxia pacing, cut to the guide track.
# Song plays from the start (Grace: keep the first line); the film runs the full 36.8 s.
import subprocess, os, json
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
C = 'media/clips/%s_seedance_dreamina.mp4'
SONG, SONG_IN = 'changfengyao_liuyuning.mp3', 0.0
# (clip, in, out, speed, why)
EDL = [
 ('S09_v2', 1.0, 2.0, 1.0, 'cold open: one impact from the sweep'),
 ('S02_v1', 0.0, 1.8, 1.0, 'he walks in'),
 ('S03_v1', 2.0, 3.4, 1.0, 'the draw (one hand close-up only; v4 had two)'),
 ('S04_v3', 1.6, 3.9, 1.0, 'lunge cut in late: contact about 1 s after the cut'),
 ('S04_v3', 4.4, 6.8, 1.7, 'he breaks off, she chases'),
 ('S04_v2', 5.6, 6.8, 1.5, 'chase from above'),
 ('S05_v1', 1.2, 3.4, 1.3, 'exchange in the grove'),
 ('S05_v1', 4.5, 5.5, 1.0, 'blades lock'),
 ('S06_v1', 0.0, 2.4, 1.6, 'killers drop'),
 ('S06b_v1', 1.3, 2.2, 1.0, 'the look'),
 ('S08_v1', 0.5, 1.7, 1.2, 'killers close in'),
 ('S07_v1', 0.3, 2.8, 1.4, 'they turn back to back on the lift'),
 ('S08b_v1', 0.4, 6.5, 1.0, 'crowd fight from the peak: his chain, her sweep, the diving killer'),
 ('S08b_v1', 8.0, 9.0, 1.0, 'overhead ring'),
 ('S08b_v1', 11.0, 11.6, 1.0, 'they face the crowd'),
 ('S08b_v1', 12.0, 12.5, 1.0, 'blades crossed'),
 ('S09_v3', 1.0, 1.6, 1.0, 'killers cut down'),
 ('S09_v2', 0.5, 2.3, 1.2, 'second wave thrown back (shortened)'),
 ('S08b_v1', 12.5, 14.0, 1.0, 'regroup back to back on the dip'),
 ('S08_v1', 2.45, 3.5, 1.0, 'the last wave closes in'),
 ('S07_v1', 2.8, 4.0, 1.0, 'ready'),
 ('S09_v1', 0.0, 3.5, 1.0, 'the sweep on the final hits'),
 ('S10_v1', 2.2, 4.85, 1.0, 'still ending as the music fades'),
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
out = 'media/renders/changfengyao-recut-v5.mp4'
SFX_DB = -4   # sound effects relative to the song; raise toward 0 for louder hits
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'media/renders/recut_tmp/video.mp4', '-ss', str(SONG_IN), '-i', SONG, '-i', 'media/renders/recut_tmp/sfx.wav',
  '-filter_complex', f"[0:v]fade=t=out:st={dur-fade}:d={fade}[v];[1:a]atrim=0:{dur},aresample=48000,volume=-3dB[m];[2:a]volume={SFX_DB}dB[s];[m][s]amix=inputs=2:normalize=0:duration=first,afade=t=out:st={dur-1.2}:d=1.2,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
  '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-c:a', 'aac', '-b:a', '256k', '-shortest', out], check=True)
t = 0.0; rows = []
for (c, a, b, sp, why) in EDL:
    d = (b - a) / sp; rows.append(f'{t:5.2f}-{t+d:5.2f}  {c:8s} {a:.2f}-{b:.2f} x{sp}  {why}'); t += d
open('structure/recut/recut_v5_timeline.txt', 'w').write('\n'.join(rows) + f'\ntotal {t:.2f} s, song from {SONG_IN} s\n')
print('\n'.join(rows)); print('total', round(t, 2), 'video', dur)
