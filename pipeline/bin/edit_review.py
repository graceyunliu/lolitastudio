"""Review still strips taken from the composed preview, in output time."""
import json
import os
import subprocess
import tempfile

REMOVABLE_EFFECTS = {
    "burst": ("zoom_blur_burst", ("burst", "punch")),
    "punch": ("punch_zoom", ("punch",)),
    "flash_in": ("white_flash", ("flash_in",)),
    "light_wipe_in": ("light_leak", ("light_wipe_in",)),
    "step_print": ("step_print", ("step_print",)),
}


def frame_strips(file, timeline, plan, ffmpeg, earlier=None):
    segments = timeline["segments"]
    scenes = [section.get("scene") for section in plan.get("sections", []) for _ in section.get("shots", [])]
    moments = []
    old_segments = (earlier or {}).get("segments") or []
    for i, segment in enumerate(segments):
        if i < len(old_segments):
            old = old_segments[i]
            added = (segment["end"] - segment["land"]) - (old["end"] - old["land"])
            if old["clip"] == segment["clip"] and added > 1 / timeline["fps"]:
                moments.append((segment["end"] - added / 2, f"Added movement in segment {i + 1}", i, "lengthened"))
        if i and (len(scenes) != len(segments) or not scenes[i] or scenes[i] == scenes[i - 1]):
            moments.append((segment["land"], f"Join into segment {i + 1}", i, "join"))
        for effect in segment.get("effects", []):
            moments.append((effect["t"], effect["key"].replace("_", " "), i, effect["key"]))
    if not moments:
        return []
    qc = os.path.join(os.path.dirname(os.path.dirname(file)), "qc", os.path.splitext(os.path.basename(file))[0])
    os.makedirs(qc, exist_ok=True)
    strips = []
    for i, (t, label, segment, effect) in enumerate(sorted(moments), 1):
        if not 0 <= t < timeline["length"]:
            continue
        start = max(0, min(t - 0.2, timeline["length"] - 0.5))
        output = os.path.join(qc, f"strip-{i:02}.jpg")
        if not os.path.isfile(output):
            part = output + ".part.jpg"
            try:
                result = subprocess.run([ffmpeg, "-v", "error", "-nostdin", "-y", "-ss", f"{start:.3f}", "-i", file,
                                         "-vf", "fps=10,scale=220:-2,setsar=1,tile=5x1", "-frames:v", "1", part],
                                        capture_output=True, timeout=30)
                if result.returncode or not os.path.isfile(part):
                    continue
                os.replace(part, output)
            finally:
                if os.path.exists(part):
                    os.unlink(part)
        strips.append({"strip": i, "time": t, "start": round(start, 3), "label": label, "file": output,
                       "segment": segment, "effect": effect})
    return strips


EDITOR_CHECKS = ("pacing", "story_order", "music_fit", "continuity")

CHECKER_SCHEMA = {
    "type": "object", "properties": {
        "verdict": {"type": "string", "enum": ["pass", "fail"]},
        "summary": {"type": "string"},
        "evidence": {"type": "array", "items": {"type": "object", "properties": {
            "strip": {"type": "integer"}, "time": {"type": "number"}, "observation": {"type": "string"}},
            "required": ["strip", "time", "observation"]}},
        "blockers": {"type": "array", "items": {"type": "string"}},
    }, "required": ["verdict", "summary", "evidence", "blockers"],
}


def render_identity(path):
    try:
        stat = os.stat(path)
        return [stat.st_size, stat.st_mtime_ns]
    except OSError:
        return None


def cut_gates(round_):
    identity = round_.get("identity")
    if identity and identity != render_identity(round_["file"]):
        return {"technical": "Not run", "editor": "Not run", "approval": "Not run", "passed": False}
    check = round_.get("check") or {}
    review = round_.get("review") or {}
    editor_rows = review.get("checks") or {}
    technical = "Not run"
    if check.get("rows") and not check.get("error"):
        technical = "Fail" if check.get("fails") else "Pass"
    editor = "Not run"
    if review.get("status") == "done":
        proposal = review.get("proposal") or {}
        listed = review.get("findings") or ([proposal] if proposal else [])
        if any(f.get("blocker", True) for f in listed) or round_.get("open_notes") or any(
                editor_rows.get(key) == "fail" for key in EDITOR_CHECKS):
            editor = "Fail"
        elif all(editor_rows.get(key) in ("pass", "not_applicable") for key in EDITOR_CHECKS):
            editor = "Pass"
    approval = "Pass" if round_.get("approved") else "Not run"
    result = round_.get("checker") or {}
    separated = result.get("independent") is True and result.get("maker") != result.get("reviewer")
    checker = "Pass" if result.get("status") == "done" and result.get("verdict") == "pass" and separated else \
              "Fail" if result.get("status") == "done" and result.get("verdict") == "fail" else "Not run"
    return {"technical": technical, "editor": editor, "independent": checker, "approval": approval,
            "passed": technical == editor == approval == checker == "Pass"}


def independent_cut_check(directory, strips, timeline, maker, cut_report=None):
    """A fresh checker sees only the rendered evidence and rubric, never the maker's review."""
    import room
    if maker == "independent_checker":
        return {"status": "error", "verdict": "not_run", "maker": maker, "reviewer": "independent_checker",
                "summary": "The maker cannot check its own cut."}
    selected = sorted(strips or [], key=lambda row: (row.get("time", 0), row.get("strip", 0)))[:20]
    if not selected:
        return {"status": "error", "verdict": "not_run", "maker": maker, "reviewer": "independent_checker",
                "summary": "No frame evidence was available."}
    manifest = [{"strip": row["strip"], "time": row["time"], "label": row.get("label"), "file": row["file"]}
                for row in selected]
    system_text = ("You are an independent output checker. You did not make or revise this cut. Use only the supplied frame strips, "
                   "timeline facts, rubric and the measured cut-check report. Do not infer unseen motion or sound beyond the measured sound evidence. Every judgment cites a supplied strip and timestamp.")
    prompt = ("Check whether this rendered edit is coherent enough for Grace to review. Rubric: visual continuity across joins; readable "
              "story order; no frozen or broken frame around sampled changes; no visible artifact that makes a planned moment unreadable. "
              "Fail only for an observable blocker. Return evidence for the verdict.\n\nFrame evidence:\n"
              + json.dumps(manifest, ensure_ascii=False, indent=2) + "\n\nTimeline facts:\n"
              + json.dumps({"length": (timeline or {}).get("length"), "segments": len((timeline or {}).get("segments") or [])}, ensure_ascii=False)
              + (("\n\nMeasured cut check (six dimensions; one verdict and one concrete change per dimension):\n" + cut_report["text"]) if cut_report else ""))
    seat = {"id": "independent_checker", "name": "Independent checker", "model": None}
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".md") as system:
        system.write(system_text); system.flush()
        result = room.call_seat(seat, "task", prompt, system.name, directory, response_schema=CHECKER_SCHEMA)
    if result.get("status") != "ok":
        return {"status": "error", "verdict": "not_run", "maker": maker, "reviewer": "independent_checker",
                "summary": "The independent check did not finish."}
    missing = room.missing_successful_reads(result.get("meta"), [row["file"] for row in selected], directory)
    if missing:
        return {"status": "error", "verdict": "not_run", "maker": maker, "reviewer": "independent_checker",
                "summary": "The checker did not open every frame strip.", "missing": [os.path.basename(path) for path in missing]}
    artifact = result.get("artifact") or {}
    offered = {row["strip"]: row["time"] for row in selected}
    evidence = artifact.get("evidence") or []
    valid = [row for row in evidence if row.get("strip") in offered and abs(float(row.get("time", -999)) - float(offered[row["strip"]])) < 0.05]
    if not valid or len(valid) != len(evidence) or (artifact.get("verdict") == "fail" and not artifact.get("blockers")):
        return {"status": "error", "verdict": "not_run", "maker": maker, "reviewer": "independent_checker",
                "summary": "The checker returned a verdict without valid frame evidence."}
    return {"status": "done", "verdict": artifact["verdict"], "summary": artifact["summary"], "evidence": valid,
            "blockers": artifact.get("blockers") or [], "maker": maker, "reviewer": "independent_checker", "independent": maker != "independent_checker"}


def frame_manifest(frames):
    """(text for the Editor, every sheet path it must open) from a round's frame evidence (editing.md section 0c)."""
    cut = frames.get("cut") or {}
    paths, lines = [], []
    full = frames.get("mode") == "full"
    lines.append("Frame sheets for this cut (complete and in order; open every one). " +
                 ("This is the first finished cut, so every decoded frame is on a sheet, numbered and timed on its tile."
                  if full else "This is a later revision of a cut whose full-frame review is done, so the sheets show 2 frames a second; each tile still carries its source frame number."))
    for k, sheet in enumerate(cut.get("sheets") or [], 1):
        paths.append(sheet["file"])
        lines.append(f'Sheet {k}: frames {sheet["first_frame"]} to {sheet["last_frame"]} ({sheet["t0"]:.2f} to {sheet["t1"]:.2f} s): {sheet["file"]}')
    read = cut.get("read") or []
    lines.append("Scan findings, read against the rendered timeline. A frame difference or a brightness spike only marks where to look; "
                 "you decide whether each is an intended cut, an effect or a defect. Outlines on the tiles: magenta = jump, orange = still run, red = flash.")
    lines += [f'- {r["verdict"].upper()} at {r["time"]:.2f} s, frame {r["frame"]}: {r["detail"]} ({r["why"]})' for r in read[:60]] or ["- None."]
    for clip in frames.get("clips") or []:
        lines.append(f'Source clip {os.path.basename(clip.get("file") or "")} enters editing for the first time: every one of its {clip.get("frames")} frames is on these sheets.')
        for k, sheet in enumerate(clip.get("sheets") or [], 1):
            paths.append(sheet["file"])
            lines.append(f'  Sheet {k}: frames {sheet["first_frame"]} to {sheet["last_frame"]}: {sheet["file"]}')
        lines += [f'  - {r["verdict"].upper()} at {r["time"]:.2f} s, frame {r["frame"]}: {r["detail"]}' for r in (clip.get("read") or [])[:30]]
    return "\n".join(lines), paths


def editor_review(pid, directory, strips, score, *, timeline=None, edit=None, notes=None, fight_cues=None, frames=None, cut_report=None):
    import room

    roots = [os.path.realpath(directory), *room.read_dirs()]
    visible = [s for s in strips if any(os.path.realpath(s["file"]).startswith(root + os.sep) for root in roots)]
    if strips and not visible:
        return {"status": "error", "reply": "The Room cannot read this project's preview strips."}
    frame_text, sheets = "", []
    if frames is not None:
        if not frames.get("complete"):
            return {"status": "error", "frames": {"complete": False, "mode": frames.get("mode")},
                    "reply": "Studio could not finish the frame sheets for this cut (%s). The frame review is incomplete, so the Editor review waits. Try again."
                             % (frames.get("problem") or "no reason given")}
        frame_text, sheets = frame_manifest(frames)
        if cut_report:                       # AGE-461: the joins sheets are evidence the Editor must open too
            sheets = list(sheets) + [p for p in cut_report.get("sheets") or [] if p not in sheets]
        if any(not any(os.path.realpath(f).startswith(root + os.sep) for root in roots) for f in sheets):
            return {"status": "error", "frames": {"complete": False, "mode": frames.get("mode")},
                    "reply": "The Room cannot read this project's frame sheets."}
    if room.paused():
        return {"status": "error", "reply": "Room calls are paused. Resume the Room before requesting a review."}
    editor = room.seat_map().get("editor")
    if not editor or not room.setup_status().get("ok"):
        return {"status": "error", "reply": "Set up the Editor in the Room before requesting a review."}
    usage = room.usage_today()
    if usage["cap"] is not None and usage["used"] >= usage["cap"]:
        return {"status": "error", "reply": "The Room has reached its daily call limit."}
    selected = sorted(visible, key=lambda strip: strip.get("effect") != "lengthened")[:16]
    manifest = "\n".join(f'{s["strip"]}. {s["label"]} at {s["time"]:.2f} s, frames from {s["start"]:.2f} s at 0.1 s intervals: {s["file"]}'
                         + (" [supports remove_effect]" if s.get("effect") in REMOVABLE_EFFECTS else "")
                         for s in selected)
    failures = "\n".join(f'{r["name"]}: {r["detail"]}' for r in score)
    cuts = "\n".join(
        f'{s["land"]:.2f}–{s["end"]:.2f}s {os.path.basename(s["clip"])}: {str(s.get("note") or "")[:160]}'
        for s in (timeline or {}).get("segments", []))
    pin_text = "\n".join(
        f'{n["time"]:.2f}' + (f'–{n["end"]:.2f}s' if "end" in n else 's')
        + f' {n["shot"]}: {n["text"] or n.get("answer", {}).get("detail", "")}' for n in (notes or []))
    beat_text = "\n".join(
        f"{row['start']:.2f} to {row['start'] + row['duration']:.2f} s: {row['shot']} {row['phase']} {row['speed']}".rstrip()
        for row in (fight_cues or [])[:100])
    fight_reference = ""
    if fight_cues is not None:
        guide = os.path.join(room.LGC_HOME, "kb", "craft", "fight-rhythm.md")
        fight_reference = (f"\n\nRead the fight timing guide at {guide}. Say if you could not read it. "
                           "Compare the intended beat-map timings to the exact cut timing above. "
                           "Use the frame strips and timing as evidence for what actually appears in the cut.\n"
                           + (beat_text or "No usable rows were found in the project's fight beat map."))
    has_music = bool(edit.get("audio") or edit.get("song")) if edit else None
    has_grid = bool(edit and (edit.get("song") or {}).get("beats"))
    music_status = "unknown" if has_music is None else "present" if has_music else "none"
    prompt = ("Review this exact cut using its sampled frames, edit timing and scorecard. "
              "Assess pacing, story order, music fit, and continuity. Say what the evidence supports. "
              'Return an edit_gate proposal with args containing "pacing", "story_order", "music_fit", and "continuity". '
              'Each value must be "pass", "fail" or "not_run". Use not_run where the evidence is insufficient. '
              "You cannot hear audio or watch continuous motion from frame strips. "
              "Beat timing can support a music-fit finding when a grid is present. "
              "Cite a numbered strip or a time in your reply. Report EVERY blocker you can see in this one pass, "
              "not just the worst: return one proposal per blocker (up to 6), each of kind \"edit_review\", "
              "and name each in your reply. Do not hold a problem back for a later review. Each proposal has args "
              '{"strip": <number>, "change": "<specific edit>", '
              '"action": "remove_effect" or "review_only", "blocker": true or false}. Use remove_effect only for the effect marked removable. '
              "Grace chooses when to make another version. Treat pinned notes as feedback for this cut.\n\n"
              + (frame_text + "\n\nLook at the frames on every sheet, not only the outlined ones, and name the frame number of anything "
                 "you report (a still photo inside a shot, a one-frame flash, a cut that lands late).\n\n" if frame_text else "")
              + ("Cut check measurements (kb/craft/quality-gates.md section 2). Studio measured; you judge. Each FLAG names a time and a change; "
                 "confirm or drop each from the frames, and open the joins sheets listed:\n" + cut_report["text"] + "\n\n" if cut_report else "")
              + f"Frame strips:\n{manifest or 'None.'}\n\nEdit timing:\n{cuts or 'Unavailable.'}\n\n"
              f"Music: {music_status}\nScorecard:\n{failures or 'No failures recorded.'}\n\n"
              f"Pinned notes:\n{pin_text or 'None.'}\n\n"
              + fight_reference)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".md") as system:
        system.write(room.system_prompt(pid, edit_gate=True) + "\n" + room.card_text(editor))
        system.flush()
        result = room.call_seat(editor, "task", prompt, system.name, directory, room=pid)
    if result["status"] not in ("ok", "pass"):
        return {"status": "error", "reply": "The Editor review did not finish. Try again from the scorecard."}
    evidence_available = "tool_evidence" in (result.get("meta") or {})
    missing_reads = room.missing_successful_reads(result.get("meta"), [s["file"] for s in selected] + sheets, directory) if evidence_available else []
    if missing_reads:
        missing_sheets = [path for path in missing_reads if path in sheets]
        return {"status": "error", "reply": ("The Editor did not open every frame sheet, so the frame review is incomplete. Try the review again."
                                              if missing_sheets else "The Editor did not successfully open every frame strip. Try the review again."),
                "missing": [os.path.basename(path) for path in missing_reads],
                **({"frames": {"complete": False, "mode": frames.get("mode"), "required": len(sheets), "opened": len(sheets) - len(missing_sheets)}}
                   if frames is not None else {})}
    review = {"status": "done", "reply": str(result.get("reply") or "No issue raised.")[:1200],
              "strips_offered": len(selected), "strips_available": len(strips)}
    if frames is not None:
        review["frames"] = {"complete": True, "mode": frames.get("mode"), "required": len(sheets), "opened": len(sheets),
                            "verified": evidence_available, "cut_sheets": len((frames.get("cut") or {}).get("sheets") or []),
                            "clips_reviewed": [os.path.basename(c.get("file") or "") for c in frames.get("clips") or []],
                            "to_inspect": sum(1 for r in (frames.get("cut") or {}).get("read") or [] if r["verdict"] == "inspect")}
    review["checks"] = {key: "not_run" for key in EDITOR_CHECKS}
    if has_music is False:
        review["checks"]["music_fit"] = "not_applicable"
    by_number = {s["strip"]: s for s in selected}
    for proposal in result.get("proposals") or []:
        args = proposal.get("args")
        if not isinstance(args, dict):
            continue
        if proposal.get("kind") == "edit_gate":
            for key in EDITOR_CHECKS:
                if key == "music_fit" and not has_grid and args.get(key) == "pass":
                    continue
                if args.get(key) in ("pass", "fail", "not_run") and review["checks"][key] != "not_applicable":
                    review["checks"][key] = args[key]
            continue
        if proposal.get("kind") != "edit_review":
            continue
        strip = args.get("strip")
        change = args.get("change")
        if type(strip) is int and strip in by_number and isinstance(change, str) and change.strip():
            found = {"strip": strip, "time": by_number[strip]["time"], "change": " ".join(change.split())[:500],
                     "action": "remove_effect" if args.get("action") == "remove_effect" else "review_only"}
            if type(args.get("blocker")) is bool:
                found["blocker"] = args["blocker"]
            review.setdefault("findings", []).append(found)
    # Every finding is kept; "proposal" stays the one Studio can build (a removable effect first), so the
    # Make Editor's version button works as before. The gate reads all findings.
    found_all = review.get("findings") or []
    if found_all:
        review["proposal"] = next((f for f in found_all if f["action"] == "remove_effect"), found_all[0])
    return review


def revised_edit(edit, strips, proposal):
    """Apply only a removable effect tied to the selected round's sampled frame."""
    if proposal.get("action") != "remove_effect":
        return None
    strip = next((s for s in strips if s["strip"] == proposal["strip"]), {})
    index, effect = strip.get("segment"), strip.get("effect")
    segments = edit["segments"]
    if type(index) is not int or not 0 <= index < len(segments) or effect not in REMOVABLE_EFFECTS:
        return None
    original = segments[index]
    if not original.get(effect):
        return None
    card, keys = REMOVABLE_EFFECTS[effect]
    if effect == "punch" and original.get("burst"):
        card, keys = REMOVABLE_EFFECTS["burst"]
    changed = {k: v for k, v in original.items() if k not in keys}
    changed["moves"] = [move for move in original.get("moves", []) if move != card]
    return {**edit, "segments": [*segments[:index], changed, *segments[index + 1:]]}
