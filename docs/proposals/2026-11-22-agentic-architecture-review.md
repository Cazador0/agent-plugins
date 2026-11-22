# Agentic Architecture Review — Two-Pass Consolidated Proposal

**Date:** 2026-11-22
**Author:** Agent Session
**Status:** Proposal for User Review
**Related ADRs:** [ADR-002](../decisions/002-authority-and-source-of-truth.md), [ADR-003](../decisions/003-execution-ownership-and-lifecycle.md), [ADR-004](../decisions/004-host-ownership-and-state-topology.md) (all remain **Proposed**)

---

## 1. Executive Summary

This proposal is a second-pass architectural review of the Agentic Tech Stack pilot. The first pass framed three open decisions as Proposed ADRs. This second pass re-examines them against the [future technology stack profile](../future_technology_stack_profile.md), the `agent-plugins` governance model, and agent-framework best practices.

**Recommended consolidated direction:** Adopt a **layered authority model**, an **OCaml-owned durable execution core** backed by a small event log, and a **single-primary host topology** for the pilot. These choices minimize runtime coupling, respect the 18 GB laptop memory budget, and keep the system recoverable without premature distributed-state complexity.

The proposal is intentionally **non-binding**. It does not modify the status of any ADR. It supplies the context, design, component inventory, and handoff instructions needed for a future coding session to implement the chosen direction once the user approves the underlying ADRs.

---

## 2. Architectural Decision

### 2.1 Decision Statement

For the Agentic Tech Stack pilot, adopt the following architecture:

1. **Authority:** Use a **layered precedence** model — user conversation > Accepted ADRs > root `AGENTS.md` > plugin-local instructions > code comments/handoff docs.
2. **Execution:** Let **OCaml own durable execution** through a deterministic state machine, with a small, append-only event log as the durable checkpoint substrate. Python/Rust/TS implement task handlers.
3. **Host Topology:** Designate **one primary host** (desktop) for all writable state. The laptop operates as a read/cache client with explicit, bounded sync.

### 2.2 Rationale

| Dimension               | Why this choice                                                                                                                                                              |
| ----------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Agent correctness**   | Layered authority prevents silent requirement drift. ADRs remain the only durable record of product decisions.                                                               |
| **Performance**         | OCaml's state-machine modeling avoids the GC pauses and runtime overhead of a Python orchestrator on long-running actions. Event log is small and sequential-write friendly. |
| **Memory budget**       | Single-primary host keeps the laptop from running duplicate state services. Vector store and knowledge graph live on the primary host.                                       |
| **Context clarity**     | One durable owner for execution and one primary host for state remove ambiguity about where to look for ground truth.                                                        |
| **Recoverability**      | A single primary host plus an append-only event log yields a clear recovery point: replay events against a known baseline.                                                   |
| **Implementation cost** | No distributed consensus, no cross-host conflict resolution, no additional orchestrator (e.g., Temporal, n8n queue mode) until profiling justifies it.                       |

### 2.3 Alternatives Considered and Rejected

| ADR     | Alternative                           | Why rejected for the pilot                                                                                                                              |
| ------- | ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| ADR-002 | **User message + ADR wins only**      | Ignores the root `AGENTS.md` constitution, which is already authoritative for repository invariants.                                                    |
| ADR-002 | **AGENTS.md constitution wins only**  | Does not capture live user intent expressed in conversation; requires too much ceremony for small clarifications.                                       |
| ADR-003 | **Python owns orchestration**         | Python is appropriate for task handlers and retrieval, but a long-running orchestrator in Python adds GC and deployment complexity on the 18 GB host.   |
| ADR-003 | **Event-sourced host-neutral model**  | Elegant, but overkill for the pilot. Without a clear single writer, it becomes difficult to enforce invariants and reason about failure modes.          |
| ADR-004 | **Merge-tolerant peer topology**      | Requires conflict-resolution code, vector-store namespacing, and extensive testing before it is trustworthy. Defer until the retrieval layer is proven. |
| ADR-004 | **Portable external source of truth** | Adds a hardware dependency (removable drive/NAS) and a single point of failure. Useful later, not needed for the pilot.                                 |

---

## 3. Architectural Design

### 3.1 High-Level Diagram

```mermaid
flowchart TD
    subgraph Primary_Host ["Primary Host (Desktop)"]
        OCaml_Core["OCaml Durable Execution Core"]
        Event_Log[("Append-Only Event Log")]
        State_Dir[("Writable State Dir\n(repos, vector store, KG)")]
        Ollama_Primary["Ollama Daemon :11434"]
    end

    subgraph Laptop_Client ["Laptop Client (M4 Pro, 18 GB)"]
        Zed_Laptop["Zed Editor + Agent"]
        Ollama_Laptop["Ollama Daemon :11434"]
        Read_Cache["Read/Cache Layer\n(explicit sync)"]
    end

    subgraph Shared_Infrastructure ["Shared / Optional"]
        Gitea["Gitea (Local Git Server)"]
        LiteLLM["LiteLLM Gateway :4000\n(optional fallback)"]
    end

    Zed_Laptop -->|ACP / JSON-RPC| OCaml_Core
    Zed_Laptop -->|inference| Ollama_Laptop
    OCaml_Core -->|writes| Event_Log
    OCaml_Core -->|materializes| State_Dir
    OCaml_Core -->|inference| Ollama_Primary
    Read_Cache -.->|pull sync| State_Dir
    Read_Cache -.->|pull sync| Gitea
    Gitea -.->|git remote| Primary_Host
```

### 3.2 Data Flow

1. **User intent** arrives in Zed on the laptop (or primary host).
2. **Agent runtime** on the primary host reads the current authority context (conversation, Accepted ADRs, `AGENTS.md`).
3. **OCaml core** validates the action against the execution graph and authorization policy.
4. **Event log** records the action start, checkpoints, and completion/failure.
5. **State directory** is updated by task handlers (Python/Rust/TS) only through the OCaml core.
6. **Laptop** pulls read-only state and Git updates on demand; it does not write to the primary state directory.

### 3.3 Failure Model

- **Action failure:** OCaml core records a failure event; retry is explicit and idempotent where possible.
- **Host failure:** Reinstall on a fresh host, restore the state directory from the last backup, replay the event log to recover in-flight actions.
- **Network partition:** Laptop continues read-only work; writes queue locally only as Git commits in a user-managed branch, not as direct state mutations.

---

## 4. All Technical Components

### 4.1 Components for ADR-002 (Authority)

| Component                     | Purpose                                                                 | Technology                               |
| ----------------------------- | ----------------------------------------------------------------------- | ---------------------------------------- |
| **Decision log**              | Append-only record of Accepted/Proposed ADRs.                           | Markdown in `docs/decisions/`            |
| **Authority resolver**        | Given a requirement, returns the highest-precedence source.             | Python or OCaml library                  |
| **ADR linter**                | Ensures ADR filenames, status fields, and index entries are consistent. | Python script + `make check` integration |
| **Conversation capture hook** | Extracts explicit user approvals from chat and proposes ADR updates.    | Zed agent skill / MCP plugin             |

### 4.2 Components for ADR-003 (Execution)

| Component                | Purpose                                                   | Technology                          |
| ------------------------ | --------------------------------------------------------- | ----------------------------------- |
| **OCaml execution core** | Owns action graph, authorization, retry, cancel, resume.  | OCaml + `dune`                      |
| **Event log writer**     | Appends JSONL events with sequence numbers and checksums. | OCaml                               |
| **Task handler SDK**     | Language-agnostic contract for Python/Rust/TS handlers.   | JSON-RPC over stdio or local socket |
| **Checkpoint store**     | Periodic snapshots to accelerate replay.                  | OCaml + SQLite or flat files        |
| **CLI control plane**    | `agentctl start/cancel/retry/resume/status`.              | OCaml or Python wrapper             |

### 4.3 Components for ADR-004 (Host Topology)

| Component                   | Purpose                                                     | Technology                        |
| --------------------------- | ----------------------------------------------------------- | --------------------------------- |
| **Primary state directory** | Single writable location for repos, vector store, KG.       | Filesystem path documented in ADR |
| **Sync agent**              | Pulls read-only snapshots to the laptop.                    | Python/Rust script over SSH/rsync |
| **Backup script**           | Creates versioned snapshots of state directory + event log. | Shell/Python + `rsync`/`restic`   |
| **Recovery runbook**        | Documents restore-and-replay procedure.                     | Markdown in `docs/runbooks/`      |

### 4.4 Shared Infrastructure (from stack profile)

| Component           | Role                                                                    |
| ------------------- | ----------------------------------------------------------------------- |
| **Ollama**          | Local and cloud LLM inference (`:11434`).                               |
| **Zed + zed-agent** | Editor and ACP harness; exclusive inference through Ollama.             |
| **LiteLLM**         | Optional gateway/fallback router; not required for the pilot.           |
| **Gitea**           | Local Git remote for versioned source and documentation.                |
| **Vector DB**       | Qdrant or Chroma for semantic retrieval; run on primary host.           |
| **Obsidian**        | Local knowledge vault; read/cache on laptop, canonical on primary host. |

---

## 5. Final Report and Optimized List

### 5.1 Metrics Improved by This Proposal

| Metric                        | Before                                      | After                                         | How                      |
| ----------------------------- | ------------------------------------------- | --------------------------------------------- | ------------------------ |
| **Decision ambiguity**        | High — multiple sources, no precedence.     | Low — explicit layered authority.             | ADR-002 alternative 3.   |
| **Runtime coupling**          | Unclear — Python/OCaml ownership undefined. | Low — OCaml core, language-agnostic handlers. | ADR-003 alternative 1.   |
| **Memory pressure on laptop** | Risk of duplicate state services.           | Bounded — read/cache client only.             | ADR-004 alternative 1.   |
| **Recovery time objective**   | Undefined.                                  | Documented and testable.                      | Backup + replay runbook. |
| **Implementation scope**      | Three independent decisions.                | One coherent architecture.                    | Consolidated proposal.   |

### 5.2 Optimized Action List

Ordered by impact and dependency:

1. **User approves ADR-002, ADR-003, ADR-004** (select alternatives or amend wording).
2. **Document the primary state directory path** in ADR-004 and create a backup runbook.
3. **Scaffold the OCaml execution core** with a minimal state machine and event log.
4. **Implement a single task handler** (e.g., repository indexing) in Python via JSON-RPC.
5. **Add `agentctl` CLI** for start/cancel/retry/resume/status.
6. **Wire Zed agent** to call the OCaml core for durable actions.
7. **Add failure-injection tests** proving cancel/retry/resume.
8. **Integrate vector DB** on the primary host and expose a read-only query API to the laptop.
9. **Measure memory and latency** against the 18 GB laptop budget and desktop targets.

### 5.3 What Is Explicitly Out of Scope

- Distributed consensus or multi-writer state.
- n8n queue mode, Redis, or external orchestrators.
- Railway hosting or Ollama Cloud beyond what is already configured.
- New runtimes or external integrations without user sign-off.

---

## 6. Handoff Prompt for Future Coding Session

A standalone handoff prompt is provided at:

**[`docs/handoffs/2026-11-22-agentic-architecture-handoff.md`](../handoffs/2026-11-22-agentic-architecture-handoff.md)**

It contains:

- Repository state summary with exact branches, commits, and expected command output.
- A 15-file required-reading list with exact paths and reading order.
- Verbatim pre-implementation questions that block coding until the user answers.
- A phased implementation plan where every step names its files and its verification command.
- Verification gates, definition of done, and explicit stop conditions.

A reusable, project-local skill operationalizes the handoff process itself:

**[`.agents/skills/agent-handoff/SKILL.md`](../../.agents/skills/agent-handoff/SKILL.md)**

It provides resume/handoff workflows, ADR and proposal templates, a repository map, an
ADR blocking index, an append-only cross-session memory log, a junior-agent checklist,
a common-failures list, copy-paste command blocks, and helper scripts
(`new-handoff.sh`, `new-adr.sh`, `verify-session.sh`). Future sessions should load this
skill first rather than reconstructing process from chat history.

---

## 7. Review Checklist for the User

Before approving this proposal or the underlying ADRs, confirm:

- [ ] The layered authority model matches how you want agents to interpret your instructions.
- [ ] OCaml as the durable execution owner is acceptable given the ecosystem maturity trade-off.
- [ ] A single primary host fits your laptop/desktop workflow.
- [ ] The component inventory covers everything needed for the first implementation slice.
- [ ] The handoff prompt is sufficient for a future agent to resume without re-asking settled questions.
