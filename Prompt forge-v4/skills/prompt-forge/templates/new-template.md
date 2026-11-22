---
template: new-template
version: 1.0.0
artifact: a new template that follows the prompt-forge template standard
use_when: someone wants a template for a kind of artifact this skill doesn't ship yet
variables: [TEMPLATE_NAME, ARTIFACT, USE_WHEN]
---

## How to use
Copy this file to templates/{{TEMPLATE_NAME}}.md, set `artifact: {{ARTIFACT}}` and `use_when: {{USE_WHEN}}` in its frontmatter, and replace the slots. The standard is in references/template-standard.md; scripts/lint_templates.py checks it. Keep the frontmatter keys, the "How to use" section first and the "Before you hand back" checklist last. Delete this "How to use" text and write your own.

# <Title of the artifact, using {{VARIABLES}} for anything that changes per use>

## <Section 1: the bottom line or objective, always first>
<What the reader needs most, in 1–3 sentences.>

## <Section 2…n: the body, in the order a reader uses it>
<Prefer a table when items share fields; give each field a fixed column.>

## <Final section: what is open, risky or next>
- <item>

## Before you hand back
- [ ] Every section has a fixed purpose stated in its heading
- [ ] Every value that changes per use is a {{VARIABLE}} declared in the frontmatter
- [ ] Each checklist item can be answered yes or no from the artifact alone
- [ ] `python3 scripts/lint_templates.py templates/{{TEMPLATE_NAME}}.md` passes
