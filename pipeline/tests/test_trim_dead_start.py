"""A clip's frozen opening is trimmed from the cut unless it carries speech (Dec 7, 罗真与杨也: G01 opened on 2.4 s of
still because the measured still stretch began at 0.1 s, not 0.0, and the planner only skipped stretches containing the start)."""
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bin"))
import edit_plan


def main():
    dead = [[0.1, 2.4]]
    assert edit_plan._moving_starts([(0.0, 8.06)], dead) == [(2.4, 8.06)]
    assert edit_plan._moving_starts([(0.0, 8.06)], [[1.0, 2.0]]) == [(0.0, 8.06)], "a still stretch later in the clip is not an opening"
    pcs, got = edit_plan.pick_pieces([(0.0, 8.06)], 8.0, None, dead=dead)
    assert pcs[0][0] >= 2.4 and got < 8.0, (pcs, got)
    with tempfile.TemporaryDirectory() as tmp:
        speech, quiet = os.path.join(tmp, "speech.mp4"), os.path.join(tmp, "quiet.mp4")
        for path, af in ((speech, "sine=frequency=300:duration=3"), (quiet, "anullsrc=r=44100:cl=mono")):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=gray:s=64x64:d=3",
                            "-f", "lavfi", "-i", af, "-t", "3", "-c:v", "libx264", "-c:a", "aac", "-shortest", path], check=True)
        assert edit_plan._loud(speech, 0.0, 2.0) is True
        assert edit_plan._loud(quiet, 0.0, 2.0) is False
        assert edit_plan._loud(os.path.join(tmp, "missing.mp4"), 0, 1) is False
    print("trim dead start: ok")


if __name__ == "__main__":
    main()
