---
name: chrome-docs-scraper
description: >-
  Control Google Chrome via Playwright, Chrome DevTools MCP, or Claude-in-Chrome
  to scrape 100% of header and body text from documentation websites (such as
  Anthropic Claude Code Docs) into deterministic Markdown files and audit every
  step in adk/task-log.md.
license: MIT
---

# Chrome Docs Scraper Skill

Use this skill whenever asked to navigate Google Chrome, scrape documentation or web pages with 100% header+body context retention, organize scraped Markdown files in a repository, or verify scrape completeness.

## 1. Workflow

1. **Discover**: Check `/docs/llms.txt`, `/llms.txt`, and `/sitemap.xml` first (for [Claude Code Docs](https://code.claude.com/docs/en/overview), use `https://code.claude.com/docs/llms.txt`). Cross-check with live sidebar links in Chrome.
2. **Select Tool**:
   - Batch crawl -> `python3 adk/scripts/scrape_docs.py --mode playwright`
   - Interactive SPA / clipboard -> `@playwright/mcp` (`--browser chrome --grant-permissions clipboard-read,clipboard-write`)
   - Live authenticated Chrome / DevTools debugging -> `chrome-devtools-mcp` or `claude --chrome`
3. **Extract 100% Header + Body**:
   - Capture `<title>`, `<h1>`, breadcrumbs, `<meta description>`, canonical URL, and on-page TOC.
   - Expand all `[role="tab"]` panels and `<details>` elements before DOM capture, or merge raw Markdown (`Copy page` / `.md`) with header metadata.
4. **Store Deterministically**:
   - Normalize via `adk/scripts/normalize_markdown.py` into `<output_dir>/<domain-slug>/<locale>/<section>/<page>.md` with YAML frontmatter and SHA-256 hash in `_manifest.json`.
5. **Verify & Log**:
   - Run `python3 adk/scripts/verify_coverage.py --manifest <path>/_manifest.json`.
   - Append session results to `adk/task-log.md` via `python3 adk/scripts/task_logger.py`.

## 2. Bundled ADK References

- `adk/instructions/scraping-protocol.instructions.md`
- `adk/instructions/chrome-tooling.instructions.md`
- `adk/references/claude-code-docs-map.md`
- `adk/references/naming-and-folder-schema.md`
