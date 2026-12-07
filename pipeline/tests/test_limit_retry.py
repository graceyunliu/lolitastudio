#!/usr/bin/env python3
"""Claude's session limit: Studio waits for the stated reset and tries once more by itself (Dec 7, 罗真与杨也: 266 failed
take reviews piled up in three hours and three prompt rewrites waited for a person to click "start it again"). No network."""
import datetime as dt, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin"))
import limit_retry as L
R = []
def check(name, ok, detail=""):
    R.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{detail}]"))
MSG = "You've hit your session limit · resets 6:20pm (America/New_York)"
failed = dt.datetime.fromisoformat("2026-12-07T15:25:16-05:00")
at = lambda s: dt.datetime.fromisoformat(s)
check("the reset time is read from the message", L.reset_at(MSG, failed) == at("2026-12-07T18:20:00-05:00"), L.reset_at(MSG, failed))
check("not due before the reset", not L.retry_due(MSG, failed, at("2026-12-07T18:19:00-05:00")))
check("not due in the two minutes after it", not L.retry_due(MSG, failed, at("2026-12-07T18:21:30-05:00")))
check("due after the reset", L.retry_due(MSG, failed, at("2026-12-07T18:23:00-05:00")))
check("still limited before the reset, not after", L.still_limited(MSG, failed, at("2026-12-07T17:00:00-05:00")) and not L.still_limited(MSG, failed, at("2026-12-07T19:00:00-05:00")))
check("a failure that happened after the clock hour rolls to the next day",
      L.reset_at(MSG, at("2026-12-07T19:00:00-05:00")) == at("2026-12-08T18:20:00-05:00"))
check("another time zone is honoured", L.reset_at("usage limit reached, resets 9am (UTC)", at("2026-12-07T15:00:00-05:00")) == at("2026-12-08T09:00:00+00:00"),
      L.reset_at("usage limit reached, resets 9am (UTC)", at("2026-12-07T15:00:00-05:00")))
check("12am and 12pm read right", L.reset_at("session limit resets 12am (UTC)", at("2026-12-07T15:00:00+00:00")).hour == 0
      and L.reset_at("session limit resets 12pm (UTC)", at("2026-12-07T01:00:00+00:00")).hour == 12)
check("a limit message with no time waits twenty minutes", L.reset_at("rate limit reached", failed) == failed + L.UNKNOWN_WAIT)
check("other failures are not limits", L.reset_at("FileNotFoundError: x", failed) is None and not L.retry_due("boom", failed, at("2026-12-09T00:00:00-05:00")) and not L.still_limited("boom", failed, at("2026-12-07T15:26:00-05:00")))
check("a task's failure time comes from updated_at", L.task_failed_at({"updated_at": "2026-12-07T15:25:16-05:00"}) == failed and L.task_failed_at({}) is None)
src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bin", "ui.py"), encoding="utf-8").read()
check("Studio skips limit-failed reviews until the reset and retries limit-failed prompts after it",
      "_waiting_for_limit(x, now)" in src and "auto_retry_prompts" in src and "target=auto_retry_prompts" in src and "retry_due(last.get(\"detail\")" in src)
sys.exit(0 if all(R) else 1)
