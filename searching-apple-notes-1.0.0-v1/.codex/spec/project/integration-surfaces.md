# Integration Surfaces

The project exposes two consumer-facing interfaces: a Claude Code Skill (primary)
and an MCP server (secondary). Both share the same underlying data pipeline
but are invoked differently.

## Claude Code Skill (Primary)

- Location: `skills/searching-apple-notes/`
- Skill definition: `skills/searching-apple-notes/SKILL.md`
- Helper scripts: `skills/searching-apple-notes/scripts/`

### Script Contracts

All skill scripts are CLI tools invoked by Claude Code via Bash. They print
structured output to stdout and diagnostics to stderr.

| Script | Purpose | Input | Output |
|--------|---------|-------|--------|
| `vector_search.py` | Semantic search | Query string + optional filters | JSON array to stdout |
| `create_note.py` | Write a new note | Title + body (md) + optional folder | Note ID to stdout |
| `get_note.py` | Fetch full content | Note index (1-based) | JSON to stdout |
| `sync_index.py` | Full sync pipeline | None | Progress to stdout, exit code |

### vector_search.py CLI

```
python3.12 vector_search.py "query" [-n LIMIT] [--after DATE] [--before DATE] [--tag TAG] [--folder FOLDER]
python3.12 vector_search.py --stats
```

### create_note.py CLI

```
python3 create_note.py "Title" "Body with #Tags" [--folder FolderName]
echo "long body" | python3 create_note.py "Title" --stdin [--folder FolderName]
```

Markdown-to-HTML conversion covers: h1-h3, bold, italic, inline code,
strikethrough, bullet lists, horizontal rules. Intentionally omits: ordered
lists (Apple Notes renders them as unordered), links (Notes strips href),
blockquotes (Notes strips them).

### get_note.py CLI

```
python3 get_note.py --index 5
python3 get_note.py --indices 1,5,12
```

Note index is 1-based, matching Notes.app AppleScript indexing.

## MCP Server (Secondary)

- Location: `scripts/server.py`
- Framework: FastMCP
- Transport: stdio (for Claude Desktop)
- Not actively developed; skill path is the primary investment

### MCP Tools

| Tool | Description |
|------|-------------|
| `search_notes` | Semantic search, returns markdown |
| `refine_search` | Search with date range filters |
| `refresh_index` | Re-export + re-index pipeline |
| `get_stats` | Note count, index count, coverage |

### MCP vs Skill Differences

| Aspect | MCP Server | Skill Scripts |
|--------|-----------|---------------|
| Output format | Markdown strings | JSON |
| Search filters | Date only | Date + tag + folder |
| Note creation | Not supported | Supported |
| Full note fetch | Not supported | Supported |
| Tag bridge | Not called | Called during sync |
| Model loading | Lazy on first call | Lazy on first call |

## Path Resolution

Both surfaces resolve paths relative to the repo root:

- MCP server: hardcodes `Path.home() / "Documents/apple-notes-mcp/"` for paths
- Skill scripts: resolve dynamically via `Path(__file__).resolve().parent.parents[N]`

The skill scripts are more portable. The MCP server paths would break if the
repo is cloned elsewhere.
