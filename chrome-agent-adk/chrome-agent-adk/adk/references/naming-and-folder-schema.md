# Reference: Naming Convention, Folder Structure & Manifest Schema

## 1. Canonical Directory Layout

All scraped websites follow a deterministic, collision-free hierarchy rooted at `<output_root>` (default: `knowledge/scraped/`):

```text
<output_root>/
└── <domain-slug>/                        # e.g., code-claude-com
    ├── _manifest.json                    # Authoritative URL -> path + SHA-256 + status ledger
    ├── INDEX.md                          # Auto-generated human & agent navigation index
    └── <locale>/                         # e.g., en (omitted or "default" if site is single-locale)
        └── <section-slug>/               # Derived from URL path or breadcrumb (e.g., getting-started)
            └── <page-slug>.md            # Lowercase kebab-case filename (e.g., overview.md)
```

### Mapping Examples

| Source URL | Canonical Output Path |
|---|---|
| `https://code.claude.com/docs/en/overview` | `knowledge/scraped/code-claude-com/en/docs/overview.md` |
| `https://code.claude.com/docs/en/chrome` | `knowledge/scraped/code-claude-com/en/docs/chrome.md` |
| `https://docs.github.com/en/copilot/get-started/best-practices` | `knowledge/scraped/docs-github-com/en/copilot/get-started/best-practices.md` |
| `https://example.com/` | `knowledge/scraped/example-com/default/index.md` |

## 2. Deterministic Slugification Rules

1. **Domain slug**: Lowercase host, strip leading `www.`, replace non-alphanumeric characters (`.` / `:`) with `-` (e.g., `code.claude.com` -> `code-claude-com`).
2. **Path segments**:
   - Strip query strings and fragments (`?utm_*`, `#section`).
   - Decode percent-encoding, lowercase, replace underscores/spaces/punctuation with `-`, collapse repeated `-`, strip leading/trailing `-`.
   - Reject `..`, `.` or empty segments; assert resolved path is strictly inside `<output_root>`.
   - Truncate individual segments to 80 characters; if truncated, append an 8-char SHA-256 suffix of the original segment to prevent collisions.
3. **File extension**: Always `.md` (UTF-8, LF `\n` line endings, single trailing newline).

## 3. Standardized Markdown Frontmatter Schema

Every scraped `.md` file MUST begin with this YAML frontmatter block:

```yaml
---
title: "Overview - Claude Code Docs"
h1: "Overview"
source_url: "https://code.claude.com/docs/en/overview"
domain: "code-claude-com"
locale: "en"
section: "getting-started"
description: "Claude Code is an agentic coding tool..."
breadcrumbs:
  - "Getting started"
  - "Overview"
toc:
  - "Get started"
  - "What you can do"
  - "Use Claude Code everywhere"
  - "Next steps"
scraped_at: "2026-11-21T06:32:09Z"
extraction_method: "playwright-dom"
content_sha256: "<64-hex-sha256-of-body>"
---
```

## 4. `_manifest.json` Schema

```json
{
  "schema_version": "1.0.0",
  "domain": "code-claude-com",
  "start_url": "https://code.claude.com/docs/en/overview",
  "updated_at": "2026-11-21T06:32:09Z",
  "summary": {
    "discovered": 0,
    "completed": 0,
    "blocked": 0,
    "failed": 0
  },
  "pages": {
    "https://code.claude.com/docs/en/overview": {
      "file": "en/docs/overview.md",
      "title": "Overview - Claude Code Docs",
      "h1": "Overview",
      "status": "completed",
      "extraction_method": "playwright-dom",
      "bytes": 12480,
      "content_sha256": "...",
      "scraped_at": "2026-11-21T06:32:09Z",
      "error": null
    }
  }
}
```
