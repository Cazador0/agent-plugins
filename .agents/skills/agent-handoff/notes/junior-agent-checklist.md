# Junior Agent Checklist

Follow this literally. It assumes you know nothing about this repository or the previous
conversation. If any step's expected result does not match reality, stop and tell the
user — do not improvise.

## Phase 0 — Orient (5 minutes, no edits)

- [ ] 1. Confirm your working directory is the repository root:
      `pwd` should end in `agent-plugins`.
- [ ] 2. Run `git status --short --branch`. Write down the branch name and every listed
      file. These are someone else's uncommitted changes; do not overwrite them.
- [ ] 3. Read `AGENTS.md` fully.
- [ ] 4. Read the handoff file the user gave you, fully.
- [ ] 5. Read `.agents/skills/agent-handoff/references/repository-map.md`.
- [ ] 6. Read `.agents/skills/agent-handoff/references/adr-index.md`.
- [ ] 7. Read the last two entries of `.agents/skills/agent-handoff/memory/session-log.md`.
- [ ] 8. Read every file in the handoff's "Required reading" list, in order.

## Phase 1 — Confirm before coding

- [ ] 9. Restate to the user in ≤5 lines: goal, branch, open decisions, first action.
- [ ] 10. Ask every question in the handoff's "Open decisions" section verbatim.
- [ ] 11. Wait for answers. Do not write implementation code until every blocking
       question is answered. (Reading files and running read-only commands is fine.)

## Phase 2 — Implement

- [ ] 12. Create a feature branch if the handoff says to: `git checkout -b <name>`.
- [ ] 13. Execute implementation steps in the handoff's numbered order.
- [ ] 14. After each step, run that step's `Verify:` command. If it fails, fix the root
       cause before moving on. Maximum two focused attempts per failure, then report.
- [ ] 15. Keep changes minimal. Do not reformat, rename, or "improve" files outside
       the step's stated paths.

## Phase 3 — Verify

- [ ] 16. Run `make check`. It must print `Summary: PASS`.
- [ ] 17. Run `make verify`. It must print `Verified: all 78 LFS files have real content.`
      (The count may grow over time; the word "Verified" and a zero-failure exit are
      what matter.)
- [ ] 18. Run `git status --short`. Every remaining entry must be intentional and listed
      in your handoff/status note.
- [ ] 19. Check for large files before staging:
      `git ls-files --others --exclude-standard -z | xargs -0 -I{} sh -c 'test -f "{}" && du -k "{}"' | awk '$1 > 1024'`
      If anything prints, add it to `.gitattributes` before `git add`, or do not commit it.

## Phase 4 — Deliver

- [ ] 20. `git add -A` (only after step 19 is clean), then commit with a conventional
       message: `type(scope): summary` plus a body listing what changed and why.
- [ ] 21. Push: `git push -u origin <branch>`.
- [ ] 22. Open a PR:
       `gh pr create --title "<title>" --body "<summary + verification results>" --base main`
- [ ] 23. Append your session entry to
       `.agents/skills/agent-handoff/memory/session-log.md`.
- [ ] 24. If work is incomplete, write the next handoff using
       `.agents/skills/agent-handoff/scripts/new-handoff.sh <slug>`.
- [ ] 25. Give the user a short final message: what changed, exact file paths, what was
       verified, and what remains open. Offer the next step as a question.

## Things you must never do

- Force-push, rebase published commits, or amend pushed commits.
- Change an ADR from Proposed to Accepted without quoted user approval.
- Commit secrets, tokens, `.DS_Store`, `__pycache__`, or session transcripts.
- Execute third-party plugin scripts/hooks with live credentials.
- Claim a verification passed if you did not run it and see it pass.
- Guess a file path. If unsure, find it with `git ls-files | grep <pattern>` or ask.
