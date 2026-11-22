# Command: `/verify-coverage`

Audit a scraped documentation directory against its `_manifest.json` (and optional URL index file) to guarantee 100% coverage, header+body completeness, and SHA-256 integrity.

## Execution Steps

1. Run the deterministic verifier:
   ```bash
   python3 adk/scripts/verify_coverage.py \
     --manifest "<output_dir>/<domain-slug>/_manifest.json" \
     --strict
   ```
2. Check exit code:
   - `0`: 100% of manifest pages exist on disk, match SHA-256, contain valid YAML frontmatter, non-empty `<h1>`, body > 100 chars, and zero unclosed code fences.
   - Non-zero: Inspect JSON/table report for missing files, hash mismatches, truncated bodies, or blocked URLs; re-scrape only failed URLs.
3. Record verification result in `adk/task-log.md`:
   ```bash
   python3 adk/scripts/task_logger.py log \
     --log adk/task-log.md \
     --action VERIFY_COVERAGE \
     --target "<output_dir>/<domain-slug>/_manifest.json" \
     --status COMPLETED \
     --notes "100% coverage and SHA-256 checks passed"
   ```
