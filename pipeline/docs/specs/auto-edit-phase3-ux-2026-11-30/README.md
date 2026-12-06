# Auto-edit Phase 3: the review loop (Design and UX, Nov 30 2026)

The full proposal is the project doc `claude/studio-auto-edit-phase3-review-ux-2026-11-30.md` (digital arts project) and the "Studio review prototype" artifact. Status: waiting for Grace's walkthrough; no code until she approves.

Prototype media (real renders): projects/changfengyao/media/renders/ux-proto/ (v1 = Studio's round 1, v2 = the note "At 0:20 this feels slow" applied: S08 5 to 3 beats, S04 chase 5 to 7 beats, peak still on the loudest stretch).

Headline decisions proposed:
- The player is the workspace; version, review status and the one next action sit beside it; plan settings and technical checks fold below.
- Pause, "Note at 0:20" pinned to time and shot; Studio answers in words first: can apply / needs your call / footage missing.
- New versions build in the background; a banner and a badge on the player say which version is playing and that a new one is ready.
- Compare side by side at the change, one sound at a time; keep or undo, both versions stay.
- The Editor seat reviews sampled frames without sound; only Grace reviews pace and sound.
- Found: v1 loudness -9.1 LUFS and peak +1.4 dBFS (the clips'-own-sound mix clips); needs a limiter before lock.
