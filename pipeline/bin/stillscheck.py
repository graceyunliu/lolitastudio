#!/usr/bin/env python3
"""Stills check run by Studio (Grace, 2026-11-28): Claude compares each still that no current check covers with the
shot's blocking, spec, neighbours and the characters' signatures, and gives KEEP, FIX or REDO per still.

    python3 bin/stillscheck.py <project>              what is due (no Claude call)
    python3 bin/stillscheck.py <project> --brief      print the brief Claude would get (no Claude call)
    python3 bin/stillscheck.py <project> --run        run it (Claude on Grace's plan)
    python3 bin/stillscheck.py <project> --run --autofix   run it, then auto-fix FIX and REDO stills on Atlas (Studio's
                                                      Run button does this; up to $1.00 a run, bin/autofix.py)

How it runs, the same way the Room runs seats (bin/room.py): `claude -p` with ANTHROPIC_API_KEY and the provider keys
stripped from the environment (Grace's subscription, never the API), --settings team/claude-settings.json (the deny
rules keep .env, secrets and _to_delete out), tools Read, Grep and Glob only, so Claude can read the stills, masters,
layout guides and maps but write nothing. Its final reply is the check file; Studio checks the table parses and writes
it as structure/stills-check-<date>.md (a new name when that file exists, so a check is never overwritten). Studio also
writes zoomed crops of the approved character masters under media/qc/stills-check-crops/<date>/ for Claude to read.
Nothing is approved, changed, moved or deleted. The method is team/stills-check-method.md.
"""
import datetime, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lgc  # noqa: E402

IMG = (".png", ".jpg", ".jpeg", ".webp")
ROW = re.compile(r"^\|\s*([A-Z]+\d+(?:-\d+)?[a-z]?)\s*\|\s*([^|]*?)\s*\|.*\|\s*\**\s*(KEEP|FIX|REDO)\s*\**\s*\|$")
RANK = {"KEEP": 0, "FIX": 1, "REDO": 2}
METHOD = os.path.join(lgc.ROOT, "team", "stills-check-method.md")


def _rejected(d):
    import csv
    f = os.path.join(d, "takes.csv")
    if not os.path.exists(f):
        return set()
    try:
        return {os.path.basename(r.get("file") or "") for r in csv.DictReader(open(f, encoding="utf-8"))
                if (r.get("keeper") or "").strip().lower() == "no"}
    except Exception:
        return set()


def due(pid):
    """Shots whose live stills no current stills check covers: in production (not hidden), not text to video, start not
    approved, with at least one still that is not rejected; a chained shot only for an end still made from another shot's end still. -> (ctx, [{shot, stills: [path], end: bool}])"""
    d, p, shots, edit, takes, media = lgc.load(pid)
    pr = p.get("project") or {}
    ctx = dict(d=d, p=p, shots=shots, media=media)
    if pr.get("allow_text_to_video"):
        return ctx, []
    rej = _rejected(d)
    sdirs = [p.get("_stills_v"), os.path.join(media, "stills")]
    V = lgc.stills_verdicts(d, shots, sdirs)
    exact = image_checks(d)
    out = []
    for s in shots:
        if s.get("status") == "cut":
            continue
        if lgc.chain_from(s, shots) is not None:
            # a chained shot gets no start still; only an end still made from another shot's end still is checked
            files = lgc._shot_files(sdirs, s["id"], lgc.IMGX)
            st, ends = lgc.chain_end_state(s, shots, files, V.get(s["id"]), rej)
            unchecked = [f for f in ends if f != s.get("end_frame_file")
                         and os.path.basename(f) != os.path.basename(s.get("end_frame_file") or "")
                         and image_verdict(exact, s["id"], f) is None]
            if st != "done" and unchecked:
                out.append({"shot": s["id"], "stills": sorted(set(unchecked), key=os.path.basename), "end": True})
            continue
        need_end = lgc.end_needed(s)
        files = [f for f in lgc._shot_files(sdirs, s["id"], lgc.IMGX) if os.path.basename(f) not in rej]
        if not need_end:
            files = [f for f in files if not re.search(r"_end[_.\-]", os.path.basename(f), re.I)]
        files = sorted(set(files), key=lambda f: (bool(re.search(r"_end[_.\-]", os.path.basename(f), re.I)), os.path.basename(f)))
        files = lgc.after_refs(p, d, s, files)        # not the stills made before the people's references (Dec 7)
        approved = {os.path.basename(s.get(field) or "") for field in ("keeper_still", "end_frame_file")}
        files = [f for f in files if os.path.basename(f) not in approved and image_verdict(exact, s["id"], f) is None]
        if files:
            out.append({"shot": s["id"], "stills": files, "end": need_end})
    return ctx, out


def minutes(items):
    """A rough wall-clock guess for the Run window: about a minute a still plus two for reading the plan."""
    n = sum(len(i["stills"]) for i in items)
    return max(3, int(round(2 + n * 1.0)))


def crops(d, p, out_dir):
    """Zoomed crops of the approved character masters (a sheet split in overlapping tiles, each about 1400 px wide),
    so faces, hair ornaments and costume marks are big enough to read. -> [(master id, crop path)]"""
    try:
        from PIL import Image
    except ImportError:
        return []
    res = []
    for m in p.get("masters") or []:
        if not (isinstance(m, dict) and m.get("approved") is True and m.get("kind") == "character" and m.get("file")):
            continue
        f = m["file"] if os.path.isabs(m["file"]) else os.path.join(d, m["file"])
        if not os.path.isfile(f):
            continue
        try:
            im = Image.open(f).convert("RGB")
        except Exception:
            continue
        W, H = im.size
        cols = 3 if W >= H else 1
        rows = 2 if H >= W else 1
        tw, th = W / cols, H / rows
        for r in range(rows):
            for c in range(cols):
                box = (int(max(0, c * tw - tw * 0.15)), int(max(0, r * th - th * 0.15)),
                       int(min(W, (c + 1) * tw + tw * 0.15)), int(min(H, (r + 1) * th + th * 0.15)))
                tile = im.crop(box)
                k = 1400 / max(1, tile.size[0])
                if k > 1:
                    tile = tile.resize((int(tile.size[0] * k), int(tile.size[1] * k)), Image.LANCZOS)
                os.makedirs(out_dir, exist_ok=True)
                cp = os.path.join(out_dir, f"{m['id']}-r{r + 1}c{c + 1}.jpg")
                tile.save(cp, quality=90)
                res.append((str(m["id"]), cp))
    return res


def target(d, day):
    """structure/stills-check-<day>.md, or -2, -3 ... when that name is taken: a check is never overwritten."""
    base = os.path.join(d, "structure", f"stills-check-{day}")
    path, n = base + ".md", 2
    while os.path.exists(path):
        path = f"{base}-{n}.md"
        n += 1
    return path


def rel(d, f):
    try:
        r = os.path.relpath(f, d)
        return r if not r.startswith("..") else f
    except ValueError:
        return f


def scene_looks(d, p, shots, shot):
    """{person: [(shot id, approved still path)]} for the people in this shot, from the other shots of the same scene
    whose start still is approved. Dec 7, 罗真与杨也: S09 passed with a low bun because the check compared it with the bible
    and the next shot only, while S07, S08 and S11 (same scene, approved) had it on top of her head."""
    def people(x):
        out = []
        for k in ("blocking", "emotion"):
            if isinstance(x.get(k), dict):
                out += [w for w in x[k] if w not in out]
        return out
    mine, scene = people(shot), shot.get("scene")
    sd = p.get("_stills_v") or os.path.join(p.get("_media") or os.path.join(d, "media"), "stills")
    res = {}
    for x in shots:
        if x is shot or x.get("id") == shot.get("id") or x.get("scene") != scene or not x.get("keeper_still") or x.get("status") == "cut":
            continue
        f = x["keeper_still"] if os.path.isabs(str(x["keeper_still"])) else os.path.join(sd, x["keeper_still"])
        if not os.path.exists(f):
            f = os.path.join(d, "media", "stills", os.path.basename(str(x["keeper_still"])))
        for w in people(x):
            if w in mine and os.path.exists(f):
                res.setdefault(w, []).append((x["id"], f))
    return res


def room_references(ctx, items):
    import images

    by_shot = {s["id"]: s for s in ctx["shots"]}
    masters = {}
    for item in items:
        shot = by_shot[item["shot"]]
        master = images.room_reference(ctx["d"], ctx["p"], ctx["media"], shot, ctx["shots"], "start")
        if master:
            masters[shot["id"]] = master[0]
    return masters


def prop_evidence(ctx, items):
    """Expected (image, prop) comparisons from the same references generation uses."""
    import images
    import prop_refs

    by_id = {s["id"]: s for s in ctx["shots"]}
    expected = {}
    for item in items:
        shot = by_id[item["shot"]]
        ids = prop_refs.links_for(prop_refs.scene_for(ctx["d"], shot), shot)
        if not ids:
            continue
        refs = images.still_references(ctx["d"], ctx["p"], ctx["media"], shot, ctx["shots"], "start", props_only=True)
        for prop, (reference, _) in zip(ids, refs):
            for file in item["stills"]:
                expected[os.path.basename(file), prop] = reference
    return expected


def brief(ctx, items, day, out_path, crop_list, masters=None):
    """The run's brief: which shots and stills, the files to read, and the output name. The method comes first."""
    d, p, shots, media = ctx["d"], ctx["p"], ctx["shots"], ctx["media"]
    pr = p.get("project") or {}
    ids = [s["id"] for s in shots if s.get("status") != "cut"]
    try:
        import images as I
    except Exception:
        I = None
    qc = os.path.join(p.get("_vroot") or media, "qc", "blocking")
    L = [f"# Brief for this run ({day})", "",
         f"Project: {pr.get('title') or pr.get('id')} (`{pr.get('id')}`), folder `{d}` (your working folder).",
         f"Shape: {p.get('_aspect') or '9:16'}. Output file Studio will save your reply as: `{rel(d, out_path)}`.",
         "Plan files: `shots.yaml`, `scenes.yaml` (sun, cameras, marks), `project.yaml` (masters)"
         + (", `bibles/signatures.md`" if os.path.exists(os.path.join(d, "bibles", "signatures.md")) else " (no bibles/signatures.md in this project: use the masters alone)")
         + (", `bibles/characters.yaml` (each character's look per scene; `never:` lists what a scene rules out)" if os.path.exists(os.path.join(d, "bibles", "characters.yaml")) else "")
         + ".", "", "## Masters (approved)", ""]
    for m in p.get("masters") or []:
        if isinstance(m, dict) and m.get("approved") is True and m.get("file"):
            L.append(f"- {m.get('id')} ({m.get('kind')}): `{m['file']}`")
    if crop_list:
        L += ["", "Zoomed crops of the character masters (read these for faces, hair and costume marks):", ""]
        L += [f"- {mid}: `{rel(d, cp)}`" for mid, cp in crop_list]
    L += ["", f"## Shots to check ({len(items)})", ""]
    for it in items:
        s = next(x for x in shots if x["id"] == it["shot"])
        i = ids.index(s["id"]) if s["id"] in ids else -1
        nb = [x for x in (ids[i - 1] if i > 0 else None, ids[i + 1] if 0 <= i < len(ids) - 1 else None) if x]
        line = ""
        if I:
            try:
                line, _ = I.layout_for(d, s)
            except Exception:
                line = ""
        L += [f"### {s['id']}", "", "Stills to judge:"]
        L += [f"- `{rel(d, f)}`" for f in it["stills"]]
        guides = [g for g in (os.path.join(qc, f"{s['id']}_view.png"), os.path.join(qc, f"{s['id']}_map.png")) if os.path.exists(g)]
        L += ["Layout guide and map: " + (", ".join(f"`{rel(d, g)}`" for g in guides) if guides else "none on disk (judge from scenes.yaml and the spec)")]
        if line:
            L.append(f"Layout line: {line}")
        L.append("End still in the plan: " + ("yes" if it["end"] else "no (start only)"))
        if nb:
            L.append("Neighbours: " + ", ".join(nb))
        try:
            import geography as geo
            import blocking as _Bk
            scn = _Bk.load_scenes(d).get(s.get("scene"))
            if scn and s.get("room") and geo.plan(scn)[0]:
                L.append("Room: " + geo.room_line(scn, s["room"]).replace("Room: ", "", 1))
        except Exception:
            pass
        if master := (masters or {}).get(s["id"]):
            L.append(f"Approved master for this room: `{rel(d, master)}`. Read it before deciding whether the room matches.")
        try:
            import geography as geo
            sref = geo.setup_reference(s, shots)
            if sref:
                sdir = p.get("_stills_v") or os.path.join(media, "stills")
                rf = sref["keeper_still"] if os.path.isabs(str(sref["keeper_still"])) else os.path.join(sdir, sref["keeper_still"])
                if os.path.exists(rf):
                    L.append(f"Same camera setup ({s.get('camera_setup')}), approved still of {sref['id']}: `{rel(d, rf)}`. Camera position, "
                             "distance between the people, room and furniture must match it; a different distance or layout is REDO with a reason starting `SETUP:`.")
        except Exception:
            pass
        same = scene_looks(d, p, shots, s)
        if same:
            L.append("Same scene, approved stills of the same people (hair, costume and makeup must match these):")
            L += [f"- {who}: " + ", ".join(f"{sid} `{rel(d, f)}`" for sid, f in rows) for who, rows in same.items()]
        L.append("")
    L += ["Room match: where a shot lists a room and a set master, open the master and the still side by side. The walls, ceiling, "
          "windows, floor, light and signature features must be the same room. A different room is REDO and the reason "
          "starts with `ROOM:` and names what differs (for example `ROOM: classical hall with arches and skylight, master is a "
          "minimal gallery with a glass wall`). Never KEEP a still in the wrong room.", "",
          "Read every still listed, and each shot's guide and map, before you write its row. Then send the whole check file "
          "as your final reply, in the method's format.", "",
          "Look consistency within a scene: a person's hair, costume and makeup must match their approved stills in the same "
          "scene (listed per shot above). If those approved stills disagree with the bible or the masters (for example the "
          "bible says a low bun and the approved stills show it on top of her head), do not pick a side: give REDO marked "
          "`needs Grace` and name both versions, so Grace decides once for the whole scene."]
    return "\n".join(L)


def tidy(text, items):
    """The check file from Claude's reply: fences and chatter around it dropped, rows for shots outside the run left
    out, and each shot's worst verdict put last (Studio reads the last row of a shot as its verdict).
    -> (markdown, {shot: verdict}) or (None, why)"""
    t = (text or "").strip()
    m = re.match(r"^```(?:markdown|md)?\s*\n(.*?)\n```\s*$", t, re.S)
    if m:
        t = m.group(1).strip()
    i = t.find("# Stills check")
    if i > 0:
        t = t[i:]
        t = re.sub(r"\n```\s*$", "", t).rstrip()
    want = {x["shot"] for x in items}
    lines = t.splitlines()
    rows = [(n, ROW.match(l.strip())) for n, l in enumerate(lines)]
    rows = [(n, mm) for n, mm in rows if mm]
    if not rows:
        return None, "the reply has no verdict table Studio can read"
    keep = [(n, mm) for n, mm in rows if mm.group(1) in want]
    got = {}
    for _, mm in keep:
        got.setdefault(mm.group(1), []).append(mm.group(3))
    missing = sorted(want - set(got))
    order = sorted(keep, key=lambda x: x[0])
    by_shot = {}
    for n, mm in order:
        by_shot.setdefault(mm.group(1), []).append((RANK[mm.group(3)], n, lines[n]))
    first = rows[0][0]
    last = rows[-1][0]
    table = []
    seen = []
    for n, mm in order:
        if mm.group(1) not in seen:
            seen.append(mm.group(1))
    for sid in seen:
        rs = by_shot[sid]
        worst = max(rs, key=lambda r: (r[0], r[1]))
        table += [r[2] for r in rs if r is not worst] + [worst[2]]
    out = lines[:first] + table + lines[last + 1:]
    md = "\n".join(out).replace(chr(0x2014), ", ").rstrip() + "\n"
    if missing:
        md += "\n## Not checked in this run\n\n" + "\n".join(f"- {sid}: no row in Claude's reply" for sid in missing) + "\n"
    verdicts = {sid: max(v, key=lambda x: RANK[x]) for sid, v in got.items()}
    return md, verdicts


def claude_args(timeout_turns=120, *, verify_reads=False):
    """The same switches the Room uses for a seat, minus the JSON schema: read-only tools, Grace's plan, deny rules."""
    import room
    st = room.settings()
    return room.claude_command((st.get("models") or {}).get("stills_check") or "opus",
                               output="stream-json" if verify_reads else "json", verbose=verify_reads,
                               max_turns=int(timeout_turns), dirs=room.read_dirs())


def image_manifest(items):
    """Capture the exact input before sending it to a reviewer."""
    man = {}
    for i in items or []:
        for f in i.get("stills") or []:
            try:
                man[os.path.basename(f)] = {"sha1": lgc._sha1(f), "size": os.path.getsize(f), "shot": i.get("shot")}
            except OSError:
                pass
    return man


def write_manifest(out_path, items, *, snapshot=None, report="", expected_props=None):
    """Pair the review with the original image digest and its explicitly named verdict."""
    import json
    from studio_files import write_text

    man = image_manifest(items) if snapshot is None else snapshot
    for line in report.splitlines():
        row = ROW.match(line.strip())
        if not row:
            continue
        shot, cell, verdict = row.groups()
        names = [name for name, entry in man.items() if entry["shot"] == shot and
                 re.search(r"(?<![\w.-])" + re.escape(name) + r"(?![\w.-])", cell)]
        if len(names) == 1:
            entry = man[names[0]]
            entry["verdict"] = max(verdict, entry.get("verdict", "KEEP"), key=RANK.__getitem__)
    if expected_props:
        import prop_checks
        prop_checks.still_findings(report, expected_props, man)
    mp = out_path[:-3] + ".stills.json" if out_path.endswith(".md") else out_path + ".stills.json"
    write_text(mp, json.dumps(man, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    return mp


def image_checks(directory):
    """Newest exact-image result for each shot and filename."""
    import json
    from pathlib import Path

    checks = {}
    folder = Path(directory) / "structure"
    for path in sorted(folder.glob("stills-check*.md"), key=lambda path: lgc._check_order(path.name)):
        try:
            manifest = json.loads(path.with_suffix(".stills.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(manifest, dict):
            for name, entry in manifest.items():
                if isinstance(entry, dict) and isinstance(entry.get("shot"), str):
                    checks[entry["shot"], name] = entry
    return checks


def image_verdict(checks, shot, path):
    entry = checks.get((shot, os.path.basename(path)), {})
    if entry.get("verdict") not in RANK:
        return None
    try:
        return entry["verdict"] if entry.get("sha1") == lgc._sha1(path) else None
    except OSError:
        return None


def run(pid, log=None, holder=None, items=None):
    """One stills check for every shot that is due, or for exactly `items` ([{shot, stills, end}], auto-fix's check of
    the stills it just made). -> (ok, message, path or None)"""
    import room
    say = log or (lambda m: None)
    ctx, due_items = due(pid)
    if items is None:
        items = due_items
    if not items:
        return True, "Nothing to check: every still is covered by a current stills check.", None
    if not os.path.exists(METHOD):
        return False, "team/stills-check-method.md is missing, so Studio has no method to send.", None
    claude, how = room.find_claude()
    if not claude:
        return False, f"Claude Code was not found ({how}). Install it, or set claude_path in team/settings.yaml.", None
    stt = room.setup_status()
    if not stt.get("ok"):
        return False, "Claude is not ready on your plan: " + str(stt.get("msg") or stt.get("why") or "see the Room's setup check"), None
    d, p = ctx["d"], ctx["p"]
    try:
        masters = room_references(ctx, items)
        expected_props = prop_evidence(ctx, items)
    except (OSError, ValueError) as error:
        return False, f"Reference check could not run: {error}", None
    day = datetime.date.today().isoformat()
    out_path = target(d, day)
    say(f"Cutting zoomed crops of the masters for {len(items)} shot(s)")
    cl = crops(d, p, os.path.join(p.get("_vroot") or ctx["media"], "qc", "stills-check-crops", day))
    text = open(METHOD, encoding="utf-8").read().rstrip() + "\n\n" + brief(ctx, items, day, out_path, cl, masters)
    say(f"Claude is checking {', '.join(i['shot'] for i in items)}")
    snapshot = image_manifest(items)
    text += "\n\nReturn a separate verdict row for every input still. Use its exact filename in the Still column."
    if expected_props:
        text += ("\n\n## Recurring props to inspect\n"
                 "Open the approved reference and the exact still for each entry below. Is this the same object? "
                 "Return one line per pair, outside code fences: | PROP | exact still filename | prop id | SAME, DIFFERENT or NOT VISIBLE | detail |. "
                 "Use exactly one status. If different, say what differs in shape, material, colour or size relative to the room. "
                 "A required prop that differs or is not visible must have a FIX or REDO verdict for that still.\n")
        text += "\n".join(f"- {file} · {prop} · `{rel(d, reference)}`"
                          for (file, prop), reference in expected_props.items())
    t0 = time.time()
    n = sum(len(i["stills"]) for i in items)
    r = room.Proc(claude_args(max(60, 12 * n + 20), verify_reads=bool(masters or expected_props)), text, d, max(900, 240 * n), holder).run()
    obj = room.parse_json_out(r.get("out"))
    res = str((obj or {}).get("result") or "")
    if r.get("cancelled"):
        return False, "Stopped. No check file was written.", None
    if r.get("timed_out"):
        return False, "Claude took too long; no check file was written. Try again, or check fewer shots.", None
    if r.get("rc") != 0 or not obj or obj.get("is_error"):
        err = (res or r.get("err") or r.get("out") or f"exit {r.get('rc')}").strip()[-400:]
        if room.limit_hit(err):
            import limit_retry
            when = limit_retry.reset_phrase(err)
            return False, (f"Your Claude plan's usage limit was reached ({when}); " if when else "Your Claude plan's usage limit was reached; ") \
                + "no check file was written, so these stills stay marked to check. Run the stills check again after the reset.", None
        return False, "Claude did not finish; no check file was written. " + err, None
    if masters or expected_props:
        prop_images = {name for name, _ in expected_props}
        required = list(dict.fromkeys([
            *masters.values(), *expected_props.values(),
            *(path for item in items for path in item["stills"]
              if item["shot"] in masters or os.path.basename(path) in prop_images),
        ]))
        evidence = {"tool_evidence": room.tool_evidence(r["out"])}
        if room.missing_successful_reads(evidence, required, d):
            return False, "The reviewer did not open every required reference and still. No verdict was saved.", None
    md, verdicts = tidy(res, items)
    if md is None:
        return False, f"No check file was written: {verdicts}.", None
    if os.path.exists(out_path):          # another check landed while Claude worked: take the next free name
        out_path = target(d, day)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    try:
        write_manifest(out_path, items, snapshot=snapshot, report=md, expected_props=expected_props)
    except ValueError as error:
        return False, f"Prop check did not pass validation: {error}", None
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(md)
    missing = [os.path.basename(path) for item in items for path in item["stills"]
               if snapshot.get(os.path.basename(path), {}).get("verdict") not in RANK]
    if missing:
        return False, "The stills check did not return an exact verdict for " + ", ".join(missing[:5]) + ".", out_path
    c = {k: list(verdicts.values()).count(k) for k in ("KEEP", "FIX", "REDO")}
    mins = (time.time() - t0) / 60
    return True, (f"Stills check written: {rel(d, out_path)} ({c['KEEP']} KEEP, {c['FIX']} FIX, {c['REDO']} REDO, "
                  f"{len(verdicts)} of {len(items)} shots, {mins:.0f} min). Nothing was approved."), out_path


def run_autofix(pid, log=None, holder=None, cont=False, allowance=None):
    """Run stills check, then auto-fix (bin/autofix.py): FIX and REDO stills to Atlas, checked again, at most 2 rounds,
    at most autofix.max_usd a run. cont: carry on a paused run from its last check file (no new first check).
    -> (ok, message, spent)"""
    import autofix as A
    say = log or (lambda m: None)
    d = lgc.load(pid)[0]
    if cont:
        info = A.paused_info(d)
        if not info or not info.get("check") or not os.path.exists(os.path.join(d, info["check"])):
            return False, "There is no paused auto-fix to carry on.", 0.0
        path, msg = os.path.join(d, info["check"]), ""
    else:
        ok, msg, path = run(pid, log=say, holder=holder)
        if not ok or not path:
            return ok, msg, 0.0
        md = open(path, encoding="utf-8").read()
        if not any(v in ("FIX", "REDO") for _, _, v in A.rows(md)):
            return True, msg, 0.0
    c = A.config(lgc.load(pid)[1])
    if not c.get("enabled", True):
        return True, msg, 0.0
    ok2, msg2, spent = A.run(pid, path, lambda p_, its: run(p_, log=say, holder=holder, items=its), log=say,
                             allowance=allowance, cont=cont)
    return ok2, ((msg + " ") if msg else "") + msg2, spent


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if not a:
        print(__doc__)
        return 2
    pid = a[0]
    ctx, items = due(pid)
    if "--brief" in a:
        day = datetime.date.today().isoformat()
        print(open(METHOD, encoding="utf-8").read().rstrip() + "\n\n" + brief(ctx, items, day, target(ctx["d"], day), []))
        return 0
    if "--run" in a:
        if "--autofix" in a:
            ok, msg, _ = run_autofix(pid, log=print)
        else:
            ok, msg, _ = run(pid, log=print)
        print(msg)
        return 0 if ok else 1
    if not items:
        print("Nothing to check: every still is covered by a current stills check.")
    for i in items:
        print(f"{i['shot']}: " + ", ".join(os.path.basename(f) for f in i["stills"]))
    print(f"about {minutes(items)} minutes on your Claude plan" if items else "")
    return 0


if __name__ == "__main__":
    sys.exit(main())
