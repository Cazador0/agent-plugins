# Command: `/scrape-page`

Extract 100% of header metadata and body text from a single URL into a deterministic Markdown file, update `_manifest.json`, and log the operation in `adk/task-log.md`.

## Inputs

- `url` (required): Exact target webpage URL.
- `output_dir` (optional): Root folder (default: `knowledge/scraped`).
- `cdp_url` (optional): Existing Chrome DevTools WebSocket/HTTP endpoint (e.g., `http://127.0.0.1:9222`) when scraping an authenticated tab.

## Execution Steps

1. Run single-page extraction via `scrape_docs.py`:
   ```bash
   python3 adk/scripts/scrape_docs.py \
     --start-url "<url>" \
     --single-page \
     --output-dir "<output_dir>" \
     --mode playwright \
     --log-file adk/task-log.md
   ```
   *(If you already copied raw Markdown or HTML from Chrome via Playwright MCP / Chrome DevTools MCP, pipe it directly into `python3 adk/scripts/normalize_markdown.py --url "<url>" --output-dir "<output_dir>" --input-format markdown|html`.)*
2. Verify the written file has valid frontmatter, non-empty `<h1>`, balanced code fences, and matching SHA-256 in `_manifest.json`.
3. Log completion in `adk/task-log.md`.
