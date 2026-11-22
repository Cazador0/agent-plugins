# Shared Heuristic Checklist

Used by both premortem (on a spec/design) and hunting (on a code diff). Not every category always applies — assign only the relevant ones.

## SFDIPOT
Structure, Function, Data, Interfaces, Platform, Operations, Time. Systematic dimensions of the system to sweep one by one instead of relying on gut feel.

## CRUD
For every data entity touched: are Create, Read, Update, Delete all covered? An update that forgets to invalidate a cache read elsewhere is a classic CRUD bug.

## Boundary / Equivalence
For every input: minimum value, maximum value, just above/below the limit, empty, null, wrong type. Errors cluster at the edges, not the middle of the range.

## Concurrency & Shared State
Race conditions, double submit, idempotency, what happens if two requests touch the same state at the same instant.

## Failure & Recovery
What happens if an external dependency (network, disk, downstream service) dies mid-operation? Does the state stay consistent, or does it end up half-done?

## Security
Untrusted input, injection, authorization/authentication, exposure of data that shouldn't leave that layer.

## Oracles (HICCUPPS-lite)
To judge whether a behavior is *actually* a bug and not just "different from what I expected": compare it against the code's history, comparable products, stated claims/documentation, and reasonable end-user expectations.

## Mutation Thinking
For every boolean condition or comparison: if I flip the operator, change `<` to `<=`, or remove this check — would the test notice? If the answer is no, that's a gap in coverage, not just a hypothesis.

## Unnecessary Complexity
A downstream safety net for the minimal-implementation ladder `test-driven-development` applies during GREEN (see `skills/test-driven-development/references/minimal-implementation.md`) — this category catches what slips through it. New code, a new abstraction, or a new dependency where the codebase already had a stdlib call, a native feature, or an existing utility that would have done the same job in fewer lines. Unlike the other categories, this is never Critical/Important on its own — no test fails, no bug ships — file it as Minor with the simpler alternative named concretely (not "this could be simpler," but "this is `x.map().filter().reduce()`, `Array.prototype.filter` alone does it").

## Maintainability
A targeted subset of Fowler's code-smell catalog — not the full list; Message Chains, Middle Man, and Refused Bequest are dropped as more relevant to deep inheritance hierarchies than the stacks `crossroad-stack` routes (Java/Spring Boot, Angular, React/Next.js, Python). For code touched by this diff, check for: **Mysterious Name** (a function/variable/class whose name doesn't say what it does without opening the body); **Duplicated Code** (the same logic, not just similar-looking code, copy-pasted instead of extracted — a change to one copy would silently need the same change in the other); **Feature Envy** (a method that reaches into another object's data/methods more than its own, a sign it's defined on the wrong class); **Data Clumps** (the same group of parameters, e.g. `start, end, timezone`, traveling together across multiple signatures instead of being their own type); **Primitive Obsession** (a domain concept like money, email, or a percentage held as a bare string/number instead of its own type, allowing values a real type would reject at construction); **Repeated Switches** (the same type/kind check duplicated as a switch or if-chain in multiple places instead of dispatched once); **Divergent Change or Shotgun Surgery** (one class that changes for many unrelated reasons, or one conceptual change that requires touching many unrelated files — either direction signals a boundary drawn in the wrong place); **Speculative Generality** (an abstraction, parameter, or hook built for a use case that doesn't exist yet — the same principle `test-driven-development`'s minimal-implementation ladder applies at GREEN, extended here to structural review). Like Unnecessary Complexity, this is never Critical/Important on its own — no test fails, no bug ships from a smell alone — file as Minor with the concrete instance named, unless the smell is actively causing a bug elsewhere in the same diff (e.g. duplicated code that's already out of sync), in which case file it under the category that names the actual failure instead.

## Performance
Algorithmic complexity regressions (an `O(n)` lookup replaced by an `O(n²)` scan, a loop nested where a hash/set lookup would do), N+1 query patterns (a query inside a loop that could be one batched query), and unbounded loops/allocations over user-controlled input (no cap on how large a request-driven collection can grow). Only flag a concrete instance with the input size or access pattern that triggers it — not a general "this could be slow."

## Accessibility
For frontend/UI diffs only (gate on whether `crossroad-stack` routed this diff to a frontend stack) — missing `alt` text on meaningful images, keyboard-navigation traps (a control reachable by mouse only, or a focus trap with no escape), and contrast/labeling issues a screen reader would hit (an icon-only control with no accessible name, a color-only status indicator).

## Dependency Legitimacy
Any dependency new to this diff (not already in the lockfile/manifest before this change) is untrusted by default: tag it `[ASSUMED]` and require an explicit human checkpoint before it's installed — package names can be hallucinated or planted by an attacker (slopsquatting). If dispatch is available (this pass isn't a bare hunting run with no dispatch budget), dispatch the `smart-search` agent-type to check the package's actual registry age, download count, and source repo before presenting the checkpoint, and report what it found alongside the `[ASSUMED]` tag instead of a bare flag. Without dispatch, still degrade to tagging and checkpointing everything new rather than passing silently — fail-safe, never a silent pass.

## Decision Coverage
If the project has `CONTEXT.md`/ADRs with `D-NN` decision tags (see `domain-modeling`), grep the diff for whether decisions referenced by the touched code actually appear — flag (warning only, never a blocker) any `D-NN` tag in CONTEXT.md/ADRs that doesn't show up anywhere in the code or commit history it's supposed to govern. This is a non-blocking trace check, not a gate.
