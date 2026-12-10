# Weekly 短剧 topic mining

Finds moments viewers of AI 短剧 and 古风/仙侠 shorts want and didn't get, and keeps the ones
that fit the lane in `config.json`. Runs weekly (Mondays 13:00 UTC) and by hand from the
Actions tab: workflow **YouTube 短剧 topic mining** (`.github/workflows/yt-topic-mining.yml`).

## Four steps

1. **Mine**: new comments (last `WINDOW_DAYS`, default 7) on the most-viewed recent videos for
   the searches in `config.json`. A regex drops "first", emoji-only, links/promos and song asks.
   Claude (Sonnet 5.5, low effort) keeps only comments that show a want.
2. **Angle**: keep wants that fit the lane, work in 1 to 3 minutes and are doable with AI video.
3. **Saturation**: drop story types already everywhere on 红果/Douyin unless the want keeps going
   unmet (`gap`) or the trope can be flipped (`flip`). This is the model's judgment, not live data.
4. **Coverage**: skip anything already in `pipeline/demand_research/backlog.json` (local only, see below).

Steps 2 to 4 are one Claude call (medium effort).

## Cost

Capped at `cap_usd` (1.50 USD) per run: before each call the script checks the worst case and
stops early if it would pass the cap (`run.stopped`). Every call is logged in `run.cost_log`.
YouTube: about 600 to 700 units per run (6 searches at 100 units, the rest 1 unit each).

Secrets: `YOUTUBE_API_KEY`, `ANTHROPIC_API_KEY`.

## Output

The run uploads a 14-day artifact `topic-mining-<run>` with:

- `report.json`: the report (fields below). Holds up to about 30 public comments as samples, no names.
- `raw.json`: every comment read, no names.

**This repo is public.** Neither file is ever committed. YouTube API policy: delete both
within 30 days of the run. The public job summary shows numbers and cost only.

### report.json

| field | meaning |
|---|---|
| `kind`, `version` | `youtube-topic-mining`, 1 |
| `run.date`, `run.window_days`, `run.since` | when, and which comments were read |
| `run.videos`, `comments_read`, `after_filter`, `dropped`, `wants_found` | funnel counts |
| `run.cost_usd`, `cap_usd`, `cost_log[]`, `youtube_units`, `model`, `stopped` | cost and limits |
| `summary` | one or two sentences |
| `moments[]` | passed moments, highest support first: `title`, `want`, `angle`, `lane` (古风/仙侠 or 现实向文艺), `tag` (fresh, gap, flip), `tag_note`, `ai_note`, `support`, `samples[]` (≤3) |
| `cant_make[]` | top wants she can't make yet: `want`, `reason` (不在你的风格线, 超过3分钟, AI 现在做不好, 已经饱和, 已在 backlog), `note`, `support` |
| `samples[]` | 10 comments: `text`, `likes`, `date`, `video`, `url` |
| `coverage` | `backlog_entries`, `note` |
| `completion_rates` | null for now (slot for posted videos' completion rates) |
| `notes[]`, `videos[]` | caveats; videos read (`title`, `url`, `views`, `new_comments`) |

### backlog.json

`{"entries": [...]}`, one entry per moment she picks: `id`, `title`, `want`, `angle`, `lane`,
`source_wants[]`, `status` (idea, in_production, posted), `added`, `video_url`, `completion_rate`.
The miner creates it empty if missing. `pipeline/demand_research/` is gitignored, so the backlog
stays on her machine and never reaches this public repo. That also means the weekly GitHub run
sees no backlog: Studio's Demand Research page should hide moments already in the backlog when
it shows a report (or run `mine.py` locally, where the backlog is present).
