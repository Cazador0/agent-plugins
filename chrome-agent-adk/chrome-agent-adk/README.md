# Chrome Documentation Scraper Agent & ADK Package

A self-contained Agent Development Kit (ADK) and custom agent package (`chrome.agent.md`) designed to control Google Chrome via **Playwright MCP**, **Chrome DevTools MCP**, and **Claude-in-Chrome**, capture **100% of header and body text context** from documentation websites (starting with [Anthropic's Claude Code Documentation](https://code.claude.com/docs/en/overview)), store outputs in deterministic Markdown folder hierarchies, and log every session action to `adk/task-log.md`.

---

## Directory Structure

```text
chrome-agent-adk/
├── README.md
├── .github/
│   └── agents/
│       └── chrome.agent.md                     # Custom agent profile (GitHub Copilot / VS Code / cross-harness)
└── adk/
    ├── task-log.md                             # Append-only session & task audit trail
    ├── instructions/
    │   ├── scraping-protocol.instructions.md   # 100% header+body capture, tab expansion, clipboard & DOM fallback
    │   ├── chrome-tooling.instructions.md      # Tiered selection: llms.txt vs Playwright MCP vs Chrome DevTools MCP vs Claude-in-Chrome
    │   └── repo-and-fs.instructions.md         # Dynamic repository discovery, safe file/folder ops, Karpathy+Ponytail discipline
    ├── references/
    │   ├── claude-code-docs-map.md             # Verified Claude Code Docs map (/docs/llms.txt, Copy page, 8 top-level sections)
    │   ├── chrome-devtools-and-playwright.md   # Verified Chrome DevTools MCP v1.13.0 & Playwright MCP v0.0.86 reference
    │   ├── copilot-agent-spec.md               # Verified GitHub Copilot .agent.md frontmatter & best practices
    │   └── naming-and-folder-schema.md         # Deterministic slugging, directory layout, YAML frontmatter & _manifest.json
    ├── commands/
    │   ├── scrape-site.command.md              # /scrape-site — Full-site or section crawl + verification
    │   ├── scrape-page.command.md              # /scrape-page — Single-page header+body extraction
    │   ├── verify-coverage.command.md          # /verify-coverage — 100% coverage & SHA-256 integrity check
    │   └── repo-sync.command.md                # /repo-sync — Align output tree with host repository conventions
    ├── notes/
    │   ├── extraction-edge-cases.md            # Mintlify tabs, SPA hydration, Shadow DOM, Copy-page buttons, UTF-8 hygiene
    │   └── session-handoff-notes.md            # Checkpoint/resume protocol & local M4 Pro memory guardrails
    ├── scripts/
    │   ├── scrape_docs.py                      # Full-coverage Playwright/CDP + llms.txt + HTTP fallback scraper
    │   ├── normalize_markdown.py               # HTML/clipboard string -> clean Markdown + frontmatter + canonical path
    │   ├── verify_coverage.py                  # Automated completeness, non-empty header/body, and SHA-256 verifier
    │   ├── task_logger.py                      # Deterministic CLI for updating adk/task-log.md
    │   └── setup_chrome_adk.sh                 # Idempotent local setup for Playwright, MCP servers & Claude Agent SDK
    ├── agent-sdk/
    │   ├── chrome_agent_runner.py              # Python Claude Agent SDK runner (ClaudeSDKClient + @tool + PreToolUse hook)
    │   ├── mcp-servers.json                    # Ready-to-merge MCP config for Claude Code, Copilot, VS Code & OpenCode
    │   ├── pyproject.toml                      # Python 3.10+ dependencies (claude-agent-sdk, playwright, bs4, html2text)
    │   └── .env.example                        # Environment variable template
    └── skills/
        └── chrome-docs-scraper/
            └── SKILL.md                        # Portable Agent Skill for Claude Code / Codex / Copilot
```

---

## Quick Start

### 1. Install Dependencies & Browser Tooling

```bash
bash adk/scripts/setup_chrome_adk.sh
```

### 2. Configure MCP Servers (Optional for Interactive IDE/CLI Agents)

Copy `adk/agent-sdk/mcp-servers.json` into your client configuration (or run):

```bash
# Claude Code
claude mcp add playwright npx -- -y @playwright/mcp@latest --browser chrome
claude mcp add chrome-devtools npx -- -y chrome-devtools-mcp@latest --no-usage-statistics

# Chrome DevTools official skills plugin for Claude Code
# Inside Claude Code: /plugin marketplace add ChromeDevTools/chrome-devtools-mcp
#                     /plugin install chrome-devtools-mcp@chrome-devtools-plugins
```

### 3. Scrape Claude Code Documentation (100% Header + Body Coverage)

```bash
# Full crawl starting from Claude Code Docs overview + /docs/llms.txt index
python3 adk/scripts/scrape_docs.py \
  --start-url https://code.claude.com/docs/en/overview \
  --llms-txt https://code.claude.com/docs/llms.txt \
  --output-dir knowledge/scraped \
  --mode playwright \
  --log-file adk/task-log.md

# Verify 100% coverage and SHA-256 integrity
python3 adk/scripts/verify_coverage.py \
  --manifest knowledge/scraped/code-claude-com/_manifest.json
```

### 4. Run Headlessly with the Claude Agent SDK

```bash
cp adk/agent-sdk/.env.example .env
# Set ANTHROPIC_API_KEY in .env
python3 adk/agent-sdk/chrome_agent_runner.py \
  --prompt "Scrape https://code.claude.com/docs/en/overview and its Getting Started section into knowledge/scraped and verify 100% coverage."
```

---

## References

- [Overview - Claude Code Docs](https://code.claude.com/docs/en/overview)
- [Best practices for using GitHub Copilot](https://docs.github.com/en/copilot/get-started/best-practices)
- [Custom agents configuration - GitHub Docs](https://docs.github.com/en/copilot/reference/custom-agents-configuration)
- [ChromeDevTools/chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp)
- [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp)
- [anthropics/claude-agent-sdk-python](https://github.com/anthropics/claude-agent-sdk-python)
