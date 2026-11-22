# ADR-003: Execution Ownership and Action Lifecycle

**Status:** Proposed
**Date:** 2026-11-22
**Feature:** `agentic-tech-stack`

## Context

The pilot anticipates durable, multi-step actions spanning repositories, hosts, and potentially offline intervals. Without an explicit owner, it is unclear:

- Which runtime authorizes an action.
- Who may retry, cancel, or resume a running action.
- How partial work is checkpointed and recovered.
- Whether OCaml, Python, or an external orchestrator owns the durable execution graph.

## Decision

*To be decided.* The following alternatives are framed for approval:

1. **OCaml owns durable execution.** OCaml holds the execution graph, authorization policy, retry budget, and cancellation tokens. Python/Rust/TS implement individual task handlers. This aligns with OCaml's strengths in functional concurrency and state-machine modeling.
2. **Python owns orchestration.** Python runs the durable state machine; OCaml is used only for type-heavy compute modules. Faster to iterate but adds runtime coupling.
3. **Event-sourced, host-neutral model.** A small, versioned event log is the source of truth for every action; whichever process can append to the log may drive the lifecycle. OCaml enforces invariants, any language can project state.

Until this ADR is Accepted, no durable action runtime may be committed, and no retry/cancel/resume semantics may be implemented.

## Consequences

- **Positive**: Clear ownership prevents two agents or runtimes from racing the same action.
- **Negative / Trade-offs**: OCaml ecosystems for agent frameworks and AI integrations are immature; choosing it may require building more adapters than using Python.

## Verification

- [ ] A concrete action (e.g., clone → parse → index) can be authorized, started, canceled, retried, and resumed under the chosen model.
- [ ] A failure injection test proves the recovery path.
