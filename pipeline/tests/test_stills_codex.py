"""Exercise staged stills and sign-in handling without image generation."""

import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bin"))
import stills_codex


class CodexStills(unittest.TestCase):
    def test_partial_run_publishes_only_requested_readable_images(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            binary = root / "codex"
            binary.write_text(f"""#!{sys.executable}
from pathlib import Path
from PIL import Image
import sys

if "login" in sys.argv:
    print("Logged in using ChatGPT")
    raise SystemExit()

text = Path("job.md").read_text()
outputs = [Path(line.split(": ", 1)[1]) for line in text.splitlines() if line.startswith("Output path: ")]
assert all(output.parent == Path.cwd() for output in outputs)
Image.new("RGB", (16, 20)).save(outputs[0])
outputs[1].symlink_to(outputs[0])
Image.new("RGB", (16, 20)).save("extra.png")
print("Usage limit")
raise SystemExit(1)
""", encoding="utf-8")
            binary.chmod(0o755)
            job_file = root / "job.md"
            keys = ["S04_start", "S05_end", "S06_end"]
            job_file.write_text("\n".join(f"Output path: {root / 'inbox' / (key + '.png')}" for key in keys))
            env = {**os.environ, "PATH": str(root)}
            command, notice = stills_codex.signed_in(env)
            self.assertEqual((command, notice), (str(binary), ""))
            published = []

            def publish(key, path):
                self.assertTrue(path.exists())
                published.append(key)
                return True

            made, notice = stills_codex.run(command, env, {"local": job_file, "included": keys}, publish)
            self.assertEqual(made, ["S04_start"])
            self.assertEqual(published, made)
            self.assertIn("usage limit", notice)
            self.assertFalse((root / "inbox").exists())

    def test_copies_remain_available_if_codex_is_not_signed_into_chatgpt(self):
        with patch.object(stills_codex.shutil, "which", return_value="codex"), \
                patch.object(stills_codex.subprocess, "run") as process:
            process.return_value.returncode = 0
            process.return_value.stdout = "Logged in using an API key"
            process.return_value.stderr = ""
            command, notice = stills_codex.signed_in({})
        self.assertIsNone(command)
        self.assertIn("copy the ChatGPT line", notice)

    def test_studio_files_only_staged_stills_and_excludes_api_credentials(self):
        import ui

        with TemporaryDirectory() as folder:
            root = Path(folder)
            inbox = root / "inbox"
            inbox.mkdir()
            source = root / "staged.png"
            source.write_bytes(b"validated upstream")
            (inbox / "S05_end.png").write_bytes(b"existing")
            requests = {"S04_start": {"prompt": "A north-facing room.", "references": [{"path": "north.png"}]}}
            job = {"ok": True, "included": ["S04_start", "S05_end"], "paste": "Paste line", "requests": requests}
            result = (root, {"_version": "main"}, [], None, None, root)
            args = {"keys": job["included"]}
            with patch.object(ui.lgc, "load", return_value=result), \
                    patch.object(ui, "stills_job", return_value=job), \
                    patch.object(ui.room, "child_env", return_value={"PATH": "/usr/bin", "OPENAI_API_KEY": "fixture"}), \
                    patch.object(stills_codex, "signed_in", return_value=("codex", "")) as auth, \
                    patch.object(stills_codex, "run") as launch, \
                    patch.object(ui, "_task", return_value={"id": 1}) as task, \
                    patch.object(ui, "ingest", return_value={"ok": True}) as ingest:
                def generate(_command, _env, _job, publish, *, reservation):
                    self.assertFalse(reservation.closed)
                    return [key for key in job["included"] if publish(key, source)], ""

                launch.side_effect = generate
                self.assertEqual(ui.start_stills_codex("fixture", args)["task"], 1)
                auth.assert_called_once_with({"PATH": "/usr/bin"})
                okay, msg = task.call_args.args[-1]()
                self.assertFalse(okay)
                self.assertIn("Still missing: S05_end", msg)
                ingest.assert_called_once_with("fixture", None, ready_files={"S04_start.png"}, requests=requests)
                self.assertEqual((inbox / "S05_end.png").read_bytes(), b"existing")
                row = __import__("videogen").read_jobs(root)[0]
                self.assertEqual(row["state"], "stills_partial")
                self.assertEqual(row["missing"], ["S05_end"])
                self.assertEqual(ui.jobs("fixture")["tasks"][0]["keys"], job["included"])


if __name__ == "__main__":
    unittest.main()
