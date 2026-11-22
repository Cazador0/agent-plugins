# Decision records (ADRs)

Append-only log of irreversible or high-stakes decisions affecting this repository.
The root [`AGENTS.md`](../../AGENTS.md) defines when an ADR is required.

## Convention

- Filename: `NNN-kebab-case-slug.md`, numbered in sequence (do not reuse or reorder).
- Header fields: **Status**, **Date**, and optionally **Feature** / **Supersedes**.
- Status values: `Proposed` → `Accepted` → `Superseded` or `Deprecated`.
- Body sections: **Context**, **Decision**, **Consequences** (positive and negative /
  trade-offs). Add a **Verification** section describing hard gates when applicable.
- **Never edit an Accepted ADR.** To reverse one, add a new ADR with
  `Supersedes: ADR-NNN` and link it from the superseded record.

## Records

| ADR                                             | Date       | Status   | Decision                                                                                      |
| ----------------------------------------------- | ---------- | -------- | --------------------------------------------------------------------------------------------- |
| [001](001-zed-ollama-agent-integration.md)      | 2026-11-22 | Accepted | Exclusively pin Zed Agent registry and inference to Ollama; purge external ACP agent servers. |
| [002](002-authority-and-source-of-truth.md)     | 2026-11-22 | Proposed | Establish authority and source-of-truth precedence for conflicting requirements.              |
| [003](003-execution-ownership-and-lifecycle.md) | 2026-11-22 | Proposed | Assign durable execution ownership and action lifecycle semantics.                            |
| [004](004-host-ownership-and-state-topology.md) | 2026-11-22 | Proposed | Define host ownership and writable-state topology across laptop and desktop.                  |

## Note on ADR-001

ADR-001 predates this convention. It was recovered from git history (commit `594b2a8`)
where it lived under `.10x/adrs/` alongside a spec, a verification review, a status
file, and a handoff — the machine-scratch output of a 12-role council run. Those
artifacts were intentionally removed from `main`; only the durable decision is kept
here, with a provenance note. The broader architecture reference is
[`docs/future_technology_stack_profile.md`](../future_technology_stack_profile.md).
