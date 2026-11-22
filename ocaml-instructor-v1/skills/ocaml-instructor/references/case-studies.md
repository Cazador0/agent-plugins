# Case studies

Eight real systems, one per course unit. Each has: the situation, the naive
version to elicit from the learner, the turn, and a diagnostic exercise.

All OCaml here compiles on 4.14 with stdlib only, except Case 8, which needs
5.x — check `bash scripts/ocaml_env.sh` and say so if you can't run it.

Use these as raw material, not a script. The learner's own domain beats the
canonical example every time; if they work on payments, model a payment.

---

## Case 1 — The wire format · *Unit 1: Shape*

**Situation.** A JSON-RPC-style protocol (the Model Context Protocol is a current
example) defines three message kinds on one wire. A request has an `id` and
expects a reply. A notification has no `id` and must never be replied to. A
response carries either a `result` or an `error`, **never both and never
neither**. The spec says all of this in prose. Most implementations enforce it
with review comments and runtime asserts.

**The naive version — get them to write it.** Almost everyone produces some
version of this:

```ocaml
type message = {
  id : string option;
  method_ : string option;
  params : string option;
  result : string option;
  error : string option;
}
```

Five optional fields. Thirty-two combinations. Perhaps six are legal. The other
twenty-six are reachable at runtime and documented in a comment.

**The turn.** Count the states. That's the whole move — cardinality is the design
tool, and it's the one thing to make them do by hand at least once.

```ocaml
type request  = { id : string; meth : string; params : string option }
type notification = { meth : string; params : string option }

type outcome =
  | Result of string
  | Error of { code : int; message : string }

type response = { id : string; outcome : outcome }

type message =
  | Request of request
  | Notification of notification
  | Response of response
```

`outcome` has exactly two shapes, so "both" and "neither" are no longer
expressible — not guarded against, *not expressible*. `Notification` has no `id`
field at all, so the reply-to-a-notification bug cannot be written. The comment
that used to explain the legal combinations is now unnecessary, which is the tell
that the model is right.

**Generalisation.** *Count the states your type admits, count the states that are
legal, and close the gap.* Works in any language with sum types — Rust, Swift,
Kotlin, TypeScript's discriminated unions.

**Diagnostic exercise.** Give them a config record with four `bool` and `option`
fields plus a comment listing legal combinations. Ask them to make the comment
unnecessary.

- If they keep the record and add a validation function → the gap is that types
  can encode invariants, not just carry data. This is the main event.
- If they make a variant but it still admits an illegal state → good instinct,
  incomplete count. Have them enumerate on paper.
- If they nail it and ask about the parsing boundary → they're ready for Unit 4.

---

## Case 2 — Adding a syntax node · *Unit 2: Totality*

**Situation.** Flow is Meta's static type checker for JavaScript, written in
OCaml, operating over a JavaScript AST with many dozens of node kinds and a
codebase where any given node is matched on in a large number of places —
parser, printer, type-checker, several analyses. JavaScript gains a syntax
feature. Someone must add a node and find every place that needs to handle it.

In a dynamically typed implementation this is grep, judgement, and hope. Here it
is a compile error list.

**The turn — run this live.** Start with a tiny AST and a few consumers:

```ocaml
type expr =
  | Int of int
  | Add of expr * expr
  | Mul of expr * expr

let rec eval = function
  | Int n -> n
  | Add (a, b) -> eval a + eval b
  | Mul (a, b) -> eval a * eval b

let rec show = function
  | Int n -> string_of_int n
  | Add (a, b) -> "(" ^ show a ^ " + " ^ show b ^ ")"
  | Mul (a, b) -> "(" ^ show a ^ " * " ^ show b ^ ")"
```

Now add `| Neg of expr` to `expr` and compile. Show the **whole** diagnostic —
header, caret, counterexample:

```
File "ast.ml", lines 2-5, characters 15-33:
2 | ...............function
3 |   | Int n -> n
4 |   | Add (a, b) -> eval a + eval b
5 |   | Mul (a, b) -> eval a * eval b
Warning 8 [partial-match]: this pattern-matching is not exhaustive.
Here is an example of a case that is not matched:
Neg _
```

You get this **twice** — once for `eval`, once for `show`. That repetition is the
point: the compiler produced the worklist.

Read the last two lines out loud. The compiler did not say "something is wrong."
It **constructed a counterexample**. Then show them the same file with
`| _ -> failwith "unreachable"` added, add another constructor, and watch the
warning not appear. That silence is the cost of the catch-all, and seeing it is
more persuasive than being told.

Then make it non-negotiable in the build:

```lisp
(executable
 (name ast)
 (flags (:standard -warn-error +8)))
```

**Generalisation.** *Change the type first and let the compiler enumerate the
work.* This inverts refactoring from an act of faith into a worklist — and it is
the single most common answer people give when asked what made OCaml click.

**Diagnostic exercise.** Hand them a 5-constructor variant with 4 consumers, one
of which already has a catch-all. Ask them to add a constructor and update
everything.

- If they miss the catch-all site → they haven't yet felt the cost. Have them
  find the bug at runtime, then remove the catch-all and repeat.
- If they find it and remove the catch-all unprompted → Unit 2 is solid.

---

## Case 3 — The telemetry job that got slow · *Unit 3: Flow*

**Situation.** A batch job aggregates log lines. It was written by someone
fluent in Go, it passed review, and it was fine at 5,000 lines a day. At 200,000
it takes minutes, and nobody can see why from reading it — because the code looks
completely reasonable.

**The naive version.** This is the exact shape, and it is worth measuring rather
than asserting:

```ocaml
let count_naive lines =
  let tbl = ref [] in
  let i = ref 0 in
  while !i < List.length lines do
    let w = List.nth lines !i in
    let cur = try List.assoc w !tbl with Not_found -> 0 in
    tbl := (w, cur + 1) :: List.remove_assoc w !tbl;
    incr i
  done;
  !tbl
```

Three independent quadratics hiding in seven lines. `List.length` in the loop
condition walks the whole list every iteration. `List.nth` walks `i` cells every
iteration. `remove_assoc` rebuilds the table's spine every iteration. In Go,
`len(xs)` is O(1) and `xs[i]` is pointer arithmetic — the habit is free there and
ruinous here.

**The turn.** Two separate fixes, and it's worth separating them so the learner
sees which one buys what:

```ocaml
(* fix the traversal, keep the data structure *)
let count_fold lines =
  List.fold_left
    (fun tbl w ->
       let cur = Option.value (List.assoc_opt w tbl) ~default:0 in
       (w, cur + 1) :: List.remove_assoc w tbl)
    [] lines

(* fix the data structure too *)
module SMap = Map.Make (String)

let count_map lines =
  List.fold_left
    (fun m w -> SMap.update w (function None -> Some 1 | Some n -> Some (n + 1)) m)
    SMap.empty lines
```

Benchmark all three in front of them. The middle version buys a few times; the
map buys orders of magnitude. Both matter, and the ordering of the lesson is that
*traversal* is the habit while *container choice* is the bigger win.

Note the `_opt` variant replacing `try ... with Not_found`. The `try` form is
correct today and a landmine tomorrow: it catches `Not_found` raised anywhere in
the body, so the day someone adds a line inside, an unrelated failure silently
becomes `0`.

**Generalisation.** *In a new language, find out what the built-in collections
actually cost before writing the first loop.* Every language has a type that
looks like the one you know and isn't.

**Diagnostic exercise.** `longest_run : 'a list -> int` — the length of the
longest run of consecutive equal elements. Constraint: no `ref`, no `while`, no
`List.nth`.

- `ref` and a loop attempted anyway → the gap is folds themselves.
- Fold written but the accumulator can't be typed → the real lesson: **an
  accumulator can be any type you want.** Here it needs to be "what I'm in the
  middle of" *and* "the best I've seen" — a tuple. Have them write the
  accumulator's type down before any code.
- Clean solution but can't say why `fold_right` is wrong here → evaluation order
  and stack behaviour; a short detour, not a reteach.

---

## Case 4 — The symbol interner · *Unit 4: Boundary*

**Situation.** Every compiler front end interns identifiers: strings become
small integers so comparison is `=` on ints rather than string comparison, and so
maps keyed by identifier are cheap. The integer is *meaningless* outside the
interner. Constructing one from a raw `int` — from a file offset, a loop
counter, an array index — produces a symbol that refers to nothing, and the bug
surfaces far away, as a wrong name in a diagnostic.

This is the canonical case where "a comment saying don't do that" is not enough,
because the wrong code typechecks perfectly.

**The turn.** `symbol.mli` — written first, because it is the design:

```ocaml
type t
val intern : string -> t
val name : t -> string
val equal : t -> t -> bool
val compare : t -> t -> int
val hash : t -> int
```

`type t` with no definition on the right-hand side is the entire move. Outside
this module, `t` is opaque: no construction, no inspection, no arithmetic. The
implementation is free:

```ocaml
type t = int

let table : (string, int) Hashtbl.t = Hashtbl.create 1024
let names : string array ref = ref (Array.make 1024 "")
let next = ref 0

let intern s =
  match Hashtbl.find_opt table s with
  | Some i -> i
  | None ->
    let i = !next in
    if i >= Array.length !names then begin
      let bigger = Array.make (2 * Array.length !names) "" in
      Array.blit !names 0 bigger 0 (Array.length !names);
      names := bigger
    end;
    !names.(i) <- s;
    Hashtbl.add table s i;
    incr next;
    i

let name i = !names.(i)
let equal = Int.equal
let compare = Int.compare
let hash i = i
```

Then show the misuse failing, with the real diagnostic:

```
File "misuse.ml", line 3, characters 22-23:
3 | let bad = Symbol.name 7
                          ^
Error: This expression has type int but an expression was expected of type
         Symbol.t
```

Two things to make explicit, because neither is obvious:

**The `.mli` is a design act, not paperwork.** Bootstrap it with
`ocamlc -i symbol.ml > symbol.mli`, then *delete* what shouldn't be public. The
deletion is the design.

**Abstraction is free at runtime and enforced at build time.** `Symbol.t` is an
`int` in the generated code — no boxing, no wrapper. And because the interface
didn't change, swapping the implementation (say, `int` to a record with a
precomputed hash) leaves the `.cmi` unchanged, so dependent modules don't
rebuild. Encapsulation that costs nothing at runtime *and* saves build time is a
rare combination, and it's worth saying out loud to someone coming from
TypeScript, where changing an exported function's body walks the dependency
graph.

**Generalisation.** *Find the language's unit of abstraction and build around
it.* In OCaml it's the module with a signature. Every language has one; it is
rarely the one advertised in the tutorials.

**Diagnostic exercise.** Give them a working module with an over-broad generated
`.mli` and ask them to narrow it. Plant one exported function that makes `type t`
abstract and simultaneously pointless — an `of_int` or an `of_assoc` that lets a
caller forge a value. **Finding that one is the actual exercise.**

---

## Case 5 — When the error path is money · *Unit 5: Failure*

**Situation.** Tezos is a blockchain implemented in OCaml. Its protocol logic runs
on every node, and a discrepancy between nodes about whether an operation
succeeded is not a bug report — it is a chain split. Error handling there is not
defensive coding; it is part of the specification, and the error type is part of
the public interface.

The general principle it makes vivid: **an exception is invisible to the type
system.** Nothing in `val apply : op -> state` tells a caller it can raise, which
means the compiler cannot help and code review must.

**The turn.** Make failure a value:

```ocaml
type error =
  | Insufficient_funds of { required : int; available : int }
  | Unknown_account of string
  | Replay of { counter : int }

let describe = function
  | Insufficient_funds { required; available } ->
    Printf.sprintf "need %d, have %d" required available
  | Unknown_account a -> "unknown account: " ^ a
  | Replay { counter } -> Printf.sprintf "replayed counter %d" counter

type account = { name : string; balance : int; counter : int }

let debit acc ~amount ~counter =
  if counter <= acc.counter then Error (Replay { counter })
  else if amount > acc.balance then
    Error (Insufficient_funds { required = amount; available = acc.balance })
  else Ok { acc with balance = acc.balance - amount; counter }
```

Now `error` is a closed set. Adding a failure mode is a variant addition, which
Unit 2 already taught them to follow through every call site. The failure modes
are *enumerable* — you can ask "what can go wrong here" and get a complete answer
from the type.

Chaining without a pyramid of nested matches:

```ocaml
let ( let* ) = Result.bind

let transfer src dst ~amount ~counter =
  let* src' = debit src ~amount ~counter in
  let dst' = { dst with balance = dst.balance + amount } in
  Ok (src', dst')
```

**Be honest about the other side.** Exceptions are not banned and pretending
otherwise makes the guidance easy to dismiss. They are fine for genuinely
exceptional conditions, for local control flow inside a module where the raise
and the catch are both visible, and for `Not_found`-style lookups you immediately
convert. What they are bad at is crossing an API boundary, because the signature
doesn't mention them. Say this plainly; a learner who thinks the rule is "never
raise" will write worse code than one who knows the actual trade.

**Generalisation.** *Decide what a caller must be told, and put exactly that in
the type.* The question survives into Rust's `Result`, Go's error returns, and
any language with checked failure.

**Diagnostic exercise.** Give a function that raises three different exceptions
and ask them to convert it to `result`, then follow the change outward.

- Returns `(string, string) result` → the gap is that errors deserve a type.
  Stringly-typed failure is the same mistake as stringly-typed data.
- Converts cleanly but nests matches four deep → time for `let*`.
- Converts everything including a genuinely local `Not_found` → overcorrection.
  Worth catching; the goal is judgement, not compliance.

---

## Case 6 — Ship the skeleton · *Unit 6: Assembly*

**Situation.** Everything so far fits in a scratch file. Real work does not.
This is where the remaining tooling surprises live — and tooling, not the type
system, is what makes most newcomers quit.

**The turn.** Build it for real, and hit the three canonical dune surprises on
purpose rather than by accident:

```
mcp_server/
├── dune-project          (lang dune 3.14)
├── lib/dune              (library (name mcp))
├── lib/message.ml        the Case 1 types
├── lib/message.mli       the Case 4 discipline
├── bin/dune              (executable (name main) (libraries mcp))
├── bin/main.ml
├── test/dune              (test (name test_message) (libraries mcp))
└── test/test_message.ml   stdlib assertions — no test framework
```

The three things to make them meet deliberately:

1. **Wrapped libraries.** `message.ml` inside `(library (name mcp))` is
   `Mcp.Message`, not `Message`. `Unbound module Message` is the single most
   common early dune error and this is usually why.
2. **Executables aren't shareable.** A test cannot see an executable's modules.
   The logic must live in the library — which is why the layout above exists and
   is not decoration.
3. **`(libraries ...)` is a separate declaration** from the dependency being
   installed. Two places to update, by design.

**Tests need no library at all.** A `(test)` stanza builds an executable,
`dune runtest` runs it, and a non-zero exit is a failure. That is the whole
contract, so start there — it works on any machine, including a sandbox with no
opam and no network:

```ocaml
let failures = ref 0
let check name c = if not c then (incr failures; Printf.printf "  FAIL  %s\n" name)
let done_ label =
  if !failures = 0 then Printf.printf "%s: ok\n" label
  else (Printf.printf "%s: %d failure(s)\n" label !failures; exit 1)
```

Add alcotest — `(libraries mcp alcotest)` plus `opam install alcotest` — when you
have thirty tests and want names, selection and colour. It is an upgrade, not a
prerequisite, and reaching for it first is how a build gets blocked on a package
manager before a single test has run. **Check `opam switch list` before promising
it**; in a sandbox it will usually fail.

Then the loop that makes the rest of the course pleasant: `dune build -w`
running in a second terminal, `dune fmt`, `dune runtest`, `dune build @doc`.

**Generalisation.** *Get the feedback loop tight before learning anything else.*
The interval between writing something wrong and being told is the strongest
single lever on learning rate, in any language.

**Checkpoint.** Someone else clones it and gets a green build without asking a
question.

---

## Case 7 — Testing time · *Unit 7: Parameterisation*

**Situation.** A component makes decisions based on the clock: a rate limiter, a
lease, a retry schedule, a cache expiry. XenServer — the Citrix hypervisor
management stack, one of the largest OCaml systems in production — is full of
this shape. Testing it is where most codebases go wrong: sleeps in tests, a
mocking framework, or a global `now()` monkey-patched under the code's feet.

**The turn.** Make the clock a parameter of the *module*.

```ocaml
module type CLOCK = sig
  val now : unit -> float
end

module Limiter (C : CLOCK) = struct
  type t = { mutable window_start : float; mutable count : int;
             limit : int; window : float }

  let create ~limit ~window =
    { window_start = C.now (); count = 0; limit; window }

  let allow t =
    let now = C.now () in
    if now -. t.window_start >= t.window then begin
      t.window_start <- now; t.count <- 1; true
    end else if t.count < t.limit then begin
      t.count <- t.count + 1; true
    end else false
end

module Real_clock = struct let now () = Unix.gettimeofday () end

module Fake_clock = struct
  let t = ref 0.0
  let now () = !t
  let advance d = t := !t +. d
end
```

> `Real_clock` pulls in `Unix`, so this needs `(libraries unix)` in dune — or
> `ocamlc -o prog unix.cma prog.ml` by hand. Worth hitting deliberately: a bare
> `ocamlc prog.ml` gives `Error: Module 'Unix' is unavailable`, which reads like
> a broken install and is really just an undeclared dependency. The `Fake_clock`
> half is pure stdlib and runs anywhere.


Now the test that was previously awkward becomes ordinary — and, crucially,
*instant*:

```ocaml
module L = Limiter (Fake_clock)

let () =
  let l = L.create ~limit:2 ~window:60.0 in
  assert (L.allow l);
  assert (L.allow l);
  assert (not (L.allow l));       (* limit reached *)
  Fake_clock.advance 61.0;
  assert (L.allow l);             (* window rolled over *)
  print_endline "rate limiter: ok"
```

No mocking library. No `Unix.sleep 61`. No global patched at runtime. The
substitution happens at compile time and the type system checks that the fake
satisfies the same contract as the real one.

**Say the other half too.** Functors are routinely overused, and functor-heavy
code is genuinely hard to read — experienced practitioners say so consistently.
The honest rule: reach for one when you would otherwise copy a module and change
one type, or when you need to substitute a dependency at a boundary you're
already testing across. One dependency, one clear seam. Not as a default
structuring device.

`Map.Make` and `Set.Make` are the same mechanism and the place most people meet
it first — worth doing here with a custom key so it stops looking like magic.

**Generalisation.** *Parameterise at the seam you already need to test across.*
Dependency injection, traits, interfaces — same idea, different spelling.

**Diagnostic exercise.** Give code with a hardcoded `Unix.gettimeofday ()` buried
in it and a test that currently sleeps. Ask them to make the test instant.

- Threads a `now : float` parameter through every function → works, and is often
  the *right* answer for one call site. Worth saying so rather than correcting.
  Then ask what happens at eight call sites.
- Reaches for a functor immediately → check they can say why it beats the
  parameter. If not, the gap is judgement, not mechanism.

---

## Case 8 — OCaml without an operating system · *Unit 8: Concurrency*

**Situation.** MirageOS compiles OCaml into a unikernel: a single-purpose image
that boots on a hypervisor in milliseconds with no guest OS underneath. The
network stack, TCP/IP included, is OCaml libraries linked into the image.

The part that makes this more than a research curiosity: Docker Desktop's
**VPNKit** was built from those MirageOS protocol libraries, running as a
userspace network stack to bridge VM traffic into host sockets — shipped inside a
product used by millions of developers. OCaml at the bottom of the stack, in
anger.

**The turn — the distinction first, since it's where the confusion lives.**

**Parallelism** is `Domain`, for CPU-bound work. Domains are OS-thread-backed and
not cheap: one per core, not one per task. `Domain.recommended_domain_count ()`
sizes the pool.

**Concurrency** is Eio or Lwt, for I/O-bound work — thousands of in-flight
operations on few cores.

**Effects** are the mechanism underneath, and most people consume them through
Eio rather than writing handlers by hand.

Getting the effect syntax right matters, because much of the web is stale. There
is **no `effect E : ...` declaration** in mainline OCaml — effects extend
`Effect.t` — and the handler pattern **takes a comma**:

```ocaml
open Effect
open Effect.Deep

type _ Effect.t += Xchg : int -> int t

let comp () = perform (Xchg 0) + perform (Xchg 1)

let () = print_int (try comp () with | effect (Xchg n), k -> continue k (n + 1))
```

Requires 5.3+ for that syntax and 5.x for effects at all. **Run
`bash scripts/ocaml_env.sh` before promising any of this** — on a 4.x toolchain you cannot
demonstrate a single line of it, and saying so is better than the alternative.

What the direct style buys, and the reason to care: no coloured functions. In a
monadic library, a function that performs I/O has a different type from one that
doesn't, and that difference propagates through every caller — the same tax
`async`/`await` imposes elsewhere. Effects let an ordinary-looking function
suspend, so a library can be written once and used from either world.

**Generalisation.** *Learn a runtime's concurrency model before its concurrency
library.* The libraries change; the distinction between "many cores" and "many
waits" does not.

**Diagnostic exercise.** Describe three workloads — resizing 10,000 images,
serving 10,000 slow HTTP requests, one long numeric simulation — and ask which
gets a domain pool, which gets fibers, and which gets neither. The third is the
trap: it gets neither, because there's nothing to overlap.
