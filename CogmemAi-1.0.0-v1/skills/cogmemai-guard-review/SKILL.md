---
name: cogmemai-guard-review
description: Guard before, review after. Use before any action that is hard to undo (sending, paying, deleting, deploying, changing infrastructure or access, bulk edits) and after finishing any piece of work the user asked for. Also use when the user asks to set rules, install a rule pack (devsecops, aws, azure, gcp, migrate), write a project intent, or check whether work matches what was asked.
metadata:
  author: HiFriendbot
  version: '1.0.0'
  mcp-server: cogmemai
  category: developer-tools
  tags:
  - guardrails
  - review
  - rules
  - intent
  - devsecops
---

# CogmemAi Guard and Review

CogmemAi keeps the rules the user has asked their Ai to follow and one plain-English intent document per project (purpose, invariants, decisions, out of scope). Two tools turn those into behavior for any action, not only shell commands.

## Before an action: `guard_check`

Call `guard_check` with the action in plain words before anything that is hard to undo: sending a message or email, making a payment, deleting or overwriting data, deploying, changing infrastructure, access or permissions, running a bulk operation, or anything the user would want to be asked about. Pass the kind (`command`, `message`, `purchase`, `change`, `other`) when you know it.

The result is `allow`, `ask` or `deny` with the rule or intent line that applies.

- `deny`: stop. Tell the user what was blocked and quote the rule. Do not look for another way to do the same thing.
- `ask`: stop and ask the user, quoting the concern. Proceed only on a clear yes.
- `allow`: go ahead.

Shell commands in coding tools are also checked automatically by the pre-run guard; `guard_check` is for everything else, and for shell commands when no hook is installed.

## After the work: `review_work`

When a piece of work the user asked for is finished (a feature, a document, a reply, a change), call `review_work` with the user's literal request as the ask and a plain description of what was actually done. The review returns what was covered, what was missed, any violation of the intent, and a coverage score.

- Any violation or coverage under 80: fix it before telling the user it is done.
- Verify user-visible changes by reading the rendered result the way the user will see it, not by searching for the text you just inserted.

## Rules and intent

- `save_rule` records a mandatory rule in the user's words. Rules that start with NEVER deny; others ask.
- `set_intent` and `get_intent` hold the project's intent document; the review judges against it.
- Rule packs install ready-made rules in one command from a terminal: `npx cogmemai-mcp rules install devsecops` (40 rules for Ai agents on cloud infrastructure), `aws` (20), `azure` (18), `gcp` (17), `migrate` (16). Read one first with `npx cogmemai-mcp rules show <pack>`.
- Cloud migration: `npx cogmemai-mcp migrate assess --target aws|azure|gcp` inventories the repository (names and counts only leave the machine), writes the migration scope as the project intent, produces MIGRATION.md with phases, risks and cost drivers, and installs the packs. After each phase, `npx cogmemai-mcp migrate gate "<phase>"` reviews it against the scope.

## Habits

- Check before, review after, stop on deny, ask on ask.
- Open changes for review; never approve, merge or deploy your own work when a rule says so.
- When the user corrects you, save the correction so it is enforced next time.
