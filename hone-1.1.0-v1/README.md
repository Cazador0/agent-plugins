# hone

A taste toolkit for app UIs, packaged as a Claude Code plugin. Lock a design
system and voice before you build (`/hone:design`), then audit every screen of
the running app against it (`/hone:audit`). Built to keep apps from looking or
reading AI-generated.

![Demo: a scoped /hone:audit run — the coverage matrix fills, then the fix spec's worst-first findings land](docs/demo.gif)

Install on Claude Code:

```sh
claude plugin marketplace add alicicek/hone
claude plugin install hone@hone
```

Or on any skills-aware agent (Codex, Cursor, OpenCode, and dozens more), one
line:

```sh
npx -y skills@latest add alicicek/hone
```

Per-harness commands, update paths, and what degrades where: the install
matrix below.

## Commands

- `/hone:design` — turn a raw product idea into a locked taste pack on disk:
  named direction explorations in real HTML/CSS, then `design/DESIGN-SYSTEM.md`
  + `design/VOICE.md` + a tagged screen inventory.
- `/hone:audit` — inventory every screen/state of a running app from its code,
  screenshot and accessibility-scan them all, judge against the taste pack →
  archetype playbooks → rubric, and write a file-pinned fix spec.
- `/hone:help` — the pipeline map, example invocations, and the fix-card loop.

## Real examples

One prompt ("a nice, tactile, modern personal-finance app that doesn't look
AI-generated"), run three ways: baseline Claude Code, built to a `/hone:design`
pack, and audited by `/hone:audit` with the top fixes applied — then re-audited
to verify the fixes landed and catch what the eye can't (a P0 the second pass
found by cross-checking the UI's numbers against the ledger).

[![Same prompt, same model — baseline on the left, taste-pack build on the right](docs/examples/design--overview--before-after.png)](docs/EXAMPLES.md)

**[All the before/afters and the audit numbers → docs/EXAMPLES.md](docs/EXAMPLES.md)**

How hone differs from open-design, impeccable, and the rest of the category:
[docs/COMPARE.md](docs/COMPARE.md).

## Install

One shared `skills/` payload, thin per-harness adapters. The two headline
commands above cover most setups; the full matrix has every harness.

<details>
<summary>Install matrix — all ten paths, updates, and what degrades</summary>

Find your harness in the table; where a command references `alicicek/hone`, a
local clone path works too on harnesses that accept one. "—" means the
harness's docs don't state it (as of 2026-07-07); each skill's own
`## Harness fallbacks` section covers what to substitute when a capability is
missing.

| Harness | Install | Update | What degrades |
|---|---|---|---|
| Claude Code | `claude plugin marketplace add alicicek/hone` then `claude plugin install hone@hone` | `claude plugin marketplace update hone` then `claude plugin update hone@hone` (applies only on a version bump) | Nothing — reference harness. |
| Any skills-aware agent (npx installer) | `npx -y skills@latest add alicicek/hone` — installs all 3 skills into the agents you pick | re-run the install command | Skills only, no plugin machinery — see Harness fallbacks |
| Factory Droid | `droid plugin marketplace add https://github.com/alicicek/hone` then `droid plugin install hone@hone` | — | — (docs: Claude Code plugin format is interoperable) |
| GitHub Copilot CLI | `copilot plugin marketplace add alicicek/hone` then `copilot plugin install hone@hone` | — | — (reads `.claude-plugin/` manifests directly) |
| Codex CLI | clone, then `ln -s <clone>/skills/audit ~/.agents/skills/audit` (repeat for `design`, `help`) | `git pull` the clone; symlinks stay fresh | Skills only, no plugin machinery — see Harness fallbacks |
| OpenCode | same `~/.agents/skills/` symlinks, or into `~/.config/opencode/skills/` — see [.opencode/INSTALL.md](.opencode/INSTALL.md) | `git pull` the clone | — (limits not stated; skills load as plain dirs — see Harness fallbacks) |
| Pi | `pi install git:github.com/alicicek/hone` (fallback: symlink `skills/*` into `~/.agents/skills/`) | — | Skills only — see Harness fallbacks |
| Cursor | clone, then `ln -s <clone> ~/.cursor/plugins/local/hone` (not plan-gated; public listing is a reviewed submission, and only org-wide team-marketplace import needs Teams/Enterprise) | `git pull` the clone | — (skills natively supported via `.cursor-plugin/` manifest) |
| Kimi CLI | `/plugins install https://github.com/alicicek/hone` | not automatic — re-run `/plugins install`, then `/reload` | Skills consumed via `.kimi-plugin/` manifest — see Harness fallbacks |
| Antigravity | clone, then symlink `skills/*` into `~/.gemini/antigravity-cli/skills/` (global) or project `.agents/skills/` — no GitHub-URL install form is documented | `git pull` the clone | Skills only, no plugin manifest — see Harness fallbacks |

> **Kimi / GLM / MiniMax coding plans:** these drive Claude Code itself — point
> `ANTHROPIC_BASE_URL` at your plan's endpoint and install per the Claude Code
> row, nothing else. Kimi: `https://api.kimi.com/coding/` · GLM:
> `https://api.z.ai/api/anthropic` · MiniMax: `https://api.minimax.io/anthropic`
> (international) / `https://api.minimaxi.com/anthropic` (China).

</details>

> **Spec compatibility:** the audit and design skills carry two frontmatter
> fields outside the agent-skills spec whitelist: `argument-hint` and
> `disable-model-invocation`. `skills-ref validate` warns on both; the
> warnings are expected and safe to ignore. Claude Code honors these fields
> only at the top level (verified interactively 2026-07-10: nested under
> `metadata:`, the argument hint stops rendering and both heavy skills become
> model-invocable from a matching prompt), so a clean validator run would
> cost slash-only invocation. The fields stay where they work.

Then run `/hone:help` (or open `skills/help/SKILL.md`) for the pipeline map and
command reference.

## License

MIT
