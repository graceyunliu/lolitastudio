"""Floor plans and cut connections (Dec 7, 罗真与杨也, 23:41 to 23:52: the opening cut from an empty gallery to her at a painting
to a different hall with him in it, and nothing in the plan said which room each shot was in or how the camera got between
them). The deterministic half: the plan is checked for completeness and for cuts that cannot read."""
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bin"))
import geography as G

HOME = {"id": 1, "floor_plan": {"rooms": [{"id": "gallery", "name": "gallery", "look": "white walls, glass wall, concrete floor"},
                                           {"id": "hall", "name": "hall", "look": "classical hall, arches, skylight"}],
                                "doors": [{"a": "gallery", "b": "hall", "via": "archway"}]}}
ONE = {"id": 2, "floor_plan": {"rooms": [{"id": "hall2", "name": "flat hall", "look": "narrow hall, brown doors"}], "doors": []}}


def shot(i, room, conn=None, move="static", scene=1, framing="MS", **kw):
    s = {"id": i, "scene": scene, "room": room, "camera_move": move, "framing": framing, "emotion": {}}
    if conn:
        s["connection"] = conn
    s.update(kw)
    return s


def msgs(scenes, shots):
    return [(a, b) for a, b in G.lint(scenes, shots)]


def has(res, sid, frag):
    return any(a == sid and frag in b for a, b in res)


def check_room_master_paths():
    import json
    from io import BytesIO
    from PIL import Image
    import images
    import lgc
    import stillsjob

    with TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "inbox").mkdir()
        gallery, hall = root / "gallery.png", root / "hall.png"
        gallery.touch()
        hall.touch()
        project = {"project": {"modules": ["dialogue"]}}
        scene = {"id": 1, "floor_plan": {"rooms": [
            {"id": "gallery", "master": "S01"},
            {"id": "hall", "master": {"file": str(hall), "approved": True}},
        ]}}
        source = shot("S01", "gallery", keeper_still=str(gallery), camera_setup="wide")
        targets = [shot(f"S0{i}", "hall", camera_setup="wide", decision="Keep the room.") for i in range(2, 5)]
        shots = [source, *targets]
        ctx = dict(d=directory, p=project, P={}, shots=shots, media=directory,
                   kit=None, roles={}, shot_ids=[])
        with patch("blocking.load_scenes", return_value={1: scene}), \
             patch("videogen.shot_masters", return_value=([], [])), \
             patch.object(stillsjob, "to_mac", side_effect=lambda value: value), \
             patch.object(stillsjob, "written_card", return_value="A quiet hall."), \
             patch.object(images, "layout_for", return_value=("", None)):
            for target in targets:
                refs, prompt, _ = images.frame_plan(directory, project, {}, shots, directory,
                                                     target, target["id"], "start", None, "atlas")
                assert refs == [str(hall)] and "approved room master" in prompt, (refs, prompt)
                still, error = stillsjob.build_still(ctx, target["id"] + "_start")
                assert not error and [path for path, _ in still["refs"]] == [str(hall)], (still, error)

            keys = [target["id"] + "_start" for target in targets]
            with patch.object(lgc, "load", return_value=(directory, project, shots, {}, [], directory)):
                job, *_ = stillsjob.build_job("fixture", keys)
            requests = json.loads(Path(job + ".requests.json").read_text(encoding="utf-8"))
            image = BytesIO()
            Image.new("RGB", (16, 16)).save(image, format="PNG")
            takes = str(root / "takes.csv")
            for key in keys:
                (root / "inbox" / (key + ".png")).write_bytes(image.getvalue())
            images.cmd_ingest(directory, project, directory, None, takes, shot_ids=[s["id"] for s in shots],
                              ready_files={key + ".png" for key in keys}, requests=requests)
            fake_image = {"data": image.getvalue(), "id": "stub", "cost": 0, "cost_src": "fixture"}
            with patch.object(images, "make_stills", return_value=[fake_image]) as generate:
                for target, key in zip(targets, keys):
                    images.cmd_frames(directory, project, {}, shots, directory, target["id"], "start", 1,
                                      {}, None, takes, model="atlas_flare")
                    assert generate.call_args.args[4] == [str(hall)]
                    for suffix in ("_c1", "_gpt1"):
                        record = json.loads((root / "stills" / (key + suffix + ".json")).read_text(encoding="utf-8"))
                        assert record["prompt"] and [ref["path"] for ref in record["references"]] == [str(hall)], record
            scene["floor_plan"]["rooms"][1]["master"]["approved"] = False
            target = targets[0]
            still, error = stillsjob.build_still(ctx, "S02_start")
            assert still is None and "approve a master for hall" in error, (still, error)
            try:
                images.frame_plan(directory, project, {}, shots, directory, target, "S02", "start", None, "atlas")
            except SystemExit as error:
                assert "approve a master for hall" in str(error), error
            else:
                raise AssertionError("API accepted an unapproved room plate")
            source.pop("keeper_still")
            assert images.room_reference(directory, project, directory, source, shots, "start") is None


def check_recurring_prop_paths():
    from PIL import Image
    import yaml
    import images
    import prop_refs
    import stillsjob
    import videogen

    with TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "inbox").mkdir()
        ring = root / "ring.png"
        Image.new("RGB", (4, 4), "gray").save(ring)
        scene = {"id": 1, "recurring_props": [
            {"id": "key_ring", "description": "steel ring", "room": "entry", "fixed": False, "size": "About 3 cm across", "aliases": ["key ring", "钥匙圈"]},
        ]}
        project = {"project": {"aspect_ratio": "16:9"}}
        shots = [{"id": "S01", "scene": 1, "subject_action": "Her hand pauses over the 钥匙圈"},
                 {"id": "S02", "scene": 1, "refs": ["key_ring: use the same ring"], "subject_action": "Close-up"},
                 {"id": "S03", "scene": 1, "subject_action": "An empty doorway", "set": "the key ring is on the table out of frame", "offscreen_props": ["key_ring"]}]
        for name, data in (("scenes", {"scenes": [scene]}), ("project", project), ("shots", {"shots": shots}),
                           ("groups", {"groups": [{"id": "G01", "shots": ["S03", "S01"]}]})):
            (root / (name + ".yaml")).write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
        ctx = dict(d=directory, p=project, P={}, shots=shots, media=directory, kit=None, roles={}, shot_ids=[])
        with patch.object(stillsjob, "to_mac", side_effect=lambda value: value), \
             patch.object(stillsjob, "written_card", return_value="The ring on the table."), \
             patch.object(images, "layout_for", return_value=("", None)):
            still, error = stillsjob.build_still(ctx, "S01_start")
            assert still is None and "key_ring" in error, error
            try:
                videogen.video_prop_refs(directory, "G01")
            except prop_refs.PropReferenceError as error:
                assert "key_ring" in str(error)
            else:
                raise AssertionError("The grouped video accepted a prop with no reference")
            path = prop_refs.set_reference(directory, "1", "key_ring", ring, approved=False)
            assert stillsjob.build_still(ctx, "S01_start")[0] is None
            record = yaml.safe_load((root / "scenes.yaml").read_text())["scenes"][0]["recurring_props"][0]["master"]
            prop_refs.set_reference(directory, "1", "key_ring", path, approved=True, isolated=True, expected=record)
            for s in shots[:2]:
                for provider in ("atlas", "openai"):
                    refs, prompt, _ = images.frame_plan(directory, project, {}, shots, directory, s,
                                                         s["id"], "start", None, provider)
                    assert refs == [path] and "Physical size: About 3 cm across" in prompt
                still, error = stillsjob.build_still(ctx, s["id"] + "_start")
                assert not error and [r[0] for r in still["refs"]] == [path]
                assert "Physical size: About 3 cm across" in still["refs"][0][1]
            assert stillsjob.build_still(ctx, "S03_start")[0]["refs"] == []
            assert [r[0] for r in videogen.dreamina_refs(directory, "G01")] == [path]
            assert videogen.sent_list(directory, "G01", "dreamina", None, None)[0]["path"] == path
            try:
                videogen.submit(directory, "G01", "wan3", "atlas", None, None, "A shot", 5, "720p", None,
                                {}, None, None, dry=True)
            except SystemExit as error:
                assert "cannot attach recurring prop references" in str(error)
            else:
                raise AssertionError("A video route without references accepted the prop")
            start = str(root / "start.png")
            Image.new("RGB", (4, 4), "white").save(start)
            with patch.object(videogen, "keys", return_value={"dreamina": ("bin", "seedance", 0.003, 400)}), \
                 patch.object(videogen, "dreamina_ready"), patch.object(videogen, "dreamina_rate", return_value=("Seedance", 0, 0.003)), \
                 patch.object(videogen, "dreamina_submit", return_value=("mock-prediction", {})) as send:
                videogen.submit(directory, "G01", "seedance_dreamina", "dreamina", start, None,
                                "The ring stays on the table.", 5, "720p", None, {}, None, None)
            assert [r[0] for r in send.call_args.kwargs["refs"]] == [path]
            job = next(row for row in videogen.read_jobs(directory) if row["pid"] == "mock-prediction")
            assert job["sent"][1]["path"] == path
            prop_refs.record_links(directory, {"S01": ["key_ring"], "S03": []})
            saved = yaml.safe_load((root / "shots.yaml").read_text())["shots"]
            assert saved[0]["prop_links"] == ["key_ring"] and "prop_links" not in saved[2]
            Image.new("RGB", (4, 4), "red").save(path)
            assert stillsjob.build_still(ctx, "S01_start")[0] is None


def check_recurring_prop_plan_and_verdicts():
    import prop_checks
    import stillscheck
    from copy import deepcopy

    scene = {"id": 1, "floor_plan": {"rooms": [{"id": "entry", "look": "White wall"}]}}
    rows = [{"scene": 1, "props": [
        {"id": "boxes", "room": "entry", "description": "Brown boxes", "fixed": False, "size": "About 40 cm wide", "initial_state": "on the floor",
         "state_changes": [{"shot": "S02", "new_state": "carried by Yang"}],
         "master": {"file": "invented.png", "approved": True}},
    ]}]
    scenes = prop_checks.merge_proposals({"scenes": [scene]}, rows)
    assert "master" not in scene["recurring_props"][0], scene
    scene["recurring_props"][0]["master"] = {"file": "locked.png", "approved": True}
    prop_checks.merge_proposals(scenes, rows)
    assert scene["recurring_props"][0]["master"]["file"] == "locked.png"
    start = dict(id="S01", scene=1, room="entry", time=[0, 2], refs=["boxes"], prop_states={"boxes": "on the floor"})
    move = dict(id="S02", scene=1, room="entry", time=[2, 4], refs=["boxes"], prop_states={"boxes": "carried by Yang"})
    after = dict(id="S03", scene=1, room="entry", time=[4, 6], offscreen_props=["boxes"])
    assert not prop_checks.plan_problems(scenes, [start, move, after])
    # Dec 11: a shot that does not mention a prop is taken not to show it; nothing asks for offscreen_props
    quiet = dict(after, offscreen_props=[])
    assert not prop_checks.plan_problems(scenes, [start, move, quiet])
    # the state of a shot that shows the prop is filled in by code from the last state change, replacing a wrong or missing one
    bad = dict(after, refs=["boxes"], offscreen_props=[], prop_states={"boxes": "on the floor"})
    shots3 = [dict(start, prop_states=None), dict(move, prop_states={}), bad]
    assert prop_checks.fill_states(scenes, shots3) == 3 and [s["prop_states"]["boxes"] for s in shots3] == ["on the floor", "carried by Yang", "carried by Yang"]
    assert prop_checks.fill_states(scenes, shots3) == 0 and not prop_checks.plan_problems(scenes, shots3)
    assert "prop_states" not in quiet                                  # a shot that does not show it gets no state
    bad.update(prop_states={"boxes": "carried by Yang"}, subject_action="The boxes are on the floor.")
    one = prop_checks.plan_problems(scenes, [start, move, bad])
    assert len(one) == 1 and "contradicts" in one[0] and "S03" in one[0], one
    # one line per prop, however many shots (46 of 66 notes on luozhen-yangye-3 were one per shot)
    many = [dict(move, id=f"S1{i}", time=[10 + i, 11 + i], subject_action="The boxes are on the floor.") for i in range(5)]
    lines = prop_checks.plan_problems(scenes, [start, move] + many)
    assert len(lines) == 1 and all(f"S1{i}" in lines[0] for i in range(5)), lines
    alternate = deepcopy(scenes)
    alternate["scenes"][0]["recurring_props"][0]["description"] = "a painting or a sculpture"
    assert "choose one" in " ".join(prop_checks.plan_problems(alternate, [start, move, after]))

    with TemporaryDirectory() as directory:
        root = Path(directory)
        image = root / "S01_start.png"
        image.write_bytes(b"exact-image-fixture")
        inputs = [{"shot": "S01", "stills": [str(image)]}]
        path = str(root / "report.md")
        props = {("S01_start.png", "boxes"): str(root / "locked.png")}
        for report in (
            "| S01 | S01_start.png | evidence | KEEP |",
            "| S01 | S01_start.png | evidence | KEEP |\n| PROP | S01_start.png | boxes | DIFFERENT | wood instead of cardboard |",
            "| S01 | S01_start.png | evidence | FIX |\n| PROP | S01_start.png | boxes | DIFFERENT | - |",
        ):
            try:
                stillscheck.write_manifest(path, inputs, report=report, expected_props=props)
            except ValueError:
                assert not (root / "report.stills.json").exists()
            else:
                raise AssertionError("Invalid prop verdict was saved")
        stillscheck.write_manifest(path, inputs,
                                   report="| S01 | S01_start.png | evidence | FIX |\n| PROP | S01_start.png | boxes | NOT VISIBLE | cropped out |",
                                   expected_props=props)
        import json
        receipt = json.loads((root / "report.stills.json").read_text())
        assert receipt["S01_start.png"]["props"]["boxes"]["verdict"] == "NOT VISIBLE"


def check_prop_reference_ui():
    import yaml
    import lgc
    import ui
    from PIL import Image

    with TemporaryDirectory() as directory, patch.object(lgc, "PROJ", directory):
        root = Path(directory) / "prop-ui"
        (root / "stills").mkdir(parents=True)
        still = root / "stills" / "approved.png"
        Image.new("RGB", (4, 4), "gray").save(still)
        prop = {"id": "ring", "description": "Steel key ring", "fixed": True, "size": "About 3 cm across"}
        scene = {"id": 1, "recurring_props": [prop]}
        shot = {"id": "S01", "scene": 1, "keeper_still": still.name,
                "start_image_sha1": lgc._sha1(still)}
        for name, data in (("project", {"project": {}}), ("scenes", {"scenes": [scene, {"id": 2}]}),
                           ("shots", {"shots": [shot]})):
            (root / f"{name}.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")

        def action(name, **fields):
            return ui.edit_prop_reference("prop-ui", {"scene": 1, "prop": "ring", "action": name, **fields})

        def view():
            d, p, shots, _, _, media = lgc.load("prop-ui")
            return ui.scene_rooms(d, p, shots, media)[0]

        assert not view()["approved_stills"]
        assert not action("pick", shot="S01", frame="start", image=str(still))["ok"]
        assert action("details", size="About 3 cm across", fixed=False)["ok"]
        eligible = view()["approved_stills"]
        assert len(eligible) == 1 and eligible[0]["image"] == str(still), eligible
        assert not action("pick", shot="S99", frame="start", image=str(still))["ok"]
        assert action("pick", **eligible[0])["ok"]
        record = view()["props"][0]["master"]
        assert not record["approved"]
        assert not action("approve", sha256="stale")["ok"]
        assert not action("approve", sha256=record["sha256"])["ok"]
        assert action("approve", sha256=record["sha256"], isolated=True)["ok"]
        assert view()["props"][0]["master"]["approved"]
        assert not action("pick", **eligible[0])["ok"]
        assert not action("generate")["ok"]
        assert action("details", size="About 3 cm across", fixed=True)["ok"]
        assert not view()["props"][0]["reference_approved"]
        assert action("quote")["ok"]
        import prop_refs
        try:
            prop_refs.resolve_props(str(root), {"recurring_props": [
                {"id": "ring", "fixed": True, "size": "About 3 cm across", "master": record}
            ]}, {"id": "S01", "refs": ["ring"]})
        except prop_refs.PropReferenceError as error:
            assert "approve an isolated reference" in str(error)
        else:
            raise AssertionError("A fixed prop accepted a scene still as its reference.")



def main():
    check_recurring_prop_plan_and_verdicts()
    check_recurring_prop_paths()
    check_room_master_paths()
    check_room_editor()
    check_prop_reference_ui()
    scenes = {1: HOME, 2: ONE}

    # no floor plan on a two-shot scene
    res = msgs({1: {"id": 1}}, [shot("S01", "gallery"), shot("S02", "gallery", "same_room")])
    assert has(res, "scene 1", "no floor plan"), res

    # the real failure: gallery then a different hall, a hard cut with the plain connection
    res = msgs(scenes, [shot("S01", "gallery", framing="WS"), shot("S02", "gallery", "same_room", framing="CU"),
                        shot("S03", "hall", "same_room", framing="WS")])
    assert has(res, "S03", "reads as a jump"), res

    # the same cut declared as a follow: the camera move must also be in the clip prompt
    res = msgs(scenes, [shot("S01", "gallery", framing="WS"), shot("S03", "hall", "follow", motion_prompt="static wide")])
    assert has(res, "S03", "must show in the clip prompt"), res
    res = msgs(scenes, [shot("S01", "gallery", framing="WS"), shot("S03", "hall", "follow", motion_prompt="镜头跟随她穿过拱门")])
    assert res == [], res

    # no door between the rooms
    nodoor = {"id": 1, "floor_plan": {"rooms": HOME["floor_plan"]["rooms"], "doors": []}}
    res = msgs({1: nodoor}, [shot("S01", "gallery", framing="WS"), shot("S03", "hall", "follow", motion_prompt="跟随")])
    assert has(res, "S03", "no door between them"), res

    # a pan reveal must not carry a person who appears in both shots
    a = shot("S01", "gallery", framing="WS", emotion={"luo": "calm"})
    b = shot("S03", "hall", "pan_reveal", motion_prompt="镜头摇向", emotion={"luo": "calm", "yang": "still"})
    assert has(msgs(scenes, [a, b]), "S03", "appear in both shots"), msgs(scenes, [a, b])

    # a card between two shots lets the rooms change
    res = msgs(scenes, [shot("S01", "gallery", framing="WS"), {"id": "S02", "make": "card", "caption": "五年前"},
                        shot("S03", "hall", "title_card", framing="MS")])
    assert res == [], res

    # a connection is required, and must be one of the list
    res = msgs(scenes, [shot("S01", "gallery"), shot("S02", "gallery")])
    assert has(res, "S02", "does not say how it joins"), res
    res = msgs(scenes, [shot("S01", "gallery"), shot("S02", "gallery", "hard_cut")])
    assert has(res, "S02", "is not one of"), res

    # an insert is transparent and needs a close framing; the next shot joins the last real one
    res = msgs(scenes, [shot("S01", "gallery", framing="WS"), shot("S02", None, "insert", framing="ECU key"),
                        shot("S03", "gallery", "same_room")])
    assert res == [], res
    res = msgs(scenes, [shot("S01", "gallery", framing="WS"), shot("S02", "gallery", "insert", framing="MS")])
    assert has(res, "S02", "close-up"), res

    # a new scene needs scene_change (or a card) and opens on a wide
    res = msgs(scenes, [shot("S01", "gallery", framing="WS"), shot("S02", "hall2", "same_room", scene=2, framing="MS"),
                        shot("S03", "hall2", "same_room", scene=2)])
    assert has(res, "S02", "without a title card") and has(res, "S02", "no wide shot"), res
    res = msgs(scenes, [shot("S01", "gallery", framing="WS"), shot("S02", "hall2", "scene_change", scene=2, framing="WS 全景"),
                        shot("S03", "hall2", "same_room", scene=2)])
    assert res == [], res

    # every camera shot names a room in the plan and a move from the list
    res = msgs(scenes, [shot("S01", None, framing="WS"), shot("S02", "attic", "same_room", move="swoosh")])
    assert has(res, "S01", "no room") and has(res, "S02", "not in scene") and has(res, "S02", "camera_move"), res

    # a room with no look sentence, and a door to a room that does not exist
    bad = {"id": 1, "floor_plan": {"rooms": [{"id": "a", "name": "a", "look": ""}], "doors": [{"a": "a", "b": "z"}]}}
    fp = G.floor_problems(bad)
    assert any("no look" in m for m in fp) and any("not in the floor plan" in m for m in fp), fp

    # who the gate applies to
    assert G.required({"project": {"modules": ["dialogue"]}})
    assert not G.required({"project": {"modules": ["music_video"]}})
    assert G.required({"project": {"modules": ["music_video"], "geography": "required"}})
    assert not G.required({"project": {"modules": ["dialogue"], "geography": "off"}})

    # the room sentence and the set master
    assert G.room_line(HOME, "hall").startswith("Room: hall. classical hall")
    assert G.room_line(HOME, "nowhere") == ""
    # one reference per camera setup: a return to a setup reuses the first approved still from it
    a = {"id": "S07", "scene": 2, "camera_setup": "two", "keeper_still": "S07_start.png"}
    b = {"id": "S08", "scene": 2, "camera_setup": "her_single", "keeper_still": "S08_start.png"}
    c = {"id": "S11", "scene": 2, "camera_setup": "two"}
    e = {"id": "S20", "scene": 3, "camera_setup": "two"}
    assert G.setup_reference(c, [a, b, c, e])["id"] == "S07"
    assert G.setup_reference(e, [a, b, c, e]) is None and G.setup_reference(a, [a, b, c, e]) is None
    assert G.setup_reference({"id": "S01", "scene": 2}, [a]) is None
    print("geography: ok")


def check_room_editor():
    import yaml
    from io import BytesIO
    from PIL import Image
    import lgc
    import ui

    with TemporaryDirectory() as directory, patch.object(lgc, "PROJ", directory):
        project = Path(directory) / "room-fixture"
        project.mkdir()
        (project / "project.yaml").write_text("project: {title: Room test}\n", encoding="utf-8")
        (project / "scenes.yaml").write_text(yaml.safe_dump({"scenes": [{"id": 1, "floor_plan": {
            "rooms": [{"id": "gallery", "name": "Gallery", "look": "White walls"}], "doors": []}}]}), encoding="utf-8")
        def edit(action, **body):
            return ui.edit_room_plan("room-fixture", {"scene": 1, "action": action, **body})
        def view():
            d, p, shots, _, _, media = lgc.load("room-fixture")
            return ui.scene_rooms(d, p, shots, media)[0]
        assert edit("save_room", name="Corridor", look="Yellow walls")["ok"]
        hall = view()["rooms"][1]["id"]
        assert edit("save_door", a="gallery", b=hall, via="Archway")["ok"]
        assert view()["doors"][0]["via"] == "Archway"
        data = BytesIO()
        Image.new("RGB", (16, 16)).save(data, format="PNG")
        assert ui.edit_room_plan("room-fixture", {"action": "upload_plate", "scene": 1, "room": hall}, data.getvalue())["ok"]
        plate = view()["rooms"][1]
        assert plate["image"] and not plate["approved"]
        assert edit("approve_plate", room=hall, file=plate["image"])["ok"]
        assert view()["rooms"][1]["approved"]
        render = project / "renders" / "fixture.mp4"
        render.parent.mkdir()
        render.write_bytes(b"fixture render")
        assert ui.lock_cut("room-fixture", {"file": str(render)})["approval_blocked"]
        assert ui.lock_cut("room-fixture", {"file": str(render), "override_reason": "Fixture override"}).get("waits_for_grace")   # Dec 9: only Grace overrides
        assert ui.lock_cut("room-fixture", {"file": str(render), "override_reason": "Fixture override", "_actor": {"by": "grace", "via": "studio page"}})["ok"]
        d, p, *_ = lgc.load("room-fixture")
        assert lgc.cut_release_ready(d, p, str(render))
        render.write_bytes(b"different render")
        assert not lgc.cut_release_ready(d, p, str(render))


if __name__ == "__main__":
    main()
