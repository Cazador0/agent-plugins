# Seams and Interfaces

Shared vocabulary for where tests go and how a module's boundary is shaped. Adapted from mattpocock/skills' `codebase-design` skill (MIT License) — condensed to the terms Sixth Sense actually uses elsewhere (`test-driven-development`'s "seam," `specifying-and-implementing`'s "define the seams"), not the full deep-module design system. Load this when the shape of an interface is itself in question, not for every cycle.

## Glossary
Use these terms exactly — don't substitute "component," "service," "API," or "boundary."

- **Module**: anything with an interface and an implementation — a function, class, package, or a slice spanning several. Scale-agnostic on purpose.
- **Interface**: everything a caller must know to use the module correctly — the type signature, but also invariants, ordering constraints, error modes, and required configuration. Broader than "API" or "signature."
- **Seam**: the *place* a module's interface lives — where you can alter behavior without editing at that location (Michael Feathers). Where to put a seam is its own decision, separate from what goes behind it. Tests live at seams, never against internals.
- **Adapter**: a concrete thing that satisfies an interface at a seam. Describes the *role* it fills, not what's inside it.

## Two heuristics worth keeping
- **The deletion test.** Imagine deleting the module. If the complexity it held vanishes, it was a pass-through and probably shouldn't exist as its own module. If the complexity reappears across every caller that used it, it was earning its keep.
- **One adapter means a hypothetical seam; two means a real one.** Don't introduce a seam — and don't test through one — unless something actually varies across it. A seam built for an imagined future caller is the same mistake as writing production code for a test that doesn't exist yet (see `minimal-implementation.md`'s "no scaffolding for later").

## Where this is used
- `test-driven-development`'s "Confirm Interfaces" gate and REFACTOR step: when a cycle's interface shape is genuinely in question (not just "what's the method name" but "where does this seam belong"), use this vocabulary to talk about it.
- `specifying-and-implementing`'s Spec phase, "define the seams where the feature will be tested" line means exactly the seam defined above — prefer an existing seam over a new one, per the deletion test.
