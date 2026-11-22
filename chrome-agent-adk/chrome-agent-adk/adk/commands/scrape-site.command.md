# Command: `/scrape-site`

Crawl an entire documentation site (or URL prefix) in Chrome/Playwright, retain 100% of header and body text, save structured Markdown files, verify coverage, and log the session in `adk/task-log.md`.

## Inputs

- `start_url` (required): Entry URL (e.g., `https://code.claude.com/docs/en/overview`).
- `llms_txt` (optional): Machine-readable index URL (e.g., `https://code.claude.com/docs/llms.txt`).
- `url_prefix` (optional): Restrict crawl to URLs starting with this prefix (e.g., `https://code.claude.com/docs/en/`).
- `output_dir` (optional): Root folder (default: `knowledge/scraped`).
- `mode` (optional): `playwright` (default) | `cdp` | `http`.

## Execution Steps

1. Inspect the host repository per `adk/instructions/repo-and-fs.instructions.md`.
2. Start a session in `adk/task-log.md`:
   ```bash
   python3 adk/scripts/task_logger.py start \
     --log adk/task-log.md \
     --target "<start_url>" \
     --output-root "<output_dir>"
   ```
3. Run the full-coverage scraper:
   ```bash
   python3 adk/scripts/scrape_docs.py \
     --start-url "<start_url>" \
     --llms-txt "<llms_txt>" \
     --url-prefix "<url_prefix>" \
     --output-dir "<output_dir>" \
     --mode playwright \
     --log-file adk/task-log.md
   ```
4. Run deterministic coverage verification:
   ```bash
   python3 adk/scripts/verify_coverage.py \
     --manifest "<output_dir>/<domain-slug>/_manifest.json"
   ```
5. Report exact coverage (`completed / discovered`), output directory, and any `blocked` or `failed` URLs.
