"""Score an auto-cut preview using its rendered timeline and the approved plan."""
from statistics import median


def score(edit, timeline, plan, duration, export):
    rows = []

    def row(name, passed, detail):
        rows.append({"name": name, "state": "review" if passed is None else ("pass" if passed else "fail"),
                     "detail": detail})

    segments = timeline["segments"]
    frame = 1 / timeline["fps"]
    beats = (edit.get("song") or {}).get("beats") or []
    if len(beats) >= 2:
        lengths = [b - a for a, b in zip(beats, beats[1:])]
        period = median(lengths)
        grid = beats + [(a + b) / 2 for a, b in zip(beats, beats[1:])]
        cuts = [s["land"] for s in segments[1:]]
        on_grid = sum(min(abs(t - beat) for beat in grid) <= frame + 0.001 for t in cuts)
        row("Beat lock", on_grid == len(cuts), f"{on_grid} of {len(cuts)} cuts within one frame of the grid.")
        outside = [str(i + 1) for i, s in enumerate(segments)
                   if not 2 * period - frame <= s["end"] - s["land"] <= 12 * period + frame]
        row("Shot lengths", not outside, "Outside 2 to 12 beats: " + ", ".join(outside) if outside else "Within 2 to 12 beats.")
    else:
        for name in ("Beat lock", "Shot lengths in beats"):
            rows.append({"name": name, "state": "not applicable", "detail": "This edit has no beat grid."})

    groups = plan.get("sections") or []
    budget_issues, signatures = [], 0
    index = 0
    for section in groups:
        effects = 0
        recipes = set()
        for shot in section.get("shots") or []:
            segment = edit["segments"][index] if index < len(edit["segments"]) else {}
            index += 1
            for move in shot.get("moves") or []:
                if move.get("card") not in (segment.get("moves") or []):
                    continue
                if move.get("by") == "signature":
                    signatures += 1
                elif move.get("recipe") in ("impact", "fight_timing"):
                    recipes.add(move["recipe"])
                else:
                    effects += 1
        if effects + len(recipes) > 1:
            budget_issues.append(section.get("name") or "Unnamed section")
    if groups:
        row("Effect budget", not budget_issues and signatures <= 1,
            ("Over budget: " + ", ".join(budget_issues) + ". " if budget_issues else "") +
            f"{signatures} signature moves. Limit: one signature per film and one other effect per section.")
    else:
        row("Effect budget", None, "The approved plan has no section data.")

    opening = any(e["key"] in ("flash", "flash_in", "flash_out", "impact_frame") and e["t"] < frame
                  for s in segments for e in s.get("effects", []))
    row("Opening flash", not opening, "Flash on the first frame." if opening else "No planned flash on the first frame.")
    missing = [r.get("label") or r["shot"] for r in plan.get("repairs", [])
               if not any(s.get("shot") == r["shot"] and f"{r['flaw']}: {r['words']}" in (s.get("repair") or "")
                          for s in edit["segments"])]
    row("Repairs named", not missing, "Missing repair notes: " + ", ".join(missing) if missing else "All planned repairs are named.")
    gaps = plan.get("gaps") or []
    row("Footage gaps", not gaps, " ".join(gaps) if gaps else "The plan reports no missing footage.")
    target = (edit.get("song") or {}).get("duration") or plan.get("target") or plan.get("length")
    if duration is not None and target:
        row("Rendered duration", abs(duration - float(target)) <= frame + 0.01,
            f"Rendered {duration:.2f} s. Target {float(target):.2f} s.")
    else:
        row("Rendered duration", None, "A rendered duration or target is unavailable.")
    row("Preview export check", bool(export.get("rows")) and not export.get("fails") and not export.get("error"),
        export.get("error") or f"{export.get('fails', 0)} failed. {export.get('warns', 0)} warnings.")
    row("Effects clear of faces", None, "Needs visual review.")
    row("Same-scene joins", None, "Needs visual review.")
    return rows


def opening_revision(edit):
    """Drop just the explicit opening flash. All timing and sources stay the same."""
    first = edit["segments"][0]
    if not first.get("flash_in") and first.get("flash") not in ("white", "blue"):
        return None
    clean = {key: value for key, value in first.items() if key not in ("flash", "flash_in")}
    clean["moves"] = [move for move in first.get("moves", []) if move != "white_flash"]
    return {**edit, "segments": [clean, *edit["segments"][1:]]}
