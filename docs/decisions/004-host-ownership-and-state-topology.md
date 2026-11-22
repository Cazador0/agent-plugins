# ADR-004: Host Ownership and State Topology

**Status:** Proposed
**Date:** 2026-11-22
**Feature:** `agentic-tech-stack`

## Context

The pilot targets a laptop (M4 Pro, 18 GB working budget) and a desktop environment. Writable state currently has no declared owner:

- Which machine is the source of truth for repositories, vector store, and knowledge graph?
- Must both machines accept edits while disconnected from each other?
- Who may connect, and how is state restored after a host failure or reinstall?
- Where do backups live, and are they versioned or point-in-time?

## Decision

*To be decided.* The following alternatives are framed for approval:

1. **Single primary host.** One machine (e.g., desktop) owns all writable state. The laptop is a read/cache client that syncs on demand. Simpler consistency, but the laptop cannot author durable changes offline.
2. **Merge-tolerant peer topology.** Both laptop and desktop accept writes; conflicts are resolved later by a deterministic merge policy (e.g., vector-store per-host namespaces, last-writer-wins metadata). Resilient to disconnection but harder to reason about.
3. **Portable external source of truth.** A removable drive or local NAS holds the canonical copy; hosts mount it. Adds hardware dependency but makes host replacement trivial.

Until this ADR is Accepted, no cross-host synchronization or backup logic may be committed, and no state-bearing service may declare a home directory or host-specific path.

## Consequences

- **Positive**: Establishes where recovery starts after hardware loss; keeps the 18 GB laptop budget honest.
- **Negative / Trade-offs**: A single-primary model limits mobility; a peer model requires conflict-resolution code and tests before it is trustworthy.

## Verification

- [ ] State can be recreated on a fresh machine using only artifacts whose location is documented in this ADR.
- [ ] A simulated primary-host failure ends in a documented recovery path.
