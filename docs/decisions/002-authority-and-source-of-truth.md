# ADR-002: Authority and Source of Truth for Requirements

**Status:** Proposed
**Date:** 2026-11-22
**Feature:** `agentic-tech-stack`

## Context

The Agentic Tech Stack pilot accumulates intent across multiple artifacts:

- User intake messages and chat history.
- Source-code comments and docstrings.
- Handoff documents such as `prompt-to-delete.md`.
- Plugin-local `AGENTS.md` / `CLAUDE.md` files in `agent-plugins/`.
- This decision log (`docs/decisions/`).

When these sources disagree, an agent currently has no deterministic rule for which source wins. This ambiguity risks implementation drift, silent requirement overrides, and decisions made without explicit user approval.

## Decision

*To be decided.* The following alternatives are framed for approval:

1. **User message + decision log wins.** The latest explicit user instruction in the active conversation plus an Accepted ADR override everything else. Code comments describe behavior but do not define requirements.
2. **AGENTS.md constitution wins.** The root `AGENTS.md` is the canonical governance file; plugin-local `AGENTS.md`/`CLAUDE.md` describe upstream projects and may inform but never override root invariants. User conversation amends the constitution only via ADR.
3. **Layered precedence.** Conversation > Accepted ADRs > root `AGENTS.md` > plugin-local instructions > code comments/handoff docs.

Until this ADR is Accepted, no product, requirement, or outcome decision may be made without explicit user approval, and no new runtime or external integration may be added.

## Consequences

- **Positive**: Eliminates authority ambiguity; agents know which artifact to consult when sources conflict.
- **Negative / Trade-offs**: Requires discipline to record every material decision in the log; conversation-only approvals are not durable.

## Verification

- [ ] At least one disagreement scenario is walkable using the chosen precedence rule.
- [ ] Root `AGENTS.md` references the chosen authority model.
