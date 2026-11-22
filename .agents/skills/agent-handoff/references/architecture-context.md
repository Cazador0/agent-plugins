# Architecture Context (Condensed)

Full reference: `docs/future_technology_stack_profile.md`. Read the full file before
proposing any change to inference, retrieval, or language choices. This page is only an
orientation map.

## System layers

| Layer | Technology | Where it runs |
|---|---|---|
| Editor / agent harness | Zed + `zed-agent` over ACP (JSON-RPC stdio) | Laptop and desktop |
| Inference | Ollama daemon at `http://localhost:11434` | Both hosts |
| Local models | `qwen3.5:9b`, `gemma4:12b`, `d1:3b`, `nimble-v3:9b` | Local weights, Metal GPU |
| Cloud proxy models | `glm-5.3-flash:cloud`, `deepseek-v4.1-flash:cloud`, `kimi-k3.1-pro:cloud`, `hy4:cloud`, `kimi-k2.7-code:cloud`, `gpt-oss:120b:cloud` | Streamed through Ollama |
| Default agent model | `glm-5.3-flash:cloud` (thinking enabled) | Per ADR-001 |
| Inline assistant model | `deepseek-v4.1-flash:cloud` (thinking enabled) | Per ADR-001 |
| Optional gateway | LiteLLM on `:4000` for fallback routing | Not required for the pilot |
| Retrieval | Vector DB (Qdrant or Chroma) + custom Python exact-vector store + knowledge graph | Primary host only |
| Knowledge base | Obsidian vault (local markdown) | Canonical on primary host, read/cache on laptop |
| Version control | Git + Gitea (local), GitHub remote for this repo | Both hosts |
| Durable execution | OCaml core (proposed, ADR-003) + Python/Rust/TS task handlers | Primary host |
| Fine-tuning (future) | Unsloth → GGUF export → Ollama | Out of scope for the pilot |

## Hard constraints from the environment

- Laptop working memory budget: **18 GB**. Do not run duplicate state services there.
- `agent-plugins` holds third-party, untrusted plugin code. Read it; do not execute
  plugin scripts, hooks, or MCP servers with live credentials.
- External integrations, Railway hosting, and Ollama Cloud expansion stay in the backlog
  until the internal topology is proven.

## Measured vs unmeasured (do not overstate)

Already verified in earlier work:

- OCaml comments link to requirements bidirectionally.
- Python symbol-level extraction works.
- OCaml, Rust, TypeScript have file-level structure and annotations.
- The custom vector store passed ranking, repository isolation, and rollback tests and
  accepts supplied embeddings.

**Not measured:** end-to-end inference, multi-host recovery, large-repository
performance. Do not claim these work. If a task depends on one of them, say it is
unverified and propose a measurement step first.

## The proposed vertical slice (not yet approved)

`docs/proposals/2026-11-22-agentic-architecture-review.md` defines the first slice:

> A durable, OCaml-owned action runtime that can authorize, start, checkpoint, cancel,
> retry, and resume a repository-indexing task, with state stored on a single primary
> host.

Implementation instructions live in
`docs/handoffs/2026-11-22-agentic-architecture-handoff.md`.
