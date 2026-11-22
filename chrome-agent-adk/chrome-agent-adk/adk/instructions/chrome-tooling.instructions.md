---
applyTo: "**/*"
description: "Decision matrix for choosing between llms.txt, Playwright MCP, Chrome DevTools MCP, and Claude-in-Chrome."
---

# Chrome Tooling Selection Instructions

Follow the Simplicity Ladder: choose the most deterministic, lowest-token tool that achieves **100% context retention** for the target site.

## 1. Tool Selection Matrix

| Scenario | Primary Tool | Why |
|---|---|---|
| Site exposes `/docs/llms.txt` or `sitemap.xml` | `adk/scripts/scrape_docs.py` (`--llms-txt`) | Enumerates 100% of canonical URLs deterministically without missing collapsed sidebar menus |
| Batch-scraping 10–500 public docs pages (tabs, SPAs) | `adk/scripts/scrape_docs.py --mode playwright` | Headless Chrome/Chromium with tab expansion, atomic file writes, manifest hashing, and zero LLM token waste |
| Interactive exploration, clicking menus, reading clipboard | [Playwright MCP](https://github.com/microsoft/playwright-mcp) (`@playwright/mcp`) | Uses structured accessibility snapshots instead of heavy screenshots; supports `--grant-permissions clipboard-read,clipboard-write` |
| Debugging DOM/network, attaching to running Chrome, Shadow DOM | [Chrome DevTools MCP](https://github.com/ChromeDevTools/chrome-devtools-mcp) (`chrome-devtools-mcp`) | Full DevTools protocol access, console/network inspection, and live browser reuse via WebSocket/CDP |
| Logged-in user browser tabs inside Claude Code | [Claude Code Chrome Extension](https://code.claude.com/docs/en/chrome) (`--chrome` / `@browser`) | Shares the user's live Chrome session without exporting cookies; toggle off when idle to save context tokens |
| Terminal shell scripting without MCP schema overhead | `chrome-devtools` CLI (`chrome-devtools-mcp` global CLI) | Token-efficient CLI invocations (`navigate_page`, `take_screenshot`, `stop`) |

## 2. Playwright MCP Best Practices

- Prefer `browser_snapshot` (accessibility tree) over screenshots for locating `Copy page`, sidebar links, and `[role="tab"]` controls.
- Use `--browser chrome` and `--isolated` for reproducible documentation crawls, or `--cdp-endpoint` / `--extension` when attaching to an active Chrome window.
- Pass `--redact-url-params access_token,code,token` so credentials never leak into tool outputs or logs.

## 3. Chrome DevTools MCP Best Practices

- Start with `--no-usage-statistics` and `--no-performance-crux` when privacy or offline-clean telemetry is required.
- Use `--slim` when only basic navigation and DOM evaluation are needed to minimize tool-schema context overhead.
- Always run `chrome-devtools stop` (or close tabs/contexts) at the end of a session to avoid lingering Chromium processes.

## 4. Token & Memory Discipline

- **Never paste 50KB+ raw HTML dumps into the LLM context window.** Extract directly to disk via `adk/scripts/scrape_docs.py` or `adk/scripts/normalize_markdown.py`, then inspect only the verification summary (`verify_coverage.py`) and targeted diffs.
- On 24 GiB unified-memory workstations (e.g., Apple Silicon M4 Pro), cap Playwright concurrency to `--concurrency 2` or `3` when running alongside local LLMs.
