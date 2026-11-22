# How Memory Works

Chat history is not memory. It disappears when the session ends. This directory is the
durable, cross-session memory for agents working in this repository.

## Files

| File | Purpose |
|---|---|
| `session-log.md` | Append-only log. One entry per session that changed files. Newest entry at the bottom. |

## What belongs in memory

- Decisions the user made, quoted verbatim, with dates.
- Commits produced, with SHAs and branch names.
- Verification results (`make check`, `make verify`, tests).
- Open questions and which ADR they belong to.
- Mistakes made and their fixes (so the next agent does not repeat them).

## What does not belong in memory

- Secrets or tokens.
- Long transcripts (keep those out of the repo entirely; they are gitignored).
- Speculation. If something is inferred, label it `INFERRED`.
- Unverified claims about performance or environment state.

## Rules

1. **Append only.** Never edit or delete a previous entry. If an entry was wrong, add a
   correction entry referencing the original date.
2. **One entry per session**, even if the session only produced documentation.
3. **Keep entries short.** Ten lines is usually enough. Link to handoffs and ADRs for
   detail instead of duplicating them.
4. Read the last two entries at session start, before reading anything else optional.
