# Reference: Chrome DevTools MCP, Playwright MCP & Claude-in-Chrome

## 1. Chrome DevTools MCP (`ChromeDevTools/chrome-devtools-mcp`)

Source: [ChromeDevTools/chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp) (v1.13.0, Apache-2.0; supports Google Chrome and Chrome for Testing).

- **Standard MCP Config**:
  ```json
  {
    "mcpServers": {
      "chrome-devtools": {
        "command": "npx",
        "args": ["-y", "chrome-devtools-mcp@latest", "--no-usage-statistics"]
      }
    }
  }
  ```
- **Key Flags**: `--headless`, `--isolated`, `--slim` (reduced tool surface), `--no-usage-statistics`, `--no-performance-crux`, `--executablePath`, `--browserUrl` / WebSocket attach to an already-running Chrome instance.
- **Standalone CLI** (zero MCP schema overhead):
  ```bash
  npm i chrome-devtools-mcp@latest -g
  chrome-devtools navigate_page 1 --url "https://code.claude.com/docs/en/overview"
  chrome-devtools take_screenshot 1 --filePath overview.png
  chrome-devtools stop
  ```
- **Official Bundled Skills**: `chrome-devtools`, `chrome-devtools-cli`, `a11y-debugging`, `cookie-debugging`, `debug-optimize-lcp`, `memory-leak-debugging`, `troubleshooting`.
  - Claude Code plugin: `/plugin marketplace add ChromeDevTools/chrome-devtools-mcp` then `/plugin install chrome-devtools-mcp@chrome-devtools-plugins`.
  - Copilot / VS Code: `Chat: Install Plugin From Source` -> `ChromeDevTools/chrome-devtools-mcp`.
  - Gemini CLI: `gemini extensions install --auto-update https://github.com/ChromeDevTools/chrome-devtools-mcp`.

## 2. Playwright MCP (`microsoft/playwright-mcp`)

Source: [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp) (v0.0.86, Apache-2.0; Node.js 20+).

- **Core Advantage**: Operates on Playwright's structured **accessibility tree** rather than pixel screenshots—fast, deterministic, and LLM-friendly without vision models.
- **Standard MCP Config**:
  ```json
  {
    "mcpServers": {
      "playwright": {
        "command": "npx",
        "args": [
          "-y",
          "@playwright/mcp@latest",
          "--browser", "chrome",
          "--caps", "vision,pdf,devtools",
          "--grant-permissions", "clipboard-read,clipboard-write"
        ]
      }
    }
  }
  ```
- **High-Value Scraping Flags**:
  - `--browser chrome`: Target Google Chrome channel.
  - `--cdp-endpoint <url>` or `--extension`: Attach to a running Chrome session.
  - `--grant-permissions clipboard-read,clipboard-write`: Enables reading `Copy page` clipboard outputs directly.
  - `--isolated`: Ephemeral in-memory browser profile (clean scrapes).
  - `--headless`: Background automation.
  - `--redact-url-params access_token,code`: Prevents secrets in URLs from leaking into tool output.
  - `--timeout-navigation 60000` / `--timeout-action 5000` / `--timeout-settle 500`.

## 3. Claude Code Chrome Extension (`claude-in-chrome`)

Source: [Use Claude Code with Chrome](https://code.claude.com/docs/en/chrome).

- Connect on demand via `claude --chrome` (CLI) or `@browser` (VS Code), or toggle globally via `/chrome` -> `Enabled by default`.
- Inspect exposed browser tools via `/mcp` -> `claude-in-chrome` -> `View tools`.
- Keep disabled by default during non-browser coding tasks to avoid unnecessary context token consumption.
