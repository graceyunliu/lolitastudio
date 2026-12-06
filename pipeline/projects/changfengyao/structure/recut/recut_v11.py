# 长风谣 re-cut v9 (Nov 30, Claude as Editor and Cinematographer, after a frame-by-frame review of v8).
# Grace: speed up the parts with no fighting; on the fast action use deliberate zooms or slow downs; try techniques not used yet.
# New in v9: ink bleed (hook into the story), speed ramps on non-action, punch zooms and hit stops on clashes,
# a whip blur into the crowd fight, one slow-motion beat on the decisive sweep, a breathing push on the ending.
# The spin at v8 0:16 (S07 turn) is cut. Song from 0 (first line kept); clip SFX under the song.
import subprocess, os
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
C = 'media/clips/%s_seedance_dreamina.mp4'
SONG, SONG_IN = 'changfengyao_liuyuning.mp3', 0.0
T = 'media/renders/recut_tmp11'; os.makedirs(T, exist_ok=True)
FPS = 30
# (clip, in, out, speed, why, fx)  fx keys: punch=[(t,amount)], hold=[(t,frames)], push=amount, blur=True
EDL = [
 # Speeds are 1.0, 1.25 or 2.5 only: the clips are 24 fps, so 1.25x and 2.5x land on 30 fps cleanly (no dropped or doubled frames = no choppiness).
 ('S06_v1', 0.6, 1.225, 1.25, 'hook 1: killers leap in', {}),
 ('S04_v3', 2.3, 2.8, 1.0, 'hook 2: first clash', {'punch': [(0.2, 0.10)]}),
 ('S08b_v1', 1.5, 2.0, 1.0, 'hook 3: his strike', {}),
 ('S08b_v1', 3.2, 3.7, 1.0, 'hook 4: her strike, snow burst', {}),
 ('S08b_v1', 4.8, 5.3, 1.0, 'hook 5: diving killer, sparks', {'punch': [(0.15, 0.10)]}),
 ('S09_v1', 1.3, 1.8, 1.0, 'hook 6: the sweep arc', {}),
 ('S09_v3', 1.0, 1.5, 1.0, 'hook 7: the burst', {'punch': [(0.05, 0.10)]}),
 ('INK', ('S09_v3', 1.5, 2.1, 1.0), ('S02_v1', 0.0, 1.5, 2.5), 0.6, 'ink bleed: from the flash-forward back to the start'),
 ('S02_v1', 1.5, 2.4, 2.5, 'he walks in (2.5x: no action)', {}),
 ('S03_v1', 2.2, 3.4, 1.25, 'the draw, push in', {'push': 0.08}),
 ('S04_v3', 1.9, 2.45, 1.25, 'lunge', {}),
 ('S04_v3', 2.45, 3.3, 1.0, 'contact: punch zoom and a 3-frame hit stop', {'punch': [(0.08, 0.12)], 'hold': [(0.1, 3)]}),
 ('S04_v2', 0.25, 1.0, 1.25, 'second angle: her answering slash', {'punch': [(0.25, 0.08)]}),
 ('S04_v3', 3.3, 3.9, 1.25, 'they break apart', {}),
 ('S04_v3', 5.6, 6.8, 1.25, 'chase', {}),
 ('S04_v2', 3.0, 4.5, 1.25, 'low tracking chase, trunks whip past', {}),
 ('S04_v2', 5.6, 6.8, 1.25, 'he runs up the bamboo (Grace liked it, restored)', {}),
 ('S05_v1', 0.6, 1.9, 1.0, 'they collide in the grove, snow kicked up', {'punch': [(0.85, 0.10)]}),
 ('S05_v1', 4.7, 5.2, 1.0, 'jump cut to the lock (dead sparring 1.9 to 4.7 cut)', {'punch': [(0.04, 0.08)]}),
 ('S06_v1', 0.5, 2.4, 1.0, 'killers drop', {}),
 ('S06b_v1', 1.4, 2.1, 1.0, 'the look', {}),
 ('S08_v1', 0.5, 1.5, 2.5, 'killers close in (2.5x: no action)', {}),
 ('S08_v1', 1.5, 1.75, 2.5, 'whip out', {'blur': True}),
 ('S08b_v1', 0.4, 0.52, 1.0, 'whip in', {'blur': True}),
 ('S08b_v1', 0.52, 6.5, 1.0, 'crowd fight (Grace: looks great); punch on the two spark hits', {'punch': [(1.10, 0.10), (4.85, 0.12)]}),
 ('S08b_v1', 6.5, 7.0, 1.0, 'a killer swings in from the foreground', {}),
 ('S08b_v1', 8.0, 9.35, 2.5, 'overhead ring (2.5x)', {}),
 ('S08b_v1', 11.0, 11.6, 1.0, 'they face the crowd', {}),
 ('S08b_v1', 12.0, 12.5, 1.0, 'blades crossed', {}),
 ('S09_v3', 0.0, 1.6, 1.0, 'the charge and the cut: hit stop on the burst', {'punch': [(1.02, 0.10)], 'hold': [(1.05, 3)]}),
 ('S08b_v1', 12.5, 14.6, 1.0, 'regroup back to back on the dip', {}),
 ('S08_v1', 2.45, 4.0, 2.5, 'the last wave (2.5x)', {}),
 ('S09_v1', 0.0, 1.45, 1.0, 'they rush in', {}),
 ('S09_v1', 1.45, 2.05, 0.35, 'the one slow-motion beat: the decisive sweep (motion-interpolated)', {'push': 0.06, 'interp': True}),
 ('S09_v1', 2.05, 2.2, 1.0, 'back to speed', {}),
 ('S09_v2', 2.2, 3.7, 1.0, 'the bamboo falls on the last hits', {}),
 ('S10_v1', 1.5, 4.5, 1.0, 'they stand among the fallen; slow push as the music fades', {'push': 0.06}),
]

def zexpr(fx, dur):
    z = '1'
    for t, a in fx.get('punch', []):
        z += f'+{a}*between(in/{FPS},{t},{t}+1.5)*exp(-(in/{FPS}-{t})/0.16)'
    if fx.get('push'):
        z += f"+{fx['push']}*in/({FPS}*{dur:.3f})"
    return z

def nf(f): return int(subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v','-show_entries','stream=nb_read_frames','-of','csv=p=0',f]).decode())/FPS

def run(args): subprocess.run(['ffmpeg', '-v', 'error', '-y'] + args, check=True)

def audio(c, a, b, sp, dur_p, out):
    tempo = f'atempo={sp}' if sp >= 0.5 else f'atempo=0.5,atempo={sp/0.5}'
    run(['-ss', str(a), '-to', str(b), '-i', C % c, '-vn', '-af', f'{tempo},aresample=48000,apad,atrim=0:{dur_p:.4f},afade=t=in:d=0.02,afade=t=out:st={max(0,dur_p-0.03):.4f}:d=0.03', '-ac', '2', out])

# ink noise texture (once)
noise = f'{T}/ink_noise.png'
if not os.path.exists(noise):
    run(['-f', 'lavfi', '-i', 'nullsrc=s=960x540,geq=lum=random(1)*255:cb=128:cr=128,format=gray,gblur=sigma=22,lut=y=clip((val-128)*9+128\\,0\\,255)', '-frames:v', '1', noise])

parts, aparts, rows, t = [], [], [], 0.0
for i, e in enumerate(EDL):
    out, aout = f'{T}/p{i:02d}.mp4', f'{T}/a{i:02d}.wav'
    if e[0] == 'INK':
        _, A, B, D, why = e
        v = 'setpts=(PTS-STARTPTS)/{},fps=30,scale=1920:1080:flags=lanczos,trim=duration={},setpts=PTS-STARTPTS,format=gbrp'
        prog = f'st(0,0.62*(1-hypot(X-W/2,Y-H/2)/hypot(W/2,H/2))+0.38*p(X,Y)/255);st(1,1.05-1.2*T/{D})'
        fc = (f"[0:v]{v.format(A[3], D)}[a];[1:v]{v.format(B[3], D)}[b];"
              f"[2:v]geq=lum='{prog};clip((ld(0)-ld(1))*12,0,1)*255',scale=1920:1080,format=gbrp[m];"
              f"[3:v]geq=lum='{prog};clip(1-abs(ld(0)-ld(1))*14,0,1)*235',scale=1920:1080,format=gbrp[n];"
              f"color=c=0x14100e:s=1920x1080:r=30:d={D},format=gbrp[k];"
              f"[a][b][m]maskedmerge[ab];[ab][k][n]maskedmerge,format=yuv420p,trim=duration={D}[v]")
        run(['-ss', str(A[1]), '-to', str(A[2]), '-i', C % A[0], '-ss', str(B[1]), '-to', str(B[2]), '-i', C % B[0],
             '-loop', '1', '-framerate', '30', '-t', str(D), '-i', noise, '-loop', '1', '-framerate', '30', '-t', str(D), '-i', noise,
             '-filter_complex', fc, '-map', '[v]', '-an', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', out])
        dur_p = nf(out); audio(B[0], B[1], B[2], B[3], dur_p, aout)
        label = f'ink {A[0]} > {B[0]}'
    else:
        c, a, b, sp, why, fx = e
        dur_p = (b - a) / sp
        vf = f'setpts=(PTS-STARTPTS)/{sp},' + (f'minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1,' if fx.get('interp') else '') + f'fps={FPS},scale=1920:1080:flags=lanczos'
        if fx.get('punch') or fx.get('push'):
            vf += f",scale=2880:1620:flags=lanczos,zoompan=z='{zexpr(fx, dur_p)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps={FPS}"
        if fx.get('blur'):
            vf += ',avgblur=sizeX=70:sizeY=1'
        for ht, n in fx.get('hold', []):
            vf += f',loop=loop={n}:size=1:start={int(round(ht*FPS))}'
            dur_p += n / FPS
        if fx.get('hold'):
            vf += f',setpts=N/{FPS}/TB'
        vf += ',format=yuv420p'
        run(['-ss', str(a), '-to', str(b), '-i', C % c, '-an', '-vf', vf, '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', out])
        dur_p = nf(out); audio(c, a, b, sp, dur_p, aout)
        label = f'{c:8s} {a:5.2f}-{b:5.2f} x{sp}'
    parts.append(out); aparts.append(aout)
    rows.append(f'{t:5.2f}-{t+dur_p:5.2f}  {label}  {why}'); t += dur_p

open(f'{T}/list.txt', 'w').writelines(f"file '{os.path.basename(p)}'\n" for p in parts)
run(['-f', 'concat', '-safe', '0', '-i', f'{T}/list.txt', '-c', 'copy', f'{T}/video.mp4'])
open(f'{T}/alist.txt', 'w').writelines(f"file '{os.path.basename(p)}'\n" for p in aparts)
run(['-f', 'concat', '-safe', '0', '-i', f'{T}/alist.txt', '-c', 'pcm_s16le', f'{T}/sfx.wav'])
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{T}/video.mp4']).decode())
fade, SFX_DB = 0.8, -4
out = 'media/renders/changfengyao-recut-v11.mp4'
run(['-i', f'{T}/video.mp4', '-ss', str(SONG_IN), '-i', SONG, '-i', f'{T}/sfx.wav',
  '-filter_complex', f"[0:v]fade=t=out:st={dur-fade}:d={fade}[v];[1:a]atrim=0:{dur},aresample=48000,volume=-3dB[m];[2:a]volume={SFX_DB}dB[s];[m][s]amix=inputs=2:normalize=0:duration=first,afade=t=out:st={dur-1.2}:d=1.2,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
  '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out])
open('structure/recut/recut_v11_timeline.txt', 'w').write('\n'.join(rows) + f'\ntotal {t:.2f} s\n')
print('\n'.join(rows)); print('total', round(t, 2), 'video', dur)
