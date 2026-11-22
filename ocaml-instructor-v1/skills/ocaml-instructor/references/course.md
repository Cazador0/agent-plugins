# The Course — eight units, eight real systems

A complete teaching arc for an experienced engineer, built so that **every unit
is anchored to software that actually shipped**. The curriculum in
`curriculum.md` is the skills ladder; this is the course you teach from when the
learner wants the full treatment rather than answers to questions as they arise.

The two fit together: a unit here covers one or two curriculum milestones, but
approaches them through a system the learner can go read. Full case-study
material — the artefact, the code, the exercises, the failure modes — lives in
`case-studies.md`.

---

## Why case studies carry this course

An experienced engineer learning a language does not lack explanations. They can
read the manual. What they lack is **calibration**: which of these features
matter, how much, and in what proportion do working systems actually use them?
A tutorial answers "how does a functor work." Only a real system answers "would
anyone reach for one here."

Case studies also solve the motivation problem that kills self-directed language
learning around week three. Toy exercises have no stakes, and the learner knows
it. "Here is how Meta's type checker for JavaScript handles adding a new syntax
node, and here is the same move on your code" has stakes borrowed from something
real.

And they carry the transfer lesson, which is the real point. Every case is an
instance of a general question — *what did this team let the type system prove,
and what did they leave to review?* That question outlives OCaml.

---

## How to run a case study

Each one has four beats. Keep the whole thing to one session; a case study that
sprawls has become a lecture.

**1. The situation (5 min).** The real system, the real constraint, the real
consequence of getting it wrong. Concrete and short. The learner should be able
to repeat it back in a sentence.

**2. The naive version (10 min).** Have *them* write the version they'd write in
their old language. Not a strawman you supply — theirs. This is the diagnostic,
and it's the beat most often skipped. What they reach for under mild time
pressure is their actual model, and you cannot teach the delta until you've seen
it.

**3. The turn (15 min).** The design move the real system made, and what it
bought. Show verified code. Show the compiler's response — the full diagnostic,
with the `File "x.ml", line N, characters A-B:` header and the caret line, not a
paraphrase. Then have them make the same move on their own code from beat 2.

**4. The generalisation (5 min).** One sentence naming the move in a form that
transfers to any language. Then log it in the learning path.

Beat 2 is non-negotiable and beat 4 is what makes the session compound. If you're
short on time, compress beat 3.

---

## Design the exercises to diagnose

An exercise that only confirms success is a waste of the learner's evening. The
good ones are built so that **the specific way they fail tells you which
misconception they hold** — which means you know what to teach next without
having to ask.

Concretely: give the type signature, withhold the body, and choose a problem
where the plausible wrong approaches produce *distinguishable* failures.

> `longest_run : 'a list -> int`
>
> If they reach for a `ref` and a `while`, the gap is folds.
> If they write a fold but can't type the accumulator, the gap is "an
> accumulator can be any type you want, not just the answer-so-far" — which is
> the actual lesson and the reason this exercise exists.
> If they write it cleanly but can't say why `fold_right` would be wrong here,
> the gap is evaluation order and stack behaviour.

Three different next sessions, distinguished by one exercise. Say the
done-condition out loud — "it compiles and all six assertions pass" — so the
learner never has to ask whether they're finished.

Every exercise ships as a runnable file with tests, never as a prose
description. Verify your reference solution before handing over the stub.

---

## The arc

| Unit | Title | Concept | Case study | Milestones |
|---|---|---|---|---|
| 1 | **Shape** | Algebraic data types; modelling a domain | A protocol wire format (MCP / JSON-RPC) | M1 |
| 2 | **Totality** | Exhaustiveness as a refactoring engine | Flow — Meta's JavaScript type checker | M1–M2 |
| 3 | **Flow** | Folds, pipelines, cost models | Telemetry processing and the O(n²) trap | M3 |
| 4 | **Boundary** | `.mli`, abstract types, invariants | The symbol interner in a compiler front end | M4 |
| 5 | **Failure** | `option`, `result`, exceptions | Tezos — when an error path is money | M5 |
| 6 | **Assembly** | dune, libraries, tests, docs | Building a real MCP server skeleton | M0, M6 |
| 7 | **Parameterisation** | Functors and first-class modules | XenServer-style policy over a swappable clock | M8 |
| 8 | **Concurrency** | Domains, effects, Eio | MirageOS and Docker's VPNKit | M9 |

Eight units at roughly one per week is a quarter. At two sessions a week it's six
weeks — which is the shape most people actually want.

**Adapt the order to the goal.** Compiler tooling pulls units 1, 2, and 4 to the
front and can defer 8 indefinitely. Network services want 5 and 8 early.
Data-processing work leans on 3 and 6. The sequence below is the default, and
defaults are meant to be broken with a reason.

---

## Unit briefs

Each unit names what the learner must *demonstrate*, not what you must cover.

### Unit 1 — Shape

**Concept.** Variants, records, and the idea that a type is a set of possible
values whose size you can count. Sum types add, product types multiply. Design by
shrinking the gap between the states a type admits and the states that are legal.

**Case.** A protocol wire format — request, response, notification, error — where
the specification says certain field combinations are invalid and the reference
implementations enforce that in review comments and runtime asserts.

**Build.** They model a message type from a protocol they actually work with.

**Checkpoint.** The model makes at least one illegal state unrepresentable that
their old language permitted, and they can name it.

### Unit 2 — Totality

**Concept.** Warning 8 as a tool rather than a nag. Change the type first; let
the compiler enumerate the work. Why `| _ ->` is a genuine anti-pattern and not a
style preference.

**Case.** A production type checker adding a new syntax node — the canonical
setting where "find every place that needs updating" is otherwise hopeless.

**Build.** Add a constructor to their Unit 1 type and fix every site the compiler
finds. Then do it again with a catch-all in place, and watch it go silent.

**Checkpoint.** They turn Warning 8 into an error in their own dune file
voluntarily.

### Unit 3 — Flow

**Concept.** `iter` / `map` / `fold_left` as the replacement for the loop, with
the accumulator's type as the design decision. The cost model of a linked list.

**Case.** Log and telemetry processing, where an indexed loop over a list turns a
five-second job into a five-minute one and nobody notices until volume grows.

**Build.** Rewrite one of their own loops; measure both.

**Checkpoint.** They articulate what they gained without being prompted.
Compliance without conviction reverts within a week.

### Unit 4 — Boundary

**Concept.** The `.mli` as the place you decide what is true from outside. Abstract
types as compiler-enforced invariants. Why this, not classes, is OCaml's
encapsulation story.

**Case.** A symbol interner: a `Symbol.t` that is an `int` underneath, must never
be constructed from a raw `int`, and must be comparable and hashable — the exact
shape where an abstract type earns its keep every day.

**Build.** Put an `.mli` on one of their modules and make one type abstract.

**Checkpoint.** The compiler catches a misuse they would previously have caught
in review, or not at all.

### Unit 5 — Failure

**Concept.** `option` vs `result` vs exceptions as an API design decision. The
`*_opt` convention. Binding operators. When an exception is genuinely correct.

**Case.** A system where an unhandled error path has irreversible consequences,
and where the team's error type is therefore part of the public specification.

**Build.** Convert one raising function of theirs to `result` and follow the
change outward through its callers.

**Checkpoint.** They defend a choice of `result` *and* name a case where they'd
choose the exception. Both halves.

### Unit 6 — Assembly

**Concept.** Multi-module dune project, library plus executable plus tests,
external dependencies, `dune runtest`, `dune build @doc`. The wrapped-library
naming rule. Why tests can't see an executable's modules.

**Case.** A server skeleton with a real protocol, real dependencies, and a real
test suite — the first thing they build that another person could clone.

**Build.** Ship it.

**Checkpoint.** Someone else can clone the repo and get a green build without
asking them a question.

### Unit 7 — Parameterisation

**Concept.** Functors as functions from modules to modules. `Map.Make` with a
custom key. First-class modules. And, equally important, when *not* to.

**Case.** A policy or scheduling component parameterised over a clock, so that
time-dependent behaviour can be tested by advancing a fake clock by hand — no
mocking library, no monkey-patching, no sleeping in tests.

**Build.** Parameterise something of theirs over one dependency and write the
test that was previously awkward.

**Checkpoint.** They use `Map.Make` with a custom key without ceremony, **and**
can articulate a case where a functor is not worth it. Knowing when to stop is
further along than reaching for them by default.

### Unit 8 — Concurrency

**Concept.** Parallelism (`Domain`) versus concurrency (Eio, Lwt) versus the
mechanism underneath (effects). Requires OCaml 5.x to demonstrate — check
`bash scripts/ocaml_env.sh` before promising anything here.

**Case.** OCaml compiled to run without an operating system underneath it, and
the userspace network stack that shipped inside a product used by millions.

**Build — and this one is gated.** Run `bash scripts/ocaml_env.sh` *before*
promising anything. The unit splits cleanly:

- *On any toolchain, including 4.x:* the classification half. Given a workload,
  which of domains / fibers / neither does it want, and why. This needs no 5.x
  feature, it is machine-checkable (`exercises/unit8_concurrency.ml`), and it is
  the durable half — the distinction outlives every library involved.
- *On 5.x only:* a concurrent I/O task in Eio, or a parallel `Domain` fold.

On a 4.x toolchain, say so plainly and stop at the classification half. Reading
effect-handler code you cannot execute is worse than not reading it: the learner
can't test their understanding, can't see the errors, and quietly files it under
"things I sort of know". Offer the install path instead — this is the one unit
where "go set up a 5.x switch first" is the right answer.

**Checkpoint.** They pick correctly between a domain and a fiber for a problem
you describe, and can say why — including recognising the case that wants
neither, which is the one people miss.

---

## Running the course inside the normal skill loop

Don't turn into a lecturer because a syllabus exists. The course is a spine, not
a script:

- A learner who arrives with a bug gets the bug handled first. Then, if it
  belongs to the current unit, use it as the case.
- A learner who is ahead skips a unit. Two milestones landing easily in a row
  means the pace is wrong.
- A learner stuck on the same gap for a third session does **not** get the unit
  re-taught. Change the medium — build instead of read — or go find the missing
  prerequisite underneath it.
- Log unit completions in the learning path with evidence, exactly as with any
  other milestone.

The course exists to make the path legible to the learner. It's a map they can
see themselves moving along, which matters more for motivation than any single
lesson in it.
