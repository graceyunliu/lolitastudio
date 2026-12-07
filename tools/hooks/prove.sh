#!/bin/sh
# Proves the pre-commit hook (AGE-397) on this machine without touching your working folder.
# It makes a throwaway copy of the repo in /tmp, breaks one test there, tries to commit (must be refused),
# then commits a harmless change (must pass), and deletes the copy.
set -u
src=$(git rev-parse --show-toplevel) || exit 1
tmp=$(mktemp -d /tmp/studio-hook-proof.XXXXXX)
git -C "$src" worktree add -q --detach "$tmp/wt" HEAD || exit 1
cd "$tmp/wt"
sed -i.bak 's/("inside it (L029).", "inside it.")/("inside it (L029).", "WRONG ON PURPOSE")/' pipeline/tests/test_nocodes.py && rm -f pipeline/tests/test_nocodes.py.bak
git add pipeline/tests/test_nocodes.py
if git -c user.name=proof -c user.email=proof@local commit -q -m "proof: must be refused" >/dev/null 2>&1; then
  r1="FAIL: the broken commit went through"
else
  r1="PASS: the broken commit was refused"
fi
git checkout -q -- pipeline/tests/test_nocodes.py 2>/dev/null; git reset -q
echo "# proof" >> pipeline/tests/test_nocodes.py; git add pipeline/tests/test_nocodes.py
if git -c user.name=proof -c user.email=proof@local commit -q -m "proof: must pass" >/dev/null 2>&1; then
  r2="PASS: the clean commit went through"
else
  r2="FAIL: the clean commit was refused"
fi
cd "$src"; git worktree remove --force "$tmp/wt"; rm -rf "$tmp"
echo "$r1"; echo "$r2"
