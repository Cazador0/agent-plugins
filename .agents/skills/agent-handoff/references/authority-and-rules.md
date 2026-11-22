# Authority, Governance, and Hard Invariants

This file condenses the rules you must follow. The authoritative source is the root
`AGENTS.md`; if this file and `AGENTS.md` ever disagree, `AGENTS.md` wins and this file
must be fixed in the same session.

## Rule precedence (until ADR-002 is Accepted)

ADR-002 is **Proposed**, so the precedence model is not yet ratified. Until the user
accepts an alternative, operate with this conservative order and say so when it matters:

1. Explicit user instruction in the current conversation.
2. Accepted ADRs in `docs/decisions/`.
3. Root `AGENTS.md` invariants (these are gates, not preferences).
4. This skill's references and templates.
5. Plugin-local `AGENTS.md` / `CLAUDE.md` (describe upstream projects only; never
   override root invariants).
6. Code comments and handoff documents.

If two sources conflict and you cannot resolve them with this order, **stop and ask the
user**. Do not pick silently.

## Hard invariants (from `AGENTS.md`)

1. **LFS discipline.** All media above ~1 MB is Git LFS. `.gitattributes` uses exact
   paths, so a new >1 MB file is not automatically covered. Add it before staging.
2. **`make verify` before declaring done.** Also run `make check`.
3. **No history rewrites, no force-push to `main`.** Forward commits only. A migration
   requires a spec and an ADR first.
4. **Least privilege.** CI runs `contents: read`. Never widen permissions, echo tokens,
   or commit secrets. Do not remove workflow path filters or `cancel-in-progress`.
5. **Ignore hygiene.** Keep `.gitignore` entries for `.DS_Store`, the hook log, and
   scratch directories.
6. **Licensing.** Root MIT license covers only catalog files. Never relicense a plugin;
   preserve each plugin's LICENSE and author metadata.
7. **Naming.** Plugins import as `<Name>-<semver>-vN/`. Duplicate revisions are debt;
   retire the older `-vN` rather than adding a third copy. Known pairs: Bright Data,
   Figma, Qdrant, Product Tracking.

## Standard delivery loop

`intent → spec → small PR → make verify + CI → ADR (if needed) → handoff → index`

- Routine change: small reversible PR, `make verify` and `make check` green, no ADR.
- Irreversible/high-stakes change (history migration, mass moves, LFS/trust model
  changes, dropping plugins): spec + explicit approval + ADR + verification gates +
  signed handoff.
- **Never end a session without a durable handoff artifact.**

## Decisions that always require the user

- Accepting, superseding, or deprecating an ADR.
- Adding a new runtime, external integration, or cloud service.
- Deleting or retiring plugin revisions.
- Any product, requirement, or outcome decision.

When you need one of these, ask a direct question and stop. Record the user's answer
verbatim in the session log and, where applicable, in the ADR.
