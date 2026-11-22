# Unit 6 — ASSEMBLY

## SITUATION

`mcp_server` is a working stdio skeleton for a JSON-RPC-style protocol. It
builds green and its tests pass. Run it now, before reading further:

```
$ dune build          # clean
$ dune runtest        # message: ok
$ dune exec bin/main.exe
```

The layout is the ordinary one:

```
mcp_server/
├── dune-project              (lang dune 3.14)
├── lib/dune                  (library (name mcp))
├── lib/message.ml            the protocol types
├── lib/message.mli           the interface discipline
├── bin/dune                  (executable (name main) (libraries mcp))
├── bin/main.ml               the server loop
├── bin/frame.ml              Content-Length framing   <-- note where this is
├── test/dune                 (test (name test_message) (libraries mcp))
└── test/test_message.ml      stdlib assertions, no test framework
```

`bin/frame.ml` is where it went wrong, and it went wrong the way it always
does: framing was three lines of `main.ml` on the first day, so it got its
own file next to `main.ml`, and it has been there ever since. It is now the
part of the server most likely to be subtly broken — MCP over a pipe uses
CRLF line endings, `input_line` leaves the `\r` on the end, and
`int_of_string " 42\r"` is `None`. A server that mishandles this does not
crash. It stalls, waiting for a body it never decided to read.

Nobody has ever tested it.

## THE TASK

Write a test for `Frame.parse_header`.

Add `test/test_frame.ml`, using the harness at the top of
`test/test_message.ml` (copy `check` and `done_` — that is the whole
framework; there is no alcotest here and you do not need one). It must
print `frame: ok` when it passes, and cover at least:

- a plain `Content-Length: 42` header
- no space after the colon
- **a trailing `\r`, as `input_line` hands it to you**
- a negative length
- a non-numeric value
- a header that is not `Content-Length`
- `encode` and `parse_header` agreeing on a round trip

Do not change what `frame.ml` does. Do not copy it. Keep the filename and
the function names.

You will not get very far before the build stops you. **The error is the
lesson — read it, and work out what it is actually telling you, before you
start moving files around.** You will meet it twice, with identical
wording, for two entirely different reasons. Both are on the list below.

## THE THREE SURPRISES

You are going to hit all three. They are listed here so you can name them
when they happen, not so you can avoid them.

1. **A library's modules are wrapped.** `message.ml` inside
   `(library (name mcp))` is `Mcp.Message`, never `Message`. Dune
   synthesises a module `Mcp` and puts everything under it. Inside `lib/`
   the modules still see each other unqualified, which is exactly why this
   surprises people at the boundary and not before.
2. **An executable's modules are not shareable.** Nothing can depend on a
   module of an `(executable ...)` — not another executable, not a test.
   This is not a rule you could have guessed and it is not a limitation to
   work around; it is the reason the `lib/ bin/ test/` layout exists.
3. **The declaration is separate from the thing existing.** A file in a
   directory is not a module of the build. A library next door is not a
   dependency. `(names ...)` and `(libraries ...)` are what make them so,
   and dune does not warn you about the file you forgot to declare — it
   silently ignores it. Watch for this at step 1.

## DONE WHEN

```
$ bash check.sh
```

prints

```
ASSEMBLED - moved to lib, both tests run, both mutants killed
```

and exits 0. That is four conditions:

1. `bin/frame.ml` is gone and `lib/frame.ml` exists — moved, not copied.
2. `dune build` is clean.
3. `dune runtest` is green and prints **both** `message: ok` and
   `frame: ok`.
4. Two deliberately broken versions of `frame.ml` are swapped in behind
   your back, and your test suite **fails** against each of them.

Condition 4 is the real one. A test that passes against a correct
implementation and also passes against a broken one has told you nothing.
Both mutants are bugs this module is genuinely prone to; one of them is the
`\r`.

## TWO EXPERIMENTS WORTH RUNNING

Both take ten seconds and both produce a real error you should be able to
recognise on sight later.

**Surprise 3, the `(libraries ...)` half.** Delete `(libraries mcp)` from
`test/dune` and build:

```
Error: Unbound module Mcp
Hint: Did you mean Map?
```

Not `Unbound module Message`. The whole library vanished, because the
dependency existing on disk is not the same as it being declared.

**Surprise 3, the silent half.** With `test/dune` back as
`(test (name test_message) ...)`, put deliberate garbage in
`test/test_frame.ml` — not OCaml at all — and run `dune build`. It exits 0.
Dune links only the modules reachable from the executable it was told to
build, and says nothing about the rest.
