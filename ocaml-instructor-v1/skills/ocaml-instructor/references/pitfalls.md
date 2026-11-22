# Pitfalls — the errors that stop intermediate engineers

Every error message here was reproduced against a real compiler. They are
verbatim, not paraphrased, because the exact text is what the learner will see
and pattern-matching on it is the skill being built. Warning text is from 4.14;
5.x output matches in form.

Use this two ways: to decode an error they've hit, and as a source of diagnostic
questions — most entries below have a "tell" you can probe for before they hit
the wall.

**The two entries most worth knowing cold** are the value restriction (§1) and
`r <- !r + 1` (§8), because both produce errors that send the learner in
completely the wrong direction. The first never mentions the real cause and
surfaces at the *second* use; the second reports an object-system error to
someone who has never touched objects.

---

## 1. Value restriction / weak type variables (`'_weak1`)

The most-cited wall in OCaml, and the one where the learner's mental model is
*correct* and the compiler is being conservative. That's what makes it so
disorienting.

```
Error: The type of this expression, '_weak1 option ref,
       contains type variables that cannot be generalized
```

In the toplevel it appears *silently* instead, which is worse — you get a value
that mysteriously stops working later:

```
val store : '_weak1 option ref = {contents = None}
```

**The nasty variant has no `ref` in sight:**

```ocaml
let replicate n x = List.init n (fun _ -> x)
let replicate_5 = replicate 5      (* looks polymorphic. isn't. *)
let a = replicate_5 true           (* silently fixes it to bool, forever *)
let b = replicate_5 21
```
```
File "z.ml", line 4, characters 20-22:
4 | let b = replicate_5 21
                        ^^
Error: This expression has type int but an expression was expected of type
         bool
```

Read that as a learner: the error is at the *fourth* line, blames the *argument*,
and never says "value restriction". There is no path from this message to the
cause.

**The concept:** `'_weak1` is not a type variable. It's a hole for exactly one
type, not yet known. Any value returned by a *function application* might be
hiding mutable state, so OCaml refuses to generalize it — otherwise you could
store an `int` in a `ref` and read back a function.

**Fixes, in teaching order:**
1. **Eta-expand.** `let replicate_5 x = replicate 5 x`. A syntactic `fun` is a
   value, so it generalizes.
2. **Annotate.** `let store : int option ref = ref None`.
3. Know the *relaxed* value restriction exists — covariant positions do
   generalize, so `let f () = []` gets `unit -> 'a list`. This is why the problem
   seems to strike at random.

**Heuristic to give them:** *if you named a partial application, you probably
wanted a function — put the argument back.*

**Diagnostic move:** `ocheck.sh --sig` on their file. `'_weak` in the output names
the problem before it detonates three edits later.

---

## 2. `let` vs `let rec`

Modern OCaml handles this well — show them the hint, it builds trust in the
compiler:

```
File "z.ml", line 1, characters 38-42:
1 | let fact n = if n = 0 then 1 else n * fact (n-1)
                                          ^^^^
Error: Unbound value fact
Hint: If this is a recursive definition,
you should add the 'rec' keyword on line 1
```

**The concept, and it's worth giving:** `let` doesn't bind its own name in its
body. That's not arbitrary — it's what makes shadowing coherent, so `let x = x + 1`
can refer to the outer `x`. `rec` opts in to self-reference.

**Where the good hint disappears:** mutual recursion. Two sequential `let rec`s
give a bare `Unbound value`; you need `let rec f ... and g ...`.

---

## 3. No operator overloading: `+` vs `+.`, `=` vs `==`

```
File "z.ml", line 1, characters 12-15:
1 | let a = 1 + 2.5
                ^^^
Error: This expression has type float but an expression was expected of type
         int
```

`+` is `int -> int -> int`, full stop — OCaml has no ad-hoc polymorphism. Floats
carry a dot: `+. -. *. /.`, and `**` for power. `^` concatenates strings, `@`
appends lists. Say plainly that this is a real language trade-off, not their
failure; practitioners list it among OCaml's genuine warts.

**Equality is the dangerous one.**

```
"OCaml" == "OCaml"  ->  false
"OCaml" =  "OCaml"  ->  true
[1;2;3] == [1;2;3]  ->  false
(small ints) a == b ->  true      <-- the trap
nan = nan           ->  false
```

`==` is physical (pointer) equality; `=` is structural. The lethal detail is that
`==` **works correctly on ints and other immediates**, so a Java or Python
developer's reflex passes on their `int` test cases and fails silently on strings,
lists, tuples, and records. Note this is the *inverse* of Java, where `==` on
boxed types fails and `.equals` works — the muscle memory is actively harmful.

Also: `=` raises `Invalid_argument` on functional values and can loop forever on
cyclic structures.

---

## 4. `unit`, `;` versus `;;`

**`;;` is not part of the language.** It's a toplevel end-of-input marker, needed
in source files exactly never. Nearly every newcomer sprays it through `.ml` files
because tutorials show REPL transcripts. Teach `let () = ...` for top-level
effects. It's harmless but it's a reliable tell that the REPL/file distinction
hasn't landed.

**`;` is a separator, not a terminator** — a documented beginner stumbling block,
especially that the `then` branch of a conditional can't be followed by one.

```
File "z.ml", line 1, characters 9-10:
1 | let () = 3; print_endline "hi"
             ^
Warning 10 [non-unit-statement]: this expression should have type unit.
```

`e1; e2` means *evaluate `e1`, throw it away, return `e2`*. If `e1` isn't `unit`
you computed something and discarded it — almost always a forgotten argument or
an ignored `result`. Use `ignore e1` when it's deliberate.

---

## 5. Currying and partial application

OCaml gives two diagnostics here, and the **warning** is the useful one:

```
File "z.ml", line 2, characters 14-19:
2 | let n : int = add 1
                  ^^^^^
Warning 5 [ignored-partial-application]: this function application is partial,
maybe some arguments are missing.
...
Error: This expression has type int -> int
       but an expression was expected of type int
```

**Teach the pattern, not the instance:** an arrow in the error where you expected
a ground type *always* means you under-applied. This single heuristic resolves a
large fraction of early type errors, and it generalizes to every ML-family
language they'll ever touch.

---

## 6. Labeled and optional arguments — the erasure rule

```
File "t3.ml", line 1, characters 17-22:
1 | let f ?(x = 0) ?(y = 0) = print_int (x + y)
                     ^^^^^
Warning 16 [unerasable-optional-argument]: this optional argument cannot be erased.
```

**The actual rule:** an optional argument is erased as soon as the first
positional argument defined *after* it is passed. So position is semantics:

```ocaml
let concat x y ?(sep="") = x ^ sep ^ y
concat "a" "b";;
- : ?sep:string -> string = <fun>      (* not a string! *)

let concat x ?(sep="") y = x ^ sep ^ y
let prepend_pound = concat "# ";;
val prepend_pound : ?sep:string -> string -> string   (* preserved *)
```

**Fix:** a trailing `()`. `let range ?(step=1) ~from ~until () = ...`

This is *why* so many real OCaml APIs end in a mysterious unit parameter. It isn't
ceremony — it's the erasure trigger. Newcomers read it as noise and delete it.

**Second-order:** labels are part of the type, so `~f:` code (Base/Core) doesn't
drop into positional code (Stdlib) and vice versa. A major source of "why won't
this compile" when copying between tutorials.

---

## 7. `Printf` format strings are not strings

```
File "z.ml", line 1, characters 23-34:
1 | let () = Printf.printf ("a" ^ "b")
                           ^^^^^^^^^^^
Error: This expression has type string but an expression was expected of type
         ('a, out_channel, unit) format =
           ('a, out_channel, unit, unit, unit, unit)
           CamlinternalFormatBasics.format6
```

`CamlinternalFormatBasics.format6` in someone's first hour reads like a compiler
bug. Defuse it immediately: a string *literal* in format position is magically
coerced to a different type, and that coercion only works on literals. It's the
only way `printf` can be type-checked at compile time in a language with no
runtime type information — which is a genuinely good trade, and worth framing that
way.

**Fixes:** use `%s` and pass the computed string, or concatenate *formats* with
`^^` (not `^`).

---

## 8. Mutation: `ref`, `:=`, `!`, `<-`

The error here actively misleads:

```ocaml
let r = ref 0
let () = r <- !r + 1
```
```
Error: The value r is not an instance variable
```

"Instance variable" refers to OCaml's object system, which the learner has never
touched. This sends people down a completely wrong path — intercept it fast.

**The model that collapses all of it:** a `ref` *is* a record with one mutable
field named `contents`. They're the same thing. So:

- `!r` — read (**not** boolean negation; that's `not`)
- `r := v` — write a ref, which is just sugar for `r.contents <- v`
- `record.field <- v` — write a mutable record field
- `arr.(i) <- v` — write an array slot

Teaching `ref` as *derived from* mutable records turns four rules into one. And
flag `!` explicitly for C/Rust/Java people — reading `!x` as "not x" is a silent
misreading at best.

---

## 9. Non-exhaustive match — sell it as a feature

```
File "t1.ml", line 2, characters 10-44:
2 | let f c = match c with Red -> 1 | Green -> 2
              ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
Warning 8 [partial-match]: this pattern-matching is not exhaustive.
Here is an example of a case that is not matched:
Blue
```

The compiler *constructs a counterexample*. Show that off.

**The intervention that matters:** teach them not to reflexively write
`| _ -> assert false`. A catch-all destroys the refactoring superpower — add a
constructor later and every match that needs updating goes silent. Production
OCaml teams avoid catch-alls in important code precisely to keep this working.

Make the causal link explicit, because a learner who defaults to `| _ ->` has
disabled the best reason to use OCaml and won't discover the loss for months.
Then show them `-warn-error +8` in dune, since engineers from other languages
have a deep habit of ignoring warnings.

---

## 10. Nested `match` swallows the following arms

```
File "z.ml", line 5, characters 4-13:
5 |   | Cancelled -> "c"
        ^^^^^^^^^
Error: This variant pattern is expected to have type reason
       There is no constructor Cancelled within type reason
```

**OCaml is not layout-sensitive.** Indentation is decorative. An inner `match`
swallows every subsequent `|` arm. Python, Haskell, and Scala refugees are hit
hard because their intuition says indentation disambiguates.

Three fixes: parenthesize the inner match; `begin ... end` (identical to parens,
purely readability); or hoist it into a named function — usually the best answer,
since it's also better design.

---

## 11. Records: field disambiguation

```ocaml
type r = { words : int }
type s = { words : string }
let f x = x.words + 1
```
```
Error: This expression has type string but an expression was expected of type
         int
```

The *last* definition of `words` wins. The error blames the arithmetic, not the
ambiguity. Cross-module, the same thing surfaces as `Error: Unbound record field
words` — OCaml deliberately does not search other modules for field names.

Fixes: annotate the argument `(x : r)`, or `let open R in`, or `R.(x.words)`.

Top-tier surprise for TypeScript and Go developers, where structural typing or
package-qualified access makes this a non-issue.

---

## 12. `string` vs `bytes`

```
Alert deprecated: Stdlib.String.set
Use Bytes.set/BytesLabels.set instead.
...
Error: This expression has type string but an expression was expected of type
         bytes
```

Since 4.06 `string` is immutable. Mutable sequences are `bytes`; conversion both
ways **copies**.

Also worth saying out loud: `String.length` counts *bytes*, not Unicode
characters. Python 3 developers expecting a sequence of code points get wrong
answers silently, not an error.

---

## 13. Tail recursion — version-sensitive, state the version

```
Fatal error: exception Stack_overflow
```

`List.map` over a few million elements overflows on OCaml 4.x. **This changed in
5.1**, where TRMC made `List.map`, `mapi`, `map2`, `filter`, `filteri`,
`filter_map`, `init`, `of_seq`, `Stdlib.(@)`, `List.append`, and `concat_map`
tail-recursive.

Any advice they find online about this is a coin flip on whether it predates the
change. Check `bash scripts/ocaml_env.sh` and say which version you're speaking about.

Still true on every version: `Stack_overflow` carries no line number and no
backtrace unless `OCAMLRUNPARAM=b` is set (`ocheck.sh` sets it), and
`List.fold_left` is tail-recursive while `fold_right` is not.

---

## 14. `List.nth` in a loop

O(n) access, raises on short lists — but performance isn't the lesson. **Reaching
for `nth` means the loop was mistranslated.** `for i = 0 to n-1 do ... List.nth l i ... done`
is O(n²) *and* non-idiomatic, and Go and Java developers write it constantly
because `l[i]` was free where they came from.

The tell to teach: if you want indexing, you want an `array`. If you want
traversal, you want `iter`/`map`/`fold`.

---

## 15. Polymorphic variants (`` `Foo ``)

Learners usually meet backtick variants by accident, inside a library's error
message, before understanding them. They need no declaration, are structurally
typed, are reusable across types, and produce famously large inferred types like
`` [< `A | `B > `A ] ``.

**Guidance: default to regular variants.** Polymorphic variants cost type-error
legibility and exhaustiveness precision. They earn their place for open or
extensible error sets — where a caller should see exactly which errors a specific
function can produce — not as a default.

---

## 16. GADTs

```
Error: This expression has type state but an expression was expected of type 'a.
This instance of state is ambiguous:
it would escape the scope of its equation
```

Inside a GADT branch a type is locally equal to two things, and the compiler
won't choose. **The rule: GADTs turn inference off. If you use them, you must
annotate** — locally abstract types, `let rec f : type a. a t -> ...`.

Teach *reading* this error so they can back out. Don't teach GADT authorship
early; practitioners routinely advise avoiding them unless genuinely necessary.

---

## 17. Shadowing is not mutation

`let x = 5` after `let x = 3` creates a new binding in a new scope. Closures made
earlier still see the old value. Python and JS developers read a second `let` as
reassignment and then can't explain the closure behavior they observe.

Related, and maddening, mostly in the toplevel: redefining a *type* with the same
name gives

```
This expression has type my_type but an expression was expected of type my_type
```

Same name, different types. Name it so they don't lose an hour.

---

## 18. `Unbound module` — three causes, one message

Almost always dune, not OCaml.

```
File "test/parsing_test.ml", line 8, characters 11-25:
8 |   peq "0" (Syntax.program [ IntLiteral 0 ]);
               ^^^^^^^^^^^^^^
Error: Unbound module Syntax
```

1. **Library wrapping.** `(library (name foo))` wraps its modules: `bar.ml`
   becomes `Foo.Bar`, not `Bar`.
2. **Executable modules aren't shareable.** A test can't see an executable's
   modules — you must extract a `(library ...)` that both depend on. This is a
   structural requirement newcomers cannot guess.
3. **Missing `(libraries ...)` entry** in the `dune` file.

The mental model that fixes all three: dune's `(name)` in a library stanza is
simultaneously the wrapper module name and the dependency key. And "library"
means three different things in this ecosystem — nothing in the language, an
archive to the compiler, a build grouping to dune.

**Related and infuriating:** the editor and terminal can be on different opam
switches, so `ocamllsp` reports `Unbound module` while `dune build` succeeds.
Check `eval $(opam env)` first, always.

---

## 19. Argument evaluation order is unspecified

`f (print "a") (print "b")` does not evaluate left to right. Current
implementations go right to left, but this is *unspecified*, not a guarantee —
teach it as "never depend on it," not as "right to left." Sequence explicitly with
`let ... in` or `;`.
