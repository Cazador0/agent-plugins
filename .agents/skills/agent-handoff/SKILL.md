---
name: agent-handoff
description: Create, validate, and resume production-grade coding-agent session handoffs in the agent-plugins repository. Use when starting a session from a handoff document, writing a handoff for the next session, creating ADR/proposal artifacts tied to a handoff, or when the user asks for a session status note, decision record, or implementation prompt for a future agent.
---

# Agent Handoff

You are operating in the `agent-plugins` repository. This skill exists so that no
session context is ever lost between coding agents. Your job is to make the next
agent's work trivial to start and safe to complete.

## When to use this skill

Activate this skill whenever any of these are true:

1. The user hands you a file in `docs/handoffs/` and expects you to resume work.
2. You are about to end a session that produced or changed code, docs, or decisions.
3. The user asks for a handoff, status note, ADR, proposal, or "prompt for the next agent".
4. You are unsure what authority governs a requirement (see `references/authority-and-rules.md`).

## Non-negotiable rules

1. **Never require inference.** Every file you reference must be named by its exact
   repository-relative path. Every command must be copy-pasteable. If the next agent
   would have to guess, your handoff is not done.
2. **Never change an ADR status** (`Proposed` → `Accepted`, etc.) without an explicit,
   quoted user approval in the current session. Record the approval verbatim in the ADR
   or session log.
3. **Never rewrite git history.** Forward commits only. No rebase, no amend of pushed
   commits, no force-push to `main`.
4. **Never commit secrets, tokens, or machine-specific absolute paths into source code.**
   Absolute paths are allowed inside handoff *documentation* only, and must be marked
   as environment-specific.
5. **Run the gates before declaring done.** `make check` and `make verify` must both
   pass. See `commands/commands.md`.

## Standard workflows

### Workflow A — Resume from a handoff (you are the incoming agent)

1. Read the handoff file the user gave you, top to bottom. Do not skim.
2. Run the "Session start" command block from `commands/commands.md`.
3. Read every file in the handoff's "Required reading" list, in the order listed.
   The canonical repository map is `references/repository-map.md` in this skill.
4. Restate to the user, in 5 lines or fewer: the goal, the current branch, the open
   decisions, and the first concrete action you will take.
5. If the handoff lists pre-implementation questions, ask them verbatim and stop
   until the user answers. Do not implement on unanswered questions.
6. Execute the handoff's implementation plan in order. After each step, run the
   verification command the step specifies.

### Workflow B — Write a handoff (you are the outgoing agent)

1. Run `scripts/new-handoff.sh <slug>` from the repository root. It creates a dated
   file in `docs/handoffs/` from `templates/handoff.md`.
2. Fill in **every** section of the template. Delete nothing. If a section is empty,
   write `None` and one sentence explaining why.
3. Required content, in order:
   - Exact branch name and base commit SHA (get them from `git rev-parse --abbrev-ref HEAD`
     and `git rev-parse HEAD`).
   - Full list of files you created or modified, each with a one-line description.
   - Full "Required reading" list for the next agent, in reading order.
   - Pre-implementation questions that block coding, written as direct questions.
   - Numbered implementation steps, each with the exact file paths to create or edit
     and the exact command that verifies the step.
   - Verification gates (copy the block from `commands/commands.md`).
   - Definition of done as checkboxes.
4. Append an entry to `memory/session-log.md` using the format in that file.
5. Run `scripts/verify-session.sh`. Both gates must pass.
6. Commit the handoff on a feature branch and open a pull request, unless the user
   explicitly asked for a direct commit to `main`.

### Workflow C — Create an ADR

1. Run `scripts/new-adr.sh <slug>` from the repository root. It creates the next
   numbered file in `docs/decisions/` from `templates/adr.md` and updates the index
   table in `docs/decisions/README.md`.
2. New ADRs always start as `Status: Proposed`.
3. Link the ADR from the handoff or proposal that motivated it.
4. Follow `docs/decisions/README.md` conventions exactly: never edit an Accepted ADR;
   supersede it with a new ADR instead.

### Workflow D — Record session memory

After any session that changed files, append to `memory/session-log.md`:

- Date, branch, commit SHA.
- What changed (file paths).
- What was verified (exact commands and results).
- What is open (unanswered questions, unmerged PRs, Proposed ADRs).

This log is the durable cross-session memory. Do not store memory in chat only.

## Supporting files in this skill

| Path | What it contains |
|---|---|
| `references/repository-map.md` | Every directory and durable artifact in the repo, with paths. |
| `references/authority-and-rules.md` | Governance, precedence, and hard invariants from `AGENTS.md`. |
| `references/adr-index.md` | Current ADRs, their status, and what each one blocks. |
| `references/architecture-context.md` | Condensed stack profile and where to read the full version. |
| `templates/handoff.md` | The mandatory handoff structure. |
| `templates/adr.md` | The mandatory ADR structure. |
| `templates/proposal.md` | Structure for multi-ADR architecture proposals. |
| `templates/session-status.md` | Short status note for PR descriptions and chat. |
| `memory/session-log.md` | Append-only cross-session log. |
| `memory/README.md` | How memory works and what belongs in it. |
| `notes/junior-agent-checklist.md` | Step-by-step checklist for an agent that needs full guidance. |
| `notes/common-failures.md` | Mistakes previous sessions made and how to avoid them. |
| `commands/commands.md` | Copy-paste command blocks for session start, verification, and PR creation. |
| `scripts/new-handoff.sh` | Generates a dated handoff from the template. |
| `scripts/new-adr.sh` | Generates the next numbered ADR and updates the index. |
| `scripts/verify-session.sh` | Runs `make check`, `make verify`, and prints git state. |

## Definition of a good handoff

A handoff is good only if a brand-new agent, with no memory of this conversation,
can do all of the following without asking you a single clarifying question about
repository layout:

1. Find every relevant file by exact path.
2. Reproduce the current git state with the commands you provided.
3. Know which decisions are settled and which still need user approval.
4. Execute the next implementation step and verify it.
5. Know exactly when to stop and ask the user instead of proceeding.
