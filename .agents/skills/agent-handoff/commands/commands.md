# Commands — Copy-Paste Blocks

Every block assumes the repository root as working directory. On this machine:

```sh
cd "/Users/cazador_the_first/Library/Mobile Documents/com~apple~CloudDocs/gitea/agent-plugins"
```

(The path is environment-specific. On another machine, clone
`https://github.com/Cazador0/agent-plugins.git` and `cd` into that clone instead.)

## Session start (read-only, safe to run always)

```sh
git status --short --branch
git rev-parse --abbrev-ref HEAD
git rev-parse HEAD
git log --oneline -10
git branch -a
git stash list
ls docs/decisions docs/proposals docs/handoffs
tail -60 .agents/skills/agent-handoff/memory/session-log.md
```

What to look for:

- Any `??` entries are untracked files someone left behind. Report them to the user
  before doing anything else.
- `M`/`D` entries are uncommitted modifications. They are not yours; do not revert them.
- Branch names other than `main` may hold unmerged work. Check with
  `git log origin/main..<branch> --oneline`.

## Find unmerged work across all branches

```sh
git fetch --prune origin
git log --oneline --graph --all --decorate -20
git branch -a --no-merged origin/main
```

## List every untracked item (respecting .gitignore)

```sh
git ls-files --others --exclude-standard
```

## Check for untracked files over 1 MB (must be LFS-covered before staging)

```sh
git ls-files --others --exclude-standard -z \
  | xargs -0 -I{} sh -c 'test -f "{}" && du -k "{}"' \
  | awk '$1 > 1024'
```

If anything prints, either add the path to `.gitattributes` (LFS) before `git add`, or
leave the file uncommitted and tell the user.

## Verification gates

```sh
make check
make verify
```

Expected tail of `make check`: `Summary: PASS  (0 violation(s))`.
Expected tail of `make verify`: `==> Verified: all NN LFS files have real content.`

Or run both plus a git summary in one step:

```sh
bash .agents/skills/agent-handoff/scripts/verify-session.sh
```

## Create a handoff

```sh
bash .agents/skills/agent-handoff/scripts/new-handoff.sh my-topic
# opens nothing; creates docs/handoffs/YYYY-MM-DD-my-topic.md from the template
```

## Create an ADR

```sh
bash .agents/skills/agent-handoff/scripts/new-adr.sh my-decision
# creates docs/decisions/NNN-my-decision.md and appends to the index table
```

## Commit and open a PR

```sh
git checkout -b <type>/<slug>          # e.g. runtime/vertical-slice
git add -A
git commit -m "type(scope): summary"   # add a body listing files and reasons
git push -u origin <type>/<slug>
gh pr create --title "<title>" --body "<what changed + verification results>" --base main
```

Leave the PR open for user review unless the user explicitly asks you to merge.

## Post-merge cleanup (only after the user confirms the merge)

```sh
git checkout main
git pull origin main
git fetch --prune origin
git branch -d <merged-branch>
```

If `git push origin --delete <merged-branch>` fails with "remote ref does not exist",
that is fine — GitHub already deleted it. `git fetch --prune` removes the local
tracking ref.

## End of session

```sh
git status --short --branch
# append to .agents/skills/agent-handoff/memory/session-log.md
# if incomplete: bash .agents/skills/agent-handoff/scripts/new-handoff.sh <next-topic>
```
