# Host integration

Use one protected controller for one adopted Git worktree. Configure each worker with only its assigned session token. Do not expose the operator key or policy/state directory to a coding sandbox. The CLI and MCP tools are implemented; native Deep Agents/OpenHands/SCM deployment is not included.

1. Run operator bootstrap/configuration and add the managed `AGENTS.md` block with `integrate`.
2. Add the stdio MCP command in `mcp-servers.json` to the actual host. For Zed use the `context_servers` shape in `zed-settings.json`; merge it rather than replacing unrelated settings. These example JSON files are syntactically valid but use paths that must be replaced.
3. Supply `WORKCTL_TOKEN` through the host's protected environment for the current role. Do not commit tokens. A generic inherited environment is shown; every host has its own secret-injection mechanism.
4. Read the `plan_story`, `implementation_handoff` or `independent_review` MCP prompt and the canonical template. Call tools through the host's permission system.
5. Make the completion audit a required trusted transition in the existing factory/SCM ledger. No merge/deploy adapter is exposed by this kit.

| Existing runtime | Integration boundary |
|---|---|
| Lead / Deep Agents / LangGraph | Consume typed MCP tools; durable factory orchestration remains in the configured runtime |
| Implementation / OpenHands | Isolated worker receives implementer token and permitted repository mount; controller remains host-side |
| Independent Review | New token and session; fixed clean candidate; separate test execution; no implementation token |
| Optional Zed client | Configure local MCP context server; global/Terminal Thread settings remain separate |
| Optional Codex/OpenCode workers | Use the host's configured MCP interface or guarded launcher; this kit does not edit managed personal skills |

The MCP implementation is synchronous JSON-RPC over newline-delimited stdio. It supports tools, resources, prompts, ping and initialization for protocol 2025-06-18 and the compatible older subset 2024-11-05. A newer client is offered the supported 2025-06-18 version and must accept that negotiation. No full-protocol or GUI-host certification is claimed.

Paths are controller-host paths. An isolated worker can use the service through the host adapter without mounting the controller state. This reference uses one selected worktree; multi-worktree/distributed governance needs an explicit adapter and shared immutable artifact/ledger design.
