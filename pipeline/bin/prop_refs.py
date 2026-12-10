#!/usr/bin/env python3
"""Recurring prop references used by Studio's still and video requests."""
import hashlib
import os
import re
from pathlib import Path

from studio_files import take_lock, write_bytes, write_yaml


class PropReferenceError(ValueError):
    pass


def registered(scene):
    return [row for row in (scene or {}).get("recurring_props") or [] if isinstance(row, dict) and row.get("id")]


def names_for(prop):
    return {str(name).strip().casefold() for name in [prop["id"], *(prop.get("aliases") or [])] if str(name).strip()}


def visible_props(scene, shot):
    explicit = {str(ref).partition(":")[0].strip().casefold() for ref in shot.get("refs") or []}
    offscreen = {str(name).strip().casefold() for name in shot.get("offscreen_props") or []}
    description = " ".join(str(shot.get(key) or "") for key in ("subject_action", "set")).casefold()
    for prop in registered(scene):
        names = names_for(prop)
        if names & offscreen:
            continue
        for alias in names:
            # Chinese names can occur within unspaced prose. Latin IDs must match whole words.
            pattern = re.escape(alias)
            if alias.isascii():
                pattern = r"(?<!\w)" + pattern + r"(?!\w)"
            if alias in explicit or re.search(pattern, description):
                yield prop
                break


def registered_names(scene):
    return {name for prop in registered(scene) for name in names_for(prop)}


def links_for(scene, shot):
    return [str(prop["id"]) for prop in visible_props(scene, shot)]


def scene_for(directory, shot):
    import blocking
    return next((scene for key, scene in blocking.load_scenes(directory).items()
                 if str(key) == str(shot.get("scene"))), None)


def is_prop_reference(role):
    return str(role).startswith("approved recurring prop reference for ")


def resolve_props(directory, scene, shot):
    refs = []
    for prop in visible_props(scene, shot):
        master = prop.get("master") or {}
        path = Path(directory) / master.get("file", "") if isinstance(master, dict) else Path(directory)
        digest = master.get("sha256") if isinstance(master, dict) else None
        if (not isinstance(master, dict) or master.get("approved") is not True or not path.is_file()
                or (digest and hashlib.sha256(path.read_bytes()).hexdigest() != digest)):
            raise PropReferenceError(f"{shot['id']}: approve an intact reference for recurring prop {prop['id']} before generating.")
        refs.append((str(path), f"approved recurring prop reference for {prop['id']}: match the object's shape, material, colour and scale"))
    return refs


def record_links(directory, links):
    """Persist derived links on the authoring rows; never use cached links to decide visibility."""
    import lgc

    path = Path(directory) / "shots.yaml"
    if not path.is_file():
        return
    if not any(links.values()):
        existing = lgc.yload(path) or {}
        if not any("prop_links" in row for row in existing.get("shots") or [] if isinstance(row, dict)):
            return
    with take_lock(path):
        document = lgc.yload(path) or {}
        changed = False
        for row in document.get("shots") or []:
            if not isinstance(row, dict) or row.get("id") not in links:
                continue
            names = links[row["id"]]
            if names and row.get("prop_links") != names:
                row["prop_links"] = names
                changed = True
            elif not names and "prop_links" in row:
                del row["prop_links"]
                changed = True
        if changed:
            write_yaml(path, document, recover=True)


def _image_data(path):
    from PIL import Image

    try:
        with Image.open(path) as image:
            ext = {"PNG": ".png", "JPEG": ".jpg", "WEBP": ".webp"}.get(image.format)
            image.verify()
    except (OSError, ValueError) as exc:
        raise PropReferenceError(f"Unreadable prop reference: {path}") from exc
    if not ext:
        raise PropReferenceError("Choose a PNG, JPEG or WebP prop reference.")
    return Path(path).read_bytes(), ext


def set_reference(directory, scene_id, prop_id, source, *, approved, expected=None):
    """Copy the exact image into a content-addressed master before recording its approval state."""
    import lgc

    path = Path(directory) / "scenes.yaml"
    data, ext = _image_data(source)
    digest = hashlib.sha256(data).hexdigest()
    relative = f"masters/prop-{digest}{ext}"
    with take_lock(path):
        doc = lgc.yload(path) or {}
        scene = next((s for s in doc.get("scenes") or [] if str(s.get("id", s.get("scene"))) == str(scene_id)), None)
        prop = next((p for p in registered(scene) if str(p["id"]) == str(prop_id)), None)
        if prop is None:
            raise PropReferenceError(f"Scene {scene_id} has no recurring prop named {prop_id}.")
        old = prop.get("master")
        if isinstance(old, dict) and old.get("approved") is True and old.get("file") != relative:
            raise PropReferenceError(f"{prop_id}: the first approved reference is locked.")
        if expected is not None and old != expected:
            raise PropReferenceError(f"{prop_id}: the reference changed. Reopen it before approving.")
        if expected is not None and (old.get("file") != relative or old.get("sha256") != digest):
            raise PropReferenceError(f"{prop_id}: the reference image changed. Choose a new candidate.")
        out = Path(directory) / relative
        out.parent.mkdir(parents=True, exist_ok=True)
        if not out.is_file():
            write_bytes(out, data)
        elif out.read_bytes() != data:
            raise PropReferenceError(f"{prop_id}: the stored reference is damaged.")
        prop["master"] = {"file": relative, "approved": approved, "sha256": digest}
        write_yaml(path, doc, recover=True)
    return str(out)


def main():
    import argparse
    import blocking
    import images
    import lgc

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project")
    parser.add_argument("scene")
    parser.add_argument("prop")
    parser.add_argument("action", choices=("use-still", "generate", "approve"))
    parser.add_argument("file", nargs="?")
    parser.add_argument("--run", action="store_true", help="submit the quoted dedicated generation")
    args = parser.parse_args()
    d, p, shots, _, takes, media = lgc.load(args.project)
    scene = next((s for key, s in blocking.load_scenes(d).items() if str(key) == args.scene), None)
    prop = next((r for r in registered(scene) if str(r["id"]) == args.prop), None)
    if not prop:
        parser.error(f"Scene {args.scene} has no recurring prop named {args.prop}.")
    try:
        if args.action == "use-still":
            source = images.resolve(d, p["_stills_v"], args.file or "")
            approved = [
                (images.resolve(d, p["_stills_v"], s[key]), s.get(digest_key))
                for s in shots if str(s.get("scene")) == args.scene
                for key, digest_key in (("keeper_still", "start_image_sha1"), ("end_frame_file", "end_image_sha1"))
                if s.get(key) and s.get("status") != "cut"
            ]
            if not any(os.path.realpath(path) == os.path.realpath(source) and
                       (not digest or lgc._sha1(path) == digest) for path, digest in approved):
                raise PropReferenceError("Choose a current approved start or end still from this scene.")
            print(set_reference(d, args.scene, args.prop, source, approved=True))
        elif args.action == "approve":
            record = prop.get("master") or {}
            source = Path(d) / record.get("file", "")
            if not args.file or os.path.realpath(args.file) != os.path.realpath(source):
                raise PropReferenceError(f"Review this candidate and pass its exact path to approve: {source}")
            print(set_reference(d, args.scene, args.prop, source, approved=True, expected=record))
        else:
            prompt = str(prop.get("description") or "").strip()
            if not prompt:
                raise PropReferenceError("Give the recurring prop a description first.")
            env = lgc.env()
            model = "openai_flare"
            spec = images.still_models()[model]
            size = images.still_size(spec, "16:9")
            prompt = f"One dedicated reference photograph of this object: {prompt}. Show its full shape, material and colour clearly. No people, no text."
            cost, _ = images.estimate_still(spec, size, 0, prompt)
            import videogen
            cap = p["project"].get("budget_cap_usd")
            pending = sum(float(job.get("est_cost") or 0) for job in videogen.read_jobs(d)
                          if job.get("state") in videogen.PENDING_COST_STATES and job.get("type") != "test")
            if cap is not None and float(cap) - lgc.spend(takes) - pending < cost:
                raise PropReferenceError(f"Dedicated reference estimate ${cost:.3f} exceeds the remaining project budget.")
            if not args.run:
                print(f"Dedicated reference for {args.prop}: estimated ${cost:.3f}. Add --run to submit.")
                return
            import tempfile
            if (prop.get("master") or {}).get("approved") is True:
                raise PropReferenceError("This prop already has an approved reference. Keep that reference locked.")
            if not images.openai_key(env):
                raise PropReferenceError(images.OPENAI_KEY_MSG)
            with tempfile.TemporaryDirectory() as temp:
                for item in images.make_stills(model, spec, env, prompt, [], size, 1, cost):
                    candidate = os.path.join(temp, "candidate.png")
                    images.save_still(item, candidate)
                    out = set_reference(d, args.scene, args.prop, candidate, approved=False)
                    images.log_still(d, os.path.join(d, "takes.csv"), f"prop:{args.prop}", model, spec, size,
                                     item, out, p.get("_version"), cost, {"prompt": prompt, "references": []})
                    print(f"Candidate awaiting approval: {out}")
    except (PropReferenceError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
