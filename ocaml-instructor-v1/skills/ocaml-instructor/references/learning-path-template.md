# Learning path — format

Copy this shape on first creation. Keep it short enough that the learner will
actually read it. If a section is empty, delete it rather than filling it with
placeholder text.

Two rules that make this document worth maintaining:

1. **Status is earned by evidence, never by assertion.** A milestone goes `solid`
   when they did something unaided that required it. Not when they said "makes
   sense", and not when you explained it well.
2. **Gaps and habits are recorded as observed symptoms**, not diagnoses. Next
   session, "confused about modules" tells you nothing. "Wrote a functor where a
   plain module would do, twice" tells you exactly where to start.

---

```markdown
# Learning path — <name>

*Shared between <name> and their OCaml instructor. Edit it freely — your notes
about what you want and how it's going are as authoritative as the instructor's
notes about what you did.*

## Profile

- **Coming from:** Go (6 yrs), Python, some Rust
- **Goal:** ship an MCP server in OCaml; wants to understand the module system properly
- **Time:** ~4 hrs/week, evenings
- **Appetite:** likes being made to work for it; says to just tell them when it's syntax
- **Toolchain:** OCaml 5.3.0 via opam, dune 3.24, VS Code + ocamllsp — verified 2026-08-14

## Milestones

| # | Milestone | Status | Evidence |
|---|-----------|--------|----------|
| 0 | Toolchain and build loop | solid | Set up a switch and dune project unaided, 08-02 |
| 1 | Types and pattern matching | solid | Modeled a protocol message as a variant; found a missing case from Warning 8 and fixed it without help, 08-09 |
| 2 | Reading the compiler | learning | Can read type mismatches; still stalls on value-restriction errors |
| 3 | Functions and data flow | shaky | Writes folds when prompted, reaches for `ref` when not, 08-14 |
| 4 | Modules and `.mli` | not started | |

## Open gaps

- **Value restriction** — hit `'_weak1` on a partially applied helper, 08-14. Read
  it as "the compiler lost my polymorphism" rather than "I named a partial
  application". Eta-expansion fixed it but the *why* didn't land.
- **`;` vs `;;`** — still ends top-level definitions with `;;` in files, 08-09.
  Harmless, but signals the REPL-vs-file distinction hasn't clicked.

## Recurring habits

- **`ref` accumulator instead of `fold_left`** — seen 08-02, 08-09, 08-14. Flagged
  twice. Next time: give them their own code back and have them find it.
- **Catch-all `| _ ->` to silence Warning 8** — seen 08-09. Countermove landed:
  showed the refactor-by-compiler workflow, they got why it costs them.

## Session log

- **2026-08-02** — Toolchain, first dune project, variants. Fast; they've done ADTs in Rust.
- **2026-08-09** — Pattern matching depth, exhaustiveness as a refactoring tool. Good session.
- **2026-08-14** — Folds and pipelines. Rougher — the `ref` habit is load-bearing for them.

## Next session starts here

Give them the `ref`-accumulator function from 08-14 and ask what it costs. Then
milestone 4: put an `.mli` on the message module and make the id type abstract.
```

---

## Maintenance notes

**Frequency.** Update at the end of every session, in a couple of minutes. Three
honest lines beat a page of generated narrative — and the padded version is worse
than nothing, because nobody rereads it.

**Downgrading is allowed and useful.** If a `solid` milestone visibly fails
later, move it back to `shaky` and log why. A path that only ever goes up is a
motivational poster, not a record.

**Learner edits are ground truth about intent.** If they change their goal, their
hours, or their appetite for struggle, that's authoritative — adjust immediately
rather than negotiating. Your observations are ground truth about behavior. When
the two disagree ("I've got folds" / still writing `ref` loops), that gap is the
most useful thing in the document. Name it kindly and directly.
