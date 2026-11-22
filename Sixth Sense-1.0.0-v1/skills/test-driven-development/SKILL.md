---
name: test-driven-development
description: Use when implementing a feature or fixing a bug. Enforces red-green-refactor. Loads stack-specific conventions for Java/Spring Boot, Angular, React/Next.js, or Python.
---

# TDD — Red-Green-Refactor

This is the general TDD loop. If you need stack-specific commands and conventions, load the matching reference file with the `Read` tool based on the project's stack — check build files (`pom.xml`/`build.gradle`, `package.json`, `pyproject.toml`/`requirements.txt`) if it's unclear:
- Java/Spring Boot: [references/java.md](references/java.md)
- Angular/TypeScript: [references/angular.md](references/angular.md)
- React/Next.js: [references/react.md](references/react.md)
- Python: [references/python.md](references/python.md)

If the interface's *shape* is itself in question during "Confirm Interfaces" or REFACTOR (where a seam belongs, whether a module is doing too much or too little) — not the routine case of just naming a method — load [references/seams-and-interfaces.md](references/seams-and-interfaces.md) for the shared vocabulary.

Before starting, check `.sixth-sense/learnings.jsonl` at the project root for entries relevant to the files/area you're about to touch — a documented pitfall on this exact class of bug saves rediscovering it from scratch. Skip silently if the file doesn't exist.

---

## The Iron Law

**ONE test. ONE behavior. Watch it fail before writing code for it.** If you catch yourself about to write a second test before the first one has gone red-then-green, stop — that's the cycle breaking.

## Before Starting: Scope Check

TDD structures *how* a behavior gets built once the design is understood — it doesn't establish the design itself. Classify the task first and say the classification out loud so the user can override it before you proceed — the artifact scales with the classification, the approval gate never does:

- **Spike** — a feasibility question ("can this even work", "quick and dirty is fine") whose output is an answer, not kept code. The test: can you state, in one sentence, the specific question being answered and the fact that whatever you write to answer it gets deleted or rewritten from scratch afterward? If you can't commit to deleting/rewriting it, it isn't a spike — classify it Bounded or Architectural instead. Skip the Iron Law below entirely for a real spike; investigate as cheaply as correctness allows, report a recommendation, and label anything you wrote as throwaway in the same message. Spike code left in the repo without an explicit "keep it" decision is a red flag, not a completed spike — the default outcome of a spike is deletion, and silence isn't a decision to keep it. If the answer is "keep it," that's a new task — reclassify and start the cycle for real from there.
- **Bounded** (the common case) — a well-scoped change to a flow that already exists in this codebase. The test: can you point at the file/function that does the adjacent thing today? If yes, proceed straight into the cycle below — "Confirm Interfaces" (step 1) is this path's approval gate, nothing more is needed.
- **Architectural** — no existing flow to point at, the change restructures how components fit together, or it alters an interface others already depend on. Stop and invoke `roundtable` (→ `specifying-and-implementing`'s Spec phase) before starting the cycle — don't let "Confirm Interfaces" absorb a design conversation it isn't built for.

When genuinely unsure between Bounded and Architectural, take the heavier path. The classification is a ratchet, not a one-time checkpoint: if the cycle reveals hidden complexity mid-task (touches more files than expected, no test coverage to lean on, crosses into async/concurrency/lifecycle logic), stop and reclassify upward — never downward, and never silently.

## The TDD Cycle: Vertical Slices Only

Follow this exact loop for every behavior:

1. **Confirm Interfaces**: Present the interface changes needed (classes, methods, DTOs, endpoints, components, functions) using the `AskUserQuestion` tool, and wait for the user's actual reply before writing any code or test. Narrating "I'll wait for approval" and continuing in the same turn does NOT satisfy this gate.
   - **Non-interactive session (headless/`-p`)**: see [dispatching-parallel-agents/references/non-interactive-session.md](../dispatching-parallel-agents/references/non-interactive-session.md) for the shared gate mechanics (subagent short-circuit, `ToolSearch` check, when to stop waiting). Here, what's being confirmed is the interfaces/behaviors just presented — once the gate is confirmed skipped, continue immediately into writing the first test instead of stopping with zero code written.
2. **List Behaviors**: List the behaviors to test as bullet points, and explicitly include edge/boundary cases alongside the happy path — no-op/empty inputs, already-resolved or already-terminal state, boundary-crossing conditions, and near-but-not-matching conditions (e.g. a collision check needs a test for "close but not overlapping", not only "overlapping"). Repeat step 1's gate for this list before writing the first test (same non-interactive fallback applies).
3. **Execute Cycle**: For each behavior, in order:
   - **RED**: Write **ONE** failing test that describes a single behavior. Run it and confirm it fails for the right reason. Count new failing tests added since the last GREEN — must be exactly 1. More than 1? Delete the extras before continuing.
   - **GREEN**: Before writing anything, run the check in [references/minimal-implementation.md](references/minimal-implementation.md) — YAGNI, reuse, stdlib, native feature, existing dependency, one-liner, only then new code. Write the minimal code to make that test pass. Run the test again and confirm green.
   - **REFACTOR**: Pause and look for refactor candidates. Clean up duplication, improve design, and ensure clean architecture while tests stay green. Be honest — force yourself to refactor. Tag what you find so the diff's best outcome (getting shorter) has a name attached, not just a feeling: `delete` (dead code/unused flexibility — nothing replaces it), `stdlib`/`native` (hand-rolled thing the standard library or platform already does — name what replaces it), `yagni` (abstraction with one implementation, config nobody sets — inline it until a second caller exists), `shrink` (same logic, fewer lines). Correctness/security/performance are out of scope here — that's Dylan Dog's job, not this step's.

## Important Rules

* **Vertical Slices**: Each cycle must be a thin vertical slice through all layers. Test the behavior, not the layer.
* **No Horizontal Slicing**: Do NOT write all tests first, then all implementation. This is explicitly banned — if your last tool call was "write N tests" and N > 1, you already broke this rule.
* **Mandatory TDD**: All production code must follow TDD. No exceptions for "simple" code, glue code, or utility helpers. The only carve-out is a genuine Spike (see Scope Check above) — its output is explicitly not production code by definition, not a loophole for skipping TDD on real work.
* **Skipping steps 1-2 is not a shortcut, it's a bug**: "the interface is obvious" is exactly the case where a 30-second confirmation is cheapest relative to the cost of discovering a misunderstanding after 200 lines of code.
* **Test real behavior, not mocks — and every test must be falsifiable**: before adding any mock or a test-only method to production code, or before trusting any test as real protection, load [testing-anti-patterns.md](testing-anti-patterns.md).

## Red Flags — STOP

- Behavior/interface list narrated as text with no real user reply before the first test
- About to end the turn after presenting interfaces/behaviors with zero code written and no statement of what was actually checked (tool list, `ToolSearch` result) before concluding no one could answer — a canned "gate skipped" line with nothing behind it is not verification, and in a non-interactive session this is not "waiting for approval," it's the session ending with nothing built
- More than one new failing test exists at once
- Behavior list has no edge/boundary case, only happy-path
- About to implement code for a test not yet watched failing

## Before Calling a Cycle Done

- [ ] Did I write exactly one test since the last GREEN?
- [ ] Did I actually see it fail, and for the right reason (not a typo)?
- [ ] Did interface and behavior list get an explicit, real user reply — or, in a non-interactive session, an explicit stated declaration that the gate was skipped — not just silently narrated text, before the first test?
- [ ] Does the behavior list include at least one edge/boundary case, not only the happy path?
- [ ] If this task touches rendered/visual output (UI layout, GUI, overlay, rendering), did a human visually confirm it — not just automated tests passing?

Any box unchecked means the cycle wasn't followed — go back, don't rationalize forward.

## A Bug Found During Live/Manual Verification Is Still a Bug

The visual-confirmation step above is exactly where real bugs get caught — the fix must have failed once already for verification to be catching anything. When it does, resist the pull to patch it inline and keep moving; that skips the diagnosis discipline this whole skill exists to enforce, not just a formality:

- **Cause obvious at a glance** (a one-line typo, a missing null-check whose failure mode is right there in the error) — write the regression test first (RED), then the fix (GREEN), same as any other behavior. Don't skip straight to the fix just because the cycle is already in flight.
- **Cause not immediately obvious** — stop and invoke `diagnosing-bugs` instead of iterating fixes by trial and error inside the TDD loop. "I'm already mid-cycle" is not an exception to that skill's trigger ("bugs, test failures, unexpected behavior") — it's exactly the case it's for.

Silently patching a live-verification finding and moving on is how a real defect ships without ever being named as a bug.
