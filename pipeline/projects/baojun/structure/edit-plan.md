# 暴君之争 · edit plan and QC, take 1 (2026-12-03, 21:00)

Clip: `media/clips/G01_take1.mp4` (Seedance 2.5, one 30 s generation, 24 fps, its own sound effects, no music). Edit file: `edit/edit.yaml` (v2). Render: `media/renders/baojun-v2.mp4`, 29.75 s, with the song (Luz Roja Slowed 0:24 to 0:54) under the clip's sound. Gates intent to produce waived by Grace (Dec 3, 20:45); `fight` added to modules.

## Story in one line
Allies break the dragon's shield; she shows the moon mark; he turns his sword on her; the dying dragon throws them apart and splits the canyon between them.

## Material (Script supervisor, `lgc.py qc` every 0.5 s plus 0.1 s strips at each cut and hit)
| Beat | Source | Usable | Best moment | Flags |
|---|---|---|---|---|
| 1 dragon, shield | 0.00 to 2.12 | all | roar, shield out | none |
| 2 over her shoulder | 2.12 to 3.70 | all | he points at the shield | mural wall reads Egyptian |
| 3 shield break | 3.70 to 4.90 | all | shards at 4.10 | none |
| 4 her run | 4.90 to 7.33 | all | three bursts at 5.25, 6.00, 6.75 | Egyptian wall |
| 5 dragon down | 7.33 to 9.37 | all | the held breath | angle not the picked high angle (dusk lost to night) |
| 6 the mark | 9.37 to 10.87 | all | mark lights about 10.0 | none |
| 7 his eyes | 10.87 to 12.99 | all, weak | the eye | a blurred shape covers the left half; frame very dark |
| 8 the leap | 12.99 to 15.65 | all | his sword turns | dragon face off-model in the front view; motion near still 13.6 to 15 |
| 9 the clash | 15.65 to 18.57 | all | sparks at 15.95 | none |
| 10 swell and blast | 18.57 to 23.77 | to 23.70 | blast 22.10 | near still 19 to 21.9 (figures frozen in the air) |
| 11, 12 crack, standoff | 23.77 to 30.08 | all but 26.00 to 26.33 | crack opens 24.10; moon standoff | 李白 briefly on her side 26.00 to 26.33 |

## Feeling per section
0 to 7.3 attack (fast, bright dusk) · 7.3 to 13 the turn (quiet, the music drops out) · 13 to 22 the betrayal and the build · 22.1 the blast (the one 震撼 moment) · 23.8 to end stillness, the standoff.

## Decisions (Editor, kb/craft/editing.md sections 1, 7; fight-rhythm.md; L072)
- No re-timing and no speed ramps: the take already sits on the song (cuts at 7.33, 9.37, 12.99, the blast at 22.1 and the quiet at 23.8 are within 0.1 to 0.7 s of the song's turns).
- Hits by strength (Studio `hits`): 4.10 shield (2), 5.25, 6.00, 6.75 soldiers (1 each), 15.95 clash (2), 22.10 blast (3), 24.10 crack (1). Each hit: flash, punch zoom, shake, sub boom.
- One hit-stop, on the blast (2 held frames, 0.07 s). Paid back by cutting 0.07 s of dust at the end of beat 10, so every cut after it stays on the song.
- Removed 26.00 to 26.33 (the side swap) inside the slow pull-back; the film ends 0.33 s earlier, on the quiet, where nothing needs the song.
- Grade: film_hard, grain 6, vignette, saturation 0.95 (Creative director: keeps the ochre world, her blue and his grey-green apart).
- Not fixable in the edit (take 2 list): the Egyptian murals, the shape over beat 7, the dragon's front face, beat 5's angle. No crop rescue (L004).

## Checks after render
- `lgc.py check baojun` on v2: 9 checks, 0 failed, 1 warning (black 29.53 to 29.67 s, the fade out; expected). Loudness -15.0 LUFS, peak -1.9 dBFS.
- Flash frames measured in the render at 4.10, 5.23, 6.00, 6.77, 15.97, 22.13 and 24.10: every one on its contact frame (strips checked at 0.033 s). v1 had the crack flash at 23.85, before the crack opened; moved in v2.
- Song fit: segment starts in the render are identical to the source cuts after the blast (23.77), so the hold payback worked.
- Safe zone (`media/qc/baojun-v2-safe-tiktok.jpg`): in the last shot both figures stand near the frame edges; 李白 on the right sits under TikTok's button column. No text in the film yet.
- Export size: 428 MB at CRF 16 with grain (115 Mbit/s). For posting, re-encode at CRF 20 to 22 (`encode: {crf: 20}` in edit.yaml); the proxy in `media/qc/` is CRF 22, 28 MB.

## v3 (21:15): 15.95 s
Grace (21:11): "again it's too slow... cut out more... speed up"; (21:12): "can probably be cut into a 15-20s video". Each beat cut to its moving part (frozen 19 to 21.9 and the static ends of beats 1, 2, 5, 7, 12 dropped); her run and the leap at 1.25x (24 fps in a 30 fps edit: 1.0, 1.25 or 2.5 only); slow push zooms on the dragon down, the mark and his eyes; the song re-anchored so the blast sits on its loudest half second (audio_offset 35.22, the full bass now lands on the shield break). Check: 0 failed; warnings for length against the 30 s target and the fade. Flashes measured at 2.43, 3.10, 3.70, 4.30, 8.57, 10.80, 12.13 (all on contact). Still slow in the render: dragon down (1.0 s, near still) and the last standoff (3.0 s).
