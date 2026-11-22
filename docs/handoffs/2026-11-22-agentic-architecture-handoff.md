# Handoff — 2026-11-22 — Agentic Architecture Implementation

> **For the next coding agent:** this document assumes you know nothing about this
> repository or any previous conversation. Follow it literally. Every file path is
> repository-relative and exact. Every command is copy-pasteable. If anything here does
> not match reality, stop and tell the user instead of guessing.
>
> A reusable skill backs this handoff: `.agents/skills/agent-handoff/SKILL.md`.
> It contains templates, references, scripts, and the cross-session memory log.

---

## Current-state addendum (2026-11-22 — overrides the snapshot below)

This handoff was written while PR #2 and PR #3 were open. **Both are now merged.**
Sections 0–1 below are a historical snapshot; run `git status --short --branch` and
`gh pr list --state all` and trust their output over any values in those sections.

Verified true at the time of this addendum:

| Check          | Actual current value                                                                                                              |
| -------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| PR #2          | MERGED (commit `c78fd453b`)                                                                                                       |
| PR #3          | MERGED (commit `495db383b`)                                                                                                       |
| Current branch | `main`, clean, tracking `origin/main`                                                                                             |
| Other branches | none (`unified/make-check-invariants`, `accept/agentic-decisions`, `proposal/agentic-architecture-review` all deleted and pruned) |
| Open PRs       | none                                                                                                                              |
| Skill          | `.agents/skills/agent-handoff/` present on `main`                                                                                 |
| Gates          | `make check` PASS, `make verify` PASS                                                                                             |

The merged PRs delivered docs and a skill only. **ADR-002/003/004 remain Proposed**,
no runtime code exists, and the blocking questions in section 5 still stand. The
append-only source of truth for cross-session state is
`.agents/skills/agent-handoff/memory/session-log.md`.

---

## 0. TL;DR for the next agent

- **Goal of the next session:** implement the first vertical slice of the Agentic Tech
  Stack pilot — a durable, OCaml-owned action runtime that can authorize, start,
  checkpoint, cancel, retry, and resume one repository-indexing task.
- **Current branch (at handoff time):** `proposal/agentic-architecture-review`
- **Base commit:** `3f19e98b6` (`main` when this handoff was written)
- **Blocking user decisions:** ADR-002, ADR-003, ADR-004 are all **Proposed**. You may
  not write runtime code until the user accepts an alternative for each. See section 5.
- **First action to take:** run the command block in section 1, then read section 2 in
  the listed order.

---

## 1. Environment and repository state

On this machine the repository root is:

```
/Users/cazador_the_first/Library/Mobile Documents/com~apple~CloudDocs/gitea/agent-plugins
```

This path is environment-specific. On any other machine, clone
`https://github.com/Cazador0/agent-plugins.git` and work from that clone.

Run this block first (read-only, always safe):

```sh
cd "/Users/cazador_the_first/Library/Mobile Documents/com~apple~CloudDocs/gitea/agent-plugins"
git status --short --branch
git rev-parse --abbrev-ref HEAD
git rev-parse HEAD
git log --oneline -5
git branch -a
git stash list
```

Expected at handoff time:

| Check                | Expected value                                                               |
| -------------------- | ---------------------------------------------------------------------------- |
| Branch               | `proposal/agentic-architecture-review`                                       |
| Working tree         | Clean (nothing staged, modified, or untracked)                               |
| Stashes              | None                                                                         |
| Other local branches | `main`, possibly `accept/agentic-decisions` (empty, no commits)              |
| Open PRs             | PR #2 `proposal/agentic-architecture-review` → `main` (awaiting user review) |

If you see uncommitted files or unexpected branches, report them to the user before
continuing. They are not yours to clean up.

---

## 2. Required reading (in this exact order)

| #   | File (exact repo-relative path)                                         | Why you must read it                                                                                                                                    |
| --- | ----------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | `AGENTS.md`                                                             | Root constitution. Hard invariants: LFS discipline, `make verify` gate, no history rewrites, least privilege, ignore hygiene, licensing, plugin naming. |
| 2   | `.agents/skills/agent-handoff/SKILL.md`                                 | The handoff/resume workflow you are following right now.                                                                                                |
| 3   | `.agents/skills/agent-handoff/references/repository-map.md`             | Where every durable artifact lives and where new files must go.                                                                                         |
| 4   | `.agents/skills/agent-handoff/references/authority-and-rules.md`        | Rule precedence and which decisions always require the user.                                                                                            |
| 5   | `.agents/skills/agent-handoff/references/adr-index.md`                  | ADR statuses, the alternatives on the table, and what each Proposed ADR blocks.                                                                         |
| 6   | `.agents/skills/agent-handoff/references/architecture-context.md`       | Condensed stack: Ollama, Zed/ACP, LiteLLM, vector DB, 18 GB laptop budget, and what is measured vs unmeasured.                                          |
| 7   | `.agents/skills/agent-handoff/notes/junior-agent-checklist.md`          | The 25-step checklist you should execute for this session.                                                                                              |
| 8   | `.agents/skills/agent-handoff/memory/session-log.md` (last two entries) | What previous sessions did and verified.                                                                                                                |
| 9   | `docs/proposals/2026-11-22-agentic-architecture-review.md`              | The full second-pass architecture proposal: decision, design diagram, component inventory, optimized action list.                                       |
| 10  | `docs/decisions/002-authority-and-source-of-truth.md`                   | Proposed. Three authority alternatives.                                                                                                                 |
| 11  | `docs/decisions/003-execution-ownership-and-lifecycle.md`               | Proposed. Three execution-ownership alternatives.                                                                                                       |
| 12  | `docs/decisions/004-host-ownership-and-state-topology.md`               | Proposed. Three host-topology alternatives.                                                                                                             |
| 13  | `docs/decisions/README.md`                                              | ADR conventions: numbering, status values, append-only rule.                                                                                            |
| 14  | `docs/future_technology_stack_profile.md`                               | Full architecture reference. Skim sections 1, 2, 5, 8, 10, 11 (Ollama, Zed, LiteLLM, languages, vector DBs, integrated diagram).                        |
| 15  | `docs/decisions/001-zed-ollama-agent-integration.md`                    | Accepted. Ollama is the only inference engine; do not reintroduce external ACP servers.                                                                 |

After reading, restate to the user in five lines or fewer: the goal, the current branch,
the open decisions, and your first concrete action.

---

## 3. What previous sessions changed (already committed)

| File                                                       | Change                                                                          | Where it landed              |
| ---------------------------------------------------------- | ------------------------------------------------------------------------------- | ---------------------------- |
| `scripts/check.py`                                         | New stdlib-only invariant checker                                               | PR #1, merged                |
| `Makefile`                                                 | Added `make check` target                                                       | PR #1, merged                |
| `.github/workflows/check.yml`                              | New CI workflow, `lfs: false`, `contents: read`                                 | PR #1, merged                |
| `AGENTS.md`                                                | Added `make check` to agent checklist                                           | PR #1, merged                |
| `README.md`                                                | Documented `make check`                                                         | PR #1, merged                |
| `.gitignore`                                               | Added `__pycache__/`, `*.pyc`, transcript-export patterns                       | PR #1, merged                |
| `.claude-designlog-hooks.log`                              | Removed from tracking                                                           | PR #1, merged                |
| `docs/decisions/002-authority-and-source-of-truth.md`      | Created (Proposed)                                                              | Commit `3f19e98b6` on `main` |
| `docs/decisions/003-execution-ownership-and-lifecycle.md`  | Created (Proposed)                                                              | Commit `3f19e98b6` on `main` |
| `docs/decisions/004-host-ownership-and-state-topology.md`  | Created (Proposed)                                                              | Commit `3f19e98b6` on `main` |
| `docs/decisions/README.md`                                 | Index updated with ADR-002/003/004                                              | Commit `3f19e98b6` on `main` |
| `prompt-to-delete.md`                                      | Deleted (transient scratchpad, content preserved in the ADRs)                   | Commit `3f19e98b6` on `main` |
| `docs/proposals/2026-11-22-agentic-architecture-review.md` | Created — the consolidated proposal                                             | PR #2                        |
| `docs/handoffs/2026-11-22-agentic-architecture-handoff.md` | This file                                                                       | PR #2                        |
| `.agents/skills/agent-handoff/**`                          | Reusable handoff skill: references, templates, memory, notes, commands, scripts | PR #2                        |

No runtime code exists yet. There is no `runtime/` directory. You would be creating it.

---

## 4. What is verified vs not verified

| Claim                                             | Status                                           |
| ------------------------------------------------- | ------------------------------------------------ |
| `make check` passes on the handoff branch         | Verified at handoff time                         |
| `make verify` passes on the handoff branch        | Verified at handoff time                         |
| The architecture proposal is approved             | **Not approved.** PR #2 is open for user review. |
| ADR-002/003/004 alternatives are chosen           | **Not chosen.** All three are Proposed.          |
| End-to-end inference through the proposed runtime | **Unmeasured.** Do not claim it works.           |
| Multi-host recovery                               | **Unmeasured.** Do not claim it works.           |
| Large-repository retrieval performance            | **Unmeasured.** Do not claim it works.           |

---

## 5. Open decisions that block implementation — ask verbatim

Ask the user these questions before writing any runtime code, and stop until answered:

1. **ADR-002 (Authority):** "Which alternative do you accept for ADR-002 — 1 (user
   message + decision log wins), 2 (AGENTS.md constitution wins), or 3 (layered
   precedence)? The proposal recommends 3."
2. **ADR-003 (Execution):** "Which alternative do you accept for ADR-003 — 1 (OCaml owns
   durable execution), 2 (Python owns orchestration), or 3 (event-sourced host-neutral)?
   The proposal recommends 1."
3. **ADR-004 (Host topology):** "Which alternative do you accept for ADR-004 — 1 (single
   primary host), 2 (merge-tolerant peers), or 3 (portable external source of truth)?
   The proposal recommends 1."
4. **State location:** "What is the absolute path of the primary state directory on the
   primary host?" (Needed for implementation; do not invent one.)
5. **Toolchain:** "Is OCaml with `dune` and `opam` installed on the primary host? If not,
   may I install them?"

If the user says "leave as Proposed" or does not answer, **do not implement**. Offer
documentation-only work instead (tests for `scripts/check.py`, runbooks, ADR wording
refinements) and confirm that scope with the user.

---

## 6. Implementation plan (only after section 5 is fully answered)

The full rationale and component tables are in
`docs/proposals/2026-11-22-agentic-architecture-review.md`. The steps below are the
execution order. Work on a new branch: `git checkout -b runtime/vertical-slice`.

### Phase 1 — Scaffolding

1. Create `runtime/dune-project`, `runtime/bin/agentctl.ml`, `runtime/lib/state_machine.ml`,
   `runtime/lib/event_log.ml`.
   - Verify: `cd runtime && dune build`
2. Create `runtime/handlers/index_repo.py` (Python task handler stub).
   - Verify: `python3 -m py_compile runtime/handlers/index_repo.py`
3. Add a `runtime` target to the root `Makefile` that runs `dune build` in `runtime/`.
   - Verify: `make runtime`

### Phase 2 — Event log

4. In `runtime/lib/event_log.ml`, implement an append-only JSONL log with fields
   `seq`, `timestamp`, `action_id`, `event_type`, `payload`, `checksum`.
   - Verify: a unit test appends 3 events and reads them back with matching checksums.
5. Implement replay: reduce all events to current action state.
   - Verify: replay of a recorded log equals the live in-memory state.

### Phase 3 — State machine

6. In `runtime/lib/state_machine.ml`, model states `Pending`, `Running`, `Checkpointed`,
   `Completed`, `Failed`, `Cancelled` and transitions `authorize`, `start`, `checkpoint`,
   `complete`, `fail`, `cancel`, `retry`, `resume`. Persist every transition.
   - Verify: unit tests cover each legal transition and reject at least one illegal
     transition (e.g., `start` on a `Completed` action).

### Phase 4 — Handler contract

7. Define a JSON-RPC-over-stdio contract (`initialize`, `run`, `checkpoint`, `cancel`)
   in `runtime/docs/handler-contract.md`.
8. Implement it in `runtime/handlers/index_repo.py` and wire the OCaml core to spawn and
   drive the handler.
   - Verify: one real repository is indexed end-to-end through `agentctl`.

### Phase 5 — CLI and hardening

9. Implement `agentctl authorize|start|status|cancel|retry|resume` in
   `runtime/bin/agentctl.ml`.
   - Verify: cancel stops in-flight handler work; kill -9 of the core followed by
     `resume` recovers from the event log; handler failure + `retry` produces a new
     attempt with a fresh event sequence.

---

## 7. Verification gates (run all before declaring done)

```sh
make check
make verify
make runtime   # only after Phase 1 step 3 exists
```

Plus the per-step verifications in section 6 and the failure-injection checks in
Phase 5 step 9. Never report a gate as passed unless you ran it and saw it pass.

## 8. Definition of done

- [ ] One repository-indexing action runs authorize → start → checkpoint → complete.
- [ ] Cancel stops in-flight work.
- [ ] Kill-and-resume recovers from the event log.
- [ ] Failure + retry produces a new, correctly-sequenced attempt.
- [ ] `make check` and `make verify` pass.
- [ ] A PR is open with a status note using
      `.agents/skills/agent-handoff/templates/session-status.md`.
- [ ] `.agents/skills/agent-handoff/memory/session-log.md` has a new entry.

## 9. Stop conditions — ask the user instead of proceeding

- You need to change any ADR status.
- A new runtime, external service, or cloud integration seems necessary.
- A file listed here does not exist at its stated path.
- A verification gate fails and you cannot root-cause it in two focused attempts.
- You are about to delete data, rewrite history, force-push, or commit a >1 MB file.
- The user's answers in section 5 contradict the proposal's recommendations and you are
  unsure how to adapt the plan.

## 10. End-of-session instructions

1. Run `bash .agents/skills/agent-handoff/scripts/verify-session.sh`.
2. Append to `.agents/skills/agent-handoff/memory/session-log.md` using the format at
   the top of that file.
3. If work is incomplete, create the next handoff:
   `bash .agents/skills/agent-handoff/scripts/new-handoff.sh agentic-runtime-cont`
   and fill in every section.
4. Final message to the user: what changed (exact paths), what was verified, what is
   open, and the next step as a question.
