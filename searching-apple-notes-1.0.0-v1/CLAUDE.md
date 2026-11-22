# apple-notes-mcp

MCP server for searching, retrieving, and creating Apple Notes.

## Tech Stack
- Python 3.12 (MCP server, indexing, search)
- Qwen/Qwen3-Embedding-0.6B via sentence-transformers (1024-dim, fp16, MPS)
- ChromaDB (vector index at `chroma_db/`, gitignored)
- AppleScript (Notes.app integration)
- SQLite (Apple Notes mirror at `~/notes.db`)

## Directory Structure

| Path | Purpose |
|------|---------|
| `scripts/` | MCP server, indexer, shared `embedding_backend.py` |
| `skills/searching-apple-notes/` | Claude Code skill (search/sync/create helpers) |
| `tests/` | unittest suite (embedding guards; run with python3.12) |
| `legacy/` | Previous versions; `legacy/scripts/export_notes_fixed.py` is still the active export path |

## Conventions
- MCP tool responses must be JSON-serializable
- Search is semantic: Qwen3 vectors in ChromaDB, collection
  `apple_notes_qwen3_0_6b`. One collection per model — the legacy BGE-M3
  collection `apple_notes` stays on disk untouched; a model swap means a
  full rebuild into a new collection
- Embedding memory guards live in `scripts/embedding_backend.py`
  (seq 2048, batch 4, 8000-char truncation) and are regression-tested in
  `tests/test_embedding_backend.py` — never raise them without re-reading
  the crash notes there
- Queries are prefix-instructed, documents raw; query paths must use
  `encode_query()` + `query_embeddings=`, never `query_texts=`
- Never modify Notes.app database directly — use AppleScript for writes

## Codex Harness

Codex does not receive Claude hook injections automatically. Treat `.codex/workflow.md` and `scripts/codex_harness.py context` as the native pull-based context layer.

Common commands:

```bash
python3 scripts/codex_harness.py context
python3 scripts/codex_harness.py health
python3 scripts/codex_harness.py task create "<title>"
python3 scripts/codex_harness.py task start <slug-or-dir>
python3 scripts/codex_harness.py task finish [slug-or-dir]
python3 scripts/codex_harness.py task archive <slug-or-dir>
```
