# Changelog

## 0.3.0 - 2026-11-03

- The guardrails now say what 0.2.2 promised: the interview starts in the language the user wrote in. Before, `GUARDRAILS.md` (the file the skills read) still said "start in English".
- One rule for authorship, with exactly two traces: the source comment on the last line of the file and one closing sentence that links to the free assistant roles. Before, the guardrails allowed only the comment while the skills also sent the link. Nothing else in the file, and nothing during the interview.
- Both skills read the guardrails before the first question and carry the three rules that matter from the first answer inline: no personal data in the file, confirmed facts only, never write the example of good text for the user.
- An existing company-context.md (or firma.md) is read first. Update is the default: only the sections that change, edited in place, old passage next to the new one, approval before saving. `Edit` added to `allowed-tools`.
- Setup steps no longer give menu paths from memory. The assistant names the feature and asks the user to check the path in their tool.
- Skill descriptions split by language, so a Polish request picks `company-context-pl` and an English one picks `company-context`.
- `USE-ANYWHERE.md` (both languages): the whole prompt is one code block, so GitHub shows one copy button that copies the prompt. Before, the only button in that area copied the empty file skeleton. A one-line instruction with the raw link sits above the block for assistants that can open web pages. The closing sentence about the roles is now part of the prompt.
- README: a shortened finished file for a fictional firm at the top, a one-line "try it now" instruction, one name (company-context) in the title, and a CI badge. The dated note about Gems in Gemini is gone.
- CI without model calls (`.github/workflows/check.yml`): `sync-skills.mjs --check` plus `scripts/check.mjs` (frontmatter, description length, paths, template headings, guardrail titles and "guardrail N" references, one copy block, version). `evals/README.md` lists scenarios per skill to run by hand.

## 0.2.2 - 2026-10-12

- The interview starts in the language the user wrote in. Before, the rules said "start in English" while the header said "in the user's language", and the assistant had to pick one.
- No example of good text from the user: the line is left out and the assistant never writes one itself. Tone is recorded in the user's own words, not the assistant's characterizations.
- When the file is not in English, the assistant offers to translate the headings.
- Found by running `USE-ANYWHERE.md` end to end on two assistants outside Claude.

## 0.2.1 - 2026-10-10

- Skills renamed to English, branded names: `interview` is now `company-context` (`/company-context:company-context`) and `wywiad-firma` is now `company-context-pl` (`/company-context:company-context-pl`). A generic name such as `interview` clashes with other skills once installed into a shared skills folder.
- Both skills now work when installed on their own, outside the plugin: each carries copies of its guardrails (`references/`) and templates (`assets/`), and refers to them by paths relative to the skill. Before, an agent that installed only the skill folder lost the guardrails and the templates.
- New install path for Codex, Gemini CLI and other agents that read Agent Skills: `npx skills add 30Elevate/company-context --skill company-context` (Polish: `--skill company-context-pl`).
- `scripts/sync-skills.mjs` keeps the copies in step with the source files (`--check` to verify).
- The interview links to the assistant roles on GitHub, because an installed skill does not include the `roles/` folder.

## 0.2.0 - 2026-10-10

- Renamed from firma-md to company-context. GitHub redirects the old repo URL.
- English is now the main language: new interview skill (`/company-context:interview`), portable prompt, guardrails, five assistant roles and four templates (B2B services, e-commerce, SaaS, solo consultant). The interview follows the user's language.
- The Polish edition moved to `pl/`. Its skill keeps the name `wywiad-firma` and now reads templates and guardrails from `pl/`.
- AGENTS.md rewritten for the two-language layout. The Polish skill now lists all five roles.
- Gemini note updated: Google is converting Gems into Skills from 17 November 2026.

## 0.1.0 - 2026-08-13

- First public release as firma-md (Polish).
