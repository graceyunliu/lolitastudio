#!/usr/bin/env python3
"""Studio Room tests with a stand-in claude (tests/fixtures/fake_claude). No real Claude call, no network, no spend.

    python3 tests/test_room.py            (from the pipeline folder)

Everything runs in a throwaway copy of the pipeline code under the system temp folder, with two test projects made
by `lgc.py init`. Nothing in the real pipeline/projects or pipeline/team is read for writing or changed.
"""
import ast, json, os, shutil, signal, socket, subprocess, sys, tempfile, time, urllib.error, urllib.request

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix="roomtest-")
PIPE = os.path.join(TMP, "pipeline")
HOME = os.path.join(TMP, "home")
FAKE = os.path.join(PIPE, "tests", "fixtures", "fake_claude")
LOG = os.path.join(TMP, "fake.log")
PROMPTS = os.path.join(TMP, "prompts")
RESULTS = []


def setup_copy():
    os.makedirs(os.path.join(PIPE, "projects"))
    os.makedirs(HOME)
    for d in ("bin", "rules", "templates", "tests"):
        shutil.copytree(os.path.join(SRC, d), os.path.join(PIPE, d), ignore=shutil.ignore_patterns("__pycache__"))
    os.makedirs(os.path.join(PIPE, "docs"))
    shutil.copy(os.path.join(SRC, "docs", "DECISIONS.md"), os.path.join(PIPE, "docs", "DECISIONS.md"))
    for d in ("library", "kb/craft", "kb/shenmei", "_to_delete/old"):          # lolitagc folders around the pipeline
        os.makedirs(os.path.join(TMP, d))
    open(os.path.join(TMP, "_to_delete", "old", "note.md"), "w").write("old file\n")
    os.makedirs(os.path.join(PIPE, "team"))
    for f in os.listdir(os.path.join(SRC, "team")):               # only the hand-made team files, never runtime logs
        if f in ("roster.yaml", "house-rules.md", "presets.yaml", "settings.yaml", "claude-settings.json"):
            shutil.copy(os.path.join(SRC, "team", f), os.path.join(PIPE, "team", f))
    shutil.copytree(os.path.join(SRC, "team", "cards"), os.path.join(PIPE, "team", "cards"))
    # Nov 28: the real default preset is now Creative director + Producer (Growth, Monetization, R&D on call). These tests
    # exercise the listening/turn machinery with the five-leads set, so they run on a frozen copy of that config.
    for f in ("presets.yaml", "roster.yaml"):
        shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "team-five-leads", f), os.path.join(PIPE, "team", f))
    open(os.path.join(PIPE, ".env"), "w").write("CF_API_TOKEN=fake-not-a-secret\nFAL_KEY=fake\nEIGEN_PASSWORD=fake\nMY_OTHER_KEY=fake\n")
    for pid in ("roomtest", "roomtest2"):
        subprocess.run([sys.executable, "bin/lgc.py", "init", pid, "--title", f"Room test {pid}", "--format", "music_video"],
                       cwd=PIPE, check=True, capture_output=True)
    open(os.path.join(PIPE, "projects", "roomtest", "shots.yaml"), "w").write(
        "shots:\n- {id: S01, time: [0, 3], tier: C, beat: she hears them, framing: CU, subject_action: kneels, status: planned}\n"
        "- {id: S02, time: [3, 6], tier: C, beat: the hunters draw, framing: WS, subject_action: draws the bow, status: planned}\n")
    settings()


def env(**kw):
    e = dict(os.environ)
    e.update({"HOME": HOME, "LGC_CLAUDE": FAKE, "FAKE_CLAUDE_LOG": LOG, "FAKE_PROMPT_DIR": PROMPTS, "PYTHONDONTWRITEBYTECODE": "1",
              "ANTHROPIC_API_KEY": "dummy-key", "CF_ACCOUNT_ID": "should-be-stripped", "MY_OTHER_KEY": "should-be-stripped"})
    for k, v in kw.items():
        if v is None:
            e.pop(k, None)
        else:
            e[k] = v
    return e


def room_cli(*args, **kw):
    r = subprocess.run([sys.executable, "bin/room.py"] + list(args), cwd=PIPE, env=env(**kw), capture_output=True, text=True, timeout=120)
    return r.returncode, r.stdout + r.stderr


def lines(pid):
    f = os.path.join(PIPE, "projects", pid, "room", "room.jsonl")
    return [json.loads(l) for l in open(f, encoding="utf-8")] if os.path.exists(f) else []


def calls():
    return [json.loads(l) for l in open(LOG, encoding="utf-8")] if os.path.exists(LOG) else []


def settings(**kw):
    import yaml
    f = os.path.join(PIPE, "team", "settings.yaml")
    s = yaml.safe_load(open(os.path.join(SRC, "team", "settings.yaml")))
    # The older tests (before the speaker budget of Nov 27) run with the budget off, so all five leads still speak;
    # t_budget and t_brevity set max_speakers themselves. Brevity, the chair rule and the faint line apply to every test.
    s["max_speakers"] = None
    for k, v in kw.items():
        if isinstance(v, dict) and isinstance(s.get(k), dict):
            s[k].update(v)
        else:
            s[k] = v
    yaml.safe_dump(s, open(f, "w"), allow_unicode=True, sort_keys=False)


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"\n      {str(detail)[:1500]}"))


def unpause():
    room_cli("resume")


def last_turn(pid):
    L = lines(pid)
    tid = [r for r in L if (r.get("meta") or {}).get("event") == "turn_start"][-1]["turn"]
    return tid, [r for r in L if r.get("turn") == tid]


def spoke(T):
    """Seats in the order they posted (message or pass), Studio and Grace left out."""
    return [r["speaker"] for r in T if r["kind"] in ("message", "pass") and r["speaker"] not in ("grace", "studio")]


def plan_of(T):
    return next(((r.get("meta") or {}).get("plan") or {} for r in T if (r.get("meta") or {}).get("event") == "turn_end"), {})


LEADS = ["creative_director", "producer", "growth", "monetization", "rnd_lead"]
NAMES = {"creative_director": "Creative director", "producer": "Producer", "growth": "Growth", "monetization": "Monetization", "rnd_lead": "Rnd lead"}


def above(seat):
    p = open(os.path.join(PROMPTS, f"{seat}.txt"), encoding="utf-8").read()
    return p.split("## Replies above yours this turn", 1)[1].split("## Your turn", 1)[0] if "## Replies above yours this turn" in p else None


# ------------------------------------------------------------------ CLI tests
def t_syntax():
    for f in ("bin/room.py", "bin/ui.py", "tests/test_room.py", "tests/fixtures/fake_claude"):
        try:
            ast.parse(open(os.path.join(PIPE, f), encoding="utf-8").read(), feature_version=(3, 9))
            ok = True
        except SyntaxError as e:
            ok = e
        check(f"python 3.9 grammar: {f}", ok is True, ok)


def t_check():
    rc, out = room_cli("check")
    check("check passes with the stand-in and warns about ANTHROPIC_API_KEY", rc == 0 and "READY" in out and "ANTHROPIC_API_KEY is set" in out, out)
    c = [x for x in calls() if x.get("call") == "p"]
    bad = [k for x in calls() for k in x.get("env_names", []) if k.startswith(("ANTHROPIC", "CF_", "FAL_", "EIGEN_", "ATLAS")) or k == "MY_OTHER_KEY"]
    check("API key and provider keys stripped from every claude call", c and not bad, bad)
    check("--bare never used", all("--bare" not in x.get("argv", []) for x in c))
    rc, out = room_cli("check", FAKE_AUTH="api")
    check("check refuses a Console/API login", rc == 1 and "bill an API key" in out, out)
    rc, out = room_cli("check", FAKE_KEYSRC="ANTHROPIC_API_KEY")
    check("check refuses when the smoke call reports an API key source", rc == 1 and "bill an API key" in out, out)
    rc, out = room_cli("check", FAKE_VERSION="2.1.100")
    check("check refuses an old Claude Code", rc == 1 and "too old" in out, out)
    rc, out = room_cli("check", FAKE_AUTH="out")
    check("check says how to sign in", rc == 1 and "claude auth login" in out, out)
    rc, out = room_cli("check", FAKE_AUTH="unknown")
    check("missing `auth status` is a note, not a failure (V1)", rc == 0 and "V1" in out, out)
    rc, out = room_cli("check", FAKE_MODE="leak")
    check("seat test fails if a .env can be read (V3)", rc == 1 and "deny rule" in out, out)
    rc, out = room_cli("check", FAKE_MODE="leak2")
    check("seat test fails if a file in _to_delete can be read (V11)", rc == 1 and "_to_delete" in out, out)
    os.makedirs(os.path.join(HOME, ".claude"), exist_ok=True)
    sf = os.path.join(HOME, ".claude", "settings.json")
    json.dump({"apiKeyHelper": "/usr/local/bin/get-key"}, open(sf, "w"))
    rc, out = room_cli("check")
    check("check refuses apiKeyHelper in ~/.claude/settings.json", rc == 1 and "apiKeyHelper" in out, out)
    json.dump({"env": {"ANTHROPIC_API_KEY": "x"}}, open(sf, "w"))
    rc, out = room_cli("check")
    check("check refuses an API key in the settings env block", rc == 1 and "env block" in out, out)
    os.remove(sf)
    rc, out = room_cli("check", LGC_CLAUDE=os.path.join(TMP, "nope"))
    check("a wrong claude path is reported", rc == 1 and "not a program" in out, out)
    rc, out = room_cli("check")       # leave a good setup.json behind
    check("check passes again", rc == 0, out)
    check("seat test reports _to_delete denied and docs readable", "_to_delete read denied" in out and "docs readable" in out, out)


def t_ask():
    n0 = len(calls())
    rc, out = room_cli("ask", "roomtest", "what's next?")
    L = lines("roomtest")
    seats = [r["speaker"] for r in L if r["kind"] in ("message", "pass") and r["speaker"] != "grace"]
    check("ask: five leads plus the chair, chair last", rc == 0 and sorted(seats[:-1]) == sorted(["creative_director", "producer", "growth", "monetization", "rnd_lead"])
          and seats[-1] == "chief_of_staff", out)
    new = calls()[n0:]
    check("ask: 6 seat calls, no smoke call (a fresh setup.json is reused)", len([c for c in new if c.get("call") == "p"]) == 6, [c.get("seat") for c in new])
    cw = {c["cwd"] for c in new if c.get("call") == "p"}
    check("ask: seats run in the project folder", {os.path.realpath(path) for path in cw} == {os.path.realpath(os.path.join(PIPE, "projects", "roomtest"))}, cw)
    a = next(c["argv"] for c in new if c.get("seat") == "producer")
    need = ["--output-format", "json", "--json-schema", "--model", "sonnet", "--system-prompt-file", "--tools", "Read,Grep,Glob", "--disallowedTools",
            "--permission-mode", "dontAsk", "--permission-prompts", "none", "--strict-mcp-config", "--mcp-config", "--settings", "--max-turns", "8",
            "--no-session-persistence", "--add-dir"]
    check("ask: seat command line has every spec flag", all(x in a for x in need), a)
    check("ask: Bash, Edit, Write and MCP tools disallowed", all(x in a for x in ("Bash", "Edit", "Write", "NotebookEdit", "WebFetch", "WebSearch", "mcp__*")), a)
    p = open(os.path.join(PROMPTS, "creative_director.txt"), encoding="utf-8").read()
    check("pack: status, NEXT, shots, seat card and message", all(x in p for x in ("## Studio status", "NEXT:", "- S01 [0, 3]", "You are 🎬 Creative director", "## Grace's message\nwhat's next?")), p[:600])
    pc = open(os.path.join(PROMPTS, "chief_of_staff.txt"), encoding="utf-8").read()
    check("chair sees this turn's replies", "## Replies above yours this turn" in pc and "Producer here" in pc, pc[-800:])
    ev = [(r.get("meta") or {}).get("event") for r in L if r["kind"] == "system"]
    check("room.jsonl has turn_start and turn_end", ev[0] == "turn_start" and ev[-1] == "turn_end", ev)
    ctxs = os.listdir(os.path.join(PIPE, "projects", "roomtest", "room", "ctx"))
    check("context pack saved once per turn", "t_0001.md" in ctxs, ctxs)
    T = [r for r in L if r.get("turn") == "t_0001"]
    order = spoke(T)
    check("order: no topic, name or owns fit on turn 1, so the rotation starts with the first lead", order[0] == "creative_director" and plan_of(T).get("why") == "rotation", (order, plan_of(T)))
    ok, bad = True, []
    for i, x in enumerate(order[:-1]):
        ab = above(x) or ""
        before = all(f"{NAMES[y]} here" in ab for y in order[:i])
        after = not any(f"{NAMES[y]} here" in ab for y in order[i:-1])
        if not (before and after):
            ok = False
            bad.append((x, ab[:300]))
    check("each later seat gets every bubble already posted this turn, and none after it", ok and "(none yet: you speak first)" in above(order[0]), bad)
    pc = open(os.path.join(PROMPTS, order[2] + ".txt"), encoding="utf-8").read()
    check("a later seat's prompt carries the NEW rule after the replies", "## Your turn\nRead the replies above yours. Before writing, list the points "
          "already made above. If your point is among them, reply PASS. Otherwise start with NEW: and the point that is not above." in pc, pc[-900:])
    p0 = open(os.path.join(PROMPTS, order[0] + ".txt"), encoding="utf-8").read()
    check("the first seat gets the plain turn rule, no NEW line asked", "## Your turn\nRead the replies above yours. If your point is already made, reply PASS." in p0
          and "Before writing, list the points" not in p0, p0[-700:])
    check("the first seat is told it speaks first", "You speak first this turn" in open(os.path.join(PROMPTS, order[0] + ".txt"), encoding="utf-8").read())
    pc_chair = open(os.path.join(PROMPTS, "chief_of_staff.txt"), encoding="utf-8").read()
    check("the chair is told its narrower rule", "You are the chair and speak last" in pc_chair and "Never repeat a question a seat asked" in pc_chair)
    cs = [c for c in new if c.get("call") == "p"]
    check("calls ran one at a time, in speaking order", [c["seat"] for c in cs] == order, ([c["seat"] for c in cs], order))
    # read access (change 2)
    real = os.path.realpath
    want = [real(os.path.join(PIPE, "projects")), real(os.path.join(PIPE, "rules")), real(os.path.join(PIPE, "docs")), real(os.path.join(PIPE, "team")),
            real(os.path.join(TMP, "library")), real(os.path.join(TMP, "kb"))]
    i = a.index("--add-dir")
    dirs = a[i + 1:]
    check("--add-dir lists every project, rules, docs, team, library and kb", dirs == want, dirs)
    check("--add-dir never adds lolitagc itself, the pipeline folder or _to_delete", not any(d in (real(TMP), real(PIPE)) or "_to_delete" in d for d in dirs), dirs)
    cd = next(c["argv"] for c in new if c.get("seat") == "creative_director")
    check("per-seat kb_dirs are not added twice once kb is readable", cd.count(real(os.path.join(TMP, "kb", "shenmei"))) == 0 and real(os.path.join(TMP, "kb")) in cd, cd[cd.index("--add-dir"):])
    sj = json.load(open(os.path.join(PIPE, "team", "claude-settings.json")))
    deny = sj["permissions"]["deny"]
    need = ["Read(**/.env)", "Read(**/.env.*)", "Read(**/_to_delete/**)", "Read(~/.codex/**)", "Read(~/.ssh/**)", "Read(~/.claude/**)",
            "Read(/" + os.path.join(real(TMP), "_to_delete") + "/**)", "Read(/" + os.path.join(real(PIPE), ".env") + ")"]
    check("claude-settings.json denies .env, _to_delete (pattern and absolute), ~/.codex", all(x in deny for x in need), deny)
    check("tools stay read only with the new folders", a[a.index("--tools") + 1] == "Read,Grep,Glob" and "Write" in a and "Edit" in a, a)
    check("pack tells each seat what it can read and that there is no browser",
          "What you can read (read only; you cannot write anything): " + ", ".join(want) in p and "There is no browser in Studio." in p, p[:1200])
    u = [json.loads(l) for l in open(os.path.join(PIPE, "team", "usage.jsonl"))]
    check("usage.jsonl has one line per seat call with tokens", len([x for x in u if x.get("turn") == "t_0001"]) == 6 and all(x.get("usage") for x in u if x.get("turn") == "t_0001"))
    check("usage line printed, no cap shown", "Today: 1 turn, 6 teammate replies" in out and "Cap" not in out, out)
    chair = [r for r in L if r["speaker"] == "chief_of_staff"][-1]
    check("chair wrap is one sentence: the decision for Grace as text, never a list (no meta.questions), the rest under more",
          chair["meta"].get("wrap") and chair["text"] == "Post part 3 tonight or tomorrow?" and not chair["meta"].get("questions")
          and chair["meta"].get("decision") and chair["meta"].get("more") == "Wrap: the room agrees on the NEXT action.", chair)


def t_forced():
    rc, out = room_cli("ask", "roomtest", "Is the axis right in S02?")
    L = [r for r in lines("roomtest") if r.get("turn") == "t_0002"]
    sp = [r["speaker"] for r in L if r["kind"] == "message"]
    check("topic word 'axis' calls the Script supervisor", "script_supervisor" in sp and any("Called for this topic" in r["text"] for r in L), out)
    check("order: the topic-forced seat speaks first", spoke(L)[0] == "script_supervisor" and plan_of(L).get("why") == "topic", spoke(L))
    rc, out = room_cli("ask", "roomtest", "Should we post it with this caption? Budget is fine.")
    L = [r for r in lines("roomtest") if r.get("turn") == "t_0003"]
    sp = {r["speaker"] for r in L if r["kind"] == "message"}
    sk = [r for r in L if "skipped to stay under the turn cap" in r.get("text", "")]
    topic = {"brand", "counsel", "copywriter", "us_voice", "monetization", "finance"}
    check("cap 6 with six topic seats: every topic seat speaks, the four unmatched leads are named as skipped",
          sp - {"chief_of_staff"} == topic and sk and set(sk[0]["meta"]["skipped"]) == {"creative_director", "producer", "growth", "rnd_lead"}
          and "(not named, not on this topic)" in sk[0]["text"], (sp, [r.get("text") for r in sk], out[-800:]))
    check("several topic seats: the strongest, then first-matched, goes first (post before caption and budget)", spoke(L)[0] == "brand", spoke(L))


def t_loop():
    loops = {"creative_director": "Brand", "producer": "Editor (cut)", "growth": "us_voice", "monetization": "Brand", "rnd_lead": "Scientist"}
    rc, out = room_cli("ask", "roomtest", "plan the next steps", FAKE_MODE="loop", FAKE_LOOP=json.dumps(loops))
    tid = [r for r in lines("roomtest") if (r.get("meta") or {}).get("event") == "turn_start"][-1]["turn"]
    L = [r for r in lines("roomtest") if r.get("turn") == tid]
    w2 = [r["speaker"] for r in L if r.get("wave") == 2 and r["kind"] in ("message", "pass")]
    also = [r for r in L if (r.get("meta") or {}).get("event") == "aside"]
    ids = {"Brand": "brand", "Editor (cut)": "editor", "us_voice": "us_voice", "Scientist": "scientist"}
    want = []
    for x in plan_of(L).get("order") or []:
        if ids[loops[x]] not in want:
            want.append(ids[loops[x]])
    nm = {"brand": "Brand", "editor": "Editor", "us_voice": "US voice", "scientist": "Scientist"}
    check("loop-ins: the first two asked for, in speaking order, run after the seats, one at a time", w2 == want[:2], (w2, want, out))
    check("the rest are one-line suggestions in the faint line ('<seat> could help: <reason>')",
          also and all(f"{nm[y]} could help: needs a view." in also[0]["text"] for y in want[2:]) and len(also) == 1, also)
    sp = spoke(L)
    check("loop-ins speak after every wave 1 seat and before the chair", sp[-1] == "chief_of_staff" and sp[-3:-1] == want[:2], sp)
    check("owns fit: 'plan' matches Growth's posting plan, so Growth goes first", sp[0] == "growth" and plan_of(L).get("why") == "owns", (sp, plan_of(L)))
    ab = above(want[1]) or ""
    check("a looped-in seat sees every bubble above it, the first loop-in included", all(f"{NAMES[y]} here" in ab for y in LEADS) and "LOOP IN" in ab, ab[:600])


def t_noschema():
    settings(cli={"json_schema": False})
    rc, out = room_cli("ask", "roomtest", "quick one", FAKE_MODE="noschema")
    settings()
    tid = [r for r in lines("roomtest") if (r.get("meta") or {}).get("event") == "turn_start"][-1]["turn"]
    L = [r for r in lines("roomtest") if r.get("turn") == tid]
    check("plain text fallback: PASS line becomes a pass", any(r["kind"] == "pass" and r["speaker"] == "growth" for r in L), out)
    check("plain text fallback: LOOP IN line is parsed and Brand is called", any(r["speaker"] == "brand" and r.get("wave") == 2 for r in L), out)
    a = [c for c in calls() if c.get("seat") == "producer"][-1]["argv"]
    check("json_schema off removes --json-schema", "--json-schema" not in a, a)


def t_timeout():
    settings(seat_timeout_s=2)
    t0 = time.time()
    rc, out = room_cli("ask", "roomtest", "slow one", FAKE_SEAT_MODES=json.dumps({"growth": "slow"}), FAKE_SLEEP="20")
    settings()
    check("a slow seat times out and the turn goes on", "Growth timed out" in out and "Chief of staff" in out and time.time() - t0 < 20, out)
    tid, L = last_turn("roomtest")
    seq = [("timeout" if (r.get("meta") or {}).get("event") == "timeout" else r["speaker"]) for r in L
           if r["kind"] in ("message", "pass") or (r.get("meta") or {}).get("event") == "timeout"]
    order = plan_of(L).get("order") or []
    nxt = order[order.index("growth") + 1] if "growth" in order and order.index("growth") + 1 < len(order) else "chief_of_staff"
    check("after the time-out the next seat in order still speaks", "timeout" in seq and seq[seq.index("timeout") + 1] == nxt, (seq, order))


def t_order():
    rc, out = room_cli("ask", "roomtest", "Producer, what do you think about this?")
    tid, L = last_turn("roomtest")
    check("order: a seat Grace names goes first", spoke(L)[0] == "producer" and plan_of(L).get("why") == "named", (spoke(L), plan_of(L)))
    rc, out = room_cli("ask", "roomtest", "hello again")
    tid, L = last_turn("roomtest")
    n = int(tid[2:])
    check("order: with nothing to go on, the leads take turns going first", spoke(L)[0] == LEADS[(n - 1) % 5] and plan_of(L).get("why") == "rotation", (tid, spoke(L)))
    check("every listening seat still gets its turn", sorted(spoke(L)[:-1]) == sorted(LEADS) and spoke(L)[-1] == "chief_of_staff", spoke(L))


def t_pass():
    rc, out = room_cli("ask", "roomtest", "one point only", FAKE_MODE="passifmade")
    tid, L = last_turn("roomtest")
    msgs = [r for r in L if r["kind"] == "message" and r["speaker"] != "grace"]
    passes = [r["speaker"] for r in L if r["kind"] == "pass"]
    check("PASS: the first seat makes the point, every later seat passes", len(msgs) == 1 and msgs[0]["speaker"] == spoke(L)[0] and len(passes) == 5, (msgs, passes))
    check("chair with nothing new passes, shown with the others that passed", passes[-1] == "chief_of_staff" and "Chief of staff passed)" in out, out)
    rc, out = room_cli("ask", "roomtest", "when do we post part 3", FAKE_SEAT_MODES=json.dumps({"producer": "ask"}))
    tid, L = last_turn("roomtest")
    ch = [r for r in L if r["speaker"] == "chief_of_staff"][-1]
    check("chair never repeats a question a seat already asked", ch["kind"] == "message" and not (ch.get("meta") or {}).get("questions")
          and (ch.get("meta") or {}).get("dropped_repeats") == 1 and "Wrap:" in ch["text"], ch)
    rc, out = room_cli("ask", "roomtest", "same again", FAKE_SEAT_MODES=json.dumps({"chief_of_staff": "pass"}))
    tid, L = last_turn("roomtest")
    check("chair PASS is a pass line, not a bubble", [r["kind"] for r in L if r["speaker"] == "chief_of_staff"] == ["pass"], [r["kind"] for r in L if r["speaker"] == "chief_of_staff"])


def t_read_dirs():
    settings(read_dirs=["pipeline/projects", "_to_delete/old", "pipeline", "..", "/etc", "pipeline/.git", "kb", "kb"])
    rc, out = room_cli("pack", "roomtest", "hi")
    settings()
    line = next((l for l in out.splitlines() if l.startswith("What you can read")), "")
    real = os.path.realpath
    check("read_dirs refuses _to_delete, the pipeline folder, lolitagc, outside paths and hidden folders",
          line.startswith("What you can read (read only; you cannot write anything): " + real(os.path.join(PIPE, "projects")) + ", " + real(os.path.join(TMP, "kb")) + ". Never"), line)
    check("room.py pack shows the speaking order and the turn section", "speaking order for this message" in out and "## Replies above yours this turn" in out, out[-500:])


def t_limit():
    n0 = len(calls())
    rc, out = room_cli("ask", "roomtest", "go", FAKE_SEAT_MODES=json.dumps({"growth": "limit"}))
    pz = json.load(open(os.path.join(PIPE, "team", "pause.json")))
    check("usage limit pauses the Room and says so", pz.get("on") and "usage limit reached" in out.lower() and "shared with your Claude chats" in out, out)
    rc, out = room_cli("ask", "roomtest", "again")
    n1 = len(calls())
    rc2, out2 = room_cli("ask", "roomtest", "and again")
    check("while paused no seat is called", len(calls()) == n1 and "Try again" in out2, out2)
    unpause()
    rc, out = room_cli("ask", "roomtest", "after resume")
    check("Try again (resume) lets the next turn run", "Chief of staff" in out, out)


def t_cap():
    settings(daily_calls_cap=3)
    n0 = len(calls())
    rc, out = room_cli("ask", "roomtest", "capped?")
    check("cap 3: the turn is refused with a chair line and no call", "Daily cap reached (3 calls)" in out and len(calls()) == n0, out)
    settings()
    rc, out = room_cli("ask", "roomtest", "no cap")
    check("cap null (Q3): no refusal", "Daily cap reached" not in out and "Chief of staff" in out, out)


def t_pack_cli():
    rc, out = room_cli("pack", "roomtest", "hello")
    check("room.py pack prints a pack and makes no call", rc == 0 and "## Your seat" in out and "no Claude call" in out, out[-300:])
    rc, out = room_cli("ask", "general", "hi")
    check("General room is refused until Phase 4", rc == 2 and "Phase 4" in out, out)


def py_room(code):
    """Run a snippet with bin/room.py imported as `room` in the test copy; the snippet prints JSON."""
    r = subprocess.run([sys.executable, "-c", "import sys, json; sys.path.insert(0, 'bin'); import room\n" + code], cwd=PIPE, env=env(),
                       capture_output=True, text=True, timeout=60)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return {"error": r.stdout + r.stderr}


def room_yaml(pid):
    import yaml
    f = os.path.join(PIPE, "projects", pid, "room", "room.yaml")
    return (yaml.safe_load(open(f, encoding="utf-8")) or {}) if os.path.exists(f) else {}


def prompt_of(seat):
    f = os.path.join(PROMPTS, f"{seat}.txt")
    return open(f, encoding="utf-8").read() if os.path.exists(f) else ""


def t_named():
    shutil.rmtree(PROMPTS, ignore_errors=True)
    rc, out = room_cli("ask", "roomtest", "Editor, is the cut too long?")
    tid, L = last_turn("roomtest")
    sp, pl = spoke(L), plan_of(L)
    check("named on-call seat is called and speaks first (Editor, on call)", sp and sp[0] == "editor" and pl.get("why") == "named"
          and any(r.get("text", "").startswith("Called because Grace named them") and "Editor" in r["text"] for r in L), (sp, pl, out[-800:]))
    strict = "Grace addressed Editor. Reply only if you strongly disagree or they missed something essential in your area; otherwise PASS."
    others = [x for x in sp if x not in ("editor", "chief_of_staff")]
    check("every other seat gets the strict note", others and all(strict in prompt_of(x) for x in others) and strict not in prompt_of("editor"),
          [(x, strict in prompt_of(x)) for x in others])
    check("a plain address calls the seat for this turn only (not in called_in)", "editor" not in (room_yaml("roomtest").get("called_in") or []), room_yaml("roomtest"))
    rc, out = room_cli("ask", "roomtest", "Growth, when do we post?")
    tid, L = last_turn("roomtest")
    sp, pl = spoke(L), plan_of(L)
    check("named seat outranks topic words: Growth first, Brand ('post') later", sp and sp[0] == "growth" and "brand" in sp[1:]
          and pl.get("named") == ["growth"], (sp, pl))
    check("the topic seat gets the strict note", "Grace addressed Growth. Reply only if you strongly disagree" in prompt_of("brand"), prompt_of("brand")[-600:])
    rc, out = room_cli("ask", "roomtest", "剪辑，这一段节奏是不是太慢？")
    tid, L = last_turn("roomtest")
    check("Chinese alias: 剪辑 calls the Editor first", spoke(L) and spoke(L)[0] == "editor" and plan_of(L).get("named") == ["editor"], (spoke(L), plan_of(L)))
    rc, out = room_cli("ask", "roomtest", "bring in brand, is this safe to put out?")
    tid, L = last_turn("roomtest")
    check("'bring in brand' calls Brand first and keeps it in room.yaml called_in", spoke(L) and spoke(L)[0] == "brand"
          and (room_yaml("roomtest").get("called_in") or []) == ["brand"] and any("stays in this room until removed" in r.get("text", "") for r in L),
          (spoke(L), room_yaml("roomtest"), out[-600:]))
    rc, out = room_cli("ask", "roomtest", "hello again")
    tid, L = last_turn("roomtest")
    check("a brought-in seat keeps listening next turn (and is not cut by the cap)", "brand" in spoke(L) and not plan_of(L).get("named"), (spoke(L), plan_of(L)))
    rc, out = room_cli("remove", "roomtest", "brand")
    check("room.py remove takes it out again", "removed" in out and not room_yaml("roomtest").get("called_in"), (out, room_yaml("roomtest")))
    shutil.rmtree(PROMPTS, ignore_errors=True)
    rc, out = room_cli("ask", "roomtest", "I like the growth of the tree in S02, keep it.")
    tid, L = last_turn("roomtest")
    pl = plan_of(L)
    check("no false match on a mid-sentence common word ('growth of the tree')", not pl.get("named") and pl.get("why") != "named"
          and not any("Grace addressed" in prompt_of(x) for x in spoke(L)), (pl, spoke(L)))
    cases = {"Growth, when do we post?": ["growth"], "hey Growth, quick one": ["growth"], "Producer and Editor: thoughts?": ["producer", "editor"],
             "@lead_engineer is this a bug?": ["lead_engineer"], "Can we bring in the editor and the copywriter?": ["editor", "copywriter"],
             "叫剪辑来": ["editor"], "把品牌拉进来": ["brand"], "研发，这个能做吗": ["rnd_lead"], "R&D, can it?": ["rnd_lead"],
             "Seedance engineer, can it do this?": ["seedance_engineer"], "ok thanks.\nEditor, cut it tighter": ["editor"],
             "I love the growth of the tree": [], "Brand new idea for the opening": [], "把数据拉进来看看": [], "这个叫数据可视化": [],
             "call the shot on S02": [], "The producer should weigh in": [], "Engineer, why?": []}
    got = py_room("print(json.dumps({t: room.addressed(t) for t in %s}, ensure_ascii=False))" % json.dumps(list(cases), ensure_ascii=False))
    bad = {t: (got.get(t) or {}).get("named") for t, want in cases.items() if (got.get(t) or {}).get("named") != want}
    check("addressed(): strong forms match, common words and mid-sentence mentions do not", not bad, bad or got)
    keep = {t: (got.get(t) or {}).get("bring") for t in ("Growth, when do we post?", "Can we bring in the editor and the copywriter?", "叫剪辑来", "@lead_engineer is this a bug?")}
    check("only bring-in and call forms keep a seat listening", keep == {"Growth, when do we post?": [], "Can we bring in the editor and the copywriter?": ["editor", "copywriter"],
          "叫剪辑来": ["editor"], "@lead_engineer is this a bug?": []}, keep)
    import yaml
    R = yaml.safe_load(open(os.path.join(SRC, "team", "roster.yaml"), encoding="utf-8"))["seats"]
    terms = {}
    clash = []
    for x in R:
        for n in [x["name"], x["id"], x["id"].replace("_", " ")] + list(x.get("aliases") or []):
            n = str(n).lower()
            if terms.get(n, x["id"]) != x["id"]:
                clash.append((n, terms[n], x["id"]))
            terms[n] = x["id"]
    check("roster: every seat has aliases, no alias points at two seats, no 工程师 or 导演",
          all("aliases" in x for x in R) and not clash and "工程师" not in terms and "导演" not in terms, clash)


def turn_recs(pid):
    tid, L = last_turn(pid)
    return L, {r["speaker"]: r for r in L if r["kind"] in ("message", "pass") and r["speaker"] not in ("grace", "studio")}


def t_cap_protect():
    """Fix 1 (Grace, Nov 26 night): seats named, matched by topic or brought in are never cut by the turn cap."""
    msg = "do a check on the blocking map for this camera plan"
    rc, out = room_cli("ask", "roomtest", msg)
    tid, L = last_turn("roomtest")
    pl, sp = plan_of(L), spoke(L)
    k = (int(tid[2:]) - 1) % 5
    rot = LEADS[k:] + LEADS[:k]
    sk = [r for r in L if "skipped to stay under the turn cap" in r.get("text", "")]
    check("cap: both topic seats (Script supervisor, Cinematographer) kept over a lead; the last lead in order is skipped",
          pl.get("order") == ["script_supervisor", "cinematographer"] + rot[:4] and pl.get("skipped") == [rot[4]]
          and sp[:2] == ["script_supervisor", "cinematographer"] and sk and NAMES[rot[4]].split()[0] in sk[0]["text"], (pl, sp, out[-600:]))
    import yaml
    rd = os.path.join(PIPE, "projects", "roomtest2", "room")
    os.makedirs(rd, exist_ok=True)
    ry = os.path.join(rd, "room.yaml")
    yaml.safe_dump({"listening": LEADS + ["script_supervisor", "cinematographer"]}, open(ry, "w"))
    try:
        rc, out = room_cli("ask", "roomtest2", "check the blocking in this plan")
        tid, L = last_turn("roomtest2")
        pl, sp = plan_of(L), spoke(L)
        check("cap: a listening topic seat is never the one skipped (the changfengyao 17:19 case)",
              sp[0] == "script_supervisor" and "script_supervisor" not in (pl.get("skipped") or []) and len(pl.get("order") or []) == 6
              and set(pl.get("skipped") or []) <= set(LEADS + ["cinematographer"]) and len(pl.get("skipped") or []) == 1, (pl, sp))
        check("cap: the cut seat is the last unprotected one in speaking order", (pl.get("skipped") or [None])[0] == "cinematographer", pl)
    finally:
        os.remove(ry)
    settings(wave1_cap=2)
    rc, out = room_cli("ask", "roomtest", "Editor, is the blocking right on this camera angle?")
    settings()
    tid, L = last_turn("roomtest")
    pl, sp = plan_of(L), spoke(L)
    check("cap 2, one named and two topic seats: all three speak (soft cap), named first, then topic seats strongest first, every lead skipped",
          sp == ["editor", "cinematographer", "script_supervisor", "chief_of_staff"] and sorted(pl.get("skipped") or []) == sorted(LEADS)
          and pl.get("over_cap") == 1, (sp, pl))
    check("cap: Studio says the cap was passed for named and topic seats",
          any("Turn cap is 2, but 3 seats were named, matched by topic or brought in, so all of them speak." in r.get("text", "") for r in L), out[-800:])
    rc, out = room_cli("ask", "roomtest", "bring in brand, what about the blocking on this camera plan?")
    settings(wave1_cap=3)
    rc, out = room_cli("ask", "roomtest", "hello, blocking and camera again")
    settings()
    room_cli("remove", "roomtest", "brand")
    tid, L = last_turn("roomtest")
    pl, sp = plan_of(L), spoke(L)
    check("cap 3: a brought-in seat (called_in) is kept with the topic seats; the leads are cut",
          set(sp[:-1]) == {"brand", "script_supervisor", "cinematographer"} and sorted(pl.get("skipped") or []) == sorted(LEADS), (sp, pl))


def t_dedupe():
    """Fix 2 (Grace, Nov 26 night): NEW line or PASS after the first seat; repeats turned into PASS by a cheap code check."""
    shutil.rmtree(PROMPTS, ignore_errors=True)
    rc, out = room_cli("ask", "roomtest", "Producer, what is next?")
    L, by = turn_recs("roomtest")
    msgs = [r for r in L if r["kind"] == "message" and r["speaker"] != "grace"]
    later = [r for r in msgs if r["speaker"] != "producer"]
    rule = "Before writing, list the points already made above. If your point is among them, reply PASS. Otherwise start with NEW:"
    check("NEW rule: not for the first seat, for every later seat and the chair", rule not in prompt_of("producer")
          and all(rule in prompt_of(r["speaker"]) for r in later) and rule in prompt_of("chief_of_staff"), [r["speaker"] for r in later])
    check("NEW line stripped from every bubble and kept in meta.new", later and all(not r["text"].lstrip().upper().startswith("NEW") for r in msgs)
          and all((r.get("meta") or {}).get("new") for r in later) and not (by["producer"].get("meta") or {}).get("new"),
          [(r["speaker"], r["text"][:60], (r.get("meta") or {}).get("new")) for r in msgs])
    check("non-duplicates pass through: five leads and the chair all post", len(msgs) == 6 and not any(r["kind"] == "pass" for r in L),
          [(r["speaker"], r["kind"]) for r in L])
    ab = above("chief_of_staff") or ""
    check("later seats see each bubble's NEW point", "[point: " in ab, ab[:600])
    x = later[0]
    c = py_room("print(json.dumps(room.ctx_text('roomtest', %r)))" % x["id"])
    check("Show what this seat saw keeps the NEW line and the NEW rule", c.get("ok") and "NEW: " + x["meta"]["new"] in c["text"]
          and "Studio hid this line" in c["text"] and rule in c["text"], (c.get("text") or c)[-900:])
    rc, out = room_cli("ask", "roomtest", "Producer, and then?", FAKE_SEAT_MODES=json.dumps({"growth": "nonew"}))
    L, by = turn_recs("roomtest")
    g = by.get("growth") or {}
    check("a later seat with no NEW line still posts, with a logged warning", g.get("kind") == "message" and g["text"].startswith("Growth here")
          and (g.get("meta") or {}).get("warn") == "no NEW line" and "reply has no NEW line" in out, (g, out[-400:]))
    rc, out = room_cli("ask", "roomtest", "Producer, what now?", FAKE_SEAT_MODES=json.dumps({"growth": "repeat", "monetization": "agreeplus"}))
    L, by = turn_recs("roomtest")
    g, m = by.get("growth") or {}, by.get("monetization") or {}
    gm = g.get("meta") or {}
    check("English near-duplicate becomes PASS (repeat), the dropped text kept in the log",
          g.get("kind") == "pass" and gm.get("repeat") and gm.get("repeat_of_seat") == "producer" and gm.get("repeat_score", 0) >= 0.5
          and "Agreed" in (gm.get("dropped_reply") or "") and "Growth passed (repeat))" in out, (g, out[-600:]))
    check("agreeing and adding a new point is not a repeat", m.get("kind") == "message" and "screen direction" in m.get("text", ""), m)
    rc, out = room_cli("ask", "roomtest", "Producer, 文件在哪？", FAKE_SEAT_MODES=json.dumps({"producer": "zh", "growth": "repeatzh", "monetization": "zh2"}))
    L, by = turn_recs("roomtest")
    g, m, p = by.get("growth") or {}, by.get("monetization") or {}, by.get("producer") or {}
    check("Chinese near-duplicate (character pairs) becomes PASS (repeat)", p.get("kind") == "message" and g.get("kind") == "pass"
          and (g.get("meta") or {}).get("repeat_of_seat") == "producer", (p, g))
    check("a different Chinese point passes through, NEW line stripped", m.get("kind") == "message" and m["text"].startswith("第四个镜头")
          and (m.get("meta") or {}).get("new") == "第四镜越轴", m)
    rc, out = room_cli("ask", "roomtest", "Producer, anything else?", FAKE_SEAT_MODES=json.dumps({"chief_of_staff": "repeat"}))
    L, by = turn_recs("roomtest")
    ch = by.get("chief_of_staff") or {}
    check("a chair reply that repeats a seat is dropped (passed (repeat))", ch.get("kind") == "pass" and (ch.get("meta") or {}).get("repeat")
          and "Chief of staff passed (repeat))" in out, (ch, out[-400:]))
    E = "I can't find changfengyao-camera-blocking-v1.md anywhere under this project. Grace, paste it here or confirm the path."
    Z = "我没找到这个文件，项目文件夹里只有结构报告，请把路径发给我或者直接贴进房间。"
    cases = {"en_dup": ("I can't locate the changfengyao camera blocking v1 file anywhere in this project either; please paste it or confirm the path.", E, True),
             "en_new": ("The blocking report already flags S08 and S09: both duelists share frame centre with the assassin, so stagger them.", E, False),
             "en_plus": ("Agree the file is missing, but the S02 blocking also flips screen direction, so the hunters must be reshot from the left.", E, False),
             "zh_dup": ("我也没找到这个文件，项目文件夹里只有结构报告，麻烦把路径发给我或者贴进房间。", Z, True),
             "zh_new": ("文件的事先放一放，结构报告里S08和S09的构图问题更急，双方和杀手挤在画面中心。", Z, False),
             "short": ("Agreed, same here.", E, False)}
    got = py_room("print(json.dumps({k: room.near_duplicate(a, [('m1', 'producer', b)]) is not None for k, (a, b, w) in json.loads(%r).items()}))"
                  % json.dumps(cases, ensure_ascii=False))
    check("near_duplicate(): English and Chinese repeats caught, new points and short replies not", got == {k: v[2] for k, v in cases.items()}, got)
    sn = py_room("print(json.dumps([room.split_new(t) for t in ['NEW: a point\\nThe body.', '**NEW:** p', 'Hello\\nNEW: late', 'NEWS: no']]))")
    check("split_new(): first line NEW (also bold) is taken, a NEW later or NEWS is not",
          sn == [["a point", "The body."], ["p", "p"], [None, "Hello\nNEW: late"], [None, "NEWS: no"]], sn)
    settings(dedupe_threshold=None)
    rc, out = room_cli("ask", "roomtest", "Producer, once more?", FAKE_SEAT_MODES=json.dumps({"growth": "repeat"}))
    settings()
    L, by = turn_recs("roomtest")
    check("dedupe_threshold null turns the code check off (the NEW rule stays)", (by.get("growth") or {}).get("kind") == "message", by.get("growth"))


def t_markup():
    """Room bug, Grace's screenshot 21:49: seat bubbles showed `</reply>`, `<parameter name="points_above">` and `</invoke>`."""
    modes = {"growth": "xmlleak", "monetization": "xmlleak2", "rnd_lead": "xmltext", "creative_director": "jsontext", "chief_of_staff": "jsonreply"}
    rc, out = room_cli("ask", "roomtest", "Producer, is the S02 crop ready?", FAKE_SEAT_MODES=json.dumps(modes))
    L, by = turn_recs("roomtest")
    seats = [r for r in L if r["kind"] in ("message", "pass") and r["speaker"] not in ("grace", "studio")]
    tags = ("<parameter", "</parameter", "</reply", "<reply", "</invoke", "<invoke", "points_above")
    check("no bubble shows tool-call markup (all five forms)", seats and not any(t in r["text"] for r in seats for t in tags),
          [(r["speaker"], r["text"][-120:]) for r in seats])
    for x, m in modes.items():
        r = by.get(x) or {}
        mt = r.get("meta") or {}
        check(f"{m}: the reply is the seat's sentence, NEW line split off", r.get("kind") == "message" and r["text"].endswith("S02 crop is ready for review.")
              and not r["text"].startswith("NEW") and (x == "rnd_lead" or mt.get("new")), r)
    g, mo, rd, cd, ch = [(by.get(x) or {}).get("meta") or {} for x in ("growth", "monetization", "rnd_lead", "creative_director", "chief_of_staff")]
    check("xmlleak: points_above and checks recovered from the leaked text, original kept in meta.raw_reply",
          g.get("points_above") == ["Producer: S02 crop first"] and g.get("checks") == ["blocking"] and "</invoke>" in (g.get("raw_reply") or "")
          and g.get("repaired") == ["markup"], g)
    check("xmlleak2: a real field is kept, not overwritten by the leaked one", mo.get("checks") == ["status"] and "markup" in (mo.get("repaired") or []), mo)
    check("xmltext: reply and loop_in read from `<parameter>` text with no structured output",
          rd.get("points_above") == ["Producer: S02 crop first"] and (rd.get("loop_in") or [{}])[0].get("seat") == "Editor", rd)
    check("jsontext: JSON in a fenced block is read", cd.get("points_above") == ["Producer: S02 crop first"] and cd.get("checks") == ["blocking"]
          and "json in text" in (cd.get("repaired") or []), cd)
    check("jsonreply: a JSON object inside the reply field is read", ch.get("points_above") == ["Producer: S02 crop first"]
          and "json in reply" in (ch.get("repaired") or []), ch)
    check("each repair is logged on Studio's stderr", out.count("seat output repaired") >= 4, out[-800:])
    tid = L[0]["turn"]
    raw = os.path.join(PIPE, "projects", "roomtest", "room", "ctx", f"{tid}.growth.raw.json")
    check("the whole CLI output of a markup reply is saved in room/ctx for debugging", os.path.exists(raw) and "</invoke>" in open(raw, encoding="utf-8").read(), raw)
    check("the Checks note lists the recovered check", any(r["kind"] == "system" and "Checks asked for" in r["text"] and "blocking" in r["text"] for r in L),
          [r["text"] for r in L if r["kind"] == "system"])
    sch = py_room("print(json.dumps(list(room.SEAT_SCHEMA['properties'])))")
    check("schema lists points_above before reply (the order the turn rule asks for)", sch[:2] == ["points_above", "reply"], sch)
    cases = py_room(r"""
C = {'plain': {'structured_output': {'reply': 'Fine as is.'}},
     'leak_pass': {'structured_output': {'reply': 'PASS</reply>\n<parameter name="points_above">["x"]</parameter>'}},
     'antml': {'result': '<function_calls><invoke name="StructuredOutput"><parameter name="reply">Hi there.</parameter></invoke></function_calls>'},
     'tag_fields': {'result': '<reply>Tagged reply.</reply>\n<points_above>["a", "b"]</points_above>'},
     'loop_plain': {'result': 'Cut S04.\nLOOP IN: Brand (caption)'},
     'lt_text': {'structured_output': {'reply': 'Keep S02 < 3 s and the crop <= 1.5x.'}}}
out = {}
for k, o in C.items():
    r = room.read_reply(o)
    out[k] = [r['reply'], r['points_above'], r['repaired'], [x.get('seat') for x in r['loop_in']]]
print(json.dumps(out))""")
    check("read_reply(): plain structured output unchanged", cases.get("plain") == ["Fine as is.", [], [], []], cases)
    check("read_reply(): a leaked PASS is still PASS", (cases.get("leak_pass") or [None])[0] == "PASS", cases)
    check("read_reply(): function_calls/invoke wrapper read", (cases.get("antml") or [None])[0] == "Hi there.", cases)
    check("read_reply(): <reply> and <points_above> tags read", cases.get("tag_fields", [None, None])[:2] == ["Tagged reply.", ["a", "b"]], cases)
    check("read_reply(): plain text with LOOP IN unchanged", cases.get("loop_plain") == ["Cut S04.", [], [], ["Brand"]], cases)
    check("read_reply(): '<' in ordinary text is not taken for markup", cases.get("lt_text") == ["Keep S02 < 3 s and the crop <= 1.5x.", [], [], []], cases)
    # repair of bubbles already posted
    f = os.path.join(PIPE, "projects", "roomtest2", "room", "room.jsonl")
    os.makedirs(os.path.dirname(f), exist_ok=True)
    keep = open(f, encoding="utf-8").read() if os.path.exists(f) else None
    try:
        _repair_case(f)
    finally:
        if keep is None:
            os.remove(f)
        else:
            open(f, "w", encoding="utf-8").write(keep)


def _repair_case(f):
    bad = {"id": "m_bad", "ts": "2026-11-26T21:45:36-05:00", "room": "roomtest2", "turn": "t_0009", "wave": 1, "speaker": "producer", "kind": "message",
           "text": 'Hold S01.</parameter>\n<parameter name="points_above">["R&D: ingest first"]</parameter>\n<parameter name="checks">["blocking"]</parameter>\n</invoke>',
           "meta": {"new": "hold S01"}}
    good = {"id": "m_good", "ts": "2026-11-26T21:46:00-05:00", "room": "roomtest2", "turn": "t_0009", "speaker": "grace", "kind": "message",
            "text": "use <parameter name=x> literally", "meta": {}}
    open(f, "w", encoding="utf-8").write(json.dumps(bad) + "\n" + json.dumps(good) + "\n")
    rc, o2 = room_cli("repair", "roomtest2", "--dry-run")
    check("room.py repair --dry-run names the bubble and writes nothing", "1 bubble(s) would be repaired" in o2 and "m_bad" in o2
          and json.loads(open(f).readline())["text"] == bad["text"], o2)
    rc, o2 = room_cli("repair", "roomtest2")
    R = lines("roomtest2")
    b = R[0]
    check("room.py repair cleans the posted bubble, keeps the original in meta.raw_text and fills points_above/checks",
          b["text"] == "Hold S01." and b["meta"]["raw_text"] == bad["text"] and b["meta"]["points_above"] == ["R&D: ingest first"]
          and b["meta"]["checks"] == ["blocking"] and b["meta"]["new"] == "hold S01" and b["id"] == "m_bad", b)
    check("room.py repair leaves Grace's own messages and the line count alone", len(R) == 2 and R[1] == good, R)
    rc, o3 = room_cli("repair", "roomtest2")
    check("room.py repair a second time finds nothing", "0 bubble(s) repaired" in o3, o3)


# ------------------------------------------------------------------ brevity and the speaker budget (Grace, Nov 27 16:14)
def aside_of(T):
    return next((r for r in T if (r.get("meta") or {}).get("event") == "aside"), None)


def seat_calls(n0):
    return [c["seat"] for c in calls()[n0:] if c.get("call") == "p"]


def t_budget():
    """max_speakers 3: named seats always speak and count first, then topic seats and the first speaker; any other seat
    posts only with kind disagree or new_fact; once the budget is used the rest are not called at all."""
    settings(max_speakers=3)
    try:
        _budget_cases()
    finally:
        settings()


def _budget_cases():
    allfact = json.dumps({x: "new_fact" for x in LEADS})
    n0 = len(calls())
    rc, out = room_cli("ask", "roomtest", "hello team", FAKE_KINDS=allfact)
    tid, L = last_turn("roomtest")
    pl, sp = plan_of(L), spoke(L)
    order = pl.get("order") or []
    msgs = [r["speaker"] for r in L if r["kind"] == "message" and r["speaker"] not in ("grace", "studio", "chief_of_staff")]
    check("budget 3: the first three seats in order post, the other two are not called at all (no call made)",
          msgs == order[:3] and seat_calls(n0) == order[:3] + ["chief_of_staff"] and pl.get("not_called") == order[3:]
          and pl.get("budget") == 3 and pl.get("spoken") == 3, (msgs, seat_calls(n0), pl))
    a = aside_of(L)
    check("budget 3: the faint line says '<A> and <B> not called (budget).'",
          a and a["text"].startswith(f"{NAMES[order[3]]} and {NAMES[order[4]]} not called (budget).") and a["meta"]["not_called"] == order[3:], a)
    check("room.py ask prints the not-called line", "not called (budget)" in out, out[-500:])
    # gating: a seat that does not own the message and says kind answer becomes PASS; disagree and new_fact post
    kinds = {LEADS[i]: k for i, k in enumerate(["answer", "answer", "disagree", "new_fact", "answer"])}
    n0 = len(calls())
    rc, out = room_cli("ask", "roomtest", "hello team again", FAKE_KINDS=json.dumps(kinds))
    tid, L = last_turn("roomtest")
    pl = plan_of(L)
    order = pl.get("order") or []
    by = {r["speaker"]: r for r in L if r["kind"] in ("message", "pass") and r["speaker"] not in ("grace", "studio")}
    owner = order[0]
    want_posts = [owner] + [x for x in order[1:] if kinds[x] in ("disagree", "new_fact")]
    want_posts = want_posts[:3]
    gated = [x for x in order[1:] if kinds[x] == "answer" and x in by]
    check("gate: the owner posts with kind answer; other seats with kind answer become PASS (meta.gated), disagree and new_fact post",
          by[owner]["kind"] == "message" and all(by[x]["kind"] == "pass" and (by[x].get("meta") or {}).get("gated") == "answer" for x in gated)
          and [x for x in order if x in by and by[x]["kind"] == "message"] == want_posts, ({x: (by[x]["kind"], kinds.get(x)) for x in by}, order))
    check("gate: the dropped text is kept in meta.dropped_reply and each seat note says to speak only to disagree or add a fact",
          all("here:" in (by[x]["meta"].get("dropped_reply") or "") for x in gated)
          and all("Speak only if you strongly disagree" in prompt_of(x) for x in order[1:] if x in by) and "Speak only if you strongly" not in prompt_of(owner), gated)
    check("gate: the kind is kept on a posted bubble", all((by[x].get("meta") or {}).get("kind") == kinds[x] for x in want_posts), [by[x].get("meta", {}).get("kind") for x in want_posts])
    # named seats always speak and count first; topic seats next
    settings(max_speakers=2)
    n0 = len(calls())
    rc, out = room_cli("ask", "roomtest", "Producer and Editor: is the axis right in S02?", FAKE_KINDS=allfact)
    tid, L = last_turn("roomtest")
    pl = plan_of(L)
    msgs = [r["speaker"] for r in L if r["kind"] == "message" and r["speaker"] != "grace"]
    check("budget 2 with two seats named: both named speak; the topic seat (Script supervisor) and the leads are not called",
          msgs[:2] == ["producer", "editor"] and "script_supervisor" in (pl.get("not_called") or [])
          and set(pl.get("not_called") or []) | set(pl.get("skipped") or []) >= {"script_supervisor"} | (set(LEADS) - {"producer"})
          and "script_supervisor" not in seat_calls(n0)[-6:], (msgs, pl))
    n0 = len(calls())
    rc, out = room_cli("ask", "roomtest", "Producer, Editor, Growth and Brand: go", FAKE_KINDS=allfact)
    tid, L = last_turn("roomtest")
    msgs = [r["speaker"] for r in L if r["kind"] == "message" and r["speaker"] not in ("grace", "chief_of_staff")]
    check("budget 2 with four seats named: all four named speak (named seats always speak), nobody else is called",
          msgs == ["producer", "editor", "growth", "brand"] and [x for x in seat_calls(n0) if x != "chief_of_staff"] == msgs, (msgs, seat_calls(n0)))
    settings(max_speakers=2)
    n0 = len(calls())
    rc, out = room_cli("ask", "roomtest", "Is the axis right in S02?", FAKE_KINDS=json.dumps({x: "answer" for x in LEADS}))
    tid, L = last_turn("roomtest")
    pl = plan_of(L)
    by = {r["speaker"]: r for r in L if r["kind"] in ("message", "pass") and r["speaker"] not in ("grace", "studio")}
    check("topic precedence: the topic seat answers (no kind needed); leads that only answer are gated, so every lead is still called",
          by["script_supervisor"]["kind"] == "message" and all(by[x]["kind"] == "pass" for x in LEADS) and not pl.get("not_called"), (by.keys(), pl))
    settings(max_speakers=None)
    rc, out = room_cli("ask", "roomtest", "hello once more", FAKE_KINDS=json.dumps({x: "answer" for x in LEADS}))
    tid, L = last_turn("roomtest")
    msgs = [r["speaker"] for r in L if r["kind"] == "message" and r["speaker"] not in ("grace", "chief_of_staff")]
    check("max_speakers null turns the budget and the gate off (all five leads post)", sorted(msgs) == sorted(LEADS), msgs)
    settings(max_speakers=3)
    # loop-ins: under the budget they become a one-line suggestion; with room left they are called and counted
    loops = {x: "Script supervisor" for x in LEADS}
    n0 = len(calls())
    rc, out = room_cli("ask", "roomtest", "hello loops", FAKE_MODE="loop", FAKE_LOOP=json.dumps(loops), FAKE_KINDS=allfact)
    tid, L = last_turn("roomtest")
    a, pl = aside_of(L), plan_of(L)
    check("loop-in after the budget is used: not called, shown as 'Script supervisor could help: needs a view.'",
          "script_supervisor" not in seat_calls(n0) and a and "Script supervisor could help: needs a view." in a["text"]
          and not any(r.get("wave") == 2 for r in L) and pl.get("suggested") == ["script_supervisor"], (seat_calls(n0), a))
    one = {x: "answer" for x in LEADS}
    n0 = len(calls())
    rc, out = room_cli("ask", "roomtest", "hello loops again", FAKE_MODE="loop", FAKE_LOOP=json.dumps(loops), FAKE_KINDS=json.dumps(one))
    tid, L = last_turn("roomtest")
    w2 = [r for r in L if r.get("wave") == 2]
    check("loop-in with room in the budget (only the owner spoke): called in wave 2 and counted",
          [r["speaker"] for r in w2] == ["script_supervisor"] and plan_of(L).get("spoken") == 2, ([r["speaker"] for r in w2], plan_of(L)))
    # proposals: one short phrase, never raw JSON
    settings(max_speakers=2)
    rc, out = room_cli("ask", "roomtest", "hello proposals", FAKE_SEAT_MODES=json.dumps({x: "propose" for x in LEADS}), FAKE_KINDS=allfact)
    tid, L = last_turn("roomtest")
    a = aside_of(L)
    sysl = [r["text"] for r in L if r["kind"] == "system" and r.get("text")]
    pw = [r["speaker"] for r in L if r["kind"] == "message" and r["speaker"] in LEADS]
    check("proposals: folded into the faint line as one short phrase, no JSON, no separate 'Proposals noted' line",
          a and f"2 proposals noted: {NAMES[pw[0]]}, beat S03, S05, S09; {NAMES[pw[1]]}, beat S03, S05, S09." in a["text"]
          and "{" not in a["text"] and not any(t.startswith("Proposals noted") for t in sysl) and len(a["meta"]["proposals"]) == 2, (a, sysl))


def t_brevity():
    """Two sentences a seat, about 45 words, the rest under more; the chair one sentence; settled items marked."""
    settings(max_speakers=3)
    try:
        _brevity_cases()
    finally:
        settings()


def _brevity_cases():
    rc, out = room_cli("ask", "roomtest", "Producer, how long should S03 be?", FAKE_SEAT_MODES=json.dumps({"producer": "long"}))
    L, by = turn_recs("roomtest")
    p = by.get("producer") or {}
    m = p.get("meta") or {}
    check("a long reply shows its first two sentences; the rest (bullets too) is stored under more",
          p.get("text") == "Producer long: hold S03 for four seconds so the cloud sea can breathe. It also lets the song land before the flight."
          and m.get("more", "").startswith("A third sentence nobody needs here.") and "a bullet about S05." in m.get("more", "")
          and "- " not in m.get("more", "") and m.get("words", 0) > 45, p)
    check("the shown text is at most two sentences and about 45 words", py_room("print(json.dumps(room.count_words(%r)))" % p.get("text", "")) <= 45, p.get("text"))
    c = py_room("print(json.dumps(room.ctx_text('roomtest', %r)))" % p.get("id"))
    check("Show what this seat saw has the folded text", c.get("ok") and "under more: A third sentence" in c.get("text", ""), (c.get("text") or c)[-500:])
    check("room.py ask marks a folded bubble [more]", "[more]" in out, out[-600:])
    rc, out = room_cli("ask", "roomtest", "Producer, what now?", FAKE_SEAT_MODES=json.dumps({"chief_of_staff": "chairlong"}))
    L, by = turn_recs("roomtest")
    ch = by.get("chief_of_staff") or {}
    cm = ch.get("meta") or {}
    check("chair: one sentence, the decision Grace must make; its other sentences and second question under more; no list",
          ch.get("kind") == "message" and ch.get("text") == "Hold S03, S05 and S09 longer, yes or no?" and not cm.get("questions")
          and "Wrap: three seats agree" in cm.get("more", "") and "Post on Friday or Saturday?" in cm.get("more", ""), ch)
    rc, out = room_cli("ask", "roomtest", "Producer, what next?", FAKE_SEAT_MODES=json.dumps({"chief_of_staff": "chairlong"}))
    L, by = turn_recs("roomtest")
    ch = by.get("chief_of_staff") or {}
    check("chair: a question it asked in an earlier turn is not asked again", ch.get("kind") == "message"
          and "Hold S03" not in ch.get("text", "") and (ch.get("meta") or {}).get("dropped_repeats", 0) >= 1, ch)
    n0 = len(calls())
    rc, out = room_cli("ask", "roomtest", "Producer, when do we post part 3?", FAKE_SEAT_MODES=json.dumps({x: "ask" for x in LEADS}),
                       FAKE_KINDS=json.dumps({x: "new_fact" for x in LEADS}))
    L, by = turn_recs("roomtest")
    ch = by.get("chief_of_staff") or {}
    check("chair passes without a call when the turn already ends in a seat's question",
          ch.get("kind") == "pass" and (ch.get("meta") or {}).get("not_called") and "chief_of_staff" not in seat_calls(n0), (ch, seat_calls(n0)))
    sch = py_room("import copy; s = room.schema_for('seat'); c = room.schema_for('chair'); print(json.dumps([s['properties']['reply'].get('maxLength'), "
                  "s['properties']['kind']['enum'], c['properties']['questions_for_grace'].get('maxItems'), room.SEAT_SCHEMA['properties']['reply'].get('maxLength')]))")
    check("schema: reply has maxLength (about 45 words plus the NEW line), kind is answer/disagree/new_fact, the chair asks at most one question",
          sch == [475, ["answer", "disagree", "new_fact"], 1, 475], sch)
    a = [c for c in calls() if c.get("seat") == "producer"][-1]["argv"]
    js = json.loads(a[a.index("--json-schema") + 1])
    check("the seat command line carries the maxLength and the kind field", js["properties"]["reply"].get("maxLength") == 475 and "kind" in js["properties"], js)
    cases = py_room(r"""
out = {}
for k, t in {'two': 'One. Two. Three.', 'dec': 'Hold S03 for 2.5 s, e.g. the sea. Then cut. Then more.',
             'zh': '第一句话。第二句话！第三句？', 'bul': '- first\n- second\n- third', 'short': 'Just one point.',
             'long1': ' '.join(['word'] * 80) + ', end here. Next.'}.items():
    out[k] = room.brief(t)
print(json.dumps(out, ensure_ascii=False))""")
    check("brief(): two sentences shown, the rest kept; decimals and e.g. do not end a sentence; Chinese 。！？; bullets become sentences",
          cases.get("two") == ["One. Two.", "Three."] and cases.get("dec") == ["Hold S03 for 2.5 s, e.g. the sea. Then cut.", "Then more."]
          and cases.get("zh") == ["第一句话。第二句话！", "第三句？"] and cases.get("bul") == ["first. second.", "third."]
          and cases.get("short") == ["Just one point.", ""], cases)
    check("brief(): a first sentence far over the limit is cut at the limit, the rest kept under more",
          cases.get("long1", ["", ""])[0].endswith("...") and len(cases["long1"][0].split()) <= 45 and cases["long1"][1].endswith("Next."), cases.get("long1"))
    k = py_room(r"""print(json.dumps([room.read_reply({'structured_output': {'reply': 'S03 is wrong.', 'kind': 'Disagree'}})['kind'],
    room.read_reply({'result': 'S03 is wrong.\nKIND: new fact\nLOOP IN: Editor (cut)'})['kind'],
    room.read_reply({'result': 'S03 is wrong.\nKIND: new fact\nLOOP IN: Editor (cut)'})['reply'],
    room.read_reply({'structured_output': {'reply': 'Fine.'}})['kind']]))""")
    check("read_reply(): kind from the field or a KIND line (taken out of the text)", k == ["disagree", "new_fact", "S03 is wrong.", ""], k)
    # settled
    import yaml
    pf = os.path.join(PIPE, "projects", "roomtest", "project.yaml")
    keep = open(pf, encoding="utf-8").read()
    try:
        p = yaml.safe_load(keep)
        p["answered_questions"] = [{"q": "Longer holds on the landscape shots?", "a": "yes, S03, S05, S09", "date": "2026-11-27"}]
        yaml.safe_dump(p, open(pf, "w", encoding="utf-8"), allow_unicode=True, sort_keys=False)
        rc, out = room_cli("pack", "roomtest", "hello")
        check("pack marks answered questions as settled", "## Settled (Grace decided these; do not reopen anything listed as settled)" in out
              and "- settled: Longer holds on the landscape shots? -> yes, S03, S05, S09" in out, out[:3000])
    finally:
        open(pf, "w", encoding="utf-8").write(keep)
    hr = open(os.path.join(PIPE, "team", "house-rules.md"), encoding="utf-8").read()
    check("house rules: two sentences, one point; do not reopen anything settled; at most three seats",
          "Two sentences. One point. If you need more, say the one point and offer detail if asked." in hr
          and "Do not reopen anything listed as settled." in hr and "At most three seats speak in a turn" in hr, hr[:400])
    import yaml as Y
    st = Y.safe_load(open(os.path.join(SRC, "team", "settings.yaml"), encoding="utf-8"))
    check("team/settings.yaml: max_speakers 3, reply_max_words 45", st.get("max_speakers") == 3 and st.get("reply_max_words") == 45, st)


def t_ui_brevity():
    h = open(os.path.join(PIPE, "bin", "ui.html"), encoding="utf-8").read()
    check("Room bubble: more is a closed <details>, questions are text (no <ul class=\"rqs\">), no 'Loop in:' line",
          '<details class="rmore"><summary>more</summary>' in h and '<ul class="rqs">' not in h and "Loop in: ${" not in h)
    check("Room faint line folds the aside line (not called, could help, proposals) in with the passes",
          'ev==="aside"' in h and "asides.push(m)" in h)


# ------------------------------------------------------------------ server tests
PORT = None
SRV = None


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def start_server(**kw):
    global SRV, PORT
    PORT = PORT or free_port()
    SRV = subprocess.Popen([sys.executable, "bin/lgc.py", "ui", "roomtest", "--port", str(PORT), "--no-open"], cwd=PIPE, env=env(**kw),
                           stdout=open(os.path.join(TMP, "server.log"), "a"), stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(80):
        try:
            http("GET", "/api/fp")
            return
        except Exception:
            time.sleep(0.1)
    raise RuntimeError("server did not start: " + open(os.path.join(TMP, "server.log")).read()[-2000:])


def stop_server(sig=signal.SIGTERM):
    if SRV and SRV.poll() is None:
        os.killpg(SRV.pid, sig)
        SRV.wait(10)


def http(method, path, body=None, ctype="application/json", origin="same", raw=None):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}{path}", data=data, method=method)
    if data is not None and ctype:
        req.add_header("Content-Type", ctype)
    if origin == "same":
        req.add_header("Origin", f"http://127.0.0.1:{PORT}")
    elif origin:
        req.add_header("Origin", origin)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def wait_idle(pid, t=30):
    for _ in range(int(t * 10)):
        c, r = http("GET", f"/api/room?room={pid}&after=x")
        if not r.get("running"):
            return r
        time.sleep(0.1)
    return r


def t_server():
    start_server()
    c, st0 = http("GET", "/api/state")
    fp0 = http("GET", "/api/fp")[1]["fp"]
    c1, r1 = http("POST", "/api/room/send", {"room": "roomtest", "text": "tab one: what's next?"})
    c2, r2 = http("POST", "/api/room/send", {"room": "roomtest2", "text": "tab two: what's next?"})
    check("two rooms accept messages at once", c1 == 200 and c2 == 200 and r1.get("ok") and r2.get("ok"), (r1, r2))
    wait_idle("roomtest")
    wait_idle("roomtest2")
    c, st1 = http("GET", "/api/state")
    check("H.pid unchanged by Room requests for another project", st0["id"] == st1["id"] == "roomtest", (st0.get("id"), st1.get("id")))
    L2 = lines("roomtest2")
    check("roomtest2 holds only its own bubbles", L2 and all(r["room"] == "roomtest2" for r in L2) and any(r["speaker"] == "chief_of_staff" for r in L2))
    check("roomtest's file has no roomtest2 lines", all(r["room"] == "roomtest" for r in lines("roomtest")))
    c, g = http("GET", "/api/room?room=roomtest2")
    check("GET /api/room returns lines, roster, usage line, listening", g.get("ok") and g.get("roster") and "Today:" in g.get("usage_line", "") and len(g.get("listening")) == 5, g.keys())
    last = g["last"]
    c, g2 = http("GET", f"/api/room?room=roomtest2&after={last}")
    check("poll with after= returns only new lines", g2.get("lines") == [], g2.get("lines"))
    fp1 = http("GET", "/api/fp")[1]["fp"]
    check("room activity does not change the page fingerprint", fp0 == fp1)
    # security
    c, r = http("POST", "/api/room/send", {"room": "roomtest", "text": "x"}, origin="http://evil.example")
    check("foreign Origin refused on Room POST (403)", c == 403, (c, r))
    c, r = http("POST", "/api/skin", {"skin": "plain"}, origin="http://evil.example")
    check("foreign Origin refused on an existing POST route (403)", c == 403, (c, r))
    c, r = http("POST", "/api/skin", {"skin": "plain"})
    check("same-origin existing POST still works", c == 200 and r.get("ok") is not False, (c, r))
    c, r = http("POST", "/api/room/send", raw=b'{"room":"roomtest","text":"x"}', ctype="text/plain")
    check("text/plain body refused on Room POST (415)", c == 415, (c, r))
    c, r = http("POST", "/api/room/send", {"room": "roomtest", "text": "no origin header, like curl"}, origin=None)
    check("no Origin (curl, CLI) is accepted", c == 200 and r.get("ok"), (c, r))
    wait_idle("roomtest")
    c, r = http("POST", "/api/room/send", {"room": "../roomtest", "text": "x"})
    check("bad room id refused", r.get("ok") is False, r)
    c, r = http("GET", "/api/room?room=..%2F..%2Fbin")
    check("bad room id refused on GET", r.get("ok") is False, r)
    # attachments
    png = b"\x89PNG\r\n\x1a\n" + b"0" * 64
    c, r = http("POST", "/api/room/attach?room=roomtest&name=P3-06.png", raw=png, ctype="text/plain")
    check("attach with text/plain refused (415)", c == 415, (c, r))
    c, a = http("POST", "/api/room/attach?room=roomtest&name=P3-06.png", raw=png, ctype="application/octet-stream")
    check("attach saves under room/attachments", c == 200 and a.get("ok") and a["path"].startswith("room/attachments/") and os.path.isfile(a["abs"]), a)
    c, r = http("POST", "/api/room/send", {"room": "roomtest", "text": "what do you see?", "attachments": [a["path"], "../../.env", "room/room.jsonl"]})
    wait_idle("roomtest")
    msg = [x for x in lines("roomtest") if x.get("text") == "what do you see?"][0]
    check("only real attachments are kept on the message", [x["path"] for x in msg["attachments"]] == [a["path"]], msg["attachments"])
    p = open(os.path.join(PROMPTS, "creative_director.txt"), encoding="utf-8").read()
    check("pack lists the attachment path for the seat", a["abs"] in p, p[-600:])
    # the first seat that spoke after the message (which seat goes first depends on the rotation, and the stand-in's
    # later replies are mostly the attachment's name, so the repeat check may turn them into PASS)
    LL = lines("roomtest")
    k = next(i for i, x in enumerate(LL) if x.get("id") == msg["id"])
    seatline = next(x for x in LL[k + 1:] if x["kind"] == "message" and x["speaker"] not in ("grace", "studio", "chief_of_staff"))
    check("seat describes the attachment (stub reads the pack)", "I looked at" in seatline["text"], seatline["text"])
    # ctx and pin
    c, r = http("GET", f"/api/room/ctx?room=roomtest&id={seatline['id']}")
    check("Show what this seat saw returns the pack and card", r.get("ok") and "## Studio status" in r["text"] and "Seat card" in r["text"], r.get("msg"))
    check("Show what this seat saw includes the replies that were above it", "## Replies above yours this turn" in r["text"] and "## Your turn" in r["text"], r.get("text", "")[-600:])
    c, r = http("POST", "/api/room/pin", {"room": "roomtest", "id": seatline["id"]})
    df = os.path.join(PIPE, "projects", "roomtest", "room", "decisions.jsonl")
    check("Pin as decision writes decisions.jsonl", r.get("ok") and os.path.exists(df), r)
    http("POST", "/api/room/send", {"room": "roomtest", "text": "after pin"})
    wait_idle("roomtest")
    p = open(os.path.join(PROMPTS, "producer.txt"), encoding="utf-8").read()
    check("pinned decision appears in the next pack", "pinned in the room" in p, p[:1500])
    stop_server()


def t_stop_and_restart():
    start_server(FAKE_MODE="slow", FAKE_SLEEP="40")
    n0 = len(calls())
    http("POST", "/api/room/send", {"room": "roomtest", "text": "slow turn to stop"})
    for _ in range(100):
        g = http("GET", "/api/room?room=roomtest&after=x")[1]
        if len(g.get("inflight") or []) and len(calls()) - n0 >= 1:
            break
        time.sleep(0.1)
    c, g = http("GET", "/api/room?room=roomtest&after=x")
    check("thinking chips: one seat thinking, the rest listed as next (chair last)", len(g.get("inflight") or []) == 1 and len(g.get("pending") or []) == 5
          and g["pending"][-1]["id"] == "chief_of_staff", (g.get("inflight"), g.get("pending")))
    c, r = http("POST", "/api/room/stop", {"room": "roomtest"})
    g = wait_idle("roomtest", 12)
    pids = [x["pid"] for x in calls()[n0:] if x.get("pid")]
    time.sleep(0.5)
    alive = [p for p in pids if os.path.exists(f"/proc/{p}") and "zombie" not in open(f"/proc/{p}/status").read().lower()]
    L = [x for x in lines("roomtest")]
    tid = [x for x in L if (x.get("meta") or {}).get("event") == "turn_start"][-1]["turn"]
    T = [x for x in L if x.get("turn") == tid]
    check("Stop ends the turn, kills the seat processes, no late bubbles", r.get("ok") and not g.get("running") and not alive
          and any("Stopped by Grace" in x.get("text", "") for x in T) and not any(x["kind"] == "message" for x in T), (r, alive, [x.get("text") for x in T]))
    # kill the server mid-turn, restart: the turn shows as interrupted
    http("POST", "/api/room/send", {"room": "roomtest", "text": "turn cut off by a restart"})
    time.sleep(1.5)
    stop_server(signal.SIGKILL)
    for c_ in calls()[n0:]:
        try:
            os.kill(c_["pid"], signal.SIGTERM)
        except (OSError, KeyError):
            pass
    start_server()
    time.sleep(0.8)
    c, g = http("GET", "/api/room?room=roomtest")
    tx = [x.get("text", "") for x in g["lines"]]
    check("after a restart the cut-off turn shows as interrupted", any("interrupted when Studio stopped" in t for t in tx), tx[-5:])
    stop_server()


def t_stop_mid_sequence():
    start_server(FAKE_MODE="slow", FAKE_SLEEP="40", FAKE_SEAT_MODES=json.dumps({"producer": "talk"}))
    n0 = len(calls())
    http("POST", "/api/room/send", {"room": "roomtest", "text": "Producer, then everyone slowly"})
    g = {}
    for _ in range(150):
        g = http("GET", "/api/room?room=roomtest&after=x")[1]
        if len(calls()) - n0 >= 2 and g.get("inflight"):
            break
        time.sleep(0.1)
    c, r = http("POST", "/api/room/stop", {"room": "roomtest"})
    g2 = wait_idle("roomtest", 12)
    tid, T = last_turn("roomtest")
    made = [x for x in calls()[n0:] if x.get("call") == "p"]
    time.sleep(0.5)
    alive = [x["pid"] for x in made if os.path.exists(f"/proc/{x['pid']}") and "zombie" not in open(f"/proc/{x['pid']}/status").read().lower()]
    msgs = [x["speaker"] for x in T if x["kind"] == "message"]
    check("Stop mid-sequence keeps the finished bubble, cancels the seat thinking and the seats waiting",
          r.get("ok") and not g2.get("running") and msgs == ["producer"] and len(made) == 2 and not alive
          and any("Stopped by Grace. 5 seats cancelled" in x.get("text", "") for x in T), (r, msgs, [m["seat"] for m in made], alive, [x.get("text") for x in T]))
    check("the turn is closed with turn_end after Stop", (T[-1].get("meta") or {}).get("event") == "turn_end" and T[-1]["meta"].get("cancelled"), T[-1])
    stop_server()


def t_ui_static():
    h = open(os.path.join(PIPE, "bin", "ui.html"), encoding="utf-8").read()
    i = h.index('<nav id="tabs">')
    check("Room tab button comes first", h.index('data-tab="room"', i) < h.index('data-tab="story"', i))
    js = h[h.index("<script>\nconst $=") + 8:h.rindex("</script>")]
    jf = os.path.join(TMP, "ui.js")
    open(jf, "w", encoding="utf-8").write(js)
    if shutil.which("node"):
        r = subprocess.run(["node", "--check", jf], capture_output=True, text=True)
        check("ui.html script parses (node --check)", r.returncode == 0, r.stderr)
    check("passed line says 'passed (repeat)' for a repeat", "passed (repeat)" in h and "p.meta.repeat" in h)
    new = open(os.path.join(SRC, "bin", "room.py"), encoding="utf-8").read()
    check("no em dash used as punctuation in room.py strings", "—" not in new.replace("(?<!—)\\s*—\\s*(?!—)", "").replace("破折号 (——)", ""))


def main():
    setup_copy()
    print(f"test copy: {TMP}\n")
    try:
        for t in (t_syntax, t_check, t_ask, t_forced, t_loop, t_noschema, t_timeout, t_order, t_pass, t_read_dirs, t_limit, t_cap, t_pack_cli, t_named,
                  t_cap_protect, t_dedupe, t_markup, t_budget, t_brevity, t_server, t_stop_and_restart, t_stop_mid_sequence, t_ui_static,
                  t_ui_brevity):
            try:
                t()
            except Exception as e:
                import traceback
                check(f"{t.__name__} raised", False, traceback.format_exc())
                stop_server()
    finally:
        stop_server()
    bad = [n for n, ok in RESULTS if not ok]
    print(f"\n{len(RESULTS) - len(bad)} passed, {len(bad)} failed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
