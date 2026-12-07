"""Atomic writes for Studio's small, human-editable project files."""
from contextlib import contextmanager
import fcntl
import os
from pathlib import Path
import stat
import tempfile
import json
import yaml


def atomic_write(path, content, *, recover=False):
    """Stage on the destination filesystem and leave the last version when requested."""
    path = Path(path)
    data = content.encode("utf-8") if isinstance(content, str) else content
    existing = path.stat() if path.exists() else None
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".write-", delete=False) as file:
        staged = Path(file.name)
        try:
            if existing:
                os.fchmod(file.fileno(), stat.S_IMODE(existing.st_mode))
            file.write(data)
            file.flush()
            os.fsync(file.fileno())
            file.close()
            if recover and existing:
                atomic_write(path.with_name("." + path.name + ".previous"), path.read_bytes())
            os.replace(staged, path)
        finally:
            staged.unlink(missing_ok=True)


def write_text(path, content, *, recover=False):
    atomic_write(path, str(content), recover=recover)


def write_bytes(path, content, *, recover=False):
    atomic_write(path, bytes(content), recover=recover)


def write_yaml(path, value, *, recover=False):
    atomic_write(path, yaml.safe_dump(value, allow_unicode=True, sort_keys=False), recover=recover)


def write_json(path, value, *, recover=False, indent=1):
    atomic_write(path, json.dumps(value, ensure_ascii=False, indent=indent) + "\n", recover=recover)


def append_text(path, content):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with take_lock(path):
        with path.open("a", encoding="utf-8") as file:
            file.write(str(content))


def append_jsonl(path, value):
    append_text(path, json.dumps(value, ensure_ascii=False, sort_keys=True) + "\n")


@contextmanager
def take_lock(path):
    """Serialize writes to the shared take ledger across Studio and CLI processes."""
    path = Path(path)
    with path.with_name("." + path.name + ".lock").open("a") as file:
        fcntl.flock(file, fcntl.LOCK_EX)
        yield
