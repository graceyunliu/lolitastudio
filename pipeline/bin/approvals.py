"""Who approved what, and who may approve past a blocked check (Grace, Dec 9 2026).

Every approval records its actor: Grace in Studio's page, or the agent or script that called Studio directly.
Only Grace can override a blocked approval. An agent or a direct call that hits one is refused, and the item
waits for her in Studio.

How Grace is recognised: Studio's page carries a token that changes every time Studio starts (a meta tag in
ui.html, sent back as the X-Studio-UI header), and the browser sends Studio's own Origin. A request needs both.
Agents and scripts should name themselves with an X-Studio-Agent header; they are recorded as "agent: <name>".
Code that calls Studio's Python functions directly is recorded as a script and can never override.
"""
import datetime
import re
import secrets

UI_TOKEN = secrets.token_urlsafe(24)
SCRIPT = {"by": "script", "via": "python call (no request)"}
GRACE = {"by": "grace", "via": "studio page"}
WAITS = ("Only Grace can approve past a blocked check, from Studio's page. "
         "Nothing was changed; this waits for her.")


def page(html):
    """Studio's page with this run's token in it."""
    tag = f'<meta name="studio-ui" content="{UI_TOKEN}">'
    return html.replace("<head>", "<head>\n" + tag, 1) if "<head>" in html else tag + html


def actor(headers, port):
    """The actor behind one HTTP request."""
    origin = headers.get("Origin") or ""
    token = headers.get("X-Studio-UI") or ""
    if origin in (f"http://127.0.0.1:{port}", f"http://localhost:{port}") and token and secrets.compare_digest(token, UI_TOKEN):
        return dict(GRACE)
    name = re.sub(r"[^A-Za-z0-9 ._:-]", "", headers.get("X-Studio-Agent") or "").strip()[:60]
    return {"by": f"agent: {name}" if name else "agent or script (unnamed)", "via": "direct call"}


def of(body):
    """The actor Studio's server put on this request body; anything else is a script."""
    found = (body or {}).get("_actor") if isinstance(body, dict) else None
    if isinstance(found, dict) and isinstance(found.get("by"), str) and isinstance(found.get("via"), str):
        return {"by": found["by"], "via": found["via"]}
    return dict(SCRIPT)


def is_grace(who):
    return who == GRACE


def stamp(who, **extra):
    """The record written beside an approval: who, how, when, and anything else worth keeping."""
    return {**who, "at": datetime.datetime.now().isoformat(timespec="seconds"), **extra}
