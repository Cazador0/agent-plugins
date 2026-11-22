# Reference: Anthropic Claude Code Documentation Map

Verified against [Overview - Claude Code Docs](https://code.claude.com/docs/en/overview) and [Use Claude Code with Chrome](https://code.claude.com/docs/en/chrome).

## 1. Machine-Readable Index & Lossless Copy Controls

- **Documentation Index**: `https://code.claude.com/docs/llms.txt` — explicitly advertised at the top of [Claude Code Docs](https://code.claude.com/docs/en/overview) ("Fetch the complete documentation index at: `/docs/llms.txt`").
- **HTTP Link Header**: Pages also advertise `rel="llms-txt"` and `llms-full.txt` via HTTP `Link` headers ([Flux llms.txt analysis](https://flux.umin.ai/blog/llms-txt)).
- **Parser Caution**: Claude Code's `llms.txt` nests `H3`–`H5` headings and includes blockquote notes inside link sections; parse with a forgiving Markdown link regex (`r"\[([^\]]+)\]\((https?://[^)]+|/[^)]+)\)"`) rather than a strict `llms.txt` v1 grammar parser ([Flux llms.txt analysis](https://flux.umin.ai/blog/llms-txt)).
- **Copy Page Button**: Every doc page renders a `Copy page` action near the top heading that places raw Markdown onto the clipboard. Pair this with live DOM header/tab checks to ensure multi-tab content is preserved.

## 2. Verified Top-Level Navigation Taxonomy

From [Overview - Claude Code Docs](https://code.claude.com/docs/en/overview):

| Top-Level Section | Verified Sub-Groups / Sample Pages | Target Folder Slug |
|---|---|---|
| **Getting started** | Overview, Quickstart, Changelog; Core concepts (How Claude Code works, Extend Claude Code, Explore the `.claude` directory, Explore the context window, Prompt caching); Use Claude Code (Store instructions and memories, Manage sessions, Common workflows, Prompt library, Best practices); Platforms and integrations (Overview, Remote Control, Claude Code in the cloud, Projects, Desktop, Mobile, Chrome extension, Computer use, VS Code, JetBrains IDEs, Slack, Claude Tag); Code review and pull requests (Code Review, Review code locally, Ultrareview, Security scans, Run Claude in your own CI, GitHub Enterprise Server) | `getting-started/` |
| **Build with Claude Code** | Skills, MCP, hooks, subagents, headless CLI automation | `build-with-claude-code/` |
| **Plugins** | Plugin architecture, marketplaces, install/update workflows | `plugins/` |
| **Administration** | Enterprise deployment, security, analytics, policies | `administration/` |
| **Configuration** | Settings, environment variables, permissions, model configs | `configuration/` |
| **Reference** | CLI reference, slash commands, tools, keybindings | `reference/` |
| **Agent SDK** | Python & TypeScript [Claude Agent SDK](https://github.com/anthropics/claude-agent-sdk-python) guides and API references | `agent-sdk/` |
| **Resources** | Troubleshooting, tutorials, release notes | `resources/` |

## 3. Page DOM & Interactive Tab Patterns

- **Tabbed Code / Platform Views**: Pages such as `overview` embed multi-tab blocks (e.g., `Terminal` / `VS Code` / `Desktop app` / `Web` / `JetBrains`, and nested `Native Install (Recommended)` / `Homebrew` / `WinGet`). Always click every `[role="tab"]` before DOM capture so inactive panels are not missed.
- **Header Elements**: Eyebrow category label (e.g., `Getting started`), primary `<h1>`, `On this page` right-rail TOC (`Back to top` + section anchor links), and `<meta name="description">`.
- **Chrome Integration Surface**: [Use Claude Code with Chrome](https://code.claude.com/docs/en/chrome) documents `/chrome` (CLI/VS Code), `--chrome` flag, `@browser` trigger, and `/mcp` -> `claude-in-chrome` tool inspection.
