# Sound effects (sfx)

55 sounds for the edit: 28 cut from our own clips, 10 made in code, 17 picked from two free Kenney packs (CC0: commercial use fine, credit optional). The full packs are in `_kenney/`.
`sources.csv` lists what each file is, where it came from (clip and seconds) and its number in the preview videos and Grace's verdict.

- Folders: `fight`, `movement`, `place`, `magic`, `emotion`. Names ending in `_loop` repeat without a click.
- Keep these out of `music source/`: Studio scans that folder as songs.
- Levels: one-shots peak at -3 dB, place loops sit near -27 dB or lower. Lower them under dialogue and music.
- Metal always comes from real clip sound, never from code (Grace, Dec 4 2026, clash test).
- Watch for hidden music: many clips prompted "no music" still have some. Check a spectrogram before cutting from a new clip.
- To add or retune: edit `CUTS`, `MADE` or `KENNEY` in `build_sfx.py`, then run it. It rewrites every wav and `sources.csv`, and keeps the verdicts and preview numbers.
- The wavs are not in git (`*.wav` is ignored). The script rebuilds them as long as the source clips exist.
