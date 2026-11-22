# Ecosystem — current as of August 2026

Verified against ocaml.org, discuss.ocaml.org, and dune's docs. Version facts go
stale; re-check anything load-bearing before asserting it, and prefer running
`bash scripts/ocaml_env.sh` over trusting this file for what's actually installed.

---

## Versions

| | Current | Date |
|---|---|---|
| OCaml compiler | **5.5.0** | 2026-06-19 |
| | 5.4.1 / 5.4.0 | 2026-02 / 2025-10 |
| | 5.3.0 | 2025-01 |
| | 4.14.4 (legacy branch) | 2026-06-15 |
| opam | 2.5.2 | 2026-07-09 |
| dune | 3.24.2 | 2026-08-03 |
| ocamlformat | 0.29.0 | 2026-03-18 |
| ocaml-lsp-server | 1.27.0 | 2026 |
| utop | 2.17.0 | 2026-03-28 |
| odoc | 3.2.1 | 2026-05-12 |
| Eio | 1.4 | 2026-07-24 |
| Lwt | 6.1.2 | 2026-04-29 |
| Base / Core | v0.17.x | 2025 / 2026-03 |
| alcotest | 1.9.1 | 2025-10 |
| qcheck | 0.91 | 2025-12 |

There is **no formal LTS**. For teaching: **5.3.0 is the conservative floor**
(first release with effect-handler pattern syntax), **5.4.x the safe middle**,
**5.5.0 current**. 4.14 receives updates until at least end of 2026 and is
sunsetting. Pin explicitly rather than taking whatever's newest — Cornell's CS
3110 course, for instance, still pins 5.3.0 for Fall 2026.

Use `opam` 2.5.2 or later: 2.5.2 fixed a security issue (CVE-2026-57825) where a
package could install files outside its prefix via a symlink.

---

## Install and project setup

```bash
# macOS / Linux
bash -c "sh <(curl -fsSL https://opam.ocaml.org/install.sh)"
# or: brew install opam / sudo apt-get install opam / sudo pacman -S opam

opam init -y                    # add --disable-sandboxing inside Docker
eval $(opam env)

opam switch create 5.3.0 ocaml-base-compiler.5.3.0
eval $(opam env)

opam install dune ocaml-lsp-server odoc ocamlformat utop
```

Windows is Tier 1 since opam 2.2 — `winget install Git.Git OCaml.opam`, then
`opam init` and choose option 1 to let opam manage Cygwin internally.

> Note: `ocaml.org/install` currently suggests `opam install ocaml-platform`, but
> no such package appears to exist. Use the explicit list above.

```bash
dune init proj my_project     # executable + lib + test scaffold
cd my_project
dune build
dune exec my_project
dune runtest                  # `dune test` is an alias
dune fmt                      # format and promote
dune build @fmt               # check only — this is the CI form
dune build @doc               # odoc HTML into _build/default/_doc/_html/
dune build -w                 # watch mode; leave this running while teaching
```

`.ocamlformat` goes next to `dune-project`:

```
version=0.29.0
profile=default
```

Pinning the version is what makes formatting reproducible across a team.

**`dune pkg` (dune's own lockfile-based package management) is still experimental**
as of 3.24 — the docs say so explicitly. Teach opam for dependencies. Same for
`dune tools` (installing ocamlformat/lsp without polluting the switch): worth
mentioning, not worth building a curriculum on.

**Sandboxing surprise:** since dune 3.23, user rules and tests are sandboxed by
default. A test that reads a file it didn't declare in `deps` now fails where it
used to pass. This is the likeliest surprise when following older material.

---

## Stdlib vs Base vs Containers

There's no community consensus and the community says so openly. The important
context is that **Stdlib has grown a lot recently**, which retired many of the
historical reasons to reach elsewhere:

- 5.2 — `Dynarray`, GC compaction
- 5.4 — `Iarray`, `Pqueue`, `Pair`, `Repr`, `Result.Syntax`, `String.edit_distance`
- 5.5 — `String.includes`, `split_*`, `replace_*`, ~60 more functions

**For teaching, default to Stdlib.** It's what ocaml.org, the CS 3110 book, and the
compiler manual all use; zero setup, zero pinning. `open StdLabels` gets you
labeled-argument conventions on top. Reach for **Containers** as a modular
supplement (`CCList`, `CCString`) when something's genuinely missing.

**Base/Core are a house style, not an upgrade.** They shadow the stdlib, remove
polymorphic compare, and want `open Base` everywhere. Teach them if the learner is
heading toward a Jane-Street-shaped codebase or reading Real World OCaml.

**Warn about this explicitly:** Real World OCaml is written entirely in Core, while
ocaml.org and CS 3110 use Stdlib. Labels differ (`~f:` vs positional), so snippets
don't cross over. This is the single most common source of "why doesn't this
compile" when a learner mixes tutorials.

---

## Concurrency and parallelism

Give the distinction before any code — it's where the confusion lives.

**Parallelism** — `Domain`, for CPU-bound work. Domains are OS-thread-backed and
not cheap: one per core, not one per task. `Domain.recommended_domain_count ()` is
the pool-sizing primitive. `Domainslib` (0.5.2) for task pools and
`Task.parallel_for`; `Saturn` (1.0.0) for lock-free shared structures.

**Concurrency** — for I/O-bound work. **Eio** (1.4) is the effects-based
direct-style stack and the OCaml-5-native answer; needs OCaml ≥ 5.2. **Lwt**
(6.1.2) is promise-based with the largest installed base, and Lwt 6.0 added
`Lwt_direct` for direct style via effects. **Async** is Jane Street's, ~2 years
without an opam release; teach it only in a Core context.

**Effects** are the mechanism underneath. Most people consume them through Eio
rather than writing handlers.

### Effect syntax — get this right

There is **no `effect E : ...` declaration syntax** in mainline OCaml. Effects are
declared by extending `Effect.t`. What 5.3 added was the handler *pattern*, and
**it takes a comma**: `| effect P, k ->`, not `| effect E k ->`.

```ocaml
open Effect
open Effect.Deep

type _ Effect.t += Xchg : int -> int t

let comp1 () = perform (Xchg 0) + perform (Xchg 1)

let () =
  print_int (try comp1 () with | effect (Xchg n), k -> continue k (n+1))
(* 3 *)
```

The `Effect` module is still marked **unstable** in the stdlib docs — say so.

Any effects tutorial written before January 2025 uses the older
`Effect.Deep.try_with` / `match_with` form with explicit `{ retc; exnc; effc }`
handler records. Both still work; the record form is now the verbose path.

---

## Learning resources — current vs stale

**Current, recommend freely:**

- **OCaml Programming: Correct + Efficient + Beautiful** (Cornell CS 3110, Fall
  2026 edition) — free, maintained every semester, video included. The strongest
  single recommendation for a self-directed learner. Pins OCaml 5.3.0.
- **ocaml.org/docs** — "A Tour of OCaml" is the canonical first hour. Stdlib
  throughout.
- **ocaml.org/exercises** — 99 exercises, beginner to advanced, with solutions.
- **Exercism OCaml track** — 60 exercises with free mentoring.
- **The OCaml Manual for 5.5** — the effects chapter is the correct source for
  effect syntax, not blog posts.
- **OCaml Weekly News** and the **OCaml Platform Newsletter** — for staying current.

**Stale — flag when a learner cites them:**

- **Real World OCaml, 2nd ed. (2022)** — still the best book on Core-style design
  and real-world structure, but it predates OCaml 5 entirely: nothing on domains,
  effects, or Eio, and it builds against 4.13/4.09-era APIs. No 3rd edition
  announced. Recommend it *for design thinking*, with the version caveat attached.
- **ocaml.org's "Your First Program"** — commands are fine, but version strings in
  the output are ~2 years behind what the learner will see.
- **Any effects tutorial before Jan 2025** — pre-dates the `| effect P, k ->` syntax.
- **Any QCheck material before Dec 2025** — QCheck 0.90 renamed combinators
  wholesale. Prefer depending on `qcheck-core`.
- **Any `List.map` stack-overflow advice** — fixed by TRMC in 5.1; much of the web
  predates it.

---

## OxCaml

Jane Street's experimental branch (modal types, stack allocation, layout control).
Open-sourced July 2025, based on OCaml 5.4, at oxcaml.org.

**A learner should not touch it.** It makes no stability or backwards-compatibility
promises for its extensions and its maintainers explicitly welcome "researchers and
tinkerers". All valid OCaml is valid OxCaml, so nothing is wasted by ignoring it.

The honest framing if it comes up: OxCaml is where Jane Street prototypes
performance extensions in the open, and some of it lands upstream eventually —
modular explicits arriving in 5.5 is that pipeline working. Until then there's no
reason to learn OCaml on it.
