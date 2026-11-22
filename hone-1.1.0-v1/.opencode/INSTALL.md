# Installing hone skills in OpenCode

OpenCode discovers skills by filesystem convention; there is no install
command. From a clone of this repo (clone URL in the README), symlink (or
copy) each skill into the global skills dir:

    ln -s "$(pwd)/hone/skills/audit"  ~/.config/opencode/skills/audit
    ln -s "$(pwd)/hone/skills/design" ~/.config/opencode/skills/design
    ln -s "$(pwd)/hone/skills/help"   ~/.config/opencode/skills/help

Project-local alternative: link into `<project>/.opencode/skills/` instead.

OpenCode also scans `~/.agents/skills/` (global) and project
`.agents/skills/`, among other conventional skill dirs — so if you already
linked these skills into `~/.agents/skills/` for Codex CLI, OpenCode picks
them up with no extra step.

Compatibility: a skill's dir name must equal its frontmatter `name` — keep
the symlink names `audit`, `design`, `help` exactly.

Update: `git pull` in the clone; symlinks stay fresh.
