---
name: help
description: What the hone plugin is and how to use it — the taste pipeline, the /hone:design and /hone:audit commands with example invocations, and the fix-card loop.
---

Print (lightly adapted to what the user asked) the guide below.

hone — a taste toolkit for shipping apps that don't look or read AI-generated.
Two heavy skills bracket your build; this card is the map.

## Pipeline
idea/spec → **/hone:design** (lock a taste pack) → build (briefs cite the
pack by path) → **/hone:audit** (judge every screen) → fix card → re-audit

## Commands
- `/hone:design "<idea, spec path, or prototype dir>"` — explore 3-5 named
  directions in real HTML/CSS, then LOCK `design/DESIGN-SYSTEM.md` +
  `design/VOICE.md` + a tagged screen inventory. Once per product or rebrand;
  detects an existing pack and offers REBRAND / EVOLVE / abort.
  e.g. `/hone:design "shared-expenses app for flatmates — calm, fair, not bank-cold"`
- `/hone:audit "[url or dir] [focus]"` — inventory every screen/state from
  code, screenshot + axe-scan them all, judge against the taste pack →
  archetype playbooks → rubric, write `audit/UI-SPEC.md` with file:line-pinned
  fixes. Full sweep runs 30-60 min; a scoped pass is quick.
  e.g. `/hone:audit "http://localhost:3000 onboarding funnel"`
- `/hone:help` — this card.

Both heavy skills are manual-invoke only: they cost real time and tokens and
never auto-trigger.

## The fix-card loop
Every audit ends with a paste-ready card: top-5 changes + the spec path +
acceptance checks. Hand it to a build session, then re-run `/hone:audit`
scoped to the touched screens to verify. Keep `audit/GRIPES.md` — one line
per thing bugging you; every line gets an explicit verdict each run.

Reference corpus (loaded by both skills): ${CLAUDE_PLUGIN_ROOT}/skills/audit/references/
— rubric, capture playbook, 15 archetype playbooks, copy system. Example
taste pack: ${CLAUDE_PLUGIN_ROOT}/skills/design/references/example/.
More: README.md at the plugin root.

## Harness fallbacks

On harnesses that load these skills as plain skill dirs (no plugin manifest),
the commands surface as `audit` / `design` / `help` rather than `/hone:*`, and
`${CLAUDE_PLUGIN_ROOT}` means the root of the hone clone. Each heavy skill
ends with its own fallbacks section covering capability substitutions
(command injection, subagents, stop hooks, browser drivers);
the install matrix per harness is in the README.
