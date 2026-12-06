# Review of plan.md (Product designer, UX researcher, 2026-11-29)

Agree with the order: fix 1 is the one Grace will feel. Points to settle before building:

1. **Fix 1**: the inbox, stills, clips and scenes folders must still change the fingerprint when a file is added,
   renamed or removed (that is how a new ChatGPT image shows up without a reload). Ask: a test that a new still in
   the inbox changes fp and a new .thumbs file does not.
2. **Fix 2**: a deep copy on every read is not free for big files. Measure the copy time of prompts.yaml and
   shots.yaml, and cap the cache (number of files) so a long Studio session does not grow without end.
3. **Fix 3**: "the browser asks every time" is right for her: a still fixed in place (auto-fix, Use as start) must
   show the new picture at once. Test that a changed picture under the same name gets a new ETag.
4. **Fix 4**: when she comes back to a hidden tab it must catch up at once (visibilitychange poll), so she never
   sees an old board after switching tabs. Confirm the Room does the same.
5. **Fix 5 wording**: she knows projects by title, not folder name. Say "2 generating in 长风谣" (the project title),
   as a short line in the Jobs tab and in the Jobs button only when this project has nothing running. No new button.
   Never count other projects' jobs in this project's "generating".
6. **Fix 5 safety**: a background collect of another project writes its jobs.jsonl and takes.csv while Grace may be
   working in it from a chat. Use the same lock the CLI uses (it does, through `collect`), and log nothing new.
7. **Measure switching project**: add a probe of "state for project B right after project A" so the before and
   after numbers cover what she does, not only warm calls.
8. **Fix 8**: keep the frozen fixture small (stand-in images, a few MB at most) and never Grace's real pictures.

Verdict: agree with 1 to 8, with the points above folded in.
