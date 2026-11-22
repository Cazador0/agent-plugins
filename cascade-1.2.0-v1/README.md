# cascade

[![Claude Code Plugin](https://img.shields.io/badge/Claude_Code-plugin-6C47FF)](https://github.com/tkachev-ai/cascade) [![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE) [![Release](https://img.shields.io/badge/release-v1.2.0-blue)](https://github.com/tkachev-ai/cascade/releases)

A hybrid task router that cuts LLM cost by sending each task to the **cheapest model that can handle it** — and escalating to a premium model only when the task actually needs it.

Instead of sending everything to one expensive frontier model, `cascade` classifies each task by **functional type** (general / reasoning / coding / vision / RAG / long-context / agentic / edge / domain), **complexity** (Tier 1–5), privacy, speed and free memory — then routes it to the right local model, with a verification cascade and honest escalation to a frontier model on failure.

## How it works

```mermaid
flowchart TD
    T[Incoming task] --> C{Classify<br/>type · Tier 1-5 · privacy · speed · memory}
    C --> R[Route to cheapest capable model]
    R --> L[Local model answers]
    L --> V{Verification cascade<br/>draft → check → confidence}
    V -->|pass| OUT([Answer])
    V -->|low confidence / fail| ESC[Escalate to premium model]
    ESC --> OUT
```

## What's inside

- **`cascade` skill** — the routing policy: 9 functional task types, Tier 1–5 complexity scoring, a hot-load model pool with lifecycle memory management, a verification cascade (draft → logical check → final), and explicit escalation rules.
- **`lifecycle.md`** — model loading/unloading parameters and an LRU memory policy so a local box doesn't thrash.

## Why

Sending every task to a frontier model is expensive and usually overkill. Most tasks are handled well by a smaller local model; only the hard ones need the premium tier. `cascade` decides which is which — automatically — with verification so quality doesn't drop and a strict "escalate on low confidence" rule so nothing critical slips through.

Principles: zero hallucination tolerance, double verification for critical tasks, schema validation, confidence scoring, escalate to the premium tier on FAIL.

## License

MIT
