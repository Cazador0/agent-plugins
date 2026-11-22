# Learnings Ledger

Shared schema for `.sixth-sense/learnings.jsonl` at the project root, read and written by both `diagnosing-bugs` and `requesting-code-review`.

**Reading (before starting):** check the file for entries relevant to the code/files involved — a documented pitfall on this exact class of bug/code saves rediscovering it from scratch. Skip silently if the file doesn't exist.

**Writing (when a non-obvious, reusable pattern surfaces):** a platform-specific gotcha, an external API quirk, a class of bug likely to recur in this codebase — not a log of every bug fixed, only pitfalls worth not rediscovering. Append one JSON object per line, creating the file if it doesn't exist:
```json
{"pattern": "...", "confidence": "...", "source_file": "...", "discovered_by": "..."}
```
`discovered_by` is the calling skill's own name (`diagnosing-bugs` or `requesting-code-review`).
