---
name: managing-development-branches
description: Covers the full lifecycle of a development branch — creating an isolated git worktree with systematic safety checks, resolving an in-progress merge/rebase conflict by intent, and closing out a finished branch (merge/PR/cleanup). Use when starting feature work that needs isolation from current branch, when `git status` shows unmerged paths or a merge/rebase is stuck on conflicts, or when implementation is complete and all tests pass and you need to decide how to integrate the work.
---

# Managing Development Branches

Three phases of one lifecycle: **Setup** (isolate a workspace before starting), **Conflicts** (resolve one if it comes up mid-work), **Closure** (integrate and clean up once done).

## Setup

### When to Activate
- After design approval and before writing implementation plans
- Before executing tasks with parallel agent dispatching
- Any time an isolated workspace for a new branch is required

Announce: "I'm setting up an isolated workspace for this branch."

### The Process

#### Step 1: Directory Selection
Follow this priority order:
1. Check for existing `.worktrees/` directory (preferred/hidden)
2. Check for existing `worktrees/` directory
3. Check CLAUDE.md / GEMINI.md / AGENTS.md for directory preference
4. If none found, ask user to choose:
   - `.worktrees/` (project-local)
   - `~/.config/sixth-sense/worktrees/<project-name>/` (global location)

#### Step 2: Safety Verification
Verify the worktree directory is included in `.gitignore`:
- **Why critical:** Prevents accidentally committing worktree contents to the repository
- **If not ignored:** Add the path to `.gitignore`, commit the change, then proceed

#### Step 2b: Uncommitted Work Check
A worktree branches from the last **commit** on the source branch, not from the current working tree — any uncommitted or staged changes are invisible to it. Run `git status --short`:
- **Clean:** proceed.
- **Dirty:** stop and ask the user whether to commit (even a temporary WIP commit) or `git stash push -u` before creating the worktree. Do not silently proceed — a worktree created while changes sit uncommitted branches from a stale snapshot, and anything built inside it may come back unmergeable with the work still sitting in the original tree.

#### Step 3: Create the Worktree
```bash
git worktree add "$path" -b "$BRANCH_NAME"
cd "$path"
```
If permission error occurs due to sandbox restrictions, fall back to working in the current directory.

**If this worktree will be handed to a `claude agents` background session** (not the in-session `Agent` tool — a separate CLI mechanism): that session auto-commits, pushes, and opens a draft PR on its own at completion by default, without stopping to ask. Say this explicitly before handing off, and confirm with the user first if an unconfirmed push/PR is not what they want — the default silently overrides the "always confirm before push" discipline this project otherwise follows.

#### Step 4: Project Setup
Auto-detect project files and run appropriate dependency installation:
- **Java/Gradle:** `build.gradle` / `build.gradle.kts` → `./gradlew build`
- **Node.js:** `package.json` → `npm install`
- **Python:** `requirements.txt` / `pyproject.toml` → `pip install -r requirements.txt` or `poetry install`
- **Untracked project state:** if `.sixth-sense/` exists in the original working directory, copy it into the new worktree. It's untracked by design (per-project state, not shared history), so `git worktree add` does not bring it along on its own — skipping this silently resets `specifying-and-implementing`'s Heavy Workflow ledger (`.sixth-sense/progress.md`) to "fresh start" and loses track of which tasks are already done.

#### Step 5: Verify Baseline
Run the project's test suite to establish a clean baseline:
- **Java:** `./gradlew test`
- **Node.js:** `npm test`
- **If tests pass:** Report workspace is ready
- **If tests fail:** Report failures and ask for instructions

### Completion
When work is finished, move to the **Closure** section below.

## Conflicts

### The Rule
Never `git merge --abort` or `git rebase --abort` to make a conflict disappear — that discards work instead of resolving it. Always resolve every hunk; if one is genuinely ambiguous, stop and ask the user rather than guessing or aborting.

### Steps

#### 1. See the current state
`git status` for the unmerged paths. `git log --oneline --graph` (or, mid-merge, `git log HEAD...MERGE_HEAD`) for what actually diverged and why.

#### 2. Find the primary source for each conflicting hunk
Read both sides' commit messages and the full diff each side introduced — not just the conflict markers in isolation. Understand what each side was trying to do before touching a single line. If `CONTEXT.md`/an ADR exists (see `domain-modeling`), check whether either side's intent is already recorded there — it can settle which change is stale.

#### 3. Resolve each hunk by intent
Preserve both changes where they're compatible. Where they're genuinely incompatible, keep the one matching the merge's actual goal (the branch being merged in, or the target being rebased onto) and leave a one-line note — commit message or inline comment — on the trade-off you made. Never invent new behavior neither side wrote, just to make a hunk go away.

#### 4. Run the project's checks
Typecheck, then tests, then format/lint, per the conventions `crossroad-stack` already routes to for this project's stack. Fix anything the resolution itself broke before moving on.

#### 5. Finish
Stage everything and commit (merge), or continue the rebase until every commit has been replayed. If checks fail only after everything's finished, that's a `diagnosing-bugs` case — not a reason to go back and `--abort`.

## Closure

### Core Principle
Verify tests → Present options → Execute choice → Clean up.

### The Process

#### Step 1: Verify Tests
Before presenting any options, verify that all tests pass:
- **Java:** `./gradlew test`
- **Node.js/Angular:** `npm test` / `ng test`
- Apply `verification-before-completion` — evidence before claims.

Passing the suite is not the same as covering the paths that actually break. If the project has a release-gate or QA checklist (e.g. `QA_BEFORE_RELEASES.md`, a "known regressions" doc, a CONTRIBUTING.md testing section) that names specific historically-fragile areas, exercise those explicitly — a green generic suite can still miss a path that has regressed before. If no such document exists but this session touched an area that has broken before (per CONTEXT.md/ADRs, git history, or the user), call that out before presenting options rather than assuming the generic suite covers it.

#### Step 2: Present Options
Once tests are verified, present the following structured options to the user:
1. **Merge to main:** Direct merge for simple changes.
2. **Create PR:** Open a pull request for team review.
3. **Keep branch:** Preserve the current branch and worktree for later work.

Don't list branch/worktree removal as a fourth peer option here — it destroys work that Step 1 just verified as passing, and a bare numbered choice next to "Merge"/"Create PR" makes it read as no heavier than the other two. It's an explicit-request-only path (below), not a default menu item.

#### Step 3: Execute Choice
Systematically handle the workflow chosen by the user, ensuring all necessary git operations are completed.

**Create PR**: the description is not a diff summary — a reviewer can already see the diff. Include: what this changes and why (one or two sentences), a link/reference to the spec or issue it implements if one exists, and the verification evidence (test suite result, not "tests pass" unsubstantiated — same evidence-before-claims bar as `verification-before-completion`). Skip a section entirely rather than filling it with "N/A" or restating the title.

**Remove branch/worktree (only if the user explicitly asks — "delete this branch," "clean up the worktree," or equivalent):** before running any destructive git command, state exactly what will be destroyed — branch name, worktree path, and whether it holds any commit not already present on another branch/remote — and get an explicit yes to that specific statement. A generic "clean up" earlier in the conversation is not standing consent for this step; silence isn't either.

#### Step 4: Cleanup Artifacts
After executing the chosen option, ask if the user wants to remove any artifacts created during the session (e.g., plans, specs, or `.bak` files).
