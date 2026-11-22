# Changelog

## 1.0.0: Initial release

- 13 skills covering the full development loop: bootstrap/routing (`using-sixth-sense`, `configuring-sixth-sense`), stack-aware TDD (`test-driven-development`, `crossroad-stack`), design (`roundtable`, `domain-modeling`), implementation (`specifying-and-implementing`), debugging (`diagnosing-bugs`), review (`requesting-code-review`, `dylan-dog`), orchestration (`dispatching-parallel-agents`), branch lifecycle (`managing-development-branches`), and completion discipline (`verification-before-completion`).
- Dylan Dog: a two-mode edge-case hunter sharing one checklist (SFDIPOT, CRUD, boundary/equivalence, concurrency, failure/recovery, security, oracles, mutation thinking, unnecessary complexity, maintainability, performance, accessibility, dependency legitimacy, decision coverage). Premortem runs on a spec before implementation; Hunting runs on a diff during review, triaging cheaply before spending a deep pass only where it's needed.
- 9 agent-tier definitions for per-task model/effort routing (`sonnet-low/medium/high`, `opus-high`, `smart-search`, `haiku-batch`, `dylan-dog-triage/hunter`, `opus-review`), configured per project via `configuring-sixth-sense`.
- `dispatching-parallel-agents`: per-campaign dispatch ledger, pre-dispatch conflict scan, and a capped 5-round fix loop that auto-adjudicates with a logged Ruling instead of stalling.
- Harness-level guardrails: a `PreToolUse` hook blocking destructive git commands (`push`, `reset --hard`, `clean -f`, `branch -D`, discarding uncommitted changes via `checkout`/`restore`), a `SessionStart` hook bootstrapping the framework and detecting subagent context, and a CI preflight workflow validating plugin structure on every push/PR.
