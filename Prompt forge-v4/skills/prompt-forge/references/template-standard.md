# The template standard

Every file in `templates/` follows one framework, so an agent filling any of them takes the same steps: read the frontmatter, follow "How to use", fill the slots in order, run the checklist, remove the template-only sections. `scripts/lint_templates.py` enforces the rules below.

## Rules

1. **Frontmatter** with `template` (same as the file name), `version` (X.Y.Z), `artifact` (what it produces), `use_when` (one line) and `variables` (every `{{VARIABLE}}` the body uses).
2. **First section is `## How to use`**: 1–3 sentences on how to fill it and what to delete before delivery.
3. **Body sections in reading order.** The section a reader needs most (the bottom line, the objective) comes first.
4. **Two kinds of blanks.** `{{UPPER_SNAKE}}` for values that change per use and are declared in the frontmatter; `<angle brackets>` for prose the author writes.
5. **Tables for repeated items.** When items share fields (findings, steps, risks), give each field a column so every row is filled the same way.
6. **Last section is `## Before you hand back`**: `- [ ]` checks answerable yes or no from the artifact alone.
7. **No filler.** The plain-language pass (SKILL.md 7.2) applies to template text. A labeled bad example may quote filler.
8. **Version on change.** Bump the major number when a section is renamed or removed, since filled copies and scripts depend on the headings.

## Adding a template

1. Copy `templates/new-template.md` to `templates/<name>.md`.
2. Fill it, then add `examples/<name>.values.json` with one realistic value per variable.
3. Run `python3 scripts/test_templates.py`. It lints every template and renders every example.
