"""Exercise interrupted writes and overlapping submissions on disposable data."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bin"))
import lgc
import studio_files
import ui
import videogen


class FileReplacement(unittest.TestCase):
    def test_atomic_project_replace_failure_preserves_original(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "project.yaml"
            before = b"project: {id: fixture}\n"
            path.write_bytes(before)
            actual = os.replace

            def fail_last(source, destination):
                if Path(destination) == path:
                    raise OSError("fixture interruption")
                return actual(source, destination)

            with patch.object(studio_files.os, "replace", fail_last), self.assertRaises(OSError):
                studio_files.atomic_write(path, "project: {id: new}\n", recover=True)
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual((path.parent / ".project.yaml.previous").read_bytes(), before)

    def test_script_and_shotlist_survive_invalid_and_interrupted_uploads(self):
        with tempfile.TemporaryDirectory() as root, patch.object(lgc, "PROJ", root):
            directory = Path(root) / "fixture"
            directory.mkdir()
            for stem, save in [("script", ui.save_script), ("shotlist", ui.save_shotlist)]:
                with self.subTest(stem=stem):
                    self.assertTrue(save("fixture", "before.txt", b"Original")["ok"])
                    self.assertFalse(save("fixture", "bad.docx", b"Not a zip")["ok"])
                    dest = directory / "source" / f"{stem}.yaml"
                    old_meta = dest.read_bytes()
                    actual = os.replace

                    def fail_commit(source, destination):
                        if Path(destination) == dest:
                            raise OSError("fixture interruption")
                        return actual(source, destination)

                    with patch.object(ui.os, "replace", fail_commit):
                        result = save("fixture", "after.md", b"Replacement")
                    self.assertFalse(result["ok"])
                    self.assertEqual(dest.read_bytes(), old_meta)
                    active = Path(ui._doc_info(str(directory), stem)["path"])
                    self.assertEqual(active.read_bytes(), b"Original")
                    self.assertTrue(save("fixture", "after.md", b"Replacement")["ok"])
                    self.assertEqual(ui._doc_info(str(directory), stem)["name"], "after.md")
                    self.assertFalse(active.exists())
                    self.assertTrue(any(f.read_bytes() == b"Original" for f in
                                        active.parent.glob(f".document-backups/{stem}-*/{stem}.txt")))


class SmallBacklogItems(unittest.TestCase):
    def test_camera_warnings_ignore_fixed_camera_negations(self):
        with tempfile.TemporaryDirectory() as root:
            texts = {
                "S01": "固定机位，镜头不推进不横摇不切，树影摇摆。",
                "S02": "Locked camera. Do not pan or push in.",
                "S03": "固定机位，然后镜头推进并向左摇。",
            }
            shots = [{"id": sid, "time": [5, 7], "motion_prompt": prompt} for sid, prompt in texts.items()]
            hints = ui.craft_hints(root, shots)
            self.assertFalse(any("Two camera moves" in hint for sid in ("S01", "S02") for hint in hints.get(sid, [])))
            self.assertTrue(any("Two camera moves" in hint for hint in hints["S03"]))

    def test_dreamina_limits_and_charge_accounting_use_the_estimate_credit_rate(self):
        with patch.object(videogen, "dreamina_bin", return_value="fixture"):
            _, _, rate = videogen.dreamina_rate({})
            self.assertEqual(videogen.keys({})["dreamina"][2], rate)
            self.assertEqual(videogen.keys({"DREAMINA_USD_PER_CREDIT": ".007"})["dreamina"][2], .007)

    def test_media_hash_cache_tracks_changed_bytes_and_is_bounded(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "image.png"
            path.write_bytes(b"aaaa")
            first = lgc._sha1(path)
            before = os.stat(path).st_mtime_ns
            path.write_bytes(b"bbbb")
            if os.stat(path).st_mtime_ns == before:   # coarse-clock filesystems (Linux VM mounts) can give the rewrite the same time
                os.utime(path, ns=(before + 1_000_000_000, before + 1_000_000_000))
            self.assertNotEqual(lgc._sha1(path), first)
            self.assertEqual(lgc._content_sha.cache_info().maxsize, 4096)


class SubmissionReservation(unittest.TestCase):
    def test_studio_requires_project_and_keeps_confirmation_in_the_right_window(self):
        with tempfile.TemporaryDirectory() as root, patch.object(ui.lgc, "PROJ", root), \
             patch.object(ui.H, "pid", "first"), patch.object(ui, "TOKENS", {}), \
             patch.object(ui, "estimate", return_value={"ok": True}) as estimate, \
             patch.object(ui, "_task", return_value={"id": 1}) as launch:
            for project in ("first", "second"):
                directory = Path(root) / project
                directory.mkdir()
                (directory / "project.yaml").write_text(f"project: {{id: {project}}}\n")
            body = {"kind": "beat", "beat": "B01", "token": "matching"}
            ui.TOKENS["matching"] = (time.time() + 60, ui._sig(body), "first", 0)
            server = ui.ThreadingHTTPServer(("127.0.0.1", 0), ui.H)
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                def post(path):
                    address = f"http://127.0.0.1:{server.server_port}{path}"
                    request = Request(address, data=json.dumps(body).encode(),
                                      headers={"Content-Type": "application/json"})
                    with urlopen(request, timeout=4) as response:
                        return json.load(response)

                for path in ("/api/estimate", "/api/spend?project="):
                    with self.assertRaises(HTTPError) as refused:
                        post(path)
                    self.assertEqual(refused.exception.code, 400)
                estimate.assert_not_called()
                self.assertTrue(post("/api/estimate?project=second")["ok"])
                estimate.assert_called_once_with("second", body)
                self.assertFalse(post("/api/spend?project=second")["ok"])
                launch.assert_not_called()
                self.assertTrue(post("/api/spend?project=first")["ok"])
                self.assertFalse(post("/api/spend?project=first")["ok"])
                self.assertEqual(launch.call_count, 1)
                self.assertEqual(launch.call_args.args[0], "first")
            finally:
                server.shutdown()
                worker.join()
                server.server_close()

    def submit(self, root, again=False):
        return videogen.submit(root, "S01", "wan3", "atlas", "start.png", None, "A shot", 5, "720p", None,
                               {}, 10, 10, again=again)

    def test_overlap_calls_fake_provider_once(self):
        entered = threading.Event()
        release = threading.Event()

        def provider(*args, **kwargs):
            entered.set()
            if not release.wait(3):
                raise RuntimeError("fixture timeout")
            return "fake-provider-id", {}

        with tempfile.TemporaryDirectory() as root, patch.object(videogen, "keys", return_value={"atlas": "fake"}), \
             patch.object(videogen, "sent_list", return_value=[]), \
             patch.dict(videogen.SUBMIT, {"atlas": provider}), ThreadPoolExecutor(max_workers=2) as executor:
            first = executor.submit(self.submit, root)
            try:
                self.assertTrue(entered.wait(3))
                self.assertEqual(videogen.read_jobs(root)[0]["state"], "submitting")
                for again in (False, True):
                    with self.assertRaisesRegex(SystemExit, "pending or unconfirmed"):
                        executor.submit(self.submit, root, again).result(timeout=3)
            finally:
                release.set()
            self.assertTrue(first.result(timeout=3).endswith("submitted"))
            jobs = videogen.read_jobs(root)
            self.assertEqual([(j["state"], j["pid"]) for j in jobs], [("submitted", "fake-provider-id")])

    def test_missing_receipt_stays_blocked_until_explicitly_resolved(self):
        with tempfile.TemporaryDirectory() as root, patch.object(videogen, "keys", return_value={"atlas": "fake"}), \
             patch.object(videogen, "sent_list", return_value=[]):
            def interrupted(*args, **kwargs):
                raise RuntimeError("fixture lost the provider response")

            with patch.dict(videogen.SUBMIT, {"atlas": interrupted}), self.assertRaises(RuntimeError):
                self.submit(root)
            job, = videogen.read_jobs(root)
            self.assertEqual(job["state"], "submission_unknown")
            with self.assertRaisesRegex(SystemExit, "pending or unconfirmed"):
                self.submit(root, again=True)
            self.assertTrue(videogen.mark_failed(root, job["pid"])[0])
            self.assertEqual(videogen.read_jobs(root)[0]["state"], "failed")


if __name__ == "__main__":
    unittest.main()
