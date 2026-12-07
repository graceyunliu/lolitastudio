#!/usr/bin/env python3
import json
import os
import pathlib
import shutil
import sys
import tempfile

import yaml

BIN = pathlib.Path(__file__).resolve().parents[1] / "bin"
sys.path.insert(0, str(BIN))

import studio_config
from studio_files import append_jsonl, atomic_write, write_bytes, write_json, write_text, write_yaml


def main():
    root = pathlib.Path(tempfile.mkdtemp(prefix="studio-boundaries-"))
    try:
        text = root / "state.txt"
        write_text(text, "one")
        write_text(text, "two", recover=True)
        assert text.read_text() == "two"
        assert (root / ".state.txt.previous").read_text() == "one"
        binary = root / "frame.bin"
        write_bytes(binary, b"\x00\xff")
        assert binary.read_bytes() == b"\x00\xff"
        write_yaml(root / "state.yaml", {"title": "再见", "rows": [1, 2]})
        assert yaml.safe_load((root / "state.yaml").read_text())["title"] == "再见"
        write_json(root / "state.json", {"ok": True})
        assert json.loads((root / "state.json").read_text())["ok"]
        append_jsonl(root / "events.jsonl", {"event": 1})
        append_jsonl(root / "events.jsonl", {"event": 2})
        assert [json.loads(row)["event"] for row in (root / "events.jsonl").read_text().splitlines()] == [1, 2]
        os.environ["STUDIO_BOUNDARY_FIXTURE"] = "present"
        assert studio_config.get("STUDIO_BOUNDARY_FIXTURE") == "present"
        assert studio_config.present("STUDIO_BOUNDARY_FIXTURE")
        assert studio_config.prefixed(("STUDIO_BOUNDARY_",))["STUDIO_BOUNDARY_FIXTURE"] == "present"
        child = studio_config.with_values(STUDIO_CHILD="yes")
        assert child["STUDIO_CHILD"] == "yes" and "STUDIO_CHILD" not in os.environ
        print("PASS: safe configuration and durable write boundaries")
    finally:
        os.environ.pop("STUDIO_BOUNDARY_FIXTURE", None)
        shutil.rmtree(root)


if __name__ == "__main__":
    main()
