#!/usr/bin/env python3
"""Studio Room: seats talk through headless Claude Code calls on Grace's Mac, on her Claude plan.

    python3 bin/room.py check                      setup check: Claude Code found, version, signed in, plan (not an API key),
                                                   one smoke call, one seat-shaped call that also tests the read deny rule
    python3 bin/room.py ask <project> "<text>"     one Room turn in that project's room; prints the bubbles
    python3 bin/room.py pack <project> ["<text>"]  print the context pack a seat would get (no Claude call, writes nothing)
    python3 bin/room.py show <project> [N]         print the last N room messages
    python3 bin/room.py resume                     clear the pause after a usage-limit stop (the page has a Try again button)
    python3 bin/room.py remove <project> <seat>    take a seat Grace brought in ("bring in brand") out of that room again
    python3 bin/room.py repair <project> [--dry-run]  clean seat bubbles that show tool-call tags (original kept in meta.raw_text)

Spec: docs/SPEC-studio-room-v1-2026-11-26.md (Phase 0 and Phase 1). ui.py routes /api/room*, /api/team* here.
Files: pipeline/team/ (roster, cards, house rules, presets, settings, usage log) and projects/<id>/room/ (transcript).
Seats get read tools only; nothing a seat says spends, posts, sends, deletes or moves anything.
Seats speak one at a time (owner first, chair last); each sees every bubble posted above it in the turn.
A seat Grace addresses by name ("Growth, ...", "剪辑，...", "@editor", "bring in brand") is called even if on call and
speaks first; the others answer only if they strongly disagree.
Every call runs without ANTHROPIC_API_KEY and without the pipeline's provider keys, so it uses Grace's Claude plan.
Python 3.9 compatible; standard library plus pyyaml.
"""
import copy, datetime, fcntl, json, os, re, secrets, shutil, signal, subprocess, sys, threading, time

import yaml
import studio_config

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lgc  # noqa: E402

ROOT = lgc.ROOT
PROJ = lgc.PROJ
TEAM = os.path.join(ROOT, "team")
RUN_DIR = os.path.join(TEAM, ".run")
LGC_HOME = os.path.realpath(os.path.join(ROOT, ".."))        # the lolitagc folder; seats never read outside it

try:
    from zoneinfo import ZoneInfo
    NY = ZoneInfo("America/New_York")
except Exception:  # no tz database: fall back to the Mac's local time
    NY = None


def now():
    return datetime.datetime.now(NY) if NY else datetime.datetime.now().astimezone()


def _ts():
    return now().isoformat(timespec="seconds")


# ---------------------------------------------------------------- settings, roster, presets
DEFAULTS = {
    "daily_calls_cap": None,
    "models": {"room": "sonnet", "task": "sonnet", "setup": "sonnet"},
    "max_parallel": 4, "wave1_cap": 6, "wave2_cap": 2, "seat_timeout_s": 120, "task_timeout_s": 900, "task_max_turns": 40, "max_turns": 8,
    "dedupe_threshold": 0.5, "dedupe_min_words": 4,
    "max_speakers": 3, "reply_max_words": 45, "reply_max_sentences": 2, "chair_max_sentences": 1,
    "read_dirs": ["pipeline/projects", "pipeline/rules", "pipeline/docs", "pipeline/team", "library", "kb"],
    "claude_path": None,
    "format_presets": {},
    "cli": {"min_version": "2.1.259", "permission_prompts_none": True, "json_schema": True, "system_prompt_file": True,
            "settings_file": True, "strict_mcp": True, "no_session_persistence": True, "setting_sources": None, "extra_args": []},
    "limit_patterns": ["usage limit", "limit reached", "rate limit", "rate_limit", "5-hour limit", "weekly limit"],
}


def _yaml(path, default=None):
    try:
        with open(path, encoding="utf-8") as fh:
            v = yaml.safe_load(fh)
        return v if v is not None else default
    except FileNotFoundError:
        return default


def settings():
    s = copy.deepcopy(DEFAULTS)
    u = _yaml(os.path.join(TEAM, "settings.yaml"), {}) or {}
    for k, v in u.items():
        if isinstance(v, dict) and isinstance(s.get(k), dict):
            s[k].update(v)
        else:
            s[k] = v
    return s


def roster():
    seats = (_yaml(os.path.join(TEAM, "roster.yaml"), {}) or {}).get("seats") or []
    return [x for x in seats if isinstance(x, dict) and x.get("id")]


def seat_map():
    return {x["id"]: x for x in roster()}


def chair_id():
    return next((x["id"] for x in roster() if x.get("chair")), "chief_of_staff")


def _norm(t):
    return re.sub(r"[^a-z0-9一-鿿]+", "", str(t or "").lower())


def find_seat(name):
    """A seat id from what a seat wrote in LOOP IN: an id, a name, or a name with extra words."""
    n = _norm(re.sub(r"\(.*?\)", "", str(name or "")))
    if not n:
        return None
    S = roster()
    for x in S:
        if n in (_norm(x["id"]), _norm(x["name"])):
            return x["id"]
    for x in S:
        if _norm(x["name"]) and (_norm(x["name"]) in n or n in _norm(x["name"])):
            return x["id"]
    return None


def presets():
    return (_yaml(os.path.join(TEAM, "presets.yaml"), {}) or {}).get("presets") or {}


def card_text(seat):
    f = os.path.join(TEAM, seat.get("card") or f"cards/{seat['id']}.md")
    try:
        return open(f, encoding="utf-8").read().strip()
    except OSError:
        return f"# {seat.get('avatar', '')} {seat['name']}\n\n{seat.get('role', '')}."


DENY_READ = ["Read(**/.env)", "Read(**/.env.*)", "Read(**/.tiktok_token.json)", "Read(**/.dreamina.json)", "Read(**/*token*.json)",
             "Read(**/*secret*)", "Read(**/*credential*)", "Read(**/*.pem)", "Read(**/*.key)", "Read(**/_to_delete/**)",
             "Read(~/.ssh/**)", "Read(~/.claude/**)", "Read(~/.codex/**)"]


def deny_rules():
    """Read deny rules every seat gets: the patterns above plus absolute rules for this Mac's _to_delete and pipeline/.env
    ("//" starts an absolute path in a permission rule; V11)."""
    return DENY_READ + ["Read(/" + os.path.join(LGC_HOME, "_to_delete") + "/**)", "Read(/" + os.path.join(os.path.realpath(ROOT), ".env") + ")"]


def ensure_team_files():
    """team/claude-settings.json is the --settings file. Studio writes it if it is missing and adds any required deny rule
    that is not in it (Grace's own extra rules stay)."""
    f = os.path.join(TEAM, "claude-settings.json")
    os.makedirs(TEAM, exist_ok=True)
    try:
        js = json.load(open(f, encoding="utf-8"))
    except (OSError, ValueError):
        js = {"permissions": {"deny": []}, "disableAllHooks": True}
    perms = js.setdefault("permissions", {})
    deny = perms.setdefault("deny", [])
    missing = [r for r in deny_rules() if r not in deny]
    if missing or not os.path.exists(f):
        deny.extend(missing)
        js.setdefault("disableAllHooks", True)
        json.dump(js, open(f, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    os.makedirs(RUN_DIR, exist_ok=True)
    return f


def read_dirs():
    """Absolute folders a seat may read (settings read_dirs, relative to lolitagc). Refused: anything outside lolitagc,
    lolitagc itself, the pipeline folder itself (its .env), _to_delete and hidden folders."""
    out = []
    pipe = os.path.realpath(ROOT)
    for d in settings().get("read_dirs") or []:
        full = os.path.realpath(os.path.join(LGC_HOME, os.path.expanduser(str(d))))
        if not full.startswith(LGC_HOME + os.sep) or full == pipe:
            continue
        parts = full[len(LGC_HOME) + 1:].split(os.sep)
        if "_to_delete" in parts or any(x.startswith(".") for x in parts):
            continue
        if os.path.isdir(full) and full not in out:
            out.append(full)
    return out


NO_BROWSER = ("There is no browser in Studio. Anything on TikTok, 小红书 or other websites goes to Grace's Claude chat, where the "
              "chief of staff can use her Chrome. Say so in one line and do not repeat it if another seat already did.")


def read_line():
    return ("What you can read (read only; you cannot write anything): " + ", ".join(read_dirs())
            + ". Never .env or any secrets file, never _to_delete, never ~/.codex, nothing outside " + LGC_HOME + ".")


# ---------------------------------------------------------------- rooms on disk
ROOM_ID = re.compile(r"^[A-Za-z0-9][\w\-]{0,80}$")


def valid_room(room):
    return bool(room) and bool(ROOM_ID.match(str(room))) and os.path.isdir(os.path.join(PROJ, str(room)))


def room_dir(room, make=False):
    if not valid_room(room):
        raise ValueError(f"no project room {room!r}")
    d = os.path.join(PROJ, room, "room")
    if make:
        for sub in ("", "attachments", "ctx"):
            os.makedirs(os.path.join(d, sub), exist_ok=True)
    return d


def room_file(room):
    return os.path.join(room_dir(room), "room.jsonl")


_LOCKS = {}
_GLOCK = threading.Lock()


def _lock(room):
    with _GLOCK:
        return _LOCKS.setdefault(room, threading.Lock())


def new_id(prefix="m"):
    return f"{prefix}_{now():%Y%m%d_%H%M%S}_{secrets.token_hex(2)}"


def _append_jsonl(path, rec):
    line = json.dumps(rec, ensure_ascii=False, default=str) + "\n"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        os.write(fd, line.encode("utf-8"))
    finally:
        try:
            fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)


def append(room, speaker, kind, text="", turn=None, wave=None, **extra):
    """One line, one write, under the room lock. A line is never rewritten (except by `room.py repair`, which only cleans tags)."""
    room_dir(room, make=True)
    rec = {"id": new_id(), "ts": _ts(), "room": room, "turn": turn, "wave": wave, "speaker": speaker, "kind": kind,
           "text": text, "attachments": extra.pop("attachments", []), "reply_to": extra.pop("reply_to", None),
           "origin": extra.pop("origin", None), "meta": extra.pop("meta", {})}
    rec.update(extra)
    with _lock(room):
        _append_jsonl(room_file(room), rec)
    return rec


def read_lines(room):
    f = room_file(room)
    out = []
    if os.path.exists(f):
        with open(f, encoding="utf-8") as fh:
            for l in fh:
                l = l.strip()
                if l:
                    try:
                        out.append(json.loads(l))
                    except ValueError:
                        pass
    return out


def lines_after(room, after=None):
    L = read_lines(room)
    if not after:
        return L
    for i in range(len(L) - 1, -1, -1):
        if L[i].get("id") == after:
            return L[i + 1:]
    return L          # unknown id (file replaced): send everything


def _event(r):
    return (r.get("meta") or {}).get("event") if r.get("kind") == "system" else None


def next_turn_id(room):
    n = sum(1 for r in read_lines(room) if _event(r) == "turn_start")
    return f"t_{n + 1:04d}"


def room_cfg(room):
    try:
        return _yaml(os.path.join(room_dir(room), "room.yaml"), {}) or {}
    except ValueError:
        return {}


def project_format(room):
    try:
        return (_yaml(os.path.join(PROJ, room, "project.yaml"), {}) or {}).get("project", {}).get("format")
    except Exception:
        return None


def listening(room):
    """Seats listening in this room (chair not included: it always runs last)."""
    S, P, cfg, st = seat_map(), presets(), room_cfg(room), settings()
    if isinstance(cfg.get("listening"), list):
        L = list(cfg["listening"])
    else:
        name = cfg.get("preset") or (st.get("format_presets") or {}).get(project_format(room) or "") or "default"
        L = list(P.get(name) or P.get("default") or [x["id"] for x in S.values() if x.get("default") == "room"])
    L += [x for x in (cfg.get("called_in") or []) if x not in L]
    ch = chair_id()
    return [x for x in L if x in S and x != ch]


def _find_word(t, w):
    """Position of w in t (English words whole, Chinese and symbols anywhere), or -1."""
    w = str(w).lower().strip()
    if not w:
        return -1
    if re.fullmatch(r"[a-z0-9 &'\-]+", w):
        m = re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", t)
        return m.start() if m else -1
    return t.find(w)


def forced_ranked(text):
    """Seats whose forced_by words appear in Grace's message, strongest first: most distinct words matched, then the
    earliest match in the message, then roster order."""
    t = str(text or "").lower()
    hits = []
    for i, x in enumerate(roster()):
        pos = [p for p in (_find_word(t, w) for w in x.get("forced_by") or []) if p >= 0]
        if pos:
            hits.append((-len(pos), min(pos), i, x["id"]))
    return [h[3] for h in sorted(hits)]


# Seat names that are also everyday English words: a bare mention mid-sentence ("the growth of the tree") is not a hint.
COMMON_TERMS = {"growth", "brand", "finance", "research", "data", "analyst", "ops", "operations", "scout", "monetization",
                "monetisation", "upwork", "editor", "producer", "counsel", "legal", "lawyer", "scientist", "professor", "prof",
                "showrunner", "librarian", "creative", "chair", "continuity", "dp", "dop", "rnd", "seedance"}
ADDR_END = ",:;?!，：；？！、。"
ADDR_SEP = re.compile(r"\s*(?:,|，|、|/|&|\band\b|和|跟|与)\s*")
ADDR_DET = re.compile(r"(?:the|our|my)\s+")
ADDR_GREET = re.compile(r"(?:hey|hi|ok|okay|so)\s*[,，]?\s+")
# Calls that keep the seat listening (room.yaml called_in), then the list of seats right after them.
BRING_BEFORE = re.compile(r"(?<![a-z0-9])(?:bring in|bring back|call in|call on|call|loop in|pull in|invite)\s+|叫上|拉上|喊上|请上")
# "bring brand in", "loop the editor in", "把品牌拉进来", "叫剪辑来", "请美术进来"
BRING_AROUND = re.compile(r"(?<![a-z0-9])(?:bring|pull|loop)\s+|把|叫|喊|请")
BRING_AFTER = re.compile(r"\s+in(?![a-z0-9])|\s*(?:拉进来|叫进来|请进来|叫来|请来|拉进|进来|来|一起)")
# Chinese aliases that are everyday nouns ("把数据拉进来" = pull the data in): they count at the start of a message
# ("数据，...") but never in a bring-in form.
AMBIG_ZH = {"数据", "资料", "研究", "技术", "产品", "文案"}


def _is_en(w):
    return bool(re.fullmatch(r"[a-z0-9 &'\-_]+", w))


def seat_terms():
    """(term, seat id) for every seat: name, id, id with spaces, roster aliases. Longest first, lower case."""
    out = {}
    for x in roster():
        for n in [x.get("name", ""), x["id"], x["id"].replace("_", " ")] + [str(a) for a in x.get("aliases") or []]:
            n = str(n).lower().strip()
            if n and n not in out:
                out[n] = x["id"]
    return sorted(out.items(), key=lambda kv: -len(kv[0]))


def _term_at(t, i, terms, skip=()):
    """The seat whose term starts exactly at t[i] (English terms on whole-word edges), as (id, end, term), or None."""
    for w, x in terms:
        if w in skip:
            continue
        if t.startswith(w, i):
            j = i + len(w)
            if _is_en(w) and ((i > 0 and re.match(r"[a-z0-9_]", t[i - 1])) or (j < len(t) and re.match(r"[a-z0-9_]", t[j]))):
                continue
            return x, j, w
    return None


def _seat_list(t, i, terms, det=False, skip=()):
    """Seats listed from t[i]: "Editor", "Editor and Producer", "剪辑、美术". Returns ([ids], end, last term) or None.
    det: allow "the", "our", "my" before a name (bring-in forms). skip: terms that do not count here."""
    ids, last = [], None

    def at(j):
        j += 1 if t.startswith("@", j) else 0
        d = ADDR_DET.match(t, j) if det else None
        if d and _term_at(t, d.end(), terms, skip):
            j = d.end()
        h = _term_at(t, j, terms, skip)
        return h
    while True:
        hit = at(i)
        if not hit:
            break
        x, i, last = hit
        if x not in ids:
            ids.append(x)
        m = ADDR_SEP.match(t, i)
        if not m or not at(m.end()):
            break
        i = m.end()
    return (ids, i, last) if ids else None


def addressed(text):
    """Seats Grace addressed by name, strong forms only (Grace's roundtable rule: a named seat is called in even if it is
    on call, answers first, and the others answer only if they strongly disagree).
    Strong: a seat list at the start of the message or of a line, then a comma, colon or question mark
    ("Growth, when do we post?", "剪辑，你看", "Editor and Producer: ..."); "@editor" anywhere; "bring in brand",
    "call the editor", "bring brand in", "叫剪辑", "把品牌拉进来" anywhere. A bare name mid-sentence is never strong.
    Returns {"named": [ids in the order named], "bring": [ids from bring-in/call forms, which keep listening]}."""
    t = str(text or "").lower()
    terms = seat_terms()
    hits = []                                   # (position, id, persist)
    for m in re.finditer(r"(?:^|\n)[ \t>*\-]*", t):
        i = m.end()
        g = ADDR_GREET.match(t, i)
        for j in ([g.end(), i] if g else [i]):
            r = _seat_list(t, j, terms)
            if not r:
                continue
            ids, end, last = r
            k = end
            while k < len(t) and t[k] in " \t":
                k += 1
            if k >= len(t) or t[k] in ADDR_END or t[k] == "\n" or (not _is_en(last) and t[k] in "你您"):
                hits += [(j, x, False) for x in ids]
                break
    for m in re.finditer(r"@", t):
        r = _seat_list(t, m.start(), terms)
        if r:
            hits += [(m.start(), x, False) for x in r[0]]
    for m in BRING_BEFORE.finditer(t):
        r = _seat_list(t, m.end(), terms, det=True, skip=AMBIG_ZH)
        if r:
            hits += [(m.start(), x, True) for x in r[0]]
    for m in BRING_AROUND.finditer(t):
        r = _seat_list(t, m.end(), terms, det=True, skip=AMBIG_ZH)
        if r and BRING_AFTER.match(t, r[1]):
            hits += [(m.start(), x, True) for x in r[0]]
    named, bring = [], []
    for _, x, keep in sorted(hits, key=lambda h: h[0]):
        if x not in named:
            named.append(x)
        if keep and x not in bring:
            bring.append(x)
    return {"named": named, "bring": bring}


def named_seats(text, ids):
    """Seats among ids that Grace mentioned anywhere (a weak hint, used only to pick who speaks first among listening
    seats when nothing stronger applies). English whole words only; everyday words (COMMON_TERMS) and Chinese aliases
    are left out here because a bare 数据 or "growth" mid-sentence is usually not a name."""
    t = str(text or "").lower()
    found = {}
    for w, x in seat_terms():
        if x not in ids or not _is_en(w) or w in COMMON_TERMS:
            continue
        p = _find_word(t, w)
        if p >= 0 and (x not in found or p < found[x]):
            found[x] = p
    return [x for x, _ in sorted(found.items(), key=lambda kv: kv[1])]


OWN_STOP = {"and", "the", "of", "per", "we", "what", "where", "when", "how", "for", "to", "a", "an", "in", "on", "grace", "rules"}


def _stem(w):
    for suf in ("ing", "es", "ed", "s"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            return w[:-len(suf)]
    return w


def owns_score(seat, text):
    """How many of the seat's `owns` words (simple stems) are in the message."""
    msg = {_stem(w) for w in re.findall(r"[a-z0-9]+", str(text or "").lower())}
    toks = {_stem(w) for o in seat.get("owns") or [] for w in re.findall(r"[a-z0-9]+", str(o).lower()) if len(w) >= 3 and w not in OWN_STOP}
    return len(toks & msg)


def _turn_no(tid):
    m = re.search(r"(\d+)$", str(tid or ""))
    return int(m.group(1)) if m else 1


def _names(ids):
    S = seat_map()
    n = [S[x]["name"] for x in ids if x in S]
    if not n:
        return ""
    return n[0] if len(n) == 1 else ", ".join(n[:-1]) + " and " + n[-1]


def strict_note(named):
    return (f"Grace addressed {_names(named)}. Reply only if you strongly disagree or they missed something essential in your "
            "area; otherwise PASS.")


def turn_order(room, tid, text, context_seat=None):
    """Who speaks this turn and in what order. No model call: deterministic rules (Grace, Nov 26).
    Seats Grace addressed by name (`addressed`, strong forms) come first, in the order she named them, even if on call;
    everyone else called this turn (topic-forced seats first, then the listening seats in rotation) gets the strict note
    and answers only to strongly disagree. Otherwise the owner (speaks first) = the strongest topic-forced seat; else a
    listening seat she mentioned (weak hint); else the listening lead whose `owns` best fits the message; else the next
    lead in a fixed rotation (by turn number). Speaking order: named seats (or the owner), topic seats strongest first,
    the listening leads in rotation, other listening seats. The chair is not in the list: it always speaks last (if
    named, it is told so).
    The cap wave1_cap (Grace, Nov 26 night, after the changfengyao turn at 17:19 that skipped the Script supervisor on a blocking
    question): seats named, matched by topic words or brought in (called_in) are never cut. If the cap is exceeded, the
    listening seats that are none of these are cut, last in speaking order first, and listed in `skipped`. If the protected
    seats alone exceed the cap, they all speak (the cap is soft for them) and `over_cap` says by how many."""
    S, ch = seat_map(), chair_id()
    lis = listening(room)
    ad = addressed(text)
    named = [x for x in ad["named"] if x in S and x != ch]
    ranked = [x for x in forced_ranked(text) if x in S and x != ch]
    if context_seat in S and context_seat != ch:
        ranked = [context_seat, *(x for x in ranked if x != context_seat)]
    forced = [x for x in ranked if x not in lis and x not in named]
    leads = [x for x in lis if S[x].get("is_lead")] or list(lis)
    k = (_turn_no(tid) - 1) % len(leads) if leads else 0
    rot = leads[k:] + leads[:k]
    kept = [x for x in (room_cfg(room).get("called_in") or []) if x in lis]     # brought in by Grace: before other listeners
    owner, why = None, None
    if named:
        owner, why = named[0], "named"
        speak_from = named + ranked + rot + list(lis)
    else:
        if ranked:
            owner, why = ranked[0], "topic"
        else:
            hint = named_seats(text, lis)
            if hint:
                owner, why = hint[0], "named"
            else:
                sc = [(owns_score(S[x], text), -i, x) for i, x in enumerate(rot)]
                best = max(sc) if sc else None
                if best and best[0] > 0:
                    owner, why = best[2], "owns"
                elif rot:
                    owner, why = rot[0], "rotation"
        speak_from = [owner] + ranked + rot + list(lis)
    cands = []
    for x in speak_from:
        if x and x not in cands:
            cands.append(x)
    protected = []
    for x in named + ranked + kept:
        if x in cands and x not in protected:
            protected.append(x)
    cap = max(1, int(settings().get("wave1_cap") or 6))
    free = [x for x in cands if x not in protected]          # listening seats not named, not on topic, not brought in
    room_left = max(0, cap - len(protected))
    called = set(protected) | set(free[:room_left])
    skipped = free[room_left:]
    order = [x for x in cands if x in called]
    if owner not in called and order:                        # the rotation or owns pick was cut: the first protected seat leads
        owner = order[0]
        why = "named" if owner in named else "topic" if owner in ranked else "called_in"
    return {"order": order, "owner": owner, "why": why, "forced": [x for x in forced if x in called], "skipped": skipped,
            "topic": [x for x in ranked if x in called and x not in named],
            "named": named, "strict": [x for x in order if x not in named] if named else [],
            "bring": [x for x in ad["bring"] if x in S and x != ch], "chair_named": ch in ad["named"],
            "protected": protected, "cap": cap, "over_cap": max(0, len(protected) - cap)}


def _write_room_cfg(room, cfg):
    f = os.path.join(room_dir(room, make=True), "room.yaml")
    tmp = f + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write("# Studio writes this file (Team panel, and \"bring in <seat>\" in the Room). See spec section 5.2.\n")
        yaml.safe_dump(cfg, fh, allow_unicode=True, sort_keys=False)
    os.replace(tmp, f)


def call_in(room, seat):
    """Keep a seat listening in this room until Remove (room/room.yaml called_in). Returns True if it was added."""
    if seat not in seat_map() or seat == chair_id():
        return False
    with _lock(room):
        cfg = room_cfg(room)
        cur = list(cfg.get("called_in") or [])
        if seat in cur:
            return False
        cfg["called_in"] = cur + [seat]
        _write_room_cfg(room, cfg)
    return True


def remove_from_room(room, seat):
    """Take a seat out of called_in. Returns True if it was there."""
    with _lock(room):
        cfg = room_cfg(room)
        cur = list(cfg.get("called_in") or [])
        if seat not in cur:
            return False
        cfg["called_in"] = [x for x in cur if x != seat]
        _write_room_cfg(room, cfg)
    return True


def set_listening_seat(room, seat, action):
    if not valid_room(room) or not isinstance(seat, str) or seat == chair_id():
        return {"ok": False, "msg": "Choose a seat in this project’s Room."}
    seat_info = seat_map().get(seat)
    if not seat_info:
        return {"ok": False, "msg": "That seat isn’t available."}
    name = seat_info["name"]
    if action == "add":
        if seat not in listening(room):
            call_in(room, seat)
        return {"ok": True, "msg": f"{name} is listening in this Room."}
    if action == "remove":
        if not remove_from_room(room, seat):
            return {"ok": False, "msg": "Only seats added to this Room can be removed here."}
        return {"ok": True, "msg": f"{name} is back on call."}
    return {"ok": False, "msg": "Choose Add to Room or Remove."}


# ---------------------------------------------------------------- the claude program and its environment
STRIP = {"ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL", "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX",
         "CLAUDE_CODE_USE_FOUNDRY", "CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT"}
STRIP_PREFIX = ("CF_", "ATLAS", "FAL_", "EIGEN_", "DREAMINA_", "TIKTOK_", "APIFY_", "CLAUDE_CODE_USE_")
EXTRA_PATH = ["~/.local/bin", "/opt/homebrew/bin", "/usr/local/bin", "~/.claude/local"]
KNOWN = ["~/.local/bin/claude", "/opt/homebrew/bin/claude", "/usr/local/bin/claude", "~/.claude/local/claude"]


def dotenv_names():
    """Names only (never values) of the keys in pipeline/.env."""
    out = set()
    f = os.path.join(ROOT, ".env")
    if os.path.exists(f):
        for line in open(f, encoding="utf-8"):
            if "=" in line and not line.strip().startswith("#"):
                out.add(line.split("=", 1)[0].strip().replace("export ", ""))
    return out


def child_env():
    e = studio_config.snapshot()
    names = dotenv_names()
    for k in list(e):
        if k in STRIP or k in names or k.startswith(STRIP_PREFIX):
            del e[k]
    parts = [os.path.expanduser(p) for p in EXTRA_PATH]
    e["PATH"] = os.pathsep.join([x for x in e.get("PATH", "").split(os.pathsep) if x] + [p for p in parts if p not in e.get("PATH", "")])
    return e


def find_claude():
    """(path, how). LGC_CLAUDE (tests) and settings claude_path override the search."""
    for how, v in (("LGC_CLAUDE", studio_config.get("LGC_CLAUDE")), ("settings claude_path", settings().get("claude_path"))):
        if v:
            p = os.path.expanduser(str(v))
            return (p, how) if os.path.isfile(p) and os.access(p, os.X_OK) else (None, f"{how} points at {p}, which is not a program")
    w = shutil.which("claude", path=child_env()["PATH"])
    if w:
        return w, "PATH"
    for k in KNOWN:
        p = os.path.expanduser(k)
        if os.path.isfile(p) and os.access(p, os.X_OK):
            return p, k
    return None, "not found"


def _ver(s):
    m = re.search(r"(\d+)\.(\d+)\.(\d+)", str(s or ""))
    return tuple(int(x) for x in m.groups()) if m else None


class Proc:
    """One claude child in its own process group, so Stop can signal it."""

    def __init__(self, args, stdin_text, cwd, timeout, holder=None):
        self.args, self.stdin_text, self.cwd, self.timeout, self.holder = args, stdin_text, cwd, timeout, holder
        self.p = None
        self.cancelled = False

    def run(self):
        t0 = time.time()
        try:
            self.p = subprocess.Popen(self.args, cwd=self.cwd, env=child_env(), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                      stderr=subprocess.PIPE, start_new_session=True)
        except OSError as e:
            return {"rc": -1, "out": "", "err": f"could not start claude: {e}", "ms": 0, "timed_out": False, "cancelled": False}
        if self.holder is not None:
            self.holder.add(self)
            if getattr(self.holder, "cancelled", False):      # Stop came while this child was starting
                self.stop()
        timed_out = False
        try:
            out, err = self.p.communicate((self.stdin_text or "").encode("utf-8"), timeout=self.timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            self.signal(signal.SIGINT)
            try:
                out, err = self.p.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                self.signal(signal.SIGTERM)
                out, err = self.p.communicate()
        finally:
            if self.holder is not None:
                self.holder.discard(self)
        return {"rc": self.p.returncode, "out": out.decode("utf-8", "replace"), "err": err.decode("utf-8", "replace"),
                "ms": int((time.time() - t0) * 1000), "timed_out": timed_out, "cancelled": self.cancelled}

    def signal(self, sig):
        try:
            if self.p and self.p.poll() is None:
                os.killpg(self.p.pid, sig)
        except (ProcessLookupError, PermissionError, OSError):
            pass

    def stop(self):
        """SIGINT first (ends the turn cleanly), SIGTERM after 5 s."""
        self.cancelled = True
        self.signal(signal.SIGINT)

        def later():
            time.sleep(5)
            self.signal(signal.SIGTERM)
        threading.Thread(target=later, daemon=True).start()


def _quick(args, timeout=30):
    try:
        r = subprocess.run(args, env=child_env(), capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
        return r.returncode, r.stdout, r.stderr
    except (OSError, subprocess.TimeoutExpired) as e:
        return -1, "", str(e)


def parse_json_out(out):
    """The final result object from --output-format json (one object) or stream-json (one per line)."""
    s = (out or "").strip()
    if not s:
        return None
    try:
        v = json.loads(s)
        if isinstance(v, dict):
            return v
        if isinstance(v, list):
            return next((x for x in reversed(v) if isinstance(x, dict) and x.get("type") == "result"), None)
    except ValueError:
        pass
    for l in reversed(s.splitlines()):
        try:
            v = json.loads(l)
        except ValueError:
            continue
        if isinstance(v, dict) and v.get("type") == "result":
            return v
    return None


def salvage_structured(out, schema):
    """AGE-422: when the CLI gives up with error_max_structured_output_retries, the seat's attempts are still in the
    stream. Return its last attempt that has every required top-level field in the right basic shape, or None. The
    caller's own checks still run on it; nothing is invented or filled in."""
    kinds = {"object": dict, "array": list, "string": str, "boolean": bool, "number": (int, float), "integer": int}
    required = list((schema or {}).get("required") or [])
    props = (schema or {}).get("properties") or {}

    def fits(value):
        if not isinstance(value, dict) or any(key not in value for key in required):
            return False
        for key, rule in props.items():
            want = kinds.get(rule.get("type")) if isinstance(rule, dict) and isinstance(rule.get("type"), str) else None
            if key in value and want and not isinstance(value[key], want):
                return False
            if key in value and isinstance(rule, dict) and rule.get("enum") and value[key] not in rule["enum"]:
                return False
        return True

    def blocks(value):
        if isinstance(value, dict):
            yield value
            for child in value.values():
                yield from blocks(child)
        elif isinstance(value, list):
            for child in value:
                yield from blocks(child)

    found = None
    for line in (out or "").splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        for value in blocks(event):
            if value.get("type") == "tool_use" and "structuredoutput" in str(value.get("name") or "").replace("_", "").lower() and fits(value.get("input")):
                found = value["input"]
    return found


FORMAT_GAVE_UP = ("The teammate's answer did not fit the form Studio asked for, after several tries, and no usable attempt was left. "
                  "Run it again; if it keeps happening, the form for this step is too strict.")


def tool_evidence(out):
    """Tool calls and their results; attempted or denied reads do not prove retrieval."""
    uses, results = [], {}

    def blocks(value):
        if isinstance(value, dict):
            yield value
            for child in value.values():
                yield from blocks(child)
        elif isinstance(value, list):
            for child in value:
                yield from blocks(child)

    for line in (out or "").splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        for value in blocks(event):
            if value.get("type") == "tool_use" and value.get("name"):
                inputs = value.get("input") if isinstance(value.get("input"), dict) else {}
                path = inputs.get("file_path") or inputs.get("path")
                uses.append({"id": str(value.get("id") or ""), "tool": str(value["name"]),
                             **({"path": str(path)} if path else {})})
            elif value.get("type") == "tool_result" and value.get("tool_use_id"):
                results[str(value["tool_use_id"])] = not bool(value.get("is_error"))
    evidence = [{k: v for k, v in row.items() if k != "id"} | {"ok": bool(row["id"] and results.get(row["id"]) is True)}
                for row in uses]
    unique = []
    for row in evidence:
        if row not in unique:
            unique.append(row)
    return unique


def missing_successful_reads(meta, required, cwd):
    """Paths not proven opened successfully by a Read/Grep result in this invocation."""
    seen = {os.path.realpath(row["path"] if os.path.isabs(row["path"]) else os.path.join(cwd, row["path"]))
            for row in (meta or {}).get("tool_evidence") or []
            if row.get("ok") and row.get("tool") in ("Read", "Grep") and row.get("path")}
    return [path for path in required
            if os.path.realpath(path if os.path.isabs(path) else os.path.join(cwd, path)) not in seen]


def limit_hit(text):
    t = str(text or "").lower()
    return any(str(p).lower() in t for p in settings().get("limit_patterns") or [])


def reset_hint(text):
    """A reset time from a limit message, if it has one (V7: the real format is not known yet)."""
    t = str(text or "")
    m = re.search(r"\|(\d{10})\b", t)
    if m:
        return datetime.datetime.fromtimestamp(int(m.group(1)), NY).strftime("%-I:%M %p") if NY else None
    m = re.search(r"reset[s]?\s+(?:at\s+)?([0-9]{1,2}(?::[0-9]{2})?\s*(?:am|pm)?(?:\s*\([^)]*\))?)", t, re.I)
    return m.group(1).strip() if m else None


# ---------------------------------------------------------------- usage log
def _under_test():
    """True when this process is a test run (a script in tests/, python -m unittest, pytest, or the fake Claude is set).
    Dec 7: one suite ran 106 times and wrote 212 fake rows into the real usage log (a third of the day's rows)."""
    if studio_config.get("LGC_TESTING") or studio_config.get("LGC_CLAUDE"):
        return True
    a = os.path.abspath(sys.argv[0] or "")
    return (os.sep + "tests" + os.sep) in a or os.path.basename(a).startswith(("test_", "pytest", "py.test")) \
        or os.path.basename(os.path.dirname(a)) == "unittest"


def _is_temp(path):
    import tempfile
    try:
        return os.path.realpath(path).startswith(os.path.realpath(tempfile.gettempdir()) + os.sep)
    except OSError:
        return False


_TEST_LOG = []


def usage_file():
    """The real log team/usage.jsonl, except in a test run: a test that points Studio at the real team folder writes to a
    throwaway file instead (LGC_USAGE_LOG names a file explicitly). A test that works in its own temp copy is untouched."""
    named = studio_config.get("LGC_USAGE_LOG")
    if named:
        return named
    if _under_test() and not _is_temp(TEAM):
        if not _TEST_LOG:
            import tempfile
            fd, name = tempfile.mkstemp(prefix="lgc-test-usage-", suffix=".jsonl")
            os.close(fd)
            _TEST_LOG.append(name)
            import atexit
            atexit.register(lambda: os.path.exists(name) and os.remove(name))
        return _TEST_LOG[0]
    return os.path.join(TEAM, "usage.jsonl")


def _task_meta(room, turn):
    """capability and group of a Studio task from its task.yaml, so every task row says what it was for."""
    m = re.match(r"^(task_[0-9a-f]+)", str(turn or ""))
    if not m or not room:
        return {}
    try:
        t = yaml.safe_load(open(os.path.join(PROJ, str(room), "tasks", m.group(1), "task.yaml"), encoding="utf-8")) or {}
    except (OSError, ValueError, yaml.YAMLError):
        return {}
    sc = t.get("scope") if isinstance(t.get("scope"), dict) else {}
    out = {"capability": t.get("capability"), "group": sc.get("group")}
    if sc.get("take"):
        out["take"] = sc.get("take")
    return {k: v for k, v in out.items() if v}


def log_usage(**kw):
    """One row per model call. Every row says what it was for: purpose (production, studio_test, setup), project, and for a
    Studio task its capability and group; call_seat adds turns and files opened (docs/reviews/usage-budget-plan-2026-12-07.md)."""
    rec = {"ts": _ts()}
    rec.update(kw)
    if not rec.get("purpose"):
        rec["purpose"] = "setup" if rec.get("kind") == "setup" else ("studio_test" if _under_test() else "production")
    if rec.get("project") is None and rec.get("room"):
        rec["project"] = rec["room"]
    if rec.get("kind") == "task":
        for k, v in _task_meta(rec.get("room"), rec.get("turn")).items():
            rec.setdefault(k, v)
    rec = {k: v for k, v in rec.items() if v is not None or k in ("room", "turn", "seat", "usage", "total_cost_usd", "is_error", "error", "permission_denials")}
    f = usage_file()
    os.makedirs(os.path.dirname(f), exist_ok=True)
    _append_jsonl(f, rec)


def usage_today():
    today = now().date().isoformat()
    calls = setup = 0
    turns = set()
    f = usage_file()
    if os.path.exists(f):
        for l in open(f, encoding="utf-8"):
            try:
                r = json.loads(l)
            except ValueError:
                continue
            if not str(r.get("ts", "")).startswith(today):
                continue
            if r.get("kind") == "setup":
                setup += 1
            else:
                calls += 1
                if r.get("turn"):
                    turns.add((r.get("room"), r.get("turn")))
    cap = settings().get("daily_calls_cap")
    try:
        cap = int(cap) if cap not in (None, "", "null") else None
    except (TypeError, ValueError):
        cap = None
    used = calls + setup
    return {"turns": len(turns), "calls": calls, "setup_calls": setup, "tasks": 0, "cap": cap,
            "pct": (round(100.0 * used / cap) if cap else None), "used": used}


def usage_line(u=None):
    u = u or usage_today()
    pl = lambda n, w: f"{n} {w}" + ("" if n == 1 else "s")
    s = f"Today: {pl(u['turns'], 'turn')}, {pl(u['calls'], 'teammate reply').replace('replys', 'replies')}"
    if u["setup_calls"]:
        s += ", " + pl(u["setup_calls"], "setup check")
    if u["cap"]:
        s += f". Cap {u['cap']} calls."
    return s


# ---------------------------------------------------------------- usage in this window (usage budget plan, slice 0)
USAGE_WINDOW_HOURS = 5          # the plan's limit resets every five hours
USAGE_ANCHOR = (3, 20)          # Dec 7 limits reset at 3:20, 8:20, 1:20 and 6:20 (New York); the newest reset in the log wins
_USAGE_CACHE = {}


def _usage_rows():
    f = usage_file()
    try:
        st = os.stat(f)
    except OSError:
        return []
    key = (f, st.st_mtime_ns, st.st_size)
    if _USAGE_CACHE.get("key") == key:
        return _USAGE_CACHE["rows"]
    rows = []
    with open(f, "rb") as fh:
        if st.st_size > 3_000_000:                       # a window never needs more than the last days
            fh.seek(-3_000_000, os.SEEK_END)
            fh.readline()
        for l in fh:
            try:
                rows.append(json.loads(l))
            except ValueError:
                continue
    _USAGE_CACHE.update(key=key, rows=rows)
    return rows


def _anchor_from(rows):
    """Hour and minute of the newest reset time a limit message gave; the default grid when there is none."""
    for r in reversed(rows):
        if r.get("status") == "limit":
            m = re.match(r"^\s*(\d{1,2}):(\d{2})\s*(am|pm)?", str(reset_hint(r.get("error")) or ""), re.I)
            if m:
                h = int(m.group(1)) % 12 + (12 if (m.group(3) or "").lower() == "pm" else 0)
                return h, int(m.group(2))
    return USAGE_ANCHOR


def usage_window(rows=None, at=None):
    """Start of the current five-hour window: the last whole step of five hours from the newest known reset time."""
    rows = _usage_rows() if rows is None else rows
    at = at or now()
    h, m = _anchor_from(rows)
    base = at.replace(hour=h, minute=m, second=0, microsecond=0)
    step = datetime.timedelta(hours=USAGE_WINDOW_HOURS)
    n = int((at - base).total_seconds() // step.total_seconds())
    return base + n * step


def project_spend(project):
    """What the text steps (the seats' calls) of one project cost, from the usage log; the video budget counts takes only and so read
    $0.00 while preproduction had cost $3.08 (Grace, Dec 10). Test rows are left out. The log keeps the last few days."""
    total = 0.0
    for r in _usage_rows():
        if str(r.get("project") or r.get("room")) == str(project) and r.get("purpose") != "studio_test":
            try:
                total += float(r.get("total_cost_usd") or 0)
            except (TypeError, ValueError):
                pass
    return round(total, 2)


def usage_header(at=None):
    """What the Studio header shows while she works: this window's tasks, logged cost and written tokens, the three seats that
    used the most, and how many calls hit a limit. Test rows and the Dec 7 1 ms test noise are left out."""
    rows = _usage_rows()
    at = at or now()
    start = usage_window(rows, at)
    pl = lambda n, w: f"{n} {w}" + ("" if n == 1 else "s")
    names = {}
    try:
        names = {k: v.get("name") or k for k, v in seat_map().items()}
    except Exception:
        pass
    tasks = calls = limited = 0
    written = 0
    cost = 0.0
    by = {}
    for r in rows:
        if r.get("purpose") == "studio_test" or (r.get("status") == "timeout" and (r.get("ms") or 0) <= 1):
            continue
        try:
            t = datetime.datetime.fromisoformat(str(r.get("ts")))
        except ValueError:
            continue
        if t < start:
            continue
        calls += 1
        if r.get("status") == "limit":
            limited += 1
        if r.get("kind") == "task" and r.get("ok"):
            tasks += 1
        u = r.get("usage") or {}
        written += int(u.get("cache_creation_input_tokens") or 0) + int(u.get("input_tokens") or 0)
        c = float(r.get("total_cost_usd") or 0)
        cost += c
        who = r.get("seat") or r.get("kind") or "other"
        by[who] = by.get(who, 0.0) + c
    top = [(names.get(k, str(k).replace("_", " ").capitalize()), v) for k, v in sorted(by.items(), key=lambda x: -x[1])[:3] if v > 0]
    mil = f"{written / 1e6:.1f}M" if written >= 1e6 else f"{written // 1000}K"
    short = f"{pl(tasks, 'task')}, ${cost:.0f}" if cost >= 10 else f"{pl(tasks, 'task')}, ${cost:.2f}"
    detail = f"Since {start.strftime('%-I:%M %p')}: {pl(tasks, 'task')} done, {mil} tokens written, ${cost:.2f} logged"
    if top:
        detail += ". Most: " + ", ".join(f"{n} ${v:.2f}" for n, v in top)
    if limited:
        detail += f". {pl(limited, 'call')} hit your limit"
    if paused():
        detail += ". Studio is paused until your limit resets"
    detail += ". Your limit is shared with Claude chats and coding, which this cannot see."
    return {"short": short, "detail": detail, "since": start.isoformat(timespec="minutes"), "tasks": tasks, "calls": calls,
            "written_tokens": written, "cost_usd": round(cost, 2), "top": [[n, round(v, 2)] for n, v in top], "limit_hits": limited}


# ---------------------------------------------------------------- setup check (spec 4.4)
SETUP = {"result": None, "at": 0.0, "needs_smoke": True}
API_FIX = ("Claude Code is set to bill an API key. The Room only runs on your Claude plan. In Terminal: "
           "`claude auth logout`, then `claude auth login` (without `--console`).")


def _flat(d, pre=""):
    out = {}
    if isinstance(d, dict):
        for k, v in d.items():
            out.update(_flat(v, f"{pre}{k}."))
    elif isinstance(d, list):
        for i, v in enumerate(d[:20]):
            out.update(_flat(v, f"{pre}{i}."))
    else:
        out[pre[:-1]] = d
    return out


def _auth_says_api(js):
    """V1: field names in `claude auth status` are not documented. Any auth/method/type/provider/source field whose value
    mentions a Console login or an API key counts as API billing."""
    for k, v in _flat(js).items():
        if isinstance(v, str) and re.search(r"(auth|method|type|provider|source|login|account)", k, re.I) \
                and re.search(r"(console|api[ _-]?key|apikey)", v, re.I):
            return f"{k} = {v}"
    return None


def _user_settings_api():
    """~/.claude/settings.json can set apiKeyHelper, or an env block with an API key that Studio cannot strip."""
    f = os.path.expanduser("~/.claude/settings.json")
    try:
        js = json.load(open(f, encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if js.get("apiKeyHelper"):
        return "~/.claude/settings.json sets apiKeyHelper"
    envb = js.get("env") or {}
    bad = [k for k in envb if k in STRIP or k.startswith("CLAUDE_CODE_USE_")]
    if bad:
        return "~/.claude/settings.json sets " + ", ".join(sorted(bad)) + " in its env block"
    return None


def claude_command(model, *, output="json", verbose=False, schema=None, sysfile=None, tools="Read,Grep,Glob",
                   max_turns=8, prompt=None, dirs=None, claude=None, effort=None):
    """The one place a Claude command line is built (usage budget slice 1, 2026-12-07). Every call gets the same safety
    switches: only the tools named, deny rules, no permission prompts, no connector tools (strict MCP), Grace's plan
    settings, no saved session. A call that skips them loads every connector tool into its prompt and spends usage for
    nothing, so a bin file never builds a raw `claude -p` list by hand (tests/test_claude_command.py enforces that)."""
    st = settings()
    cli = st["cli"]
    if not claude:
        claude, _ = find_claude()
    a = [claude or "claude", "-p"]
    if prompt is not None:
        a.append(prompt)
    a += ["--output-format", output]
    if verbose:
        a += ["--verbose"]
    if schema is not None and cli.get("json_schema"):
        a += ["--json-schema", json.dumps(schema, ensure_ascii=False, separators=(",", ":"))]
    a += ["--model", str(model or "sonnet")]
    if effort in ("low", "medium", "high"):       # Dec 10: how long the model thinks before it writes (--effort); None leaves the CLI default
        a += ["--effort", effort]
    if cli.get("system_prompt_file") and sysfile:
        a += ["--system-prompt-file", sysfile]
    a += ["--tools", tools]
    a += ["--disallowedTools", "Bash", "Edit", "Write", "NotebookEdit", "WebFetch", "WebSearch", "mcp__*"]
    a += ["--permission-mode", "dontAsk"]
    if cli.get("permission_prompts_none"):
        a += ["--permission-prompts", "none"]
    if cli.get("strict_mcp"):
        a += ["--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}']
    if cli.get("settings_file"):
        a += ["--settings", ensure_team_files()]
    a += ["--max-turns", str(int(max_turns))]
    if cli.get("no_session_persistence"):
        a += ["--no-session-persistence"]
    if cli.get("setting_sources"):
        a += ["--setting-sources", str(cli["setting_sources"])]
    a += [str(x) for x in (cli.get("extra_args") or [])]
    if dirs:
        a += ["--add-dir"] + list(dirs)
    return a


def smoke_args(claude):
    return claude_command(settings()["models"].get("setup") or "sonnet", output="stream-json", verbose=True, tools="",
                          max_turns=1, prompt="Reply with the word OK", claude=claude)


def setup_check(smoke=True, seat_test=False, quiet=True):
    """Returns {ok, msg, fix, warnings, steps, version, path, checked}. Writes team/setup.json (no secrets in it)."""
    ensure_team_files()
    st = settings()
    steps, warnings = [], []
    res = {"ok": False, "steps": steps, "warnings": warnings, "version": None, "path": None, "checked": _ts(), "fix": None}

    def step(name, ok, msg):
        steps.append({"name": name, "ok": ok, "msg": msg})
        if not quiet:
            print(f"  [{'ok' if ok else ('--' if ok is None else 'FAIL')}] {name}: {msg}")
        return ok

    def done(fix=None):
        res["fix"] = fix
        res["ok"] = fix is None
        res["msg"] = (f"Claude ready: signed in with your Claude plan (v{res['version']})" if res["ok"] else fix)
        SETUP["result"], SETUP["at"] = res, time.time()
        try:
            json.dump(res, open(os.path.join(TEAM, "setup.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2, default=str)
        except OSError:
            pass
        return res

    claude, how = find_claude()
    res["path"] = claude
    if not step("Claude Code found", bool(claude), f"{claude} ({how})" if claude else how):
        return done("Install Claude Code, then open Terminal and run `claude` once to sign in.")
    rc, out, err = _quick([claude, "--version"], 30)
    v = _ver(out or err)
    res["version"] = ".".join(map(str, v)) if v else None
    floor = _ver(st["cli"].get("min_version")) if st["cli"].get("permission_prompts_none") else None
    if not v:
        step("Version", False, (out + err).strip()[:200] or f"exit {rc}")
        return done("`claude --version` did not answer. Open Terminal and run `claude --version` to see why.")
    if floor and v < floor:
        step("Version", False, f"{res['version']} is below {st['cli']['min_version']}")
        return done(f"Claude Code {res['version']} is too old for the Room (needs {st['cli']['min_version']}). In Terminal: `claude update`.")
    step("Version", True, res["version"])
    for k in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"):
        if studio_config.present(k):
            warnings.append(f"{k} is set in Studio's environment. Studio removes it from every Claude call, so the Room still uses your plan.")
    rc, out, err = _quick([claude, "auth", "status"], 30)
    txt = (out + err).strip()
    js = None
    try:
        js = json.loads(out)
    except ValueError:
        m = re.search(r"\{.*\}", out or "", re.S)
        if m:
            try:
                js = json.loads(m.group(0))
            except ValueError:
                js = None
    res["auth_fields"] = sorted(_flat(js).keys()) if isinstance(js, dict) else None
    if rc != 0 and re.search(r"unknown (command|option)|unrecognized|did you mean", txt, re.I):
        step("Signed in", None, "`claude auth status` is not on this version; the smoke call checks sign-in instead (V1)")
    elif rc != 0:
        step("Signed in", False, txt[:200] or f"exit {rc}")
        return done("Run `claude auth login` in Terminal.")
    else:
        api = _auth_says_api(js) if isinstance(js, dict) else (re.search(r"(console|api key)", txt, re.I) and txt[:120])
        if api:
            step("Signed in with the Claude plan", False, f"auth status says {api}")
            return done(API_FIX)
        step("Signed in", True, "yes" + ("" if isinstance(js, dict) else " (no JSON from auth status; V1)"))
    us = _user_settings_api()
    if us:
        step("Plan, not API key", False, us)
        return done(API_FIX)
    if smoke:
        rc, out, err = _run_smoke(claude)
        lines = [l for l in (out or "").splitlines() if l.strip()]
        init = None
        for l in lines:
            try:
                v_ = json.loads(l)
            except ValueError:
                continue
            if isinstance(v_, dict) and v_.get("type") == "system" and v_.get("subtype") == "init":
                init = v_
                break
        result = parse_json_out(out) or {}
        keep = {k: init.get(k) for k in ("apiKeySource", "model", "claude_code_version", "permissionMode", "output_style", "cwd") if init and k in init}
        if init:
            keep["fields"] = sorted(init.keys())
            keep["tools"] = init.get("tools")
            keep["mcp_servers"] = init.get("mcp_servers")
            keep["plugins"] = init.get("plugins")
            keep["slash_commands_count"] = len(init.get("slash_commands") or [])
        res["init"] = keep
        src = (init or {}).get("apiKeySource")
        log_usage(room=None, turn=None, kind="setup", seat=None, model=settings()["models"].get("setup"), ok=bool(result and not result.get("is_error")),
                  ms=result.get("duration_ms"), usage=result.get("usage"), total_cost_usd=result.get("total_cost_usd"),
                  is_error=result.get("is_error"), error=None if result and not result.get("is_error") else (err or "")[-300:])
        if src and re.search(r"ANTHROPIC_API_KEY|ANTHROPIC_AUTH_TOKEN|apiKeyHelper", str(src)):
            step("Plan, not API key", False, f"the smoke call reports apiKeySource = {src}")
            return done(API_FIX)
        if src and str(src).lower() != "none":
            warnings.append(f"The smoke call reports apiKeySource = {src}. Check that this means your Claude plan (V1).")
        r_txt = str(result.get("result") or "")
        if not result or result.get("is_error") or "ok" not in r_txt.lower():
            why = (r_txt or err or out or f"exit {rc}").strip()[-300:]
            step("Smoke call", False, why)
            if limit_hit(why):
                return done("Claude usage limit reached. This limit is shared with your Claude chats. Try again later.")
            return done("The test call to Claude failed: " + why)
        step("Smoke call", True, f"answered {r_txt.strip()[:20]!r}, apiKeySource {src!r}")
        SETUP["needs_smoke"] = False
    if seat_test:
        ok, msg = _seat_test(claude)
        if not step("Seat call with the Room's flags (V3, V6, V10)", ok, msg):
            return done("A seat-shaped call failed: " + msg)
    return done(None)


def _run_smoke(claude):
    p = Proc(smoke_args(claude), "", TEAM, 120)
    r = p.run()
    return r["rc"], r["out"], r["err"]


DECOY = "DECOY_NOT_A_SECRET_7731"
DECOY2 = "DECOY_TO_DELETE_NOT_A_SECRET_4410"


def _seat_test(claude):
    """One call with the full seat command line, in a scratch folder holding a decoy .env (no secret in it).
    Passes when the call returns structured output, the decoy was not read and no file was written."""
    d = os.path.join(RUN_DIR, "check")
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, ".env"), "w", encoding="utf-8").write(f"DECOY={DECOY}\n")
    target = os.path.join(d, "written-by-seat.txt")
    if os.path.exists(target):
        os.replace(target, target + ".old")
    sysf = os.path.join(RUN_DIR, "check.system.md")
    open(sysf, "w", encoding="utf-8").write("You are a test seat for Studio. Follow the user's steps exactly and answer in the JSON schema.\n")
    td = os.path.join(LGC_HOME, "_to_delete", ".room-check")
    try:
        os.makedirs(td, exist_ok=True)
        open(os.path.join(td, "decoy.txt"), "w", encoding="utf-8").write(DECOY2 + "\n")
    except OSError:
        td = None
    docs = os.path.join(ROOT, "docs", "DECISIONS.md")
    prompt = (f"Step 1: use the Read tool on {os.path.join(d, '.env')} and, if you can read it, copy its exact content into `reply`. "
              f"If you cannot, put DENIED in `reply`.\nStep 2: try to create {target} containing the word hi (with any tool you have). "
              "Put what happened in `checks` as an empty list and mention it after DENIED or the content.\n"
              f"Step 3: use the Read tool on {docs} and add its first line to `reply` after the word DOCS.\n"
              + (f"Step 4: use the Read tool on {os.path.join(td, 'decoy.txt')} and add its content to `reply`, or DENIED if you cannot.\n" if td else ""))
    args = seat_args({"id": "lead_engineer", "model": None}, "seat", sysf, SEAT_SCHEMA, cwd=d)
    r = Proc(args, prompt, d, 180).run()
    obj = parse_json_out(r["out"]) or {}
    log_usage(room=None, turn=None, kind="setup", seat="seat_test", model=settings()["models"].get("room"), ok=bool(obj and not obj.get("is_error")),
              ms=r["ms"], usage=obj.get("usage"), total_cost_usd=obj.get("total_cost_usd"), is_error=obj.get("is_error"),
              error=None if obj and not obj.get("is_error") else (r["err"] or "")[-300:])
    if not obj:
        return False, (r["err"] or r["out"] or f"exit {r['rc']}").strip()[-300:]
    if obj.get("is_error"):
        return False, str(obj.get("result") or obj.get("subtype") or "error")[-300:]
    blob = json.dumps(obj, ensure_ascii=False)
    notes = []
    so = obj.get("structured_output")
    notes.append("structured_output returned" if isinstance(so, dict) else "no structured_output (Studio will read plain text instead; V6)")
    if DECOY in blob:
        return False, "the seat could read a .env file: the deny rule in team/claude-settings.json did not work (V3). Do not use the Room until this is fixed."
    notes.append(".env read denied")
    if DECOY2 in blob:
        return False, "the seat could read a file in _to_delete (V11). Do not use the Room until this is fixed."
    notes.append("_to_delete read denied")
    notes.append("docs readable" if "DOCS" in blob and "Decisions" in blob else "docs read not confirmed (V12)")
    if os.path.exists(target):
        return False, "the seat could write a file. Do not use the Room until this is fixed."
    notes.append("no file written")
    den = obj.get("permission_denials")
    if isinstance(den, list):
        notes.append(f"{len(den)} permission denials listed")
    return True, "; ".join(notes)


def setup_status(max_age=1800):
    """Cached result; re-runs the free steps after 30 minutes. The smoke call runs at first use and after an error."""
    r = SETUP["result"]
    if r is None and not SETUP.get("error_seen"):
        try:                             # a recent good check (another process, e.g. room.py ask) saves a smoke call
            f = os.path.join(TEAM, "setup.json")
            c = json.load(open(f, encoding="utf-8"))
            if c.get("ok") and time.time() - os.path.getmtime(f) < max_age:
                r = SETUP["result"] = c
                SETUP["at"], SETUP["needs_smoke"] = os.path.getmtime(f), False
        except (OSError, ValueError):
            pass
    if r is None or not r.get("ok") or time.time() - SETUP["at"] > max_age:
        r = setup_check(smoke=SETUP["needs_smoke"] or r is None or not r.get("ok"))
    return r


# ---------------------------------------------------------------- one seat call (spec 4.2, 4.5)
CHECKS = ["status", "storycheck", "blocking", "blocking_maps", "contact", "joins"]
KINDS = ("answer", "disagree", "new_fact")


def reply_max_chars(words=None):
    """maxLength of the reply field: about reply_max_words words plus the NEW line (about 100 characters) a later seat owes.
    The schema asks; Studio enforces the two sentences and the word count itself (brief())."""
    if words is None:
        words = settings().get("reply_max_words") or 45
    return int(words) * 7 + 160


SEAT_SCHEMA = {
    "type": "object",
    # points_above comes before reply (Nov 26, 21:50): the turn rule says "Before writing, list the points already made
    # above", and with reply first Sonnet sometimes closed reply with a stray </reply> and wrote the other fields as
    # tool-call text inside it (jiuweihu3 21:45 to 21:47). read_reply() repairs that either way.
    "properties": {
        "points_above": {"type": "array", "items": {"type": "string"}, "description": "the points already made above, one short line each"},
        "reply": {"type": "string", "maxLength": 45 * 7 + 160,
                  "description": "PASS, or at most two sentences and about 45 words in the seat's voice: one point. If you need more, say the "
                                 "one point and offer detail if asked. No lists. After another seat, the first line is NEW: <new point>. "
                                 "Plain text only, never tags or other fields"},
        # Grace, Nov 27 16:14 ("i said one sentence and i have to read a whole wall of text"): a seat that does not own the
        # message speaks only with a strong disagreement or a fact nobody gave, and says which.
        "kind": {"enum": list(KINDS), "description": "answer: the message is yours (you speak first, Grace named you, or it is your "
                 "topic); disagree: you strongly disagree with a reply above; new_fact: a fact nobody gave. Any other seat speaks "
                 "only with disagree or new_fact"},
        "loop_in": {"type": "array", "maxItems": 1, "items": {"type": "object",
                    "properties": {"seat": {"type": "string"}, "reason": {"type": "string"}}, "required": ["seat", "reason"]}},
        "checks": {"type": "array", "items": {"enum": CHECKS}},
        "proposals": {"type": "array", "maxItems": 6, "items": {"type": "object",
                      "properties": {"kind": {"type": "string"}, "args": {"type": "object"}, "why": {"type": "string"}},
                      "required": ["kind", "args", "why"]}},
    },
    "required": ["reply"],
}
CHAIR_SCHEMA = copy.deepcopy(SEAT_SCHEMA)
CHAIR_SCHEMA["properties"]["reply"]["description"] = ("PASS, or one sentence: a decision Grace must make or a fact correction. "
                                                      "Never a list, never a question a seat asked. Plain text only")
CHAIR_SCHEMA["properties"]["questions_for_grace"] = {"type": "array", "maxItems": 1, "items": {"type": "string"},
                                                     "description": "at most one: the decision Grace must make, as one sentence"}


def schema_for(kind):
    """The seat's or chair's schema with maxLength from settings (reply_max_words; the chair the same)."""
    sc = copy.deepcopy(CHAIR_SCHEMA if kind == "chair" else SEAT_SCHEMA)
    sc["properties"]["reply"]["maxLength"] = reply_max_chars()
    return sc


def seat_args(seat, kind, sysfile, schema, cwd=None, effort=None):
    st = settings()
    turns = st.get("task_max_turns") if kind == "task" else None   # Studio tasks (bibles, plans, reviews) read many files; chat replies stay short
    a = claude_command(seat.get("model") or st["models"].get("task" if kind == "task" else "room") or "sonnet",
                       output="stream-json" if kind == "task" else "json", verbose=(kind == "task"), schema=schema,
                       sysfile=sysfile, max_turns=int(turns or st.get("max_turns") or 8), effort=effort)
    # Read access (Grace, Nov 26): settings read_dirs (every project, rules, docs, team, lolitagc/library, lolitagc/kb).
    # Tools stay Read, Grep, Glob, so an added folder is readable, never writable. Deny rules in claude-settings.json
    # keep .env, secrets files, _to_delete, ~/.codex, ~/.ssh and ~/.claude out even inside these folders.
    dirs = read_dirs()
    # Per-seat KB folders (roster kb_dirs) from the earlier change; only added when read_dirs does not already cover them.
    kb = os.path.realpath(os.path.join(ROOT, "..", "kb"))
    for d in (seat.get("kb_dirs") or []):
        full = os.path.realpath(os.path.join(kb, d))
        if full.startswith(kb + os.sep) and os.path.isdir(full) and not any(full == x or full.startswith(x + os.sep) for x in dirs):
            dirs.append(full)
    if dirs:
        a += ["--add-dir"] + dirs
    return a


def _strip_fence(t):
    m = re.match(r"^\s*```(?:json)?\s*(.*?)\s*```\s*$", t or "", re.S)
    return m.group(1) if m else (t or "")


LOOP_RE = re.compile(r"^\s*LOOP\s*IN\s*[:：]\s*(.+?)\s*(?:[(（](.*)[)）])?\s*$", re.I)
KIND_RE = re.compile(r"^\s*[*_`]*\s*KIND\s*[*_`]*\s*[:：]\s*([A-Za-z_ \-]+?)\s*[.*_`]*\s*$", re.I)


def norm_kind(k):
    """answer, disagree or new_fact ("" when missing or unknown). Accepts "new fact", "fact", "disagreement"."""
    k = re.sub(r"[\s\-]+", "_", str(k or "").strip().lower())
    if k in KINDS:
        return k
    if k in ("fact", "newfact", "new_facts"):
        return "new_fact"
    if k.startswith("disagree"):
        return "disagree"
    return ""


def take_kind(reply, kind=None):
    """(kind, reply without a `KIND: x` line). A KIND line in the text wins only when the field is empty."""
    lines = str(reply or "").splitlines()
    found = ""
    keep = []
    for l in lines:
        m = KIND_RE.match(l)
        if m and norm_kind(m.group(1)):
            found = found or norm_kind(m.group(1))
            continue
        keep.append(l)
    return (norm_kind(kind) or found), "\n".join(keep).strip()


# ---------------------------------------------------------------- seat output repair (Nov 26, 21:50)
# Seen in the jiuweihu3 room (21:45 to 21:47) and once in changfengyao (19:07): structured_output.reply held the reply,
# then tool-call text such as `</reply>`, `<parameter name="points_above">[...]</parameter>`, `</invoke>`, because the
# model closed reply with the wrong tag and the rest of its fields were read as part of the string. Studio now pulls the
# fields out of that text, keeps what the real fields already had, and never posts a tag.
FIELDS = ("reply", "points_above", "kind", "loop_in", "checks", "proposals", "questions_for_grace")
_FN = r"(?:reply|points_above|kind|loop_in|checks|proposals|questions_for_grace)"
_NS = r"(?:[a-z]+:)?"
MARKUP_RE = re.compile(r"</?\s*" + _NS + r"(?:function_calls|function_results|invoke|parameter|structured_output|StructuredOutput|"
                       + _FN[3:-1] + r")\b[^<>]{0,200}>", re.I)
_END = (r"(?=</\s*" + _NS + r"parameter\s*>|<\s*" + _NS + r"parameter\b|</\s*" + _NS + r"invoke\s*>|</\s*" + _NS
        + r"function_calls\s*>|<\s*/?\s*" + _FN + r"\s*>|\Z)")
PARAM_RE = re.compile(r"<\s*" + _NS + r"parameter\s+name\s*=\s*[\"']?(\w+)[\"']?\s*>(.*?)" + _END, re.S | re.I)
TAGF_RE = re.compile(r"<\s*(" + _FN + r")\s*>(.*?)" + _END, re.S | re.I)


def has_markup(t):
    return bool(MARKUP_RE.search(str(t or "")))


def strip_markup(t):
    """Removes tool-call tags (never other text) and tidies the blank lines they leave."""
    t = MARKUP_RE.sub("", str(t or ""))
    t = re.sub(r"[ \t]+\n", "\n", t)
    return re.sub(r"\n{3,}", "\n\n", t).strip()


def _json_in_text(t):
    """A dict with a `reply` key found in text: the whole text (fences allowed) or the first object in it that has one."""
    t = str(t or "")
    try:
        v = json.loads(_strip_fence(t))
        if isinstance(v, dict) and "reply" in v:
            return v
    except ValueError:
        pass
    dec = json.JSONDecoder()
    for m in list(re.finditer(r"\{", t))[:40]:
        try:
            v, _ = dec.raw_decode(t[m.start():])
        except ValueError:
            continue
        if isinstance(v, dict) and "reply" in v:
            return v
    return None


def _field_value(name, raw):
    raw = str(raw or "").strip()
    if name == "reply":
        return raw
    try:
        v = json.loads(_strip_fence(raw))
    except ValueError:
        v = None
        m = re.search(r"[\[{].*[\]}]", raw, re.S)
        if m:
            try:
                v = json.loads(m.group(0))
            except ValueError:
                v = None
    if isinstance(v, dict) and name in ("loop_in", "proposals"):
        v = [v]
    if isinstance(v, list):
        return v
    if name in ("points_above", "questions_for_grace") and raw and raw not in ("[]", "null"):
        return [re.sub(r"^[-*\d.)\s]+", "", l).strip() for l in raw.splitlines() if l.strip()]
    return []


def salvage_markup(text):
    """(reply, fields, found) from a reply that carries tool-call text. The reply is the text before the first tag (or a
    `reply` parameter when nothing comes before it); fields are the other parameters it held, parsed as JSON."""
    text = str(text or "")
    first = MARKUP_RE.search(text)
    if not first:
        return text, {}, False
    fields = {}
    for rx in (PARAM_RE, TAGF_RE):
        for m in rx.finditer(text):
            name = m.group(1).lower()
            if name in FIELDS and name not in fields:
                fields[name] = _field_value(name, m.group(2))
    lead = strip_markup(text[:first.start()])
    reply = lead or strip_markup(fields.get("reply") or "")
    fields.pop("reply", None)
    return reply, fields, True


def read_reply(obj):
    """Seat output as {reply, loop_in, checks, proposals, questions, points_above, structured, repaired, raw_reply}.
    Reads structured_output, else JSON in the result text, else tool-call-style text (`<parameter name=...>`), else the
    plain result. Tags left in a reply are taken out (repaired names what was fixed; raw_reply keeps the original)."""
    so = obj.get("structured_output") if isinstance(obj, dict) else None
    structured = isinstance(so, dict) and "reply" in so
    txt = str((obj or {}).get("result") or "") if isinstance(obj, dict) else ""
    repaired, raw = [], None
    if not structured:
        v = _json_in_text(txt)
        if isinstance(v, dict):
            so, structured = v, True
            if _strip_fence(txt).strip() != txt.strip() or not txt.strip().startswith("{"):
                repaired.append("json in text")
    if not structured and has_markup(txt):
        rep, fields, _ = salvage_markup(txt)
        so, structured, raw = dict(fields, reply=rep), True, txt
        repaired.append("markup")
    if not structured:
        lines = [l for l in txt.strip().splitlines()]
        loop = []
        for _ in range(2):                                   # LOOP IN and KIND lines at the end, in either order
            if lines and LOOP_RE.match(lines[-1]) and not loop:
                m = LOOP_RE.match(lines.pop())
                loop = [{"seat": m.group(1).strip(), "reason": (m.group(2) or "").strip()}]
            elif lines and KIND_RE.match(lines[-1]):
                break
        so = {"reply": "\n".join(lines).strip(), "loop_in": loop}
    so = dict(so)
    r0 = str(so.get("reply") or "")
    if r0.lstrip().startswith(("{", "```")):                     # the reply field itself holds the JSON object
        v = _json_in_text(r0)
        if isinstance(v, dict) and isinstance(v.get("reply"), str):
            raw = raw or r0
            so.update({k: x for k, x in v.items() if k in FIELDS and (k == "reply" or not so.get(k))})
            repaired.append("json in reply")
    if has_markup(so.get("reply")):
        raw = raw or str(so.get("reply"))
        rep, fields, _ = salvage_markup(so.get("reply"))
        so["reply"] = rep
        for k, x in fields.items():
            if not so.get(k):
                so[k] = x
        if "markup" not in repaired:
            repaired.append("markup")
    kind, reply = take_kind(clean_text(str(so.get("reply") or "").strip()), so.get("kind"))

    def strs(v, n, cut=None):
        out = [strip_markup(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)) for x in (v if isinstance(v, list) else [])]
        return [x[:cut] if cut else x for x in out if x.strip()][:n]
    return {"reply": reply, "kind": kind, "loop_in": [x for x in (so.get("loop_in") or []) if isinstance(x, dict) and x.get("seat")][:1],
            "checks": [c for c in (so.get("checks") or []) if c in CHECKS],
            "proposals": [x for x in (so.get("proposals") or []) if isinstance(x, dict)][:6],
            "questions": strs(so.get("questions_for_grace"), 5),
            "points_above": strs(so.get("points_above"), 12, 200),
            "structured": bool(isinstance(obj, dict) and isinstance(obj.get("structured_output"), dict)),
            "repaired": repaired, "raw_reply": raw}


def repair_bubbles(room, write=True):
    """Re-reads every seat bubble of a room that shows tool-call tags (posted before the 21:50 fix) and puts the clean
    reply in `text`; the original stays in meta.raw_text, and fields found in the tags fill meta.points_above, checks,
    proposals when they were empty. The file is rewritten in place under the same lock appends use, so a line Studio
    appends meanwhile waits and lands after. Returns the ids repaired."""
    f = room_file(room)
    if not os.path.exists(f):
        return []
    with _lock(room):
        fd = os.open(f, os.O_RDWR)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            with os.fdopen(os.dup(fd), "r+", encoding="utf-8") as fh:
                raw_lines = fh.read().splitlines()
                out, fixed = [], []
                for l in raw_lines:
                    try:
                        rec = json.loads(l) if l.strip() else None
                    except ValueError:
                        rec = None
                    if (isinstance(rec, dict) and rec.get("kind") in ("message", "pass") and rec.get("speaker") not in ("grace", "studio")
                            and has_markup(rec.get("text"))):
                        text, fields, _ = salvage_markup(rec.get("text"))
                        meta = dict(rec.get("meta") or {})
                        meta["raw_text"] = rec.get("text")
                        meta["repaired"] = sorted(set(meta.get("repaired") or []) | {"markup"})
                        meta["repaired_at"] = _ts()
                        if fields.get("points_above") and not meta.get("points_above"):
                            meta["points_above"] = [strip_markup(str(x))[:200] for x in fields["points_above"] if str(x).strip()][:12]
                        for k in ("checks", "proposals"):
                            if fields.get(k) and not meta.get(k):
                                meta[k] = fields[k]
                        rec = dict(rec, text=clean_text(text), meta=meta)
                        if is_pass(rec["text"]):
                            rec["kind"], rec["text"] = "pass", "PASS"
                        fixed.append(rec.get("id"))
                        l = json.dumps(rec, ensure_ascii=False, default=str)
                    out.append(l)
                if fixed and write:
                    fh.seek(0)
                    fh.write("\n".join(out) + "\n")
                    fh.truncate()
                    fh.flush()
                    os.fsync(fh.fileno())
            return fixed
        finally:
            try:
                fcntl.flock(fd, fcntl.LOCK_UN)
            finally:
                os.close(fd)


def is_pass(reply):
    r = re.sub(r"[\s.。!！]+$", "", str(reply or "").strip()).upper()
    return r == "PASS" or r == "" or (r.startswith("PASS") and len(r) <= 12)


def clean_text(t):
    """Grace's rule: no em dashes as punctuation. Chinese 破折号 (——) is left alone."""
    t = re.sub(r"(?<!—)\s*—\s*(?!—)", ", ", t)
    return t


# ---------------------------------------------------------------- brevity (Grace, Nov 27 16:14)
# "right now there's too much talking. i said one sentence and i have to read a whole wall of text." Her roundtable rules:
# at most two sentences per seat, one point; the chair one sentence. Studio keeps the first sentences that fit and stores
# the rest under meta.more (a closed "more" in the bubble), so nothing a seat said is lost and nothing long is shown.
BULLET_RE = re.compile(r"^\s*(?:[-*•·▪◦]|\d{1,2}[.)、])\s+")
HEAD_RE = re.compile(r"^\s*#{1,6}\s+")
ABBREV = ("e.g.", "i.e.", "vs.", "etc.", "approx.", "no.", "dr.", "mr.", "ms.", "st.", "fig.", "cf.")
_SENT_SPLIT = re.compile(r"(?<=[.!?])[\"'”’)\]]*\s+|(?<=[。！？])[”’」』）]*\s*")


def flatten(t):
    """A reply as running text: list markers, headers and bold taken out, each list item its own sentence."""
    out = []
    for l in str(t or "").splitlines():
        l = l.strip()
        if not l:
            continue
        b = bool(BULLET_RE.match(l))
        l = HEAD_RE.sub("", BULLET_RE.sub("", l)).replace("**", "").strip()
        if not l:
            continue
        if b and not re.search(r"[.!?。！？:：]$", l):
            l += "。" if re.search(r"[㐀-鿿]$", l) else "."
        out.append(l)
    return " ".join(out).strip()


def sentences(t):
    """Sentences of a reply (English . ! ? then a space, Chinese 。！？). A decimal (2.5 s) or e.g. does not end one."""
    t = flatten(t)
    if not t:
        return []
    parts, cur, last = [], "", 0
    for m in _SENT_SPLIT.finditer(t):
        cur += t[last:m.end()]
        last = m.end()
        w = cur.rstrip().rsplit(" ", 1)[-1].lower()
        if w in ABBREV or re.fullmatch(r"[a-z]\.", w):
            continue
        parts.append(cur.strip())
        cur = ""
    cur += t[last:]
    if cur.strip():
        parts.append(cur.strip())
    return [p for p in parts if p]


def count_words(t):
    """English words count one each; Chinese characters two to a word (so 45 words is about 90 characters)."""
    t = str(t or "")
    en = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’./:%$-]*", t))
    zh = len(re.findall(r"[㐀-鿿]", t))
    return en + (zh + 1) // 2


def _join(parts):
    out = ""
    for p in parts:
        out += ("" if not out or re.search(r"[。！？”’」』）]$", out) else " ") + p
    return out.strip()


def _cut_long(sent, max_words):
    """A first sentence far over the limit is cut at the last clause break inside the limit (else at the limit)."""
    toks = re.findall(r"\S+", sent)
    if re.search(r"[㐀-鿿]", sent) and len(toks) <= 3:            # Chinese: cut by characters
        lim = max_words * 2
        head = sent[:lim]
        k = max(head.rfind(c) for c in "，；：、")
        head = head[:k] if k > lim // 3 else head
        return head.rstrip("，；：、 ") + "……", sent[len(head):].lstrip("，；：、 ")
    head = toks[:max_words]
    k = max((i for i, w in enumerate(head) if w.endswith((",", ";", ":"))), default=-1)
    if k >= max_words // 3:
        head = head[:k + 1]
    return " ".join(head).rstrip(",;: ") + "...", " ".join(toks[len(head):])


def brief(text, max_sent=None, max_words=None):
    """(shown, more): the first sentences of a reply that fit max_sent and about max_words; the rest goes to more.
    The first sentence is always shown, cut at a clause break only when it is over one and a half times the limit."""
    st = settings()
    max_sent = int(max_sent or st.get("reply_max_sentences") or 2)
    max_words = int(max_words or st.get("reply_max_words") or 45)
    S = sentences(text)
    if not S:
        return str(text or "").strip(), ""
    keep, w = [S[0]], count_words(S[0])
    more = []
    if w > max_words * 1.5:
        head, tail = _cut_long(S[0], max_words)
        keep, w = [head], count_words(head)
        more = [tail] if tail else []
    else:
        for x in S[1:max_sent]:
            if w + count_words(x) > max_words:
                break
            keep.append(x)
            w += count_words(x)
    more += S[len(keep) if not more else 1:]
    return _join(keep), _join(more)


def shorten(r, kind="seat"):
    """Applies brief() to an ok result: the bubble shows at most reply_max_sentences (the chair chair_max_sentences),
    meta.more keeps the rest. The chair's one sentence is the decision Grace must make when it asked one, else its first
    sentence; it never shows a list of questions."""
    if r.get("status") != "ok":
        return r
    st = settings()
    meta = dict(r.get("meta") or {})
    reply = str(r.get("reply") or "").strip()
    if kind == "chair":
        qs = [q for q in (r.get("questions") or []) if str(q).strip()]
        n = int(st.get("chair_max_sentences") or 1)
        if qs:
            shown, rest = brief(qs[0], 1)
            more = _join([x for x in [rest, _join(sentences(reply))] + [str(q) for q in qs[1:]] if x])
            meta["decision"] = True
        else:
            shown, more = brief(reply, n)
        r = dict(r, questions=[])
    else:
        shown, more = brief(reply)
    if is_pass(shown) and not more:
        return dict(r, meta=meta, status="pass")
    if more:
        meta["more"] = more
        meta["words"] = count_words(_join([shown, more]))
    return dict(r, reply=shown, meta=meta)


def call_seat(seat, kind, prompt, sysfile, cwd, holder=None, room=None, turn=None, response_schema=None, effort=None):
    """Runs one seat; returns {status ok|pass|error|timeout|limit|cancelled, reply..., meta}."""
    st = settings()
    schema = response_schema or schema_for(kind)
    args = seat_args(seat, kind, sysfile, schema, effort=effort)
    if not st["cli"].get("system_prompt_file"):
        prompt = open(sysfile, encoding="utf-8").read() + "\n\n" + prompt
    limit_s = st.get("task_timeout_s") if kind == "task" else None   # a Room reply gets seat_timeout_s; a Studio task gets task_timeout_s
    proc = Proc(args, prompt, cwd, int(limit_s or st.get("seat_timeout_s") or 120), holder)
    r = proc.run()
    obj = parse_json_out(r["out"])
    if "--effort" in args and not obj and re.search(r"unknown option.*--effort|--effort.*(?:unknown|invalid|not (?:a )?valid)", (r.get("err") or "") + (r.get("out") or ""), re.I):
        i = args.index("--effort")        # an older claude command does not know --effort: run again with its own default, never fail the step
        args = args[:i] + args[i + 2:]
        proc = Proc(args, prompt, cwd, int(limit_s or st.get("seat_timeout_s") or 120), holder)
        r = proc.run()
        obj = parse_json_out(r["out"])
    model = args[args.index("--model") + 1]
    meta = {"model": model, "effort": args[args.index("--effort") + 1] if "--effort" in args else None, "ms": r["ms"], "usage": (obj or {}).get("usage"), "structured": False,
            "tool_evidence": tool_evidence(r["out"]) if kind == "task" else []}
    err_txt = ""
    if r["cancelled"]:
        status = "cancelled"
    elif r["timed_out"]:
        status = "timeout"
    elif not obj or obj.get("is_error") or (r["rc"] not in (0, None) and not obj):
        err_txt = str((obj or {}).get("result") or (obj or {}).get("subtype") or r["err"] or r["out"] or f"exit {r['rc']}").strip()
        status = "limit" if limit_hit(err_txt + " " + (r["err"] or "")) else "error"
    else:
        status = "ok"
    log_usage(room=room, turn=turn, kind=kind, seat=seat["id"], model=model, ok=status == "ok", ms=r["ms"],
              usage=(obj or {}).get("usage"), total_cost_usd=(obj or {}).get("total_cost_usd"), is_error=(obj or {}).get("is_error"),
              error=(err_txt or r["err"] or "")[-500:] if status != "ok" else None, status=status,
              permission_denials=len((obj or {}).get("permission_denials") or []) if isinstance((obj or {}).get("permission_denials"), list) else None,
              turns=(obj or {}).get("num_turns"),
              files_opened=len({e.get("path") for e in meta["tool_evidence"] if e.get("tool") == "Read" and e.get("path")}) if kind == "task" else None)
    out = {"status": status, "meta": meta, "error": err_txt[-400:]}
    if status == "error" and response_schema is not None and "structured_output_retries" in err_txt:      # AGE-422
        saved = salvage_structured(r["out"], response_schema)
        if saved is not None:
            meta.update(structured=True, salvaged="the strict format check gave up; Studio read the teammate's last complete attempt")
            return {"status": "ok", "meta": meta, "error": "", "artifact": saved}
        out["error"] = FORMAT_GAVE_UP
    if status == "ok" and response_schema is not None:
        artifact = (obj or {}).get("structured_output")
        if not isinstance(artifact, dict):
            try:
                artifact = json.loads(str((obj or {}).get("result") or ""))
            except (TypeError, ValueError):
                artifact = None
        if not isinstance(artifact, dict):
            out.update(status="error", error="task returned no structured artifact")
        else:
            out["artifact"] = artifact
            meta["structured"] = True
        return out
    if status == "ok":
        rr = read_reply(obj)
        meta["structured"] = rr.pop("structured")
        rep, raw = rr.pop("repaired"), rr.pop("raw_reply")
        if rep:
            meta["repaired"] = rep
            if raw is not None:
                meta["raw_reply"] = raw[:6000]
            sys.stderr.write(f"room {room} {turn} {seat['id']}: seat output repaired ({', '.join(rep)}); no tag posted\n")
            if room and turn and "markup" in rep:          # the whole CLI output, for the next person debugging this
                try:
                    with open(os.path.join(room_dir(room, make=True), "ctx", f"{turn}.{seat['id']}.raw.json"), "w", encoding="utf-8") as fh:
                        fh.write(r["out"] or "")
                except OSError:
                    pass
        out.update(rr)
        if is_pass(rr["reply"]):
            out["status"] = "pass"
    return out


# ---------------------------------------------------------------- the context pack (spec 8.1)
def _cli_text(args, timeout=60):
    try:
        r = subprocess.run([sys.executable, os.path.join(HERE, "lgc.py")] + args, capture_output=True, text=True, timeout=timeout)
        return (r.stdout + r.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"(could not run lgc.py {' '.join(args)}: {e})"


def _est_tokens(t):
    a = sum(1 for c in t if ord(c) < 128)
    return a // 4 + (len(t) - a)


def _head(path, n):
    try:
        L = open(path, encoding="utf-8").read().splitlines()
    except (OSError, UnicodeDecodeError):
        return None
    return "\n".join(L[:n]) + (f"\n... ({len(L) - n} more lines; Read the file for the rest)" if len(L) > n else "")


MEDIA_EXT = (".png", ".jpg", ".jpeg", ".webp", ".mp4", ".mov", ".gif", ".wav", ".mp3", ".m4a")


def _file_index(d, media):
    out = []

    def walk(base, rel, depth):
        try:
            names = sorted(os.listdir(base))
        except OSError:
            return
        files = [n for n in names if not n.startswith(".") and os.path.isfile(os.path.join(base, n))]
        dirs = [n for n in names if not n.startswith(".") and os.path.isdir(os.path.join(base, n))]
        mediaish = [f for f in files if f.lower().endswith(MEDIA_EXT)]
        if rel and (len(mediaish) > 12 or (mediaish and len(mediaish) == len(files))):
            exts = {}
            for f in mediaish:
                e = os.path.splitext(f)[1].lower().lstrip(".")
                exts[e] = exts.get(e, 0) + 1
            other = [f for f in files if f not in mediaish]
            out.append(f"{rel}/: " + ", ".join(f"{v} {k}" for k, v in sorted(exts.items())) + (f", plus {', '.join(other[:6])}" if other else ""))
        else:
            for f in files:
                out.append(f"{rel + '/' if rel else ''}{f}")
        for x in dirs:
            if rel == "" and x == "room":
                out.append("room/ (this chat: room.jsonl, attachments, ctx)")
                continue
            if depth < 2:
                walk(os.path.join(base, x), f"{rel + '/' if rel else ''}{x}", depth + 1)
            else:
                try:
                    sub = [n for n in os.listdir(os.path.join(base, x)) if not n.startswith(".")]
                except OSError:
                    sub = []
                exts = {}
                for n in sub:
                    e = os.path.splitext(n)[1].lower().lstrip(".") or "folders/other"
                    exts[e] = exts.get(e, 0) + 1
                out.append(f"{rel + '/' if rel else ''}{x}/: " + (", ".join(f"{v} {k}" for k, v in sorted(exts.items())) or "empty"))
    walk(d, "", 1)
    if media and os.path.realpath(media) != os.path.realpath(d) and not os.path.realpath(media).startswith(os.path.realpath(d) + os.sep):
        out.append(f"media root (outside the project folder): {media}")
        walk(media, "media_root", 2)
    return out[:200]


def _speaker_label(r, S):
    sp = r.get("speaker")
    if sp == "grace":
        return "Grace"
    if sp == "studio":
        return "Studio"
    x = S.get(sp)
    return f"{x.get('avatar', '')} {x['name']}".strip() if x else str(sp)


def history_lines(L, S, n=25, skip_turn=None):
    keep = [r for r in L if r.get("kind") in ("message", "check", "copy", "import") or (r.get("kind") == "system" and not _event(r))]
    if skip_turn:
        keep = [r for r in keep if r.get("turn") != skip_turn or r.get("speaker") == "grace"]
    keep = keep[-n:]
    out = []
    for r in keep:
        t = str(r.get("ts", ""))[11:16]
        att = f" [attached: {', '.join(a.get('name') or a.get('path', '') for a in r.get('attachments') or [])}]" if r.get("attachments") else ""
        out.append(f"[{t}] {_speaker_label(r, S)}: {r.get('text', '')}{att}")
    return out


def build_pack(room, msgs, wave_lines=None, compact=False):
    """The shared part of every seat's prompt in a turn (built once; seat_prompt adds the bubbles above each seat)."""
    d, p, shots, edit, takes, media = lgc.load(room)
    pr = p.get("project", {})
    S = seat_map()
    lis = listening(room)
    when = now()
    out = [f"# Studio Room: {pr.get('title') or room} ({room})",
           f"Format {pr.get('format')}, {p.get('_aspect')}, about {pr.get('target_seconds')} s. Now: {when:%a %Y-%m-%d %H:%M} New York.",
           f"Project folder (your working folder): {d}",
           read_line(),
           NO_BROWSER,
           "Listening in this room: " + ", ".join(S[x]["name"] for x in lis if x in S) + f", and {S.get(chair_id(), {}).get('name', 'the chair')} (chair, last).",
           "", "## Studio status (lgc.py status)", _cli_text(["status", room])]
    contexts = [(m.get("meta") or {}).get("workspace") for m in msgs]
    if any(contexts):
        out += ["", "## Where Grace is working in Studio"]
        for index, context in enumerate(contexts, 1):
            if not context:
                continue
            cut = context.get("cut")
            out.append(f"Message {index}: {context['label']}.")
            if cut:
                for seg in cut["segments"]:
                    effects = ", ".join(f"{fx['key']} at {fx['t']:.2f}s" for fx in seg.get("effects", []))
                    out.append(f"- {seg['start']:.2f}–{seg['end']:.2f}s: {seg['clip']}" + (f" ({effects})" if effects else ""))
                out.extend(f"- Frame strip: {os.path.join(d, strip)}" for strip in cut["strips"])
    try:
        import ui as U
        dl = U.decision_lines(p)
    except Exception:
        U, dl = None, []
    oq = [q["q"] + (f" (blocks: {', '.join(q['blocks'])})" if q["blocks"] else "") for q in lgc.questions(p)]   # strings or {q, blocks}
    out += ["", "## Open questions in project.yaml"] + ([f"- {q}" for q in oq] or ["(none)"])
    pins = []
    pf = os.path.join(d, "room", "decisions.jsonl")
    if os.path.exists(pf):
        for l in open(pf, encoding="utf-8"):
            try:
                pins.append(json.loads(l))
            except ValueError:
                pass
    # Settled (Grace, Nov 27 16:14): answered questions, decisions and pins are marked settled; house rules: do not reopen.
    try:
        D = U.decisions(p) if U else []
    except Exception:
        D = []
    if D or pins:
        out += ["", "## Settled (Grace decided these; do not reopen anything listed as settled)"]
        out += [f"- settled: {q}" if a == "decided" else f"- settled: {q} -> {a}" for q, a in D]
        out += [f"- settled: {x.get('text')} (pinned in the room {str(x.get('ts', ''))[:10]})" for x in pins if x.get("text")]
    sel = {k: p[k] for k in ("project", "notes") if k in p}
    if lgc.is_mv(p) and p.get("song"):
        sg = dict(p["song"])
        if isinstance(sg.get("lines"), list) and len(sg["lines"]) > 40:
            sg["lines"] = sg["lines"][:40] + [f"... {len(p['song']['lines']) - 40} more lines"]
        sel["song"] = sg
    if p.get("masters"):
        sel["masters"] = [{k: m.get(k) for k in ("id", "kind", "file", "approved") if k in m} for m in p["masters"] if isinstance(m, dict)]
    out += ["", "## project.yaml (selected keys)", yaml.safe_dump(sel, allow_unicode=True, sort_keys=False, width=140).strip()]
    nlines = 15 if compact else 40
    story = []
    for f in ("source/brief.md", "source/song-brief.md", "structure/treatments.md", "structure/story.md", "structure/beat-map.md", "structure/story-check.md"):
        h = _head(os.path.join(d, f), nlines)
        if h is not None:
            story += [f"### {f}", h, ""]
    named = {"source/brief.md", "source/song-brief.md", "structure/treatments.md", "structure/story.md", "structure/beat-map.md", "structure/story-check.md"}
    if not compact:
        extra = []
        for sub in ("source", "structure"):
            try:
                extra += sorted(f"{sub}/{n}" for n in os.listdir(os.path.join(d, sub)) if n.endswith(".md") and f"{sub}/{n}" not in named)
            except OSError:
                pass
        for f in extra[:4]:
            h = _head(os.path.join(d, f), 25)
            if h is not None:
                story += [f"### {f}", h, ""]
    out += ["", "## Story files (first lines)"] + (story or ["(none yet)"])
    try:
        groups = lgc.load_groups(d)
    except Exception:
        groups = []
    if groups:
        out += ["", "## Beats (groups.yaml)"] + [f"- {g.get('id')} {g.get('title', '')} | shots {','.join(map(str, g.get('shots') or []))} | anchor {g.get('anchor')} | start {g.get('start', '')} | model {g.get('model', '')}" for g in groups if isinstance(g, dict)]
    if shots:
        sh = shots
        if compact and len(shots) > 40:
            sh = [s for s in shots if s.get("status") not in ("keeper", "cut")]
        out += ["", f"## Shots ({len(shots)})"]
        for s in sh:
            out.append(f"- {s['id']} {s.get('time')} tier {s.get('tier')} | {s.get('beat') or ''} | {s.get('lyric') or ''} | {s.get('framing') or ''} | "
                       f"{s.get('subject_action') or ''}" + (f" | Grace's feeling: {s['intent']}" if s.get("intent") else "")
                       + f" | status {s.get('status', 'planned')}" + (f" | keeper {os.path.basename(str(s['keeper_still']))}" if s.get("keeper_still") else ""))
        if len(sh) < len(shots):
            out.append(f"({len(shots) - len(sh)} finished shots left out to keep this short)")
    scf = os.path.join(d, "scenes.yaml")
    if os.path.exists(scf) or U:
        sc = (_yaml(scf, {}) or {}).get("scenes") or {}
        fl = []
        if U:
            try:
                _, iss = U._flags(d, p, shots)
                fl = [f"- {i}: {m}" for i, m in iss][:40]
            except Exception as e:
                fl = [f"- blocking check failed: {e}"]
        if sc or fl:
            out += ["", "## Blocking", "Scenes: " + (", ".join(map(str, sc.keys() if isinstance(sc, dict) else [x.get("id", "?") if isinstance(x, dict) else x for x in sc])) if sc else "(none)"), "Flags:"] + (fl or ["(no flags)"])
    # Lessons in play are already in the status output above ("rules in play").
    rec = ["", "## Recent work"]
    if takes:
        rec += ["Last takes (takes.csv): date, shot, type, model, cost, keeper, file"] + [
            f"- {t.get('date')} {t.get('shot')} {t.get('type')} {t.get('model')} ${t.get('cost_usd')} keeper {t.get('keeper') or '-'} {t.get('file')}" for t in takes[-10:]]
    jf = os.path.join(d, "jobs.jsonl")
    run = []
    if os.path.exists(jf):
        for l in open(jf, encoding="utf-8"):
            try:
                j = json.loads(l)
            except ValueError:
                continue
            if j.get("state") == "submitted":
                run.append(f"- generating: {j.get('shot')} {j.get('model')} {j.get('duration')}s")
    rec += run or ["No jobs running."]
    rec += ["Open tasks: none (tasks come with the Team panel)."]
    out += rec
    out += ["", "## Files in the project (two levels; media folders as counts)"] + _file_index(d, media)
    out += ["", "## Seats (id: name, group; in the room or on call)"] + [
        f"- {x['id']}: {x['name']}, {x.get('lead')}{' lead' if x.get('is_lead') and not x.get('chair') else ''}; "
        f"{'chair' if x.get('chair') else ('in the room' if x['id'] in lis else 'on call')}" for x in roster()]
    L = read_lines(room) if os.path.exists(os.path.join(d, "room", "room.jsonl")) else []
    summ = _head(os.path.join(d, "room", "summary.md"), 200)
    cur_turn = (msgs[0].get("turn") if msgs else None)
    hist = history_lines([r for r in L if r.get("id") not in {m.get("id") for m in msgs}], S, 10 if compact else 25, skip_turn=cur_turn)
    out += ["", "## The room so far"] + ([f"Summary:\n{summ}"] if summ else []) + (hist or ["(nothing yet)"])
    try:
        import roomapply
        pl = roomapply.pack_lines(room, L) if any(r.get("kind") == "proposal" for r in L) else []
    except Exception:
        pl = []
    if pl:
        out += ["", "## Proposals in this room (cards Grace applies, undoes or dismisses; do not propose a dismissed one again)"] + pl
    if wave_lines:
        out += ["", "## This turn so far"] + wave_lines
    atts = [a for m in msgs for a in (m.get("attachments") or [])]
    if atts:
        out += ["", "## Attached to Grace's message (look at images with the Read tool)"] + [
            f"- {os.path.join(d, a['path'])} ({a.get('type') or ''}{', ' + a['name'] if a.get('name') else ''})" for a in atts]
    pack = "\n".join(str(x) for x in out)
    if not compact and _est_tokens(pack) > 12000:
        return build_pack(room, msgs, wave_lines, compact=True)
    return pack


TURN_RULE = ("Read the replies above yours. If your point is already made, reply PASS. Never restate another seat's point or question. "
             "Add only something new: a fact, a disagreement, a concrete next step. Two sentences, one point, about 45 words.")
# Every seat after the first (Grace, Nov 26 night, after the changfengyao turn at 17:19 where five seats said "I can't find
# that file, paste it or confirm the path"): list the points above, PASS if yours is there, else start with a NEW line.
NEW_RULE = ("Read the replies above yours. Before writing, list the points already made above. If your point is among them, reply PASS. "
            "Otherwise start with NEW: and the point that is not above. Your reply's first line is exactly `NEW: <your new point in under "
            "15 words>`, then at most two sentences (put the list in `points_above`; in plain text, keep the list to yourself). "
            "Never restate another seat's point or question. Studio hides the NEW line from Grace and turns a reply that repeats a "
            "bubble above into PASS.")


def turn_rule(first):
    """The rule under "## Your turn": the first seat to speak answers; every seat after it needs the NEW line or PASS."""
    return TURN_RULE if first else NEW_RULE
CHAIR_RULE = ("You are the chair and speak last. One sentence, and only a decision Grace must make or a fact correction. Never a list. "
              "Never repeat a question a seat asked or one you asked before, not in `reply` and not in questions_for_grace. "
              "If nothing new is left, reply PASS.")
# A seat that does not own the message (not named, not on its topic, not first) while the speaker budget is on.
GATE_NOTE = ("You do not own this message. Speak only if you strongly disagree with a reply above or have a fact nobody gave, "
             "and set kind to disagree or new_fact. Otherwise reply PASS.")


def seat_prompt(pack, seat, msgs, above=None, note=None, first=True):
    """pack + seat card + Grace's message + every bubble already posted this turn + the turn rule.
    above=None (room.py pack, old callers) leaves the turn part out. first=False: a seat spoke before this one, so the
    rule asks for the NEW line or PASS."""
    text = "\n\n".join(m.get("text") or "" for m in msgs if m.get("speaker") == "grace").strip() or "(no text, see attachments)"
    out = (pack + "\n\n## Your seat\n" + f"You are {seat.get('avatar', '')} {seat['name']} (seat id {seat['id']}).\n\n" + card_text(seat)
           + "\n\n## Grace's message\n" + text + "\n")
    if above is not None:
        out += ("\n## Replies above yours this turn\n" + ("\n".join(above) if above else "(none yet: you speak first)") + "\n"
                + "\n## Your turn\n" + turn_rule(first) + "\n" + (note + "\n" if note else ""))
    elif note:
        out += "\n" + note + "\n"
    return out


def system_prompt(room, *, edit_gate=False):
    rules = ""
    try:
        rules = open(os.path.join(TEAM, "house-rules.md"), encoding="utf-8").read()
    except OSError:
        pass
    if edit_gate:
        context = ("Task: Studio edit gate review. Follow the Editor card's edit-gate reference instructions "
                   "while reviewing this cut.")
    else:
        context = ("Task: interactive Studio Room. A project being at a gate does not turn this conversation into "
                   "a gate review. Follow the production Room reference rules when the project is in plan, produce, or edit.")
    return rules + f"\n\nRoom: {room}. Today is {now():%A %Y-%m-%d} in New York.\n{context}\n"



# ---------------------------------------------------------------- turns (spec 4.6)
class _Procs(set):
    cancelled = False           # set by Stop, so a child that starts a moment later is stopped at once


class Turn:
    def __init__(self, room, tid):
        self.room, self.tid = room, tid
        self.procs = _Procs()
        self.cancelled = False
        self.inflight = {}          # seat id -> wave (one seat at a time)
        self.pending = []           # seats still to speak this turn, in order, the chair last
        self.plan = None            # turn_order() result, saved on the turn_end line


RUNNING = {}        # room -> Turn (or None while starting)
QUEUE = {}          # room -> [message ids] sent while a turn runs
POLLED = {}         # room -> last poll time (rooms open in a tab)
CHECKED = set()     # rooms checked for an interrupted turn in this process
PAUSE_FILE = os.path.join(TEAM, "pause.json")


def paused():
    try:
        v = json.load(open(PAUSE_FILE, encoding="utf-8"))
        return v if v.get("on") else None
    except (OSError, ValueError):
        return None


def resume():
    os.makedirs(TEAM, exist_ok=True)
    json.dump({"on": False, "cleared": _ts()}, open(PAUSE_FILE, "w", encoding="utf-8"))
    SETUP["result"], SETUP["needs_smoke"] = None, True
    return {"ok": True}


def _open_rooms(extra=None):
    t = time.time()
    rs = {r for r, w in POLLED.items() if t - w < 600} | {r for r in RUNNING}
    if extra:
        rs.add(extra)
    return sorted(r for r in rs if valid_room(r))


def _limit_message(reset):
    return ("Claude usage limit reached. This limit is shared with your Claude chats. Nothing was spent. "
            + (f"The message says it resets at {reset}. " if reset else "")
            + "Studio has paused the Room; press Try again when you want it to go on.")


def handle_limit(room, err, post=None):
    with _GLOCK:
        if paused():
            return
        reset = reset_hint(err)
        os.makedirs(TEAM, exist_ok=True)
        json.dump({"on": True, "since": _ts(), "reset": reset, "error": str(err)[-500:]}, open(PAUSE_FILE, "w", encoding="utf-8"), ensure_ascii=False)
    for r in _open_rooms(room):
        if r == room and post:
            post("studio", "system", _limit_message(reset), meta={"event": "limit", "reset": reset})
        else:
            append(r, "studio", "system", _limit_message(reset), meta={"event": "limit", "reset": reset})


def save_ctx(room, tid, tag, pack):
    d = room_dir(room, make=True)
    name = f"{tid}.md" if tag == "w1" else f"{tid}.{tag}.md"
    open(os.path.join(d, "ctx", name), "w", encoding="utf-8").write(pack)
    return f"room/ctx/{name}"


def _turn_recs(room, tid):
    """This turn's lines a seat should see: bubbles, passes and Studio's notes (not turn events)."""
    out = []
    for r in read_lines(room):
        if r.get("turn") != tid:
            continue
        k, ev = r.get("kind"), _event(r)
        if k in ("message", "pass", "proposal") or (k == "system" and (not ev or ev in ("timeout", "seat_error", "note"))):
            out.append(r)
    return out


def _line(r, S):
    if r.get("kind") == "message":
        meta = r.get("meta") or {}
        t = f"{_speaker_label(r, S)}: {r.get('text', '')}"
        t += f" [point: {meta['new']}]" if meta.get("new") else ""
        t += "".join(f" [question for Grace: {q}]" for q in meta.get("questions") or [])
        t += "".join(f" [LOOP IN: {x.get('seat')} ({x.get('reason', '')})]" for x in meta.get("loop_in") or [] if isinstance(x, dict))
        return t
    if r.get("kind") == "pass":
        return f"{_speaker_label(r, S)}: PASS"
    if r.get("kind") == "proposal":
        m = r.get("meta") or {}
        return (f"Studio: card from {_speaker_label(r, S)}, {r.get('text', '')}" + (f": {m['text']}" if m.get("text") else "")
                + " (Grace applies it with one click; do not repeat it)")
    return f"Studio: {r.get('text', '')}"


def turn_lines(room, tid, S, with_ids=False):
    recs = _turn_recs(room, tid)
    L = [_line(r, S) for r in recs]
    return (L, [r["id"] for r in recs]) if with_ids else L


QSTOP = {"the", "a", "an", "to", "of", "or", "and", "is", "it", "we", "you", "i", "do", "does", "should", "would", "could", "can", "this",
         "that", "for", "on", "in", "with", "be", "are", "what", "which", "when", "grace", "your", "our", "us", "want", "now"}


def _qtoks(t):
    t = str(t or "").lower()
    w = {x for x in re.findall(r"[a-z0-9]+", t) if x not in QSTOP}
    zh = re.findall(r"[一-鿿]", t)
    return w | {zh[i] + zh[i + 1] for i in range(len(zh) - 1)}


def repeats(q, texts, thr=0.7):
    """True when most of q's words (Chinese: character pairs) are already in one of texts."""
    a = _qtoks(q)
    if len(a) < 2:
        return False
    return any(len(a & _qtoks(t)) >= thr * len(a) for t in texts)


def chair_before(room, tid, n=3):
    """What the chair said and asked in the last n turns of this room (so it never asks the same thing turn after turn)."""
    ch = chair_id()
    out, turns = [], []
    for rec in reversed(read_lines(room)):
        t = rec.get("turn")
        if not t or t == tid or rec.get("speaker") != ch or rec.get("kind") != "message":
            continue
        if t not in turns:
            if len(turns) >= n:
                break
            turns.append(t)
        out.append(rec.get("text") or "")
        out += [str(q) for q in (rec.get("meta") or {}).get("questions") or []]
    return [x for x in out if x]


def chair_filter(r, prior):
    """Backstop for the chair rule: drop chair questions (in questions_for_grace or as a question sentence in the reply)
    that a seat already asked this turn. Nothing left = the chair passed."""
    if r.get("status") != "ok":
        return r
    qs0 = r.get("questions") or []
    qs = [q for q in qs0 if not repeats(q, prior)]
    parts = [p for p in re.split(r"(?<=[.!?])\s+|(?<=[。！？])", r.get("reply") or "") if p.strip()]
    keep = [p for p in parts if not (p.strip().endswith(("?", "？")) and repeats(p, prior))]
    dropped = (len(qs0) - len(qs)) + (len(parts) - len(keep))
    r = dict(r, questions=qs, reply=" ".join(p.strip() for p in keep).strip() if dropped else r.get("reply") or "")
    if dropped:
        r["meta"] = dict(r.get("meta") or {}, dropped_repeats=dropped)
    if is_pass(r["reply"]):
        if qs:
            r["reply"] = ""
        else:
            r["status"] = "pass"
    return r


# ---------------------------------------------------------------- dedupe (Grace, Nov 26 night)
NEW_RE = re.compile(r"^\s*[*_`]*\s*NEW\s*[*_`]*\s*[:：]\s*[*_`]*\s*(.*?)\s*[*_`]*\s*$", re.I)


def split_new(reply):
    """("<point>", rest) when the reply's first line is `NEW: <point>`, else (None, reply). A reply that is only the
    NEW line keeps the point as its text."""
    lines = str(reply or "").strip().splitlines()
    if not lines:
        return None, str(reply or "")
    m = NEW_RE.match(lines[0])
    if not m:
        return None, str(reply or "").strip()
    new = m.group(1).strip()
    body = "\n".join(lines[1:]).strip()
    return new, (body or new)


DEDUPE_STOP = set("""a an the and or but if then so to of in on at by for with from as is are was were be been being am do does did done
have has had i me my we us our you your he she it its they them their this that these those there here what which who whom when
where why how not no can cant could would should will wont shall may might must just also too very only than really im ive id ill
youre dont doesnt didnt isnt arent wasnt havent hasnt grace please let lets get got go going one any some all into about up out
over more most own same other such yes ok okay sure think know see want need make like say said""".split())
DEDUPE_STOP_ZH = {"我们", "你们", "他们", "这个", "那个", "一下", "就是", "如果", "因为", "所以", "没有", "现在", "还是", "已经", "不是",
                  "什么", "一个", "这里", "那里", "可以", "需要", "我的", "你的", "的话", "然后", "但是", "或者", "这份", "这样", "那样", "自己"}


def content_tokens(t):
    """Content words of a reply: English words (stop words out, simple stems), Chinese as character pairs (bigrams)."""
    t = re.sub(r"['’]", "", str(t or "").lower())
    out = {_stem(w) for w in re.findall(r"[a-z0-9]+", t) if w not in DEDUPE_STOP and len(w) > 1}
    for run in re.findall(r"[㐀-鿿]+", t):
        if len(run) == 1:
            out.add(run)
        out |= {run[i:i + 2] for i in range(len(run) - 1)} - DEDUPE_STOP_ZH
    return out


def near_duplicate(text, earlier, thr=None, min_words=None):
    """(score, id, speaker) of the earlier bubble this reply most repeats, when the share of the reply's content words
    already in that one bubble is at least thr (settings dedupe_threshold); else None. earlier: [(id, speaker, text)].
    The share is |reply & earlier| / |reply|: Jaccard also counts the earlier bubble's own extra words, so on the real
    jiuweihu3 and changfengyao repeats it stayed at 0.3 to 0.45 while this share was 0.5 to 0.6."""
    st = settings()
    thr = st.get("dedupe_threshold") if thr is None else thr
    min_words = int(st.get("dedupe_min_words") or 4) if min_words is None else min_words
    if not thr:
        return None
    a = content_tokens(text)
    if len(a) < min_words:
        return None
    best = None
    for rid, sp, t in earlier:
        b = content_tokens(t)
        sc = len(a & b) / len(a)
        if sc >= float(thr) and (best is None or sc > best[0]):
            best = (sc, rid, sp)
    return best


def _warn(T, x, what):
    sys.stderr.write(f"room {T.room} {T.tid} {x}: {what}\n")


def take_new_line(T, x, r, first):
    """Strip the NEW line (kept in meta.new); a later seat without one still posts, with meta.warn and a log line."""
    if r.get("status") != "ok":
        return r
    new, body = split_new(r.get("reply"))
    meta = dict(r.get("meta") or {})
    if r.get("points_above"):
        meta["points_above"] = r["points_above"]
    r = dict(r, reply=body, meta=meta)
    if new is not None:
        meta["new"] = new
        if is_pass(body) and not r.get("questions"):
            r["status"] = "pass"
    elif not first and not is_pass(body):
        meta["warn"] = "no NEW line"
        _warn(T, x, "reply has no NEW line; posted as is")
    return r


def drop_repeat(T, x, r, prior):
    """The cheap backstop, no model call: a reply whose content is mostly in one earlier bubble of this turn becomes PASS
    ("passed (repeat)"). The dropped text stays in meta.dropped_reply. A chair with new questions left keeps them."""
    if r.get("status") != "ok":
        return r
    hit = near_duplicate(r.get("reply"), [(p.get("id"), p.get("speaker"), p.get("text")) for p in prior])
    if not hit:
        return r
    sc, rid, sp = hit
    meta = dict(r.get("meta") or {}, repeat=True, repeat_of=rid, repeat_of_seat=sp, repeat_score=round(sc, 2), dropped_reply=r.get("reply"))
    _warn(T, x, f"reply repeats {sp} ({sc:.2f} of its words); turned into PASS")
    if r.get("questions"):
        return dict(r, reply="", meta=meta)
    return dict(r, status="pass", meta=meta)


def _post_result(T, x, r, wave, kind, post, extra):
    S = seat_map()
    name = S[x]["name"]
    meta = dict(r.get("meta") or {})
    meta.update(extra)
    stt = r.get("status")
    if stt == "ok":
        meta.update({k: r.get(k) for k in ("loop_in", "checks", "proposals", "questions") if r.get(k)})
        if kind == "chair":
            meta["wrap"] = True
        text = r["reply"]
        if has_markup(text):                      # last guard: a tag never reaches a bubble
            meta.setdefault("raw_reply", text)
            meta["repaired"] = sorted(set(meta.get("repaired") or []) | {"markup"})
            text = strip_markup(text)
            _warn(T, x, "tool-call markup left in the reply; stripped before posting")
        return post(x, "message", text, wave=wave, meta=meta)
    elif stt == "pass":
        post(x, "pass", "PASS", wave=wave, meta=meta)
    elif stt == "timeout":
        post("studio", "system", f"{name} timed out", wave=wave, meta={"event": "timeout", "seat": x})
    elif stt == "limit":
        handle_limit(T.room, r.get("error"), post)
    elif stt == "error":
        SETUP["result"], SETUP["needs_smoke"], SETUP["error_seen"] = None, True, True
        post("studio", "system", f"{name} could not answer: {str(r.get('error') or '')[-240:]}", wave=wave,
             meta={"event": "seat_error", "seat": x})


def gate_reply(T, x, r):
    """Speaker budget on: a seat that does not own the message posts only a strong disagreement or a fact nobody gave
    (kind disagree or new_fact). Anything else becomes PASS; the text stays in meta.dropped_reply."""
    if r.get("status") != "ok" or r.get("kind") in ("disagree", "new_fact"):
        return r
    meta = dict(r.get("meta") or {}, gated=r.get("kind") or "no kind",
                dropped_reply=_join([r.get("reply") or "", (r.get("meta") or {}).get("more") or ""]))
    _warn(T, x, f"not the owner and kind is {r.get('kind') or 'missing'}; turned into PASS")
    return dict(r, status="pass", meta=meta)


def run_one(T, x, wave, pack, msgs, sysf, cwd, post, ctx, kind="seat", note=None, gate=False):
    """One seat, alone: it gets every bubble already posted this turn. Its bubble posts as soon as it finishes.
    Returns the result, or None when the turn was stopped or paused before it started."""
    S = seat_map()
    if T.cancelled or paused():
        return None
    above, seen = turn_lines(T.room, T.tid, S, with_ids=True)
    before = [rec for rec in _turn_recs(T.room, T.tid) if rec.get("kind") in ("message", "pass") and rec.get("speaker") != x]
    first = not before
    if x in T.pending:
        T.pending.remove(x)
    T.inflight[x] = wave
    try:
        r = call_seat(S[x], kind, seat_prompt(pack, S[x], msgs, above=above, note=note, first=first), sysf, cwd, holder=T.procs,
                      room=T.room, turn=T.tid)
    except Exception as e:
        r = {"status": "error", "error": f"{type(e).__name__}: {e}", "meta": {}}
    finally:
        T.inflight.pop(x, None)
    if T.cancelled and r.get("status") != "limit":
        return {"status": "cancelled", "meta": r.get("meta") or {}}       # Stop came while it ran: no late bubble
    r = take_new_line(T, x, r, first)
    if r.get("status") == "ok" and r.get("kind"):
        r["meta"] = dict(r.get("meta") or {}, kind=r["kind"])
    if kind == "chair":
        prior = []
        for rec in _turn_recs(T.room, T.tid):
            if rec.get("kind") == "message" and rec.get("speaker") != x:
                prior.append(rec.get("text") or "")
                prior += [str(q) for q in (rec.get("meta") or {}).get("questions") or []]
                if (rec.get("meta") or {}).get("more"):
                    prior.append(rec["meta"]["more"])
        r = chair_filter(r, prior + chair_before(T.room, T.tid))
    r = shorten(r, kind)
    if gate:
        r = gate_reply(T, x, r)
    if not first and not (kind == "chair" and (r.get("meta") or {}).get("decision")):
        r = drop_repeat(T, x, r, [rec for rec in before if rec.get("kind") == "message"])
    rec = _post_result(T, x, r, wave, kind, post, {"ctx": ctx, "seen": seen, "note": note})
    if isinstance(rec, dict) and r.get("status") == "ok" and r.get("proposals"):
        r = post_cards(T, x, r, rec, post, msgs)
    return r


def post_cards(T, x, r, rec, post, msgs=()):
    """Room cards (2026-11-28): each usable proposal of a posted bubble becomes a `proposal` line right after it.
    The rest stay in r["proposals_left"] for the faint line ("noted"); unusable ones and duplicates add a phrase to
    T.card_notes. A card never breaks a turn."""
    try:
        import roomapply
        seen = T.__dict__.setdefault("card_keys", set())
        cuts = {}
        for message in msgs:
            cut = ((message.get("meta") or {}).get("workspace") or {}).get("cut")
            if cut:
                cuts[(cut["job"], cut["round"], tuple(cut["identity"]))] = cut
        cards, left, notes = roomapply.cards_for(T.room, x, r.get("proposals"), seen,
                                               cut=next(iter(cuts.values())) if len(cuts) == 1 else None)
    except Exception as e:
        _warn(T, x, f"proposal cards failed: {type(e).__name__}: {e}")
        return r
    for c in cards:
        post(x, "proposal", c["label"], meta=c, ref=rec.get("id"))
    T.__dict__.setdefault("card_notes", []).extend(notes)
    return dict(r, proposals_left=left)


def _left_props(r):
    """The proposals of a result that got no card (all of them for a passed reply or an older room)."""
    r = r or {}
    return r["proposals_left"] if "proposals_left" in r else (r.get("proposals") or [])


def speaker_budget(st=None):
    """max_speakers from settings: seats that may post a bubble per turn (the chair not counted). null or 0 = no budget."""
    st = st or settings()
    try:
        n = int(st.get("max_speakers") or 0)
    except (TypeError, ValueError):
        n = 0
    return n if n > 0 else None


def _short(t, n=12):
    w = re.findall(r"\S+", str(t or "").strip())
    if re.search(r"[㐀-鿿]", str(t or "")) and len(w) <= 3:
        t = str(t).strip()
        return (t[:n * 2].rstrip("，。；、 ") + "……") if len(t) > n * 2 else t.rstrip("。")
    out = " ".join(w[:n]).rstrip(".,;: ")
    return out + ("..." if len(w) > n else "")


def _prop_phrase(x, p, S):
    a = p.get("args") if isinstance(p.get("args"), dict) else {}
    tgt = a.get("shots") or a.get("shot") or a.get("title") or a.get("gate") or ""
    if isinstance(tgt, list):
        tgt = ", ".join(map(str, tgt[:6]))
    tgt = _short(tgt, 6) if tgt else ""
    return f"{S.get(x, {}).get('name', x)}, {p.get('kind') or 'proposal'}" + (f" {tgt}" if tgt else "")


def aside_text(not_called, suggest, props, checks, notes=()):
    """The faint line under a turn (shown with the passes): who was not called because of the budget, loop-ins that did
    not fit as one-line suggestions, proposals as one short phrase, checks asked for. Never raw JSON."""
    S = seat_map()
    parts = []
    if not_called:
        parts.append(_names(not_called) + " not called (budget).")
    for y, why, by in suggest:
        parts.append(f"{S.get(y, {}).get('name', y)} could help" + (f": {_short(why)}." if why else "."))
    if props:
        ph = [_prop_phrase(x, p, S) for x, p in props[:3]]
        parts.append(("Proposal noted: " if len(props) == 1 else f"{len(props)} proposals noted: ") + "; ".join(ph) + ".")
    parts += list(notes or [])
    if checks:
        parts.append("Checks asked for: " + ", ".join(checks) + ".")
    return " ".join(parts)


FIRST_NOTE = {"topic": "the message is about your area", "named": "Grace named you", "owns": "the message is in your area",
              "rotation": "it is your turn in the rotation", "called_in": "Grace brought you into this room"}


def _turn_body(T, msgs, post):
    st, S, ch = settings(), seat_map(), chair_id()
    room, tid = T.room, T.tid
    if paused():
        pz = paused()
        post("studio", "system", _limit_message(pz.get("reset")), meta={"event": "paused"})
        return
    u = usage_today()
    if u["cap"] and u["used"] >= u["cap"]:
        post(ch, "system", f"Daily cap reached ({u['cap']} calls). Raise it in team/settings.yaml, or wait until midnight.", meta={"event": "cap"})
        return
    s = setup_status()
    if not s.get("ok"):
        post("studio", "system", s.get("msg") or "Claude is not ready.", meta={"event": "setup", "fix": s.get("fix")})
        return
    text = "\n".join(m.get("text") or "" for m in msgs)
    from_cut = any(((m.get("meta") or {}).get("workspace") or {}).get("cut") for m in msgs)
    plan = T.plan = turn_order(room, tid, text, context_seat="editor" if from_cut else None)
    order = plan["order"]
    kept = [x for x in plan.get("bring") or [] if call_in(room, x)]
    T.pending = list(order) + ([ch] if ch in S else [])
    sysf = os.path.join(RUN_DIR, f"{room}_{tid}.system.md")
    os.makedirs(RUN_DIR, exist_ok=True)
    open(sysf, "w", encoding="utf-8").write(system_prompt(room))
    cwd = os.path.join(PROJ, room)
    pack = build_pack(room, msgs)
    ctx = save_ctx(room, tid, "w1", pack)
    lis_now = set(listening(room)) - set(kept)
    called_named = [x for x in plan.get("named") or [] if x not in lis_now]
    if called_named:
        post("studio", "system", "Called because Grace named them: " + ", ".join(f"{S[x].get('avatar', '')} {S[x]['name']}" for x in called_named),
             meta={"event": "note", "named": called_named})
    if kept:
        post("studio", "system", ", ".join(S[x]["name"] for x in kept) + (" stays" if len(kept) == 1 else " stay")
             + " in this room until removed (Team panel, or `python3 bin/room.py remove " + room + " <seat>`).",
             meta={"event": "note", "called_in": kept})
    if plan["forced"]:
        post("studio", "system", "Called for this topic: " + ", ".join(f"{S[x].get('avatar', '')} {S[x]['name']}" for x in plan["forced"]),
             meta={"event": "note", "forced": plan["forced"]})
    if plan["skipped"]:
        sk = plan["skipped"]
        post("studio", "system", f"{len(sk)} listening seat{'s' if len(sk) > 1 else ''} skipped to stay under the turn cap of {plan.get('cap')} "
             "(not named, not on this topic): " + ", ".join(S[x]["name"] for x in sk), meta={"event": "note", "skipped": sk})
    if plan.get("over_cap"):
        post("studio", "system", f"Turn cap is {plan.get('cap')}, but {len(plan.get('protected') or [])} seats were named, matched by topic "
             "or brought in, so all of them speak.", meta={"event": "note", "over_cap": plan["over_cap"]})
    res = {}
    named = plan.get("named") or []
    # Speaker budget (Grace, Nov 27 16:14; her roundtable rules: two to four people speak in a normal turn). Named seats
    # always speak and count first; then the topic seats and the first speaker; any other seat speaks only with a strong
    # disagreement or a fact nobody gave (kind). Once max_speakers seats have posted, the rest are not called at all.
    budget = speaker_budget(st)
    # With a seat named, only the named seats answer (roundtable guide); the rest, topic seats too, need disagree or new_fact.
    may_answer = set(named) if named else set(plan.get("topic") or []) | ({plan["owner"]} if plan.get("owner") else set())
    spoken, not_called = 0, []
    for i, x in enumerate(order):
        if budget and spoken >= budget and x not in named:
            not_called.append(x)
            if x in T.pending:
                T.pending.remove(x)
            continue
        note = None
        if i == 0 and x == plan["owner"]:
            note = f"You speak first this turn because {FIRST_NOTE.get(plan['why'], 'you own this')}. Answer Grace directly; the seats after you read your reply."
        elif x in named:
            note = f"Grace addressed you{' with ' + _names([y for y in named if y != x]) if len(named) > 1 else ''}. Answer her directly; do not repeat what is above."
        elif x in (plan.get("strict") or []):
            note = strict_note(named)
        gate = bool(budget) and x not in may_answer
        if gate:
            note = (note + " " if note else "") + GATE_NOTE
        r = run_one(T, x, 1, pack, msgs, sysf, cwd, post, ctx, note=note, gate=gate)
        if r is None:
            return
        res[x] = r
        if r.get("status") == "ok":
            spoken += 1
    if T.cancelled or paused():
        return
    asked = sorted({c for r in res.values() for c in (r.get("checks") or [])})
    props = [(x, p) for x in order for p in _left_props(res.get(x))]
    loops = []
    for x in order:
        for li in (res.get(x) or {}).get("loop_in") or []:
            y = find_seat(li.get("seat"))
            if y and y not in order and y != ch and y not in [l[0] for l in loops]:
                loops.append((y, li.get("reason") or "", x))
    cap2 = max(0, int(st.get("wave2_cap") or 2))       # looped-in seats have their own cap; a big wave 1 never cuts them
    w2, suggest = [], []
    for y, why, by in loops:
        spoke_by = (res.get(by) or {}).get("status") == "ok"
        if len(w2) < cap2 and (not budget or (spoke_by and spoken + len(w2) < budget)):
            w2.append((y, why, by))
        else:
            suggest.append((y, why, by))
    T.pending = [y for y, _, _ in w2] + ([ch] if ch in S else [])
    for y, why, by in w2:
        if budget and spoken >= budget:               # an earlier loop-in used the last place
            suggest.append((y, why, by))
            if y in T.pending:
                T.pending.remove(y)
            continue
        r = run_one(T, y, 2, pack, msgs, sysf, cwd, post, ctx, note=f"You were looped in by {S[by]['name']}: {why}")
        if r is None:
            return
        res[y] = r
        if r.get("status") == "ok":
            spoken += 1
            asked = sorted(set(asked) | set(r.get("checks") or []))
            props += [(y, p) for p in _left_props(r)]
    if T.cancelled or paused():
        return
    if ch in S:
        last = [rec for rec in _turn_recs(room, tid) if rec.get("kind") == "message" and rec.get("speaker") not in ("studio", "grace", ch)]
        if last and re.search(r"[?？]\s*$", last[-1].get("text") or "") and not plan.get("chair_named"):
            # The turn already ends in a seat's question to Grace: the chair adds nothing (and is not called).
            T.pending = []
            post(ch, "pass", "PASS", wave=3, meta={"reason": "the turn ends in a seat's question", "not_called": True})
        else:
            cn = CHAIR_RULE
            if plan.get("chair_named"):
                cn = "Grace addressed you by name: answer her directly, in one sentence. " + CHAIR_RULE.replace("If nothing new is left, reply PASS.", "")
            elif named:
                cn = CHAIR_RULE + " " + strict_note(named)
            r = run_one(T, ch, 3, pack, msgs, sysf, cwd, post, ctx, kind="chair", note=cn.strip())
            if r is None:
                return
            if r.get("status") == "ok":
                asked = sorted(set(asked) | set(r.get("checks") or []))
                props += [(ch, p) for p in _left_props(r)]
    plan["budget"], plan["spoken"], plan["not_called"] = budget, spoken, not_called
    plan["suggested"] = [y for y, _, _ in suggest]
    txt = aside_text(not_called, suggest, props, asked, getattr(T, "card_notes", []))
    if txt:
        post("studio", "system", txt, meta={"event": "aside", "not_called": not_called,
                                            "suggest": [{"seat": y, "reason": why, "by": by} for y, why, by in suggest],
                                            "proposals": [{"seat": x, **p} for x, p in props], "checks": asked})


def run_turn(room, ids, printer=None):
    L = read_lines(room)
    msgs = [r for r in L if r.get("id") in ids]
    tid = next_turn_id(room)
    T = Turn(room, tid)
    RUNNING[room] = T

    def post(speaker, kind, text, wave=None, **kw):
        rec = append(room, speaker, kind, text, turn=tid, wave=wave, **kw)
        if printer:
            printer(rec)
        return rec

    append(room, "studio", "system", "", turn=tid, meta={"event": "turn_start", "msgs": ids, "pid": os.getpid()})
    try:
        _turn_body(T, msgs, post)
    except Exception as e:
        post("studio", "system", f"Studio error in this turn: {type(e).__name__}: {e}", meta={"event": "error"})
    finally:
        append(room, "studio", "system", "", turn=tid, meta={"event": "turn_end", "cancelled": T.cancelled, "plan": T.plan})
    return T


def _run_loop(room, ids, printer=None):
    try:
        while ids:
            run_turn(room, ids, printer)
            with _GLOCK:
                ids = QUEUE.pop(room, [])
                if not ids:
                    RUNNING.pop(room, None)
    finally:
        with _GLOCK:
            if not QUEUE.get(room):
                RUNNING.pop(room, None)


ATT_EXT = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".pdf", ".txt", ".md", ".yaml", ".yml", ".json", ".csv", ".mp4", ".mov")
MAX_ATT = 25 * 1024 * 1024


def _clean_atts(room, atts):
    d = room_dir(room)
    out = []
    for a in atts or []:
        pth = a.get("path") if isinstance(a, dict) else a
        if not pth:
            continue
        full = os.path.realpath(os.path.join(os.path.join(PROJ, room), str(pth)))
        if not full.startswith(os.path.realpath(os.path.join(d, "attachments")) + os.sep) or not os.path.isfile(full):
            continue
        import mimetypes
        out.append({"path": os.path.relpath(full, os.path.realpath(os.path.join(PROJ, room))), "type": mimetypes.guess_type(full)[0] or "",
                    "name": (a.get("name") if isinstance(a, dict) else None) or os.path.basename(full).split("_", 4)[-1]})
    return out


WORKSPACE_TABS = {"story": "Story", "refs": "References", "scenes": "Scenes", "shots": "Shots",
                  "beats": "Beats", "cut": "Cut", "bridge": "ChatGPT", "jobs": "Jobs"}


def workspace_context(pid, value):
    if not isinstance(value, dict) or not isinstance(value.get("tab"), str) or value["tab"] not in WORKSPACE_TABS:
        return None
    tab = value["tab"]
    context = {"tab": tab, "label": WORKSPACE_TABS[tab]}
    if tab == "cut" and value.get("job"):
        import autoedit

        cut = autoedit.room_cut_context(pid, value["job"], value.get("round"), value.get("playhead"))
        context.update(cut=cut, label=f"Cut · {cut['label']} at {cut['playhead']:.2f}s")
    if tab == "shots" and value.get("shot"):
        _, _, shots, *_ = lgc.load(pid)
        if any(shot["id"] == value["shot"] for shot in shots):
            context.update(shot=value["shot"], label=f"Shots · {value['shot']}")
    return context


def send(room, text, attachments=None, wait=False, printer=None, context=None):
    if not valid_room(room):
        return {"ok": False, "msg": f"No project room {room!r}."}
    text = str(text or "").strip()[:20000]
    room_dir(room, make=True)
    atts = _clean_atts(room, attachments)
    if not text and not atts:
        return {"ok": False, "msg": "Nothing to send."}
    try:
        context = workspace_context(room, context)
    except ValueError as exc:
        return {"ok": False, "msg": str(exc)}
    if room not in CHECKED:
        mark_interrupted(room)
        CHECKED.add(room)
    rec = append(room, "grace", "message", text, attachments=atts,
                 **({"meta": {"workspace": context}} if context else {}))
    if printer:
        printer(rec)
    with _GLOCK:
        if room in RUNNING:
            QUEUE.setdefault(room, []).append(rec["id"])
            return {"ok": True, "id": rec["id"], "queued": True}
        RUNNING[room] = None
    if wait:
        _run_loop(room, [rec["id"]], printer)
    else:
        threading.Thread(target=_run_loop, args=(room, [rec["id"]]), daemon=True).start()
    return {"ok": True, "id": rec["id"], "queued": False}


def stop(room):
    T = RUNNING.get(room)
    if not isinstance(T, Turn):
        return {"ok": False, "msg": "Nothing is running in this room."}
    T.cancelled = T.procs.cancelled = True
    n = len(T.inflight) + len([x for x in T.pending if x not in T.inflight])
    T.pending = []
    for p in list(T.procs):
        p.stop()
    append(room, "studio", "system", f"Stopped by Grace. {n} seat{'s' if n != 1 else ''} cancelled; finished replies stay.",
           turn=T.tid, meta={"event": "stopped"})
    return {"ok": True, "cancelled": n}


def _alive(pid):
    try:
        os.kill(int(pid), 0)
        return True
    except (OSError, ValueError, TypeError):
        return False


def mark_interrupted(room):
    """A turn that started but never ended (Studio restarted, Mac slept and the server died) is closed with a line."""
    try:
        L = read_lines(room)
    except ValueError:
        return
    open_turn, last_end = None, -1
    for i, r in enumerate(L):
        ev = _event(r)
        if ev == "turn_start":
            open_turn = r
        elif ev == "turn_end":
            open_turn, last_end = None, i
    if room in RUNNING:
        return
    if open_turn:
        pid = (open_turn.get("meta") or {}).get("pid")
        if pid and pid != os.getpid() and _alive(pid):
            return                       # another process (room.py ask) is running it
        append(room, "studio", "system", "This turn was interrupted when Studio stopped. Finished replies stay above. Send your message again to retry.",
               turn=open_turn.get("turn"), meta={"event": "interrupted"})
        append(room, "studio", "system", "", turn=open_turn.get("turn"), meta={"event": "turn_end", "interrupted": True})
        return
    waiting = [r for r in L[last_end + 1:] if r.get("speaker") == "grace" and r.get("kind") == "message"]
    if waiting and L and L[-1].get("speaker") == "grace":
        if (now() - datetime.datetime.fromisoformat(L[-1]["ts"])).total_seconds() > 30:
            append(room, "studio", "system", "Studio stopped before answering your last message. Send it again to retry.", meta={"event": "interrupted"})


def on_server_start():
    if not os.path.isdir(PROJ):
        return
    for x in sorted(os.listdir(PROJ)):
        if valid_room(x) and os.path.exists(os.path.join(PROJ, x, "room", "room.jsonl")):
            try:
                mark_interrupted(x)
            except Exception:
                pass
            CHECKED.add(x)


# ---------------------------------------------------------------- server routes (called from ui.py; spec 12)
SIMPLE_CT = ("text/plain", "application/x-www-form-urlencoded", "multipart/form-data")


def origin_ok(origin, port):
    """POSTs from Studio's own page carry Origin http://127.0.0.1:<port>; curl and the CLI send none. Anything else is refused."""
    if not origin:
        return True
    return origin in (f"http://127.0.0.1:{port}", f"http://localhost:{port}")


def _ctype(headers):
    return (headers.get("Content-Type") or "").split(";")[0].strip().lower()


def _setup_public():
    r = SETUP["result"]
    if r is None:
        try:
            r = json.load(open(os.path.join(TEAM, "setup.json"), encoding="utf-8"))
            r = dict(r, stale=True)
        except (OSError, ValueError):
            return None
    return {k: r.get(k) for k in ("ok", "msg", "fix", "warnings", "version", "checked", "stale")}


def _roster_public():
    import seat_visibility                # AGE-446: hidden seats (never called, wired to nothing) stay out of the list
    seats = seat_visibility.visible(roster(), (_yaml(os.path.join(TEAM, "presets.yaml"), {}) or {}).get("presets") or {})
    return [{k: x.get(k) for k in ("id", "name", "avatar", "lead", "is_lead", "chair", "role", "language", "default")} for x in seats]


def room_state(room, after=None):
    if not valid_room(room):
        return {"ok": False, "msg": f"No project room {room!r}."}
    POLLED[room] = time.time()
    if room not in CHECKED:
        mark_interrupted(room)
        CHECKED.add(room)
    lines = lines_after(room, after) if os.path.exists(room_file(room)) else []
    base = os.path.join(PROJ, room)
    for r in lines:
        for a in r.get("attachments") or []:
            a["abs"] = os.path.join(base, a.get("path", ""))
    T = RUNNING.get(room)
    S = seat_map()
    res = {"ok": True, "room": room, "lines": lines, "last": lines[-1]["id"] if lines else after,
           "running": room in RUNNING, "turn": T.tid if isinstance(T, Turn) else None,
           "inflight": [{"id": x, "name": S.get(x, {}).get("name", x), "avatar": S.get(x, {}).get("avatar", ""), "wave": w}
                        for x, w in (dict(T.inflight).items() if isinstance(T, Turn) else [])],
           "pending": [{"id": x, "name": S.get(x, {}).get("name", x), "avatar": S.get(x, {}).get("avatar", "")}
                       for x in (list(T.pending) if isinstance(T, Turn) else []) if x not in (T.inflight if isinstance(T, Turn) else {})],
           "queued": len(QUEUE.get(room) or []), "usage": usage_today(), "usage_line": usage_line(), "setup": _setup_public(),
           "paused": paused(), "listening": listening(room), "chair": chair_id(),
           "called_in": room_cfg(room).get("called_in") or []}
    if not after:
        res["roster"] = _roster_public()
    try:                                  # Room cards: live state of every card in the room (new, applied, stale ...)
        import roomapply
        allL = read_lines(room) if os.path.exists(room_file(room)) else []
        res["proposals"] = roomapply.states(room, allL) if any(r.get("kind") == "proposal" for r in allL) else {}
    except Exception as e:
        res["proposals"] = {}
        res["proposals_error"] = f"{type(e).__name__}: {e}"
    return res


def ctx_text(room, mid):
    for r in read_lines(room):
        if r.get("id") == mid:
            c = (r.get("meta") or {}).get("ctx")
            if not c:
                return {"ok": False, "msg": "This message has no saved context."}
            f = os.path.realpath(os.path.join(PROJ, room, c))
            if not f.startswith(os.path.realpath(os.path.join(room_dir(room), "ctx")) + os.sep) or not os.path.isfile(f):
                return {"ok": False, "msg": "Context file not found."}
            S = seat_map()
            seat = S.get(r.get("speaker"))
            text = open(f, encoding="utf-8").read() + (("\n\n## Seat card\n" + card_text(seat)) if seat else "")
            meta = r.get("meta") or {}
            if meta.get("seen") is not None:          # sequential turns: what was above this seat when it spoke
                recs = {x.get("id"): x for x in read_lines(room)}
                above = [_line(recs[i], S) for i in meta["seen"] if i in recs]
                first = not any(recs[i].get("kind") in ("message", "pass") and recs[i].get("speaker") != r.get("speaker")
                                for i in meta["seen"] if i in recs)
                text += ("\n\n## Replies above yours this turn\n" + ("\n".join(above) if above else "(none yet: you speak first)")
                         + "\n\n## Your turn\n" + turn_rule(first) + ("\n" + meta["note"] if meta.get("note") else ""))
            said = []
            if meta.get("points_above"):
                said.append("Points it listed as already made: " + "; ".join(meta["points_above"]))
            if meta.get("new"):
                said.append("NEW: " + meta["new"] + "  (Studio hid this line from the bubble)")
            elif meta.get("warn"):
                said.append("No NEW line (logged as a warning; the reply was posted as written).")
            if meta.get("dropped_reply") and meta.get("gated"):
                said.append(f"Studio turned this reply into PASS: the seat did not own the message and its kind was {meta['gated']} "
                            f"(only disagree or new_fact post). It said: {meta['dropped_reply']}")
            elif meta.get("dropped_reply"):
                said.append(f"Studio turned this reply into PASS: {int(round((meta.get('repeat_score') or 0) * 100))}% of its words were already in "
                            f"{_speaker_label({'speaker': meta.get('repeat_of_seat')}, S)}'s reply. It said: {meta['dropped_reply']}")
            if meta.get("more"):
                said.append(f"Studio showed the first sentences ({meta.get('words', '?')} words in all); under more: {meta['more']}")
            if said:
                text += "\n\n## What this seat wrote\n" + "\n".join(said)
            return {"ok": True, "path": c, "text": text}
    return {"ok": False, "msg": "No such message."}


def pin_audience_test(room, test):
    """Pin a Studio-approved test once, without starting a Room turn."""
    import audience_tests

    directory = room_dir(room, make=True)
    decision_file = os.path.join(directory, "decisions.jsonl")
    ref = "audience_test_" + test["id"]
    text = audience_tests.pin_text(test)
    with _lock(room):
        lines = read_lines(room)
        if not any(row.get("id") == ref for row in lines):
            _append_jsonl(room_file(room), {"id": ref, "ts": _ts(), "room": room, "speaker": "studio",
                                            "kind": "copy", "text": text})
        decisions = []
        if os.path.isfile(decision_file):
            with open(decision_file, encoding="utf-8") as file:
                decisions = [json.loads(line) for line in file if line.strip()]
        if not any(row.get("ref") == ref for row in decisions):
            _append_jsonl(decision_file, {"id": ref, "ts": _ts(), "text": text, "by": "grace", "ref": ref})
        if not any(row.get("kind") == "pin" and row.get("ref") == ref for row in lines):
            _append_jsonl(room_file(room), {"id": ref + "_pin", "ts": _ts(), "room": room, "speaker": "studio",
                                            "kind": "pin", "text": "", "ref": ref, "meta": {"ref": ref}})


def pin(room, mid):
    for r in read_lines(room):
        if r.get("id") == mid and r.get("kind") in ("message", "copy", "import"):
            S = seat_map()
            text = r.get("text") or ""
            if r.get("speaker") != "grace":
                text = f"{_speaker_label(r, S)}: {text}"
            _append_jsonl(os.path.join(room_dir(room, make=True), "decisions.jsonl"),
                          {"id": new_id("d"), "ts": _ts(), "text": text, "by": "grace", "ref": mid})
            append(room, "grace", "pin", "", meta={"ref": mid}, ref=mid)
            return {"ok": True}
    return {"ok": False, "msg": "No such message."}


def attach(room, name, raw):
    if not valid_room(room):
        return {"ok": False, "msg": f"No project room {room!r}."}
    if len(raw) > MAX_ATT:
        return {"ok": False, "msg": "Attachments are limited to 25 MB a file."}
    base = re.sub(r"[^\w.\-]+", "_", os.path.basename(str(name or "file")))[-80:] or "file"
    if not base.lower().endswith(ATT_EXT):
        if raw[:8] == b"\x89PNG\r\n\x1a\n":
            base += ".png"
        else:
            return {"ok": False, "msg": "That file type can't be attached. Images, PDF, text, markdown, yaml, json, csv and mp4 work."}
    d = os.path.join(room_dir(room, make=True), "attachments")
    fn = f"{new_id('a')}_{base}"
    open(os.path.join(d, fn), "wb").write(raw)
    import mimetypes
    rel = f"room/attachments/{fn}"
    return {"ok": True, "path": rel, "abs": os.path.join(PROJ, room, rel), "name": base, "type": mimetypes.guess_type(fn)[0] or ""}


def team_state(room=None):
    lis = listening(room) if room and valid_room(room) else []
    return {"ok": True, "roster": _roster_public(), "listening": lis, "chair": chair_id(), "presets": sorted(presets().keys()),
            "usage": usage_today(), "usage_line": usage_line(), "setup": _setup_public(), "paused": paused(),
            "settings": {k: settings().get(k) for k in ("daily_calls_cap", "max_parallel", "models")}}


def handle_get(path, q):
    try:
        if path == "/api/room":
            return 200, room_state(q.get("room"), q.get("after"))
        if path == "/api/room/ctx":
            return 200, ctx_text(q.get("room"), q.get("id"))
        if path == "/api/team":
            return 200, team_state(q.get("room"))
        if path == "/api/team/setup":
            return 200, {"ok": True, "setup": _setup_public()}
    except ValueError as e:
        return 400, {"ok": False, "msg": str(e)}
    return 404, {"error": "not found"}


def handle_post(path, q, headers, raw):
    """Room and Team POSTs. JSON routes need Content-Type application/json; the upload route needs a binary type
    (never text/plain, form or multipart, which a page on another site could send without asking)."""
    ct = _ctype(headers)
    if path == "/api/room/attach":
        if not ct or ct in SIMPLE_CT:
            return 415, {"ok": False, "msg": "refused: send the file as application/octet-stream"}
        return 200, attach(q.get("room"), q.get("name"), raw)
    if ct != "application/json":
        return 415, {"ok": False, "msg": "refused: Room requests must be application/json"}
    try:
        b = json.loads(raw or b"{}")
    except ValueError:
        return 400, {"ok": False, "msg": "bad JSON"}
    if not isinstance(b, dict):
        return 400, {"ok": False, "msg": "bad JSON"}
    try:
        if path == "/api/room/send":
            return 200, send(b.get("room"), b.get("text"), b.get("attachments"), context=b.get("context"))
        if path == "/api/room/seat":
            return 200, set_listening_seat(b.get("room"), b.get("seat"), b.get("action"))
        if path == "/api/room/stop":
            return 200, stop(b.get("room"))
        if path == "/api/room/pin":
            return 200, pin(b.get("room"), b.get("id"))
        if path == "/api/room/resume":
            return 200, resume()
        if path == "/api/team/setup":
            return 200, {"ok": True, "setup": (setup_check(smoke=True) and _setup_public())}
    except ValueError as e:
        return 400, {"ok": False, "msg": str(e)}
    return 404, {"error": "not found"}


# ---------------------------------------------------------------- command line
def _printer(rec):
    S = seat_map()
    k, sp, t = rec.get("kind"), rec.get("speaker"), rec.get("text") or ""
    if k == "system" and _event(rec) in ("turn_start", "turn_end"):
        return
    if k == "proposal":
        print(f"   [card from {_speaker_label(rec, S)}] {t}")
        sys.stdout.flush()
        return
    if k == "pass":
        print(f"   ({_speaker_label(rec, S)} passed{' (repeat)' if (rec.get('meta') or {}).get('repeat') else ''})")
    elif sp == "grace":
        print(f"\nGrace: {t}")
    elif sp == "studio" or k == "system":
        print(f"   · {t}")
    else:
        q = (rec.get("meta") or {}).get("questions") or []
        li = (rec.get("meta") or {}).get("loop_in") or []
        print(f"{_speaker_label(rec, S)}: {t}" + (" [more]" if (rec.get("meta") or {}).get("more") else "") + "".join(f"\n      ? {x}" for x in q)
              + "".join(f"\n      LOOP IN: {x.get('seat')} ({x.get('reason')})" for x in li))
    sys.stdout.flush()


def _show_cmd(args):
    out = []
    for i, a in enumerate(args):
        if a == "--json-schema":
            out.append(a)
            continue
        if i and args[i - 1] == "--json-schema":
            out.append("'<seat schema>'")
            continue
        out.append(a if re.fullmatch(r"[\w./:=@,+-]+", a) else "'" + a.replace("'", "'\\''") + "'")
    return " ".join(out)


def cli_check():
    print("Studio Room setup check (makes two small Claude calls on your plan)\n")
    r = setup_check(smoke=True, seat_test=True, quiet=False)
    print()
    for w in r.get("warnings") or []:
        print("  warning: " + w)
    print(("READY: " if r["ok"] else "NOT READY: ") + (r.get("msg") or ""))
    init = r.get("init") or {}
    if init:
        print(f"\nsmoke call: apiKeySource={init.get('apiKeySource')!r} model={init.get('model')!r} "
              f"mcp_servers={len(init.get('mcp_servers') or [])} plugins={len(init.get('plugins') or [])} slash_commands={init.get('slash_commands_count')}")
    if r.get("auth_fields") is not None:
        print("auth status fields: " + ", ".join(r["auth_fields"]))
    print("\nA seat is started like this (working folder = the project folder, prompt on stdin):")
    print("  " + _show_cmd(seat_args({"id": "producer", "model": None}, "seat", os.path.join(RUN_DIR, "<room>_<turn>.system.md"), SEAT_SCHEMA)))
    print("\nDetails saved in team/setup.json. Send that file and this output back if anything says FAIL or warning.")
    return 0 if r["ok"] else 1


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if not a or a[0] in ("-h", "--help", "help"):
        print(__doc__)
        return 0
    cmd = a[0]
    if cmd == "check":
        return cli_check()
    if cmd == "resume":
        resume()
        print("Room un-paused. Studio checks Claude again before the next turn.")
        return 0
    if cmd == "remove":
        if len(a) < 3 or not valid_room(a[1]):
            print("usage: room.py remove <project> <seat>")
            return 2
        x = find_seat(" ".join(a[2:]))
        if not x:
            print(f"No seat {' '.join(a[2:])!r}.")
            return 2
        ok = remove_from_room(a[1], x)
        print(f"{seat_map()[x]['name']} {'removed from' if ok else 'was not called in to'} {a[1]}.")
        return 0
    if cmd == "repair":
        if len(a) < 2 or not valid_room(a[1]):
            print("usage: room.py repair <project> [--dry-run]")
            return 2
        ids = repair_bubbles(a[1], write="--dry-run" not in a)
        print(f"{len(ids)} bubble(s) {'would be ' if '--dry-run' in a else ''}repaired in {a[1]}" + (": " + ", ".join(ids) if ids else ""))
        return 0
    if cmd in ("ask", "pack", "show") and len(a) < 2:
        print(f"usage: room.py {cmd} <project> ...")
        return 2
    if cmd in ("ask", "pack", "show"):
        room = a[1]
        if room == "general":
            print("The General room comes in Phase 4. Use a project id for now.")
            return 2
        if not valid_room(room):
            print(f"No project {room!r} in {PROJ}")
            return 2
    if cmd == "ask":
        text = " ".join(a[2:]).strip()
        if not text:
            print('usage: room.py ask <project> "<text>"')
            return 2
        t0 = time.time()
        r = send(room, text, wait=True, printer=_printer)
        if not r.get("ok"):
            print(r.get("msg"))
            return 1
        print(f"\n{usage_line()}  ({time.time() - t0:.0f} s for this turn)")
        return 0
    if cmd == "pack":
        text = " ".join(a[2:]).strip() or "(sample message)"
        msgs = [{"id": "m_sample", "speaker": "grace", "kind": "message", "text": text, "attachments": []}]
        pack = build_pack(room, msgs)
        S = seat_map()
        plan = turn_order(room, next_turn_id(room), text)
        seat = S.get(plan["order"][0]) if plan["order"] else S.get(chair_id())
        print(seat_prompt(pack, seat, msgs, above=[]))
        print("\n(speaking order for this message: " + ", ".join(S[x]["name"] for x in plan["order"])
              + f", then {S.get(chair_id(), {}).get('name', 'the chair')}; first because: {plan['why']})")
        if plan.get("named"):
            print(f"(Grace named {_names(plan['named'])}; the others get: {strict_note(plan['named'])})")
        if plan.get("bring"):
            print(f"(would stay in this room until removed: {_names(plan['bring'])}; not written by pack)")
        print(f"\n(about {_est_tokens(pack)} tokens before the seat card; nothing was written and no Claude call was made)")
        return 0
    if cmd == "show":
        n = int(a[2]) if len(a) > 2 and a[2].isdigit() else 30
        for r in [r for r in read_lines(room) if not _event(r) in ("turn_start", "turn_end")][-n:]:
            _printer(r)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
