"""Every script in Studio's page parses (Dec 7: an edit split "async function" and the whole page went blank).
Runs node --check on each <script> block of bin/ui.html and bin/demand.html. SKIPs if node is missing."""
import os, re, shutil, subprocess, sys, tempfile

BIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bin")


def main():
    node = shutil.which("node")
    if not node:
        print("SKIP ui syntax: node is not installed")
        return 0
    bad = 0
    for page in ("ui.html", "demand.html"):
        path = os.path.join(BIN, page)
        if not os.path.isfile(path):
            continue
        for i, block in enumerate(re.findall(r"<script>(.*?)</script>", open(path, encoding="utf-8").read(), re.S)):
            with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as fh:
                fh.write(block)
            r = subprocess.run([node, "--check", fh.name], capture_output=True, text=True)
            os.unlink(fh.name)
            ok = r.returncode == 0
            bad += not ok
            print(("PASS " if ok else "FAIL ") + f"{page} script {i + 1} parses" + ("" if ok else "\n" + r.stderr.strip()[:800]))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
