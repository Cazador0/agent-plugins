# Universal Zed Agent Bootstrap (macOS/Linux/WSL)

A *single global install* for **existing repositories, new folders, and Zed workspaces**.
Nothing is installed in or written to individual projects. Bootstrap reports live under
`~/.cache/zed-agent-bootstrap/` (or `$XDG_CACHE_HOME/zed-agent-bootstrap/`).

## Install once

```bash
bash install.sh
~/.local/bin/zed-agent-bootstrap "$PWD"
```

The installer:
- Installs three executables under `~/.local/bin/`.
- Appends a marked, reusable policy to `~/.config/zed/AGENTS.md` if necessary, backing it up.
- Adds 4 shared skills to `~/.agents/skills/` without overwriting matching existing skills.
- Creates `~/.config/zed/tasks.json` only if absent. If tasks already exist, **merge**
  `examples/global-tasks.json` by hand; no files are overwritten.
- **Never touches `~/.ssh/` or your project directories.**

## How to invoke from anywhere

- Zed native Agent: personal `AGENTS.md` and skills are available automatically. To
  run a preflight, use the global task `Agent: Universal workspace preflight`, optionally
  bound with `examples/keymap-macos-fragment.json`. You can also ask the agent to use
  `/session-readiness`, subject to tool approval. No universal `agent_session_start` hook
  is documented for native Zed Agent threads.
- Zed Terminal Thread: merge `examples/zed-settings-fragment.jsonc` into
  `~/.config/zed/settings.json`. Every *new Terminal Thread* executes the preflight
  and then launches OpenCode, if installed. Terminal CLI agents own their own skills,
  instructions, and MCP configuration; Zed's native agent settings don't carry over.
- Any terminal, any project: `~/.local/bin/zed-dev ~/code/my-project` or
  `~/.local/bin/zed-dev ~/code/project1 ~/other/project2`.
- Existing Zed tasks: global tasks are reused automatically without project templates.
- New Git worktrees created in Zed: the global `create_worktree` hook runs preflight.

## Project adaptation

At runtime the preflight detects:
- The active folder, whether or not it is a Git repository, Git root, and branch.
- Common Node/TypeScript, Python, Rust, Go, JVM and container manifest files.
- Project-level rule/instruction files, project skills and task templates.
- Availability of Git, SSH, ripgrep, Ollama, OpenCode, Python, Node, Docker, etc.
- Whether an SSH agent has a loaded identity (it never prints fingerprints or keys).

Nothing is automatically installed or executed based on detected manifests.
For project-specific requirements add an `AGENTS.md` in that project. Project rules
can override the global default where appropriate. Global skills can be overridden by
same-name project skills in `.agents/skills/<skill>/SKILL.md`.

## SSH and remote machines

SSH private keys remain in `~/.ssh` and/or your OS keychain. The bootstrap **does not**
call `ssh-add` to unlock keys, copy credentials, disable host-key verification, or initiate
remote connections. The included `examples/ssh-config.example` is just a sample.

Remote Zed projects run terminal commands remotely. Global local paths are not magically
present on the remote host; install this bundle separately there if you want equivalent
remote shell startup and skills. Do not synchronize private keys by copying them into a repo.

## Existing Zed settings / compatibility

This package deliberately does not parse or overwrite an existing `settings.json` (often
JSONC with comments) or an existing global `tasks.json`. Merge only the relevant snippet
and avoid replacing other configuration keys. OpenCode must be available for the included
Terminal Thread launcher. The bootstrap itself requires Bash and standard Unix tools.

## Validate

```bash
bash -n install.sh bin/*
python3 -m json.tool examples/global-tasks.json >/dev/null
~/.local/bin/zed-agent-bootstrap /path/to/any/folder
```

No background service, watcher, filesystem crawler, or repository mutation is used.
