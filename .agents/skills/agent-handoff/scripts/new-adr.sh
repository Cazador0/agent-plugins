#!/bin/sh
# Create the next numbered ADR in docs/decisions/ from the skill template and
# append a row to the index table in docs/decisions/README.md.
# Usage: bash .agents/skills/agent-handoff/scripts/new-adr.sh <slug> [title]
set -eu

if [ $# -lt 1 ] || [ $# -gt 2 ]; then
  echo "usage: $0 <slug> [title]" >&2
  exit 2
fi

slug="$1"
title="${2:-$slug}"
case "$slug" in
  *[!a-z0-9-]*)
    echo "error: slug must match ^[a-z0-9-]+$" >&2
    exit 2
    ;;
esac

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
repo_root=$(CDPATH= cd -- "$script_dir/../../../.." && pwd)
cd "$repo_root"

# Next number = highest existing NNN + 1. Works with any padding gaps.
last=$(ls docs/decisions/[0-9][0-9][0-9]-*.md 2>/dev/null \
  | sed 's#.*/\([0-9][0-9][0-9]\)-.*#\1#' | sort | tail -1)
if [ -z "$last" ]; then
  next=001
else
  next=$(printf '%03d' $((10#$last + 1)))
fi

out="docs/decisions/${next}-${slug}.md"
if [ -e "$out" ]; then
  echo "error: $out already exists" >&2
  exit 1
fi

date=$(date +%Y-%m-%d)
sed -e "s/<NNN>/${next}/g" \
    -e "s/<Title>/${title}/g" \
    -e "s/<YYYY-MM-DD>/${date}/g" \
    .agents/skills/agent-handoff/templates/adr.md > "$out"

# Append to the index table in docs/decisions/README.md, right after the last
# existing table row (lines starting with "| [").
index="docs/decisions/README.md"
row="| [${next}](${next}-${slug}.md) | ${date} | Proposed | ${title} |"
awk -v row="$row" '
  { lines[NR] = $0 }
  END {
    last_row = 0
    for (i = 1; i <= NR; i++) if (lines[i] ~ /^\| \[/) last_row = i
    for (i = 1; i <= NR; i++) {
      print lines[i]
      if (i == last_row) print row
    }
  }
' "$index" > "$index.tmp" && mv "$index.tmp" "$index"

echo "created: $out"
echo "updated: $index"
echo "Status is Proposed. Do not change to Accepted without explicit user approval."
