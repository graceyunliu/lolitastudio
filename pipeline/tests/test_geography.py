"""Floor plans and cut connections (Dec 7, 罗真与杨也, 23:41 to 23:52: the opening cut from an empty gallery to her at a painting
to a different hall with him in it, and nothing in the plan said which room each shot was in or how the camera got between
them). The deterministic half: the plan is checked for completeness and for cuts that cannot read."""
import os
import sys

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


def main():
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
    assert G.master_shot(HOME, [shot("S02", "gallery", framing="CU"), shot("S03", "gallery", framing="WS 全景")]) == "S03"
    assert G.master_shot(dict(HOME, master="S02"), [shot("S02", "gallery", framing="CU"), shot("S03", "gallery", framing="WS")]) == "S02"
    # one reference per camera setup: a return to a setup reuses the first approved still from it
    a = {"id": "S07", "scene": 2, "camera_setup": "two", "keeper_still": "S07_start.png"}
    b = {"id": "S08", "scene": 2, "camera_setup": "her_single", "keeper_still": "S08_start.png"}
    c = {"id": "S11", "scene": 2, "camera_setup": "two"}
    e = {"id": "S20", "scene": 3, "camera_setup": "two"}
    assert G.setup_reference(c, [a, b, c, e])["id"] == "S07"
    assert G.setup_reference(e, [a, b, c, e]) is None and G.setup_reference(a, [a, b, c, e]) is None
    assert G.setup_reference({"id": "S01", "scene": 2}, [a]) is None
    print("geography: ok")


if __name__ == "__main__":
    main()
