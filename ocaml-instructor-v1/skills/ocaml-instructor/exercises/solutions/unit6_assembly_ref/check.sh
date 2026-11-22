#!/usr/bin/env bash
# ====================================================================
# check.sh — the objective DONE WHEN for Unit 6.
# ====================================================================
#
#   1. bin/frame.ml is gone and lib/frame.ml exists.   (you moved it)
#   2. `dune build` is clean.                          (both callers fixed)
#   3. `dune runtest` is green and BOTH tests ran.     (yours is registered)
#   4. Two broken versions of frame.ml, swapped in behind your back, make
#      `dune runtest` FAIL.                            (your test tests)
#
# Step 4 is the one that matters. A test that passes against a correct
# implementation and also passes against a broken one has told you
# nothing. Each mutant is a real bug this module is prone to; your test
# has to be the reason it cannot ship.
#
# stdlib + dune only. No opam, no network, no alcotest.

set -uo pipefail
DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
cd "$DIR" || exit 1

fail() { echo; echo "NOT DONE — $1"; exit 1; }

echo "--- 1. the move ---"
[ -f bin/frame.ml ] && fail "bin/frame.ml still exists. A test cannot depend on a
           module of an executable. The file has to move to lib/, not be
           copied there — two copies drift and only one is tested."
[ -f lib/frame.ml ] || fail "lib/frame.ml does not exist. Move bin/frame.ml into
           the library; keep the filename and the function names."
echo "bin/frame.ml gone, lib/frame.ml present."

echo
echo "--- 2. dune build ---"
if ! out=$(dune build 2>&1); then
  echo "$out"
  fail "the project does not build. If this says 'Unbound module Frame' in
           bin/main.ml, that is surprise 1: message.ml in (library (name mcp))
           is Mcp.Message, and frame.ml is now Mcp.Frame."
fi
echo "dune build clean."

echo
echo "--- 3. dune runtest ---"
if ! out=$(dune runtest --force 2>&1); then
  echo "$out"; fail "dune runtest is not green."
fi
echo "$out" | sed 's/^/    /'
echo "$out" | grep -q "message: ok" || fail "test_message did not run. Did you drop it
           from the (tests (names ...)) list?"
echo "$out" | grep -q "frame: ok"   || fail "no line 'frame: ok' in the output, so your
           frame test never ran. A (test (name X)) stanza declares exactly ONE
           executable and dune does NOT warn about the other .ml files in the
           directory — it silently ignores them. Two tests need
           (tests (names test_message test_frame) (libraries mcp))."
echo "both tests ran and passed."

echo
echo "--- 4. mutation: your test must reject a broken frame.ml ---"
status=0
for m in check/frame_mutant_*.ml.txt; do
  name=$(basename "$m" .ml.txt)
  TMP=$(mktemp -d)
  tar -cf - --exclude=_build --exclude=.git . 2>/dev/null | (cd "$TMP" && tar -xf -)
  cp "$m" "$TMP/lib/frame.ml"
  if (cd "$TMP" && dune runtest --force >/dev/null 2>&1); then
    echo "  SURVIVED  $name"
    awk '/^\(\*/,/\*\)/' "$m" | sed 's/^(\* *//;s/ *\*)$//;s/^ */            /' 
    status=1
  else
    echo "  killed    $name"
  fi
  rm -rf "$TMP"
done
[ "$status" -eq 0 ] || fail "a broken frame.ml passed your test suite. Add the case
           described next to each SURVIVED line above."

echo
echo "ASSEMBLED - moved to lib, both tests run, both mutants killed"
exit 0
