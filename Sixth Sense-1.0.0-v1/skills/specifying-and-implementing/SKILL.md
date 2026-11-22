---
name: specifying-and-implementing
description: Turn the current conversation into a structured spec document, then implement it — orchestrates TDD, typechecking, code review, and commit. The two halves of one sequential artifact (`.sixth-sense/spec.md`); use Spec when a design agreed on in conversation needs to be persisted before dispatch, and Implementation once a spec or ticket exists and needs building.
disable-model-invocation: true
---

# Specifying and Implementing

Two phases on the same artifact: **Spec** synthesizes the current conversation into `.sixth-sense/spec.md`; **Implementation** builds against it.

## Spec

Synthesize the current conversation into a structured specification. Use the project's own domain vocabulary (reference `CONTEXT.md` if it exists).

### Where It Goes
Write the finished spec to `.sixth-sense/spec.md` at the project root, overwriting any previous version there — this is the spec currently being implemented against, not a history of past ones. This gives the Implementation section's Heavy Workflow a file to reference by path in subagent dispatch prompts instead of re-pasting the full spec text into every one, and gives `dylan-dog`/`opus-review` a fixed artifact to read directly instead of a manually reconstructed summary. Still show the spec in the conversation as usual — the file is an additional artifact, not a replacement for discussing it with the user.

### Template

#### Problem Statement
[Describe the problem from the user's perspective, including why it is worth solving.]

#### Solution
[Outline the high-level shape of the fix, excluding low-level implementation details.]

#### User Stories
[Extensive, numbered list of concrete, independently checkable behaviors. Each story carries its own verification command — how the Implementation section/`verification-before-completion` will prove it's done — not just the top-level Testing Decisions section below.]

1. As a [actor], I want a [feature], so that [benefit].
   - **Verification:** [exact command that proves this story works, e.g. a specific test name — or, for requirements that can't be automated (e.g. visual/UX judgment), an explicit blocking human checkpoint: "requires manual confirmation, not just green tests"]
2. ...

A story without a verification command is incomplete — don't leave it implicit or defer it to Testing Decisions.

#### Implementation
[Settled implementation decisions:]
- Modules to be built or modified
- Interfaces to be modified — exact signatures/types where a module's output is consumed by another user story, not just names. This is what keeps the Implementation section below from drifting a type between the story that produces it and the one that consumes it.
- Architectural decisions and technical clarifications
- Schema changes and API contracts
- **Do NOT include specific file paths or code snippets** — that decomposition happens in the Implementation section below, guided by `crossroad-stack`

#### Testing Decisions
[Define the seams where the feature will be tested and what "done" looks like. Prefer existing seams over new ones — see `test-driven-development/references/seams-and-interfaces.md` if where a seam belongs is itself an open question.]

#### Out-of-Scope
[What this change deliberately does not cover, to keep the task bounded.]

#### Risks (Premortem)
[Accepted-risk table from Dylan Dog: cause / probability / impact / mitigation. Omit this section if premortem found nothing worth tracking.]

#### Further Notes
[Any additional context, constraints, or information necessary for implementation.]

### Self-Review

After drafting, check the spec with fresh eyes before running the premortem:

1. **Coverage**: does every requirement discussed in the conversation map to a user story? List gaps.
2. **Placeholder scan**: search for "TBD", "TODO", "handle edge cases", "similar to story N" — these are spec failures, not shorthand. Fix inline.
3. **Type consistency**: do the signatures/types named in one user story's Implementation notes match what an earlier story already committed to? A field called `userId` in story 2 and `user_id` in story 5 is a bug, not a style choice.

Fix issues inline, no need to re-review.

### Before Presenting

Run the `dylan-dog` skill in Premortem mode against the drafted spec before showing it to the user. High-probability/high-impact risks it finds must be resolved (mitigation added, or scope adjusted) before the spec is considered done — everything else goes in the Risks section above as an explicit accepted risk, not silently dropped.

### Opus Second Opinion (on by default)
See [references/opus-second-opinion.md](../requesting-code-review/references/opus-second-opinion.md) — same check-and-dispatch logic as `requesting-code-review`. Here, `{DESCRIPTION}` is the finished spec and `{PRIOR_REVIEW}` is the self-review + premortem findings, dispatched after both are done (this is a pass over an already-solid spec, not a substitute for either).

## Implementation

Implement the work described by the user in the spec or tickets.

### Scope Check

Count the independent user stories/tasks in the spec. **3 or fewer, touching ≤2 files each:** use Light Workflow below — a single continuous pass is faster and the overhead of per-task dispatch doesn't pay for itself. **More than that, or any task requiring multi-file coordination/architectural judgment:** use Heavy Workflow — a single continuous pass with no checkpoints is where mistakes in task 2 propagate uncaught into tasks 3-6, and a context compaction mid-way loses track of what's actually done.

### No Orthogonal Changes

Do not modify files or lines outside the current task's declared scope without flagging it explicitly first — no incidental refactors, unrelated renames, or drive-by cleanups folded into a diff for a different task. If something outside scope genuinely needs fixing, say so and get it agreed as its own task instead of bundling it in silently. Applies to both workflows below.

### Light Workflow

1. **Understand the task:** Analyze the provided spec or issue tickets to determine the required changes. Identify which stack is involved (use `crossroad-stack` conventions). If the task is a schema, API/protocol, data, or dependency migration (not a regular feature), read [references/migration.md](references/migration.md) first — map readers/writers and the rollback path before writing anything.
2. **TDD:** Follow the general red-green-refactor cycle `/tdd`, combined with the specific stack conventions routed by `crossroad-stack` (`test-driven-development/references/java.md`, `angular.md`, `react.md`, or `python.md`).
3. **Verification:**
   - Run typechecking regularly (e.g., `./gradlew compileJava compileTestJava` for Java, `npx tsc --noEmit` or `npm run build` for TS/JS, `mypy` for Python).
   - Run single test files regularly during development.
   - Run the full test suite once at the end.
4. **Code Review:** Once done, use `/code-review` to review the work.
5. **Finalize:** Commit your work to the current branch. Imperative mood, why over what ("add TTL cleanup to Cache to bound memory in long-running processes", not "changed Cache.ts"), and reference the user story it implements if one exists. Don't describe the diff — a reader can already see the diff; say what it's for.

### Heavy Workflow

1. **Isolation check:** before the ledger check, decide whether this plan should run in an isolated worktree/branch via `managing-development-branches`' Setup phase. Heavy Workflow already means >3 tasks or multi-file coordination — exactly the scale where isolation from the current branch pays for itself. Make the call explicitly (isolate, or stay on the current branch and say why) instead of defaulting silently to no isolation.
2. **Ledger check:** before dispatching anything, check `.sixth-sense/progress.md` at the project root. Tasks listed there as complete are done — resume at the first task not marked complete. If the file doesn't exist, this is a fresh start.
3. **Decompose with explicit dependencies:** if any story is a schema/API/data/dependency migration, read [references/migration.md](references/migration.md) and stage it (expand → migrate → verify → contract) as separate tasks in the dependency graph below, not one task. Check `.sixth-sense/spec.md` at the project root first (written by the Spec section above) and read the spec from there if present — more reliable than reconstructing it from conversation memory, especially after a context compaction. Create one task per user story with `TaskCreate`, then declare real dependencies with `TaskUpdate`'s `addBlockedBy` — a task is blocked by another only if it consumes an interface/type the other one produces, or touches the same file. Don't guess this loosely: check the spec's Interfaces blocks for producer/consumer relationships between stories, and check for file overlap. A task with no declared blockers is safe to dispatch alongside any other unblocked task; one that's blocked waits for its blocker's commit. Each task's Interfaces block is what its dispatch prompt is told about earlier decisions — don't paste whole prior-task summaries, just the interfaces it actually consumes.
4. **Dispatch, respecting the dependency graph:**
   - Estimate complexity and pick an agent tier via `dispatching-parallel-agents`' Effort Routing table (`sonnet-low/medium/high`, `haiku-batch` only for genuinely mechanical single-file changes).
   - Dispatch every currently-unblocked task (per step 3's graph, up to the agent cap) together, following `dispatching-parallel-agents`' full protocol (dispatch plan, cost bands, conflict prevention, dispatch log) — not one at a time by default anymore. A task with any declared blocker still waits for that blocker to land, dispatched alone once unblocked. If genuinely unsure whether two tasks are independent, treat them as blocking each other — the same round-up-when-unsure rule as effort routing.
   - Each dispatch gets: its requirements, the interfaces it consumes from tasks it's blocked by, and TDD (`/tdd` + the matching stack reference file) as the required method. If `.sixth-sense/spec.md` exists, point the subagent at it (it has `Read`) instead of pasting the relevant story's full text — cheaper, and immune to transcription drift. Record the commit SHA before dispatch.
   - The subagent reports one status: **DONE** (proceed to review), **DONE_WITH_CONCERNS** (read the concerns; address correctness/scope doubts before review, note-and-proceed on mere observations), **NEEDS_CONTEXT** (provide what's missing, re-dispatch same tier), **BLOCKED** (assess: missing context → add it and retry; needs more reasoning → escalate tier; task too large → split it; plan itself is wrong → stop and ask the user).
   - **Review gate:** run the `dylan-dog` skill in Hunting mode on this task's diff (recorded-SHA..HEAD) — this is the per-task spec-compliance + code-quality gate. Critical/Important findings go back to the same subagent to fix, then re-review. Don't move to the next task with open Critical/Important findings.
   - **Circuit breaker:** track fix-review rounds per task, same escalation ladder and round-5 rule as `dispatching-parallel-agents`' Post-Dispatch fix loop (rounds 1-3 same tier, round 4 escalates one tier, round 5 escalates to `opus-high` if not already there) — see that section for the full mechanics and ledger format. Do not stop and wait for the user at round 5: adjudicate (park with a Ruling, or resolve directly) the same way, logged the same way.
   - On a clean review, mark the task `completed` via `TaskUpdate` and append one line to `.sixth-sense/progress.md`: `Task N: complete (commits <base7>..<head7>, review clean)`. This survives context compaction — after any compaction, trust the ledger and `git log` over your own recollection, never re-dispatch a task the ledger already marks done. Completing a task may unblock others — check `TaskList` for newly-dispatchable work before moving on.
5. **Verification:** typecheck and run the full suite once all tasks are done (same commands as Light Workflow).
6. **Final review:** once all tasks are complete, run `/code-review` on the whole branch (not just the last task) — the per-task gates catch local issues, this one catches integration problems between tasks.
7. **Finalize:** commit/use `managing-development-branches`' Closure phase as appropriate.

Parallel dispatch in the Heavy Workflow is now scoped to the declared dependency graph, not banned outright — two tasks with no blocking relationship between them (different files, no shared interface) can run together. Tasks that touch the same file or consume each other's output still can't run at the same time; that risk didn't go away, it's just tracked explicitly instead of avoided by blanket rule.
