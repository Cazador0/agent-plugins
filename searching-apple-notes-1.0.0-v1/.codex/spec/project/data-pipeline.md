# Data Pipeline

How Apple Notes content flows from Notes.app to a queryable vector index.

## Pipeline Stages

```
Notes.app
  ↓ AppleScript (osascript)
~/notes.db (SQLite)
  ↓ Qwen3-Embedding-0.6B embeddings (sentence-transformers)
<repo>/chroma_db/ (ChromaDB)
  ↓ vector similarity search
JSON results → stdout
```

## Stage 1: Export (AppleScript → SQLite)

- Script: `legacy/scripts/export_notes_fixed.py`
- Called by: `sync_index.py` step 1, `server.py` refresh_index tool
- Output: `~/notes.db` with schema `(id TEXT PK, title, body, created, updated, folder, tags)`
- Idempotent: uses `INSERT OR REPLACE`
- Encoding: decodes osascript stdout as UTF-8, falls back to UTF-16
- Tag extraction: parses `#tagName[话题]#` (native Apple Notes format) from HTML body,
  falls back to plain `#tag` regex. Filters hex color codes and HTML attribute noise.

## Stage 2: NoteStore Tag Bridge (optional)

- Function: `sync_index.py::sync_tags_from_notestore()`
- Reads: `~/Library/Group Containers/group.com.apple.notes/NoteStore.sqlite`
- Joins on: note ID suffix `/pN` matches `ZICCLOUDSYNCINGOBJECT.ZNOTE1 = Z_PK`
- Writes: comma-separated tag string into `notes.tags`
- Graceful: skips silently if NoteStore.sqlite is inaccessible

## Stage 3: Vector Indexing (SQLite → ChromaDB)

- Script: `scripts/indexer.py`, backend in `scripts/embedding_backend.py`
- Embedding model: `Qwen/Qwen3-Embedding-0.6B` (1024-dim, fp16, ~1.2 GB download)
- Memory guards: `max_seq_length = 2048`, encode `batch_size = 4`, documents
  truncated to 8000 chars before encode (attention-mask memory grows with
  batch x seq^2 — regression-tested in `tests/test_embedding_backend.py`)
- Asymmetric encoding: queries get an `"Instruct: ...\nQuery: ..."` prefix,
  documents are embedded raw (chroma embedding_function is document-only;
  query paths pass `query_embeddings=`)
- Collection name: `apple_notes_qwen3_0_6b` — one collection per model.
  The legacy BGE-M3 collection `apple_notes` stays on disk, unused
  (vector spaces never mix; a model swap means a full rebuild into a new
  collection)
- Incremental: only re-embeds notes with `updated > .last_sync`
- Full reindex: `python3.12 indexer.py full`
- Batch size: 100 (full index), 1 (incremental)
- Content: `title + "\n\n" + clean_html(body)`, skips empty notes
- Metadata stored: title, created, updated, folder, tags
- Sync marker: `<repo>/.last_sync` (timestamp file)

## Stage 4: Search (ChromaDB → JSON)

- Script: `skills/searching-apple-notes/scripts/vector_search.py`
- Filters: date_after/date_before (server-side `$gte`/`$lte`), folder (server-side), tag (client-side)
- Tag filtering is client-side because ChromaDB `$contains` is unreliable on comma-joined strings
- When tag filter is active, fetches `limit * 3` to compensate for client-side filtering
- Output: JSON array with rank, title, score, snippet (500 chars), updated, folder, tags, id
- Score: `1.0 - distance`

## File Locations

| Artifact | Path | Ownership |
|----------|------|-----------|
| User's note mirror | `~/notes.db` | User data, not in repo |
| Vector index | `<repo>/chroma_db/` | Repo-local, gitignored |
| Sync marker | `<repo>/.last_sync` | Repo-local, gitignored |
| NoteStore (read-only) | `~/Library/Group Containers/group.com.apple.notes/NoteStore.sqlite` | Apple system |

## Known Constraints

- `export_notes_fixed.py` lives in `legacy/scripts/` but is still the active export path
  (referenced by `sync_index.py` and `server.py`). Not deprecated despite the directory name.
- `fix_encoding.py` is a one-time repair tool for Latin-1/UTF-8 mojibake in `~/notes.db`.
  Not part of the regular pipeline.
- Qwen3-Embedding-0.6B cold start is ~10 seconds. The MCP server lazy-loads on first query.
- ChromaDB and the model are not thread-safe in the current code; the MCP server
  uses global singletons with lazy init.
