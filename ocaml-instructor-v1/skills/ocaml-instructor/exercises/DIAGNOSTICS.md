# Diagnostics — reading the failure

For the instructor, not the learner. Every exercise here is built so the
*specific way* it fails tells you which misconception is in play. That means you
usually know what to teach next without asking — which is worth more than the
exercise being passed.

**The uniform contract.** Every exercise exits **0 only when done** and **1 while
anything is outstanding**, whether it's a `.ml` file run through `ocheck.sh` or a
directory with a `check.sh`. So "DONE WHEN it exits 0" means the same thing in
every unit, and you can trust the exit code rather than reading the output.

**Reference solutions live in `solutions/`.** They're for *you*, to verify
against — not to hand over. If the learner asks for the answer outright, give it
(their struggle budget is spent; overriding that makes you an obstacle), then ask
one question about it to make it stick.

---

## Unit 1 — Shape · `unit1_shape.ml`

The learner writes a `message` type for a protocol with three shapes, then tries
to construct three illegal messages that must be rejected.

- **Keeps a flat record and adds a validation function** → the gap is that types
  can encode invariants, not just carry data. This is the main event of the unit.
- **Builds a variant that still admits an illegal state** → good instinct,
  incomplete count. Have them enumerate the states on paper.
- **Nails it and asks about the parsing boundary** → they're ready for Unit 4.

## Unit 2 — Totality · `unit2_totality.ml`

Five-constructor AST, four consumers, one of which carries a plausible-looking
catch-all (`| _ -> 1  (* Lit and Var are leaves *)` — true when written, false
one commit later). They add a constructor. The compiler names three sites; the
fourth goes silent and is now wrong at runtime, in two *different* ways, so it
can't be read as a constant offset.

- **Adds an arm to `size` but keeps `| _ -> 1`** → they read Warning 8 as a nag
  to silence rather than a worklist. Re-run with a second new constructor.
- **Stops when the compiler goes quiet, before the runtime checks** → they trust
  the compiler over the spec. This is the core miss of the unit.
- **Edits the expected values to match the wrong output** → they treat tests as
  description, not specification. Address before Unit 4.
- **Deletes the catch-all unprompted** → solid. Move to the `-warn-error +8`
  checkpoint.
- **Over-corrects and strips every `_` pattern** → the line is: safe when the arm
  is total by construction, dangerous when it asserts which constructors exist.

## Unit 3 — Flow · `unit3_flow.ml`

Part A rewrites a quadratic counter as a fold, then as a `Map`. Part B is
`longest_run : 'a list -> int`, where the accumulator's *type* is the lesson.

Measured on this toolchain, so you can quote it: at n=16000 the fold is 55× the
naive version and the map is 524×. Naive quadruples per doubling; the other two
double. Have them run it at n and 2n and read the growth, not the number.

- **Reaches for `ref`/`while` despite the stated constraint** → the gap is folds
  themselves. Back up to a fold with a scalar accumulator first.
- **Stalls trying to make the accumulator an `int`** → *the* lesson: an
  accumulator is not the answer, it's everything you need to keep going,
  projected to the answer at the end. Make them write the type down first.
- **Updates `best` only when the run breaks** → they have the tuple but are
  treating it as an event handler instead of an invariant. Ask what the
  accumulator claims after *every* element.
- **`List.hd`/`List.tl` with no empty case** → narrow gap; an `option` in the
  accumulator makes "nothing yet" a legal state and deletes the special case.
- **Clean, but can't say why `fold_right` is wrong** → evaluation order and
  stack behaviour. Short detour, not a reteach.

## Unit 4 — Boundary · `unit4_boundary/`

A symbol interner with a verbatim `ocamlc -i` signature (16 entries). They narrow
it. `check.sh` compiles seven misuse cases each in its own file — OCaml stops at
the first error, so seven in one file would only ever report one.

**The planted trap is `val of_id : int -> t`**, doc-commented "for reading a build
cache file back in". It looks useful. It is the invariant's only door.

- **Deletes the internals but keeps `id`/`of_id` → 5 of 7** → they think an
  `.mli` hides *implementation details*, when it *grants capabilities*.
- **Deletes correctly but leaves `type t = int` → 4 of 7** → they read that as
  documentation rather than an exported equation. Show them the one deleted
  `= int` turning three type errors on.
- **Deletes `hash` as a leak, breaking `demo.ml`** → not a failure; this learner
  is thinking. `hash` and `id` have identical types and bodies here, and only the
  contract separates them. That's the lesson.
- **Green on the first run without having read the `.mli` first** → they graded
  instead of designing. Ask which one they nearly kept.

## Unit 5 — Failure · `unit5_failure.ml`

A ledger with three exceptions crossing the API boundary and one (`Dup`) raised
and caught within eight lines, internal, unexported. The task doesn't say which
to convert — deciding that is the exercise.

- **Errors become strings** → the gap is that errors deserve a type. The checks
  match specific constructors with `int` payloads, so nothing string-shaped
  satisfies them.
- **Over-corrects and converts the internal `Dup`** → the gap is judgement, not
  compliance. Caught by a Part A check that was green as shipped, which is the
  signal: if a passing check breaks, that's a finding about the change.
- **`sweep` becomes a four-deep staircase** → the gap is the tool, not the types.
  Deliberately *not* machine-checked — it compiles and passes, so this one
  survives to the debrief. The task text names the symptom and refuses to name
  `let*`.
- **Converts `find_opt` too** → reflex over reading. An absent key is an ordinary
  answer, not a failure.

## Unit 6 — Assembly · `unit6_assembly/`

Logic starts in `bin/main.ml`; the task is to test it, which is impossible until
it moves to the library. Stdlib assertions, no alcotest — it must work in a
sandbox with no opam. `check.sh` is mutation-gated: it swaps in two broken
`frame.ml`s and requires the suite to catch them.

- **Copies instead of moves** → they see the layout as file placement rather than
  single-source-of-truth.
- **Adds the test file and reports "dune ignores my test"** → a file is not a
  declaration. Dune links only what's reachable and warns about nothing.
- **`open Mcp` as a workaround** → mechanism works, model is wrong. Ask what
  `Mcp` *is*. If they can't say, the wrapping is still magic.
- **Suite passes but a mutant survives** → the gap is test design, not dune.
  Extraction made testing possible; it didn't make the test good.

## Unit 7 — Parameterisation · `unit7_param.ml`

A rate limiter with four clock call sites (wants a functor), a freshness check
with one (wants a plain `~now` parameter), and a registry with none (wants
neither). The file does not say which is which.

- **Functorises the one-call-site component too** → they learned "clock ⇒
  functor" as a rule. Ask what the functor bought at one call site.
- **Functorises the registry as well** → the gap is composition roots. This is
  how functor-heavy code becomes unreadable, one honest step at a time.
- **Threads `~now` through the limiter instead** → works, and say so. Then note
  it forces every current and future caller to hold an opinion about what time it
  is. The gap is call-site counting, not functors.
- **Ascribes `Fake_clock : CLOCK`** → then `advance` is unbound. A functor
  argument must *satisfy* a signature, not be sealed by it — sealing throws away
  the test handles they just built.
- **Re-keys the registry by string concatenation** → they still read `Map.Make`
  as magic rather than the move they just made by hand.

## Unit 8 — Concurrency · `unit8_concurrency.ml`

Classification only, and deliberately so: it runs on **any** toolchain including
4.x, and it is the durable half. Check `bash scripts/ocaml_env.sh` before
promising anything beyond it — on 4.x you cannot execute a single effect handler,
and reading effect code you can't run is worse than not reading it.

- **Assigns a domain pool to the I/O-bound workloads** → the core confusion the
  unit exists for. Domains are OS-thread-backed; 10,000 of them to sit on
  syscalls is the wrong shape.
- **Gives the sequential simulation a domain pool** → "parallel" as a wish rather
  than a property. Ask what step *n* needs before it can start.
- **Never answers `Neither`** → the miss most people make. Recognising that a
  workload has nothing to overlap is the judgement being tested.
- **Works backwards from the assertions** → they'll pass and learn nothing. The
  file warns about this; if you suspect it, describe a fourth workload out loud
  and ask them to classify it cold.
