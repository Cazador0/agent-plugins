# Contributing to Sixth Sense

Sixth Sense is a Claude Code plugin: skills as Markdown files with YAML frontmatter under `skills/<name>/SKILL.md`, subagent types under `agents/`, slash commands under `commands/`, and hooks under `hooks/`.

## Before you start

- Read `README.md` for what the plugin does and how the pieces (skills, agents, commands, Dylan Dog) fit together.
- Read `GEMINI.md` for the Markdown/frontmatter conventions skills must follow (they apply on every supported platform, not just Antigravity).
- Check the "Known Limitations" section of `README.md` before naming a new skill or command: a name that collides with a built-in Claude Code skill or with a sibling slash command silently resolves to the wrong thing, with no error. Pick a name that doesn't collide with anything, from day one.

## Workflow

1. Fork and branch from `main`.
2. Make your change. If you add or rename a skill, keep the `name` field in its frontmatter in sync with its directory name, and update `README.md`'s skill tables and skill-count badge to match.
3. Run the preflight check locally before opening a PR:
   ```
   node scripts/preflight.js
   ```
   This is the same check CI runs on every push/PR to `main` — a broken frontmatter delimiter, an invalid `hooks/hooks.json`, or a version-line mismatch fails it.
4. Open a PR against `main` with a description of the problem your change solves, not just what it changes.

## Versioning

- `.claude-plugin/plugin.json`'s `version` field and the "Sixth Sense vX.Y.Z" line at the top of `skills/using-sixth-sense/SKILL.md` must match — preflight checks this. Bump both together.
- Add an entry to `CHANGELOG.md` for any user-visible change (a new/renamed skill, a changed workflow, a fixed gap).

## Attribution

If you adapt material from another project (even a small pattern or convention), add a line to `NOTICE` naming the source project, author, and license — see the existing entries there for the format.
