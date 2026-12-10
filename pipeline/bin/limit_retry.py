"""When Claude's session limit stops a Studio capability task, say when it can be tried again.

Dec 7, 罗真与杨也: the limit hit mid-film. Prompt rewrites failed with "You've hit your session limit · resets 6:20pm
(America/New_York)", the failed take reviews were retried every minute (three more failures in three minutes), and a person
had to find each stopped beat and click "start it again". This reads the reset time from that message so Studio waits for it
and then tries once more by itself."""
from __future__ import annotations

import datetime as dt
import re

try:
    from zoneinfo import ZoneInfo
except ImportError:                      # pragma: no cover
    ZoneInfo = None

LIMIT_WORDS = ("session limit", "weekly limit", "usage limit", "rate limit", "limit reached", "hit your limit")
SLACK = dt.timedelta(minutes=2)          # wait a little past the stated reset
UNKNOWN_WAIT = dt.timedelta(minutes=20)  # a limit message with no readable time


def is_limit(detail) -> bool:
    text = str(detail or "").lower()
    return any(word in text for word in LIMIT_WORDS)


def reset_at(detail, failed_at: dt.datetime):
    """The moment the limit lifts, as an aware datetime, or None when the message is not about a limit.
    `failed_at` is when the task failed; the reset is the next time the clock reads the stated hour."""
    if not is_limit(detail):
        return None
    if failed_at.tzinfo is None:
        failed_at = failed_at.astimezone()
    m = re.search(r"resets?\s+(?:at\s+)?(\d{1,2})(?::(\d{2}))?\s*(am|pm)?(?:\s*\(([^)]*)\))?", str(detail), re.I)
    if not m:
        return failed_at + UNKNOWN_WAIT
    hour, minute, ampm, zone = int(m.group(1)), int(m.group(2) or 0), (m.group(3) or "").lower(), (m.group(4) or "").strip()
    if ampm == "pm" and hour < 12:
        hour += 12
    if ampm == "am" and hour == 12:
        hour = 0
    if hour > 23 or minute > 59:
        return failed_at + UNKNOWN_WAIT
    tz = failed_at.tzinfo
    if zone and ZoneInfo:
        try:
            tz = ZoneInfo(zone)
        except Exception:
            tz = failed_at.tzinfo
    local = failed_at.astimezone(tz)
    when = local.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if when <= local:
        when += dt.timedelta(days=1)
    return when


def retry_due(detail, failed_at: dt.datetime, now: dt.datetime) -> bool:
    """True once the limit that stopped a task has lifted (and a little more), so trying again can work."""
    when = reset_at(detail, failed_at)
    return bool(when) and now >= when + SLACK


def still_limited(detail, failed_at: dt.datetime, now: dt.datetime) -> bool:
    """True while a task that failed on the limit should not be tried again yet."""
    when = reset_at(detail, failed_at)
    return bool(when) and now < when + SLACK


def task_failed_at(task):
    raw = task.get("updated_at") or task.get("finished_at") or task.get("created_at")
    try:
        when = dt.datetime.fromisoformat(str(raw))
    except (TypeError, ValueError):
        return None
    return when if when.tzinfo else when.astimezone()
