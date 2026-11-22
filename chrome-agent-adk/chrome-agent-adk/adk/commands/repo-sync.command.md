# Command: `/repo-sync`

Dynamically inspect the host repository, align scraped documentation folders with repository conventions, rebuild `INDEX.md`, check for orphaned or drifted files, and update `adk/task-log.md`.

## Execution Steps

1. Inspect host repository root (`AGENTS.md`, `CLAUDE.md`, `.github/`, `.gitignore`, `knowledge/`, `docs/`).
2. Check Git branch safety (ensure current branch is a feature/session branch, not `main` or `develop`).
3. Run `verify_coverage.py` across every `_manifest.json` under the scraped output root to detect modified, missing, or orphaned files.
4. Regenerate `<output_root>/<domain-slug>/INDEX.md` so every Markdown file is linked cleanly by section.
5. Append a `REPO_SYNC` entry to `adk/task-log.md`.
