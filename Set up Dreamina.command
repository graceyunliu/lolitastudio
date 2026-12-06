#!/bin/bash
# Installs (or updates) the official Dreamina CLI, dreamina-canvas, and signs you in, for Studio's
# "Seedance（Dreamina 额度）" option. Safe to run again any time, for example to sign in again.
# Installer: the official command from dreamina.capcut.com/ai-tool/install.
cd "$HOME"
echo "1/2  Installing the official Dreamina CLI..."
if ! curl -fsSL https://dreamina.capcut.com/canvas-cli/install.sh | bash; then
  echo; echo "The install failed (see above). Nothing in Studio was changed."; read -n 1 -s -r -p "Press any key to close"; exit 1
fi
B="$HOME/.local/bin/dreamina-canvas"
echo; echo "2/2  Signing in. A Dreamina page opens in your browser: sign in there and confirm."
if "$B" --format json auth status 2>/dev/null | grep -qE '"loggedIn": ?true'; then
  echo "Already signed in."
else
  "$B" auth login          # waits for the browser sign-in by itself (a separate "auth wait" afterwards only errors)
fi
echo; "$B" auth status
echo; echo "Done. Restart Studio, then pick Seedance（Dreamina 额度） in the Clip dialog."
read -n 1 -s -r -p "Press any key to close"
