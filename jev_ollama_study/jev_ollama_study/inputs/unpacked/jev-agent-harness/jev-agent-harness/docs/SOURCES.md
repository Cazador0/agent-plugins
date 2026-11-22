# Sources and implementation provenance

Consulted October 28, 2026. Provider and host features can change; pin and validate the actual installation. The implementation is original code based on these interface contracts, not copied research scaffolding.

| Source | Used for | Verification limit |
|---|---|---|
| [TypeSafe OpenAPI 0.2.0](https://api.typesafe.ai/openapi.json) and [API reference](https://api.typesafe.ai/redoc) | `/v1/models`, `/v1/systemone`, Bearer authentication, named typed Noul questions and response fields | Official schema inspected; no account/model-access test |
| [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs) | Local `/api/chat` JSON-schema `format`; client-side validation | Structured shape is not semantic correctness; no live Qwen/Bonsai run |
| [Ollama chat API](https://docs.ollama.com/api/chat) | Request options, non-streaming responses, model identity, completion and token accounting | Runner-specific behavior needs live validation |
| [MCP 2025-06-18 transports](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports) | UTF-8 JSON-RPC, newline-delimited stdio, stdout reserved for protocol | Implemented synchronous subset, not full conformance certification |
| [MCP 2025-06-18 tools](https://modelcontextprotocol.io/specification/2025-06-18/server/tools) | Tool discovery, typed inputs and error results | Tested through synthetic client/subprocess |
| [Zed MCP](https://zed.dev/docs/ai/mcp) | `context_servers` command/args/env example and optional host connection | Example only; no GUI installation |
| [GitHub Spec Kit specification template](https://github.com/github/spec-kit/blob/main/templates/spec-template.md) | Story scenarios, Given/When/Then cases and measurable outcomes | Exactly four confirmed outcomes and Q4/Q16 provenance are this user's additional requirements |

User-supplied project context also informed the design: `skills-research-to-spec.md` (typed Jev decisions, narrow routing, evidence and handoffs), `Zed_Agent_Ollama_Repository_Intelligence_Research(2).md` (durable source-backed work), and the later accepted factory governance recorded by Harness² Context Steward. The later accepted governance supersedes the older native-Zed-only proposal within this project's scope.

The prior report “Jev as the Decision and Governance Plane for Three Zed Agent Engineering Containers” was read for the typed-decision/control-plane distinction, fixed gate tools and independent review requirements. It is research intent, not proof of installed services. No Q4/Q16 definitions or installed breakdown skills were located. Their absence remains explicit in the templates and adoption guide.

`SOURCE-PROVENANCE.json` records the hashes of the three available uploaded source files. It records supplied bytes; it does not imply every line of those research reports was reviewed for this change. Review concentrated on story contracts, governance, typed decisions and handoffs. No old embedded research citation tokens were reused as current web evidence.
