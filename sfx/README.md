# Sound effects (sfx)

72 sounds for the edit: 28 cut from our own clips, 10 made in code, 17 picked from two free Kenney packs (CC0: commercial use fine, credit optional; full packs in `_kenney/`) and 17 made from 25 files of Meta's Oculus Audio Pack (`_meta/`, CC BY 4.0).

**Credit rule.** When a posted video uses a sound with `credit: yes`, paste the quoted line from `_meta/ATTRIBUTION.md` into the video description.

`sources.csv` lists what each file is, where it came from (clip and seconds) its number in the preview videos, Grace's verdict, what to use it for, what to avoid, and `lands_at`.

**`lands_at`** is the second inside the file that should meet the picture (the contact, the first step, the loudest point of a swing, the end of a build). Start the sound at: picture moment minus `lands_at`. It is measured from the file. `use_for` and `avoid_for` were written by Claude from the descriptions and measurements, not by listening, so correct them in `sources.csv` when an edit proves them wrong.

- Folders: `fight`, `movement`, `place`, `magic`, `emotion`, `human`. Names ending in `_loop` repeat without a click.
- Keep these out of `music source/`: Studio scans that folder as songs.
- Levels: one-shots peak at -3 dB, place loops sit near -27 dB or lower. Lower them under dialogue and music.
- Metal always comes from real clip sound, never from code (Grace, Dec 4 2026, clash test).
- Watch for hidden music: many clips prompted "no music" still have some. Check a spectrogram before cutting from a new clip.
- To add or retune: edit `CUTS`, `MADE`, `KENNEY` or `META` in `build_sfx.py`, then run it. It rewrites every wav and `sources.csv`, and keeps the verdicts, preview numbers, `use_for` and `avoid_for`.
- The wavs are not in git (`*.wav` is ignored). The script rebuilds them as long as the source clips exist.
