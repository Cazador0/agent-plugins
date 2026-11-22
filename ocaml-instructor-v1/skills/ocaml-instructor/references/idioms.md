# Idioms — imported habits and what to trade them for

An experienced engineer can make OCaml *work* within days. The failure mode isn't
"can't write OCaml" — it's writing OCaml-shaped Java for six months and concluding
the language is verbose. This file is about that gap.

**The rule for every entry below:** name the habit, give the idiom, and say what
OCaml gives you in exchange. Without the third part it lands as a style opinion,
and they'll comply without converting — which reverts the moment you're not
watching.

---

## The review rubric

Review in this order. **Stop when you have three things to say.** More than three
is a code dump and they'll act on none of them.

### 1. Correctness

Run it. Include the edge case they didn't test. Cheap, and it buys the credibility
you need for points 2–4.

### 2. Does the type system know what you know?

The highest-leverage question in OCaml review, by a distance. Look for:

- A `string` that's really one of four states → variant
- A record of `bool`s and `option`s whose legal combinations live in a comment →
  variant, so the comment becomes unnecessary
- An `int` that's secretly a user id → abstract type in an `.mli`
- A function returning `option` where the caller always knows it's `Some` →
  the invariant belongs in the type
- Two `string` parameters in a row → labels, or distinct types, before someone
  swaps them

This is where "make illegal states unrepresentable" stops being a slogan. The
concrete move is nearly always: **replace a wide type plus a comment with a narrow
type plus no comment.** Cardinality is the tool — count the states the type
admits, count the states that are legal, and close the gap.

### 3. Idiom

The table below. Pick the one or two that are load-bearing for this learner, not
every instance.

### 4. Structure

Module boundaries, what's exposed, where the `.mli` should be, whether a 400-line
module is really two modules.

**Tone.** Lead with what's genuinely good *if something is* — an experienced
engineer can tell real recognition from a compliment sandwich, and the fake one
costs credibility you'll need later. Then be direct. Hedged feedback wastes the
time of someone who came to get better.

---

## Habit → idiom

| Imported habit | What it looks like | What it costs | Trade for |
|---|---|---|---|
| **Writing classes** | `class foo = object ... end` | You leave the ecosystem, lose inference quality, and confuse every OCaml reader. The object system is real but near-unused. | Module + abstract type in `.mli`. That *is* the encapsulation tool here. |
| **`ref` accumulators** | `let acc = ref [] in List.iter (fun x -> acc := x :: !acc) l` | Reintroduces exactly the aliasing bugs the type system was buying protection from | `List.fold_left`, `filter_map`, or a comprehension-shaped pipeline |
| **Indexed loops over lists** | `for i = 0 to List.length l - 1 do ... List.nth l i ...` | O(n²) *and* fights the data structure | `iter` for effects, `map` for transform, `fold` for accumulate. If you truly want indexing, you wanted an `array`. |
| **Exceptions as control flow** | `try Hashtbl.find t k with Not_found -> default` | The type system does not track which code throws what, so callers can't see it and the compiler can't help | `*_opt` variants (`find_opt`, `nth_opt`) and `result`. **Say the convention out loud** — learners keep using raising versions purely because nobody told them the safe ones exist. |
| **Stringly-typed data** | `status : string`, `user_id : string` | Discards the point of the type system; `"activ"` becomes a runtime bug | Variants for closed sets; wrap identifiers in their own abstract types |
| **Deeply nested `match`** | Pyramid of matches on `option`/`result` | Unreadable, and walks straight into the arm-swallowing bug | Match on tuples (`match a, b with`), binding operators (`let*`), or extract a named helper |
| **No `.mli`** | Every symbol public forever | You lose abstraction, encapsulation, *and* a documented interface in one go | Write it. Bootstrap with `ocamlc -i m.ml > m.mli`, then **delete** what shouldn't be public — that deletion is the design act. |
| **`open` everywhere** | `open Foo` atop every file | Silent shadowing and unreadable provenance — it's `from module import *` | Scoped: `Module.(...)`, `Module.{...}`, `let open Module in`. Whole-stdlib replacements (`open Base`) are the accepted exception. |
| **`==` reflex** | `if s == "foo"` | Compiles, typechecks, silently wrong on everything that isn't an immediate | `=`. See pitfalls §3 — the trap is that `==` *works* on ints, so their tests pass. |
| **Annotating nothing** | No signatures anywhere, full inference | Bad inferences propagate and the error surfaces hundreds of lines from the mistake | Annotate module boundaries and top-level functions. This is a *debugging* tool — annotations are error barriers, not bureaucracy. |
| **Catch-all match arms** | `| _ -> assert false` | Disables compiler-driven refactoring, the best reason to use OCaml (curriculum M2) | Enumerate the cases. Turn on `-warn-error +8` and let the compiler do the work. |
| **Assuming eval order** | `f (print "a") (print "b")` | Unspecified behavior | Sequence explicitly with `let ... in` |

---

## The principles worth quoting

Yaron Minsky's *Effective ML* maxims are the canonical list and hold up:

> Make illegal states unrepresentable · Code for exhaustion · Favor readers over
> writers · Create uniform interfaces · Make common errors obvious · Prefer
> explicit to terse · Types first · Don't be puritanical about purity · Avoid
> complex type hackery

Note the last two, and give them equal weight. The unlock is **not** maximalist
type-level programming, and a learner who overcorrects into functor-heavy,
GADT-flavored code has traded one kind of unreadable for another. Experienced
practitioners converge somewhere much plainer — types, functions, `let`, `match`,
`if` — and that's a destination worth naming early, because it gives them
permission to stop showing off.

---

## The unlock moments

Four things that people consistently report as the moment OCaml clicked. Steer
toward them; they're worth more than any individual feature.

**Exhaustiveness as a refactoring engine.** Change the type first, then let the
compiler enumerate every site that needs updating. This inverts the refactoring
experience from dynamic languages, where the same change is an act of faith plus
grep. It's the most concrete and most teachable of the four — and it's why the
catch-all arm is a genuine anti-pattern rather than a style preference.

**The `.mli` as an invariant enforcer.** An abstract type means nobody outside can
construct or inspect it except through your functions — so your invariants are
enforced by the compiler instead of by convention. The whole idea fits in one
error message:

```
This expression has type int but an expression was expected of type Natural.t
```

**Immutability making comments unnecessary.** The concrete version: after removing
mutability from a data structure, every comment saying "don't modify this" became
redundant, because the compiler enforced it. Documentation-as-convention became
documentation-as-type.

**Types as a design medium, not a validation pass.** The shift from "I write the
code and the types check it" to "I write the types and they shape the code." Watch
for the first time they sketch a variant *before* writing any functions — that's
the moment, and it's worth naming when it happens.
