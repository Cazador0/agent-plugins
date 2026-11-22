---
applyTo: "**/*"
description: "Dynamic repository understanding, folder/file maintenance, and surgical change discipline."
---

# Repository & Filesystem Maintenance Instructions

## 1. Dynamic Repository Discovery (Run Before Writing Any File)

Whenever entering a new or unfamiliar repository:
1. Check root governance files first: `AGENTS.md`, `CLAUDE.md`, `README.md`, `.github/copilot-instructions.md`, and `.agents/instructions/`.
2. Detect existing documentation or knowledge directories (`knowledge/`, `docs/`, `references/`, `.specify/`, `.harness/`).
   - If `knowledge/` exists, default scraped output root to `knowledge/scraped/<domain-slug>/`.
   - Else if `docs/` exists and is designated for external references, use `docs/external/<domain-slug>/`.
   - Otherwise create `knowledge/scraped/<domain-slug>/` and document the path in `adk/task-log.md`.
3. Inspect `.gitignore` to verify whether `knowledge/scraped/` should be committed or ignored, and confirm branch policy (never commit directly to `main`, `develop`, `feature`, or `feature/integration`).

## 2. Copy, Paste, and Atomic File Operations

- **Copy/Paste String Fidelity**: Always normalize copied strings (`UTF-8`, `\n` line endings, no BOM) before writing to Markdown. Preserve indentation inside fenced code blocks and YAML frontmatter verbatim.
- **Atomic Writes**: Write to `<target>.tmp.<pid>` in the same directory and `os.replace()` onto `<target>` so crashes never corrupt existing Markdown files.
- **Idempotent Directory Creation**: Use `Path.mkdir(parents=True, exist_ok=True)` and validate that every resolved output path stays strictly inside the designated `output_root` (preventing path traversal from untrusted URL slugs).

## 3. Folder Maintenance & Drift Reconciliation

When refreshing an existing scraped corpus:
1. Load `<output_root>/_manifest.json`.
2. Compare newly extracted `content_sha256` against the stored hash:
   - **Unchanged**: Skip rewriting the file (preserving clean `git diff`) and update only `last_verified_at` in `_manifest.json`.
   - **Modified**: Atomically overwrite the `.md` file, update `_manifest.json`, and log `UPDATE_PAGE` in `adk/task-log.md`.
   - **Removed Upstream**: Mark `status: orphaned` in `_manifest.json` and log a warning in `adk/task-log.md`. Delete orphaned files only when `--prune` is explicitly requested.

## 4. Surgical Change Discipline (Karpathy + Ponytail)

- Touch only files directly tied to the requested scraping or ADK maintenance task.
- Reuse `adk/scripts/normalize_markdown.py`, `adk/scripts/verify_coverage.py`, and `adk/scripts/task_logger.py` instead of writing one-off inline scripts.
- Verify every batch with `verify_coverage.py` before reporting completion.
