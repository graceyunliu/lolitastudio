# Click-through of every button, as a user (Dec 7, 2026, 04:00)

Done by the Lead engineer in Grace's own Studio and Chrome, on **QA sandbox** (`projects/qa-sandbox`, a copy of 九尾狐4 with a $0 budget cap, parked). Every visible, enabled button on all nine tabs was clicked once. Confirm dialogs were answered "Cancel" (nothing deleted). Buttons that send to the Room or could spend (Send, Stop, Generate, cost windows) were not clicked.

Result: 41 buttons. 40 did something visible. One did nothing: ChatGPT tab, first "Show in Finder" (no feedback). It was fixed and re-clicked: it now opens Finder and says "Opened it in Finder".

| Tab | Button | What happened |
|---|---|---|
| Room | Check now | message: checking Claude |
| References | Approve (×4) | message: "girl approved", and so on |
| References | Unapprove (×4) | message: "… not approved" |
| References | Remove (×8) | asked to confirm (cancelled) |
| Shots | filter chips (all, planned, frames to review, approved, clips to review, done, hidden, blocking flags) | filtered the cards |
| Shots | Make ChatGPT job | opened the job window |
| Shots | Make clips for several shots | opened the cost step |
| Beats | Copy beat-group request | copied |
| Cut | Note at 0:00:00 | message: "Saved." |
| Cut | Ask Editor to review | message: "The Editor is reviewing this round." |
| Cut | Mark watched | message: "Wait for the current build or Editor review to finish." |
| Cut | montage-v12.mp4, Edited cut v13 | switched the version |
| ChatGPT | Pick stills | opened the stills window |
| ChatGPT | Copy prompt, Open ChatGPT | copied, opened ChatGPT |
| ChatGPT | Show in Finder (×3), Show inbox in Finder | opened Finder, now with a message |
| Jobs | Check for finished clips now | message: "no jobs" |

Why earlier automated runs kept finding new problems one round at a time: each failure hid the ones after it. The Story page error stopped the page from drawing, so later buttons never existed to be clicked. The button test closed its own page on the first run, so it clicked nothing. A crash midway through test_slice1 skipped every check after it. Each fix uncovered the next layer.
