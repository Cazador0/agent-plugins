# agent-plugins

This repo servers agnostic Agent Sessions to be able to use software as a toolkit and factory.

A catalog of third-party agent plugins — Claude Code plugins plus variants for Codex,
Cursor, and other agent runtimes — collected so software can be used as a toolkit and
factory. This repository is an **index**: every top-level directory is one self-contained
plugin, and there is no root-level build or install step.

## Layout

```text
agent-plugins/
├── <Plugin Name>-<version>-vN/      one directory per plugin (753 of them)
│   ├── .claude-plugin/plugin.json   plugin manifest: name, version, author, ...
│   ├── skills/                      SKILL.md skill definitions
│   ├── agents/                      sub-agent definitions
│   ├── commands/                     slash commands
│   ├── hooks/                        event hooks
│   ├── assets/ · docs/ · scripts/ · tests/ · evals/ · templates/
│   ├── .mcp.json                     MCP server config
│   └── README.md / LICENSE / CHANGELOG.md
├── .gitignore
├── LICENSE
└── README.md
```

Structure is not uniform — each upstream project ships only what it needs. A directory
may also contain `.codex-plugin/`, `.cursor-plugin/`, `.github/`, `marketplace.json`,
or `references/`.

| Item | Count |
| --- | ---: |
| Top-level plugin directories | 753 |
| `.claude-plugin/` manifest directories | 746 |
| `plugin.json` files | 1,037 |
| `SKILL.md` files | 6,865 |
| `skills/` directories | 718 |
| `marketplace.json` files | 468 |
| `.mcp.json` files | 172 |
| `README.md` files (including nested) | 2,114 |
| Tracked files | ~61,000 |

## Naming convention

Most directories use `<Name>-<semver>-vN`, for example `Better Stack-1.3.3-v4` or
`Career Desk-0.1.1-v1`:

- `semver` — the upstream plugin version.
- `-vN` — the catalog revision; a higher `vN` is a newer snapshot of the same plugin.

707 directories follow the full `semver-vN` pattern and 746 carry a `-vN` suffix; the
remaining 7 have no version suffix. Multiple revisions of one plugin can coexist side by
side (e.g. `Bright Data-1.8.0-v3` and `Bright Data-1.9.0-v43`), so use the `-vN` suffix
to tell them apart. Naming is inherited from the source collection and is not enforced
across the catalog.

## Using a plugin

Choose one plugin directory and follow its own `README.md` and
`.claude-plugin/plugin.json`, which describe the skills, agents, commands, hooks, and MCP
servers it provides. For Claude Code, a directory with a valid `plugin.json` is a plugin
that can be registered in a marketplace and installed individually; consult that
plugin's README for the exact instructions.

Each plugin retains its own author metadata and license. The root `LICENSE` (MIT) applies
to this catalog's own files only. Several plugins bundle large media (PDFs, GIFs, MP4)
and evaluation fixtures.

## Git LFS

Large media files (PDFs, GIFs, PNGs and MP4 demo assets above ~1 MB) live in
[Git LFS](https://git-lfs.com/); Git history holds only small pointer files. After cloning,
run the bootstrap once:

```sh
make setup
```

`make setup` runs [`bootstrap.sh`](bootstrap.sh), which:

- installs Git LFS automatically if it is missing — Homebrew on macOS,
  `apt` / `dnf` / `yum` / `pacman` / `apk` / `zypper` on Linux, `winget` / `choco`
  on Windows;
- runs `git lfs install` to configure filters and the pre-push hook;
- runs `git lfs pull` to replace pointer files with real media;
- verifies that no pointer stubs remain.

It is idempotent, so re-running it is safe. Other targets: `make pull` (refresh media),
`make verify` (fail if any tracked LFS file is still a pointer), `make help`.

On GitHub, the [`verify` workflow](.github/workflows/verify.yml) replays `make setup` on a
fresh checkout (with LFS smudging deliberately disabled) and fails the build if any pointer
stub survives, so LFS regressions are caught before they land.

Prefer the manual route?

```sh
brew install git-lfs && git lfs install     # macOS
git clone https://github.com/Cazador0/agent-plugins.git
git lfs pull                                # if cloned before installing LFS
```

`git lfs ls-files` lists the 78 tracked paths (73 distinct objects, ~261 MB). The LFS
migration rewrote Git history, so commits created before it have new SHAs.

## Repository governance

Agent sessions are governed by the root [`AGENTS.md`](AGENTS.md), which defines hard
invariants (LFS discipline, no history rewrites, `make verify`, least privilege, licensing,
naming) and the delivery loop: `spec → small PR → verify + CI → ADR → handoff`. Plugin-local
`AGENTS.md` / `CLAUDE.md` files apply only inside their own subtree.

Irreversible or high-stakes decisions are recorded as ADRs in
[`docs/decisions/`](docs/decisions/); that log is append-only. [`ADR-001`](docs/decisions/001-zed-ollama-agent-integration.md)
is the recovered record of the original Zed/Ollama inference decision. The architecture
reference for the wider ecosystem is
[`docs/future_technology_stack_profile.md`](docs/future_technology_stack_profile.md).

`make check` (see [`scripts/check.py`](scripts/check.py)) enforces the hard invariants —
LFS coverage for every large blob, no duplicate plugin revisions beyond the four documented
pairs, parseable `plugin.json` / `.mcp.json` / `marketplace.json` manifests, and ignore hygiene.
It needs no Git LFS objects, so the [`check` workflow](.github/workflows/check.yml) runs it on
every push and PR; the [`verify` workflow](.github/workflows/verify.yml) separately validates
the LFS bootstrap when the relevant files change.

## Local setup notes

- `.DS_Store`, the hook log, and `.simple-workflow/` / `.skipper/` scratch are ignored
  via `.gitignore`.
- The `.10x/` planning tree was removed from version control; it was local working
  material.
