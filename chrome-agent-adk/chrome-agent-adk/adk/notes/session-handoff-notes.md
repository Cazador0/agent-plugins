# Field Notes: Session Handoff & Local Workstation Guardrails

## 1. Checkpoint & Resume Protocol

Large documentation sites (100+ pages) may be interrupted by network drops, rate limits, or session timeouts.
- `adk/scripts/scrape_docs.py` updates `<output_root>/<domain-slug>/_manifest.json` after **every page** (atomic temp-file write + rename).
- To resume an interrupted crawl without re-scraping completed pages, re-run `scrape_docs.py` with `--resume`. Only URLs missing from `_manifest.json` or marked `failed`/`blocked` are retried.
- Always record session handoff notes (remaining count, last completed URL, any auth/rate-limit blockers) in `adk/task-log.md`.

## 2. Local Hardware Guardrails (24 GiB Apple Silicon / M4 Pro)

When running Chrome/Playwright scrapes alongside local coding models (e.g., Ollama `qwen3.5:9b` or `gemma4:12b`):
- Keep Playwright concurrency at `--concurrency 2` (max `3`) so Chromium renderer processes do not compete with Metal wired memory.
- Use `--headless` and `--isolated` for batch crawls, and close all browser contexts cleanly on exit.
- Keep `claude-in-chrome` (`--chrome`) disabled when not actively scraping to avoid loading browser tool schemas into every turn.
- Never dump full scraped `.md` files back into chat context; inspect `_manifest.json` and `verify_coverage.py` summaries instead.
