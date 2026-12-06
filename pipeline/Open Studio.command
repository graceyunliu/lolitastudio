#!/bin/bash
# Double-click to open the lolitagc app for 九万字. Close this window (or press Ctrl+C) to stop it.
cd "$(dirname "$0")"
PROJECT="${1:-jiuwanzi}"
if ! python3 -c "import yaml, PIL" 2>/dev/null; then
  echo "The app needs two Python packages: pyyaml and Pillow."
  read -p "Install them now with pip? [y/N] " a
  if [[ "$a" =~ ^[Yy] ]]; then python3 -m pip install --user pyyaml pillow || exit 1; else exit 1; fi
fi
python3 bin/lgc.py ui "$PROJECT"
