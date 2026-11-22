# Field Notes: Documentation Extraction Edge Cases

## 1. Multi-Tab Content (Mintlify / Docusaurus / VitePress)

On [Claude Code Docs](https://code.claude.com/docs/en/overview), install instructions are split across nested tab groups (e.g., `Terminal` / `VS Code` / `Desktop app` / `Web` / `JetBrains`, and inside Terminal: `Native Install (Recommended)` / `Homebrew` / `WinGet`).
- **Pitfall**: Reading `document.body.innerText` once captures only the active tab, silently dropping 60–80% of platform-specific commands.
- **Mitigation**: `adk/scripts/scrape_docs.py` iterates over every `[role="tab"]` inside `[role="tablist"]`, clicks it, waits for the active `[role="tabpanel"]` to update, and appends any newly revealed panel HTML labeled by its tab title (`<h4>Tab: {label}</h4>`) before Markdown conversion.

## 2. `Copy page` Buttons & Raw Markdown Endpoints

- Modern docs sites (including `code.claude.com/docs/`) expose a `Copy page` button and/or serve raw Markdown at `<url>.md`.
- **Pitfall**: Clicking `Copy page` in headless Chromium requires `clipboard-read` and `clipboard-write` permissions on the browser context (`context.grant_permissions(["clipboard-read", "clipboard-write"])`).
- **Mitigation**: Always check `<url>.md` first (verifying `Content-Type` is `text/markdown` or `text/plain` and does not start with `<!DOCTYPE html>`), then fall back to `Copy page` clipboard capture, and finally full Playwright tab-expanded DOM extraction.

## 3. `llms.txt` Parsing Quirks

- Claude Code's `/docs/llms.txt` includes nested `H3`–`H5` headings and blockquotes inside link lists ([Flux llms.txt analysis](https://flux.umin.ai/blog/llms-txt)).
- **Mitigation**: Extract URLs using regex link matching (`[label](url)`) combined with `urllib.parse.urljoin`, deduplicated by canonicalized URL (fragment stripped), rather than strict Markdown AST assumptions.

## 4. Code Block Language & Copy-Button Noise

- Many syntax highlighters inject a `<button>Copy</button>` or line-number `<span>` inside `<pre>`.
- **Mitigation**: `adk/scripts/normalize_markdown.py` removes button elements inside `<pre>`/`<code>` before converting to Markdown and preserves language classes (`language-bash`, `lang-python`, `data-language="ts"`) onto fenced code blocks (` ```bash `).

## 5. UTF-8 & Rate-Limit Hygiene

- Always read/write files with `encoding="utf-8", newline="\n"`.
- Strip zero-width spaces (`\u200b`, `\ufeff`) and non-breaking spaces (`\u00a0` -> regular space) outside code blocks.
- Respect HTTP `429` / `503` with exponential backoff (`Retry-After` header when present) and bounded concurrency (`--concurrency 3`).
