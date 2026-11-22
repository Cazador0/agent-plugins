# Reference: GitHub Copilot Custom Agents & Best Practices

Grounded in [Custom agents configuration](https://docs.github.com/en/copilot/reference/custom-agents-configuration) and [Best practices for using GitHub Copilot](https://docs.github.com/en/copilot/get-started/best-practices).

## 1. Custom Agent File Location & Format

- **Repository path**: `.github/agents/<agent-name>.agent.md` (e.g., `.github/agents/chrome.agent.md`).
- **Prompt body ceiling**: Maximum **30,000 characters** below the YAML frontmatter.
- **Precedence**: Repository-level agents override organization-level agents, which override enterprise-level agents. Versioning tracks the Git commit SHA of the `.agent.md` file.

## 2. Official YAML Frontmatter Properties

| Property | Type | Required | Purpose |
|---|---|---|---|
| `name` | string | No | Display name for the custom agent |
| `description` | string | **Yes** | Purpose and capabilities used for selection and routing |
| `target` | string | No | `vscode` or `github-copilot` (omit to support both) |
| `tools` | list / string | No | Tool allowlist (`read`, `edit`, `search`, `execute`, `web`, `agent`, `todo`, `playwright/*`, `chrome-devtools/*`); omit or `["*"]` for all |
| `model` | string | No | Override default model |
| `disable-model-invocation` | boolean | No | When `true`, requires manual user selection (replaces retired `infer`) |
| `user-invocable` | boolean | No | Defaults to `true`; `false` restricts to programmatic invocation |
| `mcp-servers` | object | No | Additional MCP servers (`type: local`, `command`, `args`, `tools`, `env`) for Copilot cloud agent |
| `metadata` | object | No | String key-value annotations |

## 3. Applied Copilot Best Practices

From [Best practices for using GitHub Copilot](https://docs.github.com/en/copilot/get-started/best-practices):
1. **Decompose complex workflows**: Split discovery, extraction, normalization, and verification into discrete verifiable stages.
2. **Be explicit with schemas and I/O examples**: Enforce exact folder paths, YAML frontmatter keys, and `_manifest.json` structure.
3. **Always validate agent output with automated tooling**: Run `adk/scripts/verify_coverage.py` and `adk/scripts/task_logger.py` after every scrape batch instead of trusting LLM self-reports.
4. **Manage context tightly**: Keep instructions modular under `adk/instructions/` and `adk/references/` so only relevant files are loaded per task.
