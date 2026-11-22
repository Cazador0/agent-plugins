#!/bin/sh
# Run the repository's verification gates and print a compact git summary.
# Usage: bash .agents/skills/agent-handoff/scripts/verify-session.sh
# Exit code is non-zero if any gate fails.
set -u

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
repo_root=$(CDPATH= cd -- "$script_dir/../../../.." && pwd)
cd "$repo_root"

failed=0

echo "== git state =="
git status --short --branch
echo

echo "== untracked files over 1 MB (must be LFS-covered before staging) =="
big=$(git ls-files --others --exclude-standard -z \
  | xargs -0 -I{} sh -c 'test -f "{}" && du -k "{}"' 2>/dev/null \
  | awk '$1 > 1024')
if [ -n "$big" ]; then
  echo "$big"
  echo "WARNING: add these paths to .gitattributes before git add, or leave them uncommitted."
  failed=1
else
  echo "none"
fi
echo

echo "== make check =="
if make check; then
  echo "make check: PASS"
else
  echo "make check: FAIL"
  failed=1
fi
echo

echo "== make verify =="
if make verify; then
  echo "make verify: PASS"
else
  echo "make verify: FAIL"
  failed=1
fi
echo

if [ "$failed" -ne 0 ]; then
  echo "RESULT: FAIL — do not declare done. Fix the failures above or report them."
  exit 1
fi
echo "RESULT: PASS — gates green. Append your entry to"
echo ".agents/skills/agent-handoff/memory/session-log.md before ending the session."
