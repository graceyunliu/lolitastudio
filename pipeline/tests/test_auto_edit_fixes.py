#!/usr/bin/env python3
"""Auto-edit fixes tests (2026-11-30): per-character feelings (1), one picture length from plan to file (2), the style's avoid
list (4), direction words that do something (3).   python3 tests/test_auto_edit_fixes.py   (from the pipeline folder; about 30 s)

Synthetic shots and clips in a temp folder; the deck is read from kb/craft/techniques.yaml (read only). No project under
projects/ is read or written. No paid call, no Claude call."""
import json, os, shutil, subprocess, sys, tempfile

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(SRC, "bin"), os.path.join(SRC, "tools")]
import edit_engine as E  # noqa: E402
import edit_plan as P  # noqa: E402
import techniques  # noqa: E402

TMP = tempfile.mkdtemp(prefix="autoeditfix-")
RESULTS = []
DECK = techniques.load()


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{str(detail)[:600]}]"), flush=True)


def mkclip(name, dur, color="red", size="270x480"):
    f = os.path.join(TMP, "clips", name)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    if not os.path.exists(f):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc=s={size}:r=30:d={dur}", "-pix_fmt", "yuv420p", f], check=True)
    return f


def probe_len(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).decode())


def song(bpm, length, loud):
    st = 60.0 / bpm
    return {"file": "fake.wav", "tempo": bpm, "beats": [round(i * st, 3) for i in range(int(length / st) + 1)], "duration": length, "loudest": loud}


def shots(n, each=4.0, emotions=None, scenes=None, intents=None):
    out, t = [], 0.0
    for i in range(n):
        s = {"id": f"S{i + 1:02d}", "time": [t, t + each], "beat": f"beat {i + 1}", "emotion": (emotions[i] if emotions else ""), "scene": (scenes[i] if scenes else f"place{i}"), "status": "keeper"}
        if intents and intents[i]:
            s["intent"] = intents[i]
        out.append(s)
        t += each
    return out


def material(sh, dur=None):
    return [{"clip": f"{s['id']}_v1.mp4", "shot": s["id"], "duration": dur or (s["time"][1] - s["time"][0])} for s in sh]


def run(sh, mat=None, **kw):
    return P.draft("t", "t", "", sh, mat or material(sh), {"clips": {}, "matches": []}, [], kw.pop("song", None), kw.pop("direction", ""), DECK, kw.pop("style", None), (), None, kw.pop("music", None)) if False else \
        P.draft("t", "t", "", sh, mat or material(sh), {"clips": {}, "matches": []}, [], kw.pop("song", None), kw.pop("direction", ""), DECK, kw.pop("style", None), (), kw.pop("target_s", None), kw.pop("music", None))


def segs(plan):
    return plan["draft_edit"]["segments"]


def all_moves(plan):
    return [m for sec in plan["sections"] for s in sec["shots"] for m in ([s["transition_in"]] if s["transition_in"] else []) + s["moves"]]


# ---------------------------------------------------------------- item 1
def test_feelings():
    em = [{"her": "alert", "him": "calm and quiet"}, {"her": "thrill, exhilaration", "him": "quiet certainty"}, {}, "her: quiet certainty; him: watching", {"a": "joy"}, ""]
    sh = shots(6, 4.0, em)
    p = run(sh, music=False)
    check("1: per-character emotions no longer crash the planner", p.get("status") != "empty" and len(p["sections"]) > 0)
    fl = {s["shot"]: s for sec in p["sections"] for s in sec["shots"]}
    check("1: her alert, him calm is not a conflict; every feeling is shown", "her: alert" in fl["S01"]["feeling"] and "him: calm and quiet" in fl["S01"]["feeling"]
          and not any(r["shot"] == "S01" for r in p["review"]), p["review"])
    check("1: several feelings are all used (the quiet one gives the slow push)", any(m["card"] == "breathing_push" for m in fl["S01"]["moves"]), fl["S01"]["moves"])
    check("1: a conflict (a hit against quiet) is raised for review, by shot", [r["shot"] for r in p["review"]] == ["S02"] and "opposite" in p["review"][0]["text"], p["review"])
    check("1: the conflicting shot gets a neutral move (no push, no peak entry, no burst, no flash)", not fl["S02"]["peak"]
          and not {m["card"] for m in fl["S02"]["moves"]} & {"breathing_push", "zoom_blur_burst", "punch_zoom"}
          and (fl["S02"]["transition_in"] or {}).get("card") != "white_flash", (fl["S02"]["moves"], fl["S02"]["transition_in"]))
    check("1: no feeling at all: no feeling-based move", not fl["S03"]["moves"] and not [m for m in fl["S03"]["moves"] if m["card"] == "breathing_push"])
    check("1: a plain string with 'her: ...; him: ...' is read the same way", "her: quiet certainty" in fl["S04"]["feeling"])
    sh2 = shots(5, 4.0, [""] * 5, intents=[None, None, None, "quiet and tender", None])
    p2 = run(sh2, music=False)
    f2 = {s["shot"]: s for sec in p2["sections"] for s in sec["shots"]}
    check("1: a feeling written in Studio (manual input) is used when the script has none", any(m["card"] == "breathing_push" for m in f2["S04"]["moves"]), f2["S04"]["moves"])
    sh3 = shots(3, 4.0, ["exhilaration", "", ""], intents=[None, None, None])
    sh3[0]["intent"] = "quiet and tender"
    p3 = run(sh3, music=False)
    check("1: Studio's note against the script's feeling is a conflict too", [r["shot"] for r in p3["review"]] == ["S01"], p3["review"])
    check("1: the plan card and plan.md carry the review line", "For your review" in P.render_md(p3) and "S01" in P.render_md(p3))
    check("1: a flat string behaves as before", P.bucket("wonder") == "quiet" and P.bucket("peak of the ride") == "peak" and P.bucket("") == "steady" and P.bucket({}) == "steady")


# ---------------------------------------------------------------- item 2
def test_length():
    # the engine: a 4 s clip asked for 9 s
    mkclip("A.mp4", 4)
    mkclip("B.mp4", 10)
    ed = {"base": "montage", "size": [270, 480], "fps": 30, "fade_out_s": 1.0, "end_t": 14.0,
          "segments": [{"clip": "A.mp4", "pieces": [[0, 9, 1.0]]}, {"clip": "B.mp4", "pieces": [[0, 5, 1.0]]}]}
    cd = os.path.join(TMP, "clips")
    tl = E.timeline(ed, cd)
    mp = E.render(ed, cd, os.path.join(TMP, "o1.mp4"), os.path.join(TMP, "w1"), write_map=False)
    fl = probe_len(os.path.join(TMP, "o1.mp4"))
    check(f"2 engine: timeline ({tl['length']}), render map ({mp['length']}) and the file ({fl:.2f}) agree within a frame", abs(tl["length"] - mp["length"]) < 1e-6 and abs(fl - mp["length"]) < 1 / 30 + 0.02, (tl["length"], mp["length"], fl))
    check("2 engine: the clamp is reported", mp.get("clamped") and mp["clamped"][0]["asked"] == 9 and abs(mp["clamped"][0]["has"] - 4) < 0.1, mp.get("clamped"))
    ok_ed = {"base": "montage", "size": [270, 480], "fps": 30, "segments": [{"clip": "B.mp4", "pieces": [[0, 5, 1.0]]}]}
    e2, notes = E.clamp_to_footage(json.loads(json.dumps(ok_ed)), [os.path.join(cd, "B.mp4")], [E.probe("ffprobe", os.path.join(cd, "B.mp4"))])
    check("2 engine: pieces inside their clip are left exactly as they are", e2 == ok_ed and notes == [])
    # seconds against beats
    beats = [round(i * 0.5, 3) for i in range(40)]
    sg = lambda c, pcs, **k: dict({"clip": c, "pieces": pcs, "fit": "last_piece"}, **k)
    A = [sg("A.mp4", [[0, 3, 1.0]]), sg("B.mp4", [[0, 3, 1.0]], land=6, xfade_beats=2, xfade_type="fade"), sg("B.mp4", [[3, 6, 1.0]], land=12)]
    B = [sg("A.mp4", [[0, 3, 1.0]]), sg("B.mp4", [[0, 3, 1.0]], land_t=3.0, xfade_in=1.0, xfade_type="fade"), sg("B.mp4", [[3, 6, 1.0]], land_t=6.0)]
    mk = lambda s: {"base": "montage", "size": [270, 480], "fps": 30, "fade_out_s": 1.0, "song": {"beats": beats, "duration": 9.0}, "end_t": 9.0, "segments": s}
    check("2 engine: joins written in seconds render with the same ffmpeg commands as joins written in beats",
          E.commands(mk(A), cd, "o.mp4", "w") == E.commands(mk(B), cd, "o.mp4", "w"))
    # the planner: seconds mode, no song, no target_seconds
    sh = shots(8, 6.0)
    spare = material(sh, 9.0)          # footage with room for the overlaps
    p = run(sh, spare, music=False)
    check(f"2 planner: no grid, no target: the plan adds up to the shots' own times ({p['length']} of 48 s), no crash", p["mode"] == "seconds" and abs(p["length"] - 48) < 0.05 and not p["placeholder"], p["length"])
    p = run(sh, spare, music=False, target_s=210)
    check("2 planner: target_seconds does not invent length (still 48 s)", abs(p["length"] - 48) < 0.05, p["length"])
    check("2 planner: no 120 bpm placeholder, no beats in the plan", not any("placeholder" in g or "120 bpm" in g for g in p["gaps"]) and all(s["beats"] is None for sec in p["sections"] for s in sec["shots"]))
    # short footage shortens the shot, with a plain note and an offer
    mat = material(sh, 9.0)
    mat[3]["duration"] = 3.0
    p = run(sh, mat, music=False)
    check("2 planner: shorter footage shortens the shot, with a plain note that says what to do", 43.5 < p["length"] < 45.1 and any(n.startswith("S04 has 3.0 s of picture, the plan wanted 6.0 s") and "Make a longer S04" in n for n in p["notes"]), (p["length"], p["notes"]))
    p = run(sh, music=False)
    check("2 planner: a dissolve with no spare picture shortens the shot by the overlap, with a plain note (no held frame)",
          p["length"] < 47 and any("plus 0.8 s under the dissolve, so it is shortened to 5.2 s" in n for n in p["notes"]) and not any(s.get("freeze") for s in segs(p)), (p["length"], p["notes"][:1]))
    # spare footage is an offer, never automatic
    mat = material(sh, 9.0)
    p = run(sh, mat, music=False, direction="quiet and slow")
    check("2 planner: spare footage is only an offer, even under a calm direction", abs(p["length"] - 48) < 0.05 and len(p["offers"]) == 8 and "Use Change" in p["offers"][0]["text"], (p["length"], p["offers"][:1]))
    # plan = timeline = file
    for sid in (s["id"] for s in sh):
        pass
    sh = shots(5, 4.0)
    mat = material(sh)
    mat[2]["duration"] = 2.5
    for m in mat:
        mkclip(m["clip"], m["duration"])
    p = run(sh, mat, music=False)
    de = json.loads(json.dumps(p["draft_edit"]))
    de["size"] = [270, 480]
    tl = E.timeline(de, cd)
    mp = E.render(de, cd, os.path.join(TMP, "o2.mp4"), os.path.join(TMP, "w2"), write_map=False)
    fl = probe_len(os.path.join(TMP, "o2.mp4"))
    check(f"2 e2e: plan ({p['length']} s), timeline ({tl['length']} s), render map ({mp['length']} s) and file ({fl:.2f} s) tell one length",
          abs(tl["length"] - p["length"]) < 0.06 and abs(mp["length"] - tl["length"]) < 1e-6 and abs(fl - mp["length"]) < 0.08, (p["length"], tl["length"], mp["length"], fl))
    check("2 e2e: a dissolve with no spare picture shortens the shot (no held frame), with a plain note",
          not any((s.get("freeze") or {}).get("at") == 0.0 for s in de["segments"]) and any("under the dissolve, so it is shortened to" in n for n in p["notes"]), p["notes"][:2])
    check("2 e2e: the fade out starts at the real end (length minus fade_out_s)", abs(de["end_t"] - p["length"]) < 0.01 and de["fade_out_s"] == 1.0)
    # music mode
    sh = shots(6, 4.0)
    sg_ = song(120, 24.0, [12, 20])
    p = run(sh, material(sh, 9.0), music=True, song=sg_)
    bt = sg_["beats"]
    cuts = [s["end"] for sec in p["sections"] for s in sec["shots"]][:-1]
    check("2 music: planned times fit the song, so the plan is built on them and every cut sits on a beat", p["mode"] == "music" and all(min(abs(c - b) for b in bt) < 0.01 for c in cuts) and abs(p["length"] - 24) < 0.05, (p["mode"], cuts))
    sh2 = shots(6, 4.0)
    for i, s in enumerate(sh2):
        s["time"] = [s["time"][0] + 0.0, s["time"][1] + 0.0]
    sg2 = song(128, 24.0, [12, 20])       # 0.469 s beats: 4.0 s cuts are off by up to a quarter beat
    p = run(sh2, material(sh2, 9.0), music=True, song=sg2)
    off = [s["end"] for sec in p["sections"] for s in sec["shots"]][:-1]
    dist = [min(abs(c - b) for b in sg2["beats"]) for c in off]
    check("2 music: a cut within tolerance snaps to its beat; one too far keeps the plan's time and the card says how far",
          p["mode"] == "music" and all(d < 0.01 for d in dist if d < 0.15) and sum(1 for n in p["notes"] if "off the beat" in n) == sum(1 for d in dist if d >= 0.01), (dist, p["notes"]))
    sh3 = shots(6, 4.0)
    p = run(sh3, music=True, song=song(120, 10.0, [4, 8]))
    check("2 music: old project whose shot times do not match the song keeps today's allocation, with a note", p["mode"] == "legacy" and any("add up to 24 s and the song section is 10 s" in n for n in p["notes"]), p["notes"])
    p = run(sh3, music=True)
    check("2 music: a music video with no song file plans on its own times, and says so", p["mode"] == "seconds" and any("no song file with beats" in n for n in p["notes"]))
    p = run(sh3, music=False, song=song(120, 24.0, [12, 20]))
    check("2 mode: a video that is not a music video never snaps to beats, even when a song is around", p["mode"] == "seconds")
    mkclip("S06_v1.mp4", 4)
    sh4 = shots(6, 4.0)
    mat = material(sh4, 9.0)
    mat[1]["duration"] = 2.2
    p = run(sh4, mat, music=True, song=sg_)
    cuts = [s["end"] for sec in p["sections"] for s in sec["shots"]]
    check("2 music: a shortened shot ends on the last beat inside its footage; the film gets shorter, every cut stays on a beat",
          p["length"] < 24 and all(min(abs(c - b) for b in bt) < 0.01 for c in cuts[:-1]) and any("S02 has 2.2 s" in n for n in p["notes"]), (p["length"], cuts, p["notes"]))


# ---------------------------------------------------------------- item 4
def test_avoid():
    em = ["wonder", "quiet", "tender", "peak of the fight", "joy", "power", "awe", "calm", "thrill", "released"]
    sh = shots(10, 4.0, em, scenes=["a", "a", "b", "b", "c", "c", "d", "d", "e", "e"])
    bad = []
    for st in ("xianxia", "wuxia", "modern", None):
        for dirn in ("", "the Douyin feel", "quiet and slow"):
            p = run(sh, music=False, style=st, direction=dirn)
            used = {m["card"] for m in all_moves(p)} | {c for s in segs(p) for c in s["moves"]}
            bad += [(st, dirn, c) for c in used if P.lean(DECK, st, c) == "avoid"]
    check("4: in every style, with every direction, no move or join is one the style's avoid list names", not bad, bad)
    p = run(sh, music=False, style="wuxia", direction="the Douyin feel")
    check("4: 武侠 has no white flash between shots (no flash_in), and says why", not any("flash_in" in s for s in segs(p)) and any("闪白 white flash is a no for 武侠" in n for n in p["notes"]), p["notes"])
    pk = [s for sec in p["sections"] for s in sec["shots"] if s["peak"]][0]
    check("4: 武侠 energetic: the burst inside the peak shot stays", any(m["card"] == "zoom_blur_burst" for m in pk["moves"]) and (pk["transition_in"] or {}).get("card") == "cut_on_action", (pk["moves"], pk["transition_in"]))
    p = run(sh, music=False, style="modern")
    check("4: 现代 has no white flash either", not any("flash_in" in s for s in segs(p)))
    p = run(sh, music=False, style="xianxia")
    check("4: 仙侠 (flash allowed) still gets its one white flash into the peak", sum(1 for s in segs(p) if "flash_in" in s) == 1)
    src = open(os.path.join(SRC, "bin", "edit_plan.py"), encoding="utf-8").read()
    check("4: the planner holds no avoid list of its own", "memory_dissolve" not in src and "colour_split" not in src)


# ---------------------------------------------------------------- item 3
def test_direction():
    sh = shots(10, 6.0, ["wonder", "quiet", "joy", "awe", "peak thrill", "power", "calm", "tender", "awe", "quiet"],
               scenes=["a", "a", "b", "b", "c", "c", "d", "d", "e", "e"])
    mat = material(sh, 9.0)
    base = run(sh, mat, music=False, style="xianxia")
    calm = run(sh, mat, music=False, style="xianxia", direction="quiet and slow")
    x0 = [s.get("xfade_in", 0) for s in segs(base)]
    x1 = [s.get("xfade_in", 0) for s in segs(calm)]
    check("3: 'quiet and slow' changes the plan (it used to be identical)", segs(base) != segs(calm))
    check("3: calm joins are longer dissolves (total overlap grows)", sum(x1) > sum(x0) and sum(1 for x in x1 if x) > sum(1 for x in x0 if x), (sum(x0), sum(x1)))
    cm = {c for s in segs(calm) for c in s["moves"]}
    check("3: calm has no flash, punch or burst, and no step print", not (cm & {"white_flash", "punch_zoom", "zoom_blur_burst", "step_print"}) and not any(k in s for s in segs(calm) for k in ("flash_in", "punch", "burst", "step_print")), cm)
    sig = calm["signature"]
    first = calm["sections"][0]["shots"][0]["shot"]
    check("3: calm signature is a freeze (or none) and never on shot 1", sig is None or (sig["card"] == "time_freeze" and sig["shot"] != first), sig)
    check("3: the calm peak is held with a slow push", any(m["card"] == "breathing_push" for s in calm["sections"] for x in s["shots"] if x["peak"] for m in x["moves"]))
    check("3: the length stays the plan's (spare picture is an offer, not automatic)", abs(calm["length"] - base["length"]) < 0.05)
    check("3: the card echoes the direction at the top", calm["direction_echo"].startswith('Your direction: "quiet and slow"') and "soft dissolves" in calm["direction_echo"], calm["direction_echo"])
    odd = run(sh, mat, music=False, style="xianxia", direction="make it sparkle")
    check("3: an unknown direction is said plainly, defaults used", "did not recognise a direction word" in odd["direction_echo"] and segs(odd) == segs(base))
    check("3: Chinese pace words reach the same planner rules", P.direction_read("節奏緊湊")["energy"]
          and P.direction_read("不要太快，慢一点")["calm"])
    cue = P.direction_read("故友但立场不同")
    check("3: a relationship direction is understood without inventing a pace",
          "old friends on opposing sides" in cue["echo"] and not cue["energy"] and not cue["calm"])
    both = run(sh, mat, music=False, style="xianxia", direction="fast and quiet")
    check("3: energy wins when both appear", any("burst" in s or "punch" in s for s in segs(both)))
    sh2 = shots(10, 6.0)
    c2 = run(sh2, music=False, direction="calm")
    check("3: no 70 bpm placeholder anywhere", not any("70 bpm" in json.dumps(c2) for _ in [0]) and "song" not in c2["draft_edit"])


def test_motion():
    fixture = os.path.join(SRC, "tests", "fixtures", "edit-plan-2026-12-01", "changfengyao-s04-motion.json")
    with open(fixture, encoding="utf-8") as file:
        chase = json.load(file)
    pieces, got = P.pick_pieces([(0, chase["duration"])], 3.7, chase["peaks"][0]["t"],
                               motion=chase["rows"], dead=chase["dead"])
    start, end, _ = pieces[0]
    check("motion: S04 holds both strongest peaks and starts outside a dead span",
          got == 3.7 and start <= 6 < 7.3 <= end
          and all(not lo <= start < hi for lo, hi in chase["dead"]), pieces)
    parts, _ = P.pick_pieces([(0.9, 4), (5.0, 8.5)], 9, dead=[(0.7, 2.7), (4.9, 5.4)])
    check("motion: every piece in a fragmented shot starts outside the still portions",
          [p[0] for p in parts] == [2.7, 5.4], parts)
    sh = shots(4, 7)
    sh[2]["story_peak"] = True
    sh[0]["time"] = [0, 3]
    mat = material(sh, 9.0)
    measurements = {mat[0]["clip"]: {"median_change": 2}, mat[1]["clip"]: {"median_change": 16}}
    plan = P.draft("t", "t", "", sh, mat, {"clips": measurements}, [], song(120, 16, [6, 10]), "", DECK, None)
    by_shot = {shot["shot"]: shot["beats"] for group in plan["sections"] for shot in group["shots"]}
    check("motion: legacy mode gives the longer, more active shot more beats",
          plan["mode"] == "legacy" and by_shot["S02"] > by_shot["S01"], by_shot)


def main():
    for f in (test_feelings, test_length, test_avoid, test_direction, test_motion):
        print(f"\n== {f.__name__}")
        f()
    print(f"\n{sum(RESULTS)} passed, {len(RESULTS) - sum(RESULTS)} failed")
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(0 if all(RESULTS) else 1)


if __name__ == "__main__":
    main()
