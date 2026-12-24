# Production audio / 音乐与音效

Use this from a production chat. The commands read the current bank from any folder. They do not open Studio or change the project. Keep the normal gates, seat cards and form rules.

## Source and intent

For a music video or wordless cut, start with the feeling, visible action and intended length. Search the bank, then check the matching entries in `kb/shenmei/songs.md` for context. For a dialogue film, skip song selection and start with the voices and place.

```sh
python3 ~/lolitagc/quick/audio.py song 守护
python3 ~/lolitagc/quick/audio.py song longing
python3 ~/lolitagc/quick/audio.py mix
python3 ~/lolitagc/quick/audio.py song 588907142512c2f0 --json
```

Omit keywords to see every entry. Terms match together. A few Chinese terms have English search hints. Try a single English term if a phrase misses. Search results are candidates. Check the meaning against the story and keep mixes separate until a specific track is identified.

**Music under a scene (BGM).** `python3 ~/lolitagc/quick/audio.py bgm loss` (or 转折, 回忆, climax, secret) finds free instrumentals by their job in the story. These may sit under dialogue. Leave the words out to see all of them. A result that says CHECK RIGHTS BEFORE POSTING needs its original page opened first. The ordinary `song` search leaves them out.

Shortlist two or three recordings. Lock one at source for a lyric MV. Use the existing song brief or the quick run's plan/log. Keep each choice to one line with title, exact recording ID, source in/out, what the passage means, the visible decision it supports and anything still to verify. A URL alone belongs in the run's reference notes until a recording is available.

## Edit and lyric timing

```sh
python3 ~/lolitagc/quick/audio.py song 588907142512c2f0 --span 40 68
```

The span is in seconds from the start of that recording, end excluded. It returns beats and per-second loudness in the requested range, plus whole-song sections, breaks and candidate windows. For an unretimed excerpt, subtract source in and add timeline in to place a source beat. Compare the payoff and held shots with the shortlisted recordings after the rough cut. Use the existing measurements. Never measure a banked song again.

**Meaning and timing serve different jobs.** The words map gives approximate meaning, sometimes off by about two seconds. Use it for story selection. For captions and lip sync, check timing against the exact recording. If available, keep reusable full-recording timing under `music source/timing/<16-character bank ID>/` as `lines.lrc`, `lines.srt` or `words.json`. The lookup lists files there without judging their accuracy. Keep trimmed, retimed or translated edits in the run folder. If timing is missing, say so. Never turn a paraphrase into a caption.

## Sound pass for either form

Use the take's own clean sound first. Read `sfx/README.md` and `kb/craft/editing.md` §1d before selecting an effect.

```sh
python3 ~/lolitagc/quick/audio.py sfx 雪 脚步
python3 ~/lolitagc/quick/audio.py sfx place --loop
python3 ~/lolitagc/quick/audio.py sfx sword_clash --json
```

Use the description to distinguish one step, walking and marching. Check source and verdict in the JSON. Blank verdicts are usable. The tool hides common rejection labels. Respect any other restrictions in the notes. Skip missing files. Results show what to use a sound for, what to avoid, and `lands_at`: start the file at the picture moment minus `lands_at`. If a result says CREDIT NEEDED, put the line from `sfx/_meta/ATTRIBUTION.md` in the edit plan and the video description. Record the effect's path and landing second in the edit plan. If a sound fails in context, record why in the edit notes and `sfx/sources.csv` as already specified in §1d.

## Release and upkeep

Keep the exact recording, offset and platform sound decision with the cut. Treat bank music as a guide until the intended use is confirmed for each platform. Keep the two catalogs authoritative. Add songs through the existing music bank process and effects through the SFX process. The lookup reads both fresh on every call.
