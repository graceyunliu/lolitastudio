"""Isolated Anthropic Messages transport for Demand Research."""
import json
import os
import re
import stat
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, build_opener

from audience import _NoRedirect
from audience_jobs import atomic_text


URL = "https://api.anthropic.com/v1/messages"
KEY = re.compile(r"sk-ant-[A-Za-z0-9_-]{12,250}")


class RequestError(ValueError):
    def __init__(self, message, *, unconfirmed=False):
        super().__init__(message)
        self.unconfirmed = unconfirmed


def _key_path(root):
    return Path(root) / "demand_research" / ".anthropic.key"


def save_key(root, value):
    """Save a key entered locally. No provider call and no environment changes."""
    key = value.strip() if isinstance(value, str) else ""
    if not KEY.fullmatch(key):
        raise ValueError("Enter a Claude Console API key.")
    atomic_text(_key_path(root), key)


def request(root, *, model, system, input_data, schema, max_tokens):
    """Send an approved single request. The caller manages its spend reservation."""
    if type(max_tokens) is not int or not 1 <= max_tokens <= 8192:
        raise ValueError("Invalid research output limit.")
    path = _key_path(root)
    payload = {"model": model, "system": system, "max_tokens": max_tokens,
               "messages": [{"role": "user", "content": json.dumps(input_data, ensure_ascii=False, allow_nan=False)}],
               "output_config": {"format": {"type": "json_schema", "schema": schema}}}
    data = json.dumps(payload, ensure_ascii=False, allow_nan=False).encode()
    if len(data) > 250_000:
        raise RequestError("The research sample is too large for one request.")
    try:
        with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), encoding="utf-8") as file:
            mode = os.fstat(file.fileno()).st_mode
            key = file.read(260) if stat.S_ISREG(mode) and not mode & 0o077 else ""
    except (OSError, UnicodeError):
        key = ""
    if not KEY.fullmatch(key):
        raise RequestError("Set up a private Anthropic API key for Demand Research.")
    req = Request(URL, data=data, headers={"x-api-key": key,
                                         "anthropic-version": "2023-06-01",
                                         "Content-Type": "application/json"})
    try:
        with build_opener(_NoRedirect()).open(req, timeout=90) as response:
            result = json.loads(response.read(2_000_000))
    except HTTPError as exc:
        if exc.code in (401, 403):
            raise RequestError("Anthropic did not accept the Demand Research key.") from None
        if exc.code == 429:
            raise RequestError("Anthropic is rate-limiting Demand Research.") from None
        raise RequestError(f"Anthropic returned HTTP {exc.code}.", unconfirmed=exc.code >= 500) from None
    except (OSError, ValueError):
        raise RequestError("Anthropic did not confirm a completed request.", unconfirmed=True) from None
    try:
        usage = {key: result["usage"].get(key, 0) for key in
                 ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")}
        details = {"request_id": result["id"], "model": result["model"], "usage": usage,
                   "stop_reason": result["stop_reason"]}
        if details["stop_reason"] != "end_turn":
            return {**details, "reply": None}
        text = next(block["text"] for block in result["content"] if block["type"] == "text")
        reply = json.loads(text)
        if not isinstance(reply, dict):
            raise ValueError()
        return {**details, "reply": reply}
    except (KeyError, TypeError, StopIteration, ValueError, AttributeError):
        raise RequestError("Anthropic returned an unreadable research response.", unconfirmed=True) from None
