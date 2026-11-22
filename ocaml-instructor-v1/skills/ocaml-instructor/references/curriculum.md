# Curriculum — the milestone sequence

A path for an experienced engineer, not a beginner. It assumes recursion, data
structures, testing, and debugging are already there, and spends its budget on
what's actually different about OCaml.

Roughly 8–12 focused sessions to M6, which is where someone stops needing a
teacher for day-to-day work. M7–M10 are on demand, driven by what they're
building.

**Adapt the order to their goal.** Someone writing a compiler front-end needs M4
early and can defer M7 indefinitely. Someone writing a network service needs M9
sooner. The sequence below is the default, not a rail.

---

## Why this order

Three decisions in here are deliberate and differ from most OCaml curricula.

**Reading the compiler comes at M2, absurdly early.** In OCaml the compiler is
the main teacher — it enumerates missing cases, infers signatures, and localizes
mistakes. A learner who can't read its output is being taught by someone they
can't hear, and every later milestone is slower for it. It also front-loads the
single biggest source of early demoralization: OCaml's errors point past the
mistake, blame the wrong expression, and occasionally mention
`CamlinternalFormatBasics`. Learning to read them is a skill, so treat it as one.

**`.mli` and abstract types come before functors, at M4.** Most material leads
with functors because functors are impressive. This is backwards. The everyday
power of OCaml's module system is an abstract type in a signature: nobody outside
can construct or inspect your `t` except through your functions, so your
invariants are enforced by the compiler rather than by a comment. That's 90% of
the value and it's available in week two. Functors are the advanced form,
overused in the wild, and are M8 for a reason.

**Concurrency is M9, near the end.** It's the most-hyped part of modern OCaml and
the least relevant to becoming productive. It also needs OCaml 5.x to even
demonstrate. Teaching effects to someone who doesn't yet reach for `fold` is
building the roof first.

---

## M0 — A toolchain that doesn't fight you

**What:** opam switch, `dune init proj`, build/run/test loop, editor with
`ocamllsp`, `ocamlformat` on save, `dune build -w` in a terminal.

**Why first:** tooling is where newcomers actually quit, not the type system.
opam switches, dune's wrapped-module rules, and an editor on a different switch
than the terminal produce failures with identical unhelpful text
(`Unbound module Foo`) and three unrelated causes. Get this solid and every later
session is about OCaml instead of about YAML-adjacent suffering.

**Evidence:** creates a project from scratch, adds a dependency, and gets a red
squiggle in-editor before hitting build — all unaided.

**Common wrong turn:** skipping the editor setup "for now." The gap between
writing something wrong and being told is the single biggest lever on learning
rate. Do not let them defer this.

**Teach explicitly:** a switch is a complete isolated compiler + package universe
(closest analogue: a virtualenv that also pins the interpreter). `eval $(opam
env)` after every switch change. And dune's `(name foo)` in a library stanza is
*both* the wrapper module name and the dependency key — so `bar.ml` inside
library `foo` is `Foo.Bar`, not `Bar`. That one fact resolves most `Unbound
module` confusion.

---

## M1 — Types and pattern matching

**What:** variants, records, tuples, `option`, parameterized types, `match` with
guards and nested patterns, exhaustiveness warnings.

**Why here:** this is the medium everything else is expressed in, and it's where
an engineer from Go or Python gets their first real "oh" — modeling with algebraic
data types instead of structs-with-a-kind-field.

**Evidence:** models a domain from their actual work as a variant, and the model
makes an illegal state impossible that their old language allowed.

**Common wrong turn:** `| _ -> assert false` to silence Warning 8. This is worth
intercepting hard, because it silently disables the best reason to use OCaml
(M2 explains why) and they won't notice the loss for months.

**Exercise seed:** hand them a record with four `bool`/`option` fields and a
comment explaining which combinations are legal. Have them make the comment
unnecessary.

---

## M2 — Reading the compiler

**What:** the error-message vocabulary, `ocamlc -i` / `ocheck.sh --sig`, type
annotations as error barriers, warnings-as-errors, `OCAMLRUNPARAM=b` for
backtraces.

**Why here:** see above. Also: this is the milestone that converts exhaustiveness
from a nag into a superpower. Show them the workflow — *change the type first,
then let the compiler enumerate every site that needs updating* — and the
"refactoring is an act of faith" experience from dynamic languages inverts. Many
people describe this as the moment OCaml clicked.

**Evidence:** takes an unfamiliar error, locates the real cause without help, and
can say what the compiler was actually complaining about.

**Teach explicitly:**
- An arrow where you expected a ground type = a missing argument
- Errors point past the mistake; annotate the boundary above to pin it down
- Annotations are a debugging tool, not bureaucracy — they stop bad inference
  from propagating hundreds of lines away
- Turn Warning 8 into an error in dune and let it drive refactors

See `pitfalls.md` for the catalogue.

---

## M3 — Functions and data flow

**What:** recursion and accumulators, `map`/`filter`/`fold_left`/`fold_right`,
`|>`, currying and partial application, labeled and optional arguments and the
erasure rule, `List.assoc` vs `Hashtbl` vs `Map`.

**Why here:** it's the daily texture of writing OCaml, and it's where imported
habits show up thickest — indexed loops, `ref` accumulators, `List.nth` inside a
`for`.

**Evidence:** rewrites one of their own imperative loops as a fold *and can say
what they gained*, unprompted. The second half matters; compliance without
conviction reverts within a week.

**Common wrong turn:** treating `fold_left` as a thing to memorize. Give the
model instead: fold is "a loop with an explicit accumulator, where the type of
the accumulator is checked." Then `fold` stops being a trick.

**Watch for:** the optional-argument erasure rule (`let f ?(x=0) y = ...` vs
`let f ?(x=0) = ...`). It explains all those mysterious trailing `()` parameters
in real APIs, which newcomers otherwise read as noise and delete.

---

## M4 — Modules, `.mli`, and abstract types

**What:** modules as namespaces, `.mli` signatures, abstract types, `include`,
scoped `open`, module-level organization of a real program.

**Why here:** this is OCaml's actual superpower and the thing that transfers
least from other languages. It's also the point where their code stops looking
like a translation.

**Evidence:** puts an `.mli` on a module of their own, makes a type abstract, and
the compiler catches a misuse they'd previously have caught in review — or not at
all.

**Teach explicitly:** bootstrap the signature with `ocamlc -i mymodule.ml >
mymodule.mli`, then *delete* what shouldn't be public. That deletion is the design
act. Encapsulation lives here, not in classes — OCaml has an object system, but
it's near-unused and reaching for it takes you out of the ecosystem.

**Common wrong turn:** `open` at the top of every file, Python-`import *` style.
Scoped `Module.(...)` or `let open ... in` instead; whole-stdlib replacements
(`open Base`) are the accepted exception.

---

## M5 — Errors: `option`, `result`, and exceptions

**What:** `option` vs `result`, the `*_opt` stdlib convention, binding operators
(`let*`, `let+`), when exceptions are genuinely right, custom exceptions,
`Fun.protect`.

**Why after modules:** error types are API design decisions. Once they've felt an
`.mli` as a contract, "what can this function tell its caller?" becomes a design
question instead of a syntax question.

**Evidence:** picks `result` over an exception in their own code and can defend
the choice — including a case where they'd choose the exception.

**Teach explicitly:** the `*_opt` naming convention (`List.nth_opt`,
`Hashtbl.find_opt`). Learners keep using the raising versions purely because
nobody told them the safe ones exist. And the honest framing: exceptions are fine
for genuinely exceptional conditions and for local control flow inside a module;
they're bad across an API boundary because the type system doesn't track them.

---

## M6 — A real project

**What:** multi-module dune project, library + executable + tests, external deps,
`dune runtest` with a plain `(test)` stanza and stdlib assertions, `dune build
@doc`, a `.mli` for each public module. Alcotest is an upgrade once there are
enough tests to want names and selection — and it needs an opam that can reach
the network, which a sandbox usually cannot.

**Why here:** everything before this can be done in a scratch file. This is where
it becomes engineering — and where the remaining tooling surprises surface (the
executable-modules-aren't-shareable rule, sandboxed tests, the wrapped-library
naming).

**Evidence:** ships something that does a real job for them and that someone else
could clone and build.

**Project ideas that force the right skills:**
- A parser + evaluator for a small expression language (variants, recursion,
  `result` — the classic for good reason)
- A CLI that reads a real format they care about (JSON, TOML, CSV) — forces deps,
  error handling, and `.mli` discipline
- Reimplement a small tool they already own in another language — the comparison
  teaches more than any tutorial, because they can see both designs
- Advent-of-Code-style puzzles are fine for M1–M3 and a trap after that: they
  never force module design

---

## M7 — Mutation and performance

`ref`, mutable record fields, `array`, `Bytes`, `Buffer`, `Hashtbl`, when to
break purity and why "don't be puritanical about purity" is standard advice among
OCaml practitioners. Tail recursion, TRMC and its version boundary,
`fold_left` vs `fold_right`. Benchmark before believing anything.

**Evidence:** replaces a purely functional inner loop with a mutable one for a
measured reason, and keeps the mutation invisible behind a clean signature.

---

## M8 — Functors and advanced modules

Parameterized modules, `Map.Make`/`Set.Make`, first-class modules, module types
as constraints, `include` for extension. GADTs get a *reading* pass only — enough
to decode "it would escape the scope of its equation" and back out — not an
authoring pass.

**Evidence:** uses `Map.Make` with a custom key naturally, and can articulate a
case where a functor is *not* worth it. Functor-heavy code is hard to read and
experienced practitioners routinely report it's overrated; a learner who knows
when to stop is further along than one who reaches for them by default.

---

## M9 — Concurrency and parallelism (OCaml 5.x)

The distinction first, since it's where the confusion is: **parallelism** is
`Domain` (plus `Domainslib` for task pools, `Saturn` for shared structures), for
CPU-bound work, one domain per core. **Concurrency** is Eio (effects-based,
direct style) or Lwt (promises), for I/O-bound work. **Effects** are the
mechanism underneath, and most people will consume them through Eio rather than
write handlers.

Requires OCaml 5.x to demonstrate at all — check `bash scripts/ocaml_env.sh` before promising
anything here. See `ecosystem.md` for current library versions and correct effect
syntax.

---

## M10 — Ecosystem fluency

Reading a library's `.mli` as the primary documentation, `odoc`, ppx
(`ppx_deriving`, `ppx_expect`), publishing to opam, reading the OCaml manual
efficiently, following OCaml Weekly News and the Platform Newsletter to stay
current.

**Evidence:** answers their own question by reading a library's interface files
rather than searching for a tutorial. That's the end state — they don't need a
teacher anymore.
