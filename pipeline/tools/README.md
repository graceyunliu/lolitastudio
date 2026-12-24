ffmpeg for macOS Apple Silicon, from the imageio-ffmpeg 0.6.0 wheel on PyPI (imageio_ffmpeg/binaries/ffmpeg-macos-aarch64-v7.1), added 2026-11-13 so Studio can stitch and probe video without Homebrew. Studio and the pipeline find it via videogen.tool(). Delete this folder if you install ffmpeg with Homebrew.


Added 2026-11-27 (Grace's yes, 03:03), for the full ffmpeg-skill. Studio does not use these; it still runs on the Mac's Python 3.9 with the ffmpeg and ffprobe stand-in above.
- `python312/`: Python 3.12.16, python-build-standalone release 20261124 (astral-sh), aarch64-apple-darwin install_only, sha256 431b99a9...3634 matched the release SHA256SUMS.
- `ffmpeg-skill/bin/ffprobe`: ffprobe 9.1 for Apple Silicon from ffmpeg.martin-riedl.de (signed zip), sha256 6ef2df5f...1dbd matched the site's .sha256.
- `ff`: launcher. `tools/ff check.py VIDEO --platform tiktok`, `tools/ff --list`, `tools/ff --version`.
- 2026-11-27 03:27: `ffmpeg` replaced with ffmpeg 9.1 for Apple Silicon from ffmpeg.martin-riedl.de (signed zip, sha256 1f66e9a6...1ae1 matched), so ffmpeg and ffprobe match and the CVE-2026-8461 fix is in. The old imageio 7.1 binary is in `../_to_delete/ffmpeg-7.1-imageio`. Studio picks this up through videogen.tool().

- 2026-12-22: `detail_check.sh` (Grace: "make sure there is a video quality inspection"). Picture detail check, bash + ffmpeg only, runs on the Mac and in chat containers. `tools/detail_check.sh BEFORE AFTER` (one step keeps >= 95%), `tools/detail_check.sh --takes CUT TAKES...` (cut keeps >= 80% of its takes). Measured on Dec 22: old text route 90% per step and 76% against takes (FAIL), fixed route 98% and 83 to 85% (PASS).
