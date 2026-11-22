# CTO Architectural Principles & Decisions Index

- **Principle 1**: Privacy & Local-First Sovereignty: Default inference must be capable of offline or privately hosted routing.
- **Principle 2**: Unified Model Routing: Standardize on Ollama as the single unified engine for local inference and proxying cloud model endpoints.
- **Principle 3**: Lean Agent Surface: Eliminate redundant agent daemons in the editor to minimize resource contention and enforce consistent inference behavior.

## Active Features
- `zed-ollama-agent`: Dedicated Zed Ollama agent harness configuration and local/cloud model provisioning.
