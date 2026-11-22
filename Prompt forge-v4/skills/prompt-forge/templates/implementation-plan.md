---
template: implementation-plan
version: 1.0.0
artifact: implementation-plan.md, an ordered, checkable plan a coding agent can execute
use_when: work spans several steps or files and needs agreed order, checks and a rollback
variables: [FEATURE, OWNER, TARGET_DATE, REPO_PATH]
---

## How to use
Fill the goal and the non-goals first: they bound every step. Each step must be small enough to verify on its own. Delete this section and the checklist before handing the plan to an agent.

# Plan: {{FEATURE}}
**Owner**: {{OWNER}} · **Target**: {{TARGET_DATE}} · **Repo**: `{{REPO_PATH}}` · **Version**: 1.0.0

## Goal
<one sentence: the outcome when this plan is done>

## Non-goals
- <what this plan deliberately does not do>

## Constraints
- <limit>, because <reason>

## Steps
| # | Step | Files | Verify with | Depends on |
|---|---|---|---|---|
| 1 | <one change> | <paths> | <command or check, with expected result> | — |

## Decisions
| Decision | Options | Chosen | Why |
|---|---|---|---|
| <choice> | A / B | A | <reason> |

## Risks and rollback
| Risk | Signal | Rollback |
|---|---|---|
| <what could break> | <how you'd notice> | <exact undo> |

## Done when
- [ ] <observable condition>

## Before you hand back
- [ ] Every step has a "Verify with" check and an expected result
- [ ] Steps are ordered so each one's dependencies come first
- [ ] Every risk has a rollback
- [ ] Non-goals are listed, or "none"
