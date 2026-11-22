# Unit 6 — reference solution

The completed project. `bash check.sh` here prints
`ASSEMBLED - moved to lib, both tests run, both mutants killed` and exits 0.

## The exact moves, in the order the compiler forces them

**1. Write `test/test_frame.ml`. Run `dune runtest`. Nothing happens.**

Output is `message: ok` and exit 0 — the new file is not built, not run,
not mentioned. `(test (name test_message))` declares one executable, and
dune links only the modules reachable from it. A stray `.ml` in the
directory is silently dropped; it can contain syntax errors and `dune
build` will still exit 0.

*Surprise 3: the file existing is not the declaration.*

**2. `test/dune` → `(tests (names test_message test_frame) (libraries mcp))`.**

```
File "test/test_frame.ml", line 9, characters 24-42:
9 |   check "plain header" (Frame.parse_header "Content-Length: 42" = Some 42);
                            ^^^^^^^^^^^^^^^^^^
Error: Unbound module Frame
```

`frame.ml` is a module of the `main` executable. Nothing can depend on a
module of an executable — no `(libraries ...)` line reaches it, because
there is nothing to name. The test cannot be written until the code moves.

*Surprise 2: executables aren't shareable.*

**3. `mv bin/frame.ml lib/frame.ml`.** Contents unchanged. Now two errors:

```
File "bin/main.ml", line 16, characters 12-30:
16 |       match Frame.parse_header line with
                 ^^^^^^^^^^^^^^^^^^
Error: Unbound module Frame
File "test/test_frame.ml", line 9, characters 24-42:
...
Error: Unbound module Frame
```

Identical wording to step 2, completely different cause. In step 2 the
module was invisible. Here it is visible under a different name: dune
wraps a library's modules under a synthesised module named after the
library, so `frame.ml` in `(library (name mcp))` is `Mcp.Frame`. Note that
`bin/main.ml` broke too — its `(libraries mcp)` was always there, but the
name it used for this module was not the library's name for it.

*Surprise 1: wrapped libraries.*

**4. `Frame.` → `Mcp.Frame.` in `bin/main.ml`; `open Mcp.Frame` in the test.**
Green.

## What is in the finished tree

| file | change |
|---|---|
| `lib/frame.ml` | moved from `bin/`, byte for byte |
| `bin/main.ml` | `Frame.x` → `Mcp.Frame.x`, three call sites |
| `test/dune` | `(test (name ...))` → `(tests (names ...))` |
| `test/test_frame.ml` | new, 15 assertions, stdlib only |

## Why the test suite is the size it is

`check.sh` swaps two broken `frame.ml`s in behind the learner's back and
requires the suite to fail against each:

- `check/frame_mutant_crlf.ml.txt` strips the space after the colon but not
  the `\r`. Killed only by an assertion that feeds a trailing CR — the bug
  the module exists to prevent, and the one a happy-path test misses.
- `check/frame_mutant_negative.ml.txt` drops the `len >= 0` guard. Killed
  only by asserting `parse_header "Content-Length: -1" = None`.

A suite of "plain header parses, wrong header doesn't" passes conditions
1–3 and fails condition 4. That gap is the point of the exercise's second
half: extraction makes the test *possible*, it does not make it *good*.

## No external libraries

stdlib and dune only, throughout. `test_message.ml` carries the whole
harness in fourteen lines — a `failures` counter, `check`, and an exit
code. `dune runtest` treats a non-zero exit as a failure; that is the
entire contract a test framework has to satisfy.
