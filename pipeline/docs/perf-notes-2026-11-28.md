# Studio slowness: first measurements (chair, 2026-11-28 02:30)

Grace (02:26): Studio is running slower and slower; wants a tech debt and optimization pass. Measured from a Chrome tab on her Mac (Studio running the old code, before the pending restart).

| Request | Time | Size | Notes |
|---|---|---|---|
| `/` (ui.html) | 13 ms | 218 KB | fine |
| `/api/state` | 230 to 280 ms | 63 KB | every load and every fp change; works out progress, next steps, stills checks, lessons each call |
| `/api/upcoming` | about 1000 ms | 13 KB | slowest API call |
| `/thumb` | about 1340 ms each (27 in a few minutes) | | cache key is path + mtime + width (ui.py near line 3135); tonight's test runs touched the mtimes of real stills, so the cache missed and PIL re-encoded 2 to 3 MB PNGs |
| `/api/fp` | 84 ms, every 3 s per open tab (ui.html line ~1371) | | 88 calls in a few minutes from one tab; every open Studio tab (Grace's, the chair's, agents') polls it |
| `/api/jobs` | 79 ms, every 5 s while a job runs, 20 s otherwise | | 73 calls |

First suspects, to confirm with profiling: thumbnail cache misses (mtime in the key), the 3 s fingerprint poll multiplied by open tabs, `/api/state` recomputing everything on each call, `/api/upcoming`, Room polling while the Room tab is open, and the growth of ui.py (3,386 lines), ui.html (2,139), room.py (2,884). The .thumbs folders are never pruned.
