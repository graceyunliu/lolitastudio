#!/usr/bin/env python3
"""One scene per call, with repair rounds, saved problem rows, and a check across scene joins (AGE-445, Dec 10).

Built once and used by two steps: the Staging director's step (one staging sheet per scene) and the shot plan
(one scene's shots per call). This file knows nothing about either step. The caller passes four small functions:

    make(sid)                    -> (piece, error)      one scene's first draft; error is None or a short text
    check(sid, piece)            -> [problem, ...]      a problem is a string or a tuple whose LAST item is its text
    repair(sid, piece, rows, n)  -> (piece, error)      rows are only the failing lines; n is the round, 1 or 2 (or "join")
    progress(i, total, sid, st)  -> None                optional; st is "first draft", "repair 1", "repair 2", "joins"
    record(row)                  -> None                optional; each saved row, so a run that dies keeps what it found

    result = run_scenes(scene_ids, make, check, repair, progress=..., record=...)

result = {"pieces": {sid: piece}, "left": {sid: [problem text]}, "errors": {sid: text}, "rows": [row], "order": [sid]}

Rules: a scene whose first draft fails does not stop the others (it is listed under errors). A scene is repaired at
most `rounds` times (default 2), and only the failing lines go back. Then the joins between neighbouring scenes are
checked (join_problems below); a scene that fails a join gets one more repair, labelled "join". Whatever is still
wrong is left in `left`, grouped by scene, never dropped. A row is {"scene", "stage", "problems": [text], "count"},
written after every check, so the first pass (45 rows on Dec 10) is no longer lost when the repair rounds finish.

Joins (join_problems(scenes)): the order of `scenes` is the story's order. Only fields that are present are checked, so
older projects are unaffected.
  costume   scene.costume = {cast id: look}. A cast member in two neighbouring scenes in a different look needs
            scene.costume_change = {cast id: why} on the later scene, or the look is the same.
  props     a recurring prop in two neighbouring scenes: the earlier scene's last state (its last state_changes
            new_state, else initial_state) is the later scene's initial_state.
  connection scene.connection = {how: <one of CONNECTIONS>, note: text} on every scene after the first that shares
            cast with the one before. Required only with require_connection=True; checked whenever present.
"""
import json
import os

import studio_files

CONNECTIONS = ("continuous", "time_jump", "place_jump", "flashback", "match_cut", "sound_bridge")


def text_of(problem):
    return str(problem[-1] if isinstance(problem, (tuple, list)) and problem else problem)


def _dict(x):
    return x if isinstance(x, dict) else {}


def _sid(scene, fallback):
    for key in ("id", "scene"):
        if isinstance(scene.get(key), (str, int)) and not isinstance(scene.get(key), bool):
            return str(scene[key])
    return str(fallback)


def _props(scene):
    rows = scene.get("recurring_props")
    out = {}
    for p in rows if isinstance(rows, list) else []:
        if isinstance(p, dict) and isinstance(p.get("id"), str):
            out[p["id"]] = p
    return out


def _last_state(prop):
    changes = prop.get("state_changes")
    for c in reversed(changes if isinstance(changes, list) else []):
        if isinstance(c, dict) and str(c.get("new_state") or "").strip():
            return str(c["new_state"]).strip()
    return str(prop.get("initial_state") or "").strip()


def join_problems(scenes, require_connection=False):
    """-> [(scene id, 'J1' costume | 'J2' props | 'J3' connection, 'must', text)] for the LATER scene of each bad join."""
    scenes = [(_sid(s, i), s) for i, s in enumerate(scenes or [], 1) if isinstance(s, dict)]
    out = []
    for (a_id, a), (b_id, b) in zip(scenes, scenes[1:]):
        shared = sorted(set(_dict(a.get("cast"))) & set(_dict(b.get("cast"))))
        ca, cb, why = _dict(a.get("costume")), _dict(b.get("costume")), _dict(b.get("costume_change"))
        for who in shared:
            if who in ca and who in cb and str(ca[who]).strip() != str(cb[who]).strip() and not str(why.get(who) or "").strip():
                out.append((b_id, "J1", "must", f"{who} wears '{cb[who]}' here and wore '{ca[who]}' in scene {a_id}; "
                            f"keep the look, or say why it changed under costume_change: {{{who}: ...}}"))
        pa, pb = _props(a), _props(b)
        for pid in sorted(set(pa) & set(pb)):
            before, after = _last_state(pa[pid]), str(pb[pid].get("initial_state") or "").strip()
            if before and after and before != after:
                out.append((b_id, "J2", "must", f"recurring prop {pid} ends scene {a_id} as '{before}' and starts scene {b_id} as '{after}'; "
                            "make the two match, or put the change in a scene's state_changes"))
        conn = b.get("connection")
        if conn is None:
            if require_connection and shared:
                out.append((b_id, "J3", "must", f"say how scene {b_id} follows scene {a_id} (they share {', '.join(shared)}): "
                            f"connection {{how, note}} with how one of: {', '.join(CONNECTIONS)}"))
            continue
        how = conn.get("how") if isinstance(conn, dict) else None
        if not (isinstance(how, str) and how in CONNECTIONS):
            out.append((b_id, "J3", "must", f"connection is {how!r}; choose how one of: {', '.join(CONNECTIONS)}"))
        elif how == "continuous" and not shared:
            out.append((b_id, "J3", "must", f"scene {b_id} is continuous with scene {a_id} but they share nobody; "
                        "name who carries over in cast, or choose another how"))
    return out


def run_scenes(scene_ids, make, check, repair, progress=None, record=None, rounds=2, joins=None, workers=1):
    """See the module text. `joins(pieces_in_order)` -> join rows (default: none); pass
    lambda pieces: join_problems(pieces) when each piece is a scene dict."""
    ids = [str(s) for s in scene_ids]
    result = {"pieces": {}, "left": {}, "errors": {}, "rows": [], "order": ids}
    total = len(ids)

    import threading
    lock = threading.RLock()

    def note(i, sid, stage):
        if progress:
            with lock:
                progress(i, total, sid, stage)

    def save(sid, stage, texts):
        row = {"scene": sid, "stage": stage, "count": len(texts), "problems": texts}
        with lock:
            result["rows"].append(row)
            if record:
                record(row)

    def run_rounds(i, sid, piece, found, start=1):
        for n in range(start, rounds + 1):
            if not found:
                break
            note(i, sid, f"repair {n}")
            fixed, error = repair(sid, piece, found, n)
            if error:
                result["errors"][sid] = f"repair {n} did not finish ({error})"
                break
            piece = fixed
            found = list(check(sid, piece) or [])
            save(sid, f"after repair {n}", [text_of(p) for p in found])
        return piece, found

    def one(i, sid):
        note(i, sid, "first draft")
        piece, error = make(sid)
        if error or piece is None:
            with lock:
                result["errors"][sid] = str(error or "no result")
            return
        found = list(check(sid, piece) or [])
        save(sid, "first draft", [text_of(p) for p in found])
        piece, found = run_rounds(i, sid, piece, found)
        with lock:
            result["pieces"][sid] = piece
            if found:
                result["left"][sid] = [text_of(p) for p in found]

    # Dec 11 (tester): two scenes took 11 to 13 minutes one after the other; scenes are independent until the joins, so they run side by side.
    if workers and workers > 1 and len(ids) > 1:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=min(workers, len(ids))) as pool:
            for f in [pool.submit(one, i, sid) for i, sid in enumerate(ids, 1)]:
                f.result()
        result["pieces"] = {s: result["pieces"][s] for s in ids if s in result["pieces"]}      # the scenes' own order, however they finished
    else:
        for i, sid in enumerate(ids, 1):
            one(i, sid)

    if joins and len(result["pieces"]) > 1:
        ordered = [result["pieces"][s] for s in ids if s in result["pieces"]]
        rows = list(joins(ordered) or [])
        bad = {}
        for r in rows:
            bad.setdefault(str(r[0]), []).append(r)
        for i, sid in enumerate(ids, 1):
            if sid not in bad:
                continue
            save(sid, "joins", [text_of(r) for r in bad[sid]])
            note(i, sid, "joins")
            fixed, error = repair(sid, result["pieces"][sid], bad[sid], "join")
            if error:
                result["errors"][sid] = f"join repair did not finish ({error})"
                result["left"].setdefault(sid, []).extend(text_of(r) for r in bad[sid])
                continue
            result["pieces"][sid] = fixed
        again = list(joins([result["pieces"][s] for s in ids if s in result["pieces"]]) or [])
        for r in again:
            result["left"].setdefault(str(r[0]), []).append(text_of(r))
        if again:
            save("(joins)", "after join repair", [text_of(r) for r in again])
    return result


def save_rows(task_dir, rows, name="repair-rows.jsonl"):
    """Write the saved rows next to the task, one JSON line each, so a run that ends badly can still be read."""
    os.makedirs(task_dir, exist_ok=True)
    path = os.path.join(task_dir, name)
    studio_files.write_text(path, "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))
    return path


def appender(task_dir, name="repair-rows.jsonl"):
    """A `record` function that appends each row as it is found."""
    os.makedirs(task_dir, exist_ok=True)
    path = os.path.join(task_dir, name)

    def record(row):
        studio_files.append_jsonl(path, row)
    return record
