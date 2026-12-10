#!/usr/bin/env python3
"""AGE-421: the camera's height reaches the prompts.

Before: three wide bands on height alone, so a 1.0 m camera under a standing person and a 2.2 m camera above one both
said "eye level". Now the angle is measured against the eyes of the nearest person in frame, and tilt is reported."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bin"))
import blocking as B  # noqa: E402

FAILS = []


def check(name, got, want):
    if got != want:
        FAILS.append(f"{name}: got {got!r}, want {want!r}")


def person(depth=3.0, elev=0, u=0.0):
    return {"u": u, "depth": depth, "elev": elev, "name": "A", "side": "center", "facing": None, "moves": False}


# the angle word, against a standing person
for height, want in [(0.5, "low angle"), (1.0, "low angle"), (1.2, "slightly below eye level"), (1.3, "slightly below eye level"),
                     (1.4, "eye level"), (1.5, "eye level"), (1.6, "eye level"), (1.7, "eye level"),
                     (1.8, "slightly above eye level"), (2.2, "slightly above eye level"), (3.0, "high angle"), (6, "high angle")]:
    check(f"height {height}", B.camera_angle({"height": height}, [person()])[0], want)

# no height written: the old default (1.6 m) still reads as eye level
check("default height", B.camera_angle({}, [person()])[0], "eye level")
# nobody in frame (an empty room): judged against a standing adult
check("empty room low", B.camera_angle({"height": 0.6}, [])[0], "low angle")
check("empty room none", B.camera_angle({"height": 0.6}, None)[0], "low angle")

# a person raised off the ground moves the eye line with them
check("raised subject, camera at 1.6", B.camera_angle({"height": 1.6}, [person(elev=3)])[0], "low angle")
check("raised subject, camera level with them", B.camera_angle({"height": 4.5}, [person(elev=3)])[0], "eye level")
# the nearest person in frame decides; someone out of frame or behind the camera does not
check("nearest decides", B.camera_angle({"height": 1.6}, [person(depth=9, elev=3), person(depth=2)])[0], "eye level")
check("out of frame ignored", B.camera_angle({"height": 1.6}, [person(depth=1, elev=3, u=1.4), person(depth=4)])[0], "eye level")
check("behind camera ignored", B.camera_angle({"height": 1.6}, [dict(person(elev=3), u=None), person(depth=4)])[0], "eye level")

# overhead needs both the height and the steep downward tilt
check("overhead", B.camera_angle({"height": 9, "tilt": -80}, [person()])[0], "overhead")
check("high but level is not overhead", B.camera_angle({"height": 9, "tilt": 0}, [person()])[0], "high angle")

# the words that go in the prompt
check("words eye level", B.camera_words({"height": 1.5}, [person()]), "eye level")
check("words low", B.camera_words({"height": 0.5}, [person()]), "low angle, about 0.5 m off the ground")
check("words low tilted", B.camera_words({"height": 0.5, "tilt": 12}, [person()]), "low angle, about 0.5 m off the ground, tilted up")
check("words high tilted", B.camera_words({"height": 6, "tilt": -25}, [person()]), "high angle, about 6 m off the ground, tilted down")
check("words overhead", B.camera_words({"height": 9, "tilt": -80}, [person()]), "overhead, about 9 m off the ground, looking straight down")
check("words eye level tilted", B.camera_words({"height": 1.5, "tilt": -10}, [person()]), "eye level, tilted down")

# the layout line carries it, and an ordinary shot reads exactly as before
lay = [dict(person(), facing="facing camera")]
check("layout line unchanged for eye level", B.prompt_line({"height": 1.5, "lens": 35}, lay),
      "Layout: A on the center, mid-ground, facing camera. Camera eye level, 35mm. Everyone holds these positions.")
check("layout line low", B.prompt_line({"height": 1.0, "lens": 50}, lay),
      "Layout: A on the center, mid-ground, facing camera. Camera low angle, about 1 m off the ground, 50mm. Everyone holds these positions.")

# both stills roads say the same thing: the ChatGPT road's written card, on a tiny project
import tempfile  # noqa: E402
import warnings  # noqa: E402
import yaml  # noqa: E402

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    import stillsjob as S  # noqa: E402

d = tempfile.mkdtemp(prefix="camangle-")
with open(os.path.join(d, "scenes.yaml"), "w", encoding="utf-8") as fh:
    yaml.safe_dump({"scenes": [{"id": "hall", "cast": {"a": "Ann"}, "marks": {"m1": [0, 3]},
                                "cameras": {"low": {"at": [0, 0], "facing": 90, "lens": 35, "height": 1.0, "tilt": 10},
                                            "eye": {"at": [0, 0], "facing": 90, "lens": 35, "height": 1.5}}}]}, fh)
project = {"project": {"id": "t", "aspect_ratio": "16:9"}}
with open(os.path.join(d, "project.yaml"), "w", encoding="utf-8") as fh:
    yaml.safe_dump(project, fh)
shot = {"id": "S01", "scene": "hall", "camera_setup": "low", "blocking": {"a": {"at": "m1", "facing": 270}}, "framing": "MS"}
card = S.written_card(d, project, {}, shot, "start", ["S01"])
check("written card, low camera", "Camera: about 1.0 metres above the ground (low angle), tilted up about 10 degrees, 35mm lens." in card, True)
check("written card, layout line agrees", "Camera low angle, about 1 m off the ground, tilted up, 35mm." in card, True)
card = S.written_card(d, project, {}, dict(shot, camera_setup="eye"), "start", ["S01"])
check("written card, eye level", "Camera: about 1.5 metres above the ground (eye level), level, 35mm lens." in card, True)
# a shot with a camera and no blocking still gets a camera line
card = S.written_card(d, project, {}, {"id": "S02", "scene": "hall", "camera_setup": "low", "framing": "WS"}, "start", ["S02"])
check("written card, empty room", "(low angle)" in card, True)

if FAILS:
    print("\n".join(FAILS))
    sys.exit(1)
print("camera angle: all checks pass")
