# Browser checks: when they run and how to set up Playwright

Three tiers (Grace, Dec 9):

| When | What runs | Time |
|---|---|---|
| Every commit with code, rules, tests or team files | `bin/check fast`, no browser | about 50 s |
| A commit that changes a screen file | plus `tests/test_ui_tabs.py`, one browser smoke test | about 1 min more |
| A big push, automatically | `pipeline/bin/check ui`, the full browser suite (7 suites) | about 4 min |

Screen files: `bin/ui.html`, `bin/ui.py`, `bin/demand.html`, `bin/studio_routes.py`, `bin/studio_preproduction_routes.py`.
The first two run in `tools/hooks/pre-commit`. The third runs in `tools/hooks/pre-push`, by itself, when the
push is big: since the full suite last passed, the screen files changed in 3 or more commits or by 150 or more
lines. Smaller pushes go through and keep adding up until they reach that size. A pass is recorded in
`.git/studio-ui-last-pass`. When the suite is due and Playwright is missing, the push is refused.
If you push some other way than `git push` from this clone, run `pipeline/bin/check ui` yourself under the same rule.

## On Grace's Mac (Terminal, Codex CLI)

Playwright is already installed for the system Python 3.9 (`~/Library/Python/3.9`). Check it:

    python3 -c "import playwright; print('ok')"
    python3 -m playwright install chromium     # once, if Chromium is missing

Then run the browser suites from the repo root and read the result before committing:

    cd ~/lolitagc && pipeline/bin/check ui

## In a Linux sandbox (cloud agent, Codex cloud, a Claude VM)

The home disk may be full, so install into /tmp. Chromium also needs four libraries the sandbox
usually lacks; `apt-get download` works without root.

    export PYTHONUSERBASE=/tmp/pw TMPDIR=/tmp PLAYWRIGHT_BROWSERS_PATH=/tmp/pw/browsers
    python3 -m pip install --user playwright
    python3 -m playwright install chromium
    mkdir -p /tmp/debs && cd /tmp/debs && apt-get download libatk1.0-0 libxdamage1 libatspi2.0-0 libatk-bridge2.0-0
    for d in *.deb; do dpkg-deb -x "$d" /tmp/libs; done
    export LD_LIBRARY_PATH=$(find /tmp/libs -name '*.so*' -printf '%h\n' | sort -u | tr '\n' ':')

Check that Chromium starts (it should print an empty page):

    "$(find /tmp/pw/browsers -name chrome-headless-shell -type f | head -1)" --headless --no-sandbox --dump-dom about:blank

Keep those exports in the same shell when you run `pipeline/bin/check ui` and `git commit`.
"Show in Finder" cannot do anything on Linux; that one result can be ignored there.

## Rules

- Never use `git commit --no-verify` to get past a failing check. Fix the code or the outdated test.
  If a test is truly outdated, update the test in its own commit and say which change made it outdated.
- The tests read frozen fixtures (`tests/fixtures/projects-2026-11-29/`), not Grace's live projects.
- Design budgets (`rules/ux-baseline.json`, the header height in `test_slice1.py`) are Grace's call.
  Do not raise them to make a check pass; report the number and ask.
