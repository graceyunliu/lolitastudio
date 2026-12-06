# 长风谣 v8 frame-by-frame review and the v9 technique pass (Editor and Cinematographer, Nov 30, 2026)

Grace's brief: speed up the parts with no fighting. On the fast action, use deliberate zooms or slow downs. Try techniques this film has not used yet. Cut the spin at 0:16.
Method: v8 contact sheets every 0.25 s (`media/qc/review/v8_ff_*.jpg`), then v9 checked the same way (`v9_ff.jpg`, ink frames in `v9_ink.jpg`).

## v8, frame by frame (what was slow or wrong)
| v8 time | Shot | Finding |
|---|---|---|
| 3.0-4.5 | S02 walk | 1.5 s of walking toward camera, no action |
| 4.5-5.9 | S03 hand on grip | nearly still for 1.4 s |
| 5.9-6.6 | S04 lunge | slow approach before contact; the contact itself passes with no weight |
| 12.0-12.5 | S05 lock | static close |
| 14.75-15.5 | S08 killers close in | overhead, the pair standing still |
| 15.75-17.3 | S07 turn | the spin Grace flagged: they twirl around each other, reads as decoration |
| 23.5-24.9 | S08b overhead ring | 1.4 s nearly static |
| 28.5-30.0 | S08 last wave | overhead, small movement, slowest stretch of the ending |
| 30.25-32.25 | S09 sweep | the decisive blow plays at normal speed and is gone; no emphasis |

## What v9 does (techniques new to this film)
- **Ink bleed (水墨晕染), 3.0-3.6 s:** the hook (a flash-forward) bleeds through ink into the walk-in, so it reads as "how it began". The kb recipe (`ffmpeg-effects.md`): a noise and radial mask, with dark ink along the edge. Used once, at the only real time jump.
- **Speed ramps on non-action:** walk 1.6x, draw 1.5x, killers closing in 2x, overhead ring 1.6x, last wave 2x.
- **Punch zoom (冲击推近) on contact:** the first clash, the blades lock, the two spark hits in the crowd fight, the burst in S09_v3. This is the film's signature, tied to the hits only.
- **Hit stop (顿帧), 3 frames:** on the first clash and the S09_v3 burst (allowed by the wuxia lean; it is not a full freeze).
- **Whip blur into the fight, 14.5 s:** replaces the S07 spin. It goes straight from the killers closing in to the crowd fight.
- **One slow-motion beat:** the decisive sweep slowed to 0.35x (30.1-31.8 s), with a small push in. The wuxia lean allows one slowdown, on the decisive blow only.
- **Breathing push:** a slow push in on the draw and on the final shot, so still shots keep moving.
- **Added action:** the rest of the grove exchange before the lock, a killer swinging in from the foreground, and the S09_v3 charge.

## Ruled out, and why
- **Dissolves:** the kb joins rule says blend only where place or time jumps and no person is the same size on both sides. The one time jump got the ink bleed instead.
- **White flash, memory dissolve:** the wuxia lean avoids them (viewers read them as covering weak fights).
- **Step print:** used in jiuweihu4 and allowed for wuxia, but this film already has its one marked moment in the slow-motion sweep.

## Timing against the song
The crowd fight starts at 14.5 s (on the lift at 15). The sweep slows on the swell into the drop. The bamboo falls at 32.1-33.1 s on the drop and the final hits. It runs 36.9 s at -14.4 LUFS.

## Still weak
- The chase from above (9.0-9.3 s) is blurry in the source.
- The lock (12.0-12.6 s) is still a held close; the push keeps it moving, but it has no action.
- The last wave (28.5-29.0 s) is now 0.8 s at 2x. A new S08c clip, with him leading, would replace it.

Approved by Grace: not yet

## v10 (Grace: 0:09 to 0:12 still slow and choppy)
- **Choppy, the cause:** the Seedance clips are 24 fps and the film is 30 fps. The 1.3x, 1.5x, 1.6x and 1.7x speed-ups dropped and doubled frames unevenly. v10 uses only 1.0x, 1.25x (24 x 1.25 = 30, every frame shown once) and 2.5x (every other frame). The slow-motion sweep is motion-interpolated (minterpolate) instead of repeating frames.
- **Slow, the cause:** S05 from 1.9 to 4.7 s was dead sparring: blades touching, nobody moving. v10 keeps the collision with the snow kicked up (0.6 to 1.9 s), then jump-cuts to the lock.
- **The blurry overhead chase is replaced** by S04_v2's low tracking shot, with trunks whipping past the lens.
- **Added a second angle on the first clash** (S04_v2, her answering slash) and a 7th hook hit. This keeps the bamboo fall on the drop (31.8 to 32.8 s).
