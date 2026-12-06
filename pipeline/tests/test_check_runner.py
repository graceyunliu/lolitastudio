#!/usr/bin/env python3
"""Contract tests for the repository check manifest and lanes."""
import importlib.machinery
import importlib.util
import os


PIPE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(PIPE, "bin", "check")
loader = importlib.machinery.SourceFileLoader("studio_check", PATH)
spec = importlib.util.spec_from_loader(loader.name, loader)
check = importlib.util.module_from_spec(spec)
loader.exec_module(check)


def main():
    assert not check.manifest_errors(), check.manifest_errors()
    assert set(check.lane_names("full")) == check.EXPECTED
    assert set(check.lane_names("fast")) == check.FAST
    assert set(check.lane_names("ui")) == check.UI
    assert check.UI <= check.EXPECTED and check.FAST <= check.EXPECTED
    assert "test_check_runner.py" in check.EXPECTED
    print("PASS: check runner manifest and lanes")


if __name__ == "__main__":
    main()
