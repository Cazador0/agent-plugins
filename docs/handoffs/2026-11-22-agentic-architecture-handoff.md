# Handoff Prompt — Agentic Architecture Implementation

**Date:** 2026-11-22
**Source Proposal:** [`docs/proposals/2026-11-22-agentic-architecture-review.md`](../proposals/2026-11-22-agentic-architecture-review.md)
**Related ADRs:** [ADR-002](../decisions/002-authority-and-source-of-truth.md), [ADR-003](../decisions/003-execution-ownership-and-lifecycle.md), [ADR-004](../decisions/004-host-ownership-and-state-topology.md)

---

## 1. Mission for the Next Session

You are resuming the Agentic Tech Stack pilot. Your goal is to implement the **first vertical slice** of the architecture described in the source proposal:

> A durable, OCaml-owned action runtime that can authorize, start, checkpoint, cancel, retry, and resume a repository-indexing task, with state stored on a single primary host.

Do **not** implement the full system. Deliver one working, tested slice that proves the execution model.

---

## 2. Repository State at Handoff

- **Branch:** `proposal/agentic-architecture-review`
- **Base:** `main` at `3f19e98b6`
- **Working tree:** clean
- **Relevant new files:**
  - `docs/proposals/2026-11-22-agentic-architecture-review.md`
  - `docs/handoffs/2026-11-22-agentic-architecture-handoff.md`
- **ADR statuses:** ADR-002, ADR-003, ADR-004 are **Proposed**. Do not change them without explicit user approval.

---

## 3. Pre-Implementation Checklist

Before writing code, confirm with the user:

1. Which alternative is Accepted for ADR-002 (authority)?
2. Which alternative is Accepted for ADR-003 (execution)?
3. Which alternative is Accepted for ADR-004 (host topology)?
4. What is the absolute path of the primary state directory?
5. Is OCaml + `dune` already installed on the primary host?

If the user has not yet accepted the ADRs, stop and ask. Do not make product decisions on their behalf.

---

## 4. Implementation Plan

### Phase 1 — Project Scaffolding

1. Create `runtime/` directory at the repository root.
2. Initialize an OCaml project with `dune`:
   - `runtime/dune-project`
   - `runtime/bin/agentctl.ml`
   - `runtime/lib/state_machine.ml`
   - `runtime/lib/event_log.ml`
3. Add a Python task handler under `runtime/handlers/index_repo.py`.
4. Add a `Makefile` target `make runtime` that builds the OCaml core.

### Phase 2 — Event Log

1. Define a JSONL event schema:
   - `seq`, `timestamp`, `action_id`, `event_type`, `payload`, `checksum`.
2. Implement append-only writes with sequence-number validation.
3. Implement replay: read all events and reduce to current action state.

### Phase 3 — State Machine

1. Model action states: `Pending`, `Running`, `Checkpointed`, `Completed`, `Failed`, `Cancelled`.
2. Implement transitions:
   - `authorize`
   - `start`
   - `checkpoint`
   - `complete`
   - `fail`
   - `cancel`
   - `retry`
   - `resume`
3. Persist every transition to the event log.

### Phase 4 — Task Handler Contract

1. Define a JSON-RPC contract over stdio:
   - `initialize`
   - `run`
   - `checkpoint`
   - `cancel`
2. Implement the Python handler for repository indexing.
3. Wire the OCaml core to spawn and communicate with the handler.

### Phase 5 — CLI

1. `agentctl authorize <action>`
2. `agentctl start <action-id>`
3. `agentctl status <action-id>`
4. `agentctl cancel <action-id>`
5. `agentctl retry <action-id>`
6. `agentctl resume <action-id>`

---

## 5. Verification Gates

Run all gates before declaring the slice done:

```bash
make check
make verify
make runtime
```

Additional required tests:

- [ ] Start a repository-indexing action and let it complete.
- [ ] Cancel an in-flight action; verify no further handler work occurs.
- [ ] Kill the OCaml process mid-action; resume from the event log.
- [ ] Inject a handler failure; verify retry creates a new attempt with a fresh event sequence.
- [ ] Replay the full event log and confirm the reconstructed state matches the live state.

---

## 6. Hard Constraints

- **Do not** modify ADR statuses without explicit user approval.
- **Do not** add new external runtimes, cloud integrations, or orchestrators.
- **Do not** write to the laptop's state directory; only the primary host owns writable state.
- **Do not** commit secrets, tokens, or machine-specific absolute paths into source code.
- **Do not** rewrite git history or force-push.

---

## 7. Deliverables

When finished, produce:

1. A new pull request from `runtime/vertical-slice` (or similar) to `main`.
2. A short status note in the PR description:
   - What works.
   - What was verified.
   - What is still open.
3. An updated handoff file if the session ends before completion.

---

## 8. Context Loading for the New Session

Run these commands first to rehydrate context:

```bash
cd ~/agent-plugins
git status --short --branch
git log --oneline -10
cat docs/proposals/2026-11-22-agentic-architecture-review.md
cat docs/decisions/002-authority-and-source-of-truth.md
cat docs/decisions/003-execution-ownership-and-lifecycle.md
cat docs/decisions/004-host-ownership-and-state-topology.md
```

If the `agent-plugins` repository has a `kg-loader` or `decision-prompt` plugin available, run them to map the repo and surface open decisions before coding.
