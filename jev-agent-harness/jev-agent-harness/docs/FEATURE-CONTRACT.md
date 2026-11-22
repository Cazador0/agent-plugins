# Feature contract

Objective: every adopted coding workflow uses one success-criteria contract and an evidence-bound handoff between Lead, Implementation and independent Review.

Authority: user request, October 28, 2026. Workflow boundaries follow the project's accepted factory policy, decision D-a64e2dce216900d9efa3da5e. Native Zed remains an optional client. This deliverable does not deploy factory runtimes or migrate SCM.

## Requirements and planned verification

| ID | Required behavior | Task | Code / contract | Verification |
|---|---|---|---|---|
| FR-001 | Exactly four numeric, time-bounded outcomes; technology-independent wording | T001 | contracts and canonical templates | malformed/valid contract tests |
| FR-002 | Q4 and Q16 answers, evidence and explicit owner confirmation; no invented confirmation | T002 | controller confirmation | missing/stale approval tests |
| FR-003 | Every story has problem, goals, objectives, plan, traced tasks and Given/When/Then scenarios | T001 | story schema | coverage and dependency tests |
| FR-004 | Discover all configured breakdown skills, assess applicability, bind usage evidence; explicit fallback if none | T003 | skill inventory and readiness gate | discovery, mutation, missing-use tests |
| FR-005 | Fixed typed Jev questions and bounded local-model advice; only deterministic code transitions | T004 | model adapters and gate | mocked HTTP, refusal, stale and invalid-result tests |
| FR-006 | Record actual checks; bind handoff to clean base/head, artifact hashes and story revision | T005 | controller evidence store | end-to-end temporary Git repository |
| FR-007 | Separate review session, independently executed checks, all scenarios and fixed revision | T005 | review gate | self-review and stale-evidence rejection |
| FR-008 | CLI, MCP tools/resources/prompts, host instructions and CI adoption guide | T006 | cli, mcp, integrations | subprocess protocol and CLI tests |

## Execution plan

1. T001: implement canonical success-criteria template, story schema, linting and Markdown rendering.
2. T002: implement external controller state, operator confirmation and revision binding.
3. T003: discover installed `/breakdown-*` capabilities without executing them; validate recorded applicability and evidence. None are installed in this build environment; use this explicit task list.
4. T004: implement fixed, bounded communication contracts and optional providers with no automatic retries.
5. T005: implement atomic workflow claims, check execution, implementation handoff and independent review.
6. T006: expose portable interfaces, demonstrate in temporary repositories, test rejection paths, package source and next-session review instructions.

These tasks describe software implementation. They are not the user's four confirmed product outcomes. Example outcomes remain proposals until the operator records actual confirmation.

## Scope and limitations

Enforcement applies to work entering the controller and repositories whose CI requires its gates. Instructions alone cannot force every unrelated agent to comply. No arbitrary model-generated command, policy edit, owner confirmation, merge or deployment tool is exposed to agents. Local model communication is advisory. Jev semantics can add a required gate after operator configuration; outages or malformed responses block that gate.

Q4 and Q16 are opaque references until their real questions/answers are supplied. The implementation preserves them without redefining them. This project creates no personal skill and claims no live provider or Mac benchmark validation.
