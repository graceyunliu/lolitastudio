# Review of usability-plan.md (version 1)

Reviewer: 🛠️ Lead engineer, 2026-11-28 02:22 (New York).

1. **The joint test cannot run on a live copy project in Chrome.** Grace's Chrome reaches only her own Studio on 127.0.0.1:8777, which runs the old ui.py until she restarts it, and switching its project with ?project= is forbidden. So T1 to T8 in Chrome run on the real page with the Room lines and the apply answers faked inside our tab (no request reaches the server for apply, dismiss or spend). The real write path is tested by tests/test_room_apply.py on copies. Ask: say this plainly in "How we test".
2. **T4 and T5 open real cost windows.** The frames and Make clip windows call /api/estimate, which is a dry run (no spend) but it is the real project. Ask: in the joint test, stub the estimate too, or stop at "the window opened with this shot"; never click the spend button.
3. **T3 needs a stale card.** Faked in the page (state stale, "now" text) since we will not edit Grace's shots.yaml. Fine; say so.
4. **T7 (change log)** cannot be walked in Chrome (room/changes.md is a file). Move it to the automated tests and keep only "the Applied card says where the old text is" in Chrome.
5. **D1 (undo kept clip) must not be clicked** on the real project. Check that the button is there and carries `data-a="unset" data-field="keeper_clip"`; the click path is the same handler as the Clips section's undo, which is tested.
6. **D3** is readable on the real page once Studio is restarted (the line comes from ui.py). Before the restart the old line still shows; the automated test covers the logic. Say the joint test checks it after a restart only if Grace restarts while we work.
7. **Add B4 tasks** (02:07): D4 "S05 should start from its end still and have no end frame" (read only on the real S05, which the chair already set; the click path on a copy in the tests), D5 "does this clip send start and end, or start only?" in the Make clip window (stub the estimate).
8. **Success criterion "every click gives feedback within 1 s"**: fine for the faked page; say it is checked on the stubbed calls.
9. **Confusion 8** (faint line also listing the same proposals) is good; add confusion 11: "start frame text" versus the START still.

Verdict: agree once 1, 2, 4, 5 and 7 are in.

## Second read (v2, 02:47)

All items are in usability-plan v2. Agreed: build.
