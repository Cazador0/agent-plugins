#!/usr/bin/env bash
# ocheck.sh — compile and run a snippet, showing the compiler's real output.
#
# Two jobs. The first is honesty: never hand a learner code you have not run.
# OCaml is unforgiving about types and its stdlib is smaller than people expect,
# so plausible-looking code is often wrong code. The second is pedagogy: the
# compiler's own words are the lesson. Show the learner the actual error text,
# not your paraphrase of it — reading OCaml errors is a skill they need, and
# they only build it by seeing real ones.
#
# Usage:
#   ocheck.sh foo.ml              typecheck, then run; prints warnings + output
#   ocheck.sh --check foo.ml      typecheck only (fast; use while iterating)
#   ocheck.sh --sig foo.ml        print the INFERRED signature (ocamlc -i)
#   ocheck.sh -e 'List.map succ [1;2;3]'   evaluate one expression
#
# --sig is the most underused teaching tool in OCaml. It answers "what does the
# compiler actually think I wrote?" — which is the question behind most confusion
# about weak type variables, missing arguments, and over-general functions.

set -uo pipefail

MODE=run
SRC=""
EXPR=""

while [ $# -gt 0 ]; do
  case "$1" in
    --check) MODE=check; shift ;;
    --sig)   MODE=sig;   shift ;;
    -e)      MODE=expr; EXPR="${2:-}"; shift 2 ;;
    -h|--help) sed -n '2,20p' "$0"; exit 0 ;;
    *)       SRC="$1"; shift ;;
  esac
done

command -v ocamlc >/dev/null 2>&1 || {
  echo "ocheck: no ocamlc on PATH. Run scripts/ocaml_env.sh --install first," >&2
  echo "        or tell the learner these examples are unverified." >&2
  exit 127
}

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

if [ "$MODE" = "expr" ]; then
  # Expression mode goes through the toplevel so the inferred TYPE is printed
  # alongside the value — usually the more interesting half of the answer.
  printf '%s;;\n' "$EXPR" \
    | ocaml -noprompt 2>&1 \
    | grep -v -e '^OCaml version' -e '^Enter #help' -e '^[[:space:]]*$'
  exit ${PIPESTATUS[1]}
fi

[ -n "$SRC" ] && [ -f "$SRC" ] || { echo "ocheck: give me a .ml file or -e 'expr'" >&2; exit 2; }

BASE=$(basename "$SRC" .ml)
cp "$SRC" "$TMP/$BASE.ml"
cd "$TMP" || exit 1

if [ "$MODE" = "sig" ]; then
  echo "--- inferred signature of $SRC ---"
  ocamlc -i "$BASE.ml"
  exit $?
fi

echo "--- typecheck: $SRC ---"
if ! ocamlc -c "$BASE.ml" 2>&1; then
  echo "--- RESULT: does not compile ---"
  exit 1
fi
echo "(typechecks)"

[ "$MODE" = "check" ] && exit 0

echo "--- run ---"
# Link from the .cmo we just built so warnings aren't printed a second time.
if ! ocamlc -o "$BASE.exe" "$BASE.cmo" 2>&1; then
  echo "--- RESULT: compiled, but has no entry point to run ---"
  exit 1
fi
OCAMLRUNPARAM=b "./$BASE.exe"
rc=$?
echo "--- RESULT: exit $rc ---"
exit $rc
