# Migrations: Schema, API, Data, Dependency

Load this when the task is a reversible transition — a schema change, an API/protocol version bump, a data backfill, or a dependency swap — not a regular feature. Adapted from JuliusBrussee/caveman's `migration` skill (MIT License).

None of `test-driven-development` (small well-scoped behaviors), `diagnosing-bugs` (bugs), or `roundtable` (design decisions) cover this discipline on their own — a migration's defining risk isn't "does the new code work," it's "can we get from the old state to the new one, and back, without losing or corrupting data in flight."

## Before writing any code

Map, for the thing being migrated:
- **Every current reader and writer** — every place that reads or writes the old schema/API/dependency today, not just the ones you're about to touch.
- **The compatibility window** — how long old and new must coexist (a single deploy, or a rollout that overlaps across instances/clients for longer).
- **Ownership** — who else's code depends on the old shape, and whether they're in this repo or outside it.

## The forward and rollback path

Both are required before you write the migration itself, not designed after the forward path is done:
- **Forward path**: how the transition actually runs.
- **Rollback path**: how to get back to the pre-migration state if the forward path fails partway. If there's genuinely no rollback path for a step, that's a decision the user makes explicitly (see "Destructive steps," below) — not a gap you discover after it's too late.

## Sequencing: expand → migrate → verify → contract

Where applicable (schema and API migrations especially):
1. **Expand**: add the new shape alongside the old one — both work at once.
2. **Migrate**: move data/traffic to the new shape, with old and new both still valid.
3. **Verify**: confirm the new shape is correct and complete against the old one, at the read path that actually matters (not just row counts).
4. **Contract**: remove the old shape — only after verify passes, and only if this step was actually requested (see below).

## Rules
- **Preserve existing data.** A migration that loses data because a step wasn't idempotent or reversible is a bug, not an acceptable trade-off.
- **Destructive steps need explicit, separate authorization.** Dropping a column, deleting the old table, removing the old dependency — don't fold these into the same change as the expand/migrate steps without the user agreeing to that step specifically. Stop after the requested stage passes; don't perform the later destructive contraction implicitly just because it's the logical next step.
- **Retries must be idempotent.** A migration step that partially fails and gets retried should not double-apply or corrupt state — check current state before acting, not just "run the step."
- **Partial failure must be observable.** If a migration step fails halfway through a batch, that has to be visible (a count, a log, a status field) — not silently swallowed.
- **Verify both paths at the required transition stages.** After expand, confirm old and new both still work. After migrate, confirm reads through the new path match what the old path returned.

## Where this fits with the rest of Sixth Sense
Each migration step is still built with `test-driven-development` (the step itself is a well-scoped behavior once its rollback/idempotency requirements are named). This reference is what decides *what those requirements are* before the TDD cycle starts — it doesn't replace the cycle, it feeds it. If the migration is large enough to need its own spec (multiple stages, multiple owners, a rollout window), route through `specifying-and-implementing`'s Spec phase/`roundtable` first and record the stage sequence there.
