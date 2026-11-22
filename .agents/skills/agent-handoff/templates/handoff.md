# Handoff — <YYYY-MM-DD> — <short slug>

> Template usage: replace every `<placeholder>`. Do not delete sections. If a section
> does not apply, write `None` plus one sentence explaining why. The next agent must be
> able to work from this file without seeing your chat history.

## 0. TL;DR for the next agent

- **Goal of the next session:** <one sentence>
- **Current branch:** `<branch-name>`
- **Base commit:** `<full SHA of main or base branch>`
- **Blocking user decisions:** <list, or `None`>
- **First action to take:** <exact command or file to read>

## 1. Environment and repository state

Run these commands first and confirm your output matches:

```sh
cd <absolute repo path on this machine>
git status --short --branch
git rev-parse --abbrev-ref HEAD
git rev-parse HEAD
git log --oneline -5
```

Expected at handoff time:

| Check | Expected value |
|---|---|
| Branch | `<branch>` |
| HEAD | `<SHA>` |
| Working tree | `<clean / list of uncommitted files>` |
| Untracked files | `<list or None>` |
| Open PRs | `<list with URLs or None>` |

Environment-specific notes (do not treat as portable): <machine, OS, tool versions that
matter, or `None`>

## 2. Required reading (in this order)

1. `AGENTS.md` — root constitution and hard invariants.
2. `.agents/skills/agent-handoff/references/repository-map.md` — where everything lives.
3. `.agents/skills/agent-handoff/references/adr-index.md` — decision status and blockers.
4. <additional files, one per line, with exact repo-relative paths and why to read them>

## 3. What this session changed

| File (exact repo-relative path) | Change | Why |
|---|---|---|
| <path> | <created/modified/deleted> | <one line> |

Commits produced this session: <SHAs + one-line messages, or `None`>

## 4. What is verified

| Command | Result | Notes |
|---|---|---|
| `make check` | <PASS/FAIL> | <summary line> |
| `make verify` | <PASS/FAIL> | <summary line> |
| <any other command> | <result> | <notes> |

Not verified (be explicit): <list, e.g. "CI has not run yet", "no runtime tests exist">

## 5. Open decisions that block implementation

Ask the user these verbatim before writing code. Do not proceed while any are unanswered.

1. <question 1>
2. <question 2>

## 6. Implementation plan for the next session

For each step: exact files to create/edit, and the command that proves the step worked.

1. **<Step name>**
   - Create/edit: `<path(s)>`
   - Do: <precise instruction>
   - Verify: `<command>`
2. **<Step name>**
   - Create/edit: `<path(s)>`
   - Do: <precise instruction>
   - Verify: `<command>`

## 7. Verification gates (run all before declaring done)

```sh
make check
make verify
```

Plus task-specific checks: <list, or `None`>

## 8. Definition of done

- [ ] <checkbox 1>
- [ ] <checkbox 2>
- [ ] `make check` and `make verify` pass.
- [ ] A new handoff or status note records the outcome.

## 9. Stop conditions — when to ask the user instead of proceeding

- Any ADR status change is required.
- A new runtime, external service, or cloud integration seems necessary.
- A file you were told to edit does not exist at the stated path.
- A verification gate fails for a reason you cannot root-cause in two attempts.
- You are about to delete data, rewrite history, or force-push.

## 10. End-of-session instructions for the next agent

1. Append to `.agents/skills/agent-handoff/memory/session-log.md`.
2. If work is incomplete, generate the next handoff with
   `.agents/skills/agent-handoff/scripts/new-handoff.sh <slug>` and fill it in fully.
3. Leave the working tree either clean or with every uncommitted file listed in the
   new handoff's section 1.
