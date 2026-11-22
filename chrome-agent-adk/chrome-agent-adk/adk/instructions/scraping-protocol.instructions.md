---
applyTo: "**/*"
description: "Mandatory protocol for 100% lossless header and body documentation scraping into structured Markdown."
---

# Scraping Protocol Instructions

## 1. Definition of 100% Context Retention

A scraped page is considered **complete** only when the resulting Markdown file preserves **both** the Header Context and the complete Body Context verbatim without summarization:

### A. Header Context (Captured in YAML Frontmatter + Top Metadata Block)
- `title`: Full `<title>` and primary `<h1>` heading.
- `source_url`: Canonical URL (`<link rel="canonical">` or resolved `window.location.href` with tracking query params stripped).
- `domain`: Normalized host slug (e.g., `code-claude-com`).
- `locale`: Language segment when present (e.g., `en`).
- `section`: Breadcrumb / sidebar category slug (e.g., `getting-started`, `configuration`, `agent-sdk`).
- `description`: `<meta name="description">` or `og:description`.
- `breadcrumbs`: Ordered navigation path from site root to current page.
- `toc`: Extracted on-page headings (`h2`, `h3`, `h4`) with anchor slugs.
- `scraped_at`: ISO-8601 UTC timestamp.
- `extraction_method`: `copy-page-markdown` | `playwright-dom` | `cdp-dom` | `http-html`.
- `content_sha256`: SHA-256 hex digest of the normalized Markdown body.

### B. Body Context (Captured Losslessly in Markdown Body)
- Every heading (`h1`–`h6`) with preserved hierarchy.
- Every paragraph, callout/admonition (`Note`, `Tip`, `Warning`, `Important`), list item, and blockquote.
- Every fenced code block with its original language identifier (`bash`, `python`, `typescript`, `json`, `yaml`, etc.).
- Every HTML `<table>` converted to valid Markdown pipe tables with header separators.
- Every **tabbed panel** (e.g., `Terminal` / `VS Code` / `Desktop app` / `Web` / `JetBrains`, or `macOS` / `Windows PowerShell` / `Windows CMD` on [Claude Code Docs](https://code.claude.com/docs/en/overview)) expanded and rendered as clearly labeled sub-sections (`#### Tab: <Label>`).
- Every expandable `<details>` / accordion section opened before extraction.
- Every relative hyperlink rewritten to an absolute URL against the page's canonical base URL.

## 2. UI Chrome Strip List (Noise Removal Without Content Loss)

Remove **only** non-content navigation chrome outside `<main>` / `<article>`:
- "Skip to main content" links
- Global top navigation bars and footer legal links
- "Search... Ctrl K" / "Ask Assistant" buttons
- "Was this page helpful? Yes / No" feedback widgets
- Duplicate "Copy" button labels inside `<pre>` blocks

Never strip `<header>` elements *inside* `<article>` or `<main>` (Mintlify and Docusaurus place the page eyebrow, `<h1>`, and subtitle inside `<article><header>`).

## 3. Three-Tier Extraction Cascade

Execute in order until a page passes completeness checks:

1. **Raw Markdown / `Copy page` Capture (Preferred when available)**:
   - On sites like [Claude Code Docs](https://code.claude.com/docs/en/overview), check if `<url>.md` returns valid Markdown or click the `Copy page` button in Chrome/Playwright and read `navigator.clipboard.readText()`.
   - Always pair raw Markdown with live DOM header metadata (`breadcrumbs`, `toc`, `canonical`) so header context is 100% preserved.
2. **Playwright Full-Hydration DOM Extraction**:
   - Navigate with `wait_until="networkidle"` (fallback `domcontentloaded` + explicit selector wait for `main, article, h1`).
   - Click all `[role="tab"]` elements and open all `<details>` elements, capturing any dynamically swapped panel text before converting DOM to Markdown via `adk/scripts/normalize_markdown.py`.
3. **Chrome DevTools MCP / CDP Fallback**:
   - Attach to a live Chrome instance when pages require an existing authenticated session, custom headers, Shadow DOM traversal, or network-response inspection.

## 4. Verification Gate (Per Page & Per Batch)

Before marking any page `COMPLETED` in `adk/task-log.md`:
- File exists at the canonical path defined by `adk/references/naming-and-folder-schema.md`.
- Valid UTF-8 with LF line endings and non-empty YAML frontmatter.
- Primary `<h1>` is present in the output.
- Body length > 100 characters and contains zero unclosed triple-backtick code fences.
- SHA-256 hash matches `_manifest.json`.
