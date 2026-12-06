# Studio Room: first live run on the Mac

For Grace, Nov 26, 2026. The Room (Phase 0 and Phase 1 of `docs/SPEC-studio-room-v1-2026-11-26.md`) was built and tested with a stand-in for Claude. It has never talked to the real Claude Code on your Mac yet. These steps do that, in about five minutes, using a few small calls on your Claude plan (no API key, no bill, no generation, nothing posted).

## 1. Check Claude Code (2 small calls)

Open Terminal and run:

```
cd ~/lolitagc/pipeline
python3 bin/room.py check
```

If it says `No module named 'yaml'`, run it as `/usr/bin/python3 bin/room.py check` (the Python Studio uses).

Good output looks like this (your version number and paths will differ):

```
  [ok] Claude Code found: /Users/graceliu/.local/bin/claude (PATH)
  [ok] Version: 2.1.3xx
  [ok] Signed in: yes
  [ok] Smoke call: answered 'OK', apiKeySource 'none'
  [ok] Seat call with the Room's flags (V3, V6, V10): structured_output returned; .env read denied; _to_delete read denied; docs readable; no file written; ...
READY: Claude ready: signed in with your Claude plan (v2.1.3xx)
```

It also prints the exact command a seat is started with, and the fields Claude Code reported. The seat test runs in `team/.run/check/` next to a fake `.env` that holds no secret, so nothing private is read even if a rule fails.

## 2. One real turn in 九尾狐 III (6 calls)

```
python3 bin/room.py ask jiuweihu3 "what's next?"
```

Good output: your message, then up to five short bubbles from 🎬 Creative director, 🧭 Producer, 📈 Growth, 💰 Monetization and 🧪 R&D lead (some may say PASS, shown as "(Growth passed)"), then a one-line wrap from 🪑 Chief of staff, sometimes with a question for you. The replies should match Studio's NEXT line for jiuweihu3 (today: answer the song-section question). Since the evening of Nov 26 the seats answer one at a time and each reads the replies above it, so later seats should add something new or pass. Expect the first bubble in 10 to 40 seconds and the whole turn in about 1 to 4 minutes (tell the Lead engineer the real times, V13). The last line reads like `Today: 1 turn, 6 seat calls, 2 setup checks`.

This turn is saved in `projects/jiuweihu3/room/` and will show in the Room tab.

## 3. Restart Studio and open the Room tab

Click **Studio** in the Dock. It notices that the code changed and restarts itself (if you started it with `Open Studio.command`, close that Terminal window and double-click it again). Reload the page if it was already open. Open 九尾狐 III: **Room** is the first tab. You should see the turn from step 2. Send a message from the tab to try the live chat, a screenshot paste, and Stop.

## If something fails, send back

- The whole Terminal output of step 1 or 2 (copy and paste).
- The file `pipeline/team/setup.json`.
- The last lines of `pipeline/team/usage.jsonl` (Terminal: `tail -5 team/usage.jsonl`).
- For a turn that went wrong: `python3 bin/room.py show jiuweihu3 20`.

None of these hold secrets. Never send `pipeline/.env`.

Quick fixes you can make yourself, in `pipeline/team/settings.yaml` under `cli:`, then run step 1 again:

| The error mentions | Set |
|---|---|
| `unknown option '--permission-prompts'` | `permission_prompts_none: false` (the floor then also drops) |
| `unknown option '--system-prompt-file'` | `system_prompt_file: false` (the house rules then go at the top of the prompt) |
| `--json-schema` | `json_schema: false` (Studio reads the plain text replies instead) |
| `--strict-mcp-config` or `--mcp-config` | `strict_mcp: false` |
| `--settings` | `settings_file: false` (only after we check the deny rule another way; tell the Lead engineer) |

If step 1 says Claude Code "is set to bill an API key", do what it says (`claude auth logout`, then `claude auth login` without `--console`). If it says "the deny rule did not work", do not use the Room yet and send the output back.

## What this run verifies (V items from the spec, section 15)

| Item | Checked by | Still needed after |
|---|---|---|
| V1 `auth status` fields; `apiKeySource` in the init line | step 1 prints both | Lead engineer reads your output and fixes the matcher if a plan login shows something other than `none` |
| V2 provider switch variable names | not testable by a call | compare against the env-vars page; Studio already strips `CLAUDE_CODE_USE_*` |
| V3 `Read(...)` deny syntax | step 1 seat test (decoy `.env`) | nothing if it passes |
| V4 `disableAllHooks` | not visible from outside | if you have hooks, see whether they ran during step 2 |
| V5 user `CLAUDE.md`, plugins, skills loaded without `--bare` | step 1 prints plugin and command counts | decide whether to set `setting_sources` |
| V6 `--system-prompt-file` + `--json-schema` + `--tools` together | step 1 seat test ("structured_output returned") | nothing if it passes |
| V7 the exact usage-limit message | only when a limit is really hit | the first one is logged in `team/usage.jsonl`; send it so `limit_patterns` can be fixed |
| V8 prompt cache reuse across calls | step 2: `cache_read_input_tokens` in `team/usage.jsonl` | read after a few turns |
| V9 a usage readout from `-p` | not built | open |
| V10 `--permission-prompts none` | step 1 version floor and seat test | nothing if it passes |
| V11 `--disallowedTools "mcp__*"` accepted as a pattern | step 1 seat test | nothing if it passes |

## Good to know

- Each message in a Room costs about 6 calls (up to 9 with loop-ins) from the same allowance as your Claude chats. There is no daily cap (your choice, Q3); the Room shows "Today: N turns, M seat calls" and pauses itself with a note if Claude's usage limit is reached.
- Seats can only read: the project folder, `pipeline/rules`, `pipeline/team` (and for five seats their taste KB folders). They have no shell, no writing, no web and no connectors.
- To undo the build: the files as they were are in `lolitagc/_to_delete/room-build-2026-11-26/` (see the CHANGELOG entry).
