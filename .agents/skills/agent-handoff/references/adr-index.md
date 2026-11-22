# ADR Index and Blocking State

Read this before implementing anything that touches governance, execution, or host state.
The canonical index is `docs/decisions/README.md`; this file adds the practical "what
does this block" view for agents.

| ADR | File | Status | What it decides | What it blocks while Proposed |
|---|---|---|---|---|
| 001 | `docs/decisions/001-zed-ollama-agent-integration.md` | Accepted | Zed Agent registry and inference are pinned exclusively to Ollama; third-party ACP servers purged. | Nothing — it is settled. Do not reintroduce external ACP servers. |
| 002 | `docs/decisions/002-authority-and-source-of-truth.md` | Proposed | Precedence when user chat, ADRs, `AGENTS.md`, plugin docs, and code comments disagree. | Do not make product/requirement/outcome decisions without explicit user approval. |
| 003 | `docs/decisions/003-execution-ownership-and-lifecycle.md` | Proposed | Which runtime owns durable execution and retry/cancel/resume semantics. | Do not commit a durable action runtime or implement retry/cancel/resume until Accepted. |
| 004 | `docs/decisions/004-host-ownership-and-state-topology.md` | Proposed | Which host owns writable state and how recovery works. | Do not commit cross-host sync/backup logic or hard-code host-specific state paths. |

## Alternatives currently on the table

### ADR-002 — Authority

1. User message + decision log wins.
2. Root `AGENTS.md` constitution wins; conversation amends only via ADR.
3. Layered precedence: conversation > Accepted ADRs > root `AGENTS.md` > plugin-local
   instructions > code comments/handoffs.

### ADR-003 — Execution

1. OCaml owns durable execution; Python/Rust/TS are task handlers.
2. Python owns orchestration; OCaml only for type-heavy compute.
3. Event-sourced, host-neutral model; any process that can append may drive lifecycle.

### ADR-004 — Host topology

1. Single primary host; laptop is read/cache client.
2. Merge-tolerant peer topology with deterministic conflict resolution.
3. Portable external source of truth (removable drive / NAS).

## The proposal that recommends a combination

`docs/proposals/2026-11-22-agentic-architecture-review.md` recommends:

- ADR-002 → alternative 3 (layered precedence)
- ADR-003 → alternative 1 (OCaml core + append-only event log)
- ADR-004 → alternative 1 (single primary host)

This is a **recommendation only**. It has not been approved. Treat every alternative as
open until the user explicitly accepts one and the ADR status changes to `Accepted`.

## How to accept an ADR (only with explicit user approval)

1. Quote the user's approval in your session log entry.
2. Edit the ADR: set `Status: Accepted`, replace the "To be decided" section with the
   chosen alternative and its wording, and add a one-line `**Approved by:**` note with
   the date and the user's exact words.
3. Update the row in `docs/decisions/README.md`.
4. Update this file (`references/adr-index.md`) in the same commit.
5. Run `make check` and `make verify`, commit on a feature branch, open a PR.
