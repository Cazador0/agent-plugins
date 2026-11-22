#!/bin/sh
# Create a dated handoff in docs/handoffs/ from the skill template.
# Usage: bash .agents/skills/agent-handoff/scripts/new-handoff.sh <slug>
set -eu

if [ $# -ne 1 ]; then
  echo "usage: $0 <slug>   (lowercase letters, digits, hyphens)" >&2
  exit 2
fi

slug="$1"
case "$slug" in
  *[!a-z0-9-]*)
    echo "error: slug must match ^[a-z0-9-]+$" >&2
    exit 2
    ;;
esac

# Resolve the repository root from this script's location so the script works
# regardless of the caller's working directory.
script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
repo_root=$(CDPATH= cd -- "$script_dir/../../../.." && pwd)
cd "$repo_root"

date=$(date +%Y-%m-%d)
out="docs/handoffs/${date}-${slug}.md"

if [ -e "$out" ]; then
  echo "error: $out already exists; edit it instead of overwriting" >&2
  exit 1
fi

mkdir -p docs/handoffs
sed -e "s/<YYYY-MM-DD>/${date}/g" \
    -e "s/<short slug>/${slug}/g" \
    .agents/skills/agent-handoff/templates/handoff.md > "$out"

branch=$(git rev-parse --abbrev-ref HEAD)
sha=$(git rev-parse HEAD)

echo "created: $out"
echo "current branch: $branch"
echo "current HEAD:   $sha"
echo
echo "Next: fill in every section. Replace <branch-name> with '$branch' and"
echo "<full SHA of main or base branch> with the base SHA (see 'git merge-base HEAD origin/main')."
