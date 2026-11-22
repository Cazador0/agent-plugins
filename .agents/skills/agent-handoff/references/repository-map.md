# Repository Map — `agent-plugins`

Read this before touching any file. It tells you where every durable artifact lives.

## Repository identity

| Field | Value |
|---|---|
| Local path (this machine) | `/Users/cazador_the_first/Library/Mobile Documents/com~apple~CloudDocs/gitea/agent-plugins` |
| Remote | `https://github.com/Cazador0/agent-plugins.git` |
| Default branch | `main` |
| What this repo is | A private index/catalog of ~752 third-party agent plugins plus root governance, docs, and tooling. It is not an application. There is no root build and no root test suite beyond `make check` / `make verify`. |

All paths below are **repository-relative**. Run every command from the repository root
unless told otherwise.

## Top-level layout

| Path | Purpose | Agent action |
|---|---|---|
| `AGENTS.md` | Root constitution. Governs the whole repo. | Read first, every session. |
| `README.md` | Catalog layout, naming convention, LFS setup, `make` targets. | Read when changing layout or counts. |
| `Makefile` | `setup`, `bootstrap`, `pull`, `verify`, `check`, `help`. | Use `make check` and `make verify` as gates. |
| `bootstrap.sh` | LFS install/pull/verify logic. | Do not edit without a spec. |
| `scripts/check.py` | Invariant checker (LFS, duplicates, manifests, ignore hygiene). | Extend when adding a new invariant. |
| `.gitattributes` | Exact-path Git LFS rules (78 paths). | Never hand-edit casually; new >1 MB files must be added before staging. |
| `.gitignore` | Ignore rules for scratch, `.DS_Store`, hook log, Python cache, transcript exports. | Keep entries; add only local-scratch patterns. |
| `.github/workflows/verify.yml` | LFS bootstrap CI on relevant changes. | Do not widen permissions or remove path filters. |
| `.github/workflows/check.yml` | Runs `make check` on every push/PR with `lfs: false`. | Keep `contents: read`. |
| `<Name>-<semver>-vN/` | One directory per imported plugin (~752). Third-party, untrusted. | Read, never execute their scripts/hooks with live credentials. |
| `docs/` | Durable documentation and decisions. | See below. |
| `.agents/skills/agent-handoff/` | This skill. | Update when the handoff process itself changes. |

## `docs/` layout

| Path | Purpose |
|---|---|
| `docs/future_technology_stack_profile.md` | Architecture reference for the wider ecosystem (Ollama, Zed/ACP, LiteLLM, Obsidian, Gitea, OCaml, Python, Rust, TypeScript, vector retrieval). |
| `docs/decisions/README.md` | ADR conventions and the index table. Read before creating an ADR. |
| `docs/decisions/NNN-<slug>.md` | One append-only ADR per file. See `references/adr-index.md` in this skill. |
| `docs/proposals/2026-11-22-agentic-architecture-review.md` | Consolidated second-pass architecture proposal covering ADR-002/003/004. |
| `docs/handoffs/2026-11-22-agentic-architecture-handoff.md` | Current implementation handoff for the Agentic Tech Stack vertical slice. |

## Files that must never appear in a commit

- `.DS_Store`
- `.claude-designlog-hooks.log`
- `.simple-workflow/`, `.skipper/` (except `.skipper/receipts/`)
- `__pycache__/`, `*.pyc`
- `aaThreadHistory/`, `hy4-agent-plugin-thread-history-*.md`
- Secrets, tokens, private keys
- Any new file over 1 MB that has not first been added to `.gitattributes`

## Where to put new things

| You want to add… | Put it here |
|---|---|
| A session handoff | `docs/handoffs/YYYY-MM-DD-<slug>.md` (use `scripts/new-handoff.sh`) |
| An architecture decision | `docs/decisions/NNN-<slug>.md` (use `scripts/new-adr.sh`) |
| A multi-ADR proposal | `docs/proposals/YYYY-MM-DD-<slug>.md` |
| A repo invariant | `scripts/check.py` plus a bullet in `AGENTS.md` |
| A reusable agent workflow | `.agents/skills/<skill-name>/` |
| Runtime/implementation code for the pilot | `runtime/` (does not exist yet; the handoff defines it) |
