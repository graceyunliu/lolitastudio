"""Every shot needs a blocking map before stills (Dec 7, 罗真与杨也: the check said "none" while four shots had no camera setup
and three more had no camera-view guide, so their stills came out in a different-looking room)."""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bin"))
import blocking as B


def main():
    with tempfile.TemporaryDirectory() as media:
        qd = os.path.join(media, "qc", "blocking")
        os.makedirs(qd)
        open(os.path.join(qd, "S02_view.png"), "wb").close()
        shots = [
            {"id": "S01", "scene": "1", "emotion": {}},                                    # empty room, no camera setup
            {"id": "S02", "scene": "1", "camera_setup": "a", "emotion": {"x": "calm"}, "blocking": {"x": {"start": "m"}}},
            {"id": "S03", "scene": "1", "camera_setup": "a", "emotion": {"x": "calm"}, "blocking": {"x": {"start": "m"}}},  # no guide
            {"id": "S04", "scene": "1", "emotion": {}, "make": "title card"},              # card: exempt
            {"id": "S05", "scene": "1", "camera_setup": "a", "emotion": {"x": "calm"}},     # people, no blocking
            {"id": "S06", "emotion": {}},                                                  # no scene
            {"id": "S07", "scene": "1", "emotion": {}, "no_map": "insert of a hand, set is out of focus"},
            {"id": "S08", "scene": "1", "status": "cut", "emotion": {}},
        ]
        got = dict(B.coverage("unused", shots, media))
        assert set(got) == {"S01", "S03", "S05", "S06"}, got
        assert "camera setup" in got["S01"] and "guide" in got["S03"] and "blocking" in got["S05"] and got["S06"] == "no scene"
        scene = {"id": "1", "cast": {"罗真": "罗真"}, "marks": {"door": [1, 2], "sofa": [3, 2], "罗真_mark": [0, 0], "罗真_wall": [1, 1]},
                 "cameras": {"a": {"at": [0, -4], "facing": 90, "lens": 35, "aspect": "16:9"}}}
        assert set(B.set_marks(scene)) == {"door", "sofa"}
        c, lay = B.shot_layout(scene, {"id": "S09", "camera_setup": "a", "blocking": {"罗真": {"start": "罗真_mark"}}}, {"罗真": "罗真"})
        out = os.path.join(media, "v.png")
        B.draw_view(c, lay, {"id": "S09"}, out)
        assert os.path.getsize(out) > 1000
    print("blocking coverage: ok")


if __name__ == "__main__":
    main()
