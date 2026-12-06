"""Mixed montage audio stays audible and within release targets on synthetic clips."""
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "bin"))
import edit_engine
import edittools


def main():
    with tempfile.TemporaryDirectory() as directory:
        clip = os.path.join(directory, "clip.mp4")
        song = os.path.join(directory, "song.m4a")
        ff = ["ffmpeg", "-v", "error", "-y"]
        subprocess.run(ff + ["-f", "lavfi", "-i", "testsrc=s=96x64:r=30:d=5",
                             "-f", "lavfi", "-i", "sine=f=880:d=5", "-af", "volume=6",
                             "-pix_fmt", "yuv420p", "-c:a", "aac", clip], check=True)
        subprocess.run(ff + ["-f", "lavfi", "-i", "sine=f=220:d=9", "-c:a", "aac", song], check=True)
        edit = {"base": "montage", "size": [96, 64], "fps": 30, "audio": song,
                "segments": [{"clip": "clip.mp4", "pieces": [[0, 5, 1.0]]}]}
        outputs = []
        for name, keep in (("song", False), ("mix", True)):
            output = os.path.join(directory, f"{name}.mp4")
            edit_engine.render({**edit, "keep_sound": keep}, directory, output, os.path.join(directory, name),
                               project_dir=directory, write_map=False)
            info = edittools.probe(output)
            assert info["audio"] and abs(info["duration"] - 5) < 0.08, info
            outputs.append(output)

        def source_tone(path):
            report = subprocess.run(
                ["ffmpeg", "-i", path, "-af", "bandpass=f=880:w=20,volumedetect", "-vn", "-f", "null", "-"],
                capture_output=True, text=True, check=True).stderr
            return float(report.split("mean_volume:")[-1].split()[0])

        assert source_tone(outputs[1]) > source_tone(outputs[0]) + 12
        _, _, _, loudness, peak = edittools.detect(outputs[1], audio=True)
        assert loudness is not None and -16 <= loudness <= -12, loudness
        assert peak is not None and peak <= -1, peak
        print(f"PASS mixed audio retains clip sound, {loudness:.1f} LUFS, {peak:.1f} dBTP")


if __name__ == "__main__":
    main()
