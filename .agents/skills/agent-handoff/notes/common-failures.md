# Common Failures and How to Avoid Them

Real failures from this repository's history and from this skill's design intent.

## 1. Committing a large file without LFS coverage

**What happened / risk:** `.gitattributes` enumerates exact paths. A new >1 MB file is
silently committed as a raw blob, bloating history on a metered-LFS private repo.

**Prevention:** Before `git add`, run the large-file check in
`notes/junior-agent-checklist.md` step 19. If a file is over 1 MB, add its exact path to
`.gitattributes` first, or do not commit it.

## 2. Treating session transcripts as source code

**What happened:** Conversation exports (`aaThreadHistory/`,
`hy4-agent-plugin-thread-history-*.md`) accumulated in the working tree. One was 1.4 MB
and failed `make check`. They were records of prior sessions, not deliverables.

**Prevention:** Transcripts are gitignored. Never commit them. Put durable outcomes in
`docs/decisions/`, `docs/proposals/`, `docs/handoffs/`, and `memory/session-log.md`.

## 3. Assuming a merged PR's branch still exists on the remote

**What happened:** After PR #1 merged, GitHub auto-deleted the remote branch.
`git push origin --delete <branch>` failed with "remote ref does not exist".

**Prevention:** After a merge, run `git fetch --prune origin` and then delete the local
branch. Treat a missing remote ref as already-cleaned-up, not as an error to fix by
force.

## 4. Ending a session with uncommitted work and no handoff

**What happened:** The entire `make check` enforcement slice sat uncommitted in the
working tree across sessions. Only a transcript export preserved the context.

**Prevention:** `AGENTS.md` requires a durable handoff artifact every session. Use
`scripts/new-handoff.sh` and append to `memory/session-log.md`. Uncommitted work without
a handoff is considered lost work.

## 5. Deleting an Accepted ADR's wording during "cleanup"

**Risk:** ADRs are append-only. Editing an Accepted ADR rewrites the decision record.

**Prevention:** To change an accepted decision, create a new ADR with
`Supersedes: ADR-NNN` and link both ways. Never edit the Accepted body.

## 6. Making a product decision "to keep things moving"

**Risk:** An agent picks an ADR alternative without user approval, and the choice
silently becomes load-bearing for later code.

**Prevention:** Proposed ADRs are blockers, not suggestions. Ask the user, quote the
answer in the session log, and only then update the ADR.

## 7. Running third-party plugin code to "see what it does"

**Risk:** Plugin scripts/hooks/MCP servers in this catalog are untrusted third-party
code. Running them with live credentials can leak secrets or mutate state.

**Prevention:** Read plugin files statically. If behavior must be observed, ask the user
for a sandboxed, credential-free environment first.

## 8. Declaring done without running the gates

**Risk:** `make check` catches uncovered large blobs, duplicate plugin families, broken
JSON manifests, and tracked junk. Skipping it lets all four regress.

**Prevention:** `scripts/verify-session.sh` runs both gates and prints git state. Run it
before every commit and before every final summary. Never write "PASS" you did not see.
