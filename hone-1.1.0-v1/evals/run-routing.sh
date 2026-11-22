#!/usr/bin/env bash
# Routing tier — headless, billed. Replays every routing query against a
# session with hone loaded and records whether the reply names the expected
# /hone:<skill> command. Only meaningful if the mechanism probe upheld that a
# disabled skill's description reaches the model (see evals/results/).
#
# Usage: evals/run-routing.sh <outdir> [runs-per-query]
# Uses your default model config on purpose — no --model flag.
set -euo pipefail

repo="$(cd "$(dirname "$0")/.." && pwd)"
out="${1:?usage: run-routing.sh <outdir> [runs-per-query]}"
runs="${2:-3}"
mkdir -p "$out"
workdir="$(mktemp -d)"

for f in "$repo"/evals/routing/*.jsonl; do
  skill="$(basename "$f" .jsonl)"
  csv="$out/$skill.csv"
  : > "$csv"
  while IFS= read -r line; do
    [ -z "$line" ] && continue
    id="$(node -e 'console.log(JSON.parse(process.argv[1]).id)' "$line")"
    label="$(node -e 'console.log(JSON.parse(process.argv[1]).label)' "$line")"
    query="$(node -e 'console.log(JSON.parse(process.argv[1]).query)' "$line")"
    for r in $(seq 1 "$runs"); do
      reply="$(cd "$workdir" && claude -p --strict-mcp-config --plugin-dir "$repo" "$query" 2>/dev/null || true)"
      hit=0
      printf '%s' "$reply" | grep -qi "hone:$skill" && hit=1
      echo "$id,$label,$r,$hit" >> "$csv"
      echo "  $skill $id run$r label=$label hit=$hit"
    done
  done < "$f"
done

node -e '
const fs = require("fs");
for (const skill of ["audit", "design"]) {
  const rows = fs.readFileSync(process.argv[1] + "/" + skill + ".csv", "utf8")
    .trim().split("\n").map(l => l.split(","));
  const rate = (label) => {
    const mine = rows.filter(r => r[1] === label);
    return mine.filter(r => r[3] === "1").length + "/" + mine.length;
  };
  console.log(skill + ": positives suggested " + rate("positive") +
    " · negatives (false suggestions) " + rate("negative"));
}' "$out"
