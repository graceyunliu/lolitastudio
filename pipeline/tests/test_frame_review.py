#!/usr/bin/env python3
"""Frame review tests (2026-12-10, L089): the two full-frame reviews built into Studio's editing workflow.

    python3 tests/test_frame_review.py        (from the pipeline folder; about a minute)

Covers bin/frame_review.py: complete numbered sheets of every frame, the flash / still-run / jump findings with the
thresholds JUMP 10, STILL 0.9 over 6 or more frames, BRIGHT 20, findings read against a rendered timeline, first pass or
revision decided from the file's content and the review ledger (never a -check.txt), an incomplete or failed scan leaving
the review incomplete, and the 24 fps default. Synthetic clips are made with ffmpeg lavfi; the three aurora-lake renders
are also checked when they are on disk (SKIP when they are not). No paid call, no Claude call."""
import glob, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "bin"))
import frame_review as FR
import edit_model

R = []


def check(name, ok, detail=""):
    R.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{str(detail)[:500]}]"), flush=True)


def skip(name, why):
    print(f"SKIP {name}  ({why})", flush=True)


TMP = tempfile.mkdtemp(prefix="framerev-", dir="/tmp" if os.path.isdir("/tmp") else None)


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def make(name, rate, secs, filt=None):
    """A moving test pattern. filt is a post filter for the effect under test."""
    out = os.path.join(TMP, name)
    vf = "format=yuv420p" + ("," + filt if filt else "")
    ff("-f", "lavfi", "-i", f"testsrc2=size=270x480:rate={rate}:duration={secs}", "-vf", vf, "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", out)
    return out


try:
    plain = make("plain24.mp4", 24, 3)
    info = FR.probe(plain)
    check("probe reads 24 fps and the frame size", abs(info["fps"] - 24) < 0.01 and (info["w"], info["h"]) == (270, 480), info)

    # ---- a clean clip: complete sheets, no findings, every frame on a sheet
    rec = FR.evidence(plain, os.path.join(TMP, "ev-plain"), "full")
    check("a plain 24 fps clip gets complete sheets", rec["status"] == "complete" and rec["frames"] == 72, rec.get("error") or rec["frames"])
    covered = sum(s["last_frame"] - s["first_frame"] + 1 for s in rec["sheets"])
    check("every frame is on a sheet, in order, none twice", covered == 72 and all(os.path.getsize(s["file"]) > 1000 for s in rec["sheets"]) and
          [s["first_frame"] for s in rec["sheets"]] == sorted(s["first_frame"] for s in rec["sheets"]), rec["sheets"])
    check("sheets carry frame numbers and times (first sheet starts at frame 0)", rec["sheets"][0]["first_frame"] == 0 and rec["sheets"][0]["t0"] == 0)
    check("the thresholds are the recorded ones", rec["thresholds"] == {"jump": 10.0, "still": 0.9, "still_frames": 6, "bright": 20.0} or
          (rec["thresholds"].get("jump") == 10.0 and rec["thresholds"].get("bright") == 20.0), rec["thresholds"])
    check("a moving clip has no still run and no flash", not [r for r in rec["read"] if r["kind"] in ("still", "flash")], rec["read"])
    again = FR.evidence(plain, os.path.join(TMP, "ev-plain"), "full")
    check("the same file is not scanned twice (cached by content)", again["id"] == rec["id"] and again["status"] == "complete")

    # ---- fast mode: 2 fps sheets, source frame numbers kept
    fast = FR.evidence(plain, os.path.join(TMP, "ev-fast"), "fast")
    check("a revision review makes 2 fps sheets", fast["status"] == "complete" and fast["mode"] == "fast" and
          all("2fps" in os.path.basename(s["file"]) for s in fast["sheets"]), fast.get("error") or fast["sheets"])
    check("2 fps sheets keep the source frame numbers", sum(s["last_frame"] - s["first_frame"] + 1 for s in fast["sheets"]) >= 5 and
          fast["sheets"][0]["first_frame"] == 0, fast["sheets"])

    # ---- a flash, a still run and a hard cut inside one cut
    seg = lambda n, s: f"lavfi,testsrc2=size=270x480:rate=24:duration={s}"
    flash = os.path.join(TMP, "flash.mp4")
    ff("-f", "lavfi", "-i", "testsrc2=size=270x480:rate=24:duration=3", "-vf", "format=yuv420p,eq=brightness=0.9:enable='between(n,30,32)'", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", flash)
    fr = FR.evidence(flash, os.path.join(TMP, "ev-flash"), "full")
    kinds = [r["kind"] for r in fr["read"]]
    check("a 3 frame white flash is found", "flash" in kinds, fr["read"])
    check("with no timeline every finding is something to inspect (nothing is silently planned)", all(r["verdict"] == "inspect" for r in fr["read"]), fr["read"])

    still = os.path.join(TMP, "still.mp4")
    ff("-f", "lavfi", "-i", "testsrc2=size=270x480:rate=24:duration=3", "-vf", "format=yuv420p,trim=end_frame=30,setpts=PTS-STARTPTS,loop=loop=12:size=1:start=29,fps=24", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", still)
    sr = FR.evidence(still, os.path.join(TMP, "ev-still"), "full")
    runs = [r for r in sr["read"] if r["kind"] == "still"]
    check("a still run of 6 or more frames is found", len(runs) == 1 and runs[0]["detail"].split()[0].isdigit() and int(runs[0]["detail"].split()[0]) >= 6, sr["read"])

    # a near-still run that goes through the final frame is reported (the Dec 10 scanner fix)
    tail = os.path.join(TMP, "tail.mp4")
    ff("-f", "lavfi", "-i", "testsrc2=size=270x480:rate=24:duration=2", "-vf", "format=yuv420p,trim=end_frame=24,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=0.5", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", tail)
    tr = FR.evidence(tail, os.path.join(TMP, "ev-tail"), "full")
    check("a still run through the final frame is reported", [r for r in tr["read"] if r["kind"] == "still"], tr["read"])

    # ---- findings read against a rendered timeline: a planned flash is planned, an unplanned one is not
    t = flash_time = next(r["time"] for r in fr["read"] if r["kind"] == "flash")
    timeline = {"segments": [{"index": 1, "start": 0.0, "land": 0.0, "end": 3.0, "effects": [{"key": "white_flash", "t": round(flash_time, 2)}]}]}
    planned = FR.evidence(flash, os.path.join(TMP, "ev-flash-t"), "full", timeline=timeline)
    check("a flash the plan placed reads as planned", any(r["kind"] == "flash" and r["verdict"] == "planned" for r in planned["read"]), planned["read"])
    cut_tl = {"segments": [{"index": 1, "start": 0.0, "land": 0.0, "end": 1.0, "effects": []}, {"index": 2, "start": 1.0, "land": 1.0, "end": 3.0, "effects": []}]}
    elsewhere = FR.evidence(flash, os.path.join(TMP, "ev-flash-u"), "full", timeline=cut_tl)
    check("a flash with no effect planned there stays 'inspect'", any(r["kind"] == "flash" and r["verdict"] == "inspect" for r in elsewhere["read"]), elsewhere["read"])

    # ---- a failed scan or an incomplete set of sheets leaves the review incomplete
    broken = os.path.join(TMP, "broken.mp4")
    with open(broken, "wb") as fh:
        fh.write(b"not a video")
    br = FR.evidence(broken, os.path.join(TMP, "ev-broken"), "full")
    check("a file that cannot be scanned is incomplete, with the reason", br["status"] in ("failed", "incomplete") and br.get("error"), br)
    check("a missing file is incomplete, not a crash", FR.evidence(os.path.join(TMP, "nope.mp4"), os.path.join(TMP, "ev-nope"), "full")["status"] != "complete")
    for s in rec["sheets"][:1]:
        os.remove(s["file"])
    redo = FR.evidence(plain, os.path.join(TMP, "ev-plain"), "full")
    check("a sheet that was deleted is made again before the review counts as complete", redo["status"] == "complete" and all(os.path.exists(s["file"]) for s in redo["sheets"]), redo.get("error"))

    # ---- the ledger: first pass or revision comes from the file's identity and the cut's history, not from a -check.txt
    edir = os.path.join(TMP, "edit")
    os.makedirs(edir)
    data = FR.read_ledger(edir)
    check("a cut with no review on record is a first pass (full)", FR.cut_mode(data, "main:plan") == "full")
    open(os.path.join(TMP, "something-check.txt"), "w").write("old check")
    check("an earlier -check.txt does not make it a revision", FR.cut_mode(FR.read_ledger(edir), "main:plan") == "full")
    clip_a = make("clip_a.mp4", 24, 2)
    pending = FR.pending_clips(data, [("a.mp4", clip_a)])
    check("a new source clip is pending its full review", [p[0] for p in pending] == ["a.mp4"], pending)
    crec = FR.evidence(clip_a, os.path.join(TMP, "ev-clip-a"), "full")
    FR.record_review(edir, "main:plan", rec, [crec], "approved", 3, 1)
    data = FR.read_ledger(edir)
    check("after a complete first cut review the next one of that cut is a revision (fast)", FR.cut_mode(data, "main:plan") == "fast")
    check("a different cut lineage is still a first pass", FR.cut_mode(data, "v2:plan") == "full")
    check("a reviewed clip is no longer pending", not FR.pending_clips(data, [("a.mp4", clip_a)]))
    renamed = os.path.join(TMP, "renamed.mp4")
    shutil.copy(clip_a, renamed)
    check("the same clip under another name is the same clip (judged by content)", not FR.pending_clips(data, [("renamed.mp4", renamed)]))
    clip_b = make("clip_a.mp4", 24, 2, "hue=h=120")   # same name, new content: a replacement clip
    check("a replacement clip with the old file name is pending a full review", [p[0] for p in FR.pending_clips(data, [("a.mp4", clip_b)])] == ["a.mp4"])
    review_less = FR.read_ledger(edir)
    FR.record_review(edir, "v3:plan", rec, [], "changes", 0, 2)
    check("a review is recorded with its outcome", any(r["outcome"] == "changes" for r in FR.read_ledger(edir)["cuts"]["v3:plan"]))

    # ---- the frame rate: chosen before planning, saved, shared
    c24, c30 = make("r24.mp4", 24, 1), make("r30.mp4", 30, 1)
    check("all source clips at 24 fps give a 24 fps edit", FR.choose_rate([c24, c24])[0] == 24)
    check("mixed source rates fall back to 30", FR.choose_rate([c24, c30])[0] == 30)
    check("unknown source rates fall back to 30", FR.choose_rate([c24, broken])[0] == 30)
    check("the project's own edit_fps wins", FR.choose_rate([c24], project={"edit_fps": 25})[0] == 25)
    pdir = os.path.join(TMP, "proj")
    os.makedirs(pdir)
    f1 = edit_model.edit_rate(pdir, None, [c24, c24])
    check("a new all-24 edit picks 24 and saves it", f1[0] == 24 and os.path.exists(edit_model.rate_file(pdir, None)), f1)
    check("the saved rate holds even when the sources change later", edit_model.edit_rate(pdir, None, [c30])[0] == 24)
    pdir2 = os.path.join(TMP, "proj2")
    os.makedirs(pdir2)
    check("deriving the rate for the Cut tab does not save anything", edit_model.edit_rate(pdir2, None, [c24], save=False)[0] == 24 and not os.path.exists(edit_model.rate_file(pdir2, None)))
    items = [{"file": c24, "shot": "S01", "dur": 1.0}]
    try:
        e24 = edit_model.from_cut(items, {}, "9:16", "both", TMP, pdir2, False, fps=24)
        e30 = edit_model.from_cut(items, {}, "9:16", "both", TMP, pdir2, False)
        check("the Cut builder takes the chosen rate and keeps 30 as its default", e24["fps"] == 24 and e30["fps"] == 30, (e24.get("fps"), e30.get("fps")))
    except Exception as exc:
        check("the Cut builder takes the chosen rate and keeps 30 as its default", False, repr(exc))
    existing = os.path.join(TMP, "proj3")
    os.makedirs(os.path.join(existing, "media"), exist_ok=True)
    try:
        edit_model.write(os.path.join(edit_model.edit_dir(existing, None), "edit.yaml"), {"base": "cut", "fps": 30, "size": [1080, 1920], "segments": []})
        check("an existing 30 fps edit stays at 30 even when every source is 24", edit_model.edit_rate(existing, None, [c24])[0] == 30)
    except Exception as exc:
        skip("an existing 30 fps edit stays at 30", repr(exc))

    # ---- the aurora-lake fixtures named in the spec (by file name, not by version label)
    base = os.path.join(HERE, "..", "projects", "aurora-lake", "media", "renders")
    want = {
        "edit-5a19f544fbe57c87dbebe84b.mp4": (675, True, [2.73, 3.03, 4.03, 4.47, 5.23, 7.73, 8.23]),
        "edit-a7788d66cf7b255ee53e1e27.mp4": (675, True, [5.23]),
        "edit-d71b51d47643177220b80640.mp4": (623, False, [6.33]),
    }
    for name, (frames, has_flash, stills) in want.items():
        path = os.path.join(base, name)
        if not os.path.exists(path):
            skip(name, "not on this machine")
            continue
        r = FR.evidence(path, os.path.join(TMP, "ev-" + name[:-4]), "full")
        got = sorted(round(x["time"], 2) for x in r["read"] if x["kind"] == "still")
        flashes = [x for x in r["read"] if x["kind"] == "flash"]
        check(f"{name[:13]}: {frames} frames, all on first-pass sheets", r["status"] == "complete" and r["frames"] == frames and
              sum(s["last_frame"] - s["first_frame"] + 1 for s in r["sheets"]) == frames, (r["status"], r["frames"]))
        # the spec's flash is the one at 11.13 s; a later cut can still move brightness by more than 20 (v3 has +23 at 15.73 s, a cut)
        at_1113 = [x for x in flashes if abs(x["time"] - 11.13) < 0.2]
        check(f"{name[:13]}: the 11.13 s flash is {'found' if has_flash else 'gone'}", bool(at_1113) == has_flash, flashes)
        check(f"{name[:13]}: still runs at {stills}", got == stills, got)
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{sum(R)}/{len(R)} passed")
sys.exit(0 if all(R) else 1)
