# Unit 4 — BOUNDARY

## SITUATION

`Symbol` is the interner in a compiler front end: it hands each distinct
identifier a small integer so that comparing identifiers is an integer
comparison and a map keyed by one is cheap. The integer is an index into a
private array — it means nothing outside this process, and nothing for
indices this module did not hand out. The implementation is correct. The
interface was bootstrapped with `ocamlc -i symbol.ml > symbol.mli` and
shipped as generated, so everything the module happens to define is public.

## THE TASK

Narrow `symbol.mli`. It is the only file you edit.

`ocamlc -i` tells you what you wrote; it cannot tell you what you meant.
Deleting from its output is the design act. Sixteen entries are exported.
Decide for each one whether a caller outside this module should be able to
do that, and delete the rest — then decide what `type t` should say.

One of the entries you will be tempted to keep is the whole exercise. It
has a real reason to exist, an honest doc comment, and it makes `type t`
abstract and pointless at the same time. Find it by reading, before you
run anything.

## DONE WHEN

```
$ bash check.sh
```

prints

```
BOUNDARY HELD - demo.ml compiles, all 7 misuse cases rejected
```

and exits 0. That is: `symbol.ml` still matches its interface, `demo.ml`
(every legitimate use) still compiles, and each of the seven cases in
`misuse.ml` fails to compile **on its own**. All seven compile today.

`check.sh` prints the compiler's verbatim words for each rejection. Read
them — telling `Unbound value Symbol.of_id` apart from `This expression has
type int but an expression was expected of type Symbol.t` is telling
"I removed a capability" apart from "I removed a representation."

## FILES

| file | |
|---|---|
| `symbol.mli` | **the file you edit.** The generated, over-broad interface. |
| `symbol.ml` | the implementation. Correct. Do not edit. |
| `demo.ml` | legitimate callers. Must still compile. Do not edit. |
| `misuse.ml` | the grader: seven illegal things. Must all fail. Do not edit. |
| `check.sh` | runs all of the above. |

## RULES

OCaml 4.14, stdlib only. You may only make the interface *smaller* —
hide values, hide a type's definition. An `.mli` cannot rename, re-type,
or add anything; if you try, step 1 of `check.sh` will say so.

Do not read `misuse.ml` until you have narrowed the interface. It names
the answers. The exercise is finding them in `symbol.mli` alone.

## WHEN YOU ARE GREEN

Two questions worth answering out loud:

1. How many entries did you delete before you ran `check.sh` the first
   time, and which one did you nearly keep?
2. `hash : t -> int` survives and `id : t -> int` does not. Same type,
   and in this implementation the same body. What is doing the work?

Reference answer and notes: `../solutions/unit4_boundary_ref.mli`.
