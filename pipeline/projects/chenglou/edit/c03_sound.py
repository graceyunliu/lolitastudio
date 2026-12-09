#!/usr/bin/env python3
"""Sound pass for the C03 cut (Dec 8 2026), run after tools/montage.py renders edit/c03.yaml.
The montage engine keeps the clip sound on every segment once any segment keeps it, and silences a step-printed
segment. This pass does what the edit plan asks: (1) puts the clip's own sound back under the step-printed fall,
(2) the signature silence from just after the sword's thud to the end wide, (3) loudness to -14 LUFS.
Usage: python3 edit/c03_sound.py <render.mp4> <C03_take1.mp4> <out.mp4>"""
import subprocess, sys
r, src, out = sys.argv[1:4]
FALL_AT, FALL_SRC, FALL_DUR = 15.15, 17.64, 1.04   # cut time, source time, length of the step-printed fall
SIL_A, SIL_B = 21.35, 23.73                         # silence: after the thud's ring, back on the end wide
fall = (f"[1:a]atrim=start={FALL_SRC}:duration={FALL_DUR},asetpts=PTS-STARTPTS,afade=t=in:d=0.05,"
        f"afade=t=out:st={FALL_DUR-0.08}:d=0.08,adelay={int(FALL_AT*1000)}:all=1[f]")
gain = (f"volume='if(lt(t,{SIL_A}),1,if(lt(t,{SIL_A+0.15}),1-(t-{SIL_A})/0.15,"
        f"if(lt(t,{SIL_B}),0,if(lt(t,{SIL_B+0.25}),(t-{SIL_B})/0.25,1))))':eval=frame")
fg = f"{fall};[0:a][f]amix=inputs=2:normalize=0:duration=first,{gain},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", r, "-i", src, "-filter_complex", fg, "-map", "0:v", "-map", "[a]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out], check=True)
print(out)
