# AppleScript Boundaries

Apple Notes has no public API. All read/write operations go through AppleScript
(osascript). This spec documents the integration boundaries and known quirks.

## Read Path (Export)

Script: `legacy/scripts/export_notes_fixed.py`

### How It Works

1. AppleScript iterates all folders, then all notes in each folder
2. Each note's metadata and body are emitted to stderr via `log` statements
3. A random hex token (per-run) separates notes and fields
4. Python reads osascript stdout line by line, parsing fields by prefix matching

### Encoding

- osascript emits bytes that Python reads as UTF-8, with UTF-16 fallback
- Historical issue: `apple-notes-to-sqlite` (third-party tool, no longer used)
  read UTF-8 bytes as Latin-1, producing mojibake in Chinese text
- `scripts/fix_encoding.py` is a one-time repair: `text.encode('latin-1').decode('utf-8')`
- Current export script handles encoding correctly; fix_encoding is only needed
  for databases created by the old tool

### Date Format

AppleScript `«class isot»` produces ISO 8601 strings (e.g., `2026-01-15T14:30:00`).
These are stored as-is in SQLite and used for ChromaDB metadata filtering.

## Write Path (Create Note)

Script: `skills/searching-apple-notes/scripts/create_note.py`

### How It Works

1. Markdown body is converted to HTML via `md_to_apple_html()`
2. Title, body HTML, and folder are escaped for AppleScript string literals
3. AppleScript creates note: `make new note at targetFolder with properties {name:..., body:...}`
4. Returns the new note's ID

### AppleScript Escaping

`escape_applescript()` handles backslashes and double quotes. No other special
characters need escaping for AppleScript string literals.

### Apple Notes HTML Quirks

These are Apple Notes rendering behaviors, not bugs in the code:

| Feature | Behavior | Workaround |
|---------|----------|------------|
| `<ol>` | Renders as `<ul>` (no numbers) | Don't emit ordered lists |
| `<a href>` | Loses the link, shows plain text | Don't emit links |
| `<blockquote>` | Stripped entirely | Don't emit blockquotes |
| `<font face="Courier">` | Renders as monospace | Used for inline code |
| `#TagName` in body | Auto-converted to native searchable tag | Just include hashtags naturally |

## Read Path (Get Full Note)

Script: `skills/searching-apple-notes/scripts/get_note.py`

### How It Works

1. AppleScript fetches note by 1-based index: `note N` in Notes.app
2. Title and body are joined with a `<<<SEP>>>` delimiter
3. Body HTML is stripped to plain text via regex

### Index vs ID

- `get_note.py` uses a 1-based integer index (Notes.app ordering)
- `vector_search.py` returns an `id` field (Apple Notes URL-style ID like `x-coredata://.../p123`)
- These are different addressing schemes; there is no direct mapping between them
- The index-based approach in get_note.py is fragile: adding/deleting notes
  changes all indices

## NoteStore.sqlite (Read-Only)

Path: `~/Library/Group Containers/group.com.apple.notes/NoteStore.sqlite`

- Apple's internal database for Notes.app
- Read-only access; never write to this file
- Used solely for the tag bridge in `sync_index.py`
- Tag rows: `ZICCLOUDSYNCINGOBJECT WHERE ZTYPEUTI1 = 'com.apple.notes.inlinetextattachment.hashtag'`
- Join key: `ZNOTE1` (Z_PK) matches the `/pN` suffix in our note IDs
- May be inaccessible if Full Disk Access is not granted; sync degrades gracefully
