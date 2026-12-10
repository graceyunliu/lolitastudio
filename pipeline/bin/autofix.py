#!/usr/bin/env python3
"""Auto-fix inside the stills check (Grace approved 2026-11-28 00:53; every project).

After a stills check is saved, every still it marks FIX is sent to Atlas (GPT Image 2.5 Flare, `atlas_flare`, $0.044 a
still, the existing `lgc.py frames --fix` path) as an edit with the check's fix line, and every REDO gets a fresh still
from the shot's card through `lgc.py frames` (approved masters and the layout guide, as Studio's API stills always do).
The new stills are filed as candidates (keeper not set), then Claude checks only those stills again. At most 2 rounds per
shot; a shot still FIX or REDO after that stops as "stuck after 2 tries" with the check's reason.

Spend: before every request the run's total is checked against `autofix.max_usd` in team/settings.yaml ($1.00) and the
project's budget left; if the next still would pass either, the run stops with "Auto-fix paused at $X: approve more?".
Every still is logged in takes.csv (counted against the budget) and jobs.jsonl, as Studio logs API stills. The model is the
project's still model, the one that made the stills (Grace, Dec 7: same tool as the originals); a project's
`autofix_still_model` overrides it.

Never: approve anything, change shots.yaml, make clips. A row the check marks "needs Grace" (a story or design choice) is
not auto-run; it goes to Grace. A still Grace made herself that is newer than the check wins: it is what gets checked
again, and it is not also auto-fixed in that round. An end still waits for its fixed start. Then both stills are checked together.

The check file carries the fix lines in a block Studio reads (team/stills-check-method.md):

    ```autofix
    S01 end | FIX | auto | media/stills/S01_end_gpt1.png; masters/girl.png | Edit this image: ... vertical 9:16, no text.
    S04 start | REDO | auto | - | the camera is at knee height; the plan wants eye height
    S11 end | REDO | needs Grace | - | the tree is a design choice: blossom tree or the 扶桑
    ```

State for the drawer and the Jobs tab: structure/autofix.json (per shot: running, stuck, grace, paused, fixed).
"""
import datetime, json, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lgc  # noqa: E402
import limit_retry  # noqa: E402

DEFAULTS = {"enabled": True, "max_usd": 1.00, "rounds": 2, "still_model": "atlas_flare"}
BLOCK = re.compile(r"^[ \t]*(?:```|~~~)[ \t]*autofix[ \t]*\n(.*?)\n[ \t]*(?:```|~~~)[ \t]*$", re.S | re.M)
LINE = re.compile(r"^\s*([A-Z]+\d+(?:-\d+)?[a-z]?)\s+(start|end)(?:\s+([a-z]+\d*))?\s*\|\s*(FIX|REDO)\s*\|\s*(auto|needs\s+grace)\s*\|\s*([^|]*?)\s*\|\s*(.+?)\s*$", re.I)
ROW = re.compile(r"^\|\s*([A-Z]+\d+(?:-\d+)?[a-z]?)\s*\|\s*([^|]*?)\s*\|.*\|\s*\**\s*(KEEP|FIX|REDO)\s*\**\s*\|$")
IMG = (".png", ".jpg", ".jpeg", ".webp")


def now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def config(p=None):
    """team/settings.yaml `autofix:` over the defaults. The still model is Atlas Flare; only a project's own
    `autofix_still_model` in project.yaml can choose another (Grace: never OpenAI direct unless a project says so)."""
    c = dict(DEFAULTS)
    try:
        import yaml
        st = yaml.safe_load(open(os.path.join(lgc.ROOT, "team", "settings.yaml"), encoding="utf-8")) or {}
        c.update({k: v for k, v in (st.get("autofix") or {}).items() if v is not None})
    except Exception:
        pass
    import images as I
    sm = I.still_models()
    # Grace, Dec 7: "Use the same tool as the origination generations. If you're using OpenAI api directly for
    # images then do the autofix in the same OpenAI api." Auto-fix uses the project's still model (what made the
    # stills); a project's own autofix_still_model still wins; Atlas Flare only when neither resolves.
    pm = ((p or {}).get("project") or {}).get("autofix_still_model")
    made_with = str(((p or {}).get("project") or {}).get("still_model") or "").strip() or None   # what made the stills
    c["still_model"] = pm if pm in sm else made_with if made_with in sm else "atlas_flare"
    c["max_usd"] = float(c.get("max_usd") or 0)
    c["rounds"] = int(c.get("rounds") or 0)
    spec = sm.get(c["still_model"]) or {}
    c["provider"] = spec.get("provider") or "atlas"
    if spec.get("usd_per_image"):
        c["each"] = float(spec["usd_per_image"])                 # a flat rate (Atlas)
    else:                                                        # OpenAI bills tokens: Studio's own per-still estimate
        asp = ((p or {}).get("project") or {}).get("aspect_ratio") or "9:16"
        c["each"] = float(I.estimate_still(spec, I.still_size(spec, asp), 3, "x" * 1500)[0] or 0.30)
    c["label"] = spec.get("label") or c["still_model"]
    return c


def window_line(c):
    """What the stills-check window says about auto-fix."""
    via = "Atlas" if c["still_model"] == "atlas_flare" else c["label"]   # the same model that made the stills
    return f"Auto-fix: up to ${c['max_usd']:.2f} via {via} (${c['each']:.3f} a still), {c['rounds']} rounds"


def parse(md):
    """The autofix block of a check file -> [{shot, which, verdict, mode, attach: [paths], text}]."""
    out = []
    for m in BLOCK.finditer(md or ""):
        for l in m.group(1).splitlines():
            mm = LINE.match(l)
            if not mm:
                continue
            att = [x.strip().strip("`") for x in re.split(r"[;,]", mm.group(6)) if x.strip() and x.strip() != "-"]
            out.append({"shot": mm.group(1), "which": mm.group(2).lower(), "tag": (mm.group(3) or "").lower(), "verdict": mm.group(4).upper(),
                        "mode": "grace" if mm.group(5).lower().startswith("needs") else "auto", "attach": att,
                        "text": mm.group(7).strip()})
    return out


def rows(md):
    """The verdict table rows -> [(shot, still cell, verdict)]."""
    return [(m.group(1), m.group(2), m.group(3)) for m in (ROW.match(l.strip()) for l in (md or "").splitlines()) if m]


def _which(name):
    return "end" if re.search(r"_end[_.\-]", os.path.basename(name), re.I) else "start"


def _stills(d, p, media, sid):
    return lgc._shot_files([p.get("_stills_v"), os.path.join(media, "stills")], sid, lgc.IMGX)


def _inbox(media, sid, which):
    ib = os.path.join(media, "inbox")
    try:
        fs = os.listdir(ib)
    except OSError:
        return []
    rx = re.compile(r"^" + re.escape(sid) + r"[_.\-]", re.I)
    return [os.path.join(ib, f) for f in fs if rx.match(f) and f.lower().endswith(IMG) and _which(f) == which]


# ---------- state (structure/autofix.json) ----------
def state_path(d):
    return os.path.join(d, "structure", "autofix.json")


def load_state(d):
    try:
        return json.load(open(state_path(d), encoding="utf-8"))
    except Exception:
        return {"run": {}, "shots": {}}


def save_state(d, st):
    os.makedirs(os.path.dirname(state_path(d)), exist_ok=True)
    with open(state_path(d), "w", encoding="utf-8") as fh:
        json.dump(st, fh, ensure_ascii=False, indent=1)


def shot_state(d, p, media, sid, st=None):
    """What the drawer shows for a shot, or None: a stuck, needs-Grace or paused entry no longer counts once a still of
    that shot is newer than it (Grace made her own), and a running entry only while the run is running."""
    st = st or load_state(d)
    e = (st.get("shots") or {}).get(sid)
    if not e or e.get("state") in ("fixed", None):
        return None
    if e.get("state") == "running" and (st.get("run") or {}).get("state") != "running":
        return None
    t = float(e.get("t") or 0)
    if e.get("state") in ("stuck", "grace", "paused") and any(os.path.getmtime(f) > t + 1 for f in _stills(d, p, media, sid) if os.path.exists(f)):
        return None
    return {k: e.get(k) for k in ("state", "round", "rounds", "reason", "spent", "limit")}


# ---------- spend ----------
def guard(pid, spent, limit, each):
    """None when one more still may go out; else the pause message."""
    if spent + each > limit + 1e-9:
        return f"Auto-fix paused at ${spent:.2f}: approve more? (this run may spend up to ${limit:.2f})"
    d, p, shots, edit, takes, media = lgc.load(pid)
    cap = lgc.cap_of(p)
    if cap is None:
        return f"Auto-fix paused at ${spent:.2f}: approve more? This project has no budget for paid stills (its cap is $0 or not set)."
    import videogen as V
    pending = sum(float(j.get("est_cost", 0) or 0) for j in V.read_jobs(d) if j.get("state") == "submitted" and j.get("type") != "test")
    left = cap - lgc.spend(takes) - pending
    if each > left + 1e-9:
        return f"Auto-fix paused at ${spent:.2f}: approve more? The project budget has ${max(left, 0):.2f} left."
    return None


# ---------- one request ----------
def _cli(args, timeout=900):
    r = subprocess.run([sys.executable, os.path.join(HERE, "lgc.py")] + args, capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout + r.stderr).strip()


def send(pid, d, item, model, src=None, refs=()):
    """One still to Atlas through `lgc.py frames`. FIX: an edit of `src` with the fix line (and the references the check
    named). REDO: a fresh still from the shot's card. -> (new files, output text)"""
    a = ["frames", pid, item["shot"]] + (["--end"] if item["which"] == "end" else []) + ["--model", model]
    if item["verdict"] == "FIX":
        a += ["--fix", src, item["text"]]
        for r in refs:
            a += ["--fix-ref", r]
    else:
        a += ["--n", "1"]
    code, out = _cli(a)
    made = [l.strip() for l in out.splitlines() if l.strip().endswith(".png") and os.path.isabs(l.strip()) and os.path.exists(l.strip())]
    return made, out


def I_provider(model):
    import images as I
    return (I.still_models().get(model) or {}).get("provider") or "atlas"


def _job(d, item, model, files, cost, rnd, out):
    import videogen as V
    t = now()
    for f in files or [None]:
        V.append_job(d, {"pid": "autofix-" + datetime.datetime.now().strftime("%H%M%S"), "shot": item["shot"], "type": "still",
                         "provider": (I_provider(model)), "model": model, "still_model": model, "state": "done" if f else "failed",
                         "est_cost": cost, "cost_usd": cost if f else 0, "file": os.path.basename(f) if f else None,
                         "autofix": {"round": rnd, "verdict": item["verdict"], "which": item["which"], "reason": item["text"]},
                         "error": None if f else (out or "")[-300:], "submitted": t, "finished": t})


# ---------- the loop ----------
def run(pid, check_path, recheck, log=None, allowance=None, cont=False):
    """Auto-fix after a stills check. recheck(pid, items) -> (ok, msg, path) runs Claude's check on exactly those stills
    (stillscheck.run with items). allowance: the most this run may spend (default the settings' max_usd); cont: carry on a
    paused run (rounds already used count). -> (ok, message, spent)"""
    say = log or (lambda m: None)
    d, p, shots, edit, takes, media = lgc.load(pid)
    c = config(p)
    limit = float(allowance if allowance is not None else c["max_usd"])
    R, model, each = min(c["rounds"], 2), c["still_model"], c["each"]
    st = load_state(d)
    prev = st.get("shots") or {}
    prev_run = dict(st.get("run") or {})
    prev_checks = [x for x in ((st.get("run") or {}).get("checks") or []) if os.path.exists(os.path.join(d, x))] if cont else []
    stopped = {sid: e for sid, e in prev.items()
               if e.get("state") == "stuck" and int(e.get("round") or 0) >= R and shot_state(d, p, media, sid, st)}
    used = {sid: int(e.get("round") or 0) for sid, e in prev.items() if cont and e.get("state") in ("paused", "running")}
    st = {"run": {"state": "running", "started": now(), "spent": 0.0, "max": limit, "model": model, "rounds": R,
                  "check": os.path.relpath(check_path, d), "checks": [], "msg": ""},
          "shots": {**({k: v for k, v in prev.items() if v.get("state") in ("stuck", "grace") and k not in used} if cont else {}),
                    **stopped}}
    save_state(d, st)
    import images as I
    if not c.get("enabled", True) or R < 1:
        st["run"].update(state="done", msg="Auto-fix is off (team/settings.yaml autofix).", finished=now())
        save_state(d, st)
        return True, st["run"]["msg"], 0.0
    if (c.get("provider") == "openai" and not I.openai_key(lgc.env())) or (c.get("provider") != "openai" and not I.atlas_key(lgc.env())):
        st["run"].update(state="done", msg=f"Auto-fix needs the {'OpenAI' if c.get('provider') == 'openai' else 'Atlas'} key in pipeline/.env; nothing was sent.", finished=now())
        save_state(d, st)
        return False, st["run"]["msg"], 0.0
    spent, sent_total = 0.0, 0
    cur = check_path
    lines_by = {}             # shot -> its autofix lines from the newest check that has rows for it
    verdict_by = {}           # shot -> worst verdict in that check
    mine = set()              # stills this run made (never mistaken for Grace's own)
    check_t = {}              # shot -> time of the newest check that judged it
    vrec = {}                 # shot -> what the newest check that judged it saw (versions, manifest): "newer" never from file dates

    def take(path):
        rp = os.path.relpath(path, d)
        if rp not in st["run"]["checks"]:
            st["run"]["checks"].append(rp)
        md = open(path, encoding="utf-8").read()
        rs = rows(md)
        shots_in = {r[0] for r in rs}
        d0, p0, shots0, _e, _t, media0 = lgc.load(pid)
        by0, rej0 = {s["id"]: s for s in shots0}, lgc.rejected_names(d0)
        for sid in shots_in:
            check_t[sid] = os.path.getmtime(path)
            # only rows and fix lines for the shot's CURRENT stills count (2026-11-28: jiuweihu4 S02 "start gpt1 | REDO"
            # was the dropped gpt1; gpt2, the current candidate, was FIX)
            cur = lgc.current_stills(by0.get(sid) or {"id": sid}, _stills(d0, p0, media0, sid), rej0, d0)
            tags = {lgc.still_tag(n) for n in cur.values() if n}
            vs = [r[2] for r in rs if r[0] == sid and lgc.row_is_current(r[1], tags)[0]]
            if not vs:          # no row judged the current still (it is newer than the check): the rows as they are; a
                vs = [r[2] for r in rs if r[0] == sid]       # newer still of Grace's is then checked again, not auto-fixed
            verdict_by[sid] = "REDO" if "REDO" in vs else "FIX" if "FIX" in vs else "KEEP"
            ls_ = [x for x in parse(md) if x["shot"] == sid]
            cur_ls = [x for x in ls_ if not x.get("tag") or (x["which"], x["tag"]) in tags]
            lines_by[sid] = cur_ls if cur_ls else ls_
            prev = (vrec.get(sid) or {}).get("versions") or {}
            vers = {k: set(prev.get(k) or set()) for k in ("start", "end", "any")}   # every check of this run saw these
            for r in rs:
                if r[0] == sid:
                    for k, tg in lgc._named_versions(r[1]).items():
                        vers[k] |= tg
            man = None
            try:
                mf = path[:-3] + ".stills.json"
                man = json.load(open(mf, encoding="utf-8")) if os.path.exists(mf) else None
            except (OSError, ValueError):
                man = None
            vrec[sid] = {"versions": vers, "manifest": man, "dir": d0, "day": (re.findall(r"\d{4}-\d{2}-\d{2}", os.path.basename(path)) or [""])[-1]}
        return shots_in, os.path.getmtime(path)

    def mark(sid, **kw):
        e = dict(st["shots"].get(sid) or {})
        e.update(kw, t=time.time(), rounds=R)
        st["shots"][sid] = e
        save_state(d, st)

    def limit_pause(its, why):
        """AGE-443: the Claude plan limit stopped the check of the new stills. The stills are made and paid for, so the run
        pauses with them kept (not failed); the next run checks exactly these and carries on within what is left."""
        for i in its:
            mark(i["shot"], state="paused", reason=why, limit=True, round=used.get(i["shot"], 0), spent=spent)
        st["run"].update(state="paused", limit=True, recheck_items=its, spent=spent, finished=now(), check=os.path.relpath(cur, d),
                         msg="Auto-fix paused: " + why + " The new stills are made but not checked yet. Run the stills check to check them after the reset.")
        save_state(d, st)
        return True, st["run"]["msg"], spent

    shots_in = set()
    for rp in prev_checks:                  # a carried-on run reads every check of the paused run, oldest first
        if os.path.join(d, rp) != cur:
            shots_in |= take(os.path.join(d, rp))[0]
    si, t_check = take(cur)
    shots_in |= si
    active = sorted(s for s in shots_in if verdict_by.get(s) in ("FIX", "REDO") and (st["shots"].get(s) or {}).get("state") not in ("stuck", "grace"))
    pending = [i for i in (prev_run.get("recheck_items") or []) if any(os.path.exists(f) for f in i.get("stills") or [])] \
        if cont and prev_run.get("limit") else []
    if pending:
        say(f"Claude checks the new stills that waited for the limit: {', '.join(i['shot'] for i in pending)}")
        ok, msg, path = recheck(pid, pending)
        if not ok or not path:
            if limit_retry.is_limit(msg):
                return limit_pause(pending, msg)
            st["run"].update(state="failed", msg="The check of the new stills did not finish: " + msg, finished=now(), spent=spent)
            save_state(d, st)
            return False, st["run"]["msg"], spent
        cur = path
        back, t_check = take(cur)
        shots_in |= back
        for sid in back:
            if verdict_by.get(sid) == "KEEP":
                mark(sid, state="fixed", round=used.get(sid, 0), reason="")
        active = sorted({s_ for s_ in active if s_ not in back} | {s_ for s_ in back if verdict_by.get(s_) in ("FIX", "REDO")})
    paused = None
    for _ in range(R + 1):
        d, p, shots, edit, takes, media = lgc.load(pid)
        byid = {s["id"]: s for s in shots}
        rej = lgc.rejected_names(d)
        todo, items, theirs_shots = [], {}, set()     # requests to send; shot -> stills to check again
        for sid in active:
            ls = lines_by.get(sid) or []
            s = byid.get(sid) or {}
            g = next((x for x in ls if x["mode"] == "grace"), None)
            if g:
                mark(sid, state="grace", reason=g["text"], round=used.get(sid, 0))
                continue
            if not ls:
                mark(sid, state="grace", reason="the stills check gave no fix line Studio can read; fix it in ChatGPT", round=used.get(sid, 0))
                continue
            if used.get(sid, 0) >= R:
                continue
            files = [f for f in _stills(d, p, media, sid) if os.path.basename(f) not in rej]
            fixing_start = any(x["which"] == "start" for x in ls) and lgc.chain_from(s, shots) is None
            for x in ls:
                if x["which"] == "start" and lgc.chain_from(s, shots) is not None:
                    continue                 # a chained shot never gets a start still
                if x["which"] == "end" and fixing_start:
                    # Dec 10: the end the check judged (its fix line names it); file dates tie when stills arrive together
                    named = next((os.path.join(d, a) for a in x["attach"] if os.path.isfile(os.path.join(d, a))
                                  and os.path.basename(a).startswith(sid) and _which(a) == "end"), None)
                    old_end = [named] if named else sorted((f for f in files if _which(f) == "end"), key=lambda f: (os.path.getmtime(f), f))[-1:]
                    items.setdefault(sid, []).extend(old_end)
                    say(f"{sid} end waits for the fixed start; it is checked again beside it")
                    continue
                theirs = [f for f in files if _which(f) == x["which"] and f not in mine and lgc.newer_than_check(vrec.get(sid), f)]
                if theirs:                   # Grace's own newer still wins: it is checked again, not auto-fixed
                    items.setdefault(sid, []).extend(theirs)
                    theirs_shots.add(sid)
                    say(f"{sid} {x['which']}: your newer still {os.path.basename(theirs[-1])} is checked again instead")
                    continue
                if any(os.path.getmtime(f) > check_t.get(sid, t_check) for f in _inbox(media, sid, x["which"])):
                    mark(sid, state="grace", round=used.get(sid, 0),
                         reason="your own still is in the inbox: file it (ChatGPT tab, File them) and run the stills check")
                    continue
                if x["verdict"] == "REDO" and x["which"] == "end" and not s.get("keeper_still") and not lgc.end_from(s, shots):
                    mark(sid, state="grace", reason="a new end still is made from the approved start: approve the start first", round=used.get(sid, 0))
                    continue
                if x["verdict"] == "FIX":
                    src = next((a for a in x["attach"] if os.path.isfile(os.path.join(d, a)) and os.path.basename(a).startswith(sid)
                                and _which(a) == x["which"]), None)
                    if not src:
                        cand = sorted((f for f in files if _which(f) == x["which"]), key=lambda f: (os.path.getmtime(f), f))
                        src = os.path.relpath(cand[-1], d) if cand else None
                    if not src:
                        mark(sid, state="grace", reason=f"no {x['which']} still on disk to edit", round=used.get(sid, 0))
                        continue
                    refs = [a for a in x["attach"] if a != src and os.path.isfile(os.path.join(d, a))]
                    todo.append((x, src, refs))
                else:
                    todo.append((x, None, []))
        sent, made_shots = set(), set()
        for x, src, refs in todo:
            sid = x["shot"]
            rnd = used.get(sid, 0) + 1
            paused = guard(pid, spent, limit, each)
            if paused:
                break
            mark(sid, state="running", round=rnd, reason="")
            st["run"]["msg"] = f"Auto-fix round {rnd} of {R}: {sid} {x['which']} ({x['verdict']}) to {c['label']}, ${spent:.2f} so far"
            save_state(d, st)
            say(st["run"]["msg"])
            made, out = send(pid, d, x, model, src, refs)
            sent.add((sid, x["which"]))
            sent_total += 1
            if made:
                spent = round(spent + each, 4)
                mine.update(made)
                made_shots.add(sid)
                items.setdefault(sid, []).extend(made)
            else:
                say(f"{sid} {x['which']}: {c['label']} made nothing: {out.splitlines()[-1] if out else 'no output'}")
            _job(d, x, model, made, each, rnd, out)
            st["run"]["spent"] = spent
            save_state(d, st)
        for sid in {k for k, _ in sent}:
            used[sid] = used.get(sid, 0) + 1
        if paused:
            for x, _, _ in todo:
                if (x["shot"], x["which"]) not in sent:
                    mark(x["shot"], state="paused", reason=paused, round=used.get(x["shot"], 0), spent=spent)
            say(paused)
        items = {sid: fs for sid, fs in items.items() if sid in made_shots or sid in theirs_shots}
        if not items:
            break
        its = [{"shot": sid, "stills": sorted(set(fs), key=os.path.basename), "end": any(_which(f) == "end" for f in fs)}
               for sid, fs in sorted(items.items())]
        say(f"Claude checks the new stills again: {', '.join(i['shot'] for i in its)}")
        ok, msg, path = recheck(pid, its)
        if not ok or not path:
            if limit_retry.is_limit(msg):
                return limit_pause(its, msg)
            st["run"].update(state="failed", msg="The check of the new stills did not finish: " + msg, finished=now(), spent=spent)
            save_state(d, st)
            return False, st["run"]["msg"], spent
        cur = path
        shots_in, t_check = take(cur)
        for sid in shots_in:
            if verdict_by.get(sid) == "KEEP":
                mark(sid, state="fixed", round=used.get(sid, 0), reason="")
        active = sorted(set(s_ for s_ in active if s_ not in shots_in and verdict_by.get(s_) in ("FIX", "REDO")
                            and (st["shots"].get(s_) or {}).get("state") == "paused")
                        | set(s_ for s_ in shots_in if verdict_by.get(s_) in ("FIX", "REDO")))
        if paused:
            break
    stuck = sorted(set(stopped) & shots_in)
    for sid in active:
        e = st["shots"].get(sid) or {}
        if e.get("state") in ("grace", "paused", "fixed"):
            continue
        ls = lines_by.get(sid) or []
        why = next((x["text"] for x in ls if x["verdict"] == "REDO"), None) or next((x["text"] for x in ls), "the stills check still says " + verdict_by.get(sid, "FIX"))
        if used.get(sid, 0) >= R:
            mark(sid, state="stuck", round=used[sid], reason=why)
            stuck.append(sid)
        elif paused:
            mark(sid, state="paused", reason=paused, round=used.get(sid, 0), spent=spent)
        else:
            mark(sid, state="grace", reason="auto-fix could not send it: " + why, round=used.get(sid, 0))
    grace = sorted(k for k, v in st["shots"].items() if v.get("state") == "grace")
    fixed = sorted(k for k, v in st["shots"].items() if v.get("state") == "fixed")
    parts = [f"{sent_total} still{'s' if sent_total != 1 else ''} sent, ${spent:.2f}"]
    if fixed:
        parts.append("fixed: " + lgc._ids(fixed))
    if stuck:
        parts.append(f"stuck after {R} tries: " + lgc._ids(stuck))
    if grace:
        parts.append("for you: " + lgc._ids(grace))
    msg = ("Auto-fix " + ("paused" if paused else "done") + ": " + "; ".join(parts) + ". Nothing was approved.") + ((" " + paused) if paused else "")
    st["run"].update(state="paused" if paused else "done", spent=spent, msg=msg, finished=now(), check=os.path.relpath(cur, d))
    save_state(d, st)
    return True, msg, spent


def paused_info(d):
    """The paused run, for the stills-check window's "approve more?" line, or None."""
    st = load_state(d)
    r = st.get("run") or {}
    if r.get("state") != "paused":
        return None
    return {"spent": r.get("spent", 0.0), "msg": r.get("msg", ""), "check": r.get("check"), "limit": bool(r.get("limit")),
            "max": r.get("max")}
