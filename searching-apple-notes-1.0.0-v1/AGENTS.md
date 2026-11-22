# Codex Project Instructions

_Migrated from Claude Code `/Users/yinanli/Documents/apple-notes-mcp/CLAUDE.md` on 2026-05-03. The source `CLAUDE.md` was left unchanged._

Codex should follow these instructions when working in this project. Claude-specific commands, hooks, and permission syntax should be interpreted as intent and adapted to Codex tools.

# apple-notes-mcp

MCP server for searching, retrieving, and creating Apple Notes.

## Tech Stack
- Python 3 (MCP server)
- AppleScript (Notes.app integration)
- SQLite (Apple Notes database access)

## Directory Structure

| Path | Purpose |
|------|---------|
| `scripts/` | MCP server and utility scripts |
| `archive/` | Previous versions |

## Conventions
- MCP tool responses must be JSON-serializable
- Note search uses FTS (full-text search) on Apple Notes SQLite DB
- Never modify Notes.app database directly — use AppleScript for writes


## Active Codex Harness

The active harness contract is `.codex/workflow.md`, `.codex/tasks/`, `.codex/spec/`, `.codex/agents/`, and `scripts/codex_harness.py`. Older Claude-era or `.agents/harness` material is legacy evidence only unless a current `.codex` task explicitly references it.

Before substantial work, run `python3 scripts/codex_harness.py context`. Before completion, run `python3 scripts/codex_harness.py health` plus task-specific checks, or use `python3 scripts/codex_harness.py finish-work`.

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
