# Audience mining (live since Dec 26 2026; replaced the weekly run in `../topic-mining`)

Reads what English-speaking C-drama, AI romance and romantasy fans write on YouTube. Goal: a North American audience.
Edit channels, searches and word lists in `config.json`.

1. **Find videos.** Fixed channels plus searches, in four groups (cdrama, ai_romance, romantasy, own), each with its own cap.
   `exclude_titles` drops CEO and billionaire dramas; `must_say` keeps K-drama edits out of the cdrama group.
2. **Language screen** (`lang.py`, no model). `audience`: at least half of the comments we can identify are English.
   `taste`: another language leads, so look at the craft and skip the comments. `too_few`: not enough to tell.
   English is not the same as North American: YouTube does not say where a viewer lives.
3. **Audience.** English comments of the last 28 days: words, feelings, objections, one decision. Counts are made in code.
   `usable` means 3 comments on 2 videos. Words are counted by searching every comment read.
4. **Rising.** Videos of the last 7 days by views per day.
5. **Moments.** As before, from new comments only.
6. **AI watch list** (Dec 28 2026). 15 channels making AI fantasy romance for English speakers, in `watch` in `config.json`: latest 15 uploads each,
   with views, likes and comments exactly as YouTube returns them. No scores or averages: YouTube's API policy (III.E.4.h) bars metrics
   calculated from its data unless Google accepts an analytics amendment. `new: true` means published since the last run.
   Test it for free from the Actions tab with "watch_only". To add a channel give its `id`, `handle`, or one `video` id.

## Every other day, with nothing remembered

It runs on odd days of the month, so `previous_run()` works out the last run from today's date. Moments use full days from
that date up to yesterday: each comment falls in one run only. The audience section still reads 28 days, and `new_comments`
says how many arrived since the last run. In `rising`, `new: true` means published since the last run.
If a run fails, run it again the same day by hand, or its comments are skipped for moments. If the cron changes, change
`previous_run()` too.

## Cost

Test run on Dec 26 2026: 0.25 USD, 29 videos, 940 English comments. About 15 runs a month: about 4 USD.
Hard stop per run: `cap_usd`. YouTube: about 1,000 units a run (9 searches at 100, the rest 1 each) of 10,000 a day.

## Report

`report.json` keeps every old field, so Studio still reads it. New: `rising[]`, `watch[]`, `watch_missing[]`, `audience`, `run.last_run`,
`run.new_comments`, and `channel`, `group`, `list`, `languages` on each video. No commenter names; handles are cut from the text.
The repo is public: never commit a report. Delete it within 30 days (YouTube API policy).

The workflow is `.github/workflows/yt-topic-mining.yml`.
