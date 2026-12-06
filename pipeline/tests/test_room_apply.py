#!/usr/bin/env python3
"""Room cards tests (2026-11-28, docs/specs/room-apply-2026-11-28/): a seat's proposal becomes a card under its bubble;
Grace applies, undoes or dismisses it; make cards only open Studio's windows. Stand-in claude (tests/fixtures/fake_claude,
replay mode): no real Claude call, no paid call, no network.

    TMPDIR=/tmp python3 tests/test_room_apply.py        (from the pipeline folder)

Everything runs in a throwaway copy under the temp folder: the pipeline code copied file by file (shutil, never links),
the hand-made team files, and one test project made by `lgc.py init` with its own shots.yaml, bible and tiny stills.
No real project is read for writing; nothing in pipeline/projects or pipeline/team is changed.
"""
import json, os, shutil, signal, socket, subprocess, sys, tempfile, time, urllib.error, urllib.request

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp(prefix="roomapply-")
PIPE = os.path.join(TMP, "pipeline")
HOME = os.path.join(TMP, "home")
FAKE = os.path.join(PIPE, "tests", "fixtures", "fake_claude")
LOG = os.path.join(TMP, "fake.log")
PROMPTS = os.path.join(TMP, "prompts")
REPLAY = os.path.join(TMP, "replay.json")
PID = "applytest"
PD = os.path.join(PIPE, "projects", PID)
RESULTS = []
SRV, PORT = None, None
PNG = __import__("base64").b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFBQIAX8jx0gAAAABJRU5ErkJggg==")

SHOTS = """shots:
- id: S01
  time: [0, 4]
  beat: she lays a path of light
  framing: MWS, 35mm
  camera: 'pull back and rise'
  subject_action: she lifts one hand
  set: 'still water at dawn'
  refs: [girl]
  motion_prompt: Slow arc around the pair as she raises the fox-fire.
  status: planned
- id: S02
  time: [4, 8]
  beat: the leap
  camera: 'side follow'
  subject_action: she leaps
  motion_prompt: The camera tracks her leap from the side.
  set: [yaoshui, dawn]
  status: planned
- id: S03
  time: [8, 12]
  beat: dusk on the hill
  subject_action: they climb
  motion_prompt: They climb a hill path walking east.
  status: planned
- id: S04
  time: [12, 16]
  beat: night lanterns
  subject_action: he kindles the ember
  motion_prompt: He opens his hand and an ember glows.
  notes: first note
  status: planned
"""
BIBLE = "# Girl\n\nCostume: a red robe with a gold sash and vermilion ribbons.\n\nHair: black, two side buns.\n"


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"\n      {str(detail)[:1500]}"))


def setup():
    os.makedirs(os.path.join(PIPE, "projects"))
    os.makedirs(HOME)
    for d in ("bin", "rules", "templates", "tests"):
        shutil.copytree(os.path.join(SRC, d), os.path.join(PIPE, d), ignore=shutil.ignore_patterns("__pycache__"), symlinks=False)
    os.makedirs(os.path.join(PIPE, "docs"))
    shutil.copy(os.path.join(SRC, "docs", "DECISIONS.md"), os.path.join(PIPE, "docs", "DECISIONS.md"))
    for d in ("library", "kb/craft", "kb/shenmei"):
        os.makedirs(os.path.join(TMP, d))
    os.makedirs(os.path.join(PIPE, "team"))
    for f in ("roster.yaml", "house-rules.md", "presets.yaml", "settings.yaml", "claude-settings.json"):
        if os.path.exists(os.path.join(SRC, "team", f)):
            shutil.copy(os.path.join(SRC, "team", f), os.path.join(PIPE, "team", f))
    shutil.copytree(os.path.join(SRC, "team", "cards"), os.path.join(PIPE, "team", "cards"))
    import yaml
    s = yaml.safe_load(open(os.path.join(SRC, "team", "settings.yaml")))
    s["max_speakers"] = None
    yaml.safe_dump(s, open(os.path.join(PIPE, "team", "settings.yaml"), "w"), allow_unicode=True, sort_keys=False)
    open(os.path.join(PIPE, ".env"), "w").write("CF_API_TOKEN=fake-not-a-secret\n")
    subprocess.run([sys.executable, "bin/lgc.py", "init", PID, "--title", "Apply test", "--format", "music_video"], cwd=PIPE, check=True, capture_output=True)
    open(os.path.join(PD, "shots.yaml"), "w", encoding="utf-8").write(SHOTS)
    os.makedirs(os.path.join(PD, "bibles"), exist_ok=True)
    open(os.path.join(PD, "bibles", "girl.md"), "w", encoding="utf-8").write(BIBLE)
    os.makedirs(os.path.join(PD, "structure"), exist_ok=True)
    open(os.path.join(PD, "structure", "stills-check-2026-11-28.md"), "w").write("| S01 | start gpt1 | x | **KEEP** |\n")
    open(os.path.join(PD, "groups.yaml"), "w").write("groups:\n- {id: B01, shots: [S01, S02], anchor: S01}\n")
    st = os.path.join(PD, "media", "stills")
    os.makedirs(st, exist_ok=True)
    for n in ("S01_start_gpt1.png", "S02_start_gpt1.png"):
        open(os.path.join(st, n), "wb").write(PNG)
    open(os.path.join(PD, "jobs.jsonl"), "a").write(json.dumps({"shot": "S01", "state": "done", "file": "S01_v1.mp4"}) + "\n")
    rm = os.path.join(PD, "room")
    os.makedirs(rm, exist_ok=True)
    open(os.path.join(rm, "room.yaml"), "w").write("listening: [cinematographer, producer]\n")


def env(**kw):
    e = dict(os.environ)
    e.update({"HOME": HOME, "LGC_CLAUDE": FAKE, "FAKE_CLAUDE_LOG": LOG, "FAKE_PROMPT_DIR": PROMPTS, "PYTHONDONTWRITEBYTECODE": "1"})
    e.pop("ANTHROPIC_API_KEY", None)
    e.update(kw)
    return e


def room_cli(*args, **kw):
    r = subprocess.run([sys.executable, "bin/room.py"] + list(args), cwd=PIPE, env=env(**kw), capture_output=True, text=True, timeout=180)
    return r.returncode, r.stdout + r.stderr


def py(code):
    """Run code in the copy with bin/ on the path; returns its JSON output."""
    r = subprocess.run([sys.executable, "-c", "import sys, json; sys.path.insert(0, 'bin')\n" + code], cwd=PIPE, env=env(),
                       capture_output=True, text=True, timeout=120)
    if r.returncode:
        raise RuntimeError(r.stderr[-2000:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def lines():
    f = os.path.join(PD, "room", "room.jsonl")
    return [json.loads(l) for l in open(f, encoding="utf-8")] if os.path.exists(f) else []


def shot(sid):
    import yaml
    return next(x for x in yaml.safe_load(open(os.path.join(PD, "shots.yaml"), encoding="utf-8"))["shots"] if x["id"] == sid)


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def start_server():
    global SRV, PORT
    PORT = free_port()
    SRV = subprocess.Popen([sys.executable, "bin/lgc.py", "ui", PID, "--port", str(PORT), "--no-open"], cwd=PIPE, env=env(FAKE_MODE="replay", FAKE_REPLAY=REPLAY),
                           stdout=open(os.path.join(TMP, "server.log"), "a"), stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(100):
        try:
            http("GET", "/api/fp")
            return
        except Exception:
            time.sleep(0.1)
    raise RuntimeError("server did not start: " + open(os.path.join(TMP, "server.log")).read()[-2000:])


def stop_server():
    if SRV and SRV.poll() is None:
        os.killpg(SRV.pid, signal.SIGTERM)
        SRV.wait(10)


def http(method, path, body=None, ctype="application/json", origin="same"):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}{path}", data=data, method=method)
    if data is not None and ctype:
        req.add_header("Content-Type", ctype)
    if origin == "same":
        req.add_header("Origin", f"http://127.0.0.1:{PORT}")
    elif origin:
        req.add_header("Origin", origin)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


# ------------------------------------------------------------------ unit: normalize and check
def t_unit():
    r = py("""import roomapply as A
n = A.normalize({"kind": "Edit_Text", "args": {"shot_id": "S01", "field": "Motion Prompt", "new_text": "x"}, "why": "w"})
n2 = A.normalize({"kind": "update", "args": {"shots": ["S02"], "field": "action", "value": "y", "again": True}})
n3 = A.normalize({"kind": "clip", "args": {"shot": "S03", "force": True}})
c = lambda p: A.check("applytest", p)
out = {"n": n, "n2": n2, "n3": n3,
 "ok": c({"kind": "edit", "args": {"shot": "S01", "field": "motion_prompt", "text": "Rack focus from her fox-fire to his face."}, "why": "untested"}),
 "noshot": c({"kind": "edit", "args": {"shot": "S14", "field": "camera", "text": "x"}})[1],
 "badfield": c({"kind": "edit", "args": {"shot": "S01", "field": "status", "text": "keeper"}})[1],
 "listfield": c({"kind": "edit", "args": {"shot": "S02", "field": "set", "text": "x"}}),
 "textset": c({"kind": "edit", "args": {"shot": "S01", "field": "set", "text": "still water at dawn, thin mist"}})[0],
 "same": c({"kind": "edit", "args": {"shot": "S01", "field": "motion_prompt", "text": "Slow arc around  the pair as she raises the fox-fire."}})[1],
 "outside": c({"kind": "edit", "args": {"file": "../../team/house-rules.md", "find": "x", "text": "y"}})[1],
 "stillscheck": c({"kind": "edit", "args": {"file": "structure/stills-check-2026-11-28.md", "find": "KEEP", "text": "REDO"}})[1],
 "media": c({"kind": "edit", "args": {"file": "media/notes.md", "find": "a", "text": "b"}})[1],
 "notfound": c({"kind": "edit", "args": {"file": "bibles/girl.md", "find": "blue sash", "text": "red sash"}})[1],
 "twice": c({"kind": "edit", "args": {"file": "bibles/girl.md", "find": "a", "text": "b"}})[1],
 "passage": c({"kind": "edit", "args": {"file": "bibles/girl.md", "find": "a gold sash", "text": "a red sash"}}),
 "frames": c({"kind": "frames", "args": {"shot": "S02", "end": True, "n": 9, "max_cost": 99}}),
 "clips": c({"kind": "clips", "args": {"shots": ["S01", "S02"]}}),
 "beat_noid": c({"kind": "beat", "args": {"shots": ["S01"]}}),
 "beat": c({"kind": "beat", "args": {"beat": "B01"}}),
 "task": c({"kind": "task", "args": {"title": "x"}}),
 "sc": c({"kind": "stillscheck", "args": {}})}
print(json.dumps(out, default=str))""")
    check("normalize: aliases (edit_text, shot_id, 'Motion Prompt', new_text) map to edit/shot/motion_prompt/text",
          r["n"] == {"kind": "edit", "args": {"shot": "S01", "field": "motion_prompt", "text": "x"}, "why": "w"}, r["n"])
    check("normalize: one-item shots on an edit becomes shot; 'action' is subject_action; never-flags dropped",
          r["n2"]["args"] == {"shot": "S02", "field": "subject_action", "text": "y"} and r["n3"]["kind"] == "clips" and r["n3"]["args"] == {"shots": ["S03"]}, (r["n2"], r["n3"]))
    ok = r["ok"][0]
    check("check: a shot edit makes a card with label 'S01 · motion prompt' and the old text as base",
          ok and ok["label"] == "S01 · motion prompt" and ok["base"].startswith("Slow arc") and ok["why"] == "untested", r["ok"])
    check("check: unknown shot, non-text field, list field, same text are refused in plain words",
          r["noshot"] == "shot S14 does not exist" and "cannot be changed" in r["badfield"] and r["listfield"][0] is None
          and "not plain text" in str(r["listfield"][1]) and "already says that" in r["same"] and r["textset"]["label"] == "S01 · set",
          (r["noshot"], r["badfield"], r["listfield"], r["same"], r["textset"]))
    check("check: files outside the project, stills checks and media are never edited",
          "outside the project" in r["outside"] and "stills checks" in r["stillscheck"] and "never edited" in r["media"], (r["outside"], r["stillscheck"], r["media"]))
    check("check: a passage must be there exactly once", "not found" in r["notfound"] and "times" in r["twice"] and r["passage"][0]["label"] == "girl.md · passage",
          (r["notfound"], r["twice"], r["passage"]))
    fr = r["frames"][0]
    check("check: make cards carry the window's body; n capped at 4; seat flags dropped",
          fr["body"] == {"kind": "frames", "shot": "S02", "n": 4, "end": True} and fr["label"] == "End still for S02"
          and r["clips"][0]["body"] == {"kind": "clips", "shots": ["S01", "S02"]} and r["beat"][0]["label"] == "Beat take for B01"
          and r["sc"][0]["label"] == "Stills check", (r["frames"], r["clips"], r["beat"], r["sc"]))
    check("check: a beat with no beat id and other kinds (task) are only noted (no card, no reason)",
          r["beat_noid"] == [None, None] and r["task"] == [None, None], (r["beat_noid"], r["task"]))


# ------------------------------------------------------------------ a replayed turn
def t_turn():
    rep = {"cinematographer": {"reply": "I wrote the four moves as edits below; S04 rack-focuses onto his face.", "kind": "answer", "proposals": [
        {"kind": "edit", "args": {"shot": "S01", "field": "motion_prompt", "text": "Arc in while rising over the still water, cloud-sea parallax behind the pair."}, "why": "untested: watch the parallax"},
        {"kind": "edit", "args": {"shot": "S02", "field": "motion_prompt", "text": "Low skim over the water, then a side track that rises as she leaps."}, "why": "untested"},
        {"kind": "edit", "args": {"shot": "S03", "field": "motion_prompt", "text": "Follow from behind, a branch wipes the lens, then rise over the crest."}, "why": "untested"},
        {"kind": "edit", "args": {"shot": "S04", "field": "notes", "text": "Rack focus test: watch whether the pull lands on his face."}, "why": "for the first take"},
        {"kind": "edit", "args": {"shot": "S14", "field": "camera", "text": "x"}, "why": "bad"},
        {"kind": "clips", "args": {"shots": ["S01", "S02"]}, "why": "make them"}]},
        "producer": {"reply": "PASS", "proposals": [{"kind": "edit", "args": {"shot": "S01", "field": "camera", "text": "y"}, "why": "z"}]},
        "chief_of_staff": {"reply": "PASS"}}
    json.dump(rep, open(REPLAY, "w"))
    rc, out = room_cli("ask", PID, "can someone update the prompts for the clips with these new untested moves", FAKE_MODE="replay", FAKE_REPLAY=REPLAY)
    L = lines()
    tid = [x for x in L if (x.get("meta") or {}).get("event") == "turn_start"][-1]["turn"]
    T = [x for x in L if x.get("turn") == tid]
    bub = next((x for x in T if x["kind"] == "message" and x["speaker"] == "cinematographer"), None)
    cards = [x for x in T if x["kind"] == "proposal"]
    check("a turn with 4 edits and a clips proposal posts 5 cards right after the seat's bubble",
          bub and len(cards) == 5 and all(c["ref"] == bub["id"] and c["speaker"] == "cinematographer" for c in cards)
          and T.index(cards[0]) == T.index(bub) + 1, (rc, out[-1500:], [(x["kind"], x.get("text")) for x in T]))
    aside = next((x for x in T if (x.get("meta") or {}).get("event") == "aside"), {})
    check("faint line: the unusable one is named in plain words; the carded ones are not 'noted'; the passed seat's stays noted",
          "Proposal from Cinematographer could not be used: shot S14 does not exist." in aside.get("text", "")
          and "Producer, edit" in aside.get("text", "") and "Cinematographer, edit" not in aside.get("text", ""), aside.get("text"))
    check("cards carry label, new text, base and why; no raw JSON in the label",
          cards[0]["text"] == "S01 · motion prompt" and cards[0]["meta"]["base"].startswith("Slow arc") and cards[3]["text"] == "S04 · notes"
          and cards[4]["meta"]["pkind"] == "clips" and "{" not in "".join(c["text"] for c in cards), [c["text"] for c in cards])
    check("seats never wrote: shots.yaml unchanged by the turn", shot("S01")["motion_prompt"].startswith("Slow arc"), shot("S01"))
    return cards


def t_pack():
    rep = {"cinematographer": {"reply": "Noted.", "kind": "answer"}, "producer": {"reply": "PASS"}, "chief_of_staff": {"reply": "PASS"}}
    json.dump(rep, open(REPLAY, "w"))
    room_cli("ask", PID, "what is open?", FAKE_MODE="replay", FAKE_REPLAY=REPLAY)
    p = open(os.path.join(PROMPTS, "cinematographer.txt"), encoding="utf-8").read()
    check("the next pack lists the cards (open ones, then handled ones with the reason)",
          "## Proposals in this room" in p and "- open: S03 · framing (Cinematographer)" in p and "dismissed: S03 · motion prompt (Cinematographer), reason: too busy" in p,
          p[p.find("## Proposals"):p.find("## Proposals") + 800] if "## Proposals" in p else p[-800:])


# ------------------------------------------------------------------ server routes
def t_server(cards):
    import hashlib
    sha = lambda f: hashlib.sha1(open(f, "rb").read()).hexdigest()
    jobs0, takes0 = sha(os.path.join(PD, "jobs.jsonl")), (sha(os.path.join(PD, "takes.csv")) if os.path.exists(os.path.join(PD, "takes.csv")) else None)
    start_server()
    try:
        c, st = http("GET", f"/api/room?room={PID}")
        P = st.get("proposals") or {}
        check("GET /api/room: every card has a state (new)", c == 200 and all(P.get(x["id"], {}).get("state") == "new" for x in cards), P)
        seat = {"room": PID, "seat": "editor", "action": "add"}
        c, r = http("POST", "/api/room/seat", seat, origin="http://evil.example")
        check("Room roster changes reject an unrelated web origin", c == 403, (c, r))
        c, r = http("POST", "/api/room/seat", seat)
        _, st = http("GET", f"/api/room?room={PID}")
        check("Adding the Editor keeps the seat listening in this Room", c == 200 and r.get("ok")
              and "editor" in st["listening"] and "editor" in st["called_in"] and not st["running"], st["listening"])
        c, r = http("POST", "/api/room/seat", {**seat, "action": "remove"})
        _, st = http("GET", f"/api/room?room={PID}")
        check("Removing the Editor returns the seat to on call", c == 200 and r.get("ok")
              and "editor" not in st["listening"] and "editor" not in st["called_in"], st["listening"])
        c, r = http("POST", "/api/room/apply", {"room": PID, "ids": [cards[0]["id"]]}, origin="http://evil.example")
        check("apply from another site is refused (403)", c == 403, (c, r))
        c, r = http("POST", "/api/room/apply", {"room": PID, "ids": [cards[0]["id"]]}, ctype="text/plain")
        check("apply with text/plain is refused (415)", c == 415, (c, r))
        before = open(os.path.join(PD, "shots.yaml"), encoding="utf-8").read()
        c, r = http("POST", "/api/room/apply", {"room": PID, "ids": [cards[0]["id"]]})
        res = (r.get("results") or [{}])[0]
        check("apply one: the motion prompt is written through the drawer's save, and says so",
              res.get("ok") and shot("S01")["motion_prompt"].startswith("Arc in while rising") and res.get("msg") == "Applied: S01 · motion prompt. The next clip uses it.", r)
        b = os.path.join(PD, "room", "backups", cards[0]["id"], "shots.yaml")
        check("apply one: backup of shots.yaml as it was", os.path.exists(b) and open(b, encoding="utf-8").read() == before, b)
        L = lines()
        check("apply one: a proposal_update line and the Studio line 'Grace applied Cinematographer's edit: S01 · motion prompt.'",
              any(x["kind"] == "proposal_update" and x["ref"] == cards[0]["id"] and x["meta"]["state"] == "applied" for x in L)
              and any(x["speaker"] == "studio" and x["text"] == "Grace applied Cinematographer's edit: S01 · motion prompt." for x in L))
        ch = open(os.path.join(PD, "room", "changes.md"), encoding="utf-8").read()
        check("apply one: a row at the top of room/changes.md with who, why and the backup",
              "Applied: S01 · motion prompt" in ch and "Cinematographer" in ch and "untested: watch the parallax" in ch and cards[0]["id"] in ch, ch[-600:])
        c, r = http("POST", "/api/room/apply", {"room": PID, "ids": [cards[0]["id"]]})
        check("a card is applied only once", not r["results"][0]["ok"] and "already" in r["results"][0]["msg"], r)
        # stale: S02 changed in the drawer after the seat proposed
        c, r = http("POST", "/api/motion", {"shot": "S02", "text": "Grace's own words for S02."})
        c, st = http("GET", f"/api/room?room={PID}")
        p2 = st["proposals"][cards[1]["id"]]
        check("stale: a field changed since the card was made shows stale with today's text", p2.get("stale") and p2.get("now") == "Grace's own words for S02.", p2)
        c, r = http("POST", "/api/room/apply", {"room": PID, "ids": [cards[1]["id"], cards[3]["id"]]})
        R = {x["id"]: x for x in r["results"]}
        check("apply several: the stale one is not written, the other is",
              R[cards[1]["id"]]["state"] == "stale" and shot("S02")["motion_prompt"] == "Grace's own words for S02."
              and R[cards[3]["id"]]["ok"] and shot("S04")["notes"].startswith("Rack focus test"), r)
        c, r = http("POST", "/api/room/apply", {"room": PID, "ids": [cards[1]["id"]], "force": True})
        check("Apply anyway (force) writes the seat's text over today's", r["results"][0]["ok"] and shot("S02")["motion_prompt"].startswith("Low skim"), r)
        # undo
        c, r = http("POST", "/api/room/undo", {"room": PID, "id": cards[3]["id"]})
        check("undo puts the old text back and says Undone", r.get("ok") and shot("S04")["notes"] == "first note" and r["msg"] == "Undone: S04 · notes.", r)
        c, st = http("GET", f"/api/room?room={PID}")
        check("undone card state", st["proposals"][cards[3]["id"]]["state"] == "undone", st["proposals"][cards[3]["id"]])
        c, r = http("POST", "/api/motion", {"shot": "S01", "text": "Changed again after apply."})
        c, st = http("GET", f"/api/room?room={PID}")
        cu = st["proposals"][cards[0]["id"]].get("can_undo")
        c, r = http("POST", "/api/room/undo", {"room": PID, "id": cards[0]["id"]})
        check("undo refused when the field changed again since apply (nothing written)",
              cu is False and not r.get("ok") and "undo not possible" in r.get("msg", "") and shot("S01")["motion_prompt"] == "Changed again after apply.", (cu, r))
        # dismiss
        c, r = http("POST", "/api/room/dismiss", {"room": PID, "id": cards[2]["id"], "reason": "too busy for 3 s " + "x" * 200})
        c, st = http("GET", f"/api/room?room={PID}")
        d = st["proposals"][cards[2]["id"]]
        check("dismiss keeps the reason (cut to 120 characters); shots.yaml untouched", r.get("ok") and d["state"] == "dismissed"
              and d["reason"].startswith("too busy") and len(d["reason"]) == 120 and shot("S03")["motion_prompt"].startswith("They climb"), d)
        # make card
        c, r = http("POST", "/api/room/apply", {"room": PID, "ids": [cards[4]["id"]]})
        check("apply refuses a make card (it opens a window in the page)", not r["results"][0]["ok"] and r["results"][0]["state"] in ("make",), r)
        c, r = http("POST", "/api/room/started", {"room": PID, "id": cards[4]["id"], "msg": "Sent 2 clips"})
        c, st = http("GET", f"/api/room?room={PID}")
        check("started: the make card shows the window's result and a Room line", r.get("ok") and st["proposals"][cards[4]["id"]]["state"] == "started"
              and any(x["text"] == "Grace started Cinematographer's Clips for S01, S02: Sent 2 clips." for x in lines()), st["proposals"][cards[4]["id"]])
        check("no job and no take was made by any card", sha(os.path.join(PD, "jobs.jsonl")) == jobs0
              and (sha(os.path.join(PD, "takes.csv")) if os.path.exists(os.path.join(PD, "takes.csv")) else None) == takes0)
        # a file passage, written by a later turn's card
        rep = {"cinematographer": {"reply": "The sash edit is below.", "kind": "answer", "proposals": [
            {"kind": "edit", "args": {"file": "bibles/girl.md", "find": "a gold sash", "text": "a red sash"}, "why": "Grace: red, not gold"},
            {"kind": "edit", "args": {"shot": "S03", "field": "framing", "text": "MWS from behind, 35mm"}, "why": "x"},
            {"kind": "edit", "args": {"shot": "S03", "field": "framing", "text": "MWS from behind, 35mm"}, "why": "dup"}]},
            "producer": {"reply": "PASS"}, "chief_of_staff": {"reply": "PASS"}}
        json.dump(rep, open(REPLAY, "w"))
        c, r = http("POST", "/api/room/send", {"room": PID, "text": "red sash, not gold"})
        time.sleep(0.5)
        for _ in range(600):
            c, st = http("GET", f"/api/room?room={PID}&after=x")
            if not st.get("running"):
                break
            time.sleep(0.1)
        new = [x for x in lines() if x["kind"] == "proposal" and x["id"] not in {c_["id"] for c_ in cards}]
        aside = [x for x in lines() if (x.get("meta") or {}).get("event") == "aside"][-1:]
        check("a duplicate edit in the same turn gets no second card; the faint line says so",
              len(new) == 2 and aside and "Cinematographer proposed the same edit." in aside[0]["text"], ([x["text"] for x in new], aside))
        if len(new) < 2:
            print(open(os.path.join(TMP, "server.log")).read()[-1500:])
            return
        c, r = http("POST", "/api/room/apply", {"room": PID, "ids": [new[0]["id"]]})
        bt = open(os.path.join(PD, "bibles", "girl.md"), encoding="utf-8").read()
        check("passage edit applied: the one occurrence replaced, the rest of the file as it was",
              r["results"][0]["ok"] and bt == BIBLE.replace("a gold sash", "a red sash"), (r, bt))
        c, r = http("POST", "/api/room/undo", {"room": PID, "id": new[0]["id"]})
        check("passage edit undone", r.get("ok") and open(os.path.join(PD, "bibles", "girl.md"), encoding="utf-8").read() == BIBLE, r)
        # failed: the shot is written in flow style, which the drawer's line editor cannot change -> file restored
        y = open(os.path.join(PD, "shots.yaml"), encoding="utf-8").read()
        i = y.index("- id: S03")
        j = y.index("- id: S04")
        flow = y[:i] + "- {id: S03, time: [8, 12], beat: dusk on the hill, subject_action: they climb, motion_prompt: They climb a hill path walking east., status: planned}\n" + y[j:]
        open(os.path.join(PD, "shots.yaml"), "w", encoding="utf-8").write(flow)
        c, r = http("POST", "/api/room/apply", {"room": PID, "ids": [new[1]["id"]]})
        check("failed apply: 'Not applied: ... Nothing changed.' and shots.yaml is byte for byte as before",
              not r["results"][0]["ok"] and r["results"][0]["state"] == "failed" and r["results"][0]["msg"].startswith("Not applied:")
              and r["results"][0]["msg"].endswith("Nothing changed.") and open(os.path.join(PD, "shots.yaml"), encoding="utf-8").read() == flow, r)
        c, st = http("GET", f"/api/room?room={PID}")
        check("failed card state carries the reason", st["proposals"][new[1]["id"]]["state"] == "failed" and st["proposals"][new[1]["id"]].get("reason"), st["proposals"][new[1]["id"]])
        c, r = http("POST", "/api/room/apply", {"room": "../" + PID, "ids": [new[1]["id"]]})
        check("bad room id refused", c == 400, (c, r))
    finally:
        stop_server()


def t_static():
    h = open(os.path.join(PIPE, "bin", "ui.html"), encoding="utf-8").read()
    rules = open(os.path.join(PIPE, "team", "house-rules.md"), encoding="utf-8").read()
    check("page: cards, Apply all bar, Undo, Dismiss reason, the old-Studio line, no raw JSON in the card",
          all(x in h for x in ("function pCard(", "Apply all ${ids.length}", "data-pu=", "Why not? (optional)", "Restart Studio from the Dock to apply.",
                                "Changed since this was proposed. Now:", "/api/room/apply", "/api/room/started")), "")
    check("house rules: seats propose the whole new text and never say they cannot write",
          "the WHOLE new text" in rules and "never tell her a seat cannot write" in rules and "at most two actions" not in rules)
    import re
    bad = [l for l in re.findall(r'"[^"\n]*—[^"\n]*"', h)]
    check("no em dash in the page's strings", not bad, bad[:3])


def main():
    setup()
    t_unit()
    cards = t_turn()
    t_server(cards)
    t_pack()
    t_static()
    n = len(RESULTS)
    print(f"\n{sum(RESULTS)}/{n} passed" + ("" if all(RESULTS) else f", {n - sum(RESULTS)} FAILED") + f"   (copy in {TMP})")
    return 0 if all(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
