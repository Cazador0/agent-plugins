#!/usr/bin/env bash
# check.sh — the objective DONE WHEN for unit 4.
#
#   1. symbol.mli and symbol.ml must compile together.
#   2. demo.ml must still compile.        (you did not delete too much)
#   3. every case in misuse.ml must NOT compile, on its own.
#                                          (you did not keep too much)
#
# Each misuse case is compiled in its own file: OCaml stops at the first
# error, so seven cases in one file would only ever report one. The
# compiler's verbatim words are printed for each rejection, because
# reading them is half the lesson.

set -uo pipefail
DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
cp "$DIR"/symbol.ml "$DIR"/symbol.mli "$DIR"/demo.ml "$DIR"/misuse.ml "$TMP"/
cd "$TMP" || exit 1

fail() { echo; echo "NOT DONE — $1"; exit 1; }

echo "--- 1. the module ---"
if ! out=$(ocamlc -c symbol.mli 2>&1); then
  echo "$out"; fail "symbol.mli does not compile."
fi
if ! out=$(ocamlc -c symbol.ml 2>&1); then
  echo "$out"
  fail "symbol.ml no longer matches symbol.mli. The .mli may only make the
           implementation SMALLER (hide values, hide a type's definition).
           It cannot rename, re-type, or add anything."
fi
echo "symbol.mli + symbol.ml compile."

echo
echo "--- 2. demo.ml (legitimate uses: must still compile) ---"
if ! out=$(ocamlc -c demo.ml 2>&1); then
  echo "$out"
  fail "demo.ml no longer compiles. You deleted something the public API
           genuinely needs. The error above names it."
fi
echo "demo.ml compiles."

echo
echo "--- 3. misuse.ml (must all be rejected) ---"
awk -v d="$TMP" '
  /^\(\* ===== CASE [0-9]+ ===== \*\)/ { n = $4; f = d "/case" n ".ml" }
  n != "" { print > f }
' misuse.ml

total=0; rejected=0
for f in $(ls case*.ml 2>/dev/null | sort -V); do
  n=${f#case}; n=${n%.ml}
  total=$((total + 1))
  if err=$(ocamlc -c "$f" 2>&1); then
    echo "CASE $n: ACCEPTED — this still compiles, and must not."
    echo "         Something in symbol.mli is still handing this caller"
    echo "         a capability it should not have."
    echo
  else
    rejected=$((rejected + 1))
    echo "CASE $n: rejected."
    echo "$err" | sed 's/^/  | /'
    echo
  fi
done

echo "-------------------------------------------------------------"
if [ "$total" -eq 0 ]; then fail "found no CASE markers in misuse.ml."; fi
if [ "$rejected" -ne "$total" ]; then
  fail "$rejected of $total misuse cases rejected. All $total must be."
fi
echo "BOUNDARY HELD - demo.ml compiles, all $total misuse cases rejected"
exit 0
